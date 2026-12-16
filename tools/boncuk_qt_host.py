"""Experimental Qt Windows host for the shared Boncuk runtime.

Separate from the accepted WPF EXE. No autostart, persistent preferences,
fullscreen detection or system configuration changes in this preview.
"""
import argparse
import sys
import time
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtGui import QImage, QPainter, QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QWidget, QSystemTrayIcon, QMenu

from boncuk_engine import Engine
from boncuk_renderer import Renderer
from boncuk_geometry import Rect
from boncuk_session import Session


class Overlay(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint |
                         Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Boncuk Shared Host (experimental)")
        self.raster = QImage()
        self.session = None
        self.menu = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        if not self.raster.isNull():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
            painter.drawImage(self.rect(), self.raster)
        painter.end()

    def mousePressEvent(self, event):
        if self.session and event.button() == Qt.MouseButton.LeftButton:
            if self.session.pointer_down(event.globalPosition().x()):
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.session and self.session.pointer is not None:
            self.session.pointer_move(event.globalPosition().x())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.session and event.button() == Qt.MouseButton.LeftButton:
            self.session.pointer_up(event.globalPosition().x())
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event):
        if self.menu:
            self.menu.popup(event.globalPos())
            event.accept()

    def event(self, event):
        if event.type() == QEvent.Type.UngrabMouse and getattr(self,"session",None):
            self.session.cancel_pointer()
        return super().event(event)


class QtHost:
    def __init__(self, app, smoke=False):
        self.app = app
        self.overlay = Overlay()
        self.smoke = smoke
        self.last_image = None
        self.timer = QTimer()
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.tray = None
        self.session = None
        self.next_display_refresh = 0

    def displays(self):
        screens = self.app.screens()
        primary = self.app.primaryScreen()
        if primary is None:
            raise RuntimeError("no primary display")
        areas = {}
        for screen in screens:
            name = screen.name() or ("Primary" if len(screens) == 1 else "")
            if not name or name in areas:
                raise RuntimeError("display identifiers unavailable or ambiguous")
            g = screen.availableGeometry()
            areas[name] = Rect(g.x(),g.y(),g.width(),g.height())
        return areas, primary.name() or "Primary"

    def present(self, image, bounds):
        if image is not self.last_image:
            # Detach from temporary Python bytes before returning.
            raw = image.tobytes()
            self.overlay.raster = QImage(raw,image.width,image.height,
                                         image.width*4,QImage.Format.Format_RGBA8888).copy()
            self.last_image = image
            self.overlay.update()
        x,y = round(bounds.x), round(bounds.bottom)-max(1,round(bounds.height))
        self.overlay.setGeometry(x,y,max(1,round(bounds.width)),max(1,round(bounds.height)))

    def set_visible(self, visible):
        self.overlay.setVisible(visible)

    def set_topmost(self, enabled):
        visible = self.overlay.isVisible()
        self.overlay.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint,enabled)
        if visible:
            self.overlay.show()

    def bind(self, session):
        self.session = self.overlay.session = session
        menu = QMenu(self.overlay)
        self.overlay.menu = menu
        menu.addAction("Autonomous",lambda: session.set_mode("Auto"))
        menu.addAction("Demo",lambda: session.set_mode("Demo"))
        animations = menu.addMenu("Animation")
        for state in session.engine.states:
            animations.addAction(state,lambda checked=False, s=state: session.select(s))
        sizes = menu.addMenu("Size")
        for size in (75,100,125,150):
            sizes.addAction(str(size)+"%",lambda checked=False, n=size: session.resize(n))
        activity = menu.addMenu("Activity")
        for level in ("Calm","Normal","Active"):
            activity.addAction(level,lambda checked=False, v=level: session.set_activity(v))
        monitors = menu.addMenu("Display")
        def rebuild():
            monitors.clear()
            monitors.addAction("Primary",lambda: session.select_monitor("Primary"))
            for name in self.displays()[0]:
                monitors.addAction(name,lambda checked=False, n=name: session.select_monitor(n))
        monitors.aboutToShow.connect(rebuild)
        pause = menu.addAction("Pause")
        pause.setCheckable(True)
        pause.toggled.connect(session.set_paused)
        top = menu.addAction("Always on top")
        top.setCheckable(True)
        top.setChecked(True)
        top.toggled.connect(session.set_topmost)
        reaction = menu.addAction("Click reaction")
        reaction.setCheckable(True)
        reaction.setChecked(True)
        reaction.toggled.connect(session.set_click_reaction)
        if not self.smoke:
            if not QSystemTrayIcon.isSystemTrayAvailable():
                raise RuntimeError("system tray unavailable; refusing to start a hidden or unrecoverable overlay")
            # Existing accepted sprite supplies a recognizable experimental icon.
            icon = QIcon(QPixmap.fromImage(self.overlay.raster))
            self.tray = QSystemTrayIcon(icon,self.overlay)
            self.tray.setToolTip("Boncuk Shared Host (experimental)")
            hide = menu.addAction("Hide")
            hide.setCheckable(True)
            hide.toggled.connect(session.set_hidden)
            self.tray.setContextMenu(menu)
            self.tray.show()
        menu.addAction("Quit",session.close)
        if not self.smoke:
            self.timer.start(15)

    def tick(self):
        try:
            now = time.monotonic()*1000
            if now >= self.next_display_refresh:
                self.session.refresh_displays()
                self.next_display_refresh = now+1000
            snapshot = self.session.tick(now)
            moving = snapshot.state == "Walk" or snapshot.transition_elapsed_ms < snapshot.transition_duration_ms
            interval = 250 if self.session.suspended else 15 if moving else 50
            if self.timer.interval() != interval:
                self.timer.setInterval(interval)
        except Exception as error:
            print("Shared host stopped: "+str(error),file=sys.stderr)
            self.close()
            self.app.exit(1)

    def close(self):
        self.timer.stop()
        if self.tray:
            self.tray.hide()
        self.overlay.hide()
        self.app.quit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime",nargs="?",type=Path,default=(Path(sys.executable).resolve().parent if getattr(sys,"frozen",False) else Path(__file__).resolve().parent)/"runtime")
    parser.add_argument("--smoke",action="store_true")
    args = parser.parse_args()
    if sys.platform != "win32" and not args.smoke:
        parser.error("this experimental host is enabled only on Windows")
    app = QApplication([])
    app.setQuitOnLastWindowClosed(False)
    engine = Engine(args.runtime,seed=42 if args.smoke else None)
    host = QtHost(app,args.smoke)
    session = Session(engine,Renderer(engine,args.runtime),host)
    try:
        host.bind(session)
        if args.smoke:
            session.select("Walk")
            session.tick(0)
            session.tick(30)
            app.processEvents()
            assert engine.snapshot().frame == 1
            assert not host.overlay.raster.isNull()
            assert host.overlay.raster.hasAlphaChannel()
            assert host.overlay.raster.size().width() == 240
            assert host.overlay.isVisible()
            session.set_hidden(True)
            assert not host.overlay.isVisible()
            session.set_hidden(False)
            assert host.overlay.isVisible()
            session.resize(125)
            assert host.overlay.width() == 225
            session.close()
            assert not host.overlay.isVisible()
            print("PASS: Qt host lifecycle smoke; no physical desktop or tray acceptance")
            return 0
        return app.exec()
    finally:
        session.close()


if __name__ == "__main__":
    sys.exit(main())

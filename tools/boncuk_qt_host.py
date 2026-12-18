"""Experimental Qt Windows and Linux X11 host for the shared Boncuk runtime.

Separate from the accepted WPF EXE. Optional X11 local preferences;
no autostart, fullscreen detection or system configuration changes.
"""
import argparse
import os
import sys
import time
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QEvent
from PySide6.QtGui import QImage, QPainter, QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QWidget, QSystemTrayIcon, QMenu, QVBoxLayout, QPushButton, QLabel, QFileDialog, QMessageBox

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


class ControlWindow(QWidget):
    """Recoverable visible controls when the Linux desktop has no Qt tray."""
    def __init__(self, session, menu):
        super().__init__()
        self.session = session
        self.setWindowTitle("Boncuk Controls")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Boncuk • Linux X11 preview"))
        self.status = QLabel("")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        actions = QPushButton("Boncuk menu")
        actions.setMenu(menu)
        layout.addWidget(actions)
        quit_button = QPushButton("Quit Boncuk")
        quit_button.clicked.connect(session.close)
        layout.addWidget(quit_button)
    def closeEvent(self, event):
        self.session.close()
        event.accept()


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
        self.controls = None
        self.session = None
        self.next_display_refresh = 0
        self.ambient = None
        self.ambient_prefs = {}
        self.diagnostic_ticks = 0
        self.diagnostic_start = None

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

    def bind(self, session, library=None, active_character="boncuk", preferences_path=None):
        self.session = self.overlay.session = session
        def persist():
            if preferences_path is not None:
                from boncuk_x11_preferences import save, snapshot
                try:
                    save(preferences_path, snapshot(session, self.ambient_prefs))
                except (OSError, ValueError) as error:
                    QMessageBox.warning(self.overlay, "Boncuk preferences", str(error))
        def change(fn, value):
            fn(value)
            persist()
        menu = QMenu(self.overlay)
        self.overlay.menu = menu
        base = Path(sys.executable).resolve().parent if getattr(sys,"frozen",False) else Path(__file__).resolve().parent
        version = "Preview"
        for candidate in (base/"VERSION",base.parent/"VERSION"):
            if candidate.is_file():
                version = candidate.read_text(encoding="utf-8").strip()
                break
        version_action = menu.addAction("Boncuk "+version)
        version_action.setEnabled(False)
        menu.addSeparator()
        if library is not None:
            pets = menu.addMenu("Character (next launch)")
            def report(error):
                QMessageBox.warning(self.overlay, "Character library", str(error))
            def choose(identity):
                try:
                    library.select(identity)
                    QMessageBox.information(self.overlay, "Character selected",
                        "Selection saved. Quit and reopen Boncuk to apply it.")
                except (ValueError, OSError, RuntimeError, SyntaxError) as error:
                    report(error)
            def import_pet():
                path, _ = QFileDialog.getOpenFileName(self.overlay, "Import character",
                                                      "", "Character ZIP (*.zip)")
                if path:
                    try:
                        library.install(path)
                        QMessageBox.information(self.overlay, "Character imported",
                            "Choose the character from this menu to activate it on next launch.")
                    except (ValueError, OSError, RuntimeError, SyntaxError) as error:
                        report(error)
            def rebuild_pets():
                pets.clear()
                active = pets.addAction("Running: " + ("Boncuk" if active_character == "boncuk" else active_character[:16]))
                active.setEnabled(False)
                default = pets.addAction("Default Cat: Boncuk", lambda: choose("boncuk"))
                default.setCheckable(True)
                default.setChecked(active_character == "boncuk")
                custom = pets.addMenu("Custom")
                custom.addAction("Import cat ZIP...", import_pet)
                for identity in library.installed():
                    item = custom.addAction(identity, lambda checked=False, value=identity: choose(value))
                    item.setCheckable(True)
                    item.setChecked(active_character == identity)
            pets.aboutToShow.connect(rebuild_pets)
        menu.addAction("Autonomous",lambda: session.set_mode("Auto"))
        menu.addAction("Demo",lambda: session.set_mode("Demo"))
        animations = menu.addMenu("Animation")
        for state in session.engine.states:
            animations.addAction(state,lambda checked=False, s=state: session.select(s))
        sizes = menu.addMenu("Size")
        for size in (75,100,125,150):
            sizes.addAction(str(size)+"%",lambda checked=False, n=size: change(session.resize,n))
        activity = menu.addMenu("Activity")
        for level in ("Calm","Normal","Active"):
            activity.addAction(level,lambda checked=False, v=level: change(session.set_activity,v))
        monitors = menu.addMenu("Display")
        def rebuild():
            monitors.clear()
            monitors.addAction("Primary",lambda: session.select_monitor("Primary"))
            for name in self.displays()[0]:
                monitors.addAction(name,lambda checked=False, n=name: session.select_monitor(n))
        monitors.aboutToShow.connect(rebuild)
        positions = menu.addMenu("Position")
        for label, fraction in (("Left",0),("Center",.5),("Right",1)):
            positions.addAction(label, lambda checked=False, f=fraction: session.position(f))
        pause = menu.addAction("Pause")
        pause.setCheckable(True)
        pause.setChecked(session.paused)
        pause.toggled.connect(lambda value: change(session.set_paused,value))
        top = menu.addAction("Always on top")
        top.setCheckable(True)
        top.setChecked(session.topmost)
        top.toggled.connect(lambda value: change(session.set_topmost,value))
        reaction = menu.addAction("Click reaction")
        reaction.setCheckable(True)
        reaction.setChecked(session.click_reaction)
        reaction.toggled.connect(lambda value: change(session.set_click_reaction,value))
        if not self.smoke or sys.platform.startswith("linux"):
            hide = menu.addAction("Hide")
            hide.setCheckable(True)
            hide.setChecked(session.manual_hidden)
            hide.toggled.connect(lambda value: change(session.set_hidden,value))
            # Linux must remain recoverable even on desktops without a tray.
            if not self.smoke and QSystemTrayIcon.isSystemTrayAvailable():
                icon = QIcon(QPixmap.fromImage(self.overlay.raster))
                self.tray = QSystemTrayIcon(icon,self.overlay)
                self.tray.setToolTip("Boncuk "+version+" (experimental)")
                self.tray.setContextMenu(menu)
                self.tray.show()
            elif sys.platform.startswith("linux"):
                self.controls = ControlWindow(session,menu)
                self.controls.show()
            else:
                raise RuntimeError("system tray unavailable; refusing to start a hidden or unrecoverable overlay")
        if preferences_path is not None:
            from boncuk_x11_fullscreen import available
            fullscreen = menu.addAction("Hide during fullscreen")
            fullscreen.setCheckable(True)
            fullscreen.setChecked(session.fullscreen_enabled)
            fullscreen.setEnabled(available())
            if not available():
                fullscreen.setText("Hide during fullscreen (requires x11-utils)")
            fullscreen.toggled.connect(lambda value: change(session.set_fullscreen_enabled,value))
            from boncuk_x11_preferences import load
            self.ambient_prefs = load(preferences_path)
            if not self.smoke:
                from boncuk_x11_ambient import AmbientSaver
                def ambient_report(message):
                    print("Boncuk: "+message,file=sys.stderr)
                    if self.tray:self.tray.showMessage("Boncuk",message)
                    elif self.controls:self.controls.status.setText(message)
                self.ambient = AmbientSaver(self,self.ambient_prefs,ambient_report)
                self.app.screenAdded.connect(self.ambient.topology_changed)
                self.app.screenRemoved.connect(self.ambient.topology_changed)
            saver_menu = menu.addMenu("Screen Saver Mode (experimental)")
            saver_enabled = saver_menu.addAction("Enabled")
            saver_enabled.setCheckable(True); saver_enabled.setChecked(self.ambient_prefs["saver_enabled"])
            def set_saver(key,value):
                self.ambient_prefs[key]=value
                persist()
                if self.ambient:
                    self.ambient.configure()
            saver_enabled.toggled.connect(lambda value:set_saver("saver_enabled",value))
            from PySide6.QtGui import QActionGroup
            delay_group = QActionGroup(saver_menu)
            delay_group.setExclusive(True)
            delay_menu=saver_menu.addMenu("Start after inactivity")
            delay_actions={}
            for delay in (1,3,5,10,15,30):
                a=delay_menu.addAction(str(delay)+" min");a.setCheckable(True);delay_group.addAction(a)
                a.setChecked(delay==self.ambient_prefs["saver_delay_minutes"])
                a.triggered.connect(lambda checked=False, d=delay:set_saver("saver_delay_minutes",d))
                delay_actions[delay]=a
            awake=saver_menu.addAction("Keep display awake")
            awake.setCheckable(True);awake.setChecked(self.ambient_prefs["saver_keep_awake"])
            def update_awake():
                available=bool(self.ambient and self.ambient.can_keep_awake())
                awake.setEnabled(available)
                awake.setText("Keep display awake" if available else "Keep display awake (lock policy unavailable)")
            update_awake()
            saver_menu.aboutToShow.connect(update_awake)
            awake.toggled.connect(lambda value:set_saver("saver_keep_awake",value))
            lock=saver_menu.addAction("Lock session on exit (logind)")
            lock.setCheckable(True);lock.setChecked(self.ambient_prefs["saver_lock_on_exit"])
            lock.setEnabled(bool(self.ambient and self.ambient.loginctl))
            lock.toggled.connect(lambda value:set_saver("saver_lock_on_exit",value))
            if self.ambient:self.ambient.configure()
            def reset_preferences():
                from boncuk_x11_preferences import DEFAULT, apply
                apply(session, DEFAULT)
                for action, value in ((pause,False),(top,True),(reaction,True),(hide,False),(fullscreen,False)):
                    action.blockSignals(True);action.setChecked(value);action.blockSignals(False)
                self.ambient_prefs.update(DEFAULT)
                saver_enabled.blockSignals(True);saver_enabled.setChecked(False);saver_enabled.blockSignals(False)
                delay_actions[5].setChecked(True)
                lock.blockSignals(True);lock.setChecked(False);lock.blockSignals(False)
                awake.blockSignals(True);awake.setChecked(False);awake.blockSignals(False)
                if self.ambient:self.ambient.configure()
                persist()
            menu.addAction("Reset preferences",reset_preferences)
            self.x11_tools(menu,base)
        menu.addAction("Quit",session.close)
        if not self.smoke:
            self.timer.start(15)

    def x11_tools(self, menu, base):
        from boncuk_x11_startup import enabled, set_enabled
        from boncuk_x11_diagnostics import point, summary
        startup_path = Path(os.environ.get("XDG_CONFIG_HOME") or str(Path.home()/".config"))/"autostart"/"boncuk.desktop"
        launcher = base/"launch_boncuk_linux.sh"
        action = menu.addAction("Start at login")
        action.setCheckable(True)
        action.setChecked(enabled(startup_path,launcher))
        def toggle(value):
            try:
                set_enabled(startup_path,launcher,value)
            except (OSError,ValueError) as error:
                QMessageBox.warning(self.overlay,"Boncuk startup",str(error))
            action.blockSignals(True);action.setChecked(enabled(startup_path,launcher));action.blockSignals(False)
        action.toggled.connect(toggle)
        sample = menu.addAction("Start diagnostics")
        def measure():
            if self.diagnostic_start is None:
                self.diagnostic_start = point(self.diagnostic_ticks)
                sample.setText("Finish diagnostics")
            else:
                try:
                    result=summary(self.diagnostic_start,point(self.diagnostic_ticks),os.cpu_count() or 1)
                    message=("Elapsed: %.1f s\nProcess CPU (normalized): %.2f%%\n"
                             "Peak process RSS: %.1f MiB\nHost callbacks/s: %.1f" %
                             (result["seconds"],result["cpu_percent"],result["peak_rss_mib"],result["ticks_per_second"]))
                    QMessageBox.information(self.overlay,"Boncuk diagnostics",message)
                except ValueError as error:
                    QMessageBox.warning(self.overlay,"Boncuk diagnostics",str(error))
                finally:
                    self.diagnostic_start=None;sample.setText("Start diagnostics")
        sample.triggered.connect(measure)
    def tick(self):
        try:
            now = time.monotonic()*1000
            if now >= self.next_display_refresh:
                self.session.refresh_displays()
                if sys.platform.startswith("linux") and self.session.fullscreen_enabled and not (self.ambient and self.ambient.active):
                    from boncuk_x11_fullscreen import detect
                    screen = next((s for s in self.app.screens() if s.name()==self.session.selected_monitor),self.app.primaryScreen())
                    if screen:
                        r=screen.geometry()
                        self.session.report_fullscreen(detect((r.x(),r.y(),r.width(),r.height())))
                self.next_display_refresh = now+1000
            snapshot = self.session.tick(now)
            self.diagnostic_ticks += 1
            moving = snapshot.state == "Walk" or snapshot.transition_elapsed_ms < snapshot.transition_duration_ms
            interval = 250 if self.session.suspended else 15 if moving else 50
            if self.timer.interval() != interval:
                self.timer.setInterval(interval)
        except Exception as error:
            print("Shared host stopped: "+str(error),file=sys.stderr)
            self.close()
            self.app.exit(1)

    def close(self):
        if self.ambient:self.ambient.close();self.ambient=None
        self.timer.stop()
        if self.tray:
            self.tray.hide()
        if self.controls:
            self.controls.hide()
        self.overlay.hide()
        self.app.quit()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime",nargs="?",type=Path,default=(Path(sys.executable).resolve().parent if getattr(sys,"frozen",False) else Path(__file__).resolve().parent)/"runtime")
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--require-x11",action="store_true",help="require the actual XCB backend for CI smoke")
    parser.add_argument("--pet-library", type=Path, help="private local character library (source preview)")
    parser.add_argument("--expect-character", help=argparse.SUPPRESS)
    parser.add_argument("--preferences", type=Path, help="X11 local preferences file")
    args = parser.parse_args()
    if args.expect_character and not args.smoke:
        parser.error("--expect-character is a smoke-test option")
    if args.pet_library and getattr(sys, "frozen", False):
        parser.error("custom character library is supported in the source preview only")
    linux = sys.platform.startswith("linux")
    if args.preferences and not linux:
        parser.error("persistent preferences option is for X11 only")
    if not args.smoke:
        if linux and (os.environ.get("XDG_SESSION_TYPE","").lower() != "x11" or not os.environ.get("DISPLAY")):
            parser.error("Linux preview requires a native X11 session; Wayland global placement is not supported")
        if not linux and sys.platform != "win32":
            parser.error("interactive preview supports Windows and Linux X11 only")
    app = QApplication([])
    if (args.require_x11 or (linux and not args.smoke)) and app.platformName() != "xcb":
        parser.error("XCB backend required; no automatic compositor or session changes")
    app.setQuitOnLastWindowClosed(False)
    runtime = args.runtime
    library, active_character = None, "boncuk"
    if args.pet_library:
        from boncuk_pet_store import PetLibrary
        library = PetLibrary(args.pet_library)
        active_character, selected = library.current()
        if selected is not None:
            runtime = selected
    if args.expect_character and args.expect_character != active_character:
        raise RuntimeError("unexpected selected character")
    engine = Engine(runtime,seed=42 if args.smoke else None)
    host = QtHost(app,args.smoke)
    session = Session(engine,Renderer(engine,runtime),host)
    try:
        if args.preferences:
            from boncuk_x11_preferences import apply, load
            apply(session, load(args.preferences))
        host.bind(session, library, active_character, args.preferences)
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
            session.position(1)
            assert session.geometry.left == session.geometry.right_limit
            if args.preferences:
                from boncuk_x11_preferences import save, snapshot, load, apply
                session.set_activity("Active");session.set_paused(True)
                save(args.preferences,snapshot(session))
                session.resize(75);session.set_paused(False)
                apply(session,load(args.preferences))
                assert session.geometry.size==125 and session.paused and session.engine.activity=="Active"
            if linux:
                # Virtual XCB session: validate native idle query and the
                # reversible Xss assertion on this private X server only.
                from boncuk_x11_ambient import X11Idle
                idle_probe=X11Idle()
                try:
                    assert idle_probe.idle_ms()>=0
                    if idle_probe.can_suspend:
                        idle_probe.set_awake(True);assert idle_probe.awake
                        idle_probe.set_awake(False);assert not idle_probe.awake
                finally:
                    idle_probe.close()
                assert host.controls is not None and host.controls.isVisible()
                session.set_hidden(True)
                assert host.controls.isVisible()
                session.set_hidden(False)
            session.close()
            assert not host.overlay.isVisible()
            if linux:
                assert not host.controls.isVisible()
            print("PASS: Qt host lifecycle smoke ("+app.platformName()+"); no physical desktop or tray acceptance")
            return 0
        return app.exec()
    finally:
        session.close()


if __name__ == "__main__":
    sys.exit(main())

"""Optional ambient mode for a native X11 session, no X11 power setting changes.

XScreenSaver gives global idle time without a keyboard hook. Logind is used
only for session lock state and an explicitly selected lock-on-exit action.
XScreenSaverSuspend is a client-scoped X11 saver/DPMS inhibitor.
Only offer it on a recognized GNOME session whose normal automatic lock is
already disabled, since it may also delay a locker relying on X server events.
"""
import ctypes as C
from ctypes.util import find_library
import shutil
import os
import subprocess
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel


class X11Idle:
    class Info(C.Structure):
        _fields_ = [("window", C.c_ulong), ("state", C.c_int), ("kind", C.c_int),
                    ("til_or_since", C.c_ulong), ("idle", C.c_ulong), ("event_mask", C.c_ulong)]

    def __init__(self):
        self.xlib = C.CDLL(find_library("X11") or "libX11.so.6")
        self.xss = C.CDLL(find_library("Xss") or "libXss.so.1")
        self.xlib.XOpenDisplay.argtypes = [C.c_char_p]
        self.xlib.XOpenDisplay.restype = C.c_void_p
        self.xlib.XDefaultRootWindow.argtypes = [C.c_void_p]
        self.xlib.XDefaultRootWindow.restype = C.c_ulong
        self.xlib.XCloseDisplay.argtypes = [C.c_void_p]
        self.xlib.XFlush.argtypes = [C.c_void_p]
        self.xss.XScreenSaverQueryVersion.argtypes = [C.c_void_p,C.POINTER(C.c_int),C.POINTER(C.c_int)]
        self.xss.XScreenSaverQueryVersion.restype = C.c_int
        self.xss.XScreenSaverSuspend.argtypes = [C.c_void_p,C.c_int]
        self.xss.XScreenSaverSuspend.restype = None
        self.awake = False
        self.xss.XScreenSaverQueryInfo.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(self.Info)]
        self.xss.XScreenSaverQueryInfo.restype = C.c_int
        self.display = self.xlib.XOpenDisplay(None)
        if not self.display:
            raise RuntimeError("Cannot open X11 display")
        self.root = self.xlib.XDefaultRootWindow(self.display)
        major,minor=C.c_int(),C.c_int()
        self.can_suspend=bool(self.xss.XScreenSaverQueryVersion(self.display,C.byref(major),C.byref(minor))) and (major.value,minor.value)>=(1,1)

    def idle_ms(self):
        info = self.Info()
        if not self.xss.XScreenSaverQueryInfo(self.display, self.root, C.byref(info)):
            raise RuntimeError("XScreenSaver idle query unavailable")
        return info.idle

    def set_awake(self, value):
        value=bool(value)
        if value == self.awake:
            return
        if not self.can_suspend:
            raise RuntimeError("X11 server does not support temporary saver inhibition")
        self.xss.XScreenSaverSuspend(self.display, int(value))
        self.xlib.XFlush(self.display)
        self.awake=value

    def close(self):
        if self.display:
            if self.awake:self.set_awake(False)
            self.xlib.XCloseDisplay(self.display)
            self.display = None


def work_area(monitor, available):
    area = monitor.intersected(available)
    if area.isEmpty() or area.width()*area.height() > 32000000:
        raise RuntimeError("Unsupported display work area")
    return area


class AmbientBackground(QLabel):
    def __init__(self, pixmap, geometry, dismiss):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool |
                         Qt.WindowType.WindowStaysOnTopHint)
        self.dismiss = dismiss
        self.setWindowTitle("Boncuk ambient background")
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setScaledContents(True)
        self.setPixmap(pixmap)
        self.setGeometry(geometry)

    def mousePressEvent(self, event):
        event.accept()
        self.dismiss()

    def keyPressEvent(self, event):
        event.accept()
        self.dismiss()

    def mouseMoveEvent(self, event):
        # Idle polling detects actual movement; enter/show can produce a
        # synthetic Qt mouse-move event and must not immediately dismiss.
        event.accept()


class AmbientSaver:
    def __init__(self, host, preferences, report):
        self.host, self.preferences, self.report = host, preferences, report
        self.windows = []
        self.active_areas = []
        self.idle = None
        self.last_idle = None
        self.blocked = False
        self.next_lock_check = 0
        self.session_locked = None
        self.loginctl = shutil.which("loginctl")
        self.gsettings = shutil.which("gsettings")
        self.known_gnome = "GNOME" in os.environ.get("XDG_CURRENT_DESKTOP","").upper().split(":")
        self.timer = QTimer()
        self.timer.setInterval(250)
        self.timer.timeout.connect(self.poll)

    @property
    def active(self):
        return bool(self.windows)

    def can_keep_awake(self):
        # Do not change settings or infer an unrecognized desktop's lock policy.
        if not self.known_gnome or not self.gsettings:
            return False
        try:
            r=subprocess.run([self.gsettings,"get","org.gnome.desktop.screensaver","lock-enabled"],
                             capture_output=True,text=True,timeout=0.5,check=False)
            return r.returncode==0 and r.stdout.strip()=="false"
        except (OSError, subprocess.TimeoutExpired):
            return False

    def lock_hint(self):
        if not self.loginctl:
            return None
        try:
            r = subprocess.run([self.loginctl, "show-session", "self", "--property=LockedHint", "--value"],
                               capture_output=True, text=True, timeout=0.5, check=False)
            if r.returncode == 0:
                return {"yes": True, "no": False, "true": True, "false": False}.get(r.stdout.strip().lower())
        except (OSError, subprocess.TimeoutExpired):
            pass
        return None

    def configure(self):
        if not self.preferences["saver_enabled"]:
            self.timer.stop()
            self.stop(False)
            if self.idle:
                self.idle.close()
                self.idle = None
            return
        if self.timer.isActive():
            return
        try:
            self.idle = X11Idle()
            self.last_idle = None
            self.blocked = False
            self.timer.start()
        except (OSError, RuntimeError, AttributeError) as error:
            self.report("Screen Saver Mode unavailable: " + str(error))

    def poll(self):
        try:
            if not self.idle:
                return
            idle = self.idle.idle_ms()
            activity = self.last_idle is not None and idle + 20 < self.last_idle
            self.last_idle = idle
            if activity:
                self.blocked = False
            allowed = not self.host.session.suspended and self.host.overlay.isVisible()
            now = time.monotonic()
            if (self.active or idle >= self.preferences["saver_delay_minutes"] * 60000) and now >= self.next_lock_check:
                self.session_locked = self.lock_hint()
                self.next_lock_check = now + 1
                if self.idle.awake and not self.can_keep_awake():
                    self.idle.set_awake(False)
            if self.active:
                if not allowed or self.session_locked is not False:
                    self.stop(False)
                elif activity or idle < self.preferences["saver_delay_minutes"] * 60000:
                    self.stop(True)
                elif self.current_areas() != self.active_areas:
                    self.stop(False)
                return
            if not self.blocked and allowed and idle >= self.preferences["saver_delay_minutes"] * 60000:
                self.blocked = True
                if self.session_locked is not False:
                    self.report("Screen Saver Mode needs an unlocked, verifiable login session.")
                    return
                self.start()
        except (OSError, RuntimeError, ValueError) as error:
            self.stop(False)
            self.blocked = True
            self.report("Screen Saver Mode: " + str(error))

    def current_areas(self):
        return [work_area(screen.geometry(), screen.availableGeometry())
                for screen in self.host.app.screens()]

    def start(self):
        overlay = self.host.overlay
        visible = overlay.isVisible()
        try:
            overlay.hide()
            images = []
            screens = self.host.app.screens()
            areas = [work_area(screen.geometry(), screen.availableGeometry()) for screen in screens]
            for screen, g in zip(screens, areas):
                origin = screen.geometry()
                # X11 grabWindow(0) offsets are local to this screen.
                source = screen.grabWindow(0, g.x()-origin.x(), g.y()-origin.y(), g.width(), g.height())
                if source.isNull() or source.width()*source.height() > 32000000:
                    raise RuntimeError("X11 desktop capture unavailable")
                blurred = source.scaled(max(1, source.width()//32), max(1, source.height()//32),
                                        Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
                images.append((blurred, g))
                del source
            if not images:
                raise RuntimeError("No display available")
            self.active_areas = areas
            for image, g in images:
                window = AmbientBackground(image, g, lambda: self.stop(True))
                self.windows.append(window)
                window.show()
            self.windows[0].activateWindow()
            self.windows[0].setFocus()
            self.host.set_topmost(True)
            if visible:
                overlay.show()
            overlay.raise_()
            if self.preferences["saver_keep_awake"]:
                if self.idle and self.idle.can_suspend and self.can_keep_awake():
                    self.idle.set_awake(True)
                else:self.report("Display awake unavailable with the current X11 lock policy; system timeout preserved.")
        finally:
            if visible and not overlay.isVisible():
                overlay.show()

    def stop(self, activity):
        if self.idle and self.idle.awake:self.idle.set_awake(False)
        if not self.windows:
            return
        windows, self.windows = self.windows, []
        self.active_areas = []
        if activity and self.preferences["saver_lock_on_exit"]:
            if self.loginctl:
                try:
                    result = subprocess.run([self.loginctl, "lock-session", "self"],
                                            capture_output=True, timeout=1, check=False)
                    if result.returncode:
                        self.report("Session lock request failed; use the system lock action.")
                except (OSError, subprocess.TimeoutExpired):
                    self.report("Session lock not available.")
            else:
                self.report("Session lock not available.")
        for window in windows:
            window.clear()
            window.close()
            window.deleteLater()
        # set_topmost changes flags without mutating persisted preferences.
        self.host.set_topmost(self.host.session.topmost)

    def topology_changed(self, *_):
        self.stop(False)
        self.blocked = True

    def close(self):
        self.timer.stop()
        self.stop(False)
        if self.idle:
            self.idle.close()
            self.idle = None

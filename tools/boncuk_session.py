"""Platform adapter contract and portable desktop session.

Native hosts implement only window/display operations. They own their event
loop, monotonic clock, pointer capture, fullscreen detection and persistence.
This module never installs startup entries or changes system policy.
"""
from typing import Protocol
from boncuk_geometry import Rect, Geometry, DesktopController, choose_area, finite


class Host(Protocol):
    def displays(self) -> tuple[dict[str, Rect], str]: ...
    def present(self, image, bounds: Rect) -> None: ...
    def set_visible(self, visible: bool) -> None: ...
    def set_topmost(self, enabled: bool) -> None: ...
    def close(self) -> None: ...


class Session:
    def __init__(self, engine, renderer, host: Host, monitor="Primary", size=100):
        self.host = host
        self.preferred_monitor = monitor
        areas, primary = host.displays()
        self.selected_monitor, area = choose_area(areas,monitor,primary)
        self.geometry = Geometry(area,size)
        self.controller = DesktopController(engine,renderer,self.geometry)
        self.engine = engine
        self.paused = False
        self.manual_hidden = False
        self.fullscreen_enabled = False
        self.fullscreen_active = False
        self.click_reaction = True
        self.topmost = True
        self.closed = False
        self.pointer = None
        self.dragged = False
        self.last_ms = None
        self.last_image = None
        self.last_bounds = None
        self.host_visible = None
        self.host.set_topmost(True)
        self._sync()

    @property
    def hidden(self):
        return self.manual_hidden or (self.fullscreen_enabled and self.fullscreen_active)

    @property
    def suspended(self):
        return self.hidden or self.paused or self.pointer is not None

    def _require_open(self):
        if self.closed:
            raise RuntimeError("session closed")

    def _reset_clock(self):
        self.last_ms = None

    def _sync(self):
        if self.hidden:
            if self.host_visible is not False:
                self.host.set_visible(False)
                self.host_visible = False
            return
        image = self.controller.render()
        bounds = self.geometry.bounds
        if image is not self.last_image or bounds != self.last_bounds or self.host_visible is not True:
            self.host.present(image,bounds)
            self.last_image,self.last_bounds = image,bounds
        if self.host_visible is not True:
            self.host.set_visible(True)
            self.host_visible = True

    def tick(self, monotonic_ms):
        self._require_open()
        finite(monotonic_ms)
        if self.last_ms is not None and monotonic_ms < self.last_ms:
            raise ValueError("monotonic clock moved backwards")
        elapsed = 0 if self.last_ms is None else monotonic_ms-self.last_ms
        self.last_ms = monotonic_ms
        if not self.suspended:
            self.controller.advance(elapsed)
        self._sync()
        return self.engine.snapshot()

    def refresh_displays(self):
        self._require_open()
        areas,primary = self.host.displays()
        selected,area = choose_area(areas,self.preferred_monitor,primary)
        if selected != self.selected_monitor or area != self.geometry.area:
            self.cancel_pointer()
            self.selected_monitor = selected
            self.geometry.set_area(area)
            self._reset_clock()
            self._sync()

    def select_monitor(self, monitor):
        self._require_open()
        if not isinstance(monitor,str) or not monitor:
            raise ValueError("invalid monitor identifier")
        old = self.preferred_monitor
        self.preferred_monitor = monitor
        try:
            self.refresh_displays()
        except Exception:
            self.preferred_monitor = old
            raise

    def resize(self, size):
        self._require_open()
        self.geometry.resize(size)
        self.cancel_pointer()
        self._sync()

    def position(self, fraction):
        self._require_open()
        finite(fraction)
        if not 0 <= fraction <= 1:
            raise ValueError("invalid position")
        self.cancel_pointer()
        start = self.geometry.area.x
        self.geometry.drag(start, (self.geometry.right_limit-start)*fraction)
        self._reset_clock()
        self._sync()

    def set_activity(self, activity):
        self._require_open()
        self.engine.set_activity(activity)

    def set_mode(self, mode):
        self._require_open()
        self.engine.set_mode(mode,snap=self.suspended)
        self._reset_clock()
        self._sync()

    def select(self, state):
        self._require_open()
        self.engine.select(state,snap=self.suspended)
        self._reset_clock()
        self._sync()

    def set_paused(self, value):
        self._require_open()
        if self.paused != bool(value):
            self.paused = bool(value)
            self.cancel_pointer()
            self._reset_clock()
            self._sync()

    def set_hidden(self, value):
        self._require_open()
        if self.manual_hidden != bool(value):
            self.manual_hidden = bool(value)
            self.cancel_pointer()
            self._reset_clock()
            self._sync()

    def set_fullscreen_enabled(self, value):
        self._require_open()
        self.fullscreen_enabled = bool(value)
        self._fullscreen_changed()

    def report_fullscreen(self, active):
        self._require_open()
        if self.fullscreen_active != bool(active):
            self.fullscreen_active = bool(active)
            self._fullscreen_changed()

    def _fullscreen_changed(self):
        if self.hidden:
            self.cancel_pointer()
        self._reset_clock()
        self._sync()

    def set_topmost(self, value):
        self._require_open()
        value = bool(value)
        if value != self.topmost:
            self.host.set_topmost(value)
            self.topmost = value

    def set_click_reaction(self, value):
        self._require_open()
        self.click_reaction = bool(value)

    def pointer_down(self, x):
        self._require_open()
        finite(x)
        if self.hidden or self.pointer is not None:
            return False
        self.pointer = (x,self.geometry.left)
        self.dragged = False
        self._reset_clock()
        return True

    def pointer_move(self, x):
        self._require_open()
        finite(x)
        if self.pointer is None:
            return
        origin,start = self.pointer
        delta = x-origin
        if self.dragged or abs(delta) >= 4:
            self.dragged = True
            self.geometry.drag(start,delta)
            self._sync()

    def pointer_up(self, x):
        self._require_open()
        if self.pointer is None:
            return False
        self.pointer_move(x)
        click = not self.dragged and not self.paused and self.click_reaction
        self.cancel_pointer()
        reacted = self.engine.react() if click else False
        self._sync()
        return reacted

    def cancel_pointer(self):
        if self.pointer is not None:
            self.pointer = None
            self.dragged = False
            self._reset_clock()

    def close(self):
        if self.closed:
            return
        self.cancel_pointer()
        self.closed = True
        self.last_image = None
        self.host.close()

"""Logical desktop geometry and portable controller; no OS APIs.

Adapters provide work areas in a consistent logical coordinate space.
Physical-to-logical conversion is monitor-local, not global DPI division.
"""
from dataclasses import dataclass
import math


def finite(*values):
    if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in values):
        raise ValueError("coordinates must be finite numbers")


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    width: float
    height: float

    def __post_init__(self):
        finite(self.x,self.y,self.width,self.height)
        if self.width <= 0 or self.height <= 0:
            raise ValueError("empty work area")
        finite(self.right,self.bottom)

    @property
    def right(self):
        return self.x+self.width

    @property
    def bottom(self):
        return self.y+self.height


def logical_rect(physical, physical_origin, logical_origin, scale_x, scale_y):
    """Convert a physical rect using origins of the SAME display."""
    px,py = physical_origin
    lx,ly = logical_origin
    finite(px,py,lx,ly,scale_x,scale_y)
    if scale_x <= 0 or scale_y <= 0:
        raise ValueError("invalid display scale")
    return Rect(lx+(physical.x-px)/scale_x,ly+(physical.y-py)/scale_y,
                physical.width/scale_x,physical.height/scale_y)


def choose_area(areas, preferred, primary):
    if primary not in areas or not all(isinstance(a,Rect) for a in areas.values()):
        raise ValueError("missing primary or invalid display work area")
    selected = preferred if preferred in areas else primary
    return selected,areas[selected]


class Geometry:
    def __init__(self, area, size=100):
        self.area = area
        self.size = self._size(size)
        self.left = area.x
        self.direction = 1

    @staticmethod
    def _size(size):
        if type(size) is not int or size not in (75,100,125,150):
            raise ValueError("invalid pet size")
        return size

    @property
    def source_scale(self):
        return .75*self.size/100

    @property
    def width(self):
        return 240*self.source_scale

    @property
    def height(self):
        return 176*self.source_scale

    @property
    def right_limit(self):
        return max(self.area.x,self.area.right-self.width)

    @property
    def top(self):
        return self.area.bottom-self.height

    @property
    def bounds(self):
        return Rect(self.left,self.top,self.width,self.height)

    def _clamp(self, left):
        finite(left)
        self.left = max(self.area.x,min(self.right_limit,left))

    def set_area(self, area):
        self.area = area
        self._clamp(self.left)

    def resize(self, size):
        size = self._size(size)
        center = self.left+self.width/2
        self.size = size
        self._clamp(center-self.width/2)

    def drag(self, start_left, dx):
        finite(start_left,dx)
        self._clamp(start_left+dx)

    def step(self, count, stride_source_px):
        if type(count) is not int or not 0 <= count <= 4:
            raise ValueError("invalid stride count for a single capped tick")
        finite(stride_source_px)
        if stride_source_px <= 0:
            raise ValueError("invalid stride")
        distance = stride_source_px*self.source_scale
        if self.right_limit == self.area.x:
            self.left = self.area.x
            return self.direction
        for _ in range(count):
            candidate = self.left+distance*self.direction
            if candidate >= self.right_limit:
                self.left,self.direction = self.right_limit,-1
            elif candidate <= self.area.x:
                self.left,self.direction = self.area.x,1
            else:
                self.left = candidate
        return self.direction


class DesktopController:
    """Coordinates one engine tick, discrete strides and optional raster render.

    The adapter owns actual window positioning, monitor enumeration, DPI mapping,
    pointer events and the dispatcher. No OS state is modified here.
    """
    def __init__(self, engine, renderer, geometry):
        self.engine,self.renderer,self.geometry = engine,renderer,geometry
        self.engine.set_direction(geometry.direction)

    def advance(self, dt_ms, suspended=False):
        tick = self.engine.advance(dt_ms,suspended=suspended)
        if tick.walk_steps:
            direction = self.geometry.step(tick.walk_steps,tick.stride_source_px)
            self.engine.set_direction(direction)
        return self.engine.snapshot(),self.geometry.bounds

    def render(self):
        return self.renderer.render(self.engine.snapshot())

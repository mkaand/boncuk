"""Renderer-neutral reference engine for the validated Boncuk portable v1 package.

Adapters own drawing, screen bounds, clocks and any blending of visible pixels.
The engine owns timing, mode, state, frame selection and stride events.
"""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import random

from boncuk_extended_runtime import validate_extended, frame_index


@dataclass(frozen=True)
class Snapshot:
    mode: str
    state: str
    clip: str
    frame: int
    elapsed_ms: float
    transition_id: int
    transition_elapsed_ms: float
    transition_duration_ms: float
    direction: int


@dataclass(frozen=True)
class Tick:
    snapshot: Snapshot
    walk_steps: int
    stride_source_px: float


class Engine:
    def __init__(self, directory, seed=None):
        root = Path(directory).resolve()
        validate_extended(root)
        self.root = root
        data = json.loads((root / "boncuk-portable.json").read_text(encoding="utf-8"))
        self.sheet_hashes = data["sheet_sha256"]
        self.clips = data["animations"]
        self.states = data["states"]
        self.policy = data["behavior"]
        self.random = random.Random(seed)
        self.mode = "Auto"
        self.last_nonseated = None
        self.activity = "Normal"
        self.direction = 1
        self.state = "Walk"
        self.elapsed = 0.0
        self.walk_index = 0
        self.carry = 0.0
        self.interaction = False
        self.transition_id = 0
        self.transition_elapsed = self.transition_duration = 0.0
        self._enter("Walk", snap=True)

    def _enter(self, state, snap=False):
        previous = self.state
        self.state = state
        self.elapsed = 0.0
        self.walk_index = 0
        self.carry = 0.0
        self.interaction = False
        if self.mode == "Auto" and state != "Seated":
            self.last_nonseated = state
        if self.mode == "Manual":
            self.duration = math.inf
        elif self.mode == "Demo":
            self.duration = self.policy["demo_duration_ms"][state]
        else:
            lo, hi = self.policy["auto_duration_seconds"][state]
            self.duration = self.random.randint(lo, hi) * 1000 * self.policy["activity_multipliers"][state][self.activity]
            cycle = self.policy["auto_cycle_align_ms"].get(state)
            if cycle:
                self.duration = math.ceil(self.duration / cycle) * cycle
        if previous != state:
            self.transition_id += 1
            self.transition_elapsed = 0.0
            config = self.policy["transition"]
            self.transition_duration = 0.0 if snap else (
                config["walk_seated_ms"] if {previous,state} == {"Walk","Seated"} else config["default_ms"])
        elif snap:
            self.transition_elapsed = self.transition_duration = 0.0

    def set_mode(self, mode, snap=False):
        if mode not in ("Auto","Demo"):
            raise ValueError("invalid mode")
        self.mode = mode
        self.last_nonseated = None
        self._enter("Walk", snap)

    def select(self, state, snap=False):
        if state not in self.states:
            raise ValueError("invalid state")
        self.mode = "Manual"
        self._enter(state, snap)

    def set_activity(self, activity):
        if activity not in ("Calm","Normal","Active"):
            raise ValueError("invalid activity")
        # Like Windows, affect future state durations only.
        self.activity = activity

    def set_direction(self, direction):
        if type(direction) is not int or direction not in (-1,1):
            raise ValueError("invalid direction")
        self.direction = direction

    def react(self):
        config = self.policy["click_reaction"]
        if self.mode != config["mode"]:
            return False
        self._enter(config["state"])
        self.interaction = True
        self.duration = config["duration_ms"]
        return True

    def _next(self):
        if self.mode == "Demo":
            order = self.policy["demo_order"]
            return order[(order.index(self.state)+1)%len(order)]
        weights = self.policy["auto_next_weights"][self.state]
        if self.state == "Seated" and self.policy["avoid_repeat_after_seated"]:
            weights = {s:w for s,w in weights.items() if s != self.last_nonseated}
        if len(weights) == 1:
            return next(iter(weights))
        choice = self.random.randrange(sum(weights.values()))
        for state, weight in weights.items():
            if choice < weight:
                return state
            choice -= weight
        raise AssertionError("invalid weights")

    def _exit_if_due(self, boundary=False):
        if self.mode == "Manual" or self.elapsed < self.duration or (self.state == "Walk" and not boundary):
            return False
        self._enter(self._next())
        return True

    def snapshot(self):
        names = self.states[self.state]
        clip = names[0] if len(names) == 1 or self.direction == 1 else names[1]
        if self.state == "Walk":
            index = self.walk_index
        elif self.interaction:
            phase = self.elapsed
            index = 0
            for frame in self.policy["click_reaction"]["frames"]:
                index = frame["index"]
                if phase < frame["duration_ms"]:
                    break
                phase -= frame["duration_ms"]
        else:
            index = frame_index(self.clips[clip], self.elapsed)
        return Snapshot(self.mode,self.state,clip,index,self.elapsed,self.transition_id,
                        self.transition_elapsed,self.transition_duration,self.direction)

    def advance(self, dt_ms, suspended=False):
        """Advance a dispatcher tick; cap at 100 ms like accepted Windows.

        The adapter applies returned stride events individually to its own
        screen bounds, then updates direction. Suspended ticks freeze timing.
        On transition or state exit, surplus time is discarded like Windows.
        """
        if not math.isfinite(dt_ms) or dt_ms < 0:
            raise ValueError("invalid tick")
        dt = min(dt_ms,100.0)
        steps = 0
        if not suspended and dt > 0:
            if self.transition_elapsed < self.transition_duration:
                self.transition_elapsed = min(self.transition_duration,self.transition_elapsed+dt)
            elif self.state == "Walk":
                frames = self.clips[self.states["Walk"][0]]["frames"]
                while dt > 0:
                    remaining = frames[self.walk_index]["duration_ms"] - self.carry
                    part = min(dt,remaining)
                    dt -= part
                    self.carry += part
                    self.elapsed += part
                    boundary = False
                    if self.carry >= frames[self.walk_index]["duration_ms"]:
                        self.carry = 0.0
                        self.walk_index = (self.walk_index+1)%len(frames)
                        steps += 1
                        boundary = self.walk_index == 0
                    if self._exit_if_due(boundary):
                        break
            else:
                self.elapsed += dt
                self._exit_if_due()
        return Tick(self.snapshot(),steps,self.policy["walk_stride_source_px"])

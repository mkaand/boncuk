"""Bounded, atomic local preferences for the X11 source host."""
import json
import os
from pathlib import Path
import stat
import tempfile

DEFAULT = {"size": 100, "activity": "Normal", "paused": False,
           "hidden": False, "topmost": True, "click_reaction": True, "hide_fullscreen": False,
           "saver_enabled": False, "saver_delay_minutes": 5, "saver_keep_awake": False, "saver_lock_on_exit": False}
MAX_BYTES = 4096


def validated(value):
    p = DEFAULT.copy()
    if not isinstance(value, dict):
        return p
    if type(value.get("size")) is int and value["size"] in (75, 100, 125, 150):
        p["size"] = value["size"]
    if value.get("activity") in ("Calm", "Normal", "Active"):
        p["activity"] = value["activity"]
    if type(value.get("saver_delay_minutes")) is int and value["saver_delay_minutes"] in (1, 3, 5, 10, 15, 30):
        p["saver_delay_minutes"] = value["saver_delay_minutes"]
    for key in ("paused", "hidden", "topmost", "click_reaction", "hide_fullscreen", "saver_enabled", "saver_keep_awake", "saver_lock_on_exit"):
        if type(value.get(key)) is bool:
            p[key] = value[key]
    return p


def load(path):
    try:
        path = Path(path)
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
            return DEFAULT.copy()
        with path.open("rb") as f:
            raw = f.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return DEFAULT.copy()
        return validated(json.loads(raw))
    except (OSError, ValueError, TypeError, RecursionError):
        return DEFAULT.copy()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not stat.S_ISDIR(path.parent.lstat().st_mode):
        raise ValueError("Invalid settings directory")
    fd, name = tempfile.mkstemp(prefix=".preferences-", dir=path.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(validated(value), f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def snapshot(session, ambient=None):
    return validated({**(ambient or {}),"size": session.geometry.size, "activity": session.engine.activity,
                      "paused": session.paused, "hidden": session.manual_hidden,
                      "topmost": session.topmost, "click_reaction": session.click_reaction,
                      "hide_fullscreen": session.fullscreen_enabled})


def apply(session, value):
    p = validated(value)
    session.resize(p["size"])
    session.set_activity(p["activity"])
    session.set_topmost(p["topmost"])
    session.set_click_reaction(p["click_reaction"])
    session.set_paused(p["paused"])
    session.set_hidden(p["hidden"])
    session.set_fullscreen_enabled(p["hide_fullscreen"])

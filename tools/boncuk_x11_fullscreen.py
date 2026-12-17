"""Opt-in X11 fullscreen detection via read-only EWMH and geometry tools."""
import os
import re
import shutil
import subprocess


def available():
    return bool(shutil.which("xprop") and shutil.which("xwininfo"))


def covers(window, display, tolerance=2):
    x,y,w,h=window
    sx,sy,sw,sh=display
    return (w>0 and h>0 and sw>0 and sh>0 and x<=sx+tolerance and
            y<=sy+tolerance and x+w>=sx+sw-tolerance and y+h>=sy+sh-tolerance)


def property_id(text):
    m=re.fullmatch(r"_NET_ACTIVE_WINDOW\(WINDOW\): window id # (0x[0-9a-fA-F]+)\s*",text)
    return m.group(1) if m and int(m.group(1),16)>0 else None


def geometry(text):
    fields=[]
    for key in ("Absolute upper-left X","Absolute upper-left Y","Width","Height"):
        m=re.search(r"^\s*"+re.escape(key)+r":\s*(-?\d+)\s*$",text,re.M)
        if not m:
            return None
        fields.append(int(m.group(1)))
    return tuple(fields)


def query(args):
    return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          check=True,timeout=.15,text=True,encoding="ascii",errors="replace",
                          env=dict(os.environ,LC_ALL="C")).stdout[:8192]


def detect(display):
    if not available():
        return False
    try:
        window=property_id(query(["xprop","-root","_NET_ACTIVE_WINDOW"]))
        if not window:
            return False
        state=query(["xprop","-id",window,"_NET_WM_STATE","_NET_WM_PID"])
        if not re.search(r"\b_NET_WM_STATE_FULLSCREEN\b",state):
            return False
        pid=re.search(r"_NET_WM_PID\(CARDINAL\)\s*=\s*(\d+)",state)
        if pid and int(pid.group(1))==os.getpid():
            return False
        rect=geometry(query(["xwininfo","-id",window]))
        return rect is not None and covers(rect,display)
    except (OSError, subprocess.SubprocessError, ValueError):
        return False

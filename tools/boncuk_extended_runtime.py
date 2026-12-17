"""Boncuk's extended portable contract; separate from upstream runtime.json.

The motion sampler follows the Windows alpha.10 coordinate deformation, but
uses straight RGBA source pixels rather than WPF premultiplied conversion.
"""
import hashlib
import json
import math
from pathlib import Path
from PIL import Image

SIZE = (240, 176)
STATES = ("Walk", "Seated", "Loaf", "Sleep", "Stretch", "Belly", "Groom", "Box")
# name: source basename, exact frame durations, playback
EXTRA = {
    "loaf-idle": ("loaf", [4800, 200], "loop"),
    "sleeping-idle": ("sleep", [225]*8, "loop"),
    "stretch": ("stretch", [90]*20, "once-hold-first"),
    "belly": ("belly", [75]*20, "loop"),
    "groom": ("groom", [400,100,550,100,500,100,350,100], "loop"),
    "box": ("box", [4800,200], "loop"),
}
CLIPS = {
    "Walk": ["walk-right", "walk-left"],
    "Seated": ["seated-idle"], "Loaf": ["loaf-idle"],
    "Sleep": ["sleeping-idle"], "Stretch": ["stretch"],
    "Belly": ["belly"], "Groom": ["groom"], "Box": ["box"],
}


def policy():
    # Windows alpha.10 behavior data; adapters still need to implement it.
    return {
        "demo_order": list(STATES),
        "demo_duration_ms": {s: 3600 if s == "Walk" else 4500 for s in STATES},
        "auto_duration_seconds": dict(zip(STATES, [[5,12],[8,18],[12,30],[20,60],[2,3],[4,7],[5,10],[15,35]])),
        "auto_next_weights": {
            "Walk": {"Seated":100},
            "Seated": {"Walk":34,"Loaf":19,"Sleep":15,"Stretch":7,"Belly":7,"Groom":11,"Box":7},
            "Loaf": {"Sleep":55,"Seated":45},
            "Sleep": {"Stretch":60,"Seated":40},
            **{s:{"Seated":100} for s in ("Stretch","Belly","Groom","Box")},
        },
        "activity_multipliers": {
            s: {"Calm": .65 if s == "Walk" else 1 if s in ("Stretch","Belly") else 1.5,
                "Normal": 1,
                "Active": 1.5 if s == "Walk" else 1 if s in ("Stretch","Belly") else .65}
            for s in STATES
        },
        "walk_exit": "cycle-boundary",
        "auto_cycle_align_ms": {"Sleep":1800,"Belly":1500,"Groom":2200},
        "avoid_repeat_after_seated": True,
        "walk_stride_source_px": 2 / .75,
        "click_reaction": {"mode":"Auto","state":"Seated","duration_ms":2400,
                           "frames":[{"index":1,"duration_ms":350},{"index":0,"duration_ms":850},
                                     {"index":1,"duration_ms":200},{"index":0,"duration_ms":1000}]},
        "transition": {"type":"premultiplied-blend","default_ms":180,"walk_seated_ms":300,
                       "advance_behavior_during_transition":False},
    }


def frame_index(clip, elapsed_ms):
    if not math.isfinite(elapsed_ms) or elapsed_ms < 0:
        raise ValueError("invalid elapsed time")
    total = sum(f["duration_ms"] for f in clip["frames"])
    if clip["playback"] == "once-hold-first" and elapsed_ms >= total:
        return 0
    phase = elapsed_ms % total
    for i, frame in enumerate(clip["frames"]):
        if phase < frame["duration_ms"]:
            return i
        phase -= frame["duration_ms"]
    raise AssertionError("unreachable frame boundary")


def motion(source, name):
    if name not in ("stretch","belly") or source.size != SIZE:
        raise ValueError("unsupported motion")
    w,h = SIZE
    original = list(source.getdata())
    def field(cx,cy,wx,wy):
        gx = [math.exp(-((x-cx)/wx)**2) for x in range(w)]
        gy = [math.exp(-((y-cy)/wy)**2) for y in range(h)]
        return [gx[x]*gy[y] for y in range(h) for x in range(w)]
    if name == "stretch":
        g1,g2,g3,g4 = (field(*p) for p in [(155,105,55,52),(80,20,32,30),(125,95,62,43),(80,78,40,38)])
    else:
        g1,g2,g3 = (field(*p) for p in [(83,92,24,30),(128,100,23,25),(114,135,52,30)])
    frames = [source]
    count = len(EXTRA[name][1])
    for i in range(1,count):
        phase = 2*math.pi*i/count
        a,s = (1-math.cos(phase))/2, math.sin(phase)
        dest = []
        for y in range(h):
            ground = max(0,min(1,(172-y)/24))
            for x in range(w):
                n = y*w+x
                if name == "stretch":
                    dx = (4*a*g1[n]+3*s*g2[n])*ground
                    dy = (3*a*g3[n]-2*a*g4[n])*ground
                else:
                    dx = (3*s*g1[n]-3*s*g2[n])*ground
                    dy = (4*s*g1[n]-3*s*g2[n]-2*a*g3[n])*ground
                sx,sy = math.floor(x-dx+.5),math.floor(y-dy+.5)
                dest.append(original[sy*w+sx] if 0<=sx<w and 0<=sy<h else (0,0,0,0))
        frame = Image.new("RGBA", SIZE)
        frame.putdata(dest)
        frames.append(frame)
    return frames


def interleave_midpoints(originals):
    """Insert one alpha-correct midpoint between each approved source pose."""
    if len(originals) != 4 or any(im.size != SIZE or im.mode != "RGBA" for im in originals):
        raise ValueError("invalid pose sources")
    frames = []
    for i, a in enumerate(originals):
        b = originals[(i+1)%4]
        frames.extend((a, Image.blend(a.convert("RGBa"), b.convert("RGBa"), .5).convert("RGBA")))
    return frames


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_extended(output, images):
    root = Path(output)
    core = json.loads((root / "runtime.json").read_text(encoding="utf-8"))
    clips = dict(core["animations"])
    (root / "extensions").mkdir()
    for name,(base,durations,playback) in EXTRA.items():
        frames = motion(images[f"rest/{base}-00.png"],base) if base in ("stretch","belly") else [
            images[f"rest/{base}-{i:02d}.png"] for i in range(4 if base in ("sleep","groom") else len(durations))]
        if base in ("sleep","groom"):
            frames = interleave_midpoints(frames)
        if len(frames) != len(durations):
            raise ValueError("motion frame count mismatch")
        w,h = SIZE
        columns = min(6,len(frames))
        atlas = Image.new("RGBA",(columns*w,((len(frames)+columns-1)//columns)*h))
        records = []
        for i,(frame,duration) in enumerate(zip(frames,durations)):
            x,y = (i%columns)*w,(i//columns)*h
            atlas.paste(frame,(x,y))
            records.append({"rect":[x,y,x+w,y+h],"duration_ms":duration})
        relative = f"extensions/{name}.png"
        atlas.save(root / relative)
        clips[name] = {"path":relative,"frames":records,"playback":playback}
    data = {"schema":"boncuk.portable.v1","canvas_size":list(SIZE),"anchor":core["anchor"],
            "states":CLIPS,"animations":clips,"behavior":policy(),
            "sheet_sha256":{c["path"]:sha256(root / c["path"]) for c in clips.values()}}
    (root / "boncuk-portable.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    validate_extended(root)


def validate_extended(root):
    root = Path(root).resolve()
    data = json.loads((root / "boncuk-portable.json").read_text(encoding="utf-8"))
    core = json.loads((root / "runtime.json").read_text(encoding="utf-8"))
    if data["schema"] != "boncuk.portable.v1" or data["canvas_size"] != list(SIZE) or data["anchor"] != [120,176]:
        raise ValueError("invalid portable geometry")
    if data["states"] != CLIPS or data["behavior"] != policy():
        raise ValueError("invalid portable state or behavior contract")
    clips = data["animations"]
    if set(clips) != {n for names in CLIPS.values() for n in names}:
        raise ValueError("invalid clip inventory")
    expected_hashes = {}
    for name,clip in clips.items():
        if name in EXTRA:
            _,durations,playback = EXTRA[name]
            relative = f"extensions/{name}.png"
        else:
            if clip != core["animations"][name]:
                raise ValueError("core clip changed")
            durations = [4800,200] if name == "seated-idle" else [30]*24
            playback,relative = "loop",f"sheets/{name}.png"
        if clip["path"] != relative or clip["playback"] != playback or [f["duration_ms"] for f in clip["frames"]] != durations:
            raise ValueError("invalid clip timing or path")
        path = (root / relative).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("sheet escapes package or is missing")
        expected_hashes[relative] = sha256(path)
        with Image.open(path) as sheet:
            if sheet.mode != "RGBA" or sheet.getchannel("A").getextrema()[0] != 0:
                raise ValueError("invalid transparency")
            w,h = SIZE
            columns = min(6,len(durations))
            if sheet.size != (columns*w,((len(durations)+columns-1)//columns)*h):
                raise ValueError("invalid atlas size")
            for i,f in enumerate(clip["frames"]):
                x,y = i%columns*w,i//columns*h
                if f["rect"] != [x,y,x+w,y+h]:
                    raise ValueError("invalid frame rectangle")
    if data["sheet_sha256"] != expected_hashes:
        raise ValueError("sheet hash mismatch")
    return len(clips)

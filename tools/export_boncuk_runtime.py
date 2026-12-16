"""Export Boncuk's accepted core clips to the existing DeskLoaf runtime contract.

Only original Boncuk assets are read. No upstream demo art is copied.
"""
import argparse
import base64
import struct
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps
from validate_runtime import validate
from boncuk_extended_runtime import export_extended

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "preview" / "windows"
SIZE = (240, 176)


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def contour_indices(source=SOURCE):
    lines = (source / "walk-contour-mask.txt").read_text(encoding="utf-8").splitlines()
    if len(lines) != 24:
        raise ValueError("invalid contour frame count")
    rows = []
    for line in lines:
        raw = base64.b64decode(line, validate=True)
        if not raw or len(raw) % 2 or len(raw) > 80:
            raise ValueError("invalid contour mask row")
        indices = struct.unpack("<" + "H"*(len(raw)//2), raw)
        if tuple(sorted(set(indices))) != indices:
            raise ValueError("unordered or duplicate contour pixel")
        for index in indices:
            y,x = divmod(index,240)
            if not ((65<=x<=125 and 122<=y<=151) or
                    (145<=x<=201 and 110<=y<=151) or
                    (30<=x<=50 and 100<=y<=130)):
                raise ValueError("contour pixel outside reviewed region")
        rows.append(indices)
    if sum(map(len,rows)) != 707:
        raise ValueError("unexpected contour inventory")
    return rows


def seam_region(x, y):
    return ((65<=x<=125 and 122<=y<=151) or
            (145<=x<=201 and 110<=y<=151) or
            (30<=x<=50 and 100<=y<=130))


def soften_seam_colors(image):
    """Retint dark opaque boundary pixels using a nearby opaque interior donor.
    Read all colors from the unchanged input; never change alpha or ground rows.
    """
    original = image.load()
    corrected = image.copy()
    target = corrected.load()
    width, height = image.size
    inner = bytearray(width*height)
    for y in range(1,height-1):
        for x in range(1,width-1):
            inner[y*width+x] = all(original[x+dx,y+dy][3] == 255
                                  for dy in (-1,0,1) for dx in (-1,0,1))
    for y in range(100,152):
        for x in range(30,202):
            if not seam_region(x,y):
                continue
            rgba = original[x,y]
            if rgba[3] != 255 or rgba[0] >= 145 or inner[y*width+x]:
                continue
            best = None
            best_distance = 17
            for dy in range(-4,5):
                for dx in range(-4,5):
                    distance = dx*dx + dy*dy
                    if not 0 < distance < best_distance or not inner[(y+dy)*width+x+dx]:
                        continue
                    donor = original[x+dx,y+dy]
                    if donor[0] < max(150,rgba[0]+20):
                        continue
                    best_distance, best = distance, donor
            if best is not None:
                target[x,y] = tuple((rgba[i]+2*best[i]+1)//3 for i in range(3))+(255,)
    return corrected


def clean_walk_frame(image, indices):
    corrected = image.copy()
    for index in indices:
        y,x = divmod(index,240)
        if corrected.getpixel((x,y))[3] == 0:
            raise ValueError("contour pixel already transparent")
        corrected.putpixel((x,y),(0,0,0,0))
    return soften_seam_colors(corrected)


def export(output, source=SOURCE, extended=False):
    source, output = Path(source), Path(output)
    if output.exists():
        raise ValueError("choose a fresh output directory")
    manifest = json.loads((source / "asset-manifest.json").read_text(encoding="utf-8"))
    if (manifest["width"], manifest["height"]) != SIZE or manifest["walkFrameMs"] != 30 or manifest["walkDistanceDIP"] != 2:
        raise ValueError("accepted gait metadata mismatch")
    expected = {f"frames/{i:02d}.png" for i in range(24)}
    expected |= {f"rest/{name}-{i:02d}.png" for name, count in
                 [("seated",2),("loaf",2),("sleep",4),("stretch",1),("belly",1),("groom",4),("box",2)]
                 for i in range(count)}
    hashes = manifest["gitBlobSha1"]
    if set(hashes) != expected:
        raise ValueError("unexpected source asset inventory")
    images = {}
    for name in sorted(expected):
        path = source / name
        if git_blob(path.read_bytes()) != hashes[name]:
            raise ValueError(f"asset hash mismatch: {name}")
        with Image.open(path) as image:
            if image.size != SIZE:
                raise ValueError(f"canvas mismatch: {name}")
            rgba = image.convert("RGBA")
            if rgba.getchannel("A").getextrema()[0] != 0:
                raise ValueError(f"missing transparency: {name}")
            images[name] = rgba
    mask = contour_indices(source)
    for i, indices in enumerate(mask):
        key = f"frames/{i:02d}.png"
        images[key] = clean_walk_frame(images[key], indices)
    output.mkdir(parents=True, exist_ok=False)
    (output / "sheets").mkdir()
    animations = {}

    def sheet(name, frames, durations):
        columns = min(6, len(frames))
        rows = (len(frames) + columns - 1) // columns
        w, h = SIZE
        atlas = Image.new("RGBA", (w * columns, h * rows))
        records = []
        for i, (frame, duration) in enumerate(zip(frames, durations)):
            x, y = i % columns * w, i // columns * h
            atlas.paste(frame, (x, y))
            records.append({"rect": [x, y, x+w, y+h], "duration_ms": duration})
        relative = f"sheets/{name}.png"
        atlas.save(output / relative)
        animations[name] = {"path": relative, "frames": records, "playback": "loop"}
    right = [images[f"frames/{i:02d}.png"] for i in range(24)]
    sheet("walk-right", right, [30]*24)
    sheet("walk-left", [ImageOps.mirror(frame) for frame in right], [30]*24)
    sheet("seated-idle", [images["rest/seated-00.png"], images["rest/seated-01.png"]], [4800,200])
    # Window-bottom anchor follows Windows canvas placement; cross-platform
    # on-screen registration and visual sizing still require acceptance.
    write_json(output / "runtime.json", {"canvas_size": list(SIZE), "anchor": [120,176], "animations": animations})
    # Core-only profile: unsupported sleep/yawn choices disabled. The Windows
    # scheduler is not yet shared and its exact random sequence is not promised.
    write_json(output / "behavior.json", {
        "seatedSeconds": [8,18], "sleepSeconds": [20,60],
        "stretchAfterWakeChance": 0, "yawnCooldownSeconds": 240,
        "walkCycles": [7,17], "walkSourcePixelsPerSecond": 2 / 0.75 / 0.03,
        "walkWeight": 100, "sleepWeight": 0, "yawnWeight": 0
    })
    write_json(output / "boncuk-provenance.json", {
        "character": "boncuk", "accepted_source": "v0.1.0-alpha.10",
        "scope": "DeskLoaf core compatibility only",
        "sourceGitBlobSha1": hashes,
        "walkContourMaskSha256": hashlib.sha256((source / "walk-contour-mask.txt").read_bytes()).hexdigest(),
        "walkContourRemovedPixels": 707,
        "walkSeamColorMethod": "opaque-edge-nearest-interior-two-thirds-v1",
        "exportedClips": sorted(animations),
        "pending": ["sleep/loaf transition sets", "stretch", "belly", "groom", "box", "shared native loaders"]
    })
    if validate(output) != 3:
        raise ValueError("core runtime validation failed")
    if extended:
        export_extended(output, images)
        provenance = json.loads((output / "boncuk-provenance.json").read_text())
        provenance["scope"] = "DeskLoaf core plus Boncuk portable v1 extension"
        provenance["pending"] = ["native platform loaders", "anatomical transitions", "physical cross-platform acceptance"]
        write_json(output / "boncuk-provenance.json", provenance)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--extended", action="store_true", help="include Boncuk portable v1 extensions")
    args = parser.parse_args()
    print(f"PASS: {export(args.output, extended=args.extended)}")

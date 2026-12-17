"""Create a portable-v1 example ZIP with neutral placeholder art, not photos.

The example is valid but deliberately static. Replace all atlas cells with
original artwork before using it as a real animated character.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

from PIL import Image, ImageDraw
from boncuk_pet_package import clip_contract, core_policy, validate_package
from boncuk_extended_runtime import SIZE, CLIPS, policy


def write_package(art, output):
    clips = clip_contract()
    paths = [c["path"] for c in clips.values()]
    geom = {"canvas_size": list(SIZE), "anchor": [120, 176]}
    core = {**geom, "animations": {n: clips[n] for n in
            ("walk-right", "walk-left", "seated-idle")}}
    files = {p: (art / p).read_bytes() for p in paths}
    portable = {"schema": "boncuk.portable.v1", **geom,
                "states": CLIPS, "animations": clips, "behavior": policy(),
                "sheet_sha256": {p: hashlib.sha256(files[p]).hexdigest() for p in paths}}
    for name, value in (("runtime.json", core), ("behavior.json", core_policy()),
                        ("boncuk-portable.json", portable)):
        files[name] = (json.dumps(value, indent=2) + "\n").encode("utf-8")
    output = Path(output)
    if output.exists():
        raise ValueError("choose a new output ZIP")
    try:
        with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED) as archive:
            for name, data in sorted(files.items()):
                archive.writestr(name, data)
        validate_package(output)
    except Exception:
        output.unlink(missing_ok=True)
        raise
    return output


def example(output):
    with tempfile.TemporaryDirectory() as directory:
        art = Path(directory)
        for name, clip in clip_contract().items():
            count = len(clip["frames"])
            columns = min(6, count)
            atlas = Image.new("RGBA", (columns*SIZE[0], ((count+columns-1)//columns)*SIZE[1]))
            for frame in clip["frames"]:
                x, y, _, _ = frame["rect"]
                # Original geometric placeholder, not a likeness of Boncuk or Yoko.
                im = Image.new("RGBA", SIZE)
                d = ImageDraw.Draw(im)
                color = (115, 125, 150, 255)
                d.rounded_rectangle((70, 105, 169, 175), radius=20, fill=color)
                d.polygon([(73, 110), (73, 76), (104, 101), (135, 101),
                           (166, 76), (166, 110)], fill=color)
                d.rectangle((92, 123, 100, 131), fill=(25, 30, 45, 255))
                d.rectangle((139, 123, 147, 131), fill=(25, 30, 45, 255))
                atlas.paste(im, (x, y))
            path = art / clip["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            atlas.save(path)
        return write_package(art, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--art", type=Path, help="folder containing the nine edited PNG atlases")
    args = parser.parse_args()
    print(write_package(args.art, args.output) if args.art else example(args.output))

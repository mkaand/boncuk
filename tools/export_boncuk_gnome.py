"""Build a GNOME 46 extension from verified Boncuk shared runtime artwork."""
import argparse
import json
import shutil
from pathlib import Path
from PIL import Image
from export_boncuk_runtime import export, ROOT
from boncuk_extended_runtime import validate_extended

def package(runtime, output):
    runtime, output = Path(runtime), Path(output)
    validate_extended(runtime)
    if output.exists():
        raise ValueError("choose new output")
    shutil.copytree(ROOT / "preview/linux/gnome", output)
    shutil.copyfile(ROOT / "docs/images/boncuk-photo.jpg", output / "boncuk-photo.jpg")
    (output / "frames").mkdir()
    (output / "contract").mkdir()
    for name in ("runtime.json", "behavior.json", "boncuk-portable.json"):
        shutil.copyfile(runtime / name, output / "contract" / name)
    data = json.loads((runtime / "boncuk-portable.json").read_text())
    manifest = {k:data[k] for k in ("schema","canvas_size","anchor","states","behavior")}
    clips = {}
    for name, clip in data["animations"].items():
        frames = []
        with Image.open(runtime / clip["path"]) as atlas:
            for i, frame in enumerate(clip["frames"]):
                file = f"frames/{name}-{i:02d}.png"
                atlas.crop(frame["rect"]).convert("RGBA").save(output / file)
                frames.append({"file":file,"duration_ms":frame["duration_ms"]})
        clips[name] = {"frames":frames,"playback":clip["playback"]}
    manifest["animations"] = clips
    (output/"frames.json").write_text(json.dumps(manifest,indent=2)+"\n")
    for name in ("LICENSE","LICENSE-ASSETS.md","VERSION"):
        shutil.copyfile(ROOT/name,output/name)
    shutil.copyfile(ROOT/"docs/LINUX_GNOME_PREVIEW.md",output/"README.md")
    return output

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    print(package(args.runtime,args.output))


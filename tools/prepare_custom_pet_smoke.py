"""Build a synthetic test-only custom character library from an exported runtime."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import zipfile

from PIL import Image
from boncuk_pet_store import PetLibrary

def main(runtime, root):
    with tempfile.TemporaryDirectory() as directory:
        archive = Path(directory) / "custom.zip"
        side = json.loads((runtime / "boncuk-portable.json").read_text(encoding="utf-8"))
        key = "sheets/walk-right.png"
        image = Path(directory) / "changed.png"
        with Image.open(runtime / key) as im:
            im.putpixel((0, 0), (255, 1, 230, 255))
            im.save(image)
        side["sheet_sha256"][key] = hashlib.sha256(image.read_bytes()).hexdigest()
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for file in runtime.rglob("*"):
                if not file.is_file():
                    continue
                name = file.relative_to(runtime).as_posix()
                if name == key:
                    z.write(image, name)
                elif name == "boncuk-portable.json":
                    z.writestr(name, json.dumps(side))
                else:
                    z.write(file, name)
        library = PetLibrary(root)
        identity = library.install(archive)
        library.select(identity)
        print(identity)

if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

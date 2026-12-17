"""Generate test-only portable archives for WPF native validation."""
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile
from PIL import Image

root, output = map(Path, sys.argv[1:])
output.mkdir()
files = {p.relative_to(root).as_posix(): p.read_bytes()
         for p in root.rglob("*") if p.is_file()}
key = "sheets/walk-right.png"
with Image.open(io.BytesIO(files[key])) as im:
    im.putpixel((0, 0), (255, 1, 230, 255))
    image = io.BytesIO()
    im.save(image, format="PNG")
files[key] = image.getvalue()
side = json.loads(files["boncuk-portable.json"])
side["sheet_sha256"][key] = hashlib.sha256(files[key]).hexdigest()
files["boncuk-portable.json"] = json.dumps(side).encode()
for variant in ("valid", "traversal", "tampered", "missing"):
    with zipfile.ZipFile(output / (variant + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            if variant == "missing" and name == key:
                continue
            if variant == "tampered" and name == key:
                data += b"tamper"
            z.writestr(name, data)
        if variant == "traversal":
            z.writestr("../evil.png", b"invalid")

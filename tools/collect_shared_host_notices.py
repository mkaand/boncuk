"""Collect installed dependency metadata and packaged license notices for audit."""
import importlib.metadata as md
import json
from pathlib import Path
import shutil
import sys


def collect(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    inventory = []
    for name in ("Pillow", "PySide6-Essentials", "shiboken6", "PyInstaller"):
        dist = md.distribution(name)
        dest = output / name
        dest.mkdir()
        notices = []
        for entry in dist.files or ():
            lower = str(entry).lower()
            if not any(word in lower for word in ("license", "licence", "copying", "notice", "copyright")):
                continue
            source = Path(dist.locate_file(entry))
            if not source.is_file() or source.suffix.lower() in (".py", ".pyc", ".dll", ".pyd", ".so", ".exe", ".h", ".cpp"):
                continue
            relative = str(entry).replace("\\","/")
            if relative.startswith("/") or ".." in relative.split("/"):
                continue
            target = dest / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source,target)
            notices.append(relative)
        metadata = dist.read_text("METADATA")
        if metadata:
            (dest / "METADATA.txt").write_text(metadata,encoding="utf-8")
        inventory.append({"distribution":name,"version":dist.version,"notices":sorted(notices)})
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if python_license.is_file():
        shutil.copyfile(python_license,output / "CPython-LICENSE.txt")
    inventory.append({"distribution":"CPython","version":sys.version,"license_found":python_license.is_file()})
    (output / "inventory.json").write_text(json.dumps(inventory,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    collect(sys.argv[1])

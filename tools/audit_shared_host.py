"""Inventory actual bundled binaries. This is not a license clearance tool."""
import hashlib
import json
from pathlib import Path
import sys


def family(relative):
    name = relative.name.lower()
    parts = [p.lower() for p in relative.parts]
    if name.startswith(("api-ms-win-","vcruntime","msvcp")) or name == "ucrtbase.dll":
        return "Microsoft runtime"
    if name.startswith(("libcrypto","libssl")):
        return "OpenSSL"
    if name == "opengl32sw.dll":
        return "Qt software OpenGL / exact upstream mapping pending"
    if "pyside6" in parts:
        return "Qt / PySide6"
    if "shiboken6" in parts:
        return "Shiboken6"
    if "pil" in parts:
        return "Pillow / bundled codecs"
    if name == "boncukshared.exe":
        return "Boncuk / PyInstaller"
    if name.startswith("python") or name.endswith(".pyd"):
        return "CPython / extension provenance pending"
    return "Unclassified"


def audit(bundle, output):
    bundle = Path(bundle).resolve()
    inventory = []
    for p in sorted(bundle.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".dll",".pyd",".exe"):
            continue
        rel = p.relative_to(bundle)
        inventory.append({"path":rel.as_posix(),"family":family(rel),
                          "bytes":p.stat().st_size,
                          "sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
    if not inventory or not any(p["path"] == "BoncukShared.exe" for p in inventory):
        raise ValueError("missing frozen executable inventory")
    report = {"status":"REDISTRIBUTION_BLOCKED","binary_count":len(inventory),
              "classification":"preliminary filename-based; not verified source provenance",
              "open_gates":["exact corresponding source and build materials",
                            "GPL/LGPL texts and prominent notice",
                            "relink/replace instructions and test",
                            "third-party Qt/Pillow codec and OpenSSL notices",
                            "Microsoft runtime redistribution rights",
                            "security review of pinned dependency versions"],
              "binaries":inventory}
    Path(output).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    audit(sys.argv[1],sys.argv[2])

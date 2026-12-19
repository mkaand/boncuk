"""Assemble release assets from the same six-job CI run, never rebuild binaries."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

from build_custom_cat_template import example
from boncuk_pet_package import validate_package
from build_boncuk_gnome_deb import verify_deb


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_zip(path):
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "corrupt ZIP: " + str(path))
        names = archive.namelist()
        require(len(names) == len(set(names)), "duplicate archive paths")
        require(not any("yoko" in n.lower() or "deskloaf-desktop.png" in n.lower()
                        or "alex-pixel-art.jpg" in n.lower() for n in names),
                "restricted inherited artwork found")
        return names


def pack(folder, target):
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(folder.rglob("*")):
            if p.is_file():
                archive.write(p, p.relative_to(folder).as_posix())
    verify_zip(target)


def assemble(artifacts, out, version, commit, run):
    out.mkdir()
    prefix = "Boncuk-" + version
    win = artifacts / (prefix + "-Windows-preview")
    x11 = artifacts / "Boncuk-Linux-X11-source-preview"
    gnome = artifacts / "Boncuk-Linux-GNOME46-preview"
    mac = artifacts / "Boncuk-macOS-universal-preview"
    require(all(p.is_dir() for p in (win,x11,gnome,mac)), "missing platform artifact")
    info = json.loads((win/"build-info.json").read_text(encoding="utf-8-sig"))
    require(info["sourceCommit"] == commit and str(info["runId"]) == run and
            info["version"] == version and info["authenticode"] == "NotSigned" and
            info["sha256"] == digest(win/"Boncuk.exe"), "Windows provenance mismatch")
    require((win/"Boncuk.exe").read_bytes()[:2] == b"MZ", "missing Windows executable")
    require((x11/"VERSION").read_text().strip() == version and
            (mac/"VERSION").read_text().strip() == version, "version mismatch")
    mac_info = dict(line.split("=",1) for line in (mac/"build-info.txt").read_text().splitlines())
    require(mac_info["sourceCommit"] == commit and mac_info["runId"] == run, "macOS provenance mismatch")
    mac_zip = mac/(prefix+"-macOS-universal-preview.zip")
    require(digest(mac_zip) == (mac/"SHA256SUMS.txt").read_text().split()[0], "macOS hash mismatch")
    mac_names = verify_zip(mac_zip)
    require("Boncuk.app/Contents/MacOS/Boncuk" in mac_names, "missing macOS binary")
    gnome_zip = gnome/"Boncuk-GNOME46.zip"
    with zipfile.ZipFile(gnome_zip) as archive:
        require(archive.read("VERSION").decode().strip() == version, "GNOME version mismatch")
    verify_zip(gnome_zip)
    gnome_deb = gnome/"Boncuk-GNOME46.deb"
    verify_deb(gnome_deb, gnome_zip, version)
    subprocess.run(["bash", str(gnome/"Boncuk-GNOME46.run"), "--check-only"], check=True)
    pack(win, out/(prefix+"-Windows-x64.zip"))
    portable=out/(prefix+"-Windows-x64.exe")
    shutil.copyfile(win/"Boncuk.exe",portable)
    require(digest(portable)==info["sha256"],"Portable EXE differs from verified build")
    pack(x11, out/(prefix+"-Linux-X11-source.zip"))
    shutil.copyfile(gnome_zip, out/(prefix+"-Linux-GNOME46.zip"))
    shutil.copyfile(gnome/"Boncuk-GNOME46.run", out/(prefix+"-Linux-GNOME46.run"))
    shutil.copyfile(gnome_deb, out/(prefix+"-Linux-GNOME46.deb"))
    shutil.copyfile(mac_zip, out/(prefix+"-macOS-universal.zip"))
    template = out/"Boncuk-Custom-Cat-Template.zip"
    example(template)
    validate_package(template)
    # Verify the source archive GitHub generates via git archive semantics.
    source = subprocess.check_output(["git","archive","--format=tar",commit])
    import io
    import tarfile
    with tarfile.open(fileobj=io.BytesIO(source)) as tar:
        names = tar.getnames()
        require(not any("characters/yoko" in n.lower() or "app/characters/yoko.json" in n.lower()
                        or "deskloaf-desktop.png" in n.lower() or "alex-pixel-art.jpg" in n.lower()
                        for n in names), "restricted source archive paths")
    (out/"release-build-info.json").write_text(json.dumps({
        "version": version, "sourceCommit": commit, "runId": run,
        "windowsAuthenticode": "NotSigned", "macOS": "ad-hoc; not notarized",
        "scope": "unsigned development release; all hosts share custom import; physical UI acceptance pending",
        "assets": {p.name: digest(p) for p in sorted(out.iterdir())}
    }, indent=2)+"\n")
    (out/"SHA256SUMS.txt").write_text("".join(
        f"{digest(p)}  {p.name}\n" for p in sorted(out.iterdir())))
    require(len(list(out.iterdir())) == 10, "unexpected release asset inventory")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("version")
    parser.add_argument("commit")
    parser.add_argument("run")
    args = parser.parse_args()
    assemble(args.artifacts,args.output,args.version,args.commit,args.run)

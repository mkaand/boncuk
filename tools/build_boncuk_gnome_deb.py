"""Build a root-owned Debian package from the validated GNOME 46 ZIP.

No maintainer scripts, user-home writes, auto-enable, or privileged runtime.
The graphical launcher runs only as the current desktop user.
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile
import tarfile
import zipfile

UUID = "boncuk@mkaand.github.io"
LAUNCHER = Path(__file__).with_name("boncuk_gnome_deb_launcher.py")
DESKTOP = """[Desktop Entry]
Type=Application
Name=Boncuk (GNOME 46)
Comment=Start Boncuk desktop companion
Exec=/usr/bin/boncuk-gnome46
TryExec=/usr/bin/boncuk-gnome46
Icon=boncuk-gnome46
Terminal=false
Categories=Utility;
StartupNotify=false
"""


def build(package, output, version):
    package, output = Path(package), Path(output)
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("invalid package version")
    with zipfile.ZipFile(package) as archive, tempfile.TemporaryDirectory() as tmp:
        if archive.testzip() is not None:
            raise ValueError("corrupt extension ZIP")
        metadata = json.loads(archive.read("metadata.json"))
        if metadata.get("uuid") != UUID or metadata.get("shell-version") != ["46"]:
            raise ValueError("unexpected extension")
        if archive.read("VERSION").decode().strip() != version:
            raise ValueError("extension version mismatch")
        if not {"metadata.json", "VERSION", "extension.js", "icon.svg", "LICENSE", "LICENSE-ASSETS.md"} <= set(archive.namelist()):
            raise ValueError("missing package files")
        root = Path(tmp) / "pkg"
        target = root / "usr/share/gnome-shell/extensions" / UUID
        target.mkdir(parents=True)
        seen = set()
        for entry in archive.infolist():
            name = PurePosixPath(entry.filename)
            mode = (entry.external_attr >> 16) & 0o170000
            if (name.is_absolute() or ".." in name.parts or "\\" in entry.filename
                    or name in seen or mode not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError("unsafe or duplicate ZIP path")
            seen.add(name)
            destination = target.joinpath(*name.parts)
            if entry.is_dir():
                destination.mkdir(parents=True, exist_ok=True)
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(archive.read(entry))
                destination.chmod(0o644)
        def install(path, content, mode=0o644):
            dest = root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content)
            dest.chmod(mode)
        install("usr/bin/boncuk-gnome46", LAUNCHER.read_bytes(), 0o755)
        # Distinct desktop ID avoids the per-user .run launcher's precedence.
        install("usr/share/applications/boncuk-gnome46-system.desktop", DESKTOP.encode())
        install("usr/share/icons/hicolor/scalable/apps/boncuk-gnome46.svg", (target / "icon.svg").read_bytes())
        install("usr/share/doc/boncuk-gnome46/copyright", (target / "LICENSE").read_bytes())
        control = f"""Package: boncuk-gnome46
Version: {version}
Section: utils
Priority: optional
Architecture: all
Maintainer: Kaan Dogan <21102029+mkaand@users.noreply.github.com>
Depends: gnome-shell (>= 46), gnome-shell (<< 47), python3, zenity
Homepage: https://github.com/mkaand/boncuk
Description: Offline animated desktop cat for GNOME Shell 46
 Boncuk is an experimental desktop companion with a menu launcher.
"""
        install("DEBIAN/control", control.encode())
        subprocess.run(["dpkg-deb", "--root-owner-group", "--build", str(root), str(output)], check=True)
    return output


def verify_deb(deb, package, version):
    """Check that the DEB payload exactly matches the audited extension ZIP."""
    deb, package = Path(deb), Path(package)
    for field, expected in (("Package", "boncuk-gnome46"), ("Version", version), ("Architecture", "all")):
        actual = subprocess.check_output(["dpkg-deb", "-f", str(deb), field], text=True).strip()
        if actual != expected:
            raise ValueError("DEB field mismatch: " + field)
    # The archive is created as root-owned data, with no setuid/setgid bits.
    with subprocess.Popen(["dpkg-deb", "--fsys-tarfile", str(deb)], stdout=subprocess.PIPE) as process:
        with tarfile.open(fileobj=process.stdout, mode="r|") as members:
            for member in members:
                if member.uid != 0 or member.gid != 0 or member.mode & 0o6000 or not (member.isfile() or member.isdir()):
                    raise ValueError("unexpected DEB file ownership/type/mode")
        if process.wait():
            raise ValueError("could not inspect DEB data archive")
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(package) as archive:
        root = Path(tmp) / "data"
        control = Path(tmp) / "control"
        subprocess.run(["dpkg-deb", "-x", str(deb), str(root)], check=True)
        subprocess.run(["dpkg-deb", "-e", str(deb), str(control)], check=True)
        if {p.name for p in control.iterdir()} != {"control"}:
            raise ValueError("unexpected DEB maintainer scripts")
        extension = root / "usr/share/gnome-shell/extensions" / UUID
        expected = {item.filename for item in archive.infolist() if not item.is_dir()}
        if {p.relative_to(extension).as_posix() for p in extension.rglob("*") if p.is_file()} != expected:
            raise ValueError("DEB extension inventory mismatch")
        for name in expected:
            if (extension / name).read_bytes() != archive.read(name):
                raise ValueError("DEB extension payload mismatch: " + name)
        launcher = root / "usr/bin/boncuk-gnome46"
        if launcher.read_bytes() != LAUNCHER.read_bytes() or not launcher.stat().st_mode & stat.S_IXUSR:
            raise ValueError("DEB launcher mismatch")
        entry = root / "usr/share/applications/boncuk-gnome46-system.desktop"
        if entry.read_text() != DESKTOP:
            raise ValueError("DEB desktop entry mismatch")
        icon = root / "usr/share/icons/hicolor/scalable/apps/boncuk-gnome46.svg"
        if icon.read_bytes() != archive.read("icon.svg"):
            raise ValueError("DEB icon mismatch")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("package", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("version")
    a = p.parse_args()
    print(build(a.package, a.output, a.version))
    verify_deb(a.output, a.package, a.version)

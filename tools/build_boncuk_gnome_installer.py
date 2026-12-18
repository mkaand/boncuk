"""Wrap an existing CI extension ZIP in a local, explicit installer.

No internet, sudo, shell restart, version-validation bypass or auto-enable.
Registers a per-user application menu launcher after successful extension install.
"""
import argparse
import base64
import hashlib
import json
import zipfile
from pathlib import Path

def build(package, output):
    package, output = Path(package), Path(output)
    with zipfile.ZipFile(package) as archive:
        if archive.testzip() is not None:
            raise ValueError("corrupt package")
        metadata = json.loads(archive.read("metadata.json"))
        if metadata["uuid"] != "boncuk@mkaand.github.io" or metadata["shell-version"] != ["46"]:
            raise ValueError("unexpected extension")
    raw = package.read_bytes()
    encoded = base64.b64encode(raw).decode("ascii")
    digest = hashlib.sha256(raw).hexdigest()
    script = """#!/usr/bin/env bash
set -euo pipefail
if [[ $# -gt 1 || ( $# -eq 1 && "${1:-}" != --check-only ) ]]; then
  echo "Usage: bash Boncuk-GNOME46.run [--check-only]" >&2; exit 2
fi
umask 077
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
package="$tmp/Boncuk-GNOME46.zip"
base64 -d > "$package" <<'BONCUK_PAYLOAD'
""" + encoded + """
BONCUK_PAYLOAD
printf '%s  %s\\n' '""" + digest + """' "$package" | sha256sum -c -
if [[ "${1:-}" == --check-only ]]; then
  echo 'PASS: embedded package integrity; no installation performed.'
  exit 0
fi
if ! command -v gnome-shell >/dev/null || ! command -v gnome-extensions >/dev/null; then
  echo 'GNOME Shell and gnome-extensions are required.' >&2; exit 1
fi
version="$(gnome-shell --version)"
if [[ ! "$version" =~ ^GNOME\\ Shell\\ 46([.]|$) ]]; then
  echo "Unsupported version: $version (GNOME 46 required)" >&2; exit 1
fi
if [[ "$(id -u)" == 0 ]]; then echo 'Do not run as root.' >&2; exit 1; fi
gnome-extensions install --force "$package"
# XDG_DATA_HOME is user-owned; use a desktop entry with no shell command or
# user-supplied Exec argument. Preserve an existing extension enabled state.
data_home="${XDG_DATA_HOME:-$HOME/.local/share}"
if [[ "$data_home" != /* ]]; then
  echo 'Boncuk installed, but XDG_DATA_HOME must be absolute to register the launcher.' >&2; exit 1
fi
icon="$data_home/gnome-shell/extensions/boncuk@mkaand.github.io/icon.svg"
if [[ ! -f "$icon" ]]; then
  echo 'Boncuk installed, but installed icon was not found; launcher not registered.' >&2; exit 1
fi
mkdir -p -- "$data_home/applications" "$data_home/icons/hicolor/scalable/apps"
install -m 0644 -- "$icon" "$data_home/icons/hicolor/scalable/apps/boncuk-gnome46.svg"
cat > "$tmp/boncuk-gnome46.desktop" <<'BONCUK_DESKTOP'
[Desktop Entry]
Type=Application
Name=Boncuk
Comment=Start Boncuk desktop companion (GNOME 46)
Exec=gnome-extensions enable boncuk@mkaand.github.io
TryExec=gnome-extensions
Icon=boncuk-gnome46
Terminal=false
Categories=Utility;
StartupNotify=false
BONCUK_DESKTOP
install -m 0644 -- "$tmp/boncuk-gnome46.desktop" "$data_home/applications/boncuk-gnome46.desktop"
echo 'Boncuk installed. Save work and log out/in when convenient to load the new code.'
echo 'Existing enabled state is not changed by this script. Open Boncuk from the application menu, or enable it in Extensions.'
"""
    output.write_text(script, encoding="utf-8")
    return output

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    print(build(args.package,args.output))

"""Wrap an existing CI extension ZIP in a local, explicit installer.

No internet, sudo, shell restart, version-validation bypass or auto-enable.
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
echo 'Boncuk installed. Save work and log out/in when convenient to load the new code.'
echo 'Existing enabled state is not changed by this script. If needed, enable Boncuk in Extensions.'
"""
    output.write_text(script, encoding="utf-8")
    return output

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    print(build(args.package,args.output))

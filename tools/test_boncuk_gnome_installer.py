"""Offline installer tests; no live GNOME, no host configuration changes."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from build_boncuk_gnome_installer import build


class GnomeInstallerTests(unittest.TestCase):
    def test_launcher_and_enabled_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home, data, bin_dir = root / "home", root / "data with spaces", root / "bin"
            for d in (home, data, bin_dir):
                d.mkdir()
            package = root / "extension.zip"
            icon = "<svg xmlns=\"http://www.w3.org/2000/svg\"/>"
            with zipfile.ZipFile(package, "w") as z:
                z.writestr("metadata.json", json.dumps({"uuid": "boncuk@mkaand.github.io", "shell-version": ["46"]}))
                z.writestr("icon.svg", icon)
            run = build(package, root / "install.run")
            for name, body in {
                "gnome-shell": "echo 'GNOME Shell 46.0'",
                "id": "echo 1000",
                "gnome-extensions": '''
printf '%s\\n' "$@" > "$XDG_DATA_HOME/calls"
[[ "$1" == install && "$2" == --force && $# == 3 ]] || exit 1
dir="$XDG_DATA_HOME/gnome-shell/extensions/boncuk@mkaand.github.io"
mkdir -p "$dir"
unzip -p "$3" icon.svg > "$dir/icon.svg"
''',
            }.items():
                f = bin_dir / name
                f.write_text("#!/bin/bash\nset -euo pipefail\n" + body + "\n")
                f.chmod(0o755)
            env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(data),
                       PATH=str(bin_dir) + os.pathsep + os.environ["PATH"])
            subprocess.run(["bash", str(run), "--check-only"], env=env, check=True, capture_output=True)
            self.assertEqual(list(data.iterdir()), [])
            subprocess.run(["bash", str(run)], env=env, check=True, capture_output=True)
            entry = data / "applications/boncuk-gnome46.desktop"
            self.assertIn("Exec=gnome-extensions enable boncuk@mkaand.github.io\n", entry.read_text())
            self.assertIn("TryExec=gnome-extensions\n", entry.read_text())
            self.assertEqual((data / "icons/hicolor/scalable/apps/boncuk-gnome46.svg").read_text(), icon)
            calls = (data / "calls").read_text().splitlines()
            self.assertEqual(calls[:2], ["install", "--force"])
            self.assertEqual(len(calls), 3)
            if shutil.which("desktop-file-validate"):
                subprocess.run(["desktop-file-validate", str(entry)], check=True, capture_output=True)
            # Upgrade may refresh its own launcher, never a third-party application.
            other = entry.parent / "Other.desktop"
            other.write_text("untouched")
            subprocess.run(["bash", str(run)], env=env, check=True, capture_output=True)
            self.assertEqual(other.read_text(), "untouched")


if __name__ == "__main__":
    unittest.main()

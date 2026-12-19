"""Offline package and launch/migration tests; never install on the host."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import zipfile

from build_boncuk_gnome_deb import build, verify_deb
from boncuk_gnome_deb_launcher import launch, UUID, LEGACY_ENTRY, DESKTOP


class GnomeDebTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("dpkg-deb"), "dpkg-deb required")
    def test_package_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "extension.zip"
            files = {"metadata.json": json.dumps({"uuid": UUID, "shell-version": ["46"]}),
                     "VERSION": "0.8.1\n", "extension.js": "fake extension",
                     "icon.svg": "<svg/>", "LICENSE": "test license",
                     "LICENSE-ASSETS.md": "test assets", "frames/walk.png": "test frame"}
            with zipfile.ZipFile(package, "w") as z:
                for name, data in files.items():
                    z.writestr(name, data)
            deb = build(package, root / "Boncuk.deb", "0.8.1")
            verify_deb(deb, package, "0.8.1")
            with self.assertRaises(ValueError):
                verify_deb(deb, package, "0.8.0")
            with zipfile.ZipFile(package, "a") as z:
                z.writestr("../escape", "not allowed")
            with self.assertRaises(ValueError):
                build(package, root / "unsafe.deb", "0.8.1")

    def test_launcher_and_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, system = root / "user data", root / "system"
            data.mkdir(); system.mkdir()
            meta = json.dumps({"uuid": UUID})
            (system / "metadata.json").write_text(meta)
            calls, dialogs = [], []
            detected_path = system
            approve = True
            def run(*args):
                calls.append(args)
                stdout = ""
                if args == ("gnome-shell", "--version"):
                    stdout = "GNOME Shell 46.0"
                elif args == ("gnome-extensions", "info", UUID):
                    stdout = "  Path: " + str(detected_path) + "\n"
                elif args == ("gnome-extensions", "list", "--enabled"):
                    stdout = UUID + "\n"
                return subprocess.CompletedProcess(args, 0, stdout, "")
            def message(kind, text):
                dialogs.append((kind, text))
                return approve
            self.assertEqual(launch(data, system, run, message), 0)
            self.assertIn(("gnome-extensions", "enable", UUID), calls)
            legacy = data / "gnome-shell/extensions" / UUID
            legacy.mkdir(parents=True); (legacy / "metadata.json").write_text(meta)
            old = data / "applications" / DESKTOP
            old.parent.mkdir(); old.write_text(LEGACY_ENTRY)
            prefs = data / "boncuk/characters-gnome"
            prefs.mkdir(parents=True); (prefs / "selected.txt").write_text("my-cat")
            approve = False
            calls.clear()
            self.assertEqual(launch(data, system, run, message), 0)
            self.assertTrue(legacy.exists())
            self.assertNotIn(("gnome-extensions", "disable", UUID), calls)
            approve = True
            self.assertEqual(launch(data, system, run, message), 0)
            self.assertFalse(legacy.exists()); self.assertFalse(old.exists())
            backups = list(data.glob("boncuk-legacy-*"))
            self.assertEqual(len(backups), 1)
            self.assertTrue((backups[0] / UUID / "metadata.json").is_file())
            self.assertTrue((backups[0] / DESKTOP).is_file())
            self.assertEqual((prefs / "selected.txt").read_text(), "my-cat")
            self.assertIn(("gnome-extensions", "disable", UUID), calls)
            detected_path = legacy
            calls.clear()
            self.assertEqual(launch(data, system, run, message), 0)
            self.assertNotIn(("gnome-extensions", "enable", UUID), calls)
            detected_path = system
            self.assertEqual(launch(data, system, run, message), 0)
            self.assertIn(("gnome-extensions", "enable", UUID), calls)


if __name__ == "__main__":
    unittest.main()

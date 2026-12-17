import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from boncuk_pet_store import DEFAULT, PetLibrary
from export_boncuk_runtime import export


class PetStoreTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.temp.name)
        root = export(cls.base / "runtime", extended=True)
        cls.archive = cls.base / "pet.zip"
        with zipfile.ZipFile(cls.archive, "w", zipfile.ZIP_DEFLATED) as z:
            for file in root.rglob("*"):
                if file.is_file():
                    z.write(file, file.relative_to(root).as_posix())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=self.base)
        self.addCleanup(self.tmp.cleanup)
        self.lib = PetLibrary(Path(self.tmp.name) / "library")

    def test_import_selection_persistence_and_reset(self):
        self.assertEqual(self.lib.current(), (DEFAULT, None))
        identity = self.lib.install(self.archive)
        self.assertEqual(self.lib.install(self.archive), identity)
        self.assertEqual(self.lib.installed(), [identity])
        self.assertEqual(self.lib.current(), (DEFAULT, None))
        self.lib.select(identity)
        reopened = PetLibrary(self.lib.root)
        self.assertEqual(reopened.current(), (identity, reopened.packages / identity))
        reopened.select(DEFAULT)
        self.assertEqual(self.lib.current(), (DEFAULT, None))
        self.assertEqual(self.lib.installed(), [identity])

    def test_rejected_import_preserves_selection(self):
        identity = self.lib.install(self.archive)
        self.lib.select(identity)
        invalid = Path(self.tmp.name) / "bad.zip"
        with zipfile.ZipFile(invalid, "w") as z:
            z.writestr("../evil", "bad")
        with self.assertRaises(ValueError):
            self.lib.install(invalid)
        self.assertEqual(self.lib.current()[0], identity)
        self.assertEqual([p.name for p in self.lib.packages.iterdir()], [identity])
        with self.assertRaises(ValueError):
            self.lib.select("../outside")
        self.assertEqual(self.lib.current()[0], identity)

    def test_tampering_falls_back_without_overwriting_selection(self):
        identity = self.lib.install(self.archive)
        self.lib.select(identity)
        saved = self.lib.selection.read_bytes()
        sheet = self.lib.packages / identity / "extensions/box.png"
        sheet.write_bytes(sheet.read_bytes() + b"tamper")
        self.assertEqual(self.lib.current(), (DEFAULT, None))
        self.assertEqual(self.lib.selection.read_bytes(), saved)
        self.assertEqual(self.lib.installed(), [])
        with self.assertRaises(ValueError):
            self.lib.install(self.archive)
        self.lib.select(DEFAULT)
        self.assertEqual(self.lib.current(), (DEFAULT, None))

    def test_bad_preference_and_missing_package(self):
        for text in ("not json", '{"character":"../escape"}', json.dumps({"character":"a"*64})):
            self.lib.selection.write_text(text, encoding="utf-8")
            self.assertEqual(self.lib.current(), (DEFAULT, None))
            self.assertEqual(self.lib.selection.read_text(encoding="utf-8"), text)


if __name__ == "__main__":
    unittest.main()

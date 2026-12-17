"""Package contract and hostile archive regression tests."""
import io
import json
import hashlib
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

from PIL import Image
from boncuk_extended_runtime import SIZE, CLIPS, policy
from boncuk_pet_package import clip_contract, core_policy, validate_package
from export_boncuk_runtime import export


class PetPackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.runtime = export(cls.root / "runtime", extended=True)
        cls.files = {p.relative_to(cls.runtime).as_posix(): p.read_bytes()
                     for p in cls.runtime.rglob("*") if p.is_file()}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def archive(self, changes=None, extra=()):
        files = dict(self.files)
        for key, value in (changes or {}).items():
            if value is None:
                del files[key]
            else:
                files[key] = value
        path = self.root / "pet.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for name, data in files.items():
                z.writestr(name, data)
            for name, data in extra:
                z.writestr(name, data)
        return path

    def test_exporter_compatibility_and_content_identity(self):
        identity = validate_package(self.archive())
        self.assertRegex(identity, r"^[a-f0-9]{64}$")
        self.assertEqual(identity, validate_package(self.archive(
            {"boncuk-provenance.json": b'{"note":"informational only"}'},
            [("sheets/", b""), ("extensions/", b"")])))
        data = dict(self.files)
        # Change one existing sprite pixel without changing geometry or policy.
        side = json.loads(data["boncuk-portable.json"])
        key = "extensions/box.png"
        with Image.open(io.BytesIO(data[key])) as im:
            im.putpixel((0, 0), (12, 34, 56, 255))
            out = io.BytesIO()
            im.save(out, format="PNG")
        image = out.getvalue()
        side["sheet_sha256"][key] = hashlib.sha256(image).hexdigest()
        self.assertNotEqual(identity, validate_package(self.archive({
            key: image, "boncuk-portable.json": json.dumps(side).encode()})))

    def test_reject_paths_and_executable_content(self):
        for name in ("../escaped.png", "/absolute.png", "C:/evil.png",
                     "sheets\\walk-right.png", "payload.exe", "SHEETS/walk-right.png"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_package(self.archive(extra=[(name, b"bad")]))
        self.assertFalse((self.root / "escaped.png").exists())

    def test_duplicate_symlink_and_missing(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            path = self.archive(extra=[("runtime.json", b"{}")])
        with self.assertRaises(ValueError):
            validate_package(path)
        link = zipfile.ZipInfo("extensions/box.png")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ValueError):
            validate_package(self.archive({"extensions/box.png": None},
                                          [(link, b"../outside")]))
        with self.assertRaises(ValueError):
            validate_package(self.archive({"extensions/box.png": None}))

    def test_bounded_expansion(self):
        path = self.archive({"runtime.json": b" " * (128 * 1024 + 1)})
        with self.assertRaises(ValueError):
            validate_package(path)
        path = self.archive()
        with patch("boncuk_pet_package.MAX_TOTAL", 1), self.assertRaises(ValueError):
            validate_package(path)
        with patch("boncuk_pet_package.MAX_ARCHIVE", 1), self.assertRaises(ValueError):
            validate_package(path)

    def test_invalid_json_hash_and_pixels(self):
        for raw in (b'{"schema":1,"schema":2}', b'{"x":NaN}', b"["*2000):
            with self.subTest(raw=raw[:20]), self.assertRaises(ValueError):
                validate_package(self.archive({"boncuk-portable.json": raw}))
        key = "extensions/box.png"
        with self.assertRaises(ValueError):
            validate_package(self.archive({key: self.files[key] + b"changed"}))
        out = io.BytesIO()
        Image.new("RGBA", (1, 1)).save(out, format="PNG")
        with self.assertRaises(ValueError):
            validate_package(self.archive({key: out.getvalue()}))
        side = json.loads(self.files["boncuk-portable.json"])
        side["behavior"]["avoid_repeat_after_seated"] = 1
        with self.assertRaises(ValueError):
            validate_package(self.archive({"boncuk-portable.json": json.dumps(side).encode()}))


if __name__ == "__main__":
    unittest.main()

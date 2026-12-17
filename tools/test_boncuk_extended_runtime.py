import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from export_boncuk_runtime import export, SOURCE
from boncuk_extended_runtime import validate_extended, frame_index, policy
from validate_runtime import validate


class ExtendedRuntimeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = export(Path(cls.temp.name) / "runtime", extended=True)
        cls.data = json.loads((cls.root / "boncuk-portable.json").read_text())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_contract_and_original_pixels(self):
        self.assertEqual(validate(self.root), 3)
        self.assertEqual(validate_extended(self.root), 9)
        self.assertEqual(len(self.data["states"]), 8)
        self.assertEqual(sum(len(c["frames"]) for c in self.data["animations"].values()), 110)
        for name,base in [("loaf-idle","loaf"),("sleeping-idle","sleep"),("stretch","stretch"),("belly","belly"),("groom","groom"),("box","box")]:
            clip = self.data["animations"][name]
            with Image.open(self.root / clip["path"]) as atlas:
                for i,f in enumerate(clip["frames"]):
                    derived = base in ("stretch","belly")
                    if base in ("sleep","groom"):
                        with Image.open(SOURCE / f"rest/{base}-{i//2:02d}.png") as a, Image.open(SOURCE / f"rest/{base}-{(i//2+1)%4:02d}.png") as b:
                            expected = a.convert("RGBA") if i%2 == 0 else Image.blend(a.convert("RGBA").convert("RGBa"),b.convert("RGBA").convert("RGBa"),.5).convert("RGBA")
                            self.assertEqual(atlas.crop(f["rect"]).tobytes(),expected.tobytes())
                        continue
                    with Image.open(SOURCE / f"rest/{base}-{0 if derived else i:02d}.png") as src:
                        original = src.convert("RGBA")
                        actual = atlas.crop(f["rect"])
                        if not derived or i == 0:
                            self.assertEqual(actual.tobytes(),original.tobytes())
                        else:
                            self.assertEqual(actual.crop((0,172,240,176)).tobytes(),
                                             original.crop((0,172,240,176)).tobytes())
                if base in ("stretch","belly"):
                    self.assertTrue(any(atlas.crop(f["rect"]).tobytes() != atlas.crop(clip["frames"][0]["rect"]).tobytes() for f in clip["frames"][1:]))

    def test_timing_and_policy(self):
        clips = self.data["animations"]
        for name,checks in {
            "walk-right":[(0,0),(29,0),(30,1),(719,23),(720,0)],
            "seated-idle":[(4799,0),(4800,1),(5000,0)],
            "loaf-idle":[(4800,1),(5000,0)],
            "sleeping-idle":[(224,0),(225,1),(449,1),(450,2),(1799,7),(1800,0)],
            "stretch":[(89,0),(90,1),(900,10),(1799,19),(1800,0),(1950,0),(60000,0)],
            "belly":[(74,0),(75,1),(750,10),(1499,19),(1500,0)],
            "groom":[(399,0),(400,1),(499,1),(500,2),(1049,2),(1050,3),(1150,4),(1650,5),(1750,6),(2100,7),(2199,7),(2200,0)],
            "box":[(4799,0),(4800,1),(5000,0)]
        }.items():
            for elapsed,index in checks:
                self.assertEqual(frame_index(clips[name],elapsed),index,(name,elapsed))
        with self.assertRaises(ValueError):
            frame_index(clips["stretch"],float("nan"))
        p = policy()
        self.assertEqual(p["auto_next_weights"]["Seated"],{"Walk":34,"Loaf":19,"Sleep":15,"Stretch":7,"Belly":7,"Groom":11,"Box":7})
        self.assertTrue(all(sum(row.values()) == 100 for row in p["auto_next_weights"].values()))
        self.assertEqual(p["walk_exit"],"cycle-boundary")
        self.assertEqual(sum(f["duration_ms"] for f in p["click_reaction"]["frames"]),2400)

    def test_invalid_sidecar_and_sheet(self):
        sidecar = self.root / "boncuk-portable.json"
        original = sidecar.read_bytes()
        try:
            bad = json.loads(original)
            bad["animations"]["groom"]["path"] = "../outside.png"
            sidecar.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                validate_extended(self.root)
            bad = json.loads(original)
            bad["animations"]["stretch"]["playback"] = "loop"
            sidecar.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                validate_extended(self.root)
        finally:
            sidecar.write_bytes(original)
        sheet = self.root / "extensions" / "box.png"
        original = sheet.read_bytes()
        try:
            sheet.write_bytes(original+b"tamper")
            with self.assertRaisesRegex(ValueError,"hash mismatch"):
                validate_extended(self.root)
        finally:
            sheet.write_bytes(original)


if __name__ == "__main__":
    unittest.main()

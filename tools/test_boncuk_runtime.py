import json
import shutil
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageOps
from export_boncuk_runtime import export, SOURCE, contour_indices, soften_seam_colors, seam_region
from validate_runtime import validate


class BoncukRuntimeTest(unittest.TestCase):
    def test_core_pixels_and_timing(self):
        with tempfile.TemporaryDirectory() as temp:
            out = export(Path(temp) / "runtime")
            self.assertEqual(validate(out), 3)
            meta = json.loads((out / "runtime.json").read_text())
            self.assertEqual(meta["canvas_size"], [240,176])
            self.assertEqual(meta["anchor"], [120,176])
            self.assertEqual(set(meta["animations"]), {"walk-right","walk-left","seated-idle"})
            for name in ("walk-right","walk-left","seated-idle"):
                clip = meta["animations"][name]
                walk = name.startswith("walk")
                self.assertEqual([f["duration_ms"] for f in clip["frames"]], [30]*24 if walk else [4800,200])
                with Image.open(out / clip["path"]) as atlas:
                    for i, frame in enumerate(clip["frames"]):
                        original = SOURCE / (f"frames/{i:02d}.png" if walk else f"rest/seated-{i:02d}.png")
                        with Image.open(original) as source:
                            expected = source.convert("RGBA")
                            if walk:
                                for pos in contour_indices()[i]:
                                    y,x = divmod(pos,240)
                                    self.assertGreater(expected.getpixel((x,y))[3],0)
                                    expected.putpixel((x,y),(0,0,0,0))
                            if walk:
                                expected = soften_seam_colors(expected)
                            if name == "walk-left":
                                expected = ImageOps.mirror(expected)
                            self.assertEqual(atlas.crop(frame["rect"]).tobytes(), expected.tobytes())
            provenance = json.loads((out / "boncuk-provenance.json").read_text())
            self.assertEqual(len(provenance["sourceGitBlobSha1"]), 40)
            self.assertEqual(provenance["walkContourRemovedPixels"],707)
            self.assertEqual({p.name for p in (out / "sheets").iterdir()}, {"walk-right.png","walk-left.png","seated-idle.png"})
            with self.assertRaisesRegex(ValueError, "fresh output"):
                export(out)

    def test_seam_color_preserves_alpha_and_protected_pixels(self):
        changes = 0
        for i, indices in enumerate(contour_indices()):
            with Image.open(SOURCE / f"frames/{i:02d}.png") as src:
                original = src.convert("RGBA")
            for pos in indices:
                y,x = divmod(pos,240)
                original.putpixel((x,y),(0,0,0,0))
            cleaned = soften_seam_colors(original)
            self.assertEqual(original.getchannel("A").tobytes(),cleaned.getchannel("A").tobytes())
            for pos,(old,new) in enumerate(zip(original.getdata(),cleaned.getdata())):
                if old == new:
                    continue
                y,x = divmod(pos,240)
                self.assertTrue(seam_region(x,y))
                self.assertEqual(old[3],255)
                self.assertGreater(new[0],old[0])
                changes += 1
        self.assertEqual(changes,1559)

    def test_tamper_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source"
            shutil.copytree(SOURCE / "frames", source / "frames")
            shutil.copytree(SOURCE / "rest", source / "rest")
            shutil.copyfile(SOURCE / "asset-manifest.json", source / "asset-manifest.json")
            path = source / "frames/00.png"
            path.write_bytes(path.read_bytes() + b"tamper")
            out = Path(temp) / "runtime"
            with self.assertRaisesRegex(ValueError, "asset hash mismatch"):
                export(out, source)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()

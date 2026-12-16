import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageOps
from export_boncuk_runtime import export, SOURCE, clean_walk_frame, contour_indices
from boncuk_engine import Engine
from boncuk_renderer import Renderer


class RendererTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = export(Path(cls.temp.name) / "portable", extended=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def pair(self, **kwargs):
        engine = Engine(self.root, seed=42)
        return engine, Renderer(engine, self.root, **kwargs)

    def test_original_pixels_and_facing(self):
        e,r=self.pair()
        e.select("Walk",snap=True)
        right=r.render(e.snapshot())
        with Image.open(SOURCE / "frames/00.png") as original:
            self.assertEqual(right.tobytes(),clean_walk_frame(original.convert("RGBA"),contour_indices()[0]).tobytes())
        e.set_direction(-1)
        self.assertEqual(r.render(e.snapshot()).tobytes(),ImageOps.mirror(right).tobytes())
        e.select("Seated",snap=True)
        left=r.render(e.snapshot())
        e.set_direction(1)
        self.assertEqual(left.tobytes(),ImageOps.mirror(r.render(e.snapshot())).tobytes())

    def test_premultiplied_alpha(self):
        a=Image.new("RGBA",(1,1),(255,0,0,255))
        b=Image.new("RGBA",(1,1),(0,0,255,0))
        self.assertIs(Renderer.blend(a,b,0),a)
        self.assertIs(Renderer.blend(a,b,1),b)
        pixel=Renderer.blend(a,b,.5).getpixel((0,0))
        self.assertEqual(pixel[:3],(255,0,0))
        self.assertIn(pixel[3],(127,128))
        c=Image.new("RGBA",(1,1),(0,0,255,255))
        self.assertEqual(Renderer.blend(a,c,.5).getpixel((0,0))[3],255)

    def test_interrupted_transition_and_cache(self):
        e,r=self.pair()
        initial=r.render(e.snapshot())
        e.select("Seated")
        self.assertIs(r.render(e.snapshot()),initial)
        e.advance(100)
        mid=r.render(e.snapshot())
        self.assertIs(r.render(e.snapshot()),mid)
        saved=mid.tobytes()
        e.select("Groom")
        self.assertIs(r.render(e.snapshot()),mid)
        e.advance(90)
        current=r.render(e.snapshot())
        self.assertNotEqual(current.tobytes(),saved)
        self.assertEqual(mid.tobytes(),saved)
        e.advance(90)
        self.assertIs(r.render(e.snapshot()),r.frame("groom",0,1))

    def test_direction_change_during_blend(self):
        e,r=self.pair()
        r.render(e.snapshot())
        e.select("Seated")
        r.render(e.snapshot())
        e.advance(90)
        before=r.render(e.snapshot())
        e.set_direction(-1)
        after=r.render(e.snapshot())
        self.assertEqual(after.tobytes(),ImageOps.mirror(before).tobytes())

    def test_cache_limits_and_all_states(self):
        e,r=self.pair(frame_limit=4,atlas_limit=1)
        for state in e.states:
            e.select(state,snap=True)
            for _ in range(30):
                image=r.render(e.advance(100).snapshot)
                self.assertEqual((image.mode,image.size),("RGBA",(240,176)))
                self.assertLessEqual(len(r.frames),4)
                self.assertLessEqual(len(r.atlases),1)
        with self.assertRaises(ValueError):
            r.frame("walk-right",24,1)
        with self.assertRaises(ValueError):
            Renderer(e,self.root/"other")
        with self.assertRaises(ValueError):
            Renderer(e,self.root,frame_limit=0)

    def test_lazy_atlas_tamper(self):
        e,r=self.pair()
        path=self.root/"extensions"/"box.png"
        original=path.read_bytes()
        try:
            path.write_bytes(original+b"tamper")
            e.select("Box",snap=True)
            with self.assertRaisesRegex(ValueError,"atlas changed"):
                r.render(e.snapshot())
        finally:
            path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()

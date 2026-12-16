import tempfile
import unittest
from pathlib import Path
from export_boncuk_runtime import export
from boncuk_engine import Engine
from boncuk_renderer import Renderer
from boncuk_geometry import Rect, Geometry, DesktopController, choose_area, logical_rect


class GeometryTest(unittest.TestCase):
    def test_negative_origin_and_dpi(self):
        physical=Rect(-1920,-40,1920,1040)
        logical=logical_rect(physical,(-1920,-40),(-1536,-32),1.25,1.25)
        self.assertEqual(logical,Rect(-1536,-32,1536,832))
        # Different display origins are supplied by the platform adapter.
        self.assertEqual(logical_rect(Rect(1920,60,2560,1380),(1920,0),(1920,0),2,2),
                         Rect(1920,30,1280,690))
        with self.assertRaises(ValueError):
            logical_rect(physical,(0,0),(0,0),0,1)

    def test_fallback_and_resize(self):
        primary=Rect(0,0,1920,1040)
        secondary=Rect(-1280,0,1280,980)
        self.assertEqual(choose_area({"p":primary,"s":secondary},"s","p"),("s",secondary))
        self.assertEqual(choose_area({"p":primary},"s","p"),("p",primary))
        g=Geometry(secondary)
        g.drag(g.left,400)
        center=g.left+g.width/2
        g.resize(150)
        self.assertEqual(g.left+g.width/2,center)
        self.assertEqual(g.bounds.bottom,secondary.bottom)
        self.assertEqual((g.width,g.height),(270,198))
        g.set_area(primary)
        self.assertEqual(g.left,0)
        self.assertEqual(g.bounds.bottom,1040)

    def test_stride_and_edge_turn(self):
        g=Geometry(Rect(0,0,185,200))
        self.assertEqual(g.step(2,2/.75),1)
        self.assertEqual(g.left,4)
        # Clamp at edge, then reverse on the following discrete step.
        self.assertEqual(g.step(2,2/.75),-1)
        self.assertEqual(g.left,3)
        self.assertEqual(g.step(2,2/.75),1)
        self.assertEqual(g.left,0)
        g=Geometry(Rect(-1000,0,1000,600),125)
        g.step(1,2/.75)
        self.assertAlmostEqual(g.left,-997.5)
        self.assertEqual(g.bounds.bottom,600)

    def test_narrow_and_invalid(self):
        g=Geometry(Rect(10,20,100,100))
        g.step(4,2/.75)
        self.assertEqual(g.left,10)
        self.assertEqual(g.direction,1)
        self.assertEqual(g.bounds.bottom,120)
        with self.assertRaises(ValueError): g.resize(90)
        with self.assertRaises(ValueError): g.drag(0,float("nan"))
        with self.assertRaises(ValueError): g.step(5,1)
        with self.assertRaises(ValueError): g.step(1,-1)
        with self.assertRaises(ValueError): Rect(0,0,0,20)
        with self.assertRaises(ValueError): choose_area({},"missing","missing")


class ControllerTest(unittest.TestCase):
    def test_end_to_end_walk_and_pause(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=export(Path(tmp)/"portable",extended=True)
            e=Engine(root,seed=42)
            e.select("Walk",snap=True)
            r=Renderer(e,root)
            g=Geometry(Rect(0,0,185,200))
            c=DesktopController(e,r,g)
            snap,bounds=c.advance(90)
            self.assertEqual((snap.frame,snap.clip,bounds.x),(3,"walk-left",5))
            self.assertEqual(c.render().tobytes(),r.frame("walk-left",3,-1).tobytes())
            snap,bounds=c.advance(30)
            self.assertEqual((snap.frame,bounds.x),(4,3))
            self.assertEqual(c.advance(100,suspended=True),(snap,bounds))
            e.select("Seated")
            for _ in range(3):
                after,pos=c.advance(100)
                self.assertEqual(pos,bounds)
                c.render()
            self.assertEqual(after.transition_elapsed_ms,300)
            self.assertEqual(after.elapsed_ms,0)


if __name__ == "__main__":
    unittest.main()

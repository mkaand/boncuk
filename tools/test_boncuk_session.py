import tempfile
import unittest
from pathlib import Path
from export_boncuk_runtime import export
from boncuk_engine import Engine
from boncuk_renderer import Renderer
from boncuk_geometry import Rect
from boncuk_session import Session


class FakeHost:
    def __init__(self):
        self.areas = {"p":Rect(0,0,1920,1040),"s":Rect(-1280,0,1280,980)}
        self.events = []
    def displays(self):
        return self.areas,"p"
    def present(self,image,bounds):
        self.events.append(("present",image,bounds))
    def set_visible(self,visible):
        self.events.append(("visible",visible))
    def set_topmost(self,enabled):
        self.events.append(("topmost",enabled))
    def close(self):
        self.events.append(("close",))


class SessionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = export(Path(cls.temp.name)/"portable",extended=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def session(self,monitor="Primary"):
        e=Engine(self.root,seed=42)
        h=FakeHost()
        return Session(e,Renderer(e,self.root),h,monitor),h

    def test_tick_pause_and_no_catchup(self):
        s,h=self.session()
        self.assertEqual([x[0] for x in h.events],["topmost","present","visible"])
        s.select("Walk")
        s.tick(100)
        s.tick(130)
        self.assertEqual(s.geometry.left,2)
        self.assertEqual(s.engine.snapshot().frame,1)
        s.set_paused(True)
        before=s.engine.snapshot()
        count=len(h.events)
        s.tick(100000)
        self.assertEqual(s.engine.snapshot(),before)
        self.assertEqual(len(h.events),count)
        s.set_paused(False)
        s.tick(200000)
        self.assertEqual(s.engine.snapshot(),before)
        s.tick(200030)
        self.assertEqual(s.geometry.left,4)
        with self.assertRaises(ValueError): s.tick(200029)

    def test_hidden_and_fullscreen_independence(self):
        s,h=self.session()
        s.report_fullscreen(True)
        self.assertFalse(s.hidden)
        s.set_fullscreen_enabled(True)
        self.assertTrue(s.hidden)
        self.assertEqual(h.events[-1],("visible",False))
        count=len(h.events)
        before=s.engine.snapshot()
        s.tick(10)
        s.tick(10000)
        self.assertEqual(len(h.events),count)
        self.assertEqual(s.engine.snapshot(),before)
        s.set_hidden(True)
        s.report_fullscreen(False)
        self.assertTrue(s.hidden)
        s.set_hidden(False)
        self.assertEqual(h.events[-2][0],"present")
        self.assertEqual(h.events[-1],("visible",True))
        s.tick(20000)
        self.assertEqual(s.engine.snapshot(),before)

    def test_monitor_fallback_and_preference(self):
        s,h=self.session("s")
        self.assertEqual(s.selected_monitor,"s")
        self.assertEqual(s.geometry.bounds.bottom,980)
        del h.areas["s"]
        s.refresh_displays()
        self.assertEqual((s.preferred_monitor,s.selected_monitor),("s","p"))
        self.assertEqual(s.geometry.bounds.bottom,1040)
        h.areas["s"]=Rect(-1280,0,1280,980)
        s.refresh_displays()
        self.assertEqual(s.selected_monitor,"s")
        s.resize(150)
        self.assertEqual(s.geometry.bounds.width,270)
        s.set_topmost(False)
        self.assertEqual(h.events[-1],("topmost",False))

    def test_drag_click_and_close(self):
        s,h=self.session()
        self.assertTrue(s.pointer_down(10))
        self.assertFalse(s.pointer_down(11))
        before=s.engine.snapshot()
        s.tick(0)
        s.tick(100)
        self.assertEqual(s.engine.snapshot(),before)
        s.pointer_move(60)
        self.assertEqual(s.geometry.left,50)
        self.assertFalse(s.pointer_up(60))
        self.assertTrue(s.pointer_down(10))
        self.assertTrue(s.pointer_up(11))
        self.assertEqual(s.engine.state,"Seated")
        s.set_click_reaction(False)
        s.pointer_down(10)
        self.assertFalse(s.pointer_up(10))
        s.pointer_down(10)
        s.set_hidden(True)
        self.assertIsNone(s.pointer)
        s.close()
        s.close()
        self.assertEqual(h.events.count(("close",)),1)
        with self.assertRaises(RuntimeError): s.tick(1000)


if __name__ == "__main__":
    unittest.main()

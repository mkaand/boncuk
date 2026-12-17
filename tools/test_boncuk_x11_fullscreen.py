import unittest
from boncuk_x11_fullscreen import covers, property_id, geometry


class X11FullscreenTest(unittest.TestCase):
    def test_geometry(self):
        self.assertTrue(covers((-1920,0,1920,1080),(-1920,0,1920,1080)))
        self.assertFalse(covers((-1920,0,1920,1040),(-1920,0,1920,1080)))
        self.assertFalse(covers((0,0,1920,1080),(-1920,0,1920,1080)))
        self.assertEqual(geometry("  Absolute upper-left X:  -1920\n  Absolute upper-left Y:  0\n  Width: 1920\n  Height: 1080\n"),(-1920,0,1920,1080))
        self.assertIsNone(geometry("Width: 1"))
    def test_active_id(self):
        self.assertEqual(property_id("_NET_ACTIVE_WINDOW(WINDOW): window id # 0x123\n"),"0x123")
        for value in ("_NET_ACTIVE_WINDOW(WINDOW): window id # 0x0","garbage","0x123; command"):
            self.assertIsNone(property_id(value))


if __name__=="__main__":
    unittest.main()

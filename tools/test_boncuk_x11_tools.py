import tempfile
from pathlib import Path
import unittest
from boncuk_x11_startup import enabled, set_enabled, content
from boncuk_x11_diagnostics import summary


class X11ToolsTest(unittest.TestCase):
    def test_explicit_startup_and_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            launcher=root/"my app"/"launch.sh"
            launcher.parent.mkdir()
            launcher.write_text("#!/bin/bash\n")
            target=root/"autostart"/"boncuk.desktop"
            self.assertFalse(enabled(target,launcher))
            set_enabled(target,launcher,True)
            self.assertTrue(enabled(target,launcher))
            self.assertIn('Exec=/bin/bash "',target.read_text())
            set_enabled(target,launcher,False)
            self.assertFalse(target.exists())
            target.write_text("unrelated")
            with self.assertRaises(ValueError):
                set_enabled(target,launcher,True)
            self.assertEqual(target.read_text(),"unrelated")
            with self.assertRaises(ValueError):
                content(root/"a%f")
    def test_diagnostics(self):
        s=summary((10,1,0,10),(20,3,10485760,310),4)
        self.assertEqual(s,dict(seconds=10,cpu_percent=5,peak_rss_mib=10,ticks_per_second=30))
        with self.assertRaises(ValueError):
            summary((10,1,0,0),(10,2,0,1),1)


if __name__=="__main__":
    unittest.main()

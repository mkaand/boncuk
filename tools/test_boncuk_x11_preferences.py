import tempfile
from pathlib import Path
import unittest
from boncuk_x11_preferences import DEFAULT, load, save, validated


class X11PreferencesTest(unittest.TestCase):
    def test_roundtrip_and_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "config" / "preferences.json"
            self.assertEqual(load(p), DEFAULT)
            settings = dict(DEFAULT, size=125, activity="Active", hidden=True,
                            paused=True, topmost=False, click_reaction=False)
            save(p, settings)
            self.assertEqual(load(p), settings)
            save(p, DEFAULT)
            self.assertEqual(load(p), DEFAULT)
            self.assertEqual(list(p.parent.iterdir()), [p])

    def test_invalid_settings_are_not_rewritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "preferences.json"
            for raw in (b'{"size": true, "activity": "bad", "hidden": 1}',
                        b'{' * 5000, b'\xff', b'[]'):
                p.write_bytes(raw)
                self.assertEqual(load(p), DEFAULT)
                self.assertEqual(p.read_bytes(), raw)

    def test_partial_values(self):
        self.assertEqual(validated({"size":75,"hidden":True,"activity":"Calm","topmost":"false"}),
                         dict(DEFAULT,size=75,hidden=True,activity="Calm"))


if __name__ == "__main__":
    unittest.main()

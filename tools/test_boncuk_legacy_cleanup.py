import tempfile
import unittest
from pathlib import Path
from boncuk_legacy_cleanup import cleanup_x11

class CleanupTest(unittest.TestCase):
    def test_known_package_and_selection_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'boncuk'/'characters-x11'
            item=root/'packages'/('a'*64)
            item.mkdir(parents=True)
            (item/'manifest.json').write_text('{}')
            (root/'selection.json').write_text('{}')
            (root/'leave-me.txt').write_text('keep')
            cleanup_x11(root)
            self.assertFalse(item.exists())
            self.assertFalse((root/'selection.json').exists())
            self.assertEqual((root/'leave-me.txt').read_text(),'keep')
            cleanup_x11(root)
    def test_symlinks_do_not_delete_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); outside=base/'outside';outside.mkdir()
            (outside/'keep').write_text('safe')
            root=base/'boncuk'/'characters-x11';root.mkdir(parents=True)
            (root/'packages').symlink_to(outside, target_is_directory=True)
            with self.assertRaises(OSError): cleanup_x11(root)
            self.assertEqual((outside/'keep').read_text(),'safe')

if __name__ == '__main__': unittest.main()

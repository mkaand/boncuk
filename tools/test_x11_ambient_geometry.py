"""Qt geometry regression, no X server capture or session changes."""
import unittest
from PySide6.QtCore import QRect
from boncuk_x11_ambient import work_area

class WorkAreaTests(unittest.TestCase):
    def test_reserved_edges(self):
        monitor = QRect(-1920, 0, 1920, 1080)
        for area in (QRect(-1920, 0, 1920, 1040), QRect(-1920, 30, 1920, 1050),
                     QRect(-1860, 0, 1860, 1080), QRect(-1920, 0, 1860, 1080)):
            self.assertEqual(work_area(monitor, area), area)
        self.assertEqual(work_area(monitor, QRect(-2000, 0, 2000, 1040)), QRect(-1920, 0, 1920, 1040))
        with self.assertRaises(RuntimeError):
            work_area(monitor, QRect(1, 0, 1920, 1080))

if __name__ == "__main__":
    unittest.main()

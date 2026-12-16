import json
import tempfile
import unittest
from pathlib import Path
from audit_shared_host import audit, family


class AuditTest(unittest.TestCase):
    def test_binary_inventory_and_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"bundle"
            root.mkdir()
            files=["BoncukShared.exe","_internal/PySide6/Qt6Core.dll",
                   "_internal/PySide6/libssl-3.dll","_internal/PIL/_imaging.pyd",
                   "_internal/PySide6/opengl32sw.dll","_internal/unknown.dll",
                   "_internal/PySide6/MSVCP140.dll"]
            for name in files:
                p=root/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(name.encode())
            output=Path(tmp)/"audit.json"
            audit(root,output)
            data=json.loads(output.read_text())
            self.assertEqual(data["status"],"REDISTRIBUTION_BLOCKED")
            self.assertEqual(data["binary_count"],7)
            families={x["path"]:x["family"] for x in data["binaries"]}
            self.assertEqual(families[files[1]],"Qt / PySide6")
            self.assertEqual(families[files[2]],"OpenSSL")
            self.assertEqual(families[files[5]],"Unclassified")
            self.assertEqual(families[files[6]],"Microsoft runtime")
            (root/"BoncukShared.exe").unlink()
            with self.assertRaises(ValueError): audit(root,output)

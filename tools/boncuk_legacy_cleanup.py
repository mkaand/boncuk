"""Remove recognized retired X11 custom-cat data; leave unknown files alone."""
import os
from pathlib import Path
import re
import shutil

ID = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)

def cleanup_x11(root):
    root = Path(root)
    if not os.path.lexists(root):
        return
    if root.is_symlink() or root.parent.is_symlink() or not root.is_dir():
        raise OSError("The old character directory is not a plain directory")
    packages = root / "packages"
    if os.path.lexists(packages):
        if packages.is_symlink() or not packages.is_dir():
            raise OSError("The old package directory is not a plain directory")
        for item in packages.iterdir():
            if ID.fullmatch(item.name) and item.is_dir() and not item.is_symlink():
                shutil.rmtree(item)
        if not any(packages.iterdir()):
            packages.rmdir()
    selection = root / "selection.json"
    if selection.is_file() and not selection.is_symlink():
        selection.unlink()
    if not any(root.iterdir()):
        root.rmdir()

def default_x11_path():
    data = Path(os.environ.get("XDG_DATA_HOME") or (Path.home()/".local/share"))
    return data/"boncuk"/"characters-x11"

"""Explicit, user-owned XDG autostart entry for the extracted X11 preview."""
import os
from pathlib import Path
import stat
import tempfile

MARKER = "X-Boncuk-Managed=true"


def content(launcher):
    p = str(Path(launcher).absolute())
    # Fail closed for paths needing complex Desktop Entry Exec escaping.
    if any(ch in p for ch in ('"', '\\', '$', '%', '\x60', '\n', '\r', '\t')):
        raise ValueError("Unsupported launcher path for desktop entry")
    return ('[Desktop Entry]\nType=Application\nName=Boncuk\n'
            f'Exec=/bin/bash "{p}"\nTerminal=false\n{MARKER}\n')


def enabled(path, launcher):
    path = Path(path)
    try:
        info = path.lstat()
        return (stat.S_ISREG(info.st_mode) and info.st_size <= 4096 and
                path.read_text(encoding="utf-8") == content(launcher))
    except (OSError, ValueError):
        return False


def set_enabled(path, launcher, value):
    path, launcher = Path(path), Path(launcher)
    expected = content(launcher)
    if os.path.lexists(path):
        if not enabled(path, launcher):
            raise ValueError("Existing or moved Boncuk entry; review it manually")
        if not value:
            path.unlink()
        return
    if not value:
        return
    if not launcher.is_file():
        raise ValueError("Extracted launcher not found")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not stat.S_ISDIR(path.parent.lstat().st_mode):
        raise ValueError("Invalid autostart directory")
    fd, name = tempfile.mkstemp(prefix=".boncuk-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(expected)
            stream.flush()
            os.fsync(stream.fileno())
        # Publish without replacing an existing file.
        os.link(name, path)
    finally:
        Path(name).unlink(missing_ok=True)

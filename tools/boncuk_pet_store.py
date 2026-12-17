"""Local content-addressed pet library; no network or executable content.

The caller supplies an app-owned private root, not a directory writable by
other principals. The built-in character is never stored in this library.
"""
import argparse
import json
import os
from pathlib import Path
import re
import tempfile

from boncuk_pet_package import extract_validated, validate_directory, _plain

DEFAULT = "boncuk"
IDENTITY = re.compile(r"[0-9a-f]{64}", re.ASCII)


def _id(value):
    if not isinstance(value, str) or not IDENTITY.fullmatch(value):
        raise ValueError("invalid character identity")
    return value


class PetLibrary:
    def __init__(self, root):
        self.root = Path(root).absolute()
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not _plain(self.root, directory=True):
            raise ValueError("library root must not be a link")
        self.packages = self.root / "packages"
        self.packages.mkdir(mode=0o700, exist_ok=True)
        if not _plain(self.packages, directory=True):
            raise ValueError("package store must not be a link")
        self.selection = self.root / "selection.json"

    def install(self, archive):
        # Stage and validate on the same filesystem; publish only complete
        # packages. Import never changes the current selection.
        with tempfile.TemporaryDirectory(prefix=".stage-", dir=self.packages) as stage:
            source = Path(stage) / "payload"
            source.mkdir(mode=0o700)
            identity = extract_validated(archive, source)
            target = self.packages / identity
            if not os.path.lexists(target):
                try:
                    source.rename(target)
                except OSError:
                    if not os.path.lexists(target):
                        raise
            # Existing entries are never replaced, including damaged entries.
            self.resolve(identity)
            return identity

    def resolve(self, identity):
        if identity == DEFAULT:
            return None
        target = self.packages / _id(identity)
        if not _plain(target, directory=True) or validate_directory(target) != identity:
            raise ValueError("stored package integrity mismatch")
        return target

    def installed(self):
        valid = []
        for entry in sorted(self.packages.iterdir()):
            if not IDENTITY.fullmatch(entry.name):
                continue
            try:
                self.resolve(entry.name)
                valid.append(entry.name)
            except (ValueError, OSError, RuntimeError, SyntaxError):
                continue
        return valid

    def select(self, identity):
        # Validate before persisting. No fallback state is written implicitly.
        self.resolve(identity)
        fd, name = tempfile.mkstemp(prefix=".selection-", dir=self.root)
        temp = Path(name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"character": identity}, f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp, self.selection)
        finally:
            temp.unlink(missing_ok=True)

    def current(self):
        try:
            if not _plain(self.selection) or self.selection.stat().st_size > 1024:
                return DEFAULT, None
            data = json.loads(self.selection.read_text(encoding="utf-8"))
            identity = data["character"]
            return identity, self.resolve(identity)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, SyntaxError):
            # Safe in-memory fallback; do not silently overwrite preferences.
            return DEFAULT, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("current")
    add = sub.add_parser("import")
    add.add_argument("archive", type=Path)
    select = sub.add_parser("select")
    select.add_argument("identity")
    args = parser.parse_args()
    try:
        library = PetLibrary(args.root)
        if args.command == "import":
            print(library.install(args.archive))
        elif args.command == "list":
            print(json.dumps([DEFAULT, *library.installed()]))
        elif args.command == "current":
            print(library.current()[0])
        else:
            library.select(args.identity)
            print(args.identity)
    except (OSError, ValueError, RuntimeError, SyntaxError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()

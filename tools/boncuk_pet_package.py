"""Offline validation of untrusted custom pet ZIPs (portable v1).

Never extract arbitrary paths or execute package contents. This is a validation
boundary for future native importers, not a native installation or selection API.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import zipfile

from PIL import Image
from boncuk_extended_runtime import SIZE, CLIPS, EXTRA, policy, validate_extended
from validate_runtime import validate

MAX_ARCHIVE = 32 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
MAX_IMAGE = 4 * 1024 * 1024
MAX_JSON = 128 * 1024
JSON_FILES = {"runtime.json", "behavior.json", "boncuk-portable.json"}
OPTIONAL = {"boncuk-provenance.json"}
DIRECTORIES = {"sheets/", "extensions/"}


def clip_contract():
    clips = {}
    for name in (n for names in CLIPS.values() for n in names):
        if name in EXTRA:
            _, durations, playback = EXTRA[name]
            relative = f"extensions/{name}.png"
        else:
            durations = [4800, 200] if name == "seated-idle" else [30] * 24
            relative, playback = f"sheets/{name}.png", "loop"
        w, h = SIZE
        columns = min(6, len(durations))
        frames = []
        for i, duration in enumerate(durations):
            x, y = i % columns * w, i // columns * h
            frames.append({"rect": [x, y, x+w, y+h], "duration_ms": duration})
        clips[name] = {"path": relative, "frames": frames, "playback": playback}
    return clips


def core_policy():
    return {
        "seatedSeconds": [8, 18], "sleepSeconds": [20, 60],
        "stretchAfterWakeChance": 0, "yawnCooldownSeconds": 240,
        "walkCycles": [7, 17], "walkSourcePixelsPerSecond": 2 / .75 / .03,
        "walkWeight": 100, "sleepWeight": 0, "yawnWeight": 0,
    }


def _unique_object(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON key")
        result[k] = v
    return result


def _reject_constant(value):
    raise ValueError("nonfinite JSON number")


def _json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                      parse_constant=_reject_constant)


def _same(actual, expected):
    # Unlike Python equality, this also distinguishes booleans from integers.
    return json.dumps(actual, sort_keys=True, allow_nan=False) == json.dumps(
        expected, sort_keys=True, allow_nan=False)


def _read_archive(source, root, clips):
    image_paths = {c["path"] for c in clips.values()}
    required = JSON_FILES | image_paths
    seen = set()
    total = 0
    with open(source, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= MAX_ARCHIVE:
            raise ValueError("invalid archive size or file type")
        with zipfile.ZipFile(stream) as archive:
            entries = archive.infolist()
            if len(entries) > len(required | OPTIONAL | DIRECTORIES):
                raise ValueError("too many archive entries")
            for entry in entries:
                name = entry.filename
                if name != entry.orig_filename or name in seen:
                    raise ValueError("duplicate or malformed archive name")
                seen.add(name)
                kind = stat.S_IFMT(entry.external_attr >> 16)
                if entry.flag_bits & 1 or entry.compress_type not in (
                        zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                    raise ValueError("unsupported archive encoding")
                if name in DIRECTORIES:
                    if not entry.is_dir() or kind not in (0, stat.S_IFDIR) or entry.file_size:
                        raise ValueError("invalid directory entry")
                    continue
                if name not in required | OPTIONAL or entry.is_dir() or kind not in (0, stat.S_IFREG):
                    raise ValueError("unexpected path or nonregular archive entry")
                limit = MAX_IMAGE if name in image_paths else MAX_JSON
                total += entry.file_size
                if not 0 < entry.file_size <= limit or total > MAX_TOTAL:
                    raise ValueError("archive expansion exceeds limits")
                with archive.open(entry) as member:
                    raw = member.read(entry.file_size + 1)
                if len(raw) != entry.file_size:
                    raise ValueError("archive entry length mismatch")
                if name in OPTIONAL:
                    # Provenance is informational and never passed to a host.
                    _json(raw)
                    continue
                target = root / name  # fixed allowlist, never an arbitrary member path
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as out:
                    out.write(raw)
    if not required <= seen:
        raise ValueError("missing required package files")


def validate_directory(root):
    """Validate an extracted package in a private, trusted local directory."""
    root = Path(root)
    clips = clip_contract()
    image_paths = {c["path"] for c in clips.values()}
    required = JSON_FILES | image_paths
    if not _plain(root, directory=True):
        raise ValueError("invalid package directory")
    if {p.name for p in root.iterdir()} != JSON_FILES | {"sheets", "extensions"}:
        raise ValueError("unexpected directory inventory")
    for folder in ("sheets", "extensions"):
        p = root / folder
        if not _plain(p, directory=True) or {x.name for x in p.iterdir()} != {
                Path(n).name for n in image_paths if n.startswith(folder + "/")}:
            raise ValueError("invalid atlas directory")
    total = 0
    for name in required:
        p = root / name
        if not _plain(p):
            raise ValueError("nonregular package file")
        size = p.stat().st_size
        total += size
        if not 0 < size <= (MAX_IMAGE if name in image_paths else MAX_JSON) or total > MAX_TOTAL:
            raise ValueError("package exceeds limits")
    hashes = {}
    for clip in clips.values():
        path = root / clip["path"]
        count = len(clip["frames"])
        columns = min(6, count)
        expected_size = (columns*SIZE[0], ((count+columns-1)//columns)*SIZE[1])
        # Check format and bounded dimensions before any pixel decode.
        with Image.open(path, formats=["PNG"]) as im:
            if im.size != expected_size or im.mode != "RGBA" or getattr(im, "n_frames", 1) != 1:
                raise ValueError("invalid PNG format or dimensions")
            im.verify()
        with Image.open(path, formats=["PNG"]) as im:
            im.load()
        hashes[clip["path"]] = hashlib.sha256(path.read_bytes()).hexdigest()
    geometry = {"canvas_size": list(SIZE), "anchor": [120, 176]}
    core = {**geometry, "animations": {
        n: clips[n] for n in ("walk-right", "walk-left", "seated-idle")}}
    portable = {"schema": "boncuk.portable.v1", **geometry,
                "states": CLIPS, "animations": clips, "behavior": policy(),
                "sheet_sha256": hashes}
    for name, expected in (("runtime.json", core),
                           ("behavior.json", core_policy()),
                           ("boncuk-portable.json", portable)):
        if not _same(_json((root/name).read_bytes()), expected):
            raise ValueError(f"invalid contract or integrity: {name}")
    if validate(root) != 3 or validate_extended(root) != 9:
        raise ValueError("runtime validation failed")
    canonical = json.dumps(portable, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _plain(path, directory=False):
    info = path.lstat()
    return not (getattr(info, "st_file_attributes", 0) & 0x400) and (
        stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))


def extract_validated(source, root):
    """Extract to a fresh private directory owned by the caller."""
    root = Path(root)
    if not _plain(root, directory=True) or any(root.iterdir()):
        raise ValueError("staging directory must be empty")
    _read_archive(source, root, clip_contract())
    return validate_directory(root)


def validate_package(source):
    """Return a content identity after complete validation; installs nothing."""
    try:
        with tempfile.TemporaryDirectory(prefix="boncuk-pet-") as directory:
            root = Path(directory)
            return extract_validated(source, root)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, OverflowError,
            SyntaxError, zipfile.BadZipFile, NotImplementedError,
            Image.DecompressionBombError) as exc:
        raise ValueError(f"invalid custom pet package: {exc}") from exc


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        print("PASS:", validate_package(args.archive))
    except ValueError as exc:
        parser.exit(1, f"FAIL: {exc}\n")

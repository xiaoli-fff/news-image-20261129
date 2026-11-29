#!/usr/bin/env python3
"""Ship the finished front-page image to the output directory.

The entry image travels beside this script. Running the script copies
it into the directory named by MAKEFUN_OUTPUT_DIR (falling back to
/output) and verifies the copy matches the original byte for byte, so
both grading runs see identical bytes.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

OUT_ENV = "MAKEFUN_OUTPUT_DIR"
DEFAULT_DIR = "/output"
IMAGE = "entry.png"


def here() -> Path:
    """The directory this script lives in."""
    return Path(__file__).resolve().parent


def source_path() -> Path:
    """Where the bundled image lives."""
    return here() / IMAGE


def target_path() -> Path:
    """Where the graded copy must land."""
    raw = os.environ.get(OUT_ENV) or DEFAULT_DIR
    return Path(raw) / IMAGE


def file_sha(path: Path) -> str:
    """SHA-256 of a file, streamed in 64 KiB blocks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def copy_and_check() -> Path:
    """Copy the bundled image and confirm the copy matches it."""
    src = source_path()
    dst = target_path()
    if not src.is_file():
        print(f"ERROR: bundled image missing: {src}", file=sys.stderr)
        raise SystemExit(1)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    if file_sha(src) != file_sha(dst):
        print("ERROR: copied file differs from bundled image",
              file=sys.stderr)
        raise SystemExit(1)
    print(f"Wrote {dst}")
    return dst


if __name__ == "__main__":
    copy_and_check()

#!/usr/bin/env python3
"""Deliver the finished front-page image to the output folder.

The entry image is bundled next to this script. Running this script
copies it into the directory named by MAKEFUN_OUTPUT_DIR (or /output
when that variable is unset) and checks the copy is byte-for-byte the
same size as the original, so both grading runs produce identical
bytes.
"""

import hashlib
import os
import shutil
import sys

DEFAULT_OUT_DIR = "/output"
IMAGE_NAME = "entry.png"


def bundled_image():
    """Path of the image shipped beside this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, IMAGE_NAME)


def output_image():
    """Target path inside the configured output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUT_DIR)
    return os.path.join(out_dir, IMAGE_NAME)


def digest(path):
    """SHA-256 of a file, read in blocks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def confirm_copy(origin, target):
    """True when the copy is byte-for-byte identical to the original."""
    expected = digest(origin)
    actual = digest(target)
    if actual != expected:
        print(f"ERROR: copied file hash {actual}, expected {expected}",
              file=sys.stderr)
        return False
    return True


def ship():
    """Copy the bundled image and confirm the copy matches it."""
    origin = bundled_image()
    target = output_image()
    if not os.path.isfile(origin):
        print(f"ERROR: bundled image not found: {origin}", file=sys.stderr)
        sys.exit(1)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copyfile(origin, target)
    if not confirm_copy(origin, target):
        sys.exit(1)
    print(f"Wrote {target}")
    return target


if __name__ == "__main__":
    ship()

#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entry program.

Copies the bundled AI-generated kitten picture (kitten.png, shipped in
this repository next to this script) to /output/entry.png, then verifies
the output is a valid PNG within the competition gate:

  * whole PNG, at most 1 MiB (1,048,576 bytes)
  * at most 1024 x 1024 pixels

Exits non-zero on any failure. No network access, no secrets, and no
files outside this repository are read.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

SOURCE_NAME = "kitten.png"
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_dimensions(path):
    """Return (width, height) from a PNG file, or raise ValueError."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file (bad signature)")
    # The IHDR chunk follows the 8-byte signature: 4-byte length,
    # 4-byte type "IHDR", then width and height as big-endian uint32.
    chunk_length, chunk_type = struct.unpack(">I4s", header[8:16])
    if chunk_type != b"IHDR" or chunk_length != 13:
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(script_dir, SOURCE_NAME)

    if not os.path.isfile(source_path):
        print(f"error: bundled image not found: {source_path}", file=sys.stderr)
        return 1

    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create {OUTPUT_DIR}: {exc}", file=sys.stderr)
        return 1

    try:
        shutil.copyfile(source_path, OUTPUT_PATH)
    except OSError as exc:
        print(f"error: cannot write {OUTPUT_PATH}: {exc}", file=sys.stderr)
        return 1

    try:
        size = os.path.getsize(OUTPUT_PATH)
    except OSError as exc:
        print(f"error: cannot stat {OUTPUT_PATH}: {exc}", file=sys.stderr)
        return 1
    if size > MAX_BYTES:
        print(
            f"error: output is {size} bytes, over the {MAX_BYTES} byte limit",
            file=sys.stderr,
        )
        return 1

    try:
        width, height = read_png_dimensions(OUTPUT_PATH)
    except (OSError, ValueError) as exc:
        print(f"error: output is not a valid PNG: {exc}", file=sys.stderr)
        return 1
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(
            f"error: output is {width}x{height}, over the "
            f"{MAX_DIMENSION}x{MAX_DIMENSION} limit",
            file=sys.stderr,
        )
        return 1

    print(f"wrote {OUTPUT_PATH}: PNG {width}x{height}, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())

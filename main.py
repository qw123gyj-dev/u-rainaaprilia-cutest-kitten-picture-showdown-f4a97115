#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entry program.

Copies the bundled AI-generated kitten picture (kitten.png, shipped in
this repository next to this script) to /output/entry.png, then verifies
the output is a valid PNG within the competition gate:

  * whole PNG, at most 1 MiB (1,048,576 bytes)
  * at most 1024 x 1024 pixels
  * RGB or RGBA color (IHDR color type 2 or 6), 8 or 16 bit depth

Pass --verify to skip copying and instead re-read /output/entry.png,
byte-compare it against the bundled source, and print a one-line summary.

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


ALLOWED_COLOR_TYPES = {2: "RGB", 6: "RGBA"}
ALLOWED_BIT_DEPTHS = {8, 16}


def read_png_dimensions(path):
    """Return (width, height, bit_depth, color_type) from a PNG file.

    Raises ValueError on a bad signature, a missing IHDR chunk, or an
    unsupported color type / bit depth.
    """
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
    bit_depth = header[24]
    color_type = header[25]
    if color_type not in ALLOWED_COLOR_TYPES:
        raise ValueError(
            f"unsupported PNG color type {color_type} "
            f"(only RGB/2 and RGBA/6 allowed)"
        )
    if bit_depth not in ALLOWED_BIT_DEPTHS:
        raise ValueError(
            f"unsupported PNG bit depth {bit_depth} (only 8 or 16 allowed)"
        )
    return width, height, bit_depth, color_type


def verify_output(source_path, output_path):
    """Byte-compare the written output against the source.

    Returns (ok, message): ok is True only when the two files are
    byte-identical.
    """
    with open(source_path, "rb") as handle:
        source_bytes = handle.read()
    with open(output_path, "rb") as handle:
        output_bytes = handle.read()
    if source_bytes != output_bytes:
        return False, (
            f"output differs from source "
            f"({len(output_bytes)} vs {len(source_bytes)} bytes)"
        )
    return True, (
        f"verified: {output_path} is byte-identical to {source_path} "
        f"({len(output_bytes)} bytes)"
    )


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(script_dir, SOURCE_NAME)

    if not os.path.isfile(source_path):
        print(f"error: bundled image not found: {source_path}", file=sys.stderr)
        return 1

    if "--verify" in sys.argv[1:]:
        # Re-read the already-written output and byte-compare it with
        # the bundled source; do not copy anything.
        if not os.path.isfile(OUTPUT_PATH):
            print(f"error: nothing to verify: {OUTPUT_PATH} missing",
                  file=sys.stderr)
            return 1
        try:
            width, height, bit_depth, color_type = read_png_dimensions(
                OUTPUT_PATH
            )
            ok, message = verify_output(source_path, OUTPUT_PATH)
        except (OSError, ValueError) as exc:
            print(f"error: verify failed: {exc}", file=sys.stderr)
            return 1
        color_name = ALLOWED_COLOR_TYPES[color_type]
        print(
            f"{message}; PNG {width}x{height}, "
            f"{color_name} {bit_depth}-bit"
        )
        return 0 if ok else 1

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
        width, height, bit_depth, color_type = read_png_dimensions(OUTPUT_PATH)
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

    color_name = ALLOWED_COLOR_TYPES[color_type]
    print(
        f"wrote {OUTPUT_PATH}: PNG {width}x{height}, "
        f"{color_name} {bit_depth}-bit, {size} bytes"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

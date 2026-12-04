#!/usr/bin/env python3
"""Entry program for "Sum up 3 December's world news in one image".

The picture itself was drawn at build time by draw_entry.py (kept in
this repository) and committed as entry.png. This program, which uses
only the Python standard library, places that image where the grader
expects it:

  1. the first command-line argument, when one is given;
  2. $MAKEFUN_OUTPUT_DIR/entry.png, when that variable is set;
  3. /output/entry.png, when /output exists (the make.fun grader);
  4. entry.png in the current directory otherwise.

Before copying, it checks the PNG signature, the dimensions in the
IHDR chunk (at most 1024x1024) and the file size (at most 1 MiB),
then walks every chunk verifying its CRC and requiring a final IEND,
so a truncated or corrupt image is refused instead of written. Both
grader runs therefore write byte-identical output.
"""

import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
MAX_BYTES = 1048576
MAX_SIDE = 1024


def check_png(data):
    if len(data) > MAX_BYTES:
        raise SystemExit("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png does not start with the PNG signature")
    if data[12:16] != b"IHDR":
        raise SystemExit("entry.png has no IHDR chunk after the signature")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit("entry.png is %dx%d, over the 1024 limit" % (width, height))
    pos = 8
    seen_iend = False
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(data):
            raise SystemExit("entry.png chunk %r runs past the end of the file" % kind)
        (crc,) = struct.unpack(">I", data[end:end + 4])
        if zlib.crc32(data[pos + 4:end]) & 0xFFFFFFFF != crc:
            raise SystemExit("entry.png chunk %r fails its CRC" % kind)
        pos = end + 4
        if kind == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        raise SystemExit("entry.png has no IEND chunk; the image is truncated")
    if pos != len(data):
        raise SystemExit("entry.png has %d trailing bytes after IEND" % (len(data) - pos))
    return width, height


def output_path():
    if len(sys.argv) > 1:
        return sys.argv[1]
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        return os.path.join(out_dir, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(os.getcwd(), "entry.png")


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    width, height = check_png(data)
    dest = output_path()
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    print("wrote %s (%dx%d, %d bytes)" % (dest, width, height, len(data)))


if __name__ == "__main__":
    main()

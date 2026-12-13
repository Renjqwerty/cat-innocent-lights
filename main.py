"""One Image: The Cat Is Innocent.

Writes the entry picture to /output/entry.png: a cat sitting like a saint,
wrapped in every fairy light the (now dark) Christmas tree used to have.
"""
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "assets", "innocent-cat.jpg")
OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
OUT = os.path.join(OUT_DIR, "entry.png")

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read width and height from a JPEG's SOF marker (stdlib only)."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG")
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no SOF marker found")


def main() -> None:
    with open(SOURCE, "rb") as f:
        data = f.read()
    width, height = jpeg_size(data)
    if len(data) > MAX_BYTES or width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"image out of limits: {len(data)} bytes, {width}x{height}")
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    print(f"wrote {OUT}: {width}x{height}, {len(data)} bytes")


if __name__ == "__main__":
    main()

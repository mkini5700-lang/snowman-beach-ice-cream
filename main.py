#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

make.fun entry for
u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.

The picture (snowman.jpg, shipped beside this file) is a gouache
storybook scene: a big snowman in a striped vendor cap, red bow tie
and a blank first-day badge stands in his own melt puddle on a sunny
beach, one coal eye sliding down his blushing cheek and his carrot
nose wilting, yet he forces a huge gritted professional grin, gives
a brave thumbs-up, and hands a perfect two-scoop cone to a delighted
kid. A comically tiny parasol shades one lump of his head while the
blazing sun, striped ice-cream cart and turquoise sea sell the joke:
he is absolutely fine, he insists, while melting.

The gate wants /output/entry.png to hold a whole PNG or JPEG, at
most 1 MiB (1,048,576 bytes) and exactly 1024x1024 pixels. This
program therefore checks its own artwork before writing anything --
byte count, sha256 against the recorded digest, and dimensions
parsed from the image header with the standard library only (no PIL
needed in the grading sandbox) -- then writes atomically: a temp
file in the destination directory, fsynced, chmodded 0o644 *before*
the rename (mkstemp creates 0o600, which a grader running as another
user could not read), renamed over entry.png, the directory fsynced,
and the result read back and compared byte for byte and by mode.

Output directory, first match wins: $MAKEFUN_OUTPUT_DIR, then
$OUTPUT_DIR, then /output, then the current working directory.

Run it:  python3 main.py
"""

import hashlib
import os
import stat
import struct
import tempfile
from pathlib import Path

# The artwork made for this entry: 1024x1024 JPEG, 420,402 bytes.
ARTWORK_FILE = Path(__file__).resolve().parent / "snowman.jpg"
ARTWORK_SHA256 = "71e74b740e35b1f33c00c1686ab34b3cd95047318eb09ec4ae2a86bc738717a3"

# The gate, exactly as published.
MAX_BYTES = 1_048_576  # 1 MiB
GATE_SIDE = 1024
ENTRY_NAME = "entry.png"
ENTRY_MODE = 0o644

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def _jpeg_dimensions(raw: bytes) -> tuple[int, int]:
    """(width, height) from a JPEG's start-of-frame segment.

    Walks the marker segments after SOI, tolerating 0xFF padding
    bytes between segments. The first SOF0/1/2 segment carries
    precision, height, then width. Raises ValueError on anything
    that is not a well-formed stream, which doubles as a wholeness
    check: a truncated file runs out of segments, and a complete
    one must still end with the EOI marker.
    """
    if raw[:2] != b"\xff\xd8":
        raise ValueError("missing JPEG start-of-image marker")
    if raw[-2:] != b"\xff\xd9":
        raise ValueError("missing JPEG end-of-image marker (truncated?)")
    pos = 2
    while pos + 4 <= len(raw):
        if raw[pos] != 0xFF:
            raise ValueError(f"expected marker at byte {pos}")
        marker = raw[pos + 1]
        if marker == 0xFF:  # padding byte before a marker
            pos += 1
            continue
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2  # standalone markers carry no length field
            continue
        (length,) = struct.unpack(">H", raw[pos + 2 : pos + 4])
        if length < 2 or pos + 2 + length > len(raw):
            raise ValueError("truncated JPEG segment")
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            height, width = struct.unpack(">HH", raw[pos + 5 : pos + 9])
            return width, height
        if marker == 0xDA:  # start of scan: frame header precedes it
            break
        pos += 2 + length
    raise ValueError("no JPEG start-of-frame segment found")


def _png_dimensions(raw: bytes) -> tuple[int, int]:
    """(width, height) from a PNG's IHDR chunk, IEND required."""
    if not raw.startswith(_PNG_SIGNATURE):
        raise ValueError("missing PNG signature")
    if not raw.endswith(_PNG_IEND):
        raise ValueError("missing PNG IEND chunk (truncated?)")
    # Signature (8) + chunk length (4) + "IHDR" (4), then width/height.
    if raw[12:16] != b"IHDR" or len(raw) < 24:
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", raw[16:24])
    return width, height


def image_dimensions(raw: bytes) -> tuple[int, int]:
    """Dimensions of a whole PNG or JPEG; ValueError otherwise."""
    if raw.startswith(_PNG_SIGNATURE):
        return _png_dimensions(raw)
    return _jpeg_dimensions(raw)


def check_gate(raw: bytes) -> tuple[int, int]:
    """Refuse to write anything that would fail the bounty gate."""
    if not raw:
        raise SystemExit("snowman.jpg is empty")
    if len(raw) > MAX_BYTES:
        raise SystemExit(f"artwork is {len(raw)} bytes, over the 1 MiB gate")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != ARTWORK_SHA256:
        raise SystemExit(
            f"snowman.jpg sha256 {digest} != recorded {ARTWORK_SHA256}; "
            "the shipped artwork is not the picture this entry was built with"
        )
    try:
        width, height = image_dimensions(raw)
    except ValueError as exc:
        raise SystemExit(f"snowman.jpg is not a whole PNG/JPEG: {exc}") from exc
    if (width, height) != (GATE_SIDE, GATE_SIDE):
        raise SystemExit(
            f"artwork is {width}x{height}, gate wants {GATE_SIDE}x{GATE_SIDE}"
        )
    return width, height


def resolve_output_dir() -> Path:
    """MAKEFUN_OUTPUT_DIR, then OUTPUT_DIR, then /output, then cwd."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(var)
        if value:
            return Path(value)
    output = Path("/output")
    if output.is_dir() or os.access("/", os.W_OK):
        return output
    return Path.cwd()


def _fsync_dir(path: Path) -> None:
    """Best-effort fsync of a directory so the rename itself is durable."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def write_entry(raw: bytes) -> Path:
    """Write entry.png atomically, then prove bytes and mode on disk."""
    out_dir = resolve_output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / ENTRY_NAME
    fd, tmp_name = tempfile.mkstemp(
        dir=str(out_dir), prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        # mkstemp makes 0o600; the grader may run as another user, so
        # widen to 0o644 before the rename, never after it.
        os.chmod(tmp_name, ENTRY_MODE)
        os.replace(tmp_name, out_path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    _fsync_dir(out_dir)
    written = out_path.read_bytes()
    if written != raw:
        raise SystemExit("entry.png on disk does not match snowman.jpg")
    mode = stat.S_IMODE(out_path.stat().st_mode)
    if mode != ENTRY_MODE:
        raise SystemExit(f"entry.png mode is {mode:04o}, expected {ENTRY_MODE:04o}")
    return out_path


def main() -> None:
    raw = ARTWORK_FILE.read_bytes()
    width, height = check_gate(raw)
    entry_path = write_entry(raw)
    print(
        f"wrote {entry_path} ({len(raw)} bytes, {width}x{height}, "
        f"sha256 {ARTWORK_SHA256})"
    )


if __name__ == "__main__":
    main()

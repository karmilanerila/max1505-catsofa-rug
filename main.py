#!/usr/bin/env python3
"""Entry program: Sweeping It Under the Rug.

An orange tabby, caught mid-sweep with a tiny broom and a tuft of
stuffing on its head, stares innocently at the camera while the cream
rug bulges enormously with hidden sofa stuffing and the torn teal sofa
bursts behind it. One cover-up device, readable at thumbnail size.
"""

TITLE = "Sweeping It Under the Rug"
DESCRIPTION = (
    "The cat definitely did not touch the sofa. It is merely sweeping, "
    "innocently, beside a rug that happens to bulge with stuffing."
)

JPEG_MAGIC = b"\xff\xd8\xff"


def validate_format(data: bytes) -> None:
    """Brief gate: the entry file must really be a JPEG."""
    if not data.startswith(JPEG_MAGIC):
        raise SystemExit("entry.jpg is not a JPEG (bad magic bytes)")
    if not data.endswith(b"\xff\xd9"):
        raise SystemExit("entry.jpg is truncated (no JPEG EOI marker)")


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC2):  # SOF0 baseline / SOF2 progressive
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    raise SystemExit("entry.jpg has no JPEG start-of-frame segment")


MAX_DIMENSION = 1024
MAX_BYTES = 1_048_576  # 1 MiB


def enforce_gate(data: bytes) -> tuple[int, int]:
    """Resize guard: refuse anything outside the brief's format gate.

    The candidate is already 1024x1024, so no resampling is needed;
    oversized inputs fail loudly instead of being silently degraded.
    """
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.jpg too large: {len(data)} > {MAX_BYTES} bytes")
    width, height = jpeg_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise SystemExit(f"entry.jpg too big: {width}x{height} > 1024x1024")
    if width == 0 or height == 0:
        raise SystemExit("entry.jpg has zero dimension")
    return width, height


from pathlib import Path

OUTPUT_PATH = Path("/output/entry.png")


def write_output(data: bytes) -> Path:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(data)
    return OUTPUT_PATH


def qc_output(path: Path, expected_bytes: int) -> tuple[int, int, int]:
    """Re-read the written file and verify byte count and dimensions."""
    written = path.read_bytes()
    validate_format(written)
    width, height = enforce_gate(written)
    if len(written) != expected_bytes:
        raise SystemExit(f"output byte mismatch: {len(written)} != {expected_bytes}")
    return len(written), width, height


def main() -> None:
    src = Path(__file__).with_name("entry.jpg")
    data = src.read_bytes()
    validate_format(data)
    enforce_gate(data)
    dst = write_output(data)
    size, width, height = qc_output(dst, len(data))
    print(f"{TITLE}: wrote {dst} ({size} bytes, {width}x{height} JPEG)")


if __name__ == "__main__":
    main()

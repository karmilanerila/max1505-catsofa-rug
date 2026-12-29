#!/usr/bin/env python3
"""Write the entry image.

Concept: sweeping it under the rug. An orange tabby, caught mid-sweep
with a tiny broom and a tuft of stuffing on its head, stares innocently
at the camera while the cream rug bulges enormously with hidden sofa
stuffing and the torn teal sofa bursts behind it. One cover-up device,
readable at thumbnail size.
"""
import shutil
from pathlib import Path

MAX_BYTES = 1_048_576  # gate: at most 1 MiB, 1024x1024 PNG or JPEG


def main() -> None:
    src = Path(__file__).with_name("entry.jpg")
    data = src.read_bytes()
    if not data.startswith(b"\xff\xd8\xff"):
        raise SystemExit("entry.jpg is not a JPEG")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.jpg too large: {len(data)} bytes")
    dst = Path("/output/entry.png")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    print(f"wrote {dst} ({dst.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

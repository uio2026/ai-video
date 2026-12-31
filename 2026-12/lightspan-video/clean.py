"""Remove only the known generated outputs in this project."""

import sys
from pathlib import Path

root = Path(__file__).resolve().parent
original = (
    "build/picture.mp4",
    "build/proof.jpg",
    "out/Lightspan.mp4",
    "out/Lightspan-compact.mp4",
    "out/Two Shores.wav",
    "out/cover.jpg",
    "out/cover-vertical.jpg",
)
extended = (
    "build/extended.mp4",
    "build/finale.mp4",
    "build/prefix.mp4",
    "build/reels.txt",
    "out/Lightspan-Extended.mp4",
    "out/Lightspan-Extended-compact.mp4",
    "out/Two Shores - Extended.wav",
    "out/extended/cover.jpg",
    "out/extended/cover-vertical.jpg",
)
for name in original if "original" in sys.argv else extended:
    file = root / name
    if file.parent.resolve() != file.parent or file.is_symlink():
        raise ValueError(f"Unexpected path for {name}")
    file.unlink(missing_ok=True)

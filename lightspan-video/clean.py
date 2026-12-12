"""Remove only the known generated outputs in this project."""

from pathlib import Path

root = Path(__file__).resolve().parent
for name in (
    "build/picture.mp4",
    "build/proof.jpg",
    "out/Lightspan.mp4",
    "out/Lightspan-compact.mp4",
    "out/Two Shores.wav",
    "cover.jpg",
    "cover-vertical.jpg",
):
    file = root / name
    if file.parent.resolve() != file.parent or file.is_symlink():
        raise ValueError(f"Unexpected path for {name}")
    file.unlink(missing_ok=True)

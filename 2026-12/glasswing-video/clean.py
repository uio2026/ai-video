from pathlib import Path

root = Path(__file__).resolve().parent
names = [
    "build/bands.npy",
    "build/proof.jpg",
    "out/cover.jpg",
    "out/cover-vertical.jpg",
    "out/Glasswing.mp4",
    "out/Glasswing-compact.mp4",
    "out/Glasswing.wav",
    "out/Glasswing.mp3",
]
for name in names:
    p = root / name
    if p.resolve() != p or p.is_symlink():
        raise ValueError(name)
    p.unlink(missing_ok=True)

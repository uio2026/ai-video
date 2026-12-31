from pathlib import Path

root = Path(__file__).resolve().parent
files = [
    "out/cover.jpg",
    "out/cover-vertical.jpg",
    "out/What-Is-Art.mp4",
    "out/What-Is-Art-compact.mp4",
    "out/subtitles/en.srt",
    "out/subtitles/zh.srt",
    "out/Window.wav",
    "build/film.mp4",
    "build/check.jpg",
]
for item in ["town0", "town1", "town2", "house", "still", "bridge", "train", "tower", "wires"]:
    files.append("build/" + item + ".png")
for name in files:
    p = root / name
    if p.is_symlink() or p.resolve() != p:
        raise ValueError(name)
    p.unlink(missing_ok=True)

from pathlib import Path

root = Path(__file__).resolve().parent
files = [
    "out/cover.jpg",
    "out/cover-vertical.jpg",
    "out/Neuschwanstein.mp4",
    "out/Neuschwanstein-compact.mp4",
    "out/subtitles/en.srt",
    "out/subtitles/zh.srt",
    "out/Ridge.wav",
    "build/film.mp4",
    "build/sample.jpg",
]
for name in files:
    p = root / name
    if p.is_symlink() or p.resolve() != p:
        raise ValueError(name)
    p.unlink(missing_ok=True)

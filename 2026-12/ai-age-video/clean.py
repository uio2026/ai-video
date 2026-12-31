"""Remove rendered output. Downloads (build/fonts, build/pictures, build/data) and speech (build/voice) stay."""

import os
import shutil
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
for name in ["out/cover.jpg", "out/cover-vertical.jpg", "build/picture.mp4", "build/parts.txt", "build/durations.json", "build/film.log",
             "build/voice_raw.wav", "build/mix_raw.wav", *[f"build/part{k}.mp4" for k in range(32)]]:
    Path(name).unlink(missing_ok=True)
for folder in ("out", "build/check"):
    if Path(folder).is_dir() and not Path(folder).is_symlink():
        shutil.rmtree(folder)
print("cleaned; downloads and speech kept in build/")

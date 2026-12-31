"""Remove rendered output. Downloads and speech stay."""

import os
import shutil
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
names = ["out/cover.jpg", "out/cover-vertical.jpg", "out/mix.wav", "out/Tenkabito.mp4", "out/Tenkabito-compact.mp4"]
names += [f"build/{n}" for n in ("picture.mp4", "picture.part.mp4", "durations.json", "map_color.png", "map_height.npy",
                                 "map_province.png", "letters.jpg", "bird.jpg")]
names += [f"build/{n}_raw.wav" for n in ("mix", "music", "scene", "voice")]
for name in names:
    Path(name).unlink(missing_ok=True)
for folder in ("build/check", "build/depth"):
    if Path(folder).is_dir() and not Path(folder).is_symlink():
        shutil.rmtree(folder)

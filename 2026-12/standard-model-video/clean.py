"""Remove rendered output. Downloads and speech stay."""

import os
import shutil
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
names = ["out/cover.jpg", "out/cover-vertical.jpg", "out/mix.wav", "out/StandardModel.mp4", "out/StandardModel-compact.mp4"]
names += [f"build/{n}" for n in ("picture.mp4", "parts.txt", *(f"part{k}.mp4" for k in range(8)), "durations.json", "score.log", "film.log", "verify.log", "readings.txt")]
names += [f"build/{n}_raw.wav" for n in ("mix", "music", "scene", "notes", "voice")]
for name in names:
    Path(name).unlink(missing_ok=True)
if Path("build/check").is_dir() and not Path("build/check").is_symlink():
    shutil.rmtree("build/check")

"""Remove rendered output. Downloads and speech stay. "frames" also removes the filmed table scenes."""

import os
import shutil
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
names = ["out/cover.jpg", "out/cover-vertical.jpg", "out/mix.wav", "out/Le-Nom-efface.mp4", "out/Le-Nom-efface-compact.mp4"]
names += [f"build/{n}" for n in ("picture.mp4", "parts.txt", "durations.json", "times.json", "mix_raw.wav", "voice_raw.wav")]
folders = ["build/parts", "build/look", "build/depth", "build/large"]
if "frames" in sys.argv:
    folders.append("build/table")
for name in names:
    Path(name).unlink(missing_ok=True)
for folder in folders:
    if Path(folder).is_dir() and not Path(folder).is_symlink():
        shutil.rmtree(folder)

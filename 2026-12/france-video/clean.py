"""Remove rendered output. Downloads, speech and the piano library stay."""

import os
import shutil
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
names = ["out/cover.jpg", "out/cover-vertical.jpg", "out/waltz_mix.wav", "build/picture.mp4", "build/picture.part.mp4",
         "build/mix_raw.wav", "build/music_raw.wav", "build/voice_raw.wav", "build/durations.json",
         "build/map_color.png", "build/map_height.npy"]
names += [f"out/Twelve-Days-in-France{t}.mp4" for t in ("", "-compact")]
for name in names:
    Path(name).unlink(missing_ok=True)
for folder in ("build/check", "build/depth"):
    if Path(folder).is_dir() and not Path(folder).is_symlink():
        shutil.rmtree(folder)

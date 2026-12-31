"""Remove rendered output. Downloads, working copies of pictures and footage, and speech stay."""

import os
import shutil
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
names = ["out/cover.jpg", "out/cover-vertical.jpg", "out/mix.wav", "out/How-the-World-Works.mp4", "out/How-the-World-Works_compressed.mp4"]
names += [f"build/{n}" for n in ("picture.mp4", "parts.txt", *(f"part{k}.mp4" for k in range(8)), "film.log", "mix_raw.wav", "voice_raw.wav")]
for name in names:
    Path(name).unlink(missing_ok=True)
if Path("build/check").is_dir() and not Path("build/check").is_symlink():
    shutil.rmtree("build/check")

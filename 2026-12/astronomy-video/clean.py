"""Remove rendered output. Downloads, speech and the star data stay."""

import os
import shutil
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
names = ["out/cover.jpg", "out/cover-vertical.jpg", "out/mix.wav", "out/Looking-Up.mp4", "out/Looking-Up-compact.mp4"]
names += [f"build/{n}" for n in ("picture.mp4", "parts.txt", *(f"part{k}.mp4" for k in range(8)), "film.log", "mix_raw.wav", "voice_raw.wav")]
for name in names:
    Path(name).unlink(missing_ok=True)
for p in Path("build").glob("spectrum_*.png"):
    p.unlink()
Path("build/pictures/planck_oval.png").unlink(missing_ok=True)
if Path("build/check").is_dir() and not Path("build/check").is_symlink():
    shutil.rmtree("build/check")

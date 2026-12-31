"""Remove rendered output. The downloads and the frost stay."""
import os, shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for f in ['out/cover.jpg', 'out/cover-vertical.jpg', 'out/cover-4x3.jpg', 'out/cover-3x4.jpg', 'out/The-Goat-Is-Late.mp4', *(f'build/{x}' for x in ('picture.mkv', 'picture.mp4', 'rough.mkv', 'mix.wav', 'premix.wav', 'stem-music.wav', 'stem-hours.wav', 'stem-foley.wav', 'render.log'))]: Path(f).unlink(missing_ok=True)
for d in ('build/parts', 'build/rough', 'build/check'):
    if Path(d).is_dir() and not Path(d).is_symlink(): shutil.rmtree(d)

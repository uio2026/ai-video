"""Remove rendered output. The downloads, the recorded speech and the demonstrations stay."""
import os, shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from script import NAME
for f in ['out/cover.jpg', 'out/cover-vertical.jpg', 'out/cover-4x3.jpg', 'out/cover-3x4.jpg', *Path('out').glob(f'{NAME}.*'), *Path('out/subtitles').glob(f'{NAME}.*'), *(f'build/{x}' for x in ('picture.mp4', 'mix.wav', 'premix.wav'))]: Path(f).unlink(missing_ok=True)
for d in ('build/parts', 'build/check', 'build/notes'):
    if Path(d).is_dir() and not Path(d).is_symlink(): shutil.rmtree(d)

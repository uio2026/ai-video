"""Remove rendered output. The downloaded typefaces stay."""
import os, shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
for f in ['out/cover.jpg', 'out/cover-vertical.jpg', 'out/cover-4x3.jpg', 'out/cover-3x4.jpg', 'out/The-Cloud-Shepherd.mp4', *(f'build/{x}' for x in ('picture.mkv', 'picture.mp4', 'mix.wav', 'premix.wav', 'render.log', 'noise.npy', 'sheet.jpg', 'still.jpg'))]: Path(f).unlink(missing_ok=True)
if Path('build/parts').is_dir() and not Path('build/parts').is_symlink(): shutil.rmtree('build/parts')

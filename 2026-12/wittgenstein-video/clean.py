"""Remove rendered output. Downloads (photographs, type, music, piano) and recorded speech stay."""
import os, shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); N = 'out/The-Fly-in-the-Bottle'
for f in ['out/cover.jpg', 'out/cover-vertical.jpg', 'out/cover-4x3.jpg', 'out/cover-3x4.jpg', N + '.mp4', N + '_compressed.mp4', *(f'out/subtitles/{Path(N).name}.{x}.srt' for x in ('en', 'zh', 'en-zh')), *(f'build/{x}' for x in ('picture.mkv', 'mix.wav', 'mix_raw.wav', 'music.wav', 'fx.wav', 'render.log'))]: Path(f).unlink(missing_ok=True)
for d in ('build/parts', 'build/check'):
    if Path(d).is_dir() and not Path(d).is_symlink(): shutil.rmtree(d)

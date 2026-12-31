"""Remove rendered output. Downloads, recorded speech and the toy frames stay; `python clean.py toys` removes the toy frames too."""
import os, shutil, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent); N = 'out/Dont-Stop-the-Line'
for f in ['out/cover.jpg', 'out/cover-vertical.jpg', N + '.mp4', *(f'out/subtitles/{Path(N).name}.{x}.srt' for x in ('en', 'zh', 'en-zh')), *(f'build/{x}' for x in ('picture.mkv', 'mix.wav', 'premix.wav', 'cover_wide.png', 'cover_tall.png', 'chapters.txt'))]: Path(f).unlink(missing_ok=True)
for d in ('build/parts', 'build/look', 'build/clips', *(('build/toys',) if 'toys' in sys.argv else ())):
    if Path(d).is_dir() and not Path(d).is_symlink(): shutil.rmtree(d)

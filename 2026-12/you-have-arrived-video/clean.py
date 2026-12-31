"""Removes what the build made. Downloads and recorded voices stay, because they take longest; add 'all' to remove those too."""
import shutil, sys, pathlib
H = pathlib.Path(__file__).resolve().parent; B = H / 'build'
go = [B / 'parts', B / 'parts.txt', B / 'check', B / 'mesh', B / 'mix.wav', *B.glob('stem-*'), H / 'out', H / 'out/cover.jpg', H / 'out/cover-vertical.jpg', H / 'out/cover-4x3.jpg', H / 'out/cover-3x4.jpg', H / '__pycache__']
if 'all' in sys.argv[1:]: go += [B / 'voice', B / 'models', B / 'fonts', B / 'sf']
for p in go:
    if p.is_dir(): shutil.rmtree(p)
    elif p.exists(): p.unlink()
    else: continue
    print('removed', p.relative_to(H))

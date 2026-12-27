"""Remove the rebuildable intermediates in build/. Never touches assets/ (downloads, recorded voice),
the exports in out/ or the covers."""

import shutil
from pathlib import Path

root = Path(__file__).resolve().parent
build = root / "build"
if build.is_symlink() or (build.exists() and build.resolve().parent != root):
    raise SystemExit("Refusing to clean a redirected build directory")
for name in ["mix.wav", "mix_raw.wav", "timeline.json", "test.mp4", "sound.log", "render.log"]:
    (build / name).unlink(missing_ok=True)
for sub in ["frames", "plates"]:
    d = build / sub
    if d.is_dir() and not d.is_symlink():
        shutil.rmtree(d)
print("cleaned build/ (assets/, out/ and covers kept)")

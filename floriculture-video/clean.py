"""Only remove reproducible intermediates. Preserve source material and all deliverables."""
from pathlib import Path

root = Path(__file__).resolve().parent
d = root / 'build'
if d.resolve() != d:
    raise SystemExit('Refusing a redirected build directory')
for pattern in ['timeline.json','mix.wav','proof[0-9][0-9].jpg','sheet.jpg','ssim.log']:
    for path in d.glob(pattern):
        if path.is_file() and not path.is_symlink():
            path.unlink()

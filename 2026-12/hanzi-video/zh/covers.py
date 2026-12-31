"""The covers of the Chinese edition: python covers.py [16x9 9x16 4x3 3x4]. The same shell, the new title, and the label from the packet."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.append(str(HERE.parent))
from PIL import Image
from script import TITLE
import matter as M
SIZE = {'16x9': (1920, 1080, 'cover.jpg'), '9x16': (1080, 1920, 'cover-vertical.jpg'), '4x3': (1440, 1080, 'cover-4x3.jpg'), '3x4': (1080, 1440, 'cover-3x4.jpg')}
# turtle x, y, size | small line x, y, size | large line x, y, size | red label x, y, size
PLACE = {'16x9': (400, 540, 960, 1320, 300, 166, 1320, 665, 470, 742, 870, 88), '9x16': (540, 600, 1000, 540, 1240, 160, 540, 1570, 470, 905, 300, 104),
         '4x3': (300, 540, 860, 960, 330, 138, 960, 660, 400, 505, 865, 76), '3x4': (540, 440, 720, 540, 905, 156, 540, 1180, 400, 900, 230, 84)}


def row(q, x, y, z, gap):
    for i, ch in enumerate(q): X = x + (i - (len(q) - 1) / 2) * z * gap; M.carve(f'{ch}@kaib', X, y, z, stain=.95); M.glyph(f'{ch}@kaib', X, y, z, '#1c0f07', .55)
def draw(k):
    M.begin(3.)
    with M.on('body'): M.rect(-50, -50, M.W + 100, M.H + 100, 'white')
    tx, ty, tz, sx, sy, sz, bx, by, bz, lx, ly, lz = PLACE[k]; M.carve('龜-oracle', tx, ty, tz, stain=.85); row(TITLE[0], sx, sy, min(sz, sz * 6 / len(TITLE[0])), 1.0); row(TITLE[1], bx, by, min(bz, bz * 2 / len(TITLE[1])), .98)
    M.rect(lx - lz * .72, ly - lz * 1.22, lz * 1.44, lz * 2.44, '#c5332a', .97); M.text('龍', lx, ly - lz * .12, lz, '#f7e6c0', f='kaib'); M.text('骨', lx, ly + lz * .96, lz, '#f7e6c0', f='kaib')
    return M.finish('bone', light=(.55, .0, .7) if M.W > M.H else (.12, .12, .8), lcol=(1.4, 1.2, .95), cam=(0, 0, 0, 1.02), seed=8.)


if __name__ == '__main__':
    if len(sys.argv) != 2: [q.wait() for q in [subprocess.Popen([sys.executable, __file__, k]) for k in sys.argv[1:] or SIZE]]; sys.exit()
    k = sys.argv[1]; M.W, M.H, out = SIZE[k]; im = Image.fromarray(draw(k)[..., :3].copy()); to = HERE.parent / 'out/zh' / out; to.parent.mkdir(parents=True, exist_ok=True); im.save(to, quality=94, subsampling=0); print(out, im.size)

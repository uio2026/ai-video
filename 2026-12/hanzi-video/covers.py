"""The covers: python covers.py. A turtle shell with the title cut into it, drawn by the film's own engine at two shapes."""
import subprocess, sys
from PIL import Image
import matter as M
TALL = 'tall' in sys.argv
if TALL: M.W, M.H = 1080, 1920                               # before anything is drawn
import scenes as S


def cut(s, x, y, z):
    with M.on('cut'): M.text(s, x, y, z, 'carve', 1)
    M.text(s, x, y, z, '#24140a', .85)
def draw():
    M.begin(3.); S.sheet_()
    if TALL:
        M.carve('龜-oracle', 540, 620, 1010, stain=.85); cut('DRAGON', 540, 1350, 222); cut('BONES', 540, 1560, 222); [M.carve(f'{g}@kaib', 440 + 200 * i, 1735, 190, stain=.9) for i, g in enumerate('龍骨')]
        return M.finish('bone', light=(.12, .12, .8), lcol=(1.4, 1.2, .95), cam=(0, 0, 0, 1.02), seed=8.)
    M.carve('龜-oracle', 430, 540, 1010, stain=.85); cut('DRAGON', 1320, 400, 232); cut('BONES', 1320, 640, 232); [M.carve(f'{g}@kaib', 1215 + 210 * i, 830, 200, stain=.9) for i, g in enumerate('龍骨')]
    return M.finish('bone', light=(.55, .0, .7), lcol=(1.4, 1.2, .95), cam=(0, 0, 0, 1.02), seed=8.)


if __name__ == '__main__':
    out = 'cover-vertical.jpg' if TALL else 'cover.jpg'; im = Image.fromarray(draw()[..., :3].copy()); im.save(M.HERE / out, quality=94, subsampling=0); print(out, im.size)
    if not TALL: subprocess.run([sys.executable, __file__, 'tall'], check=True)

"""The four covers, each composed for its shape from the film's own rope. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
from PIL import Image
from scenes import *
def words(p, x, y, size, gap):
    """The title in one line (gap 0) or in three."""
    x0 = x
    for tx, col in (('Left', CORAL), ('Over', INK), ('Right', NAVY)):
        w = p.text(tx, x, y, size, col, 1, wght=780)
        if gap: y += gap
        else: x += w + size * .24
    if gap: p.text('左压右', x + size * .05, y - gap + size * .66, size * .40, INK, .85, zh=True, wght=650)
    else: p.text('左压右', x0 + size * .04, p.im.shape[0] - size * .42, size * .52, INK, .85, zh=True, wght=650)
K = lambda: ropes('reef', 259)
C = {'16x9': ('out/cover.jpg', (1920, 1080), dict(eye=(-2.5, -19, 22), look=(-.5, 3.1, 0), fov=41, ground=-6), (110, 270, 210, 0)),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), dict(eye=(-2, -21, 26), look=(-.4, 3.4, 0), fov=40, ground=-6), (80, 250, 160, 0)),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), dict(eye=(0, -25, 32), look=(.4, 10.5, 0), fov=47, ground=-6), (80, 240, 215, 200)),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), dict(eye=(0, -27, 35), look=(.4, 13, 0), fov=54, ground=-6), (80, 380, 270, 252))}
if __name__ == '__main__':
    for k in sys.argv[1:] or C: n, size, v, w = C[k]; im, _ = draw(K(), size=size, time=2., **v); p = Page(im); words(p, *w); Image.fromarray(p.done()).save(HERE / n, quality=94, subsampling=0); print(n)

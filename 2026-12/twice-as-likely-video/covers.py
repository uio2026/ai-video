"""The four covers, each composed for its shape: the title in rice, with one red grain for the dot of each i. python covers.py [16x9 9x16 4x3 3x4]"""
import sys
import numpy as np
from PIL import Image
from look import *
from rice import Mask, lay, tittle
from scenes import cam
H_ = 7.2                                                       # small letters and near, so that every grain can be seen
def grains(make, seed=5):
    m = Mask(70, 60); dots = make(m); m.sdf(); n = int(.74 * m.area / (4 * HALF * RAD + np.pi * RAD ** 2)); P = lay(m, n, seed, dots, 600); r = np.zeros(n, 'f4'); r[:len(dots)] = 1; return np.concatenate([P, np.zeros((n, 1))], 1), r
def two(m):
    m.text('Twıce as', 0, .9, H_, space=.42); X = tittle(m, 0); m.text('Lıkely', -4.35, -7.6, H_, space=.42); X += tittle(m, 0); return [(X[0], .9 + H_ * .955, 1.45), (X[1], -7.6 + H_ * .955, 1.7)]
def three(m):
    m.text('Twıce', 0, 9.4, H_, space=.42); X = tittle(m, 0); m.text('as', 0, 1.0, H_, space=.42); m.text('Lıkely', 0, -7.4, H_, space=.42); X += tittle(m, 0); return [(X[0], 9.4 + H_ * .955, 1.45), (X[1], -7.4 + H_ * .955, 1.7)]
zh = lambda *q: tuple((tx, x, y, h, .5, 800, 'NotoSansSC') for tx, x, y, h in q)
C = {'16x9': ('out/cover.jpg', (1920, 1080), two, dict(x=0, y=-.1, wide=36.5, tilt=24), zh(('风险', 11.6, -3.6, 2.35), ('翻倍', 11.6, -7.1, 2.35))),
     '4x3': ('out/cover-4x3.jpg', (1440, 1080), two, dict(x=0, y=.1, wide=46, tilt=20), zh(('风险', 11.6, -3.6, 2.35), ('翻倍', 11.6, -7.1, 2.35))),
     '3x4': ('out/cover-3x4.jpg', (1080, 1440), three, dict(x=0, y=1.1, wide=60, tilt=15), zh(('风险翻倍', 0, -13.2, 2.7),)),
     '9x16': ('out/cover-vertical.jpg', (1080, 1920), three, dict(x=0, y=.9, wide=81, tilt=15), zh(('风险翻倍', 0, -13.8, 3.0),))}
if __name__ == '__main__':
    done = {}
    for k in sys.argv[1:] or C:
        n, size, make, v, z = C[k]
        if make not in done: done[make] = grains(make)
        P, r = done[make]; Image.fromarray(shoot(P, **cam(**v), red=r, size=size, area=(0, 1, 26), print_=words((0, 0, 60), *z), aper=3)).save(HERE / n, quality=94, subsampling=0); print(n)

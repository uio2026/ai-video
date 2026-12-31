"""The covers, in the same room. python covers.py writes out/cover.jpg and out/cover-vertical.jpg."""
import subprocess, sys
import numpy as np
from PIL import Image
import table as T
TALL = 'tall' in sys.argv; NEW = next((k for k in sys.argv[1:] if k in ('4x3', '3x4')), None)     # python covers.py 4x3 3x4 draws only those
if TALL: T.W, T.H = 1080, 1920
if NEW: T.W, T.H = {'4x3': (1440, 1080), '3x4': (1080, 1440)}[NEW]
import scenes as S
from table import N, HOME, z
S.W, S.H = T.W, T.H


def draw():
    """One empty chair among lit ones, seen from the front, with the title in the dark above."""
    who = [z(k) for k in ('Al Si P Zn Ga Ge As Cu Se' if not TALL and NEW != '3x4' else 'Al Si P Zn Ga Ge As').split()]; P = S.only(who, lit=1.25); g = z('Ga'); P['lit'][g] = 0; P['card'][g] = N + 1; P['chair_z'][g] = .34; x, zz = HOME[g]
    P['chair'][[z('Al'), z('Si'), z('P')]] = 1
    if NEW: cam = ((x + .72, 1.62, zz + 2.62), (x + .62, 1.40, zz - .1), 36) if NEW == '4x3' else ((x + .32, 1.72, zz + 2.7), (x + .16, 1.52, zz - .1), 44)
    else: cam = ((x + .30, 1.75, zz + 2.75), (x + .10, 1.45, zz - .1), 50) if TALL else ((x + .9, 1.62, zz + 2.5), (x + .80, 1.36, zz - .1), 36)
    im = T.shoot(P, cam, 1.3, focus=2.45, ap=8, amb=(.018, .020, .028), expo=1.5); p = S.Pen(im); w = T.W
    if NEW == '4x3': p.text('The Empty Chairs', w / 2, 205, 162, S.IVORY, 1, sp=2); p.text('空着的座位', w / 2, 322, 84, S.GOLD, 1, 'zh', sp=22)
    elif NEW: p.text('The', w / 2, 170, 112, S.IVORY, 1); p.text('Empty', w / 2, 330, 190, S.IVORY, 1); p.text('Chairs', w / 2, 505, 190, S.IVORY, 1); p.text('空着的座位', w / 2, 1366, 96, S.GOLD, 1, 'zh', sp=20)
    elif TALL:
        p.text('The', w / 2, 260, 150, S.IVORY, 1); p.text('Empty', w / 2, 450, 230, S.IVORY, 1); p.text('Chairs', w / 2, 660, 230, S.IVORY, 1); p.text('空着的座位', w / 2, 1800, 118, S.GOLD, 1, 'zh', sp=22)
    else: p.text('The Empty Chairs', 110, 235, 190, S.IVORY, 1, align=0, sp=2); p.text('空着的座位', 118, 350, 84, S.GOLD, 1, 'zh', 0, sp=22)
    return im


if __name__ == '__main__':
    if len(sys.argv) > 2: [subprocess.run([sys.executable, __file__, k], check=True) for k in sys.argv[1:]]; sys.exit()
    out = f'out/cover-{NEW}.jpg' if NEW else 'out/cover-vertical.jpg' if TALL else 'out/cover.jpg'; im = Image.fromarray(draw()[..., [2, 1, 0]].copy()); im.save(T.HERE / out, quality=94, subsampling=0); print(out, im.size)
    if not TALL and not NEW: [subprocess.run([sys.executable, __file__, k], check=True) for k in ('tall', '4x3', '3x4')]

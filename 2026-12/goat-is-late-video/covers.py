"""The four covers. python covers.py 4x3 3x4 draws only those."""
import sys
import math
import cv2, numpy as np, skia
from PIL import Image
from scenes import *
from window import Stage, HERE
def cover(v, t, tall, new=False):
    """The Goat with the lantern and everything it ate, and a title that has stood still for too long."""
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); X = WX(3)
    if new and tall: v.cam(X, 0, 790, .05, -.03); gx, gy, k = X + 40, 232, 1.13
    elif new: v.cam(X, 6, 1270, .06, -.04); gx, gy, k = X - 248, 146, 1.50
    elif tall: v.cam(X, 0, 660, .05, -.03); gx, gy, k = X + 44, 212, 1.24
    else: v.cam(X, 6, 1560, .06, -.04); gx, gy, k = X - 312, 150, 1.84
    for s in (-1, 1): [flower(b, X + u, s * 460, 40, i) for i, u in enumerate((-620, -375, -125, 125, 375, 620))]; [cloud(b, X + s * 850, u, .55, s) for u in (-285, -95, 95, 285)]
    g = dict(lid=.24, look=(-.25, 0), neck=.05, head=-.04, tail=-.1, ear=.05); put(a, 'goat', gx, gy, 1, k, 24, 0, 1, eaten=tuple(HOLES), **g); mx, my = goat_mouth(g); hang(v, c, t, gx + mx * k + 6, gy + my * k + 6, .08, .86 * k, 46, 0, 1.5); v.expo = 1.25; v.vign = .7; v.room = 1.1
    f = lambda tx, s, y, x, w=0., font='Chango', tr=4., n=(): _word(b, tx, s, x, y, w, font, tr, n)
    if new and tall: f('The Goat', 88, -262, X); f('Is Late', 104, -160, X, n=((7, -59, 30),)); f('羊来晚了', 126, -24, X, 5, 'MaShanZheng', 11)
    elif new: f('The Goat', 86, -138, X + 298); f('Is Late', 104, -32, X + 298, n=((7, -60, 30),)); f('羊来晚了', 130, 128, X + 298, 5, 'MaShanZheng', 11)
    elif tall: f('The Goat', 74, -262, X); f('Is Late', 88, -168, X, n=((6, -50, 25),)); f('羊来晚了', 118, -30, X, 4.5, 'MaShanZheng', 10)
    else: f('The Goat', 106, -150, X + 362); f('Is Late', 128, -22, X + 362, n=((9, -73, 36),)); f('羊来晚了', 158, 168, X + 362, 6, 'MaShanZheng', 14)
def _word(b, tx, s, x, y, w, font, tr, bitten):
    q, _, L = glyphs(tx, s, font, tr); q = fat(q, w) if w else q
    with b.figure(14, x, y, 0, 1, None, 700): b.part(q); [b.cut(bites(L / 2 + dx, dy, r, math.pi, 5, 3), circ(L / 2 + r * .5, dy, r * .8)) for dx, dy, r in bitten]
def made(p): p.parent.mkdir(exist_ok=True); return p
def make(name, w, h, tall, new=False):
    st = Stage(w, h); im = st.draw(lambda v, t: cover(v, t, tall, new), 60.4, -8); Image.fromarray(im).save(made(HERE / name), quality=94, subsampling=0); print(name, im.shape)
if __name__ == '__main__':
    ALL = {'16x9': ('out/cover.jpg', 1920, 1080, False), '9x16': ('out/cover-vertical.jpg', 1080, 1920, True), '4x3': ('out/cover-4x3.jpg', 1440, 1080, False, True), '3x4': ('out/cover-3x4.jpg', 1080, 1440, True, True)}; [make(*ALL[k]) for k in sys.argv[1:] or ALL]

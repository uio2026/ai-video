"""Both covers. python covers.py"""
import math
import cv2, numpy as np, skia
from PIL import Image
from scenes import *
from window import Stage, HERE
def cover(v, t, tall):
    """The Goat with the lantern and everything it ate, and a title that has stood still for too long."""
    b, a, c = v.sheet(0), v.sheet(1), v.sheet(2); X = WX(3)
    if tall: v.cam(X, 0, 660, .05, -.03); gx, gy, k = X + 44, 212, 1.24
    else: v.cam(X, 6, 1560, .06, -.04); gx, gy, k = X - 312, 150, 1.84
    for s in (-1, 1): [flower(b, X + u, s * 460, 40, i) for i, u in enumerate((-620, -375, -125, 125, 375, 620))]; [cloud(b, X + s * 850, u, .55, s) for u in (-285, -95, 95, 285)]
    g = dict(lid=.24, look=(-.25, 0), neck=.05, head=-.04, tail=-.1, ear=.05); put(a, 'goat', gx, gy, 1, k, 24, 0, 1, eaten=tuple(HOLES), **g); mx, my = goat_mouth(g); hang(v, c, t, gx + mx * k + 6, gy + my * k + 6, .08, .86 * k, 46, 0, 1.5); v.expo = 1.25; v.vign = .7; v.room = 1.1
    f = lambda tx, s, y, x, w=0., font='Chango', tr=4., n=(): _word(b, tx, s, x, y, w, font, tr, n)
    if tall: f('The Goat', 74, -262, X); f('Is Late', 88, -168, X, n=((6, -50, 25),)); f('羊来晚了', 118, -30, X, 4.5, 'MaShanZheng', 10)
    else: f('The Goat', 106, -150, X + 362); f('Is Late', 128, -22, X + 362, n=((9, -73, 36),)); f('羊来晚了', 158, 168, X + 362, 6, 'MaShanZheng', 14)
def _word(b, tx, s, x, y, w, font, tr, bitten):
    q, _, L = glyphs(tx, s, font, tr); q = fat(q, w) if w else q
    with b.figure(14, x, y, 0, 1, None, 700): b.part(q); [b.cut(bites(L / 2 + dx, dy, r, math.pi, 5, 3), circ(L / 2 + r * .5, dy, r * .8)) for dx, dy, r in bitten]
def make(name, w, h, tall):
    st = Stage(w, h); im = st.draw(lambda v, t: cover(v, t, tall), 60.4, -8); Image.fromarray(im).save(HERE / name, quality=94, subsampling=0); print(name, im.shape)
if __name__ == '__main__': make('cover.jpg', 1920, 1080, False); make('cover-vertical.jpg', 1080, 1920, True)

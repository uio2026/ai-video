"""The four covers: python covers.py"""
import sys
import numpy as np
import pathlib
from PIL import Image
from pieces import *
HERE = pathlib.Path(__file__).resolve().parent; COL = ('b8322c', 'c8543a', 'c8962c', '3f7a6a', '4a5a9a'); ANG = (20, 70, 110, 45, 160)
def wide_f(N):
    [glyph(N, ch, 330 + 315 * i, 265, 318, COL[i], ang=ANG[i], step=8) for i, ch in enumerate('绣品的背面')]; ground(N, 930, '9fb08a', 'd0d4a8', 10); tree(N, 235, 925, .92, n=34, seed=7); at_(N, 640, 930, lady, **DAIYU, look=2, sad=1, arms=1, k=.98); at_(N, 890, 930, baoyu, k=1.0, look=-2); at_(N, 1130, 930, lady, **BAOCHAI, look=-2, k=.98, smile=1); at_(N, 1490, 930, liu, k=1.0); crab(N, 1310, 905, .8); mum(N, 1720, 850, 52, n=11); mum(N, 1790, 760, 40, 'c04a5a', 'f2b8ac', 9); petals(N, 14, 300, 860, 470, 900, 6)
def tall_f(N):
    [glyph(N, ch, 775 + 185 * (i % 3), 200, 182, COL[i], ang=ANG[i], step=6) for i, ch in enumerate('绣品的')]; [glyph(N, ch, 868 + 185 * i, 385, 182, COL[3 + i], ang=ANG[3 + i], step=6) for i, ch in enumerate('背面')]; ground(N, 950, '9fb08a', 'd0d4a8', 8); at_(N, 860, 950, lady, **DAIYU, look=2, sad=1, arms=1, k=.80); at_(N, 1085, 950, liu, k=.84); crab(N, 975, 930, .55); petals(N, 9, 690, 1240, 500, 900, 6)
def make(tall):
    w, h_ = (3414, 1920) if tall else (1920, 1080); L = Loom(w, h_); p = L.piece('cover', tall_f if tall else wide_f, None); im = L.show(1, p, cam=(960, 540), zoom=1.0, t=1.2, light=(-.45, -.55, .72)).copy();
    q = dict(p[4]); a = list(p); a[4] = {**q, 1: (1120, 470, 1120, 470)} if tall else {**q, 1: (1660, 520, 1660, 520)}; im = needle(im, tuple(a), 0., (960, 540), 1., .62, col='c8433a'); im = im[:, 1167:2247] if tall else im; n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def f_4x3(N):
    [glyph(N, ch, 960 + 266 * (i - 2), 265, 268, COL[i], ang=ANG[i], step=8) for i, ch in enumerate('绣品的背面')]; ground(N, 930, '9fb08a', 'd0d4a8', 10); tree(N, 372, 925, .84, n=34, seed=7); at_(N, 650, 930, lady, **DAIYU, look=2, sad=1, arms=1, k=.94); at_(N, 872, 930, baoyu, k=.96, look=-2); at_(N, 1090, 930, lady, **BAOCHAI, look=-2, k=.94, smile=1); at_(N, 1405, 930, liu, k=.96); crab(N, 1244, 905, .74); mum(N, 1590, 850, 46, n=11); petals(N, 14, 400, 820, 470, 900, 6)
def f_3x4(N):
    [glyph(N, ch, 740 + 220 * (i % 3), 180, 206, COL[i], ang=ANG[i], step=6) for i, ch in enumerate('绣品的')]; [glyph(N, ch, 850 + 220 * i, 392, 206, COL[3 + i], ang=ANG[3 + i], step=6) for i, ch in enumerate('背面')]; ground(N, 950, '9fb08a', 'd0d4a8', 8); at_(N, 715, 950, lady, **DAIYU, look=2, sad=1, arms=1, k=.78); at_(N, 925, 950, baoyu, k=.79, look=-2); at_(N, 1195, 950, liu, k=.81); crab(N, 1065, 930, .56); petals(N, 9, 600, 1320, 500, 900, 6)
def sewn(w, h_, f, tip): L = Loom(w, h_); p = L.piece('cover', f, None); im = L.show(1, p, cam=(960, 540), zoom=1.0, t=1.2, light=(-.45, -.55, .72)).copy(); a = list(p); a[4] = {**dict(p[4]), 1: tip * 2}; return needle(im, tuple(a), 0., (960, 540), 1., .62, col='c8433a')
def make_4x3(): save_(sewn(1920, 1080, f_4x3, (1490, 480))[:, 240:1680], 'out/cover-4x3.jpg')
def make_3x4(): save_(sewn(2560, 1440, f_3x4, (1178, 470))[:, 740:1820], 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

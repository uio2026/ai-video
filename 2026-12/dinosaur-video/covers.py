"""The four covers: python covers.py"""
import sys
import numpy as np
from PIL import Image
from scenes import *
def line(P, tx, x, y, wide, seed, f='Fraunces', most=400):
    """Letters as large as the width allows."""
    g = font(f, 100, 900 if f == 'Fraunces' else None).textToGlyphs(tx); w = sum(font(f, 100, 900 if f == 'Fraunces' else None).getWidths(g)); k = min(wide / (w + 5. * len(tx)), most / 100); magnets(P, tx, x, y, 100 * k, seed=seed, f=f, track=5 * k)
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); a, sf_ = surface(w, h_); P = Pen(sf_.getCanvas()); P.fill(box(-20, -20, w + 40, h_ + 40), 'dbe3e1'); P.fill(oval(w * .3, h_ * .2, w * .7, h_ * .6), 'ffffff', .5, 160)
    if tall:
        line(P, 'THE', 540, 190, 300, 2, most=120); line(P, 'DINOSAUR', 540, 360, 960, 1); line(P, 'IN THE FRIDGE', 540, 500, 760, 4); line(P, '冰箱里的恐龙', 540, 680, 900, 7, 'KuaiLe'); P.push(-190, 660, .8)
        for (nm, x, y, r) in (('lizard', 520, 330, -.06), ('belgium', 1040, 310, .05), ('swamp', 1420, 480, -.04), ('cinema', 1330, 800, .05), ('fuzz', 1370, 1120, -.05)): card(P, nm, x, y, r, 1.05)
        P.pop(); cockerel(P, 470, 1880, 1.5, .3, .25, head=.25, wing=.35)
    else:
        line(P, 'THE', 1350, 150, 300, 2, most=120); line(P, 'DINOSAUR', 1350, 330, 1010, 1); line(P, 'IN THE FRIDGE', 1350, 480, 880, 4); line(P, '冰箱里的恐龙', 1350, 660, 900, 7, 'KuaiLe'); [card(P, nm, x, y, r, .78) for nm, x, y, r in (('lizard', 960, 900, -.05), ('swamp', 1330, 910, .04), ('cinema', 1695, 900, -.03))]; cockerel(P, 385, 1060, 1.30, .3, .25, head=.25, wing=.35)
    sf_.flushAndSubmit(); n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(a[..., :3].copy()).save(HERE / n, quality=94, subsampling=0); print(n, a.shape)
def card(P, nm, x, y, r, k): P.push(x, y, k, r); P.fill(box(-222, -128, 470, 292, 4), '10131c', .28, 14); P.fill(box(-232, -146, 464, 292, 3), 'fbf8f0'); im = img(nm); im and P.c.drawImageRect(im, skia.Rect.MakeXYWH(-220, -134, 440, 248), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); P.form(oval(0, -140, 17), MAG[0], d=6, edge=0); P.pop()
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def door(w, h_): a, sf_ = surface(w, h_); P = Pen(sf_.getCanvas()); P.fill(box(-20, -20, w + 40, h_ + 40), 'dbe3e1'); P.fill(oval(w * .3, h_ * .2, w * .7, h_ * .6), 'ffffff', .5, 160); return a, sf_, P
def make_4x3():
    a, sf_, P = door(1440, 1080); line(P, 'THE', 1030, 150, 250, 2, most=110); line(P, 'DINOSAUR', 1030, 305, 740, 1); line(P, 'IN THE FRIDGE', 1030, 425, 640, 4); line(P, '冰箱里的恐龙', 1030, 575, 680, 7, 'KuaiLe')
    [card(P, nm, x, y, r, .80) for nm, x, y, r in (('swamp', 1225, 762, .04), ('lizard', 890, 850, -.05), ('cinema', 1200, 932, -.03))]; cockerel(P, 322, 1062, 1.16, .3, .25, head=.25, wing=.35); sf_.flushAndSubmit(); save_(a[..., :3], 'out/cover-4x3.jpg')
def make_3x4():
    a, sf_, P = door(1080, 1440); line(P, 'THE', 540, 135, 250, 2, most=104); line(P, 'DINOSAUR', 540, 285, 930, 1); line(P, 'IN THE FRIDGE', 540, 412, 740, 4); line(P, '冰箱里的恐龙', 540, 572, 850, 7, 'KuaiLe')
    [card(P, nm, x, y, r, .84) for nm, x, y, r in (('lizard', 850, 800, .05), ('swamp', 860, 1050, -.04), ('cinema', 850, 1290, .04))]; cockerel(P, 372, 1420, 1.10, .3, .25, head=.25, wing=.35); sf_.flushAndSubmit(); save_(a[..., :3], 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

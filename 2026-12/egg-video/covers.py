"""The four covers: python covers.py"""
import sys
import numpy as np
from PIL import Image
from scenes import *
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); T = Table(w, h_); U, O = T.under, T.over; U.k = O.k = 1.; U.start(); O.start(); clock(T.dl, 6.)
    cut_ = dict(cutk=[(row(6.4), -.12, 1., .16), NONE, NONE], cup=NONE)
    if tall: v = world(((.22, 1.95, 5.7), (.12, 1.32, 0.), 33.), sun=sun(20), t=4.3, pot=(-.55, 0, -.75, 1.), loaf=(1.15, .02, -1.0, .7), cheese=NONE, bowl=(1.02, .02, -.05, .66), jug=NONE, dial=NONE, grape=(-.95, .03, .62, .85), knife=(.75, .03, 1.2, .8), cut=[(.10, .50, .75, 1.55), NONE, NONE], **cut_); a = look(*v_cam(v), 33., 9 / 16); v.update(a); O.text('How to', 540, 270, 190, GOLD, 'IMFellItalic'); O.text('Boil an Egg', 540, 460, 210, GOLD, 'IMFellItalic'); O.text('如何煮一个鸡蛋', 540, 620, 116, PALE, 'NotoSerifSC', 700, track=10)
    else: v = world(((.42, 1.75, 7.0), (.42, 1.10, 0.), 44.), sun=sun(20), t=4.3, cut=[(.42, .53, .70, 1.65), NONE, NONE], **cut_); O.text('How to Boil an Egg', 1080, 270, 212, GOLD, 'IMFellItalic'); O.text('如何煮一个鸡蛋', 1080, 420, 112, PALE, 'NotoSerifSC', 700, track=20)
    im = T.paint(v, 1, n=24, expo=1.12); n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def v_cam(v): return v['ro'], v['ro'] + v['F']
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def table(w, h_, cam, words, **k):
    """The table seen by a camera whose picture has this shape."""
    T = Table(w, h_); U, O = T.under, T.over; U.k = O.k = 1.; U.start(); O.start(); clock(T.dl, 6.); v = world(cam, sun=sun(20), t=4.3, cutk=[(row(6.4), -.12, 1., .16), NONE, NONE], cup=NONE, **k); v.update(look(*cam, w / h_)); [O.text(*a, **b) for a, b in words]; return T.paint(v, 1, n=24, expo=1.12)
def make_4x3(): save_(table(1440, 1080, ((.34, 1.78, 7.2), (.34, 1.20, 0.), 39.), ((('How to Boil an Egg', 720, 215, 178, GOLD, 'IMFellItalic'), {}), (('如何煮一个鸡蛋', 720, 345, 98, PALE, 'NotoSerifSC', 700), dict(track=18))), cut=[(.36, .53, .75, 1.62), NONE, NONE]), 'out/cover-4x3.jpg')
def make_3x4(): save_(table(1080, 1440, ((.20, 1.90, 5.9), (.10, 1.18, 0.), 35.), ((('How to', 540, 190, 168, GOLD, 'IMFellItalic'), {}), (('Boil an Egg', 540, 355, 196, GOLD, 'IMFellItalic'), {}), (('如何煮一个鸡蛋', 540, 552, 104, PALE, 'NotoSerifSC', 700), dict(track=10))), pot=(-.62, 0, -.75, 1.), loaf=(1.15, .02, -1.0, .7), cheese=NONE, bowl=(1.10, .02, -.05, .70), jug=NONE, dial=NONE, grape=(-1.0, .03, .62, .85), knife=(.80, .03, 1.2, .8), cut=[(.10, .50, .75, 1.55), NONE, NONE]), 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

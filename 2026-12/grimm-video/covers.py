"""The four covers: python covers.py"""
import sys
import numpy as np
from PIL import Image
from scenes import *
def make(tall):
    st = Stage(3414, 1920) if tall else Stage(1920, 1080); st.begin((960, 540) if tall else (960, 520), 1. if tall else 1.06, 1.)
    if tall: st.sheet(700, palace, 'palace', ang=.35, line=7.); st.sheet(620, boards, 'boards', ang=0.); st.sheet(-20, apron, 'apron', ang=0., amb=.34); st.sheet(-24, lambda P: flames(P, 1.), plain=1, cast=0, edge=0, amb=1.7, foot=0)
    else: house(st, 1., 1., palace)
    x, k = (985, .86) if tall else (1330, 1.02)
    def f(P): P.push(x, 905 if tall else 862, k); wires(P, (-30, 30), -590); diva(P, 'plume' if tall else 'crown', 2.2, 1.2, .5, -1.0, -.25, .1, .9, 0, 1., '5b2a4a' if tall else '7a2436'); strike(P, 1.); P.pop()
    st.sheet(260, f, ang=.9)
    def card(P):
        if tall: wires(P, (780, 1140), 60); slip(P, 945, 176, 520, 300); P.text('Es war', 880, 126, 108); P.text('einmal', 965, 216, 108); P.text('(verbessert)', 975, 266, 52, 'c81e1e', 'Pen'); P.text('从前（修订版）', 945, 312, 38, f='NotoSerifSC', wt=700)
        else: wires(P, (520, 940), 230); slip(P, 730, 440, 690, 420); P.text('Es war einmal', 730, 420, 108); P.text('(verbessert)', 800, 520, 82, 'c81e1e', 'Pen'); P.text('从前（修订版）', 730, 614, 58, f='NotoSerifSC', wt=700)
    st.sheet(120, card, ang=.6, line=7., amb=.62); st.sheet(-60, (lambda P: quill(P, 1105, 262, .42, .62)) if tall else (lambda P: quill(P, 1010, 502, .52, .95)), ang=1.0, amb=.6, line=6.); im = st.shot(1, expo=1.5); im = im[:, 1167:2247] if tall else im
    n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def lady(P, x, y, k, *a): P.push(x, y, k); wires(P, (-30, 30), -590); diva(P, a[0], 2.2, 1.2, .5, -1.0, -.25, .1, .9, 0, 1., a[1]); strike(P, 1.); P.pop()
def make_4x3():
    st = Stage(1920, 1080); st.begin((960, 520), 1.02, 1.); house(st, 1., 1., palace); st.sheet(260, lambda P: lady(P, 1318, 868, 1.04, 'crown', '7a2436'), ang=.9)
    def card(P): wires(P, (560, 940), 230); slip(P, 750, 446, 620, 420); P.text('Es war', 690, 392, 122); P.text('einmal', 770, 496, 122); P.text('(verbessert)', 790, 566, 74, 'c81e1e', 'Pen'); P.text('从前（修订版）', 750, 628, 54, f='NotoSerifSC', wt=700)
    st.sheet(120, card, ang=.6, line=7., amb=.62); st.sheet(-60, lambda P: quill(P, 1012, 548, .52, .92), ang=1.0, amb=.6, line=6.); save_(st.shot(1, expo=1.5)[:, 240:1680], 'out/cover-4x3.jpg')
def make_3x4():
    st = Stage(2560, 1440); st.begin((960, 540), 1., 1.); st.sheet(700, palace, 'palace', ang=.35, line=7.); st.sheet(620, boards, 'boards', ang=0.); st.sheet(-20, apron, 'apron', ang=0., amb=.34); st.sheet(-24, lambda P: flames(P, 1.), plain=1, cast=0, edge=0, amb=1.7, foot=0); st.sheet(260, lambda P: lady(P, 1000, 905, .88, 'plume', '5b2a4a'), ang=.9)
    def card(P): wires(P, (740, 1160), 60); slip(P, 945, 182, 690, 300); P.text('Es war einmal', 915, 142, 98); P.text('(verbessert)', 985, 222, 72, 'c81e1e', 'Pen'); P.text('从前（修订版）', 945, 298, 54, f='NotoSerifSC', wt=700)
    st.sheet(120, card, ang=.6, line=7., amb=.62); st.sheet(-60, lambda P: quill(P, 1172, 204, .42, .66), ang=1.0, amb=.6, line=6.); save_(st.shot(1, expo=1.5)[:, 740:1820], 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

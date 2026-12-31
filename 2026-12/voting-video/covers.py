"""The four covers: python covers.py"""
import sys
import numpy as np
from PIL import Image
from scenes import *
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); st = Stage(w, h_); P = st.pen; P.begin(w, h_, (0, 0, 1.)); [c.resetMatrix() for c in (P.c, P.g)]
    if tall:
        vine(P, [(50, 90), (36, 400), (62, 760), (34, 1100), (58, 1460), (40, 1860)], 1., 1, 1.1); vine(P, [(1030, 80), (1046, 420), (1016, 780), (1048, 1120), (1020, 1480), (1040, 1860)], 1., 2, 1.1); vine(P, [(60, 56), (300, 36), (560, 60), (820, 38), (1020, 60)], 1., 3, 1.1); P.goldtext('Five', 540, 390, 330, wt=850, edge=7); P.goldtext('Winners', 540, 660, 262, wt=850, edge=7); P.text('五个赢家', 540, 850, 164, RED, 'NotoSerifSC', 900, track=26)
        snail(P, 270, 1330, 1.15, .4, 1., crowned=1.); rabbit(P, 560, 1330, 1.15, .4, 1., crowned=1.); cat(P, 830, 1330, 1.15, .6, 1., crowned=1.); goose(P, 330, 1800, 1.2, .4, 1., crowned=1., wings=.9, open_=.5); fox(P, 790, 1800, 1.25, .4, 1., face=-1, crowned=1.)
    else:
        frame_(P, 1., 1); P.goldtext('Five Winners', 960, 340, 290, wt=850, edge=7); P.text('五个赢家', 960, 520, 140, RED, 'NotoSerifSC', 900, track=40)
        for i, c in enumerate('ABCDE'): DRAW[c](P, (330, 640, 960, 1290, 1600)[i], 1000, 1.12, .4 + i, mood=1., face=-1 if c in 'DE' else 1, crowned=1., **({'wings': .8, 'open_': .4} if c == 'D' else {}))
    st.lay(); im = st.light(1.2, (w * .3, h_ * .22)); n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def page(w, h_): st = Stage(w, h_); P = st.pen; P.begin(w, h_, (0, 0, 1.)); [c.resetMatrix() for c in (P.c, P.g)]; return st, P
def make_4x3():
    st, P = page(1440, 1080); vine(P, [(60, 110), (44, 300), (74, 480), (46, 660), (72, 850), (56, 1020)], 1., 1); vine(P, [(1380, 100), (1396, 280), (1366, 470), (1394, 650), (1370, 830), (1384, 1020)], 1., 2); vine(P, [(80, 58), (300, 40), (520, 62), (760, 40), (1000, 60), (1200, 42), (1366, 62)], 1., 3)
    P.goldtext('Five Winners', 720, 345, 238, wt=850, edge=7); P.text('五个赢家', 720, 515, 126, RED, 'NotoSerifSC', 900, track=34)
    for i, c in enumerate('ABCDE'): DRAW[c](P, (246, 478, 702, 936, 1206)[i], 985, .90, .4 + i, mood=1., face=-1 if c in 'DE' else 1, crowned=1., **({'wings': .8, 'open_': .4} if c == 'D' else {}))
    st.lay(); save_(st.light(1.2, (430, 240)), 'out/cover-4x3.jpg')
def make_3x4():
    st, P = page(1080, 1440); vine(P, [(50, 90), (36, 340), (62, 620), (34, 900), (58, 1160), (40, 1390)], 1., 1, 1.1); vine(P, [(1030, 80), (1046, 340), (1016, 620), (1048, 900), (1020, 1160), (1040, 1390)], 1., 2, 1.1); vine(P, [(60, 56), (300, 36), (560, 60), (820, 38), (1020, 60)], 1., 3, 1.1)
    P.goldtext('Five', 540, 290, 262, wt=850, edge=7); P.goldtext('Winners', 540, 500, 236, wt=850, edge=7); P.text('五个赢家', 540, 640, 118, RED, 'NotoSerifSC', 900, track=24)
    snail(P, 262, 1030, .93, .4, 1., crowned=1.); rabbit(P, 556, 1030, .93, .4, 1., crowned=1.); cat(P, 820, 1030, .93, .6, 1., crowned=1.); goose(P, 335, 1388, .94, .4, 1., crowned=1., wings=.9, open_=.5); fox(P, 770, 1388, 1.0, .4, 1., face=-1, crowned=1.)
    st.lay(); save_(st.light(1.2, (324, 317)), 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

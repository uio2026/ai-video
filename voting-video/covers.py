"""Both covers: python covers.py"""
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
    st.lay(); im = st.light(1.2, (w * .3, h_ * .22)); n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
if __name__ == '__main__': make(False); make(True)

"""Both covers: python covers.py"""
from PIL import Image
from scenes import *
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); T = Table(w, h_); U, O = T.under, T.over; U.k = O.k = 1.; U.start(); O.start(); clock(T.dl, 6.)
    cut_ = dict(cutk=[(row(6.4), -.12, 1., .16), NONE, NONE], cup=NONE)
    if tall: v = world(((.22, 1.95, 5.7), (.12, 1.32, 0.), 33.), sun=sun(20), t=4.3, pot=(-.55, 0, -.75, 1.), loaf=(1.15, .02, -1.0, .7), cheese=NONE, bowl=(1.02, .02, -.05, .66), jug=NONE, dial=NONE, grape=(-.95, .03, .62, .85), knife=(.75, .03, 1.2, .8), cut=[(.10, .50, .75, 1.55), NONE, NONE], **cut_); a = look(*v_cam(v), 33., 9 / 16); v.update(a); O.text('How to', 540, 270, 190, GOLD, 'IMFellItalic'); O.text('Boil an Egg', 540, 460, 210, GOLD, 'IMFellItalic'); O.text('如何煮一个鸡蛋', 540, 620, 116, PALE, 'NotoSerifSC', 700, track=10)
    else: v = world(((.42, 1.75, 7.0), (.42, 1.10, 0.), 44.), sun=sun(20), t=4.3, cut=[(.42, .53, .70, 1.65), NONE, NONE], **cut_); O.text('How to Boil an Egg', 1080, 270, 212, GOLD, 'IMFellItalic'); O.text('如何煮一个鸡蛋', 1080, 420, 112, PALE, 'NotoSerifSC', 700, track=20)
    im = T.paint(v, 1, n=24, expo=1.12); n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def v_cam(v): return v['ro'], v['ro'] + v['F']
if __name__ == '__main__': make(False); make(True)

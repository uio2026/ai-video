"""The four covers: python covers.py"""
import sys
import numpy as np
import pathlib
from PIL import Image
from scenes import *
HERE = pathlib.Path(__file__).resolve().parent
def make(tall):
    w, h_ = (3414, 1920) if tall else (1920, 1080); d = Bar(w, h_); d.f = 1; P = d.begin(3)
    if tall:      # only the middle of a wide napkin is kept
        P.text('Why Is That', 960, 218, 126); P.text('Funny?', 960, 366, 190, ch='red'); P.line([(740, 394), (960, 404), (1180, 390)], 6, ch='red'); P.text('有什么好笑的？', 960, 478, 74, 'LXGW'); put(P, 850, prof, .4, .9, 2.3, 1.15, y=862, k=.80); put(P, 951, mic, y=862, k=.80); put(P, 1130, cucumber, 0, 1., y=862, k=.92); im = d.show(1, rings=((850, 700, 190, 1.), (1190, 210, 120, .6)), seed=3.)
    else:
        P.text('Why Is That', 1180, 330, 236); P.text('Funny?', 1180, 560, 270, ch='red'); P.line([(760, 600), (1180, 616), (1600, 594)], 7, ch='red'); P.text('有什么好笑的？', 1180, 730, 116, 'LXGW'); put(P, 480, prof, .4, .9, 2.3, 1.15, y=850, k=1.42); put(P, 660, mic, y=850, k=1.42); put(P, 1640, rat, .3, False, 1., y=868, k=1.0, kx=-1); im = d.show(1, rings=((520, 600, 290, 1.), (1610, 300, 150, .6)), seed=2.)
    im = im[:, 1167:2247] if tall else im; n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def make_4x3():      # the middle of a wide napkin is kept
    d = Bar(1920, 1080); d.f = 1; P = d.begin(3); P.text('Why Is That', 1165, 335, 196); P.text('Funny?', 1165, 545, 262, ch='red'); P.line([(790, 588), (1165, 604), (1530, 582)], 7, ch='red'); P.text('有什么好笑的？', 1165, 724, 104, 'LXGW'); put(P, 485, prof, .4, .9, 2.3, 1.15, y=868, k=1.36); put(P, 657, mic, y=868, k=1.36); put(P, 1500, rat, .3, False, 1., y=876, k=.92, kx=-1)
    save_(d.show(1, rings=((520, 600, 280, 1.), (1560, 270, 130, .6)), seed=2.)[:, 240:1680], 'out/cover-4x3.jpg')
def make_3x4():
    d = Bar(2560, 1440); d.f = 1; P = d.begin(3); P.text('Why Is That', 960, 225, 158); P.text('Funny?', 960, 396, 224, ch='red'); P.line([(690, 430), (960, 442), (1230, 426)], 6, ch='red'); P.text('有什么好笑的？', 960, 524, 80, 'LXGW'); put(P, 800, prof, .4, .9, 2.3, 1.15, y=884, k=.76); put(P, 896, mic, y=884, k=.76); put(P, 1150, cucumber, 0, 1., y=884, k=.86)
    save_(d.show(1, rings=((805, 735, 178, 1.), (1235, 230, 120, .6)), seed=3.)[:, 740:1820], 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

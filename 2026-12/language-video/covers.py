"""The four covers: python covers.py"""
import sys
import numpy as np
import pathlib
from PIL import Image
from scenes import *
HERE = pathlib.Path(__file__).resolve().parent
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); d = Table(w, h_); d.f = 7; d.light(**DAY); d.begin(); t = T['sand'].start + T['sand'].c(1) - .4
    if tall: dunes(d, t, -4.8, 4.8, -6.9, -4.4, 2.6, .9); [d.write(ch, x, y, 3.3, depth=.38, up=True, soft=2.8, squash_=1.12) for ch, x, y in zip('你说什么', (-1.95, 1.75, -1.95, 1.75), (-1.35, -1.35, 2.25, 2.25))]; d.write('What did you say?', 0, 3.9, 1.04, 'AlegreyaSans', depth=.16, squash_=1.12); d.shadow(whistler(1., 1.), -2.5, 6.75, 1.0); d.shadow(answerer(1., 1.), 2.0, 6.75, 1.0); im = d.show(t, eye=(0, 15.6, 6.4), to=(0, 0, .35), fov=30.5, expo=.54)
    else: dunes(d, t, -10.5, 10.5, -7.1, -4.0, 5.0, 1.0); d.write('你说什么？', .55, .9, 2.8, depth=.40, up=True, soft=2.8); d.write('What did you say?', 0, 3.0, 1.15, 'AlegreyaSans', depth=.17); d.shadow(whistler(1., 1.), -7.4, 4.3, 1.5); d.shadow(answerer(1., 1.), 6.6, 3.6, 1.7); im = d.show(t, **cam(0, -.1, 12.4, 7.4), expo=.54)
    n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(im).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def table(w, h_): d = Table(w, h_); d.f = 7; d.light(**DAY); d.begin(); return d, T['sand'].start + T['sand'].c(1) - .4
def make_4x3():
    d, t = table(1440, 1080); dunes(d, t, -8.4, 8.4, -7.1, -4.0, 4.4, 1.0); d.write('你说什么？', .42, .8, 2.35, depth=.38, up=True, soft=2.8); d.write('What did you say?', 0, 2.95, 1.12, 'AlegreyaSans', depth=.17); d.shadow(whistler(1., 1.), -5.3, 4.5, 1.35); d.shadow(answerer(1., 1.), 4.9, 4.2, 1.5); save_(d.show(t, **cam(0, -.1, 12.4, 7.4, 50.), expo=.54), 'out/cover-4x3.jpg')
def make_3x4():
    d, t = table(1080, 1440); dunes(d, t, -5.2, 5.2, -7.0, -5.3, 2.8, .7); [d.write(ch, x, y, 2.55, depth=.36, up=True, soft=2.6, squash_=1.12) for ch, x, y in zip('你说什么', (-1.75, 1.55, -1.75, 1.55), (-1.35, -1.35, 1.95, 1.95))]; d.write('What did you say?', 0, 3.75, 1.12, 'AlegreyaSans', depth=.16, squash_=1.12); d.shadow(whistler(1., 1.), -2.6, 6.0, .85); d.shadow(answerer(1., 1.), 2.2, 6.0, .85); save_(d.show(t, eye=(0, 15.6, 6.35), to=(0, 0, .3), fov=33.5, expo=.54), 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

"""Both covers: python covers.py"""
import pathlib
from PIL import Image
from scenes import *
HERE = pathlib.Path(__file__).resolve().parent
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); d = Table(w, h_); d.f = 7; d.light(**DAY); d.begin(); t = T['sand'].start + T['sand'].c(1) - .4
    if tall: dunes(d, t, -4.8, 4.8, -6.9, -4.4, 2.6, .9); [d.write(ch, x, y, 3.3, depth=.38, up=True, soft=2.8, squash_=1.12) for ch, x, y in zip('你说什么', (-1.95, 1.75, -1.95, 1.75), (-1.35, -1.35, 2.25, 2.25))]; d.write('What did you say?', 0, 3.9, 1.04, 'AlegreyaSans', depth=.16, squash_=1.12); d.shadow(whistler(1., 1.), -2.5, 6.75, 1.0); d.shadow(answerer(1., 1.), 2.0, 6.75, 1.0); im = d.show(t, eye=(0, 15.6, 6.4), to=(0, 0, .35), fov=30.5, expo=.54)
    else: dunes(d, t, -10.5, 10.5, -7.1, -4.0, 5.0, 1.0); d.write('你说什么？', .55, .9, 2.8, depth=.40, up=True, soft=2.8); d.write('What did you say?', 0, 3.0, 1.15, 'AlegreyaSans', depth=.17); d.shadow(whistler(1., 1.), -7.4, 4.3, 1.5); d.shadow(answerer(1., 1.), 6.6, 3.6, 1.7); im = d.show(t, **cam(0, -.1, 12.4, 7.4), expo=.54)
    n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(im).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
if __name__ == '__main__': make(False); make(True)

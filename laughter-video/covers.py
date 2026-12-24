"""Both covers: python covers.py"""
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
    im = im[:, 1167:2247] if tall else im; n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
if __name__ == '__main__': make(False); make(True)

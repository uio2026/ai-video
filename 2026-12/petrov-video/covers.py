"""The four covers: python covers.py"""
import sys
import numpy as np
from PIL import Image
from scenes import *
import tube
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); tube.FOOT = 1800., 1890.; n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; z = 1920 / w; st = Tube(w, h_)
    if tall: L = write('THE MAN', 960, 520, 230, 2.4, track=1.5) + write('WHO DID', 960, 860, 230, 2.4, track=1.5) + write('NOTHING', 960, 1200, 230, 2.4, track=1.5) + outline('什么都没做的人', 960, 1460, 178, 1.5, wt=350, track=18) + move(seat(2.4), 960, 2950, 2.5) + move(start_(0, 0, 250, 1.6), 960, 1980) 
    else: L = write('THE MAN', 110, 300, 168, 2.2, align=0., track=1.35) + write('WHO DID', 110, 540, 168, 2.2, align=0., track=1.35) + write('NOTHING', 110, 780, 168, 2.2, align=0., track=1.35) + outline('什么都没做的人', 108, 965, 134, 1.4, wt=350, align=0., track=11) + move(man(0, 0, .3), 1510, 500, 1.55, w=1.8)
    S, W_, _ = path_(L, 0 if not tall else 1); [st.step(S / z * (w / 1920) * z if 0 else S, W_) for _ in range(14)]; im = st.show(3, expo=1.15, bend=.02); Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def path_(L, tall): tube.clip.__defaults__ = (-10., 1930., -10., 3430. if tall else 1090.); tube.FOOT = (3300., 3420.) if tall else (1000., 1080.); return path(L)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def lay(h_, L, w, high): tube.clip.__defaults__ = (-10., 1930., -10., high + 10.); tube.FOOT = (high * .97, high); st = Tube(w, h_); S, W_, _ = path(L); [st.step(S, W_) for _ in range(14)]; return st.show(3, expo=1.15, bend=.02)
def make_4x3():
    L = write('THE MAN', 100, 420, 166, 2.2, align=0., track=1.35) + write('WHO DID', 100, 710, 166, 2.2, align=0., track=1.35) + write('NOTHING', 100, 1000, 166, 2.2, align=0., track=1.35) + outline('什么都没做的人', 98, 1225, 122, 1.4, wt=350, align=0., track=10) + move(man(0, 0, .3), 1532, 730, 1.66, w=1.8)
    save_(lay(1080, L, 1440, 1440), 'out/cover-4x3.jpg')
def make_3x4():
    L = write('THE MAN', 960, 350, 215, 2.4, track=1.5) + write('WHO DID', 960, 660, 215, 2.4, track=1.5) + write('NOTHING', 960, 970, 215, 2.4, track=1.5) + outline('什么都没做的人', 960, 1195, 160, 1.5, wt=350, track=16) + move(seat(2.4), 960, 2270, 1.85) + move(start_(0, 0, 225, 1.6), 960, 1660)
    save_(lay(1440, L, 1080, 2560), 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

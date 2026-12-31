"""The four covers: python covers.py"""
import sys
import numpy as np
from PIL import Image
from scenes import *
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); st = Store(w, h_); st.f = 1; c = st.c; c.clear(0); L = lamps(st, dim=dict(shop=.5, door=.5), lift=-1.); F = staff(3.3, lift=(0, -1, -.50, 'lift', 'cap', .12, 0, .4)); C = cam((-.1 if tall else -1.75, -.95, 9.9 if tall else 8.8), (-.1 if tall else -1.75, -1.02, 0), 38. if tall else 62., .03)
    k = look(C[0], C[1], C[2], w / h_); st.draw(1, C, F, L, t=3.3, lift=-1., lids=1., flut=1., amb=.55, n=24, expo=1.15, R=k['R'], U=k['U'], fov=k['fov']); im = st.read(st.out[1])
    if tall: slip(c, 560, 1500, .76, -.04, (('You', '您'), ('the night staff', '夜班全体'), (('Your aunt is a horse.', ''),), (1, 2))); T_ = lambda tx, y, z, f, col, wt=None: text(c, tx, 540, y, font(f, z, wt), hexc(col), .5); T_('WHILE YOU', 190, 146, 'Limelight', 'f6d9a8'); T_('WERE OUT', 330, 146, 'Limelight', 'f6d9a8'); T_('您不在的时候', 440, 84, 'NotoSansSC', 'f2a3b0', 700)
    else: slip(c, 520, 560, 1.0, -.05, (('You', '您'), ('the night staff', '夜班全体'), (('Your aunt is a horse.', ''), ('', '你姨妈是一匹马。')), (1, 2)))
    st.sf.flushAndSubmit(); o, a = st.a[..., :3].astype('u2'), st.a[..., 3:].astype('u2'); im = (o + im.astype('u2') * (255 - a) // 255).clip(0, 255).astype('u1'); n = 'out/cover-vertical.jpg' if tall else 'out/cover.jpg'; Image.fromarray(im).save(HERE / n, quality=94, subsampling=0); print(n, im.shape)
def save_(im, n): Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
def night(w, h_, e, a, fov, names):
    """The house by night, with paper and letters over it."""
    st = Store(w, h_); st.f = 1; st.c.clear(0); k = look(e, a, fov, w / h_); C = cam(e, a, fov, .03); st.draw(1, C, staff(3.3, lift=(0, -1, -.50, 'lift', 'cap', .12, 0, .4)), lamps(st, dim=dict(shop=.5, door=.5), lift=-1.), t=3.3, lift=-1., lids=1., flut=1., amb=.55, n=24, expo=1.15, R=k['R'], U=k['U'], fov=k['fov']); im = st.read(st.out[1]).astype('u2'); names(st.c)
    st.sf.flushAndSubmit(); return (st.a[..., :3].astype('u2') + im * (255 - st.a[..., 3:].astype('u2')) // 255).clip(0, 255).astype('u1')
def make_4x3():
    save_(night(1440, 1080, (-1.75, -.95, 8.8), (-1.75, -1.02, 0), 49., lambda c: slip(c, 418, 556, .93, -.05, (('You', '您'), ('the night staff', '夜班全体'), (('Your aunt is a horse.', ''), ('', '你姨妈是一匹马。')), (1, 2)))), 'out/cover-4x3.jpg')
def make_3x4():
    def names(c): slip(c, 560, 1118, .57, -.04, (('You', '您'), ('the night staff', '夜班全体'), (('Your aunt is a horse.', ''),), (1, 2))); [text(c, tx, 540, y, font(f, z, wt), hexc(col), .5) for tx, y, z, f, col, wt in (('WHILE YOU', 150, 142, 'Limelight', 'f6d9a8', None), ('WERE OUT', 284, 142, 'Limelight', 'f6d9a8', None), ('您不在的时候', 388, 80, 'NotoSansSC', 'f2a3b0', 700))]
    save_(night(1080, 1440, (-.1, .85, 9.9), (-.1, .78, 0), 42., names), 'out/cover-3x4.jpg')
if __name__ == '__main__':      # python covers.py 4x3 3x4 draws only those
    ALL = {'16x9': lambda: make(False), '9x16': lambda: make(True), '4x3': make_4x3, '3x4': make_3x4}; [ALL[k]() for k in sys.argv[1:] or ALL]

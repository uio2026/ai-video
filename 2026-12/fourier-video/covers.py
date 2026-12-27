"""Both covers: python covers.py"""
from PIL import Image
from scenes import *
def make(tall):
    w, h_ = (1080, 1920) if tall else (1920, 1080); d = Darkroom(w, h_)
    if tall: wide = 1920; d.k = h_ / 1080 * 1.; d = Darkroom(3414, 1920); w_ = 3414
    d.begin((0, 2.5, 17.) if not tall else (0, 3.1, 17.), (0, 3.55, 0) if not tall else (0, 3.4, 0), t=2.2, dusk=.55, night_=.4); ground(d, 2.2)
    if tall:
        P = lambda z: V(z * .56, np.array((-.20, 2.35, 0.))); puss(d, x=-.62, z=8.2, k=.62, t=2.); drawn(d, 200, 0, 1., True, P=P, w=1.5); machine(d, 200, .36, True, a=.8, P=P, show=80); [letters(d, tx, 960, y, z, 60, 1., GOLD, 1.) for tx, y, z in (('Everything', 200, 118), ('Is Circles', 306, 118))]; letters(d, '一切都是圆', 960, 392, 70, 50, 1., WARM, .8, 'NotoSansSC', 500, 1.3)
    else:
        P = lambda z: V(z * 1.06, np.array((-4.1, 4.15, 0.))); puss(d, x=1.2, z=5.4, t=2.); drawn(d, 200, 0, 1., True, P=P); machine(d, 200, .36, True, a=.9, P=P, show=80); [letters(d, tx, 1330, y, z, 60, 1., GOLD, 1.) for tx, y, z in (('Everything', 330, 212), ('Is Circles', 520, 212))]; letters(d, '一切都是圆', 1330, 690, 124, 50, 1., WARM, .8, 'NotoSansSC', 500)
    im = d.shoot_(1, grain=0.); im = im[:, 1167:2247] if tall else im; n = 'cover-vertical.jpg' if tall else 'cover.jpg'; Image.fromarray(np.ascontiguousarray(im)).save(HERE / n, quality=95, subsampling=0); print(n, im.shape)
if __name__ == '__main__': make(False); make(True)

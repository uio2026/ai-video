"""The covers: the idiot, very close, in the city it lives in. python covers.py writes cover.jpg and cover-vertical.jpg."""
import subprocess, sys
from PIL import Image
import city as C
TALL = 'tall' in sys.argv
if TALL: C.W, C.H = 1080, 1920
import scenes as S


def draw():
    s = C.Scene(); S.ground(s, (.40, .60, .60)); k = 5.2; ox = 0. if TALL else 1.55; A = S.town(); keep = (abs(A[:, 0] - ox) > 1.75) | (abs(A[:, 2] - 4.0) > 1.75); s.many(A[keep & ((A[:, 2] < 4.6) | (abs(A[:, 0] - ox) > (3.2 if TALL else 5.2)))]); S.roads(s); S.traffic(s, 7.3, dens=.95, w=.09)
    s.idiot(ox, .02, 4.0, -.16 if not TALL else .10, k, 0, .5, look=-.03 if not TALL else 0); [S.bottle(s, x, z, 1.5) for x, z in (((ox + 2.35, 5.2), (ox + 3.15, 4.6), (ox + 3.9, 5.3)) if not TALL else ((-2.0, 5.7), (2.1, 5.6)))]
    hr = C.hour('day', 'late', .35)
    if TALL: im = C.shoot(s, ((0, 5.6, 17.5), (0, 3.15, 4.0), 40), hr, focus=13., ap=7, area=16)
    else: im = C.shoot(s, ((-.6, 4.6, 14.6), (-.6, 2.55, 4.0), 36), hr, focus=9.8, ap=8, area=16)
    p = C.Pen(im); g = dict(glow=1, gcol=C.NAVY)
    if TALL: p.text('A Very', 540, 235, 160, 1, 'big', C.CREAM, **g); p.text('Fast', 540, 390, 160, 1, 'big', C.CREAM, **g); p.text('Idiot', 540, 650, 262, 1, 'big', (255, 196, 40), **g); p.text('飞快的傻瓜', 540, 1790, 150, 1, 'zh', C.CREAM, sp=14, **g)
    else: p.text('A Very', 90, 300, 168, 1, 'big', C.CREAM, 0, **g); p.text('Fast', 90, 480, 168, 1, 'big', C.CREAM, 0, **g); p.text('Idiot', 84, 730, 250, 1, 'big', (255, 196, 40), 0, **g); p.text('飞快的傻瓜', 92, 900, 116, 1, 'zh', C.CREAM, 0, sp=12, **g)
    return p.im


if __name__ == '__main__':
    out = 'cover-vertical.jpg' if TALL else 'cover.jpg'; im = Image.fromarray(draw()[..., [2, 1, 0]].copy()); im.save(C.HERE / out, quality=94, subsampling=0); print(out, im.size)
    if not TALL: subprocess.run([sys.executable, __file__, 'tall'], check=True)

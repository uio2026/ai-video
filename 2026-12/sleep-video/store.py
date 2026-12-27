"""The store as a picture: who stands where, which lamp burns, and where the lens is."""
from cues import *
from gpu import GPU, look
NF, NL = 16, 14; COL = dict(gent=(.20, .22, .30), lift=(.62, .10, .12), clerk=(.16, .34, .30), clerk2=(.42, .34, .14), a=(.20, .36, .58), b=(.60, .42, .12), dress=(.62, .20, .46), boss=(.12, .12, .16), boy=(.55, .16, .12), nurse=(.80, .78, .72)); HAT = dict(none=0, cap=1, bowler=2, scarf=3, hair=4)
WARM, COLD, GREEN, PINK, MOON = (1., .66, .32), (.55, .75, 1.), (.55, 1., .62), (1., .45, .62), (1., .92, .66)
class Store(GPU):
    def __init__(s, w, h): super().__init__(w, h); s.a, s.sf = surface(w, h); s.c = s.sf.getCanvas(); s.lt = s.tex(w, h, 4, 'f1', True); s.calm = s.target(w, h, 4, 'f4', True)
    def draw(s, frame, cam, figs=(), lamps=(), n=9, scene=0., expo=1., fade=1., haze=0., **u):
        """figs: (x, floor, z, who, hat, turn, lean, arm, lying); lamps: (x, y, z, power, colour, direction or None, cosine)."""
        e, a, f, focus, ap = cam; k = look(e, a, f); F, Fc, Fm = np.zeros((NF, 4), 'f4'), np.zeros((NF, 4), 'f4'), np.zeros((NF, 4), 'f4'); La, Lc, Ld = (np.zeros((NL, 4), 'f4') for _ in range(3))
        for i, q in enumerate(figs): x, y, z, who, hat, turn, lean, arm, *ly = q; F[i] = x, y + .028, z, ly[1] if len(ly) > 1 else 1.; Fc[i] = *COL[who], HAT[hat]; Fm[i] = turn, lean, arm, ly[0] if ly else 0
        for i, q in enumerate(lamps): x, y, z, p, c, *d = q; La[i] = x, y, z, p; Lc[i] = *c, 0; Ld[i] = (*d[0], d[1]) if d and d[0] is not None else (0, 0, 0, 0)
        base = dict(res=(s.w, s.h), focus=focus, aper=ap, t=0., lift=0., lids=0., hum=0., reel=0., dot_=0., shut=0., swap=0., amb=.42, flut=0., day=0., scene=scene); s.shoot(lambda fb, j: s.run('store', fb, (), jit=j, seed=float(frame % 89) + 5.7 * j[0] + j[1], fig=F, figc=Fc, figm=Fm, lamp=La, lampc=Lc, lampd=Ld, **{**base, **k, **u}), n); s.run('soft', s.calm[1], (s.acc[0],), res=(s.w, s.h), rad=3.4); s.calm[0].build_mipmaps(); s.acc, s.calm = s.calm, s.acc; return s.develop(frame, focus=.05 if haze else 1., aper=2. if haze else 0., maxblur=haze, vign=.45, bloom=1.25, expo=2.25 * expo, fade=fade, grain=.012, sat=1.08)
def S(pts, close=True, k=.5):
    p = [tuple(map(float, q)) for q in pts]; n = len(p); o = skia.Path(); o.moveTo(*p[0]); g = lambda i: p[i % n] if close else p[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3, c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, *c)
    if close: o.close()
    return o

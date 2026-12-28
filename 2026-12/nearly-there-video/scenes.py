"""One function for each shot: the time since its start goes in, the arguments of look.shoot come out."""
from look import *
CREAM, REDT, BLUET, INKT = (.96, .93, .85), (.80, .17, .14), (.24, .42, .60), (.20, .26, .22)
P = lambda y: float(path(y))
def behind(name, y, back=7., up=2.2, side=1.4, ahead=5., rise=1.7, fov=40, **o):
    """A camera on the walker's heels, which always looks ahead."""
    z = ground(name, P(y), y); e = (P(y - back) * .6 + P(y) * .4 + side, y - back); g = ground(name, *e); return dict(eye=(*e, max(z + up, g + .8)), to=(P(y + ahead) * .5 + P(y) * .5 + side * .5, y + ahead, z + rise), fov=fov, focus=float(math.hypot(back, up)), **o)
def goal(k, ahead=1., big=1.): y = CREST[k] + ahead; return flag('way', P(y) + .9, y, big)
def friend(name, y, side=0., turn=0.): x, yy, z, h = on_path(name, y, side); return (x, yy, z, h + turn)
def breathe(t, a=.03): return a * math.sin(t * .9), a * .7 * math.sin(t * .63 + 1)

def cold(s, t):
    y = 3 + .78 * t; u = ss(.4, 7.5, t); k = behind('way', y, back=lerp(2.6, 9.0, u), up=lerp(1.55, 3.0, u), side=lerp(.35, 2.8, u), ahead=lerp(3, 14, u), rise=lerp(1.5, 3.3, u), fov=lerp(34, 40, u)); return dict(k, name='way', flags=[goal(0, 1, 1.25)], **walker('way', y))
_cl = {}
def cloth(key, box, draw, n=2048):
    """Needlework that stays as it is while its key does."""
    if key not in _cl:
        if len(_cl) > 6: _cl.clear()
        c = Cloth(box, n); draw(c); _cl[key] = c.done()[1].copy()
    return dict(cloth=(box, _cl[key]), clothkey=key)
def title(s, t):
    a = round(ss(.3, .9, t) * 8) / 8; b = round(ss(1.1, 1.7, t) * 8) / 8
    def draw(c):
        c.c.scale(1, 1.55); [c.text(*q[:2], q[2] / 1.55, *q[3:-1], **q[-1]) for q in (('Three Minutes,', -.6, 30.6, 5.6, CREAM, dict(al=a, edge=REDT)), ('Tops', -6.4, 21.4, 6.6, CREAM, dict(al=b, edge=REDT)), ('最多三分钟', 9.6, 22.6, 3.1, CREAM, dict(al=b, zh=True, wght=800)))]
    y = 5 + .75 * t; return dict(name='way', eye=(1.4, -9.5 + .35 * t, 10.6), to=(.2, 27, 7.4), fov=39, focus=36, aper=5, flags=[goal(0, 1, 1.25)], **cloth(('title', a, b), (-24, 24, 8, 44), draw, 3072), **walker('way', y, side=-7.))
def walk(s, t):
    w = s.c(1); m = s.c(2); y1 = 26.; y = min(14 + .95 * t, y1); stop = t > (y1 - 14) / .95; go = s.c(3) - .6; side = 0.; sh = friend('way', 28.4, .1, -1.35)
    if t > go: side = 1.45 * ss(go, go + 2.4, t); y = y1 + .85 * (t - go)
    st = ss((y1 - 14) / .95 - .25, (y1 - 14) / .95 + .1, t) * (1 - ss(go - .1, go + .3, t)); look = [lerp(-.2, 1.15, ss(w + 1.2, w + 2.1, t)) - 1.3 * ss(go + .8, go + 2, t)]; lat = m - 1.1
    if t < lat: k = behind('way', y, back=6.4, up=2.1, side=1.9, ahead=5, rise=1.7, fov=38)
    else: z = ground('way', P(27.3), 27.3); u = ss(lat, s.dur, t); k = dict(eye=(P(27.3) - 4.3 + 1.0 * u, 23.6, z + 1.25), to=(P(27.3) + .15, 27.6, z + 1.02), fov=36, focus=5.2)
    return dict(k, name='way', flags=[goal(0, 1, 1.25)], sheep=[sh], look=look, **walker('way', y, going=1 - st, side=side, head=.35 * bump(t, m, go, .5)))

# ---- the thesis: one stitch is one day
DAY1, GUESS, REAL, WORST = .915, 33.9, 55.5, 48.6; A0, A1 = np.array([-8., 7.]), np.array([3.2, 36.0])
@lru_cache(1)
def threads():
    """The way that was planned, and the way that it was: two lines from the same start to the same flag, as long as the days."""
    L0 = GUESS * DAY1; d = (A1 - A0) / np.linalg.norm(A1 - A0); end = A0 + d * L0; u = np.linspace(0, 1, 2400); nrm = np.array([d[1], -d[0]])
    def curve(a): w = np.sin(u * math.pi * 5.2) * np.sin(u * math.pi) ** .6 * (1 + .35 * np.sin(u * 9 + 1)); return A0 + d * (u * L0 + .22 * a * np.sin(u * 20.) * np.sin(u * math.pi))[:, None] + nrm * (a * w + .55 * a * np.sin(u * math.pi))[:, None]
    ln = lambda q: np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); lo, hi = 0., 30.
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if ln(curve(m)) < REAL * DAY1 else (lo, m)
    c = curve(lo); return A0, d, end, c, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
def along(k): _, _, _, c, L = threads(); return np.array([np.interp(k * DAY1, L, c[:, 0]), np.interp(k * DAY1, L, c[:, 1])])
def sewn(t, a, b, n): return n * clamp((t - a) / (b - a))
def students(s, t):
    q, d, end, *_ = threads(); n1 = sewn(t, s.c(1) - .1, s.c(1, 1) + .7, GUESS); n2 = sewn(t, s.c(2) + .1, s.c(2, 1) + 1.0, REAL); x3 = ss(s.w(4, '49'), s.w(4, '49') + .5, t); box = (-24, 24, 2, 44); c = Cloth(box, 2560)
    for i in range(int(math.ceil(n1))): a = q + d * (i + .30) * DAY1; b = q + d * min(i + .70, max(n1, i + .34)) * DAY1; c.stitch(a, b, REDT, .27)
    for i in range(int(math.ceil(n2))): e = min(i + .70, max(n2, i + .34), REAL); c.stitch(along(i + .30), along(e), BLUET, .27)
    c.c.save(); c.c.scale(1, 1.25)
    c.text('34', -9.5, 25 / 1.25, 5.4, CREAM, ss(s.w(1, '34'), s.w(1, '34') + .4, t), edge=REDT); c.text('55½', 15.5, 21 / 1.25, 5.4, CREAM, ss(s.w(2, '55'), s.w(2, '55') + .4, t), edge=BLUET); c.c.restore()
    p = along(WORST); fl = [flag('board', *end, 1.15)] + ([flag('board', *p, .62 * x3)] if x3 > .02 else [])
    if x3 > .02: c.c.save(); c.c.scale(1, 1.25); c.text('49', p[0] - 3.4, p[1] / 1.25, 3.0, CREAM, x3); c.c.restore()
    u = ss(0, 8, t); v = ss(s.c(3), s.c(4) + 2, t); w = dict(wpos=at_ground('board', 12.5, 9.6, .45), walk=(0., 0., .25 * math.sin(t * .5)), sit=0.)
    return dict(name='board', eye=(lerp(8, 1.5, u) + 1.5 * v, lerp(-3, -17, u) + 5 * v, lerp(6.5, 14, u) + 3 * v), to=(lerp(9, .8, u) + 2.2 * v, lerp(12, 21, u) + 4 * v, lerp(4.0, 9.6, u) + 2.0 * v), fov=43, focus=lerp(17, 36, u), aper=6, flags=fl, cloth=c.done(), sheep=[at_ground('board', 14.6, 9.9, .7)], look=[.3 * math.sin(t * .4)], **w)
def check(s, t):
    y = 32.5 + .6 * t; k = behind('way', y, back=5.0, up=1.9, side=-2.4, ahead=7, rise=1.0, fov=44); return dict(k, name='way', flags=[goal(0, 1, 1.0)], sheep=[friend('way', y - 1.3, -1.1)], look=[-.5], **walker('way', y))

def others(s, t):
    """Somebody who is only watching."""
    c = lambda *k: s.c(*k); a = c(2) - .4; b = c(3) - 1.0; y0 = 31.
    if t < a: u = ss(0, a, t); y = y0 + .62 * t; z = ground('way', P(33) - 3.2, 33.); return dict(name='way', eye=(P(33) - lerp(6.2, 5.6, u), lerp(28.6, 29.2, u), z + 1.35), to=(P(33) - 2.2, 33.6, z + 1.05), fov=40, focus=5.4, flags=[goal(0, 1, 1.25)], sheep=[at_ground('way', P(33) - 3.2, 33., -1.7)], look=[lerp(.75, -.35, ss(1., a - 1, t))], **walker('way', y))
    u = ss(a, s.dur, t); z = ground('way', P(36) + .4, 36.); return dict(name='way', eye=(P(36) + .1, lerp(32.6, 33.3, u), z + 1.0), to=(P(36) + .42, 36., z + .86), fov=30, focus=lerp(3.0, 2.3, u), aper=10, flags=[], sheep=[at_ground('way', P(36) + .4, 36.2, math.pi - .5)], look=[lerp(.9, -.5, ss(b, b + .7, t))])
def law(s, t):
    y = 160 + .85 * t; z = ground('way', P(y), y); return dict(name='way', eye=(P(y) - 7.4, y - 2.0 + .1 * t, z + 1.9), to=(P(y) - .4, y + 1.1, z + 1.15), fov=36, focus=7.6, aper=8, flags=[goal(3, 1, 1.25)], sheep=[friend('way', y - 1.9)], look=[.2 * math.sin(t)], **walker('way', y))

# ---- the schoolbook: a year is a hill
YEAR = lambda i: LD.EIGHT[i][0] - 1.5
def book(s, t):
    c = lambda *k: s.c(*k); x0 = lambda i: ((-1) ** i) * (2.2 + .5 * i); f2 = ss(c(1), c(1) + .8, t); seen = ss(c(3, 1) - .2, c(3, 1) + 1.6, t) * (1 - ss(c(5, 1) - .8, c(5, 1) + 1.0, t)); end = ss(c(6) + .1, c(6) + 2.2, t)
    fog = lerp(lerp(.0165, .0085, seen), .0032, end); up = ss(c(6), c(6) + 2.6, t); F = [flag('eight', x0(1), YEAR(1), 1.0 * f2)] if f2 > .02 else []
    if end > .3: F.append(flag('eight', x0(7), YEAR(7), 2.0 * ss(c(6) + .7, c(6) + 1.5, t)))
    a, gone = c(2) + .8, c(3) + .6
    for i in range(10):                                            # ten groups like this one, and four that never finished
        g = ss(a + .14 * i, a + .14 * i + .35, t) * (1 - ss(c(5) - .3, c(5) + .3, t)); lost = ss(gone + .35 * (1, 4, 6, 9).index(i), gone + .35 * (1, 4, 6, 9).index(i) + .5, t) if i in (1, 4, 6, 9) else 0.
        if g * (1 - lost) > .03: F.append(flag('eight', -8.6 + 1.9 * i, 11.2 + .5 * math.sin(i * 2.1), .42 * g * (1 - lost)))
    return dict(name='eight', eye=(lerp(-1.6, 1.8, t / s.dur) * (1 - up), -9.5, lerp(9.0, 25., up)), to=(0, lerp(24, 60, up), lerp(8.2, 13.5, up)), fov=lerp(40, 44, up), focus=lerp(27, 60, up), aper=5, flags=F, haze=fog, **dict(wpos=at_ground('eight', -3.2, -1., -.12), walk=(0., 0., .2 * math.sin(t * .6)), sit=0.), sheep=[at_ground('eight', -5.3, -.6, -.5)], look=[.25 * math.sin(t * .5)])

def opera(s, t):
    c = lambda *k: s.c(*k); w = lambda *k: s.w(*k); v = ss(c(1) - .1, c(1) + .3, t); no = ss(c(2, 1) - .2, c(2, 1) + 1.2, t) * (1 - ss(s.dur - 3.4, s.dur - .8, t)); sails = ss(c(1) - .6, c(1) + 2.6, t) * (1 - no); y63 = ss(w(0, '1963'), w(0, '1963') + .4, t) * (1 - v); m7 = ss(w(0, 'seven'), w(0, 'seven') + .4, t) * (1 - v); y73 = ss(w(1, '1973'), w(1, '1973') + .4, t); m102 = ss(w(1, 'hundred'), w(1, 'hundred') + .4, t); q = lambda a: round(a * 8) / 8; K = tuple(map(q, (y63, m7, y73, m102)))
    def draw(k):
        k.c.scale(1, 1.5); [k.text(tx, x, y / 1.5, z, CREAM, a, edge=e) for tx, x, y, z, a, e in (('1963', -42, 62.5, 4.6, K[0], BLUET), ('$7 million', -24, 62.5, 4.4, K[1], BLUET), ('1973', -42, 62.5, 4.6, K[2], REDT), ('$102 million', -22, 62.5, 4.4, K[3], REDT)) if a > 0]
    u = t / s.dur; sh = [(5.4 - 2.2 * ss(c(2, 1), c(2, 2), t), 27.0, ground('harbour', 0, 30) + 1.0, 2.2)] if no > .5 else []
    return dict(name='harbour', need=('OPERA',), opera=(0, 30, ground('harbour', 0, 30) - .3, 0), sails=sails, eye=(lerp(-9, 5, u), -11, 11.5), to=(-4, 30, 5.6), fov=44, focus=41, aper=4, sheep=sh, look=[.9 * math.sin(t * 1.3)], **cloth(('op',) + K, (-52, 0, 56, 84), draw, 3072))

ZERO = lambda n: timeline()['marks'][n] + __import__('script').PROMISE[n]
def summit(s, t, k, y0, z, start):
    """The last steps to a top, and what one sees from there."""
    yt = CREST[k] - .6; y = min(yt - 1.0 * (z - t), yt) if t < z else yt; y = max(y, y0); st = ss(z - .2, z + .2, t); u = ss(z + .5, z + 4.2, t); g = ground('way', P(yt), yt)
    zw = ground('way', P(y), y); e = np.array([P(y) + 1.7, y - 5.6, ground('way', P(y) + 1.7, y - 5.6) + 1.55]); f = np.array([P(y) - 2.4, yt - 8.6, g + 4.4]); return dict(name='way', eye=tuple(lerp(e, f, u).tolist()), to=(lerp(P(yt) + .8, P(CREST[k + 1]) * .6, u), lerp(yt + 6, CREST[k + 1], u), lerp(zw + 1.35, g - 7.5, u)), fov=lerp(40, 44, u), focus=lerp(6.3, 9., u), aper=lerp(9, 5, u), flags=[goal(k + 1, 1, 2.0)], **walker('way', y, going=1 - st, head=.4 * bump(t, z + 5.0, z + 7.2, .5))), y
def top(s, t):
    k, y = summit(s, t, 0, 20., ZERO('three') - s.start, 0); go = s.c(2) + 1.8; x = 1.35 * ss(CREST[0] - 9, CREST[0] - 3, y); return dict(k, sheep=[friend('way', y - 2.0 + 1.6 * ss(3, 9, t), -1.35 - .1 * x)], look=[lerp(.2, -.7, ss(go - 2.2, go - 1.2, t))])
def why(s, t):
    c = lambda *k: s.c(*k); w = lambda *k: s.w(*k); base = lambda q: 56 + .72 * q; y = base(t); zz = lambda y: ground('way', P(y), y)
    storm = c(0, 1) + 1.5; paint = c(1) - .3; steps = c(2) - .3; back_ = c(3) - .3; ex = [c(4, 1) - .1, c(4, 1) + (c(4, 2) - c(4, 1)) * .52, c(4, 2) - .1]; allof = c(5) - .4
    if t < paint:                                                  # and in the story it doesn't rain
        u = ss(storm, w(0, 'rain') + .2, t); r = ss(w(0, 'rain') - .1, w(0, 'rain') + .5, t); k = behind('way', y, back=8.2, up=2.0, side=2.6, ahead=6, rise=1.7, fov=46); cl = (P(y) + lerp(-15, .2, u), y + .8, zz(y) + 6.0, 1.05); return dict(k, name='way', flags=[goal(1, 1, 1.4)], clouds=[cl], rain=[.85 * r], sheep=[friend('way', y - 1.6, 1.25)], look=[-.3 + .9 * r], amb_=1 - .16 * r, **walker('way', y))
    if t < steps:                                                  # the wardrobe
        y = 66 + .55 * (t - paint); d = 74.; k = behind('way', y, back=6.2, up=2.5, side=-2.4, ahead=6, rise=1.9, fov=41); k['sheep'] = [friend('way', y - 1.5, -1.2)]; m = w(1, 'wardrobe') - .35; b = ss(m, m + .45, t); side = 1.55 * ss(d - 5., d - 1.4, y); x, yy, z, h = on_path('way', d); return dict(k, name='way', need=('ROBE',), robe=(x, yy, z + 7.0 * (1 - b) + .22 * math.sin(math.pi * ss(m + .45, m + .8, t)), h + .12), flags=[goal(1, 1, 1.4)], look=[.2], **walker('way', y, side=side)) if b > 0 else dict(k, name='way', flags=[goal(1, 1, 1.4)], look=[.2], **walker('way', y, side=side))
    if t < back_:                                                  # step by step
        y = 77 + .62 * (t - steps); z = zz(y); return dict(name='way', eye=(P(y) - 1.5, y - 1.9, z + .55), to=(P(y) + .1, y + .35, z + .42), fov=38, focus=2.45, aper=11, flags=[], sheep=[friend('way', y - 1.0, 1.35)], look=[0], **walker('way', y))
    if t < ex[0]:                                                  # what we don't do is look back
        y = 81 + .62 * (t - back_); k = behind('way', y, back=5.4, up=2.0, side=1.6, ahead=7, rise=2.0, fov=38); return dict(k, name='way', flags=[goal(1, 1, 1.4)], sheep=[friend('way', y - 1.4, -1.35)], look=[2.4 * ss(c(3) + .8, c(3) + 1.8, t)], **walker('way', y))
    X = [(-4., 120., 0.), (4.4, 121., 0.), (-.6, 112.5, 0.)]; pr = at_ground('way', P(121) + 4.6, 121., .35); cl = (P(123) - 6.5, 123., ground('way', P(123) - 6.5, 123.) + 6.0, .8); sh = at_ground('way', P(113) + .3, 113., 2.5)
    base_ = dict(name='way', need=('PRINTER',), printer=pr, clouds=[cl], rain=[.85], sheep=[sh], flags=[])
    if t < ex[1]: return dict(base_, eye=(cl[0] + .6, 108.5, cl[2] - 3.4), to=(cl[0], 123, cl[2] - 1.3), fov=34, focus=14, look=[0])
    if t < ex[2]: return dict(base_, eye=(pr[0] - 1.2, 115.4, pr[2] + 1.7), to=(pr[0], 121, pr[2] + .8), fov=33, focus=5.7, look=[0])
    if t < allof: return dict(base_, eye=(sh[0] - .5, 109.6, sh[2] + 1.15), to=(sh[0] - .05, 113, sh[2] + .85), fov=34, focus=3.3, look=[-.55 + .15 * ss(ex[2] + .8, ex[2] + 1.6, t)])
    u = ss(allof, s.dur, t); return dict(base_, eye=(P(116) + .2 - .8 * u, lerp(102, 99, u), ground('way', P(100), 100) + 2.4), to=(P(118) - 1.2, 119, sh[2] + 4.6), fov=50, focus=16, aper=6, look=[-.5])
def zero(s, t):
    k, y = summit(s, t, 1, 80., s.c(0) - .3, 0); return dict(k, sheep=[friend('way', y - .9, 1.5)], look=[-.4])

def question(s, t):
    c = lambda *k: s.c(*k); cut = c(3) - .4; q = lambda a: round(a * 10) / 10; u = t / s.dur
    if t < cut:
        a = q(ss(c(0, 1) + .5, c(0, 1) + 1.1, t) * (1 - ss(c(1) - .7, c(1) - .1, t))); b = q(ss(c(1) - .1, c(1) + .5, t)); lit = q(ss(s.w(1, 'last'), s.w(1, 'last') + .4, t))
        def draw(k):
            k.c.scale(1, 1.35)
            if a > 0: k.text('How long', 0, 19.4, 5.4, CREAM, a, edge=BLUET); k.text('will it take?', 0, 13.2, 6.0, CREAM, a, edge=BLUET)
            if b > 0: k.text('How long did it take', 0, 19.6, 4.2, CREAM, b, edge=REDT); k.text('last time?', 0, 12.6, 7.6, mixv(CREAM, REDT, lit), b, edge=CREAM if lit > .5 else REDT)
        return dict(name='board', eye=(lerp(-3, 3, u), -15, 13.5), to=(0, 22, 10.5), fov=44, focus=36, aper=5, sheep=[at_ground('board', lerp(-17, -8, clamp(t / cut)), 11.0, -1.45)], look=[.35 * math.sin(t * .8)], wpos=at_ground('board', 13.5, 5.2, .30), walk=(0., 0., .2 * math.sin(t * .5)), sit=0., **cloth(('q', a, b, lit), (-24, 24, 2, 44), draw, 3072))
    m = c(4, 0) + 1.0; v = ss(m, m + 1.6, t); S = [(-14, 33, 5), (-9, 29.5, 9), (-12.5, 26, -4), (-6, 23, 3.5), (-10.5, 19.5, 11), (-4.5, 16.5, -3), (-8, 13, 6.5), (-13, 10.5, 1.5)]; F = []
    for i, (x, y, g) in enumerate(S): k = ss(cut + .2 + .16 * i, cut + .6 + .16 * i, t); F.append(flag('board', lerp(x, g if i % 2 == 0 or g > 0 else x * .45, v), y, .85 * max(k, .02)))
    def draw(k): [k.stitch((0, 7 + 1.5 * i), (0, 7.9 + 1.5 * i), CREAM, .5) for i in range(20)]
    return dict(name='board', eye=(0, -16, 15), to=(-1.5 + 1.5 * v, 21.5, 10), fov=44, focus=37, aper=5, flags=F, wpos=at_ground('board', 13.5, 5.2, .30), walk=(0., 0., .15 * math.sin(t * .5)), sit=0., sheep=[at_ground('board', 15.8, 5.4, .7)], look=[.2], **cloth('line', (-24, 24, 2, 44), draw))

def relics():
    """What stood in the way, still standing there."""
    r = on_path('way', 155., 1.6); p = at_ground('way', P(151) - 6.5, 151., .35 + math.pi); return dict(need=('ROBE', 'PRINTER'), robe=(r[0], r[1], r[2], r[3] + math.pi + .15), printer=p, clouds=[(P(92) + 9, 100., 25., 2.2)], rain=[.45])
def turn(s, t):
    yt = CREST[3] - .4; g = ground('way', P(yt), yt); a = s.e(0) + .4; b = a + 4.6; u = ss(a, b, t); ang = math.pi * u; rad = lerp(6.4, 7.6, u); x0, y0 = P(yt), yt; e = (x0 - rad * math.sin(ang) * 1.0 + 1.3 * math.cos(ang), y0 - rad * math.cos(ang), g + lerp(2.3, 5.4, u) + 3.2 * ss(b - 1.2, s.dur, t)); d = (math.sin(ang), math.cos(ang))
    k = dict(name='way', eye=e, to=(x0 + d[0] * 24, y0 + d[1] * 24, g + lerp(1.6, -3.6, u) - 3.4 * ss(b - 1.2, s.dur, t)), fov=lerp(42, 48, u), focus=rad, aper=lerp(9, 3.2, u), haze=.0030, flags=[goal(4, 1, 1.6)] + [flag('way', P(CREST[i]) + 1.6, CREST[i] - 1, 1.3) for i in (0, 1, 2)], sheep=[friend('way', yt - .25, 1.7, math.pi * ss(a + 1.4, a + 3.4, t))], look=[.3 * math.sin(t * .5)], **walker('way', yt, going=0., turn=math.pi * ss(a + .3, a + 2.6, t), head=.25 * math.sin(max(0, t - b) * .5)))
    return dict(k, **relics())
def last(s, t):
    c = lambda *k: s.c(*k); a = c(2) - .5; b = c(3, 1) - .3
    if t < a: y = 197 + .8 * t; k = behind('way', y, back=5.8, up=2.3, side=1.8, ahead=6, rise=.1, fov=42); return dict(k, name='way', flags=[goal(4, 1, 1.4)], sheep=[friend('way', y + .4, 1.25)], look=[.5 * bump(t, 2, 6)], **walker('way', y))
    if t < b: y = 205 + .8 * (t - a); u = (t - a) / (b - a); z = ground('way', P(y), y); return dict(name='way', eye=(P(y) + lerp(7.4, 6.2, u), y - 8.5, z + 2.2), to=(P(y) + 1.6, y + 5, z + 2.3), fov=42, focus=11, aper=7, flags=[goal(4, 1, 1.4)], sheep=[friend('way', y + 1.6 + 3.2 * u, .7)], look=[0], **walker('way', y))
    g = party(); return dict(name='way', need=('TEA',), tea=g, kettle=ss(b + .4, b + 2.0, t), eye=(g[0] - 2.3, g[1] - 3.9, g[2] + 1.35), to=(g[0] + .1, g[1] + .3, g[2] + .42), fov=34, focus=4.6, aper=10, flags=[flag('way', LD.TEA[0] + 3.6, LD.TEA[1] + 2.2, 1.0)])
def party(): x, y = LD.TEA; return (x, y, ground('way', x, y) + .02, 0.)
def guest(): x, y = LD.TEA; return at_ground('way', x + 1.75, y - .95, 0.)
def tea(s, t):
    yt = CREST[4] + .9; arr = s.c(1) - 1.2; g = party(); sh = guest()
    if t < arr: y = yt - .95 * (arr - t) - .3; k = behind('way', y, back=5.6, up=1.7, side=1.7, ahead=6, rise=1.9, fov=38); return dict(k, name='way', flags=[flag('way', LD.TEA[0] + 3.6, LD.TEA[1] + 2.2, 1.0)], need=('TEA',), tea=g, kettle=1., sheep=[sh], look=[0], tuck=[1.], **walker('way', y))
    m = s.c(1) + 3.0
    if t < m: return dict(name='way', need=('TEA',), tea=g, kettle=1., sheep=[sh], look=[1.5 * ss(m - 2.4, m - 1.5, t)], tuck=[1.], flags=[flag('way', LD.TEA[0] + 3.6, LD.TEA[1] + 2.2, 1.0)], eye=(g[0] - 1.5, g[1] - 4.3, g[2] + 1.45), to=(g[0] + .75, g[1] - .5, g[2] + .62), fov=36, focus=4.7, aper=9)
    u = ss(m, s.dur, t); w = at_ground('way', g[0] - 1.45, g[1] - 1.45, 0); q = sh; return dict(name='way', need=('TEA',), tea=g, kettle=1., sheep=[q], look=[.75 * bump(t, m + 2.5, m + 6.5, .6)], tuck=[1.], flags=[flag('way', g[0] + 3.6, g[1] + 2.2, 1.0)], eye=(g[0] + .2, g[1] - lerp(6.2, 9.5, u), g[2] + lerp(1.7, 2.6, u)), to=(g[0] + .1, g[1] + 3, g[2] + lerp(1.0, 1.75, u)), fov=40, focus=lerp(5.6, 8.8, u), aper=7, wpos=w, walk=(0., 0., -.5 * bump(t, m + 3.2, m + 7.2, .6)), sit=1.)
SCENES = dict(others=others, law=law, cold=cold, title=title, walk=walk, students=students, check=check, book=book, opera=opera, top=top, why=why, zero=zero, question=question, turn=turn, last=last, tea=tea)
def picture(t):
    s = at(t); k = SCENES[s.id](s, t - s.start); u = hour(t); L = daylight(u); dim = k.pop('amb_', 1.); L['amb'] *= dim; L['sunc'] = tuple(v * dim ** 3 for v in L['sunc']); F = timeline()['duration']; e = k['eye']; dx, dz = breathe(t, .012); k['eye'] = (e[0] + dx, e[1], max(e[2], ground(k['name'], e[0], e[1]) + .55) + dz)
    return stamp(caption(shoot(light=L, time=t, fade=ss(0, .8, t) , **k), t), t)

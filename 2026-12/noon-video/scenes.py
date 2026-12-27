"""What happens on the floor, one function for each shot. Each returns the arguments of look.church for a moment of its shot."""
import math
from functools import lru_cache
from look import *

def view(x, y, back, high, aim=0., side=0., fov=40.):
    """From south of the point (x, y), so that what is inlaid stands upright."""
    return dict(eye=(x - back, y + side, high), look=(x + aim, y, 0.), fov=fov)
def blend(a, b, u): return dict(eye=mixv(a['eye'], b['eye'], u), look=mixv(a['look'], b['look'], u), fov=lerp(a.get('fov', 40.), b.get('fov', 40.), u))
def drift(v, t, dx=.03, dz=-.012): return {**v, 'eye': (v['eye'][0] + dx * t, v['eye'][1], v['eye'][2] + dz * t)}
def slab(I, x, y, L, B, a=1.):
    """The frame of a stone in the floor, L long and B wide, its middle at (x, y)."""
    I.box(x - L / 2, x + L / 2, y - B / 2, y + B / 2, BRASS, a, .022); I.box(x - L / 2 + .07, x + L / 2 - .07, y - B / 2 + .07, y + B / 2 - .07, BRASS, a * .8, .008)

# ---------------------------------------------------------------- the shots
def cold(s, t):
    a = s.c(1) - .45
    if t < a: u = t / a; return dict(eye=(27 - 2 * u, -2.6, 1.3), look=(4, 0, lerp(21, 25.5, ss(0, 1, u))), fov=lerp(56, 44, ss(0, 1, u)), light=(MARK, .2), gain=26, beam=.9 * ss(s.c(0, 1) - .3, s.c(0, 1) + 1.2, t), fade=ss(.1, 1.6, t), amb=.9)
    q, z = t - a, NEWYEAR; y = keys(q, (.5, 2.1), (s.c(2) - a - .1, .52), (s.c(3) - a, .30), (s.dur - a, -.10)); on = ss(.4, 1.8, q); k = ss(s.c(2, 1) - .5, s.c(2, 1) + 1.0, t)
    return dict(**drift(blend(view(z - .5, -.6, 6.4, 1.75, .9, 0, 42), view(z - .1, .1, 3.0, 1.05, .35, -.5, 40), k), q, .012, 0), light=(z, y), gain=26 * on, beam=(.8 - .4 * k) * on)

TX = 60.
@lru_cache(4)
def _title(n):
    I = Inlay(TX - 2.4, TX + 2.6, -3.6, 1.4); u = n / 40
    x = TX + 1.15
    for i, tx in enumerate(('THE SUN', 'WOULD LIKE', 'A WORD')): f = font('Cinzel', 100, wght=700); z = 2.72 / ((f.measureText(tx) + 4. * (len(tx) - 1)) / 100); x -= z * .72; I.text(tx, x, -.32, z, IVORY, 1, 0., 700, .04, ss(.12 * i, .6 + .12 * i, u)); x -= .20
    return I
@lru_cache(2)
def _wrong(n): I = Inlay(TX - 2.4, TX + 2.6, -3.6, 1.4); u = n / 20; I.text('1582', TX - .10, -.42, 1.15, IVORY, 1, 0., 700, .03, u); I.text('TEN DAYS WRONG', TX - .72, -.44, .245, BRASS, 1, 0., 700, .06, ss(.4, 1, u)); return I
def title(s, t):
    a, b = s.c(0) - .1, s.c(1) - .3; v = drift(view(TX, -1.05, 3.9, 3.5, .05, 0, 44), t, .02, -.006); y = keys(t, (.0, 2.8), (a + .1, -3.4)); 
    if t < a: return dict(**v, light=(TX + .25, y), inlay=_title(round(40 * ss(.5, 2.4, t))), beam=.35, fade=ss(0, .5, t))
    if t < b: return dict(**v, light=(TX + .1, keys(t, (a, 2.6), (a + 2.2, .55), (b, .25))), inlay=_wrong(round(20 * ss(a, a + 1.6, t))), beam=.35)
    u = t - b; return dict(eye=(TX - 9 + .25 * u, -1.6, 1.0 + .10 * u), look=(TX + 1, -.2, .9), fov=50, light=(TX + .1, .25 - .12 * u), beam=.8)

@lru_cache(2)
def _noon(n): I = Inlay(MARK - 1.6, MARK + 1.8, -2.6, .8); u = n / 20; I.text('NOON', MARK - .16, -.62, .52, IVORY, 1, 0., 700, .05, u); return I
def line(s, t):
    a, b = s.c(1) - .3, s.c(2) - .3
    if t < a:
        u = ss(s.c(0, 1) - 1.6, s.c(0, 1) + .5, t); return dict(eye=(MARK - 7.5 + .1 * t, -2.7, 1.5), look=mixv((3, 0, 24.5), (MARK + 1.5, -.3, .4), u), fov=lerp(46, 44, u), light=(MARK, .45 - .02 * t), beam=1.)
    if t < b:
        m = s.w(1, 'Really'); y = keys(t, (a, 1.25), (m, 0.), (b, -.16)); return dict(**drift(view(MARK + .1, -.75, 2.5, 1.75, .1), t - a), light=(MARK, y), inlay=_noon(round(20 * ss(m - .5, m + .5, t))), beam=.3)
    m = s.c(2, 1); q = [m - .2 + 1.15 * i for i in range(4)]; k = sum(ss(x, x + .62, t) for x in q) - 1.5; x = MARK - 2 - STEP * k; hop = sum(math.sin(math.pi * clamp((t - z) / .62)) for z in q)
    return dict(eye=(MARK - .3 - .05 * (t - b), -2.75, .95), look=(MARK - 2.1, .1, .42), fov=44, light=(x + .10, .03), chair=(x - .30, .0, math.pi), beam=.5)

MONTHS = [('JUNE', 92.8), ('JULY', 123), ('AUGUST', 154), ('SEPTEMBER', 185), ('OCTOBER', 215), ('NOVEMBER', 246), ('DECEMBER', 275.6)]
def year(s, t):
    b, c = s.c(1), s.c(2); d = keys(t, (b - .4, 92.8), (s.e(1) - 1.2, 275.6), (c, 275.6), (s.dur + .6, 455)); x = noon(d); I = Inlay(6, 72, -3.2, 3.2, 4096)
    for k in range(93, int(min(d, 276)) + 1): I.sunprint(noon(k), 0, .075)
    for nm, k in MONTHS:
        if k in (92.8, 275.6): I.text(nm, noon(k) - .24, -.75, .62 if k < 200 else .42, IVORY, ss(k - 14, k - 2, d) if k > 93 else ss(.2, 1.2, t), 0., 700)
        else: I.text(nm, noon(k) - .15, -.60, .36, IVORY, .9 * ss(k - 6, k + 1, d), 0., 600)
    I.text('10 M', JUNE - .74, -.76, .34, BRASS, ss(s.c(0, 1), s.c(0, 1) + .6, t), 0., 700); I.text('67 M', DECEMBER - .74, -.76, .34, BRASS, ss(s.c(1, 1) - .2, s.c(1, 1) + .4, t), 0., 700)
    f = keys(t, (b - .2, JUNE), (s.e(1) - .9, DECEMBER)); v = view(f + .2, -1.0, 4.6, 2.5, -.55, 0, 44); w = dict(eye=(18, -2.4, 6.2), look=(52, .2, 0), fov=44)
    return dict(**blend(v, w, ss(c - .5, c + 1.6, t)), light=(x, 0.), inlay=I, beam=.45, gain=26)

def digits(n): return f'{n}'
def count(s, t):
    X = MARK; I = Inlay(X - 1.5, X + 1.9, -2.7, .7); L1, L2, L3 = s.c(1), s.c(2), s.c(3); I.line(X, -.62, X, .30, .016); m = ss(s.c(0, 1) + 1.4, s.c(0, 1) + 2.4, t); I.text('SPRING', X - .22, -.70, .18, BRASS, m, 0., 700)
    v = drift(view(X + .16, -.78, 2.45, 1.95, .0), t, .008, -.006); y = 0.; x = X
    if t < L1 + 1.4: x = X; y = keys(t, (s.c(0, 1) - 1.2, 1.7), (s.c(0, 1) + 1.8, 0.)); 
    n63, n64, n65 = min(s.w(1, 'sixtythree'), s.w(1, 'Sixtyfour') - .9) - .15, s.w(1, 'Sixtyfour') - .15, s.w(1, 'Sixtyfive') - .15; pos = lambda n: X + STEP * (365.2422 - n)
    if L1 + .2 < t < L2 - .2:
        d = keys(t, (L1 + .3, 0.), (n63, 363.)) if t < n63 else 363 + ss(n64 - .1, n64 + .3, t) + ss(n65 - .1, n65 + .3, t); x = noon(d) if d < 355 else pos(d); I.text(str(int(d + .5)), X + .42, -.62, .60, IVORY, bump(t, L1 + .3, L2 - .25), 0., 700, .02)
    e = s.w(1, 'nine') - .4
    if t > e and t < L2 + 1.2: I.text('9 CM', X + .06, -.70, .14, IVORY, ss(e, e + .5, t) * (1 - ss(L2 + .8, L2 + 1.2, t)), 0., 700)
    if t > e: I.line(pos(365), -.56, pos(365), .24, .010, IVORY, ss(e, e + .4, t))
    if t >= L2 - .2:
        A = [s.w(2, 'eighteen') - .3, s.w(2, 'twentyseven') - .3, s.w(2, 'thirtyfive') - .4]; D = [18, 27, 35]; k = 1 + sum(ss(a, a + .5, t) for a in A); g = s.w(2, 'extra') - .3; x = X + SHORT * k - STEP * ss(g, g + .8, t)
        for i, a in enumerate(A): I.line(X + SHORT * (i + 2), -.56, X + SHORT * (i + 2), .24, .010, IVORY, ss(a + .2, a + .5, t))
        for i, a in enumerate(A): I.text(f'{D[i]} CM', X + SHORT * (i + 2) + .02, -.70, .14, IVORY, bump(t, a + .1, A[i + 1] + .1 if i < 2 else L3 - .4, .25), 0., 700)
        I.text('+ 1 DAY', X + .62, -.62, .30, BRASS, bump(t, g, L3 + .2), 0., 700)
    I.text('CAESAR', X + .62, -.62, .34, IVORY, ss(L3 + .3, L3 + 1.1, t), 0., 700); I.text('365 ¼', X + .20, -.63, .36, BRASS, ss(s.w(3, 'fourth') - .3, s.w(3, 'fourth') + .4, t), 0., 700)
    return dict(**v, light=(x, y), inlay=I, beam=.28)

def mm(s, t):
    X = MARK; c1, c2, c3 = s.c(1), s.c(2), s.c(3); near = dict(eye=(X - .30, -.150, .200), look=(X - .022, -.115, 0), fov=38); z = c3 - .5; far = view(X - 2.2, -1.15, 4.9, 3.9, -.75, 0, 46)
    mid = view(X - .15, -.45, 1.5, 1.25, .0, 0, 40); four = view(X - .75, -.75, 2.6, 2.2, -.1, 0, 42)
    if t < z:
        I = Inlay(X - .16, X + .12, -.36, .10); I.line(X, -.075, X, .055, .0016, DARK); k = keys(t, (s.w(0, 'past') - .5, 0.), (s.w(0, 'past') + .1, 1.), (c2 - .2, 1.), (c3 - .8, 7.))
        for i in range(1, 9): I.line(X - PAST * i, -.060, X - PAST * i, .045, .0007, DARK, clamp(k - i + 1))
        I.text('THE MARK', X + .0045, -.150, .0135, IVORY, ss(.8, 1.6, t), 0., 700); w = s.w(0, 'three') - .2; I.text('3 MM', X - .0245, -.150, .0200, IVORY, ss(w, w + .5, t), 0., 700)
        I.text('11 MINUTES', X - .046, -.150, .0160, BRASS, ss(s.w(1, 'eleven') - .2, s.w(1, 'eleven') + .5, t), 0., 700)
        u = ss(0, 1.6, t); return dict(**drift(blend(view(X, -.3, 1.2, 1.0, 0, 0, 40), near, u), t, .0008, -.0004), light=(X - PAST * k + .07, .115), gain=lerp(20, 4.2, u), inlay=I, beam=0.)
    I = Inlay(X - 4.9, X + 1.1, -4.4, 1.6, 3072); I.line(X, -.62, X, .30, .016); a1, a2, a3 = c3 + .3, s.c(3, 1), s.c(3, 2); yrs = keys(t, (c3 - .4, 8.), (a1 + 1.4, 100.), (a2 + .1, 100.), (a2 + 1.6, 400.), (a3 + .2, 400.), (a3 + 3.0, 1257.)); x = X - PAST * yrs
    I.box(x, X, -.030, .030, IVORY, .9); I.sole(X - .285, -.36, .285, IVORY, ss(a1 + .6, a1 + 1.3, t))
    I.text('100 YEARS', X - .20, -.62, .16, IVORY, ss(a1 + .6, a1 + 1.4, t), 0., 700); I.text('400 YEARS', X - 1.12, -.62, .24, IVORY, ss(a2 + .8, a2 + 1.6, t), 0., 700); I.sole(X - 1.14, -.36, .285, IVORY, ss(a2 + .8, a2 + 1.5, t), -1)
    I.text('1250 YEARS', X - 3.30, -.62, .34, IVORY, ss(a3 + 1.6, a3 + 2.6, t), 0., 700); I.text('3.5 M', X - 3.82, -.62, .34, BRASS, ss(s.w(3, 'half') - .5, s.w(3, 'half') + .2, t), 0., 700)
    v = blend(mid, four, ss(a2 - .5, a2 + 1.4, t)); v = blend(v, far, ss(a3 - .3, a3 + 2.4, t)); return dict(**v, light=(x, 0.), inlay=I, beam=.25)

@lru_cache(3)
def _slab(kind, n):
    x = 40.; I = Inlay(x - 1.9, x + 1.9, -1.9, 1.9); u = n / 24; slab(I, x, 0, 3.0, 2.9); B = lambda q, w=.4: ss(q, q + w, u)
    if kind == 'lilio':
        I.box(x - 1.40, x + 1.40, -1.35, 1.35, DARK, .86); [I.text(tx, x + dx, 0, sz, c, 1, .5, 700, .05, B(q)) for tx, dx, sz, c, q in (('LUIGI LILIO', .52, .27, IVORY, 0), ('PHYSICIAN', .16, .19, IVORY, .2), ('DIED 1576', -.52, .19, IVORY, .35), ('SIX YEARS TOO EARLY', -.92, .125, BRASS, .6))]
    else:
        I.box(x - 1.40, x + 1.40, -1.35, 1.35, DARK, .86); [I.text(tx, x + dx, y, sz, c, 1, .5, 700, .04, B(q)) for tx, dx, y, sz, c, q in (('TERESA OF ÁVILA', .70, 0, .20, IVORY, 0), ('4', -.18, .62, .85, IVORY, .3), ('15', -.18, -.58, .85, IVORY, .55), ('OCTOBER 1582', -.95, 0, .22, IVORY, .45))]; I.line(x - .30, .18, x + .48, .18, .022, BRASS, B(.4))
    return I
def ten(s, t):
    X = MARK; a2, a3, a4 = s.c(2) - .3, s.c(3) - .3, s.c(4) - .3
    if t < a2:
        I = Inlay(X - 4.6, X + .9, -4.0, 1.5, 3072); I.line(X, -.62, X, .30, .02); q = s.c(1, 1); d = keys(t, (q - .3, 11.), (q + 2.8, 21.)); on = ss(s.c(1) + 1.6, s.c(1) + 2.6, t); I.text('21 MARCH', X + .20, -.62, .30, BRASS, ss(s.c(0, 1) + 3.0, s.c(0, 1) + 4.0, t) * (1 - on), 0., 700)
        I.text('11 MARCH', X + .20, -.62, .30, IVORY, on, 0., 700)
        for k in range(12, 22):
            x = X - STEP * (k - 11); I.text(str(k), x - .09, -.62, .26 if k < 21 else .34, IVORY if k < 21 else BRASS, ss(k - .5, k + .1, d), 0., 700); I.sunprint(x + STEP, 0, .55 * ss(k - .6, k, d))
        v = blend(view(X - .1, -.75, 2.8, 2.2, .1), view(X - 1.9, -.95, 4.9, 3.9, -.75, 0, 46), ss(s.c(1) + .5, q + 1.5, t)); return dict(**drift(v, t, .006, 0), light=(X - STEP * (d - 11), keys(t, (0, 1.4), (s.c(0, 1), .0))), inlay=I, beam=.25)
    if t < a3: u = t - a2; return dict(**drift(view(40, 0, 3.4, 3.5, -.48, -.5, 43), u, .03, -.03), light=(40.9 - .05 * u, 1.75 - .16 * u), inlay=_slab('lilio', round(24 * ss(.3, 3.2, u))), beam=.3)
    if t < a4:
        x = 47.; I = Inlay(x - 1.6, x + 2.0, -3.3, 3.3, 3072); g0, g1 = s.w(3, 'throw') - .2, s.w(3, 'throw') + 1.6; c0 = s.w(3, 'got') - 1.0; sink = lambda i: ss(g0 + .12 * i, g0 + .12 * i + .5, t); close = ss(c0, c0 + 1.3, t); w = .355
        I.box(x - .52, x + .52, -3.2, 3.2, DARK, .85); I.box(x + .80, x + 1.34, -1.75, 1.75, DARK, .85); I.text('OCTOBER 1582', x + .94, 0, .36, IVORY, 1, .5, 700, .06)
        for d in range(1, 19):
            gone = 5 <= d <= 14; y = (9.5 - d) * w - (5 * w * close if d < 5 else -5 * w * close if d > 14 else 0); a = 1 - (sink(d - 5) if gone else 0)
            if a > 0: I.box(x - .24, x + .24, y - w / 2 + .012, y + w / 2 - .012, IVORY, a); I.text(str(d), x - .085, y, .21, DARK, a, .5, 700, 0.)
        for d, nm in ((4, 'THU'), (15, 'FRI')): y = (9.5 - d) * w - (5 * w * close if d < 5 else -5 * w * close); I.text(nm, x - .42, y, .13, BRASS, ss(c0 + .5, c0 + 1.2, t), .5, 700)
        u = t - a3; v = blend(view(x, 0, 4.6, 4.7, .1, 0, 46), view(x, 0, 3.0, 3.1, .05, 0, 42), ss(c0, c0 + 2, t)); y4 = (9.5 - 4) * w - 5 * w * close; return dict(**v, light=(x + .0, keys(t, (a3, 3.0), (g0 - .3, y4), (c0 + .2, y4), (c0 + 1.9, -w / 2))), inlay=I, beam=.25)
    u = t - a4; return dict(**drift(view(40, 0, 3.4, 3.5, -.48, .5, 43), u, .03, -.03), light=(40.16, keys(u, (0, 1.6), (s.c(4, 1) - a4, .62), (s.w(4, 'fifteenth') - a4, -.58), (s.w(4, 'same') - a4 + .4, .18))), gain=keys(u, (0, 14.), (s.dur - a4, 11.)), inlay=_slab('teresa', round(24 * ss(.2, 3., u))), beam=.25, amb=.85)

def rule(s, t):
    x = 53.; b = s.c(1) - .3; I = Inlay(x - 2.0, x + 2.0, -3.2, 3.2, 3072); T = [.6] + [s.w(0, k) - .2 for k in ('1700', '1800', '1900', '2000', '2100')]; k = 0
    if t < b:
        for i, yr in enumerate((1600, 1700, 1800, 1900, 2000, 2100)):
            X, y = x + (.72 if i < 3 else -.62), (2.0, 0., -2.0)[i % 3]; a = ss(.3 + .1 * i, 1.0 + .1 * i, t); u = ss(T[i], T[i] + .4, t); k += u; keep = yr in (1600, 2000)
            I.box(X - .52, X + .52, y - .88, y + .88, DARK, .75 * a); I.text(str(yr), X + .06, y, .44, IVORY, a * lerp(.45, 1, u), .5, 700); I.box(X - .40, X - .06, y - .52, y + .52, BRASS, a * (1 if keep else 1 - u), 0); I.text('29 FEB', X - .315, y, .22, DARK, a * (1 if keep else (1 - u)), .5, 700)
            if not keep: I.box(X - .40, X - .06, y - .52, y + .52, BRASS, a * u * .55, .010)
        n = sum(t > q for q in T); p = [(x + (.72 if i < 3 else -.62), (2.0, 0., -2.0)[i % 3]) for i in range(6)]; now = p[max(n - 1, 0)]; old = p[max(n - 2, 0)]; u = ss(0, .5, t - T[max(n - 1, 0)]); return dict(**drift(view(x, 0, 4.9, 4.7, -.25, 0, 46), t, .03, 0), light=(lerp(old[0], now[0], u) + .55, lerp(old[1], now[1], u) + .75), inlay=I, beam=.2, gain=16)
    u = t - b; X = MARK; I = Inlay(X - .16, X + .12, -.36, .10); I.line(X, -.075, X, .055, .0012, DARK); I.line(X - .000115 * 1.2 - .0012, -.060, X - .000115 * 1.2 - .0012, .045, .0004, IVORY); I.text('27 SECONDS', X + .0055, -.150, .0150, IVORY, ss(.3, 1.1, u), 0., 700); q = s.w(1, 'tenth') - b; I.text('0.1 MM', X - .024, -.150, .0200, BRASS, ss(q - .2, q + .4, u), 0., 700)
    q = s.c(1, 1) - b; I.text('1 DAY IN 3000 YEARS', X - .046, -.150, .0105, IVORY, ss(q + .8, q + 1.8, u), 0., 700); return dict(**drift(dict(eye=(X - .30, -.150, .200), look=(X - .022, -.115, 0), fov=38), u, .001, -.0006), light=(X + .07, .125 - .002 * u), gain=4.2, inlay=I, beam=0.)

def world(s, t):
    b, c = s.c(1) - .3, s.c(2) - .3; x = 57.
    if t < b:
        I = Inlay(x - 1.9, x + 1.9, -3.2, 3.2, 3072); q = s.c(0, 1); I.text('1582', x + .98, 1.7, .52, BRASS, ss(.3, 1, t), .5, 700); I.text('NOT YET', x + .98, -1.7, .52, BRASS, ss(q, q + .7, t), .5, 700)
        for i, (l, r) in enumerate((('ROME', 'BRITAIN'), ('SPAIN', 'SWEDEN'), ('PORTUGAL', 'RUSSIA'), ('POLAND', 'GREECE'))): I.text(l, x + .40 - .50 * i, 1.7, .34, IVORY, ss(.6 + .2 * i, 1.3 + .2 * i, t), .5, 600); I.text(r, x + .40 - .50 * i, -1.7, .34, IVORY, ss(q + .3 + .2 * i, q + 1. + .2 * i, t), .5, 600)
        return dict(**drift(view(x, 0, 4.7, 4.5, -.05, 0, 46), t, .02, 0), light=(x + .3 - .9 * ss(0, b, t), keys(t, (0, 2.9), (q, .9), (q + 1.4, .22))), inlay=I, beam=.2, gain=16)
    if t < c:
        I = Inlay(x - 1.4, x + 1.6, -2.4, 2.4, 3072); I.box(x + .70, x + 1.26, -1.75, 1.75, DARK, .8); I.text('SWEDEN 1712', x + .84, 0, .40, IVORY, ss(b, b + .8, t), .5, 700); I.box(x - .62, x + .56, -2.0, 2.0, DARK, .8); a = s.w(1, 'thirtieth') - .3; f = s.w(1, 'Friday') - .2
        for i, d in enumerate((28, 29, 30)):
            y = 1.28 - 1.28 * i; e = 1. if d < 30 else ss(a, a + .5, t); I.box(x - .50, x + .44, y - .58, y + .58, IVORY if d < 30 else BRASS, e); I.text(str(d), x - .20, y, .62, DARK, e, .5, 700, 0.); I.text('FEBRUARY', x - .40, y, .145, DARK, e, .5, 700, .02)
        I.text('FRIDAY', x - .98, -1.28, .25, BRASS, ss(f, f + .4, t), .5, 700); u = t - b; return dict(**drift(view(x, 0, 3.6, 3.5, -.05, 0, 44), u, .02, 0), light=(x + .42, keys(t, (b, 2.6), (a - .4, .5), (a + .4, -.78))), inlay=I, beam=.2, gain=14)
    I = Inlay(x - 1.7, x + 1.7, -2.9, 2.9, 3072); r = s.w(2, 'Russia') - .2; k = s.c(2, 1); a = 1 - ss(k - .1, k + .4, t); [(I.text(n, x + .36, y, .36, IVORY, ss(q, q + .5, t) * a, .5, 700), I.text(yr, x - .42, y, .66, BRASS, ss(q + .4, q + .9, t) * a, .5, 700, .02)) for n, yr, y, q in (('BRITAIN', '1752', 1.35, c + .1), ('RUSSIA', '1918', -1.35, r))]
    z = s.w(2, 'November') - .5; kk = ss(k + .1, k + .6, t); I.box(x - .74, x + 1.0, -2.25, 2.25, DARK, .85 * kk); I.text('25 OCTOBER', x + .34, 0, .50, IVORY, ss(k + .3, k + .9, t), .5, 700); I.text('7 NOVEMBER', x - .50, 0, .50, BRASS, ss(z, z + .5, t), .5, 700); u = t - c; return dict(**drift(view(x, 0, 4.0, 3.9, -.05, 0, 45), u, .02, 0), light=(x + 1.15, keys(t, (c, 2.6), (r, 1.5), (r + 1, -1.2), (s.dur, -2.0))), inlay=I, beam=.2, gain=14)

def cassini(s, t):
    c1, c2, c3, c5, c6 = (s.c(i) - .3 for i in range(1, 6))
    if t < c2:
        x = 34.; I = Inlay(x - 1.5, x + 2.5, -3.2, .8); I.text('CASSINI', x + .30, -.45, .58, IVORY, (1 - ss(c1 - .6, c1, t)) * ss(s.w(0, 'Cassini') - .2, s.w(0, 'Cassini') + .8, t), 0., 700); I.text('1655', x - .42, -.45, .52, BRASS, (1 - ss(c1 - .6, c1, t)) * ss(s.w(0, '1655') - .2, s.w(0, '1655') + .5, t), 0., 700)
        u = ss(s.c(0, 1) - .5, c2, t); return dict(eye=(x - 4.2 - 1.5 * u, -1.6, 2.6 - 1.2 * u), look=mixv((x + .3, -1.2, .1), (x - 1, -.4, 1.9), u), fov=44 + 8 * u, light=(x + .2, 1.0 - .055 * t), inlay=I, beam=lerp(.4, 1., u))
    if t < c3: u = t - c2; return dict(eye=(36.6, -2.9, 1.0), look=(38.6 + .02 * u, .2, .55), fov=42, light=(38.4, .45 - .03 * u), chair=(39.6, -.7, -2.3), beam=.8, amb=lerp(1., .62, ss(0, 3, u)), gain=22)
    x = DECEMBER if t < c5 else 60.; I = Inlay(x - 2.3, x + 2.2, -3.2, 2.6, 3072)
    if t < c5:      # the two prints, both in their real size, laid side by side
        jump = s.c(3, 1); w = ss(c3 + .2, c3 + 1.4, t); D = math.hypot(DECEMBER, HOLE); r = D * .004725 + .0135; I.oval(x, 1.15, r * D / HOLE, r, BRASS, ss(c3 + .3, c3 + 1.2, t), .020); d = math.hypot(JUNE, HOLE); q = d * .004566 + .0135; z = c3 + 2.0; I.oval(x, -1.75, q * d / HOLE, q, BRASS, ss(z, z + .8, t), .020)
        I.text('WINTER', x - 1.32, 1.15, .30, IVORY, ss(c3 + .4, c3 + 1.2, t), .5, 700); I.text('SUMMER', x - 1.32, -1.75, .30, IVORY, ss(z + .1, z + .9, t), .5, 700)
        if t > jump: a = ss(jump, jump + .8, t); I.text('168 CM', x - 1.68, 1.15, .28, BRASS, a, .5, 700); I.text('26 CM', x - 1.68, -1.75, .28, BRASS, ss(jump + 1.2, jump + 2, t), .5, 700)
        return dict(**drift(view(x, -.35, 4.0, 3.7, -.45, 0, 46), t - c3, .02, 0), light=(x, 1.15), inlay=I, beam=.2, gain=18)
    if t < c6:
        a, b = s.w(4, 'Faster') - .2, s.w(4, 'Larger') - .2; k = .52; g, h = ss(a, a + 1.4, t), ss(b, b + 1.2, t); y0 = 2.6; I.text('FASTER', x + 1.02, y0, .40, IVORY, ss(a, a + .5, t), 0., 700); I.box(x + .52, x + .86, y0 - 7 * k * g, y0, BRASS); I.text('7%', x + .56, y0 - 7 * k * g - .10, .36, IVORY, ss(a + 1, a + 1.5, t), 0., 700)
        I.text('LARGER', x - .32, y0, .40, IVORY, ss(b, b + .5, t), 0., 700); I.box(x - .82, x - .48, y0 - 3.4 * k * h, y0, BRASS); I.text('3%', x - .78, y0 - 3.4 * k * h - .10, .36, IVORY, ss(b + .8, b + 1.3, t), 0., 700)
        return dict(**drift(view(x + .1, 0, 4.3, 4.1, .0, 0, 46), t - c5, .02, 0), light=(x - .75, -2.35 + .05 * (t - c5)), inlay=I, beam=.2, gain=16)
    u = t - c6; return dict(eye=(MARK - 2.0 + .05 * u, -.5, .75), look=(MARK + .3, .05, .02), fov=40, light=(MARK, .0), beam=.5)

def twist(s, t):
    X = MARK; a, b, c = s.c(0, 1), s.c(1) + .3, s.c(3) - .6
    # the light walks as before; then the camera holds on to it, and it is the church that moves
    walk = 5.5 * math.sin(clamp(t / a) * math.pi * .5) * (1 - ss(a, b, t)); go = ss(b, b + 2.5, t); w = (t - b) * .62; xc = X + go * 13 * math.sin(w * .9) if t > b else X
    tilt = ss(s.c(2) - .4, s.c(2) + 1.5, t); q = t - s.c(2); turn = tilt * .55 * math.sin(max(q, 0) * .55); roll = tilt * .10 * math.sin(max(q, 0) * 1.0)
    k = ss(s.dur - 2.4, s.dur - .2, t); end = ss(c + .5, s.dur - 1.6, t); xc = lerp(xc, X + 8, end); turn = lerp(turn, .35, end); roll *= 1 - end
    M = (math.cos(turn), math.sin(turn)); slide = (xc - M[0] * X, M[1] * X); v = dict(eye=(X - 3.6, -1.1, 1.9), look=(X + 1.2, -.2, .25), fov=46); v = blend(v, dict(eye=(X - 5.0, -.4, 11.5), look=(X + .2, 0, 0), fov=44), ss(c - 1.2, c + 3.5, t))
    return dict(**v, light=(X + walk, .0), slide=slide, turn=turn, roll=roll, beam=.8)

def end(s, t):
    z = NEWYEAR; b, c, d = s.c(1) - .3, s.c(2) - .3, s.c(3) - .4; e = s.c(4) - .4
    if t < c:
        I = Inlay(z - 1.9, z + 1.7, -3.2, .8); q = s.c(0, 1) + 1.2; I.text('1 JANUARY', z - .12, -.52, .40, IVORY, ss(.8, 1.8, t) * 1., 0., 700); I.text('65 M', z - .72, -.52, .36, BRASS, bump(t, s.w(0, 'Sixtyfive') - .2, b + 1.5, .4), 0., 700)
        return dict(**drift(view(z, -1.1, 3.7, 2.7, .15, 0, 43), t, .02, -.01), light=(z, keys(t, (0, 2.2), (s.c(0, 1) + 2.5, .0))), inlay=I, beam=.35, fade=ss(0, .6, t))
    if t < d:
        x = 53.; I = Inlay(x - 1.6, x + 1.6, -2.6, 2.6, 3072); I.box(x - .75, x + .80, -1.9, 1.9, DARK, .75); I.text('2100', x + .10, 0, .74, IVORY, 1, .5, 700); a = s.w(2, 'twentyninth') - .3; I.box(x - .62, x - .12, -.80, .80, BRASS, 1 - ss(a, a + .8, t)); I.text('29 FEB', x - .485, 0, .32, DARK, 1 - ss(a, a + .8, t), .5, 700); I.box(x - .62, x - .12, -.80, .80, BRASS, .6 * ss(a, a + .8, t), .012)
        u = t - c; return dict(**drift(view(x, 0, 3.6, 3.3, -.05, 0, 44), u, .02, 0), light=(x + .9, 2.0 - .22 * u), inlay=I, beam=.25, gain=16)
    u = t - d; k = ss(e - .2, s.dur - 3, t); off = keys(t, (d, .16), (e, .02), (s.dur - 1.2, -2.7)); x = z - .55; return dict(eye=(z - 3.3 - .9 * k, -2.0 - .3 * k, .95 + .5 * k), look=(z - .2, -.05 - .4 * k, .36), fov=42, light=(x + .45, off), chair=(x + .05, .05, 2.72), beam=.3, gain=26 * (1 - ss(s.dur - 3.6, s.dur - 1.0, t)), amb=1 - .35 * k, fade=1 - ss(s.dur - 1.3, s.dur - .1, t))
SHOTS = dict(cold=cold, title=title, line=line, year=year, count=count, mm=mm, ten=ten, rule=rule, world=world, cassini=cassini, twist=twist, end=end)
def picture(t, captions=True, size=(W, H), spp=4):
    s = at(t); im = church(**SHOTS[s.id](s, t - s.start), time=t, size=size, spp=spp); return caption(im, t) if captions else im

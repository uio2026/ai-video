"""An evening at the fair: python film.py ... shows it. It gets darker from the first shot to the last."""
from fair import *
T = timeline()['by']; EYE, TO = (0, 2.5, 17.), (0, 3.55, 0)
def mix(a, b, k): k = ss(0, 1, k); return tuple(lerp(x, y, k) for x, y in zip(a, b))
def dusk(t): return lerp(.85, .10, (t / timeline()['duration']) ** .8)
def start(d, t, eye=EYE, to=TO, **k): d.begin(eye, to, t=t, dusk=dusk(t), night_=1 - dusk(t), **k)
def pen(d, x, y, size, tx, k=1., n=40, col=GOLD, f='Jost', wt=400, amp=.9): k > 0 and letters(d, tx, x, y, size, n, min(k, 1.), col, amp, f, wt, 1.5)
def count(d, n, unit='circles', zh='个圆', k=1., x=1610, y=470): pen(d, x, y, 170, str(n), k, 60); pen(d, x, y + 82, 54, unit, k, 30, WARM, amp=.6); pen(d, x, y + 150, 48, zh, k, 40, WARM, 'NotoSansSC', amp=.6)
def hook(d, s, u, t):
    a, b = s.c(1) - .2, s.c(2) - .1; q = s.c(1, 1); w = 2 * math.pi / 3.4; tilt = 1.30 * (1 - ss(a + .8, b - .6, u)); mid = np.array((0, lerp(2.1, 4.05, ss(a + .8, b - .6, u)), 0)); P = lambda z: V(z, mid, .034, tilt); start(d, t, mix((0, 3.3, 12.5), EYE, (u - a) / 4), mix((0, 2.2, 0), TO, (u - a) / 4)); ground(d, t); puss(d, t=t); R = 78.
    if u < b:
        n = 1 if u < s.w(1, 'small') - .1 else 2 if u < q - .1 else 3 if u < s.w(1, 'And', 1) - .1 else 4; r = (R, 26., 13., 8.); f_ = (1, -4, 7, -11); grow = [1., *(ss(0, .5, u - x) for x in (s.w(1, 'small') - .1, q - .1, s.w(1, 'And', 1) - .1))]; X = lambda v: sum(r[i] * (grow[i] if i < n else 0) * np.exp(1j * f_[i] * w * v) for i in range(4)); on = s.w(0, 'shutter') - .2; v0 = max(on, 0) if n == 1 else [0, on, s.w(1, 'small') - .1, q - .1, s.w(1, 'And', 1) - .1][n]; v = np.linspace(max(v0, u - 3.4), u, 700); u > on and d.trail(P(X(v)), GOLD, 1.0 if n > 1 else 1.1, 1.9, .13, gain=np.clip((u - v0) / .3, 0, 1) * np.ones(700)); j = [0j]
        for i in range(n): j.append(j[-1] + r[i] * grow[i] * np.exp(1j * f_[i] * w * u)); r[i] * grow[i] > .5 and d.trail(P(j[-2] + r[i] * grow[i] * np.exp(1j * np.linspace(0, 2 * math.pi, 65))), BLUE, .10, 1.1, 0)
        d.trail(P(np.array(j)), STEEL, .8, 2.0, .05, 8); d.bulbs(P(np.array(j[:-1])), WHITE, .4, 1.6, .05, 8); d.bulbs(P(np.array(j[-1:])), WHITE, 2.8, 3., .12, 26)
        if n == 1 and u < a: e = np.linspace(0, 2 * math.pi, 9)[:-1] + w * u; [d.trail(np.array([(R * .034 * .82 * math.cos(x), y, -R * .034 * .82 * math.sin(x)) for y in (.55 + .25 * math.sin(u * 3 + 2 * x), 3.4)]) + (0, .4, 0), STEEL, .20, 1.5, 0) for x in e]; top = [(R * .034 * .95 * math.cos(x), 3.8, -R * .034 * .95 * math.sin(x)) for x in np.linspace(0, 2 * math.pi, 49)]; d.trail(np.array(top), WARM, .25, 1.4, .1); d.bulbs(np.array(top[::2]), GOLD, .8, 1.8, .1, 10, gain=.6 + .4 * np.sin(np.arange(25) * 2.1 + t * 6))
    else: k = clamp((u - b) / 1.9); drawn(d, 40, 0, k ** .85, amp=1.05); machine(d, 40, k ** .85 if k < 1 else (u - b - 1.9) / 6, a=1 - .5 * ss(1.9, 2.4, u - b))
def title(d, s, u, t): start(d, t); ground(d, t, .5); puss(d, t=t); n = max(1, int(1 + 44 * ss(.5, 2.8, u) ** 1.6)); m = max(1, int(1 + 44 * ss(1.1, 3.3, u) ** 1.6)); letters(d, 'Everything', 960, 330, 205, n, 1., GOLD, 1.0); letters(d, 'Is Circles', 960, 510, 205, n, 1., GOLD, 1.0); u > .6 and letters(d, '一切都是圆', 960, 680, 118, m, 1., WARM, .8 * ss(.6, 1.2, u), 'NotoSansSC', 500)
def cat_(d, s, u, t):
    b, e, f, g = (s.c(i) - .15 for i in (1, 2, 3, 4)); start(d, t, mix((0, 3.4, 12.), EYE, u / 9)); ground(d, t); puss(d, t=t, look_=1 if u < f else -1)
    if u < b:
        nn = 6; per = 7.; tau = u / per; drawn(d, nn, max(tau - .92, 0), tau, amp=.95); machine(d, nn, tau, circles=6); k = [q for q in cat.arms(False)[0][:nn]]; return
    n, t0 = (3, b) if u < e else (10, e) if u < f else (40, f); k = clamp((u - t0) / (1.1 if n < 40 else 1.7)); drawn(d, n, 0, k, amp=1.05); machine(d, n, k if k < 1 else (u - t0) / 7, a=.8); count(d, n, k=clamp((u - t0) / .7), zh='个圆')
def sky_(d, s, u, t):
    b, e = s.c(1) - .3, s.c(2) - .3; start(d, t, (0, 2.4, 17.), mix((0, 5.2, 0), (0, 4.4, 0), u / s.dur)); ground(d, t, .35); puss(d, t=t); mid = np.array((0, 5.4, -1.)); W3 = 2 * math.pi
    loop = lambda v: 88 * np.exp(1j * W3 * v) + 36 * np.exp(1j * W3 * 5.0 * v + 2.2j); far = lambda v: np.stack([-7.2 + 14.4 * v, 6.2 + .9 * np.sin(2.6 * v + .4) + .55 * np.sin(4 * W3 * v * .5) * np.exp(-((v - .5) / .16) ** 2), 0 * v - 2.], 1)
    if u < b: v = np.linspace(0, clamp(u / (b - .1)), 900); x = v + .135 * np.sin(2 * math.pi * 1.0 * (v - .5)) * -1.9 * np.exp(-((v - .5) / .19) ** 2); p = far(v); p[:, 0] = -7.2 + 14.4 * (v - .42 * (v - .5) * np.exp(-((v - .5) / .13) ** 2) * 3.4); p[:, 1] = 6.0 + .5 * np.sin(2.4 * v) + .62 * np.exp(-((v - .5) / .10) ** 2); d.trail(p, RED, .9, 1.6, .13); d.bulbs(p[-1:], RED, 2.6, 2.8, .14, 24); return
    P = lambda z: V(z, mid, .030)
    if u < e: v1 = .02 + .98 * clamp((u - b) / (e - b - .3)); v = np.linspace(0, v1, 1600); d.trail(P(loop(v)), RED, .9, 1.6, .12); z = 88 * np.exp(1j * W3 * v1); c = np.linspace(0, 2 * math.pi, 97); d.trail(P(88 * np.exp(1j * c)), BLUE, .16, 1.2, 0); d.trail(P(z + 36 * np.exp(1j * c)), BLUE, .22, 1.2, 0); d.trail(P(np.array([0, z, loop(np.array([v1]))[0]])), STEEL, .7, 1.8, .05); d.bulbs(P(np.array([0j])), '9fd0ff', 1.8, 2.6, .12, 20); d.bulbs(P(loop(np.array([v1]))), RED, 2.6, 2.8, .14, 24); return
    k = clamp((u - e) / 1.2); d.trail(P(loop(np.linspace(0, 1, 1600))), RED, .5 * (1 - ss(s.c(2, 1) - .2, s.c(2, 1) + .5, u)) + .02, 1.6, .1); q = ss(s.c(2, 1) - .1, s.c(2, 1) + 1.2, u); ph = _phone(); q > 0 and d.trail(V(ph[:max(int(len(ph) * q), 2)], mid - (0, .2, 0), .030), GOLD, 1., 1.8, .12); q >= 1 and drawn(d, 40, 0, clamp((u - s.c(2, 1) - 1.1) / 1.1), P=lambda z: V(z - 6j, mid - (0, .2, 0), .0185), amp=.8, w=1.4)
@functools.lru_cache(1)
def _phone(): p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(-52, -92, 104, 184), 15, 15); m = skia.PathMeasure(p, True); L = m.getLength(); return np.array([(lambda q: complex(q[0].x(), -q[0].y()))(m.getPosTan(L * i / 500)) for i in range(501)])
# a man in several coats, as closed lines
MAN = [[(0, 104), (15, 100), (22, 86), (21, 70), (17, 58), (8, 50), (0, 48), (-8, 50), (-17, 58), (-21, 70), (-22, 86), (-15, 100)], [(0, 110), (20, 106), (29, 90), (28, 70), (24, 58), (25, 80), (15, 94), (0, 96), (-15, 94), (-25, 80), (-24, 58), (-28, 70), (-29, 90), (-20, 106)]] + [[(0, 40 - 9 * i), (12 + 7 * i, 48 - 3 * i), (27 + 10 * i, 41 - 4 * i), (41 + 11 * i, 24 - 6 * i), (47 + 12 * i, -8), (49 + 12 * i, -46), (0, -50), (-49 - 12 * i, -46), (-47 - 12 * i, -8), (-41 - 11 * i, 24 - 6 * i), (-27 - 10 * i, 41 - 4 * i), (-12 - 7 * i, 48 - 3 * i)] for i in range(4)]
@functools.lru_cache(16)
def _man(i): p = MAN[i]; p = p + [p[0]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p, 'f8'), axis=0).T))]; C = cat.CubicSpline(s, np.array(p, 'f8'), bc_type='periodic')(np.linspace(0, s[-1], 512, endpoint=False)); z = C[:, 0] + 1j * C[:, 1]; c = np.fft.fft(z) / 512; k = np.fft.fftfreq(512, 1 / 512).astype(int); o = [q for q in np.argsort(-np.abs(c)) if k[q]]; return k[o], c[o], c[0]
def coat(d, i, k, col, amp=.9, P=V, n=60): q, c, m = _man(i); v = np.linspace(0, k, max(int(700 * k), 4)); k > 0 and d.trail(P(m + np.exp(2j * np.pi * np.outer(v, q[:n])) @ c[:n]), col, amp, 1.7, .12)
def wavy(x, n=9): return sum((1.0, .62, -.5, .34, .27, -.21, .16, .12, -.09)[i] * np.sin((i + 1) * x + (0, 1.1, 2.3, .4, 1.9, 2.8, .7, 1.4, 2.1)[i]) for i in range(n))
def fourier(d, s, u, t):
    b, e, f = s.c(1, 1) - .3, s.c(2) - .3, s.c(3) - .3
    if u < b:
        start(d, t); ground(d, t, .8); puss(d, t=t); [coat(d, i, clamp((u - .2 - .2 * i) / 1.2), 'ffd9b0' if i == 0 else 'd8b48a', .9, P=lambda z: V(z - 10j)) for i in (0, 1)]; ws = [.8, s.c(0, 2) - .1, s.c(0, 2) + .7, s.c(0, 2) + 1.5]; [coat(d, 2 + i, clamp((u - ws[i]) / .9), (GOLD, BLUE, RED, GREEN)[i], .85, P=lambda z: V(z - 10j)) for i in range(4)]; d.bulbs(V(np.array([-8 + 66j, 8 + 66j])), WHITE, .8, 1.8, .05, 8); d.trail(V(np.array([-5 + 52j, 0 + 50.5j, 5 + 52j])), PINK, .8, 1.5, .08)
        for i in range(7): v = np.linspace(0, 1, 60); x = -60 + 20 * i; y0 = (u * 26 + 31 * i) % 90; sp = ss(s.w(0, 'sauna') - .4, s.w(0, 'sauna') + .5, u) if u > s.w(0, 'sauna') - .5 else 0; sp > 0 and d.trail(V(x + 7 * np.sin(v * 7 + u * 1.5 + i) + 1j * (20 + y0 + 60 * v)), 'cfd8e6', .30 * sp, 3.4, .5, 18, gain=np.sin(math.pi * v))
        return
    if u < e:
        start(d, t); ground(d, t, .4); puss(d, t=t); x = np.linspace(-math.pi * 1.6, math.pi * 1.6, 900); X = x * 1.55; k = ss(b + .2, b + 1.6, u); m = max(int(900 * k), 3); nw = 9 * ss(s.w(1, 'sum') - .8, s.w(1, 'sum') + .7, u); d.trail(np.stack([X[:m], 5.9 + .75 * wavy(x)[:m], 0 * x[:m]], 1), GOLD, 1.0, 1.9, .12)
        for i in range(9):
            q = clamp(nw - i); a = (1.0, .62, .5, .34, .27, .21, .16, .12, .09)[i]; q > 0 and d.trail(np.stack([X, 3.7 - .36 * i + .34 * a * np.sin((i + 1) * x + (0, 1.1, 2.3 + math.pi, .4, 1.9, 2.8 + math.pi, .7, 1.4, 2.1 + math.pi)[i]), 0 * x], 1), (BLUE, GREEN, PINK, WARM, RED)[i % 5], .55 * q, 1.4, .08)
        return
    if u < f + .35 and u < f:      # the helix: a wave from the side, a circle from the end
        k = ss(e + .5, e + 2.9, u); a = 1.53 * k; r = 13.5; start(d, t, (r * math.sin(a), 3.0, r * math.cos(a)), (0, 3.6, 0), f=lerp(50, 44, k)); ground(d, t, .4 * (1 - k), wheel=False); v = np.linspace(0, 1, 1600); th = 2 * math.pi * 5 * v - u * 2.2; d.trail(np.stack([-6.5 + 13 * v, 4.0 + 1.75 * np.sin(th), 1.75 * np.cos(th)], 1), GOLD, 1.0, 1.9, .12, near=13); d.bulbs([(6.5, 4.0 + 1.75 * math.sin(th[-1]), 1.75 * math.cos(th[-1]))], WHITE, 2.4, 2.8, .1, 22, near=13); d.trail([(-6.5, 4., 0), (6.5, 4., 0)], BLUE, .12, 1.1, 0); return
    q = u - f; no = s.w(3, 'no') - .05; on = 1. if u < no else 0. if u < no + .55 else ss(no + .55, no + .9, u) * .6; start(d, t); ground(d, t, .8 * on); puss(d, t=t); [coat(d, i, 1., 'ffd9b0' if i < 2 else (GOLD, BLUE)[i - 2], .85 * on, P=lambda z, sx=sx: V(z * .82 + sx * 62 - 8j)) for sx in (-1, 1) for i in (0, 1, 2)]; on > 0 and [d.bulbs(V(np.array([sx * 62 - 6.5 + 54j, sx * 62 + 6.5 + 54j])), WHITE, .8 * on, 1.7, .05, 8) for sx in (-1, 1)]; on > 0 and [d.trail(V(np.array([sx * 62 - 5 + 42.5j, sx * 62 + 44j, sx * 62 + 5 + 42.5j])), PINK, .8 * on, 1.5, .08) for sx in (-1, 1)]
def square(x, n): return 4 / math.pi * sum(np.sin((2 * j + 1) * x) / (2 * j + 1) for j in range(n))
def corner(d, s, u, t):
    c1, c2, c3 = s.c(1) - .2, s.c(2) - .2, s.c(3) - .3; start(d, t); ground(d, t, .4); puss(d, t=t); hz = ss(c2 + .3, c2 + 1.8, u) * (1 - ss(c3, c3 + 1.2, u)); A = 1.55; mid = 4.2
    def draw(n, col, amp, w=1.9, lo=-math.pi, hi=math.pi): z0 = math.pi / (2 * max(n, 1)) if False else 0; a, b = lerp(lo, -.10, hz), lerp(hi, .42, hz); x = np.linspace(a, b, 2400); y = square(x, n); X = (x - lerp(0, .16, hz)) * lerp(2.05, 24., hz); Y = mid + lerp(A, 3.3, hz) * (y - lerp(0, .72, hz)); d.trail(np.stack([X, Y, 0 * X], 1), col, amp, w, .11)
    if hz < 1 or True: x = np.array([-math.pi, 0, 0, math.pi, math.pi]); X = (np.clip(x, lerp(-9, -.10, hz), lerp(9, .42, hz)) - lerp(0, .16, hz)) * lerp(2.05, 24., hz); y = np.array([-1, -1, 1, 1, 1.]); d.trail(np.stack([X, mid + lerp(A, 3.3, hz) * (y - lerp(0, .72, hz)), 0 * X], 1), STEEL, .7 * ss(.4, 1.2, u), 2.2, .05, 8)
    if u > c1: w = [s.w(1, 'One'), s.w(1, 'Three'), s.w(1, 'Ten'), s.w(1, 'hundred') - .15]; n = [1, 3, 10, 100][max(sum(u > x - .05 for x in w) - 1, 0)]; n = n if u < c2 + 1.8 else int(round(lerp(10, 60, ss(c2 + 2.0, s.e(2), u)))) if u < c3 else 100; n = int(round(lerp(100, 10, ss(c2 + .2, c2 + 1.6, u)))) if c2 + .2 < u < c2 + 1.8 else n; draw(n, GOLD, 1.0); hz < .4 and count(d, n, 'wave' if n == 1 else 'waves', '个波', 1., 470, 250)
    if hz > .9: d.trail([(-6.5, mid + 3.3 * (1.17898 - .72), 0), (8, mid + 3.3 * (1.17898 - .72), 0)], RED, .35, 1.3, .06); pen(d, 1640, 268, 60, '+9 %', ss(c2 + 2.2, c2 + 3., u), 40, RED)
def cochlea(v): a = 2 * math.pi * 2.6 * v; r = 2.55 * (1 - .80 * v); return np.stack([-3.6 + r * np.cos(a + 2.6), 4.15 + r * np.sin(a + 2.6), 0 * v], -1)
def ear(d, s, u, t):
    e1, e2, e3 = s.c(1) - .1, s.c(2), s.c(3) - .1; tn = [s.c(1), *(s.w(2, x) for x in ('Two', 'Three', 'Four'))]; full = u > e3; start(d, t); ground(d, t, .3 + .7 * full); puss(d, t=t, look_=1); k = ss(.2, 2.0, u); v = np.linspace(0, k, 700); d.trail(cochlea(v), WARM, .30, 5., .3, 16); d.trail(cochlea(v), GOLD, .5, 1.5, .06)
    sweep = s.c(0, 2) < u < e1 - .1; place = lambda f: .86 - .24 * math.log2(f); H_ = [1, 2, 3, 4] + ([5, 6, 8] if full else []); on = [(f, 1.) for f, x in zip((1, 2, 3, 4), tn) if u > x] + ([(5, .8), (6, .8), (8, .6)] if full else [])
    if sweep: q = u - s.c(0, 2); hi = u < s.w(0, 'low') - .1; on = [(6.5, 1.)] if hi else [(.72, 1.)]
    for f, a in on: p = place(f); w = np.linspace(max(p - .045, 0), min(p + .045, 1), 90); g = np.exp(-((w - p) / .018) ** 2); c = cochlea(w); r = c - (-3.6, 4.15, 0); r /= np.linalg.norm(r, axis=1, keepdims=True); osc = np.sin(t * 26 * (1 + .2 * f)) * g[:, None]; d.trail(c + .26 * a * r * osc, WHITE, 1.3 * a, 1.9, .2, 14, gain=.15 + g); d.bulbs(c[45:46], WHITE, 1.5 * a, 3, .16, 22)
    if u > e1 - .3:
        n = len(H_) if full else sum(u > x for x in tn); x = np.linspace(0, 1, 900); y = 0 * x + sum((1, .7, .55, .45, .3, .25, .15)[i] * np.sin(2 * math.pi * 3 * f * x - t * 5 * f) for i, f in enumerate(H_[:n])); d.trail(np.stack([1.1 + 7. * x, 5.9 + .52 * y, 0 * x], 1), GOLD, 1., 1.8, .12)
        for i in range(7): h_ = (3.4, 2.5, 1.9, 1.6, 1.35, 1.2, .95)[i]; o_ = i < n; X = 1.5 + .92 * i; pp = np.array([(X, .9, 0), (X, .9 + h_, 0), (X + .55, .9 + h_, 0), (X + .55, .9, 0), (X, .9, 0)]); d.trail(pp, GOLD if o_ else STEEL, .8 if o_ else .22, 1.6, .1 if o_ else 0); d.trail([(X + .08, 1.35, 0), (X + .275, 1.62, 0), (X + .47, 1.35, 0), (X + .08, 1.35, 0)], WHITE if o_ else STEEL, .9 if o_ else .2, 1.4, .1 if o_ else 0)
@functools.lru_cache(2)
def pic(kind):
    """64 by 64 lamps: a cat's face, or the ellipses that people test scanners with."""
    y, x = np.mgrid[0:64, 0:64]; X, Y = (x - 31.5) / 32, (31.5 - y) / 32
    if kind == 'cat': im = .16 + .10 * Y + 0 * X; f = (X / .62) ** 2 + ((Y + .10) / .54) ** 2 < 1; ears = np.zeros_like(X, bool); [ears.__ior__((np.abs(X - sx * .42) < .24 * np.clip((.86 - Y) / .55, 0, 1)) & (Y > .15) & (Y < .86)) for sx in (-1, 1)]; im = np.where(f | ears, .62 + .12 * np.sin(9 * X) * (Y > .2), im); [np.copyto(im, .98, where=((X - sx * .25) / .13) ** 2 + ((Y - .02) / .10) ** 2 < 1) for sx in (-1, 1)]; [np.copyto(im, .04, where=((X - sx * .25) / .04) ** 2 + ((Y - .02) / .10) ** 2 < 1) for sx in (-1, 1)]; im = np.where((np.abs(X) < .07 * np.clip((Y + .28) / .10, 0, 1)) & (Y < -.16), .95, im); [np.copyto(im, .95, where=(np.abs(Y + .28 - sl * (np.abs(X) - .2)) < .017) & (np.abs(X) > .22) & (np.abs(X) < .86)) for sl in (-.18, 0, .18)]; return im
    im = np.zeros_like(X)
    for a, A, B, x0, y0, ph in ((1., .69, .92, 0, 0, 0), (-.62, .6624, .874, 0, -.0184, 0), (-.2, .11, .31, .22, 0, -18), (-.2, .16, .41, -.22, 0, 18), (.3, .21, .25, 0, .35, 0), (.25, .046, .046, 0, .1, 0), (.25, .046, .046, 0, -.1, 0), (.25, .046, .023, -.08, -.605, 0), (.25, .046, .023, .06, -.605, 0)): c, s_ = math.cos(math.radians(ph)), math.sin(math.radians(ph)); im += a * (((X - x0) * c + (Y - y0) * s_) ** 2 / A ** 2 + ((Y - y0) * c - (X - x0) * s_) ** 2 / B ** 2 <= 1)
    return np.clip(im, 0, 1)
@functools.lru_cache(40)
def ripples(n):
    """The cat's face from the n coarsest ripples of every little square of eight by eight."""
    from scipy.fft import dctn, idctn
    im = pic('cat'); o = np.zeros_like(im); z = sorted(((i + j, i, j) for i in range(8) for j in range(8))); keep = np.zeros((8, 8)); [keep.__setitem__((i, j), 1) for _, i, j in z[:n]]
    for a in range(0, 64, 8):
        for b in range(0, 64, 8): o[a:a + 8, b:b + 8] = idctn(dctn(im[a:a + 8, b:b + 8], norm='ortho') * keep, norm='ortho')
    return np.clip(o, 0, 1)
@functools.lru_cache(40)
def rings(r): f = np.fft.fftshift(np.fft.fft2(pic('scan'))); y, x = np.mgrid[-32:32, -32:32]; return np.clip(np.fft.ifft2(np.fft.ifftshift(f * (np.hypot(x, y) <= r))).real, 0, 1), np.log1p(np.abs(f)) / np.log1p(np.abs(f)).max() * (np.hypot(x, y) <= r)
def board(d, im, x0, y0, k, col=GOLD, amp=1.): y, x = np.mgrid[0:64, 0:64]; d.bulbs(np.stack([x0 + (x - 31.5) * k, y0 - (y - 31.5) * k, 0 * x], -1).reshape(-1, 3), col, 1.5 * amp, 2.0, .035, 9, gain=(im.ravel() ** 1.9))
def photo(d, s, u, t):
    e = s.c(2) - .3; start(d, t, (0, 2.5, 15.5), (0, 3.7, 0)); ground(d, t, .3); puss(d, t=t, look_=1)
    if u < e:
        g = s.c(0, 1); r0 = s.w(0, 'adds'); n = 64 if u < g + .4 else 1 if u < r0 else int(round(lerp(1, 16, ss(r0, r0 + 1.6, u)))); th = s.c(0, 2); board(d, ripples(n), -1.9 if u > g else 0 - 1.9 * ss(g - .4, g, u), 4.15, .088, amp=ss(0, .8, u)); q = ss(g - .2, g + .6, u)
        if q > 0:
            [d.trail([(-1.9 + (i * 8 - 32) * .088, 4.15 - 32 * .088, .02), (-1.9 + (i * 8 - 32) * .088, 4.15 + 32 * .088, .02)], BLUE, .22 * q, 1.1, 0) or d.trail([(-1.9 - 32 * .088, 4.15 + (i * 8 - 32) * .088, .02), (-1.9 + 32 * .088, 4.15 + (i * 8 - 32) * .088, .02)], BLUE, .22 * q, 1.1, 0) for i in range(9)]
            m = sorted(((i + j, i, j) for i in range(8) for j in range(8))); fall = max(u - th, 0)
            for idx, (_, i, j) in enumerate(m): keep = idx < 16; y_ = fall * fall * 3.2 * (1 + .3 * math.sin(idx * 7)) if not keep else 0; X, Y = 2.35 + .53 * j, 6.2 - .53 * i - y_; Y > .1 and _tile(d, X, Y, i, j, .8 * q if keep else .45 * q)
        return
    k = ss(s.c(2, 1), s.e(2) - .3, u); r = lerp(0, 32, k ** 1.3) if u > s.c(2, 1) else 0; (i0, k0), (i1, k1) = rings(int(r)), rings(int(r) + 1); im, ks = lerp(i0, i1, r % 1), lerp(k0, k1, r % 1); board(d, im, 3.0, 4.15, .078, '9fd0ff', ss(e, e + .6, u)); board(d, ks, -3.0, 4.15, .078, GOLD, ss(e, e + .6, u)); r > 1 and d.trail(np.stack([-3. + r * .078 * np.cos(np.linspace(0, 2 * math.pi, 97)), 4.15 + r * .078 * np.sin(np.linspace(0, 2 * math.pi, 97)), 0 * np.linspace(0, 1, 97)], 1), WHITE, .9 * (k < 1), 1.5, .12)
def _tile(d, X, Y, i, j, a): v = np.linspace(-.5, .5, 9); [d.trail(np.stack([X + .42 * v, Y + .42 * w + 0 * v, 0 * v], 1), GOLD, .55 * a, 1.5, 0, gain=np.full(9, .5 + .5 * math.cos(math.pi * i * (w + .5))) * (.5 + .5 * np.cos(math.pi * j * (v + .5)))) for w in np.linspace(-.5, .5, 7)]
@functools.lru_cache(1)
def cat_tip(): v = np.linspace(0, 1, 20001); p = V(cat.lamp(200, v, True)); return v[np.argmax(p[:, 0] - 9 * (np.abs(p[:, 1] - 6.45) > .35))]
def whiskers(d, s, u, t):
    b, e, f, g = (s.c(i) - .2 for i in (1, 2, 3, 4)); 
    if u < b: k = ss(0, b, u); start(d, t, mix(EYE, (0, 3.6, 13.), k), mix(TO, (0, 4.6, 0), k)); ground(d, t, .5); puss(d, t=t, look_=1); drawn(d, 40, 0, 1.); machine(d, 40, u / 7, a=.4); return
    n = 40 if u < f else int(round(lerp(40, 200, ss(f + .2, f + 2.0, u))))
    if u < g: k = ss(b, b + 2, u); start(d, t, mix((0, 3.6, 13.), (0, 5.4, 7.6), k), mix((0, 4.6, 0), (0, 6.05, 0), k)); ground(d, t, .4); drawn(d, n, 0, 1., True, w=1.8); machine(d, n, u / 9, True, a=.35, show=min(n, 60)); u > e and count(d, n, x=1690, y=210)
    else:      # up to the very tip of one whisker
        k = ss(g, g + 2.6, u); p = V(cat.lamp(200, np.linspace(0, 1, 20001), True)); p = p[np.argmax(p[:, 0] * 1. - 9 * (np.abs(p[:, 1] - 6.45) > .35))]; dist = 7.6 * (.034 / 7.6) ** k; q = ss(0, 1, 1 - (1 - k) ** 2.2); start(d, t, (lerp(0, p[0] - .003, q), lerp(5.4, p[1], q), dist), (lerp(0, p[0] - .003, q), lerp(6.05, p[1], q), 0)); ground(d, t, .3); drawn(d, 200, 0, 1., True, m=2600, w=1.8) if k < .3 else None
        if k >= .3: kk, c, m = cat.arms(True); T0 = cat_tip(); v = T0 + np.linspace(-.035, .035, 5000) if k < .8 else T0 + np.linspace(-.006, .006, 3000); d.trail(V(cat.lamp(200, v, True)), GOLD, 1., 1.8, .11, near=17)
        count(d, 200, k=1, x=1690, y=210)
def end(d, s, u, t): k = ss(0, s.dur, u); start(d, t, mix((0, 3.0, 11.5), (-1.2, 2.3, 18.5), u / 6), mix((0, 4.3, 0), (-.8, 3.4, 0), u / 6)); ground(d, t, .8); q = s.c(1) - .2; puss(d, t=t, look_=1 if u < s.e(1) + .4 else -1, eyes=ss(q + 1.2, q + 1.5, u) * (0 if (u % 3) < .12 else 1)); sh = s.c(0, 1) - .2; drawn(d, 200, 0, 1., True, amp=1.05); machine(d, 200, u / 6., True, a=lerp(.3, 1.2, ss(sh, sh + .8, u)), show=200, circles=int(lerp(0, 40, ss(sh, sh + 1.2, u))))
def credit(d, s, u, t): start(d, t); ground(d, t, lerp(.8, 0, ss(2.5, 5.5, u))); puss(d, t=t, look_=-1, eyes=0 if (u % 3) < .12 else 1); n = max(1, int(1 + 44 * ss(.2, 1.8, u) ** 1.6)); letters(d, 'Uio & Claude', 960, 330, 170, n, 1.); m = max(1, int(1 + 40 * ss(1.2, 2.6, u) ** 1.6)); u > .9 and letters(d, '由 Uio 和 Claude 制作', 960, 450, 66, m, 1., WARM, .7 * ss(.9, 1.4, u), 'NotoSansSC', 400, 1.3); u > 1.8 and letters(d, 'Thanks for watching', 960, 610, 88, max(1, int(1 + 40 * ss(1.9, 3.2, u) ** 1.6)), 1., GOLD, .85 * ss(1.8, 2.3, u), wt=400); u > 2.2 and letters(d, '谢谢观看', 960, 712, 70, max(1, int(1 + 40 * ss(2.3, 3.6, u) ** 1.6)), 1., WARM, .7 * ss(2.2, 2.7, u), 'NotoSansSC', 400, 1.3)
SCENES = dict(hook=hook, title=title, cat=cat_, sky=sky_, fourier=fourier, corner=corner, ear=ear, photo=photo, whiskers=whiskers, end=end, credit=credit); _s = {}
def picture(t, w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Darkroom(w, h)
    d = _s[w, h]; s = at(t); SCENES[s.id](d, s, t - s.start, t); D = timeline()['duration']; return d.shoot_(round(t * FPS), fade=ss(0, 1., t) * (1 - ss(D - 1.3, D - .1, t)))

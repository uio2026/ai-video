"""One function for each shot: what the pen has drawn by then, where the pen is, and where the coffee is."""
from toybox import *
import maths as M
T0 = dict(t=0.); X0, X1 = 230, 2850
def upto(P, u):
    """The first part of a path, and its end."""
    P = np.asarray(P); n = len(P) - 1; k = min(max(u, 0), 1) * n; i = int(k); q = P[:i + 1]
    if i < n: q = np.vstack([q, P[i] + (P[i + 1] - P[i]) * (k - i)])
    return q, q[-1]
def out(s, sh, c, focus=None, **k): return dict(set=s, cam=c, paper=sh.a, focus=focus or 3., lamp=(-1.5, 2.1, 1.3), ap=k.pop('ap', 1.1), **k)
def view(x, y, d, tilt=.95, side=0., fov=30.):
    """A camera over the point x, y of the paper, d away; tilt 1 looks straight down."""
    p = on(x, y + 30 * d); a = lerp(.35, math.pi / 2 - .02, tilt); return cam(p + V(side * d, math.sin(a) * d, math.cos(a) * d), p + V(0, .02, 0), fov)
def set_(): s = Set(); desk(s); return s
RINGS = [('hook', 2440, 520), ('coffee', 2560, 420), ('pendulum', 420, 470), ('butterfly', 2540, 1230), ('forecast', 480, 1260)]      # every shot remembers the cups before it
def hook(sh, t):
    s = set_(); p = Sheet(); n = '.506'; ty = sh.c(0) + 1.75; g = sh.c(0, 1); m = sh.c(1) + .3; b = sh.c(2) - .1; k = min(max((t - ty) / .16, 0), 4); p.text('>', 700, 900, 190, 'grey'); p.text(n[:int(k)], 860, 900, 190, 'black'); v = [ss(m + 1.0 + .42 * i, m + 1.1 + .42 * i, t) for i in range(3)]; [p.text(ch, 860 + 114 * (4 + i), 900, 190, 'red', show=u) for i, (ch, u) in enumerate(zip('127', v))]
    up = ss(g - .2, g + .8, t) * (1 - ss(b + .2, b + 1.0, t)); g < t and p.ring(2440, 520, k=ss(g, g + .5, t)); cup(s, 2440, 520, .85 - .7 * ss(b - 1, b, t), 1.15, 2.4 * up); w = ss(b - .2, b + 1.2, t); x = np.linspace(0, 1, 300)
    if w > 0: P, e = upto(np.c_[700 + 1700 * x, 1300 - 90 * np.sin(x * 21) * (.3 + x) - 60 * np.sin(x * 47) * x], w); p.line(P, 'blue', 6); plotter(s, e[0], e[1], True, 'blue', ss(b - .8, b - .2, t))
    return out(s, p, view(*keys(t, (0, (1250, 860)), (m, (1380, 860)), (b, (1500, 1000))), float(keys(t, (0, 1.7), (m, 2.1), (m + 1, 1.7), (b, 2.5), (sh.dur, 2.9))), .62), 2.2)
def title(sh, t):
    s = set_(); p = Sheet().ring(2440, 520); a = ss(.2, 2.6, t); p.text('POINT FIVE OH SIX', 1536, 850, 230, 'black', 'slab', 'ms', show=a); p.text('点五零六', 1536, 1130, 190, 'red', 'zh', 'ms', show=ss(2.4, 3.7, t)); x = lerp(560, 2500, a) if t < 2.5 else lerp(1170, 1900, ss(2.4, 3.7, t)); plotter(s, x, 800 + 40 * math.sin(t * 40) if t < 2.5 else 1080 + 30 * math.sin(t * 40), t < 3.7, 'black' if t < 2.5 else 'red'); return out(s, p, view(1536, 930, 3.3 - .04 * t, .80), 3.2)
def clock(sh, t):
    s = set_(); p = Sheet().ring(2440, 520); c = sh.c; n = c(1) - .2; w = c(2, 1) - .1; a = np.linspace(0, 2 * math.pi, 200) - math.pi / 2; cx, cy, R = 1536, 820, 470; u = ss(.2, 2.6, t); P, e = upto(np.c_[cx + R * np.cos(a), cy + R * np.sin(a)], u); p.line(P, 'black', 9); [p.line([(cx + R * .86 * math.sin(b), cy - R * .86 * math.cos(b)), (cx + R * .95 * math.sin(b), cy - R * .95 * math.cos(b))], 'black', 9) for i in range(12) for b in [i * math.pi / 6] if u > i / 12]; h = 1.1 + t * .9
    if u >= 1:
        p.line([(cx, cy), (cx + R * .74 * math.sin(h), cy - R * .74 * math.cos(h))], 'black', 11); p.line([(cx, cy), (cx + R * .48 * math.sin(h / 12 + 1), cy - R * .48 * math.cos(h / 12 + 1))], 'black', 15)
        if t > n: d = .06; q = 1 if t < w else 0; p.line([(cx, cy), (cx + R * .74 * math.sin(h - d), cy - R * .74 * math.cos(h - d))], 'red', 9); p.text('≈', 2160, 880, 260, 'red', 'zh', show=ss(n, n + .5, t))
        t > w and [p.line(upto([(cx - 560 * k, cy - 560), (cx + 560 * k, cy + 560)], ss(w + .3 * i, w + .5 + .3 * i, t))[0], 'red', 20) for i, k in enumerate((1, -1))]
    plotter(s, *(e if u < 1 else (cx + R * .74 * math.sin(h), cy - R * .74 * math.cos(h)) if t < w else (cx + 560 * math.cos(3 * min(t - w, 1)), cy + 500 * (min((t - w) * 2 % 1, 1) - .5))), True, 'black' if t < w else 'red'); return out(s, p, view(1536, 900, 3.1 + .02 * t, .82), 3.)
def digits(r, n): return ''.join(str(int(v)) for v in r.integers(0, 10, n))
def machine(sh, t):
    s = set_(); p = Sheet().ring(2440, 520); c = sh.c; b, d, e = c(1) - .3, c(2) - .3, c(3) - .3; r = np.random.default_rng(5)
    if t < d:
        n = min(int(t * 2.4), 26); off = max(n - 11, 0); L = [f'{i + 1:3d}  ' + '  '.join('.' + digits(np.random.default_rng([i, j]), 3) for j in range(7)) for i in range(n + 1)]
        for i, l in enumerate(L[off:]): last = off + i == n; p.text(l, 420, 200 + 122 * i, 72, 'black', show=(t * 2.4) % 1 if last and n < 26 else 1.)
        if t > b: k = ss(b, b + .6, t); p.a[380:1290, 1700:2860] = np.array((247, 246, 238, 0), 'u1'); p.line([(1700, 380), (2860, 380), (2860, 1290), (1700, 1290), (1700, 380)], 'black', 8); [p.text(tx, 1780, y, z, cl, f, show=ss(b + .2 + .8 * i, b + 1.4 + .8 * i, t)) for i, (tx, y, z, cl, f) in enumerate((('Margaret Hamilton', 540, 92, 'blue', 'hand'), ('玛格丽特·汉密尔顿', 640, 62, 'black', 'zh'), ('Ellen Fetter', 830, 92, 'red', 'hand'), ('艾伦·费特', 930, 62, 'black', 'zh')))]
        if t > c(1, 1) - .2: u = ss(c(1, 1), c(1, 1) + 3.4, t); q = np.linspace(0, 1, 160); P, z = upto(np.c_[1790 + 760 * q, 1210 - 170 * np.sin(q * math.pi * .5) ** 1.5], u); p.line(P, 'orange', 6); mx, my = 2690, 1080; o = np.linspace(0, 2 * math.pi, 60); p.line(np.c_[mx + 100 * np.cos(o), my + 100 * np.sin(o)], 'black', 6); [p.line(np.c_[mx + a_ + r_ * np.cos(o), my + b_ + r_ * np.sin(o)], 'black', 4) for a_, b_, r_ in ((-34, -26, 22), (30, 10, 28), (-20, 46, 14))]
        plotter(s, lerp(420, 1500, (t * 2.4) % 1), 200 + 122 * (n - off), n < 26, 'black', 1 - ss(b - .2, b + .6, t)); return out(s, p, view(*keys(t, (0, (1100, 760)), (b, (1200, 800)), (b + 1, (1950, 860))), float(keys(t, (0, 2.2), (b, 2.7), (b + 1, 2.5))), .78), 2.5)
    k = min(max((t - c(2, 1) - .4) / .14, 0), 4); p.text('PRINTED  打印的', 640, 520, 80, 'grey', 'zh'); p.text('.506', 640, 740, 230, 'black'); p.text('TYPED  输入的', 1720, 520, 80, 'grey', 'zh', show=ss(d, d + .5, t)); p.text('.506'[:int(k)], 1720, 740, 230, 'black')
    if t > e: p.text('THOUGHT  机器想的', 640, 1000, 80, 'grey', 'zh', show=ss(e, e + .5, t)); p.text('.506', 640, 1220, 230, 'black', show=ss(c(3, 1), c(3, 1) + .5, t)); p.text('127', 640 + 138 * 4, 1220, 230, 'red', show=ss(c(3, 1) + .7, c(3, 1) + 1.4, t))
    return out(s, p, view(1500, 880, 2.9 - .1 * ss(d, sh.dur, t), .82), 2.8)
def coffee(sh, t):
    """The first variable of the three equations, twice."""
    s = set_(); p = Sheet().ring(2440, 520); c = sh.c; W_ = M.twins()[..., 0]; end = c(2, 1) + 1.6; T = float(keys(t, (.1, 0), (c(1), 7.6), (c(2), 9.8), (end, 19.5))); n = int(T / .005) + 2; q = np.arange(0, n, 3); x = X0 + (X1 - X0) * q * .005 / 20; y = lambda k: 860 - 17.5 * W_[np.minimum(q, len(W_) - 1), k]; A, B = np.c_[x, y(0)], np.c_[x, y(1)]; p.line(A, 'blue', 7); p.line(B, 'red', 5); sp = ss(c(2), c(2) + .4, t)
    if sp > 0: p.text('storm 风暴', 1560, 420, 92, 'blue', 'zh', show=sp); p.text('lovely 晴', 1560, 1390, 92, 'red', 'zh', show=ss(c(2, 1), c(2, 1) + .4, t))
    if t > c(3, 1) - .2: p.text('.000127 ÷ .506  ≈  1/4000', 300, 330, 92, 'black', 'zh', show=ss(c(3, 1), c(3, 1) + 1.2, t))
    away = t < c(2) - .3; cup(s, 2560, 420, .15, 1.15, 2.6 * (1 - ss(c(2) - .5, c(2) + .3, t))) if not away else None; plotter(s, *A[-1], t < end, 'blue'); return out(s, p, view(*keys(t, (0, (700, 860)), (c(1), (1250, 860)), (c(2) + 1, (1600, 880))), float(keys(t, (0, 1.9), (c(1), 2.2), (c(2) + 1, 3.2))), .80), 2.9)
def double(sh, t):
    s = set_(); p = Sheet().ring(2440, 520).ring(2560, 420, seed=2); c = sh.c; u = (t - c(0)) / (sh.e(1) + .8 - c(0)); n = min(int(max(u, 0) * 14), 13); f = max(u, 0) * 14 % 1; X = lambda i: 330 + 178 * i
    for i in range(n + 1): h = 1180 * 2 ** (i - 13) * (1 if i < n else ss(0, .6, f)); q = max(h, 2); p.line([(X(i), 1420), (X(i), 1420 - q)], 'red' if i > 10 else 'black', 96 if q > 90 else 60); i < 11 and p.text(str(2 ** i), X(i), 1530, 58, 'black', an='ms')
    p.line([(230, 1424), (2820, 1424)], 'black', 6); plotter(s, X(n), 1420 - 1180 * 2 ** (n - 13) * ss(0, .6, f), True, 'red' if n > 10 else 'black'); return out(s, p, view(*keys(t, (0, (900, 1150)), (sh.dur * .6, (1500, 1000)), (sh.dur, (1600, 860))), float(keys(t, (0, 2.0), (sh.dur * .6, 2.8), (sh.dur, 3.1))), .82), 2.9)
def pend(y): a, b = y[..., 0], y[..., 1]; j = np.stack([np.sin(a), np.cos(a)], -1); return j, j + np.stack([np.sin(b), np.cos(b)], -1)
def pendulum(sh, t):
    s = set_(); p = Sheet().ring(2440, 520).ring(2560, 420, seed=2); c = sh.c; go = c(0, 2) + .9; P = M.pendulums(); T = max(t - go, 0) * .82; i = min(int(T * 960), len(P) - 1); J, K = pend(P[max(i - 2600, 0):i + 1:8]); cx, cy, L = 1536, 640, 330; o = np.array([cx, cy])
    for k, col in ((0, 'blue'), (1, 'red')):
        if k == 1 and t < c(0, 1) - .1: continue
        q = K[:, k] * L + o; m = len(q); [p.line(q[a:a + 42], col, 3 + 3 * a / max(m, 1)) for a in range(0, max(m - 1, 1), 40)] if m > 2 else None; j, e = J[-1, k] * L + o, q[-1]; p.line([o, j, e], col, 9); [p.line(np.c_[v[0] + r * np.cos(z := np.linspace(0, 6.3, 24)), v[1] + r * np.sin(z)], col, 12) for v, r in ((j, 16), (e, 26))]
    p.line([(cx - 90, cy), (cx + 90, cy)], 'black', 12); cup(s, 420, 470, .7, 1.15) if t > 1 else None; plotter(s, *(K[-1, 0] * L + o), True, 'blue') if t > go else plotter(s, *(lerp(np.array((2700., 300.)), K[-1, 0] * L + o, ss(.4, go - .2, t))), False, 'blue'); zoom = ss(c(0, 2), c(0, 2) + .6, t) * (1 - ss(go - .3, go + .6, t)); return out(s, p, view(lerp(1536, (K[0, 0] * L + o)[0], zoom * (t < go + .6)), lerp(820, (K[0, 0] * L + o)[1], zoom * (t < go + .6)), lerp(3.0 + .28 * (1 - min(t / go, 1)), 1.2, zoom), .84), lerp(2.9, 1.2, zoom))
WING = lambda Y: np.c_[1536 + 38 * Y[:, 0], 1560 - 29.5 * Y[:, 2]]
def butterfly(sh, t):
    s = set_(); p = Sheet().ring(2440, 520).ring(2560, 420, seed=2).ring(420, 470, seed=3); c = sh.c; A = WING(M.attractor()[::2]); u = keys(t, (.6, 0), (c(1), .22), (c(2), .52), (c(3), 1.)); P, e = upto(A, float(u)); m = len(P); p.line(P, 'blue', 3); m > 60 and p.line(P[-60:], 'blue', 6); g = ss(c(3) - .1, c(3) + 1.2, t)
    if t > c(2) - .2 and t < c(3): k = t - c(2); w = 60 + 34 * math.sin(k * 5); q = np.linspace(-1, 1, 40); bird = ss(0, .8, k) * (t < c(2, 1) + 1.3); bird and p.line(np.c_[480 + 210 * q, 420 - w * np.sin(np.abs(q) * math.pi) ** .8 + 26 * np.abs(q)], 'black', 9); t > c(2, 1) + .9 and [p.line([(270, 470), (690, 330)], 'red', 10)] ; p.text('butterfly 蝴蝶', 260, 620, 84, 'red', 'zh', show=ss(c(2, 1) + 1.1, c(2, 1) + 1.9, t))
    if g > 0: [p.line(upto([(1536, 760), (1536 + d * 60, 560), (1536 + d * 170, 440)], g)[0], 'black', 8) for d in (-1, 1)]; p.line(upto([(1536, 740), (1536, 1120)], g)[0], 'black', 16)
    t > c(4) + .5 and cup(s, 2540, 1230, .5, 1.15, 2.4 * (1 - ss(c(4) + .5, c(4) + 1.4, t))); plotter(s, *e, u < 1, 'blue', 1 - ss(c(3) - .2, c(3) + .6, t)); return out(s, p, view(1536, 900, float(keys(t, (0, 2.6), (c(1), 3.0), (c(3) - .3, 3.1), (c(3) + 1.2, 2.7), (sh.dur, 3.1))), .84), 2.9)
_r = {}
def bif(x0=2.6, x1=4., y0=0., y1=1.):
    """The numbers of rabbits for every birth rate, as grey dots."""
    k = round(x0, 5), round(x1, 5), round(y0, 5), round(y1, 5)
    if k not in _r:
        if len(_r) > 3: _r.pop(next(iter(_r)))
        W_, H_ = X1 - X0, 1300; r, o = M.rabbits(W_, x0, x1, 700 if x1 - x0 < .2 else 420, 900); h = np.zeros((H_, W_), 'f4'); yy = np.round((1 - (o - y0) / (y1 - y0)) * (H_ - 1)).astype(int); xx = np.broadcast_to(np.arange(W_), yy.shape); ok = (yy >= 0) & (yy < H_); np.add.at(h, (yy[ok], xx[ok]), 1.); _r[k] = 1 - np.exp(-cv2.GaussianBlur(h, (0, 0), 1.1) * 1.1)
    return _r[k]
def rabbit(p, x, y, k=1., c='black'): o = np.linspace(0, 2 * math.pi, 40); p.line(np.c_[x + 52 * k * np.cos(o), y + 36 * k * np.sin(o)], c, 7); p.line(np.c_[x + 54 * k + 24 * k * np.cos(o), y - 34 * k + 22 * k * np.sin(o)], c, 7); [p.line(np.c_[x + (46 + d) * k + 8 * k * np.cos(o), y - 84 * k + 32 * k * np.sin(o)], c, 6) for d in (0, 20)]; p.line(np.c_[x - 56 * k + 11 * k * np.cos(o), y - 6 * k + 11 * k * np.sin(o)], c, 6)
def rabbits(sh, t):
    s = set_(); p = Sheet(); c = sh.c; b = c(1) - .3; z = c(2) - .2; r = np.random.default_rng(3)
    if t < b: n = int(keys(t, (.6, 2), (c(0, 2) if len(sh.lines[0]['caps']) > 2 else 3, 14), (b - 1.6, 30), (b - .8, 30), (b, 9))); [rabbit(p, 520 + 400 * (i % 6), 380 + 235 * (i // 6), .95 + .1 * r.random()) for i in range(n)]; plotter(s, 520 + 400 * ((n - 1) % 6), 380 + 235 * ((n - 1) // 6), True); return out(s, p, view(1536, 860, 3.2, .84), 3.1)
    Z = ss(c(2, 1), c(2, 2) + 2.2, t); f = lambda a, b_: a * (b_ / a) ** Z; w = f(1.4, .0135); h = f(1., .115); cx, cy = 3.8495, .5; x0 = lerp(2.6, cx - .0068, (1.4 - w) / (1.4 - .0135)); y0 = lerp(0., cy - .0575, (1 - h) / (1 - .115)); d = bif(x0, x0 + w, y0, y0 + h); u = float(keys(t, (b + .2, 0), (c(1, 1) - .1, .285), (c(1, 2), .60), (c(1, 3), .675), (c(1, 4) if len(sh.lines[1]['caps']) > 4 else sh.e(1) - .8, .72), (sh.e(1) + 1.2, 1.))); n = int(u * d.shape[1]); q = p.a[200:1500, X0:X0 + n]; m = d[:, :n, None]; q[..., :3] = (q[..., :3] * (1 - m) + np.array(PEN['black']) * m).astype('u1'); p.line([(X0, 1530), (X1, 1530)], 'black', 6); Z == 0 and p.text('births 出生率 →', X0, 1630, 72, 'black', 'zh')
    Z == 0 and [p.text(l, X0 + 2620 * x - 30, {'1': 700, '2': 900}.get(l, 1340), 100, 'red', 'slab', show=ss(a, a + .3, t)) for l, x, a in (('1', .16, b + 1.6), ('2', .44, c(1, 1) + .4), ('4', .628, c(1, 2) + .3), ('8', .68, c(1, 3) + .1 if len(sh.lines[1]['caps']) > 3 else 99))] if t > b else None
    if c(2) - .1 < t and Z < .02: k = ss(c(2), c(2) + .7, t); X = X0 + 2620 * (3.835 - 2.6) / 1.4; p.line(upto([(X - 40, 180), (X + 45, 180), (X + 45, 1510), (X - 40, 1510), (X - 40, 180)], k)[0], 'red', 9)
    plotter(s, X0 + n, 850 + 560 * math.sin(t * 23), u < 1, 'black', 1 - ss(c(2) - .6, c(2), t)); return out(s, p, view(1536, 900, 3.15, .87), 3.)
def forecast(sh, t):
    s = set_(); p = Sheet().ring(2540, 1230, seed=4); c = sh.c; W_, w2, um, cl = c(0, 2) - .2, c(1) - .3, c(2, 1) - .2, c(3) - .3; C_ = M.crowd()
    if t < cl:
        n = float(keys(t, (.4, 0), (W_, 1.), (w2, 1.))) if t < w2 else float(keys(t, (w2 + .2, 0), (c(2), .52), (um + 1.2, 1.))); q = np.arange(0, int(n * 1500) + 2, 6); x = X0 + (X1 - X0) * q / 1500; day = lambda d: X0 + (X1 - X0) * d / 20; [p.line([(day(d), 1490), (day(d), 1520)], 'black', 6) for d in range(0, 21)]; [p.text(str(d), day(d), 1600, 64, 'black', an='ms') for d in (1, 5, 10, 15, 20)]; p.line([(X0, 1505), (X1, 1505)], 'black', 6)
        if t < w2: true = C_[q, 0, 0]; g = np.array(C_[q, 1, 0]); p.line(np.c_[x, 820 - 19 * true], 'black', 7); p.line(np.c_[x, 820 - 19 * g], 'blue', 6); t > W_ and p.line(upto([(day(14), 1500), (day(14), 200)], ss(W_, W_ + .8, t))[0], 'red', 24); e = (x[-1], 820 - 19 * true[-1])
        else: [p.line(np.c_[x, 820 - 19 * C_[q, k, 0]], ('blue', 'green', 'orange')[k % 3], 3) for k in range(36)]; e = (x[-1], 820 - 19 * C_[q[-1], 0, 0])
        if t > um: k = ss(um, um + .9, t); o = np.linspace(math.pi, 2 * math.pi, 50); ux, uy = 2560, 420; p.line(upto(np.r_[np.c_[ux + 190 * np.cos(o), uy + 170 * np.sin(o)], [(ux + 127, uy + 24), (ux + 63, uy), (ux, uy + 24), (ux - 63, uy), (ux - 127, uy + 24), (ux - 190, uy)]], k)[0], 'red', 12); p.line(upto(np.r_[[(ux, uy - 170), (ux, uy + 210)], np.c_[ux - 34 + 34 * np.cos(o - math.pi), uy + 210 + 34 * np.sin(o - math.pi)]], ss(um + .7, um + 1.4, t))[0], 'red', 12)
        plotter(s, *e, n < 1, 'blue'); return out(s, p, view(1536, 900, 3.15, .82), 3.)
    A = WING(M.attractor()[::2]); p.line(A, 'grey', 3); k = int((t - cl) * 190) + 3000; p.line(A[k - 26:k], 'red', 9); o = np.linspace(0, 2 * math.pi, 24); e = A[k]; [p.line(np.c_[e[0] + r_ * np.cos(o), e[1] + r_ * np.sin(o)], 'red', 12) for r_ in (6, 15, 24)]; cup(s, 480, 1260, .4, 1.15) if t > cl + 1 else None; t < c(3, 1) + 2.4 and p.text('?', 2500, 560, 330, 'red', 'slab', show=ss(c(3, 1), c(3, 1) + .5, t)); return out(s, p, view(1536, 900, 3.0 - .04 * (t - cl), .84), 2.9)
def end(sh, t):
    s = set_(); p = Sheet(); c = sh.c; l = c(1) - .3; g = c(2) - .3; D = '.506127' + digits(np.random.default_rng(1961), 900); n = int(keys(t, (.4, 0), (l, 260), (g + 1, 420), (sh.dur, 470))); per = 26
    for i in range(0, n, per): p.text(D[i:min(i + per, n)], 330, 230 + 150 * (i // per), 150, 'black')
    [p.ring(x, y, seed=k, k=ss(g, g + 1.4, t)) for k, (_, x, y) in enumerate(RINGS)]; r = (n - 1) // per; t < g + 1 and plotter(s, 330 + 90 * ((n - 1) % per), 200 + 150 * min(r, 9), True); cup(s, 1900, 900, 0. if t > g + .8 else .3, 1.25, 1.8 * (1 - ss(g, g + .9, t))) if t > g else None; return out(s, p, view(*keys(t, (0, (1200, 600)), (l, (1536, 860)), (g, (1536, 860)), (sh.dur, (1800, 880))), float(keys(t, (0, 2.0), (l, 3.0), (g, 3.1), (sh.dur, 2.0))), .70), float(keys(t, (0, 2.), (l, 2.9), (g, 3.), (sh.dur, 1.95))))
def credit(sh, t):
    s = set_(); p = Sheet(); [p.ring(x, y, seed=k) for k, (_, x, y) in enumerate(RINGS)]; a, b = ss(.4, 3.4, t), ss(3.6, 5.4, t); p.text('This video was created by Uio and Claude.', 1536, 760, 150, 'black', 'hand', 'ms', show=a); p.text('Thanks for watching!', 1536, 980, 150, 'blue', 'hand', 'ms', show=b); x = np.linspace(0, 1, 200); u = ss(5.6, 7.6, t); P, e = upto(np.c_[900 + 1270 * x, 1180 + 46 * np.sin(x * 19) * np.sin(x * math.pi)], u); u > 0 and p.line(P, 'red', 7); pen = (lerp(480, 2590, a), 740 + 26 * math.sin(t * 31)) if t < 3.5 else (lerp(1000, 2070, b), 960 + 26 * math.sin(t * 31)) if t < 5.5 else e; plotter(s, *pen, u < 1, 'black' if t < 3.5 else 'blue' if t < 5.5 else 'red'); cup(s, 2560, 420, .0, 1.15); return out(s, p, view(1536, 920, 3.2, .80), 3.1)
SCENES = dict(hook=hook, title=title, clock=clock, machine=machine, coffee=coffee, double=double, pendulum=pendulum, butterfly=butterfly, rabbits=rabbits, forecast=forecast, end=end, credit=credit)

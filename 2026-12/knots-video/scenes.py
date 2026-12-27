"""What the rope does, one function for each shot. Each returns a finished picture for a moment of its shot."""
from functools import lru_cache
from look import *
from rope import shoe, spline, resample, OUT

@lru_cache(None)
def sim(name): d = np.load(OUT / f'{name}.npz'); return d['x'], np.cumsum([0, *d['n']])
def ropes(name, f, cols=(CORAL, NAVY), at_=(0., 0., 0.), mirror=False):
    """The ropes of a simulation at frame f (between frames it is mixed)."""
    X, n = sim(name); f = clamp(f, 0, len(X) - 1); i = min(int(f), len(X) - 2) if len(X) > 1 else 0; x = X[i] * (1 - (f - i)) + X[min(i + 1, len(X) - 1)] * (f - i); x = x * ([-1, 1, 1] if mirror else [1, 1, 1]) + np.array(at_); return [(x[a:b], cols[k % 2]) for k, (a, b) in enumerate(zip(n, n[1:]))]
EYE = 9.6
def laced(R, dive=True):
    """Lets the two standing ends of a bow come out of the lowest pair of eyelets."""
    out = []
    for x, col, *o in R:
        s = np.sign(x[0, 0]); i = int(np.argmax(np.abs(x[:, 0]) < 6.2)); h = shoe(EYE, -1.6); p = spline([[s * EYE, -1.6, h - 2.4], [s * (EYE - .1), -1.6, h - .4], [s * (EYE - 1.2), -1.55, h + 1.05]] + x[i:i + 9:4].tolist(), 8); out.append((np.concatenate([resample(p)[:-1], x[i + 9:]]), col, *o))
    return out
def crosses(col=CORAL, col2=None):
    out = []
    for k, y in enumerate((29.9, 19.4)):
        for s in (1, -1): y1 = y - 10.5; a, b = shoe(EYE, y), shoe(EYE, y1); m = shoe(5.8, (y + y1) / 2) + 1.3 + (1.9 if s > 0 else 0); out.append((resample(spline([[s * EYE, y, a - 2.4], [s * (EYE - .2), y, a - .3], [s * (EYE - 2), y - .9, a + 1.1], [0, (y + y1) / 2, m], [-s * (EYE - 2), y1 + .9, b + 1.1], [-s * (EYE - .2), y1, b - .3], [-s * EYE, y1, b - 2.4]], 8)), col if s > 0 or not col2 else col2))
    return out
def lap(a, b, u): return [(x * (1 - u) + y * u, *o) for (x, *o), (y, *_) in zip(a, b)]
def shoeview(z=0., x=0.): return dict(eye=(x, -60 + 16 * z, 98 - 40 * z), look=(x * .8, -1 - 3 * z, -4), fov=39, shoe=True)
def cam(a, b, u): return {**a, 'eye': mixv(a['eye'], b['eye'], u), 'look': mixv(a['look'], b['look'], u), 'fov': lerp(a['fov'], b['fov'], u)}
def head(p, tx, zh=None, a=1., x=140, y=190, c=INK): p.text(tx, x, y, 76, c, a, wght=650); p.text(zh or '', x + 3, y + 62, 40, INK, a * .75, zh=True, wght=500)
def pic(t, s, R, **k): im, M = draw(R, time=s.start + t, **k); return im, M
def fades(t, *K):
    """Two pictures mixed where one scene turns into the next: (time, function) pairs; each is drawn from its time on."""
    i = max(k for k, (a, _) in enumerate(K) if t >= a or k == 0); u = ss(K[i][0], K[i][0] + .45, t) if i else 1.; b = K[i][1](); return b if u >= 1 else (K[i - 1][1]().astype('f4') * (1 - u) + b.astype('f4') * u).astype('u1')

# ---------------------------------------------------------------- the shots
RED = (CORAL, CORAL)
def bob(f, T=26.):
    """The step of the shoe in the simulation of the walk: up, forward, and down on the ground."""
    w = (f % T) / T; return 9 * math.sin(math.pi * clamp((w - .22) / .78)) ** 2, -.8 * math.exp(-((w - .04) / .05) ** 2)
def walkview(f, z=.12, amount=1.): up, hit = bob(f); v = shoeview(z); return {**v, 'eye': (v['eye'][0], v['eye'][1] + up * .9 * amount, v['eye'][2] - up * 1.5 * amount + hit * amount), 'look': (0, v['look'][1] + up * .45 * amount, -4)}
def cold(s, t):
    a, b = s.c(1) - .2, s.c(2) - .3
    def tie(): f = keys(t, (.2, 0.), (s.c(0) + .3, 200.), (s.e(0) + .2, 349.)); return pic(t, s, laced(ropes('badbow', f, RED)) + crosses(), **cam(shoeview(.5), shoeview(.1), ss(0, a, t)), fade=ss(0, .9, t))[0]
    def go(): f = lerp(0, 233, ((t - a) / (b - a - .1)) ** 1.0) if t < b else 233; return pic(t, s, laced(ropes('untie', f, RED)) + crosses(), **walkview(f))[0]
    def one(): return pic(t, s, ropes('granny', 0), eye=(1 + (t - b) * .25, -22, 34), look=(0, 5.6, 0), fov=36, ground=-4)[0]
    def ring():
        im, M = pic(t, s, ropes('granny', 0), eye=(1 + (t - b) * .25, -22, 34), look=(0, 5.6, 0), fov=36, ground=-4); u = s.c(2, 1); p = Page(im); x, y = project(M, (0, 9, 0)); p.ring(x, y, 104, 7, INK, 1, ss(u, u + .7, t)); return p.done()
    return fades(t, (0, tie), (a, go), (b, ring))
def crossing(top, turn=0., spread=1.):
    """Two ropes, one over the other; top = 1: the one from the left lies above."""
    u = np.linspace(-1, 1, 90); z = 1.25 * np.exp(-(u * 9) ** 2) * top; a, b = math.cos(.62 + turn), math.sin(.62 + turn); return [(np.stack([u * 62 * a, u * 62 * b, z], 1), CORAL), (np.stack([-u * 62 * a, u * 62 * b, -z], 1), NAVY)]
def title(s, t):
    b = s.c(0, 0) - .2; q = s.c(0, 1) - .1; u = ss(q, q + 1.1, t); top = math.cos(math.pi * u); R = crossing(top if abs(top) > .02 else .02)
    if 0 < u < 1: R[0][0][:, 2] += 3.4 * math.sin(math.pi * u) * np.exp(-(np.linspace(-1, 1, 90) * 4) ** 2) * (1 if u > 0 else 0); R[1][0][:, 2] -= 0
    im, _ = pic(t, s, R, eye=(-15 + .3 * t, -30, 46 - .3 * t), look=(-15, -1, 0), fov=40, ground=-2.4); p = Page(im); a = ss(.5, 1.2, t); p.text('Left', 130, 420, 170, CORAL, a, wght=750); p.text('Over', 130, 590, 170, INK, ss(.8, 1.5, t), wght=750); p.text('Right', 130, 760, 170, NAVY, ss(1.1, 1.8, t), wght=750); p.text('左压右', 640, 420, 76, INK, ss(1.6, 2.3, t) * .8, zh=True, wght=600); return p.done()
def look_(s, t):
    b, c = s.c(1) - .3, s.c(2) - .3; w = lambda t0: shoeview(.10 + .05 * ss(t0, t0 + 9, t))
    def wait(): return pic(t, s, laced(ropes('badbow', 349, RED)) + crosses(), eye=(0, -70 + 1.0 * t, 128 - 2 * t), look=(0, 6, -4), fov=38, shoe=True)[0]
    def good():
        im, M = pic(t, s, laced(ropes('goodbow', 349, RED)) + crosses(), **w(b)); p = Page(im); u = ss(b + 1.2, b + 2., t); p.line(142, 300, 142 + 230 * u, 300, 12, CORAL, u); head(p, 'Straight', '横着：平结', ss(b + 1.2, b + 1.8, t)); return p.done()
    def bad():
        im, M = pic(t, s, laced(ropes('badbow', 349, RED)) + crosses(), **w(c)); p = Page(im); u = ss(c + 1.4, c + 2.2, t); an = math.radians(52) * u; p.line(200, 312, 200 + 230 * math.cos(an), 312 + 230 * math.sin(an), 12, CORAL, min(u * 3, 1)); head(p, 'Crooked', '歪着：奶奶结', ss(c + 1.4, c + 2., t)); return p.done()
    return fades(t, (0, wait), (b, good), (c, bad))
def fix(s, t):
    q = s.w(0, 'Change') - .3; a = s.c(1) - .3; b = s.c(1, 1) - .2; c = s.c(2) - .2; V = shoeview(.42)
    def bow(): return pic(t, s, laced(ropes('badbow', 349)) + crosses(CORAL, NAVY), **shoeview(.15 + .02 * t))[0]
    def begin(name, t0, l, zh):
        def f():
            im, _ = pic(t, s, laced(ropes(name, keys(t, (t0, 0.), (t0 + 2.4, 34.), (t0 + 4.2, 139.)))) + crosses(CORAL, NAVY), **V); p = Page(im)
            if l: p.text(l[0], 140, 190, 76, CORAL if l[0] == 'Left' else NAVY, ss(t0 + .3, t0 + .9, t), wght=700); w = font('Inter', 76, wght=700, opsz=32).measureText(l[0] + ' '); p.text('over', 140 + w, 190, 76, INK, ss(t0 + .5, t0 + 1.1, t), wght=500); w += font('Inter', 76, wght=500, opsz=32).measureText('over '); p.text(l[1], 140 + w, 190, 76, CORAL if l[1] == 'left' else NAVY, ss(t0 + .7, t0 + 1.3, t), wght=700); p.text(zh, 143, 252, 40, INK, .75 * ss(t0 + .7, t0 + 1.3, t), zh=True)
            return p.done()
        return f
    m = s.w(1, 'start', 1) - .3; m2 = s.w(1, 'do') - .3
    def tie(): return pic(t, s, laced(ropes('goodbow', keys(t, (c, 0.), (c + 5.0, 200.), (s.dur - .6, 349.)), (NAVY, CORAL), mirror=True)) + crosses(CORAL, NAVY), **shoeview(.28 - .012 * (t - c)))[0]
    return fades(t, (0, bow), (q, begin('left', q, None, '')), (a, begin('left', a - 1.2, ('Left', 'right'), '左压右')), (m, begin('right', m, ('Right', 'left'), '右压左')), (b, begin('right', b - 1.2, ('Right', 'left'), '右压左')), (m2, begin('left', m2, ('Left', 'right'), '左压右')), (c, tie))
def pair(f, dx=34.): return ropes('granny', f, at_=(-dx, -4, 0)) + ropes('reef', f, at_=(dx, -4, 0))
def cut(R, x0, x1): return [(x[(x[:, 0] > x0) & (x[:, 0] < x1)], *o) for x, *o in R]
def two_(s, t):
    a, b, c, d, e = s.c(1) - .3, s.c(2) - .2, s.c(3) - .3, s.c(4) - .3, s.c(5) - .3; pull = s.w(2, 'pull') - .1
    def loose():
        im, M = pic(t, s, ropes('reef', 0), eye=(-6 + .3 * t, -20, 40), look=(-4, 5.2, 0), fov=38, ground=-4); p = Page(im)
        for i, (y, w) in enumerate(((0, 'two'), (9, 'top'))): x, yy = project(M, (-1, y, 0)); u = s.w(0, w) - .2; p.text(str(i + 1), 300, yy + 28, 76, INK, ss(u, u + .4, t), wght=700); p.line(370, yy, x - 330, yy, 4, INK, .5 * ss(u, u + .4, t))
        return p.done()
    def both(v):
        def g():
            f = keys(t, (pull, 0.), (pull + 3.0, 100.), (c + 2.5, 259.)); L, R = cut(ropes('granny', f), -31, 31), cut(ropes('reef', f), -31, 31); L = [(x + [-32.5, 0, 0], q) for x, q in L]; R = [(x + [32.5, 0, 0], q) for x, q in R]; im, M = pic(t, s, L + R, **v, ground=-5); p = Page(im)
            for x, n, zh, u in ((-32.5, 'Granny', '奶奶结', s.w(1, 'granny') - .2), (32.5, 'Reef', '平结', s.w(1, 'reef') - .2)): X, _ = project(M, (x, 5, 0)); p.text(n, X, 200, 76, INK, ss(u, u + .4, t), .5, 650); p.text(zh, X, 262, 40, INK, .75 * ss(u, u + .4, t), .5, zh=True)
            u = s.w(2, 'single') - .2; q = bump(t, u, pull + .4, .4)
            for x in (-32.5, 32.5): X, Y = project(M, (x, 9, 0)); p.ring(X, Y, 78, 6, INK, q, ss(u, u + .6, t))
            return p.done()
        return g
    def close(name, tag, zh, t0, f0=259):
        def g(): u = t - t0; im, _ = pic(t, s, ropes(name, f0), eye=(-9 + 1.2 * u, -20, 27), look=(0, -.5, 0), fov=40, ground=-6); p = Page(im); head(p, tag, zh); return p.done()
        return g
    k = s.c(3, 1) - .2
    def turns():
        u = t - d; f = 60 + 6 * math.sin(u * 1.2); im = both(dict(eye=(0, -46, 70), look=(0, 2, 0), fov=40))(); p = Page(im)
        for x0, dirs, w in ((480, (1, 1), s.c(4) + 1.6), (1440, (1, -1), s.c(4, 1) + .4)):
            for i, h in enumerate(dirs):
                A = ss(w + .3 * i, w + .3 * i + .5, t); x = x0 + (i * 2 - 1) * 90; y = 790
                if A > 0:
                    if h < 0: p.cv.save(); p.cv.translate(2 * x, 0); p.cv.scale(-1, 1)
                    p.ring(x, y, 46, 7, CORAL if i == 0 else NAVY, A, .78 * A); an = math.radians(-90 + 360 * .78); tipx, tipy = x + 46 * math.cos(an), y + 46 * math.sin(an)
                    for side in (-.62, .62): back = an - math.pi / 2 + side; p.line(tipx, tipy, tipx + 26 * math.cos(back), tipy + 26 * math.sin(back), 7, CORAL if i == 0 else NAVY, A)
                    if h < 0: p.cv.restore()
        return p.done()
    def old():
        u = t - e; im, _ = pic(t, s, ropes('reef', 259), eye=(-7 + .7 * u, -17, 23 + .2 * u), look=(-1.5, 3.4, 0), fov=46, ground=-6); p = Page(im); q = s.c(5, 1) - .1; A = 1 - ss(q - .3, q + .1, t); p.text('2020', 140, 250, 170, INK, ss(e + .8, e + 1.4, t) * A, wght=700); p.text('2350 BC', 140, 250, 170, INK, ss(q + .3, q + .9, t), wght=700); p.text('Statue of a couple, Louvre · 卢浮宫夫妇像', 146, 316, 40, INK, .75 * ss(q + .6, q + 1.2, t), zh=True); return p.done()
    W = dict(eye=(0, -46, 70), look=(0, 2, 0), fov=40); return fades(t, (0, loose), (a, both(W)), (c, close('reef', 'Reef', '平结', c)), (k, close('granny', 'Granny', '奶奶结', k)), (d, turns), (e, old))
def walk(s, t):
    b = s.c(1) - .2; c, d = s.c(1, 1), s.c(1, 2); f = keys(t, (0, 0), (0, 0)) if t < 0 else (104 * t / b if t < b else 104 + 26 * (t - b) / (c - b) if t < c else 130 + 30 * (t - c) / (d - c) if t < d else 160 + 73 * clamp((t - d) / 2.6)); slow = ss(b - .4, b + .6, t)
    return pic(t, s, laced(ropes('untie', f, RED)) + crosses(), **walkview(f, .10 + .22 * slow, 1 - .75 * slow))[0]
def wound(turns, r=6.):
    """A rope that comes from the left, goes round a post at the origin so many times, and leaves towards the viewer on the right."""
    R = r + 1.02; A = max(turns, .02) * 2 * math.pi; q = np.linspace(0, A, max(int(A * 14), 4)); pitch = 2.12 / (2 * math.pi); a = math.pi / 2 + q * -1; P = np.stack([R * np.cos(a), R * np.sin(a), 1.2 + q * pitch], 1); tan = np.array([math.sin(a[-1]), -math.cos(a[-1]), 0.]); u = np.linspace(1, 60, 40)[:, None]
    return resample(np.concatenate([np.stack([np.linspace(-90, -.6, 60), np.full(60, R), np.full(60, 1.2)], 1), P, P[-1] + tan * u]))
def grip(s, t):
    b, c, d = s.c(1) - .3, s.c(2) - .3, s.c(2, 1) - .2
    def reef(): return pic(t, s, ropes('reef', 259), eye=(6 - 1.1 * t, -15, 21), look=(0, -.4, 0), fov=40, ground=-6)[0]
    q = [s.c(1, 1) - .7, s.w(1, 'two') - .4, s.c(1, 2) - .5]
    def post():
        n = .25 + .75 * ss(q[0], q[0] + 1.3, t) + ss(q[1], q[1] + 1.1, t) + ss(q[2], q[2] + 1.1, t); im, _ = pic(t, s, [(wound(n), CORAL, 0.)], eye=(-13 + .25 * t, -34, 40), look=(-9, .5, 3), fov=42, ground=0., post=(0., 0., 6., 13.)); p = Page(im); k = sum(t > x + 1.0 for x in q)
        if k and t < c + 30: tx = ('× 6.6', '× 43', '× 285')[k - 1]; x = q[k - 1] + 1.; p.text(tx, 140, 300, 170, INK, ss(x, x + .35, t), wght=700); p.text(('1 turn · 一圈', '2 turns · 两圈', '3 turns · 三圈')[k - 1], 146, 372, 40, INK, .75 * ss(x, x + .35, t), zh=True)
        return p.done()
    def itself(): u = t - d; return pic(t, s, ropes('bowline', 189), eye=(-8 + 1.2 * u, -20, 34), look=(0, 6, 0), fov=40, ground=-6)[0]
    return fades(t, (0, reef), (b, post), (d, itself))
@lru_cache(None)
def path(): return np.load(OUT / 'bowline-path.npy')
@lru_cache(None)
def marks():
    """Where on the path of the bowline the small loop is ready, the rabbit is under the hole, up, behind the tree, and down again."""
    p = path(); k = 1.55; out = []; i = 0
    for g in ((9.5 * k, -2 * k, .5), (-9, -11, -1.8), (-2.3 * k, 4.5 * k, 3.5), (3 * k, 12.2 * k, -.6), (1.6 * k, .8 * k, 1.1)): j = i + 20 + int(np.argmin(np.linalg.norm(p[i + 20:] - np.array(g), axis=1))); out.append(j); i = j - 10
    return out + [len(p) - 1]
def ears(x, sway=0., lift=0.):
    """Two ears at the end of the rope."""
    a = x[-1]; d = x[-1] - x[-5]; d /= np.linalg.norm(d); n = np.cross(d, [0, 0, 1.]); n /= np.linalg.norm(n) + 1e-9; out = []
    for s in (-1, 1): b = a - d * .5 + n * s * .5; m = b + d * 1.6 + n * (s * .75 + sway * .5); e = b + d * 3.4 + n * (s * .85 + sway * 1.5) + np.array([0, 0, .5]); out.append((resample(spline([b, m, e], 6), .3), '#f1dcd2', 0., .40))
    return out
def snake(u, sway=0.): x = path()[:max(int(u), 8) + 1].copy(); f = u - int(u); n = min(int(u) + 1, len(path()) - 1); x = np.concatenate([x, [path()[int(u)] * (1 - f) + path()[n] * f + 1e-4]]); return [(x, CORAL)] + ears(x, sway)
def bowline_(s, t):
    m = marks(); a, b, c, d = s.c(1) - .3, s.c(2) - .3, s.c(3) - .3, s.c(4) - .3; V = dict(eye=(2, -38, 60), look=(3, -3, 0), fov=40, ground=-6); hole = s.c(1); up = s.c(1, 1) + .2; r = s.w(1, 'runs') - .2; g = s.w(1, 'goes') - .1
    def best(): return pic(t, s, ropes('bowline', 189), eye=(-10 + .7 * t, -26, 40), look=(1, 0, 0), fov=42, ground=-6)[0]
    def rabbit():
        if t < b: u = keys(t, (a - .2, 30.), (hole + 2.2, float(m[0])), (up - .4, float(m[1])), (r - .1, float(m[2])), (g - .1, float(m[3])), (g + 1.5, float(m[5]) - 26)); w = .5 * math.sin(t * 5)
        else: u = m[5] - 26 + 24 * ss(b, b + 1., t); w = 1.5 * math.sin((t - b) * 2.1) * ss(b + 1, b + 1.6, t)
        z = ss(b, b + 1.6, t); v = cam(V, dict(eye=(9, -52, 34), look=(6, -20, 0), fov=36), z); im, _ = pic(t, s, snake(u, w), **{**V, **v}); return im
    pulling = s.c(3, 1) - .2
    def tight(): f = keys(t, (c, 0.), (c + 3.2, 189.), (pulling + 1.2, 189.), (pulling + 3.4, 40.)); return pic(t, s, ropes('bowline', f), **{**V, 'eye': (2 - .4 * (t - c), -38, 60 - 1.2 * min(t - c, 5))})[0]
    def care(): u = t - d; im, _ = pic(t, s, ropes('bowline', 189), eye=(16 - .6 * u, -36, 46), look=(9, 0, 0), fov=42, ground=-6); p = Page(im); q = s.c(4) + 2.4; head(p, 'Not for climbing', '不可用于攀岩和保命', ss(q, q + .5, t)); return p.done()
    return fades(t, (0, best), (a, rabbit), (c, tight), (d, care))
def truck_(s, t):
    X, _ = sim('truck'); x = X[0]; hk = int(np.argmax(x[:, 0] * (x[:, 1] < 0))); n = len(x); far = [i for i in range(n) if x[i, 0] > 40]; hook = far[len(far) // 2]; loop = far[0] - 62; eye_ = min((i for i in range(hook, n)), key=lambda i: np.linalg.norm(x[i, :2] - [4.6, -1.4])); b, c, d = s.c(1) - .3, s.c(2) - .3, s.c(3) - .3; V = dict(eye=(2, -58, 74), look=(3, -4, 0), fov=40, ground=-6, post=(42., 0., 4.5, 5.))
    if t < b: v = {**V, 'eye': (24 - 1.2 * t, -50, 44), 'look': (14, -2, 0)}; return pic(t, s, [(x, CORAL)], **v)[0]
    if t < c: w = s.w(1, 'round') - .2; u = keys(t, (b, float(loop)), (w, float(loop) + 14), (s.e(1) - 1.6 - .9, float(hook) + 30), (s.w(1, 'pull') - .2, float(eye_)), (s.w(1, 'pull') + 1.1, n - 1.)); return pic(t, s, [(x[:int(u) + 1], CORAL)], **V)[0]
    pull = 3.0 * math.sin(max(t - c, 0) * 1.3) ** 2; im, M = pic(t, s, [(x + np.array([0, 0, .12 * math.sin(t * 40)]) * (pull > 2.7), CORAL, -pull)], **V); p = Page(im); w = s.w(2, 'three') - .3; q = s.c(3) + .3; A = 1 - ss(q, q + .4, t); p.text('× 3', 140, 300, 170, INK, ss(w, w + .4, t) * A, wght=700); p.text('on paper · 理论上', 146, 372, 40, INK, .75 * ss(w, w + .4, t) * A, zh=True); p.text('< × 3', 140, 300, 170, INK, ss(q + .3, q + .7, t), wght=700); p.text('in real life · 实际上', 146, 372, 40, INK, .75 * ss(q + .3, q + .7, t), zh=True)
    for i, (px_, py_) in enumerate(((22, -8.2), (22, 6.6), (17, -17))): u = s.c(2) + .3 + .35 * i; X_, Y_ = project(M, (px_, py_, 1)); r = bump(t, u, d, .3); p.cv.drawCircle(X_, Y_, 30, skia.Paint(AntiAlias=True, Color=colour(GROUND[1], r))); p.text(str(i + 1), X_, Y_ + 14, 40, INK, r, .5, 700)
    return p.done()
def care(s, t):
    b = s.c(0, 1) - .2; k = s.w(0, 'roll') - .5; f = keys(t, (k, 0.), (k + 4.2, 189.)) if t > k else 0; im, _ = pic(t, s, ropes('slip', f), eye=(-4 + .3 * t, -28, 42), look=(-3, 5, 0), fov=46, ground=-5); p = Page(im); head(p, 'Not for joining ropes', '不要用来接绳子', ss(b + .2, b + .8, t)); return p.done()
def tiny(R, c, k):
    return [(np.stack([c[0] - x[:, 0] * k, c[1] - x[:, 1] * k, -16 + (x[:, 2] + 16) * k], 1), col, 0., k) for x, col, *_ in R]
def end(s, t):
    a, b, c, d = s.c(0, 1) - .2, s.c(1) - .3, s.c(2) - .4, s.c(3) - .3
    def begin(): return pic(t, s, laced(ropes('right', keys(t, (0, 0.), (a - .3, 139.)))) + crosses(CORAL, NAVY), **shoeview(.42))[0]
    def tie(): return pic(t, s, laced(ropes('goodbow', keys(t, (a, 0.), (b - .4, 200.), (b + 1.6, 349.)), (NAVY, CORAL), mirror=True)) + crosses(CORAL, NAVY), **cam(shoeview(.42), shoeview(.10), ss(a, b + 1, t)))[0]
    def kneel():
        u = ss(c, s.dur - 1, t); S = (6., 150., .60); g = laced(ropes('goodbow', 349, (NAVY, CORAL), mirror=True)) + crosses(CORAL, NAVY); return pic(t, s, g + tiny(g, S[:2], S[2]), eye=(0, -34 - 10 * u, 226 + 22 * u), look=(0, 62, -8), fov=47, shoe=True, small=S, fade=1 - ss(s.dur - 1.3, s.dur - .1, t))[0]
    return fades(t, (0, begin), (a, tie), (c, kneel))
SHOTS = dict(cold=cold, title=title, look=look_, fix=fix, two=two_, walk=walk, grip=grip, bowline=bowline_, truck=truck_, care=care, end=end)
def picture(t, captions=True): s = at(t); im = SHOTS[s.id](s, t - s.start); return caption(im, t) if captions else im

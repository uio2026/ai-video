"""Where every grain lies. python rice.py works out all the arrangements once and keeps them in build/rice.npz.

An arrangement gives each grain a place, a direction and a height. Grains never lie inside each other: they are pushed apart until they fit, inside a word or
a field, and the few that find no room lie on top of others. Between two arrangements every grain goes to the place that is nearest for all of them together,
in hops: up, down, and a smaller one. The hops are thrown stones in slow motion, not a simulation of grains that hit each other.
"""
import math, sys
from functools import lru_cache
from pathlib import Path
import cv2, numba as nb, numpy as np, skia
HERE = Path(__file__).resolve().parent; FILE = HERE / 'build/rice.npz'
HALF, RAD = .235, .098                                        # centimetres: half the straight part, and the radius
K = 24                                                        # dots to the centimetre in the masks
def _face(n, w=None):
    f = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf')); assert f, n
    if w: V = skia.FontArguments.VariationPosition; c = V.Coordinates([V.Coordinate(int.from_bytes(b'wght', 'big'), float(w))]); a = skia.FontArguments(); a.setVariationDesignPosition(V(c)); _face.keep.append((a, c)); f = f.makeClone(a)
    return f
_face.keep = []
class Mask:
    """A shape on the table, in centimetres, y away from the viewer."""
    def __init__(s, wide=90., high=60.): s.w, s.h = wide, high; s.a = np.zeros((int(high * K), int(wide * K), 4), 'u1'); s.s = skia.Surface(s.a, colorType=skia.kRGBA_8888_ColorType); s.c = s.s.getCanvas(); s.c.scale(K, K); s.c.translate(wide / 2, high / 2)
    p = property(lambda s: skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    def text(s, tx, x, y, size, name='Anton', w=None, space=0.):
        """Letters with capitals of that height, centred on x, standing on y. space goes between them, so that the grains keep them apart."""
        f = skia.Font(_face(name, w), 100); f.setHinting(skia.FontHinting.kNone); r = skia.Rect(); f.measureText('H' if name == 'Anton' else '国', bounds=r); k = size / r.height(); ws = [f.measureText(c) * k for c in tx]; x -= (sum(ws) + space * (len(tx) - 1)) / 2; s.at = []
        for c, w_ in zip(tx, ws): s.c.save(); s.c.translate(x, -y); s.c.scale(k, k); s.c.drawString(c, 0, 0, f, s.p); s.c.restore(); s.at.append((c, x, w_)); x += w_ + space
        return s
    def round(s, x, y, w, h, r): s.c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, -y - h / 2, w, h), r, r, s.p); return s
    def disc(s, x, y, r): s.c.drawCircle(x, -y, r, s.p); return s
    def path(s, pts, width, close=False):
        q = skia.Path(); q.moveTo(pts[0][0], -pts[0][1]); [q.lineTo(a, -b) for a, b in pts[1:]]; p = s.p; p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(width); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); s.c.drawPath(q, p); return s
    def sdf(s): m = (s.a[..., 3] > 127).astype('u1'); s.area = m.sum() / K ** 2; return (cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)) / K

@nb.njit(cache=True)
def _near(ax, ay, bx, by, cx, cy, dx, dy):
    """The nearest points of two straight lines, as fractions along them."""
    ux, uy, vx, vy, wx, wy = bx - ax, by - ay, dx - cx, dy - cy, ax - cx, ay - cy; a = ux * ux + uy * uy; b = ux * vx + uy * vy; c = vx * vx + vy * vy; d = ux * wx + uy * wy; e = vx * wx + vy * wy; D = a * c - b * b
    s = 0. if D < 1e-9 else min(max((b * e - c * d) / D, 0.), 1.); t = min(max((b * s + e) / c, 0.), 1.); s = min(max((b * t - d) / a, 0.), 1.); return s, t
@nb.njit(cache=True)
def _relax(P, S, w, h, its, rad, hold):
    """P has both ends of each grain. Pushed apart where two overlap, pushed inside where the shape ends, and kept at their length."""
    n = len(P); cell = .72; gx, gy = int(w / cell) + 3, int(h / cell) + 3; H, W = S.shape; k = W / w
    for it in range(its):
        head = np.full(gx * gy, -1); nxt = np.full(n, -1)
        for i in range(n):
            c = int(((P[i, 0] + P[i, 2]) / 2 + w / 2) / cell) + 1; r = int(((P[i, 1] + P[i, 3]) / 2 + h / 2) / cell) + 1; c = min(max(c, 0), gx - 1); r = min(max(r, 0), gy - 1); nxt[i] = head[r * gx + c]; head[r * gx + c] = i
        worst = 0.
        for i in range(n):
            c = int(((P[i, 0] + P[i, 2]) / 2 + w / 2) / cell) + 1; r = int(((P[i, 1] + P[i, 3]) / 2 + h / 2) / cell) + 1
            for rr in range(max(r - 1, 0), min(r + 2, gy)):
                for cc in range(max(c - 1, 0), min(c + 2, gx)):
                    j = head[rr * gx + cc]
                    while j >= 0:
                        if j > i:
                            s, t = _near(P[i, 0], P[i, 1], P[i, 2], P[i, 3], P[j, 0], P[j, 1], P[j, 2], P[j, 3]); dx = P[i, 0] + (P[i, 2] - P[i, 0]) * s - P[j, 0] - (P[j, 2] - P[j, 0]) * t; dy = P[i, 1] + (P[i, 3] - P[i, 1]) * s - P[j, 1] - (P[j, 3] - P[j, 1]) * t; d = math.sqrt(dx * dx + dy * dy)
                            if d < 2 * rad:
                                if d < 1e-5: dx, dy, d = 1e-3 * ((i * 7) % 5 - 2.1), 1e-3 * ((i * 3) % 7 - 3.1), 3e-3
                                q = (2 * rad - d) * .5 / d; worst = max(worst, 2 * rad - d); wi, wj = 1. - hold[i], 1. - hold[j]
                                for m, g, z, u in ((i, s, 1., wi), (j, t, -1., wj)):
                                    l = ((1 - g) ** 2 + g ** 2); P[m, 0] += z * u * dx * q * (1 - g) / l * .9; P[m, 1] += z * u * dy * q * (1 - g) / l * .9; P[m, 2] += z * u * dx * q * g / l * .9; P[m, 3] += z * u * dy * q * g / l * .9
                        j = nxt[j]
        for i in range(n):
            if hold[i]: continue
            for e in (0, 2):
                c = int((P[i, e] + w / 2) * k); r = int((h / 2 - P[i, e + 1]) * k); c = min(max(c, 1), W - 2); r = min(max(r, 1), H - 2); d = S[r, c] - rad * .8
                if d < 0: gx_ = S[r, c + 1] - S[r, c - 1]; gy_ = S[r - 1, c] - S[r + 1, c]; l = math.sqrt(gx_ * gx_ + gy_ * gy_) + 1e-6; m = min(-d, .25); P[i, e] += gx_ / l * m; P[i, e + 1] += gy_ / l * m
            dx, dy = P[i, 2] - P[i, 0], P[i, 3] - P[i, 1]; l = math.sqrt(dx * dx + dy * dy) + 1e-9; q = (l - 2 * HALF) * .5 / l; P[i, 0] += dx * q; P[i, 1] += dy * q; P[i, 2] -= dx * q; P[i, 3] -= dy * q
    return worst
@nb.njit(cache=True)
def _stack(P, rad):
    """The grains that still have no room of their own lie on top of the others."""
    n = len(P); z = np.zeros(n)
    for i in range(n):
        for j in range(i):
            if abs(P[i, 0] - P[j, 0]) > 1. or abs(P[i, 1] - P[j, 1]) > 1.: continue
            s, t = _near(P[i, 0], P[i, 1], P[i, 2], P[i, 3], P[j, 0], P[j, 1], P[j, 2], P[j, 3]); d = math.hypot(P[i, 0] + (P[i, 2] - P[i, 0]) * s - P[j, 0] - (P[j, 2] - P[j, 0]) * t, P[i, 1] + (P[i, 3] - P[i, 1]) * s - P[j, 1] - (P[j, 3] - P[j, 1]) * t)
            if d < 1.45 * rad: z[i] = max(z[i], z[j] + 1.75 * rad)
    return z
def lay(mask, n, seed=1, fixed=(), its=900, pad=1.0):
    """n grains in a shape. fixed = (x, y, angle) of the first ones, which stay where they are. Returns x, y, angle, height."""
    S, w_, h_, area = mask if isinstance(mask, tuple) else (mask.sdf().astype('f8'), mask.w, mask.h, mask.area); R = np.random.default_rng(seed); r, c = np.nonzero(S > RAD * .8); k = R.integers(0, len(r), n); x = (c[k] + R.random(n)) / K - w_ / 2; y = h_ / 2 - (r[k] + R.random(n)) / K; a = R.uniform(0, 2 * np.pi, n); hold = np.zeros(n)
    for i, f in enumerate(fixed): x[i], y[i], a[i] = f; hold[i] = 1
    P = np.stack([x - np.cos(a) * HALF, y - np.sin(a) * HALF, x + np.cos(a) * HALF, y + np.sin(a) * HALF], 1); full = n * (4 * HALF * RAD + np.pi * RAD ** 2) / area
    _relax(P, S, w_, h_, its, RAD * pad, hold); z = _stack(P, RAD); print(f'  {n} grains on {area:.0f} cm2, {full:.0%} covered, {int((z > 0).sum())} on top', flush=True)
    return np.stack([(P[:, 0] + P[:, 2]) / 2, (P[:, 1] + P[:, 3]) / 2, np.arctan2(P[:, 3] - P[:, 1], P[:, 2] - P[:, 0]), RAD * .93 + z], 1)
def follow(A, B, keep=()):
    """B in the order of A, so that the ways are short: both crowds are halved along their longer side, again and again, and small groups are matched exactly.
    keep: grains that have their own place already."""
    from scipy.optimize import linear_sum_assignment
    o = B.copy(); k = np.setdiff1d(np.arange(len(A)), keep)
    def split(a, b):
        if len(a) <= 90: _, j = linear_sum_assignment(((A[a, None, :2] - B[None, b, :2]) ** 2).sum(-1)); o[a] = B[b[j]]; return
        q = int(np.argmax(np.ptp(np.concatenate([A[a, :2], B[b, :2]]), 0))); a, b = a[np.argsort(A[a, q])], b[np.argsort(B[b, q])]; h = len(a) // 2; split(a[:h], b[:h]); split(a[h:], b[h:])
    split(k, k); return o

N = 7000; ONE, TWO = 0, 1                                      # the red grain, and the one that becomes red
def tittle(m, tx):
    """Where the dots of the two i's would be: they are left out of the letters, and a single red grain is put there."""
    return [x + w / 2 for c, x, w in m.at if c == 'ı']
def build():
    """The shapes are filled side by side, and then the ways between them are found."""
    from concurrent.futures import ProcessPoolExecutor
    o, ways = {}, []; ex = ProcessPoolExecutor(3)
    def f(n, m, count=N, keep=(), prev=None, **q): ways.append((n, prev, keep, ex.submit(lay, (m.sdf().astype('f8'), m.w, m.h, m.area), count, **q)))
    f('field', Mask().round(0, 4.6, 78, 35, 5), seed=3, fixed=[(-15.6, 8.2, .5), (-11.7, 6.7, 2.3)], its=500, pad=1.12)
    f('head', Mask().text('DOUBLES', 0, 6.0, 17.6, space=1.1).text('YOUR RISK', 0, -11.5, 14.4, space=1.0), prev='field', seed=4)
    m = Mask().text('Twıce as', -1., 4.2, 17.4, space=.7); X = tittle(m, 0); m.text('Lıkely', -11.2, -14.8, 17.4, space=.7); X += tittle(m, 0); m.text('风险', 24.6, -5.0, 8.2, 'NotoSansSC', 900, 1.8).text('翻倍', 24.6, -14.8, 8.2, 'NotoSansSC', 900, 1.8); f('title', m, prev='field', keep=(0, 1), seed=5, fixed=[(X[0], 4.2 + 16.3, 1.5), (X[1], -14.8 + 16.3, 1.65)])
    f('hundred', Mask().text('+100%', 0, -9.5, 25.5, space=1.5), prev='field', seed=6); f('fewer', Mask().text('−49%', 0, -8.5, 26.5, space=1.6), prev='hundred', seed=7)
    m = Mask().text('OUT OF', 0, 5.6, 16.4, space=1.2).text('HOW MANY?', 0, -10.4, 13.2, space=1.); q = [(x, w) for c, x, w in m.at if c == '?'][0]; m.c.drawRect(skia.Rect.MakeXYWH(q[0] - .1, 10.4 - 3.3, q[1] + .4, 4.0), skia.Paint(BlendMode=skia.BlendMode.kClear)); f('ask', m, prev='field', keep=(0,), seed=8, fixed=[(q[0] + q[1] * .47, -9.4, 1.2)])
    m = Mask(); t = np.linspace(-1, 1, 60); m.path([(x * 25, 4.5 * x * x - 1.5) for x in t], 16.); m.path([(-26.5, 4.2), (-28.8, 5.6)], 2.2).path([(26.5, 4.2), (28.8, 5.6)], 2.2)
    f('bratwurst', m, prev='field', seed=9)
    # two thousand grains: headlines that break into two thousands
    m = Mask(); m.round(-13.2, 1.6, 23.4, 21, 3); L = lay(m, 1000, 11, [(-18, 5, .3)], 500, 1.15); m = Mask(); m.round(13.2, 1.6, 23.4, 21, 3); Q = lay(m, 1000, 12, [(8, 5, .3)], 500, 1.15); o['two'] = np.concatenate([L, Q])
    for n, a, b, h, y in (('sausage', 'SAUSAGE', 'PANIC!', 9.8, 2.6), ('jackpot', 'JACKPOT', '', 14.4, -5.6), ('lungs', 'LUNGS', '20 TIMES', 10.4, 2.6)): f(n, Mask().text(a, 0, y, h, space=.8).text(b, 0, y - h - 1.4, h, space=.8), 2000, prev='two', seed=20)
    for n, prev, keep, job in ways: L_ = job.result(); o[n] = L_ if prev is None else follow(o[prev], L_, keep); print(n, flush=True)
    ex.shutdown()
    # the two thousands with the other five thousand swept off to the sides, out of the picture
    m = Mask(150, 60); m.round(-58, 0, 27, 44, 3).round(58, 0, 27, 44, 3); A = np.concatenate([o['two'], lay(m, 5000, 17, (), 300)]); o['apart'] = follow(o['fewer'], A)
    # a thousand in a sieve, and what falls through it
    R = np.random.default_rng(5); m = Mask(); m.disc(0, 0, 11.2); o['sieve'] = lay(m, 1000, 13, (), 500, 1.1); far = np.argsort(np.hypot(o['sieve'][:, 0] - 1, o['sieve'][:, 1])); o['ill'] = np.sort(far[np.linspace(12, 900, 10).astype(int)]); well = np.setdiff1d(np.arange(1000), o['ill']); o['alarm'] = np.sort(R.permutation(well)[:89]); o['missed'] = o['ill'][6:7]; o['held'] = np.sort(np.concatenate([np.setdiff1d(o['ill'], o['missed']), o['alarm']]))
    m = Mask(); m.disc(0, 0, 12.6); o['under'] = follow(o['sieve'], lay(m, 1000, 14, (), 500, 1.1))
    m = Mask(120, 120).round(0, 0, 40, 40, 0); print('tile'); T = lay(m, 9000, 15, (), 160, 1.); o['tile'] = T
    # who turns red, spread evenly: the farthest from those chosen before
    def spread(P, n, first):
        c = [first]; d = np.hypot(*(P[:, :2] - P[first, :2]).T)
        while len(c) < n: i = int(np.argmax(np.minimum(d, 9) * R.uniform(.55, 1, len(P)))); c.append(i); d = np.minimum(d, np.hypot(*(P[:, :2] - P[i, :2]).T))
        return np.array(c)
    o['redL'] = spread(L, 56, 0); o['redR'] = spread(Q, 140, 0) + 1000
    where = lambda ids: np.array([int(np.argmin(np.hypot(*(o['apart'][:, :2] - o['two'][i, :2]).T))) for i in ids]); o['apL'], o['apR'] = where(o['redL']), where(o['redR']); np.savez_compressed(FILE, **o)
@lru_cache(1)
def states(): return dict(np.load(FILE))

# ---------------------------------------------------------------- how they get there
G = 420.                                                       # cm/s2: rice in slow motion, less than half of what weighs on us
@lru_cache(64)
def way(a, b, seed, high, hops, wait, shrink):
    """Every hop of every grain on its way from a to b: when it starts, how long it lasts, how high it goes, and which part of the way it covers."""
    S = states(); A, B = S[a], S[b]; n = len(A); R = np.random.default_rng(seed); far = np.hypot(*(B[:, :2] - A[:, :2]).T); h = high * R.uniform(.35, 1.25, n)[:, None] * shrink ** np.arange(hops) * (1 + (far / 14)[:, None] * (np.arange(hops) == 0)) * R.uniform(.7, 1.3, (n, hops)); d = 2 * np.sqrt(2 * h / G)
    t0 = R.uniform(0, 1, n) ** 1.3 * wait; e = np.concatenate([t0[:, None], t0[:, None] + np.cumsum(d, 1)], 1); w = d * np.maximum(shrink, .55) ** np.arange(hops); p = np.concatenate([np.zeros((n, 1)), np.cumsum(w, 1)], 1); p /= p[:, -1:]
    turn = (B[:, 2] - A[:, 2] + np.pi / 2) % np.pi - np.pi / 2 + np.pi * R.integers(-2, 3, n) * (high > .8); tip = R.integers(-1, 2, n) * np.pi * (high > .8); return dict(A=A, B=B, h=h, e=e, p=p, turn=turn, tip=tip, last=float(e[:, -1].max()))
def moved(a, b, t, seed=1, high=2.6, hops=3, wait=.05, shrink=.24):
    """x, y, angle, height and tilt of each grain, t seconds after the knock."""
    if t <= 0: A = states()[a]; return np.concatenate([A, np.zeros((len(A), 1))], 1)
    q = way(a, b, seed, high, hops, wait, shrink); A, B, e = q['A'], q['B'], q['e']; n = len(A); i = np.clip((e <= t).sum(1) - 1, 0, hops - 1); k = np.arange(n); d = e[k, i + 1] - e[k, i]; u = np.clip((t - e[k, i]) / d, 0, 1); s = q['p'][k, i] + (q['p'][k, i + 1] - q['p'][k, i]) * u; f = np.clip((t - e[k, 0]) / (e[k, 1] - e[k, 0]), 0, 1); s0 = np.where(s > 0, s, 0.); z = A[:, 3] * (1 - s0) + B[:, 3] * s0 + 4 * q['h'][k, i] * u * (1 - u)
    return np.stack([A[:, 0] + (B[:, 0] - A[:, 0]) * s0, A[:, 1] + (B[:, 1] - A[:, 1]) * s0, A[:, 2] + q['turn'] * s0, z, q['tip'] * f + .5 * np.sin(np.pi * 2 * u) * (i > 0) * (u < 1) * (q['tip'] != 0)], 1)
def landings(a, b, seed=1, high=2.6, hops=3, wait=.05, shrink=.24): q = way(a, b, seed, high, hops, wait, shrink); s = q['p'][:, 1:]; return q['e'][:, 1:], q['A'][:, :1] + (q['B'][:, :1] - q['A'][:, :1]) * s, np.sqrt(q['h'])
if __name__ == '__main__':
    if not FILE.exists() or 'again' in sys.argv: build()
    print('rice ready')

"""Scissors. Everything is red paper: a sheet says where there is paper, how far it stands off the glass and which way its folds lean."""
import math
import numpy as np, skia
lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    """A smooth value between (time, value) keys; values may be tuples."""
    f = lambda v: v if isinstance(v, tuple) else (v,)
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: u = ss(a, b, t); r = tuple(lerp(p, q, u) for p, q in zip(f(x), f(y))); return r if isinstance(x, tuple) else r[0]
    return k[-1][1]
def back(a, b, x, o=1.7): u = min(max((x - a) / (b - a), 0.), 1.) - 1; return 1 + u * u * ((o + 1) * u + o)      # overshoots a little
def hit(t, t0, d=.35): return math.exp(-(t - t0) / d) if t >= t0 else 0.                                           # a push that dies away
def osc(t, f, p=0.): return math.sin(2 * math.pi * (f * t + p))
def rnd(i, k=0): x = math.sin(i * 127.1 + k * 311.7 + 7.3) * 43758.5453; return x - math.floor(x)
def rot(x, y, a): c, s = math.cos(a), math.sin(a); return x * c - y * s, x * s + y * c

# ---------- outlines ----------
def spline(P, close=True, k=.5):
    """A smooth line through points; a point with a third value 0 is a corner."""
    n = len(P); q = skia.Path(); q.moveTo(*P[0][:2]); g = lambda i: P[i % n] if close else P[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); kb, kc = (k if len(b) < 3 else 0), (k if len(c) < 3 else 0)
        q.cubicTo(b[0] + (c[0] - a[0]) * kb / 3, b[1] + (c[1] - a[1]) * kb / 3, c[0] - (d[0] - b[0]) * kc / 3, c[1] - (d[1] - b[1]) * kc / 3, c[0], c[1])
    if close: q.close()
    return q
def poly(P): q = skia.Path(); q.addPoly([skia.Point(*p) for p in P], True); return q
def circ(x, y, r, ry=None): q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(x - r, y - (ry or r), x + r, y + (ry or r))); return q
def box(x, y, w, h, r=0): q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return q
def curve(P, n=24):
    """n points along a smooth open line, with their directions."""
    P = np.array(P, 'f8'); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for u in np.linspace(0, len(P) - 1 - 1e-9, n):
        i = int(u); f = u - i; a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    X = np.array(out); T = np.gradient(X, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); return X, T
def ribbon(P, w, n=26, cap=True):
    """A strip that follows points P and is w wide at each of them: limbs, horns, tails, whiskers."""
    X, T = curve(P, n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w) / 2; N = np.c_[-T[:, 1], T[:, 0]]; L, R = X + N * W[:, None], X - N * W[:, None]
    q = skia.Path(); q.moveTo(*L[0]); [q.lineTo(*p) for p in L[1:]]
    if cap and W[-1] > 1: q.arcTo(W[-1], W[-1], 0, skia.Path.kSmall_ArcSize, skia.PathDirection.kCCW, *R[-1])
    [q.lineTo(*p) for p in R[::-1]]
    if cap and W[0] > 1: q.arcTo(W[0], W[0], 0, skia.Path.kSmall_ArcSize, skia.PathDirection.kCCW, *L[0])
    q.close(); return q
def knee(hip, foot, a, b, bend=1):
    """Where a leg of two parts has its knee."""
    dx, dy = foot[0] - hip[0], foot[1] - hip[1]; d = min(max(math.hypot(dx, dy), abs(a - b) + .01), a + b - .01); k = math.atan2(dy, dx); c = math.acos(max(min((a * a + d * d - b * b) / (2 * a * d), 1), -1)); return hip[0] + a * math.cos(k + bend * c), hip[1] + a * math.sin(k + bend * c)

# ---------- patterns that every paper cutter knows ----------
def moon(x, y, r, a=0., fat=.42):
    """A crescent, the mark of a fingernail; a points to its belly."""
    q = skia.Path(); p = [rot(0, -r, a), rot(r * (1 + fat * .2), 0, a), rot(0, r, a), rot(r * (1 - 1.7 * fat), 0, a)]; q.moveTo(x + p[0][0], y + p[0][1])
    q.quadTo(x + p[1][0], y + p[1][1], x + p[2][0], y + p[2][1]); q.quadTo(x + p[3][0], y + p[3][1], x + p[0][0], y + p[0][1]); q.close(); return q
def drop(x, y, l, w, a=0.):
    """A teardrop with its point at x, y, lying in direction a."""
    q = skia.Path(); P = [rot(*p, a) for p in ((0, 0), (l * .45, -w * .62), (l * 1.02, -w * .55), (l, 0), (l * 1.02, w * .55), (l * .45, w * .62))]; P = [(x + u, y + v) for u, v in P]
    q.moveTo(*P[0]); q.cubicTo(*P[1], *P[2], *P[3]); q.cubicTo(*P[4], *P[5], *P[0]); q.close(); return q
def teeth(P, l, w=None, n=None, side=1, lean=0., grow=(.6, 1., .6)):
    """Saw-teeth: narrow wedges standing on a line. They are how paper says fur."""
    X, T = curve(P, 80); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; n = n or max(int(L[-1] / 7), 2); w = w or L[-1] / n * .62; q = skia.Path()
    for i in range(n):
        s = (i + .5) / n * L[-1]; x = np.array([np.interp(s, L, X[:, j]) for j in (0, 1)]); t = np.array([np.interp(s, L, T[:, j]) for j in (0, 1)]); m = np.array([-t[1], t[0]]) * side + t * lean; g = l * np.interp((i + .5) / n, np.linspace(0, 1, len(grow)), grow); a, b, c = x - t * w / 2, x + m * g, x + t * w / 2
        q.moveTo(*a); q.lineTo(*b); q.lineTo(*c); q.close()
    return q
def blossom(x, y, r, n=5, a=0., hole=.30):
    """A flower of cut petals round a heart that stays."""
    q = skia.Path(); [q.addPath(drop(x + math.cos(a + k * math.tau / n) * r * hole, y + math.sin(a + k * math.tau / n) * r * hole, r * (1 - hole), r * 1.7 / n * 1.35, a + k * math.tau / n)) for k in range(n)]; return q
def spiral(x, y, r, turns=1.6, w=5., a=0., s=1):
    P = [(x + r * (1 - u) ** .8 * math.cos(a + s * u * turns * math.tau), y + r * (1 - u) ** .8 * math.sin(a + s * u * turns * math.tau)) for u in np.linspace(0, .86, 9)]; return ribbon(P, [w * .5, w, w, w * .8], 40)
def bites(x, y, r, a, n=4, seed=0):
    """What a goat leaves of an edge: scallops along an arc of radius r that comes from direction a."""
    q = skia.Path()
    for k in range(n): b = a + (k - (n - 1) / 2) * 1.05 / max(n - 1, 1) * 1.9; q.addPath(circ(x + math.cos(b) * r * .72, y + math.sin(b) * r * .72, r * (.40 + .07 * rnd(k, seed))))
    q.addPath(circ(x, y, r * .74)); return q
def join(*q):
    """One outline round everything."""
    o = q[0]
    for p in q[1:]: r = skia.Op(o, p, skia.PathOp.kUnion_PathOp); o = r if r is not None else o
    return o

# ---------- the sheet ----------
HMAX = 96.      # the highest a sheet can stand above the glass, in window units
def _grain():
    r = np.random.default_rng(8); import cv2; x = np.zeros((512, 512))
    for s, w in ((1.1, .20), (5, .22), (22, .50), (60, .45)): g = cv2.GaussianBlur(np.tile(r.normal(0, 1, (512, 512)), (3, 3)), (0, 0), s)[512:1024, 512:1024]; x += g / g.std() * w
    n = np.uint8(np.clip(.5 + .24 * x, 0, 1) * 255); return skia.Image.fromarray(np.dstack([n, np.full_like(n, 255), np.full_like(n, 255), np.full_like(n, 255)]))
_g, _p = None, {}
def paint(h, tilt=.5):
    """Red: unevenness that travels with the paper. Green: height. Blue: which way a fold leans. Alpha: paper."""
    global _g; k = round(min(max(h / HMAX, 0), 1) * 255), round(min(max(tilt, 0), 1) * 40)
    if k not in _p:
        if _g is None: _g = _grain().makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Matrix.Scale(.6, .6))
        q = skia.Paint(AntiAlias=True); q.setShader(skia.Shaders.Blend(skia.BlendMode.kModulate, skia.Shaders.Color(skia.Color(255, k[0], round(k[1] / 40 * 255))), _g)); _p[k] = q
    return _p[k]
CLEAR = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut)
def gapper(w): return skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
class Sheet:
    """Draws on one layer of paper."""
    def __init__(s, cv, view=None): s.c = cv; s.h = 2.; s.view = view
    def push(s, x=0, y=0, a=0., k=1., ky=None): s.c.save(); s.c.translate(x, y); a and s.c.rotate(math.degrees(a)); (k != 1 or ky) and s.c.scale(k, ky or k); return s
    def __enter__(s): return s
    def __exit__(s, *_): s.c.restore()
    def figure(s, h=2., x=0, y=0, a=0., k=1., ky=None, r=260, alone=False):
        """One animal, on a sheet of its own so that its holes don't pierce the paper below. h: height above the glass. alone: nothing lies below, which is quicker."""
        s.c.save(); s.c.translate(x, y); a and s.c.rotate(math.degrees(a)); s.c.scale(k, ky or k); alone or s.c.saveLayer(skia.Rect.MakeLTRB(-r, -r, r, r), None); s.h = h; return _Figure(s, alone)
    def part(s, q, gap=0., tilt=.5, h=0.):
        """A piece of the animal. gap cuts a thin line around it where it lies on another piece."""
        if gap: s.c.drawPath(q, gapper(gap * 2))
        s.c.drawPath(q, paint(s.h + h, tilt))
    def cut(s, *q): [s.c.drawPath(p, CLEAR) for p in q]
    def slit(s, *q, w=4.): [s.c.drawPath(p, gapper(w)) for p in q]
    def fold(s, path, cuts, amt=.3):
        """Pleats: wedges inside path lean to one side and the other."""
        s.c.save(); s.c.clipPath(path, True); p = [skia.Paint(paint(s.h, .5 + v * amt)) for v in (1, -1)]; [x.setBlendMode(skia.BlendMode.kSrcATop) for x in p]; [s.c.drawPath(q, p[i % 2]) for i, q in enumerate(cuts)]; s.c.restore()
    def pleat(s, path, at, a, amt, r=26., n=6, spread=1.5):
        """A fan of pleats on the inside of a joint; the more it bends, the deeper they are."""
        if abs(amt) > .06: s.fold(path, [poly([at, (at[0] + r * math.cos(a + (i / n - .5) * spread), at[1] + r * math.sin(a + (i / n - .5) * spread)), (at[0] + r * math.cos(a + ((i + 1) / n - .5) * spread), at[1] + r * math.sin(a + ((i + 1) / n - .5) * spread))]) for i in range(n)], min(abs(amt), 1) * .36)
class _Figure:
    def __init__(s, b, alone): s.b, s.n = b, 1 if alone else 2
    def __enter__(s): return s.b
    def __exit__(s, *_): [s.b.c.restore() for _ in range(s.n)]
class Backing(Sheet):
    """The same figure without its holes, in one colour: the light that waits behind the paper."""
    def __init__(s, cv, color=(1., .60, .22), a=1.): super().__init__(cv); s.ink = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*color, a))
    def part(s, q, gap=0., tilt=.5, h=0.): s.c.drawPath(q, s.ink)
    def cut(s, *q): pass
    def slit(s, *q, w=4.): pass
    def fold(s, path, cuts, amt=.3): pass

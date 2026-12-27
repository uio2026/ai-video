"""The rope. Every knot is laid out loosely along a path and then pulled tight by a small simulation of a rope that can't stretch, doesn't
like to bend and can't pass through itself. python rope.py [name ...] writes build/rope/<name>.npz; python rope.py look NAME draws a quick sketch.

Lengths are in rope radii: the rope is two thick. x points right, y away from the viewer (towards the toes), z up.
"""
import math, sys
from pathlib import Path
import numba as nb, numpy as np
HERE = Path(__file__).resolve().parent; OUT = HERE / 'build/rope'; DS = .8

# ---------------------------------------------------------------- the simulation
@nb.njit(cache=True, fastmath=True)
def shoe(x, y):
    """How high the shoe is at a point; shade.glsl has the same formula."""
    w = 31. + 3. * math.sin((y - 5.) * .03)
    if y > 28.: w *= max(1. - ((y - 28.) / 56.) ** 2.6, 0.) ** .42
    a = abs(x) / max(w, .01)
    if a >= 1.: return -16.
    top = 15. - 6. * min(max((y - 12.) / 70., 0.), 1.); z = -16. + top * (1. - a ** 3.2) ** .5; q = min(max((5.8 - abs(x)) / 1.2, 0.), 1.) * min(max((34. - y) / 3., 0.), 1.); return z - 1.1 * q * q * (3. - 2. * q)
@nb.njit(cache=True, fastmath=True)
def solve(x, v, inv, rope, pull, floor, steps, dt, damp, bend, grav, iters, seen, mu):
    """steps small time steps. inv is 0 for a node that is held; rope says to which rope a node belongs; pull is a force on each node."""
    n = len(x); p = x.copy(); cap = .22
    for s in range(steps):
        for i in range(n):
            for k in range(3):
                v[i, k] = (v[i, k] + dt * pull[i, k] * inv[i]) * damp
            v[i, 2] -= dt * grav * inv[i]; m = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2) * dt
            q = cap / m if m > cap else 1.
            for k in range(3): p[i, k] = x[i, k] + v[i, k] * dt * q * (inv[i] > 0)
        # pairs that might touch during this step
        c = 0
        for i in range(n):
            for j in range(i + 1, n):
                if rope[i] == rope[j] and j - i < 5: continue
                a = p[i, 0] - p[j, 0]
                if a > 3. or a < -3.: continue
                b = p[i, 1] - p[j, 1]
                if b > 3. or b < -3.: continue
                d = p[i, 2] - p[j, 2]
                if a * a + b * b + d * d < 9. and c < len(seen): seen[c, 0] = i; seen[c, 1] = j; c += 1
        for it in range(iters):
            for i in range(n - 1):
                if rope[i] != rope[i + 1]: continue
                w = inv[i] + inv[i + 1]
                if w == 0: continue
                a, b, d = p[i + 1, 0] - p[i, 0], p[i + 1, 1] - p[i, 1], p[i + 1, 2] - p[i, 2]; l = math.sqrt(a * a + b * b + d * d) + 1e-9; q = (l - DS) / l / w
                p[i, 0] += a * q * inv[i]; p[i, 1] += b * q * inv[i]; p[i, 2] += d * q * inv[i]; p[i + 1, 0] -= a * q * inv[i + 1]; p[i + 1, 1] -= b * q * inv[i + 1]; p[i + 1, 2] -= d * q * inv[i + 1]
            for i in range(3, n - 3):
                if rope[i - 3] != rope[i + 3]: continue
                for k in range(3):
                    e = (.5 * (p[i - 3, k] + p[i + 3, k]) - p[i, k]) * bend; p[i, k] += e * .5 * (inv[i] > 0); p[i - 3, k] -= e * .25 * (inv[i - 3] > 0); p[i + 3, k] -= e * .25 * (inv[i + 3] > 0)
            for q_ in range(c):
                i, j = seen[q_, 0], seen[q_, 1]; w = inv[i] + inv[j]
                if w == 0: continue
                a, b, d = p[i, 0] - p[j, 0], p[i, 1] - p[j, 1], p[i, 2] - p[j, 2]; l2 = a * a + b * b + d * d
                if l2 < 4.:
                    l = math.sqrt(l2) + 1e-9; q = (2. - l) / l / w * .9
                    p[i, 0] += a * q * inv[i]; p[i, 1] += b * q * inv[i]; p[i, 2] += d * q * inv[i]; p[j, 0] -= a * q * inv[j]; p[j, 1] -= b * q * inv[j]; p[j, 2] -= d * q * inv[j]
                    # friction: strands that press on each other are kept from sliding, up to mu times the pressure
                    a /= l; b /= l; d /= l; e = (p[i, 0] - x[i, 0]) - (p[j, 0] - x[j, 0]); g = (p[i, 1] - x[i, 1]) - (p[j, 1] - x[j, 1]); h = (p[i, 2] - x[i, 2]) - (p[j, 2] - x[j, 2]); o = e * a + g * b + h * d; e -= o * a; g -= o * b; h -= o * d; m = math.sqrt(e * e + g * g + h * h)
                    if m > 1e-9:
                        q = min(mu * (2. - l) / m, 1.) / w; p[i, 0] -= e * q * inv[i]; p[i, 1] -= g * q * inv[i]; p[i, 2] -= h * q * inv[i]; p[j, 0] += e * q * inv[j]; p[j, 1] += g * q * inv[j]; p[j, 2] += h * q * inv[j]
            for i in range(n):
                f = shoe(p[i, 0], p[i, 1]) if floor[1] > 0. else floor[0]
                if p[i, 2] < f + 1. and inv[i] > 0: p[i, 2] = f + 1.
        for i in range(n):
            for k in range(3): v[i, k] = (p[i, k] - x[i, k]) / dt; x[i, k] = p[i, k]
    return c
class Rope:
    def __init__(s, paths, bend=.25, floor=(-1e3, 0., 1.), grav=0., damp=.90, mu=.5):
        P = [resample(p) for p in paths]; s.x = np.concatenate(P).astype('f8'); s.rope = np.concatenate([[i] * len(p) for i, p in enumerate(P)]).astype('i4'); s.n = [len(p) for p in P]; s.at = np.cumsum([0] + s.n); s.v = np.zeros_like(s.x); s.inv = np.ones(len(s.x)); s.pull = np.zeros_like(s.x)
        s.mu = mu; s.bend, s.floor, s.grav, s.damp = bend, np.array(floor, 'f8'), grav, damp; s.seen = np.zeros((60000, 2), 'i4'); s.log = []
    def node(s, r, i): return s.at[r] + (i if i >= 0 else s.n[r] + i)
    def hold(s, r, *I): [s.inv.__setitem__(s.node(r, i), 0.) for i in I]
    def free(s): s.inv[:] = 1.
    def force(s, r, i, f, spread=1):
        for k in range(spread): s.pull[s.node(r, i + k)] = np.array(f, 'f8') / spread
    def run(s, frames, sub=6, each=None, keep=True, iters=14, dt=.12):
        for f in range(frames):
            if each: each(f)
            solve(s.x, s.v, s.inv, s.rope, s.pull, s.floor, sub, dt, s.damp, s.bend, s.grav, iters, s.seen, s.mu)
            if keep: s.log.append(s.x.astype('f4').copy())
    def save(s, name): OUT.mkdir(parents=True, exist_ok=True); np.savez_compressed(OUT / f'{name}.npz', x=np.array(s.log, 'f4'), n=np.array(s.n)); print(name, len(s.log), 'frames,', s.n, 'nodes', flush=True)

# ---------------------------------------------------------------- paths
def spline(P, m=24):
    P = np.array(P, 'f8'); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); t = np.linspace(0, 1, m, endpoint=False)[:, None]; out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + [P[-1:]])
def resample(P, ds=DS):
    """Evenly spaced points along a path."""
    P = np.asarray(P, 'f8'); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(int(round(s[-1] / ds)), 2); u = np.linspace(0, s[-1], n + 1); return np.stack([np.interp(u, s, P[:, k]) for k in range(3)], 1)
def helix(side, y, h, a=5., r=1.6, off=0., m=60):
    """One strand of a half knot whose middle is at height y: from the left (side 1) or from the right (side -1), three half turns, handedness h."""
    u = np.linspace(-1, 1, m); f = 1.5 * math.pi * (u + 1); q = r + off; x = u * a
    if side > 0: return np.stack([x, y - q * np.cos(f), h * q * np.sin(f)], 1)
    x = x[::-1]; f = f[::-1]; return np.stack([x, y + q * np.cos(f), -h * q * np.sin(f)], 1)
def two(h2, h1=1, gap=9., far=46., end=22.):
    """The reef knot (h2 = -h1) or the granny (h2 = h1), loose. The first rope comes from the left, the second from the right."""
    out = []
    for s in (1, -1): A = helix(s, 0, h1); B = helix(-s, gap, h2); out.append(spline([[-s * far, -1.6, 0], [-s * 26, -1.6, 0], [-s * 9, -1.6, 0]] + [list(p) for p in A[::6]] + [[s * 9.5, 2.2, 0], [s * 11, gap / 2, 0], [s * 9.5, gap - 2.2, 0]] + [list(p) for p in B[::6]] + [[-s * 9, gap + 1.8, 0], [-s * end, gap + 3, 0]]))
    return out
def bow(h2, h1=1, gap=9., wide=9., loop=40., tail=30.):
    """A shoelace bow, loose: the same two half knots, but the second is tied with both laces folded double."""
    out = []
    for s in (1, -1):
        A = helix(s, 0, h1); go, back = helix(-s, gap, h2, 7., 1.25, 2.2), helix(-s, gap, h2, 7., 1.25)[::-1]
        out.append(spline([[-s * 40, -1.6, 0.], [-s * 24, -1.6, 0.], [-s * 10, -1.6, 0.]] + [list(p) for p in A[::6]] + [[s * 10, 2., 0], [s * 13, gap / 2, 0], [s * 11, gap - 3.6, 0]] + [list(p) for p in go[::6]]
            + [[-s * 12, gap + 4.5, 0], [-s * (loop * .7), gap + 9., 0], [-s * loop, gap + 5., 0], [-s * loop, gap - 1., 0], [-s * (loop * .6), gap - 2.4, 0], [-s * 11, gap + .2, 0]] + [list(p) for p in back[::6]] + [[s * 11, gap - .6, 1.5], [s * 17, gap - 3., 1.5], [s * (17 + tail * .5), gap - 12., 0], [s * (17 + tail * .62), gap - 26., 0]]))
    return out

# ---------------------------------------------------------------- what is done with them
def pulled(name, h2):
    r = Rope(two(h2), mu=.0, bend=.012); r.run(16)
    def each(f):
        r.mu = .02 if f < 90 else .7; r.bend = .012 if f < 90 else .05; q = min(f / 60, 1) * 16.; [r.force(k, 0, (-g * q, 0, 0)) for k, g in ((0, 1), (1, -1))]; e = 15. * min(f / 50, 1) * (f < 90) + 2. * (f >= 90) * max(1 - (f - 90) / 60, 0); [r.force(k, -1, (-g * e, 0, 0)) for k, g in ((0, 1), (1, -1))]
    r.run(244, each=each, sub=12); r.save(name)
def tied(name, h2, turn=0.):
    """The bow is pulled tight on the shoe, from the loops and from the eyelets, and then let go. A granny comes to rest along the foot."""
    r = Rope(bow(h2), floor=(-3.2, 1., 1.), mu=.02, bend=.012); tip = [int(np.argmin(r.x[r.at[k]:r.at[k + 1], 0] * (1 if k == 0 else -1) + 1e3 * (np.arange(r.n[k]) < 80))) for k in (0, 1)]; r.tip = tip
    def each(f):
        r.mu = .02 if f < 130 else .6; q = min(f / 40, 1); a = turn * min(max(f - 70, 0) / 70, 1.)
        for k, s in ((0, -1), (1, 1)): r.force(k, 0, (s * q * 12, 0, 0)); r.force(k, tip[k] - 2, (s * q * 13 * math.cos(a), s * q * 13 * math.sin(a), .1), 5); r.force(k, -1, (-s * q * 7. * math.cos(a * .6), -q * 5. - s * 5. * math.sin(a * .6), -.5))
    r.run(200, each=each, sub=14); r.grav = .5
    def open_(g):
        for k in (0, 1):      # the two sides of a loop are drawn apart, as fingers do
            for q in (13, 20):
                i, j = r.node(k, tip[k] - q), r.node(k, tip[k] + q); d = r.x[i, :2] - r.x[j, :2]; m = r.x[r.node(k, tip[k]), :2] - .5 * (r.x[i, :2] + r.x[j, :2]); n = np.array([-m[1], m[0]]) / (np.linalg.norm(m) + 1e-9); n *= 1. if n @ d >= 0 else -1.; r.pull[i, :2] = n * g; r.pull[j, :2] = -n * g
    def rest(f):
        r.bend = .012 + .30 * min(f / 40, 1); r.mu = .8; [(r.force(k, 0, (s * 9, 0, 0)), r.force(k, tip[k] - 2, (0, 0, 0), 5), r.force(k, -1, (0, 0, 0))) for k, s in ((0, -1), (1, 1))]; open_(16. * min(f / 25, 1) * max(1 - max(f - 80, 0) / 50, .25))
    r.run(150, each=rest); r.save(name); return r
def untied():
    """The walk: every landing shakes the granny bow, every swing pulls at its loose ends, and in the end they pull it open."""
    r = tied('badbow', 1, -1.62); r.log = []; r.pull[:] = 0; T = 26; base = r.x[[r.node(k, -1) for k in (0, 1)]].copy()
    def each(f):
        w = (f % T) / T; r.damp = .90 if f < 4 * T else .965; step = f // T; late = max(step - 4, 0); r.bend = max(.6 - .1 * step, .1); r.mu = max(.6 - .12 * step, .0); r.grav = .5 - 1.3 * math.exp(-((w - .08) / .06) ** 2); g = max(math.sin(2 * math.pi * (w - .25)), 0.) * (2. + 5. * step + 55. * late) + 25. * (late > 1)
        for k, s in ((0, -1), (1, 1)): r.force(k, 0, (s * (6 + 14 * (late > 0)), 0, 0)); r.force(k, -8, (-s * g * .95, -g * .10, 0), 8)
    r.run(T * 9, each=each, sub=8); r.save('untie')
def bowline():
    k = 1.55; S = lambda x, y, z: [x * k, y * k, z * 1.1]
    P = [[0, 78, 0], [0, 40, 0], S(.6, 13, 0), S(2, 7.5, 0), S(5.2, 2.5, 0), S(2.5, -3.2, 0), S(-3, -2.5, 0), S(-4.8, 2.2, .4), S(-2.6, 6.4, 1.8), S(1.5, 7.2, 2.6), S(6.5, 5, 2), S(9.5, -2, .5), [19, -22, 0], [11, -42, 0], [-6, -44, 0], [-17, -27, 0], [-9, -11, -1.6], S(-1.6, -3.6, -2.4), S(-1.5, .5, 0), S(-2.3, 4.5, 3.2), S(-3.4, 8.5, 2.4), S(-2.8, 12, 0), S(0, 13.6, -2.4), S(3, 12.2, -.6), S(3.4, 8.8, 3.), S(2.3, 5., 5.), S(1.6, .8, 1.), S(1.8, -3.6, -2.6), S(2.6, -8, -1.4), [6, -20, 0], [8, -27, 0]]
    r = Rope([spline(P)], mu=.02, bend=.015); r.path = r.x.copy(); low = int(np.argmin(r.x[:, 1])); n = len(r.x)
    np.save(OUT / 'bowline-path.npy', r.path)
    def each(f):
        q = min(f / 50, 1); r.mu = .03 if f < 110 else .7; r.force(0, 0, (0, 15 * q, 0)); r.force(0, low - 14, (-4 * q, -9 * q, 0), 4); r.force(0, low + 10, (4 * q, -9 * q, 0), 4); r.force(0, -1, (3 * q * (f < 130), -9 * q * (f < 130), 0))
    r.run(190, each=each, sub=12); r.save('bowline')
def truck():
    """A loop in the middle of the rope, the end round a hook and back through the loop. The neck of the loop is held, as a real one holds itself."""
    u = np.linspace(0, 3 * math.pi, 40); neck = np.stack([-14 + 5.2 * u / u[-1], 3.3 * np.sin(u), 3.3 * np.cos(u)], 1); hook = [(42 + 5.6 * math.sin(a), -5.6 * math.cos(a), 0) for a in np.linspace(0, math.pi, 9)]
    P = [[-78, 0, 0], [-40, 0, 1.5], [-20, -1, 3.0]] + neck[::4].tolist() + [[-7.6, -3.6, -2.2], [-12, -2.6, -.6], [-15.5, -.9, .4], [-12, 1.1, .1], [-4, 2.2, 0], [4, 5.2, 0], [9.5, 1.5, 0], [6, -3.6, 0], [-3, -1.6, 0], [-14, -1.1, 0], [-20, -2.6, -1.6], [-19, -6.8, -1.6], [-10, -8.4, -1.], [10, -7.2, -.4]] + [list(h) for h in hook] + [[26, 6.4, .8], [14, 4.6, 2.6], [6.4, 1.8, 2.6], [3.2, .4, 0], [4.6, -1.4, -2.8], [14, -13, -2.4], [30, -24, 0], [52, -36, 0]]
    p = resample(spline(P)); OUT.mkdir(parents=True, exist_ok=True); r = Rope([p], mu=.05, bend=.10); [r.inv.__setitem__(i, 0.) for i, p in enumerate(r.x) if p[0] > 24 or p[0] < -24 or (abs(p[0]) < 3 and abs(p[1]) < 6)]; r.run(26, keep=False); np.savez_compressed(OUT / 'truck.npz', x=np.array([r.x], 'f4'), n=np.array(r.n)); print('truck', r.n)
def half(name, h):
    """The beginning of a bow: one half knot on the shoe, its ends pulled apart."""
    P = []
    for s in (1, -1): A = helix(s, 2., h, 6., 1.8); P.append(spline([[-s * 40, .4, 0.], [-s * 24, .4, 0.], [-s * 11, .4, 0.]] + [list(p) for p in A[::6]] + [[s * 12, 4.6, .5], [s * 24, 3., 0], [s * 38, -6., 0], [s * 46, -14., 0]]))
    r = Rope(P, floor=(-3.2, 1., 1.), mu=.02, bend=.03); r.run(6)
    def each(f): q = min(f / 40, 1); r.grav = .3; r.mu = .02 if f < 70 else .7; [(r.force(k, 0, (-s * 12 * q, 0, 0)), r.force(k, -1, (s * 9 * q * (f < 90), -2 * q, 0))) for k, s in ((0, 1), (1, -1))]
    r.run(134, each=each, sub=10); r.save(name)
def slip():
    """What a reef knot can do between two ropes: one end is tugged, the knot rolls over, and both ropes are free."""
    r = Rope(two(-1), mu=.0, bend=.012); r.run(16, keep=False)
    def each(f): r.mu = .02 if f < 90 else .7; q = min(f / 60, 1) * 16.; [r.force(k, 0, (-g * q, 0, 0)) for k, g in ((0, 1), (1, -1))]; e = 15. * (f < 90); [r.force(k, -1, (-g * e, 0, 0)) for k, g in ((0, 1), (1, -1))]
    r.run(150, each=each, sub=12, keep=False)
    def tug(f): r.mu = max(.5 - f / 50, 0.); r.damp = .95; r.force(0, -1, (0, 0, 0)); r.force(1, -1, (-60 * min(f / 40, 1) * (f < 90), 25 * (f < 60), 0)); [r.force(k, 0, (-g * (18 + 60 * (f > 60)), 0, 0)) for k, g in ((0, 1), (1, -1))]
    r.run(190, each=tug, sub=10); r.save('slip')
JOBS = dict(left=lambda: half('left', 1), right=lambda: half('right', -1), slip=slip, reef=lambda: pulled('reef', -1), granny=lambda: pulled('granny', 1), goodbow=lambda: tied('goodbow', -1), badbow=untied, bowline=bowline, truck=truck)
def look(names):
    from PIL import Image, ImageDraw
    rows = []
    for nm in names:
        d = np.load(OUT / f'{nm}.npz'); X, n = d['x'], d['n']; at = np.cumsum([0, *n]); im = Image.new('RGB', (1800, 460), 'white'); c = ImageDraw.Draw(im)
        for k, f in enumerate(np.linspace(0, len(X) - 1, 4).astype(int)):
            x = X[f]; ids = np.concatenate([np.full(m, i) for i, m in enumerate(n)]); S = 5.2
            for i in np.argsort(x[:, 2]): px, py = 225 + k * 450 + x[i, 0] * S, 230 - (x[i, 1] - 4) * S; z = int(np.clip(x[i, 2] * 9, -60, 60)); q = (215 + z // 2, 90 + z, 70 + z) if ids[i] == 0 else (60 + z, 90 + z, 160 + z); c.ellipse((px - S, py - S, px + S, py + S), fill=q, outline=(30, 30, 40) if i % 2 else None)
            c.text((10 + k * 450, 6), f'{nm} {f}', fill='black')
        rows.append(im)
    s = Image.new('RGB', (1800, 460 * len(rows))); [s.paste(r, (0, 460 * i)) for i, r in enumerate(rows)]; s.save(HERE / 'build/check/rope.png')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['look']: look(a[1:])
    else: [JOBS[k]() for k in a or JOBS]

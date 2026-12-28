"""The hills: heights, patches of felt, seams, the path and the trees, worked out once for every landscape and kept in build/land.

Metres; y runs ahead along the path, x to the right, and the walker is 1.7 m tall. python land.py [name ...] works them out again.
"""
import math, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent; D = HERE / 'build/land'
rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'f4') / 255
GREENS = [rgb(x) for x in ('7d8f55', '8f9d62', '6b7f4f', '9aa56d', '5d744f', '84966a', 'a8a976')]; EARTH = [rgb(x) for x in ('bfa568', 'a98d5c', 'c8b583')]; FAR = [rgb(x) for x in ('6f9383', '83a595', '5f8579', '95b3a0')]
CHALK, THREAD, SEA = rgb('efe6d2'), rgb('f2ead8'), [rgb(x) for x in ('5f8ea6', '6f9db2', '527f99')]
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def path(y):
    """Where the path runs, for any distance ahead."""
    return 3.4 * np.sin(y * .105 + .4) + 1.6 * np.sin(y * .043 + 2.)
CREST = [44., 92., 138., 184., 230.]                               # the tops along the way: from in front, each one looks like the last
def smax(a, b, k): h = np.clip(k - np.abs(a - b), 0, None) / k; return np.maximum(a, b) + h * h * k * .25
def ridges(X, Y, R, x0s, seed, wide=17.):
    """Hills one behind the other: (distance ahead, height, width)."""
    G = np.random.default_rng(seed); H = np.full(X.shape, -1.5, 'f4')
    for i, (yc, a, w) in enumerate(R):
        p = G.uniform(0, 6.3, 3); c = yc + 3.2 * np.sin(X * .045 + p[0]) * ss(4, 26, np.abs(X)); amp = a * (.70 + .30 * np.exp(-((X - x0s[i]) / (wide * 1.3)) ** 2) + .16 * np.sin(X * .06 + p[1]) * ss(8, 30, np.abs(X - x0s[i])) + .10 * np.sin(X * .13 + p[2]) * ss(8, 30, np.abs(X - x0s[i])))
        u = (Y - c) / w; H = smax(H, amp * np.exp(-np.abs(u) ** 2.3 * .9) - 1.5, 3.)
    return H
def make(name):
    o = LANDS[name]; x0, x1, y0, y1 = o['box']; res = o.get('res', 16); nx, ny = int((x1 - x0) * res), int((y1 - y0) * res); x = x0 + (np.arange(nx) + .5) / res; y = y0 + (np.arange(ny) + .5) / res; X, Y = np.meshgrid(x.astype('f4'), y.astype('f4')); R = np.random.default_rng(o.get('seed', 3))
    H = o['height'](X, Y).astype('f4')
    # patches of felt, sewn together
    cell = o.get('cell', 9.); n = int((x1 - x0 + 40) * (y1 - y0 + 40) / cell ** 2); P = np.stack([R.uniform(x0 - 20, x1 + 20, n), R.uniform(y0 - 20, y1 + 20, n)], 1)
    for _ in range(3):                                              # move the middles apart, so that no patch gets too small
        d, j = cKDTree(P).query(P, 2); v = P - P[j[:, 1]]; P += v / d[:, 1:] * np.clip(cell * .85 - d[:, 1:], 0, None) * .5
    nz = lambda s, q: gaussian_filter(q.normal(0, 1, (ny // 8 + 2, nx // 8 + 2)), s * res / 8); up = lambda a: zoom(a / a.std(), 8, order=1)[:ny, :nx].astype('f4')
    wx, wy = up(nz(5., R)) * .9, up(nz(5., R)) * .9; Q = np.stack([(X + wx).ravel(), (Y + wy).ravel()], 1); d, j = cKDTree(P).query(Q, 2, workers=4); a, b = P[j[:, 0]], P[j[:, 1]]; v = b - a; L = np.linalg.norm(v, axis=1); m = (a + b) / 2; seam = np.abs(((Q - m) * v).sum(1) / L).reshape(ny, nx).astype('f4'); along = (Q[:, 0] * -v[:, 1] + Q[:, 1] * v[:, 0]).reshape(ny, nx) / L.reshape(ny, nx)
    pal = o.get('colours', lambda px, py, r: GREENS[r.integers(len(GREENS))] if r.random() > .16 else EARTH[r.integers(len(EARTH))]); C = np.array([pal(px, py, R) * R.uniform(.94, 1.06) for px, py in P], 'f4'); A = C[j[:, 0]].reshape(ny, nx, 3)
    H = H + .30 * ss(0, 1.3, seam) * o.get('puff', 1.); st = ((along / .95) % 1 < .55) & (seam < .105); H = H + .07 * st; A[st] = THREAD
    if o.get('path', True):
        px = path(y)[:, None]; sl = np.gradient(path(y), y)[:, None]; e = np.abs(X - px) / np.sqrt(1 + sl ** 2); s = np.cumsum(np.sqrt(1 + sl ** 2), 0) / res; on = e < .62; keep = (Y > o.get('from', -99)) & (Y < o.get('to', 9e9)); on &= keep; flat = gaussian_filter(H, 5); k = (1 - ss(.5, 1.3, e)) * keep; H = H * (1 - k) + flat * k + .10 * (1 - ss(.56, .64, e)) * keep
        A[on] = CHALK * (1 - .05 * (np.sin(s * 2.1) > .4))[:, 0][np.nonzero(on)[0], None]; st = on & (np.abs(e - .47) < .045) & ((s / .5) % 1 < .55); A[st] = rgb('b79f6e')
    if 'after' in o: H, A = o['after'](X, Y, H, A)
    # trees: every point knows the nearest one
    T = np.array(o['trees'](R, H, x0, y0, res) if 'trees' in o else [(9e3, 9e3, 0, 0)], 'f4').reshape(-1, 4); T = T[~(o['clear'](T[:, 0], T[:, 1]))] if 'clear' in o else T; q = 4; tx = x0 + (np.arange(int((x1 - x0) * q)) + .5) / q; ty = y0 + (np.arange(int((y1 - y0) * q)) + .5) / q; TX, TY = np.meshgrid(tx, ty); i = cKDTree(T[:, :2]).query(np.stack([TX.ravel(), TY.ravel()], 1))[1]; N = T[i].reshape(len(ty), len(tx), 4)
    D.mkdir(parents=True, exist_ok=True); np.savez(D / f'{name}.npz', H=H.astype('f4'), A=(np.clip(A, 0, 1) * 255).astype('u1'), N=N, box=np.array(o['box'], 'f4'), T=T); print(name, H.shape, f'{H.min():.1f} to {H.max():.1f} m, {len(T)} trees', flush=True)
@lru_cache(3)
def load(name):
    f = D / f'{name}.npz'
    if not f.exists(): make(name)
    with np.load(f) as z: return {k: z[k] for k in z.files}
def ground(name, x, y):
    L = load(name); x0, x1, y0, y1 = L['box']; h, w = L['H'].shape; return float(map_coordinates(L['H'], [[(y - y0) / (y1 - y0) * h - .5], [(x - x0) / (x1 - x0) * w - .5]], order=1, mode='nearest')[0])
def woods(n, clear=5., lo=1.6, hi=3.4, box=None, avoid=lambda x, y: False, seed=0):
    def f(R, H, x0, y0, res):
        out = []; h, w = H.shape; a, b, c, d = box or (x0 + 1, x0 + w / res - 1, y0 + 1, y0 + h / res - 1)
        while len(out) < n:
            gx, gy = R.uniform(a, b), R.uniform(c, d)
            for _ in range(R.integers(1, 6)):
                x, y = gx + R.normal(0, 2.4), gy + R.normal(0, 2.4)
                if not (a < x < b and c < y < d) or abs(x - path(y)) < clear or avoid(x, y) or any((x - u) ** 2 + (y - v) ** 2 < 5.5 for u, v, *_ in out): continue
                s = R.uniform(lo, hi); out.append((x, y, s, R.integers(0, 2) + R.uniform(0, .9)))
        return out
    return f
def way(X, Y): return ridges(X, Y, [(CREST[i], (14.5, 16., 17., 18., 19.)[i], (19., 20., 20., 20., 20.)[i]) for i in range(5)] + [(274., 15., 20.), (-30., 9., 15.)], [path(np.array(c)) for c in CREST] + [0, 0], 4)
def board(X, Y): return 21. * ss(4, 40, Y) - 1.0 * (X / 26) ** 2 * ss(4, 40, Y) - 9 * ss(42, 60, Y)
EIGHT = [(16. + 19. * i, 6.0 + 3.1 * i, 9.5) for i in range(8)]
def eight(X, Y): return ridges(X, Y, EIGHT, [((-1) ** i) * (4. + i) for i in range(8)], 9, 14.)
def harbour(X, Y): return -1.2 + 3.2 * ss(1., .70, np.sqrt((X / 23) ** 2 + ((Y - 30) / 13) ** 2)) + 13 * np.exp(-((Y - 78 - 5 * np.sin(X * .05)) / 13) ** 2) * (1 + .25 * np.sin(X * .11 + 1)) + 5 * ss(-2, -14, Y)
def port(px, py, r): h = float(harbour(np.array(px), np.array(py))); return SEA[r.integers(3)] if h < -.6 else rgb('d9cdb0') if 14 < py < 46 else GREENS[r.integers(7)]
def by_hill(px, py, r): k = min(range(8), key=lambda i: abs(EIGHT[i][0] - py)); c = ('a3a767', '87965c', '6c8354', '53745a', '4f7168', '587882', '6d8398', '8c98b0')[k]; return rgb(c) * r.uniform(.90, 1.10)
TEA = (float(path(np.array(CREST[4] + 2.))) - 2.5, CREST[4] + 2.)
def table(X, Y, H, A):
    """A level place at the last top, where the tea is."""
    d = np.hypot(X - TEA[0], Y - TEA[1]); z = float(H[d < 1.5].mean()); k = 1 - ss(2.3, 4.6, d); return H * (1 - k) + z * k, A
def shore(X, Y, H, A): h = harbour(X, Y); q = (h > -.55) & (Y < 50) & (Y > 5); m = q & (A[..., 2] > A[..., 0]); A[m] = rgb('d2c4a4'); q = (h < -.55); m = q & (A[..., 2] < A[..., 0]); A[m] = SEA[0]; return H, A
LANDS = dict(
    way=dict(box=(-64, 64, -44, 284), height=way, trees=woods(190, avoid=lambda x, y: math.hypot(x - TEA[0], y - TEA[1]) < 9), seed=3, after=table, clear=lambda x, y: (np.abs(y - 103) < 7) & (np.abs(x - path(y)) < 11)),
    board=dict(box=(-40, 40, -12, 68), height=board, trees=woods(16, avoid=lambda x, y: abs(x) < 24 and y > 6), path=False, seed=8, cell=8., res=20),
    eight=dict(box=(-80, 80, -14, 178), height=eight, trees=woods(120, clear=3.), seed=5, colours=by_hill, path=False, res=12),
    harbour=dict(box=(-70, 70, -20, 110), height=harbour, trees=woods(40, avoid=lambda x, y: y < 66), seed=6, colours=port, after=shore, path=False, res=14, cell=8.))
if __name__ == '__main__': [make(n) for n in sys.argv[1:] or LANDS]

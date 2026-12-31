"""The things on the desk that aren't paper: clay tablets with their signs pressed in, cartons, a pencil and a pair of scissors."""
import math
from pathlib import Path
import numpy as np
from art import TABLETS
HERE = Path(__file__).resolve().parent; TAU = 2 * math.pi
def sheet(nu, nv, wrap=False): i, j = np.meshgrid(np.arange(nu - (0 if wrap else 1)), np.arange(nv - 1), indexing='ij'); a = i * nv + j; b = ((i + 1) % nu) * nv + j; return np.concatenate([np.stack([a, b, b + 1], -1).reshape(-1, 3), np.stack([a, b + 1, a + 1], -1).reshape(-1, 3)]).astype('i4')
def normals(v, t):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; f = np.cross(b - a, c - a); n = np.zeros_like(v); [np.add.at(n, t[:, i], f) for i in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def join(*X):
    V, F, k = [], [], 0
    for v, f in X: V.append(v); F.append(f + k); k += len(v)
    return np.concatenate(V), np.concatenate(F)
def box(p, s):
    """A box with flat faces: its corner and its size."""
    V, F = [], []
    for ax in range(3):
        for sd in (0, 1): u, w = (ax + 1) % 3, (ax + 2) % 3; q = np.zeros((4, 3)); q[:, ax] = sd; q[:, u] = [0, 1, 0, 1]; q[:, w] = [0, 0, 1, 1]; V.append(q * s + p); F.append((np.array([[0, 1, 3], [0, 3, 2]]) if sd else np.array([[0, 3, 1], [0, 2, 3]])) + 4 * len(F))
    return np.concatenate(V), np.concatenate(F)
def tube(P, r, n=20, close=False):
    P = np.asarray(P, 'f8'); r = np.broadcast_to(r, len(P)); T = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]); a = np.linspace(0, TAU, n, False); rows = []
    for p, t, q in zip(P, T, r): u = np.cross(up, t); u /= max(np.linalg.norm(u), 1e-9); w = np.cross(t, u); rows.append(p + q * (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)))
    v = np.stack(rows); m = len(P); i, j = np.meshgrid(np.arange(m - (0 if close else 1)), np.arange(n), indexing='ij'); A = i * n + j; B = (i + 1) % m * n + j; C = (i + 1) % m * n + (j + 1) % n; D = i * n + (j + 1) % n; return v.reshape(-1, 3), np.concatenate([np.stack([A, C, B], -1).reshape(-1, 3), np.stack([A, D, C], -1).reshape(-1, 3)])
def tablet(k):
    from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
    z = np.load(HERE / f'build/clay-{k}.npz'); sh, cut = z['shape'][::-1], z['cut'][::-1]; h, w = sh.shape; L = 17.; px = L / w; d = distance_transform_edt(sh > .5) * px; R = 1.15; dome = np.where(sh > .5, R * np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) + .25 * np.clip(d / 3., 0, 1), 0); g = np.random.default_rng(3); dome += (gaussian_filter(g.normal(0, 1, dome.shape), 26) * 1.3 + gaussian_filter(g.normal(0, 1, dome.shape), 9) * .16) * np.clip(d / .8, 0, 1); cut = gaussian_filter(cut, 2.6)
    nx, ny = 260, 110; cosy = lambda n: .5 - .5 * np.cos(np.linspace(0, math.pi, n)); on = sh > .5; rows = np.flatnonzero(on.any(1)); y0, y1 = rows[0], rows[-1]; ys = y0 + (y1 - y0) * cosy(ny); lo = np.array([np.flatnonzero(on[int(round(y))])[0] for y in ys]); hi = np.array([np.flatnonzero(on[int(round(y))])[-1] for y in ys])
    X = lo[None] + (hi - lo)[None] * cosy(nx)[:, None]; Y = np.repeat(ys[None], nx, 0); Z = map_coordinates(gaussian_filter(dome, 2), [Y, X], order=1); Z[[0, -1]] = 0; Z[:, [0, -1]] = 0; v = np.stack([(X / w - .5) * L, (Y / h - .5) * L * h / w, Z - .02], -1).reshape(-1, 3); t = sheet(nx, ny); n = normals(v, t); return dict(v=v, t=t, n=n, q=np.stack([X / w, Y / h, np.ones_like(X)], -1).reshape(-1, 3), map=(np.stack([sh, cut], -1) * 255).astype('u1'))
def solid(X, q=None): v, t = X; v = np.asarray(v, 'f8'); return dict(v=v, t=t, n=normals(v, t), q=np.zeros_like(v) if q is None else q)
BOX = (29., 9.6, 7.4)                                                             # a carton for ten packets, a little wider than a slip
def make():
    O = {k: tablet(k) for k in TABLETS}; L, D, T = BOX; w = .22; X = [box((-L / 2, -D / 2, 0), (L, w, T)), box((-L / 2, D / 2 - w, 0), (L, w, T)), box((-L / 2, -D / 2, 0), (w, D, T)), box((L / 2 - w, -D / 2, 0), (w, D, T)), box((-L / 2, -D / 2, 0), (L, D, w))]; v, t = join(*X); fc = v.reshape(-1, 4, 3); outer = np.any([np.all(np.abs(fc[..., a] - e) < 1e-6, 1) for a, e in ((0, -L / 2), (0, L / 2), (1, -D / 2), (1, D / 2))], 0); q = np.stack([np.clip((v[:, 0] + L / 2) / L, 0, 1), np.clip(v[:, 2] / T, 0, 1), np.repeat(outer, 4)], 1); O['carton'] = solid((v, t), q)
    a = np.linspace(0, TAU, 7); O['pencil'] = solid(tube([(0, 0, .38), (15.2, 0, .38)], .38, 6)); O['wood'] = solid(tube([(15.2, 0, .38), (17.0, 0, .38)], np.array([.37, .10]), 24)); O['lead'] = solid(tube([(17.0, 0, .38), (17.45, 0, .38)], np.array([.10, .01]), 12)); O['rubber'] = solid(join(tube([(-1.1, 0, .38), (0, 0, .38)], .36, 20), tube([(-1.12, 0, .38), (-1.1, 0, .38)], np.array([.001, .36]), 20)))
    for k, s in (('left', 1), ('right', -1)):                                     # one half of the scissors: a blade along +x and a ring for the finger
        blade = np.array([(-.6, .32), (.6, .42), (9.4, .06), (9.5, -.03), (.4, -.40), (-.6, -.34)]) * (1, s); n = len(blade); top = np.c_[blade, np.full(n, .42 + .10 * s)]; low = np.c_[blade, np.full(n, .28 + .10 * s)]; f = [[0, i, i + 1] for i in range(1, n - 1)]; v = np.concatenate([top, low]); F = f + [[a + n, c + n, b + n] for a, b, c in f] + [q for i in range(n) for q in ([i, i + n, (i + 1) % n], [(i + 1) % n, i + n, (i + 1) % n + n])]; F = np.array(F); F = F if s > 0 else F[:, ::-1]; e = np.concatenate([v[F[:, i]] for i in range(3)]); m = len(F); O[f'blade.{k}'] = solid((e, np.arange(3 * m).reshape(3, m).T)); a = np.linspace(0, TAU, 48, False); O[f'ring.{k}'] = solid(join(tube(np.stack([-5.4 + 1.75 * np.cos(a), -s * 1.75 + 1.35 * np.sin(a), 0 * a + .42], 1), .33, 16, True), tube([(-3.9, -s * 1.1, .42), (-2.2, -s * .35, .42), (0, 0, .42)], np.array([.34, .34, .30]), 16)))
    return O

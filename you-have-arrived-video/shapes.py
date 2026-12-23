"""Modelling. A mesh is a dict: P positions, N normals, C colours (0..1), I line id, K material, F triangles, R rest position.
The renderer inks a line wherever two neighbouring ids differ, so an id is a drawing decision, not only a name."""
import numpy as np, hashlib, pathlib
from scipy.interpolate import PchipInterpolator

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / 'build/mesh'
MATTE, GLOSS, GLOW, FLOOR, FACE, SKY, CLOTH, SCREEN = range(8)


def rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], 'f4') / 255


def col(c): return rgb(c) if isinstance(c, str) else np.asarray(c, 'f4')


def mesh(P, N, F, c='#ffffff', id=1., k=MATTE, R=None):
    P = np.asarray(P, 'f4'); n = len(P); c = col(c)
    return dict(P=P, N=np.asarray(N, 'f4'), F=np.asarray(F, 'i4').reshape(-1, 3), C=np.broadcast_to(c, (n, 3)).astype('f4').copy(),
                I=np.full(n, id, 'f4') if np.isscalar(id) else np.asarray(id, 'f4'), K=np.full(n, k, 'f4'), R=P.copy() if R is None else R)


def merge(*ms):
    ms = [m for x in ms for m in (x if isinstance(x, (list, tuple)) else [x])]; o = np.cumsum([0] + [len(m['P']) for m in ms])
    return {k: np.concatenate([m[k] + (o[i] if k == 'F' else 0) for i, m in enumerate(ms)]) for k in ('P', 'N', 'C', 'I', 'K', 'F', 'R')}


# ---------- matrices ----------
def tr(x=0, y=0, z=0): M = np.eye(4, dtype='f8'); M[:3, 3] = x, y, z; return M
def sc(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.]).astype('f8')


def rot(axis, a):
    c, s = np.cos(a), np.sin(a); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]
    M[i, i] = c; M[i, j] = -s; M[j, i] = s; M[j, j] = c; return M


def euler(ry=0, rx=0, rz=0): return rot('y', ry) @ rot('x', rx) @ rot('z', rz)


def frame(o, y, x=None):
    """A matrix whose y axis points along y and whose x axis is as close to x as it can be."""
    y = np.asarray(y, 'f8'); y = y / (np.linalg.norm(y) + 1e-9); x = np.asarray([1., 0, 0] if x is None else x, 'f8')
    x = x - y * (x @ y)
    if np.linalg.norm(x) < 1e-4: x = np.array([0, 0, 1.]) - y * y[2]
    x /= np.linalg.norm(x) + 1e-9; M = np.eye(4); M[:3, 0] = x; M[:3, 1] = y; M[:3, 2] = np.cross(x, y); M[:3, 3] = o; return M


def move(m, M):
    M = np.asarray(M, 'f8'); m = dict(m); L = M[:3, :3]; m['P'] = (m['P'] @ L.T + M[:3, 3]).astype('f4')
    n = m['N'] @ np.linalg.inv(L); m['N'] = (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)).astype('f4')
    if np.linalg.det(L) < 0: m['F'] = m['F'][:, ::-1]
    m['R'] = (m['R'] @ L.T + M[:3, 3]).astype('f4'); return m


def paint(m, c=None, id=None, k=None):
    m = dict(m); n = len(m['P'])
    if c is not None: m['C'] = np.broadcast_to(col(c), (n, 3)).astype('f4').copy()
    if id is not None: m['I'] = np.full(n, id, 'f4')
    if k is not None: m['K'] = np.full(n, k, 'f4')
    return m


# ---------- solids ----------
def box(w, h, d, r=.0, c='#ffffff', id=1., k=MATTE, seg=3):
    """A box with its middle on the floor plane y=0..h, with rounded edges of radius r."""
    H = np.array([w, h, d]) / 2; r = min(r, H.min() * .999); P, N, F = [], [], []; o = 0
    for ax in range(3):
        for s in (-1, 1):
            a, b = (ax + 1) % 3, (ax + 2) % 3
            if r > 0:
                q = r * np.tan(np.linspace(-np.pi / 4, 0, seg + 1)); ga = np.r_[-H[a] + r + q, H[a] - r - q[::-1]]; gb = np.r_[-H[b] + r + q, H[b] - r - q[::-1]]
            else: ga, gb = np.array([-H[a], H[a]]), np.array([-H[b], H[b]])
            A, B = np.meshgrid(ga, gb, indexing='ij'); p = np.zeros((A.size, 3)); p[:, a] = A.ravel(); p[:, b] = B.ravel(); p[:, ax] = s * H[ax]
            if r > 0:
                c0 = np.clip(p, -H + r, H - r); n = p - c0; n /= np.linalg.norm(n, axis=1, keepdims=True); p = c0 + n * r
            else: n = np.zeros_like(p); n[:, ax] = s
            i = np.arange(A.size).reshape(A.shape); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
            f = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; F.append((f if s > 0 else f[:, ::-1]) + o); o += len(p); P.append(p); N.append(n)
    P = np.concatenate(P); P[:, 1] += h / 2; return mesh(P, np.concatenate(N), np.concatenate(F), c, id, k)


def lathe(prof, n=48, c='#ffffff', id=1., k=MATTE, crease=40, arc=2 * np.pi, start=0.):
    """Turns a profile [(radius, y), ...] listed from bottom to top; corners sharper than `crease` degrees stay sharp."""
    p = np.array(prof, 'f8'); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    nn = np.stack([d[:, 1], -d[:, 0]], 1); rows = []
    for i in range(len(p)):
        a, b = nn[max(i - 1, 0)], nn[min(i, len(nn) - 1)]
        if a @ b < np.cos(np.radians(crease)): rows += [(p[i], a), (p[i], b)]
        else: m = a + b; rows.append((p[i], m / np.linalg.norm(m)))
    a = start + np.linspace(0, arc, n + 1); P, N = [], []
    for q, m in rows:
        P.append(np.stack([q[0] * np.sin(a), np.full(n + 1, q[1]), q[0] * np.cos(a)], 1)); N.append(np.stack([m[0] * np.sin(a), np.full(n + 1, m[1]), m[0] * np.cos(a)], 1))
    i = np.arange(len(rows) * (n + 1)).reshape(len(rows), n + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    return mesh(np.concatenate(P), np.concatenate(N), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], c, id, k)


def ball(r=1., c='#ffffff', id=1., k=MATTE, n=32, ry=None, rz=None):
    a = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1); m = lathe(np.stack([np.cos(a), np.sin(a)], 1), n, c, id, k, crease=180)
    m['N'] = m['P'].copy(); return move(m, sc(r, ry or r, rz or r))


def cyl(r, h, c='#ffffff', id=1., k=MATTE, n=40, b=.0, r2=None):
    r2 = r if r2 is None else r2
    p = [(0, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (0, h)] if b else [(0, 0), (r, 0), (r2, h), (0, h)]
    return lathe(p, n, c, id, k)


def tube(pts, r, n=12, c='#ffffff', id=1., k=MATTE, caps=True):
    p = np.array(pts, 'f8'); m = len(p); r = np.broadcast_to(r, m).astype('f8'); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    x = np.cross(T[0], [0, 0, 1.] if abs(T[0][2]) < .9 else [0, 1., 0]); x /= np.linalg.norm(x) + 1e-12; P, N = [], []; a = np.linspace(0, 2 * np.pi, n + 1)
    for i in range(m):
        x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x); y = np.cross(T[i], x); d = np.outer(np.cos(a), x) + np.outer(np.sin(a), y); P.append(p[i] + d * r[i]); N.append(d)
    i = np.arange(m * (n + 1)).reshape(m, n + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); out = [mesh(np.concatenate(P), np.concatenate(N), np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]], c, id, k)]
    if caps:
        for e in (0, m - 1): out.append(move(ball(r[e], c, id, k, n=12), tr(*p[e])))
    return merge(out)


def quad(w, h, c='#ffffff', id=1., k=MATTE, uv=True):
    """A flat card facing +z with its middle at the origin. Rest x, y run from 0 to 1, for a picture."""
    P = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]]); m = mesh(P, [[0, 0, 1]] * 4, [[0, 1, 2], [0, 2, 3]], c, id, k)
    if uv: m['R'] = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], 'f4')
    return m


def plate(poly, d, c='#ffffff', id=1., k=MATTE):
    """A flat shape cut from a sheet of thickness d. poly: points of a simple outline, anticlockwise, in x and y."""
    p = np.array(poly, 'f8'); n = len(p)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0: p = p[::-1]
    idx = list(range(n)); T = []
    while len(idx) > 3:
        for j in range(len(idx)):
            a, b, e = idx[j - 1], idx[j], idx[(j + 1) % len(idx)]; A, B, E = p[a], p[b], p[e]
            if (B[0] - A[0]) * (E[1] - A[1]) - (B[1] - A[1]) * (E[0] - A[0]) <= 1e-12: continue
            q = p[[i for i in idx if i not in (a, b, e)]]; s = lambda U, V: (V[0] - U[0]) * (q[:, 1] - U[1]) - (V[1] - U[1]) * (q[:, 0] - U[0])
            if len(q) and np.any((s(A, B) >= 0) & (s(B, E) >= 0) & (s(E, A) >= 0)): continue
            T.append((a, b, e)); idx.pop(j); break
        else: break
    T.append(tuple(idx[:3])); T = np.array(T); f = np.c_[p, np.full(n, d / 2)]; b = np.c_[p, np.full(n, -d / 2)]; q = np.roll(p, -1, 0); t = q - p; nn = np.c_[t[:, 1], -t[:, 0], np.zeros(n)]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
    S = np.stack([np.c_[p, np.full(n, -d / 2)], np.c_[q, np.full(n, -d / 2)], np.c_[q, np.full(n, d / 2)], np.c_[p, np.full(n, d / 2)]], 1).reshape(-1, 3); i = np.arange(n) * 4
    F = np.r_[T, T[:, ::-1] + n, np.stack([i, i + 1, i + 2], 1) + 2 * n, np.stack([i, i + 2, i + 3], 1) + 2 * n]
    return mesh(np.r_[f, b, S], np.r_[np.tile([0, 0, 1.], (n, 1)), np.tile([0, 0, -1.], (n, 1)), np.repeat(nn, 4, 0)], F, c, id, k)


# ---------- bodies on a curve: y runs from 0 to 1 along the spine, x and z are metres ----------
def loft(rows, n=56, m=44, c='#ffffff', id=1., k=MATTE, power=2., split=None, top=True, bottom=True):
    """rows: (t, half width, half depth, shift in z). split(angle, t) -> id offset, which draws a seam."""
    r = np.array([(*q, 0)[:4] for q in rows], 'f8'); t = np.linspace(r[0, 0], r[-1, 0], m); f = [PchipInterpolator(r[:, 0], r[:, i])(t) for i in (1, 2, 3)]
    if top: t = np.r_[t, t[-1] + 1e-4]; f = [np.r_[f[0], .0], np.r_[f[1], .0], np.r_[f[2], f[2][-1]]]
    if bottom: t = np.r_[t[0] - 1e-4, t]; f = [np.r_[0., f[0]], np.r_[0., f[1]], np.r_[f[2][0], f[2]]]
    a = np.linspace(0, 2 * np.pi, n + 1); ca, sa = np.cos(a), np.sin(a); e = 2 / power; X = np.sign(sa) * np.abs(sa) ** e; Z = np.sign(ca) * np.abs(ca) ** e
    P = np.stack([np.outer(f[0], X), np.repeat(t[:, None], n + 1, 1), np.outer(f[1], Z) + f[2][:, None]], -1); L = 1.
    du = np.gradient(P, axis=1); du[:, 0] = du[:, -1] = P[:, 1] - P[:, -2]; dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    i = np.arange(P.shape[0] * (n + 1)).reshape(P.shape[0], n + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    out = mesh(P.reshape(-1, 3), N.reshape(-1, 3), np.r_[q[:, [0, 1, 2]], q[:, [3, 0, 2]]], c, id, k)
    if split: out['I'] = out['I'] + split(np.tile(a, P.shape[0]), out['P'][:, 1]).astype('f4')
    return out


def on_body(rows, t, a, out=.0, power=2.):
    """The point, and the outward direction, of a loft's skin at height t and angle a (0 is the front)."""
    r = np.array([(*q, 0)[:4] for q in rows], 'f8'); w, d, z = [PchipInterpolator(r[:, 0], r[:, i])(t) for i in (1, 2, 3)]; e = 2 / power; s, c = np.sin(a), np.cos(a)
    p = np.array([w * np.sign(s) * abs(s) ** e, 0, d * np.sign(c) * abs(c) ** e + z]); n = np.array([s / w, 0, c / d]); n /= np.linalg.norm(n); q = p + n * out; return np.array([q[0], t, q[2]]), n


# ---------- distance fields ----------
class D:
    """A distance field that can be added (smooth union), subtracted and meshed."""
    def __init__(s, f): s.f = f
    def __call__(s, p): return s.f(p)
    def add(s, o, k=.02):
        def f(p): a, b = s(p), o(p); h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
        return D(f)
    def cut(s, o, k=.01):
        def f(p): a, b = s(p), -o(p); h = np.clip(.5 - .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
        return D(f)
    def keep(s, o, k=.01):
        def f(p): a, b = s(p), o(p); h = np.clip(.5 - .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)
        return D(f)


def ell(c, r, q=None):
    c, r = np.array(c, 'f8'), np.array(r if np.ndim(r) else [r] * 3, 'f8'); Q = None if q is None else euler(*q)[:3, :3]
    def f(p):
        v = p - c
        if Q is not None: v = v @ Q
        a = np.linalg.norm(v / r, axis=-1); b = np.linalg.norm(v / r ** 2, axis=-1) + 1e-9; return a * (a - 1) / b
    return D(f)


def cap(a, b, r, r2=None):
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); r2 = r if r2 is None else r2
    def f(p): v = p - a; d = b - a; h = np.clip((v @ d) / (d @ d), 0, 1); return np.linalg.norm(v - h[..., None] * d, axis=-1) - (r + (r2 - r) * h)
    return D(f)


def slab(c, h, r=.01, q=None):
    c, h = np.array(c, 'f8'), np.array(h, 'f8'); Q = None if q is None else euler(*q)[:3, :3]
    def f(p):
        v = p - c
        if Q is not None: v = v @ Q
        w = np.abs(v) - h + r; return np.linalg.norm(np.maximum(w, 0), axis=-1) + np.minimum(w.max(-1), 0) - r
    return D(f)


def solid(d, lo, hi, step=.006, c='#ffffff', id=1., k=MATTE, name=None, cut_id=None):
    """Meshes a distance field. cut_id(P) gives an id offset for each point, c may be a function of the points."""
    key = None
    if name:
        CACHE.mkdir(parents=True, exist_ok=True); key = CACHE / f'{name}-{step}.npz'
    if key and key.exists(): z = np.load(key); V, N, F = z['V'], z['N'], z['F']
    else:
        from skimage.measure import marching_cubes
        ax = [np.arange(a - step * 2, b + step * 3, step) for a, b in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); S = np.stack([d(x) for x in X])
        V, F, _, _ = marching_cubes(S, 0); V = V * step + [a[0] for a in ax]; e = 1e-4
        for _ in range(2):
            g = np.stack([(d(V + np.eye(3)[i] * e) - d(V - np.eye(3)[i] * e)) / (2 * e) for i in range(3)], -1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; V = V - g * np.clip(d(V), -step, step)[:, None]
        N = g; a, b, cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
        if np.mean(np.sum(np.cross(b - a, cc - a) * (N[F[:, 0]]), 1)) < 0: F = F[:, ::-1]
        if key: np.savez(key, V=V.astype('f4'), N=N.astype('f4'), F=F.astype('i4'))
    m = mesh(V, N, F, '#ffffff' if callable(c) else c, id, k)
    if callable(c): m['C'] = c(V).astype('f4')
    if cut_id is not None: m['I'] = m['I'] + cut_id(V).astype('f4')
    return m


def forget(prefix):
    for f in CACHE.glob(prefix + '*'): f.unlink()

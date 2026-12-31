"""Everything that stands in the room, as triangles: the cushion, the hands with their arms, the telephone, the box, the ruler."""
import math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; TAU = 2 * math.pi
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def normals(v, t):
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; f = np.cross(b - a, c - a); n = np.zeros_like(v); [np.add.at(n, t[:, i], f) for i in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def sheet(nu, nv, wrap=False):
    """The triangles of a net of nu by nv points."""
    i, j = np.meshgrid(np.arange(nu - (0 if wrap else 1)), np.arange(nv - 1), indexing='ij'); a = i * nv + j; b = ((i + 1) % nu) * nv + j; return np.concatenate([np.stack([a, b, b + 1], -1).reshape(-1, 3), np.stack([a, b + 1, a + 1], -1).reshape(-1, 3)]).astype('i4')
def join(*X):
    V, F, k = [], [], 0
    for v, f in X: V.append(v); F.append(f + k); k += len(v)
    return np.concatenate(V), np.concatenate(F)
def rbox(size, r=.6, n=5):
    """A box with round edges, standing on z = 0 in the middle of x and y."""
    s = np.asarray(size, 'f8') / 2; V, F = [], []; g = np.concatenate([np.linspace(-1, -.999, 1), np.linspace(-1, 1, 2 * n + 2)[1:-1], [1]]); k = 0; m = len(g)
    for ax in range(3):
        for sg in (-1, 1):
            a, b = np.meshgrid(np.arange(m), np.arange(m), indexing='ij'); p = np.zeros((m, m, 3)); u, w = (ax + 1) % 3, (ax + 2) % 3
            def edge(i, h): q = np.abs(i / (m - 1) * 2 - 1); z = np.sign(i / (m - 1) * 2 - 1); return z * (h - r + r * np.clip((q - .5) / .5, 0, 1)) if False else z * np.where(q > .34, h - r + r * (q - .34) / .66, (h - r) * q / .34)
            p[..., ax] = sg * s[ax]; p[..., u] = edge(a, s[u]); p[..., w] = edge(b, s[w]); c = np.clip(p, -(s - r), s - r); d = p - c; d = d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9); p = c + d * r
            f = sheet(m, m); V.append(p.reshape(-1, 3)); F.append((f if sg > 0 else f[:, ::-1]) + k); k += m * m
    v = np.concatenate(V); v[:, 2] += s[2]; return v, np.concatenate(F)

# ---------------------------------------------------------------- the cushion, 46 by 46 centimetres
CN = 73; CW, CH = 23., 8.2
def cushion(press=0., at=(0., 0.), puff=0.):
    """Two sheets of cloth joined at a seam. press is how deep a hand lies in it, in centimetres."""
    g = np.sin(np.linspace(-math.pi / 2, math.pi / 2, CN)); x, y = np.meshgrid(g, g, indexing='ij'); pin = 1 - .115 * (1 - np.abs(x) ** 2) * np.abs(y) ** 6 - .0; pin2 = 1 - .115 * (1 - np.abs(y) ** 2) * np.abs(x) ** 6; X, Y = x * CW * pin2, y * CW * pin
    e = np.maximum((1 - x ** 6) * (1 - y ** 6), 0) ** .42; wr = .32 * np.sin(6.5 * np.arctan2(y, x) + 3 * x) * np.clip(np.hypot(x, y) - .45, 0, 1) * e; r2 = (X - at[0]) ** 2 + (Y - at[1]) ** 2
    dent = press * (np.exp(-r2 / (2 * 7.6 ** 2)) * .86 + .14 * np.exp(-r2 / (2 * 17 ** 2))); bulge = 1 + press * .010 * np.clip(np.hypot(x, y), 0, 1); top = CH * (1 + puff) + CH * .92 * e * (1 + puff * .7) + wr - dent; low = CH * (1 + puff) - CH * .97 * (1 + puff) * np.maximum((1 - x ** 6) * (1 - y ** 6), 0) ** .30; top = np.maximum(top, low)
    a = np.stack([X * bulge, Y * bulge, top], -1).reshape(-1, 3); b = np.stack([X * bulge, Y * bulge, np.maximum(low, .02)], -1).reshape(-1, 3); f = sheet(CN, CN); k = np.concatenate([np.arange(CN) * CN, (CN - 1) * CN + np.arange(1, CN), (CN - 1 - np.arange(1, CN)) * CN + CN - 1, CN - 1 - np.arange(1, CN - 1)]); c = a[k]; w = c[:, :2] / np.linalg.norm(c[:, :2], axis=1, keepdims=True); th = np.linspace(0, TAU, 9)
    cord = np.stack([np.concatenate([c[:, :2] + w * (.15 + .62 * math.cos(q)), (c[:, 2] + .62 * math.sin(q))[:, None]], 1) for q in th], 1).reshape(-1, 3); return np.concatenate([a, b, cord]), np.concatenate([f, f[:, ::-1] + CN * CN, sheet(len(k), 9, True) + 2 * CN * CN])

def lying(X, Y, press=0., puff=0., at=(0., 0.)):
    """How high the cushion is at these places, so that something can lie on it."""
    x, y = X / CW, Y / CW
    for _ in range(4): x, y = X / CW / (1 - .115 * (1 - np.abs(y) ** 2) * np.abs(x) ** 6), Y / CW / (1 - .115 * (1 - np.abs(x) ** 2) * np.abs(y) ** 6)
    e = np.maximum((1 - x ** 6) * (1 - y ** 6), 0) ** .42; wr = .32 * np.sin(6.5 * np.arctan2(y, x) + 3 * x) * np.clip(np.hypot(x, y) - .45, 0, 1) * e; r2 = (X - at[0]) ** 2 + (Y - at[1]) ** 2; return CH * (1 + puff) + CH * .92 * e * (1 + puff * .7) + wr - press * (np.exp(-r2 / (2 * 7.6 ** 2)) * .86 + .14 * np.exp(-r2 / (2 * 17 ** 2)))

# ---------------------------------------------------------------- the hand: fingers, a wrist that bends back, and a straight arm
def hand():
    d = np.load(HERE / 'build/raw.npz'); v = d['hand'].astype('f8'); c = np.array([1.424, .0134, .2902]); v = v - c; t = d['handt']; px = lambda x, y: ((x / 515 * 2 - 1) / .95 * .1414, -(y / 515 * 2 - 1) / .95 * .1414); K = {}
    for n, a, b in (('index', (279, 288), (316, 474)), ('middle', (243, 284), (255, 499)), ('ring', (208, 290), (202, 481)), ('little', (173, 303), (136, 433)), ('thumb', (262, 205), (383, 341))):
        (x0, z0), (x1, z1) = px(*a), px(*b); q = [np.array([x, 0, z]) for x, z in ((x0, z0), (x1, z1))]
        for p in q: m = np.hypot(v[:, 0] - p[0], v[:, 2] - p[2]) < .009; p[1] = v[m, 1].mean() if m.any() else 0.
        K[n] = q
    return v * 100, t, {k: [p * 100 for p in q] for k, q in K.items()}
def bend(v, K, curl, spread=None):
    """The hand with bent fingers: curl[name] = angles in degrees at the three joints; spread turns a finger sideways."""
    names = list(K); D = []; S = []
    for n in names: a, b = K[n]; d = b - a; l = np.linalg.norm(d); d = d / l; q = (v - a) @ d; D.append(np.linalg.norm(v - a - np.outer(np.clip(q, 0, l), d), axis=1) + np.where(q < 0, -q * .6, 0)); S.append(q / l)
    own = np.argmin(np.array(D), 0); out = v.copy()
    for i, n in enumerate(names):
        a, b = K[n]; d = b - a; l = np.linalg.norm(d); d = d / l; palm = np.array([0, 1., 0]) if n != 'thumb' else np.array([-.62, .72, -.30]); ax = np.cross(d, palm); ax /= np.linalg.norm(ax); up = np.cross(ax, d); m = own == i; p = v[m].copy(); s = S[i][m]; side = (spread or {}).get(n, 0.)
        for (at_, ang) in reversed(list(zip((0., .46, .74), curl.get(n, (0, 0, 0))))):
            w = sm(at_ - .10, at_ + .10, s) * math.radians(ang); o = a + d * l * at_; r = p - o; c, k = np.cos(w)[:, None], np.sin(w)[:, None]; p = o + r * c + np.cross(ax, r) * k + ax * (r @ ax)[:, None] * (1 - c)
        if side: w = sm(-.10, .10, s) * math.radians(side); r = p - a; c, k = np.cos(w)[:, None], np.sin(w)[:, None]; p = a + r * c + np.cross(up, r) * k + up * (r @ up)[:, None] * (1 - c)
        out[m] = p
    return out
def arm(curl, spread, back=78., lean=0.):
    """A right hand lying palm down on z = 0 with its fingers along +y, and an arm that goes straight up from the heel of the hand."""
    v, t, K = hand(); top = v[:, 2] > 12.6; ring = v[(v[:, 2] > 9.5) & (v[:, 2] < 12.5)]; cx, cy = ring[:, :2].mean(0); rx, ry = (np.percentile(ring[:, 0], 98) - np.percentile(ring[:, 0], 2)) / 2 * 1.02, (np.percentile(ring[:, 1], 98) - np.percentile(ring[:, 1], 2)) / 2 * 1.02
    p = bend(v, K, curl, spread); n = 44; m = 60; z = np.linspace(9.4, 74, m); u = (z - 9.4) / 64.6; w_ = v[(v[:, 2] > 9.6) & (v[:, 2] < 12.2)]; aa = np.arctan2((w_[:, 1] - cy) / ry, (w_[:, 0] - cx) / rx); rr = np.hypot((w_[:, 1] - cy) / ry, (w_[:, 0] - cx) / rx); t = t[(v[t][..., 2] < 11.5).all(1)]; g = np.interp(u, [0, .10, .30, .46, .54, .75, 1.], [1., 1.08, 1.36, 1.30, 1.27, 1.45, 1.62]); flat = np.interp(u, [0, .3, 1], [1., 1.18, 1.35]); a = np.linspace(0, TAU, n, False)
    own = np.array([np.average(rr, weights=np.exp(-(np.angle(np.exp(1j * (aa - q))) / .16) ** 2) + 1e-9) for q in a]); k_ = sm(.0, .16, u); sink = np.interp(np.arange(m), [0, 1, 2], [.97, .996, 1.]); tube = np.stack([np.stack([cx + rx * (own + (g_ - own) * e_) * np.cos(a), cy + ry * (own + (g_ * f_ - own) * e_) * np.sin(a), np.full(n, z_)], 1) for g_, f_, z_, e_ in zip(g, flat, z, k_)]); tube[..., :2] = (cx, cy) + (tube[..., :2] - (cx, cy)) * sink[:, None, None]; tube = tube.transpose(1, 0, 2).reshape(-1, 3); e = tube.reshape(n, m, 3)[:, -1]; mid = e.mean(0); cap = np.concatenate([mid + (e - mid) * k + (0, 0, h) for k, h in ((1., 0.), (.985, .22), (.95, .34), (.5, .36), (.001, .36))]).reshape(5, n, 3).transpose(1, 0, 2).reshape(-1, 3); X = join((p, t), (tube, sheet(n, m, True)), (cap, sheet(n, 5, True))); v = X[0]
    zz = np.linspace(-30, 90, 2401); th = np.radians(back) * sm(3.0, 13.0, zz); dz = zz[1] - zz[0]; pz = np.cumsum(np.cos(th)) * dz; py = -np.cumsum(np.sin(th)) * dz; i0 = np.argmin(np.abs(zz)); pz -= pz[i0]; py -= py[i0]; q = lambda f: np.interp(v[:, 2], zz, f); c, s = np.cos(q(th)), np.sin(q(th)); w = np.stack([v[:, 0], q(py) + v[:, 1] * c, q(pz) + v[:, 1] * s], 1)       # y is the palm, and the arm bends away from it
    o = np.stack([-w[:, 0], -w[:, 2], -w[:, 1]], 1); hm = (v[:, 2] > 1.5) & (v[:, 2] < 6.5); o[:, 2] -= np.percentile(o[hm, 2], 3); o[:, 1] -= o[hm, 1].mean(); o[:, 0] -= o[hm, 0].mean(); return o, X[1]
def mirror(X): v = X[0].copy(); v[:, 0] *= -1; return v, X[1][:, ::-1]
def make():
    out = {}
    def keep(n, X):
        v, t = X; v = np.asarray(v, 'f4'); nn = normals(v, t); used = np.zeros(len(v), 'b1'); used[t] = True
        if n in ('low', 'high'):                                                 # the light has to run smoothly over the wrist, where hand and arm meet
            from scipy.spatial import cKDTree
            K = cKDTree(v[used]); N0 = nn[used]; w = np.flatnonzero(used & (v[:, 2] > 3.) & (v[:, 2] < 14.) & (v[:, 1] < 0.))
            for i in w:
                d, j = K.query(v[i], 60, distance_upper_bound=1.7); j = j[np.isfinite(d)]; d = d[np.isfinite(d)]; q = (N0[j] * (np.exp(-(d / .8) ** 2) * (N0[j] @ nn[i] > -.2))[:, None]).sum(0); nn[i] = q / max(np.linalg.norm(q), 1e-9)
        out[f'{n}.v'], out[f'{n}.t'], out[f'{n}.n'] = v, t.astype('i4'), nn.astype('f4')
    c0 = {n: (4, 6, 4) for n in ('index', 'middle', 'ring', 'little')}; c0['thumb'] = (0, 4, 4); low = arm(c0, dict(index=7, middle=2, ring=-3, little=-9, thumb=8)); keep('low', low)
    c1 = dict(index=(34, 38, 20), middle=(36, 40, 22), ring=(38, 42, 22), little=(38, 40, 20), thumb=(6, 10, 8)); keep('high', mirror(arm(c1, dict(index=5, middle=1, ring=-3, little=-8, thumb=6))))
    keep('phone', rbox((7.4, 15.2, .85), .4)); keep('case', rbox((27, 23, 8), 1.6)); keep('lid', rbox((27, 23, 2.6), 1.25)); keep('pad', rbox((9.4, 12.6, .34), .16)); keep('knob', rbox((2.2, 9., 2.2), 1.05)); keep('leaf', rbox((1., 1., 1.), .012))
    np.savez(HERE / 'build/things.npz', **out); print({k: v.shape for k, v in out.items() if k.endswith('.v')})
if __name__ == '__main__': make()

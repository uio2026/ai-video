"""The things that the camera looks at, as triangles, each point with the warmth that it has at rest. python things.py writes build/things.npz

Lengths are in centimetres. The head and the hand are the Human Base Meshes of the Blender Studio, the rat is from Poly Haven; the rest is made here.
"""
import json, math
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; M = HERE / 'build/models'; TAU = 2 * math.pi
def skin(rows, close=True):
    """A skin over rings of points."""
    R = np.asarray(rows, 'f4'); n, k = R.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(k if close else k - 1), indexing='ij'); a = i * k + j; b = i * k + (j + 1) % k; return R.reshape(-1, 3), np.concatenate([np.stack([a, b, b + k], -1).reshape(-1, 3), np.stack([a, b + k, a + k], -1).reshape(-1, 3)]).astype('i4')
def lathe(P, n=96): P = np.asarray(P, 'f4'); a = np.linspace(0, TAU, n, False); return skin(np.stack([P[:, 0:1] * np.cos(a), P[:, 0:1] * np.sin(a), np.repeat(P[:, 1:2], n, 1)], -1))
def smooth(P, n=80):
    """A round line through a few points."""
    P = np.asarray(P, 'f8'); from_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); from scipy.interpolate import PchipInterpolator; return PchipInterpolator(from_, P)(np.linspace(0, from_[-1], n))
def tube(path, r, n=24, flat=1.):
    """A tube along a path, with a radius for each point; both ends closed."""
    P = np.asarray(path, 'f8'); r = np.broadcast_to(r, len(P)).astype('f8'); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (0, 0, 1.) if abs(T[0][2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); rows = []; a = np.linspace(0, TAU, n, False)
    for p, t, q in zip(P, T, r): u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); rows.append(p + q * (np.outer(np.cos(a), u) + flat * np.outer(np.sin(a), v)))
    rows = [np.repeat(P[:1], n, 0)] + rows + [np.repeat(P[-1:], n, 0)]; return skin(rows)
def ball(r=1., n=24): a = np.linspace(0, math.pi, n); return lathe(np.stack([np.sin(a) * r, -np.cos(a) * r], 1), n * 2)
def join(*X):
    V, F, k = [], [], 0
    for v, f in X: V.append(v); F.append(f + k); k += len(v)
    return np.concatenate(V), np.concatenate(F)
def at(X, p=(0, 0, 0), s=1.): return X[0] * np.asarray(s, 'f4') + np.asarray(p, 'f4'), X[1]
def solid(f, lo, hi, step):
    """The surface where f is nought."""
    from skimage.measure import marching_cubes
    G = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]; q = np.stack(np.meshgrid(*G, indexing='ij'), -1).astype('f4'); v, t, _, _ = marching_cubes(f(q), 0., spacing=(step,) * 3); return (v + np.asarray(lo)).astype('f4'), t[:, ::-1].astype('i4')
def gltf(name):
    d = M / name; g = json.loads((d / f'{name}.gltf').read_text('utf8')); B = [(d / b['uri']).read_bytes() for b in g['buffers']]; TY = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}; out = []
    def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = dict(SCALAR=1, VEC3=3)[a['type']]; return np.frombuffer(B[v['buffer']], TY[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in g['meshes']:
        for p in m['primitives']: v = acc(p['attributes']['POSITION']); out.append((np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) * 100, acc(p['indices']).reshape(-1, 3).astype('i4')))
    return join(*out)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- the chilli
def chilli(long=10.5, fat=1.02, bend=1.0, seed=1):
    """It lies along x, its tip at the far end, curved in the plane of the table."""
    R = np.random.default_rng(seed); u = np.linspace(0, 1, 110); x = u * long; y = bend * (1.6 * np.sin(u * 2.6) - .9 * u); r = fat * (np.clip(u / .06, 0, 1) ** .5 * (1 - .10 * u) * np.clip((1 - u) / .75, 0, 1) ** .62); r *= 1 + .035 * np.sin(u * 23 + 1) * (1 - u) + .02 * np.sin(u * 41); P = np.stack([x, y, r * .0], 1); v, f = tube(P, np.maximum(r, .02), 40); a = np.arctan2(v[:, 2], v[:, 1] - np.interp(v[:, 0], x, y)); v[:, 2] *= 1 + .05 * np.sin(3 * a + 1.3 * v[:, 0]); body = (v, f)
    cal = tube([(-.05, 0, 0), (.15, 0, 0), (.45, .01, 0)], [.42, .80, 1.03], 40); w = cal[0]; b = np.arctan2(w[:, 2], w[:, 1]); w[:, 0] += .28 * np.maximum(np.sin(b * 5), 0) * (w[:, 0] > .3); stem = tube(smooth([(0, 0, 0), (-.8, -.1, .05), (-2., -.55, .25), (-3.2, -1.3, .75)], 40), np.linspace(.34, .24, 40) * (1 + .5 * (np.arange(40) > 36)), 20); return body, join(cal, stem)
# ---------------------------------------------------------------- the hand, and how it bends
J = dict(index=((.053, .0, -.005), (.083, 0., -.103)), middle=((-.008 + .0, .0, -.005), (-.001, 0., -.118)), ring=((-.026, 0., -.005), (-.030, 0., -.108)), little=((-.046, 0., -.008), (-.066, 0., -.082)), thumb=((.004, 0., .042), (.066, 0., -.040)))
def hand():
    d = np.load(HERE / 'build/raw.npz'); v = d['hand'].astype('f8'); c = np.array([1.424, .0134, .2902]); v = v - c; t = d['handt']; px = lambda x, y: ((x / 515 * 2 - 1) / .95 * .1414, -(y / 515 * 2 - 1) / .95 * .1414); K = {}
    for n, a, b in (('index', (279, 288), (316, 474)), ('middle', (243, 284), (255, 499)), ('ring', (208, 290), (202, 481)), ('little', (173, 303), (136, 433)), ('thumb', (262, 205), (383, 341))):
        (x0, z0), (x1, z1) = px(*a), px(*b); q = [np.array([x, 0, z]) for x, z in ((x0, z0), (x1, z1))]
        for p in q: m = np.hypot(v[:, 0] - p[0], v[:, 2] - p[2]) < .009; p[1] = v[m, 1].mean() if m.any() else 0.
        K[n] = q
    return v * 100, t, {k: [p * 100 for p in q] for k, q in K.items()}
def bend(v, K, curl, spread=None):
    """The hand with bent fingers: curl[name] = angles in degrees at the three joints; spread turns a finger sideways. Each point follows the finger that it belongs to."""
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
POSES = {'flat': (dict(index=(4, 6, 4), middle=(3, 5, 4), ring=(4, 7, 5), little=(6, 9, 6), thumb=(0, 6, 4)), {}), 'pinch': (dict(index=(46, 44, 18), middle=(52, 46, 24), ring=(60, 60, 30), little=(62, 62, 32), thumb=(20, 22, 22)), {}), 'reach': (dict(index=(22, 24, 10), middle=(26, 26, 12), ring=(32, 36, 18), little=(36, 38, 20), thumb=(4, 8, 6)), {}), 'grip': (dict(index=(30, 44, 26), middle=(34, 46, 28), ring=(38, 50, 30), little=(42, 52, 32), thumb=(18, 20, 16)), {})}
# ---------------------------------------------------------------- the bird: a thrasher with its bent bill
def bird():
    """It looks to the left (-x); the feet stand at z = 0."""
    def ell(q, c, r, a=0.): p = q - np.array(c, 'f4'); ca, sa = math.cos(a), math.sin(a); p = np.stack([p[..., 0] * ca + p[..., 2] * sa, p[..., 1], -p[..., 0] * sa + p[..., 2] * ca], -1); r = np.array(r, 'f4'); k = np.linalg.norm(p / r, axis=-1); return k * (k - 1) / np.maximum(np.linalg.norm(p / (r * r), axis=-1), 1e-4)
    def sj(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
    def f(q):
        d = ell(q, (0, 0, 9.2), (5.0, 3.1, 3.3), -.42); d = sj(d, ell(q, (-3.6, 0, 12.2), (2.5, 2.1, 2.6), -.7), 2.2); d = sj(d, ell(q, (-5.2, 0, 14.6), (2.25, 1.85, 1.9), .1), 1.6); d = sj(d, ell(q, (4.6, 0, 6.9), (3.4, 1.8, 1.7), -.45), 1.6)
        for s in (-1, 1): d = sj(d, ell(q, (1.6, s * 2.75, 9.0), (5.1, .75, 2.1), -.42), .5); d = sj(d, ell(q, (.2, s * 1.3, 6.4), (1.2, .95, 1.7), .25), 1.)
        return d
    body = solid(f, (-9, -5, 3), (10, 5, 18), .16); bill = [tube(smooth([(-6.9, 0, 14.75), (-8.6, 0, 14.6), (-10.2, 0, 13.9), (-11.2, 0, 13.0)], 50), np.linspace(.62, .05, 50), 20), tube(smooth([(-6.8, 0, 14.42), (-8.4, 0, 14.2), (-9.8, 0, 13.62), (-10.8, 0, 12.95)], 50), np.linspace(.50, .04, 50), 20)]
    tail = [tube(smooth([(6.2, s * .5, 6.2), (11., s * .9, 4.6), (17., s * 1.5, 3.2)], 40), np.concatenate([np.linspace(.9, 1.15, 34), np.linspace(1.1, .3, 6)]), 16, .16) for s in (-1, -.35, .35, 1)]; legs = []
    for s in (-1, 1):
        legs.append(tube([(.5, s * 1.3, 5.6), (1.2, s * 1.3, 3.2), (.2, s * 1.3, .35)], [.42, .24, .22], 12)); legs += [tube([(.2, s * 1.3, .35), (.2 + 2.0 * math.cos(a), s * 1.3 + 2. * math.sin(a), .16)], [.20, .10], 10) for a in (math.pi - .5, math.pi, math.pi + .5, 0)]
    eyes = [at(ball(.36, 16), (-5.85, s * 1.62, 15.05)) for s in (-1, 1)]; return join(*([body] + tail)), join(*bill), join(*legs), join(*eyes)
def bug():
    """A sap-sucker, four times too large."""
    X = [at(ball(1, 20), (0, 0, .62), (1.25, .62, .34)), at(ball(1, 16), (-1.2, 0, .60), (.42, .40, .28)), tube([(-1.5, 0, .52), (-1.62, 0, .1), (-1.6, 0, -.35)], [.075, .05, .02], 8)]; X += [tube(smooth([(-.5 + .5 * i, s * .5, .55), (-.6 + .62 * i, s * 1.15, .75), (-.7 + .75 * i, s * 1.6, .0)], 20), .055, 8) for i in range(3) for s in (-1, 1)] + [tube(smooth([(-1.5, s * .15, .72), (-2.1, s * .5, 1.0), (-2.7, s * .7, .85)], 16), .04, 8) for s in (-1, 1)]; return join(*X)
# ---------------------------------------------------------------- crockery
def cup():
    out = [(0, .5), (2.6, .5), (2.7, 0), (2.95, 0), (3.0, .45), (3.7, 1.3), (4.15, 3.0), (4.3, 5.0), (4.45, 7.0), (4.42, 7.12), (4.30, 7.1), (4.12, 5.0), (3.95, 3.0), (3.5, 1.5), (2.7, .85), (0, .8)]; P = []
    for a, b in zip(out, out[1:]): P += [np.array(a) + (np.array(b) - a) * u for u in np.linspace(0, 1, 9)[:-1]]
    return join(lathe(P + [out[-1]], 120), tube(smooth([(4.05, 0, 6.1), (5.6, 0, 6.5), (6.9, 0, 5.3), (6.5, 0, 3.6), (4.9, 0, 2.5), (3.85, 0, 2.3)], 60), .42, 20, 1.3))
def plate(): return lathe([(0, .55), (6.5, .55), (7.4, .7), (9.6, 1.5), (11.2, 1.95), (11.4, 1.95), (11.4, 1.8), (9.7, 1.25), (7.4, .35), (5.6, .0), (0, .0)], 160)
def glass(): return lathe([(0, 0), (2.7, 0), (2.8, .1), (3.4, 11.8), (3.35, 11.9), (3.25, 11.8), (2.68, .8), (0, .7)], 90)
def spoon():
    b = ball(1, 24); v = b[0] * (2.2, 1.45, .55); v[:, 2] = np.where(v[:, 2] > 0, v[:, 2] * .15, v[:, 2]); return join((v + (0, 0, .35), b[1]), tube(smooth([(1.9, 0, .45), (4, 0, 1.0), (8.5, 0, 1.0), (12., 0, .55)], 50), np.linspace(.26, .42, 50), 14, .45))
def tongue(): 
    """A tongue, seen as a landscape: the broad back of it with its small and its round bumps."""
    R = np.random.default_rng(3); n, k = 420, 300; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k), indexing='ij'); x, y = v * (2.6 - .7 * u ** 3) * np.sqrt(np.clip(1 - np.clip(u - .55, 0, 1) ** 2 / .2026, 0, 1)), -u * 6.4; z = 1.5 * np.sqrt(np.clip(1 - np.abs(v) ** 2.6, 0, 1)) * np.sqrt(np.clip(1 - u ** 6, 0, 1)) * (1 - .3 * u ** 2) - .16 * np.exp(-(v / .09) ** 2) * (1 - u); edge = np.clip((1 - np.abs(v)) / .16, 0, 1) * np.clip((1 - u) / .10, 0, 1); q = np.stack([x, y, z], -1); P = np.stack([R.uniform(-2.5, 2.5, 3000), R.uniform(-6.1, 0, 3000)], 1)
    for i, (a, b) in enumerate(P): r, h = (.17, .11) if i % 40 == 0 else (.062, .034); m = (np.abs(q[..., 0] - a) < 3 * r) & (np.abs(q[..., 1] - b) < 3 * r); q[..., 2][m] += edge[m] * h * np.exp(-(((q[..., 0][m] - a) ** 2 + (q[..., 1][m] - b) ** 2) / r ** 2) ** 2)
    return skin(q, False)
def normals(v, t):
    n = np.zeros_like(v); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(n, t[:, i], f) for i in range(3)]; key = np.round(v * 400).astype('i8'); _, inv = np.unique(key, axis=0, return_inverse=True); s = np.zeros((inv.max() + 1, 3)); np.add.at(s, inv.ravel(), n); n = s[inv.ravel()]; return (n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]).astype('f4')
if __name__ == '__main__':
    O = {}
    def keep(name, X, T=21., out=None):
        v, t = np.asarray(X[0], 'f4'), np.asarray(X[1], 'i4'); n = normals(v, t)
        if out is not None and ((v - np.asarray(out)) * n).sum() < 0: n = -n
        O[f'{name}.v'], O[f'{name}.t'], O[f'{name}.n'], O[f'{name}.T'] = v, t, n, np.broadcast_to(np.asarray(T, 'f4'), len(v)).copy()
    mid = lambda X: np.asarray(X[0]).mean(0)
    for s in range(6): b, c = chilli(9.4 + (s * 7 % 5) * .55, .92 + .05 * (s * 3 % 4), (1., -.8, .55, 1.25, -1.1, .3)[s], s); keep(f'chilli{s}', b); keep(f'stem{s}', c, 21.2)
    v, t, K = hand(); warm = lambda p: 34.2 - 4.4 * sm(-2., -14., p[:, 2]) - 1.0 * sm(-9, -14, p[:, 2]) + .5 * sm(3, 9, p[:, 2]) + .35 * np.sin(p[:, 0] * 2.1 + .35 * p[:, 2]) * sm(-4, 2, p[:, 2])
    for n, (c, sp) in POSES.items():
        p = bend(v, K, c, sp); keep(f'hand.{n}', (p, t), warm(v))
        if n == 'pinch': O['pinch'] = (p[np.argmin(v[:, 2] + 100 * (np.abs(v[:, 0] - K['index'][1][0]) > .7))] + p[np.argmax(v[:, 0])]) / 2
    d = np.load(HERE / 'build/raw.npz'); c = np.array([1.786, -.046, .72]); H = (d['head'] - c) * 100; keep('head', (H, d['headt']), 34.); keep('eyes', join(((d['el'] - c) * 100, d['elt']), ((d['er'] - c) * 100, d['ert'])), 34.6); print('head', H.min(0), H.max(0))
    a, b, c, e = bird(); keep('bird', a, 27.); keep('bill', b, 31.); keep('legs', c, 30.); keep('birdeye', e, 38.5)
    r = gltf('street_rat'); v = r[0]; print('rat', v.min(0), v.max(0)); keep('rat', r, 29.); keep('bug', bug(), 20.); keep('cup', cup()); keep('tea', lathe([(0, 6.0), (4.17, 6.0)], 120), 70.); keep('plate', plate()); keep('glass', glass()); keep('milk', lathe([(0, 9.6), (3.12, 9.6)], 90)); keep('spoon', spoon()); keep('tongue', tongue(), 36.); keep('ball', ball(1., 20)); keep('disc', lathe([(0, 0), (1, 0)], 64))
    np.savez(HERE / 'build/things.npz', **O); print(len(O) // 4, 'things,', sum(len(O[k]) for k in O if k.endswith('.t')), 'triangles')

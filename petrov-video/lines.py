"""Everything the beam can draw: letters, curves, solids seen in perspective, the Earth, and a few people."""
import json
from cues import *
# ------------------------------------------------------------------ letters, on a field 4 wide and 6 high
F_ = {'A': '0,0 2,6 4,0|.7,2 3.3,2', 'B': '0,0 0,6 2.6,6 3.6,5.2 3.6,4 2.6,3.2 0,3.2|2.6,3.2 4,2.3 4,.9 2.8,0 0,0', 'C': '4,4.8 3,6 1,6 0,4.8 0,1.2 1,0 3,0 4,1.2', 'D': '0,0 0,6 2.4,6 4,4.4 4,1.6 2.4,0 0,0', 'E': '4,6 0,6 0,0 4,0|0,3.1 3,3.1', 'F': '4,6 0,6 0,0|0,3.1 3,3.1', 'G': '4,4.8 3,6 1,6 0,4.8 0,1.2 1,0 3,0 4,1.2 4,2.8 2.4,2.8', 'H': '0,0 0,6|4,0 4,6|0,3.1 4,3.1', 'I': '2,0 2,6', 'J': '3.4,6 3.4,1.2 2.4,0 1.2,0 .2,1.2', 'K': '0,0 0,6|4,6 0,2.6|1.3,3.7 4,0', 'L': '0,6 0,0 3.7,0', 'M': '0,0 0,6 2,2.6 4,6 4,0', 'N': '0,0 0,6 4,0 4,6', 'O': '1,0 0,1.2 0,4.8 1,6 3,6 4,4.8 4,1.2 3,0 1,0', 'P': '0,0 0,6 2.8,6 4,5 4,3.7 2.8,2.7 0,2.7', 'Q': '1,0 0,1.2 0,4.8 1,6 3,6 4,4.8 4,1.2 3,0 1,0|2.5,1.5 4.2,-.4', 'R': '0,0 0,6 2.8,6 4,5 4,3.8 2.8,2.9 0,2.9|2.2,2.9 4,0', 'S': '4,4.9 3,6 1,6 0,5 0,4 1,3.2 3,2.8 4,2 4,1 3,0 1,0 0,1.1', 'T': '2,0 2,6|0,6 4,6', 'U': '0,6 0,1.2 1,0 3,0 4,1.2 4,6', 'V': '0,6 2,0 4,6', 'W': '0,6 .9,0 2,3.8 3.1,0 4,6', 'X': '0,0 4,6|0,6 4,0', 'Y': '0,6 2,3 4,6|2,3 2,0', 'Z': '0,6 4,6 0,0 4,0',
 '0': '1,0 0,1.2 0,4.8 1,6 3,6 4,4.8 4,1.2 3,0 1,0', '1': '.8,4.8 2.2,6 2.2,0', '2': '0,4.8 1,6 3,6 4,4.8 4,3.8 0,0 4,0', '3': '0,5.2 1,6 3,6 4,5 4,4 3,3.2 1.6,3.2|3,3.2 4,2.2 4,1 3,0 1,0 0,.8', '4': '3,0 3,6 0,1.8 4,1.8', '5': '3.8,6 .4,6 .1,3.4 2.6,3.7 4,2.6 4,1.2 2.8,0 1,0 0,.8', '6': '3.6,5.6 2.6,6 1.2,5.6 0,3.4 0,1.2 1,0 3,0 4,1.2 4,2.4 3,3.5 1,3.5 0,2.4', '7': '0,6 4,6 1.4,0', '8': '1,3.2 0,4 0,5 1,6 3,6 4,5 4,4 3,3.2 1,3.2 0,2.2 0,1 1,0 3,0 4,1 4,2.2 3,3.2', '9': '.4,.4 1.4,0 2.8,.4 4,2.6 4,4.8 3,6 1,6 0,4.8 0,3.6 1,2.5 3,2.5 4,3.6', ':': '2,1.4 2,1.8|2,4 2,4.4', '.': '1.8,0 2.2,0', ',': '2.2,.3 1.7,-.9', '-': '.8,3 3.2,3', "'": '2,6 2,4.8', '&': '4,0 .9,4.4 .9,5.3 1.7,6 2.5,5.3 2.4,4.4 .2,2 .2,.9 1.2,0 2.4,.1 4,2.2', '/': '0,0 4,6',
 'Д': '0,-1 0,0 4,0 4,-1|.6,0 1.4,6 3.4,6 3.4,0', 'И': '0,6 0,0 4,6 4,0', 'Й': '0,6 0,0 4,6 4,0|1.2,7.2 2,6.8 2.8,7.2', 'Л': '0,0 .7,.4 1.5,6 4,6 4,0', 'П': '0,0 0,6 4,6 4,0', 'Ж': '2,0 2,6|0,6 2,3 4,6|0,0 2,3 4,0', 'Я': '4,0 4,6 1.2,6 0,5 0,3.8 1.2,2.9 4,2.9|1.8,2.9 0,0', 'Г': '0,0 0,6 3.6,6', 'У': '0,6 2,2.6|4,6 1.6,.4 .8,0', 'Ш': '0,6 0,0 4,0 4,6|2,0 2,6', 'Ь': '0,6 0,0 2.8,0 4,.9 4,2.2 2.8,3.1 0,3.1', 'Ы': '0,6 0,0 1.8,0 2.7,.9 2.7,2.2 1.8,3.1 0,3.1|4,0 4,6', 'Ц': '0,6 0,0 4.4,0 4.4,-1|3.6,0 3.6,6', 'Ч': '0,6 0,4 1,3 4,3|4,6 4,0', 'Б': '3.6,6 0,6 0,0 2.8,0 4,.9 4,2.3 2.8,3.2 0,3.2', 'З': '0,5.2 1,6 3,6 4,5 4,4 3,3.2 1.6,3.2|3,3.2 4,2.2 4,1 3,0 1,0 0,.8'}
for a, b in zip('АВЕКМНОРСТХ', 'ABEKMHOPCTX'): F_[a] = F_[b]
F_ = {k: [np.array([[float(x) for x in q.split(',')] for q in p.split()]) for p in v.split('|')] for k, v in F_.items()}
def write(tx, x, y, size, w=1., align=.5, upto=None, track=1.5):
    """A line of letters; y is the foot of the line, size the height of a capital. upto: how many letters are there already."""
    k = size / 6; adv = 4 + track; L = len(tx) * adv - track; x0 = x - L * k * align; o = []
    for i, ch in enumerate(tx[:None if upto is None else max(int(upto), 0)]):
        for p in F_.get(ch, []): o.append((np.stack([x0 + (i * adv + p[:, 0]) * k, y - p[:, 1] * k], 1), w))
    return o
_g = {}
def outline(tx, x, y, size, w=1., f='NotoSansSC', wt=300, align=.5, track=0.):
    """Letters of a typeface, drawn round their edges."""
    fo = font(f, size, wt); g = fo.textToGlyphs(tx); ws = fo.getWidths(g); x0 = x - (sum(ws) + track * (len(ws) - 1)) * align; o = []
    for a, b in zip(g, ws):
        if (f, wt, a) not in _g:
            q = font(f, 1000, wt).getPath(a); M = skia.PathMeasure(q, False); c = []
            while True:
                n = M.getLength()
                if n > 1: c.append(np.array([(lambda p: (p.x(), p.y()))(M.getPosTan(n * u)[0]) for u in np.linspace(0, 1, max(int(n / 28), 5))]))
                if not M.nextContour(): break
            _g[f, wt, a] = c
        o += [(p * size / 1000 + (x0, y), w) for p in _g[f, wt, a]]; x0 += b + track
    return o
# ------------------------------------------------------------------ curves in the plane
def curve(pts, w=1., close=False, n=7):
    """A smooth line through the points."""
    p = np.asarray(pts, 'f8'); m = len(p)
    if m < 3: return (p, w)
    q = np.concatenate([p[-1:], p, p[:2]]) if close else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = []
    for i in range(m if close else m - 1): a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate([*o, p[:1] if close else p[-1:]]), w
def line(*pts, w=1.): return np.asarray(pts, 'f8'), w
def ring(x, y, r, w=1., ry=None, a0=0., a1=2 * math.pi, n=None): t = np.linspace(a0, a1, n or max(int(abs(a1 - a0) * r ** .5 * 1.6), 8)); return np.stack([x + r * np.cos(t), y + (ry or r) * np.sin(t)], 1), w
def rect(x, y, w_, h_, w=1.): return np.array([(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_), (x, y)], 'f8'), w
def dash(p, on=14., off=12., shift=0.):
    pts, w = p; d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; o = []; s = -shift % (on + off) - (on + off)
    while s < d[-1]:
        a, b = max(s, 0), min(s + on, d[-1])
        if b > a: q = np.r_[a, d[(d > a) & (d < b)], b]; o.append((np.stack([np.interp(q, d, pts[:, k]) for k in (0, 1)], 1), w))
        s += on + off
    return o
def cut(p, u):
    """The first part of a line."""
    pts, w = p; d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; e = d[-1] * clamp(u); k = d < e; return np.concatenate([pts[k], [[np.interp(e, d, pts[:, j]) for j in (0, 1)]]]), w
def reveal(L, u):
    """A drawing as far as it has got: u of its whole length."""
    if u >= 1: return L
    n = [np.hypot(*np.diff(np.asarray(p), axis=0).T).sum() + 1 for p, _ in L]; e = sum(n) * clamp(u); o = []
    for q, m in zip(L, n):
        if e <= 0: break
        o.append(q if e >= m else cut(q, e / m)); e -= m
    return o
def move(L, x=0., y=0., k=1., r=0., kx=None, w=1.): c, s = math.cos(r), math.sin(r); return [(np.stack([x + k * ((kx or 1) * p[:, 0] * c - p[:, 1] * s), y + k * ((kx or 1) * p[:, 0] * s + p[:, 1] * c)], 1), a * w) for p, a in L]
def dim(L, w): return [(p, a * w) for p, a in L] if w > .01 else []
# ------------------------------------------------------------------ solids
class Eye:
    """A camera; draws lines in space, given as arrays of x, y, z with y upwards."""
    def __init__(s, pos, to, fov=45., roll=0.):
        s.p = np.array(pos, 'f8'); f = np.array(to, 'f8') - s.p; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); c, q = math.cos(roll), math.sin(roll); s.M = np.stack([r * c + u * q, u * c - r * q, f]); s.k = 960 / math.tan(math.radians(fov) / 2)
    def __call__(s, L):
        o = []
        for p, w in L:
            q = (np.asarray(p, 'f8') - s.p) @ s.M.T; z = q[:, 2]; ok = z > .05
            if ok.all(): o.append((np.stack([960 + s.k * q[:, 0] / z, 540 - s.k * q[:, 1] / z], 1), w)); continue
            for i in range(len(q) - 1):
                a, b = q[i], q[i + 1]
                if a[2] <= .05 and b[2] <= .05: continue
                if a[2] <= .05: a = a + (b - a) * (.051 - a[2]) / (b[2] - a[2])
                if b[2] <= .05: b = b + (a - b) * (.051 - b[2]) / (a[2] - b[2])
                o.append((np.array([(960 + s.k * v[0] / v[2], 540 - s.k * v[1] / v[2]) for v in (a, b)]), w))
        return [(p, w) for p, w in o if p[:, 0].max() > -400 and p[:, 0].min() < 2320 and p[:, 1].max() > -400 and p[:, 1].min() < 1480]
def cube(x, y, z, a, b, c, w=1.):
    """Edges of a box from its lower corner."""
    P = lambda *q: np.array([(x + i * a, y + j * b, z + k * c) for i, j, k in q], 'f8'); return [(P((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1), (0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1), (0, 1, 0)), w), (P((1, 0, 0), (1, 1, 0)), w), (P((1, 0, 1), (1, 1, 1)), w), (P((0, 0, 1), (0, 1, 1)), w)]
def on_wall(L, x, y, z, k, ax=(1, 0, 0), up=(0, 1, 0)): ax, up = np.array(ax, 'f8'), np.array(up, 'f8'); return [(np.array([x, y, z]) + p[:, :1] * k * ax - p[:, 1:] * k * up, w) for p, w in L]
# ------------------------------------------------------------------ the Earth
_e = None
def coast():
    global _e
    if _e is None: _e = [np.array(f['geometry']['coordinates'], 'f8') for f in json.loads((HERE / 'build/coast.geojson').read_text('utf8'))['features']]
    return _e
def ball(lon, lat, h=0.): a, b = np.radians(lon), np.radians(lat); return np.stack([np.cos(b) * np.cos(a), np.sin(b), -np.cos(b) * np.sin(a)], -1) * (1 + np.asarray(h))[..., None] if np.ndim(h) else np.stack([np.cos(b) * np.cos(a), np.sin(b), -np.cos(b) * np.sin(a)], -1) * (1 + h)
def split(p, ok, w):
    """The pieces of a line for which ok holds."""
    o, i = [], 0
    while i < len(ok):
        if ok[i]: j = i; i = next((k for k in range(j, len(ok)) if not ok[k]), len(ok)); i - j > 1 and o.append((p[j:i], w))
        else: i += 1
    return o
def seen(eye, p, w, R=1.): e = eye.p; d = np.linalg.norm(e); return split(p, ((p @ e) > R * R) if d > R else np.ones(len(p), bool), w)      # what the round Earth doesn't hide; for points above the ground see arc()
def globe(eye, w=1., grid=.35, rim=1.):
    o = []
    for c in coast(): len(c) > 5 and o.extend(seen(eye, ball(c[:, 0], c[:, 1]), w))
    if grid: t = np.linspace(-180, 180, 73); [o.extend(seen(eye, ball(t, np.full(73, la)), grid)) for la in range(-60, 90, 30)]; t2 = np.linspace(-80, 80, 33); [o.extend(seen(eye, ball(np.full(33, lo), t2), grid)) for lo in range(-180, 180, 30)]
    if rim: e = eye.p; d = np.linalg.norm(e); n = e / d; a = np.cross(n, (0, 1, .01)); a /= np.linalg.norm(a); b = np.cross(n, a); q = 1 / d; t = np.linspace(0, 2 * math.pi, 97)[:, None]; o.append((n * q + math.sqrt(1 - q * q) * (a * np.cos(t) + b * np.sin(t)), rim))
    return eye(o)
MON, MOS = (-111.2, 47.5), (37.6, 55.8)
def arc(eye, a, b, h, u=1., w=1., u0=0.):
    """A flight from a to b, up to height h, as far as u. The part behind the Earth is left out."""
    A, B = ball(*map(np.array, a)), ball(*map(np.array, b)); th = math.acos(np.clip(A @ B, -1, 1)); t = np.linspace(u0, max(u, u0 + 1e-3), 60)[:, None]; p = (np.sin((1 - t) * th) * A + np.sin(t * th) * B) / math.sin(th) * (1 + h * np.sin(math.pi * t)); e = eye.p; d = p - e; tt_ = np.clip(-(d * e).sum(1) / (d * d).sum(1), 0, 1)[:, None]; return eye(split(p, np.linalg.norm(e + d * tt_, axis=1) > .999, w))
def spot(eye, lon, lat, r=7., w=1.): q = eye([(np.repeat(ball(np.array([lon]), np.array([lat])), 2, 0), 1.)]); return [ring(*q[0][0][0], r, w)] if q and (ball(np.array([lon]), np.array([lat]))[0] @ eye.p) > 1 else []

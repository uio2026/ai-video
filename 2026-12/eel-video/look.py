"""The picture machine: the timeline, the line that is the eel, ink on glass, the water, type and captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30

def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def bump(t, a, b, r=.3): return ss(a, a + r, t) * (1 - ss(b - r, b, t))
def keys(t, *K):
    """Smoothly from one value to the next: (time, value) pairs."""
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: u = ss(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
    return K[-1][1]

# ---------------------------------------------------------------- the timeline
class Shot:
    """s.c(i, k) is the start of caption k of line i, s.w(i, 'word', n) of a word, s.e(i) the end of a line; seconds from the start of the shot."""
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, i, k=0): return s.lines[i]['caps'][k]['start'] - s.start
    def e(s, i): return s.lines[i]['end'] - s.start
    def w(s, i, word, n=0):
        k = lambda x: re.sub(r'[^\w]', '', x).lower(); f = [x for x in s.lines[i]['words'] if k(x[0]) == k(word)]; assert len(f) > n, (s.id, i, word); return f[n][1] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]; _t['by'] = {s.id: s for s in _t['S']}
    return _t
def at(t): S = timeline()['S']; return next((s for s in S if s.start <= t < s.end), S[-1])

# ---------------------------------------------------------------- type
_f, _k = {}, []
def face(name, **axes):
    key = name, tuple(sorted(axes.items()))
    if key not in _f:
        f = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{name}.ttf')); assert f, name
        if axes: V = skia.FontArguments.VariationPosition; c = V.Coordinates([V.Coordinate(int.from_bytes(k.encode(), 'big'), float(v)) for k, v in axes.items()]); a = skia.FontArguments(); a.setVariationDesignPosition(V(c)); _k.append((a, c)); f = f.makeClone(a)
        _f[key] = f
    return _f[key]
def font(name, size, **axes): f = skia.Font(face(name, **axes), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f


# ---------------------------------------------------------------- the line. Every path is a row of points with their distance from its beginning; beyond both ends it goes straight on
class Way:
    def __init__(w, P): P = np.asarray(P, 'f8'); d = np.linalg.norm(np.diff(P, axis=0), axis=1); keep = np.concatenate([[True], d > 1e-6]); w.P = P[keep]; w.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(w.P, axis=0), axis=1))]); w.L = float(w.s[-1])
    def at(w, s):
        s = np.asarray(s, 'f8'); q = np.stack([np.interp(s, w.s, w.P[:, k]) for k in (0, 1)], -1); k = min(6, len(w.P) - 1); a = w.P[0] - w.P[k]; b = w.P[-1] - w.P[-1 - k]; a /= np.linalg.norm(a) + 1e-9; b /= np.linalg.norm(b) + 1e-9
        return q + np.maximum(-s, 0)[..., None] * a + np.maximum(s - w.L, 0)[..., None] * b
def curve(*K, n=400):
    """A smooth way through a few points."""
    from scipy.interpolate import CubicSpline
    K = np.array(K, 'f8'); u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1) ** .6)]); return Way(CubicSpline(u, K, bc_type='natural')(np.linspace(0, u[-1], n)))
def swim(way, head, L, t, amp=.05, waves=1.35, speed=5., n=96):
    """Where the eel is when its head has come so far along a way: the body follows the head, and a wave runs back through it."""
    u = np.linspace(0, 1, n); s = head - u * L; p = way.at(s); d = way.at(s + 3) - way.at(s - 3); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; k = np.stack([-d[:, 1], d[:, 0]], 1); return p + k * (amp * L * (.12 + .88 * u ** 1.3) * np.sin(2 * np.pi * waves * u - speed * t))[:, None], u
def _soft(u, x, y):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(x, y)(np.clip(u, 0, 1))
def grown(u): return _soft(u, [0, .012, .035, .075, .13, .30, .45, .70, .88, .97, 1.], [.26, .46, .66, .90, 1., 1.02, 1., .84, .56, .28, .04])
def leafy(u): return _soft(u, [0, .015, .045, .12, .25, .42, .62, .80, .92, .98, 1.], [.05, .10, .14, .40, .79, 1., .97, .70, .33, .10, .02])
def eel(P, wide, clear=0., leaf=0., silver=0., inside=0., eye=1., wake=1., alpha=1., fin=1.):
    """One animal: its middle line, half its width, and what kind it is at the moment."""
    p, u = P; w = wide * ((1 - leaf) * grown(u) + leaf * leafy(u)); L = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()); return dict(n=np.column_stack([p, w, u]).astype('f4'), look=(clear, leaf, silver, inside), more=(eye, wake, alpha, fin), L=L)
@lru_cache(16)
def writing(text, size):
    """Handwriting in one stroke, after the letters that A. V. Hershey drew for plotters: (the way of the pen, which parts of it are ink), about its middle."""
    from HersheyFonts import HersheyFonts
    h = HersheyFonts(); h.load_default_font('scripts'); h.normalize_rendering(size); S = [np.array(q, 'f8') * (1, -1) for q in h.strokes_for_text(text)]; S = [q for q in S if len(q) > 1]; A = np.concatenate(S); m = (A.min(0) + A.max(0)) / 2; out, ink = [], []
    from scipy.interpolate import splprep, splev
    for q in S:
        q = q - m; d = np.concatenate([[True], np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6]); q = q[d]
        if len(q) > 3: q = np.array(splev(np.linspace(0, 1, len(q) * 6), splprep(q.T, s=len(q) * (size * .004) ** 2)[0])).T
        out.append(q); ink.append(len(q))
    w = Way(np.concatenate(out)); e = np.cumsum([0] + [len(q) for q in out]); P = np.concatenate(out); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return w, [(P[a:b], s[a:b]) for a, b in zip(e, e[1:])]

# ---------------------------------------------------------------- ink on the glass
class Ink:
    """A sheet in the camera's coordinates. Red is ink, green is the one warm accent."""
    def __init__(k, size, cam): w, h = size; k.a = np.zeros((h, w, 4), 'u1'); k.s = skia.Surface(k.a, colorType=skia.kRGBA_8888_ColorType); c = k.c = k.s.getCanvas(); c.translate(w / 2, h / 2); c.scale(h / 1080 * cam[2], h / 1080 * cam[2]); c.rotate(math.degrees(cam[3])); c.translate(-cam[0], -cam[1]); k.used = False
    def paint(k, a=1., w=0., warm=False, blur=0., cap=True):
        k.used = True; p = skia.Paint(AntiAlias=True, Color=skia.Color(0, 255, 0, int(255 * clamp(a))) if warm else skia.Color(255, 0, 0, int(255 * clamp(a))))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join); cap and p.setStrokeCap(skia.Paint.kRound_Cap)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def line(k, P, a=1., w=3., **o): 
        if len(P) > 1 and a > 0: k.c.drawPath(path(P), k.paint(a, w, **o))
    def area(k, P, a=1., **o): k.c.drawPath(path(P, True), k.paint(a, **o))
    def dot(k, x, y, r, a=1., **o): a > 0 and k.c.drawCircle(x, y, r, k.paint(a, **o))
    def text(k, tx, x, y, size, a=1., zh=False, italic=False, align=.5, w8=440, **o):
        if a <= 0: return 0
        f = font('NotoSerifSC', size, wght=w8 + 60) if zh else font('NewsreaderItalic' if italic else 'Newsreader', size, wght=w8, opsz=clamp(size * .75, 6, 72)); w = f.measureText(tx); k.c.drawString(tx, x - w * align, y, f, k.paint(a, **o)); return w
    def eels(k, L, a=1.):
        """Many small ones, each a tapering stroke: (points, half width)."""
        for P, w in L:
            u = np.linspace(0, 1, len(P)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; m = np.stack([-d[:, 1], d[:, 0]], 1) * (w * grown(u))[:, None]; k.area(np.concatenate([P + m, (P - m)[::-1]]), a)
def path(P, close=False): q = skia.Path(); q.addPoly([skia.Point(float(x), float(y)) for x, y in P], close); return q
def cloud(k, t, level, y0):
    """Mud that has been stirred up: thick below, thinning out above in slow billows."""
    import cv2
    h, w = k.a.shape[:2]; X, Y = np.meshgrid(np.linspace(0, 16, 320), np.linspace(0, 9, 180)); q = 0.; v = np.zeros_like(X); u = X * 1.
    for i in range(6): f = .55 * 1.75 ** i; a = i * 2.2 + .5; v = v + np.sin(f * (u * math.cos(a) + Y * math.sin(a)) + t * (.22 + .07 * i) + i * 3.1 + 1.4 * q) / 1.5 ** i; q = np.sin(f * .7 * (Y - u * .4) + i - t * .15)
    d = np.clip((Y / 9 - y0) * 3.2 + v * .27, 0, 1); d = d * d * (3 - 2 * d) * level; m = cv2.GaussianBlur(cv2.resize(d.astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 5); np.maximum(k.a[..., 0], (np.clip(m, 0, 1) * 250).astype('u1'), out=k.a[..., 0])
def upto(P, s, S): 
    """The part of a drawn stroke that the pen has reached."""
    return P[:int(np.searchsorted(s, S))]

# ---------------------------------------------------------------- the light in the tray, one for each chapter: (in the middle, at the edge, the colour of ink)
LIGHT = dict(night=((.30, .46, .40), (.035, .085, .085), (.05, .10, .10)), clear=((1.02, 1.08, 1.03), (.50, .70, .70), (.055, .10, .13)), mud=((1.16, .86, .46), (.40, .22, .085), (.13, .065, .03)), steel=((1.04, 1.02, 1.08), (.52, .55, .68), (.10, .085, .15)),
             sea=((.70, 1.02, 1.06), (.13, .40, .52), (.020, .10, .16)), river=((1.05, 1.02, .66), (.38, .44, .17), (.09, .10, .04)), grey=((.86, .90, .92), (.40, .46, .50), (.08, .10, .12)), off=((0., 0., 0.), (0., 0., 0.), (0., 0., 0.)))
def mixglow(a, b, u): return tuple(mixv(x, y, u) for x, y in zip(LIGHT[a] if isinstance(a, str) else a, LIGHT[b] if isinstance(b, str) else b))

# ---------------------------------------------------------------- the renderer
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
_g = {}
def gl(size):
    import moderngl
    if not _g: c = _g['c'] = moderngl.create_standalone_context(require=430); _g['p'] = c.program(vertex_shader=VERT, fragment_shader=(HERE / 'water.glsl').read_text('utf8')); _g['v'] = c.vertex_array(_g['p'], []); _g['n'] = c.buffer(reserve=16 * 96 * 24, dynamic=True); _g['e'] = c.buffer(reserve=64 * 24, dynamic=True); _g['sz'] = {}
    if size not in _g['sz']: c = _g['c']; t = c.texture(size, 4); t.repeat_x = t.repeat_y = False; o = c.texture(size, 3); _g['sz'][size] = t, o, c.framebuffer([o])
    return _g
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
@lru_cache(4)
def _band(size):
    w, h = size; y = np.arange(int(h * .80), h)[:, None] / h; x = np.abs(np.arange(w)[None] / w - .5); e = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1)); return e(.815, .855, y) * (1 - e(.36, .47, x))
def water(cam=(0., 0., 1., 0.), glow='clear', eels=(), draw=None, time=0., ripple=1., lampk=1., lampat=(0., 0.), dust=1., bubbles=9, net=.16, fade=1., dim=1., veil=0., size=(W, H)):
    """One picture. draw(ink) puts ink on the glass; eels is a list of animals."""
    g = gl(size); p = g['p']; tex, out, fb = g['sz'][size]; k = Ink(size, cam)
    if draw: draw(k); k.s.flushAndSubmit() if hasattr(k.s, 'flushAndSubmit') else None
    if veil > 0 and draw: a = _band(size); k.a[-len(a):, :, 0] = (k.a[-len(a):, :, 0] * (1 - .86 * veil * a)).astype('u1')
    tex.write(k.a.tobytes()); tex.build_mipmaps(max_level=2) if False else None; tex.use(0); nodes, heads, n = [], b'', 0
    for e in eels:
        q = e['n']; lo, hi = (q[:, :2] - q[:, 2:3]).min(0), (q[:, :2] + q[:, 2:3]).max(0); nodes.append(q); heads += np.array([*e['look'], *e['more'], *lo, *hi], 'f4').tobytes() + np.array([n, len(q), int(e['L']), 0], 'i4').tobytes(); n += len(q)
    if nodes: g['n'].orphan(); g['n'].write(np.concatenate(nodes).tobytes()); g['e'].write(heads)
    g['n'].bind_to_storage_buffer(0); g['e'].bind_to_storage_buffer(1); G = LIGHT[glow] if isinstance(glow, str) else glow
    put(p, res=(float(size[0]), float(size[1])), cam=tuple(map(float, cam)), T=float(time), ripple=ripple, net=net, lampk=lampk, dust=dust, bubbles=float(bubbles), fade=fade, dim=dim, lampat=tuple(map(float, lampat)), glow0=G[0], glow1=G[1], inkc=G[2], ink=0, eels=len(eels)); fb.use(); g['v'].render(vertices=3)
    return np.frombuffer(fb.read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions
CAP, CAP2 = (250, 252, 249), (226, 236, 234)
INK, INK2 = (18, 36, 44), (34, 56, 64)                         # on a bright tray the captions are ink as well
@lru_cache(6)
def _cap(en, zh, bright):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, w8 in ((en, 'Newsreader', 42, INK if bright else CAP, 48, 540), (zh, 'NotoSerifSC', 33, INK2 if bright else CAP2, 104, 600)):
        f = font(name, size, wght=w8, **({'opsz': 20} if name == 'Newsreader' else {})); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((18, .55), (6, .55)) if bright else ((18, .75), (8, .8), (3, .8)): p = skia.Paint(AntiAlias=True, Color=skia.Color(*((236, 244, 242) if bright else (4, 16, 20)), int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + (0 if bright else 1.5), f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    from scenes import bright
    s = at(t)
    for i, l in enumerate(s.lines):
        for j, q in enumerate(l['caps']):
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh'], bright(s.id, i, j)); b = im[912:1062]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

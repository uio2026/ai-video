"""The picture machine: the timeline, the grown slime at any moment, the plate and what lies on it, the renderer with its depth of field, type and captions."""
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

from land import *
import cv2
# ---------------------------------------------------------------- the slime at any moment
_s = {}
def grown():
    if not _s: from slime import mesh; z = np.load(HERE / 'build/slime.npz'); _s.update(mesh()); _s.update({k: z[k] for k in z.files}); _s['ab'] = _s['E'][:, 0], _s['E'][:, 1]
    return _s
def between(A, t): g = grown(); i = min(max(int(np.searchsorted(g['t'], t, 'right')) - 1, 0), len(g['t']) - 1); j = min(i + 1, len(g['t']) - 1); u = 0. if i == j else clamp((t - g['t'][i]) / (g['t'][j] - g['t'][i])); return A[i].astype('f4') * (1 - u) + A[j].astype('f4') * u
@lru_cache(4)
def body(t):
    """The tubes at t: both ends, the radius at each, and how far along the body they lie; and how thick the skin is at each knot. Tubes are taut: every knot is
    drawn towards its neighbours, the more the thicker the tube between them, so a chain of short pieces becomes a smooth curve."""
    g = grown(); a, b = g['ab']; d = between(g['D'], t) / 65535.; D = d ** 4 * 1.4; r = np.where(D > 3e-4, .0042 + .098 * np.minimum(D, 1.6) ** .60, 0.); P = g['P']; n = len(P); k = np.nonzero(r > 0)[0]; i, j = a[k], b[k]; w = D[k] ** .8 + 1e-3; X = P.copy(); W = np.bincount(i, w, n) + np.bincount(j, w, n) + 1e-9; big = np.where((P[:, 0] > MX - .4) & (P[:, 0] < MX + 9.2), .07, .30); pin = np.zeros(n, bool); pin[:40] = True
    for _ in range(26):
        Y = np.stack([np.bincount(i, w * X[j, c], n) + np.bincount(j, w * X[i, c], n) for c in (0, 1)], 1) / W[:, None]; Y = np.where((W > 1e-8)[:, None], .35 * X + .65 * Y, X); off = Y - P; l = np.hypot(*off.T); Y = P + off * np.minimum(1, big / np.maximum(l, 1e-9))[:, None]; Y[pin] = P[pin]; X = Y
    q = r[k]; w = q ** 5; m = (np.bincount(i, w * q, n) + np.bincount(j, w * q, n)) / (np.bincount(i, w, n) + np.bincount(j, w, n) + 1e-30); ra, rb = np.minimum(m[i], q * 1.2), np.minimum(m[j], q * 1.2)
    # at each knot, the direction in which most of it runs: there the pieces of a tube meet without a corner
    d = X[j] - X[i]; l = np.hypot(*d.T) + 1e-9; u = d / l[:, None]; w = q ** 4; c2, s2 = u[:, 0] ** 2 - u[:, 1] ** 2, 2 * u[:, 0] * u[:, 1]; A = np.bincount(i, w * c2, n) + np.bincount(j, w * c2, n); B = np.bincount(i, w * s2, n) + np.bincount(j, w * s2, n); S_ = np.bincount(i, w, n) + np.bincount(j, w, n) + 1e-30; an, sure = np.arctan2(B, A) / 2, np.hypot(A, B) / S_; T_ = np.stack([np.cos(an), np.sin(an)], 1)
    def lean(e): c = (T_[e] * u).sum(1); v = T_[e] * np.sign(c)[:, None]; k_ = np.clip((np.abs(c) - .25) / .4, 0, 1) * np.clip((sure[e] - .3) / .4, 0, 1); return (u * (1 - k_[:, None]) + v * k_[:, None]) * l[:, None]
    ma, mb = lean(i), lean(j); H_ = [((2 * v ** 3 - 3 * v ** 2 + 1), (v ** 3 - 2 * v ** 2 + v), (3 * v ** 2 - 2 * v ** 3), (v ** 3 - v ** 2)) for v in np.linspace(0, 1, SUB + 1)]; C_ = [X[i] * h[0] + ma * h[1] + X[j] * h[2] + mb * h[3] for h in H_]
    return X, k, C_, ra, rb, between(g['S'], t) / 255.
SUB = 5
def trail(t): g = grown(); return np.clip((t - g['born']) / 4., 0, 1) * np.isfinite(g['born'])
# ---------------------------------------------------------------- what lies on the plate
WW, WH = 8192, int(8192 * (Y1 - Y0) / (X1 - X0))
RESULT = (('', 'Railway', 'Slime'), ('Length', '1.80', '1.75'), ('Directness', '0.85', '0.85'), ('Cut off', '4%', '14%')); ROWS = [(29.75, 7.7 - 1.10 * i) for i in range(4)]
@lru_cache(1)
def print_():
    """Everything written on the plate: black on the paper label, white on the agar."""
    a = np.zeros((WH, WW, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); k = WW / (X1 - X0); c.scale(k, k); c.translate(-X0, Y1)
    def tx(q, x, y, size, col=skia.ColorWHITE, w=600, fn='Figtree', al=0., turn=0.): f = font(fn, 100, wght=w); l = f.measureText(q) * size / 70; c.save(); c.translate(x, -y); c.rotate(turn); c.translate(-l * al, 0); c.scale(size / 70, size / 70); c.drawString(q, 0, 0, f, skia.Paint(AntiAlias=True, Color=col)); c.restore()
    PAPER, WHITE, DARK = skia.Color(0, 0, 255), skia.Color(255, 0, 0), skia.Color(0, 0, 0); x, y, w, h = TITLE; tx('It Has No Idea', x, y + .32, .74, PAPER, 700, al=.5); tx('它什么都不知道', x, y - 1.04, .64, PAPER, 600, 'NotoSansSC', .5)
    tx('2000', MX - .06, MY + 9.34, .46, DARK, 700); tx('2010', 47.2, -7.6, .60, DARK, 700)
    for n, dx, dy, al, col in (('Tokyo', -.50, -.12, 1, WHITE), ('Yokohama', -.34, -.42, 1, WHITE), ('Chiba', .36, .22, 0, WHITE), ('Utsunomiya', .38, .06, 0, WHITE), ('Kofu', -.05, .48, .5, WHITE), ('Mito', .34, .12, 0, WHITE), ('Choshi', .10, .62, .3, DARK), ('Takasaki', -.42, .02, 1, WHITE), ('Odawara', .42, -.42, 0, DARK), ('Tateyama', .62, -.34, 0, DARK)): tx(n, TOWN[n][0] + dx, TOWN[n][1] + dy, .28, col, 650, al=al)
    for k_, (lx, ly) in enumerate(ROWS):
        r_ = RESULT[k_]; tx(r_[0], lx - 2.66, ly - .17, .34, PAPER, 600); tx(r_[1], lx + .66, ly - .17, .38 if k_ else .32, PAPER, 700, al=.5); tx(r_[2], lx + 2.14, ly - .17, .38 if k_ else .32, PAPER, 700, al=.5)
    return a
@lru_cache(1)
def lines():
    a = np.zeros((WH, WW), 'u1'); k = WW / (X1 - X0)
    for L in rails():
        if len(L) > 1: cv2.polylines(a, [np.round(np.stack([(L[:, 0] - X0) * k, (Y1 - L[:, 1]) * k], 1) * 16).astype('i4')], False, 255, int(.085 * k), cv2.LINE_AA, 4)
    m = cv2.resize(cv2.GaussianBlur(dark().astype('f4'), (0, 0), 6), (WW, WH)); return (a * np.clip(m * 3, 0, 1)).astype('u1')
def solids(t, food, strips=(), blade=None):
    """Flakes of oats, the walls of the maze and the label, as quads: x, y, half length, half width, angle, height, kind, round."""
    o = [(TITLE[0], TITLE[1], TITLE[2] / 2, TITLE[3] / 2, .03, .012, 3., 0.)]; o += [((a + c) / 2, (b + d) / 2, abs(c - a) / 2 + WALL, abs(d - b) / 2 + WALL, 0., .17, 2., .25) for a, b, c, d in WALLS]; R = np.random.default_rng(3)
    def flake(x, y, k, t0): u = clamp((t - t0) / .5); return [(x, y, (.27 + .05 * R.random()) * k, (.21 + .04 * R.random()) * k, R.uniform(0, 3), .085 + .5 * (1 - u) ** 2, 1., 1.)] if t >= t0 else [R.random(), R.random(), R.random()][:0]
    for q, k, t0 in ((START, 1.1, -9), (ENTRY, 1.1, food['both'] - .5), (EXIT, 1.1, food['both'] - .2), (AFTER, 1.1, food['after'])): o += flake(*q, k, t0)
    for n, q in TOWN.items(): o += flake(*q, 1.25 if n == 'Tokyo' else .72, -9)
    for (x, y), u in zip(ROWS, strips): o += [(x, y, 2.95 * u, .47, (.012, -.008, .006, -.01)[ROWS.index((x, y))], .012, 3., 0.)] if u > .02 else []
    if blade: o += [(blade[0], blade[1], 1.9, .17, blade[2], .26, 5., 0.)]
    return np.array(o, 'f4')
@lru_cache(1)
def food():
    from slime import moments
    return moments()['food']
# ---------------------------------------------------------------- the renderer
LENS = """#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res; uniform float focus, aper;
float coc(float z){ return clamp(aper * abs(1. - focus / z) * res.y / 1080., 0., 26. * res.y / 1080.); }
float hh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec2 px = 1. / res, u = gl_FragCoord.xy * px; vec4 m = texture(img, u); float c0 = coc(m.a); vec3 s = m.rgb; float w = 1.; float R = 26. * res.y / 1080., rot = 0.;
  for (int i = 1; i < 128; i++){ float r = sqrt(float(i) / 128.) * R, a = float(i) * 2.39996 + rot; vec2 q = u + vec2(cos(a), sin(a)) * r * px; vec4 t = texture(img, q); float c = coc(t.a); if (t.a > m.a) c = min(c, c0 * 1.5); float k = smoothstep(r - 1., r + 1., c); s += t.rgb * k; w += k; }
  o = vec4(s / w, 1.); }"""
POST = """#version 430
out vec4 o; uniform sampler2D img, b1, b2; uniform vec2 res; uniform float fade, seed, expo, down;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21) + seed); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 curve(vec3 x){ x = max(x, 0.); return x * (1. + x * .10) / (1. + x * .98); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = (texture(img, u).rgb + texture(b1, u).rgb * .05 + texture(b2, u).rgb * .04) * expo; vec2 q = u - .5; c *= 1. - dot(q, q) * .55; c *= mix(1., down, smoothstep(.27, .03, u.y));
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(curve(c), c * curve(vec3(l)) / max(l, 1e-4), .32); c = clamp(c * 1.06, 0., 1.) * fade; c = pow(c, vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .25); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.6 / 255.); o = vec4(c, 1.); }"""
BLUR = """#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += min(max(k - cut, 0.), 4.) * w; s += w; } o = vec4(c / s, 1.); }"""
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
TV = """#version 430
in vec4 e; in vec4 f; uniform vec3 rect; out vec2 q; flat out vec3 k; out float s; void main(){ vec2 a = e.xy, b = e.zw, d = b - a; float l = max(length(d), 1e-5); d /= l; vec2 m = vec2(-d.y, d.x); float R = max(f.x, f.y), u = (gl_VertexID & 1) == 0 ? -R : l + R, v = (gl_VertexID >> 1) == 0 ? -R : R; q = vec2(u, v); k = vec3(l, f.x, f.y); s = f.z + (f.w - f.z) * clamp(u / l, -9., 9.); vec2 p = a + d * u + m * v; gl_Position = vec4((p.x - rect.x) / rect.z * 2., (p.y - rect.y) / (rect.z * .5625) * 2., 0., 1.); }"""
TF = """#version 430
in vec2 q; flat in vec3 k; in float s; out vec4 o; void main(){ float u = clamp(q.x / k.x, 0., 1.), r = mix(k.y, k.z, u), d = length(vec2(q.x - u * k.x, q.y)); if (d > r) discard; float h = sqrt(r * r - d * d); o = vec4(h * 1.15, s, q.y / r, r); gl_FragDepth = 1. - clamp(h, 0., .99); }"""
SV = """#version 430
in vec4 a; in vec4 b; uniform vec3 rect; out vec2 q; flat out vec4 k; void main(){ vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; q = c * a.zw; k = vec4(a.zw, b.yz); float g = b.x; vec2 p = a.xy + mat2(cos(g), sin(g), -sin(g), cos(g)) * q; gl_Position = vec4((p.x - rect.x) / rect.z * 2., (p.y - rect.y) / (rect.z * .5625) * 2., 0., 1.); }"""
SF_ = """#version 430
in vec2 q; flat in vec4 k; out vec4 o; void main(){ float h; if (k.w < 1.5) { vec2 u = q / k.xy; float an = atan(u.y, u.x), r = dot(u, u) + .05 * sin(an * 3. + k.x * 90.) + .035 * sin(an * 7. + k.y * 50.); if (r > 1.) discard; h = k.z * (smoothstep(1., .55, r) * .75 + .25) * smoothstep(1., .90, r) * (1. - .42 * exp(-u.y * u.y * 130.) * smoothstep(.75, .3, abs(u.x)) + .035 * sin(q.x * 47. + 2.6 * sin(q.y * 31. + k.x * 40.)) * sin(q.y * 53. + 2. * sin(q.x * 23.))); } else { float e = min(k.x - abs(q.x), k.y - abs(q.y)); if (k.w > 4.5) { float edge = k.y - max(q.x - k.x * .30, 0.) * .42; e = min(e, edge - q.y); if (e < 0.) discard; h = k.z * (.62 + .38 * smoothstep(-k.y, k.y * .4, q.y)) * smoothstep(0., .02, e); } else h = k.z * smoothstep(0., k.w < 2.5 ? .045 : .004, e); } o = vec4(h, k.w, 0., 1.); gl_FragDepth = 1. - clamp(h, 0., .99); }"""
FV = """#version 430
in vec2 p; in vec2 v; uniform vec3 rect; out vec2 w; void main(){ w = v; gl_Position = vec4((p.x - rect.x) / rect.z * 2., (p.y - rect.y) / (rect.z * .5625) * 2., 0., 1.); }"""
FF = """#version 430
in vec2 w; out vec4 o; void main(){ o = vec4(w, 0., 1.); }"""
SOFT = """#version 430
uniform sampler2D a; uniform vec2 res, dir; uniform float only; out vec4 o; void main(){ vec2 u = gl_FragCoord.xy / res; vec4 s = vec4(0.); float w = 0.; for (int i = -10; i <= 10; i++){ float k = exp(-float(i * i) / 32.); s += k * texture(a, u + dir * float(i)); w += k; } s /= w; vec4 m = texture(a, u); o = only > .5 ? vec4(s.r, m.gba) : s; }"""
LF = """#version 430
uniform sampler2D a, b; uniform vec2 res, dir; uniform float first; out float o; void main(){ vec2 u = gl_FragCoord.xy / res; float s = 0., w = 0.; for (int i = -8; i <= 8; i++){ float k = exp(-float(i * i) / 20.); vec2 q = u + dir * float(i); s += k * (first > .5 ? max(texture(a, q).r, texture(b, q).r) : texture(a, q).r); w += k; } o = s / w; }"""
_g = {}
HW, HH = 4096, 2304
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); P = lambda f, v=VERT: c.program(vertex_shader=v, fragment_shader=f); _g['p'] = [P(f) for f in (LENS, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['sz'] = {}; g = grown()
        m = _g['main'] = P('#version 430\n' + (HERE / 'slime.glsl').read_text('utf8')); _g['mv'] = c.vertex_array(m, []); _g['low'] = P(LF); _g['lv'] = c.vertex_array(_g['low'], []); _g['soft'] = P(SOFT); _g['ov'] = c.vertex_array(_g['soft'], [])
        _g['tube'] = P(TF, TV); _g['tb'] = c.buffer(reserve=32 * SUB * len(g['E'])); _g['tv'] = c.vertex_array(_g['tube'], [(_g['tb'], '4f 4f/i', 'e', 'f')]); _g['sol'] = P(SF_, SV); _g['sb'] = c.buffer(reserve=32 * 400); _g['sv'] = c.vertex_array(_g['sol'], [(_g['sb'], '4f 4f/i', 'a', 'b')])
        _g['skin'] = P(FF, FV); _g['kb'] = c.buffer(reserve=16 * len(g['P'])); _g['ib'] = c.buffer(g['T'].astype('i4').tobytes()); _g['kv'] = c.vertex_array(_g['skin'], [(_g['kb'], '2f 2f', 'p', 'v')], _g['ib'])
        T = _g['shared'] = {}; _g['maps'] = {}
        T['world'] = c.texture((WW, WH), 4, print_().tobytes()); T['line_'] = c.texture((WW, WH), 1, lines().tobytes()); lt = np.ascontiguousarray((np.dstack([cv2.GaussianBlur(1 - dark().astype('f4'), (0, 0), 5.), *relief()]) * 255).astype('u1')); T['light_'] = c.texture(lt.shape[1::-1], 4, lt.tobytes(), alignment=1)
        for t in T.values(): t.repeat_x = t.repeat_y = False
        for k in ('world', 'line_'): T[k].build_mipmaps(); T[k].filter = (9987, 9729); T[k].anisotropy = 8.
    return _g
def maps(g, big):
    """The height maps that one picture is made from; twice as fine when a large part of the plate is in view."""
    if big not in g['maps']:
        c = g['c']; w, h = HW * (1 + big), HH * (1 + big); F = lambda w, h, n: c.texture((w, h), n, dtype='f4'); T = dict(tubes=F(w, h, 4), film_=F(w // 2, h // 2, 2), f1=F(w // 2, h // 2, 2), t1=F(w, h, 4), solid=F(w, h, 2), l1=F(w // 4, h // 4, 1), low=F(w // 4, h // 4, 1)); dp = c.depth_renderbuffer((w, h))
        for t in T.values(): t.repeat_x = t.repeat_y = False
        g['maps'][big] = {**T, **g['shared']}, {k: c.framebuffer([v], dp if k in ('tubes', 'solid') else None) for k, v in T.items()}, w, h
    return g['maps'][big]
def buffers(g, w, h):
    if (w, h) not in g['sz']:
        c = g['c']; F = lambda a, b: c.texture((a, b), 4, dtype='f2'); X = [F(w, h), F(w, h)] + [F(max(w // k, 8), max(h // k, 8)) for k in (6, 6, 24, 24)]; o = c.texture((w, h), 3)
        for t in X: t.repeat_x = t.repeat_y = False
        g['sz'][(w, h)] = dict(X=X, o=o, fx=[c.framebuffer([t]) for t in X], fo=c.framebuffer([o]))
    return g['sz'][(w, h)]
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def footprint(eye, to, fov, asp):
    """The part of the plate that the picture shows, as the middle and the width of a 16:9 rectangle."""
    f = to - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1] if abs(f[2]) < .999 else [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f); k = math.tan(math.radians(fov) / 2); Q = []
    for a in (-1, 1):
        for b in (-1, 1): d = f + r * a * k * asp + u * b * k; Q.append((eye + d * eye[2] / max(-d[2], .12))[:2])
    Q = np.array(Q); a, b = Q.min(0), Q.max(0); c = (a + b) / 2; return float(c[0]), float(c[1]), float(max((b - a)[0], (b - a)[1] / .5625) * 1.04)
LAMPC, AMB = (1.95, 1.52, 1.02), (.30, .30, .46)
def shoot(t, eye, to, fov=30., rail=0., reveal=0., strips=(), blade=None, dusk=0., az=150., el=26., aper=4., focus=None, expo=1., fade=1., down=1., size=(W, H), lampc=LAMPC, amb=AMB):
    """One picture of the plate at the moment t of the film."""
    import moderngl
    g = gl(); c = g['c']; w, h = size; b = buffers(g, w, h); eye, to = np.array(eye, 'f8'), np.array(to, 'f8'); rect = footprint(eye, to, fov, w / h); T, F, hw, hh = maps(g, int(rect[2] > 48)); X, k, C_, ra, rb, S = body(round(t, 4)); G = grown(); i, j = G['ab'][0][k], G['ab'][1][k]; s = G['reach']
    beat = lambda n: 1 + .10 * np.sin(2 * np.pi * t / 2.6 - s[n] * 1.1); ra, rb = ra * beat(i), rb * beat(j); far = np.maximum(ra, rb) > min(rect[2] * .0003, .0105); ra, rb = np.maximum(ra, rect[2] * .00036), np.maximum(rb, rect[2] * .00036);      # from far away, thin tubes are drawn a little wider than they are
    v = np.linspace(0, 1, SUB + 1); E = np.concatenate([np.column_stack([C_[m][far], C_[m + 1][far], *((ra + (rb - ra) * w_)[far] for w_ in v[m:m + 2]), *((s[i] + (s[j] - s[i]) * w_)[far] for w_ in v[m:m + 2])]) for m in range(SUB)]).astype('f4')
    if len(E): g['tb'].write(E.tobytes())
    g['kb'].write(np.column_stack([X, S, trail(t)]).astype('f4').tobytes()); so = solids(t, food(), strips, blade); g['sb'].write(so.tobytes()); c.enable(moderngl.DEPTH_TEST)
    F['tubes'].use(); F['tubes'].clear(0., 0., 0., 0., depth=1.); put(g['tube'], rect=rect); len(E) and g['tv'].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=len(E)); F['solid'].use(); F['solid'].clear(0., 0., 0., 0., depth=1.); put(g['sol'], rect=rect); g['sv'].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=len(so)); c.disable(moderngl.DEPTH_TEST)
    F['film_'].use(); F['film_'].clear(0., 0., 0., 0.); put(g['skin'], rect=rect); g['kv'].render(moderngl.TRIANGLES)
    for a1, b1, sg, only in (('film_', 'f1', .10, 0.), ('tubes', 't1', .006, 1.)):                          # the skin without the corners of its mesh, and tubes without joints
        st = sg / 4 / rect[2]; T[a1].use(0); F[b1].use(); z = F[b1].size; put(g['soft'], a=0, res=(float(z[0]), float(z[1])), dir=(st, 0.), only=only); g['ov'].render(vertices=3); T[b1].use(0); F[a1].use(); put(g['soft'], dir=(0., st / .5625)); g['ov'].render(vertices=3)
    T['tubes'].use(0); T['solid'].use(1); F['l1'].use(); put(g['low'], a=0, b=1, first=1., res=(hw / 4., hh / 4.), dir=(1.6 / (hw // 4), 0.)); g['lv'].render(vertices=3); T['l1'].use(0); F['low'].use(); put(g['low'], first=0., dir=(0., 1.6 / (hh // 4))); g['lv'].render(vertices=3)
    f = (to - eye) / np.linalg.norm(to - eye); D = float(np.linalg.norm(to - eye)); focus = focus or D; e, a_ = math.radians(el), math.radians(az); L = (to[0] + 90 * math.cos(e) * math.cos(a_), to[1] + 90 * math.cos(e) * math.sin(a_), 90 * math.sin(e)); m = g['main']
    for n, k_ in enumerate(('tubes', 'film_', 'solid', 'low', 'world', 'light_', 'line_')): T[k_].use(n); put(m, **{k_: n})
    put(m, rect=rect, plate=(X0, X1, Y0, Y1), res=(float(w), float(h)), eye=tuple(eye.tolist()), fwd=tuple(f.tolist()), fov=math.radians(fov), lamp=tuple(map(float, L)), lampc=tuple(map(float, lampc)), amb=tuple(map(float, amb)), dusk=float(dusk), steps=int(clamp(34 * 14 / rect[2], 30, 110)), stream=.55 * math.sin(2 * math.pi * t / 9.), rail=float(rail), reveal=float(reveal), tokyo=tuple(map(float, TOWN['Tokyo'])))
    Y, Fx = b['X'], b['fx']; q, V = g['p'], g['v']; res = (float(w), float(h)); Y[0].filter = (9728, 9728); Fx[0].use(); g['mv'].render(vertices=3); Y[0].use(0); Fx[1].use(); put(q[0], img=0, res=res, focus=float(focus), aper=float(aper)); V[0].render(vertices=3)
    for src, a1, c1, cut in ((1, 2, 3, 1.1), (3, 4, 5, 0.)):
        Y[src].use(0); Fx[a1].use(); z = Fx[a1].size; put(q[1], img=0, res=(float(z[0]), float(z[1])), dir=(1 / z[0], 0.), cut=cut); V[1].render(vertices=3); Y[a1].use(0); Fx[c1].use(); put(q[1], dir=(0., 1 / z[1]), cut=0.); V[1].render(vertices=3)
    b['fo'].use(); [x.use(i) for i, x in enumerate((Y[1], Y[3], Y[5]))]; put(q[2], img=0, b1=1, b2=2, res=res, fade=fade, seed=(t * 7.13) % 1, expo=expo, down=down); V[2].render(vertices=3); return np.frombuffer(b['fo'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- captions: the white of the paper labels, on the dark agar
CAP = (243, 238, 228)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((230, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.translate(0, 62)
    for tx, name, size, y, w8 in ((en, 'Figtree', 38, 48, 560), (zh, 'NotoSansSC', 33, 104, 500)):
        f = font(name, size, wght=w8); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((34, .55), (14, .62), (4, .60)): p = skia.Paint(AntiAlias=True, Color=skia.Color(16, 9, 24, int(255 * al)), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=blur * .55); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*CAP)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[850:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

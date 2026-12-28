"""The picture machine: the timeline, pressing things into paper, the lamp, the renderer with its depth of field, type and captions."""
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

# ---------------------------------------------------------------- pressing things into paper
import cv2
from dots import *
AW, AH = 2560, 1440
class Press:
    """Shapes in millimetres, y upwards, on a part of the sheet that is as wide as the picture. Four layers, each with its own height in time."""
    def __init__(s, rect): s.rect = rect; s.k = AW / rect[2]; s.out = np.zeros((AH, AW, 4), 'f4'); s.ink = None
    def _canvas(s): a = np.zeros((AH, AW, 4), 'u1'); s._s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s._s.getCanvas(); c.scale(s.k, s.k); c.translate(s.rect[2] / 2 - s.rect[0], s.rect[2] * .28125 + s.rect[1]); return a, c
    def add(s, layer, draw, high=.40, bevel=.55):
        """draw(c, line, fill) puts shapes on the canvas (y downwards there, so use -y); the paper rises inside them, with a soft edge."""
        a, c = s._canvas(); draw(c, lambda w: skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); m = a[..., 3]
        d = cv2.distanceTransform((m > 127).astype('u1'), cv2.DIST_L2, 5) / s.k; h = np.sin(np.clip(d / bevel, 0, 1) * np.pi / 2) * high; h = cv2.GaussianBlur(h, (0, 0), max(.10 * s.k, .8)); q = s.out[..., layer]; s.out[..., layer] = np.where(np.abs(h) > np.abs(q), h, q); return s
    def text(s, layer, tx, x, y, size, high=.40, bevel=.45, name='Atkinson', wght=600, align=.5):
        f = font(name, 100, wght=wght); w = f.measureText(tx) * size / 100
        def d(c, line, fill): c.save(); c.translate(x - w * align, -y); c.scale(size / 100, size / 100); c.drawString(tx, 0, 0, f, fill); c.restore()
        return s.add(layer, d, high, bevel)
    def write(s, draw): a, c = s._canvas(); draw(c); s.ink = a.copy(); return s
_art = {}
def art(key, rect, make):
    """What make(press) puts into the paper, once for each key."""
    if key not in _art:
        if len(_art) > 5: _art.pop(next(iter(_art)))
        p = Press(rect); make(p); _art[key] = (key, p)
    return _art[key]
def punch(t, t0): """How far a dot has come up: quickly, a little too far, and back."""; u = (t - t0) / .16; return 0. if u <= 0 else 1. if u >= 2.4 else min(1., u) * (1 + .22 * math.sin(math.pi * min(u, 2.4) / 2.4) * (u > .5))
@lru_cache(1)
def cotton():
    """A tile of paper: long hairs of cotton, pressed flat."""
    n = 1024; a = np.zeros((n, n, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.clear(skia.Color(128, 128, 128)); R = np.random.default_rng(5)
    for i in range(5200):
        x, y, d, l, b = R.uniform(0, n), R.uniform(0, n), R.uniform(0, 6.3), R.uniform(30, 130), R.normal(0, .8); v = int(np.clip(R.normal(128, 50), 5, 250)); p = skia.Paint(AntiAlias=True, Color=skia.Color(v, v, v, 90), Style=skia.Paint.kStroke_Style, StrokeWidth=float(R.uniform(2., 6.)), StrokeCap=skia.Paint.kRound_Cap)
        for ox in ((0, -n) if x > n - 270 else (0, n) if x < 270 else (0,)):
            for oy in ((0, -n) if y > n - 270 else (0, n) if y < 270 else (0,)): q = skia.Path(); q.moveTo(x + ox, y + oy); q.quadTo(x + ox + math.cos(d) * l, y + oy + math.sin(d) * l, x + ox + math.cos(d) * l + math.cos(d + b) * l, y + oy + math.sin(d) * l + math.sin(d + b) * l); c.drawPath(q, p)
    o = a[..., 0].astype('f4'); o = cv2.GaussianBlur(np.pad(o, 16, 'wrap'), (0, 0), 1.6)[16:-16, 16:-16]; return np.clip((o - o.mean()) / o.std() * .17 + .5, 0, 1).astype('f4')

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
HV = """#version 430
in vec4 d; uniform vec3 rect; out vec2 q; out float h; void main(){ vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; q = c; h = d.z; vec2 p = d.xy + c * d.w; gl_Position = vec4((p.x - rect.x) / rect.z * 2., (p.y - rect.y) / (rect.z * .5625) * 2., 0., 1.); }"""
HF = """#version 430
in vec2 q; in float h; out float o; void main(){ float r = dot(q, q); if (r > 1.) discard; o = h * pow(1. - r, 1.15); }"""
BF = """#version 430
uniform sampler2D a; uniform vec4 amp; uniform vec2 res; out float o; void main(){ vec2 u = gl_FragCoord.xy / res; o = dot(texture(a, vec2(u.x, 1. - u.y)), amp); }"""
LF = """#version 430
uniform sampler2D a; uniform vec2 res, dir; out float o; void main(){ vec2 u = gl_FragCoord.xy / res; float s = 0., w = 0.; for (int i = -8; i <= 8; i++){ float k = exp(-float(i * i) / 20.); s += k * texture(a, u + dir * float(i)).r; w += k; } o = s / w; }"""
_g = {}
HW, HH = 4096, 2304
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); P = lambda f, v=VERT: c.program(vertex_shader=v, fragment_shader=f); _g['p'] = [P(f) for f in (LENS, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['sz'] = {}
        m = _g['main'] = P('#version 430\n' + (HERE / 'paper.glsl').read_text('utf8')); _g['mv'] = c.vertex_array(m, []); _g['base'] = P(BF); _g['bv'] = c.vertex_array(_g['base'], []); _g['low'] = P(LF); _g['lv'] = c.vertex_array(_g['low'], []); _g['dot'] = P(HF, HV); _g['buf'] = c.buffer(reserve=16 * 6000); _g['dv'] = c.vertex_array(_g['dot'], [(_g['buf'], '4f/i', 'd')])
        F = lambda w, h, n: c.texture((w, h), n, dtype='f4'); H, l1, l2 = _g['H'] = F(HW, HH, 1), F(HW // 4, HH // 4, 1), F(HW // 4, HH // 4, 1); _g['fH'] = [c.framebuffer([t]) for t in (H, l1, l2)]; _g['art'] = F(AW, AH, 4); _g['ink'] = c.texture((AW, AH), 4); _g['key'] = None
        for t in (H, l1, l2, _g['art'], _g['ink']): t.repeat_x = t.repeat_y = False
        w = cotton(); t = _g['fib'] = c.texture(w.shape[::-1], 1, w.tobytes(), dtype='f4'); t.build_mipmaps(); t.anisotropy = 8.
    return _g
def buffers(g, w, h):
    if (w, h) not in g['sz']:
        c = g['c']; F = lambda a, b: c.texture((a, b), 4, dtype='f2'); X = [F(w, h), F(w, h)] + [F(max(w // k, 8), max(h // k, 8)) for k in (6, 6, 24, 24)]; o = c.texture((w, h), 3)
        for t in X: t.repeat_x = t.repeat_y = False
        g['sz'][(w, h)] = dict(X=X, o=o, fx=[c.framebuffer([t]) for t in X], fo=c.framebuffer([o]))
    return g['sz'][(w, h)]
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
# the lamp and the shade, by the hour: (light, shade)
NOON, LAMP, SCHOOL, EVENING, OFFICE, MODERN = ((1.20, 1.10, .95), (.21, .245, .315)), ((1.62, 1.10, .60), (.17, .165, .24)), ((1.08, 1.12, 1.16), (.20, .22, .27)), ((1.55, .98, .56), (.155, .175, .29)), ((1.25, 1.08, .86), (.20, .23, .30)), ((1.22, 1.20, 1.20), (.21, .23, .29))
WARM, COOL = NOON
def shoot(rect, eye, to, art=None, amp=(1, 1, 1, 1), dots=(), el=14., az=140., aim=None, far=190., lampc=WARM, amb=COOL, level=0., pool=None, poolk=(.35, .10, 1.), ink=0., sheet=(-1e4, 1e4, -1e4, 1e4), hours=None, fov=30., aper=4., focus=None, expo=1., fade=1., size=(W, H), time=0., grain=1., down=1., dim=1.):
    """One picture. dots are (x, y, height, radius); the lamp stands el degrees above the paper in the direction az, far away from aim; level = 1 is the
    even light from above in which nothing shows; pool = (x, y, rx, ry) lets the lamp fall on a part of the sheet only."""
    import moderngl
    if hours: lampc, amb = hours
    g = gl(); c = g['c']; w, h = size; b = buffers(g, w, h); H, l1, l2 = g['H']; D = np.array(dots, 'f4').reshape(-1, 4)
    if art is not None and g['key'] != art[0]: g['art'].write(art[1].out.tobytes()); (art[1].ink is not None and g['ink'].write(art[1].ink.tobytes())); g['key'] = art[0]
    g['fH'][0].use(); c.clear(0., 0., 0., 0.); r3 = tuple(map(float, rect)); g['art'].use(0); put(g['base'], a=0, amp=tuple(map(float, amp)) if art is not None else (0., 0., 0., 0.), res=(float(HW), float(HH))); g['bv'].render(vertices=3)
    if len(D): g['buf'].write(D.tobytes()); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; c.blend_equation = moderngl.MAX; put(g['dot'], rect=r3); g['dv'].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=len(D)); c.disable(moderngl.BLEND); c.blend_equation = moderngl.FUNC_ADD
    for src, i, d in ((H, 1, (1.6 / (HW // 4), 0.)), (l1, 2, (0., 1.6 / (HH // 4)))): src.use(0); g['fH'][i].use(); put(g['low'], a=0, res=(float(HW // 4), float(HH // 4)), dir=d); g['lv'].render(vertices=3)
    eye, to = np.array(eye, 'f8'), np.array(to, 'f8'); f = (to - eye) / np.linalg.norm(to - eye); focus = focus or float(np.linalg.norm(to - eye)); aim = np.array(aim if aim is not None else to[:2], 'f8'); e, a_ = math.radians(el), math.radians(az); L = (float(aim[0] + far * math.cos(e) * math.cos(a_)), float(aim[1] + far * math.cos(e) * math.sin(a_)), float(far * math.sin(e)))
    m = g['main']; [t.use(i) for i, t in enumerate((H, l2, g['fib'], g['ink']))]; put(m, TOP=float(max(1.5, (D[:, 2].max() if len(D) else 0) * 1.05 + .1)), hgt=0, low=1, fib=2, ink=3, rect=r3, res=(float(w), float(h)), eye=tuple(eye.tolist()), fwd=tuple(f.tolist()), fov=math.radians(fov), lamp=L, lampc=tuple(float(v * dim) for v in lampc), amb=tuple(float(v * dim) for v in amb), dist0=float(far), flatk=float(level), inked=float(ink), pool=tuple(map(float, pool or (0, 0, 1, 1))), poolk=tuple(map(float, poolk if pool else (.3, 1., 0.))), sheet=tuple(map(float, sheet)), grain=float(grain))
    X, F = b['X'], b['fx']; q, V = g['p'], g['v']; res = (float(w), float(h)); X[0].filter = (9728, 9728); F[0].use(); g['mv'].render(vertices=3); X[0].use(0); F[1].use(); put(q[0], img=0, res=res, focus=float(focus), aper=float(aper)); V[0].render(vertices=3)
    for src, a1, c1, cut in ((1, 2, 3, 1.1), (3, 4, 5, 0.)):
        X[src].use(0); F[a1].use(); z = F[a1].size; put(q[1], img=0, res=(float(z[0]), float(z[1])), dir=(1 / z[0], 0.), cut=cut); V[1].render(vertices=3); X[a1].use(0); F[c1].use(); put(q[1], dir=(0., 1 / z[1]), cut=0.); V[1].render(vertices=3)
    b['fo'].use(); [t.use(i) for i, t in enumerate((X[1], X[3], X[5]))]; put(q[2], img=0, b1=1, b2=2, res=res, fade=fade, seed=(time * 7.13) % 1, expo=expo, down=down); V[2].render(vertices=3); return np.frombuffer(b['fo'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- captions: dark ink on the paper
CAP = (34, 30, 38)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((230, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.translate(0, 62)
    for tx, name, size, y, w8 in ((en, 'Atkinson', 38, 48, 620), (zh, 'NotoSansSC', 33, 104, 500)):
        f = font(name, size, wght=w8); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((34, .50), (16, .55), (5, .45)): p = skia.Paint(AntiAlias=True, Color=skia.Color(236, 226, 208, int(255 * al)), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=blur * .55); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*CAP)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[850:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

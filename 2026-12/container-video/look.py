"""The picture machine: the timeline, the box and its light (worked out by bake.py), stencilled words, the renderer and the captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
GRID, LO, CELL = (128, 48, 48), (-1.7, -1.56, -.28), .0625            # the grid that holds the bounced light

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

# ---------------------------------------------------------------- paint and light, a pair for each chapter
def _n(*v): v = np.array(v); return tuple((v / np.linalg.norm(v)).tolist())
GREY, RED, OCHRE, SEA, ORANGE, BLUE, SLATE, GREEN, ROSE, CREAM = (.33, .36, .37), (.40, .085, .045), (.78, .43, .035), (.025, .23, .25), (.80, .20, .02), (.09, .30, .56), (.17, .19, .215), (.055, .28, .10), (.74, .22, .28), (.66, .63, .54)
DAY = dict(sund=_n(-.74, .20, .50), sunc=(3.6, 3.3, 2.85), skyt=(.20, .42, .78), skyh=(.72, .82, .90))
LOW = dict(sund=_n(-.90, -.20, .30), sunc=(3.7, 2.7, 1.7), skyt=(.30, .45, .70), skyh=(.95, .80, .62))
HIGH = dict(sund=_n(-.60, -.17, .62), sunc=(3.7, 3.5, 3.1), skyt=(.17, .40, .80), skyh=(.70, .82, .92))
GLOOM = dict(sund=_n(-.7, .2, .5), sunc=(0., 0., 0.), skyt=(.40, .44, .50), skyh=(.56, .60, .64))
# name: (number of the set, paint, light, the state in which its bounced light is worked out)
SETS = {'cold': (0, GREY, DAY, (0, 0, 0)), 'hold': (1, RED, LOW, (.815, 0, 0)), 'lorry': (2, OCHRE, HIGH, (.5, 0, 0)), 'ideal': (3, SEA, DAY, (1, 0, 0)), 'corner': (4, ORANGE, LOW, (0, 1, 0)), 'length': (5, BLUE, LOW, (0, 0, 0)),
        'docks': (6, SLATE, GLOOM, (1.02, 0, 0)), 'ports': (7, GREEN, DAY, (0, 0, 0)), 'shop': (8, ROSE, HIGH, (0, 0, 0)), 'shut': (0, CREAM, HIGH, (0, 0, 0)), 'end': (0, GREY, DAY, (0, 0, 0))}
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
DW = 1400
@lru_cache(8)
def stencil(key, h):
    """Words to spray on the box, 2.8 metres wide and h high: a tuple of (text, middle in metres (0 is the middle of the box, to the right), baseline above the bottom, size, face, widest)."""
    k = DW / 2.8; a = np.zeros((round(h * k), DW, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, x, y, z, fc, wide in key:
        f = font('BigShouldersStencil', z * k, wght=800) if fc == 'S' else font('BarlowSemi', z * k) if fc == 'B' else font('NotoSansSC', z * k, wght=800); w = f.measureText(tx)
        if wide and w > wide * k: f.setSize(z * k * wide * k / w); w = wide * k
        c.drawString(tx, DW / 2 + x * k - w / 2, (h - y) * k, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    return a[::-1].copy()

# ---------------------------------------------------------------- the renderer
POST = '''#version 430
out vec4 o; uniform sampler2D img, b1, b2, b3; uniform vec2 res; uniform float fade, seed, down;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21) + seed); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 curve(vec3 x){ x = max(x, 0.); return x * (1. + x * .13) / (1. + x * .90); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = texture(img, u).rgb + texture(b1, u).rgb * .045 + texture(b2, u).rgb * .035 + texture(b3, u).rgb * .030; vec2 q = u - .5; c *= 1. - dot(q, q) * .38; c *= mix(1., down, smoothstep(.30, .04, u.y));
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(curve(c), c * curve(vec3(l)) / max(l, 1e-4), .45); c = clamp(c * 1.12, 0., 1.) * fade; c = pow(c, vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .22); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.5 / 255.); o = vec4(c, 1.); }'''
BLUR = '''#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += max(k - cut, 0.) * w; s += w; } o = vec4(c / s, 1.); }'''
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
_g = {}
def gl(w, h):
    import moderngl
    if 'c' not in _g:
        c = _g['c'] = moderngl.create_standalone_context(); P = lambda f: c.program(vertex_shader=VERT, fragment_shader=f); T = lambda f: (HERE / f).read_text('utf8'); _g['p'] = [P('#version 430\n' + T('box.glsl') + T('picture.glsl')), P(BLUR), P(POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['vol'] = {}
    if _g.get('size') != (w, h):
        c = _g['c']; T = lambda a, b: c.texture((a, b), 4, dtype='f2'); _g['size'] = (w, h); _g['t'] = [T(w, h)] + [T(max(w // k, 8), max(h // k, 8)) for k in (4, 4, 12, 12, 36, 36)]; _g['o'] = c.texture((w, h), 3); _g['one'] = c.texture((w, h), 4, dtype='f4'); _g['fone'] = c.framebuffer([_g['one']])
        for t in _g['t']: t.repeat_x = t.repeat_y = False
        _g['f'] = [c.framebuffer([t]) for t in _g['t']]; _g['fo'] = c.framebuffer([_g['o']])
    return _g
def volume(g, name):
    """The light that bake.py has worked out, for one time of day, with or without the ten things."""
    V = g['vol']
    if name not in V:
        if len(V) > 5: V.pop(next(iter(V))).release()
        t = V[name] = g['c'].texture3d((GRID[0], GRID[1], GRID[2] * 6), 4, np.load(HERE / f'build/light/{name}.npy').tobytes(), dtype='f2'); t.repeat_x = t.repeat_y = t.repeat_z = False
    return V[name]
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
EYE, LOOK, FOV = (-2.62, 0., 1.30), (0., 0., 1.27), 50.                          # the camera stands here, and stays here until the last picture
def box(name, doors=(1.62, 1.62), act=(0., 0., 0.), time=0., paint=None, turnbar=0., eye=EYE, look=LOOK, fov=FOV, expo=.80, fade=1., wide=0., colour=0., seaz=0., text=None, high=2.5, at_=(0., 0.), reach=(-9., -9.), ink=0., inkc=(.80, .79, .74), sunk=1., throwx=0., spp=4, size=(W, H), down=.80, light=None):
    """One picture of the set `name`. text is a stencil(), its bottom middle at_ (to the right, up), sprayed on whatever faces us at a depth within reach."""
    g = gl(*size); p, b, q = g['p']; V = g['v']; num, col, L, _ = SETS[name]; L = light or L; f = np.array(look) - np.array(eye); f = tuple((f / np.linalg.norm(f)).tolist())
    if text is not None:
        if g.get('txt') != id(text): g['rel'] = g['c'].texture((text.shape[1], text.shape[0]), 4, text.tobytes()); g['rel'].build_mipmaps(); g['rel'].anisotropy = 8.; g['rel'].repeat_x = g['rel'].repeat_y = False; g['txt'] = id(text)
        g['rel'].use(2)
    volume(g, name).use(0); put(p, vol=0, decal=2, n=GRID, lo=LO, cell=CELL, res=tuple(map(float, size)), eye=tuple(map(float, eye)), fwd=f, fov=math.radians(fov), expo=expo, scene=num, doors=tuple(map(float, doors)), T=time, turnbar=turnbar, act=act[0], act2=act[1], act3=act[2], paint=paint or col, wide=wide, colour=colour, seaz=seaz, open_=ss(.0, 1.5, (doors[0] + doors[1]) / 2), sunk=sunk, rect=(1.4 - at_[0], at_[1], -1.4 - at_[0], at_[1] + high), reach=reach, ink=ink if text is not None else 0., inkc=inkc, throwx=throwx, spp=spp, **L)
    X, F = g['t'], g['f']; put(p, first=3); p['pass'].value = 0; g['fone'].use(); V[0].render(vertices=3); g['one'].use(3); p['pass'].value = 1; F[0].use(); V[0].render(vertices=3)
    for i, cut in ((0, 1.1), (1, 0.), (2, 0.)):
        src = X[0] if i == 0 else X[2 * i]
        for j, d in ((0, (1., 0.)), (1, (0., 1.))):
            fb = F[1 + 2 * i + j]; (src if j == 0 else X[1 + 2 * i]).use(0); w, h = fb.size; fb.use(); put(b, img=0, res=(float(w), float(h)), dir=(d[0] / w, d[1] / h), cut=cut if j == 0 else 0.); V[1].render(vertices=3)
    g['fo'].use(); [t.use(i) for i, t in enumerate((X[0], X[2], X[4], X[6]))]; put(q, img=0, b1=1, b2=2, b3=3, res=tuple(map(float, size)), fade=fade, seed=(time * 7.13) % 1, down=down); V[2].render(vertices=3)
    return np.frombuffer(g['fo'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions
CAP, CAP2 = (250, 250, 247), (226, 228, 228)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, w8 in ((en, 'Barlow', 39, CAP, 48, 0), (zh, 'NotoSansSC', 33, CAP2, 104, 500)):
        f = font(name, size, **(dict(wght=w8) if w8 else {})); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((16, .80), (7, .80), (2.5, .75)): p = skia.Paint(AntiAlias=True, Color=skia.Color(12, 13, 15, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[912:1062]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

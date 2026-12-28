"""The picture machine: the timeline, the way through the house, light (baked by bake.py), relief on the walls, the renderer and the captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
from script import PLACES
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
GRID, LO, CELL = (352, 64, 64), (-3., -4., -.5), .125            # the grid that holds the bounced light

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

# ---------------------------------------------------------------- the way through the house
def floor(x): return 0. if x < 14.4 else 2. * (x - 14.4) / 3.8 if x < 18.2 else 2. if x < 30.5 else 2. + 2.6 * (x - 30.5) / 3.24 if x < 33.74 else 4.6
# (stop, x, y, what one looks at): whole numbers are the ten places, seen on the way in and on the way back
IN = [(0, -4.4, .30, (.3, 0, 1.25)), (1, -2.45, .34, (.3, -.08, 1.05)), (1.5, .25, .43, (3., -.05, 1.35)), (2, 1.25, .22, (3.7, -.22, 1.42)), (2.6, 4.2, 0, (6.3, -.9, 1.1)), (2.8, 4.65, .12, (6.35, -1.2, .9)), (3, 5.0, .72, (6.35, -1.55, .72)), (3.6, 8.7, 0, (11.4, .5, 1.0)), (3.8, 9.15, -.12, (11.5, .8, .95)), (4, 9.6, -1.0, (11.55, .98, .92)), (4.5, 12.4, -.70, (16.3, .1, 1.3)), (5, 14.15, -.30, (16.35, .40, 1.42)),
      (5.5, 17.4, -.42, (20.3, -.25, 3.5)), (5.8, 18.95, .05, (20.4, -.9, 3.35)), (6, 19.3, .85, (20.45, -1.5, 3.22)), (6.6, 22.2, 0, (24.6, .9, 3.1)), (7, 22.55, -.45, (24.5, 1.55, 2.72)), (7.6, 27.2, 0, (29, -.7, 3.1)), (7.8, 27.85, .12, (29., -1.2, 3.)), (8, 28.3, .92, (29.05, -1.5, 2.92)), (8.6, 29.7, .1, (33, 0, 4.7)), (9, 30.35, 0, (33.0, 0, 5.15)), (9.5, 33.3, -.35, (38, 0, 5.75)), (10, 37.5, .0, (41, .0, 5.66))]
OUT = [(10, 37.5, .0, (41, .0, 5.66)), (9.6, 36.6, .4, (34.6, -3., 5.3)), (9, 35.7, .1, (33.1, 0, 5.15)), (8.5, 31.9, -.2, (29.2, -.3, 3.4)), (8.25, 30.15, .05, (29.1, -.9, 3.2)), (8, 29.75, .82, (29.0, -1.5, 2.92)), (7.5, 27.3, 0, (25, .9, 2.9)), (7, 26.6, -.60, (24.4, 1.6, 2.65)), (6.5, 22.4, 0, (20.5, -.6, 3.3)), (6.25, 22.0, .10, (20.4, -1., 3.3)), (6, 21.55, .88, (20.35, -1.5, 3.22)), (5.5, 18.7, 0, (16.6, .2, 1.7)), (5, 18.1, -.45, (16.3, .42, 1.45)),
       (4.5, 14.2, 0, (12, .7, .95)), (4.25, 13.95, -.15, (11.8, .9, .9)), (4, 13.4, -1.0, (11.55, 1.0, .92)), (3.5, 8.8, 0, (6.9, -1.1, .85)), (3.25, 8.4, .12, (6.6, -1.3, .8)), (3, 7.95, .85, (6.4, -1.6, .72)), (2.5, 4.3, 0, (2.7, -.1, 1.5)), (2, 4.05, .15, (2.4, -.15, 1.45)), (1.5, 3.0, .05, (.4, -.02, 1.15)), (1, 2.5, .02, (.2, -.05, 1.02))]
@lru_cache(4)
def _way(back):
    from scipy.interpolate import PchipInterpolator
    K = sorted(OUT if back else IN); u = np.array([k[0] for k in K]); X = np.array([(k[1], k[2], floor(k[1]) + 1.6) for k in K]); D = np.array([k[3] for k in K]) - X; yaw = np.arctan2(D[:, 1], D[:, 0]); yaw = np.unwrap(yaw); pit = np.arctan2(D[:, 2], np.hypot(D[:, 0], D[:, 1])); return PchipInterpolator(u, np.column_stack([X, yaw, pit]))
def way(u, back=False):
    """Where one stands at stop u, and where one looks."""
    x, y, _, yaw, pit = _way(back)(clamp(u, 0 if not back else 1, 10)); return dict(eye=(float(x), float(y), floor(float(x)) + 1.6), dir=(float(yaw), float(pit)))
def looking(eye, to): d = np.array(to, 'f8') - np.array(eye, 'f8'); return dict(eye=tuple(map(float, eye)), dir=(math.atan2(d[1], d[0]), math.atan2(d[2], math.hypot(d[0], d[1]))))
def between(a, b, u): return dict(eye=mixv(a['eye'], b['eye'], u), dir=mixv(a['dir'], b['dir'], u))
def sway(v, t, k=1.):
    """Nobody stands quite still."""
    y, p = v['dir']; x, q, z = v['eye']; return dict(eye=(x, q + .012 * k * math.sin(t * .7), z + .010 * k * math.sin(t * 1.1 + 1)), dir=(y + .006 * k * math.sin(t * .53 + 2), p + .004 * k * math.sin(t * .8)))

# ---------------------------------------------------------------- the four times of day
def _n(*v): v = np.array(v); return tuple((v / np.linalg.norm(v)).tolist())
LIGHT = {'morning': dict(sund=_n(-.52, -.66, .44), sunc=(3.3, 2.75, 2.15), skyt=(.36, .60, .88), skyh=(.92, .93, .90), glow=(.9, .7, .4)),
         'noon': dict(sund=_n(-.30, -.62, .62), sunc=(3.7, 3.45, 3.05), skyt=(.16, .44, .92), skyh=(.70, .87, 1.0), glow=(.25, .22, .15)),
         'late': dict(sund=_n(.40, -.86, .36), sunc=(3.9, 2.35, 1.05), skyt=(.34, .50, .74), skyh=(1.10, .80, .52), glow=(1.3, .75, .25)),
         'dusk': dict(sund=_n(.62, -.75, .015), sunc=(0., 0., 0.), skyt=(.060, .085, .26), skyh=(.62, .30, .34), glow=(.65, .24, .08))}
BAKES = [('morning', 0), ('noon', 0), ('noon', 1), ('late', 0), ('late', 1), ('dusk', 0), ('dusk', 1)]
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
@lru_cache(8)
def writing(key, size=(1400, 1400)):
    """Words for a wall: height in red (soft edges, so that light catches them), paint in green. key is a tuple of (text, x, baseline, size, Chinese)."""
    import cv2
    a = np.zeros((size[1], size[0], 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, x, y, z, zh in key: c.drawString(tx, x, y, font(*(('NotoSansSC', z) if zh else ('Commissioner', z)), wght=800 if not zh else 750), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    m = a[..., 3].astype('f4') / 255; h = cv2.GaussianBlur(m, (0, 0), 2.2) * .6 + cv2.GaussianBlur(m, (0, 0), 6) * .4; o = np.zeros((size[1], size[0], 4), 'f4'); o[..., 0] = h; o[..., 1] = cv2.GaussianBlur(m, (0, 0), 1.); return o[::-1].copy()

# ---------------------------------------------------------------- the renderer
POST = '''#version 430
out vec4 o; uniform sampler2D img, b1, b2, b3; uniform vec2 res; uniform float fade, seed, down;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21) + seed); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 curve(vec3 x){ x = max(x, 0.); return x * (1. + x * .16) / (1. + x * .92); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = texture(img, u).rgb + texture(b1, u).rgb * .045 + texture(b2, u).rgb * .035 + texture(b3, u).rgb * .030; vec2 q = u - .5; c *= 1. - dot(q, q) * .38; c *= mix(1., down, smoothstep(.30, .04, u.y));
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(curve(c), c * curve(vec3(l)) / max(l, 1e-4), .45); c = clamp(c * 1.12, 0., 1.) * fade; c = pow(c, vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .22); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.5 / 255.); o = vec4(c, 1.); }'''
BLUR = '''#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += max(k - cut, 0.) * w; s += w; } o = vec4(c / s, 1.); }'''
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
_g = {}
def gl(w, h):
    import moderngl
    if 'c' not in _g:
        c = _g['c'] = moderngl.create_standalone_context(); P = lambda f: c.program(vertex_shader=VERT, fragment_shader=f); T = lambda f: (HERE / f).read_text('utf8'); _g['p'] = [P('#version 430\n' + T('house.glsl') + T('picture.glsl')), P(BLUR), P(POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['vol'] = {}
    if _g.get('size') != (w, h):
        c = _g['c']; T = lambda a, b: c.texture((a, b), 4, dtype='f2'); _g['size'] = (w, h); _g['t'] = [T(w, h)] + [T(max(w // k, 8), max(h // k, 8)) for k in (4, 4, 12, 12, 36, 36)]; _g['o'] = c.texture((w, h), 3); _g['one'] = c.texture((w, h), 4, dtype='f4'); _g['fone'] = c.framebuffer([_g['one']])
        for t in _g['t']: t.repeat_x = t.repeat_y = False
        _g['f'] = [c.framebuffer([t]) for t in _g['t']]; _g['fo'] = c.framebuffer([_g['o']])
    return _g
def volume(g, name):
    """The light that bake.py has worked out, for one time of day, with or without the ten things."""
    V = g['vol']
    if name not in V:
        if len(V) > 3: V.pop(next(iter(V))).release()
        t = V[name] = g['c'].texture3d((GRID[0], GRID[1], GRID[2] * 6), 4, np.load(HERE / f'build/light/{name}.npy').tobytes(), dtype='f2'); t.repeat_x = t.repeat_y = t.repeat_z = False
    return V[name]
@lru_cache(8)
def _lum(name): return np.load(HERE / f'build/light/{name}-lum.npy')
def brightness(name, x): L = _lum(name); return float(np.interp((x - LO[0]) / CELL - .5, np.arange(len(L)), L))
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def exposure(eye, dir, light, on, **_):
    """How far an eye opens at this place: by the light in front of it, and less when it looks at a window."""
    yaw, pit = dir; f = (math.cos(pit) * math.cos(yaw), math.cos(pit) * math.sin(yaw)); x = eye[0] + f[0] * .9; w = on[0]; full = f'{light}-1' if light != 'morning' else 'morning-0'
    for i, e in enumerate((1.2, 4.4, 8.9, 14.2, 18.6, 22.3, 27.3, 30.4, 34.)): w = lerp(w, on[i + 1], ss(e - .9, e + .9, x))
    l = max(lerp(brightness(f'{light}-0', x), brightness(full, x), clamp(w) if light != 'morning' else 0.), .02)
    return 1.42 * l ** -.80 / (1 + 1.1 * l * l) * (1 - .50 * ss(18.4, 19.2, eye[0]) * ss(22.4, 21.8, eye[0]) * ss(.25, .75, -f[1])) * (1 - .50 * ss(28.6, 29.8, eye[0]) * ss(33.2, 32., eye[0]) * ss(.3, .7, f[0]))
def house(eye, dir, light='noon', on=(0,) * 10, door=1., time=0., fov=62., expo=None, keys_=1., fade=1., squeeze=0., shut=0., pair=(0., 0.), wall=0, rect=(0, 0, 1, 1), text=None, ink=0., rise=1., sunk=1., spp=4, size=(W, H), down=.74, gain=1.):
    """One picture. on says how much of each of the ten things is there."""
    g = gl(*size); p, b, q = g['p']; V = g['v']; yaw, pit = dir; f = (math.cos(pit) * math.cos(yaw), math.cos(pit) * math.sin(yaw), math.sin(pit)); full = f'{light}-1' if light != 'morning' else 'morning-0'
    if text is not None:
        if g.get('txt') != id(text): g['rel'] = g['c'].texture((text.shape[1], text.shape[0]), 4, text.tobytes(), dtype='f4'); g['rel'].build_mipmaps(); g['rel'].anisotropy = 8.; g['rel'].repeat_x = g['rel'].repeat_y = False; g['txt'] = id(text)
        g['rel'].use(2)
    volume(g, f'{light}-0').use(0); volume(g, full).use(1)
    if expo is None: expo = exposure(eye, dir, light, on)
    L = LIGHT[light]; put(p, volA=0, volB=1, relief=2, n=GRID, lo=LO, cell=CELL, res=tuple(map(float, size)), eye=tuple(eye), fwd=f, fov=math.radians(fov * (1 if size[0] > size[1] else 1)), expo=expo * gain, on=[float(x) for x in on], T=time, door=door, squeeze=squeeze, shut=shut, pair=pair, keys=keys_, rside=wall if text is not None else 0, rect=tuple(map(float, rect)), ink=ink, rise=rise, sunk=sunk, spp=spp, **L)
    X, F = g['t'], g['f']; put(p, first=3); p['pass'].value = 0; g['fone'].use(); V[0].render(vertices=3); g['one'].use(3); p['pass'].value = 1; F[0].use(); V[0].render(vertices=3)
    for i, cut in ((0, 1.1), (1, 0.), (2, 0.)):
        src = X[0] if i == 0 else X[2 * i]
        for j, d in ((0, (1., 0.)), (1, (0., 1.))):
            fb = F[1 + 2 * i + j]; (src if j == 0 else X[1 + 2 * i]).use(0); w, h = fb.size; fb.use(); put(b, img=0, res=(float(w), float(h)), dir=(d[0] / w, d[1] / h), cut=cut if j == 0 else 0.); V[1].render(vertices=3)
    g['fo'].use(); [t.use(i) for i, t in enumerate((X[0], X[2], X[4], X[6]))]; put(q, img=0, b1=1, b2=2, b3=3, res=tuple(map(float, size)), fade=fade, seed=(time * 7.13) % 1, down=down); V[2].render(vertices=3)
    return np.frombuffer(g['fo'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions
CAP, CAP2 = (253, 251, 246), (232, 230, 226)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, w8 in ((en, 'Commissioner', 38, CAP, 48, 560), (zh, 'NotoSansSC', 33, CAP2, 104, 500)):
        f = font(name, size, wght=w8); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((16, .72), (7, .75), (2.5, .72)): p = skia.Paint(AntiAlias=True, Color=skia.Color(24, 26, 34, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[912:1062]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

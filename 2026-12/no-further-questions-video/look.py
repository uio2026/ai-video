"""The picture machine: the timeline, how strong each light is on a given morning, the mixing of the rendered lights, the words on the wall, rain, dust and the captions."""
import json, math, re
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
from sun import sun
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def bump(t, a, b, r=.3): return ss(a, a + r, t) * (1 - ss(b - r, b, t))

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

# ---------------------------------------------------------------- the light of a morning
UNIT = dict(sky=36., glow=110., lamp=13., kitchen=8., car=35., sun=31.)            # brings each rendered light to the same middle brightness
# height of the Sun: strength and colour of the sky, the glow over the roofs, the street lamp, the Sun itself
LADDER = [(-8., (.06, (.30, .48, 1.)), (0., (1., .6, .5)), .15, 0.), (-6., (.13, (.34, .52, 1.)), (.0, (1., .58, .55)), .17, 0.), (-4.4, (.32, (.44, .62, 1.)), (.10, (1., .58, .52)), .17, 0.), (-2.6, (.50, (.55, .71, 1.)), (.22, (1., .60, .46)), .14, 0.), (-.8, (.66, (.66, .79, 1.)), (.38, (1., .64, .42)), .06, 0.),
          (.5, (.72, (.74, .84, 1.)), (.46, (1., .67, .42)), 0., .20), (2.8, (.66, (.76, .85, 1.)), (.50, (1., .70, .44)), 0., .80), (5.7, (.60, (.74, .85, 1.)), (.52, (1., .74, .48)), 0., 1.45)]
SUNC, LAMPC, KITC = (1., .60, .27), (1., .60, .28), (1., .70, .40)
def weights(day, rain=0.):
    """How strong each light is, as red, green and blue."""
    h = clamp(sun(day)[0], LADDER[0][0], LADDER[-1][0]); i = max(k for k, r in enumerate(LADDER[:-1]) if r[0] <= h); a, b = LADDER[i], LADDER[i + 1]; u = (h - a[0]) / (b[0] - a[0]); q = {}
    for n, k in (('sky', 1), ('glow', 2)): s, c = lerp(a[k][0], b[k][0], u), mixv(a[k][1], b[k][1], u); c = mixv(c, (.72, .82, .95), rain * .7); s *= 1 - rain * (.8 if n == 'glow' else .15); q[n] = np.array(c) * s * UNIT[n]
    q['lamp'] = np.array(LAMPC) * lerp(a[3], b[3], u) * UNIT['lamp'] * (day < 45); q['sun'] = np.array(SUNC) * lerp(a[4], b[4], u) * UNIT['sun'] * (day > 47); q['kitchen'] = np.array(KITC) * lerp(.22, .13, clamp((h + 7.5) / 9)) * UNIT['kitchen']; return q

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
EN = dict(wght=560, opsz=144, SOFT=0, WONK=0)
WY, WZ, WK = (1.02, 1.98), (.22, .90), 1300                                    # the part of the right wall that can be written on: metres into the hall, metres up, dots a metre
@lru_cache(4)
def wall(key):
    """Words for the wall: a tuple of (text, left edge in metres from the far end, baseline height, size, face)."""
    w, h = round((WY[1] - WY[0]) * WK), round((WZ[1] - WZ[0]) * WK); a = np.zeros((h, w, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, x, z, size, zh in key: f = font('NotoSerifSC', size * WK, wght=600) if zh else font('Fraunces', size * WK, **EN); c.drawString(tx, x * WK, (WZ[1] - z) * WK, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    return a[..., 3].copy()
def morning(n): return ((f'Day {n}', .03, .54, .235, 0), (f'第{zh_(n)}天', .045, .385, .088, 1))
def zh_(n): D = '零一二三四五六七八九'; return D[n] if n < 10 else ('' if n < 20 else D[n // 10]) + '十' + (D[n % 10] if n % 10 else '')
TITLE = (('No Further', .0, .67, .155, 0), ('Questions', .0, .505, .155, 0), ('没有问题了', .008, .365, .085, 1))

LENS, EYE, SHIFT, HR = 33., (.10, -.06, .275), (0., .030), .66

# ---------------------------------------------------------------- mixing
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
NOISE = '''float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
'''
MIX = '#version 430\n' + NOISE + '''out vec4 o; uniform sampler2D L[16]; uniform vec3 w[16]; uniform int n; uniform vec2 res; uniform sampler2D words; uniform float ink, T, rain, dust, yaw; uniform vec4 cam, wall; uniform vec3 cam2;   // cam: x, y, z of the eye, width of the picture at 1 m; cam2: shift x, y, x of the wall
uniform vec4 pane[2];
float drops(vec2 q, out vec2 d){                                                // rain that runs down the outside of the glass
  float s = 0.; d = vec2(0); for (int k = 0; k < 3; k++){ float cw = .011 + .006 * float(k); float c = floor(q.x / cw); float r = h(vec2(c, float(k) * 7.)), sp = .05 + .22 * r * r; float y = q.y + T * sp + r * 5.; float len = .10 + .25 * h(vec2(c, 3.)); float cell = floor(y / len), f = fract(y / len); if (h(vec2(c * 1.7, cell + float(k) * 13.)) < .42) continue; float x = (fract(q.x / cw) - .5 - .22 * sin(y * 40. + r * 9.)) * cw; float wd = .0011 + .0016 * r; float tail = smoothstep(.0, .12, f) * (1. - f) ; float a = exp(-x * x / (wd * wd)) * (tail * .55 + exp(-pow((f - .06) * len / .004, 2.)) * 1.2); s += a; d += vec2(-x / wd, -.6) * a; } return s; }
void main(){ vec2 u = gl_FragCoord.xy / res, v = u; float wet = 0.; vec2 px = vec2(gl_FragCoord.x, res.y - gl_FragCoord.y) * (1920. / res.x);
  if (rain > 0.) for (int k = 0; k < 2; k++){ vec4 q = pane[k]; if (px.x > q.x && px.x < q.z && px.y > q.y && px.y < q.w){ vec2 d; wet = drops(vec2(px.x, -px.y) / 790., d) * rain; v += d * rain * vec2(.004, .006); v = clamp(v, vec2(q.x + 3., 1080. - q.w + 3.) / vec2(1920., 1080.), vec2(q.z - 3., 1080. - q.y - 3.) / vec2(1920., 1080.)); } }
  vec3 c = vec3(0); for (int i = 0; i < n; i++) c += w[i] * texture(L[i], vec2(v.x, 1. - v.y)).rgb; c *= 1. - .25 * min(wet, 1.);
  vec2 k = vec2((u.x - .5) * cam.w + cam2.x, (u.y - .5) * res.y / res.x * cam.w + cam2.y); vec3 r = vec3(sin(yaw) + k.x * cos(yaw), cos(yaw) - k.x * sin(yaw), k.y); float d_ = (cam2.z - cam.x) / max(r.x, .01); vec2 q_ = vec2((wall.y - cam.y - d_ * r.y) / (wall.y - wall.x), (wall.w - cam.z - r.z * d_) / (wall.w - wall.z)), gx = dFdx(q_) * .8, gy = dFdy(q_) * .8, e_ = min(q_, 1. - q_);
  if (ink > 0. && r.x > .01) c *= 1. + textureGrad(words, clamp(q_, 0., 1.), gx, gy).r * smoothstep(0., .012, min(e_.x, e_.y)) * ink * vec3(3.3, 2.5, 2.35);
  if (dust > 0.){ vec2 p = vec2(u.x * res.x / res.y, u.y); for (int i = 0; i < 46; i++){ float f = float(i); vec2 a = vec2(h(vec2(f, 1.)), h(vec2(f, 2.))); a += vec2(.012 * T * (h(vec2(f, 3.)) - .3) + .02 * sin(T * .23 + f), .010 * T * (h(vec2(f, 4.)) - .6) + .015 * sin(T * .31 + f * 2.)); a = fract(a) * vec2(1.9, 1.1) - .05; float r = .0011 + .0030 * pow(h(vec2(f, 5.)), 3.); float e = exp(-dot(p - a, p - a) / (r * r)); if (e > .002) c += e * dust * (.5 + .5 * sin(T * .9 + f * 3.)) * (texture(L[0], vec2(.5 + .6 * (a.x / 1.78 - .5), .42)).rgb * w[0] * 1.5 + c * .7) * (.0022 / r); } }
  o = vec4(c, 1.); }'''
BLUR = '''#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += min(max(k - cut, 0.), 6.) * w; s += w; } o = vec4(c / s, 1.); }'''
POST = '#version 430\n' + NOISE + '''out vec4 o; uniform sampler2D img, b1, b2, b3; uniform vec2 res; uniform float fade, seed, down, expo;
vec3 curve(vec3 x){ x = max(x, 0.); return x * (1. + x * .055) / (1. + x * .78); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = texture(img, u).rgb + texture(b1, u).rgb * .10 + texture(b2, u).rgb * .09 + texture(b3, u).rgb * .08; c *= expo; vec2 q = u - .5; c *= 1. - dot(q, q) * .42; c *= mix(1., down, smoothstep(.17, .02, u.y));
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(curve(c), c * curve(vec3(l)) / max(l, 1e-4), .40); c = clamp(c, 0., 1.) * fade; c = pow(c, vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .28); float g = h(gl_FragCoord.xy + seed * 91.) + h(gl_FragCoord.xy + 7. + seed * 57.) - 1.; c += g * (.010 + .012 * (1. - min(l, 1.))) * smoothstep(0., .02, l + .004); o = vec4(c, 1.); }'''
_g = {}
def gl(w, h):
    import moderngl
    if 'c' not in _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['p'] = [c.program(vertex_shader=VERT, fragment_shader=f) for f in (MIX, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['tex'] = OrderedDict(); _g['words'] = {}
    if _g.get('size') != (w, h):
        c = _g['c']; T = lambda a, b: c.texture((a, b), 4, dtype='f2'); _g['size'] = (w, h); _g['t'] = [T(w, h)] + [T(max(w // k, 8), max(h // k, 8)) for k in (4, 4, 12, 12, 40, 40)]; _g['o'] = c.texture((w, h), 3)
        for t in _g['t']: t.repeat_x = t.repeat_y = False
        _g['f'] = [c.framebuffer([t]) for t in _g['t']]; _g['fo'] = c.framebuffer([_g['o']])
    return _g
def layer(g, name):
    X = g['tex']
    if name in X: X.move_to_end(name); return X[name]
    while len(X) > 44: X.popitem(last=False)[1].release()
    a = np.load(HERE / f'build/hall/{name}.npy'); t = g['c'].texture((a.shape[1], a.shape[0]), 3, a.tobytes(), alignment=1 if a.shape[1] % 4 else 2, dtype='f2'); t.repeat_x = t.repeat_y = False; X[name] = t; return t
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def project(x, y, z): d = y - EYE[1]; k = LENS / 36.; return ((x - EYE[0]) / d * k - SHIFT[0] + .5) * W, H / 2 - ((z - EYE[2]) / d * k - SHIFT[1]) * W
def _pane(z0, z1): a, b = project(-.585, 3.073, z1), project(.045, 3.073, z0); return (*a, *b)
PANES = [_pane(.274, .726), _pane(.914, 1.886)]
def mixed(layers, text=None, ink=0., T=0., rain=0., dust=.0, fade=1., expo=1., down=.80, size=(W, H), eye=EYE, lens=LENS, shift=SHIFT, yaw=0.):
    """One picture: a list of (name of a rendered light, its strength as red, green, blue), added up as light does."""
    g = gl(*size); m, b, q = g['p']; V = g['v']; layers = [(n, w) for n, w in layers if max(w) > 1e-4][:16]
    for i, (n, w) in enumerate(layers): layer(g, n).use(i)
    m['L'].value = tuple(range(16)); m['w'].value = [tuple(map(float, w)) for _, w in layers] + [(0., 0., 0.)] * (16 - len(layers))
    if text and ink > 0:
        if text not in g['words']: a = wall(text); t = g['c'].texture((a.shape[1], a.shape[0]), 1, a.tobytes(), alignment=1); t.build_mipmaps(); t.anisotropy = 8.; t.repeat_x = t.repeat_y = False; g['words'][text] = t
        g['words'][text].use(17)
    put(m, n=len(layers), res=tuple(map(float, size)), words=17, ink=float(ink) if text else 0., T=float(T), rain=float(rain), dust=float(dust), yaw=math.radians(yaw), cam=(*eye, 36. / lens * min(1., size[0] / size[1])), cam2=(shift[0] * 36. / lens, shift[1] * 36. / lens, HR - .006), wall=(*WY, *WZ), pane=PANES); X, F = g['t'], g['f']; F[0].use(); V[0].render(vertices=3)
    for i, cut in ((0, .9), (1, 0.), (2, 0.)):
        src = X[0] if i == 0 else X[2 * i]
        for j, d in ((0, (1., 0.)), (1, (0., 1.))): fb = F[1 + 2 * i + j]; (src if j == 0 else X[1 + 2 * i]).use(0); w, h = fb.size; fb.use(); put(b, img=0, res=(float(w), float(h)), dir=(d[0] / w, d[1] / h), cut=cut if j == 0 else 0.); V[1].render(vertices=3)
    g['fo'].use(); [t.use(i) for i, t in enumerate((X[0], X[2], X[4], X[6]))]; put(q, img=0, b1=1, b2=2, b3=3, res=tuple(map(float, size)), fade=fade, seed=(T * 7.13) % 1, down=down, expo=expo); V[2].render(vertices=3)
    return np.frombuffer(g['fo'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions
CAP, CAP2 = (250, 246, 236), (232, 224, 208)
@lru_cache(6)
def _cap(en, zh, sunny=False):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, ax in ((en, 'Fraunces', 38, CAP, 58, dict(wght=480, opsz=30, SOFT=0, WONK=0)), (zh, 'NotoSerifSC', 31, CAP2, 108, dict(wght=600))):
        f = font(name, size, **ax); w = f.measureText(tx)
        if w > 1640: f.setSize(size * 1640 / w); w = 1640
        for blur, al in ((26, 1.), (20, .9), (12, .9), (6, .85), (2.5, .8)) if sunny else ((18, .80), (8, .75), (2.5, .70)): p = skia.Paint(AntiAlias=True, Color=skia.Color(10, 12, 13, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh'], at(t).id == 'end'); b = im[922:1072]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

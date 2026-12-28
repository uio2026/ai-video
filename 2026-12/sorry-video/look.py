"""The picture machine: the timeline, poses of the pieces, light, the renderer with its depth of field, shadows of hands, type and captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; HALF = 13.6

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

# ---------------------------------------------------------------- poses: (x, y, z, and a turn as a quaternion w, x, y, z)
def qmul(a, b): w, x, y, z = a; W_, X, Y, Z = b; return np.array([w * W_ - x * X - y * Y - z * Z, w * X + x * W_ + y * Z - z * Y, w * Y - x * Z + y * W_ + z * X, w * Z + x * Y - y * X + z * W_])
def turn(axis, deg): a = math.radians(deg) / 2; v = np.asarray(axis, 'f8'); return np.array([math.cos(a), *(math.sin(a) * v / np.linalg.norm(v))])
def mat3(q): w, x, y, z = np.asarray(q, 'f8') / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
def pose(x=0., y=0., z=0., *turns):
    """A pose from a place and (axis, degrees) turns, the first one first."""
    q = np.array([1., 0, 0, 0])
    for a, d in turns: q = qmul(turn(a, d), q)
    return np.array([x, y, z, *q])
def after(P, L): """The pose L, given in the frame of the pose P."""; return np.array([*(P[:3] + mat3(P[3:]) @ L[:3]), *qmul(P[3:], L[3:])])
def blend(a, b, u):
    p = lerp(a[:3], b[:3], u); c = float(np.dot(a[3:], b[3:])); q = b[3:] * (1 if c >= 0 else -1); c = min(abs(c), 1.); th = math.acos(c)
    r = lerp(a[3:], q, u) if th < 1e-3 else (math.sin((1 - u) * th) * a[3:] + math.sin(u * th) * q) / math.sin(th); return np.array([*p, *(r / np.linalg.norm(r))])
@lru_cache(None)
def fall(name): return np.load(HERE / f'build/plate/{name}.npy').astype('f8')
def falling(name, t, rate):
    """The six poses t seconds into a recorded fall."""
    A = fall(name); k = clamp(t * rate, 0, len(A) - 1.001); i = int(k); return [blend(a, b, k - i) for a, b in zip(A[i], A[i + 1])]
@lru_cache(1)
def shape():
    """The map of the pieces with the way to the nearest crack as a seventh sheet, and the middle and the reach of every piece."""
    from plate import height
    S = np.load(HERE / 'build/plate/map.npy').astype('f4'); n = S.shape[1]; k = (np.arange(n) + .5) / n * 2 * HALF - HALF; x, y = np.meshgrid(k, k); r = np.hypot(x, y); mid, rad = [], []
    for i in range(6): m = (S[i] < 0) & (r < 13); P = np.stack([x[m], y[m], height(r[m])], 1); c = (P.min(0) + P.max(0)) / 2; mid.append(c); rad.append(float(np.linalg.norm(P - c, axis=1).max()) + .35)
    return np.concatenate([S, np.abs(S).min(0)[None]]).astype('f2'), np.array(mid), np.array(rad)
WHOLE = [pose()] * 6
def together(P): return [P] * 6

# ---------------------------------------------------------------- shadows of people: ink on a sheet that stands between the lamp and the table
@lru_cache(4)
def _sheet(key):
    a = np.zeros((512, 512, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.translate(256, 256); c.scale(512 / 120, 512 / 120); blur, S = key; p = skia.Paint(AntiAlias=True, Color=skia.ColorBLACK, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    for w, P in S:
        q = skia.Path(); q.moveTo(*P[0]); [q.quadTo(*((np.array(a_) + np.array(b_)) / 2).tolist(), *b_) if False else q.lineTo(*b_) for a_, b_ in zip(P, P[1:])]; p.setStrokeWidth(w); c.drawPath(q, p)
    return a.copy()
def arm(x, y, ang, grip=0., elbow=26., blur=1.3, side=1):
    """A forearm with a hand: the hand is at (x, y), and the arm comes from the direction ang. grip closes the fingers."""
    a = math.radians(ang); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); f = lambda u, v: tuple((np.array([x, y]) + R @ np.array([u, v * side])).round(2).tolist()); S = [(8.4, [f(9, 0), f(elbow, 1.5), f(elbow + 40, 9)]), (6.2, [f(4.6, 0), f(10, .3)]), (8.2, [f(1.8, .3), f(3.6, .2)])]
    for i, (v, l) in enumerate(((-3.1, 6.4), (-1.0, 7.6), (1.2, 7.3), (3.2, 5.6))): l *= 1 - .45 * grip; S.append((1.9, [f(.8, v * .95), f(-l * .55, v * 1.12), f(-l, v * (1.18 - .25 * grip))]))
    S.append((2.2, [f(4.4, 3.6), f(.6, 6.1), f(-2.8 + grip, 6.4 - 1.5 * grip)])); return blur, tuple((w, tuple(P)) for w, P in S)
def head(x, y, blur=2.6): return blur, ((17., ((x, y), (x + .1, y + 5.))), (9., ((x, y - 8), (x, y - 16))), (15., ((x - 14, y - 24), (x, y - 20), (x + 14, y - 24))), (22., ((x - 14, y - 34), (x + 14, y - 34))))
@lru_cache(4)
def writing(key):
    """Words in blue under the glaze: a tuple of (text, x, baseline, size, Chinese) on a square of 1000."""
    a = np.zeros((1000, 1000, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, x, y, z, zh in key: f = font(*(('NotoSerifSC', z) if zh else ('Young', z)), **(dict(wght=700) if zh else {})); c.drawString(tx, x - f.measureText(tx) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    return a[::-1].copy()

# ---------------------------------------------------------------- the light: evening, night, and a grey morning that gets brighter
LIGHT = dict(evening=dict(lamp=(-26., 30., 58.), lampc=(2.2, 1.54, .96), lampr=7., amb=(.105, .095, .105), ambh=(.080, .058, .042), day=0.),
             night=dict(lamp=(-46., 26., 26.), lampc=(1.55, 1.02, .56), lampr=5., amb=(.040, .048, .075), ambh=(.026, .024, .028), day=0.),
             dawn=dict(lamp=(-120., 95., 95.), lampc=(1.22, 1.23, 1.26), lampr=22., amb=(.24, .27, .32), ambh=(.17, .17, .18), day=.55),
             morning=dict(lamp=(-120., 85., 92.), lampc=(1.95, 1.72, 1.42), lampr=20., amb=(.34, .37, .42), ambh=(.27, .25, .23), day=1.))
def mixlight(a, b, u): A, B = LIGHT[a], LIGHT[b]; return {k: mixv(A[k], B[k], u) if isinstance(A[k], tuple) else lerp(A[k], B[k], u) for k in A}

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
vec3 curve(vec3 x){ x = max(x, 0.); return x * (1. + x * .14) / (1. + x * .82); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = (texture(img, u).rgb + texture(b1, u).rgb * .05 + texture(b2, u).rgb * .04) * expo; vec2 q = u - .5; c *= 1. - dot(q, q) * .55; c *= mix(1., down, smoothstep(.27, .03, u.y));
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(curve(c), c * curve(vec3(l)) / max(l, 1e-4), .45); c = clamp(c * 1.10, 0., 1.) * fade; c = pow(c, vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .25); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.6 / 255.); o = vec4(c, 1.); }"""
BLUR = """#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += min(max(k - cut, 0.), 4.) * w; s += w; } o = vec4(c / s, 1.); }"""
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
_g = {}
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['main'] = {}; _g['p'] = [c.program(vertex_shader=VERT, fragment_shader=f) for f in (LENS, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['sz'] = {}
        S, mid, rad = shape(); t = _g['map'] = c.texture_array((S.shape[2], S.shape[1], 7), 1, S.tobytes(), dtype='f2'); t.repeat_x = t.repeat_y = False; _g['mid'] = [tuple(m) for m in mid.tolist()]; _g['rad'] = rad.tolist()
        _g['gobo'] = c.texture((512, 512), 4); _g['dec'] = c.texture((1000, 1000), 4); _g['key'] = [None, None]
    return _g
def program(g, need):
    if need not in g['main']:
        T = lambda f: (HERE / f).read_text('utf8'); p = g['c'].program(vertex_shader=VERT, fragment_shader='#version 430\n' + ''.join(f'#define {n}\n' for n in need) + T('table.glsl') + T('picture.glsl')); g['main'][need] = p, g['c'].vertex_array(p, [])
    return g['main'][need]
def buffers(g, w, h):
    if (w, h) not in g['sz']:
        c = g['c']; F = lambda a, b, n=4: c.texture((a, b), n, dtype='f4' if n == 1 else 'f2'); A, D = F(w, h), F(w, h, 1); X = [F(w, h), F(w, h)] + [F(max(w // k, 8), max(h // k, 8)) for k in (6, 6, 24, 24)]; o = c.texture((w, h), 3)
        A.filter = D.filter = (9728, 9728)
        for t in X: t.repeat_x = t.repeat_y = False
        g['sz'][(w, h)] = dict(A=A, D=D, X=X, o=o, f0=c.framebuffer([A, D]), fx=[c.framebuffer([t]) for t in X], fo=c.framebuffer([o]))
    return g['sz'][(w, h)]
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def shoot(eye, to, P, light, need=(), fov=30., focus=None, aper=16., expo=1., fade=1., on=(1,) * 6, whole=0, broken=1., gobo=None, goboz=24., gobok=.94, words=None, inked=1., tail=None, size=(W, H), spp=4, time=0., down=.62, roll=0., **u):
    """One picture. P are the poses of the six pieces, light a dictionary from LIGHT, and need names the things that stand on the table."""
    g = gl(); w, h = size; b = buffers(g, w, h); p, va = program(g, tuple(need)); eye = np.array(eye, 'f8'); to = np.array(to, 'f8'); f = (to - eye) / np.linalg.norm(to - eye); focus = focus or float(np.linalg.norm(to - eye))
    if gobo is not None and g['key'][0] != gobo: g['gobo'].write(_sheet(gobo).tobytes()); g['key'][0] = gobo
    if words is not None and g['key'][1] != words: g['dec'].write(writing(words).tobytes()); g['dec'].build_mipmaps(); g['key'][1] = words
    [t.use(i) for i, t in ((0, g['map']), (3, g['gobo']), (4, g['dec']))]
    v = dict(tedge=90., matx=0., lump=0., glue=0., tape=0., newp=(0., 0., 0.), bottle=(0., 0., 0.), mug=(27., 21., 0.), mugtilt=(0., 0., 0., 0.), tapes=0.); v.update(u); v.update(light)
    if 'fpos' in p: p['fpos'].value = [tuple(map(float, q[:3])) for q in P]
    if 'frot' in p: p['frot'].write(np.stack([mat3(q[3:]) for q in P]).astype('f4').tobytes())
    if tail is not None and 'tail' in p: p['tail'].value = [tuple(map(float, q)) for q in tail]
    k = 2 * math.atan(math.tan(math.radians(fov) / 2)); put(p, cracks=0, first=1, first2=2, gobo=3, decal=4, fmid=g['mid'], frad=g['rad'], fon=[float(x) for x in on], whole=whole, broken=broken, T=time, res=(float(w), float(h)), eye=tuple(eye.tolist()), fwd=tuple(f.tolist()), fov=k, spp=spp, goboz=goboz, gobok=gobok if gobo is not None else 0., words=inked if words is not None else 0., tailon=1. if tail is not None else 0., **v)
    p['pass'].value = 0; b['f0'].use(); va.render(vertices=3); b['A'].use(1); b['D'].use(2); p['pass'].value = 1; b['fx'][0].use(); va.render(vertices=3); X, F = b['X'], b['fx']; q, V = g['p'], g['v']; res = (float(w), float(h))
    X[0].use(0); F[1].use(); put(q[0], img=0, res=res, focus=float(focus), aper=float(aper)); V[0].render(vertices=3)
    for src, a_, c_, cut in ((1, 2, 3, .9), (3, 4, 5, 0.)):
        X[src].use(0); F[a_].use(); z = F[a_].size; put(q[1], img=0, res=(float(z[0]), float(z[1])), dir=(1 / z[0], 0.), cut=cut); V[1].render(vertices=3); X[a_].use(0); F[c_].use(); put(q[1], dir=(0., 1 / z[1]), cut=0.); V[1].render(vertices=3)
    b['fo'].use(); [t.use(i) for i, t in enumerate((X[1], X[3], X[5]))]; put(q[2], img=0, b1=1, b2=2, res=res, fade=fade, seed=(time * 7.13) % 1, expo=expo, down=down); V[2].render(vertices=3); return np.frombuffer(b['fo'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- captions, in the colours of the glaze
CAP, CAP2 = (246, 247, 245), (196, 212, 236)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, w8 in ((en, 'Figtree', 38, CAP, 48, 560), (zh, 'NotoSansSC', 33, CAP2, 104, 500)):
        f = font(name, size, wght=w8); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((18, .85), (8, .9), (3, .85)): p = skia.Paint(AntiAlias=True, Color=skia.Color(30, 20, 14, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[912:1062]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

"""The picture machine: the timeline, the clock in the sky, the walker's steps, the renderer with its depth of field, needlework, type and captions."""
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

# ---------------------------------------------------------------- the walker
import land as LD
from land import path, ground, load, CREST
STEP = 1.5                                                         # metres for two steps
def slope(y): return float(path(y + .05) - path(y - .05)) / .1
@lru_cache(None)
def _length(name):
    y = np.arange(-44, 284, .25); z = np.array([ground(name, float(path(v)), v) for v in y]); d = np.sqrt(np.diff(path(y)) ** 2 + np.diff(y) ** 2 + np.diff(z) ** 2); return y, np.concatenate([[0], np.cumsum(d)])
def on_path(name, y, side=0.):
    """Place and heading at a distance along the path."""
    x = float(path(y)) + side; return (x, y, ground(name, x, y) - .02, math.atan2(-slope(y), 1.))
def walker(name, y, going=1., head=0., side=0., turn=0., sit=0.):
    L = _length(name); p = on_path(name, y, side); return dict(sit=sit, wpos=(*p[:3], p[3] + turn), walk=(float(np.interp(y, *L)) / STEP * 2 * math.pi, going, head))
def at_ground(name, x, y, heading=0.): return (x, y, ground(name, x, y) - .02, heading)
def flag(name, x, y, k=1.): return (x, y, ground(name, x, y) - .1, k)

# ---------------------------------------------------------------- the light: it is noon when the walk begins, and nobody says that it gets late
DAY = [(0., dict(el=54., az=-66., sunc=(3.05, 2.82, 2.38), skyt=(.24, .55, .95), skyb=(.86, 1.02, 1.08), hazec=(.80, .96, 1.04), amb=.92, sunr=16.)),
       (.45, dict(el=42., az=-62., sunc=(3.15, 2.78, 2.18), skyt=(.28, .56, .90), skyb=(.98, 1.02, .98), hazec=(.90, .96, .94), amb=.88, sunr=16.)),
       (.72, dict(el=25., az=-60., sunc=(3.50, 2.55, 1.50), skyt=(.36, .54, .80), skyb=(1.28, 1.02, .74), hazec=(1.12, .94, .72), amb=.80, sunr=14.)),
       (1., dict(el=10., az=-50., sunc=(3.90, 1.95, .80), skyt=(.40, .40, .68), skyb=(1.55, .86, .50), hazec=(1.32, .78, .52), amb=.80, sunr=11.))]
def daylight(u, **over):
    a, b = next(((p, q) for p, q in zip(DAY, DAY[1:]) if u <= q[0]), DAY[-2:]); k = clamp((u - a[0]) / (b[0] - a[0])); L = {n: mixv(a[1][n], b[1][n], k) if isinstance(a[1][n], tuple) else lerp(a[1][n], b[1][n], k) for n in a[1]}; L.update(over)
    e, z = math.radians(L.pop('el')), math.radians(L.pop('az')); L['sun'] = (math.cos(e) * math.sin(z), math.cos(e) * math.cos(z), math.sin(e)); return L
def hour(t):
    """How late it is in the film: 0 at noon, 1 at sunset."""
    return clamp(t / timeline()['duration']) ** .92

# ---------------------------------------------------------------- wool and needlework
@lru_cache(1)
def wool():
    """A tile of short, curved hairs, felted together."""
    f = HERE / 'build/land/wool.npy'
    if f.exists(): return np.load(f)
    n = 1024; a = np.zeros((n, n, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.clear(skia.Color(110, 110, 110)); R = np.random.default_rng(1)
    for i in range(15000):
        x, y, d, l, b = R.uniform(0, n), R.uniform(0, n), R.uniform(0, 6.3), R.uniform(30, 105), R.normal(0, .9); v = int(np.clip(R.normal(118, 58), 5, 250)); p = skia.Paint(AntiAlias=True, Color=skia.Color(v, v, v, 150), Style=skia.Paint.kStroke_Style, StrokeWidth=float(R.uniform(1.1, 3.)), StrokeCap=skia.Paint.kRound_Cap)
        u = (math.cos(d) * l, math.sin(d) * l); w = (math.cos(d + b) * l, math.sin(d + b) * l)
        for ox in ((0, -n) if x > n - 220 else (0, n) if x < 220 else (0,)):
            for oy in ((0, -n) if y > n - 220 else (0, n) if y < 220 else (0,)): q = skia.Path(); q.moveTo(x + ox, y + oy); q.quadTo(x + ox + u[0], y + oy + u[1], x + ox + u[0] + w[0], y + oy + u[1] + w[1]); c.drawPath(q, p)
    o = a[..., 0].astype('f4') / 255; o = (o - o.mean()) / o.std() * .19 + .5; np.save(f, np.clip(o, 0, 1).astype('f4')); return np.clip(o, 0, 1).astype('f4')
class Cloth:
    """A sheet for needlework over a part of the land, in metres, with y ahead: thread, letters and patches."""
    def __init__(s, box, n=2048): s.box = box; w, h = box[1] - box[0], box[3] - box[2]; s.k = n / max(w, h); s.size = (int(w * s.k), int(h * s.k)); s.a = np.zeros((s.size[1], s.size[0], 4), 'u1'); s.sf = skia.Surface(s.a, colorType=skia.kRGBA_8888_ColorType); s.c = s.sf.getCanvas(); s.c.scale(s.k, s.k); s.c.translate(-box[0], box[3])
    def paint(s, col, a=1., w=0): p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(x * 255) for x in col], int(255 * clamp(a)))); (w and (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(w), p.setStrokeCap(skia.Paint.kRound_Cap))); return p
    def stitch(s, a, b, col, w=.22, al=1.): s.c.drawLine(a[0], -a[1], b[0], -b[1], s.paint((.16, .20, .14), .35 * al, w * 1.7)); s.c.drawLine(a[0], -a[1], b[0], -b[1], s.paint(col, al, w))
    def text(s, tx, x, y, size, col, al=1., wght=800, edge=None, zh=False):
        f = font('NotoSansSC' if zh else 'Bricolage', 200, wght=wght); w = f.measureText(tx); k = size / 200; s.c.save(); s.c.translate(x - w * k / 2, -y); s.c.scale(k, k); g = s.paint((.12, .16, .10), .40 * al); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); s.c.drawString(tx, 5, 9, f, g); s.c.drawString(tx, 0, 0, f, s.paint(col, al))
        if edge: q = skia.TextBlob; p = s.paint(edge, al, 3.2); p.setPathEffect(skia.DashPathEffect.Make([13, 9], 0)); [s.c.drawPath(sh, p) for sh in _inset(tx, zh, wght)]
        s.c.restore()
    def done(s): s.sf.flushAndSubmit(); return s.box, s.a
@lru_cache(64)
def _inset(tx, zh, wght):
    """The line of stitches just inside the edge of cut-out letters."""
    f = font('NotoSansSC' if zh else 'Bricolage', 200, wght=wght); x = 0; out = []
    for g, w in zip(f.textToGlyphs(tx), f.getWidths(f.textToGlyphs(tx))):
        p = f.getPath(g)
        if p and not p.isEmpty():
            p.offset(x, 0); b = p.getBounds(); W_, H_ = int(b.width() + 24), int(b.height() + 24); m = np.zeros((H_, W_, 4), 'u1'); c = skia.Surface(m).getCanvas(); c.translate(12 - b.left(), 12 - b.top()); c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); import cv2
            d = cv2.distanceTransform((m[..., 3] > 127).astype('u1'), cv2.DIST_L2, 5)
            for q in cv2.findContours((d > 6.5).astype('u1'), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]:
                if len(q) > 24: r = skia.Path(); z = q[::3, 0].astype(float) + (b.left() - 12, b.top() - 12); r.moveTo(*z[0].tolist()); [r.lineTo(*v.tolist()) for v in z[1:]]; r.close(); out.append(r)
        x += w
    return out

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
_g = {}
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['main'] = {}; _g['p'] = [c.program(vertex_shader=VERT, fragment_shader=f) for f in (LENS, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['sz'] = {}; _g['land'] = {}; _g['ov'] = {}
        w = wool(); t = _g['fib'] = c.texture(w.shape[::-1], 1, w.tobytes(), dtype='f4'); t.build_mipmaps(); t.anisotropy = 8.; t.repeat_x = t.repeat_y = True
    return _g
def program(g, need):
    if need not in g['main']: p = g['c'].program(vertex_shader=VERT, fragment_shader='#version 430\n' + ''.join(f'#define {n}\n' for n in need) + (HERE / 'felt.glsl').read_text('utf8')); g['main'][need] = p, g['c'].vertex_array(p, [])
    return g['main'][need]
def terrain(g, name):
    if name not in g['land']:
        c, L = g['c'], load(name); h, w = L['H'].shape; H = c.texture((w, h), 1, L['H'].tobytes(), dtype='f4'); A = c.texture((w, h), 3, L['A'].tobytes(), alignment=1); A.build_mipmaps(); A.anisotropy = 8.; n = c.texture(L['N'].shape[1::-1], 4, L['N'].tobytes(), dtype='f4'); n.filter = (9728, 9728)
        for t in (H, A, n): t.repeat_x = t.repeat_y = False
        g['land'][name] = H, A, n, tuple(map(float, L['box']))
    return g['land'][name]
def buffers(g, w, h):
    if (w, h) not in g['sz']:
        c = g['c']; F = lambda a, b: c.texture((a, b), 4, dtype='f2'); X = [F(w, h), F(w, h)] + [F(max(w // k, 8), max(h // k, 8)) for k in (6, 6, 24, 24)]; o = c.texture((w, h), 3)
        for t in X: t.repeat_x = t.repeat_y = False
        g['sz'][(w, h)] = dict(X=X, o=o, fx=[c.framebuffer([t]) for t in X], fo=c.framebuffer([o]))
    return g['sz'][(w, h)]
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def pad4(L, n, z=(0., 0., 0., 0.)): return [tuple(map(float, v)) for v in L] + [z] * (n - len(L))
SPP = 2
def shoot(eye, to, light, name, need=(), fov=36., focus=None, aper=9., expo=1.14, fade=1., flags=(), sheep=(), look=(), tuck=(), clouds=(), rain=(), cloth=None, clothkey=None, haze=.0032, size=(W, H), spp=None, time=0., down=.74, **u):
    """One picture. name is the land, light comes from daylight(), and need names the things that have their own part of the shader."""
    g = gl(); w, h = size; b = buffers(g, w, h); need = tuple(sorted(set(need) | ({'WALKER'} if 'wpos' in u else set()) | ({'CLOUD'} if clouds else set()))); p, va = program(g, need); eye = np.array(eye, 'f8'); to = np.array(to, 'f8'); f = (to - eye) / np.linalg.norm(to - eye); focus = focus or float(np.linalg.norm(to - eye)); H_, A_, N_, box = terrain(g, name)
    if cloth is not None:
        bx, a = cloth; z = a.shape[1::-1]
        if z not in g['ov']: t = g['ov'][z] = [g['c'].texture(z, 4), None]; t[0].repeat_x = t[0].repeat_y = False
        t = g['ov'][z]
        if clothkey is None or t[1] != clothkey: t[0].write(a.tobytes()); t[1] = clothkey
        t[0].use(4); put(p, obox=tuple(map(float, bx)))
    [t.use(i) for i, t in ((0, H_), (1, A_), (2, N_), (3, g['fib']))]
    ns = len(sheep); put(p, hgt=0, alb=1, near=2, fib=3, ovl=4, ovon=float(cloth is not None), box=box, res=(float(w), float(h)), eye=tuple(eye.tolist()), fwd=tuple(f.tolist()), fov=math.radians(fov), T=time, spp=float(spp or SPP), haze=haze, flags=pad4(flags, 12), nflag=len(flags), sheep=pad4(sheep, 8), nsheep=ns, look=(list(map(float, look)) + [0.] * 8)[:8], tuck=(list(map(float, tuck)) + [0.] * 8)[:8], clouds=pad4(clouds, 4), ncloud=len(clouds), rain=(list(map(float, rain)) + [0.] * 4)[:4], **light, **u)
    X, F = b['X'], b['fx']; q, V = g['p'], g['v']; res = (float(w), float(h)); X[0].filter = (9728, 9728); F[0].use(); va.render(vertices=3); X[0].use(0); F[1].use(); put(q[0], img=0, res=res, focus=float(focus), aper=float(aper)); V[0].render(vertices=3)
    for src, a_, c_, cut in ((1, 2, 3, 1.1), (3, 4, 5, 0.)):
        X[src].use(0); F[a_].use(); z = F[a_].size; put(q[1], img=0, res=(float(z[0]), float(z[1])), dir=(1 / z[0], 0.), cut=cut); V[1].render(vertices=3); X[a_].use(0); F[c_].use(); put(q[1], dir=(0., 1 / z[1]), cut=0.); V[1].render(vertices=3)
    b['fo'].use(); [t.use(i) for i, t in enumerate((X[1], X[3], X[5]))]; put(q[2], img=0, b1=1, b2=2, res=res, fade=fade, seed=(time * 7.13) % 1, expo=expo, down=down); V[2].render(vertices=3); return np.frombuffer(b['fo'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- the counter, on a label sewn into the corner
def counter(t):
    """(seconds that are left, seconds since this promise was made), or None before the first promise."""
    from script import PROMISE
    M = timeline()['marks']; k = [(M[n], d) for n, d in PROMISE.items() if n in M and M[n] <= t]
    if not k: return None
    a, d = max(k); return max(0, d - math.floor(t - a + 1e-6)), t - a
INKC = (44, 58, 60); RED = (196, 44, 36)
@lru_cache(4)
def _label(s, hot):
    w, h = 236, 116; a = np.zeros((h + 20, w + 20, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(8, 6, w, h), 18, 18); p = skia.Paint(AntiAlias=True, Color=skia.Color(20, 30, 24, 120), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)); c.drawRRect(r.makeOffset(1, 4), p); c.drawRRect(r, skia.Paint(AntiAlias=True, Color=skia.Color(244, 236, 219)))
    q = skia.Paint(AntiAlias=True, Color=skia.Color(*(RED if hot else (150, 138, 112))), Style=skia.Paint.kStroke_Style, StrokeWidth=3, StrokeCap=skia.Paint.kRound_Cap, PathEffect=skia.DashPathEffect.Make([11, 8], 0)); r.inset(9, 9); c.drawRRect(r, q); f = font('Bricolage', 78, wght=700); x = 8 + w / 2 - (3 * 46 + 22) / 2
    for ch in s: d = 22 if ch == ':' else 46; c.drawString(ch, x + d / 2 - f.measureText(ch) / 2, 6 + h / 2 + 27 - (4 if ch == ':' else 0), f, skia.Paint(AntiAlias=True, Color=skia.Color(*(RED if hot else INKC)))); x += d
    v = (wool()[:h + 20, :w + 20, None] - .5) * 26; o = a.astype('f4'); al = o[..., 3:] / 255; return np.clip(o[..., :3] + v * (al > .9), 0, 255) * al, al
def stamp(im, t):
    v = counter(t)
    if v is None: return im
    left, since = v; hot = left == 0 and t < timeline()['marks']['last']; c, m = _label(f'{left // 60}:{left % 60:02}', hot); k = ss(0, .35, since) if since < 1 and v[0] >= 170 else 1.; h, w = m.shape[:2]; y0 = 44 - int((1 - k) * 180); x0 = W - 56 - w
    if not hot and since < .5 and left < 170: y0 += int(-10 * math.sin(math.pi * since / .5))
    a = max(0, -y0)
    if a < h: b = im[y0 + a:y0 + h, x0:x0 + w]; b[:] = np.clip(b * (1 - m[a:]) + c[a:], 0, 255).astype('u1')
    return im

# ---------------------------------------------------------------- captions, in the colour of raw wool
CAP = (255, 249, 236)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, y, w8, al_ in ((en, 'Bricolage', 38, 48, 600, 1.), (zh, 'NotoSansSC', 33, 104, 500, .9)):
        f = font(name, size, wght=w8); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((18, .80), (8, .85), (3, .85)): p = skia.Paint(AntiAlias=True, Color=skia.Color(24, 34, 22, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*[int(v * al_ + 40 * (1 - al_)) for v in CAP])))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[912:1062]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

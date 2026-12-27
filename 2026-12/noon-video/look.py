"""The picture machine: the timeline, the Sun's real path over Bologna, the inlay in the floor (Skia), the church (OpenGL) and the captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; HOLE, LAT = 27.07, math.radians(44.4938)
MARK = HOLE * math.tan(LAT); JUNE = HOLE * math.tan(LAT - math.radians(23.44)); DECEMBER = HOLE * math.tan(LAT + math.radians(23.44)); STEP = MARK - HOLE * math.tan(LAT - math.radians(.3955)); SHORT = STEP * .24219; PAST = STEP * .00781
NEWYEAR = HOLE * math.tan(LAT + math.radians(23.02))

def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def bump(t, a, b, r=.3): return ss(a, a + r, t) * (1 - ss(b - r, b, t))
def keys(t, *K):
    """Smoothly from one value to the next: (time, value) pairs; a value may be a tuple."""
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

# ---------------------------------------------------------------- the Sun
def sun(x, y=0.):
    """The direction to the Sun when its light falls on the floor at x metres north and y metres west of the point below the hole."""
    v = np.array([-x, -y, HOLE]); return v / np.linalg.norm(v)
def declination(day):
    """Degrees, day counted from the spring equinox (years of 365.2422 days), with the real eccentricity of the orbit."""
    e = .01671; peri = 286.6 / 360 * 365.2422; M = 2 * math.pi * (day - peri) / 365.2422; M0 = 2 * math.pi * (0 - peri) / 365.2422; C = lambda m: m + 2 * e * math.sin(m) + 1.25 * e * e * math.sin(2 * m); return math.degrees(math.asin(math.sin(math.radians(23.44)) * math.sin(C(M) - C(M0))))
def noon(day): return HOLE * math.tan(LAT - math.radians(declination(day)))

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

IVORY, BRASS, LIGHT, DARK = (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)
class Inlay:
    """A piece of floor to draw on, in metres: x north (up), y west (left). Red is ivory marble, green brass, red and green together a dark hollow, blue light that was here before."""
    def __init__(s, x0, x1, y0, y1, px=2048):
        s.rect = (x0, y0, x1, y1); s.k = px / max(x1 - x0, y1 - y0); s.w, s.h = round((y1 - y0) * s.k), round((x1 - x0) * s.k); s.a = np.zeros((s.h, s.w, 4), 'u1'); s.a[..., 3] = 255; s.sf = skia.Surface(s.a, colorType=skia.kRGBA_8888_ColorType); s.cv = s.sf.getCanvas(); s.cv.scale(s.k, s.k); s.cv.translate(y1, x1); s.cv.scale(-1, -1)
    def paint(s, c, a=1., w=0., plus=False):
        p = skia.Paint(AntiAlias=True, Color=skia.Color(*c, int(255 * clamp(a))))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kButt_Cap)
        if plus: p.setBlendMode(skia.BlendMode.kPlus)
        return p
    def text(s, tx, x, y, size, c=IVORY, a=1., align=.5, wght=600, track=.04, shown=1.):
        """Capitals, size metres high (em), standing on x; y is the anchor. shown cuts the letters one after another."""
        if a <= 0 or shown <= 0: return 0.
        f = font('Cinzel', 100, wght=wght); g = f.textToGlyphs(tx); ws = [w / 100 * size for w in f.getWidths(g)]; L = sum(ws) + track * size * (len(g) - 1); q = -L * align; n = len(g)
        for i, (gl, w) in enumerate(zip(tx, ws)):
            u = ss(0, 1, shown * (n + 2) - i) if shown < 1 else 1.
            if u > 0: s.cv.save(); s.cv.translate(y - q, x); s.cv.scale(-size / 100, -size / 100); s.cv.drawString(gl, 0, 0, f, s.paint(c, a * u)); s.cv.restore()
            q += w + track * size
        return L
    def line(s, x0, y0, x1, y1, w, c=BRASS, a=1.):
        if a > 0: s.cv.drawLine(y0, x0, y1, x1, s.paint(c, a, w))
    def box(s, x0, x1, y0, y1, c, a=1., w=0., r=0.):
        if a > 0: s.cv.drawRoundRect(skia.Rect.MakeLTRB(min(y0, y1), min(x0, x1), max(y0, y1), max(x0, x1)), r, r, s.paint(c, a, w))
    def oval(s, x, y, rx, ry, c, a=1., w=0., plus=False):
        if a > 0: s.cv.drawOval(skia.Rect.MakeLTRB(y - ry, x - rx, y + ry, x + rx), s.paint(c, a, w, plus))
    def sunprint(s, x, y=0., a=1., w=0., c=LIGHT):
        """The outline of the light when it falls at x."""
        D = math.hypot(x, HOLE); r = D * .004643 + .0135; s.oval(x, y, r * D / HOLE, r, c, a, w, True)
    def sole(s, x, y, L, c=IVORY, a=1., mirror=1):
        """The print of a shoe, L long, toe to the north."""
        if a <= 0: return
        P = [(0, .13), (.10, .165), (.28, .13), (.42, .125), (.62, .19), (.80, .20), (.93, .13), (1, .02), (.97, -.10), (.84, -.17), (.66, -.17), (.45, -.09), (.28, -.10), (.10, -.14), (0, -.09)]; p = skia.Path(); Q = [(y + mirror * b * L, x + q * L) for q, b in P]; n = len(Q); m = [((Q[i][0] + Q[(i + 1) % n][0]) / 2, (Q[i][1] + Q[(i + 1) % n][1]) / 2) for i in range(n)]; p.moveTo(*m[-1])
        for i in range(n): p.quadTo(*Q[i], *m[i])
        s.cv.save(); s.cv.drawPath(p, s.paint(c, a)); s.cv.clipRect(skia.Rect.MakeLTRB(y - L, x + .27 * L, y + L, x + .33 * L)); s.cv.drawPath(p, s.paint((0, 0, 0), a)); s.cv.restore()

# ---------------------------------------------------------------- the church
POST = '''#version 430
out vec4 o; uniform sampler2D img, b1, b2, b3; uniform vec2 res; uniform float fade, seed, down;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21) + seed); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 aces(vec3 x){ return clamp(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0., 1.); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = texture(img, u).rgb * .90 + texture(b1, u).rgb * .050 + texture(b2, u).rgb * .034 + texture(b3, u).rgb * .022; vec2 q = u - .5; c *= 1. - dot(q, q) * .55; c *= mix(1., down, smoothstep(.36, .06, u.y));
  c = aces(c * 1.12) * fade; c = pow(c, vec3(1. / 2.2)); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.6 / 255.); o = vec4(c, 1.); }'''
BLUR = '''#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += max(k - cut, 0.) * w; s += w; } o = vec4(c / s, 1.); }'''
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
_g = {}
def gl(w, h):
    import moderngl
    if 'c' not in _g:
        c = _g['c'] = moderngl.create_standalone_context(); P = lambda f: c.program(vertex_shader=VERT, fragment_shader=f); _g['p'] = [P((HERE / 'church.glsl').read_text('utf8')), P(BLUR), P(POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]
    if _g.get('size') != (w, h):
        c = _g['c']; T = lambda a, b: c.texture((a, b), 4, dtype='f2'); _g['size'] = (w, h); _g['t'] = [T(w, h)] + [T(max(w // k, 8), max(h // k, 8)) for k in (4, 4, 12, 12, 36, 36)]; _g['o'] = c.texture((w, h), 3)
        for t in _g['t']: t.repeat_x = t.repeat_y = False
        _g['f'] = [c.framebuffer([t]) for t in _g['t']]; _g['fo'] = c.framebuffer([_g['o']])
    return _g
def church(eye, look, light, fov=40., gain=26., amb=1., inlay=None, chair=None, slide=(0., 0.), turn=0., roll=0., beam=1., fade=1., time=0., spp=4, size=(W, H), down=.62):
    """One picture. light is (x, y), where the Sun's light falls on the floor, or None."""
    g = gl(*size); c = g['c']; p, b, q = g['p']; V = g['v']
    def put(pr, **k):
        for n, v in k.items():
            if n in pr: pr[n].value = v
    if inlay is not None:
        inlay.sf.flushAndSubmit() if hasattr(inlay.sf, 'flushAndSubmit') else None; key = (inlay.w, inlay.h)
        if g.get('ik') != key: g['i'] = c.texture(key, 4); g['ik'] = key; g['iv'] = None
        if g.get('iv') is not inlay: g['i'].write(inlay.a.tobytes()); g['i'].build_mipmaps(); g['i'].anisotropy = 16.; g['i'].repeat_x = g['i'].repeat_y = False; g['iv'] = inlay
        g['i'].use(0)
    s = sun(*light) if light else (0., 0., 1.)
    put(p, res=tuple(map(float, size)), eye=tuple(eye), look=tuple(look), fov=math.radians(fov), roll=roll, gain=gain if light else 0., amb=amb, time=time, sun=tuple(map(float, s)), rect=tuple(inlay.rect) if inlay else (0., 0., 1., 1.), has=float(inlay is not None), chair=(*chair, 1.) if chair else (0., 0., 0., 0.), slide=slide, turn=turn, beam=beam if light else 0., inlay=0, spp=spp)
    T, F = g['t'], g['f']; F[0].use(); V[0].render(vertices=3)
    for i, cut in ((0, 1.0), (1, 0.), (2, 0.)):
        src = T[0] if i == 0 else T[2 * i]
        for j, d in ((0, (1., 0.)), (1, (0., 1.))):
            f = F[1 + 2 * i + j]; (src if j == 0 else T[1 + 2 * i]).use(0); w, h = f.size; f.use(); put(b, img=0, res=(float(w), float(h)), dir=(d[0] / w, d[1] / h), cut=cut if j == 0 else 0.); V[1].render(vertices=3)
    g['fo'].use(); [t.use(i) for i, t in enumerate((T[0], T[2], T[4], T[6]))]; put(q, img=0, b1=1, b2=2, b3=3, res=tuple(map(float, size)), fade=fade, seed=(time * 7.13) % 1, down=down); V[2].render(vertices=3)
    return np.frombuffer(g['fo'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions
CAP, CAP2 = (250, 243, 230), (236, 212, 190)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, ax in ((en, 'Spectral', 38, CAP, 48, {}), (zh, 'NotoSerifSC', 33, CAP2, 104, dict(wght=600))):
        f = font(name, size, **ax); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((9, .75), (3, .55)): p = skia.Paint(AntiAlias=True, Color=skia.Color(22, 12, 16, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[912:1062]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

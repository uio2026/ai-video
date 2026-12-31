"""The picture machine: the timeline, moulds for chocolate, trays, the printed card, the renderer with its lens, type and captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np, skia
from layout import CW, CH, DOORS, NUM, rects, votes
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def ease(a, b, x): x = clamp((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def pop(t, a, d=.42): """From nothing to full size, a little too far, and back."""; u = clamp((t - a) / d); return 0. if t <= a else 1. + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
def bump(t, a, b, r=.3): return ss(a, a + r, t) * (1 - ss(b - r, b, t))
def keys(t, *K):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: u = ease(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
    return K[-1][1]
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lin(h): return tuple((v / 255) ** 2.2 for v in hexc(h))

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
def runs(tx, size, wght):
    """Latin in Rubik, everything that Rubik lacks in Noto Sans SC."""
    R_, N_ = font('Rubik', size, wght=wght), font('NotoSansSC', size, wght=wght); out = []
    for ch in tx:
        f = R_ if ch == ' ' or (R_.unicharToGlyph(ord(ch)) and ord(ch) < 0x2200) else N_
        if out and out[-1][0] is f: out[-1][1] += ch
        else: out.append([f, ch])
    return out
def width(tx, size, wght): return sum(f.measureText(p) for f, p in runs(tx, size, wght))
def write(c, tx, x, y, size, paint, wght=600, align=0., fit=None):
    w = width(tx, size, wght)
    if fit and w > fit: size *= fit / w; w = width(tx, size, wght)
    x -= w * align
    for f, p in runs(tx, size, wght): c.drawString(p, x, y, f, paint); x += f.measureText(p)
    return w
def fill(h='#ffffff', a=1.): return skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*(v / 255 for v in hexc(h)), a))
def pen(w, h='#ffffff', a=1.): p = fill(h, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p

# ---------------------------------------------------------------- moulds: shapes in units (a door is ten units high or wide, whichever is less), y upwards
MOULD = {}
class Mould:
    """w, h: the size of the piece in units. draw(c) fills its outline white; cut(c), if given, draws what is pressed into it; ink(c), if given, prints on it.
    high is how thick the piece is, bevel how wide its rounded edge."""
    def __init__(s, w, h, draw, high=1., bevel=.45, cut=None, deep=.16, ink=None, px=None, flat=False):
        k = px or min(120, 1100 / max(w, h)); s.w, s.h = w, h; W_, H_ = max(int(w * k), 8), max(int(h * k), 8)
        def canvas(fn): a = np.zeros((H_, W_, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.scale(k, k); c.translate(w / 2, h / 2); c.scale(1, -1); fn(c); return a
        m = canvas(draw)[..., 3]; d = cv2.distanceTransform((m > 127).astype('u1'), cv2.DIST_L2, 5) / k; r = np.clip(d / bevel, 0, 1); e_ = max(d.max(), bevel); z = high * ((.80 * np.sqrt(np.clip(1 - (1 - r) ** 2, 0, 1)) + .20 * np.sin(np.clip(d / e_, 0, 1) * np.pi / 2)) if not flat else np.clip(r * 3, 0, 1))
        if cut: q = canvas(cut)[..., 3]; e = cv2.distanceTransform((q > 127).astype('u1'), cv2.DIST_L2, 5) / k; z = z - deep * np.sin(np.clip(e / .10, 0, 1) * np.pi / 2) * (z > deep * 1.5)
        z = cv2.GaussianBlur(z, (0, 0), max(.018 * k, .6)); s.map = np.dstack([z, m / 255.]).astype('f4')[::-1].copy(); s.ink = canvas(ink)[::-1].copy() if ink else None; s.tex = None
def mould(key, *a, **k):
    if key not in MOULD: MOULD[key] = Mould(*a, **k)
    return key
@lru_cache(None)
def letters(tx, size=2., wght=900, high=.8, bevel=.22):
    """Words in chocolate. size is the height of a capital letter, about."""
    f = size / .70; w = width(tx, 100, wght) * f / 100
    def d(c): c.save(); c.scale(f / 100, -f / 100); write(c, tx, -w * 50 / f, 35 , 100, fill(), wght); c.restore()
    return mould(f'text {tx} {size} {wght} {high}', w + .5, f * 1.15, d, high, bevel)
DARK, MILK, WHITE, RUBY, GOLD, CARD = lin('#4c2614'), lin('#83502f'), lin('#f0dfb8'), lin('#c9707e'), (.98, .60, .16), lin('#f6f1e8')
CHOC, FOIL, PAPER, TRAY = 0., 1., 2., 3.
def item(m, x, y, s=1., r=0., z=0., hm=1., col=DARK, mat=CHOC, sx=1., sy=1., tilt=(0., 0.), carve=False, tint=0.): return dict(m=m, x=x, y=y, s=s, r=r, z=z, hm=hm, col=col, mat=mat, sx=sx, sy=sy, tilt=tilt, carve=carve)

# ---------------------------------------------------------------- the renderer
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
PV = """#version 430
in vec4 a, b, c; in vec2 e; uniform vec2 half_; uniform float S; out vec2 uv; flat out vec4 fb, fc; out float lift; void main(){ vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; uv = q * .5 + .5; vec2 p = q * half_ * a.zw; lift = dot(p, e); float cs = cos(b.x), sn = sin(b.x); p = mat2(cs, sn, -sn, cs) * p + a.xy; fb = b; fc = c; gl_Position = vec4(p / S * 2. - 1., 0., 1.); }"""
PF = """#version 430
in vec2 uv; flat in vec4 fb, fc; in float lift; uniform sampler2D tex, ink; uniform float carve, inked; layout(location = 0) out vec4 A; layout(location = 1) out vec4 B; void main(){ vec2 t = texture(tex, uv).rg; if (t.g < .5) discard; float h = t.r * fb.z + fb.y + lift; vec3 col = fc.rgb; if (inked > .5){ vec4 k = texture(ink, uv); col = mix(col, pow(k.rgb, vec3(2.2)), k.a); } if (carve > .5) h = -t.r * fb.z; A = vec4(h, fb.w, 0., 1.); B = vec4(col, 1.); gl_FragDepth = .5 - h / 24.; }"""
LENS = """#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res; uniform float focus, aper, soft;       // soft: the picture is out of focus behind the captions
float coc(float z){ return clamp(aper * abs(1. - focus / z) * res.y / 1080., 0., 22. * res.y / 1080.); }
void main(){ vec2 px = 1. / res, u = gl_FragCoord.xy * px; vec4 m = texture(img, u); float band = soft * smoothstep(.225, .165, u.y); float c0 = coc(m.a); vec3 s = m.rgb; float w = 1.; float R = mix(22., 40., band) * res.y / 1080.;
  int n = band > .01 ? 170 : 80; for (int i = 1; i < n; i++){ float r = sqrt(float(i) / float(n)) * R, a = float(i) * 2.39996; vec2 q = u + vec2(cos(a), sin(a)) * r * px; vec4 t = texture(img, q); float c = coc(t.a); if (t.a > m.a) c = min(c, c0 * 1.5); c = max(c, band * R); float k = smoothstep(r - 1., r + 1., c); s += min(t.rgb, 2.) * k; w += k; }
  o = vec4(s / w, 1.); }"""
BLUR = """#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res, dir; uniform float cut; void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = vec3(0); float s = 0.; for (int i = -9; i <= 9; i++){ float w = exp(-float(i * i) / 26.); vec3 k = texture(img, u + dir * float(i)).rgb; c += min(max(k - cut, 0.), 3.) * w; s += w; } o = vec4(c / s, 1.); }"""
POST = """#version 430
out vec4 o; uniform sampler2D img, b1, b2; uniform vec2 res; uniform float fade, seed, expo, down;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21) + seed); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec3 curve(vec3 x){ x = max(x, 0.); return x * (1. + x * .12) / (1. + x * .92); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = (texture(img, u).rgb + texture(b1, u).rgb * .05 + texture(b2, u).rgb * .04) * expo; vec2 q = u - .5; c *= 1. - dot(q, q) * .34; c *= mix(1., down, smoothstep(.24, .02, u.y));
  float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(curve(c), c * curve(vec3(l)) / max(l, 1e-4), .45); c = clamp(c * 1.12, 0., 1.) * fade; c = pow(c, vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .22); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.3 / 255.); o = vec4(c, 1.); }"""
HI, CELL = 2560, 1024
_g = {}
@lru_cache(1)
def fibre():
    """Smooth noise that repeats: the wave of a surface that was poured, and the grain of card."""
    R = np.random.default_rng(3); o = []
    for s in (4., 5.): a = R.normal(0, 1, (512, 512)).astype('f4'); a = cv2.GaussianBlur(np.pad(a, 40, 'wrap'), (0, 0), s)[40:-40, 40:-40]; o.append(a / a.std() * .16 + .5)
    return np.dstack(o).astype('f4')
@lru_cache(1)
def cover_print():
    """The outside of the calendar: flat colours, very large numbers, small names."""
    k = 128; a = np.zeros((int(CH * k), int(CW * k), 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.clear(skia.Color(247, 244, 239)); c.scale(k, k); c.translate(CW / 2, CH / 2)
    for id_, no, en, zh, col, tray in DOORS[:12]:
        x0, y0, x1, y1 = rects()[id_]; w, h = x1 - x0, y1 - y0; c.save(); c.clipRect(skia.Rect.MakeLTRB(x0 - .1, -y1 - .1, x1 + .1, -y0 + .1)); c.drawRect(skia.Rect.MakeLTRB(x0 - .1, -y1 - .1, x1 + .1, -y0 + .1), fill(col)); r, g, b = hexc(col); lum = .3 * r + .59 * g + .11 * b
        d = lambda q: '#%02x%02x%02x' % tuple(int(v * q) for v in (r, g, b)); big = d(.80) if lum > 120 else '#%02x%02x%02x' % tuple(int(v + (255 - v) * .20) for v in (r, g, b)); ink = d(.34) if lum > 120 else '#ffffff'; s = min(h * 1.28, w * 1.35); tx = str(no); s = min(s, w * 1.12 / (width(tx, 1., 900) or 1)); write(c, tx, x1 - w * .02, -y0 + s * .10, s, fill(big), 900, 1.); u = clamp(min(w, h) * .105, .62, 1.25)
        write(c, en, x0 + u * .8, -y1 + u * 1.55, u, fill(ink), 700, fit=w - u * 1.4)
        if zh != en: write(c, zh, x0 + u * .8, -y1 + u * 2.75, u * .86, fill(ink), 500)
        c.restore()
    return a
WALL = 128., 72.
@lru_cache(1)
def wall_print():
    """The title, painted on the wall round the calendar."""
    k = 40; a = np.zeros((int(WALL[1] * k), int(WALL[0] * k), 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.scale(k, k); c.translate(WALL[0] / 2, WALL[1] / 2); ink = '#27357f'
    write(c, 'Who has the key?', 0, -21.6, 8.6, fill(ink), 900, .5, fit=64); write(c, '谁有钥匙？', -31.8, 25.4, 4.4, fill(ink), 900); write(c, 'Hacker News, December 2026', 31.8, 25.0, 2.45, fill(ink), 600, 1.); return a
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); P = lambda f, v=VERT: c.program(vertex_shader=v, fragment_shader=f); _g['p'] = [P(f) for f in (LENS, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['sz'] = {}
        _g['main'] = P((HERE / 'card.glsl').read_text('utf8').replace('// An Advent', '#version 430\n// An Advent', 1)); _g['mv'] = c.vertex_array(_g['main'], []); _g['piece'] = P(PF, PV); _g['buf'] = c.buffer(reserve=56 * 4000); _g['pv'] = c.vertex_array(_g['piece'], [(_g['buf'], '4f 4f 4f 2f/i', 'a', 'b', 'c', 'e')])
        T = lambda w, h, n, d: c.texture((w, h), n, dtype=d)
        for k, (w, h) in dict(hi=(HI, HI), lo=(CELL * 4, CELL * 4)).items(): A, B = T(w, h, 4, 'f2'), T(w, h, 4, 'f2'); D = c.depth_texture((w, h)); _g[k] = (A, B, c.framebuffer([A, B], D)); A.repeat_x = A.repeat_y = B.repeat_x = B.repeat_y = False; A.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); _g[k][2].clear()
        a = cover_print(); t = _g['front'] = c.texture((a.shape[1], a.shape[0]), 4, a[::-1].copy().tobytes()); t.build_mipmaps(); t.anisotropy = 8.; t.repeat_x = t.repeat_y = False; w_ = wall_print(); t = _g['wallt'] = c.texture((w_.shape[1], w_.shape[0]), 4, w_[::-1].copy().tobytes()); t.build_mipmaps(); t.anisotropy = 8.; t.repeat_x = t.repeat_y = False; t = _g['inside'] = c.texture((2048, 2048), 4); t.repeat_x = t.repeat_y = False; t.anisotropy = 8.; f = fibre(); t = _g['fib'] = c.texture((512, 512), 2, f.tobytes(), dtype='f4'); t.build_mipmaps(); _g['cells'] = {}; _g['in'] = None; A.build_mipmaps()
    return _g
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def unit(door): x0, y0, x1, y1 = rects()[door]; return min(x1 - x0, y1 - y0) / 10
def size(door): x0, y0, x1, y1 = rects()[door]; u = unit(door); return (x1 - x0) / u, (y1 - y0) / u
def tray(door, items, hi=True):
    """Lay the pieces into the tray of a door."""
    import moderngl
    g = gl(); c = g['c']; i = NUM[door]; S = max(size(door)); A, B, fb = g['hi' if hi else 'lo']; fb.use(); vp = (0, 0, HI, HI) if hi else (i % 4 * CELL + 8, i // 4 * CELL + 8, CELL - 16, CELL - 16); fb.viewport = vp; cell = (0, 0, HI, HI) if hi else (i % 4 * CELL, i // 4 * CELL, CELL, CELL); fb.scissor = cell
    fb.color_mask = (True,) * 4, (True,) * 4; c.disable(moderngl.BLEND); A_, col = lin(DOORS[i][5]), None; c.clear(0., 0., 0., 0., depth=.5) if False else fb.clear(0., 0., 0., 0., depth=.5, viewport=cell); pr = g['piece']; c.enable(moderngl.DEPTH_TEST); c.depth_func = '<'
    base = mould('floor', 8, 8, lambda q: q.drawRect(skia.Rect.MakeLTRB(-4, -4, 4, 4), fill()), 0., .1, px=16); L = [item(base, S / 2, S / 2, S / 4, col=A_, mat=TRAY, z=.001)] + [x for x in items if x['carve']] + [x for x in items if not x['carve']]; k = 0
    while k < len(L):
        n = k
        while n < len(L) and L[n]['m'] == L[k]['m'] and L[n]['carve'] == L[k]['carve']: n += 1
        G = L[k:n]; m = MOULD[G[0]['m']]
        if m.tex is None or m.tex[0] is not c:
            t = c.texture(m.map.shape[1::-1], 2, m.map.tobytes(), dtype='f4'); t.build_mipmaps(); t.repeat_x = t.repeat_y = False; q = None
            if m.ink is not None: q = c.texture(m.ink.shape[1::-1], 4, m.ink.tobytes()); q.build_mipmaps(); q.repeat_x = q.repeat_y = False
            m.tex = (c, t, q)
        cv = G[0]['carve']; c.depth_func = '1' if cv or k == 0 else '<'; m.tex[1].use(0); (m.tex[2] or m.tex[1]).use(1); put(pr, tex=0, ink=1, carve=float(cv), inked=float(m.ink is not None), half_=(m.w / 2, m.h / 2), S=float(S))
        g['buf'].write(np.array([(x['x'], x['y'], x['s'] * x['sx'], x['s'] * x['sy'], x['r'], x['z'], x['hm'], x['mat'], *x['col'], 1., *x['tilt']) for x in G if x['s'] > .004], 'f4').tobytes() or b'\0' * 56); q = sum(x['s'] > .004 for x in G)
        if q: g['pv'].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=q)
        k = n
    c.disable(moderngl.DEPTH_TEST); fb.scissor = None; fb.viewport = (0, 0, *fb.size); A.build_mipmaps()
def buffers(g, w, h):
    if (w, h) not in g['sz']:
        c = g['c']; F = lambda a, b: c.texture((a, b), 4, dtype='f2'); X = [F(w, h), F(w, h)] + [F(max(w // k, 8), max(h // k, 8)) for k in (6, 6, 24, 24)]; o = c.texture((w, h), 3)
        for t in X: t.repeat_x = t.repeat_y = False
        g['sz'][(w, h)] = dict(X=X, o=o, fx=[c.framebuffer([t]) for t in X], fo=c.framebuffer([o]))
    return g['sz'][(w, h)]
LIGHT = (.40, .50, .77)
def shoot(eye, to, open_={}, live=None, items=(), rest={}, inside=None, insideA=1., hinge={}, dark={}, glow={}, depth={}, fov=30., roll=0., aper=5., focus=None, expo=1., key=1., amb=1., warm=0., fade=1., down=.80, size_=(W, H), time=0., samples=4, wall='#cfd6ea', wallA=0., soft=0.):
    """One picture. open_ is how far each door is open (radians), items lie behind the live door, rest = {door: (key, pieces)} behind the others."""
    g = gl(); c = g['c']; w, h = size_; b = buffers(g, w, h)
    for d, (k, L) in rest.items():
        if g['cells'].get(d) != k: tray(d, L, False); g['cells'][d] = k
    if live: tray(live, items, True)
    if inside is not None and g['in'] != inside[0]: g['inside'].write(inside[1][::-1].copy().tobytes()); g['inside'].build_mipmaps(); g['in'] = inside[0]
    eye, to = np.array(eye, 'f8'), np.array(to, 'f8'); f = (to - eye) / np.linalg.norm(to - eye); focus = focus or float(np.linalg.norm(to - eye)); L = np.array(LIGHT); L = L / np.linalg.norm(L); m = g['main']; ids = [d[0] for d in DOORS]
    for n, (t, k) in enumerate((('hiA', g['hi'][0]), ('hiB', g['hi'][1]), ('loA', g['lo'][0]), ('loB', g['lo'][1]), ('front', g['front']), ('inside', g['inside']), ('fib', g['fib']), ('wallt', g['wallt']))): k.use(n); put(m, **{t: n})
    kc = np.array((1.62, 1.50, 1.32)) * key * np.array((1 + .16 * warm, 1., 1 - .30 * warm)); ac = np.array((.40, .43, .50)) * amb
    put(m, R=[tuple(map(float, rects()[d])) for d in ids], F=[(float(open_.get(d, 0.)), unit(d), float(depth.get(d, 2.1)), float(hinge.get(d, 0))) for d in ids], CD=[lin(d[4]) for d in DOORS], CT=[lin(d[5]) for d in DOORS], dark=[float(dark.get(d, 0.)) for d in ids], glow=[float(glow.get(d, 0.)) for d in ids], card=(CW / 2, CH / 2), L=tuple(map(float, L)), keyc=tuple(map(float, kc)), ambc=tuple(map(float, ac)), wallc=lin(wall), live=NUM[live] if live else -1, insideA=float(insideA if inside is not None else 0.), res=(float(w), float(h)), eye=tuple(eye.tolist()), fwd=tuple(f.tolist()), fov=math.radians(fov), roll=float(roll), samples=samples, wallA=float(wallA), walls=WALL)
    X, F = b['X'], b['fx']; q, V = g['p'], g['v']; res = (float(w), float(h)); F[0].use(); g['mv'].render(vertices=3); X[0].use(0); F[1].use(); put(q[0], img=0, res=res, focus=float(focus), aper=float(aper), soft=float(soft)); V[0].render(vertices=3)
    for src, a1, c1, cut in ((1, 2, 3, 1.1), (3, 4, 5, 0.)):
        X[src].use(0); F[a1].use(); z = F[a1].size; put(q[1], img=0, res=(float(z[0]), float(z[1])), dir=(1 / z[0], 0.), cut=cut); V[1].render(vertices=3); X[a1].use(0); F[c1].use(); put(q[1], dir=(0., 1 / z[1]), cut=0.); V[1].render(vertices=3)
    b['fo'].use(); [t.use(i) for i, t in enumerate((X[1], X[3], X[5]))]; put(q[2], img=0, b1=1, b2=2, res=res, fade=float(fade), seed=(time * 7.13) % 1, expo=float(expo), down=float(down)); V[2].render(vertices=3); return np.frombuffer(b['fo'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- the inside of an open door: a sheet of plain card with a few words
def sheet(door, draw, key):
    """draw(c, w, h, ink) prints on the inside; the canvas is as wide and high as the door, in units, y downwards. The door hangs on its left edge, so the sheet is seen folded out to the left."""
    if (door, key) not in _sheets:
        if len(_sheets) > 12: _sheets.pop(next(iter(_sheets)))
        w, h = size(door); a = np.zeros((2048, 2048, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.scale(2048 / w, 2048 / h); r, g, b = hexc(DOORS[NUM[door]][5]); draw(c, w, h, '#%02x%02x%02x' % tuple(int(v * .62) for v in (r, g, b))); _sheets[(door, key)] = ((door, key), a)
    return _sheets[(door, key)]
_sheets = {}

# ---------------------------------------------------------------- captions: both languages white, with a soft shadow of chocolate
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((230, W, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.translate(0, 62)
    for tx, sz, y, w8, al in ((en, 37, 50, 500, 1.), (zh, 33, 104, 500, .94)):
        w = width(tx, sz, w8); sz = sz * min(1, 1660 / w)
        for blur, q in ((26, .55), (9, .60), (3, .55)): p = fill('#24100a', q); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(blur * .4); write(c, tx, W / 2, y, sz, p, w8, .5)
        write(c, tx, W / 2, y, sz, fill('#ffffff', al), w8, .5)
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']: a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[850:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

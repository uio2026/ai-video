"""The picture machine: the timeline, grains, table and sieve under one window, depth of field, type and captions."""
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

from rice import states, moved, landings, HALF, RAD, ONE, TWO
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
NEAR, FAR = 1., 600.
def grain_mesh(nu, nv):
    """A grain of long rice: thick in the middle, a little flat, a little bent, with one end broken off where the germ was."""
    U = np.linspace(-1, 1, nu); A = np.linspace(0, 2 * np.pi, nv, endpoint=False); L = HALF + RAD
    def p(u, a): r = RAD * (1 - abs(u) ** 2.7) ** .52 * (1 - .06 * u); x = u * L; cut = max(u - .80, 0) * max(math.cos(a - .8), 0) * .30; return np.array([x - cut * .4, r * math.cos(a) * (1 - cut * 1.2), r * math.sin(a) * .88 + .035 * u * u * RAD * 3])
    P = np.array([[p(u, a) for a in A] for u in U]); T = []
    for i in range(nu - 1):
        for j in range(nv): k = (j + 1) % nv; a, b, c, d = (i, j), (i + 1, j), (i + 1, k), (i, k); T += [a, b, c, a, c, d]
    e = 1e-3; N = np.zeros_like(P)
    for i, u in enumerate(U):
        for j, a in enumerate(A): v = np.clip(u, -.985, .985); n = np.cross(p(v, a + e) - p(v, a - e), p(v + e, a) - p(v - e, a)); n = n / (np.linalg.norm(n) + 1e-12); N[i, j] = -n if n @ (P[i, j] * [.02, 1, 1]) < 0 else n
    return np.concatenate([np.array([np.r_[P[q], N[q]] for q in T])], 0).astype('f4')
def tube(a, b, r, col, n=8):
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); s /= np.linalg.norm(s); t = np.cross(d, s); o = []
    for i in range(n):
        q = [np.cos(2 * np.pi * (i + k) / n) * s + np.sin(2 * np.pi * (i + k) / n) * t for k in (0, 1)]; A, B, C, D = (a + q[0] * r, q[0]), (b + q[0] * r, q[0]), (b + q[1] * r, q[1]), (a + q[1] * r, q[1]); o += [np.r_[x, m, col] for x, m in (A, B, C, A, C, D)]
    return o
WIRE, WOOD = (2., 2., 2.), (.42, .22, .10)
def sieve_mesh(R=12.4, high=4.3, step=.42, r=.022):
    """A round wooden hoop with wire cloth: the cloth lies at z = 0. Half the wires go one way, half the other."""
    o = []; y = np.arange(-R + .3, R - .2, step)
    for v in y: l = math.sqrt(R * R - v * v); o += tube((-l, v, -r), (l, v, -r), r, WIRE, 5) + tube((v, -l, -3 * r), (v, l, -3 * r), r, WIRE, 5)
    prof = [(R, -.9), (R, high), (R + .14, high + .10), (R + .46, high + .10), (R + .6, high), (R + .6, -.9), (R + .46, -1.0), (R + .14, -1.0)]; n = 128
    for (r0, z0), (r1, z1) in zip(prof, prof[1:] + prof[:1]):
        m = np.array([z1 - z0, -(r1 - r0)]); m = -m / np.linalg.norm(m)
        for i in range(n):
            a, b = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n; q = lambda r_, z_, w: np.r_[r_ * np.cos(w), r_ * np.sin(w), z_, m[0] * np.cos(w), m[0] * np.sin(w), m[1], WOOD]; A, B, C, D = q(r0, z0, a), q(r1, z1, a), q(r1, z1, b), q(r0, z0, b); o += [A, B, C, A, C, D]
    return np.array(o, 'f4')
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); P = lambda f, v=VERT: c.program(vertex_shader=v, fragment_shader=f); _g['p'] = [P(f) for f in (LENS, BLUR, POST)]; _g['v'] = [c.vertex_array(p, []) for p in _g['p']]; _g['sz'] = {}
        src = (HERE / 'scene.glsl').read_text('utf8'); D = lambda *d: '#version 430\n' + ''.join(f'#define {x}\n' for x in d) + src; NIL = '#version 430\nin vec3 wp; out float h; void main(){ h = wp.z; }'
        G, S, T = _g['grain'], _g['solid'], _g['table'] = P(D('FRAG', 'GRAIN'), D('GRAIN_V')), P(D('FRAG', 'SOLID'), D('SOLID_V')), P(D('FRAG', 'TABLE'), D('TABLE_V')); g2, s2 = _g['grain0'], _g['solid0'] = P(NIL, D('GRAIN_V')), P(NIL, D('SOLID_V'))
        _g['inst'] = c.buffer(reserve=32 * 24000); hi, lo = (c.buffer(grain_mesh(*q).tobytes()) for q in ((19, 16), (9, 8))); _g['n'] = [hi.size // 24, lo.size // 24]; q = lambda pr, m, i: c.vertex_array(pr, [(m, '3f 3f', 0, 1), (i, '4f 4f/i', 2, 3)] if pr is G else [(m, '3f 12x', 0), (i, '4f 4f/i', 2, 3)])
        _g['big'], _g['small'], _g['dark'] = q(G, hi, _g['inst']), q(G, lo, _g['inst']), q(g2, lo, _g['inst']); m = c.buffer(sieve_mesh().tobytes()); _g['sieve'] = c.vertex_array(S, [(m, '3f 3f 3f', 0, 1, 2)]); _g['sieve0'] = c.vertex_array(s2, [(m, '3f 24x', 0)]); _g['tv'] = c.vertex_array(T, [])
        X = np.zeros((9000, 8), 'f4'); X[:, :4] = states()['tile'][:, [0, 1, 3, 2]]; R = np.random.default_rng(4); X[:, 5], X[:, 7] = R.uniform(0, 6.3, 9000), R.random(9000); t = c.buffer(X.tobytes()); _g['tile'], _g['tile0'] = q(G, lo, t), q(g2, lo, t)
        _g['shade'] = c.texture((4096, 4096), 1, dtype='f4'); _g['fs'] = c.framebuffer([], c.depth_texture((4096, 4096))); _g['shade'] = _g['fs'].depth_attachment; _g['shade'].compare_func = ''; _g['shade'].filter = (9729, 9729); _g['above'] = c.texture((1024, 1024), 1, dtype='f2'); _g['fa'] = c.framebuffer([_g['above']]); _g['words'] = c.texture((2400, 1500), 4); _g['key'] = None
        for t in (_g['shade'], _g['above'], _g['words']): t.repeat_x = t.repeat_y = False
    return _g
def buffers(g, w, h):
    if (w, h) not in g['sz']:
        c = g['c']; F = lambda a, b: c.texture((a, b), 4, dtype='f2'); X = [F(w, h), F(w, h)] + [F(max(w // k, 8), max(h // k, 8)) for k in (6, 6, 24, 24)]; o = c.texture((w, h), 3); m = F(w // 2, h // 2)
        for t in X + [m]: t.repeat_x = t.repeat_y = False
        g['sz'][(w, h)] = dict(X=X, o=o, fx=[c.framebuffer([t]) for t in X], fo=c.framebuffer([o]), m=m, fm=c.framebuffer([m], c.depth_renderbuffer((w // 2, h // 2))), ms=c.framebuffer([c.renderbuffer((w, h), 4, samples=8, dtype='f2')], c.depth_renderbuffer((w, h), samples=8)))
    return g['sz'][(w, h)]
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def look_at(eye, to, up=(0, 0, 1)):
    f = to - eye; f = f / np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); m = np.eye(4); m[:3, :3] = r, u, -f; m[:3, 3] = -m[:3, :3] @ eye; return m
def mat(m): return tuple(m.T.flatten().tolist())
SHEETS = {}
def words(rect, *items):
    """White letters fired into the enamel. rect = (x, y, wide): the part of the table they are on; items = (text, x, y, height, align, weight, font)."""
    key = (rect, items)
    if key not in SHEETS:
        a = np.zeros((1500, 2400, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); k = 2400 / rect[2]; c.scale(k, k); c.translate(rect[2] / 2 - rect[0], rect[2] * .3125 + rect[1])
        for tx, x, y, size, al, wg, fn in items: f = font(fn, 100, wght=wg); w = f.measureText(tx) * size / 70; c.save(); c.translate(x - w * al, -y); c.scale(size / 70, size / 70); c.drawString(tx, 0, 0, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); c.restore()
        SHEETS[key] = a
    return key
_R = np.random.default_rng(8); ROLL, SEED = _R.uniform(0, 6.3, 24000).astype('f4'), _R.random(24000).astype('f4')
SUN = np.array([-.70, .42, .40]); SUN /= np.linalg.norm(SUN)
SUNC, SKY = (4.1, 3.5, 2.7), (.20, .27, .42)
def shoot(P, eye, to, fov=30., red=None, area=None, print_=None, ink=1., sieve=None, plain=None, aper=5., focus=None, expo=1., fade=1., dim=1., down=1., size=(W, H), time=0., sun=SUN, sunc=SUNC, sky=SKY, crowd=1.0, shake=0.):
    """One picture. P: x, y, angle, height, tilt of every grain; red: how red each is; area = (x, y, half): the part of the table whose shadows count;
    print_: letters on the enamel; sieve = (x, y, z, tilt); plain = the number of tiles of a land of rice in each direction."""
    import moderngl
    g = gl(); c = g['c']; w, h = size; b = buffers(g, w, h); n = len(P); X = np.zeros((n, 8), 'f4'); X[:, 0], X[:, 1], X[:, 2], X[:, 3], X[:, 4], X[:, 5], X[:, 7] = P[:, 0], P[:, 1], P[:, 3], P[:, 2], P[:, 4], ROLL[:n], SEED[:n]
    if red is not None: X[:, 6] = red
    if n: g['inst'].write(X.tobytes())
    eye, to = np.array(eye, 'f8'), np.array(to, 'f8') + 0.; eye[2] += shake; D = float(np.linalg.norm(to - eye)); focus = focus or D; asp = w / h; tf = math.tan(math.radians(fov) / 2); pr = np.array([[1 / tf / asp, 0, 0, 0], [0, 1 / tf, 0, 0], [0, 0, -(FAR + NEAR) / (FAR - NEAR), -2 * FAR * NEAR / (FAR - NEAR)], [0, 0, -1, 0]]); view = pr @ look_at(eye, to)
    if area is None: area = (to[0], to[1] + D * .05, max(D * tf * asp * 1.35, 4.))
    ax, ay, ah = map(float, area); sun = np.array(sun, 'f8'); sun /= np.linalg.norm(sun); deep = ah + 26.; m = look_at(np.array([ax, ay, 0]) + sun * deep, np.array([ax, ay, 0.])); sm = np.diag([1 / (ah * 1.15), 1 / (ah * 1.15), -1 / deep, 1.]) @ m; sm[2, 3] -= 1.; top = np.diag([1 / ah, 1 / ah, -1 / 40., 1.]); top[0, 3], top[1, 3] = -ax / ah, -ay / ah
    G, S, T, g0, s0 = (g[k] for k in ('grain', 'solid', 'table', 'grain0', 'solid0')); shift = [(0., 0.)] if plain is None else [(40. * i, 40. * j) for i in range(-plain[0], plain[0] + 1) for j in range(-1, plain[1])]
    def grains(va, pr_, cnt, tile):
        put(pr_, shift=(0., 0.))
        if n: va.render(moderngl.TRIANGLES, vertices=cnt, instances=n)
        if plain is not None:
            for q in shift: put(pr_, shift=q); tile.render(moderngl.TRIANGLES, vertices=g['n'][1], instances=9000)
    mv = tuple(map(float, sieve[:3])) if sieve else (0., 0., 0.); tl = (float(sieve[3]), 0.) if sieve else (0., 0.)
    c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE); g['fs'].use(); g['fs'].clear(depth=1.); put(g0, sunm=mat(sm), plain=1., flip=0.); put(s0, sunm=mat(sm), plain=1., flip=0., move=mv, tilt=tl); grains(g['dark'], g0, g['n'][1], g['tile0']); sieve and g['sieve0'].render(moderngl.TRIANGLES)
    g['fa'].use(); g['fa'].clear(0., 0., 0., 0.); c.disable(moderngl.DEPTH_TEST); put(g0, sunm=mat(top)); up = np.ones(n, bool)
    c.enable(moderngl.BLEND); c.blend_equation = moderngl.MAX; grains(g['dark'], g0, g['n'][1], g['tile0']); c.blend_equation = moderngl.FUNC_ADD; c.disable(moderngl.BLEND); g['above'].build_mipmaps(); g['above'].filter = (9987, 9729); c.enable(moderngl.DEPTH_TEST)
    if print_ is not None and g['key'] != print_: g['words'].write(SHEETS[print_].tobytes()); g['words'].build_mipmaps(); g['words'].filter = (9987, 9729); g['words'].anisotropy = 8.; g['key'] = print_
    g['shade'].use(0); g['above'].use(1); b['m'].use(2); g['words'].use(3); F_ = lambda v: tuple(float(x) for x in v); sh = print_[0] if print_ else (0, 0, 1)
    for p_ in (G, S, T): put(p_, view=mat(view), sunm=mat(sm), eye=F_(eye), sun=F_(sun), sunc=F_(sunc), sky=F_(sky), region=(ax, ay, ah, ah), sheet=F_((sh[0], sh[1], sh[2], sh[2] * .625)), inkk=float(ink if print_ else 0.), soft=.55, cm=(ah * 2.3, deep * 2), dim=float(dim), crowd=float(crowd), res=(float(w), float(h)), plain=0., shade=0, above=1, mirror=2, words=3)
    put(S, move=mv, tilt=tl); put(T, floor_=(float(to[0]), float(to[1]), 420., 420.))
    b['fm'].use(); b['fm'].clear(0., 0., 0., 0., depth=1.); g['words'].use(2); put(G, flip=1.); put(S, flip=1.); grains(g['small'], G, g['n'][1], g['tile']); sieve and g['sieve'].render(moderngl.TRIANGLES); put(G, flip=0.); put(S, flip=0.); b['m'].use(2)
    b['ms'].use(); b['ms'].clear(0., 0., 0., 600., depth=1.); g['tv'].render(moderngl.TRIANGLE_STRIP, vertices=4); close = D < 60; grains(g['big' if close else 'small'], G, g['n'][0 if close else 1], g['tile']); sieve and g['sieve'].render(moderngl.TRIANGLES); c.copy_framebuffer(b['fx'][0], b['ms']); c.disable(moderngl.DEPTH_TEST)
    Y, F = b['X'], b['fx']; q, V = g['p'], g['v']; res = (float(w), float(h)); Y[0].filter = (9728, 9728); Y[0].use(0); F[1].use(); put(q[0], img=0, res=res, focus=float(focus), aper=float(aper)); V[0].render(vertices=3)
    for src, a1, c1, cut in ((1, 2, 3, 1.1), (3, 4, 5, 0.)):
        Y[src].use(0); F[a1].use(); z = F[a1].size; put(q[1], img=0, res=(float(z[0]), float(z[1])), dir=(1 / z[0], 0.), cut=cut); V[1].render(vertices=3); Y[a1].use(0); F[c1].use(); put(q[1], dir=(0., 1 / z[1]), cut=0.); V[1].render(vertices=3)
    b['fo'].use(); [t.use(i) for i, t in enumerate((Y[1], Y[3], Y[5]))]; put(q[2], img=0, b1=1, b2=2, res=res, fade=fade, seed=(time * 7.13) % 1, expo=expo, down=down); V[2].render(vertices=3); return np.frombuffer(b['fo'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- captions: white as the rice, on the dark enamel
CAP = (244, 240, 228)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((230, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); c.translate(0, 62)
    for tx, name, size, y, w8 in ((en, 'Archivo', 38, 48, 560), (zh, 'NotoSansSC', 33, 104, 500)):
        f = font(name, size, wght=w8); w = f.measureText(tx)
        if w > 1660: f.setSize(size * 1660 / w); w = 1660
        for blur, al in ((34, .55), (14, .60), (4, .60)): p = skia.Paint(AntiAlias=True, Color=skia.Color(6, 14, 38, int(255 * al)), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=blur * .55); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*CAP)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[850:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

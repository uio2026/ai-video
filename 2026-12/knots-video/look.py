"""The picture machine: the timeline, a braided rope with its shadows (OpenGL), the ground and the shoe, type and captions (Skia)."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
CORAL, NAVY, INK, GROUND = '#e4573d', '#2c4f86', '#1f2b38', ('#d3dce2', '#e9eef0')
def rgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f4') / 255
def lin(c): return tuple(float(v) for v in rgb(c) ** 2.2)
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def bump(t, a, b, r=.3): return ss(a, a + r, t) * (1 - ss(b - r, b, t))
def keys(t, *K):
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: u = ss(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
    return K[-1][1]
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

# ---------------------------------------------------------------- the rope as a tube
FINE, AROUND = 5, 40
def tube(x, r=1., slide=0.):
    """Rings of points round a line of nodes, with a frame that doesn't spin. Returns positions, normals and (length along, angle round)."""
    x = np.array(x, 'f8'); n = len(x)
    for _ in range(4): x[1:-1] = .25 * x[:-2] + .5 * x[1:-1] + .25 * x[2:]
    u = np.linspace(0, n - 1, (n - 1) * FINE + 1); i = np.clip(u.astype(int), 0, n - 2); f = (u - i)[:, None]; X = np.concatenate([[2 * x[0] - x[1]], x, [2 * x[-1] - x[-2]]]); a, b, c, d = X[i], X[i + 1], X[i + 2], X[i + 3]      # a smooth curve through the nodes
    p = (a * (1 - f) ** 3 + b * (3 * f ** 3 - 6 * f ** 2 + 4) + c * (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) + d * f ** 3) / 6; T = np.gradient(p, axis=0); g = np.linalg.norm(T, axis=1, keepdims=True); T /= g + 1e-9; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) + slide
    N = np.zeros_like(p); v = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([1., 0, 0]); v = v - T[0] * (v @ T[0]); N[0] = v / np.linalg.norm(v)
    for k in range(1, len(p)): v = N[k - 1] - T[k] * (N[k - 1] @ T[k]); N[k] = v / (np.linalg.norm(v) + 1e-9)
    B = np.cross(T, N); q = np.linspace(0, 2 * np.pi, AROUND + 1); C, S = np.cos(q)[None, :, None], np.sin(q)[None, :, None]; e = np.minimum(s - s[0], s[-1] - s); R = (r * np.sqrt(np.clip(1 - np.clip(1 - e / .9, 0, 1) ** 2, .02, 1)))[:, None, None]      # rounded ends
    nn = N[:, None] * C + B[:, None] * S; P = p[:, None] + nn * R; uv = np.stack([np.repeat(s[:, None], AROUND + 1, 1), np.repeat(q[None], len(p), 0)], -1); tt = np.repeat(T[:, None], AROUND + 1, 1); return np.concatenate([P, nn, tt, uv], -1).astype('f4'), p[::3]
@lru_cache(64)
def strip(m):
    a = np.arange(m - 1)[:, None] * (AROUND + 1) + np.arange(AROUND)[None]; return np.stack([a, a + 1, a + AROUND + 1, a + 1, a + AROUND + 2, a + AROUND + 1], -1).astype('i4').ravel()
ROPE_V = '''#version 430
in vec3 p, n, t; in vec2 uv; uniform mat4 M; out vec3 P, N, T; out vec2 U; void main(){ P = p; N = n; T = t; U = uv; gl_Position = M * vec4(p, 1.); }'''
ROPE_F = '''#version 430
in vec3 P, N, T; in vec2 U; out vec4 o; uniform vec3 col, tracer; uniform float whip;
%s
void main(){ vec3 n = normalize(N), t = normalize(T), b = cross(t, n); float s = U.x, a = U.y; float K = 8.;                      // sixteen yarns, eight each way, over two and under two
  vec2 g = vec2(a * K / (2. * PI) + s * 1.15, a * K / (2. * PI) - s * 1.15), id = floor(g), f = fract(g) - .5; bool up = mod(id.x + id.y, 2.) < 1.; float q = up ? f.x : f.y, l = up ? f.y : f.x; float w = up ? id.x : id.y;
  float far = clamp(px * length(P - eye) * 5., 0., 1.); float hgt = cos(q * PI) * (.72 + .28 * cos(l * PI)); vec2 d = -vec2(sin(q * PI) * PI * (.72 + .28 * cos(l * PI)), cos(q * PI) * .28 * sin(l * PI) * PI); vec2 e = up ? d : vec2(d.y, d.x);       // slope along g
  float ds = (e.x - e.y) * 1.15, da = (e.x + e.y) * K / (2. * PI); float amp = .115 * (1. - far * .9); n = normalize(n - amp * (t * ds + b * da)); float fib = n2(vec2(q * 26., l * 3. + w * 7.)) - .5; n = normalize(n + (t * fib * .20 + b * (up ? fib : -fib) * .20) * (1. - far));
  vec3 c = mix(col, tracer, (!up && mod(w, K) < 1.) ? .85 : 0.); c *= mix(1., .42 + .62 * smoothstep(0., .55, hgt), 1. - far * .6) * (.93 + .16 * h2(id)) * (1. + .25 * fib * (1. - far)); if (whip > .5) c = mix(c, vec3(.80, .79, .76), 0.);
  vec2 A = light(P + normalize(N) * .02, normalize(N), 1.); vec3 v = normalize(eye - P); vec3 k = lit(c, n, A, .25); float rim = pow(1. - max(dot(normalize(N), v), 0.), 3.); k += c * rim * .22 * A.x + vec3(.05) * pow(max(dot(n, normalize(v + L)), 0.), 18.) * A.y; o = vec4(k, 1.); }'''
GND_V = '''#version 430
in vec2 p; uniform mat4 M; uniform vec3 mid; out vec3 P; %s
void main(){ vec2 q = shoeon > .5 ? p * vec2(300., 260.) + vec2(0., 110.) : p * 420. + mid.xy; P = vec3(q, shoeon > .5 ? shoe(q) : g1.x * 0. + mid.z); gl_Position = M * vec4(P, 1.); }'''
GND_F = '''#version 430
in vec3 P; out vec4 o; uniform vec3 mid; uniform vec4 rings;
%s
void main(){ vec3 n = vec3(0, 0, 1), p = P; vec3 c = mix(g0, g1, smoothstep(-70., 80., P.y - mid.y)); float hole = 0., brass = 0.;
  if (shoeon > .5){ p.z = shoe(P.xy); vec2 e = vec2(.35, 0.); n = normalize(vec3(shoe(P.xy - e.xy) - shoe(P.xy + e.xy), shoe(P.xy - e.yx) - shoe(P.xy + e.yx), .7)); n = normalize(mix(vec3(0, 0, 1), n, .92)); vec2 Q = P.xy; if (second(Q)) Q = own(Q); vec3 PP = P;
    if (p.z > -15.9){ vec3 canvas = vec3(.62, .70, .74); vec2 w = Q * 5.5; float far = clamp(px * length(P - eye) * 7., 0., 1.); float weave = sin(w.x) * sin(w.y); canvas *= 1. + .07 * weave * (1. - far); c = abs(Q.x) < 5.2 && Q.y < 33. ? canvas * .90 : canvas; float seam = abs(abs(Q.x) - 7.1 + 1.9); 
      float cap = Q.y - 46. + Q.x * Q.x * .018; if (cap > 0.) c = vec3(.80, .83, .83); c *= 1. - .35 * exp(-cap * cap * 9.); float st = abs(abs(Q.x) - 14.5); if (Q.y < 36. && cap < 0.) c *= 1. - .18 * exp(-st * st * 40.) * step(.35, fract(Q.y * .55));
      for (int i = 0; i < 4; i++){ float y = -1.6 + 10.5 * float(i); float d = length(vec2(abs(Q.x) - 9.6, Q.y - y)); hole = max(hole, 1. - smoothstep(1.15 - px * 40., 1.15 + px * 40., d)); brass = max(brass, 1. - smoothstep(1.95 - px * 40., 1.95 + px * 40., d)); n = normalize(n + vec3((Q.x > 0. ? 1. : -1.) * (abs(Q.x) - 9.6), Q.y - y, 0.) / max(d, .01) * .5 * (d - 1.55) * step(d, 1.95)); } } }
  c = mix(c, vec3(.66, .52, .30), brass); c = mix(c, vec3(.05, .055, .07), hole); vec2 A = light(p + n * .02, n, 0.); vec3 k = lit(c, n, A, shoeon > .5 ? .30 : .0); 
  if (shoeon > .5 && p.z < -15.5) for (int j = 0; j < (small.w > .5 ? 2 : 1); j++){ vec2 q = j == 0 ? P.xy : own(P.xy); float m = j == 0 ? 1. : small.z; vec2 e = (j == 0 ? 1. : -1.) * L.xy / L.z * 9.; float w0 = 31. + 3. * sin((q.y - 5.) * .03), w = w0; if (q.y > 28.) w *= pow(max(1. - pow((q.y - 28.) / 56., 2.6), 0.), .42); vec2 g = q + e; float wl = 31. + 3. * sin((g.y - 5.) * .03); if (g.y > 28.) wl *= pow(max(1. - pow((g.y - 28.) / 56., 2.6), 0.), .42);
    float d = (q.y > 84. ? length(vec2(max(abs(q.x) - 8., 0.), q.y - 84.)) : abs(q.x) - w) * m, dl = (g.y > 84. ? length(vec2(max(abs(g.x) - 8., 0.), g.y - 84.)) : abs(g.x) - wl) * m; k *= mix(.52, 1., smoothstep(-3., 9., dl)) * mix(.60, 1., smoothstep(-1., 14., d)); }
  o = vec4(k, 1.); }'''
POST_V = '#version 430\nin vec3 p, n; uniform mat4 M; out vec3 P, N; void main(){ P = p; N = n; gl_Position = M * vec4(p, 1.); }'
POST_F = '#version 430\nin vec3 P, N; out vec4 o; uniform vec3 col;\n%s\nvoid main(){ vec3 n = normalize(N); float g = n2(vec2(atan(n.y, n.x) * 9., P.z * .16)) * .5 + n2(vec2(atan(n.y, n.x) * 40., P.z * .3)) * .5; vec3 c = col * (.80 + .34 * g); vec2 A = light(P + n * .03, n, 0.); A.x = min(A.x * 1.9, 1.); if (dot(n, L) > 0.) A.y = max(A.y, 0.); o = vec4(lit(c, n, A, .3), 1.); }'
FIN = '''#version 430
out vec4 o; uniform sampler2D img; uniform vec2 res; uniform float fade, seed; float h(vec2 p){ p = fract(p * vec2(123.34, 456.21) + seed); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec2 u = gl_FragCoord.xy / res; vec3 c = texture(img, u).rgb; vec2 q = u - .5; c *= 1.05 - dot(q, q) * .22; c = c * (1. + c * .10) / (1. + c * .18) * 1.06; c = mix(vec3(.80, .85, .88), pow(clamp(c, 0., 1.), vec3(1. / 2.2)), fade); c += (h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 7.) - 1.) * (1.5 / 255.); o = vec4(c, 1.); }'''
_g = {}
def gl(w, h):
    import moderngl
    if 'c' not in _g:
        c = _g['c'] = moderngl.create_standalone_context(); S = (HERE / 'shade.glsl').read_text('utf8'); P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)
        _g['rope'], _g['gnd'], _g['post'] = P(ROPE_V, ROPE_F % S), P(GND_V % S.replace('layout(std430, binding = 0) buffer B { vec4 node[]; };', '').split('vec2 light(')[0], GND_F % S), P(POST_V, POST_F % S); _g['fin'] = P('#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }', FIN); _g['full'] = c.vertex_array(_g['fin'], [])
        m = 1100; a = np.linspace(-1, 1, m); X, Y = np.meshgrid(a, a); V = np.stack([X, Y], -1).astype('f4').reshape(-1, 2); i = (np.arange(m - 1)[:, None] * m + np.arange(m - 1)[None]).ravel(); I = np.stack([i, i + 1, i + m, i + 1, i + m + 1, i + m], -1).astype('i4'); _g['gv'] = c.vertex_array(_g['gnd'], [(c.buffer(V.tobytes()), '2f', 'p')], c.buffer(I.tobytes())); _g['node'] = c.buffer(reserve=16 * 6000); _g['vb'] = c.buffer(reserve=1 << 25); _g['ib'] = c.buffer(reserve=1 << 24)
        _g['rv'] = c.vertex_array(_g['rope'], [(_g['vb'], '3f 3f 3f 2f', 'p', 'n', 't', 'uv')], _g['ib']); q = np.linspace(0, 2 * np.pi, 97); _g['q'] = q
    if _g.get('size') != (w, h):
        c = _g['c']; _g['size'] = (w, h); _g['ms'] = c.framebuffer([c.renderbuffer((w, h), 4, samples=8, dtype='f2')], c.depth_renderbuffer((w, h), samples=8)); _g['t'] = c.texture((w, h), 4, dtype='f2'); _g['rs'] = c.framebuffer([_g['t']]); _g['out'] = c.framebuffer([c.texture((w, h), 3)])
    return _g
def camera(eye, look, fov, w, h, roll=0.):
    eye, look = np.array(eye, 'f8'), np.array(look, 'f8'); f = look - eye; f /= np.linalg.norm(f); up = np.array([0, 1., 0]) if abs(f[2]) > .97 else np.array([0, 0, 1.]); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); r, u = r * math.cos(roll) + u * math.sin(roll), u * math.cos(roll) - r * math.sin(roll)
    V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ eye; k = 1 / math.tan(math.radians(fov) / 2); a, b = 1., 900.; P = np.array([[k * h / w, 0, 0, 0], [0, k, 0, 0], [0, 0, -(b + a) / (b - a), -2 * a * b / (b - a)], [0, 0, -1, 0]]); return P @ V
def draw(ropes, eye, look, fov=36., shoe=False, ground=-1., post=None, fade=1., time=0., size=(W, H), light=(-.42, .46, .78), roll=0., tone=GROUND, small=None):
    """ropes: (nodes, colour) or (nodes, colour, slide). post: (x, y, radius, top)."""
    g = gl(*size); c = g['c']; w, h = size; M = camera(eye, look, fov, w, h, roll); L = np.array(light) / np.linalg.norm(light); c.enable(c.DEPTH_TEST); g['ms'].use(); g['ms'].clear(*lin(tone[0]), 1.); T = [(tube(r[0], r=r[3] if len(r) > 3 else 1., slide=r[2] if len(r) > 2 else 0.), r[1]) for r in ropes if len(r[0]) > 3]
    N = np.concatenate([p for (_, p), _ in T]) if T else np.zeros((1, 3)) - 1e3; g['node'].write(np.concatenate([N, np.ones((len(N), 1))], 1).astype('f4').tobytes()); g['node'].bind_to_storage_buffer(0)
    U = dict(M=tuple(M.T.astype('f4').ravel()), eye=tuple(map(float, eye)), L=tuple(L), count=len(N), px=math.tan(math.radians(fov) / 2) * 2 / h, shoeon=float(shoe), g0=lin(tone[0]), g1=lin(tone[1]), mid=(float(look[0]), float(look[1]), float(ground)), postr=float(post[2]) if post else 0., small=(*map(float, small), 1.) if small else (0., 0., 1., 0.), post=(post[0], post[1], 0., post[3]) if post else (0., 0., 0., 0.))
    def put(p, **k):
        for n, v in {**U, **k}.items():
            if n in p: p[n].value = v
    put(g['gnd']); g['gv'].render()
    for (V, _), col in T:
        I = strip(len(V)); g['vb'].write(V.tobytes()); g['ib'].write(I.tobytes()); a = lin(col); put(g['rope'], col=a, tracer=tuple(min(v * 1.5 + .22, .9) for v in a), whip=0.); g['rv'].render(vertices=len(I))
    if post:
        x, y, r, top = post; q = g['q']; prof = [(r, ground - 1.), (r, top - .8), (r - .25, top - .25), (r - .8, top), (0., top)]; V = []
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            nz, nr = (r0 - r1), (z1 - z0); m = math.hypot(nz, nr); nz, nr = nz / m, nr / m
            for a, b in zip(q, q[1:]): A, B, C, D = [(x + R * math.cos(t), y + R * math.sin(t), Z, math.cos(t) * nr, math.sin(t) * nr, nz) for R, t, Z in ((r0, a, z0), (r0, b, z0), (r1, a, z1), (r1, b, z1))]; V += [A, B, C, B, D, C]
        b = c.buffer(np.array(V, 'f4').tobytes()); va = c.vertex_array(g['post'], [(b, '3f 3f', 'p', 'n')]); put(g['post'], col=lin('#c9b79c')); va.render(); va.release(); b.release()
    c.copy_framebuffer(g['rs'], g['ms']); c.disable(c.DEPTH_TEST); g['out'].use(); g['t'].use(0); p = g['fin']; p['img'].value = 0; p['res'].value = tuple(map(float, size)); p['fade'].value = fade; p['seed'].value = (time * 7.13) % 1; g['full'].render(vertices=3); im = np.frombuffer(g['out'].read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy(); return im, M
def project(M, p, size=(W, H)): q = M @ np.array([*p, 1.]); return (q[0] / q[3] * .5 + .5) * size[0], (.5 - q[1] / q[3] * .5) * size[1]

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
def colour(c, a=1.): r = (rgb(c) * 255).astype(int); return skia.Color(int(r[0]), int(r[1]), int(r[2]), int(255 * clamp(a)))
class Page:
    """Type and a few lines over a finished picture."""
    def __init__(s, im): s.im = np.concatenate([im, np.full((*im.shape[:2], 1), 255, 'u1')], -1); s.sf = skia.Surface(s.im, colorType=skia.kRGBA_8888_ColorType); s.cv = s.sf.getCanvas()
    def text(s, tx, x, y, size, c=INK, a=1., align=0., wght=600, zh=False):
        if a <= 0: return 0
        f = font('NotoSansSC', size, wght=wght) if zh else font('Inter', size, wght=wght, opsz=clamp(size, 14, 32)); w = f.measureText(tx); s.cv.drawString(tx, x - w * align, y, f, skia.Paint(AntiAlias=True, Color=colour(c, a))); return w
    def line(s, x0, y0, x1, y1, w=4, c=INK, a=1.):
        if a > 0: s.cv.drawLine(x0, y0, x1, y1, skia.Paint(AntiAlias=True, Color=colour(c, a), StrokeWidth=w, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap))
    def ring(s, x, y, r, w=4, c=INK, a=1., part=1.):
        if a > 0: s.cv.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), -90, 360 * part, False, skia.Paint(AntiAlias=True, Color=colour(c, a), StrokeWidth=w, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap))
    def done(s): return s.im[..., :3].copy()
@lru_cache(1)
def _mist():
    """The ground gets a little paler towards the bottom edge, so that captions stay readable over a rope."""
    y = np.clip((np.arange(H) - 868) / 110, 0, 1); return (.80 * y * y * (3 - 2 * y))[868:, None, None].astype('f4'), (rgb('#e2e9ee') * 255)[None, None]
def caption(im, t):
    a, g = _mist(); im = im.copy(); im[868:] = (im[868:] * (1 - a) + g * a).astype('u1')
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); p = Page(im)
                for tx, zh, size, y, al, w in ((q['en'], False, 38, 966, 1., 560), (q['zh'], True, 33, 1022, .82, 500)):
                    f = font('NotoSansSC', size, wght=w) if zh else font('Inter', size, wght=w, opsz=32); m = f.measureText(tx); k = min(1, 1660 / m)
                    glow = skia.Paint(AntiAlias=True, Color=colour(GROUND[1], .85 * a)); glow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); f.setSize(size * k); x = (W - m * k) / 2; p.cv.drawString(tx, x, y, f, glow); p.cv.drawString(tx, x, y, f, skia.Paint(AntiAlias=True, Color=colour(INK, al * a)))
                return p.done()
    return im

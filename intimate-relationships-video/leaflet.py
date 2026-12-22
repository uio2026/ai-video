"""The drawing kit: an instruction sheet that is really a 3D scene. Solid shapes are rendered to colour, normal, depth and
part number on the graphics card, and a second pass finds the edges in them: heavy lines round a thing, thin ones inside it."""
import json, math, pathlib, re
from functools import lru_cache
import numpy as np, skia
W, H, FPS = 1920, 1080, 30; HERE = pathlib.Path(__file__).parent; PI = math.pi
PAPER, INK, RED = (.965, .957, .933), (.09, .09, .10), (.89, .16, .20)
WHITE, PALE, GREY, MID, DARK, CARD = (1., 1., .99), (.90, .89, .86), (.76, .75, .73), (.55, .55, .55), (.28, .28, .30), (.87, .80, .69)


# ---------- numbers ----------
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def inn(t, a=0., b=1.): return ramp(t, a, b) ** 3
def pop(t, a=0., d=.4): k = ramp(t, a, a + d); return 0. if k <= 0 else 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def mix(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())
def path(t, *k):
    """Values at times, smoothly joined: path(t, (0, a), (2, b), ...). A value is a number or a tuple."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: q = ease(t, a, b); return mix(x, y, q) if isinstance(x, tuple) else lerp(x, y, q)
    return k[-1][1]
def fall(u, t0, h=3., g=16., e=.38):
    """Height of something dropped from h at t0, bouncing."""
    t = u - t0
    if t < 0: return h
    T = math.sqrt(2 * h / g)
    if t < T: return h - g * t * t / 2
    t -= T; v = math.sqrt(2 * g * h) * e
    while v > .25:
        if t < 2 * v / g: return v * t - g * t * t / 2
        t -= 2 * v / g; v *= e
    return 0.


# ---------- shapes: triangles with normals ----------
def _tri(P, N): return np.asarray(P, 'f4').reshape(-1, 3), np.asarray(N, 'f4').reshape(-1, 3)
@lru_cache(None)
def m_box():
    P, N = [], []
    for ax in range(3):
        for s in (-1, 1):
            n = np.zeros(3); n[ax] = s; a, b = np.roll([1, 0, 0], ax + 1), np.roll([1, 0, 0], ax + 2); q = [n - a - b, n + a - b, n + a + b, n - a + b]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]; N += [n] * 6
    return _tri(P, N)
@lru_cache(None)
def m_rib(n):
    """A box cut into n floors along y, so that it can be bent."""
    P, N = m_box(); P, N = P.reshape(-1, 6, 3), N.reshape(-1, 6, 3); A, B = [], []
    for q, m in zip(P, N):
        for i in range(n if abs(m[0, 1]) < .5 else 1):
            z = q.copy(); z[:, 1] = -1 + (i + (q[:, 1] + 1) / 2) * 2 / n if abs(m[0, 1]) < .5 else q[:, 1]; A.append(z); B.append(m)
    return np.concatenate(A).astype('f4'), np.concatenate(B).astype('f4')
def _grid(V, M):
    """Triangles over a grid of points and normals of shape (rows, columns, 3)."""
    f = lambda A: np.stack([A[:-1, :-1], A[1:, :-1], A[1:, 1:], A[:-1, :-1], A[1:, 1:], A[:-1, 1:]], 2).reshape(-1, 3); return f(V).astype('f4'), f(M).astype('f4')
@lru_cache(None)
def m_ball(n=20):
    a, b = np.meshgrid(np.linspace(-PI / 2, PI / 2, n + 1), np.linspace(0, 2 * PI, 2 * n + 1), indexing='ij'); V = np.stack([np.cos(a) * np.sin(b), np.sin(a), np.cos(a) * np.cos(b)], -1); return _grid(V, V)
@lru_cache(None)
def m_lathe(prof, n=40):
    """A turned shape: prof is a tuple of (radius, height); each stretch keeps its own normal, so that its edges show."""
    A = np.linspace(0, 2 * PI, n + 1); P, N = [], []
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        L = math.hypot(r1 - r0, y1 - y0) or 1; nr, ny = (y1 - y0) / L, -(r1 - r0) / L; V = np.array([[[r * math.sin(a), y, r * math.cos(a)] for a in A] for r, y in ((r0, y0), (r1, y1))]); M = np.array([[[nr * math.sin(a), ny, nr * math.cos(a)] for a in A]] * 2); p, q = _grid(V, M); P.append(p); N.append(q)
    return np.concatenate(P), np.concatenate(N)
CYL = ((0, -1), (1, -1), (1, 1), (0, 1))
@lru_cache(None)
def m_slab(poly, hole=None):
    """A flat shape cut from a board: poly is a tuple of (x, y), thickness from -1 to 1 along z. It must be visible from its middle."""
    Q = np.array(poly); c = Q.mean(0); P, N = [], []; n = len(Q)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]; e = b - a; nn = np.array([e[1], -e[0], 0]) / (np.hypot(*e) or 1); nn = nn if nn[:2] @ ((a + b) / 2 - c) > 0 else -nn
        for z in (-1, 1): P += [[*c, z], [*a, z], [*b, z]]; N += [[0, 0, z]] * 3
        P += [[*a, -1], [*b, -1], [*b, 1], [*a, -1], [*b, 1], [*a, 1]]; N += [nn] * 6
    return _tri(P, N)
HEART = tuple((16 * math.sin(a) ** 3 / 16, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2) / 16) for a in np.linspace(0, 2 * PI, 48, endpoint=False))
def tube(pts, r, n=14, flat=False):
    """A hose through points, with round ends. r is one radius or one for each point."""
    p = np.asarray(pts, 'f8'); r = np.broadcast_to(r, len(p)).astype('f8'); d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    if not d.any(): d[:] = 0, 0, 1; r = r * 0  # no length yet: nothing to see
    V, M = [], []; up = np.array([0, 0, 1.]) if abs(d[0][2]) < .8 else np.array([1., 0, 0]); A = np.linspace(0, 2 * PI, n + 1)
    def ring(c, t, rad, tilt):
        nonlocal up
        s = np.cross(t, up)
        if np.linalg.norm(s) < 1e-6: s = np.cross(t, np.eye(3)[np.argmin(np.abs(t))])
        s /= np.linalg.norm(s); up = np.cross(s, t); o = np.cos(A)[:, None] * s + np.sin(A)[:, None] * up; V.append(c + o * rad * math.cos(tilt) + t * rad * math.sin(tilt)); M.append(o * math.cos(tilt) + t * math.sin(tilt))
    if flat: V += [np.repeat(p[:1], n + 1, 0), p[0] + (lambda q: q)(0) + np.zeros((n + 1, 3))]; M += [np.repeat(-d[:1], n + 1, 0)] * 2; ring(p[0], d[0], r[0], 0); V[1] = V[2].copy(); M[2] = M[2]
    else: [ring(p[0], d[0], r[0], a) for a in np.linspace(-PI / 2, 0, 5)[:-1]]
    for i in range(len(p)): ring(p[i], d[i], r[i], 0)
    for a in np.linspace(0, PI / 2, 5)[1:]: ring(p[-1], d[-1], r[-1], a)
    return _grid(np.array(V), np.array(M))
def bez(a, b, c, n=9): a, b, c = (np.asarray(q, 'f8') for q in (a, b, c)); k = np.linspace(0, 1, n)[:, None]; return a * (1 - k) ** 2 + 2 * b * k * (1 - k) + c * k * k
def limb(a, c, L, bend, n=9):
    """A rubber arm or leg of length L from a to c; it bends towards bend."""
    a, c = np.asarray(a, 'f8'), np.asarray(c, 'f8'); d = np.linalg.norm(c - a)
    if d > L: c = a + (c - a) * L / d; d = L
    b = np.asarray(bend, 'f8'); return bez(a, (a + c) / 2 + b / (np.linalg.norm(b) or 1) * math.sqrt(max(L * L - d * d, 0)) * .85, c, n), c


def rot(yaw=0., pitch=0., roll=0.):
    """Turn about the upright axis, then lean forward (pitch) and sideways (roll), as a body does."""
    c, s = math.cos(yaw), math.sin(yaw); Y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); c, s = math.cos(pitch), math.sin(pitch); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); c, s = math.cos(roll), math.sin(roll); return Y @ X @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
class At:
    """A place to build in: where it is, how it is turned, how large."""
    def __init__(s, x=0., y=0., z=0., yaw=0., pitch=0., roll=0., k=1., R=None, o=None): s.R = rot(yaw, pitch, roll) * k if R is None else R; s.o = np.array([x, y, z], 'f8') if o is None else np.asarray(o, 'f8')
    def __call__(s, *p): return s.o + s.R @ np.array(p if len(p) == 3 else p[0], 'f8')
    def at(s, x=0., y=0., z=0., yaw=0., pitch=0., roll=0., k=1.): return At(R=s.R @ (rot(yaw, pitch, roll) * k), o=s(x, y, z))
O = At()
class Scene:
    """Collects solids. Things in one group get one heavy outline; each solid is a part of its own unless part is given."""
    def __init__(s, turn=-.47): s.turn = turn; s.v = []; s.n = 0; s.g = 1; s.fade = 1.; s.dark = True
    def group(s): s.g += 1; return s
    def add(s, m, q, size=(1, 1, 1), at=O, col=WHITE, pos=(0, 0, 0), R=None, part=None, soft=False, plain=False, shadow=True, a=1.):
        """Place mesh m. soft: no inner creases. plain: no thin lines at all, for things that are ink."""
        a *= s.fade
        if a <= .004: return
        s.n += 1; P, N = m; A = at.R @ (np.eye(3) if R is None else R); sz = np.array(size, 'f8'); p = (P * sz) @ A.T + at(*pos); B = np.linalg.det(A) ** (1 / 3) or 1; n = (N / np.where(sz == 0, 1, sz)) @ (A / B).T
        v = np.empty((len(P), 13), 'f4'); v[:, :3] = p; v[:, 3:6] = n; v[:, 6:9] = col; v[:, 9] = s.n if part is None else -part; v[:, 10] = s.g; v[:, 11] = a; v[:, 12] = soft + 2 * plain + 4 * (shadow and s.dark); s.v.append(v)
    def box(s, x, y, z, hx, hy, hz, col=WHITE, at=O, R=None, **k): s.add(m_box(), 0, (hx, hy, hz), at, col, (x, y, z), R, **k)
    def on(s, x, y0, z, hx, hy, hz, col=WHITE, at=O, **k): s.box(x, y0 + hy, z, hx, hy, hz, col, at, **k)
    def ball(s, x, y, z, r, col=WHITE, at=O, **k): s.add(m_ball(), 0, (r, r, r) if np.isscalar(r) else r, at, col, (x, y, z), soft=True, **k)
    def cyl(s, x, y, z, r, h, col=WHITE, at=O, R=None, **k): s.add(m_lathe(CYL), 0, (r, h, r), at, col, (x, y, z), R, **k)      # h: half its height
    def lathe(s, prof, x, y, z, col=WHITE, at=O, k_=1., **k): s.add(m_lathe(prof), 0, (k_, k_, k_), at, col, (x, y, z), **k)
    def slab(s, poly, x, y, z, k_=1., th=.05, col=WHITE, at=O, R=None, **k): s.add(m_slab(poly), 0, (k_, k_, th), at, col, (x, y, z), R, **k)
    def hose(s, pts, r, col=WHITE, at=O, flat=False, **k): s.add(tube(pts, r, flat=flat), 0, (1, 1, 1), at, col, soft=True, **k)


# ---------- the press ----------
VERT = '''#version 330
in vec3 p; in vec3 n; in vec3 c; in vec4 q; uniform vec3 R, U, D, C; uniform vec2 S; uniform float shad; out vec3 N, c_; flat out vec4 q_; out float z;
void main() { vec3 w = p; if (shad > .5) { vec3 L = vec3(-.50, 1., .42); w -= L * (max(p.y, 0.) / L.y); w.y = -.002; if (q.w < 3.5) w = vec3(1e5); } vec3 e = w - C; z = dot(e, D); N = n; c_ = c; q_ = q; gl_Position = vec4(dot(e, R) * S.x, dot(e, U) * S.y + .08, clamp(z / 120., -1., 1.), 1.); }'''
FRAG = '''#version 330
in vec3 N, c_; flat in vec4 q_; in float z; uniform vec3 D, paper; uniform float shad; layout(location = 0) out vec4 col; layout(location = 1) out vec4 geo; layout(location = 2) out vec4 ids;
void main() { if (shad > .5) { col = vec4(mix(paper, paper * vec3(.885, .885, .895), q_.z), 1.); geo = vec4(0., 1., 0., 90.); ids = vec4(0., 0., 1., 0.); return; }
  vec3 n = normalize(N); if (dot(n, D) > 0.) n = -n; float l = dot(n, normalize(vec3(-.62, 1., .85))); float s = mix(.83, 1., smoothstep(.02, .07, l));
  vec3 k = c_ * mix(vec3(.80, .81, .84), vec3(1.), (s - .83) / .17); col = vec4(mix(paper, k, q_.z), 1.); geo = vec4(n, z); ids = vec4(q_.x, q_.y, q_.z, mod(q_.w, 4.)); }'''
QUAD = '''#version 330
void main() { gl_Position = vec4(vec2((gl_VertexID << 1) & 2, gl_VertexID & 2) * 2. - 1., 0., 1.); }'''
EDGE = '''#version 330
uniform sampler2D col, geo, ids; uniform float r1, r2, thr; uniform vec3 ink, paper; out vec4 o;
void main() { ivec2 p = ivec2(gl_FragCoord.xy), hi = textureSize(col, 0) - 1; vec4 g = texelFetch(geo, p, 0), d = texelFetch(ids, p, 0); float e = 0.; int f = int(d.w + .5);
  for (int i = 0; i < 16; i++) { float a = float(i) * .392699; vec2 w = vec2(cos(a), sin(a));
    ivec2 q = clamp(p + ivec2(round(w * r2)), ivec2(0), hi); vec4 dd = texelFetch(ids, q, 0); vec4 gg = texelFetch(geo, q, 0);
    if (dd.y != d.y) e = max(e, g.w < gg.w ? d.z : dd.z);
    q = clamp(p + ivec2(round(w * r1)), ivec2(0), hi); dd = texelFetch(ids, q, 0); gg = texelFetch(geo, q, 0); int ff = int(dd.w + .5); float k = g.w < gg.w ? d.z : dd.z;
    if (dd.x != d.x && (f < 2 || ff < 2)) e = max(e, k);
    else if (dd.x == d.x && f == 0 && dot(gg.xyz, g.xyz) < .93) e = max(e, k);
    if (i < 8 && dd.x == d.x && f < 2) { ivec2 m = clamp(p - ivec2(round(w * r1)), ivec2(0), hi); vec4 h = texelFetch(geo, m, 0); if (texelFetch(ids, m, 0).x == d.x && abs(gg.w + h.w - 2. * g.w) > thr) e = max(e, d.z); } }
  o = vec4(mix(texelFetch(col, p, 0).rgb, ink, e), g.w); }'''
SHRINK = '''#version 330
uniform sampler2D s; uniform int mode; out vec4 o;
void main() { ivec2 p = ivec2(gl_FragCoord.xy) * 2; vec4 a = texelFetch(s, p, 0), b = texelFetch(s, p + ivec2(1, 0), 0), c = texelFetch(s, p + ivec2(0, 1), 0), d = texelFetch(s, p + 1, 0); o = mode == 0 ? vec4(((a + b + c + d) * .25).bgr, 1.) : vec4(min(min(a.a, b.a), min(c.a, d.a))); }'''
BACK = '''#version 330
uniform vec3 paper; layout(location = 0) out vec4 col; layout(location = 1) out vec4 geo; layout(location = 2) out vec4 ids;
void main() { col = vec4(paper, 1.); geo = vec4(0., 1., 0., 90.); ids = vec4(0., 0., 1., 0.); }'''
class GPU:
    def __init__(s):
        import moderngl as mg
        s.mg = mg; g = s.g = mg.create_standalone_context(); s.main, s.edge, s.small = g.program(vertex_shader=VERT, fragment_shader=FRAG), g.program(vertex_shader=QUAD, fragment_shader=EDGE), g.program(vertex_shader=QUAD, fragment_shader=SHRINK); s.back = g.program(vertex_shader=QUAD, fragment_shader=BACK)
        w, h = W * 2, H * 2; s.t = [g.texture((w, h), 4, dtype='f2'), g.texture((w, h), 4, dtype='f4'), g.texture((w, h), 4, dtype='f4')]; s.fb = g.framebuffer(s.t, g.depth_texture((w, h))); s.line = g.texture((w, h), 4, dtype='f4'); s.fl = g.framebuffer([s.line]); s.out = g.framebuffer([g.texture((W, H), 4)]); s.dep = g.framebuffer([g.texture((W, H), 1, dtype='f4')])
        for t in (*s.t, s.line): t.filter = mg.NEAREST, mg.NEAREST
        s.q = {p: g.vertex_array(p, []) for p in (s.edge, s.small, s.back)}; s.size = 0
    def load(s, A):
        if A.nbytes > s.size: s.size = int(A.nbytes * 1.5); s.vb = s.g.buffer(reserve=s.size, dynamic=True); s.va = s.g.vertex_array(s.main, [(s.vb, '3f 3f 3f 4f', 'p', 'n', 'c', 'q')])
        s.vb.write(A.tobytes()); return len(A)
@lru_cache(None)
def gpu(): return GPU()
class Cam:
    """An eye far away, as in every instruction sheet: things do not shrink with distance. h: how much height the picture shows."""
    def __init__(s, x=0., y=1.2, z=0., h=6., yaw=.62, pitch=.46):
        s.c = np.array([x, y, z], 'f8'); s.h = h; cp, sp, cy, sy = math.cos(pitch), math.sin(pitch), math.cos(yaw), math.sin(yaw); s.D = -np.array([sy * cp, sp, cy * cp]); s.R = np.array([cy, 0, -sy]); s.U = np.array([-sy * sp, cp, -cy * sp])
    def __call__(s, *p): e = np.asarray(p if len(p) == 3 else p[0], 'f8') - s.c; k = H / s.h; return W / 2 + e @ s.R * k, H * .46 - e @ s.U * k, e @ s.D
def shoot(S, cam, line=1.):
    """Draw the scene; returns the picture (BGRA)."""
    g = gpu(); mg = g.mg; m = g.main; n = g.load(np.concatenate(S.v)) if S.v else 0; g.fb.use(); g.g.disable(mg.BLEND | mg.DEPTH_TEST | mg.CULL_FACE); g.fb.clear(0, 0, 0, 1, depth=1.); g.back['paper'].value = PAPER; g.q[g.back].render(vertices=3); g.g.enable(mg.DEPTH_TEST)
    for a, b in (('R', cam.R), ('U', cam.U), ('D', cam.D), ('C', cam.c), ('paper', PAPER)): m[a].value = tuple(map(float, b))
    m['S'].value = 2 / cam.h * H / W, 2 / cam.h
    if n: m['shad'].value = 1.; g.va.render(vertices=n); m['shad'].value = 0.; g.va.render(vertices=n)
    g.g.disable(mg.DEPTH_TEST); e = g.edge; [t.use(i) for i, t in enumerate(g.t)]; e['col'].value, e['geo'].value, e['ids'].value = 0, 1, 2; e['r1'].value, e['r2'].value, e['thr'].value = 1.7 * line * H / 1080, 4.4 * line * H / 1080, .030; e['ink'].value = INK; g.fl.use(); g.q[e].render(vertices=3)
    g.line.use(0); g.small['s'].value = 0; g.small['mode'].value = 0; g.out.use(); g.q[g.small].render(vertices=3); im = np.frombuffer(g.out.read(components=4), 'u1').reshape(H, W, 4)[::-1].copy(); shoot.cam = cam; shoot.z = None; return im
def depth():
    if shoot.z is None: g = gpu(); g.line.use(0); g.small['mode'].value = 1; g.dep.use(); g.q[g.small].render(vertices=3); shoot.z = np.frombuffer(g.dep.read(components=1, dtype='f4'), 'f4').reshape(H, W)[::-1]
    return shoot.z


# ---------- lettering ----------
WG = {'head': ('Archivo', 900, 100), 'wide': ('Archivo', 900, 125), 'body': ('Archivo', 600, 100), 'thin': ('Archivo', 400, 100), 'zh': ('NotoSansSC', 700, 0), 'zb': ('NotoSansSC', 900, 0)}
KEEP = []                                                 # Skia only points at these, so they have to stay alive
@lru_cache(None)
def face(n):
    f, w, wd = WG[n]; t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{f}.ttf')); C = skia.FontArguments.VariationPosition.Coordinate; tag = lambda x: int.from_bytes(x.encode(), 'big'); a = skia.FontArguments(); q = [C(tag('wght'), w)] + ([C(tag('wdth'), wd)] if wd else []); co = skia.FontArguments.VariationPosition.Coordinates(q); vp = skia.FontArguments.VariationPosition(co); a.setVariationDesignPosition(vp); r = t.makeClone(a); KEEP.append((q, co, vp, a, t)); return r
@lru_cache(4000)
def font(n, s): f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def tw(s, size, f='head'): return font(f, size).measureText(s)
def P(col, a=1., w=0., dash=None):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col, clamp(a)))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    return p
class Pen:
    """Everything flat: numbers, words, arrows, crosses, and pages lying on surfaces of the scene."""
    def __init__(s, im): s.im = im; s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), im, W * 4); s.c = s.sf.getCanvas(); s.cam = getattr(shoot, 'cam', None)
    def text(s, t, x, y, size, a=1., f='head', col=INK, al=.5):
        if a > .004 and t and size > .5: s.c.drawString(t, x - tw(t, size, f) * al, y, font(f, size), P(col, a))
    def two(s, en, zh, x, y, size, a=1., f='body', col=INK, al=.5, zk=.74): s.text(en, x, y, size, a, f, col, al); s.text(zh, x, y + size * 1.02, size * zk, a, 'zh', col, al)
    def rect(s, x, y, w, h, col=WHITE, a=1., r=0, line=0., ink=INK, dash=None):
        q = skia.Rect.MakeXYWH(x, y, w, h)
        if col and a > .004: s.c.drawRoundRect(q, r, r, P(col, a))
        if line and a > .004: s.c.drawRoundRect(q, r, r, P(ink, a, line, dash))
    def poly(s, pts, col, a=1., w=0., close=True): q = skia.Path(); q.addPoly([skia.Point(float(x), float(y)) for x, y in pts], close); s.c.drawPath(q, P(col, a, w))
    def dot(s, x, y, r, col=INK, a=1., w=0.): s.c.drawCircle(x, y, max(r, 0), P(col, a, w)) if a > .004 else None
    def line(s, pts, k=1., w=6., col=INK, a=1., dash=None, head=0., smooth=True):
        """A line drawn as far as k; with head it ends in an arrow."""
        if k <= 0 or a <= .004: return
        p = [np.array(q[:2], 'f8') for q in pts]; q = skia.Path(); q.moveTo(*map(float, p[0]))
        if smooth and len(p) > 2:
            for i in range(1, len(p) - 1): m = (p[i] + p[i + 1]) / 2 if i < len(p) - 2 else p[-1]; q.quadTo(*map(float, p[i]), *map(float, m))
        else: [q.lineTo(*map(float, z)) for z in p[1:]]
        M = skia.PathMeasure(q, False); L = M.getLength(); d = L * clamp(k); e = skia.Path(); M.getSegment(0, max(0, d - head * .7), e, True); s.c.drawPath(e, P(col, a, w, dash))
        if head:
            t, v = M.getPosTan(d); n = np.array([-v.y(), v.x()]) if callable(getattr(v, 'y', None)) else np.array([-v.fY, v.fX]); f = np.array([n[1], -n[0]]); t = np.array([t.x(), t.y()]) if callable(getattr(t, 'x', None)) else np.array([t.fX, t.fY]); s.poly([t, t - f * head + n * head * .55, t - f * head - n * head * .55], col, a)
    def cross(s, x, y, r, k=1., w=22., col=RED):
        """The big cross over the wrong way to do it."""
        s.line([(x - r, y - r), (x + r, y + r)], ramp(k, 0, .5), w, col); s.line([(x + r, y - r), (x - r, y + r)], ramp(k, .5, 1), w, col)
    def tick(s, x, y, r, k=1., w=18., col=INK): s.line([(x - r, y), (x - r * .3, y + r * .7), (x + r, y - r * .8)], k, w, col, smooth=False)
    def bubble(s, x, y, w, h, tip, a=1., r=30, col=WHITE, line=5., ink=INK, fg=None):
        """A balloon centred on x, y, with a tail to tip."""
        if a <= .004: return
        q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), r, r); bx = clamp(tip[0], x - w * .30, x + w * .30); by = y + (h / 2 - 6 if tip[1] > y else -h / 2 + 6); t = skia.Path(); t.addPoly([skia.Point(float(bx - 22), float(by)), skia.Point(float(tip[0]), float(tip[1])), skia.Point(float(bx + 22), float(by))], True); q = skia.Op(q, t, skia.kUnion_PathOp); s.c.drawPath(q, P(col, a)); s.c.drawPath(q, P(ink, a, line))
    def say(s, en, zh, x, y, tip, size=42, a=1., f='body', col=INK, bg=WHITE, zk=.74):
        w = max(tw(en, size, f), tw(zh, size * zk, 'zh')) + size * 1.5; h = size * (2.75 if zh else 1.75); s.bubble(x, y, w, h, tip, a, col=bg); s.two(en, zh, x, y + (-size * .06 if zh else size * .34), size, a, f, col, zk=zk)
    def tag(s, en, zh, x, y, size=38, a=1., to=None, col=INK, bg=None, al=.5, zk=.74):
        """A part's name, with a thin line to the part."""
        if a <= .004: return
        w = max(tw(en, size, 'body'), tw(zh, size * zk, 'zh'))
        if to: s.line([(x + (0 if al == .5 else 0), y + (size * 1.15 if to[1] > y else -size)), to[:2]], 1, 3, col, a); s.dot(to[0], to[1], 7, col, a)
        if bg: s.rect(x - w * al - size * .5, y - size * 1.05, w + size, size * (2.45 if zh else 1.5), bg, a, 10)
        s.two(en, zh, x, y, size, a, 'body', col, al, zk)
    def on(s, at, w, h, draw, sx=1., sy=1., hide=True):
        """Paint on a surface: at places a page of w by h whose x runs right and y down, sx by sy large, centred, facing +z of at."""
        o, u, v = at(-sx, sy, 0), at(sx, sy, 0), at(-sx, -sy, 0); a, b, c = (s.cam(q) for q in (o, u, v)); M = skia.Matrix(); M.setAll((b[0] - a[0]) / w, (c[0] - a[0]) / h, a[0], (b[1] - a[1]) / w, (c[1] - a[1]) / h, a[1], 0, 0, 1); d = (b[0] + c[0] - a[0], b[1] + c[1] - a[1]); X, Y = [q[0] for q in (a, b, c, d)], [q[1] for q in (a, b, c, d)]
        if (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]) < 1: return                      # seen from behind
        x0, x1, y0, y1 = max(0, int(min(X)) - 1), min(W, int(max(X)) + 2), max(0, int(min(Y)) - 1), min(H, int(max(Y)) + 2)
        if x1 <= x0 or y1 <= y0: return
        old = s.im[y0:y1, x0:x1].copy(); s.c.save(); s.c.concat(M); s.c.clipRect(skia.Rect.MakeWH(w, h)); draw(s); s.c.restore()
        if hide: A = np.linalg.solve(np.array([[a[0], a[1], 1], [b[0], b[1], 1], [c[0], c[1], 1]]), np.array([a[2], b[2], c[2]])); hid = depth()[y0:y1, x0:x1] < A[0] * np.arange(x0, x1)[None] + A[1] * np.arange(y0, y1)[:, None] + A[2] - .05; s.im[y0:y1, x0:x1][hid] = old[hid]


# ---------- time ----------
@lru_cache(None)
def timeline(): return json.loads((HERE / 'build/timeline.json').read_text('utf8'))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start; s.words = [(re.sub(r"[^\w]", '', w).lower(), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
    def cue(s, w, n=0):
        """When a word is spoken, counted from the start of the shot."""
        q = [a for x, a, _ in s.words if x == w.lower()]; assert len(q) > n, (s.id, w, n, [x[0] for x in s.words]); return q[n]
    def line(s, i): l = s.lines[i]; return l['start'] - s.start, l['end'] - s.start
    def cap(s, i, j): return s.lines[i]['caps'][j]['start'] - s.start
@lru_cache(None)
def shots(): return [Shot(d) for d in timeline()['shots']]

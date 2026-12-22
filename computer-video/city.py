"""The model city: a small 3D renderer in which everything is a box with round edges.

A box with hardly any rounding is a building or a road, a box that is all rounding is a ball or a lamp. The scene is lit by a sun with soft shadows
and by the sky. Whatever glows also throws its colour on the things around it: the scene is drawn once from above, glow only, and blurred.
"""
import json, math, pathlib, re
from functools import lru_cache
import numpy as np, skia
HERE = pathlib.Path(__file__).parent; W, H, FPS = 1920, 1080, 30


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def mix(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())
def path(t, *k):
    """Numbers that glide from one key to the next: (time, value or tuple)."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: q = ease(t, a, b); return tuple(lerp(i, j, q) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, q)
    return k[-1][1]


# ---------- colours ----------
ONE, ZERO = (1., .21, .03), (.30, .40, .50)
CLAY, WHITE, STONE, INK, SUN, BLUE, GREEN, PINK, WOOD, STEEL = (.80, .76, .70), (.90, .88, .85), (.62, .61, .60), (.045, .055, .085), (1., .72, .10), (.20, .42, .80), (.25, .58, .40), (.92, .45, .48), (.56, .36, .22), (.50, .54, .60)
# the hours: direction of the sun, its colour, colour of the sky above, of the horizon, exposure
HOURS = dict(day=((.45, .80, .40), (3.0, 2.75, 2.35), (.46, .60, .80), (.80, .87, .92), 1.), noon=((.25, .95, .30), (3.1, 2.95, 2.7), (.52, .64, .80), (.88, .91, .92), 1.), late=((.75, .42, .35), (3.2, 2.1, 1.25), (.40, .46, .66), (.95, .76, .62), 1.),
             dusk=((.80, .22, .30), (1.9, .85, .55), (.20, .22, .42), (.62, .40, .48), 1.1), night=((-.35, .80, .30), (.34, .44, .72), (.050, .068, .13), (.050, .070, .14), 1.25), dawn=((-.75, .30, .45), (2.6, 1.45, 1.0), (.30, .36, .58), (.96, .74, .66), 1.05))
def hour(a, b=None, k=0.): return HOURS[a] if b is None else tuple(mix(x, y, k) if isinstance(x, tuple) else lerp(x, y, k) for x, y in zip(HOURS[a], HOURS[b]))


# ---------- shapes ----------
def mesh(k):
    """A cube whose corners are made of k steps of a ball. Every vertex knows its corner and its direction."""
    q = [math.tan(math.pi / 4 * i / k) for i in range(k, 0, -1)] + [0.] if k else [0.]; S = [(-x, -1.) for x in q] + [(x, 1.) for x in q[::-1]]; V = []
    for ax in range(3):
        for sg in (-1., 1.):
            def v(i, j):
                d, c = [0.] * 3, [0.] * 3; d[ax], c[ax] = sg, sg; d[(ax + 1) % 3], c[(ax + 1) % 3] = S[i]; d[(ax + 2) % 3], c[(ax + 2) % 3] = S[j]; r = math.sqrt(sum(x * x for x in d)); return (*c, *[x / r for x in d])
            for i in range(len(S) - 1):
                for j in range(len(S) - 1): V += [v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j), v(i + 1, j + 1), v(i, j + 1)]
    return np.array(V, 'f4')
class Scene:
    """A list of boxes. fine boxes are drawn with rounder corners."""
    def __init__(s): s.a, s.b, s.bulk = [], [], []
    def box(s, x, y, z, hx, hy, hz, col=WHITE, em=0., r=.03, yaw=0., fine=False, pitch=0., roll=0.): (s.b if fine else s.a).append((x, y, z, yaw, hx, hy, hz, min(r, hx, hy, hz), *col, em, pitch, roll))
    def on(s, x, y0, z, hx, hy, hz, *a, **k): s.box(x, y0 + hy, z, hx, hy, hz, *a, **k)           # stands on height y0
    def ball(s, x, y, z, r, col=WHITE, em=0.): s.box(x, y, z, r, r, r, col, em, r, 0., True)
    def wire(s, pts, k=0., w=.05, y=None, h=None, dead=ZERO, live=ONE, em=1.9):
        """A wire along points (x, z) or (x, y, z); k is how brightly it is lit, or (from, to) for the part that is lit so far."""
        P = [(p[0], y if y is not None else .04, p[1]) if len(p) == 2 else p for p in pts]; L = [math.dist(a, b) for a, b in zip(P, P[1:])]; T = sum(L) or 1; lo, hi = (0., k[1]) if isinstance(k, tuple) else (0., 1.); br = 1. if isinstance(k, tuple) else k; u = 0.
        for a, b, l in zip(P, P[1:], L):
            for f, g, on in ((0., 1., None),) if not isinstance(k, tuple) else ((0., clamp((hi * T - u) / max(l, 1e-6)), True), (clamp((hi * T - u) / max(l, 1e-6)), 1., False)):
                if g - f < 1e-4: continue
                q = br if on is None else float(on); m = [lerp(i, j, (f + g) / 2) for i, j in zip(a, b)]; d = [abs(j - i) * (g - f) / 2 + w for i, j in zip(a, b)]
                if abs(b[0] - a[0]) > 1e-6 and abs(b[2] - a[2]) > 1e-6: n = math.hypot(b[0] - a[0], b[2] - a[2]) * (g - f) / 2; s.box(*m, n + w, h or w, w, mix(dead, live, q), em * q, w * .5, -math.atan2(b[2] - a[2], b[0] - a[0]))
                else: s.box(*m, d[0], d[1] if abs(b[1] - a[1]) > 1e-6 else (h or w), d[2], mix(dead, live, q), em * q, w * .5)
            u += l
    def lamp(s, x, y, z, k, r=.13, live=ONE): s.on(x, y, z, r * 1.25, r * .28, r * 1.25, STEEL, 0, .03); s.box(x, y + r * 1.15, z, r, r, r, mix((.55, .62, .70), live, k), 2.4 * k, r, 0., True)
    def idiot(s, x, y, z, yaw=0., k=1., run=0., t=0., blink=True, look=0., col=SUN, squash=1., mood=0.):
        """A yellow cube on two legs. run is how fast it runs; look turns its eyes."""
        ca, sa = math.cos(yaw), math.sin(yaw); at = lambda a, b, c: (x + k * (a * ca + c * sa), y + k * b, z + k * (-a * sa + c * ca)); ph = t * 26.; hop = abs(math.sin(ph)) * .10 * run; b = .30 * squash
        s.box(*at(0, .22 + b + hop, 0), .30 * k, b * k, .27 * k, col, .12, .10 * k, yaw, True)
        for i, q in ((-1, 0.), (1, math.pi)): s.box(*at(.13 * i, .13 + .5 * hop + .05 * run * max(0, math.sin(ph + q)), .16 * run * math.sin(ph + q)), .055 * k, .13 * k, .055 * k, INK, 0, .05 * k, yaw, True); shut = blink and (t * .37 + .13) % 1 < .025; s.box(*at(.115 * i + .06 * look, .25 + b * 1.15 + hop, .275), .038 * k, (.012 if shut else .075) * k, .02 * k, INK, 0, .02 * k, yaw, True)
    def many(s, arr): s.bulk.append(np.asarray(arr, 'f4'))                                          # rows of 14 numbers, as in box()


# ---------- shaders ----------
VERT = '''#version 330
in vec3 c; in vec3 n; in vec4 ip; in vec4 ih; in vec4 ic; in vec2 ir; uniform mat4 VP; out vec3 wp, wn; flat out vec4 col;
void main(){ vec3 q = c * (ih.xyz - ih.w) + n * ih.w, m = n; float a = cos(ir.y), b = sin(ir.y); q.xy = mat2(a, b, -b, a) * q.xy; m.xy = mat2(a, b, -b, a) * m.xy; a = cos(ir.x); b = sin(ir.x); q.yz = mat2(a, b, -b, a) * q.yz; m.yz = mat2(a, b, -b, a) * m.yz; a = cos(ip.w); b = sin(ip.w); q.xz = mat2(a, -b, b, a) * q.xz; m.xz = mat2(a, -b, b, a) * m.xz; wp = q + ip.xyz; wn = m; col = ic; gl_Position = VP * vec4(wp, 1); }'''
FRAG = '''#version 330
in vec3 wp, wn; flat in vec4 col; layout(location = 0) out vec4 o; uniform vec3 eye, sd, sc, sky, hor; uniform sampler2DShadow sh; uniform mat4 SM; uniform sampler2D gl0, gl1; uniform vec4 G; uniform vec2 fog; uniform float spread;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec3 N = normalize(wn), V = normalize(eye - wp); vec3 al = col.rgb; float nl = dot(N, sd); vec4 s = SM * vec4(wp + N * spread * .9, 1); vec3 q = s.xyz * .5 + .5; float lit = 0.; float a = h(gl_FragCoord.xy) * 6.28;
  for (int i = 0; i < 14; i++) { float r = sqrt((float(i) + .5) / 14.) * 3.2 / 4096., t = a + float(i) * 2.39996; lit += texture(sh, vec3(q.xy + vec2(cos(t), sin(t)) * r, q.z - .0004)); } lit /= 14.; if (abs(q.x - .5) > .5 || abs(q.y - .5) > .5) lit = 1.; lit *= smoothstep(0., .12, nl);
  vec3 up = mix(hor * .42 + vec3(.10, .085, .07) * dot(sc, vec3(.33)), sky, N.y * .5 + .5); vec3 c = al * (up * .62 + sc * max(nl, 0.) * lit * .56); vec3 R = reflect(-V, N); float F = .04 + .5 * pow(1. - max(dot(N, V), 0.), 5.); c += F * mix(hor, sky, clamp(R.y * 1.4, 0., 1.)) * smoothstep(-.3, .3, R.y) * .7; vec3 Hh = normalize(sd + V); c += sc * lit * .10 * pow(max(dot(N, Hh), 0.), 60.);
  vec2 g = (wp.xz - G.xy) / G.z * .5 + .5; vec2 ns = N.xz * .012; vec3 E = texture(gl0, g + ns).rgb * exp(-max(wp.y - G.w, 0.) * 1.3) * 1.1 + texture(gl1, g + ns * 3.).rgb * exp(-max(wp.y - G.w, 0.) * .5) * .9; c += al * E * (.65 + .35 * N.y);
  c += col.rgb * col.a * (.75 + .25 * dot(N, V)); float d = length(eye - wp); c = mix(c, hor, 1. - exp(-pow(max(d - fog.x, 0.) / fog.y, 1.4))); o = vec4(c, 1); }'''
GLOW = '#version 330\nin vec3 wp, wn; flat in vec4 col; layout(location = 0) out vec4 o; void main(){ o = vec4(col.rgb * col.a, 1); }'
NONE = '#version 330\nvoid main(){}'
QUAD = '#version 330\nin vec2 v; out vec2 uv; void main(){ uv = v * .5 + .5; gl_Position = vec4(v, 0, 1); }'
SKY = '#version 330\nin vec2 uv; out vec4 o; uniform vec3 sky, hor; uniform vec2 pt; void main(){ float y = (uv.y - .5) * pt.y + pt.x; o = vec4(mix(hor, sky, smoothstep(.0, .9, y)), 1); }'
LENS = '''#version 330
in vec2 uv; out vec4 o; uniform sampler2D C, D; uniform vec2 R; uniform float focus, ap, near, far;
float dep(vec2 u){ float d = texture(D, u).r * 2. - 1.; return 2. * near * far / (far + near - d * (far - near)); } float coc(float d){ return clamp(abs(d - focus) / d * ap, 0., 22.); } float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ float d0 = dep(uv), ao = 0., a0 = h(gl_FragCoord.xy) * 6.28; float rad = clamp(R.y * .55 / d0, 4., 90.); for (int i = 1; i < 17; i++) { float r = rad * float(i) / 16., a = a0 + float(i) * 2.39996; vec2 e = vec2(cos(a), sin(a)) * r / R; float x = d0 - dep(uv + e), y = d0 - dep(uv - e); float sc = .012 * d0; float m = x + y; ao += smoothstep(sc * .4, sc * 3., m) * smoothstep(1.6, .5, max(x, y)); } ao = 1. - .60 * ao / 16. * 1.6;
  float c0 = coc(d0); vec3 s = min(texture(C, uv).rgb, vec3(16)); float w = 1.; for (int i = 1; i < 90; i++) { float r = sqrt(float(i) / 90.) * 22., a = float(i) * 2.39996; vec2 u = uv + vec2(cos(a), sin(a)) * r / R; float d = dep(u), c = d > d0 + .15 ? min(coc(d), c0 * 1.6) : coc(d); float k = smoothstep(r - 1.8, r + .8, c); s += min(texture(C, u).rgb, vec3(16)) * k; w += k; } o = vec4(s / w * clamp(ao, .25, 1.), 1); }'''
BLUR = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D C; uniform vec2 px; void main(){ vec3 s = vec3(0); float w = 0.; for (int i = -3; i <= 3; i++) for (int j = -3; j <= 3; j++) { float k = exp(-float(i * i + j * j) / 5.); s += min(texture(C, uv + vec2(i, j) * px).rgb, vec3(12)) * k; w += k; } o = vec4(s / w, 1); }'
POST = '''#version 330
in vec2 uv; out vec4 o; uniform sampler2D C, B0, B1, B2, B3, BASE; uniform float expo, fade; void main(){ vec3 c = texture(C, uv).rgb; vec3 b = .30 * texture(B0, uv).rgb + .25 * texture(B1, uv).rgb + .22 * texture(B2, uv).rgb + .2 * texture(B3, uv).rgb; c = c * .93 + b * .16; c *= expo; vec2 q = uv - .5; c *= 1. - .42 * dot(q, q);
  c = max(c, 0.); vec3 t = c * (2.51 * c * .62 + .03) / (c * .62 * (2.43 * c * .62 + .59) + .14) * .62 ; t = pow(clamp(t, 0., 1.), vec3(1. / 2.2)); t = mix(t, t * t * (3. - 2. * t), .22); float l = dot(t, vec3(.3, .6, .1)); t = mix(vec3(l), t, 1.10); vec2 g = fract(gl_FragCoord.xy * vec2(.754877, .569840)); t += (fract(g.x + g.y + fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453)) - .5) * 1.6 / 255.; o = vec4(clamp(t.bgr, 0., 1.) * fade, 1); }'''


def look(eye, at, fov, near=.05, far=400., roll=0.):
    e, a = np.array(eye, 'f8'), np.array(at, 'f8'); f = a - e; f /= np.linalg.norm(f); r = np.cross(f, (math.sin(roll), math.cos(roll), 0) if abs(f[1]) < .999 else (0, 0, -1)); r /= np.linalg.norm(r); u = np.cross(r, f); V = np.eye(4); V[:3, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ e
    s = 1 / math.tan(math.radians(fov) / 2); P = np.array([[s * H / W, 0, 0, 0], [0, s, 0, 0], [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)], [0, 0, -1, 0]]); return P @ V
def ortho(c, d, r, depth):
    d = np.array(d, 'f8'); d /= np.linalg.norm(d); up = (0, 1, 0) if abs(d[1]) < .99 else (0, 0, -1); x = np.cross(up, d); x /= np.linalg.norm(x); y = np.cross(d, x); V = np.eye(4); V[:3, :3] = x, y, d; q = V[:3, :3] @ np.array(c, 'f8'); st = 2 * r / 4096; q[:2] = np.round(q[:2] / st) * st; V[:3, 3] = -q; return np.diag([1 / r, 1 / r, -1 / depth, 1]) @ V
class GPU:
    def __init__(s):
        import moderngl as mg; s.mg = mg; g = s.g = mg.create_standalone_context(); P = lambda v, f: g.program(vertex_shader=v, fragment_shader=f); s.main, s.shad, s.glow = P(VERT, FRAG), P(VERT, NONE), P(VERT, GLOW); s.sky, s.lens, s.blur, s.post = (P(QUAD, f) for f in (SKY, LENS, BLUR, POST)); s.m = [mesh(1), mesh(5)]; s.vb = [g.buffer(m.tobytes()) for m in s.m]; s.ib = [g.buffer(reserve=56 * 64, dynamic=True) for _ in s.m]; s.cap = [64, 64]; s.va = {}; s.make()
        q = g.buffer(np.array([(-1, -1), (3, -1), (-1, 3)], 'f4').tobytes()); s.q = {p: g.vertex_array(p, [(q, '2f', 'v')]) for p in (s.sky, s.lens, s.blur, s.post)}; T = lambda w, h: g.texture((w, h), 4, dtype='f2')
        s.ms = g.framebuffer([g.renderbuffer((W, H), 4, samples=4, dtype='f2')], g.depth_renderbuffer((W, H), samples=4)); s.c0, s.c1, s.d = T(W, H), T(W, H), g.depth_texture((W, H)); s.d.compare_func = ''; s.fr, s.f1 = g.framebuffer([s.c0], s.d), g.framebuffer([s.c1]); s.st = g.depth_texture((4096, 4096)); s.st.compare_func = '<='; s.st.repeat_x = s.st.repeat_y = False; s.sf = g.framebuffer(depth_attachment=s.st)
        s.bl = [T(W >> k, H >> k) for k in (1, 3, 4, 6)]; s.bf = [g.framebuffer([t]) for t in s.bl]; s.out = g.framebuffer([g.texture((W, H), 4)]); s.gt = [T(1024, 1024), T(512, 512), T(128, 128), T(32, 32)]; s.gf = [g.framebuffer([s.gt[0]], g.depth_renderbuffer((1024, 1024)))] + [g.framebuffer([t]) for t in s.gt[1:]]
        for t in (s.c0, s.c1, *s.bl, *s.gt): t.repeat_x = t.repeat_y = False
    def make(s):
        for i in (0, 1):
            for k in ('main', 'shad', 'glow'): s.va[k, i] = s.g.vertex_array(getattr(s, k), [(s.vb[i], '3f 3f', 'c', 'n'), (s.ib[i], '4f 4f 4f 2f/i', 'ip', 'ih', 'ic', 'ir')], skip_errors=True)
    def load(s, A):
        s.n = [len(a) for a in A]
        if any(n > c for n, c in zip(s.n, s.cap)):
            s.cap = [max(c, int(n * 1.5) + 64) for n, c in zip(s.n, s.cap)]; [v.release() for v in s.va.values()]; [b.release() for b in s.ib]; s.ib = [s.g.buffer(reserve=56 * c, dynamic=True) for c in s.cap]; s.va = {}; s.make()
        for b, a in zip(s.ib, A):
            if len(a): b.write(a.tobytes())
    def draw(s, k): [s.va[k, i].render(vertices=len(s.m[i]), instances=s.n[i]) for i in (0, 1) if s.n[i]]
_gpu = None
def gpu():
    global _gpu
    if _gpu is None: _gpu = GPU()
    return _gpu
def shoot(S, cam, light='day', focus=None, ap=9., area=14., fog=(40., 90.), expo=1., fade=1., centre=None, base=0.):
    """Draw a scene. cam is (eye, target, field of view, roll); area is how far shadows and glow reach round the centre; base is the height of the ground."""
    s = gpu(); g, mg = s.g, s.mg; eye, at, fov, roll = (*cam, 0.)[:4]; sd, sc, sky, hor, ex = HOURS[light] if isinstance(light, str) else light; sd = np.array(sd) / np.linalg.norm(sd); VP = look(eye, at, fov, roll=roll); ce = centre or at
    F = lambda a, more: np.concatenate([np.array(a, 'f4').reshape(-1, 14), *more]); s.load([F(S.a, S.bulk), F(S.b, [])]); M = lambda m: m.T.astype('f4').tobytes(); SM = ortho(ce, sd, area, area * 4); GM = ortho((ce[0], base, ce[2]), (0, 1, 0), area, 60.); GM = np.diag([1 / area, 1 / area, -1 / 200., 1]) @ np.array([[1, 0, 0, -ce[0]], [0, 0, 1, -ce[2]], [0, 1, 0, 0], [0, 0, 0, 1.]])
    g.enable(mg.DEPTH_TEST); g.disable(mg.CULL_FACE); s.sf.use(); s.sf.clear(depth=1.); s.shad['VP'].write(M(SM)); s.draw('shad'); s.gf[0].use(); s.gf[0].clear(0, 0, 0, 1, 1.); s.glow['VP'].write(M(GM)); s.draw('glow'); g.disable(mg.DEPTH_TEST)
    def shrink(src, tex, fb): fb.use(); src.use(0); s.blur['C'].value = 0; s.blur['px'].value = 1.5 / tex.width, 1.5 / tex.height; s.q[s.blur].render(vertices=3)
    for a, b, f in zip(s.gt, s.gt[1:], s.gf[1:]): shrink(a, b, f)
    s.ms.use(); s.ms.clear(0, 0, 0, 1, 1.); q = s.sky; q['sky'].value = sky; q['hor'].value = hor; pt = math.asin(clamp((at[1] - eye[1]) / math.dist(eye, at), -1, 1)); q['pt'].value = pt, math.radians(fov); g.fbo_depth = 0; g.depth_mask = False; s.q[q].render(vertices=3); g.depth_mask = True; g.enable(mg.DEPTH_TEST); q = s.main
    s.st.use(0); s.gt[2].use(1); s.gt[3].use(2)
    for k, v in dict(eye=tuple(map(float, eye)), sd=tuple(sd), sc=sc, sky=sky, hor=hor, sh=0, gl0=1, gl1=2, G=(ce[0], ce[2], area, base), fog=fog, spread=2 * area / 4096 * 2.2).items(): q[k].value = v
    q['VP'].write(M(VP)); q['SM'].write(M(SM)); s.draw('main'); g.copy_framebuffer(s.fr, s.ms); g.disable(mg.DEPTH_TEST); s.f1.use(); s.c0.use(0); s.d.use(1); q = s.lens
    for k, v in dict(C=0, D=1, R=(W, H), focus=float(focus or math.dist(eye, at)), ap=ap, near=.05, far=400.).items(): q[k].value = v
    s.q[q].render(vertices=3); src = s.c1
    for tex, f in zip(s.bl, s.bf): shrink(src, tex, f); src = tex
    s.out.use(); s.c1.use(0); [b.use(1 + i) for i, b in enumerate(s.bl)]; q = s.post; q['C'].value = 0; [setattr(q[f'B{i}'], 'value', 1 + i) for i in range(4)]; q['fade'].value = fade; q['expo'].value = ex * expo; s.q[q].render(vertices=3)
    im = np.frombuffer(s.out.read(components=4), np.uint8).reshape(H, W, 4)[::-1].copy(); shoot.VP = VP; shoot.depth = None; return im
def depth():
    """How far away every point of the last picture is, as the graphics card counts it (-1 near, 1 far)."""
    if shoot.depth is None: shoot.depth = np.frombuffer(gpu().d.read(), 'f4').reshape(H, W)[::-1] * 2 - 1
    return shoot.depth
def project(p): q = shoot.VP @ np.array([*p, 1.]); w = max(q[3], 1e-3); return (q[0] / w * .5 + .5) * W, (.5 - q[1] / w * .5) * H, q[3]


# ---------- lettering ----------
FONT = dict(head='Unbounded.ttf@700', big='Unbounded.ttf@900', body='Figtree.ttf@600', cap='Figtree.ttf@600', mono='JetBrainsMono.ttf@700', zh='NotoSansSC.ttf@700', zc='NotoSansSC.ttf@500')
@lru_cache(None)
def face(n):
    f, _, w = FONT[n].partition('@'); t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts' / f)); assert t, f
    A = skia.FontArguments; p = A.VariationPosition(A.VariationPosition.Coordinates([A.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), float(w))])); a = A(); a.setVariationDesignPosition(p); return t.makeClone(a)
@lru_cache(4000)
def font(n, s): f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def tw(s, size, f='head', sp=0.): return font(f, size).measureText(s) + sp * max(len(s) - 1, 0)
def P(col, a=1., w=0., blur=0.):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*map(int, col), int(255 * clamp(a))))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
NAVY, CREAM, HOT = (24, 30, 48), (255, 250, 240), (232, 84, 20)
class Pen:
    """Lettering over a picture, or painted on a surface in it."""
    def __init__(s, im): s.im = im; s.sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), im, W * 4); s.c = s.sf.getCanvas()
    def text(s, t, x, y, size, a=1., f='head', col=NAVY, align=.5, sp=0., glow=0., gcol=None):
        if a <= .004 or not t: return
        fo = font(f, size); x -= tw(t, size, f, sp) * align; q = []
        if sp:
            for ch in t: q.append((ch, x)); x += fo.measureText(ch) + sp
        else: q = [(t, x)]
        for ch, u in q:
            if glow: s.c.drawString(ch, u, y, fo, P(gcol or ((255, 255, 255) if sum(col) < 380 else (12, 16, 30)), a * glow, size * .16, size * .13))
            s.c.drawString(ch, u, y, fo, P(col, a))
    def two(s, en, zh, x, y, size, a=1., f='head', col=NAVY, align=.5, glow=.7, zk=.62): s.text(en, x, y, size, a, f, col, align, glow=glow); s.text(zh, x, y + size * .98, size * zk, a, 'zh', col, align, glow=glow)
    def chip(s, en, zh, x, y, size=40, a=1., bg=NAVY, fg=CREAM, tail=None):
        """A label like a pill."""
        if a <= .004: return
        w = max(tw(en, size, 'body'), tw(zh, size * .72, 'zh')) + size * 1.3; h = size * (2.25 if zh else 1.5)
        if tail: s.c.drawLine(x, y, *tail[:2], P(bg, a, 4)); s.c.drawCircle(*tail[:2], 7, P(bg, a))
        s.c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), size * .5, size * .5, P(bg, a * .94)); s.text(en, x, y + (-size * .04 if zh else size * .34), size, a, 'body', fg); s.text(zh, x, y + size * .80, size * .72, a, 'zh', fg)
    def plane(s, o, u, v, w, h, draw):
        """Paint on a flat surface in the picture: o is its top left corner, u and v its edges; draw(canvas pen) works in a page of w by h."""
        o, u, v = (np.array(q, 'f8') for q in (o, u, v)); pts = [project(o + u * a + v * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        if min(q[2] for q in pts) < .05: return
        m = skia.Matrix(); ok = m.setPolyToPoly([skia.Point(*q) for q in ((0, 0), (w, 0), (w, h), (0, h))], [skia.Point(float(q[0]), float(q[1])) for q in pts]); xs, ys = [q[0] for q in pts], [q[1] for q in pts]; x0, x1, y0, y1 = max(0, int(min(xs)) - 2), min(W, int(max(xs)) + 3), max(0, int(min(ys)) - 2), min(H, int(max(ys)) + 3)
        if not ok or x1 <= x0 or y1 <= y0: return
        z = []                                       # what stands in front of the surface hides the paint on it
        for a, b in ((0, 0), (1, 0), (0, 1)): c = shoot.VP @ np.array([*(o + u * a + v * b), 1.]); z.append(c[2] / c[3])
        A = np.linalg.solve(np.array([[pts[i][0], pts[i][1], 1.] for i in (0, 1, 3)]), np.array(z)); old = s.im[y0:y1, x0:x1].copy(); s.c.save(); s.c.concat(m); draw(s); s.c.restore(); s.sf.flushAndSubmit() if hasattr(s.sf, 'flushAndSubmit') else None
        hid = depth()[y0:y1, x0:x1] < (A[0] * np.arange(x0, x1)[None] + A[1] * np.arange(y0, y1)[:, None] + A[2]) - 4e-5; s.im[y0:y1, x0:x1][hid] = old[hid]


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

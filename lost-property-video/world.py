"""The engine: a rain city on the graphics card, an umbrella on eight springs, and helpers to pose everybody."""
import math
from pathlib import Path
import numpy as np, moderngl
HERE = Path(__file__).resolve().parent; FPS = 30
V = lambda *a: np.array(a, 'f8'); lerp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = min(max((x - a) / (b - a), 0.), 1.); return u * u * (3 - 2 * u)
def keys(t, *k):
    """Smooth value between (time, value) keys."""
    if t <= k[0][0]: return np.asarray(k[0][1], 'f8') * 1.
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(np.asarray(x, 'f8'), np.asarray(y, 'f8'), ss(a, b, t))
    return np.asarray(k[-1][1], 'f8') * 1.
def glide(t, *k):
    """A curve through (time, point) keys that does not stop at them."""
    T = [a for a, _ in k]; P = np.array([np.asarray(p, 'f8') for _, p in k]); from scipy.interpolate import PchipInterpolator, CubicSpline
    return CubicSpline(T, P, bc_type='clamped')(min(max(t, T[0]), T[-1]))
def unit(v): v = np.asarray(v, 'f8'); return v / np.linalg.norm(v)

def springs(seconds, target, wind, rate=240):
    """Eight ribs, each a sprung strip with two resting shapes: bent down, or blown inside out. wind(t) gives (from below, sideways, direction).
    Returns openness and the eight bends for every 1/60 s."""
    n = int(seconds * rate); dt = 1 / rate; o, vo = float(target(0)), 0.; b, v = np.ones(8), np.zeros(8); R = np.random.default_rng(5); g = np.zeros(8); out = []
    az = np.arange(8) * math.pi / 4
    for i in range(n):
        t = i * dt
        if i % (rate // 60) == 0: out.append(np.r_[o, b])
        up, side, d = wind(t); g += (R.normal(0, 1, 8) * 9 - g * 7) * dt * 3.2; k = 620 * min(max(o, .05), 1) ; F = -up * (1 + .22 * g) - side * np.cos(az - d) * (1 + .6 * g)
        a = -k * b * (b * b - 1) - 15 * v + 260 * ((np.roll(b, 1) + np.roll(b, -1)) / 2 - b) + F * o; v += a * dt; b = np.clip(b + v * dt, -1.35, 1.35)
        vo += (150 * (target(t) - o) - 13 * vo) * dt; o = min(max(o + vo * dt, 0), 1.07)
    return np.array(out)
def brolly(tip, axis, state, spin=0.):
    """tip: the point; axis: from the handle to the point; state: openness and bends."""
    y = unit(axis); x = unit(np.cross(y, V(0, 0, 1) if abs(y[2]) < .95 else V(1, 0, 0))); z = np.cross(x, y); c, s = math.cos(spin), math.sin(spin); x, z = x * c + z * s, z * c - x * s
    o, b = state[0], np.asarray(state[1:]); u = np.clip((b + 1) / 2, -.2, 1.2); th, k = lerp(-.42, .12, u), lerp(-1.15, 1.32, u); return dict(uP=np.asarray(tip, 'f8'), uX=x, uY=y, uZ=z, rib=lerp(1.51, th, o), kap=lerp(.08, k, o), fold=float(np.clip(1 - o * 1.25, 0, 1)), uVis=1.)
def kitty(p, heading=0., look=0., up=0., tail=0., ears=0., paw=None):
    q = dict(cat=np.r_[np.asarray(p, 'f8'), heading], catQ=V(look, up, tail, ears), catVis=1.); return q | (dict(catHang=1., catPaw=np.asarray(paw, 'f8')) if paw is not None else {})
def person(p, heading=0., walk=0., lean=0., sit=0., yaw=0., hand=None): return dict(man=np.r_[np.asarray(p, 'f8'), heading], pose=V(walk, lean, sit, yaw), hand=np.r_[np.asarray(hand if hand is not None else (0, 0, 0), 'f8'), float(hand is not None)], manVis=1.)
def lamps(*a):
    P, C = np.zeros((8, 4)), np.zeros((8, 3))
    for i, (p, w, c) in enumerate(a[:8]): P[i], C[i] = (*p, w), c
    return dict(LP=P, LC=C)
def cam(pos, look, fov=34., roll=0.):
    pos, look = np.asarray(pos, 'f8'), np.asarray(look, 'f8'); f = unit(look - pos); r = unit(np.cross(f, V(0, 1, 0))); u = np.cross(r, f); c, s = math.cos(roll), math.sin(roll); return dict(cam=pos, fwd=f, right=r * c + u * s, up=u * c - r * s, fov=math.tan(math.radians(fov) / 2))
WARM, WHITE, CYAN, ROSE, GREEN, AMBER = (1., .66, .32), (1., .9, .74), (.12, .72, 1.), (1., .22, .42), (.35, 1., .5), (1., .5, .12)

VS = '#version 430\nout vec2 uv; void main(){ uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(uv*2.-1.,0,1); }'
BLUR = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D img; uniform vec2 d; void main(){ c=vec4(0); float w=0.; for(int i=-12;i<=12;i++){ float k=exp(-float(i*i)/50.); c+=min(texture(img,uv+d*float(i)),vec4(8.))*k; w+=k; } c/=w; }'
COPY = '#version 430\nin vec2 uv; out vec4 c; uniform sampler2D img; uniform float k; void main(){ vec4 a=texture(img,uv); c=vec4(min(a.rgb,vec3(12.)),a.a)*k; }'
FULL = dict(place=0, uP=V(0, -99, 0), uX=V(1, 0, 0), uY=V(0, 1, 0), uZ=V(0, 0, 1), rib=np.full(8, .1), kap=np.ones(8), fold=0., uVis=0., cat=V(0, -99, 0, 0), catQ=V(0, 0, 0, 0), catPaw=V(0, .3, 0), catVis=0., catHang=0., man=V(0, -99, 0, 0), pose=V(0, 0, 0, 0), hand=V(0, 0, 0, 0), manVis=0., LP=np.zeros((8, 4)), LC=np.zeros((8, 3)), wet=1., rain=1., dawn=0., flash=0., m1=V(0, 0, 0, 0), m2=V(0, 0, 0, 0), oth=np.zeros((5, 4)), tagp=np.array([(0, 0, 0, -9.)] * 4), rip=np.zeros((6, 4)), T=0.)
class Stage:
    def __init__(s, w=1920, h=1080, sub=4):
        s.w, s.h, s.sub = w, h, sub; s.g = g = moderngl.create_standalone_context(require=430); s.src = (HERE / 'night.glsl').read_text('utf8'); s.P = lambda f: g.program(vertex_shader=VS, fragment_shader=f); s.world = {}
        s.post, s.blur, s.copy = s.P('#version 430\n' + (HERE / 'post.glsl').read_text('utf8')), s.P(BLUR), s.P(COPY); s.vao = {p: g.vertex_array(p, []) for p in (s.post, s.blur, s.copy)}
        T = lambda w, h, d='f2': g.texture((w, h), 4, dtype=d); s.a, s.acc, s.b1, s.b2, s.c1, s.c2, s.out = T(w, h), T(w, h, 'f4'), T(w // 4, h // 4), T(w // 4, h // 4), T(w // 16, h // 16), T(w // 16, h // 16), T(w, h, 'f1')
        for q in (s.acc, s.b1, s.b2, s.c1, s.c2): q.repeat_x = q.repeat_y = False
        s.F = {q: g.framebuffer([q]) for q in (s.a, s.acc, s.b1, s.b2, s.c1, s.c2, s.out)}
    def set(s, p, d):
        for k, v in d.items():
            if k in p:
                u = p[k]; v = np.asarray(v)
                if u.array_length > 1 or v.dtype.kind == 'f' and v.ndim: u.write(v.astype('f4').tobytes())
                else: u.value = v.item()
    def run(s, p, to, d, *tex):
        s.F[to].use(); [q.use(i) for i, q in enumerate(tex)]; s.set(p, d); s.vao[p].render(vertices=3)
    def draw(s, state, frame=0):
        """state(offset) gives the scene at a moment; the sub-frames blur motion and smooth edges."""
        g = s.g; s.F[s.acc].use(); g.clear(0, 0, 0, 0); n = s.sub
        for i in range(n):
            q = FULL | state((i / n - .5) * .5 / FPS); pl = int(q['place'])
            if pl not in s.world: p = s.world[pl] = s.P(f'#version 430\n#define PLACE {pl}\n' + s.src); s.vao[p] = g.vertex_array(p, [])
            p = s.world[pl]; g.disable(moderngl.BLEND); s.run(p, s.a, {k: v for k, v in q.items() if k != 'place'} | dict(res=V(s.w, s.h), jit=V((i + .5) / n - .5, ((i * 2 + 1) % n + .5 * (i * 2 >= n)) / n - .4))); g.finish()
            g.enable(moderngl.BLEND); g.blend_func = moderngl.ONE, moderngl.ONE; s.run(s.copy, s.acc, dict(img=0, k=1. / n), s.a)
        g.disable(moderngl.BLEND)
        for x, y, src, k in ((s.b1, s.b2, s.acc, 4), (s.c1, s.c2, s.b2, 16)): s.run(s.blur, x, dict(img=0, d=V(k / s.w, 0)), src); s.run(s.blur, y, dict(img=0, d=V(0, k / s.h)), x)
        s.run(s.post, s.out, dict(img=0, blr=1, wide=2, frame=float(frame), res=V(s.w, s.h), T=float(q['T']), rain=float(q.get('fall', q['rain'])), near=float(q.get('near', 1.2)), slant=np.asarray(q.get('slant', (.10, .2)), 'f8'), fade=float(q.get('fade', 1.)), expo=float(q.get('expo', 1.15)), fadeCol=V(*q.get('fadeCol', (0, 0, 0)))), s.acc, s.b2, s.c2)
        return np.frombuffer(s.F[s.out].read(components=4), 'u1').reshape(s.h, s.w, 4)[::-1].copy()

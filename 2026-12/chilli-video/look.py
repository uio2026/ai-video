"""The heat camera: things go in with a temperature at every point, and a picture comes out in which every colour is one."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
from things import normals
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; ROOM = 22.6; COLD = 21.0        # the table and the air, and the chilli out of the pantry
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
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

def keys(t, *K):
    """Smoothly from one value to the next: (time, value) pairs."""
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: u = ss(a, b, t); return mixv(x, y, u) if isinstance(x, tuple) else lerp(x, y, u)
    return K[-1][1]

# ---------------------------------------------------------------- the scale: every colour is a temperature
SCALE = [(0, '040a24'), (8, '08123f'), (16, '0c1f63'), (21, '123b96'), (22.6, '2b72c4'), (24.5, '5593d6'), (27.5, '8f72c9'), (30.5, 'c65a9e'), (33.2, 'f07650'), (36, 'ff9d3c'), (41, 'ffc34f'), (50, 'ffdf86'), (68, 'fff5da'), (82, 'ffffff')]
_h = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], 'f8') / 255
def lut(n=2048, top=82.):
    """Between the steps the mixing is done in linear light."""
    T = np.linspace(0, top, n); P = np.array([t for t, _ in SCALE]); C = np.array([_h(c) ** 2.2 for _, c in SCALE]); return np.stack([np.interp(T, P, C[:, i]) for i in range(3)], 1) ** (1 / 2.2)
LUT = lut()
def colour(T): return tuple(int(x * 255 + .5) for x in LUT[int(clamp(T / 82.) * 2047)])
def reading(rgb):
    """Back from a colour to its temperature, as a measuring instrument would do it."""
    c = np.asarray(rgb, 'f8') / 255; i = np.argmin(((LUT - c) ** 2).sum(1)); return i / 2047 * 82.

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

# ---------------------------------------------------------------- the renderer
GLSL = '#version 430\n'
VS = GLSL + '''in vec3 p, n; in float a; in vec4 i0, i1; in vec2 i2; uniform mat4 VP; uniform vec3 eye; uniform float flip; out vec3 P, N, O; out float A; flat out float I;
vec3 turn(vec4 q, vec3 v){ return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void main(){ vec3 w = turn(i1, p * i0.w) + i0.xyz; O = p; N = turn(i1, n); A = a * i2.y + i2.x; I = float(gl_InstanceID); P = w; if (flip > .5){ w.z = -w.z; N.z = -N.z; } gl_Position = VP * vec4(w, 1.); }'''
FS = GLSL + '''in vec3 P, N, O; in float A; flat in float I; uniform vec3 eye; uniform float amb, flip, grain, rim, front, alpha; out vec4 o;
float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float ns(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void main(){ if (flip > .5 && P.z < 0.) discard; if (P.y < front) discard; vec3 e = eye; if (flip > .5) e.z = e.z; vec3 q = P; if (flip > .5) q.z = -q.z; vec3 v = normalize(e - q), n = normalize(N); float d = abs(dot(n, v)); float em = 1. - rim * pow(clamp(1. - d, 0., 1.), 2.6); float T = A + grain * (ns(O * 2.3 + I * 7.) - .5 + .5 * (ns(O * 9. + I * 3.) - .5)); T = mix(amb, T, em); o = vec4(T, distance(e, q), 0., 1.); }'''
TV = GLSL + '''uniform mat4 VP; uniform vec4 span; out vec3 P; void main(){ vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1); P = vec3(mix(span.xy, span.zw, c), 0.); gl_Position = VP * vec4(P, 1.); }'''
TF = GLSL + '''in vec3 P; uniform vec3 eye; uniform vec2 res; uniform sampler2D warm, warm2, mirror; uniform vec4 rect, rect2; uniform float amb, shine, far_; out vec4 o;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float at_(sampler2D s, vec4 r){ vec2 q = (P.xy - r.xy) / (r.zw - r.xy); if (r.z <= r.x || any(lessThan(q, vec2(0))) || any(greaterThan(q, vec2(1)))) return 0.; vec2 e = min(q, 1. - q); return texture(s, q).r * smoothstep(0., .03, min(e.x, e.y)); }
void main(){ vec3 v = normalize(eye - P); float g = ns(P.xy * vec2(.35, 4.)) * .6 + ns(P.xy * vec2(.9, 13.)) * .4; float T = amb + (g - .5) * .42 + at_(warm, rect) + at_(warm2, rect2); vec2 u = gl_FragCoord.xy / res; float m = 0., s = 0.; for (int i = -3; i <= 3; i++) for (int j = -2; j <= 2; j++){ float w = exp(-float(i * i + j * j) * .2); m += w * texture(mirror, u + vec2(i, j * 2) * 2.2 / res).r; s += w; } m = m / s; float F = shine * (.05 + .55 * pow(1. - clamp(v.z, 0., 1.), 4.)); T += (m - amb) * F; float d = distance(eye, P); T = mix(T, amb + .5, smoothstep(far_ * .55, far_, d)); o = vec4(T, d, 0., 1.); }'''
QV = GLSL + 'void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
BF = GLSL + '''out vec4 o; uniform vec2 res; uniform float amb, sky_, T; uniform vec4 blob[6]; uniform float hot[6]; float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec2 u = vec2(gl_FragCoord.x / res.y, gl_FragCoord.y / res.y); float t = amb + .5 + 1.2 * (u.y - .5) * sky_ ; for (int i = 0; i < 6; i++){ vec2 q = abs(u - blob[i].xy) - blob[i].zw; float d = length(max(q, 0.)) + min(max(q.x, q.y), 0.); t += hot[i] * smoothstep(.10, -.10, d); } o = vec4(t, 900., 0., 1.); }'''
PV = GLSL + 'in vec4 q; in float dT; uniform mat4 VP; uniform vec2 res; uniform vec3 right, up; out vec2 u; out float w; void main(){ vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; u = c; w = dT; gl_Position = VP * vec4(q.xyz + (right * c.x + up * c.y) * q.w, 1.); }'
PF = GLSL + 'in vec2 u; in float w; out vec4 o; void main(){ float r = dot(u, u); if (r > 1.) discard; o = vec4(0., 0., w * (1. - r) * (1. - r), 0.); }'
FF = GLSL + '''out vec4 o; uniform sampler2D img, lut; uniform vec2 res, jolt; uniform float focus, aper, seed, noise_, soft, fade, warp, plumeT;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec2 f = gl_FragCoord.xy, u = f / res + jolt; float k = res.y / 1080.; u.x += warp * .004 * sin(u.y * 38. + seed * 60.); vec2 c0 = texture(img, u).rg; float R0 = clamp(aper * abs(1. / focus - 1. / max(c0.g, 1.)) * focus, 0., 26.); float s = 0., w = 0.; const float G = 2.39996323;
  for (int i = 0; i < 56; i++){ float r = sqrt((float(i) + .5) / 56.); vec2 d = vec2(cos(float(i) * G), sin(float(i) * G)) * r; float Rm = max(R0, soft); vec2 c = texture(img, u + d * Rm * k / res).rg; float R = clamp(aper * abs(1. / focus - 1. / max(c.g, 1.)) * focus, 0., 26.); float a = c.g < c0.g - 1. ? smoothstep(r * Rm - 1.5, r * Rm + .5, max(R, soft)) : 1.; s += c.r * a; w += a; }
  float t = s / max(w, 1e-3); t = mix(t, plumeT, 1. - exp(-texture(img, u).b)); vec2 px = floor(f / (2. * k)); t += noise_ * ((h(px + seed * 97.) + h(px + 31. + seed * 53.) - 1.) * .55 + (h(vec2(px.x, 7.)) - .5) * .16 + (h(vec2(3., px.y)) - .5) * .10); vec3 c = texture(lut, vec2(clamp(t / 82., 0., 1.) * 2047. / 2048. + .5 / 2048., .5)).rgb; vec2 q = f / res - .5; c *= 1. - dot(q, q) * .16; c += (h(f + seed) - .5) / 255.; o = vec4(c * fade, 1.); }'''
_g = {}
def gl(w, h):
    import moderngl as m
    if 'c' not in _g:
        c = _g['c'] = m.create_standalone_context(require=430); c.enable(m.DEPTH_TEST); Q = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); _g.update(P=Q(VS, FS), T=Q(TV, TF), B=Q(QV, BF), S=Q(PV, PF), F=Q(QV, FF)); _g['vt'], _g['vb'], _g['vf'] = (c.vertex_array(_g[k], []) for k in 'TBF'); t = _g['lut'] = c.texture((2048, 1), 3, (LUT * 255 + .5).astype('u1').tobytes(), alignment=1); t.repeat_x = False; _g['mesh'] = {}; _g['data'] = np.load(HERE / 'build/things.npz'); _g['zero'] = c.texture((2, 2), 1, bytes(16), dtype='f4')
        _g['ps'] = c.buffer(reserve=20 * 4000); _g['vs'] = c.vertex_array(_g['S'], [(_g['ps'], '4f 1f/i', 'q', 'dT')])
    if _g.get('size') != (w, h):
        c = _g['c']; _g['size'] = (w, h); _g['ms'] = c.framebuffer([c.renderbuffer((w, h), 4, samples=4, dtype='f4')], c.depth_renderbuffer((w, h), samples=4)); _g['img'] = c.texture((w, h), 4, dtype='f4'); _g['one'] = c.framebuffer([_g['img']]); _g['mir'] = c.texture((w, h), 4, dtype='f4'); _g['mirf'] = c.framebuffer([_g['mir']]); _g['out'] = c.texture((w, h), 3); _g['outf'] = c.framebuffer([_g['out']]); [setattr(t, a, False) for t in (_g['img'], _g['mir']) for a in ('repeat_x', 'repeat_y')]
    return _g
def put(pr, **k):
    for n, v in k.items():
        if n in pr:
            if isinstance(v, np.ndarray): pr[n].write(v.astype('f4').tobytes())
            else: pr[n].value = v
def mesh(name): D = gl(*_g.get('size', (W, H)))['data']; return D[f'{name}.v'], D[f'{name}.t'], D[f'{name}.n'], D[f'{name}.T']
_keep = {}
def arr(name):
    if name not in _keep: _keep[name] = mesh(name)
    return _keep[name]
def _vao(g, name):
    M = g['mesh']
    if name not in M: c = g['c']; a = arr(name); b = c.buffer(np.concatenate([a[0], a[2], a[3][:, None]], 1).astype('f4').tobytes(), dynamic=True); i = c.buffer(reserve=40 * 4000, dynamic=True); M[name] = (c.vertex_array(g['P'], [(b, '3f 3f 1f', 'p', 'n', 'a'), (i, '4f 4f 2f/i', 'i0', 'i1', 'i2')], c.buffer(a[1].astype('i4').tobytes())), b, i, [False])
    return M[name]
def fill(m, d):
    """The points of one thing, as warm as it is: written just before it is drawn, because two things may share a shape and not their warmth."""
    v, T = d.get('v'), d.get('Tv'); new = v is not None or T is not None
    if new or m[3][0]:
        if '_b' not in d: a = arr(d['name']); p = a[0] if v is None else v; n = a[2] if v is None else normals(p, a[1]); d['_b'] = np.concatenate([p, n, (a[3] if T is None else T)[:, None]], 1).astype('f4').tobytes()
        m[1].write(d['_b']); m[3][0] = new
def quat(ax, deg): ax = np.asarray(ax, 'f8'); ax = ax / np.linalg.norm(ax); a = math.radians(deg) / 2; return np.array([*(ax * math.sin(a)), math.cos(a)])
def qmul(a, b): (x, y, z, w), (X, Y, Z, Q) = a, b; return np.array([w * X + x * Q + y * Z - z * Y, w * Y - x * Z + y * Q + z * X, w * Z + x * Y - y * X + z * Q, w * Q - x * X - y * Y - z * Z])
def qrot(q, v): v = np.asarray(v, 'f8'); u = q[:3]; return v + 2 * np.cross(u, np.cross(u, v) + q[3] * v)
def frame_to(x, z):
    """The turn that takes the x axis to x and the z axis (about) to z."""
    x = np.asarray(x, 'f8') / np.linalg.norm(x); y = np.cross(z, x); y /= np.linalg.norm(y); z = np.cross(x, y); m = np.stack([x, y, z], 1); t = m.trace()
    if t > 0: s = math.sqrt(t + 1) * 2; return np.array([(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4])
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-9)) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s; return q
ID = np.array([0, 0, 0, 1.])
class Cam:
    def __init__(s, eye, to, fov=30., focus=None, aper=9., roll=0.):
        s.eye, s.to = np.array(eye, 'f8'), np.array(to, 'f8'); f = s.to - s.eye; d = np.linalg.norm(f); s.f = f / d; r = np.cross(s.f, (0, 0, 1.)); s.r = r / np.linalg.norm(r); s.u = np.cross(s.r, s.f); a = math.radians(roll); s.r, s.u = s.r * math.cos(a) + s.u * math.sin(a), s.u * math.cos(a) - s.r * math.sin(a); s.fov, s.focus, s.aper = fov, focus or d, aper
    def vp(s, w, h): k = 1 / math.tan(math.radians(s.fov) / 2); n, F = max(s.focus * .02, .05), 4000.; V = np.eye(4); V[:3, :3] = np.stack([s.r, s.u, -s.f]); V[:3, 3] = -V[:3, :3] @ s.eye; P = np.zeros((4, 4)); P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = k, k * w / h, (F + n) / (n - F), 2 * F * n / (n - F), -1; return P @ V
    def see(s, p, w=W, h=H): q = s.vp(w, h) @ np.array([*p, 1.]); return ((q[0] / q[3] + 1) / 2 * w, (1 - q[1] / q[3]) / 2 * h)
def thing(name, p=(0, 0, 0), q=ID, s=1., T=0., k=1., **o):
    """One thing, or many of the same: where, how it is turned, how large, how much warmer than its own temperatures (k=0: exactly T)."""
    p = np.atleast_2d(np.asarray(p, 'f4')); n = len(p); I = np.zeros((n, 10), 'f4'); I[:, :3] = p; I[:, 3] = s; I[:, 4:8] = q; I[:, 8] = T; I[:, 9] = k; return dict(name=name, I=I, **o)
def shoot(cam, things, table=None, warm=(), blobs=(), plume=None, amb=ROOM, rim=.55, shine=1., size=(W, H), seed=0., noise_=.16, soft=1.5, fade=1., jolt=(0., 0.), warp=0., front=-1e9, raw=False, plumeT=48., sky_=1., far_=260.):
    """One picture. table: (x0, y0, x1, y1) or None; warm: [(surface temperatures above the room, rect)]; plume: rows of x, y, z, radius, warmth."""
    import moderngl as m
    g = gl(*size); c = g['c']; vp = cam.vp(*size).T; e = tuple(cam.eye.tolist()); P, X = g['P'], []
    for d in things: X.append((_vao(g, d['name']), d))
    def draw(flip, only=None):
        for v, d in X:
            fill(v, d); v[2].orphan(); v[2].write(d['I'].tobytes()); put(P, grain=d.get('grain', .35), rim=d.get('rim', rim), front=d.get('front', front)); v[0].render(m.TRIANGLES, instances=len(d['I']))
    put(P, VP=vp, eye=e, amb=amb, flip=0.); T_ = g['T']; g['ms'].use(); c.clear(amb, 900., 0., 1.); c.disable(m.DEPTH_TEST); B = g['B']; bl = (list(blobs) + [(0, 0, 0, 0, 0)] * 6)[:6]; put(B, res=tuple(map(float, size)), amb=amb, sky_=sky_); B['blob'].value = [tuple(map(float, b[:4])) for b in bl]; B['hot'].value = [float(b[4]) for b in bl]; g['vb'].render(vertices=3); c.copy_framebuffer(g['mirf'], g['ms']); c.enable(m.DEPTH_TEST)
    if table:
        put(P, flip=1.); draw(True); c.copy_framebuffer(g['mirf'], g['ms']); g['ms'].use(); g['ms'].clear(amb, 900., 0., 1.); c.disable(m.DEPTH_TEST); g['vb'].render(vertices=3); c.enable(m.DEPTH_TEST); put(P, flip=0.); tx = []
        for i in range(2):
            if i < len(warm): a, r = warm[i]; a = np.ascontiguousarray(a, 'f4'); t = c.texture((a.shape[1], a.shape[0]), 1, a.tobytes(), dtype='f4', alignment=4); t.repeat_x = t.repeat_y = False; tx.append(t); t.use(i); put(T_, **{('rect', 'rect2')[i]: tuple(map(float, r))})
            else: g['zero'].use(i); put(T_, **{('rect', 'rect2')[i]: (0., 0., 0., 0.)})
        g['mir'].use(2); put(T_, VP=vp, eye=e, span=tuple(map(float, table)), res=tuple(map(float, size)), warm=0, warm2=1, mirror=2, amb=amb, shine=shine, far_=far_); g['vt'].render(m.TRIANGLE_STRIP, vertices=4); [t.release() for t in tx]
    draw(False); c.copy_framebuffer(g['one'], g['ms'])
    if plume is not None and len(plume):
        c.disable(m.DEPTH_TEST); c.enable(m.BLEND); c.blend_func = m.ONE, m.ONE; g['one'].use(); a = np.asarray(plume, 'f4')[:4000]; g['ps'].orphan(); g['ps'].write(a.tobytes()); put(g['S'], VP=vp, right=tuple(cam.r.tolist()), up=tuple(cam.u.tolist())); g['vs'].render(m.TRIANGLE_STRIP, vertices=4, instances=len(a)); c.disable(m.BLEND); c.enable(m.DEPTH_TEST)
    if raw: return np.frombuffer(g['img'].read(), 'f4').reshape(size[1], size[0], 4)[::-1, :, 0].copy()
    c.disable(m.DEPTH_TEST); g['outf'].use(); g['img'].use(0); g['lut'].use(1); put(g['F'], img=0, lut=1, res=tuple(map(float, size)), jolt=tuple(map(float, jolt)), focus=float(cam.focus), aper=float(cam.aper), seed=float((seed * 7.13) % 1), noise_=noise_, soft=soft, fade=fade, warp=warp, plumeT=float(plumeT)); g['vf'].render(vertices=3); c.enable(m.DEPTH_TEST); return np.frombuffer(g['outf'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- the instrument: its scale, its spot, its words
INK, DEEP = (246, 249, 255), (8, 18, 58)
def sheet(im): a = np.zeros((*im.shape[:2], 4), 'u1'); return a, skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()
def lay(im, a): m = a[..., 3:].astype('f4') / 255; im[:] = np.clip(im * (1 - m) + a[..., :3] * m, 0, 255).astype('u1'); return im
def write(c, tx, x, y, size, name='Inter', alpha=1., align=0, wght=560, col=INK, shadow=True, **ax):
    f = font(name, size, **(dict(wght=wght, **({'opsz': 28} if name == 'Inter' else {})) if name in ('Inter', 'NotoSansSC') else {})); w = f.measureText(tx); x -= w * align
    if shadow: p = skia.Paint(AntiAlias=True, Color=skia.Color(*DEEP, int(150 * alpha))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, size * .16)); c.drawString(tx, x, y + 1, f, p)
    c.drawString(tx, x, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * alpha)))); return w
@lru_cache(4)
def _scale(w, h, k):
    a = np.zeros((h, w, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); x, y0, y1 = w - 74 * k, h * .20, h * .72; n = int(y1 - y0)
    for i in range(n): c.drawRect(skia.Rect.MakeXYWH(x, y0 + i, 12 * k, 1.2), skia.Paint(Color=skia.Color(*colour(75 - 65 * i / n))))
    for T in (10, 20, 30, 40, 50, 60, 70): write(c, f'{T}°', x - 12 * k, y1 - (T - 10) / 65 * n + 9 * k, 25 * k, align=1, wght=520, alpha=.92)
    return a
def spot(c, x, y, T, alpha=1., k=1., big=1., side=1):
    """The measuring spot, and what it reads."""
    if alpha <= 0: return
    for col, w in ((skia.Color(*DEEP, int(110 * alpha)), 7 * k), (skia.Color(*INK, int(255 * alpha)), 3 * k)):
        p = skia.Paint(AntiAlias=True, Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): c.drawLine(x + dx * 9 * k, y + dy * 9 * k, x + dx * 24 * k, y + dy * 24 * k, p)
    write(c, f'{T:.1f} °C', x + side * 38 * k, y - 16 * k, 46 * k * big, alpha=alpha, wght=640, align=0 if side > 0 else 1)
def instrument(im, spots=(), words=(), k=1., scale=1.):
    a, c = sheet(im); h, w = im.shape[:2]; a[:] = (_scale(w, h, k) * scale).astype('u1') if scale < 1 else _scale(w, h, k)
    for q in spots: spot(c, **q, k=k)
    for q in words: write(c, **q)
    return lay(im, a)

# ---------------------------------------------------------------- hands
FLAT = frame_to((0, -1, 0), (1, 0, 0))                                        # lying on the table, the fingers to the left
def tilt(down, turn=0., q=None): return qmul(quat((0, 0, 1), turn), qmul(quat((0, 1, 0), -down), FLAT if q is None else q))
def holding(p, down=50., turn=0.): """Where the hand has to be for its thumb and finger to meet at p."""; q = tilt(down, turn); return np.asarray(p, 'f8') - qrot(q, gl(*_g.get('size', (W, H)))['data']['pinch']), q
def hand(p, q, mix=None, T=0., **o):
    """mix: how much of each pose, e.g. dict(flat=.3, reach=.7)."""
    mix = {k: v for k, v in (mix or {'flat': 1.}).items() if v > 1e-3}; n = next(iter(mix)) if len(mix) == 1 else 'flat'
    return thing(f'hand.{n}', p, q, T=T, **o) if len(mix) == 1 else thing('hand.flat', p, q, T=T, v=sum(arr(f'hand.{k}')[0] * w for k, w in mix.items()) / sum(mix.values()), **o)
TITLE_RECT = (-36., -14., 36., 16.)
def letters(w, h):
    """The title as somebody writes it on the table: when each letter is pressed down, and where."""
    import cv2
    out = []; k = w / 72.
    for tx, name, size, y, t0, dt in (('Nobody Is on Fire', 'CaveatBrush', 11.2, 14.2, .55, .13), ('没有人着火', 'KuaiLe', 6.6, 23.6, 2.9, .16)):
        f = font(name, size * k); x = (w - f.measureText(tx)) / 2; i = 0
        for ch in tx:
            if ch != ' ': a = np.zeros((h, w, 4), 'u1'); skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas().drawString(ch, x, y * k, f, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); out.append((t0 + i * dt, a[::-1, :, 3].astype('f4') / 255)); i += 1
            x += f.measureText(ch)
    return out

# ---------------------------------------------------------------- captions
CAP, CAP2 = (250, 252, 255), (222, 232, 252)
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((150, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for tx, name, size, col, y, ax in ((en, 'Inter', 37, CAP, 58, dict(wght=560, opsz=28)), (zh, 'NotoSansSC', 31, CAP2, 108, dict(wght=500))):
        f = font(name, size, **ax); w = f.measureText(tx)
        if w > 1640: f.setSize(size * 1640 / w); w = 1640
        for blur, al in ((18, .80), (8, .75), (2.5, .70)): p = skia.Paint(AntiAlias=True, Color=skia.Color(8, 18, 58, int(255 * al))); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); c.drawString(tx, (W - w) / 2, y + 1.5, f, p)
        c.drawString(tx, (W - w) / 2, y, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[922:1072]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

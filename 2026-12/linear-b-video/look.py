"""The desk: pale linoleum under one lamp, slips of paper that bend, throw soft shadows and are printed on both sides, clay tablets, and dark captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import numpy as np, skia
from art import CW, CH, SEA, CORAL, SUN as YEL, MINT, CREAM, INK, TABLETS, face, font, P, text
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; HALO = (226, 240, 234)
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def mixv(a, b, u): return tuple(lerp(x, y, u) for x, y in zip(a, b))
def keys(t, *K):
    """Smoothly from one value to the next: (time, value) pairs."""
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

# ---------------------------------------------------------------- the shaders
GLSL = '#version 430\n'
LIGHT = '''
uniform vec3 eye, lamp, lampc, amb; uniform sampler2D sh; uniform mat4 LVP; uniform float fire;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
float lin(float z){ return 2. * 8. * 260. / (260. + 8. - (z * 2. - 1.) * (260. - 8.)); }
float shadow(vec3 p, vec3 n){ vec4 q = LVP * vec4(p + n * .03, 1.); vec3 c = q.xyz / q.w * .5 + .5; if (any(lessThan(c.xy, vec2(0.))) || any(greaterThan(c.xy, vec2(1.)))) return 1.; float d = lin(c.z), r = h1(gl_FragCoord.xy) * 6.28, b = 0., k = 0.; for (int i = 0; i < 32; i++){ float g = sqrt((float(i) + .5) / 32.) * .022, a = float(i) * 2.4 + r; float z = lin(textureLod(sh, c.xy + g * vec2(cos(a), sin(a)), 0.).r); if (z < d - .06){ b += z; k += 1.; } } if (k < .5) return 1.; b /= k; float few = smoothstep(0., 3., k); float w = clamp((d - b) / b * .040, .0012, .022), s = 0.; for (int i = 0; i < 48; i++){ float g = sqrt((float(i) + .5) / 48.) * w, a = float(i) * 2.4 + r; float z = lin(textureLod(sh, c.xy + g * vec2(cos(a), sin(a)), 0.).r); s += z < d - .05 - g * 6. ? 0. : 1.; } return s / 48.; }
vec3 shade(vec3 p, vec3 n, vec3 a, float gloss){ vec3 l = lamp - p; float d2 = dot(l, l); l = normalize(l); vec3 v = normalize(eye - p); float s = shadow(p, n); float nl = max(dot(n, l), 0.); vec3 E = lampc * nl * s * 3600. / d2; vec3 h = normalize(l + v); vec3 c = a * (E + amb * (.75 + .25 * n.z)); c += gloss * lampc * s * pow(max(dot(n, h), 0.), 46.) * 1.1 * 3600. / d2 * step(0., dot(n, l)); return c; }
'''
CV = GLSL + '''in vec2 g; in vec4 a0, a1, a2, a3, a4, a5, a6; uniform mat4 VP; out vec3 P, N; out vec2 U; flat out vec4 fa, fb, fc; flat out vec4 lay; flat out vec2 sz;
vec3 turn(vec4 q, vec3 v){ return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void main(){ float cu = a6.x, cv = a6.y; vec3 p = vec3(g.x * a1.x, g.y * a1.y, cu * 4. * g.x * g.x + cv * 4. * g.y * g.y * (.6 + .8 * g.x)); vec3 n = normalize(vec3(-cu * 8. * g.x / a1.x, -cv * 8. * g.y / a1.y, 1.)); P = turn(a2, p) + a0.xyz; N = turn(a2, n); U = g + .5; fa = a3; fb = a4; fc = a5; lay = vec4(a0.w, a1.z, a1.w, a6.z); sz = a1.xy; gl_Position = VP * vec4(P, 1.); }'''
CF = GLSL + LIGHT + '''in vec3 P, N; in vec2 U; flat in vec4 fa, fb, fc, lay; flat in vec2 sz; uniform sampler2DArray sheets, backs; out vec4 o;
void main(){ vec3 v = normalize(eye - P), n = normalize(N); bool front = dot(n, v) > 0.; vec3 a; vec2 u = vec2(U.x, 1. - U.y); if (front){ vec2 q = mix(fa.xy, fa.zw, u); a = texture(sheets, vec3(q, lay.x)).rgb; if (lay.w > .001){ vec3 b = texture(sheets, vec3(mix(fc.xy, fc.zw, u), lay.z)).rgb; a = mix(a, b, smoothstep(0., .22, lay.w * 1.22 - u.x)); } } else { n = -n; vec2 q = mix(fb.xy, fb.zw, vec2(1. - u.x, u.y)); a = lay.y < 0. ? vec3(.97, .95, .90) : texture(backs, vec3(q, lay.y)).rgb; }
  a = pow(a, vec3(2.2)) * .92; a *= 1. - .035 * (ns(P.xy * 0. + U * sz * 26.) - .3); vec2 e = min(U, 1. - U) * sz; a *= 1. - .10 * smoothstep(.035, .0, min(e.x, e.y)); vec3 c = shade(P, n, a, .035); vec3 l = normalize(lamp - P); c += a * lampc * max(-dot(n, l), 0.) * .20; o = vec4(c, distance(eye, P)); }'''
DV = GLSL + 'in vec2 g; uniform mat4 VP; out vec3 P; void main(){ P = vec3(g * 560., 0.); gl_Position = VP * vec4(P, 1.); }'
DF = GLSL + LIGHT + '''in vec3 P; out vec4 o; void main(){ vec2 q = P.xy * .11; float m = ns(q + 2.2 * vec2(ns(q * 1.7), ns(q * 1.7 + 9.))) * .6 + ns(q * 4.1 + 3. * ns(q * 2.)) * .4; vec3 a = mix(vec3(.60, .77, .71), vec3(.70, .84, .785), m); a *= 1. - .03 * ns(P.xy * 9.); if (P.y > 46.){ float w = ns(vec2(P.x * .25, P.y * 3.)); a = mix(vec3(.62, .40, .24), vec3(.78, .56, .36), w); a *= 1. - .5 * smoothstep(.35, .0, P.y - 46.); } vec3 n = vec3(0., 0., 1.); vec3 c = shade(P, n, a, .10); o = vec4(c, distance(eye, P)); }'''
TV = GLSL + 'in vec3 p, n, q; uniform mat4 VP, M; out vec3 P, N, Q; void main(){ vec4 w = M * vec4(p, 1.); P = w.xyz; N = mat3(M) * n; Q = q; gl_Position = VP * w; }'
TF = GLSL + LIGHT + '''in vec3 P, N, Q; uniform int kind; uniform vec3 alb; uniform float gloss, bake; uniform mat4 M; uniform sampler2D tex; out vec4 o;
void main(){ vec3 n = normalize(N), a = alb; float g = gloss; if (kind == 1){ vec2 s = vec2(textureSize(tex, 0)); vec4 t = texture(tex, Q.xy); if (Q.z > .5){ vec2 e = 1.6 / s; float L = 16.; vec2 d = vec2(textureLod(tex, Q.xy + vec2(e.x, 0), 0.).g - textureLod(tex, Q.xy - vec2(e.x, 0), 0.).g, textureLod(tex, Q.xy + vec2(0, e.y), 0.).g - textureLod(tex, Q.xy - vec2(0, e.y), 0.).g); vec3 k = mat3(M) * vec3(d * 4.6, 0.); n = normalize(n + k * (1. + .0 * L)); a = vec3(1.); vec2 w = Q.xy * vec2(17., 17. * s.y / s.x) + vec2(P.z * 1.3, P.z * .9); vec2 w2 = vec2(w.x * .8 - w.y * .6, w.x * .6 + w.y * .8); float r = ns(w * 1.3) * .34 + ns(w2 * 4.1) * .28 + ns(w * 13.) * .22 + ns(w2 * 37.) * .16; n = normalize(n + .10 * vec3(ns(w * 22.) - .5, ns(w2 * 22. + 7.) - .5, 0.)); vec3 wet = vec3(.30, .275, .25), hot = mix(vec3(.62, .30, .17), vec3(.72, .42, .25), r); a = mix(wet, hot, bake) * (.86 + .22 * r) * (1. - .62 * t.g); g = mix(.30, .03, bake); } else a = mix(vec3(.28, .26, .24), vec3(.60, .31, .18), bake); }
  if (kind == 2){ vec4 t = texture(tex, Q.xy); a = Q.z > .5 ? pow(t.rgb, vec3(2.2)) : vec3(.62, .56, .46); }
  o = vec4(shade(P, n, a, g), distance(eye, P)); }'''
SF = GLSL + 'void main(){}'
SCV = CV.replace('void main(){', 'void main(){ if (a6.w > .5){ gl_Position = vec4(2., 2., 2., 1.); return; }')
QV = GLSL + 'void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
FF = GLSL + '''out vec4 o; uniform sampler2D img; uniform vec2 res; uniform float focus, aper, seed, expo, fade;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec2 f = gl_FragCoord.xy, u = f / res; float k = res.y / 1080.; vec4 c0 = texture(img, u); float R0 = clamp(aper * abs(focus / max(c0.a, 1.) - 1.), 0., 20.); vec3 s = c0.rgb; float w = 1.; const float G = 2.39996323; if (R0 > .6) for (int i = 0; i < 56; i++){ float r = sqrt((float(i) + .5) / 56.); vec2 d = vec2(cos(float(i) * G), sin(float(i) * G)) * r * R0; vec4 c = texture(img, u + d * k / res); float R = clamp(aper * abs(focus / max(c.a, 1.) - 1.), 0., 20.); float a = smoothstep(r * R0 - 1.2, r * R0 + 1.2, max(R, c.a > c0.a ? R0 : 0.)); s += c.rgb * a; w += a; }
  vec3 c = s / w * expo; c = c * (1. + c / 7.) / (1. + c * .55); c = pow(clamp(c, 0., 1.), vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .25); vec2 q = u - .5; c *= 1. - dot(q, q) * .12; c = mix(vec3(.885, .94, .92), c, fade); c += (h(f + seed) - .5) / 255.; o = vec4(c, 1.); }'''
_g = {}
def tex(c, a, comp, mip=True, **k):
    import moderngl as m
    t = c.texture((a.shape[1], a.shape[0]), comp, np.ascontiguousarray(a).tobytes(), alignment=1, **k); t.repeat_x = t.repeat_y = False
    if mip: t.build_mipmaps(); t.filter = m.LINEAR_MIPMAP_LINEAR, m.LINEAR; t.anisotropy = 8.
    return t
def gl(w, h):
    import moderngl as m
    if 'c' not in _g:
        c = _g['c'] = m.create_standalone_context(require=430); c.enable(m.DEPTH_TEST); Q = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); _g.update(C=Q(CV, CF), D=Q(DV, DF), T=Q(TV, TF), SC=Q(SCV, SF), ST=Q('#version 430\nin vec3 p; uniform mat4 VP, M; void main(){ gl_Position = VP * M * vec4(p, 1.); }', SF), F=Q(QV, FF)); _g['vf'] = c.vertex_array(_g['F'], [])
        _g['at'] = json.loads((HERE / 'build/atlas.json').read_text()); 
        for n, f in (('sheets', 'sheets'), ('backs', 'backs')): a = np.load(HERE / f'build/{f}.npy'); t = _g[n] = c.texture_array((a.shape[2], a.shape[1], a.shape[0]), 4, a.tobytes()); t.build_mipmaps(); t.filter = m.LINEAR_MIPMAP_LINEAR, m.LINEAR; t.anisotropy = 8.; t.repeat_x = t.repeat_y = False
        n = 13; q = np.linspace(-.5, .5, n, dtype='f4'); X, Y = np.meshgrid(q, q, indexing='ij'); from things import sheet
        gb = c.buffer(np.stack([X, Y], -1).astype('f4').tobytes()); ib = c.buffer(sheet(n, n).tobytes()); _g['ci'] = c.buffer(reserve=28 * 4 * 6000, dynamic=True)
        _g['vc'] = c.vertex_array(_g['C'], [(gb, '2f', 'g'), (_g['ci'], '4f 4f 4f 4f 4f 4f 4f/i', *(f'a{i}' for i in range(7)))], ib); _g['vs'] = c.vertex_array(_g['SC'], [(gb, '2f', 'g'), (_g['ci'], '4f 4f 4f 16x 16x 16x 4f/i', 'a0', 'a1', 'a2', 'a6')], ib)
        _g['vd'] = c.vertex_array(_g['D'], [(c.buffer(np.array([[-1, -1], [1, -1], [-1, 1], [1, 1]], 'f4').tobytes()), '2f', 'g')]); S = _g['sh'] = c.depth_texture((3072, 3072)); S.compare_func = ''; S.repeat_x = S.repeat_y = False; S.filter = m.NEAREST, m.NEAREST; _g['shf'] = c.framebuffer(depth_attachment=S); _g['mesh'] = {}; from things import make; _g['make'] = make(); _g['tex'] = {}
        from PIL import Image
        _g['tex']['carton'] = tex(c, np.asarray(Image.open(HERE / 'build/carton.png'))[::-1], 4)
        for k in TABLETS: _g['tex'][k] = tex(c, _g['make'][k]['map'], 2)
        _g['none'] = c.texture((1, 1), 4, bytes(4))
    if _g.get('size') != (w, h):
        c = _g['c']; _g['size'] = (w, h); _g['ms'] = c.framebuffer([c.renderbuffer((w, h), 4, samples=8, dtype='f2')], c.depth_renderbuffer((w, h), samples=8)); _g['img'] = c.texture((w, h), 4, dtype='f2'); _g['img'].repeat_x = _g['img'].repeat_y = False; _g['one'] = c.framebuffer([_g['img']]); _g['out'] = c.texture((w, h), 3); _g['outf'] = c.framebuffer([_g['out']])
    return _g
def put(pr, **k):
    for n, v in k.items():
        if n in pr:
            if isinstance(v, np.ndarray): pr[n].write(v.astype('f4').tobytes())
            else: pr[n].value = v
class Cam:
    def __init__(s, eye, to, fov=32., focus=None, aper=26., up=(0, 1., 0)): s.eye, s.to = np.array(eye, 'f8'), np.array(to, 'f8'); f = s.to - s.eye; d = np.linalg.norm(f); s.f = f / d; r = np.cross(s.f, up); s.r = r / np.linalg.norm(r); s.u = np.cross(s.r, s.f); s.fov, s.focus, s.aper = fov, focus or d, aper
    def vp(s, w, h, n=2., F=600.): k = 1 / math.tan(math.radians(s.fov) / 2); V = np.eye(4); V[:3, :3] = np.stack([s.r, s.u, -s.f]); V[:3, 3] = -V[:3, :3] @ s.eye; P_ = np.zeros((4, 4)); P_[0, 0], P_[1, 1], P_[2, 2], P_[2, 3], P_[3, 2] = k * h / w, k, (F + n) / (n - F), 2 * F * n / (n - F), -1; return P_ @ V
    def see(s, p, w=W, h=H): q = s.vp(w, h) @ np.array([*p, 1.]); return ((q[0] / q[3] + 1) / 2 * w, (1 - q[1] / q[3]) / 2 * h)
def quat(ax, deg): ax = np.asarray(ax, 'f8'); ax = ax / np.linalg.norm(ax); a = math.radians(deg) / 2; return np.array([*(ax * math.sin(a)), math.cos(a)])
def qmul(a, b): (x, y, z, w), (X, Y, Z, Q) = a, b; return np.array([w * X + x * Q + y * Z - z * Y, w * Y - x * Z + y * Q + z * X, w * Z + x * Y - y * X + z * Q, w * Q - x * X - y * Y - z * Z])
def qmat(q): x, y, z, w = q; m = np.eye(4); m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; return m
def move(*p): m = np.eye(4); m[:3, 3] = p; return m
def scale(*s): return np.diag([*s, 1.])
def patch(k): return (2, k % 5 / 5, k // 5 % 2 / 2, (k % 5 + 1) / 5, (k // 5 % 2 + 1) / 2)
def piece(i, j, card=0): return (card, i / 5, j / 2, (i + 1) / 5, (j + 1) / 2)
PLAIN = (-1, 0, 0, 1, 1)
def slip(item, x, y, z=.03, turn=0., flip=0., tip=0., curl=.05, curl2=0., back=PLAIN, to=None, m=0., s=1., ghost=False):
    """One slip: which side up (flip turns it over its long axis), how it is turned, how it bends, and what it changes into from left to right."""
    A = _g['at'] if 'at' in _g else json.loads((HERE / 'build/atlas.json').read_text()); l, u0, v0, u1, v1, w, h = A[item]; q = qmul(quat((0, 0, 1), turn), qmul(quat((1, 0, 0), tip), quat((0, 1, 0), flip))); b = A[to] if to else A[item]; return [x, y, z, l, w * s, h * s, back[0], b[0], *q, u0, v0, u1, v1, *back[1:], *b[1:5], curl, curl2, m, float(ghost)]
def thing(name, M, col=(.8, .8, .8), gloss=.05, kind=0, tx=None, bake=1.): return dict(name=name, M=M, col=col, gloss=gloss, kind=kind, tex=tx, bake=bake)
LAMP = (-34., 30., 62.)
def shoot(cam, slips=(), things=(), size=(W, H), seed=0., lamp=LAMP, power=1., amb=1., fire=0., cold=0., expo=1.22, fade=1.):
    import moderngl as m
    g = gl(*size); c = g['c']; I = np.asarray(slips, 'f4').reshape(-1, 28); n = len(I)
    if n: g['ci'].orphan(); g['ci'].write(I.tobytes())
    X = []
    for d in things:
        if d['name'] not in g['mesh']: k = g['make'][d['name']]; b = c.buffer(np.concatenate([k['v'], k['n'], k['q']], 1).astype('f4').tobytes()); i = c.buffer(k['t'].astype('i4').tobytes()); g['mesh'][d['name']] = (c.vertex_array(g['T'], [(b, '3f 3f 3f', 'p', 'n', 'q')], i), c.vertex_array(g['ST'], [(b, '3f 24x', 'p')], i))
        X.append((g['mesh'][d['name']], d))
    L = Cam(lamp, (cam.to[0] * .7, cam.to[1] * .7, 0.), 92.); lv = L.vp(1, 1, 8., 260.).T; g['shf'].use(); g['shf'].clear(depth=1.); c.enable(m.DEPTH_TEST); put(g['SC'], VP=lv); put(g['ST'], VP=lv)
    if n: g['vs'].render(m.TRIANGLES, instances=n)
    for a, d in X: put(g['ST'], M=d['M'].T); a[1].render(m.TRIANGLES)
    warm = np.array([1.05, .985, .88]); hot = np.array([1.9, .72, .22]); blue = np.array([.70, .84, 1.08]); lc = (warm * (1 - fire) + hot * fire) * (1 - cold) + blue * .8 * cold; g['sh'].use(0); vp = cam.vp(*size).T; U = dict(VP=vp, eye=tuple(cam.eye.tolist()), lamp=tuple(map(float, lamp)), lampc=tuple((lc * power * 1.02).tolist()), amb=tuple((np.array([.46, .53, .57]) * amb).tolist()), LVP=lv, sh=0)
    g['ms'].use(); g['ms'].clear(0., 0., 0., 500.); put(g['D'], **U); g['vd'].render(m.TRIANGLE_STRIP)
    if n: g['sheets'].use(1); g['backs'].use(2); put(g['C'], sheets=1, backs=2, **U); g['vc'].render(m.TRIANGLES, instances=n)
    put(g['T'], tex=1, **U)
    for a, d in X: (g['tex'][d['tex']] if d['tex'] else g['none']).use(1); put(g['T'], M=d['M'].T, alb=tuple(map(float, d['col'])), gloss=float(d['gloss']), kind=d['kind'], bake=float(d['bake'])); a[0].render(m.TRIANGLES)
    c.copy_framebuffer(g['one'], g['ms']); c.disable(m.DEPTH_TEST); g['outf'].use(); g['img'].use(0); put(g['F'], img=0, res=tuple(map(float, size)), focus=float(cam.focus), aper=float(cam.aper) * .55, seed=float((seed * 7.13) % 1), expo=expo, fade=fade); g['vf'].render(vertices=3); c.enable(m.DEPTH_TEST); return np.frombuffer(g['outf'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions, in ink
@lru_cache(6)
def _cap(en, zh, dark, halo=HALO):
    a = np.zeros((190, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas(); A, B, K = (((246, 250, 248), (214, 228, 226), (22, 34, 40)) if dark else (INK, (66, 72, 92), halo))
    for blur, k in ((16, 3), (6, 2), (0, 0)):
        for tx, f, y, col in ((en, font('Grotesk', 37, wght=600), 90, A), (zh, font('NotoSansSC', 31, wght=560), 140, B)):
            w = f.measureText(tx)
            if w > 1640: f.setSize(f.getSize() * 1640 / w); w = 1640
            p = P(K if k else col)
            if k: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(blur * .9)
            for _ in range(max(k, 1)): c.drawString(tx, (W - w) / 2, y, f, p)
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t, dark=False, halo=HALO):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']: a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh'], dark, halo); b = im[890:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

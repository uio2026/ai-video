"""The camera: a white room with calculated light, sunlight through four windows, red silk that lets light through, and dark captions."""
import math
from functools import lru_cache
import numpy as np, skia
from beats import *
from light import LO, HI, WIN, WZ, SUN, DOOR
from things import normals, cushion, sheet
INK, RED, PAPER = (34, 32, 40), (214, 26, 40), (250, 249, 246)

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
def latin(size, wght=700): return font('Bricolage', size, wght=wght, wdth=100, opsz=min(max(size * .4, 12), 96))
def chinese(size, wght=600): return font('NotoSansSC', size, wght=wght)
def art(w, h, draw):
    """A picture drawn with Skia, as premultiplied numbers, the first row at the bottom."""
    a = np.zeros((h, w, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); draw(c); a = a.astype('f4') / 255; a[..., :3] *= a[..., 3:]; return (a[::-1] * 255 + .5).astype('u1').copy()
def paint(col, al=1.): return skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * al)))
def text(c, tx, x, y, f, col=INK, align=0., al=1.): w = f.measureText(tx); c.drawString(tx, x - w * align, y, f, paint(col, al)); return w

# ---------------------------------------------------------------- the shaders
GLSL = '#version 430\n'
LIGHT = f'''
const vec3 LO = vec3({LO[0]}, {LO[1]}, {LO[2]}), HI = vec3({HI[0]}, {HI[1]}, {HI[2]}), SUN = normalize(vec3({SUN[0]:.6f}, {SUN[1]:.6f}, {SUN[2]:.6f}));
const vec2 WIN[4] = vec2[4]({', '.join(f'vec2({m}, {w})' for m, w in WIN)}); const vec2 WZ = vec2({WZ[0]}, {WZ[1]}); const vec3 DOOR = vec3({DOOR[0]}, {DOOR[1]}, {DOOR[2]});
uniform sampler2DArray lm; uniform vec3 mixl; uniform sampler2DShadow sh; uniform mat4 SVP; uniform sampler2D top_; uniform vec3 eye;
''' + '''
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float ns(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
vec2 walluv(vec3 p, int ax){ vec3 q = (p - LO) / (HI - LO); vec2 u = ax == 0 ? q.yz : ax == 1 ? q.xz : q.xy; return (u * 43. + .5) / 44.; }
vec3 lit(vec3 p, int wall, float lod, int kind){ vec2 u = clamp(walluv(p, wall / 2), 0., 1.); vec3 c = vec3(0.); for (int s = 0; s < 3; s++) c += mixl[s] * textureLod(lm, vec3(u, float(kind * 18 + s * 6 + wall)), lod).rgb; return c; }
vec3 around(vec3 p, vec3 n){ vec3 w = n * n; return w.x * lit(p, n.x > 0. ? 1 : 0, 2.6, 1) + w.y * lit(p, n.y > 0. ? 3 : 2, 2.6, 1) + w.z * lit(p, n.z > 0. ? 5 : 4, 2.6, 1); }
vec3 mirrored(vec3 p, vec3 r, float lod){ vec3 t3 = mix((LO - p) / r, (HI - p) / r, step(0., r)); float t = min(t3.x, min(t3.y, t3.z)); int w = t == t3.x ? (r.x > 0. ? 1 : 0) : t == t3.y ? (r.y > 0. ? 3 : 2) : (r.z > 0. ? 5 : 4); return lit(p + r * t, w, lod, 1); }
float pane(vec2 q, float s){ float a = 0.; for (int i = 0; i < 4; i++){ vec2 d = vec2(WIN[i].y - abs(q.x - WIN[i].x), min(q.y - WZ.x, WZ.y - q.y)); float m = smoothstep(-s, s, d.x) * smoothstep(-s, s, d.y); m *= smoothstep(2.2 - s, 2.2 + s, abs(q.x - WIN[i].x)); for (int k = 1; k < 3; k++) m *= smoothstep(2.2 - s, 2.2 + s, abs(q.y - mix(WZ.x, WZ.y, float(k) / 3.))); a = max(a, m); } return a; }
float sunat(vec3 p, vec3 n){ float t = (p.x - LO.x) / SUN.x; vec3 h = p - SUN * t; float a = pane(h.yz, .6 + t * .0062); if (a < .002) return 0.; vec4 q = SVP * vec4(p + n * .8, 1.); vec3 c = q.xyz * .5 + .5; float s = 0.; float r = h1(gl_FragCoord.xy) * 6.28; for (int i = 0; i < 12; i++){ float k = sqrt((float(i) + .5) / 12.) * .0016, b = float(i) * 2.4 + r; s += texture(sh, vec3(c.xy + k * vec2(cos(b), sin(b) * .8), c.z - .0011)); } return a * s / 12.; }
const vec3 SC = vec3(1.06, .95, .80) * 5.2;
vec2 under(vec3 p){ vec2 u = (p.xy - LO.xy) / (HI.xy - LO.xy); vec2 a = textureLod(top_, u, 2.4).rg * .30 + textureLod(top_, u, 3.6).rg * .34 + textureLod(top_, u, 5.0).rg * .36; return a; }
'''
RV = GLSL + 'in vec3 p; uniform mat4 VP; out vec3 P; void main(){ P = p; gl_Position = VP * vec4(p, 1.); }'
RF = GLSL + LIGHT + '''in vec3 P; uniform int wall; uniform vec2 res; uniform sampler2D mir, ink0, ink1; uniform vec4 r0, r1; uniform ivec2 iw; uniform vec2 ia; uniform float open_; out vec4 o;
float line(float d, float w){ return smoothstep(w + .5, w - .5, abs(d)); }
void main(){ int ax = wall / 2; vec3 n = vec3(0.); n[ax] = wall % 2 == 0 ? 1. : -1.; vec3 v = normalize(eye - P); float d = distance(eye, P); vec3 a = vec3(.90, .895, .885); vec3 add = vec3(0.); float ao = 1.; vec2 u = under(P); vec3 L = lit(P, wall, 0., 0); float rough = 1.;
  a *= 1. - .02 * ns(P.xy * .11 + P.zz * .07) - .012 * ns(P.yz * 1.3 + P.xx);
  if (wall == 4){ float b = floor((P.x + 7.) / 15.), y = P.y + h1(vec2(b, 3.)) * 260.; float e = floor(y / 240.); float g = ns(vec2(P.x * .9 + b * 7., P.y * .035 + e * 11.)) * .6 + ns(vec2(P.x * 3.2 + b * 3., P.y * .11 + e * 5.)) * .4; a = mix(vec3(.80, .725, .63), vec3(.90, .845, .77), h1(vec2(b, e)) * .6 + g * .45); a *= 1. - .10 * smoothstep(.55, .9, g); float jx = abs(fract((P.x + 7.) / 15.) - .5) * 15., jy = abs(fract(y / 240.) - .5) * 240.; float w = .10 + d * .0007; a *= 1. - .50 * smoothstep(7.5 - w * 2., 7.5 - w * .3, jx) * .11 / w - .30 * smoothstep(120. - w * 2., 120. - w * .3, jy) * .11 / w;
    ao = 1. - .62 * u.x; a *= 1.; add += vec3(.60, .055, .065) * u.y * .34 * L * .5; }
  else { float z = P.z; if (wall < 4){ a = mix(a, vec3(.93), step(z, 15.)); a *= 1. - .30 * line(z - 15., .5) - .12 * line(z - 13., .5); ao *= 1. - .22 * exp(-z / 9.); } }
  if (wall == 0){ float w = 1e3, in_ = 0.; for (int i = 0; i < 4; i++){ vec2 q = abs(vec2(P.y - WIN[i].x, P.z - .5 * (WZ.x + WZ.y))) - vec2(WIN[i].y, .5 * (WZ.y - WZ.x)); float s = max(q.x, q.y); w = min(w, s); } if (w < 0.){ float g = pane(P.yz, .4); add += g * mix(vec3(1.0, 1.03, 1.06), vec3(.84, .95, 1.1), smoothstep(80., 290., P.z)) * 3.4 * mixl.x; a = vec3(.9) * (1. - g); L *= .8; } else a *= 1. - .14 * line(w - 7., .5) - .10 * line(w, .8); }
  if (wall == 3){ vec2 q = vec2(abs(P.x - .5 * (DOOR.x + DOOR.y)) - .5 * (DOOR.y - DOOR.x), P.z - DOOR.z); float s = max(q.x, q.y); if (s < 0.){ if (open_ > .001){ float g = smoothstep(0., .02, open_); add += g * mix(vec3(1.25, 1.1, .92), vec3(1.05, 1.02, 1.), P.z / 216.) * 5.2; a *= 1. - g; } } else { a *= 1. - .16 * line(s - 9., .5) - .20 * line(s, .7); } }
  for (int i = 0; i < 2; i++) if (iw[i] == wall){ vec4 r = i == 0 ? r0 : r1; vec2 q = ax == 0 ? P.yz : ax == 1 ? P.xz : P.xy; vec2 k = (q - r.xy) / (r.zw - r.xy); if (all(greaterThan(k, vec2(0))) && all(lessThan(k, vec2(1)))){ vec4 t = i == 0 ? textureGrad(ink0, k, dFdx(k), dFdy(k)) : textureGrad(ink1, k, dFdx(k), dFdy(k)); t *= ia[i]; a = a * (1. - t.a) + t.rgb * t.rgb * .9; } }
  vec3 c = a * L * ao + add; float s = max(-dot(SUN, n), 0.); if (s > 0. && mixl.y > 0.) c += a * SC * s * mixl.y * sunat(P, n);
  if (wall == 4){ vec3 r = reflect(-v, n); float F = .025 + .32 * pow(clamp(1. - v.z, 0., 1.), 4.); vec3 m = mirrored(P, r, 1.4); vec2 q = gl_FragCoord.xy / res; vec4 mm = vec4(0.); float wt = 0.; for (int i = -3; i <= 3; i++) for (int j = -3; j <= 3; j++){ float w = exp(-float(i * i + j * j) * .16); vec4 z = textureLod(mir, q + vec2(i * 1.5, j * 3.) / res * res.y / 1080., 0.); mm += w * vec4(z.rgb, min(z.a, 1.)); wt += w; } mm /= wt; c += F * (m * (1. - mm.a) * (1. - .5 * u.x) + mm.rgb); }
  o = vec4(c, d); }'''
TV = GLSL + '''in vec3 p, n, q; uniform mat4 VP, M; uniform float flip; out vec3 P, N, Q; void main(){ vec4 w = M * vec4(p, 1.); P = w.xyz; N = mat3(M) * n; Q = q; if (flip > .5){ w.z = -w.z; } gl_Position = VP * w; }'''
TF = GLSL + LIGHT + '''in vec3 P, N, Q; uniform int kind; uniform vec3 alb; uniform float gloss, glow, flip, ghost; uniform sampler2D tex; out vec4 o;
void main(){ vec3 v = normalize(eye - P), n = normalize(N); vec3 a = alb; float al = 1.; if (flip > .5) v = normalize(eye - vec3(P.xy, P.z)); 
  if (kind == 1){ if (dot(n, v) < 0.) n = -n; vec3 T = normalize(Q); vec3 A = around(P, n), B = around(P, -n); float s = sunat(P, vec3(0.)) * mixl.y, l = -dot(SUN, n); vec3 c = a * (A * .80 + B * .30) + SC * s * (a * max(l, 0.) * .8 + vec3(.95, .10, .09) * a.r * max(-l, 0.) * .62); vec3 r = reflect(-v, n); r = normalize(r - T * dot(r, T) * .45); float F = .035 + .5 * pow(clamp(1. - dot(n, v), 0., 1.), 4.); c += mirrored(P, r, 2.2) * F * vec3(1., .62, .60) * .75; vec3 h = normalize(v - SUN); float th = dot(T, h); c += s * SC * vec3(1., .55, .5) * .20 * pow(clamp(1. - th * th, 0., 1.), 60.) * max(l + .2, 0.); vec2 u = under(P); c *= 1. - .35 * u.x * smoothstep(12., 0., P.z); o = vec4(c, distance(eye, P)); return; }
  if (kind >= 2){ vec4 t = texture(tex, Q.xy); if (t.a < .02) discard; al = t.a; a = t.rgb / t.a; a *= a; if (kind == 3){ o = vec4(a * glow + mirrored(P, reflect(-v, n), 1.) * .05, distance(eye, P)); return; } }
  if (kind == 0 && Q.z > .5){ float w = sin(P.x * 9.) * sin(P.y * 9.); a *= 1. + .022 * w * smoothstep(110., 40., distance(eye, P)); }
  float z = clamp(P.z / 14., 0., 1.); float c0 = n.z < 0. ? mix(.45, 1., z) : 1.; vec3 c = a * around(P, n) * c0; float l = max(-dot(SUN, n), 0.); c += a * SC * mixl.y * l * sunat(P, n * 1.); vec3 r = reflect(-v, n); float F = gloss * (.04 + .6 * pow(clamp(1. - max(dot(n, v), 0.), 0., 1.), 5.)); c += mirrored(P, r, 2.) * F; c += a * .10 * pow(clamp(1. - max(dot(n, v), 0.), 0., 1.), 3.) * around(P, n); o = vec4(c, distance(eye, P)); }'''
DV = GLSL + 'in vec3 p; uniform mat4 VP, M; out float z; void main(){ vec4 w = M * vec4(p, 1.); z = w.z; gl_Position = VP * w; }'
DF = GLSL + 'in float z; uniform float red; out vec4 o; void main(){ float k = exp(-max(z, 0.) / 26.); o = vec4(k, red * exp(-max(z, 0.) / 70.), 0., 1.); }'
QV = GLSL + 'void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
FF = GLSL + '''out vec4 o; uniform sampler2D img; uniform vec2 res; uniform float focus, aper, seed, expo, fade;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec2 f = gl_FragCoord.xy, u = f / res; float k = res.y / 1080.; vec4 c0 = texture(img, u); float R0 = clamp(aper * abs(focus / max(c0.a, 1.) - 1.), 0., 22.); vec3 s = c0.rgb; float w = 1.; const float G = 2.39996323; float Rm = 0.; for (int i = 0; i < 8; i++){ float a = float(i) * .785; vec4 c = texture(img, u + vec2(cos(a), sin(a)) * 14. * k / res); Rm = max(Rm, clamp(aper * abs(focus / max(c.a, 1.) - 1.), 0., 22.) * step(c.a, c0.a + 2.)); } Rm = max(Rm, R0);
  if (Rm > .6) for (int i = 0; i < 64; i++){ float r = sqrt((float(i) + .5) / 64.); vec2 d = vec2(cos(float(i) * G), sin(float(i) * G)) * r * Rm; vec4 c = texture(img, u + d * k / res); float R = clamp(aper * abs(focus / max(c.a, 1.) - 1.), 0., 22.); float a = c.a > c0.a ? smoothstep(r * Rm - 1., r * Rm + 1., min(R, R0 + .5)) : smoothstep(r * Rm - 1., r * Rm + 1., R); s += min(c.rgb, 6.) * a; w += a; }
  vec3 c = s / w * expo; float L = dot(c, vec3(.2126, .7152, .0722)); c = mix(c, vec3(L), smoothstep(1.4, 6., L) * .4); c = (c * (1. + c / 9.)) / (1. + c * .92) ; c = pow(clamp(c * 1.02, 0., 1.), vec3(1. / 2.2)); c = mix(c, c * c * (3. - 2. * c), .30); vec2 q = u - .5; c *= 1. - dot(q, q) * .10; c = mix(vec3(.985, .98, .97), c, fade); c += (h(f + seed) - .5) / 255.; o = vec4(c, 1.); }'''
_g = {}
def gl(w, h):
    import moderngl as m
    if 'c' not in _g:
        c = _g['c'] = m.create_standalone_context(require=430); c.enable(m.DEPTH_TEST); Q = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); _g.update(R=Q(RV, RF), T=Q(TV, TF), D=Q(DV, DF), F=Q(QV, FF)); _g['vf'] = c.vertex_array(_g['F'], [])
        L = np.load(HERE / 'build/light.npy'); a = L.reshape(-1, 44, 44, 3); a4 = np.concatenate([a, np.ones((*a.shape[:3], 1), 'f4')], -1); t = _g['lm'] = c.texture_array((44, 44, len(a)), 4, a4.astype('f4').tobytes(), dtype='f4'); t.build_mipmaps(); t.filter = m.LINEAR_MIPMAP_LINEAR, m.LINEAR; t.repeat_x = t.repeat_y = False
        S = _g['sh'] = c.depth_texture((3072, 3072)); S.compare_func = '<='; S.repeat_x = S.repeat_y = False; _g['shf'] = c.framebuffer(depth_attachment=S); T = _g['top'] = c.texture((512, 1280), 4, dtype='f2'); T.filter = m.LINEAR_MIPMAP_LINEAR, m.LINEAR; T.repeat_x = T.repeat_y = False; _g['topf'] = c.framebuffer([T], c.depth_renderbuffer((512, 1280))); _g['none'] = c.texture((2, 2), 4, bytes(16)); _g['mesh'] = {}; _g['tex'] = {}; _g['data'] = np.load(HERE / 'build/things.npz')
        W6 = []; l, u = LO, HI
        for ax in range(3):
            for sd in (0, 1): a, b = [k for k in range(3) if k != ax]; q = np.zeros((4, 3), 'f4'); q[:, ax] = (l, u)[sd][ax]; q[:, a] = [l[a], u[a], l[a], u[a]]; q[:, b] = [l[b], l[b], u[b], u[b]]; W6.append(c.vertex_array(_g['R'], [(c.buffer(q.tobytes()), '3f', 'p')]))
        _g['walls'] = W6; cen = np.array([0., 390., 60.]); f = SUN; r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); up_ = np.cross(r, f); V = np.eye(4); V[:3, :3] = np.stack([r, up_, -f]); V[:3, 3] = -V[:3, :3] @ (cen - f * 700); s = 700.; O = np.diag([1 / s, 1 / (s * .42), -2 / 1400., 1.]); O[2, 3] = -1.; _g['SVP'] = (O @ V); a = np.eye(4); a[0] = [2 / (u[0] - l[0]), 0, 0, -(u[0] + l[0]) / (u[0] - l[0])]; a[1] = [0, 2 / (u[1] - l[1]), 0, -(u[1] + l[1]) / (u[1] - l[1])]; a[2] = [0, 0, -2 / 400., .0]; _g['TVP'] = a
    if _g.get('size') != (w, h):
        c = _g['c']; _g['size'] = (w, h); _g['ms'] = c.framebuffer([c.renderbuffer((w, h), 4, samples=4, dtype='f2')], c.depth_renderbuffer((w, h), samples=4)); _g['img'] = c.texture((w, h), 4, dtype='f2'); _g['one'] = c.framebuffer([_g['img']]); _g['mir'] = c.texture((w // 2, h // 2), 4, dtype='f2'); _g['mirf'] = c.framebuffer([_g['mir']], c.depth_renderbuffer((w // 2, h // 2))); _g['out'] = c.texture((w, h), 3); _g['outf'] = c.framebuffer([_g['out']]); [setattr(t, a, False) for t in (_g['img'], _g['mir']) for a in ('repeat_x', 'repeat_y')]
    return _g
def put(pr, **k):
    for n, v in k.items():
        if n in pr:
            if isinstance(v, np.ndarray): pr[n].write(v.astype('f4').tobytes())
            else: pr[n].value = v
def texture(key, make):
    g = _g
    if key not in g['tex']:
        import moderngl as m
        a = make(); t = g['c'].texture((a.shape[1], a.shape[0]), 4, a.tobytes()); t.build_mipmaps(); t.filter = m.LINEAR_MIPMAP_LINEAR, m.LINEAR; t.anisotropy = 8.; t.repeat_x = t.repeat_y = False
        if len(g['tex']) > 60: k = next(iter(g['tex'])); g['tex'].pop(k).release()
        g['tex'][key] = t
    return g['tex'][key]
class Cam:
    def __init__(s, eye, to, fov=36., focus=None, aper=9.): s.eye, s.to = np.array(eye, 'f8'), np.array(to, 'f8'); f = s.to - s.eye; d = np.linalg.norm(f); s.f = f / d; r = np.cross(s.f, (0, 0, 1.)); s.r = r / np.linalg.norm(r); s.u = np.cross(s.r, s.f); s.fov, s.focus, s.aper = fov, focus or d, aper
    def vp(s, w, h): k = 1 / math.tan(math.radians(s.fov) / 2); n, F = 4., 3000.; V = np.eye(4); V[:3, :3] = np.stack([s.r, s.u, -s.f]); V[:3, 3] = -V[:3, :3] @ s.eye; P = np.zeros((4, 4)); P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = k * h / w, k, (F + n) / (n - F), 2 * F * n / (n - F), -1; return P @ V
    def see(s, p, w=W, h=H): q = s.vp(w, h) @ np.array([*p, 1.]); return ((q[0] / q[3] + 1) / 2 * w, (1 - q[1] / q[3]) / 2 * h)
def rot(ax, deg): a = math.radians(deg); c, s = math.cos(a), math.sin(a); i, j = [(1, 2), (2, 0), (0, 1)][ax]; m = np.eye(4); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def move(*p): m = np.eye(4); m[:3, 3] = p; return m
def scale(*s): return np.diag([*s, 1.])
def _vao(name, v=None, t=None, n=None, q=None, dyn=False):
    g = _g; c = g['c']; M = g['mesh']
    if v is None and name not in M: d = g['data']; v, t, n = d[f'{name}.v'], d[f'{name}.t'], d[f'{name}.n']
    if name not in M:
        a = np.concatenate([v, n, q if q is not None else np.zeros_like(v)], 1).astype('f4'); b = c.buffer(a.tobytes(), dynamic=dyn); i = c.buffer(t.astype('i4').tobytes()); M[name] = (c.vertex_array(g['T'], [(b, '3f 3f 3f', 'p', 'n', 'q')], i), c.vertex_array(g['D'], [(b, '3f 24x', 'p')], i), b)
    elif v is not None: M[name][2].write(np.concatenate([v, n, q if q is not None else np.zeros_like(v)], 1).astype('f4').tobytes())
    return M[name]
def thing(name, M=None, col=(.9, .9, .9), gloss=.4, **o): return dict(name=name, M=np.eye(4) if M is None else M, col=col, gloss=gloss, **o)
_q = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0]], 'f4')
def card(key, make, M, glow=None, w=1., h=1., **o):
    """A flat picture: w by h centimetres in the plane that M gives it, its front towards +z."""
    return dict(name='quad', M=M @ scale(w, h, 1.), col=(1, 1, 1), gloss=.5, tex=(key, make), kind=3 if glow else 2, glow=glow or 0., **o)

# ---------------------------------------------------------------- the ribbon and the cushion of this moment
@lru_cache(1)
def fine():
    """From the net of the simulation to a finer one, by smooth curves."""
    from scipy.interpolate import CubicSpline
    from cloth import NU, NV
    f = lambda n, k: CubicSpline(np.arange(n), np.eye(n))(np.linspace(0, n - 1, (n - 1) * k + 1)); return f(NU, 3), f(NV, 3)
_c = {}
def ribbon(t):
    if not _c: z = np.load(HERE / 'build/cloth.npz'); _c['p'], _c['P'] = z['p'], z['P']
    from cloth import SCALE
    i = min(int(t * FPS + 1e-3), len(_c['p']) - 1); p = _c['p'][i].astype('f8') / SCALE; A, B = fine(); p = np.einsum('ai,bj,ijk->abk', A, B, p, optimize=True); p[..., 2] = np.maximum(p[..., 2], .35); nu, nv = p.shape[:2]; v = p.reshape(-1, 3)
    if 't' not in _c: _c['t'] = sheet(nu, nv)
    tg = np.gradient(p, axis=0); tg /= np.maximum(np.linalg.norm(tg, axis=-1, keepdims=True), 1e-9); return v, _c['t'], np.asarray(normals(v, _c['t'])), tg.reshape(-1, 3)
def wind_at(t): ribbon(t); return float(_c['P'][min(int(t * FPS + 1e-3), len(_c['P']) - 1)])
AT = np.array([-62., 36.])
def shoot(cam, things, t, press=0., puff=0., sky=1., sun=1., door=0., decals=(), size=(W, H), seed=0., expo=.60, fade=1., cush=True, lift=0., silk=True, turn=0.):
    """One picture of the room. decals: (key, make, wall, rect in the wall's own two directions, strength)."""
    import moderngl as m
    g = gl(*size); c = g['c']; ident = np.eye(4); X = []
    if silk: v, f, n, q = ribbon(t); X.append((_vao('silk', v, f, n, q, True), dict(col=(.70, .012, .022), gloss=1., kind=1, M=ident, red=1.)))
    if cush: v, f = cushion(press, puff=puff); n = normals(v, f); X.append((_vao('cushion', v, f, n, np.tile([0, 0, 1.], (len(v), 1)), True), dict(col=(.30, .47, .62), gloss=.15, M=move(AT[0], AT[1], lift) @ rot(2, turn))))
    if 'quad' not in g['mesh']: _vao('quad', _q, np.array([[0, 1, 3], [0, 3, 2]]), np.tile([0, 0, 1.], (4, 1)), _q)
    for d in things: X.append((_vao(d['name'], *d['net'], dyn=True) if 'net' in d else _vao(d['name']), d))
    solid = [x for x in X if x[1].get('kind', 0) < 2]; vp = cam.vp(*size); D = g['D']; put(D, VP=g['SVP'].T); g['shf'].use(); g['shf'].clear(depth=1.); c.enable(m.DEPTH_TEST)
    for a, d in solid: put(D, M=d['M'].T); a[1].render(m.TRIANGLES)
    put(D, VP=g['TVP'].T); g['topf'].use(); g['topf'].clear(0., 0., 0., 0.)
    for a, d in solid: put(D, M=d['M'].T, red=d.get('red', 0.)); a[1].render(m.TRIANGLES)
    g['top'].build_mipmaps(); mixl = (float(sky), float(sun), float(door)); T_, R_ = g['T'], g['R']; g['lm'].use(0); g['sh'].use(1); g['top'].use(2)
    for p in (T_, R_): put(p, lm=0, sh=1, top_=2, mixl=mixl, SVP=g['SVP'].T, eye=tuple(cam.eye.tolist()), VP=vp.T)
    def draw(flip, only=lambda d: True):
        for a, d in X:
            if not only(d): continue
            k = d.get('kind', 0); put(T_, M=d['M'].T, alb=tuple(map(float, d['col'])), gloss=float(d['gloss']), kind=k, glow=float(d.get('glow', 0.)), flip=flip, tex=3)
            if k >= 2: texture(*d['tex']).use(3)
            a[0].render(m.TRIANGLES)
    g['mirf'].use(); g['mirf'].clear(0., 0., 0., 0.); draw(1.); 
    g['ms'].use(); g['ms'].clear(0., 0., 0., 1.); g['mir'].use(4); D_ = list(decals)[:2]; iw, ia, rr = [-1, -1], [0., 0.], [(0., 0., 1., 1.)] * 2
    for i in range(2):
        if i < len(D_): key, make, wall, rect, al = D_[i]; texture(key, make).use(5 + i); iw[i], ia[i], rr[i] = wall, float(al), tuple(map(float, rect))
        else: g['none'].use(5 + i)
    put(R_, mir=4, ink0=5, ink1=6, iw=tuple(iw), ia=tuple(ia), r0=rr[0], r1=rr[1], res=tuple(map(float, size)), open_=float(door))
    for i, w in enumerate(g['walls']): put(R_, wall=i); w.render(m.TRIANGLE_STRIP)
    draw(0.); c.copy_framebuffer(g['one'], g['ms']); c.disable(m.DEPTH_TEST); g['outf'].use(); g['img'].use(0); put(g['F'], img=0, res=tuple(map(float, size)), focus=float(cam.focus), aper=float(cam.aper), seed=float((seed * 7.13) % 1), expo=expo, fade=fade); g['vf'].render(vertices=3); c.enable(m.DEPTH_TEST); return np.frombuffer(g['outf'].read(components=3, alignment=1), 'u1').reshape(size[1], size[0], 3)[::-1].copy()

# ---------------------------------------------------------------- captions, in ink
@lru_cache(6)
def _cap(en, zh):
    a = np.zeros((190, W, 4), 'u1'); s = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType); c = s.getCanvas()
    for blur, al, k in ((16, 1., 3), (6, 1., 2), (0, 1., 0)):
        for tx, f, y, col in ((en, latin(38, 620), 90, INK), (zh, chinese(31, 560), 140, (62, 58, 68))):
            w = f.measureText(tx)
            if w > 1640: f.setSize(f.getSize() * 1640 / w); w = 1640
            p = paint(PAPER if k else col, al)
            if k: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(blur * .9)
            for _ in range(max(k, 1)): c.drawString(tx, (W - w) / 2, y, f, p)
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']: a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['en'], q['zh']); b = im[890:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

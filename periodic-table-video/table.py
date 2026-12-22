"""The dining room: a small 3D renderer. Every element is a place at table with a chair, a card and a candle.

The only light comes from the flames, and each flame has the colour of its element's own spectrum, computed from the
visible lines of the neutral atom in the NIST database. The rows of tables are the periods, the files are the groups.
"""
import csv, json, math, pathlib, re
from functools import lru_cache
import numpy as np, skia
from assets import SYM
HERE = pathlib.Path(__file__).parent; W, H, FPS = 1920, 1080, 30; N = 118


def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def mix(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())
def z(sym): return SYM.index(sym)                          # hydrogen is 0


# ---------- where everybody sits ----------
def seat(i):
    """Column 1 to 18 and row 1 to 9 (8 and 9 are the two rows set apart) of element number i + 1."""
    n = i + 1
    for row, (a, b) in enumerate(((1, 2), (3, 10), (11, 18), (19, 36), (37, 54), (55, 86), (87, 118)), 1):
        if a <= n <= b:
            k = n - a
            if row == 1: return (1 if k == 0 else 18), 1
            if row in (2, 3): return (k + 1 if k < 2 else k + 11), row
            if row in (4, 5): return k + 1, row
            return (k + 1, row) if k < 2 else (k + 1, row + 2) if k < 17 else (k - 13, row)           # La to Lu and Ac to Lr stand apart
SEAT = [seat(i) for i in range(N)]; DX, DZ = 1.02, 1.62
def place(i, gap=.7): c, r = SEAT[i]; return ((c - 9.5) * DX, (r - 4.) * DZ + (gap if r > 7 else 0))
HOME = np.array([place(i) for i in range(N)])


# ---------- the colour of a flame ----------
def cmf(l):
    """The CIE 1931 eye, as sums of Gaussians (Wyman, Sloan and Shirley, 2013), with the real slow fall in the far red."""
    if l > 700: k = math.exp(-.0704 * (l - 700)); return np.array([.01136 * k, .0041 * k, 0.])
    g = lambda x, m, a, b: math.exp(-.5 * ((x - m) * (a if x < m else b)) ** 2)
    return np.array([.362 * g(l, 442., .0624, .0374) + 1.056 * g(l, 599.8, .0264, .0323) - .065 * g(l, 501.1, .0490, .0382), .821 * g(l, 568.8, .0213, .0247) + .286 * g(l, 530.9, .0613, .0322), 1.217 * g(l, 437., .0845, .0278) + .681 * g(l, 459., .0385, .0725)])
HOT = 5000.                                              # kelvin
@lru_cache(None)
def lines(i):
    """[(wavelength in nm, strength)] of the visible lines, or none. The strength is what a gas at HOT kelvin gives off:
    g A / wavelength x exp(-E / kT). Where the database has no transition rates, its observed intensities are used."""
    f = HERE / 'build/lines' / f'{SYM[i]}.tsv'
    if not f.exists(): return []
    rows = list(csv.reader(f.read_text('utf8', 'replace').splitlines(), delimiter='\t')); hot, seen = [], []
    if not rows or 'obs_wl_air(nm)' not in rows[0]: return []
    h = {k: j for j, k in enumerate(rows[0])}; num = lambda s: float(m[0]) if (m := re.search(r'\d+\.?\d*(e[+-]?\d+)?', s or '')) else 0.
    for r in rows[1:]:
        q = lambda k: num(r[h[k]]) if k in h and h[k] < len(r) else 0.
        l = q('obs_wl_air(nm)') or q('ritz_wl_air(nm)')
        if not 380 <= l <= 780: continue
        if q('Aki(s^-1)') and q('g_k') and q('Ek(cm-1)'): hot.append((l, q('g_k') * q('Aki(s^-1)') / l, q('Ek(cm-1)')))
        if q('intens'): seen.append((l, q('intens')))
    if hot: e0 = min(e for *_, e in hot); return [(l, s * math.exp(-1.4388 * (e - e0) / HOT)) for l, s, e in hot]
    return seen
@lru_cache(None)
def flame(i):
    """Linear RGB with its largest part at 1, and whether it was computed."""
    L = lines(i)
    if not L: return np.array([.62, .60, .56]), False
    c = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]]) @ sum(s * cmf(l) for l, s in L); c = c - min(0., c.min()); return c / c.max(), True
COL = np.array([flame(i)[0] for i in range(N)])


# ---------- shapes ----------
def lathe(prof, n=28, x=0., y=0., zz=0., mat=0):
    """Turn a profile [(radius, height)] around the vertical axis."""
    V = []; P = [(r, h) for r, h in prof]
    for (r0, h0), (r1, h1) in zip(P, P[1:]):
        nx, ny = h1 - h0, -(r1 - r0); q = math.hypot(nx, ny) or 1; nx, ny = nx / q, ny / q
        for k in range(n):
            a, b = k * math.tau / n, (k + 1) * math.tau / n; v = lambda r, h, t: (x + r * math.cos(t), y + h, zz + r * math.sin(t), nx * math.cos(t), ny, nx * math.sin(t), 0, 0, mat)
            V += [v(r0, h0, a), v(r1, h1, a), v(r1, h1, b), v(r0, h0, a), v(r1, h1, b), v(r0, h0, b)]
    return V
def box(x0, x1, y0, y1, z0, z1, mat, skip=''):
    F = dict(t=((0, 1, 0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)), b=((0, -1, 0), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), f=((0, 0, 1), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), k=((0, 0, -1), (x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), l=((-1, 0, 0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), r=((1, 0, 0), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)))
    V = []
    for k, (n, *q) in F.items():
        if k in skip: continue
        uv = ((0, 1), (1, 1), (1, 0), (0, 0)); V += [(*q[j], *n, *uv[j], mat) for j in (0, 1, 2, 0, 2, 3)]
    return V
TOP, WICK = .75, 1.135
def table_mesh():
    V = box(-.512, .512, .36, TOP, -.27, .27, 1, 'b'); V += lathe([(.12, 0), (.178, .022), (.175, .026), (.115, .010), (.10, .004), (0, .004)], 40, 0, TOP, .015, 2)
    return V + lathe([(.062, 0), (.058, .012), (.018, .022), (.014, .05), (.022, .062), (.013, .075), (.013, .13), (.030, .145), (.030, .155), (.015, .157)], 20, 0, TOP, -.17, 3) + lathe([(.0135, .15), (.0135, .355), (.009, .362), (0, .360)], 14, 0, TOP, -.17, 4)
def card_mesh():
    q = [(-.21, TOP + .003, .245), (.21, TOP + .003, .245), (.21, TOP + .245, .185), (-.21, TOP + .245, .185)]; n = (0, .24, .97); uv = ((0, 1), (1, 1), (1, 0), (0, 0)); V = [(*q[j], *n, *uv[j], 5) for j in (0, 1, 2, 0, 2, 3)]
    b = [(-.21, TOP + .003, .125), (.21, TOP + .003, .125)]; n2 = (0, .24, -.97); return V + [(*p, *n2, 0, 0, 8) for p in (b[1], b[0], q[3], b[1], q[3], q[2])]
def chair_mesh():
    V = box(-.21, .21, .44, .475, -.80, -.40, 6) + box(-.19, .19, .475, .50, -.78, -.41, 7)
    for sx in (-1, 1): V += box(min(sx * .205, sx * .170), max(sx * .205, sx * .170), 0, .45, -.435, -.40, 6) + box(min(sx * .205, sx * .165), max(sx * .205, sx * .165), 0, 1.16, -.835, -.80, 6)
    V += box(-.21, .21, 1.09, 1.19, -.838, -.797, 6) + box(-.17, .17, .74, .78, -.83, -.80, 6)
    for k in (-1, 0, 1): V += box(k * .09 - .018, k * .09 + .018, .78, 1.09, -.826, -.808, 6)
    return V
def ball(n=26): return [(p[0], p[1], p[2], p[0], p[1], p[2], 0, 0, 9) for p in _sphere(n)]
def _sphere(n):
    P = lambda i, j: (math.sin(math.pi * i / n) * math.cos(math.tau * j / n), math.cos(math.pi * i / n), math.sin(math.pi * i / n) * math.sin(math.tau * j / n))
    return [q for i in range(n) for j in range(n) for q in (P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j), P(i + 1, j + 1), P(i, j + 1))]


# ---------- shaders ----------
COMMON = '''#version 330
const int M = 124; uniform vec4 Lp[M]; uniform vec4 Lc[M]; uniform int nl; uniform vec3 eye; uniform float time;
float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
'''
VERT = '''#version 330
in vec3 p; in vec3 n; in vec2 uv; in float mat; in vec4 ipos; in vec4 iex; uniform mat4 VP; uniform float mirror; out vec3 wp, wn; out vec2 tuv; flat out float m; flat out vec4 ex; out vec3 lp;
void main(){ vec3 q = p; if (mat > 8.5) q = p * vec3(iex.x, iex.y, iex.x); float c = cos(ipos.w), s = sin(ipos.w); q.xz = mat2(c, s, -s, c) * q.xz; vec3 k = n; if (mat > 8.5) k = normalize(n / vec3(iex.x, iex.y, iex.x)); k.xz = mat2(c, s, -s, c) * k.xz;
  wp = q + ipos.xyz; wn = k; tuv = uv; m = mat; ex = iex; lp = p; vec3 g = wp; g.y *= mirror; gl_Position = VP * vec4(g, 1); }'''
FRAG = COMMON + '''
in vec3 wp, wn; in vec2 tuv; flat in float m; flat in vec4 ex; in vec3 lp; layout(location = 0) out vec4 o; uniform sampler2DArray cards; uniform vec3 amb; uniform float mirror;
void main(){
  if (wp.y < -.001) discard; vec3 N = normalize(wn), V = normalize(eye - vec3(wp.x, wp.y * mirror, wp.z)); vec3 al = vec3(.5); float ro = .5, sp = .04, tr = 0.; int k = int(m + .5);
  if (k == 1) { al = vec3(.80, .77, .71); float w = n2(wp.xz * 240.) * .5 + n2(wp.xz * vec2(500., 60.)) * .5; al *= .93 + .10 * w; ro = .85; if (abs(N.y) < .5) { float f = sin(lp.x * 61. + 2. * sin(lp.x * 17. + wp.x)) ; N = normalize(N + vec3(.45 * f * (TOPY - wp.y) * 2.6, 0, 0)); al *= .92 + .08 * f; } }
  if (k == 2) { al = vec3(.86, .85, .82); ro = .16; sp = .06; float r = length(lp.xz - vec2(0, .015)); if (r > .146 && r < .154) { al = vec3(.75, .55, .22); sp = .5; } }
  if (k == 3) { al = vec3(.35, .23, .08); ro = .28; sp = .75; }
  if (k == 4) { al = vec3(.92, .88, .78); ro = .5; tr = 1.; }
  if (k == 5) { vec4 c = texture(cards, vec3(tuv, ex.w)); al = c.rgb; ro = .8; }
  if (k == 8) { al = vec3(.8, .76, .68); ro = .8; }
  if (k == 6) { al = vec3(.13, .058, .026) * (.75 + .5 * n2(vec2(lp.x * 40. + lp.z * 40., lp.y * 5.))); ro = .32; sp = .05; }
  if (k == 7) { al = vec3(.26, .022, .030); ro = .9; }
  if (k == 9) { al = vec3(.62, .64, .68); ro = .12; sp = .9; }
  vec3 c = al * amb * (.55 + .45 * N.y); vec3 S = vec3(0);
  for (int i = 0; i < nl; i++) {
    vec3 d = Lp[i].xyz - wp; float r2 = dot(d, d) + .012; if (r2 > 60.) continue; float inv = 1. / sqrt(r2); vec3 L = d * inv;
    if (wp.y < TOPY - .01) { float t = (TOPY - wp.y) / max(Lp[i].y - wp.y, .01); vec2 q = wp.xz + d.xz * t - Lp[i].xz; float ca = cos(Lp[i].w), sa = sin(Lp[i].w); q = vec2(ca * q.x + sa * q.y, -sa * q.x + ca * q.y); q.y -= .17; float in_ = smoothstep(.56, .47, abs(q.x)) * smoothstep(.33, .24, abs(q.y)); r2 /= max(1. - in_, .0001); if (in_ > .995) continue; }
    float nl_ = dot(N, L); float df = k == 1 || k == 7 ? max(nl_ * .82 + .18, 0.) : max(nl_, 0.); if (tr > 0.) df = df * .6 + .25 + 1.6 * exp(-max(Lp[i].y - .05 - wp.y, 0.) * 16.) * step(length(d.xz), .1);
    if (k == 5) df += .55 * max(-nl_, 0.); vec3 E = Lc[i].rgb / r2; c += al * (1. - sp) * E * df; vec3 Hh = normalize(L + V); float a = ro * ro, nh = max(dot(N, Hh), 0.), D = a * a / (3.14 * pow(nh * nh * (a * a - 1.) + 1., 2.) + 1e-6); float F = sp + (1. - sp) * pow(1. - max(dot(V, Hh), 0.), 5.); S += E * (k == 9 || k == 3 ? al * 1.4 : vec3(1)) * min(D * F * .25, 9.) * max(nl_, 0.);
    if (k == 9) { vec3 Rr = reflect(-V, N); S += Lc[i].rgb * (1.9 * smoothstep(.25, -.5, Rr.y) + .35 * smoothstep(-.2, .9, Rr.y) + 26. * pow(max(dot(Rr, normalize(L + vec3(0, -.25, 0))), 0.), 60.) + 26. * pow(max(dot(Rr, L), 0.), 90.)) * al; } }
  o = vec4(c + S, 1); }'''.replace('TOPY', str(TOP))
FLOOR = COMMON + '''
in vec3 wp, wn; in vec2 tuv; flat in float m; flat in vec4 ex; in vec3 lp; layout(location = 0) out vec4 o; uniform sampler2D refl; uniform vec2 R; uniform vec3 amb;
void main(){ vec2 g = wp.xz * vec2(1.6, 1.6); vec2 b = vec2(floor(g.x), 0); float len = g.y * .28 + h(b) * 7.; float pl = h(vec2(b.x, floor(len))); vec3 al = mix(vec3(.050, .026, .014), vec3(.085, .046, .024), pl) * (.7 + .5 * n2(vec2(wp.x * 46., wp.z * 3.) + pl * 40.)); float gap = smoothstep(0., .03, fract(g.x)) * smoothstep(0., .008, fract(len)); al *= .35 + .65 * gap;
  vec3 c = al * amb; vec3 V = normalize(eye - wp);
  for (int i = 0; i < nl; i++) { vec3 d = Lp[i].xyz - wp; float r2 = dot(d, d); if (r2 > 60.) continue; float t = TOPY / Lp[i].y; vec2 q = d.xz * t - d.xz; float ca = cos(Lp[i].w), sa = sin(Lp[i].w); q = vec2(ca * q.x + sa * q.y, -sa * q.x + ca * q.y); q.y -= .17; float in_ = smoothstep(.60, .44, abs(q.x)) * smoothstep(.36, .20, abs(q.y)); c += al * Lc[i].rgb / r2 * d.y / sqrt(r2) * (1. - in_); }
  float F = .05 + .55 * pow(1. - max(V.y, 0.), 4.); vec2 u = gl_FragCoord.xy / R; vec3 rf = vec3(0); float w = 0.; for (int j = -4; j <= 4; j++) { float k = exp(-float(j * j) / 7.); rf += k * texture(refl, u + vec2((n2(wp.xz * 90.) - .5) * .004, float(j) * .0032)).rgb; w += k; }
  o = vec4(c + rf / w * F * (.55 + .45 * gap), 1); }'''.replace('TOPY', str(TOP))
FLV = '''#version 330
in vec2 q; in vec4 fp; in vec4 fc; uniform mat4 VP; uniform vec3 right; uniform float mirror; out vec2 u; flat out vec4 c; flat out float id; void main(){ u = q; c = fc; id = fp.w; float g = pow(clamp(fc.a, .0, 6.), .38); vec3 w = fp.xyz + right * q.x * .055 * g + vec3(0, q.y * .13 * g - .012, 0); w.y *= mirror; gl_Position = VP * vec4(w, 1); }'''
FLF = COMMON + '''
in vec2 u; flat in vec4 c; flat in float id; layout(location = 0) out vec4 o;
void main(){ float y = u.y; float sw = (n2(vec2(time * 1.7 + id * 3.1, y * 1.6 - time * 2.4 + id)) - .5) * y * y * .85; float x = u.x - sw; float w = .52 * pow(clamp(y * 1.02, 0., 1.), .42) * pow(clamp(1. - y, 0., 1.), .78) * 1.35; float d = x / max(w, .001); float a = smoothstep(1., .45, abs(d)) * step(0., y) * step(y, 1.);
  float core = exp(-d * d * 3.5) * smoothstep(.02, .30, y) * smoothstep(.95, .40, y); vec3 k = mix(c.rgb, vec3(dot(c.rgb, vec3(.34))) + c.rgb * .5 + .15, core * .55) ; float dark = 1. - .65 * exp(-pow((y - .10) / .08, 2.) - d * d * 3.); o = vec4(k * a * (1.2 + 5.5 * core) * dark * min(c.a * 1.6, 1.3), 0); }'''
QUAD = '#version 330\nin vec2 v; out vec2 uv; void main(){ uv = v * .5 + .5; gl_Position = vec4(v, 0, 1); }'
DOF = '''#version 330
in vec2 uv; out vec4 o; uniform sampler2D C, D; uniform vec2 R; uniform float focus, ap, near, far;
float dep(vec2 u){ float d = texture(D, u).r * 2. - 1.; return 2. * near * far / (far + near - d * (far - near)); } float coc(float d){ return clamp(abs(d - focus) / d * ap, 0., 26.); }
void main(){ float d0 = dep(uv), c0 = coc(d0); vec3 s = texture(C, uv).rgb; float w = 1.; for (int i = 1; i < 130; i++) { float r = sqrt(float(i) / 130.) * 26., a = float(i) * 2.39996; vec2 u = uv + vec2(cos(a), sin(a)) * r / R; float d = dep(u), c = d > d0 + .15 ? min(coc(d), c0 * 1.6) : coc(d); float k = smoothstep(r - 1.8, r + .8, c); s += min(texture(C, u).rgb, vec3(14)) * k; w += k; } o = vec4(s / w, 1); }'''
DOWN = '#version 330\nin vec2 uv; out vec4 o; uniform sampler2D C; uniform vec2 px; uniform float first; void main(){ vec3 s = vec3(0); for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) { float k = exp(-float(i * i + j * j) / 3.); s += min(texture(C, uv + vec2(i, j) * px).rgb, vec3(30)) * k; } s /= 6.6; o = vec4(s, 1); }'
POST = '''#version 330
in vec2 uv; out vec4 o; uniform sampler2D C, B0, B1, B2, B3; uniform float fade, expo, seed; uniform vec2 R; float h(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ vec3 c = texture(C, uv).rgb + .055 * texture(B0, uv).rgb + .050 * texture(B1, uv).rgb + .050 * texture(B2, uv).rgb + .055 * texture(B3, uv).rgb; c *= expo; vec2 q = uv - .5; c *= 1. - .55 * dot(q, q) * 1.6;
  float l = max(c.r, max(c.g, c.b)); vec3 t = 1. - exp(-c * 1.05); t = mix(t, vec3(1. - exp(-l * 1.05)), .30 * smoothstep(1.4, 9., l)); t = pow(max(t, 0.), vec3(1. / 2.2)); t = mix(t, t * t * (3. - 2. * t), .28); t += (h(uv * R + seed) - .5) * .012; o = vec4(t.b * fade, t.g * fade, t.r * fade, 1); }'''


def look(eye, at, fov, near=.08, far=80., roll=0.):
    e, a = np.array(eye, 'f8'), np.array(at, 'f8'); f = a - e; f /= np.linalg.norm(f); r = np.cross(f, (math.sin(roll), math.cos(roll), 0)); r /= np.linalg.norm(r); u = np.cross(r, f); V = np.eye(4); V[:3, :3] = r, u, -f; V[:3, 3] = -V[:3, :3] @ e
    s = 1 / math.tan(math.radians(fov) / 2); P = np.array([[s * H / W, 0, 0, 0], [0, s, 0, 0], [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)], [0, 0, -1, 0]]); return P @ V, r
def atlas(texts=None):
    """The place cards: number, symbol. The last ones are blank or special."""
    w, h = 336, 196; A = np.zeros((N + 8, h, w, 4), np.uint8)
    for i in range(N + 8):
        s = skia.Surface(A[i]); k = s.getCanvas(); k.clear(skia.Color(236, 229, 210)); p = skia.Paint(AntiAlias=True, Color=skia.Color(120, 92, 48), Style=skia.Paint.kStroke_Style, StrokeWidth=3); k.drawRect(skia.Rect.MakeXYWH(9, 9, w - 18, h - 18), p)
        big, small = (SYM[i], str(i + 1)) if i < N else (('', ''), ('?', ''), ('Ea', '68'), ('Es', '72'), ('Eb', '44'), ('X', '0.4'), ('Y', '0.17'), ('', ''))[i - N]
        if big: f = font('head', 150); k.drawString(big, (w - f.measureText(big)) / 2, 152, f, skia.Paint(AntiAlias=True, Color=skia.Color(24, 18, 14)))
        if small: f = font('body', 36); k.drawString(small, 24, 50, f, skia.Paint(AntiAlias=True, Color=skia.Color(120, 50, 30)))
    B = A.astype('f4') / 255; B[..., :3] = B[..., :3][..., ::-1] if skia.kN32_ColorType == skia.kBGRA_8888_ColorType else B[..., :3]; return (B ** 2.2 * 255).astype('u1')


FONT = dict(head='Italiana.ttf', body='EBGaramond.ttf@500', cap='EBGaramond.ttf@500', it='EBGaramond-Italic.ttf@500', zh='NotoSerifSC.ttf@500')
@lru_cache(None)
def face(n):
    f, _, w = FONT[n].partition('@'); t = skia.Typeface.MakeFromFile(str(HERE / 'build/fonts' / f)); assert t, f
    if w: A = skia.FontArguments; p = A.VariationPosition(A.VariationPosition.Coordinates([A.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), float(w))])); a = A(); a.setVariationDesignPosition(p); t = t.makeClone(a)
    return t
@lru_cache(4000)
def font(n, s): f = skia.Font(face(n), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def tw(s, size, f='head', sp=0.): return font(f, size).measureText(s) + sp * max(len(s) - 1, 0)


class GPU:
    def __init__(s):
        import moderngl as mg; s.mg = mg; g = s.g = mg.create_standalone_context(); P = lambda v, f: g.program(vertex_shader=v, fragment_shader=f); s.obj, s.floor, s.fl = P(VERT, FRAG), P(VERT, FLOOR), P(FLV, FLF); s.dof, s.down, s.post = P(QUAD, DOF), P(QUAD, DOWN), P(QUAD, POST)
        s.inst = g.buffer(reserve=32 * 256, dynamic=True); buf = lambda V: g.buffer(np.array(V, 'f4').tobytes()); s.va = {}
        for k, V in dict(table=table_mesh(), card=card_mesh(), chair=chair_mesh(), ball=ball()).items(): s.va[k] = g.vertex_array(s.obj, [(buf(V), '3f 3f 2f 1f', 'p', 'n', 'uv', 'mat'), (s.inst, '4f 4f/i', 'ipos', 'iex')]), len(V)
        fv = [(x, 0., zz, 0, 1, 0, 0, 0, 0) for x, zz in ((-60, -60), (60, -60), (60, 60), (-60, -60), (60, 60), (-60, 60))]; s.fi = g.buffer(np.zeros(8, 'f4').tobytes()); s.vf = g.vertex_array(s.floor, [(buf(fv), '3f 3f 2f 1f', 'p', 'n', 'uv', 'mat'), (s.fi, '4f 4f/i', 'ipos', 'iex')], skip_errors=True)
        s.fb_ = g.buffer(reserve=32 * 256, dynamic=True); s.vl = g.vertex_array(s.fl, [(buf([(-1, 0), (1, 0), (-1, 1), (1, 1)]), '2f', 'q'), (s.fb_, '4f 4f/i', 'fp', 'fc')]); q = buf([(-1, -1), (3, -1), (-1, 3)]); s.q = {p: g.vertex_array(p, [(q, '2f', 'v')]) for p in (s.dof, s.down, s.post)}
        T = lambda w, h: g.texture((w, h), 4, dtype='f2'); s.ms = g.framebuffer([g.renderbuffer((W, H), 4, samples=4, dtype='f2')], g.depth_renderbuffer((W, H), samples=4)); s.c0, s.c1, s.d = T(W, H), T(W, H), g.depth_texture((W, H)); s.d.compare_func = ''; s.fr, s.f1 = g.framebuffer([s.c0], s.d), g.framebuffer([s.c1])
        s.rt = T(W // 2, H // 2); s.rf = g.framebuffer([s.rt], g.depth_renderbuffer((W // 2, H // 2))); s.bl = [T(W >> k, H >> k) for k in (1, 3, 4, 6)]; s.bf = [g.framebuffer([t]) for t in s.bl]; s.out = g.framebuffer([g.texture((W, H), 4)])
        for t in (s.c0, s.c1, s.rt, *s.bl): t.repeat_x = t.repeat_y = False
        a = atlas(); s.cards = g.texture_array((a.shape[2], a.shape[1], a.shape[0]), 4, a.tobytes()); s.cards.build_mipmaps(); s.cards.anisotropy = 16.
_gpu = None
def shoot(P, cam, t, focus=None, ap=15., amb=(.010, .011, .016), expo=1.25, fade=1., balls=(), extra=()):
    """Draw the room. P is a dict of arrays: xz, y, rot, lit (0 to 1), card (atlas page or -1), table, chair (0 or 1), chair_z.
    cam is (eye, target, field of view)."""
    global _gpu
    if _gpu is None: _gpu = GPU()
    s = _gpu; g = s.g; mg = s.mg; eye, at, fov = cam; VP, right = look(eye, at, fov); n = len(P['xz']); X = np.zeros((n, 8), 'f4'); X[:, 0], X[:, 1], X[:, 2], X[:, 3], X[:, 7] = P['xz'][:, 0], P['y'], P['xz'][:, 1], P['rot'], np.maximum(P['card'], 0)
    lit = np.asarray(P['lit'], 'f4'); on = np.nonzero(lit > .002)[0][:124]; ca, sa = np.cos(X[on, 3]), np.sin(X[on, 3]); fx, fz = X[on, 0] + .17 * sa, X[on, 2] - .17 * ca
    flick = np.array([1 + .10 * math.sin(t * 7.1 + i * 2.3) * math.sin(t * 3.3 + i) + .05 * math.sin(t * 17 + i * 5) for i in on], 'f4') if len(on) else np.zeros(0, 'f4'); col = P.get('col', COL)[on].astype('f4'); lum = col @ np.array([.2126, .7152, .0722], 'f4'); pw = .115 / np.sqrt(np.maximum(lum, .04)); Lp, Lc = np.zeros((124, 4), 'f4'), np.zeros((124, 4), 'f4'); k = len(on)
    if k: Lp[:k] = np.stack([fx, X[on, 1] + WICK + .035, fz, X[on, 3]], 1); Lc[:k, :3] = col * (lit[on] * flick * pw)[:, None]
    for p in (s.obj, s.floor): p['Lp'].write(Lp.tobytes()); p['Lc'].write(Lc.tobytes()); p['nl'].value = k; p['eye'].value = tuple(map(float, eye)); p['amb'].value = amb; 'time' in p and p.get('time', None) and setattr(p['time'], 'value', t)
    order = np.arange(n); vp = VP.T.astype('f4').tobytes(); s.cards.use(0); s.obj['cards'].value = 0
    def things(m):
        s.obj['VP'].write(vp); s.obj['mirror'].value = m
        for key, sel in (('table', P['table'] > 0), ('card', P['card'] >= 0), ('chair', P['chair'] > 0)):
            Y = X[sel].copy()
            if len(Y):
                if key == 'card' and 'fly' in P: Y[:, :4] += np.asarray(P['fly'], 'f4')[sel]
                if key == 'chair': dz = np.asarray(P['chair_z'])[sel]; Y[:, 0] += dz * np.sin(Y[:, 3]); Y[:, 2] -= dz * np.cos(Y[:, 3])
                s.inst.write(Y.tobytes()); s.va[key][0].render(vertices=s.va[key][1], instances=len(Y))
        if len(balls): s.inst.write(np.array([(x, y, zz, 0, rx, ry, 0, 0) for x, y, zz, rx, ry in balls], 'f4').tobytes()); s.va['ball'][0].render(vertices=s.va['ball'][1], instances=len(balls))
    def flames(m):
        if not k: return
        F = np.zeros((k, 8), 'f4'); F[:, :3], F[:, 3], F[:, 4:7], F[:, 7] = Lp[:k, :3] - (0, .035, 0), on, col, lit[on]; g.enable(mg.BLEND); g.blend_func = mg.ONE, mg.ONE; g.fbo_depth = 0; s.fl['VP'].write(vp); s.fl['mirror'].value = m; s.fl['right'].value = tuple(right); s.fl['time'].value = t; s.fb_.write(F.tobytes()); g.depth_mask = False; s.vl.render(mg.TRIANGLE_STRIP, instances=k); g.depth_mask = True; g.disable(mg.BLEND)
    g.enable(mg.DEPTH_TEST); g.disable(mg.CULL_FACE); s.rf.use(); s.rf.clear(0, 0, 0, 1, 1.); things(-1.); flames(-1.)
    s.ms.use(); s.ms.clear(.0006, .0006, .0009, 1, 1.); things(1.); s.rt.use(1); s.floor['refl'].value = 1; s.floor['R'].value = W, H; s.floor['VP'].write(vp); s.floor['mirror'].value = 1.; s.vf.render(vertices=6, instances=1); flames(1.)
    g.copy_framebuffer(s.fr, s.ms); g.disable(mg.DEPTH_TEST); s.f1.use(); s.c0.use(0); s.d.use(1); q = s.dof; q['C'].value = 0; q['D'].value = 1; q['R'].value = W, H; q['focus'].value = float(focus or np.linalg.norm(np.subtract(at, eye))); q['ap'].value = ap; q['near'].value = .08; q['far'].value = 80.; s.q[q].render(vertices=3)
    src = s.c1
    for tex, f in zip(s.bl, s.bf): f.use(); src.use(0); s.down['C'].value = 0; s.down['px'].value = 1.4 / tex.width, 1.4 / tex.height; s.q[s.down].render(vertices=3); src = tex
    s.out.use(); s.c1.use(0); [b.use(1 + i) for i, b in enumerate(s.bl)]; q = s.post; q['C'].value = 0; [setattr(q[f'B{i}'], 'value', 1 + i) for i in range(4)]; q['fade'].value = fade; q['expo'].value = expo; q['seed'].value = (t * 30 % 61) * .173; q['R'].value = W, H; s.q[q].render(vertices=3)
    im = np.frombuffer(s.out.read(components=4), np.uint8).reshape(H, W, 4)[::-1].copy(); shoot.VP = VP; return im
def project(p):
    """Where a point of the room is on the screen of the last picture, and how far away."""
    q = shoot.VP @ np.array([*p, 1.]); return (q[0] / q[3] * .5 + .5) * W, (.5 - q[1] / q[3] * .5) * H, q[3]
def room(**k):
    """Everybody seated and lit, unless said otherwise."""
    P = dict(xz=HOME.copy(), y=np.zeros(N), rot=np.zeros(N), lit=np.ones(N), card=np.arange(N).astype(float), table=np.ones(N), chair=np.ones(N), chair_z=np.zeros(N)); P.update(k); return P


# ---------- time ----------
@lru_cache(None)
def timeline(): return json.loads((HERE / 'build/timeline.json').read_text('utf8'))
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start; s.words = [(re.sub(r"[^\w']", '', w).lower(), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
    def cue(s, w, n=0):
        """When a word is spoken, counted from the start of the shot."""
        q = [a for x, a, _ in s.words if x == w.lower()]; assert len(q) > n, (s.id, w, n, [x[0] for x in s.words]); return q[n]
    def line(s, i): l = s.lines[i]; return l['start'] - s.start, l['end'] - s.start
    def cap(s, i, j): return s.lines[i]['caps'][j]['start'] - s.start
@lru_cache(None)
def shots(): return [Shot(d) for d in timeline()['shots']]

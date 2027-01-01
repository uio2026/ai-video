"""The picture machine: photographs and studio pictures with a camera that moves into them, light rays, the picture inside the dark box, and what
each process does to light: developing, grains of starch, a mosaic of filters, big dots, noise that is averaged away, rain at any shutter speed.

Every frame also carries a very faint copy of the man from Daguerre's street (latent), which nobody should notice until all frames are added up.
"""
import json, math, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
INK, MILK, RED = '#1d2124', '#fdfbf6', '#c8102e'
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def glide(x): x = clamp(x); return (x * x * x * (x * (6 * x - 15) + 10)) * .55 + .45 * x
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ---------------------------------------------------------------- the timeline
class Shot:
    """s.c(i, k) is the start of caption k of line i, s.w(i, 'word', n) of a word, s.e(i) the end of a line; seconds from the start of the shot."""
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, i, k=0): return s.lines[i]['caps'][k]['start'] - s.start
    def e(s, i): return s.lines[i]['end'] - s.start
    def w(s, i, word, n=0): k = lambda x: re.sub(r'[^\w]', '', x).lower(); f = [x for x in s.lines[i]['words'] if k(x[0]) == k(word)]; assert len(f) > n, (s.id, i, word, [x[0] for x in s.lines[i]['words']]); return f[n][1] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]; _t['by'] = {s.id: s for s in _t['S']}
    return _t
def at(t): S = timeline()['S']; return next((s for s in S if s.start <= t < s.end), S[-1])

# ---------------------------------------------------------------- type: Barlow looks like the letters that are engraved on lenses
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
    G, N = font('Barlow-SemiBold' if wght >= 600 else 'Barlow-Medium', size), font('NotoSansSC', size, wght=wght); out = []; han = any(ord(c) > 0x2e80 for c in tx)
    for ch in tx:
        f = G if G.unicharToGlyph(ord(ch)) and ord(ch) < 0x2e80 and not (han and ch in '“”‘’—…') else N
        if out and out[-1][0] is f: out[-1][1] += ch
        else: out.append([f, ch])
    return out
def width(tx, size, wght): return sum(f.measureText(p) for f, p in runs(tx, size, wght))
def write(c, tx, x, y, size, paint, wght=500, align=0.):
    x -= width(tx, size, wght) * align
    for f, p in runs(tx, size, wght): c.drawString(p, x, y, f, paint); x += f.measureText(p)
def fill(h='#ffffff', a=1.): return skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*(v / 255 for v in hexc(h)), a))
def canvas(w, h): a = np.zeros((h, w, 4), 'u1'); return a, skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()

# ---------------------------------------------------------------- the picture machine
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
COMMON = """#version 430
uniform vec2 res; uniform float time;
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
vec2 hash2(vec2 p){ return vec2(hash(p), hash(p + 17.3)); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a * vn(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
"""
# a studio picture, mixed from two states, with pictures laid on flat things in it (D: from the picture to the thing) and rays of light between points in the room
SETF = COMMON + """
out vec4 o; uniform sampler2D A, B, Z; uniform float mixab; const int ND = 4, NR = 72; uniform int nd, nr; uniform mat3 D[ND]; uniform mat3 T[ND]; uniform vec4 DP[ND]; uniform sampler2D pic[ND];   // DP: how much, 0 adds 1 replaces, edge, brightness
uniform vec3 R0[NR], R1[NR]; uniform vec4 RC[NR]; uniform float thick;          // ends of a ray as x, y in the picture and the distance; colour and strength
vec3 pick(int i, vec2 u){ switch(i){ case 0: return textureLod(pic[0], u, 0.).rgb; case 1: return textureLod(pic[1], u, 0.).rgb; case 2: return textureLod(pic[2], u, 0.).rgb; default: return textureLod(pic[3], u, 0.).rgb; } }
void main(){ vec2 u = gl_FragCoord.xy / res, s = vec2(u.x, 1. - u.y); vec3 c = mix(texture(A, u).rgb, texture(B, u).rgb, mixab); float z = texture(Z, u).r; vec3 p = vec3(s * 2. - 1., 1.);
  for (int i = 0; i < nd; i++){ vec3 q = D[i] * p; if (q.z <= 0.) continue; float w = 1. / q.z; vec2 v = q.xy * w; vec2 e = smoothstep(vec2(0.), vec2(DP[i].z), v) * smoothstep(vec2(0.), vec2(DP[i].z), 1. - v); float k = e.x * e.y * smoothstep(.030, .012, abs(w - z)) * DP[i].x; if (k <= 0.) continue; vec2 x = (T[i] * vec3(v, 1.)).xy; vec3 t = pick(i, clamp(x, .001, .999)) * DP[i].w; c = mix(c + t * k, mix(c, t, k), DP[i].y); }
  vec2 a = vec2(res.x / res.y, 1.);
  for (int i = 0; i < nr; i++){ vec2 P = s * a, E0 = R0[i].xy * a, E1 = R1[i].xy * a, d = E1 - E0; float l = dot(d, d); if (l < 1e-9) continue; float h = dot(P - E0, d) / l; if (h < -.02 || h > 1.02) continue; h = clamp(h, 0., 1.); float r = length(P - E0 - d * h); float w = 1. / mix(1. / R0[i].z, 1. / R1[i].z, h); float see = smoothstep(.012, -.012, w - z); float t = thick / w; c += RC[i].rgb * RC[i].a * see * (exp(-r * r / (t * t)) + .16 * exp(-r / (t * 5.))); }
  o = vec4(c, 1.); }"""
PLATEF = COMMON + """
out vec4 o; uniform sampler2D img, far; uniform vec4 view; uniform vec3 push; uniform float grey, hdr, silver, dev, gain, cell, cells, mosaic, guess, noise, frames, jit, neg, hold; uniform vec2 dots; uniform vec3 paper, sep; uniform mat3 off; uniform vec2 org;
vec3 src(vec2 v, float lod){ v = clamp(v, vec2(.0015), vec2(.9985)); vec3 c = lod < 0. ? texture(img, v).rgb : textureLod(img, v, lod).rgb; return hdr > .5 ? c : pow(c, vec3(2.2)); }
vec3 tint(vec3 c){ float g = hdr > .5 ? dot(c, vec3(.04, .22, .74)) * 1.18 : dot(c, vec3(.2126, .7152, .0722)); return mix(c, g * vec3(1.02, 1., .965), silver); }
const vec3 F0 = vec3(1., .36, .07), F1 = vec3(.20, .78, .22), F2 = vec3(.34, .16, .95);
void main(){ vec2 s = (gl_FragCoord.xy - org) / res; s.y = 1. - s.y; vec2 q = s * 2. - 1., u = view.xy + q * view.zw, v = u; for (int i = 0; i < 5; i++){ float d = texture(far, v).r - .45; v = u - (push.xy + q * view.zw * push.z) * d; }
  vec2 sz = vec2(textureSize(img, 0)); float asp = sz.x / sz.y; vec3 c;
  if (dots.x > 0.){                                                     // big square dots: what a small sensor would have seen
    vec2 g = v * dots, i = (floor(g) + .5) / dots; float lod = log2(sz.x / dots.x) - .3; vec3 d = tint(src(i, lod)); float f = dot(d, vec3(.3, .6, .1));
    if (mosaic > .0){ ivec2 k = ivec2(floor(g)) & 1; int f_ = (k.x + k.y) == 1 ? 1 : (k.y == 0 ? 0 : 2); vec3 fl = f_ == 0 ? vec3(1., .10, .07) : f_ == 1 ? vec3(.10, .85, .18) : vec3(.10, .22, 1.); float val = f_ == 0 ? d.r : f_ == 1 ? d.g : d.b; vec3 m = fl * (val * 1.5 + .012); vec2 e = abs(fract(g) - .5); float px = dots.x * view.z * 2. / res.x; float line = smoothstep(.5, .5 - max(px * 1.5, .05), max(e.x, e.y)); m *= mix(1., line, smoothstep(.25, .08, px)); vec2 lg = floor(g) / 1.; float turn = smoothstep(0., .25, guess * 1.25 - hash(lg + 3.)); c = mix(m, src(v, log2(sz.x / dots.x) * .55), turn); }
    else c = mix(d, vec3(f), mosaic < 0. ? 1. : 0.); }
  else if (cells > 0.){                                                 // grains of starch: each is a small filter, and the silver behind it lets through what the filter saw
    float n = cells; vec2 g = v * vec2(asp, 1.) * n, b = floor(g); float best = 9., sec = 9.; vec2 id = vec2(0.); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++){ vec2 k = b + vec2(x, y), r = k + .5 + (hash2(k) - .5) * .86 - g; float d = dot(r, r); if (d < best){ sec = best; best = d; id = k; } else sec = min(sec, d); }
    float px = n * view.w * 2. / res.y; vec3 full = tint(src(v, -1.)); float h = hash(id + 5.); vec3 f = h < .333 ? F0 : h < .666 ? F1 : F2; vec2 cen = (id + .5) / n / vec2(asp, 1.); vec3 d = tint(src(cen, log2(sz.y / n))); mat3 inv = inverse(mat3(F0, F1, F2)); vec3 a = max(inv * d, 0.); float val = h < .333 ? a.x : h < .666 ? a.y : a.z; float gap = smoothstep(.0, .10 + px * .7, sqrt(sec) - sqrt(best)); vec3 m = f * val * 3. * mix(.10, 1., gap) * (.86 + .28 * hash(id + 9.)); float w = smoothstep(.55, 1.6, px); vec3 blur = full * mix(vec3(1.), vec3(1.05, 1., .90), .6) * (.93 + .14 * hash(floor(v * sz * .8))); c = mix(m, blur, w); }
  else if (sep.x + sep.y + sep.z > 0.){ vec3 a = src(v + off[0].xy, -1.), b = src(v + off[1].xy, -1.), d = src(v + off[2].xy, -1.); c = vec3(a.r * sep.r, b.g * sep.g, d.b * sep.b); c = mix(c, vec3(c.r + c.g + c.b) * vec3(1.02, 1., .965), grey); }
  else c = tint(src(v, -1.));
  if (noise > 0.){                                                      // a night picture: few particles of light, and many pictures laid on top of each other
    vec3 a = vec3(0.); float n = max(frames, 1.); int m = int(min(n, 9.)); for (int i = 0; i < m; i++){ vec2 j = (hash2(vec2(i, 3.)) - .5) * jit; a += tint(src(v + j, -1.)); } c = a / float(m) * gain; vec2 g = floor(v * sz * .36); vec3 r = vec3(hash(g + hold), hash(g + 31. + hold), hash(g + 77. + hold)) + vec3(hash(g + 11. + hold), hash(g + 5. + hold), hash(g + 51. + hold)) - 1.; c += r * noise * sqrt(c + .02) / sqrt(n); c = max(c, 0.); }
  else c *= gain;
  if (neg > 0.){ vec3 k = pow(clamp(c, 0., 1.), vec3(1. / 2.2)); c = mix(c, pow(vec3(.97, .93, .86) * (1. - .93 * dot(k, vec3(.3, .6, .1))), vec3(2.2)), neg); }
  if (dev < 1.){ float l = pow(clamp(dot(c, vec3(.3, .6, .1)), 0., 1.), .45); float w = smoothstep(0., 1., dev * 2.1 - (1. - abs(l - .5) * 1.1) * .75 + (fbm(v * vec2(asp, 1.) * 5.) - .5) * .5); c = mix(pow(paper, vec3(2.2)), c, clamp(w, 0., 1.)); }
  o = vec4(max(c, 0.), 1.); }"""
ENDF = COMMON + """
out vec4 o; uniform sampler2D a, b; uniform float blend, fade, low, dark, blade, rain, rainlen, raw;
vec3 tone(vec3 x){ return x * (1. + x * .10) / (1. + x * .30) * 1.19; }
// nine blades that close to the middle: open 1 shows everything, 0 nothing
vec4 iris(vec2 p, float open){ float r = length(p), best = 1e9; float rot = (1. - open) * 1.1; vec3 col = vec3(0.); float R = open * 1.28, cov = 0.; for (int i = 0; i < 9; i++){ float an = 6.2831853 * float(i) / 9. + rot; vec2 n = vec2(cos(an), sin(an)), t = vec2(-n.y, n.x); float d = dot(p, n) - R + .10 * dot(p, t) * dot(p, t); float side = dot(p, t); if (d > 0.){ float sh = .050 + .060 * (.5 + .5 * sin(an * 1. + 2.1)) + .035 * exp(-d * 26.) + .010 * vn(vec2(d * 260., side * 5.)); float k = smoothstep(0., .0035, d); col = mix(col, vec3(sh) * vec3(1., 1.02, 1.06) * (1. - .55 * exp(-max(side + R * .36, 0.) * 9.)), k); cov = max(cov, k); } } return vec4(col, cov); }
void main(){ vec2 s = gl_FragCoord.xy / res; vec3 c = mix(texture(b, s).rgb, texture(a, s).rgb, blend);
  if (rain > 0.){ float add = 0.; for (int k = 0; k < 4; k++){ float sc = 9. + 7. * float(k), v = (2.9 - .35 * float(k)); vec2 p = vec2(s.x * res.x / res.y, s.y) * sc; p.x += p.y * .05; float col = floor(p.x); float ph = hash(vec2(col, float(k))); float y = p.y / 3.2 + time * v * 1. + ph * 9.; float cellid = floor(y); float fy = fract(y); float fx = fract(p.x) - .5 - (hash(vec2(col, cellid)) - .5) * .6; float len = max(rainlen * v, .012); float seg = smoothstep(0., .02, fy - .1) * smoothstep(len + .03, len, fy - .1); float drop = exp(-fx * fx / (.0022 + .0006 * float(k))) * seg * step(.35, hash(vec2(col + 3., cellid))); add += drop * (.75 - .12 * float(k)) / (1. + rainlen * 5.); } c += add * rain * vec3(.80, .86, .92); }
  float foot = smoothstep(.40, .06, s.y); c *= 1. - low * .90 * pow(foot, 1.35); c *= 1. - dark * .46 * smoothstep(.80, .97, s.y) * smoothstep(.72, .10, s.x); vec2 q = s - .5; if (raw < .5){ c *= 1. - .26 * dot(q, q); c = tone(max(c, 0.)); }
  if (blade < 1.){ vec4 i = iris(q * vec2(res.x / res.y, 1.) * 2. / 2.04, blade); c = mix(c, i.rgb, i.a); }
  c = pow(max(c * fade, 0.), vec3(1. / 2.2)); c += (hash(gl_FragCoord.xy + time) + hash(gl_FragCoord.xy + 9. - time) - 1.) * (1.3 / 255.); o = vec4(clamp(c, 0., 1.), 1.); }"""
_g = {}
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['tex'] = {}
        for n, f in dict(set=SETF, plate=PLATEF, end=ENDF).items(): _g[n] = c.program(vertex_shader=VERT, fragment_shader=f); _g['v' + n] = c.vertex_array(_g[n], [])
        _g['buf'] = [c.texture((W, H), 4, dtype='f2') for _ in range(2)]; _g['fb'] = [c.framebuffer([t]) for t in _g['buf']]; _g['out'] = c.framebuffer([c.texture((W, H), 3)]); _g['room'] = {}
        for t in _g['buf']: t.repeat_x = t.repeat_y = False
    return _g
def tex(key, make, most=20):
    """A picture on the graphics card. The one used last goes to the end, and those not used for longest go when there are many."""
    import moderngl
    g = gl()
    if key not in g['tex']:
        while len(g['tex']) > most: g['tex'].pop(next(iter(g['tex']))).release()
        a = np.ascontiguousarray(make()); a = a[..., None] if a.ndim == 2 else a; f = a.dtype in (np.float16, np.float32); t = g['tex'][key] = g['c'].texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), alignment=1, dtype='f2' if a.dtype == np.float16 else 'f4' if f else 'f1'); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 16.
    t = g['tex'][key] = g['tex'].pop(key); return t
def put(p, **k):
    for n, v in k.items():
        if n in p: p[n].value = v
def imread(f, flag=cv2.IMREAD_COLOR): return cv2.imdecode(np.fromfile(str(f), 'u1'), flag)

# ---------------------------------------------------------------- where pictures come from
@lru_cache(6)
def still(k): q = np.load(HERE / f'build/studio/{k}.npz'); return q['c'], q['z'], q['m']
def is_still(k): return (HERE / f'build/studio/{k}.npz').exists()
def image(k): return cv2.cvtColor(imread(HERE / f'build/ready/{k}.jpg'), cv2.COLOR_BGR2RGB)
def rgb4(c): return np.dstack([c.astype('f2'), np.ones(c.shape[:2], 'f2')])
def picture(k): return tex(k, (lambda: rgb4(still(k)[0])) if is_still(k) else (lambda: image(k)))
@lru_cache(None)
def near(k):
    """How near everything in a studio picture is, from 0 far to 1 near, for the small movement of the camera."""
    z = still(k)[1]; n = 1 / np.clip(z, .1, 30); lo, hi = np.percentile(n, (2, 99.5)); d = np.clip((n - lo) / (hi - lo), 0, 1).astype('f4'); return (cv2.GaussianBlur(cv2.resize(d, (960, 540), interpolation=cv2.INTER_AREA), (0, 0), 1.6) * 255).astype('u1')
def depth(k): return tex('d ' + k, (lambda: near(k)) if is_still(k) else (lambda: imread(HERE / f'build/depth/{k}.png', 0)))
@lru_cache(None)
def shape(k):
    if is_still(k): c = still(k)[0]; return c.shape[1] / c.shape[0]
    from PIL import Image
    im = Image.open(HERE / f'build/ready/{k}.jpg'); return im.width / im.height

# ---------------------------------------------------------------- what the box sees
EYE = 28 / 36; HOLE = (.736, 0., .195); SCREEN = (1.1958, -.158, .020, .374, .380)          # x of the screen, its lowest corner (y, z), its width and height
HOLES = (0., .0022, .005, .010, .018, .028, .040)
@lru_cache(None)
def seen(i):
    """The boots as light from the hole paints them: every point becomes a spot as wide as the hole makes it."""
    c = still('eye')[0].astype('f4'); c = np.minimum(c, 6.); n = 2 if i < 3 else 4; c = cv2.resize(c, None, fx=1 / n, fy=1 / n, interpolation=cv2.INTER_AREA); r = HOLES[i] * 1.6 / (SCREEN[0] - HOLE[0]) * EYE * c.shape[1]
    if r > .6: k = int(r) + 2; y, x = np.mgrid[-k:k + 1, -k:k + 1]; d = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype('f4'); c = cv2.filter2D(c, -1, d / d.sum(), borderType=cv2.BORDER_REPLICATE)
    return c
def spot(r):
    """The picture for a hole of radius r, between two that are kept."""
    r = clamp(r, 0., HOLES[-1]); i = max(j for j, h in enumerate(HOLES) if h <= r); i = min(i, len(HOLES) - 2); u = (r - HOLES[i]) / (HOLES[i + 1] - HOLES[i]); a, b = seen(i), seen(i + 1)
    if a.shape != b.shape: a = cv2.resize(a, b.shape[1::-1], interpolation=cv2.INTER_AREA) if a.shape[0] > b.shape[0] else a; b = cv2.resize(b, a.shape[1::-1]) if a.shape != b.shape else b
    return tex(f'seen {round(r, 4)}', lambda: rgb4(a * (1 - u) + b * u))
def project(m, p):
    q = m @ np.array([*p, 1.]); return q[0] / q[3] * .5 + .5, q[1] / q[3] * .5 + .5, q[3]
def flat(m, o, u, v):
    """From a place in the picture to a place on a flat thing with the corner o and the sides u and v; the third number is one over the distance."""
    P = np.stack([np.array([*u, 0.]), np.array([*v, 0.]), np.array([*o, 1.])], 1); return np.linalg.inv(m[[0, 1, 3]] @ P)
def inside(strength=1., r=.0022, bright=1.):
    """The picture on the back wall of the box, upside down, as the hole makes it."""
    x, y, z, w, h = SCREEN; L = x - HOLE[0]; a = EYE / L; T = np.array([[-w * a, 0, .5 - (y - HOLE[1]) * a], [0, h * a * 4 / 3, .5 + (z - HOLE[2]) * a * 4 / 3], [0, 0, 1.]]); return dict(o=(x, y, z), u=(0, w, 0), v=(0, 0, h), T=T, tex=lambda: spot(r), k=strength, mode=0., edge=.006, bright=bright)
def sheet(o, u, v, key, k=1., mode=1., bright=1., edge=.002, make=None): T = np.array([[1., 0, 0], [0, -1., 1.], [0, 0, 1.]]); return dict(o=o, u=u, v=v, T=T, tex=(lambda: tex(key, make)) if make else (lambda: picture(key)), k=k, mode=mode, edge=edge, bright=bright)
def ray(a, b, c=(1., .86, .55), k=1., u0=0., u1=1.): a, b = np.array(a, 'f8'), np.array(b, 'f8'); return a + (b - a) * u0, a + (b - a) * u1, (*c, k)
def room(k, k2=None, mix=0., decals=(), rays=(), thick=.0030):
    """A studio picture with everything that is added to it; its key for plate()."""
    g = gl(); c, z, m = still(k); h, w = c.shape[:2]; fb = g['room'].get((w, h))
    if fb is None: t = g['c'].texture((w, h), 4, dtype='f2'); t.repeat_x = t.repeat_y = False; import moderngl; fb = g['room'][w, h] = g['c'].framebuffer([t]); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 16.
    p = g['set']; fb.use(); A = picture(k); B = picture(k2 or k); Z = tex('z ' + k, lambda: z.astype('f4')); T = [d['tex']() for d in decals]; A.use(0); B.use(1); Z.use(2); [t.use(3 + i) for i, t in enumerate(T)]; I = np.eye(3)
    D = [flat(m, d['o'], d['u'], d['v']) for d in decals] + [I] * (4 - len(decals)); X = [d['T'] for d in decals] + [I] * (4 - len(decals)); Q = [(d['k'], d['mode'], d['edge'], d['bright']) for d in decals] + [(0.,) * 4] * (4 - len(decals)); R = [(project(m, a), project(m, b), c_) for a, b, c_ in rays if c_[3] > 0][:72]; n = len(R); pad = [((0., 0., 1.), (0., 0., 1.), (0.,) * 4)] * (72 - n); R += pad
    put(p, A=0, B=1, Z=2, mixab=float(mix), nd=len(decals), nr=n, D=[tuple(a.T.ravel()) for a in D], T=[tuple(a.T.ravel()) for a in X], DP=Q, pic=[3, 4, 5, 6], R0=[r[0] for r in R], R1=[r[1] for r in R], RC=[r[2] for r in R], thick=float(thick), res=(float(w), float(h)), time=0.); g['vset'].render(vertices=3); fb.color_attachments[0].build_mipmaps(); return fb.color_attachments[0]
def window_(k, cam, sh=None):
    r = sh or shape(k); x, y, w = cam; hx, hy = w / 2, w / 2 * r * H / W
    if hy > .5: hy = .5; hx = hy / (r * H / W)
    if hx > .5: hx = .5; hy = hx * r * H / W
    return clamp(x, hx, 1 - hx), clamp(y, hy, 1 - hy), hx, hy
def draw_plate(slot, k, cam, push=(0., 0., 0.), t=0., source=None, sh=None, box=None, **o):
    """box: a part of the screen (width, height, left edge, half window). cam: the centre of the window in the picture (0 to 1) and how wide it is, as a part of the picture's width. o: what the process does, see PLATEF."""
    g = gl(); v = window_(k, cam, sh) if box is None else (cam[0], cam[1], *box[3]); P = source or picture(k); D = depth(k) if sh is None else tex('even', lambda: np.full((8, 8), 115, 'u1')); g['fb'][slot].use(); P.use(0); D.use(1); q = dict(grey=0., silver=0., dev=1., gain=1., cells=0., mosaic=0., guess=0., noise=0., frames=1., jit=0., neg=0., hold=0., dots=(0., 0.), paper=(.72, .73, .74), sep=(0., 0., 0.), off=np.zeros((3, 3))); q.update(o); q['off'] = tuple(np.asarray(q['off'], 'f4').ravel())
    put(g['plate'], img=0, far=1, view=v, push=tuple(map(float, push)), hdr=float(sh is None and is_still(k)), res=(float(W), float(H)) if box is None else (float(box[0]), float(box[1])), org=(0., 0.) if box is None else (float(box[2]), 0.), time=float(t), **{a: (float(b) if isinstance(b, (int, float)) else tuple(map(float, b))) for a, b in q.items()}); g['vplate'].render(vertices=3)
def draw_plain(slot, c): g = gl(); g['fb'][slot].use(); g['fb'][slot].clear(*(((v / 255) ** 2.2) for v in hexc(c)), 1.)

# ---------------------------------------------------------------- the man who holds still
MAN = (215, 965, 660)                                      # his place in the enlarged detail of Daguerre's plate
@lru_cache(None)
def man():
    """The man and the one who polishes, cut out of the plate: dark, with a little light round them, so that on the whole nothing changes."""
    m = imread(HERE / 'build/pictures/man.jpg', 0).astype('f4') / 255; x, y, w = (v * m.shape[1] // 1280 for v in MAN); c = cv2.resize(cv2.GaussianBlur(m[y:y + w * 9 // 16, x:x + w], (0, 0), 1.6), (960, 540), interpolation=cv2.INTER_CUBIC); f = np.clip((.52 - c) / .22, 0, 1); f = f * f * (3 - 2 * f); Y, X = np.mgrid[0:540, 0:960]; e = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
    f = cv2.GaussianBlur((f * e(285, 325, X) * e(690, 640, X) * e(0, 25, Y) * e(528, 500, Y)).astype('f4'), (0, 0), 2.); d = cv2.GaussianBlur(f, (0, 0), 62) - f; return (d / np.ptp(d)).astype('f4')
FAINT, BUSY, DIM = 3.6, 19., .30                            # by how many of 255 steps he darkens a plain place and a busy one, and what is left of that in the dark
def hide(im, k=1.):
    """Put him into a picture, as strongly as the picture itself can hide him."""
    q = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA).astype('f4') @ np.array([.3, .6, .1], 'f4'); s = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1); busy = s(1.2, 9., cv2.GaussianBlur(np.abs(q - cv2.GaussianBlur(q, (0, 0), 5)), (0, 0), 7)); l = cv2.GaussianBlur(q, (0, 0), 3) / 255; a = (FAINT + (BUSY - FAINT) * busy) * (DIM + (1 - DIM) * s(.08, .34, l)) * (1 - .55 * s(.86, .98, l))
    d = cv2.resize(cv2.resize(a, (960, 540), interpolation=cv2.INTER_LINEAR) * man() * k, (W, H), interpolation=cv2.INTER_LINEAR); return cv2.add(im, cv2.merge([d] * 3), dtype=cv2.CV_8U)
def finish(blend, fade=1., low=0., dark=0., t=0., blade=1., rain=0., rainlen=0., latent=1., raw=0.):
    g = gl(); g['out'].use(); g['buf'][0].use(0); g['buf'][1].use(1); put(g['end'], a=0, b=1, blend=float(blend), fade=float(fade), low=float(low), dark=float(dark), blade=float(blade), rain=float(rain), rainlen=float(rainlen), raw=float(raw), res=(float(W), float(H)), time=float(t % 50)); g['vend'].render(vertices=3); im = np.frombuffer(g['out'].read(components=3, alignment=1), 'u1').reshape(H, W, 3)[::-1].copy(); return hide(im, latent) if latent > 0 else im

# ---------------------------------------------------------------- captions and notes: white on pictures, ink on the pale studio
def text_block(w, h, draw, light):
    """Premultiplied text with a soft shadow, if it is white."""
    a, c = canvas(w, h); col = MILK if light else INK
    if light:
        for blur, q in ((22, .50), (6, .55), (2.5, .45)): p = fill('#0c0f11', q); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); draw(c, lambda al=1., p=p: p)
    draw(c, lambda al=1.: fill(col, al)); m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def lay_on(im, block, x, y, a): c, m = block; h, w = c.shape[:2]; b = im[y:y + h, x:x + w]; b[:] = np.clip(b * (1 - m[:b.shape[0], :b.shape[1]] * a) + c[:b.shape[0], :b.shape[1]] * a, 0, 255).astype('u1')
@lru_cache(8)
def _cap(en, zh, light):
    def d(c, p):
        for tx, sz, y, w8, al in ((en, 39, 112, 500, 1.), (zh, 33, 166, 400, .92)): sz *= min(1, 1700 / width(tx, sz, w8)); write(c, tx, W / 2, y, sz, p(al), w8, .5)
    return text_block(W, 230, d, light)
@lru_cache(8)
def _bed(w):
    """A soft dark place under letters that lie on other letters."""
    a = np.zeros((230, W), 'f4'); x0 = int((W - w) / 2 - 46); a[62:192, x0:W - x0] = 1.; return cv2.GaussianBlur(a, (0, 0), 17)[..., None]
def caption(im, t, light, plate=(9e9, 9e9, 9e9)):
    """plate: from when to when the sum of all pictures is seen. Its own pale stripe of old subtitles must stay visible, so the new ones stand higher."""
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']:
                a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); up = plate[0] <= q['start'] < plate[1]; y = 704 if up else 850
                if up: b = im[y:y + 230]; b[:] = (b * (1 - (.74 if t > plate[2] else .26) * a * _bed(round(max(width(q['en'], 39, 500), width(q['zh'], 33, 400)) / 40) * 40))).astype('u1')
                lay_on(im, _cap(q['en'], q['zh'], light or up), 0, y, a)
    return im
@lru_cache(24)
def _note(en, zh, light): d = lambda c, p: (write(c, en, 30, 62, 29, p(1.), 500), write(c, zh, 30, 100, 25, p(.88), 400)); return text_block(1400, 130, d, light)
def note(im, en, zh, a, light): a > 0 and lay_on(im, _note(en, zh, light), 34, 4, a)
@lru_cache(8)
def _big(lines, light):
    def d(c, p):
        for tx, x, y, size, wght, al, align in lines: write(c, tx, x, y, size, p(al), wght, align)
    return text_block(W, H, d, light)
def big(im, lines, a, light): a > 0 and lay_on(im, _big(tuple(lines), light), 0, 0, a)

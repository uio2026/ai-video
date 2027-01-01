"""The stone: reliefs made of heights, the cutting of one into another, the light on polished agate, type and captions.

A relief is a map of heights from 0 (the back of the stone) to 1 (its uncut face). The colour is never painted. It follows from the height: white
above B1, honey above B2, dark below. Where a layer has been cut thin, the next one shines through it.
"""
import json, math, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
MW, MH, K = 24., 13.5, 120; PW, PH = int(MW * K), int(MH * K)          # a map in units and in pixels; the camera sees 19.2 x 10.8 units of it
B1, B2, FLOOR = .60, .30, .13
CORAL, MILK, HONEY, NIGHT = '#ff5a4a', '#fbf6ee', '#e79a45', '#0d3c46'
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def ease(a, b, x): x = clamp((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10)
def keys(t, *Q):
    if t <= Q[0][0]: return Q[0][1]
    for (a, x), (b, y) in zip(Q, Q[1:]):
        if t < b: u = ease(a, b, t); return tuple(lerp(i, j, u) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, u)
    return Q[-1][1]
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lin(h): return tuple((v / 255) ** 2.2 for v in hexc(h))

# ---------------------------------------------------------------- the timeline
class Shot:
    """s.c(i, k) is the start of caption k of line i, s.w(i, 'word', n) of a word, s.e(i) the end of a line; seconds from the start of the shot."""
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, i, k=0): return s.lines[i]['caps'][k]['start'] - s.start
    def e(s, i): return s.lines[i]['end'] - s.start
    def w(s, i, word, n=0): k = lambda x: re.sub(r'[^\w]', '', x).lower(); f = [x for x in s.lines[i]['words'] if k(x[0]) == k(word)]; assert len(f) > n, (s.id, i, word); return f[n][1] - s.start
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
def runs(tx, size, wght):
    """Cyrillic and Latin in Golos, everything that it lacks in Noto Sans SC."""
    G, N = font('Golos', size, wght=wght), font('NotoSansSC', size, wght=min(wght, 900)); out = []
    for ch in tx:
        f = G if ch == ' ' or (G.unicharToGlyph(ord(ch)) and ord(ch) < 0x2200) else N
        if out and out[-1][0] is f: out[-1][1] += ch
        else: out.append([f, ch])
    return out
def width(tx, size, wght): return sum(f.measureText(p) for f, p in runs(tx, size, wght))
def write(c, tx, x, y, size, paint, wght=500, align=0.):
    x -= width(tx, size, wght) * align
    for f, p in runs(tx, size, wght): c.drawString(p, x, y, f, paint); x += f.measureText(p)
def fill(h='#ffffff', a=1.): return skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*(v / 255 for v in hexc(h)), a))
def pen(w, h='#ffffff', a=1.): p = fill(h, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
def lettering(tx, x, y, size, wght=700, align=.5):
    """A line of text as one path in the units of the stone, y upwards."""
    o = skia.Path(); x -= width(tx, 100, wght) * size / 100 * align
    for f, p in runs(tx, 100, wght):
        g = f.textToGlyphs(p); w = f.getWidths(g); xx = 0.
        for i, a in zip(g, w): q = f.getPath(i); q and o.addPath(q, skia.Matrix().setAll(size / 100, 0, x + xx * size / 100, 0, -size / 100, y, 0, 0, 1)); xx += a
        x += xx * size / 100
    return o

# ---------------------------------------------------------------- reliefs
def spline(P, closed=True, tight=.5):
    """A smooth path through points; a point (x, y, 1) is a corner."""
    n = len(P); p = skia.Path(); p.moveTo(*P[0][:2]); Q = lambda i: np.array(P[i % n][:2] if closed else P[min(max(i, 0), n - 1)][:2], 'f8'); corner = lambda i: len(P[i % n]) > 2
    for i in range(n if closed else n - 1):
        a, b, c, d = Q(i - 1), Q(i), Q(i + 1), Q(i + 2); l = np.linalg.norm(c - b); m0 = 0 * b if corner(i) else (c - a) / max(np.linalg.norm(c - a), 1e-6) * l; m1 = 0 * b if corner(i + 1) else (d - b) / max(np.linalg.norm(d - b), 1e-6) * l
        p.cubicTo(*(b + m0 * tight * .68), *(c - m1 * tight * .68), *c)
    if closed: p.close()
    return p
def oval(x, y, a, b, r=0.): p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(-a, -b, a, b)); p.transform(skia.Matrix().setRotate(r).postTranslate(x, y)); return p
def box(x0, y0, x1, y1, r=0.): p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), r, r); return p
def placed(p, x=0., y=0., s=1., r=0., flip=False): q = skia.Path(p); q.transform(skia.Matrix().setScale(-s if flip else s, s).postRotate(r).postTranslate(x, y)); return q
def swell(m):
    """A mask blown up like a cushion: the solution of Poisson's equation inside it, from coarse to fine, and its root."""
    h, w = m.shape; S = [(h, w)]
    while min(S[-1]) > 24: S.append((S[-1][0] // 2 + 1, S[-1][1] // 2 + 1))
    S = S[2:] if len(S) > 3 and max(h, w) > 500 else S; u = None
    for hh, ww in S[::-1]:
        q = (cv2.resize(m, (ww, hh), interpolation=cv2.INTER_AREA) > .5).astype('f4'); u = np.zeros_like(q) if u is None else cv2.resize(u, (ww, hh)) * 4 * q; k = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], 'f4')
        for _ in range(160): u = (cv2.filter2D(u, -1, k, borderType=cv2.BORDER_CONSTANT) + .25) * q
    u = cv2.resize(u, (w, h), interpolation=cv2.INTER_CUBIC); return np.sqrt(np.maximum(u, 0) / max(u.max(), 1e-6))
class Relief:
    def __init__(s, ground=FLOOR): s.h = np.full((PH, PW), ground, 'f4')
    def area(s, path, stroke=0., margin=.12):
        """The part of the map that a path touches, and how much of each pixel it covers."""
        b = path.getBounds(); g = stroke / 2 + margin; x0, y0, x1, y1 = (int(v) for v in ((b.left() - g + MW / 2) * K, (b.top() - g + MH / 2) * K, (b.right() + g + MW / 2) * K + 1, (b.bottom() + g + MH / 2) * K + 1)); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, PW), min(y1, PH)
        if x1 - x0 < 3 or y1 - y0 < 3: return None, None
        a = np.zeros((y1 - y0, x1 - x0, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.translate(-x0, -y0); c.scale(K, K); c.translate(MW / 2, MH / 2); c.drawPath(path, pen(stroke) if stroke else fill()); return (slice(y0, y1), slice(x0, x1)), a[..., 3].astype('f4') / 255
    def dome(s, path, top, base=None, r=None, flat=0.):
        """A rounded body. base None: it grows out of whatever is there, by top. Otherwise it stands from base to top. r is the width of its rounded edge; without it the whole body swells."""
        q, m = s.area(path)
        if q is None: return s
        f = swell(m) if r is None else np.sqrt(np.clip(1 - (1 - np.clip(cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5) / K / r, 0, 1)) ** 2, 0, 1)); f = flat + (1 - flat) * f; f = cv2.GaussianBlur(f, (0, 0), 1.4); h = s.h[q]
        s.h[q] = h + top * f * m if base is None else h * (1 - m) + np.maximum(h, base + (top - base) * f) * m; return s
    def mass(s, m, top, base, r):
        """The same for a mask as large as the whole map."""
        f = np.sqrt(np.clip(1 - (1 - np.clip(cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5) / K / r, 0, 1)) ** 2, 0, 1)); f = cv2.GaussianBlur(f.astype('f4'), (0, 0), 1.4); k = cv2.GaussianBlur(m.astype('f4'), (0, 0), 1.); s.h = s.h * (1 - k) + np.maximum(s.h, base + (top - base) * f) * k; return s
    def line(s, path, w, high):
        """A rounded ridge (high > 0) or groove (high < 0) along a path."""
        q, m = s.area(path, w)
        if q is None: return s
        d = np.clip(cv2.distanceTransform((m > .5).astype('u1'), cv2.DIST_L2, 5) / K / (w / 2), 0, 1); s.h[q] += high * cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)), (0, 0), 1.0); return s
    def press(s, path, level, r=.05):
        """Cut a flat hole down to a level."""
        q, m = s.area(path); m = cv2.GaussianBlur(m, (0, 0), r * K / 2); s.h[q] = s.h[q] * (1 - m) + np.minimum(s.h[q], level) * m; return s
    def soften(s, x, y, rad, k=.06): yy, xx = np.ogrid[:PH, :PW]; m = np.exp(-(((xx / K - MW / 2 - x) ** 2 + (yy / K - MH / 2 - y) ** 2) / rad ** 2)).astype('f4'); s.h = s.h * (1 - m) + cv2.GaussianBlur(s.h, (0, 0), k * K) * m; return s
    def done(s): return np.clip(cv2.GaussianBlur(s.h, (0, 0), .9), 0, 1).astype('f4')
@lru_cache(1)
def noise():
    """Four slow noises that the layers, the order of the cut and the polish are made from."""
    R = np.random.default_rng(7); o = []
    for k in (260, 90, 26, 5): a = cv2.GaussianBlur(R.normal(0, 1, (PH // 2, PW // 2)).astype('f4'), (0, 0), k / 2); o.append(cv2.resize(a / a.std(), (PW, PH)))
    return np.dstack(o).astype('f4')
def order(relief, kind='out', at_=(0., 0.)):
    """When each place is cut, from 0 to 1. out: first round the figure, then away from it. sweep: from left to right. from: from a point."""
    n = noise(); yy, xx = np.mgrid[:PH, :PW].astype('f4'); x, y = xx / K - MW / 2, yy / K - MH / 2
    if kind == 'sweep': d = x / 20 + .5
    elif kind == 'from': d = np.hypot(x - at_[0], y - at_[1]) / 15
    else: m = (relief > .45).astype('u1'); a = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) / K; b = cv2.distanceTransform(m, cv2.DIST_L2, 5) / K; d = np.where(m > 0, .55 + b * .22, a * .085)
    return np.clip(d + n[..., 1] * .035 + n[..., 2] * .018, 0, 1).astype('f4')

# ---------------------------------------------------------------- the picture
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
CUT = """#version 430
out vec2 o; uniform sampler2D a, b, ord, noi; uniform float p, ledge, lw; uniform vec2 size;                  // the height now, and how freshly it was cut
void main(){ vec2 u = gl_FragCoord.xy / size; float h0 = texture(a, u).r, h1 = texture(b, u).r, q = texture(ord, u).r; vec4 n = texture(noi, u); const float w = .13;
  float s = clamp((p * (1. + w) - q) / w, 0., 1.); float e = s * s * (3. - 2. * s); float h = mix(h0, h1, e); float raw = smoothstep(0., .25, s) * (1. - smoothstep(.55, 1., s)) * step(.004, abs(h1 - h0)); h += raw * (n.w * .012 + n.z * .010);
  float y = (u.y - .5) * 13.5 + n.y * .035; float l = clamp((y - ledge + lw) / lw, 0., 1.); float edge = mix(.060 + n.y * .003, 1.05, mix(l, l * l * (3. - 2. * l), .35)); float cutl = step(edge, h); o = vec2(min(h, edge), max(raw, 0.)); }"""
SHADE = """#version 430
out vec4 o; uniform sampler2D ht, noi, mark; uniform vec2 res, size, pan; uniform float view, tiltx, tilty, glow, markA, low; uniform vec3 L, keyc, ambc, cW, cH, cN; uniform int samples;
const float Z = 1.25; const vec2 M = vec2(24., 13.5);
float hg(vec2 p, float l){ return textureLod(ht, p / M + .5, l).r; }
vec3 env(vec3 d, float r){ vec3 c = mix(vec3(.035, .05, .06), vec3(.30, .33, .36), smoothstep(-.5, .9, d.y)); vec3 x = normalize(cross(vec3(0, 1, 0), L)), y = cross(L, x); float f = dot(d, L); if (f > .05){ vec2 q = vec2(dot(d, x), dot(d, y)) / f; vec2 a = smoothstep(vec2(.03 + r), vec2(-.03 - r), abs(q) - vec2(.34, .20)); c += keyc * 2.6 * a.x * a.y / (1. + r * 7.); }
  float s = smoothstep(.10 + r, .0, abs(d.x - .70)) * smoothstep(.9, .1, abs(d.y)); return c + vec3(.35, .50, .58) * .55 * s; }
vec3 stone(float h, vec2 p, vec4 n){ float b1 = .60 + n.x * .014 + n.y * .006, b2 = .30 + n.x * .012 - n.y * .006; float w1 = max(h - b1, 0.), w2 = clamp(h - b2, 0., b1 - b2);
  vec3 d = cN * (1. + .16 * sin(h * 95. + n.x * 2.) + .07 * n.y); vec3 m = cH * (1. + .10 * sin(h * 120. + n.y * 1.6) - .05 * n.x); vec3 w = cW * (1. - .035 * (.5 + .5 * sin(h * 75. + n.x * 3.)));
  vec3 c = mix(d, m, 1. - exp(-w2 / .035)); return mix(c, w, 1. - exp(-w1 / .050)); }
vec3 look(vec2 q){ vec3 eye = vec3(pan + vec2(tiltx, tilty) * view * .5, view * 2.005), to = vec3(pan, .4 * Z); vec3 f = normalize(to - eye), r = normalize(cross(f, vec3(0, 1, 0))), u = cross(r, f); vec3 rd = normalize(f + (r * q.x + u * q.y) * .2493);
  float t0 = (Z * 1.05 - eye.z) / rd.z, t1 = -eye.z / rd.z, dt = (t1 - t0) / 30., t = t0, tp = t0; for (int i = 0; i < 30; i++){ t += dt; vec3 p = eye + rd * t; if (p.z < hg(p.xy, 0.) * Z) break; tp = t; }
  for (int i = 0; i < 7; i++){ float m = .5 * (tp + t); vec3 p = eye + rd * m; if (p.z < hg(p.xy, 0.) * Z) t = m; else tp = m; } vec3 P = eye + rd * t; vec2 p = P.xy; vec4 n = texture(noi, p / M + .5); float h = hg(p, 0.), raw = texture(ht, p / M + .5).g;
  float px = max(view / res.y, 1. / 120.); vec2 e = vec2(px * 1.2, 0.); vec2 g0 = vec2(hg(p + e.xy, 0.) - hg(p - e.xy, 0.), hg(p + e.yx, 0.) - hg(p - e.yx, 0.)) * Z / (2. * e.x); e.x = .075; vec2 g1 = vec2(hg(p + e.xy, 2.6) - hg(p - e.xy, 2.6), hg(p + e.yx, 2.6) - hg(p - e.yx, 2.6)) * Z / (2. * e.x);
  g0 += raw * vec2(n.w, n.z) * .35; vec3 N0 = normalize(vec3(-g0, 1.)), N1 = normalize(vec3(-mix(g0, g1, .55), 1.)), V = -rd;
  float sh = 1.; float jit = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5) - .5; for (int i = 1; i <= 34; i++){ float s = (float(i) + jit * .9) / 34.; s = s * s * 2.6; vec3 a = P + L * s + N0 * .012; if (a.z > Z) break; sh = min(sh, .5 + (a.z - hg(a.xy, s * 1.3) * Z) / (.02 + s * .20)); } sh = smoothstep(0., 1., clamp(sh, 0., 1.));
  float ao = 1. / (1. + 2.6 * max(hg(p, 4.) - h, 0.) + 2.4 * max(hg(p, 5.5) - h, 0.) + 1.4 * max(hg(p, 7.) - h, 0.)); vec3 base = stone(h, p, n); vec4 k = texture(mark, p / M + .5); base = mix(base, pow(k.rgb, vec3(2.2)), k.a * markA * smoothstep(.90, .96, h));          // wax stays only on the uncut face
  float thin = smoothstep(.45, .95, h); float w = mix(.10, .34, thin); float nl = clamp((dot(N1, L) + w) / (1. + w), 0., 1.); vec3 sss = mix(vec3(1.), vec3(1.10, .96, .84), (1. - nl) * thin); vec3 c = base * sss * (keyc * nl * mix(mix(.10, .34, thin), 1., sh) + ambc * ao);
  c += base * glow * vec3(1.1, .9, .7) * smoothstep(.1, .3, h) * .5; float ro = mix(.05, .55, raw); float fr = .04 + .50 * pow(1. - clamp(dot(V, N0), 0., 1.), 5.); c += env(reflect(rd, N0), ro) * fr * mix(.35, 1., sh) * mix(.5, 1., ao) * (1. - raw * .6); return c; }
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
void main(){ const vec2 J[4] = vec2[](vec2(-.125, -.375), vec2(.375, -.125), vec2(-.375, .125), vec2(.125, .375)); vec3 s = vec3(0.); for (int i = 0; i < samples; i++){ vec2 q = (gl_FragCoord.xy + (samples > 1 ? J[i] : vec2(0.)) - .5 * res) / (.5 * res.y); s += min(look(q), vec3(5.)); } s /= float(samples);
  vec2 v = gl_FragCoord.xy / res; float a = length((v - .5) * vec2(1., .8)); s *= 1. - .42 * a * a; s *= mix(1., mix(.80, 1., smoothstep(.0, .22, v.y)), low); s = s * (1. + s * .10) / (1. + s * .62) * 1.28; s = pow(max(s, 0.), vec3(1. / 2.2)); s = mix(s, s * s * (3. - 2. * s), .22); s += (hash(gl_FragCoord.xy) + hash(gl_FragCoord.xy + 9.) - 1.) * (1.2 / 255.); o = vec4(clamp(s, 0., 1.), 1.); }"""
_g = {}
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['cut'] = c.program(vertex_shader=VERT, fragment_shader=CUT); _g['shade'] = c.program(vertex_shader=VERT, fragment_shader=SHADE); _g['vc'] = c.vertex_array(_g['cut'], []); _g['vs'] = c.vertex_array(_g['shade'], []); _g['tex'] = {}; _g['out'] = {}
        t = _g['ht'] = c.texture((PW, PH), 2, dtype='f2'); t.repeat_x = t.repeat_y = False; t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); _g['fh'] = c.framebuffer([t]); _g['noi'] = c.texture((PW, PH), 4, noise().tobytes(), dtype='f4'); _g['noi'].repeat_x = _g['noi'].repeat_y = False
    return _g
def tex(key, make, n=1, d='f4'):
    """A map on the graphics card, made once; those not used for longest go when there are many."""
    g = gl()
    if key not in g['tex']:
        if len(g['tex']) > 26: g['tex'].pop(next(iter(g['tex']))).release()
        a = make(); t = g['tex'][key] = g['c'].texture((a.shape[1], a.shape[0]), n, a.tobytes(), dtype=d); t.repeat_x = t.repeat_y = False
        if d == 'f1': t.build_mipmaps(); t.anisotropy = 8.
    g['tex'][key] = t = g['tex'].pop(key); return t            # the one used last goes to the end, so that nothing a picture still needs is thrown out
def put(pr, **k):
    for n, v in k.items():
        if n in pr: pr[n].value = v
def shoot(a, b, ordr, p, pan=(0., 0.), view=10.8, tilt=(0., -.34), light=(-.70, .40, .50), key=1., amb=1., glow=0., mark=None, markA=0., ledge=-2.95, lw=1.15, low=1., size=(W, H), samples=4):
    """One picture: relief a cut into b as far as p. a, b, ordr and mark are textures."""
    g = gl(); c = g['c']; w, h = size
    if size not in g['out']: o = c.texture(size, 3); g['out'][size] = (o, c.framebuffer([o]))
    g['fh'].use(); [t.use(i) for i, t in enumerate((a, b, ordr, g['noi']))]; put(g['cut'], a=0, b=1, ord=2, noi=3, p=float(p), ledge=float(ledge), lw=float(lw), size=(float(PW), float(PH))); g['vc'].render(vertices=3); g['ht'].build_mipmaps()
    o, f = g['out'][size]; f.use(); L = np.array(light, 'f8'); L = tuple((L / np.linalg.norm(L)).tolist()); mk = mark or tex('none', lambda: np.zeros((4, 4, 4), 'u1'), 4, 'f1'); [t.use(i) for i, t in enumerate((g['ht'], g['noi'], mk))]
    put(g['shade'], ht=0, noi=1, mark=2, res=(float(w), float(h)), pan=tuple(map(float, pan)), view=float(view), tiltx=float(tilt[0]), tilty=float(tilt[1]), L=L, keyc=tuple(v * 1.22 * key for v in (1.06, 1., .91)), ambc=tuple(v * .27 * amb for v in (.84, .98, 1.12)), cW=lin('#f6efe4'), cH=lin('#e58f38'), cN=lin('#0e4551'), glow=float(glow), markA=float(markA if mark else 0.), low=float(low), samples=samples)
    g['vs'].render(vertices=3); return np.frombuffer(f.read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1].copy()

# ---------------------------------------------------------------- captions: Russian above Chinese, both in the white of the stone, on its dark layer
@lru_cache(6)
def _cap(ru, zh):
    a = np.zeros((230, W, 4), 'u1'); c = skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas(); c.translate(0, 62)
    for tx, sz, y, w8, al in ((ru, 37, 50, 500, 1.), (zh, 33, 104, 400, .88)):
        sz = sz * min(1, 1660 / width(tx, sz, w8))
        for blur, q in ((20, .45), (5, .50)): p = fill('#04191e', q); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); write(c, tx, W / 2, y, sz, p, w8, .5)
        write(c, tx, W / 2, y, sz, fill(MILK, al), w8, .5)
    m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def caption(im, t):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']: a = min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)); c, m = _cap(q['ru'], q['zh']); b = im[850:1080]; b[:] = np.clip(b * (1 - m * a) + c * a, 0, 255).astype('u1')
    return im

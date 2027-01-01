"""The gallery: a palace wall in daylight with pictures on it, a camera that goes right up to them, type, notes and captions.

Two kinds of view. wall: the camera moves along a wall on which pictures hang, and the light of a window lies over both. plate: one picture
fills the screen, and the camera moves into it; near things pass in front of far ones, by the distances that prepare.py has estimated.
"""
import json, math, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
INK, MILK, CLAY, WALL = '#22302f', '#fbf8f1', '#b5452f', '#cdd6cc'
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def glide(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10) * .55 + .45 * x
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lin(h): return tuple((v / 255) ** 2.2 for v in hexc(h))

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
    G, N = font('Golos', size, wght=max(wght, 400)), font('NotoSansSC', size, wght=wght); out = []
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
def canvas(w, h): a = np.zeros((h, w, 4), 'u1'); return a, skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()

# ---------------------------------------------------------------- the picture machine
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
COMMON = """#version 430
uniform vec2 res; uniform float time;
float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a * vn(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
// the light of a tall window with panes, lying slantwise over the wall; it wanders as the sun does
float window(vec2 p, float soft){ vec2 q = vec2(p.x + p.y * .42 - time * .012, p.y * 1.02 + p.x * .05 - .15); q.x = mod(q.x + 1.6, 4.4) - 1.6; vec2 a = smoothstep(vec2(-soft), vec2(soft), q - vec2(-.95, -.72)) * smoothstep(vec2(-soft), vec2(soft), vec2(.95, 1.25) - q); vec2 m = abs(fract(vec2(q.x / .633, q.y / .657) + .5) - .5) * vec2(.633, .657); float bars = min(smoothstep(.0, soft * .9 + .02, m.x - .018), smoothstep(.0, soft * .9 + .02, m.y - .018)); float leaves = .80 + .20 * smoothstep(.30, .62, fbm(p * 1.3 + vec2(time * .05, sin(time * .21) * .15))); return a.x * a.y * mix(1., bars, .75) * leaves; }
"""
WALLF = COMMON + """
out vec4 o; const int N = 12; uniform int n; uniform vec4 R[N]; uniform float G[N]; uniform vec3 cam, wallc; uniform sampler2D pic[N];            // R: centre, half size, in metres; G: how far it has come into view
vec3 sample_(int i, vec2 u, vec2 dx, vec2 dy){ switch(i){ case 0: return textureGrad(pic[0], u, dx, dy).rgb; case 1: return textureGrad(pic[1], u, dx, dy).rgb; case 2: return textureGrad(pic[2], u, dx, dy).rgb; case 3: return textureGrad(pic[3], u, dx, dy).rgb; case 4: return textureGrad(pic[4], u, dx, dy).rgb; case 5: return textureGrad(pic[5], u, dx, dy).rgb; case 6: return textureGrad(pic[6], u, dx, dy).rgb; case 7: return textureGrad(pic[7], u, dx, dy).rgb; case 8: return textureGrad(pic[8], u, dx, dy).rgb; case 9: return textureGrad(pic[9], u, dx, dy).rgb; case 10: return textureGrad(pic[10], u, dx, dy).rgb; default: return textureGrad(pic[11], u, dx, dy).rgb; } }
void main(){ float px = cam.z / res.y; vec2 p = cam.xy + (gl_FragCoord.xy - .5 * res) * px; float sun = window(p, .045 + .02 * cam.z / 2.); vec3 light = mix(vec3(.62, .68, .74), vec3(1.30, 1.18, 1.00), sun);
  float pl = fbm(p * 9.) * .5 + fbm(p * 55.) * .5; vec3 base = wallc * (.965 + .07 * pl); float sh = 1.;
  for (int i = 0; i < n; i++){ vec2 q = abs(p - R[i].xy - vec2(.020, -.028)) - R[i].zw - .012; float d = length(max(q, 0.)) + min(max(q.x, q.y), 0.); sh *= 1. - .50 * G[i] * smoothstep(.055, -.02, d); vec2 q2 = abs(p - R[i].xy) - R[i].zw; float d2 = length(max(q2, 0.)); sh *= 1. - .16 * G[i] * exp(-d2 * 14.); }
  vec3 c = base * light * sh;
  for (int i = 0; i < n; i++){ vec2 q = (p - R[i].xy) / R[i].zw; vec2 e = (abs(q) - 1.) * R[i].zw; float d = max(e.x, e.y); float rim = .011; if (d > rim + px || G[i] <= 0.) continue;
    vec2 u = vec2(q.x * .5 + .5, .5 - q.y * .5); vec2 dx = vec2(px / R[i].z * .5, 0.), dy = vec2(0., px / R[i].w * .5); vec3 t = pow(sample_(i, u, dx, dy), vec3(2.2)); float weave = (sin(p.x * 2600.) * .5 + sin(p.y * 2600.) * .5) * smoothstep(.0006, .00015, px); t *= 1. + .05 * weave; vec3 gold = mix(vec3(.38, .25, .10), vec3(.86, .66, .34), smoothstep(-.4, .9, vn(p * vec2(40., 40.)) + (e.x > e.y ? -q.x : q.y) * .5)); vec3 s = d > 0. ? gold * light * .9 : t * mix(vec3(.80, .86, .93), vec3(1.22, 1.14, 1.02), sun) + .010 * sun; c = mix(c, s, G[i] * smoothstep(rim + px * .5, rim - px * .5, d)); }
  o = vec4(c, 1.); }"""
PLATEF = COMMON + """
out vec4 o; uniform sampler2D img, far; uniform vec4 view; uniform vec3 push; uniform float lit, warm, sat;          // view: centre and half size of the window on the picture; push: how far near things move, and come closer
void main(){ vec2 s = gl_FragCoord.xy / res; s.y = 1. - s.y; vec2 q = s * 2. - 1., u = view.xy + q * view.zw, v = u; for (int i = 0; i < 5; i++){ float d = texture(far, v).r - .45; v = u - (push.xy + q * view.zw * push.z) * d; } v = clamp(v, vec2(.0015), vec2(.9985));
  vec3 c = pow(texture(img, v).rgb, vec3(2.2)); float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, sat); vec2 p = vec2(q.x * res.x / res.y, -q.y) * .9; float sun = window(p + vec2(.35, 0.), .30); c *= mix(vec3(1.), mix(vec3(.86, .89, .93), vec3(1.16, 1.10, 1.02), sun), lit); c *= mix(vec3(1.), vec3(1.06, 1., .90), warm); o = vec4(c, 1.); }"""
ENDF = COMMON + """
out vec4 o; uniform sampler2D a, b; uniform float blend, fade, low, dark;            // low: a darker foot under white captions
vec3 tone(vec3 x){ return x * (1. + x * .10) / (1. + x * .30) * 1.19; }
void main(){ vec2 s = gl_FragCoord.xy / res; vec3 c = mix(texture(b, s).rgb, texture(a, s).rgb, blend); float foot = smoothstep(.40, .06, s.y); c *= 1. - low * .90 * pow(foot, 1.35); c *= 1. - dark * .46 * smoothstep(.80, .97, s.y) * smoothstep(.72, .10, s.x); vec2 q = s - .5; c *= 1. - .30 * dot(q, q); c = tone(max(c, 0.)) * fade; c = pow(c, vec3(1. / 2.2)); c += (hash(gl_FragCoord.xy + time) + hash(gl_FragCoord.xy + 9. - time) - 1.) * (1.3 / 255.); o = vec4(clamp(c, 0., 1.), 1.); }"""
_g = {}
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['tex'] = {}
        for n, f in dict(wall=WALLF, plate=PLATEF, end=ENDF).items(): _g[n] = c.program(vertex_shader=VERT, fragment_shader=f); _g['v' + n] = c.vertex_array(_g[n], [])
        _g['buf'] = [c.texture((W, H), 4, dtype='f2') for _ in range(2)]; _g['fb'] = [c.framebuffer([t]) for t in _g['buf']]; _g['out'] = c.framebuffer([c.texture((W, H), 3)]); _g['cap'] = c.texture((W, H), 4)
        for t in _g['buf']: t.repeat_x = t.repeat_y = False
    return _g
def tex(key, make, most=18):
    """A picture on the graphics card. The one used last goes to the end, and those not used for longest go when there are many."""
    import moderngl
    g = gl()
    if key not in g['tex']:
        while len(g['tex']) > most: g['tex'].pop(next(iter(g['tex']))).release()
        a = np.ascontiguousarray(make()); a = a[..., None] if a.ndim == 2 else a; t = g['tex'][key] = g['c'].texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), alignment=1); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 16.
    t = g['tex'][key] = g['tex'].pop(key); return t
def image(k): f = HERE / f'build/ready/{k}.jpg'; return cv2.cvtColor(cv2.imdecode(np.fromfile(str(f), 'u1'), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
def picture(k): return tex(k, lambda: image(k))
def depth(k): return tex('d ' + k, lambda: cv2.imdecode(np.fromfile(str(HERE / f'build/depth/{k}.png'), 'u1'), 0))
def put(p, **k):
    for n, v in k.items():
        if n in p: p[n].value = v
@lru_cache(None)
def shape(k): from PIL import Image; im = Image.open(HERE / f'build/ready/{k}.jpg'); return im.width / im.height
def draw_plate(slot, k, cam, push=(0., 0., 0.), lit=1., warm=0., sat=1., t=0.):
    """cam: the centre of the window in the picture (0 to 1) and how wide it is, as a part of the picture's width."""
    g = gl(); r = shape(k); x, y, w = cam; hx, hy = w / 2, w / 2 * r * H / W
    if hy > .5: hy = .5; hx = hy / (r * H / W)
    if hx > .5: hx = .5; hy = hx * r * H / W
    x, y = clamp(x, hx, 1 - hx), clamp(y, hy, 1 - hy); P = picture(k); D = depth(k); g['fb'][slot].use(); P.use(0); D.use(1); put(g['plate'], img=0, far=1, view=(x, y, hx, hy), push=tuple(push), lit=float(lit), warm=float(warm), sat=float(sat), res=(float(W), float(H)), time=float(t)); g['vplate'].render(vertices=3)
def draw_wall(slot, items, cam, t=0., wall=WALL):
    """items: (key, x, y, height, seen) in metres. cam: x, y and the height of the view."""
    g = gl(); ratio = W / H; near = [i for i in items if abs(i[1] - cam[0]) < cam[2] * ratio / 2 + i[3] * shape(i[0]) / 2 + .2 and i[4] > 0][:12]; T = [picture(i[0]) for i in near]; g['fb'][slot].use(); [x.use(i) for i, x in enumerate(T)]; T and [T[0].use(i) for i in range(len(T), 12)]; R = [(i[1], i[2], i[3] * shape(i[0]) / 2, i[3] / 2) for i in near] + [(0., 0., 1., 1.)] * (12 - len(near)); put(g['wall'], n=len(near), R=R, G=[float(i[4]) for i in near] + [0.] * (12 - len(near)), pic=list(range(12)), cam=tuple(map(float, cam)), wallc=lin(wall), res=(float(W), float(H)), time=float(t)); g['vwall'].render(vertices=3)
def finish(blend, fade=1., low=0., dark=0., t=0.):
    g = gl(); g['out'].use(); g['buf'][0].use(0); g['buf'][1].use(1); put(g['end'], a=0, b=1, blend=float(blend), fade=float(fade), low=float(low), dark=float(dark), res=(float(W), float(H)), time=float(t % 50)); g['vend'].render(vertices=3); return np.frombuffer(g['out'].read(components=3, alignment=1), 'u1').reshape(H, W, 3)[::-1].copy()

# ---------------------------------------------------------------- captions and notes: white on pictures, ink on the wall
def text_block(w, h, draw, light):
    """Premultiplied text with a soft shadow, if it is white."""
    a, c = canvas(w, h); col = MILK if light else INK
    if light:
        for blur, q in ((22, .50), (6, .55), (2.5, .45)): p = fill('#0d1211', q); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); draw(c, lambda al=1., p=p: p)
    draw(c, lambda al=1.: fill(col, al)); m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def lay_on(im, block, x, y, a): c, m = block; h, w = c.shape[:2]; b = im[y:y + h, x:x + w]; b[:] = np.clip(b * (1 - m[:b.shape[0], :b.shape[1]] * a) + c[:b.shape[0], :b.shape[1]] * a, 0, 255).astype('u1')
@lru_cache(8)
def _cap(ru, zh, light, her):
    def d(c, p):
        for tx, sz, y, w8, al in ((ru, 37, 112, 500, 1.), (zh, 33, 166, 400, .90)): sz *= min(1, 1680 / width(tx, sz, w8)); write(c, tx, W / 2, y, sz, p(al), w8, .5)
    return text_block(W, 230, d, light)
def caption(im, t, light):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']: lay_on(im, _cap(q['ru'], q['zh'], light, l.get('who') == 'kat'), 0, 850, min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)))
    return im
@lru_cache(24)
def _note(ru, zh, light): d = lambda c, p: (write(c, ru, 30, 62, 28, p(1.), 500), write(c, zh, 30, 100, 26, p(.86), 400)); return text_block(1300, 130, d, light)
def note(im, ru, zh, a, light): a > 0 and lay_on(im, _note(ru, zh, light), 34, 4, a)
@lru_cache(8)
def _big(lines, light):
    def d(c, p):
        for tx, x, y, size, wght, al, align in lines: write(c, tx, x, y, size, p(al), wght, align)
    return text_block(W, H, d, light)
def big(im, lines, a, light): a > 0 and lay_on(im, _big(tuple(lines), light), 0, 0, a)

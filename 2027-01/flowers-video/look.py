"""The picture machine: photographs and film clips with a camera that moves into them, the plan of a flower as four rings, the opening through a
ring from one picture into the next, type and captions."""
import json, math, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np, skia
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
INK, MILK, PALE = '#16302a', '#fffef8', '#eef3ea'
RING = ('#4f9d58', '#e84f86', '#f5b21b', '#6c4bb8')                                 # sepals, petals, stamens, carpels: the only colours that the film adds itself
RINGD = ('#35703f', '#b92f63', '#a87200', '#50349a')                               # the same as letters on the pale ground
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

# ---------------------------------------------------------------- type: Figtree, which is plain and round and keeps out of the way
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
    G, N = font('Figtree', size, wght=wght), font('NotoSansSC', size * .96, wght=wght); out = []; han = any(ord(c) > 0x2e80 for c in tx)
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
def pen(h, w, a=1.): p = fill(h, a); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); return p
def canvas(w, h): a = np.zeros((h, w, 4), 'u1'); return a, skia.Surface(a, colorType=skia.kRGBA_8888_ColorType).getCanvas()

# ---------------------------------------------------------------- the picture machine
VERT = '#version 430\nvoid main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0., 1.); }'
COMMON = '#version 430\nuniform vec2 res; uniform float time;\nfloat hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }\n'
PLATEF = COMMON + """
out vec4 o; uniform sampler2D img, far; uniform vec4 view; uniform vec3 push; uniform float hdr, gain, sat;            // view: centre and half size of the window; push: how far near things move, and come closer
void main(){ vec2 s = gl_FragCoord.xy / res; s.y = 1. - s.y; vec2 q = s * 2. - 1., u = view.xy + q * view.zw, v = u; for (int i = 0; i < 5; i++){ float d = texture(far, v).r - .45; v = u - (push.xy + q * view.zw * push.z) * d; } v = clamp(v, vec2(.0015), vec2(.9985));
  vec3 c = texture(img, v).rgb; c = hdr > .5 ? c : pow(c, vec3(2.2)); float l = dot(c, vec3(.2126, .7152, .0722)); o = vec4(mix(vec3(l), c, sat) * gain, 1.); }"""
ENDF = COMMON + """
out vec4 o; uniform sampler2D a, b; uniform float blend, fade, low, dark, hole, rim; uniform vec2 mid; uniform vec3 rimc;            // low: a darker foot under white captions; hole: how wide the ring is through which the new picture (a) is seen
vec3 tone(vec3 x){ return x * (1. + x * .10) / (1. + x * .30) * 1.19; }
void main(){ vec2 s = gl_FragCoord.xy / res; float r_ = length((s - mid) * vec2(res.x / res.y, 1.)); float w_ = hole < 0. ? blend : smoothstep(.0015, -.0015, r_ - hole); vec3 c = mix(texture(b, s).rgb, texture(a, s).rgb, w_); if (hole >= 0.) c = mix(c, rimc, smoothstep(.002, -.002, abs(r_ - hole) - rim) * step(.0005, rim)); float foot = smoothstep(.40, .06, s.y); c *= 1. - low * .90 * pow(foot, 1.35); c *= 1. - dark * .46 * smoothstep(.80, .97, s.y) * smoothstep(.72, .10, s.x); vec2 q = s - .5; c *= 1. - .22 * dot(q, q); c = tone(max(c, 0.)) * fade; c = pow(c, vec3(1. / 2.2)); c += (hash(gl_FragCoord.xy + time) + hash(gl_FragCoord.xy + 9. - time) - 1.) * (1.3 / 255.); o = vec4(clamp(c, 0., 1.), 1.); }"""
_g = {}
def gl():
    import moderngl
    if not _g:
        c = _g['c'] = moderngl.create_standalone_context(require=430); _g['tex'] = {}
        for n, f in dict(plate=PLATEF, end=ENDF).items(): _g[n] = c.program(vertex_shader=VERT, fragment_shader=f); _g['v' + n] = c.vertex_array(_g[n], [])
        _g['buf'] = [c.texture((W, H), 4, dtype='f2') for _ in range(2)]; _g['fb'] = [c.framebuffer([t]) for t in _g['buf']]; _g['out'] = c.framebuffer([c.texture((W, H), 3)])
        for t in _g['buf']: t.repeat_x = t.repeat_y = False
    return _g
def tex(key, make, most=18):
    """A picture on the graphics card. The one used last goes to the end, and those not used for longest go when there are many."""
    import moderngl
    g = gl()
    if key not in g['tex']:
        while len(g['tex']) > most: g['tex'].pop(next(iter(g['tex']))).release()
        a = np.ascontiguousarray(make()); a = a[..., None] if a.ndim == 2 else a; t = g['tex'][key] = g['c'].texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), alignment=1, dtype='f2' if a.dtype == np.float16 else 'f1'); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 16.
    t = g['tex'][key] = g['tex'].pop(key); return t
def put(p, **k):
    for n, v in k.items():
        if n in p: p[n].value = v
def imread(f, flag=cv2.IMREAD_COLOR): return cv2.imdecode(np.fromfile(str(f), 'u1'), flag)

# ---------------------------------------------------------------- where pictures come from
def image(k): return cv2.cvtColor(imread(HERE / f'build/ready/{k}.jpg'), cv2.COLOR_BGR2RGB)
def picture(k): return tex(k, lambda: image(k))
def depth(k): return tex('d ' + k, lambda: imread(HERE / f'build/depth/{k}.png', 0))
@lru_cache(None)
def shape(k):
    from PIL import Image
    im = Image.open(HERE / f'build/ready/{k}.jpg'); return im.width / im.height
def window_(k, cam, r=None):
    r = r or shape(k); x, y, w = cam; hx, hy = w / 2, w / 2 * r * H / W
    if hy > .5: hy = .5; hx = hy / (r * H / W)
    if hx > .5: hx = .5; hy = hx * r * H / W
    return clamp(x, hx, 1 - hx), clamp(y, hy, 1 - hy), hx, hy
def draw_plate(slot, k, cam, push=(0., 0., 0.), gain=1., sat=1.):
    """cam: the centre of the window in the picture (0 to 1) and how wide it is, as a part of the picture's width."""
    g = gl(); v = window_(k, cam); P = picture(k); D = depth(k); g['fb'][slot].use(); P.use(0); D.use(1); put(g['plate'], img=0, far=1, view=v, push=tuple(map(float, push)), hdr=0., gain=float(gain), sat=float(sat), res=(float(W), float(H)), time=0.); g['vplate'].render(vertices=3); return v
def draw_image(slot, im, cam=(.5, .5, 1.), gain=1.):
    """A picture that is made or read for this frame only, such as a frame of a clip."""
    g = gl(); t = g['c'].texture((im.shape[1], im.shape[0]), 3, np.ascontiguousarray(im).tobytes(), alignment=1); t.repeat_x = t.repeat_y = False; D = tex('even', lambda: np.full((8, 8), 115, 'u1')); g['fb'][slot].use(); t.use(0); D.use(1); put(g['plate'], img=0, far=1, view=window_(None, cam, im.shape[1] / im.shape[0]), push=(0., 0., 0.), hdr=0., gain=float(gain), sat=1., res=(float(W), float(H)), time=0.); g['vplate'].render(vertices=3); t.release()
@lru_cache(64)
def clip_frames(k): return sorted((HERE / f'build/film/{k}').glob('*.jpg'))
@lru_cache(12)
def clip_image(k, i): return cv2.cvtColor(imread(clip_frames(k)[i]), cv2.COLOR_BGR2RGB)
def draw_clip(slot, k, u, cam, start=0., speed=1., once=False):
    """A film clip, u seconds after it began. Its frames were taken out at 30 a second."""
    n = len(clip_frames(k)); i = int((start + u * speed) * 30); return draw_image(slot, clip_image(k, min(max(i, 0), n - 1) if once else i % n), cam)
def on_screen(v, x, y): return ((x - v[0]) / v[2] + 1) / 2 * W, ((y - v[1]) / v[3] + 1) / 2 * H
def finish(blend, fade=1., low=0., dark=0., t=0., hole=-1., rim=0., mid=(.5, .5), rimc='#ffffff'):
    g = gl(); g['out'].use(); g['buf'][0].use(0); g['buf'][1].use(1); put(g['end'], a=0, b=1, blend=float(blend), fade=float(fade), low=float(low), dark=float(dark), hole=float(hole), rim=float(rim), mid=tuple(map(float, mid)), rimc=tuple((v / 255) ** 2.2 for v in hexc(rimc)), res=(float(W), float(H)), time=float(t % 50)); g['vend'].render(vertices=3); return np.frombuffer(g['out'].read(components=3, alignment=1), 'u1').reshape(H, W, 3)[::-1].copy()

# ---------------------------------------------------------------- captions and notes: white on pictures, ink on the pale ground
def text_block(w, h, draw, light):
    """Premultiplied text with a soft shadow, if it is light."""
    a, c = canvas(w, h); col = MILK if light else INK
    if light:
        for blur, q in ((22, .50), (6, .55), (2.5, .45)): p = fill('#0a1511', q); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); draw(c, lambda al=1., p=p: p)
    else:
        for blur, q in ((16, .30), (5, .35)): p = fill('#f4f8f0', q); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); draw(c, lambda al=1., p=p: p)
    draw(c, lambda al=1.: fill(col, al)); m = a[..., 3:].astype('f4') / 255; return a[..., :3].astype('f4') * m, m
def lay_on(im, block, x, y, a): c, m = block; h, w = c.shape[:2]; b = im[y:y + h, x:x + w]; b[:] = np.clip(b * (1 - m[:b.shape[0], :b.shape[1]] * a) + c[:b.shape[0], :b.shape[1]] * a, 0, 255).astype('u1')
def blend_on(im, a): m = a[..., 3:].astype('f4') / 255; im[:] = np.clip(im * (1 - m) + a[..., :3] * m, 0, 255).astype('u1'); return im
@lru_cache(8)
def _cap(en, zh, light):
    def d(c, p):
        for tx, sz, y, w8, al in ((en, 40, 112, 600, 1.), (zh, 35, 166, 500, .94)): sz *= min(1, 1700 / width(tx, sz, w8)); write(c, tx, W / 2, y, sz, p(al), w8, .5)
    return text_block(W, 230, d, light)
def caption(im, t, light):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] <= t < q['end']: lay_on(im, _cap(q['en'], q['zh'], light), 0, 850, min(ss(q['start'], q['start'] + .16, t), 1 - ss(q['end'] - .14, q['end'], t)))
    return im
@lru_cache(24)
def _note(en, zh, light): d = lambda c, p: (write(c, en, 34, 62, 28, p(1.), 600), write(c, zh, 34, 99, 26, p(.90), 500)); return text_block(1400, 134, d, light)
def note(im, en, zh, a, light): a > 0 and lay_on(im, _note(en, zh, light), 34, 4, a)
@lru_cache(8)
def _big(lines, light):
    def d(c, p):
        for tx, x, y, size, wght, al, align in lines: write(c, tx, x, y, size, p(al), wght, align)
    return text_block(W, H, d, light)
def big(im, lines, a, light): a > 0 and lay_on(im, _big(tuple(lines), light), 0, 0, a)

# ---------------------------------------------------------------- the plan of a flower, seen from above
def petal(c, r0, r1, a, w, h, al=1., tip=.0, soft=True):
    """A leaf that lies on a ring, from the radius r0 to r1 in the direction a; w is half its width as an angle at its widest place, tip how far its end is notched. Lighter at the foot, with a shadow and a few veins."""
    S = np.linspace(0, 1, 90); W_ = w * np.sin(np.pi * S ** .72) ** .62 * (1 - .10 * S); W_[0] = w * .16; Rr = r0 + (r1 - r0) * S; L = [(r * math.cos(a - q), r * math.sin(a - q)) for r, q in zip(Rr, W_)]; T_ = [(r * math.cos(a + q), r * math.sin(a + q)) for r, q in zip(Rr, W_)][::-1]; p = skia.Path(); p.moveTo(*L[0]); [p.lineTo(*q) for q in L[1:]]
    if tip: p.lineTo(lerp(r0, r1, 1 - tip) * math.cos(a), lerp(r0, r1, 1 - tip) * math.sin(a))
    [p.lineTo(*q) for q in T_]; p.close()
    if soft: q = fill('#1c3a2e', .22 * al); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r1 * .022)); c.save(); c.translate(0, 0); c.drawPath(p, q); c.restore()
    col = np.array(hexc(h)) / 255; lo = 1 - (1 - col) * .42; g = skia.Paint(AntiAlias=True, Alphaf=al, Shader=skia.GradientShader.MakeRadial((0, 0), r1, [skia.Color4f(*lo, 1).toColor(), skia.Color4f(*col, 1).toColor(), skia.Color4f(*(col * .93), 1).toColor()], [max(r0 / r1 - .02, 0), lerp(r0 / r1, 1, .62), 1.])); c.drawPath(p, g)
    c.save(); c.clipPath(p, True)
    for v in (-.62, -.32, 0, .32, .62):
        k = skia.Path(); k.moveTo(r0 * math.cos(a), r0 * math.sin(a)); k.quadTo(lerp(r0, r1, .5) * math.cos(a + v * w * .8), lerp(r0, r1, .5) * math.sin(a + v * w * .8), r1 * .97 * math.cos(a + v * w), r1 * .97 * math.sin(a + v * w)); c.drawPath(k, pen('#ffffff', max(r1 * .0055, 1), .24 * al))
    c.restore()
def bead(c, x, y, s, h, al=1.):
    col = np.array(hexc(h)) / 255; q = fill('#1c3a2e', .25 * al); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(s * .35, .8))); c.drawCircle(x, y + s * .12, s * 1.02, q)
    c.drawCircle(x, y, s, skia.Paint(AntiAlias=True, Alphaf=al, Shader=skia.GradientShader.MakeRadial((x - s * .3, y - s * .35), s * 1.5, [skia.Color4f(*(1 - (1 - col) * .45), 1).toColor(), skia.Color4f(*col, 1).toColor(), skia.Color4f(*(col * .86), 1).toColor()], [0., .6, 1.])))
def rings(c, x, y, R, counts=(5, 5, 10, 5), lit=(1., 1., 1., 1.), turn=0., grow=(1., 1., 1., 1.), line=True, same=False, joined=0, tint=None, beads=1.):
    """The four rings: how many parts each one has, how strongly it is lit (0 is only a thin circle), and how far it has grown. same: the first two look alike. joined: 1 flag, wings and boat; 2 a mouth."""
    c.save(); c.translate(x, y); c.rotate(math.degrees(turn) - 90); pet = tint or RING[1]
    if line: [c.drawCircle(0, 0, R * r, pen(INK, 2, .10 + .22 * min(lit[i], 1.))) for i, r in enumerate((1., .80, .385, .20))]
    for i in range(4):
        n, g, l = counts[i], grow[i], lit[i]
        if n <= 0 or g <= .01: continue
        al = .13 + .87 * l; off = math.pi / n if i in (1, 2) else 0.
        if i < 2:
            for k in range(n):
                a = 2 * math.pi * k / n + off * (i == 1); h = pet if i == 1 or same else RING[0]
                if i == 1 and joined == 1: a, w, r0, r1, tip = ((0., .78, .24, .90, .06), (-1.62, .50, .26, .74, 0), (1.62, .50, .26, .74, 0), (math.pi - .17, .19, .24, .74, 0), (math.pi + .17, .19, .24, .74, 0))[k]
                elif i == 1 and joined == 2: a, w, r0, r1, tip = ((-.21, .25, .22, .84, 0), (.21, .25, .22, .84, 0), (math.pi, .50, .22, .90, .10), (math.pi - .98, .36, .24, .66, 0), (math.pi + .98, .36, .24, .66, 0))[k]
                elif i == 1: w, r0, r1, tip = math.pi / n * (1.02 if n < 9 else 1.3), .22, .80 if not same else .88, .035 if n == 5 else 0
                else: w, r0, r1, tip = math.pi / n * (.62 if not same else .84), .30, 1., 0
                petal(c, R * r0, R * lerp(r0 + .05, r1, g), a, w * lerp(.5, 1, g), h, al, tip)
        elif i == 2:
            for k in range(n):
                a = 2 * math.pi * k / n + off; r = R * (.385 + (.055 if n > 12 and k % 2 else 0.)) * lerp(.6, 1, g); s = R * (.036 if n <= 12 else .024) * g * beads; c.drawLine(R * .12 * math.cos(a), R * .12 * math.sin(a), r * math.cos(a), r * math.sin(a), pen('#fff6d8', max(R * .010, 1.2) * beads, .85 * al)); bead(c, r * math.cos(a), r * math.sin(a), s, RING[2], al)
        else:
            for k in range(n): a = 2 * math.pi * k / n; r = 0. if n == 1 else R * .082 * (1 + (beads - 1) * .5); bead(c, r * math.cos(a), r * math.sin(a), R * (.115 if n == 1 else .070) * g * (1 + (beads - 1) * .5), RING[3], al)
    c.restore()

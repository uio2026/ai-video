"""Hand-inked drawing on a Skia canvas: wobbling lines, flat fills, type, photographs and three looks.

night: firelight, dark outlines.  cool: the ruled world of the Tractatus, chalk on slate, no colour but red.
paper: the later philosophy, gouache and ink on cream paper.
"""
import json, math, pathlib
from functools import lru_cache
import numpy as np, skia
HERE = pathlib.Path(__file__).parent
W, H, FPS = 1920, 1080, 30
WORLDS = {
    'night': dict(bg='#1d120d', bg2='#0b0706', line='#140b07', text='#f3e6cf', soft='#b08d68', accent='#ef7a2c', cap='#fbf3e2', cap2='#efc877'),
    'cool': dict(bg='#18222b', bg2='#0c1218', line='#dfe0d6', text='#ebe8dc', soft='#7f8f99', accent='#e2492f', cap='#fbf6ea', cap2='#ebcb86'),
    'paper': dict(bg='#f3e8cf', bg2='#e6d5b2', line='#2a211c', text='#2a211c', soft='#8f7c62', accent='#d1432a', cap='#241b16', cap2='#8a4b10'),
}
c = None            # the current canvas
world = 'night'
now = 0.            # film time, drives the boil
_boil = 0


def begin(canvas, t, w):
    global c, now, _boil, world
    c, now, world = canvas, t, w
    _boil = int(t * 8)


def look(w):
    global world
    world = w


def P(k): return WORLDS[world][k]


# ---------- numbers ----------
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def pop(t, a=0., d=.45):
    k = ramp(t, a, a + d)
    return 0. if k <= 0 else 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def mix(p, q, k): return [(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for a, b in zip(p, q)]
@lru_cache(None)
def rnd(*k):
    return float(np.random.default_rng(abs(hash(k)) % 2 ** 32).random()) if all(isinstance(x, (int, float)) for x in k) else rnd(*[x if isinstance(x, (int, float)) else sum((i + 1) * ord(ch) for i, ch in enumerate(str(x))) for x in k])
def noise(x, s=0):
    i = math.floor(x); f = x - i; f = f * f * (3 - 2 * f)
    return lerp(rnd(i, s), rnd(i + 1, s), f) * 2 - 1


# ---------- colour ----------
@lru_cache(None)
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
@lru_cache(None)
def _tone(h, w):
    r, g, b = rgb(h)
    if w == 'cool':
        l = (.3 * r + .59 * g + .11 * b) / 255
        if r > 170 and g < 95 and b < 90: return rgb('#d9452c')
        a, z = rgb('#1f2b35'), rgb('#c9cdc6'); k = l ** 1.15
        return tuple(int(lerp(a[i], z[i], k)) for i in range(3))
    if w == 'night': return (int(r * .92), int(g * .76), int(b * .62))
    return r, g, b
def col(h, a=1., raw=False):
    r, g, b = rgb(h) if raw else _tone(h, world)
    return skia.Color(int(r), int(g), int(b), int(255 * clamp(a)))
def pal(k, a=1.): return col(P(k), a, raw=True)
def _c(x, a, raw=False): return pal(x, a) if x in WORLDS['night'] else col(x, a, raw)


# ---------- paths ----------
def ell(x, y, rx, ry=None, n=14, rot=0):
    ry = rx if ry is None else ry; ca, sa = math.cos(rot), math.sin(rot); o = []
    for i in range(n):
        a = i * math.tau / n; u, v = rx * math.cos(a), ry * math.sin(a); o.append((x + u * ca - v * sa, y + u * sa + v * ca))
    return o
def box(x, y, w, h): return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
def arc(x, y, r, a0, a1, n=12, ry=None): return [(x + r * math.cos(lerp(a0, a1, i / (n - 1))), y + (ry or r) * math.sin(lerp(a0, a1, i / (n - 1)))) for i in range(n)]
def _jit(pts, amp, seed):
    if not amp: return pts
    return [(x + amp * (rnd(seed, i, _boil % 5, 1) * 2 - 1), y + amp * (rnd(seed, i, _boil % 5, 2) * 2 - 1)) for i, (x, y) in enumerate(pts)]
def path(pts, closed=False, smooth=True, amp=0., seed=0):
    p = skia.Path(); pts = _jit(pts, amp, seed); n = len(pts)
    if not n: return p
    p.moveTo(*pts[0])
    if not smooth or n < 3:
        # hand-drawn straight lines bow a little
        rng = range(1, n + (1 if closed else 0))
        for i in rng:
            a, b = pts[i - 1], pts[i % n]
            if amp:
                d = math.hypot(b[0] - a[0], b[1] - a[1]); k = min(5, d * .008) * (rnd(seed, i, 9) * 2 - 1)
                p.quadTo((a[0] + b[0]) / 2 + (b[1] - a[1]) / (d + 1) * k, (a[1] + b[1]) / 2 - (b[0] - a[0]) / (d + 1) * k, *b)
            else: p.lineTo(*b)
    else:
        g = (lambda i: pts[i % n]) if closed else (lambda i: pts[min(max(i, 0), n - 1)])
        for i in range(n if closed else n - 1):
            a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2)
            p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
    if closed: p.close()
    return p
def wob(): return 0. if world == 'ruled' else {'night': 1.3, 'cool': .7, 'paper': 1.6}[world]


# ---------- marks ----------
def _stroke(w, color, prog=1., dash=None):
    q = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=color, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if prog < 1: q.setPathEffect(skia.TrimPathEffect.Make(0, max(prog, 1e-4)))
    elif dash: q.setPathEffect(skia.DashPathEffect.Make(list(dash), now * 0))
    return q
def line(pts, w=4, color='line', a=1., prog=1., smooth=True, closed=False, amp=None, seed=0, dash=None, raw=False):
    if prog <= 0 or a <= 0: return
    c.drawPath(path(pts, closed, smooth, wob() if amp is None else amp, seed), _stroke(w, _c(color, a, raw), prog, dash))
def shape(pts, fill=None, w=4, color='line', a=1., smooth=True, amp=None, seed=0, prog=1., raw=False, off=True):
    """A flat fill printed slightly off its outline."""
    p = path(pts, True, smooth, wob() if amp is None else amp, seed)
    if fill:
        q = skia.Paint(AntiAlias=True, Color=_c(fill, a, raw))
        if off and world == 'paper': c.save(); c.translate(2.5, 2); c.drawPath(p, q); c.restore()
        else: c.drawPath(p, q)
    if w and prog > 0: c.drawPath(p, _stroke(w, _c(color, a), prog))
def limb(pts, w, fill, ow=4, a=1., seed=0):
    p = path(pts, False, True, wob() * .6, seed)
    c.drawPath(p, _stroke(w + ow * 2, _c('line', a))); c.drawPath(p, _stroke(w, _c(fill, a)))
def dot(x, y, r, color='line', a=1., raw=False): c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=_c(color, a, raw)))
def glow(x, y, r, color, a=1., mode=skia.BlendMode.kScreen):
    if a <= 0: return
    R, G, B = rgb(color)
    sh = skia.GradientShader.MakeRadial((x, y), r, [skia.Color(R, G, B, int(255 * clamp(a))), skia.Color(R, G, B, int(90 * clamp(a))), skia.Color(R, G, B, 0)], [0, .4, 1])
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=mode))
def fillrect(x, y, w, h, color, a=1., raw=True): c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(AntiAlias=True, Color=_c(color, a, raw)))
def vgrad(x, y, w, h, top, bot, a=1.):
    q = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y), (0, y + h)], [col(top, a, True), col(bot, a, True)])); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), q)


class at:
    """with at(x, y, scale, rotation, flip): draw in local coordinates; alpha groups the whole drawing."""
    def __init__(s, x=0, y=0, k=1., r=0., f=1, a=1., px=0, py=0): s.v = (x, y, k, r, f, a, px, py)
    def __enter__(s):
        x, y, k, r, f, a, px, py = s.v
        if a < 1: c.saveLayerAlpha(None, int(255 * clamp(a)))
        else: c.save()
        c.translate(x, y); c.rotate(math.degrees(r)); k = max(k, 1e-3); c.scale(k * f, k); c.translate(-px, -py)
    def __exit__(s, *_): c.restore()
def cam(k=1., x=W / 2, y=H / 2, r=0.): return at(W / 2, H / 2, k, r, px=x, py=y)
class clip:
    def __init__(s, pts, smooth=False, invert=False): s.p = path(pts, True, smooth); s.o = skia.ClipOp.kDifference if invert else skia.ClipOp.kIntersect
    def __enter__(s): c.save(); c.clipPath(s.p, s.o, True)
    def __exit__(s, *_): c.restore()


# ---------- type ----------
FD = HERE / 'build/fonts'
def _vf(name, **ax):
    f = skia.Typeface.MakeFromFile(str(FD / name)); assert f, name
    if not ax: return f
    args = skia.FontArguments(); co = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(k.encode(), 'big'), v) for k, v in ax.items()])
    args.setVariationDesignPosition(skia.FontArguments.VariationPosition(co)); return f.makeClone(args)
@lru_cache(None)
def face(k):
    return {'serif': lambda: _vf('Spectral-Regular.ttf'), 'ital': lambda: _vf('Spectral-Italic.ttf'), 'light': lambda: _vf('Spectral-Light.ttf'),
            'cap': lambda: _vf('SourceSerif4.ttf', opsz=24., wght=520.), 'bold': lambda: _vf('SourceSerif4.ttf', opsz=48., wght=760.), 'zh': lambda: _vf('NotoSerifSC.ttf', wght=560.)}[k]()
@lru_cache(4000)
def font(k, s): f = skia.Font(face(k), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def tw(s, size, f='serif'): return font(f, size).measureText(s)
def text(s, x, y, size=40, color='text', a=1., f='serif', al='c', prog=1., raw=False):
    if a <= 0: return
    w = tw(s, size, f); x -= {'l': 0, 'c': w / 2, 'r': w}[al]
    if prog < 1: s = s[:int(len(s) * prog + .5)]
    q = skia.Paint(AntiAlias=True, Color=_c(color, a, raw))
    if all(face(f).unicharToGlyph(ord(ch)) for ch in s): c.drawString(s, x, y, font(f, size), q); return
    for ch in s:        # logic and Greek come from the other faces
        g = next((k for k in (f, 'cap', 'zh') if face(k).unicharToGlyph(ord(ch))), f); c.drawString(ch, x, y, font(g, size), q); x += tw(ch, size, g)


# ---------- photographs ----------
TINT = {'cool': ('#121a21', '#e8e4d6'), 'night': ('#160c07', '#f2dcb8'), 'paper': ('#2a211c', '#f7ecd4')}
@lru_cache(None)
def photo(name, w, crop=None):
    import cv2
    g = cv2.imdecode(np.fromfile(HERE / f'build/img/{name}.jpg', np.uint8), 0).astype(np.float32)
    if crop: h_, w_ = g.shape; g = g[int(crop[1] * h_):int(crop[3] * h_), int(crop[0] * w_):int(crop[2] * w_)]
    lo, hi = np.percentile(g, [1, 99]); g = np.clip((g - lo) / (hi - lo), 0, 1)[..., None]
    a, b = (np.array(rgb(x), np.float32) for x in TINT[w]); im = a + (b - a) * g
    return skia.Image.fromarray(np.dstack([im, np.full(im.shape[:2], 255, np.float32)]).astype(np.uint8), colorType=skia.kRGBA_8888_ColorType)
def picture(name, x, y, w, crop=None, a=1., r=0., frame=14, zoom=1., px=.5, py=.5, melt=None):
    """A photograph printed in the colours of the current world, mounted like a snapshot. x, y is the centre."""
    if a <= 0: return
    im = photo(name, world, crop); h = w * im.height() / im.width()
    with at(x, y, 1, r, a=a):
        if frame:
            q = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 90), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
            c.drawRect(skia.Rect.MakeXYWH(-w / 2 - frame + 8, -h / 2 - frame + 12, w + 2 * frame, h + 2 * frame), q)
            c.drawRect(skia.Rect.MakeXYWH(-w / 2 - frame, -h / 2 - frame, w + 2 * frame, h + 2 * frame), skia.Paint(AntiAlias=True, Color=skia.Color(236, 230, 214)))
        if melt: c.saveLayer(skia.Rect.MakeXYWH(-w / 2 - 2, -h / 2 - 2, w + 4, h + 4))
        else: c.save()
        c.save(); c.clipRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.ClipOp.kIntersect, True)
        c.translate((px - .5) * w, (py - .5) * h); c.scale(zoom, zoom); c.translate(-(px - .5) * w, -(py - .5) * h)
        c.drawImageRect(im, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()) if w * zoom > im.width() else skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        c.restore()
        if melt:        # soft edges: left, top, right, bottom widths; outside the clip, whose smoothed edge would leave a hairline
            K, Z = skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)
            for p0, p1, v in (((-w / 2, 0), (-w / 2 + melt[0], 0), melt[0]), ((0, -h / 2), (0, -h / 2 + melt[1]), melt[1]), ((w / 2, 0), (w / 2 - melt[2], 0), melt[2]), ((0, h / 2), (0, h / 2 - melt[3]), melt[3])):
                if v: c.drawRect(skia.Rect.MakeXYWH(-w / 2 - 9, -h / 2 - 9, w + 18, h + 18), skia.Paint(Shader=skia.GradientShader.MakeLinear([p0, p1], [Z, K]), BlendMode=skia.BlendMode.kDstIn))
        c.restore()


# ---------- ground and grain ----------
def ground(w=None, a=1.):
    w = w or world; d = WORLDS[w]
    q = skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .44), 1250, [col(d['bg'], a, True), col(d['bg'], a, True), col(d['bg2'], a, True)], [0, .35, 1])); c.drawPaint(q)
@lru_cache(None)
def _grain(i):
    import cv2
    r = np.random.default_rng(i); fine = r.normal(0, 1, (H, W)).astype(np.float32); big = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6) * 3
    fib = cv2.GaussianBlur(np.random.default_rng(77).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 9) * 16
    n = np.clip(fine * .35 + big * .5 + fib * .45, -3, 3); a = (np.abs(n) * 12).astype(np.uint8); v = np.where(n > 0, a, 0).astype(np.uint8)
    return skia.Image.fromarray(np.dstack([v, v, v, a]), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
def grain(k=1.): c.drawImage(_grain(_boil % 4), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=.62 * k if world != 'paper' else .85 * k))


# ---------- time ----------
_tl = None
def timeline():
    global _tl
    if _tl is None: _tl = json.loads((HERE / 'build/timeline.json').read_text('utf8'))
    return _tl
class Shot:
    def __init__(s, d):
        s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
        s.words = [(''.join(ch for ch in w.lower() if ch.isalnum()), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
        s._c = {}
    def cue(s, word, n=0):
        """When the voice says a word, in seconds from the start of the shot."""
        if (word, n) not in s._c: s._c[word, n] = [a for w, a, _ in s.words if w == word][n]
        return s._c[word, n]
    def line(s, i): return s.lines[i]['start'] - s.start, s.lines[i]['end'] - s.start
    def talk(s, t, i=None):
        """Mouth opening while a line is spoken."""
        for j, l in enumerate(s.lines):
            if (i is None or i == j) and l['start'] - s.start < t < l['end'] - s.start: return abs(math.sin(t * 13)) * (.5 + .5 * abs(math.sin(t * 4.1)))
        return 0.
def shots(): return [Shot(d) for d in timeline()['shots']]

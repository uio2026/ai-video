"""A drawing engine for screen-printed posters that move: flat shapes, a few inks, sprayed shade, paper and type.

Shapes have no outline. Depth comes from a second ink sprayed through a stencil, as on a poster of the 1940s.
"""
import json, math, pathlib
from functools import lru_cache
import numpy as np, skia
HERE = pathlib.Path(__file__).parent
W, H, FPS = 1920, 1080, 30
INK = dict(navy='#13273b', deep='#0c1a29', teal='#1d7572', sea='#0f4a53', sky='#8fc6b9', pale='#cfe3d2', cream='#f3e5c6', paper='#f8efd9', sand='#e2c997', mustard='#e6a530', amber='#c77f1c',
           coral='#dc5439', brick='#a4362b', wine='#5e2030', flesh='#efb491', blush='#e08d73', plum='#5b3658', lilac='#b58fb0', bile='#a8b83a', moss='#66752a', black='#0a1019', white='#fffaf0', ink='#1a2b3d', grey='#8b9490')
c = None            # the current canvas
now = 0.            # film time


def begin(canvas, t):
    global c, now
    c, now = canvas, t


# ---------- numbers ----------
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, k): return a + (b - a) * k
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * (3 - 2 * k)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def inn(t, a=0., b=1.): return ramp(t, a, b) ** 3
def pop(t, a=0., d=.4):
    k = ramp(t, a, a + d)
    return 0. if k <= 0 else 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2
def bump(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def hit(t, a, d=.35): return 0. if t < a else math.exp(-(t - a) / d * 3) * math.sin((t - a) / d * 9)     # a shake after a blow
@lru_cache(None)
def rnd(*k): return float(np.random.default_rng([int(abs(x) * 1000) + (x < 0) for x in k]).random())
def noise(x, s=0): i = math.floor(x); f = x - i; f = f * f * (3 - 2 * f); return lerp(rnd(i, s), rnd(i + 1, s), f) * 2 - 1


# ---------- colour ----------
@lru_cache(None)
def rgb(h): h = INK.get(h, h).lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def col(h, a=1.): return skia.Color(*(int(v) for v in rgb(h)), int(255 * clamp(a)))
@lru_cache(None)
def blend(a, b, k): return '#%02x%02x%02x' % tuple(int(lerp(x, y, k)) for x, y in zip(rgb(a), rgb(b)))
def fill(color, a=1.): return skia.Paint(AntiAlias=True, Color=col(color, a))


# ---------- the spray: a gradient turned into dots ----------
@lru_cache(None)
def _dots():
    g = np.random.default_rng(3).random((512, 512)).astype('f4'); import cv2
    b = cv2.GaussianBlur(np.tile(g, (3, 3)), (0, 0), .8)[512:1024, 512:1024]; r = np.argsort(np.argsort(b.ravel())).reshape(512, 512) / 512 ** 2
    v = (r * 255).astype('u1'); im = skia.Image.fromarray(np.dstack([v, v, v, np.full_like(v, 255)]), colorType=skia.kRGBA_8888_ColorType)
    return im.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear))
@lru_cache(None)
def _spray():
    r = skia.RuntimeEffect.MakeForShader(skia.String('''uniform shader d; uniform float2 a; uniform float2 b; uniform float4 k; uniform float r; uniform float s;
        half4 main(float2 p) { float g = r > 0.5 ? length(p - a) / length(b - a) : dot(p - a, b - a) / dot(b - a, b - a);
        float n = d.eval(p * s).r; float x = smoothstep(n - 0.09, n + 0.09, clamp(g, 0.0, 1.0) * 1.18 - 0.09); return half4(k.rgb * k.a * x, k.a * x); }'''))
    assert r; return r
def spray(a, b, color, alpha=1., radial=False, s=1.):
    """A paint that is empty at a and full at b, in dots."""
    R, G, B = (v / 255 for v in rgb(color)); q = skia.RuntimeShaderBuilder(_spray())
    q.setChild('d', _dots()); q.setUniform('a', [float(a[0]), float(a[1])]); q.setUniform('b', [float(b[0]), float(b[1])]); q.setUniform('k', [R, G, B, clamp(alpha)]); q.setUniform('r', float(radial)); q.setUniform('s', float(s))
    return skia.Paint(AntiAlias=True, Shader=q.makeShader())


# ---------- paths ----------
def box(x, y, w, h): return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
def ell(x, y, rx, ry=None, n=16, rot=0.):
    ry = rx if ry is None else ry; ca, sa = math.cos(rot), math.sin(rot); return [(x + rx * math.cos(i * math.tau / n) * ca - ry * math.sin(i * math.tau / n) * sa, y + rx * math.cos(i * math.tau / n) * sa + ry * math.sin(i * math.tau / n) * ca) for i in range(n)]
def jelly(r, seed=0, amp=.06, n=12, speed=1.2, ry=None):
    """A soft body whose edge keeps moving."""
    ry = r if ry is None else ry; return [((1 + amp * noise(now * speed + i * 1.7, seed)) * r * math.cos(i * math.tau / n), (1 + amp * noise(now * speed + i * 1.7, seed)) * ry * math.sin(i * math.tau / n)) for i in range(n)]
def star(x, y, r, n=5, inner=.45, rot=-math.pi / 2): return [(x + (r if i % 2 == 0 else r * inner) * math.cos(rot + i * math.pi / n), y + (r if i % 2 == 0 else r * inner) * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]
def path(pts, closed=True, smooth=True):
    p = skia.Path(); n = len(pts)
    if not n: return p
    p.moveTo(*pts[0])
    if not smooth or n < 3: [p.lineTo(*q) for q in pts[1:]]
    else:
        g = (lambda i: pts[i % n]) if closed else (lambda i: pts[min(max(i, 0), n - 1)])
        for i in range(n if closed else n - 1):
            a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)
    if closed: p.close()
    return p


# ---------- marks ----------
def shape(pts, color, a=1., smooth=True, shade=None, sa=1., frm=None, to=None, radial=False):
    """A flat shape; shade is a second ink sprayed from frm (none) to to (full)."""
    if a <= 0: return
    p = pts if isinstance(pts, skia.Path) else path(pts, True, smooth); c.drawPath(p, fill(color, a))
    if shade: b = p.getBounds(); c.drawPath(p, spray(frm or (b.left() + b.width() * .35, b.top() + b.height() * .25), to or (b.right(), b.bottom()), shade, sa * a, radial))
def rect(x, y, w, h, color, a=1., r=0., shade=None, sa=1., frm=None, to=None):
    if a <= 0 or w <= 0 or h <= 0: return
    q = skia.Rect.MakeXYWH(x, y, w, h); d = (lambda p: c.drawRoundRect(q, r, r, p)) if r else (lambda p: c.drawRect(q, p)); d(fill(color, a))
    if shade: d(spray(frm or (x, y), to or (x, y + h), shade, sa * a))
def line(pts, w, color, a=1., prog=1., smooth=True, cap=True, dash=None, phase=0.):
    if prog <= 0 or a <= 0: return
    q = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=col(color, a), StrokeCap=skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if prog < .999: q.setPathEffect(skia.TrimPathEffect.Make(0, max(prog, 1e-3)))
    elif dash: q.setPathEffect(skia.DashPathEffect.Make(list(dash), phase))
    c.drawPath(path(pts, False, smooth), q)
def dot(x, y, r, color, a=1.): c.drawCircle(x, y, max(r, 0), fill(color, a))
def shadow(x, y, rx, ry=None, a=.28): ry = ry or rx * .22; c.drawOval(skia.Rect.MakeXYWH(x - rx, y - ry, 2 * rx, 2 * ry), fill('black', a))
@lru_cache(24)
def _wall(color, shade, sa, frm, to, radial):
    global c
    old, z = c, skia.Surface(W, H); c = z.getCanvas(); c.drawPaint(fill(color)); shade and c.drawPaint(spray(frm, to, shade, sa, radial)); c = old; return z.makeImageSnapshot()
def ground(color, shade=None, sa=.9, frm=(W * .5, H * .42), to=(W * 1.02, H * 1.05), radial=True):
    """A full-screen backdrop, kept as a picture because it does not change."""
    c.drawImage(_wall(color, shade, sa, frm, to, radial), 0, 0)
def rays(x, y, color, a=1., n=14, turn=0., r=2300):
    p = skia.Path()
    for i in range(n):
        q = turn + i * math.tau / n; p.moveTo(x, y); p.lineTo(x + r * math.cos(q), y + r * math.sin(q)); p.lineTo(x + r * math.cos(q + math.pi / n), y + r * math.sin(q + math.pi / n)); p.close()
    c.drawPath(p, fill(color, a))


class at:
    """with at(x, y, scale, rotation, flip): draw in local coordinates; alpha fades the whole drawing."""
    def __init__(s, x=0, y=0, k=1., r=0., f=1, a=1., px=0, py=0, sx=1., sy=1.): s.v = (x, y, k, r, f, a, px, py, sx, sy)
    def __enter__(s):
        x, y, k, r, f, a, px, py, sx, sy = s.v; c.saveLayerAlpha(None, int(255 * clamp(a))) if a < 1 else c.save()
        c.translate(x, y); c.rotate(math.degrees(r)); k = max(k, 1e-3); c.scale(k * f * sx, k * sy); c.translate(-px, -py)
    def __exit__(s, *_): c.restore()
def cam(k=1., x=W / 2, y=H / 2, r=0.): return at(W / 2, H / 2, k, r, px=x, py=y)
class clip:
    def __init__(s, pts, smooth=False, invert=False): s.p = pts if isinstance(pts, skia.Path) else path(pts, True, smooth); s.o = skia.ClipOp.kDifference if invert else skia.ClipOp.kIntersect
    def __enter__(s): c.save(); c.clipPath(s.p, s.o, True)
    def __exit__(s, *_): c.restore()
def disc(x, y, r): return skia.Path().addCircle(x, y, max(r, .1))


# ---------- type ----------
FD = HERE / 'build/fonts'
def _vf(name, **ax):
    f = skia.Typeface.MakeFromFile(str(FD / name)); assert f, name
    if not ax: return f
    args = skia.FontArguments(); co = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(k.encode(), 'big'), v) for k, v in ax.items()])
    args.setVariationDesignPosition(skia.FontArguments.VariationPosition(co)); return f.makeClone(args)
@lru_cache(None)
def face(k):
    return {'head': lambda: _vf('LeagueGothic.ttf'), 'type': lambda: _vf('SpecialElite.ttf'), 'cap': lambda: _vf('Barlow-Medium.ttf'), 'bold': lambda: _vf('Barlow-SemiBold.ttf'),
            'zh': lambda: _vf('NotoSansSC.ttf', wght=530.), 'zhead': lambda: _vf('HuangYou.ttf')}[k]()
@lru_cache(4000)
def font(k, s): f = skia.Font(face(k), s); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def tw(s, size, f='head', sp=0.): return font(f, size).measureText(s) + sp * max(0, len(s) - 1)
def text(s, x, y, size=40, color='cream', a=1., f='head', al='c', prog=1., sp=0.):
    if a <= 0 or not s: return
    if f in ('head', 'type', 'bold') and any(ord(ch) > 0x2e80 for ch in s): f = 'zhead' if f == 'head' else 'zh'
    w = tw(s, size, f, sp); x -= {'l': 0, 'c': w / 2, 'r': w}[al]
    if prog < 1: s = s[:int(len(s) * prog + .5)]
    if not sp: c.drawString(s, x, y, font(f, size), fill(color, a)); return
    for ch in s: c.drawString(ch, x, y, font(f, size), fill(color, a)); x += tw(ch, size, f) + sp


# ---------- the print ----------
@lru_cache(None)
def _press(i):
    """Uneven ink and paper, as light and dark specks."""
    import cv2
    r = np.random.default_rng(i); fine = r.normal(0, 1, (H, W)).astype('f4'); mid = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype('f4'), (0, 0), 1.3) * 2.4; fib = cv2.GaussianBlur(np.random.default_rng(77).normal(0, 1, (H, W)).astype('f4'), (0, 0), 14) * 24
    n = np.clip(fine * .3 + mid * .5 + fib * .4, -3, 3); a = (np.abs(n) * 10).astype('u1'); v = np.where(n > 0, a, 0).astype('u1')
    return skia.Image.fromarray(np.dstack([v, v, v, a]), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
def press(k=1.): c.drawImage(_press(int(now * 6) % 4), 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=.8 * k))
def reel(k=1.):
    """Scratches, dust and flicker of an old newsreel."""
    f = int(now * 24)
    for i in range(3):
        if rnd(f // 5, i, 1) < .5 * k: x = W * rnd(f // 40, i, 2) + 5 * rnd(f, i, 3); line([(x, 0), (x + 6 * rnd(f, i, 4), H)], 1.4, 'white', .35 * k, smooth=False)
    for i in range(5):
        if rnd(f, i, 5) < .45 * k: x, y, r = W * rnd(f, i, 6), H * rnd(f, i, 7), 2 + 7 * rnd(f, i, 8); shape(ell(x, y, r, r * .6, 7, rnd(f, i, 9) * 3), 'black', .55 * k)
    c.drawPaint(fill('black', .08 * k * rnd(f, 10)))
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), 1180, [col('black', 0), col('black', 0), col('black', .62 * k)], [0, .55, 1])))


# ---------- time ----------
@lru_cache(None)
def timeline(): return json.loads((HERE / 'build/timeline.json').read_text('utf8'))
class Shot:
    def __init__(s, d):
        s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start; s._c = {}
        s.words = [(''.join(ch for ch in w.lower() if ch.isalnum()), a - s.start, b - s.start) for l in s.lines for w, a, b in l['words']]
    def cue(s, word, n=0):
        """When the voice says a word, in seconds from the start of the shot."""
        if (word, n) not in s._c: s._c[word, n] = [a for w, a, _ in s.words if w == word][n]
        return s._c[word, n]
    def line(s, i): return s.lines[i]['start'] - s.start, s.lines[i]['end'] - s.start
@lru_cache(None)
def shots(): return [Shot(d) for d in timeline()['shots']]

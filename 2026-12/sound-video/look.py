"""The printed look: record sleeves in flat ink, type, halftone photographs, the line that is always the real sound, and the dog.

Everything is drawn on a 1920 by 1080 canvas with Skia. A sleeve is a dict of inks: bg, ink, a, b, c, cap (English captions) and cap2 (Chinese).
"""
import json, math, re
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np, skia, soundfile as sf
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30; SR = 48000; TAU = 2 * math.pi

# ---------------------------------------------------------------- numbers and curves
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def out(u, k=3): return 1 - (1 - clamp(u)) ** k
def back(u, s=1.4): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1      # lands a little too far, and settles
def bump(t, a, b, r=.3): return ss(a, a + r, t) * (1 - ss(b - r, b, t))

# ---------------------------------------------------------------- the timeline
class Shot:
    """s.c(i, k) is the start of caption k of line i, s.w(i, 'word') of a word, s.e(i) the end of a line, s.k(name) (start, end) of a demonstration; seconds from the start of the shot."""
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, i, k=0): return s.lines[i]['caps'][k]['start'] - s.start if s.lines[i]['caps'] else s.lines[i]['start'] - s.start
    def e(s, i): return s.lines[i]['end'] - s.start
    def w(s, i, word, n=0):
        f = [x for x in s.lines[i]['words'] if re.sub(r'[^\w]', '', x[0]).lower() == re.sub(r'[^\w]', '', word).lower()]; assert len(f) > n, (s.id, i, word, [x[0] for x in s.lines[i]['words']]); return f[n][1] - s.start
    def find(s, text): return next(i for i, l in enumerate(s.lines) if l['caps'] and ' '.join(q['en'] for q in l['caps']).startswith(text))
    def k(s, name): l = next(l for l in s.lines if l['clip'] == name); return l['start'] - s.start, l['end'] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]; _t['by'] = {s.id: s for s in _t['S']}
    return _t
def at(t): S = timeline()['S']; return next((s for s in S if s.start <= t < s.end), S[-1])

# ---------------------------------------------------------------- what is really heard
@lru_cache(None)
def sound(name):
    """voice, mix, or a clip, as samples at 48 kHz (mono)."""
    f = HERE / (f'build/{name}.wav' if name in ('voice', 'mix') else f'build/clips/{name}.wav'); x, sr = sf.read(f, always_2d=True); assert sr == SR; return x.mean(1).astype('f4')
@lru_cache(None)
def stereo(name): f = HERE / (f'build/{name}.wav' if name == 'mix' else f'build/clips/{name}.wav'); x, _ = sf.read(f, always_2d=True); return (x if x.shape[1] == 2 else np.repeat(x, 2, 1)).T.astype('f4')
def piece(x, t, d, n):
    """n values of the sound x between t - d/2 and t + d/2, smoothed to what n points can show."""
    m = max(int(d * SR / n), 1); a = int((t - d / 2) * SR); i = np.arange(a, a + n * m); y = np.where((i >= 0) & (i < len(x)), x[np.clip(i, 0, len(x) - 1)], 0).reshape(n, m); return y.mean(1)
def peaks(x, a, b, n):
    """The lowest and the highest value in each of n slices from a to b seconds."""
    e = np.linspace(a * SR, b * SR, n + 1).astype(int); lo, hi = np.zeros(n), np.zeros(n)
    for i in range(n):
        s = x[max(e[i], 0):max(e[i + 1], e[i] + 1, 0)]
        if len(s): lo[i], hi[i] = s.min(), s.max()
    return lo, hi
@lru_cache(None)
def loudness(name):
    """How loud it is, a hundred times a second, from 0 to about 1."""
    x = sound(name); h = SR // 100; n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); e = np.convolve(e, np.ones(5) / 5, 'same'); return e / (np.percentile(e[e > 1e-4], 95) if (e > 1e-4).any() else 1)
def loud(name, t): e = loudness(name); i = int(t * 100); return float(min(e[i], 1.4)) if 0 <= i < len(e) else 0.

# ---------------------------------------------------------------- ink and type
def hexc(c, a=1.):
    if isinstance(c, int): return c
    c = c.lstrip('#'); return skia.Color(int(c[:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(255 * clamp(a)))
def rgb(c): c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], 'f4')
def mix(c, d, u): v = rgb(c) * (1 - u) + rgb(d) * u; return '%02x%02x%02x' % tuple(int(round(x)) for x in v)
def fill(c, a=1., **k): return skia.Paint(AntiAlias=True, Color=hexc(c, a), **k)
def line(c, w, a=1., cap=skia.Paint.kRound_Cap, **k): return skia.Paint(AntiAlias=True, Color=hexc(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join, **k)
_f, _k = {}, []
def face(name, **axes):
    """A typeface from build/fonts; wght, wdth set the axes of a variable one."""
    key = name, tuple(sorted(axes.items()))
    if key not in _f:
        f = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{name}.ttf')); assert f, name
        if axes: V = skia.FontArguments.VariationPosition; c = V.Coordinates([V.Coordinate(int.from_bytes(k.encode(), 'big'), float(v)) for k, v in axes.items()]); a = skia.FontArguments(); a.setVariationDesignPosition(V(c)); _k.append((a, c)); f = f.makeClone(a)
        _f[key] = f
    return _f[key]
def font(name, size, **axes): f = skia.Font(face(name, **axes), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def text(c, tx, x, y, f, col, align=.5, track=0., a=1., blur=0., wave=None):
    """One line of type; align 0 left, 1 right; track = extra space between letters; wave(i) moves letter i up. Returns its width."""
    g = f.textToGlyphs(tx); ws = f.getWidths(g); L = sum(ws) + track * (len(g) - 1); p = fill(col, a)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    x0 = x - L * align; pos = []
    for i, w in enumerate(ws): pos.append(skia.Point(x0, y - (wave(i) if wave else 0))); x0 += w + track
    if g: b = skia.TextBlobBuilder(); b.allocRunPos(f, g, pos); c.drawTextBlob(b.make(), 0, 0, p)
    return L
def width(tx, f, track=0.): g = f.textToGlyphs(tx); return sum(f.getWidths(g)) + track * (len(g) - 1)
SANS = lambda size, w=600, wd=100: font('Archivo', size, wght=w, wdth=wd)
JOST = lambda size, w=600: font('Jost', size, wght=w)
HAN = lambda size, w=600: font('NotoSansSC', size, wght=w)
SONG = lambda size, w=700: font('NotoSerifSC', size, wght=w)
MONO = lambda size, w=600: font('JetBrainsMono', size, wght=w)
def poly(pts, close=False):
    p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in pts], close); return p
def smooth(pts, close=False):
    """A soft curve through points (Catmull-Rom)."""
    P = [tuple(map(float, q)) for q in pts]; n = len(P); p = skia.Path(); p.moveTo(*P[0]); g = (lambda i: P[i % n]) if close else (lambda i: P[min(max(i, 0), n - 1)])
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])
    if close: p.close()
    return p
def disc(c, x, y, r, col, a=1.): c.drawCircle(x, y, r, fill(col, a))
def ring(c, x, y, r, col, w=2., a=1.): c.drawCircle(x, y, r, line(col, w, a))
def rect(c, x, y, w, h, col, r=0., a=1., rot=0.):
    c.save(); c.translate(x + w / 2, y + h / 2); c.rotate(rot); R = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); c.drawRoundRect(R, r, r, fill(col, a)) if r else c.drawRect(R, fill(col, a)); c.restore()
def arc(c, x, y, r, a0, a1, col, w, a=1., cap=skia.Paint.kButt_Cap): c.drawArc(skia.Rect.MakeLTRB(x - r, y - r, x + r, y + r), a0, a1 - a0, False, line(col, w, a, cap))
def arrow(c, x0, y0, x1, y1, col, w=6., head=20., a=1.):
    th = math.atan2(y1 - y0, x1 - x0); L = math.hypot(x1 - x0, y1 - y0)
    if L < 2: return
    h = min(head, L); c.drawLine(x0, y0, x1 - math.cos(th) * h * .8, y1 - math.sin(th) * h * .8, line(col, w, a, skia.Paint.kButt_Cap)); c.drawPath(poly([(x1, y1), (x1 - h * math.cos(th - .5), y1 - h * math.sin(th - .5)), (x1 - h * math.cos(th + .5), y1 - h * math.sin(th + .5))], True), fill(col, a))

# ---------------------------------------------------------------- the line
def wiggle(c, y, x0, x1, y0, amp, col, w=5., a=1.):
    """Samples drawn as one line from x0 to x1 round y0."""
    n = len(y); X = np.linspace(x0, x1, n); c.drawPath(poly(np.stack([X, y0 - np.asarray(y) * amp], 1)), line(col, w, a))
def blocks(c, lo, hi, x0, x1, y0, amp, col, a=1., gap=0.):
    """A waveform as an editor shows it."""
    n = len(lo); X = np.linspace(x0, x1, n + 1); p = skia.Path()
    for i in range(n): t, b = y0 - max(hi[i] * amp, 1), y0 - min(lo[i] * amp, -1); p.addRect(skia.Rect.MakeLTRB(float(X[i]), float(t), float(X[i + 1] - gap), float(b)))
    c.drawPath(p, fill(col, a))
def spiral(c, x, y, r0, r1, turns, y_, amp, col, w=2., a=1., upto=1., rot=0.):
    """A groove from the outside in; y_ (samples) shakes it."""
    n = len(y_); u = np.linspace(0, upto, n); th = u * turns * TAU + rot; r = r1 + (r0 - r1) * u + y_ * amp; c.drawPath(poly(np.stack([x + r * np.cos(th), y + r * np.sin(th)], 1)), line(col, w, a))
def record(c, x, y, r, rot, label='e2452b', ink='141312', hole='efe6d2', shine=1., title=None, grooves=26):
    """A gramophone record seen from above."""
    disc(c, x, y, r, ink)
    for i in range(grooves): q = r * (.40 + .57 * i / grooves); ring(c, x, y, q, 'ffffff', max(r / 420, .6), .05 + .05 * ((i * 7) % 5 == 0))
    if shine:
        for th in (-52, 128): p = fill('ffffff'); p.setShader(skia.GradientShader.MakeSweep(x, y, [0x00FFFFFF, skia.Color(255, 255, 255, int(46 * shine)), 0x00FFFFFF], [0, .5, 1], skia.TileMode.kClamp, th - 24, th + 24)); q = skia.Path(); q.addCircle(x, y, r * .975); q.addCircle(x, y, r * .37); q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q, p)
    disc(c, x, y, r * .345, label); c.save(); c.translate(x, y); c.rotate(math.degrees(rot)); ring(c, 0, 0, r * .315, hole, max(r / 300, 1), .6)
    if title: z = r * .082 * min(1, r * .46 / width(title[0], JOST(r * .082, 700))); text(c, title[0], 0, -r * .16, JOST(z, 700), hole); text(c, title[1], 0, r * .20, HAN(r * .062, 600), hole)
    rect(c, -r * .25, -r * .012, r * .16, r * .024, hole, a=.75); rect(c, r * .09, -r * .012, r * .16, r * .024, hole, a=.75); c.restore(); disc(c, x, y, r * .026, hole)

# ---------------------------------------------------------------- photographs, printed
@lru_cache(64)
def photo(name, w, h, dark, light, crop=None, cell=5., angle=30., contrast=1.15, gamma=1., soft=.35):
    """An archive picture as a coarse halftone in two inks, w by h; crop = (x0, y0, x1, y1) as fractions."""
    im = cv2.imdecode(np.fromfile(str(HERE / f'build/pic/{name}.jpg'), 'u1'), cv2.IMREAD_GRAYSCALE).astype('f4') / 255
    if crop: a, b = im.shape; im = im[int(crop[1] * a):int(crop[3] * a), int(crop[0] * b):int(crop[2] * b)]
    a, b = im.shape; z = max(w / b, h / a); im = cv2.resize(im, (int(math.ceil(b * z)), int(math.ceil(a * z))), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); a, b = im.shape; im = im[(a - h) // 2:(a - h) // 2 + h, (b - w) // 2:(b - w) // 2 + w]
    lo, hi = np.percentile(im, (2, 98)); im = np.clip((im - lo) / (hi - lo + 1e-6), 0, 1) ** gamma; im = np.clip((im - .5) * contrast + .5, 0, 1); im = np.clip(im + .5 * (im - cv2.GaussianBlur(im, (0, 0), 3)), 0, 1)
    Y, X = np.mgrid[0:h, 0:w].astype('f4'); th = math.radians(angle); u = (X * math.cos(th) + Y * math.sin(th)) / cell; v = (-X * math.sin(th) + Y * math.cos(th)) / cell; s = .5 + .25 * (np.cos(TAU * u) + np.cos(TAU * v)); m = np.clip((im - s) * 2.6 + .5, 0, 1) * (1 - soft) + im * soft
    o = rgb(dark) * (1 - m[..., None]) + rgb(light) * m[..., None]; q = np.dstack([o, np.full((h, w), 255, 'f4')]).round().astype('u1'); return skia.Image.fromarray(q, colorType=skia.kRGBA_8888_ColorType)
@lru_cache(8)
def colour(name, w, h, crop=None):
    im = cv2.cvtColor(cv2.imdecode(np.fromfile(str(HERE / f'build/pic/{name}.jpg'), 'u1'), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGBA)
    if crop: a, b = im.shape[:2]; im = im[int(crop[1] * a):int(crop[3] * a), int(crop[0] * b):int(crop[2] * b)]
    a, b = im.shape[:2]; z = max(w / b, h / a); im = cv2.resize(im, (int(math.ceil(b * z)), int(math.ceil(a * z))), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); a, b = im.shape[:2]; return skia.Image.fromarray(np.ascontiguousarray(im[(a - h) // 2:(a - h) // 2 + h, (b - w) // 2:(b - w) // 2 + w]), colorType=skia.kRGBA_8888_ColorType)
def place(c, im, x, y, w=None, a=1., rot=0., frame=None, fw=14):
    """A picture with its centre at x, y; frame = the colour of a border."""
    z = (w or im.width()) / im.width(); c.save(); c.translate(x, y); c.rotate(rot); c.scale(z, z); w_, h_ = im.width(), im.height()
    if frame: c.drawRect(skia.Rect.MakeXYWH(-w_ / 2 - fw, -h_ / 2 - fw, w_ + 2 * fw, h_ + 2 * fw), fill(frame, a))
    c.drawImage(im, -w_ / 2, -h_ / 2, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True, Alphaf=clamp(a))); c.restore()
def label(c, tx, x, y, col, bg=None, align=0., size=22, a=1.):
    """The small line that says what a picture shows, and when."""
    f = SANS(size, 600, 88); w = width(tx, f, .4)
    if bg: rect(c, x - w * align - 10, y - size * .98, w + 20, size * 1.42, bg, a=a)
    text(c, tx, x, y, f, col, align, .4, a)

# ---------------------------------------------------------------- the dog
DOG = dict(coat='b5622d', dark='6f3517', pale='f4e6cd', nose='1a1412', eye='1a1412', tongue='e8667a')
def dog(c, x, y, z=1., ears=(0., 0.), tilt=0., look=(0., 0.), mouth=0., blink=0., brow=0., coat=None, phones=None, body=True, wag=0., t=0., bow=False):
    """The listener, from the front, sitting; x, y is the middle of the head. ears: 0 hangs, 1 stands up, for the left and the right of the picture."""
    K = {**DOG, **(coat or {})}; c.save(); c.translate(x, y); c.scale(z, z)
    if body:
        a = 28 * math.sin(wag) if wag else 0; c.save(); c.translate(120, 372); c.rotate(-38 + a); c.drawPath(smooth([(0, 0), (52, -34), (74, -108), (58, -150)]), line(K['coat'], 34)); c.drawPath(smooth([(70, -120), (58, -152)]), line(K['pale'], 30)); c.restore()
        c.drawPath(smooth([(-84, 96), (-134, 236), (-150, 392), (0, 412), (150, 392), (134, 236), (84, 96), (0, 60)], True), fill(K['coat'])); c.drawPath(smooth([(-50, 100), (-70, 222), (-46, 330), (0, 356), (46, 330), (70, 222), (50, 100), (0, 82)], True), fill(K['pale']))
        for s in (-1, 1): c.drawPath(smooth([(s * 96, 300), (s * 84, 368), (s * 90, 402), (s * 60, 416), (s * 28, 402), (s * 36, 360), (s * 40, 262)], True), fill(K['coat'])); c.drawOval(skia.Rect.MakeXYWH(s * 60 - 40, 380, 80, 40), fill(K['pale'])); [c.drawLine(s * 60 + d, 402, s * 60 + d, 416, line(K['dark'], 3)) for d in (-13, 13)]
        if not K.get('flat'): c.drawPath(smooth([(-88, 118), (0, 160), (88, 118)]), line('d8342a', 24)); disc(c, 0, 166, 17, 'e9b93f'); disc(c, 0, 170, 4, K['dark'])
    c.rotate(tilt)
    for s, e in ((-1, ears[0]), (1, ears[1])):      # an ear turns up from the corner of the head, and stretches as it does
        e = clamp(e, -.1, 1.15); c.save(); c.translate(s * 88, -84); c.scale(s, 1); th = lerp(112, -14, e); c.rotate(th); L = lerp(142, 168, e); w = lerp(50, 47, e)
        P = [(0, -w * .92), (0, 0)]; tip = lerp(26, -4, e); O = [(-w * .9, 8), (-w * 1.05, -L * .42), (-w * .45 + tip * .5, -L * .88), (tip, -L), (w * .55 + tip * .5, -L * .80), (w * 1.0, -L * .34), (w * .9, 10)]; c.drawPath(smooth(O, True), fill(K['dark'] if e < .5 else mix(K['dark'], K['coat'], ss(.5, .8, e))))
        if e > .35 and not K.get('flat'): I = [(q[0] * .56, q[1] * .80 - 8) for q in O]; c.drawPath(smooth(I, True), fill(mix(K['pale'], 'e39a86', .55), ss(.35, .7, e)))
        c.restore()
    c.drawPath(smooth([(-112, -46), (-92, -104), (-40, -126), (0, -129), (40, -126), (92, -104), (112, -46), (104, 26), (66, 78), (0, 96), (-66, 78), (-104, 26)], True), fill(K['coat']))
    c.drawPath(smooth([(-15, -128), (15, -128), (22, -62), (52, 4), (72, 46), (50, 86), (0, 102), (-50, 86), (-72, 46), (-52, 4), (-22, -62)], True), fill(K['pale']))
    if mouth > .02: m = 30 * mouth; c.drawPath(smooth([(-34, 66), (0, 60), (34, 66), (24, 72 + m), (0, 80 + m * 1.2), (-24, 72 + m)], True), fill('5a1f22')); c.drawPath(smooth([(-17, 72 + m * .4), (0, 66 + m * .4), (17, 72 + m * .4), (14, 80 + m * 1.35), (0, 86 + m * 1.55), (-14, 80 + m * 1.35)], True), fill(K['tongue']))
    c.drawPath(smooth([(-36, 60), (-18, 70), (0, 56), (18, 70), (36, 60)]), line(K['nose'], 6)); c.drawLine(0, 36, 0, 57, line(K['nose'], 6)); c.drawPath(smooth([(-29, 10), (0, 2), (29, 10), (17, 32), (0, 39), (-17, 32)], True), fill(K['nose'])); K.get('flat') or c.drawOval(skia.Rect.MakeXYWH(-15, 9, 15, 7), fill('ffffff', .35))
    for s in (-1, 1):
        ex, ey = s * 57 + look[0] * 7, -24 + look[1] * 6
        if blink > .5: c.drawPath(smooth([(s * 57 - 17, -22), (s * 57, -14), (s * 57 + 17, -22)]), line(K['eye'], 6))
        else: c.drawOval(skia.Rect.MakeXYWH(ex - 15, ey - 17 * (1 - blink), 30, 34 * (1 - blink)), fill(K['eye'])); K.get('flat') or disc(c, ex + 5, ey - 7, 5, 'ffffff')
        c.drawOval(skia.Rect.MakeXYWH(s * 56 - 13, -70 - 12 * brow, 26, 13), fill(K['pale']))
    if phones: c.drawPath(smooth([(-120, -30), (-112, -120), (-50, -168), (0, -178), (50, -168), (112, -120), (120, -30)]), line(phones, 17)); [(rect(c, s * 122 - 26, -66, 52, 92, phones, 22), rect(c, s * 122 - 13, -50, 26, 60, 'ffffff', 12, .25)) for s in (-1, 1)]
    if bow: [c.drawPath(poly([(0, 118), (s * 58, 92), (s * 58, 146)], True), fill('1a1412')) for s in (-1, 1)]; disc(c, 0, 119, 12, '1a1412')
    c.restore()
def walker(c, x, y, z, t, flip=1, coat=None, nose=0., ear=.2, speed=1.):
    """The dog from the side, walking; nose 0..1 puts its head down to sniff."""
    K = {**DOG, **(coat or {})}; c.save(); c.translate(x, y); c.scale(z * flip, z); p = t * 9 * speed; bob = 5 * math.sin(2 * p) * (speed > 0); c.translate(0, bob)
    for i, (lx, far) in enumerate(((-88, 1), (78, 1), (-104, 0), (96, 0))):
        a = 24 * math.sin(p + (0, math.pi, math.pi, 0)[i]) * (speed > 0); k = max(0, math.cos(p + (0, math.pi, math.pi, 0)[i])) * 14 * (speed > 0); col = mix(K['coat'], K['dark'], .55) if far else K['coat']; c.save(); c.translate(lx, 40); c.rotate(-a); c.drawPath(smooth([(0, -20), (4, 40), (-4, 96 - k)]), line(col, 32)); rect(c, -16, 92 - k, 44, 22, K['pale'], 11); c.restore()
    c.drawPath(smooth([(-128, -20), (-176, -62), (-188, -116 + 8 * math.sin(t * 14))]), line(K['coat'], 24)); c.drawPath(smooth([(-140, -36), (-120, -66), (0, -70), (104, -72), (140, -30), (124, 36), (40, 62), (-60, 54), (-128, 40)], True), fill(K['coat'])); c.drawPath(smooth([(116, -16), (112, 40), (30, 66), (-40, 58), (30, 40)], True), fill(K['pale']))
    c.save(); c.translate(122, -48); c.rotate(lerp(0, 62, nose)); c.drawPath(smooth([(-20, 30), (0, -30), (40, -66)]), line(K['coat'], 62)); c.drawLine(-16, 0, 34, 24, line('d8342a', 16)); c.translate(58, -78)
    c.drawPath(smooth([(-52, -6), (-30, -52), (24, -54), (50, -28), (104, -10), (112, 12), (90, 30), (30, 38), (-34, 36)], True), fill(K['coat'])); c.drawPath(smooth([(44, -20), (104, -10), (112, 12), (90, 30), (40, 36), (30, 10)], True), fill(K['pale'])); c.drawOval(skia.Rect.MakeXYWH(96, -20, 28, 22), fill(K['nose'])); disc(c, 32, -22, 7, K['eye']); disc(c, 34, -24, 2, 'ffffff')
    c.save(); c.translate(-22, -40); c.rotate(lerp(168, 10, ear) + 6 * math.sin(2 * p) * (speed > 0)); c.drawPath(smooth([(-26, 6), (-28, -44), (0, -92), (24, -44), (24, 6)], True), fill(K['dark'])); c.restore(); c.restore(); c.restore()

# ---------------------------------------------------------------- captions, and paper
def caption(c, q, a, S, size=36, y=(968, 1021)):
    """English over Chinese, in the inks of the sleeve."""
    for tx, f, yy, col in ((q['en'], lambda z: SANS(z, 560, 96), y[0], S['cap']), (q['zh'], lambda z: HAN(z, 500), y[1], S['cap2'])):
        z = size if yy == y[0] else size * .97; w = width(tx, f(z), .2)
        if w > 1660: z *= 1660 / w
        if S.get('halo'): [text(c, tx, W / 2, yy, f(z), S['halo'], .5, .2, a * .9, b) for b in (14, 14, 5)]
        text(c, tx, W / 2, yy, f(z), col, .5, .2, a)
def captions(c, t, S):
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] < t < q['end']: caption(c, q, min((t - q['start']) / .1, (q['end'] - t) / .1, 1.), S)
@lru_cache(4)
def paper(w, h, grain=1., seed=5):
    """The tooth of the board that a sleeve is printed on: fine grain, and a few soft clouds."""
    R = np.random.default_rng(seed); g = cv2.GaussianBlur(R.normal(0, 1, (h, w)).astype('f4'), (0, 0), .8); g /= g.std(); m = cv2.resize(R.normal(0, 1, (h // 60, w // 60)).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC); f = cv2.GaussianBlur(R.normal(0, 1, (h, w)).astype('f4'), (0, 0), sigmaX=5, sigmaY=.8); f /= f.std(); p = np.repeat((.013 * g + .004 * m + .006 * f)[..., None], 3, 2) * grain; return 1 + p, p * 26
def finish(a, grain=1.):
    """Ink on board."""
    p, q = paper(a.shape[1], a.shape[0], grain); return cv2.add(cv2.multiply(a[..., :3], p, dtype=cv2.CV_32F), q, dtype=cv2.CV_8U)

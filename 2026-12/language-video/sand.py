"""The table of sand: a height for every place, water, and the shadows of people who are not in the picture. Everything is drawn in units
of the table: x from -12.8 to 12.8, z from -7.2 (far) to 7.2 (near)."""
import math, functools
import cv2, numpy as np, skia
from cues import *
from gpu import GPU, look
MW, MH, K = 2048, 1152, 80.
def P(q, al=255, w=0., blend=False, cap=True):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*q, al))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blend: p.setBlendMode(skia.BlendMode.kPlus)
    return p
def spl(pts, close=True, k=1.):
    """A soft line through points; close joins the ends."""
    q = np.asarray(pts, 'f8'); n = len(q); p = skia.Path(); p.moveTo(*q[0]); I = range(n if close else n - 1); g = (lambda i: q[i % n]) if close else (lambda i: q[min(max(i, 0), n - 1)])
    for i in I: a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(*(b + (c - a) * k / 6), *(c - (d - b) * k / 6), *c)
    close and p.close(); return p
def poly(pts, close=False): p = skia.Path(); p.addPoly([skia.Point(float(a), float(b)) for a, b in pts], close); return p
def part(path, k):
    """The first share k of a line."""
    if k >= 1: return path
    m = skia.PathMeasure(path, False); o = skia.Path(); L = 0; tot = 0
    while True:
        tot += m.getLength()
        if not m.nextContour(): break
    m = skia.PathMeasure(path, False); left = tot * max(k, 0)
    while left > 0:
        l = m.getLength(); m.getSegment(0, min(l, left), o, True); left -= l
        if not m.nextContour(): break
    return o
class Layer:
    """A canvas in table units."""
    def __init__(s, n): s.a = np.zeros((MH, MW), 'u1'); s.f = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeA8(MW, MH), s.a, MW); s.c = s.f.getCanvas()
    def begin(s): s.a[:] = 0; s.c.restoreToCount(1); s.c.save(); s.c.resetMatrix(); s.c.translate(MW / 2, MH / 2); s.c.scale(K, K); return s.c
def blur(x, s): return cv2.GaussianBlur(x, (0, 0), s) if s > 0 else x
class Table(GPU):
    def __init__(s, w, h):
        super().__init__(w, h); s.tH = s.tex(MW, MH, 1, 'f4', True); s.tM = s.tex(MW, MH, 4, 'f1', True); s.l, s.m, s.sh = Layer(0), Layer(0), Layer(0); s.H = np.zeros((MH, MW), 'f4'); s.f = 0
        y, x = np.mgrid[0:MH, 0:MW].astype('f4'); s.X, s.Z = (x + .5 - MW / 2) / K, (y + .5 - MH / 2) / K
    def begin(s, base=None):
        s.air = None; s.H[:] = 0 if base is None else base; s.sm = np.zeros((MH, MW), 'f4'); s.mc = s.m.begin(); s.sc = s.sh.begin(); return s
    # ---- height
    def mask(s, f, pad):
        """What f draws, as a picture between 0 and 1, and the part of the table that it concerns."""
        f(s.l.begin()); s.l.f.flushAndSubmit(); a = s.l.a; y = np.flatnonzero(a.max(1))
        if not len(y): return None, None
        x = np.flatnonzero(a[y[0]:y[-1] + 1].max(0)); q = np.s_[max(y[0] - pad, 0):y[-1] + pad + 1, max(x[0] - pad, 0):x[-1] + pad + 1]; return a[q].astype('f4') * (1 / 255), q
    def carve(s, f, depth=.13, soft=2.2, rim=.35, smooth=1.):
        """Whatever f draws is pushed into the sand; what was there goes to the sides."""
        a, q = s.mask(f, int(soft * 10) + 3)
        if q is None: return
        i, j = blur(a, soft), blur(a, soft * 3.2); s.H[q] += depth * rim * 1.6 * np.maximum(j - i * .9, 0) - depth * i; s.sm[q] = np.maximum(s.sm[q], np.minimum(j * 1.6, 1) * smooth)
    def raise_(s, f, height=.3, soft=5., smooth=1.):
        a, q = s.mask(f, int(soft * 3.2) + 3)
        if q is None: return
        a = blur(a, soft); s.H[q] += height * a; s.sm[q] = np.maximum(s.sm[q], np.minimum(a * 1.5, 1) * smooth)
    def line(s, path, w=.10, depth=.13, k=1., soft=2.2, rim=.35): k > 0 and s.carve(lambda c: c.drawPath(part(path, k), P((255, 255, 255), w=w)), depth, soft, rim)
    def ridge(s, path, w=.16, height=.22, k=1., soft=4.): k > 0 and s.raise_(lambda c: c.drawPath(part(path, k), P((255, 255, 255), w=w)), height, soft)
    def text(s, c, tx, x, z, size, f='MaShan', wt=None, align=.5, squash=1.38):
        """Letters lying on the table, a little stretched away from us, so that they look right from where we sit."""
        fo = font(f, 100, wt); g = fo.textToGlyphs(tx); ws = fo.getWidths(g); q = -sum(ws) * align; c.save(); c.translate(x, z); c.scale(size / 100, size / 100 * squash)
        for a, w in zip(g, ws): p = fo.getPath(a); p and not p.isEmpty() and (p.offset(q, 0), c.drawPath(p, P((255, 255, 255)))); q += w
        c.restore(); return sum(ws) * size / 100
    def write(s, tx, x, z, size, f='MaShan', wt=None, depth=.13, k=1., up=False, align=.5, soft=None, squash_=1.38):
        """Words, pushed in or standing up; k uncovers them from the left."""
        if k <= 0: return
        def g(c):
            if k < 1: fo = font(f, 100, wt); w = fo.measureText(tx) * size / 100; x0 = x - w * align; c.clipRect(skia.Rect(x0 - .3, -9, x0 - .1 + (w + .4) * k, 9))
            s.text(c, tx, x, z, size, f, wt, align, squash_)
        s.raise_(g, depth, soft or 2.6) if up else s.carve(g, depth, soft or 1.6)
    def bump(s, x, z, r, h): s.H += h * np.exp(-((s.X - x) ** 2 + (s.Z - z) ** 2) / (r * r))
    # ---- water and shadows
    def water(s, path, w=0., al=255): s.mc.drawPath(path, P((255, 255, 255), al, w, True))
    def shadow(s, f, x, z, size=1., al=235, lean=None, kx=1.):
        """f(canvas, paint) draws an upright figure, feet at 0, one unit high being one unit of height. It falls away from the sun."""
        d = -np.array((s.sun[0], s.sun[2])); l = np.hypot(*d); d = d / l; g = 1.5 if lean is None else lean; m = skia.Matrix(); m.setAll(size * kx, -d[0] * .5 * g * size, x, 0, -d[1] * g * size, z, 0, 0, 1); s.sc.saveLayerAlpha(skia.Rect(x - 3.4 * size, z - 4.4 * size, x + 3.6 * size, z + 1.1 * size), int(al)); s.sc.concat(m); f(s.sc, P((255, 255, 255))); s.sc.restore()
    # ---- the picture
    def light(s, az=117., el=14., sunc=(6.4, 3.9, 1.9), skyc=(.20, .27, .44), sandc=(.74, .52, .32)): a, e = math.radians(az), math.radians(el); s.sun = np.array((math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); s.lit = dict(sun=s.sun, sunc=sunc, skyc=skyc, sandc=sandc)
    def show(s, t, eye=(0, 9.2, 10.2), to=(0, 0, .1), fov=62., sea=-9., rip=1., haze=1., glint=1., soft=2.6, roll=0., wind=0., expo=.52, **lens):
        s.m.f.flushAndSubmit(); s.sh.f.flushAndSubmit(); g = cv2.GaussianBlur(s.sh.a, (0, 0), soft) if s.sh.a.any() else s.sh.a; m = np.dstack([s.m.a, g, (np.minimum(s.sm, 1) * 255 + .5).astype('u1'), np.zeros_like(g) if s.air is None else s.air]); s.tH.write(np.ascontiguousarray(s.H)); s.tH.build_mipmaps(); s.tM.write(m.tobytes()); s.tM.build_mipmaps(); cam = look(eye, to, fov, s.w / s.h, roll)
        s.shoot(lambda f, j: s.run('sand', f, (s.tH, s.tM), jit=j, res=(s.w, s.h), S=(MW / K, MH / K), t=t, sea=sea, rip=rip, haze=haze, glint=glint, wind=wind, **s.lit, **cam), 2 if s.w > 1000 else 1); D = float(np.linalg.norm(np.subtract(eye, to))); return s.develop(s.f, focus=D, aper=lens.pop('aper', .010), vign=.55, bloom=.6, expo=expo, sat=1.04, grain=.004, **lens)
# ------------------------------------------------------------------ speech as sand
@functools.lru_cache(None)
def spectrum(name='voice'):
    """100 pictures a second of how loud each pitch is: 72 bands from 90 to 6000 Hz, between 0 and 1."""
    import soundfile as sf
    a, sr = sf.read(HERE / f'build/{name}.wav'); a = a if a.ndim == 1 else a.mean(1); a = np.append(a, np.zeros(sr)); hop, n = sr // 100, 2048 if sr > 30000 else 1024; m = len(a) // hop; fr = np.fft.rfftfreq(n, 1 / sr); e = np.geomspace(90, 6000, 73); W_ = np.stack([np.clip(1 - np.abs(np.log(np.maximum(fr, 1) / math.sqrt(e[i] * e[i + 1]))) / math.log(e[1] / e[0]) / max(1., 1.6 * fr[1] / (e[i + 1] - e[i])), 0, 1) for i in range(72)]); W_ /= np.maximum(W_.sum(1, keepdims=True), 1e-6); w = np.hanning(n); o = np.zeros((m, 72), 'f4')
    for i in range(0, m, 512): j = np.arange(i, min(i + 512, m)); x = np.stack([np.pad(a[max(k * hop - n // 2, 0):k * hop + n // 2], (max(n // 2 - k * hop, 0), 0))[:n] if k * hop + n // 2 <= len(a) else np.zeros(n) for k in j]); o[i:i + len(j)] = np.abs(np.fft.rfft(x * w)) @ W_.T
    d = 20 * np.log10(o + 1e-6); d += np.linspace(0, 20, 72); top = np.percentile(d, 99.7); return np.clip((d - top + 42) / 42, 0, 1.1)

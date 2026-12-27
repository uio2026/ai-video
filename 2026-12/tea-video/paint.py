"""The painter: a cobalt brush, borders, people, animals, ships and a map. Everything is density: 0 is bare glaze, 1 is as dark as cobalt gets."""
from kiln import *
import skia
pi = math.pi; sin, cos = math.sin, math.cos; hop = lambda u: max(sin(pi * min(max(u, 0), 1)), 0); r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); TW, TH = 2048, 1536; PW, PH = 1600, 1018
_sk = {}
def tface(n, w=None):
    if (n, w) not in _sk:
        t = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{n}.ttf'))
        if w: a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)]); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c)); _sk['keep', n, w] = (a, c); t = t.makeClone(a)
        _sk[n, w] = t
    return _sk[n, w]
class Cobalt:
    def __init__(s, cv): s.c = cv
    def at(s, x=0, y=0, k=1., sy=None, rot=0.): s.c.save(); s.c.translate(x, y); s.c.rotate(math.degrees(rot)); s.c.scale(k, abs(k) if sy is None else sy); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.c.restore()
    def path(s, P, close=True, smooth=True):
        if isinstance(P, skia.Path): return P
        q = skia.Path(); P = [tuple(map(float, v)) for v in P]; m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if smooth and close and len(P) > 3: q.moveTo(*m(P[-1], P[0])); [q.quadTo(*P[i], *m(P[i], P[(i + 1) % len(P)])) for i in range(len(P))]; q.close(); return q
        q.moveTo(*P[0])
        if smooth and len(P) > 2: [q.quadTo(*P[i], *m(P[i], P[i + 1])) for i in range(1, len(P) - 1)]; q.lineTo(*P[-1])
        else: [q.lineTo(*v) for v in P[1:]]
        close and q.close(); return q
    def _p(s, d, w=0): p = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, int(255 * min(max(d, 0), 1)))); w and (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(w), p.setStrokeCap(skia.Paint.kRound_Cap), p.setStrokeJoin(skia.Paint.kRound_Join)); return p
    def wash(s, P, d=.35, smooth=True, erase=True, fade=None):
        """A wash; fade=(x0, y0, x1, y1) lets it run out from the first point to the second."""
        q = s.path(P, True, smooth); erase and s.c.drawPath(q, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        if d: p = s._p(1. if fade else d); fade and p.setShader(skia.GradientShader.MakeLinear([skia.Point(*fade[:2]), skia.Point(*fade[2:])], [skia.Color(0, 0, 0, int(255 * d)), skia.Color(0, 0, 0, int(255 * d * .12))])); s.c.drawPath(q, p)
    def shape(s, P, d=0., w=5., ink=.9, smooth=True, fade=None): s.wash(P, d, smooth, True, fade); w and s.c.drawPath(s.path(P, True, smooth), s._p(ink, w))
    def line(s, P, w=5., d=.9, smooth=True): s.c.drawPath(s.path(P, False, smooth), s._p(d, w))
    def stroke(s, P, w=9., d=.95, taper=(.35, .1)):
        """One stroke of a pointed brush: it swells and runs out."""
        P = np.array(P, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t /= max(t[-1], 1e-6); u = np.linspace(0, 1, 26); from scipy.interpolate import PchipInterpolator
        q = PchipInterpolator(t, P)(u) if len(P) > 2 else P[0] + (P[-1] - P[0]) * u[:, None]; g = np.gradient(q, axis=0); n = np.stack([-g[:, 1], g[:, 0]], 1) / np.maximum(np.hypot(*g.T), 1e-6)[:, None]; k = (np.interp(u, (0, .25, .7, 1), (taper[0], 1, .85, taper[1])) * w / 2)[:, None]; s.c.drawPath(s.path([*map(tuple, q + n * k), *map(tuple, (q - n * k)[::-1])], True, False), s._p(d))
    def dot(s, x, y, r, d=.9, ry=None): s.c.drawOval(skia.Rect.MakeLTRB(x - r, y - (ry or r), x + r, y + (ry or r)), s._p(d))
    def oval(s, x, y, rx, ry=None, d=0., w=5., rot=0., ink=.9): ry = ry or rx; s.shape([(x + rx * cos(a) * cos(rot) - ry * sin(a) * sin(rot), y + rx * cos(a) * sin(rot) + ry * sin(a) * cos(rot)) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], d, w, ink)
    def rect(s, x, y, w_, h_, d=0., w=5.): s.shape([(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)], d, w, smooth=False)
    def fill(s, P, kind, d=.6, k=26., smooth=True):
        """Clip to a shape and cover it with a pattern."""
        s.c.save(); q = s.path(P, True, smooth); s.c.clipPath(q, skia.ClipOp.kIntersect, True); b = q.getBounds(); x0, x1, y0, y1 = b.left(), b.right(), b.top(), b.bottom()
        for j in range(int((y1 - y0) / k) + 3):
            for i in range(int((x1 - x0) / k) + 3):
                x, y = x0 + (i - 1 + .5 * (j % 2)) * k, y0 + (j - 1) * k
                if kind == 'coin': s.line([(x + k * .42 * cos(a), y + k * .42 * sin(a)) for a in np.linspace(0, 2 * pi, 10)], k * .09, d); s.dot(x, y, k * .10, d)
                if kind == 'scale': s.line([(x + k * .55 * cos(a), y - k * .55 * sin(a) + k * .3) for a in np.linspace(0, pi, 8)], k * .10, d); s.line([(x + k * .30 * cos(a), y - k * .30 * sin(a) + k * .3) for a in np.linspace(0, pi, 6)], k * .07, d)
                if kind == 'dots': s.dot(x, y, k * .16, d)
                if kind == 'flower': [s.dot(x + k * .2 * cos(a), y + k * .2 * sin(a), k * .11, d) for a in np.linspace(0, 2 * pi, 5, endpoint=False)]
                if kind == 'check': (i + j) % 2 and s.wash([(x, y), (x + k, y), (x + k, y + k), (x, y + k)], d, False, False)
                if kind == 'hex': s.line([(x + k * .5 * cos(a + pi / 6), y + k * .5 * sin(a + pi / 6)) for a in np.linspace(0, 2 * pi, 7)], k * .07, d, False); s.dot(x, y, k * .12, d)
        s.c.restore()
    def text(s, tx, x, y, z, f='brush', d=.95, an='m', rot=0.):
        ft = skia.Font(tface(*{'brush': ('Brush', None), 'en': ('Text', None), 'zh': ('NotoSerifSC', 700)}[f]), z); L = ft.measureText(tx); x -= {'l': 0, 'm': L / 2, 'r': L}[an]
        if rot: s.c.save(); s.c.rotate(math.degrees(rot), x + L / 2, y)
        s.c.drawString(tx, x, y, ft, s._p(d)); rot and s.c.restore(); return L
_cv = np.zeros((TH, TW, 4), 'u1')
def canvas(fn, w=PW, h=PH):
    """Draw with fn(brush) on a w x h field and return the density as a texture."""
    _cv[:] = 255; sf = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(TW, TH, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), _cv); c = sf.getCanvas(); c.scale(TW / w, TH / h); fn(Cobalt(c)); sf.flushAndSubmit(); return 255 - _cv[..., 1]
# ---- ornament
def curls(b, x, y, k=1., d=.9, flip=1, n=3):
    for i in range(n): b.stroke([(x + flip * (i * 46 + 26 * cos(a) * (1 - a / 9)) * k, y + (26 * sin(a) * (1 - a / 9)) * k) for a in np.linspace(0, 5.2, 14)], 7 * k, d)
def cloud(b, x, y, k=1., d=.35, flip=1):
    with b.at(x, y, k * flip, k): b.shape([(-150, 14), (-160, -24), (-118, -46), (-84, -34), (-66, -84), (-8, -96), (34, -66), (52, -40), (98, -58), (140, -30), (150, 0), (240, 6), (310, 24), (200, 34), (0, 40), (-100, 38)], d, 5, fade=(0, -90, 0, 40)); [b.stroke([(cx + r * (1 - i / 15) * cos(i * .55 + 2.6), cy + r * (1 - i / 15) * sin(i * .55 + 2.6)) for i in range(13)], 6) for cx, cy, r in ((-112, -6, 26), (-20, -42, 38), (92, -14, 26))]
def lotus(b, x, y, k=1.):
    with b.at(x, y, k): [b.shape([(0, 0), (sx * 34 - 26, -30), (sx * 62, -92), (sx * 34 + 26, -30)], .55, 4, fade=(sx * 60, -90, 0, 0)) for sx in (-1.4, 1.4, -.8, .8, 0)]; [b.stroke([(s * 30, 6), (s * 90, 30), (s * 130, -6), (s * 112, -40), (s * 88, -16)], 9) for s in (-1, 1)]
def vase_tile(b):
    """One third of the vase, repeated three times: 1600 wide, 1630 high. A window with a cusped frame is left bare in it."""
    W_, H_ = 1600, 1630; Y = lambda h: H_ * (1 - h / VASE_H)
    b.fill([(0, Y(2.52)), (W_, Y(2.52)), (W_, Y(.68)), (0, Y(.68))], 'scale', .62, 50, False); F = lambda m: frame(Y(2.40) - m, Y(.80) + m, 160 - m, 1440 + m); b.wash(F(30), 0, True); b.shape(F(26), .85, 0); b.shape(F(12), 0, 4); b.shape(F(2), 0, 0)
    for h, w, d in ((2.56, 9, .95), (2.52, 4, .8), (.68, 4, .8), (.63, 9, .95), (3.12, 10, .95), (2.93, 6, .9), (.05, 12, .95), (.16, 5, .9)): b.line([(0, Y(h)), (W_, Y(h))], w, d, False)
    for i in range(4): x = 200 + 400 * i; b.shape([(x - 190, Y(2.92)), (x + 190, Y(2.92)), (x + 170, Y(2.80)), (x + 90, Y(2.74)), (x + 60, Y(2.62)), (x, Y(2.585)), (x - 60, Y(2.62)), (x - 90, Y(2.74)), (x - 170, Y(2.80))], .75, 5, fade=(x, Y(2.6), x, Y(2.95))); b.stroke([(x - 60, Y(2.82)), (x, Y(2.70)), (x + 60, Y(2.82))], 8, .2)
    for i in range(8): x = 100 + 200 * i; b.shape([(x - 92, Y(.20)), (x - 92, Y(.40)), (x - 50, Y(.56)), (x, Y(.61)), (x + 50, Y(.56)), (x + 92, Y(.40)), (x + 92, Y(.20))], .12, 6, smooth=True); b.shape([(x - 62, Y(.22)), (x - 62, Y(.38)), (x, Y(.53)), (x + 62, Y(.38)), (x + 62, Y(.22))], .8, 0); b.stroke([(x, Y(.24)), (x, Y(.46))], 9, .0)
    for i in range(16): x = 50 + 100 * i; b.stroke([(x - 40, Y(3.0)), (x - 10, Y(3.08)), (x + 20, Y(2.98)), (x + 44, Y(3.05))], 9)
def frame(y0, y1, x0, x1):
    """The outline of the window: long sides, and corners that dent twice."""
    c, P = 74, []; q = [(x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)]; path = skia.Path()
    for i, (x, y, sx, sy) in enumerate(q):
        a, b_ = ((x, y + sy * c), (x + sx * c, y)) if i % 2 == 0 else ((x + sx * c, y), (x, y + sy * c)); m = (x + sx * c * .42, y + sy * c * .42); (path.moveTo if i == 0 else path.lineTo)(*a); path.quadTo(*((x + sx * c * .55, y + sy * c * 1.05) if i % 2 == 0 else (x + sx * c * 1.05, y + sy * c * .55)), *m); path.quadTo(*((x + sx * c * 1.05, y + sy * c * .55) if i % 2 == 0 else (x + sx * c * .55, y + sy * c * 1.05)), *b_)
    path.close(); return path
def clipwin(b, W_=PW, H_=PH): b.c.clipPath(frame(8, H_ - 8, 8, W_ - 8), skia.ClipOp.kIntersect, True)
def leafspray(b, x, y, k=1., t=0., n=5, seed=1):
    R = r_(seed); b.stroke([(x, y), (x + 60 * k, y - 60 * k), (x + 170 * k, y - 90 * k)], 9 * k)
    for i in range(n): u = i / (n - 1); a = -.9 + .5 * R.random() + .06 * sin(t * 2 + i); px, py = x + 170 * k * u, y - 100 * k * u ** .6; teal(b, px, py, k * (.8 + .4 * R.random()), a if i % 2 else a + 1.6)
def teal(b, x, y, k=1., rot=0., d=.75, w=4.):
    """A tea leaf."""
    with b.at(x, y, k, k, rot): b.shape([(0, 0), (26, -26), (74, -30), (124, 0), (74, 24), (26, 20)], d, w, fade=(0, 0, 130, 0)); b.line([(0, 0), (60, -4), (118, 0)], 3.4, .95); [b.line([(28 + 24 * i, -2), (42 + 24 * i, s * 15)], 2.4, .8) for i in range(4) for s in (-1, 1)]
def blossom(b, x, y, k=1.): [b.shape([(x, y), (x + 40 * k * cos(a - .5), y + 40 * k * sin(a - .5)), (x + 62 * k * cos(a), y + 62 * k * sin(a)), (x + 40 * k * cos(a + .5), y + 40 * k * sin(a + .5))], .10, 4) for a in np.linspace(.3, 2 * pi + .3, 6, endpoint=False)]; [b.dot(x + 15 * k * cos(a), y + 15 * k * sin(a), 5 * k) for a in np.linspace(0, 2 * pi, 7, endpoint=False)]
def hills(b, y, x=0., n=5, h=190, d=.45, w=420, seed=0):
    R = r_(seed, 9)
    for i in range(n): cx = (i * w * .82 + x) % (n * w * .82) - 140; hh = h * R.uniform(.7, 1.1); b.shape([(cx - w * .6, y + 60), (cx - w * .36, y - hh * .3), (cx - w * .16, y - hh * .86), (cx, y - hh), (cx + w * .14, y - hh * .74), (cx + w * .32, y - hh * .42), (cx + w * .6, y + 60)], d, 5, fade=(cx, y - hh, cx, y)); [b.stroke([(cx + q * w * .1, y - hh * (.78 - .12 * abs(q))), (cx + q * w * .1 - 14, y - hh * .45), (cx + q * w * .1 + 6, y - hh * .2)], 7, .75) for q in (-1, 0, 1)]
def waves(b, y, t=0., rows=4, x0=0, x1=PW, r=54, d=.8):
    for j in range(rows):
        for i in range(int((x1 - x0) / (2 * r)) + 2): cx = x0 + i * 2 * r + (r if j % 2 else 0) - r + 9 * sin(t * 1.4 + j); cy = y + 22 + j * r * .66 + 5 * sin(t * 2 + i * .8 + j); q = [(cx + r * cos(a), cy - r * .8 * sin(a)) for a in np.linspace(0, pi, 11)]; b.shape(q + [(cx - r, cy + 30), (cx + r, cy + 30)], .30 if (i + j) % 3 else .05, 4, d, False); b.line([(cx + r * .6 * cos(a), cy - r * .46 * sin(a)) for a in np.linspace(.1, pi - .1, 8)], 3.4, d)
def ground(b, y, x=0.): b.stroke([(0, y), (300, y - 8), (800, y + 6), (1200, y - 6), (PW, y + 4)], 8, .85, (1, 1)); [b.stroke([((i * 173 + x) % (PW + 80) - 40 + 8 * j, y + 22 + (i * 31) % 50), ((i * 173 + x) % (PW + 80) - 36 + 12 * j, y + 6 + (i * 31) % 50)], 4) for i in range(13) for j in range(3)]
def tree(b, x, y, k=1., t=0., d=.6, seed=0, big=False):
    R = r_(seed, 5); b.shape([(x - 26 * k, y), (x - 14 * k, y - 150 * k), (x - 40 * k, y - 260 * k), (x + 2 * k, y - 220 * k), (x + 46 * k, y - 280 * k), (x + 16 * k, y - 140 * k), (x + 28 * k, y)], .5, 5)
    for i in range(9): a = i * 2.4; px, py = x + 120 * k * cos(a) * (.4 + .6 * (i / 9)), y - 310 * k + 80 * k * sin(a); b.oval(px + 4 * sin(t * 1.5 + i), py, 78 * k, 54 * k, d * R.uniform(.5, 1.), 4); [b.stroke([(px + R.uniform(-50, 50) * k, py + R.uniform(-30, 30) * k), (px + R.uniform(-50, 50) * k, py + R.uniform(-30, 30) * k)], 6 * k, .9) for _ in range(3)]
def steam(b, x, y, t, k=1., n=3, d=.45): [b.stroke([(x + (i - (n - 1) / 2) * 34 * k + 16 * k * sin(v * 5 - t * 3 + i * 1.7) * v, y - 190 * k * v) for v in np.linspace(0, 1, 12)], 11 * k, d, (.9, .0)) for i in range(n)]
def teacup(b, x, y, k=1., d=.12, tea=.6, saucer=True):
    with b.at(x, y, k): saucer and b.oval(0, 6, 150, 20, .3, 5); b.shape([(-110, -120), (110, -120), (92, -40), (50, 0), (-50, 0), (-92, -40)], d, 6); b.oval(0, -120, 110, 24, tea, 5); [b.stroke([(q - 24, -60), (q, -84), (q + 24, -60), (q + 6, -46)], 8) for q in (-50, 10, 60)]
def teapot(b, x, y, k=1., t=0., lid=0., d=.25, flip=1):
    with b.at(x, y, k * flip, k): b.line([(96, -130), (170, -150), (176, -70), (104, -50)], 17, .9); b.shape([(-90, -120), (-150, -140), (-190, -190), (-170, -198), (-126, -160), (-92, -96), (-90, -60)], d, 5); b.shape([(-60, -180), (60, -180), (120, -110), (96, -24), (40, 0), (-40, 0), (-96, -24), (-120, -110)], d, 6); [b.stroke([(q - 40, -70), (q, -120), (q + 40, -70), (q + 14, -50)], 10) for q in (-30, 40)]; b.at(0, -lid, 1., None, -.02 * lid * .1); b.shape([(-62, -178), (62, -178), (40, -206), (0, -214), (-40, -206)], .6, 5); b.oval(0, -226, 13, 13, .8, 4); b.__exit__()
def chest(b, x, y, k=1., rot=0., tx='茶'):
    with b.at(x, y, k, k, rot): b.rect(-60, -90, 120, 90, .28, 5); b.line([(-60, -45), (60, -45)], 4); tx and (b.wash([(-32, -76), (32, -76), (32, -14), (-32, -14)], 0, False), b.text(tx, 0, -24, 62))
# ---- people. They face the viewer's left unless flipped; the origin is between the feet and a grown person is about 400 high.
def man(b, x, y, k=1., t=0., robe=.5, pat=None, hat=None, flip=1, arms=None, beard=0., walk=None, talk=0., load=None, look=(-4, 0), lid=0., long_=True, trousers=.15, rot=0., hold=None, smile=1., face=0., brow=0.):
    with b.at(x, y, k * flip, k, rot):
        ph = walk or 0.; A = arms or [((-34, -240), (-78, -180)), ((36, -240), (70, -176))]; fold = 6 * sin(t * 3)
        for s in (1, -1): q = sin(ph + (0 if s > 0 else pi)) * 30 if walk is not None else 16 * s; l = max(cos(ph + (0 if s > 0 else pi)), 0) * 18 if walk is not None else 0; b.shape([(-20 + 8 * s, -120), (20 + 8 * s, -120), (q + 16, -20 - l), (q - 16, -20 - l)], trousers, 4); b.shape([(q + 18, -26 - l), (q - 16, -26 - l), (q - 40, -6 - l), (q - 40, 3 - l), (q + 18, 3 - l)], .9, 3)
        load == 'back' and porter(b)
        def arm(S, Hd): a, c = np.array(S, float), np.array(Hd, float); v = c - a; L = max(np.hypot(*v), 1); u = v / L; n = np.array((-u[1], u[0])); b.oval(*(c + u * 8), 11, 11, .04, 4); b.shape([tuple(a + n * 18), tuple((a + c) / 2 + n * 24), tuple(c + n * 26), tuple(c - n * 20), tuple((a + c) / 2 - n * 16), tuple(a - n * 18)], robe, 5)
        arm(*A[1]); hem = -30 if long_ else -96; P = [(-34, -262), (34, -262), (56, -190), (66 + fold, hem), (0, hem + 12), (-66 + fold, hem), (-56, -190)]; b.shape(P, robe, 6, fade=(0, hem, 0, -270)) if not pat else (b.shape(P, .08, 0), b.fill(P, pat, .7, 30), b.c.drawPath(b.path(P), b._p(.95, 6))); b.stroke([(-20, -258), (6, -206), (-4, hem + 6)], 7); b.shape([(-52, -182), (52, -182), (54, -164), (-54, -164)], .9, 3); arm(*A[0]); hold and hold(b, A[0][1])
        with b.at(0, -304):
            b.shape([(0, -46), (-36, -36), (-42, 0), (-30, 34), (0, 48), (30, 34), (42, 0), (36, -36)], face, 5.5)
            for s in (-1, 1): (b.line([(s * 15 - 8 + look[0], -2), (s * 15 + look[0], 3), (s * 15 + 8 + look[0], -2)], 4) if lid else b.dot(s * 15 + look[0], -2 + look[1], 4.6)); b.stroke([(s * 25 + look[0] * .6, -14 - 3 * brow), (s * 14 + look[0] * .6, -18), (s * 6 + look[0] * .6, -15 + 5 * brow)], 5)
            b.line([(look[0] - 3, 4), (look[0] - 7, 14), (look[0], 15)], 3.4); (b.oval(look[0], 27, 7, 3 + 9 * talk, .7, 3) if talk > .05 else b.line([(look[0] - 10, 25), (look[0], 25 + 5 * smile), (look[0] + 10, 25)], 3.6))
            if beard: b.shape([(-30, 18), (-18, 36), (18, 36), (30, 18), (20, 60 * beard + 20), (0, 96 * beard + 20), (-20, 60 * beard + 20)], .22, 4); [b.stroke([(q, 40), (q * .5, 40 + 50 * beard)], 4, .7) for q in (-14, 0, 14)]
            HATS[hat](b, t) if hat else None
        load == 'pole' and (b.line([(-150, -276), (0, -288), (150, -276)], 8), [(b.line([(q, -276), (q - 30, -180)], 3), b.line([(q, -276), (q + 30, -180)], 3), b.shape([(q - 44, -184), (q + 44, -184), (q + 36, -110), (q - 36, -110)], .35, 5)) for q in (-150, 150)])
def porter(b): [b.shape([(26 + 8 * (i % 2), -170 - 40 * i), (150 + 8 * (i % 2), -180 - 40 * i), (150 + 8 * (i % 2), -216 - 40 * i), (26 + 8 * (i % 2), -206 - 40 * i)], .45 if i % 2 else .25, 5, smooth=False) for i in range(6)]; b.line([(24, -160), (24, -420)], 8); b.line([(20, -260), (-20, -230)], 9)
def _bun(b, t): b.shape([(-40, -20), (-42, -46), (0, -62), (42, -46), (40, -20), (0, -36)], .92, 4); b.oval(0, -68, 16, 14, .92, 4)
def _scholar(b, t): b.shape([(-44, -24), (-46, -60), (-26, -92), (26, -92), (46, -60), (44, -24), (0, -34)], .85, 4); [b.stroke([(s * 40, -40), (s * 84, -34 + 6 * sin(t * 3)), (s * 104, 0 + 6 * sin(t * 3))], 9) for s in (-1, 1)]
def _crown(b, t): b.shape([(-42, -24), (-46, -70), (46, -70), (42, -24)], .7, 5, smooth=False); b.shape([(-76, -72), (76, -72), (80, -86), (-80, -86)], .92, 4, smooth=False); [b.line([(s * (60 - 14 * i), -72), (s * (60 - 14 * i) + 3 * sin(t * 4 + i), -40)], 3.4) for i in range(3) for s in (-1, 1)]
def _monk(b, t): [b.dot(q, -34, 3) for q in (-10, 0, 10)]
def _fur(b, t): b.shape([(-52, -16), (-56, -44), (-34, -70), (34, -70), (56, -44), (52, -16), (0, -30)], .5, 5); [b.stroke([(q, -22), (q + 4, -40)], 6) for q in range(-46, 50, 12)]; b.shape([(-26, -68), (0, -104), (26, -68)], .85, 4)
def _turban(b, t): b.shape([(-46, -18), (-54, -48), (-26, -76), (26, -76), (54, -48), (46, -18), (0, -32)], .30, 5); [b.stroke([(-46 + 10 * i, -24 - 4 * i), (0, -56 + 6 * i), (48 - 8 * i, -30 - 8 * i)], 6) for i in range(3)]
def _dutch(b, t): b.shape([(-86, -26), (86, -26), (70, -36), (-70, -36)], .92, 4); b.shape([(-36, -34), (-28, -96), (28, -96), (36, -34)], .85, 4); b.rect(-38, -48, 76, 12, .1, 3); b.stroke([(-40, 38), (0, 52), (40, 38)], 20, .15)
def _wig(b, t): [b.oval(s * 44, -10 + 30 * i, 22, 20, .20, 4) for s in (-1, 1) for i in range(4)]; b.shape([(-46, -10), (-50, -50), (0, -78), (50, -50), (46, -10), (0, -30)], .22, 5); [b.stroke([(-34 + 17 * i, -26), (-28 + 16 * i, -60)], 5) for i in range(5)]
def _tricorn(b, t): b.shape([(-78, -30), (0, -46), (78, -30), (40, -76), (0, -90), (-40, -76)], .92, 5)
def _parson(b, t): b.shape([(-90, -26), (90, -26), (50, -40), (-50, -40)], .95, 4); b.shape([(-40, -38), (-34, -66), (34, -66), (40, -38)], .95, 4); b.shape([(-16, 46), (16, 46), (22, 84), (0, 74), (-22, 84)], .0, 4)
def _qing(b, t): b.shape([(-60, -26), (-64, -44), (64, -44), (60, -26)], .92, 4, smooth=False); b.shape([(-50, -44), (0, -84), (50, -44)], .45, 5); b.dot(0, -88, 9); b.stroke([(44, -60), (86, -44), (110, -20)], 9)
def _pigtail(b, t): b.shape([(-34, -34), (0, -50), (34, -34), (36, -16), (0, -26), (-36, -16)], .30, 4); b.shape([(-44, -26), (0, -40), (44, -26), (40, -60), (0, -78), (-40, -60)], .92, 4); b.stroke([(38, -10), (62, 40), (52, 100), (66, 160 + 8 * sin(t * 4))], 15, .95, (.9, .3))
def _cap(b, t): b.shape([(-46, -22), (-44, -60), (0, -76), (44, -60), (46, -22)], .55, 5); b.shape([(-46, -24), (-84, -14), (-84, -22), (-46, -36)], .9, 4)
def _straw(b, t): b.shape([(-84, -14), (0, -34), (84, -14), (0, -98)], .22, 5, smooth=False); [b.line([(0, -96), (q, -22 - 8 * (1 - abs(q) / 60))], 3.4, .8) for q in (-56, -28, 0, 28, 56)]
def _boater(b, t): b.shape([(-76, -28), (76, -28), (76, -38), (-76, -38)], .15, 5, smooth=False); b.rect(-40, -74, 80, 38, .12, 5); b.rect(-40, -50, 80, 13, .9, 2)
def _horns(b, t): _bun(b, t); [b.shape([(s * 24, -50), (s * 40, -92), (s * 50, -52)], .3, 4) for s in (-1, 1)]
def _mask(b, t): b.shape([(-46, -44), (46, -44), (50, 8), (0, 62), (-50, 8)], .55, 5); [b.oval(s * 18, -8, 12, 8, 0, 4) for s in (-1, 1)]; [b.stroke([(s * 36, -26), (s * 10, -20)], 9) for s in (-1, 1)]; b.shape([(-22, 24), (0, 16), (22, 24), (0, 40)], .95, 3); _scholar(b, t)
def _scot(b, t): b.shape([(-60, -24), (60, -24), (56, -50), (0, -66), (-56, -50)], .85, 5); b.oval(0, -68, 10, 9, .3, 4); [b.oval(s * 40, 10, 12, 26, .5, 4) for s in (-1, 1)]
HATS = dict(bun=_bun, scholar=_scholar, crown=_crown, monk=_monk, fur=_fur, turban=_turban, dutch=_dutch, wig=_wig, tricorn=_tricorn, parson=_parson, qing=_qing, pigtail=_pigtail, cap=_cap, boater=_boater, straw=_straw, horns=_horns, mask=_mask, scot=_scot)
def horse(b, x, y, k=1., t=0., flip=1, walk=None, d=.25, pack=False):
    with b.at(x, y, k * flip, k):
        ph = walk or 0.
        for px, q in ((-86, 0), (92, pi), (-62, pi), (116, 0)): s, l = (sin(ph + q) * 30, max(cos(ph + q), 0) * 22) if walk is not None else (0, 0); b.shape([(px - 18, -150), (px + 16, -150), (px + 10 - s * .5, -80 - l * .4), (px + 12 - s, -2 - l), (px - 14 - s, -2 - l), (px - 12 - s * .5, -80 - l * .4)], d, 5)
        b.stroke([(136, -206), (180, -170), (190, -80)], 34, .85, (.7, .2)); b.shape([(-126, -190), (-90, -226), (0, -216), (90, -228), (142, -204), (146, -150), (90, -122), (0, -112), (-90, -124), (-130, -152)], d, 6, fade=(0, -110, 0, -230)); b.shape([(-76, -206), (-104, -160), (-136, -176), (-164, -272), (-150, -316), (-118, -300)], d, 6); b.shape([(-152, -330), (-120, -300), (-126, -270), (-190, -232), (-218, -240), (-216, -262), (-170, -308)], d * .6, 6); b.dot(-164, -286, 6); b.shape([(-140, -328), (-128, -356), (-120, -322)], .4, 4, smooth=False); [b.stroke([(-128 + i * 12, -316 + i * 24), (-100 + i * 11, -306 + i * 24), (-96 + i * 11, -280 + i * 24)], 15, .9) for i in range(5)]
        if pack: b.shape([(-52, -226), (48, -228), (62, -150), (-62, -150)], .7, 5); chest(b, 0, -214, .9)
def camel(b, x, y, k=1., t=0., walk=0., flip=1):
    with b.at(x, y, k * flip, k):
        for px, q in ((-70, 0), (80, pi), (-46, pi), (104, 0)): s, l = sin(walk + q) * 26, max(cos(walk + q), 0) * 18; b.shape([(px - 14, -150), (px + 14, -150), (px + 10 - s, -2 - l), (px - 12 - s, -2 - l)], .2, 5)
        b.shape([(-110, -170), (-80, -220), (-50, -290), (-20, -220), (20, -216), (50, -290), (86, -220), (124, -180), (110, -130), (-90, -128)], .30, 6, fade=(0, -120, 0, -290)); b.shape([(-100, -190), (-150, -170), (-176, -250), (-186, -310), (-160, -316), (-146, -240), (-110, -220)], .25, 6); b.shape([(-160, -330), (-190, -322), (-232, -296), (-226, -280), (-180, -286), (-156, -300)], .15, 6); b.dot(-182, -308, 5); b.shape([(-30, -226), (30, -226), (44, -150), (-44, -150)], .75, 5)
def ship(b, x, y, k=1., t=0., kind='dutch', flip=1, d=.3):
    with b.at(x, y, k * flip, k, .03 * sin(t * 1.6)):
        if kind == 'junk':
            b.shape([(-190, -70), (-170, 0), (160, 0), (200, -90), (120, -60), (-120, -50)], .55, 6)
            for mx, h in ((-70, 250), (70, 300)): b.line([(mx, -56), (mx, -h - 30)], 9); b.shape([(mx - 66, -80), (mx - 74, -h * .6), (mx - 40, -h), (mx + 60, -h + 26), (mx + 70, -80)], d, 6); [b.line([(mx - 70, -80 - (h - 100) * i / 5), (mx + 66, -84 - (h - 110) * i / 5)], 4.4) for i in range(1, 5)]
        else:
            b.shape([(-210, -90), (-180, -10), (-120, 10), (150, 10), (200, -60), (210, -130), (150, -130), (140, -70), (-120, -66)], .6, 6); [b.dot(-90 + 50 * i, -34, 9, .05) for i in range(5)]
            for mx, h in ((-90, 300), (20, 350), (120, 260)): b.line([(mx, -66), (mx, -h - 40)], 8); [b.shape([(mx - w, -h * a), (mx - w - 16, -h * a + 40), (mx - w * .9, -h * a + s), (mx + w * .9, -h * a + s), (mx + w - 16, -h * a + 40), (mx + w, -h * a)], d * .6, 5) for w, a, s in ((62, .62, h * .32), (48, .98, h * .30))]; b.shape([(mx, -h - 44), (mx + 60 + 6 * sin(t * 5), -h - 36), (mx, -h - 20)], .9, 3)
def scroll(b, x, y, w=300, h=200, d=0.): b.rect(x - w / 2, y - h / 2, w, h, d, 5); [b.shape([(x + s * w / 2 - 13, y - h / 2 - 12), (x + s * w / 2 + 13, y - h / 2 - 12), (x + s * w / 2 + 13, y + h / 2 + 12), (x + s * w / 2 - 13, y + h / 2 + 12)], .7, 5) for s in (-1, 1)]
def bubble(b, x, y, w, h, tx, z=90, tail=-1, f='en'): b.shape([(x - w, y), (x - w * .8, y - h), (x, y - h * 1.15), (x + w * .8, y - h), (x + w, y), (x + w * .8, y + h), (x, y + h * 1.1), (x - w * .8, y + h)], 0, 6); b.shape([(x + tail * w * .3, y + h * .92), (x + tail * w * .75, y + h * 1.6), (x + tail * w * .6, y + h * .8)], 0, 5, smooth=False); b.wash([(x - w * .7, y - h * .7), (x + w * .7, y - h * .7), (x + w * .7, y + h * .8), (x - w * .7, y + h * .8)], 0); b.text(tx, x, y + z * .3, z, f)
# ---- the map: distances and directions are true from a point in the Caucasus
LON0, LAT0 = math.radians(52), math.radians(26); MR = 760
def geo(lon, lat): a, f = math.radians(lon) - LON0, math.radians(lat); c = math.acos(max(min(sin(LAT0) * sin(f) + cos(LAT0) * cos(f) * cos(a), 1), -1)); k = c / max(sin(c), 1e-6); return 1024 + MR * .74 * k * cos(f) * sin(a), 1024 - MR * .74 * k * (cos(LAT0) * sin(f) - sin(LAT0) * cos(f) * cos(a))
_land = None
def land():
    global _land
    if _land is None:
        _land = []
        for ft in json.loads((HERE / 'build/land.geojson').read_text())['features']:
            g = ft['geometry']
            for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
                P = np.array(poly[0]); a = [math.acos(max(min(sin(LAT0) * sin(math.radians(y)) + cos(LAT0) * cos(math.radians(y)) * cos(math.radians(x) - LON0), 1), -1)) for x, y in P]
                if min(a) < 1.9: _land.append([geo(x, y) for (x, y), q in zip(P, a) if q < 2.4])
    return _land

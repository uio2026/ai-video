"""Shapes with light on them, and feathers, thousands of them, each laid along the body."""
import cv2
from cues import *
def S(pts, close=True, k=.5):
    """A smooth curve through the points."""
    p = [tuple(map(float, q)) for q in pts]; n = len(p); o = skia.Path(); o.moveTo(*p[0]); g = lambda i: p[i % n] if close else p[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3, c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, *c)
    if close: o.close()
    return o
def Z(pts, close=True): o = skia.Path(); o.moveTo(*map(float, pts[0])); [o.lineTo(*map(float, q)) for q in pts[1:]]; close and o.close(); return o
def oval(x, y, a, b=None): b = b or a; o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(x - a, y - b, x + a, y + b)); return o
def box(x, y, w, h, r=0): o = skia.Path(); o.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return o
def mixc(a, b, t): p, q = ([int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] for c in (a, b)); return ''.join(f'{int(round(lerp(x, y, clamp(t)))):02x}' for x, y in zip(p, q))
class Pen:
    def __init__(s, c): s.c = c; s.ink = '1c1512'; s.lw = 4.
    def push(s, x=0, y=0, k=1., r=0., kx=1.): s.c.save(); s.c.translate(x, y); s.c.rotate(math.degrees(r)); s.c.scale(k * kx, k)
    def pop(s): s.c.restore()
    def clip(s, path): s.c.save(); s.c.clipPath(path, skia.ClipOp.kIntersect, True)
    def paint(s, col, a=1., w=0., blur=0., cap=True):
        p = skia.Paint(AntiAlias=True, Color=hexc(col, a))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def fill(s, path, col, a=1., blur=0.): s.c.drawPath(path, s.paint(col, a, 0, blur))
    def line(s, path, col=None, w=None, a=1., blur=0.): path = path if isinstance(path, skia.Path) else S(path, False) if len(path) > 2 else Z(path, False); s.c.drawPath(path, s.paint(col or s.ink, a, w or s.lw, blur))
    def form(s, path, col, dark=None, light=None, d=26., edge=None, sun=(-.6, -.8)):
        """A rounded body: the side away from the light goes dark inside its own outline, the other one catches it."""
        s.fill(path, col); s.clip(path); hole = skia.Path(); hole.addRect(skia.Rect.MakeLTRB(-6000, -6000, 6000, 6000)); hole.addPath(path); hole.setFillType(skia.PathFillType.kEvenOdd)
        s.c.save(); s.c.translate(sun[0] * d, sun[1] * d); s.c.drawPath(hole, s.paint(dark or mixc(col, '120c14', .62), .85, 0, d * .62)); s.c.restore()
        if light != 0: s.c.save(); s.c.translate(-sun[0] * d * .45, -sun[1] * d * .45); s.c.drawPath(hole, s.paint(light or mixc(col, 'fff4da', .55), .55, 0, d * .40)); s.c.restore()
        s.pop(); edge != 0 and s.line(path, None, edge)
    def text(s, tx, x, y, size, col=None, f='Fraunces', wt=600, align=.5, track=0., a=1.): text(s.c, tx, x, y, font(f, size, wt), hexc(col or s.ink, a), align, track=track)
_F = S([(0, 0), (.20, -.34), (.72, -.36), (1, 0), (.72, .36), (.20, .34)], k=.9); _B = S([(0, 0), (.3, -.5), (.86, -.55), (1, 0), (.86, .55), (.3, .5)], k=.8)
def feather(P, x, y, L, w, a, col, tip=None, shaft=.5, al=1., blunt=False):
    """One feather from its root; a is where it points."""
    c = P.c; c.save(); c.translate(x, y); c.rotate(math.degrees(a)); c.scale(L, w); F = _B if blunt else _F; c.drawPath(F, P.paint(mixc(col, '0a0608', .55), al)); c.scale(.965, .86); c.drawPath(F, P.paint(col, al)); tip and (c.save(), c.translate(.52, 0), c.scale(.48, .82), c.drawPath(F, P.paint(tip, al)), c.restore()); shaft and c.drawLine(.04, 0, .92, 0, P.paint(mixc(col, 'fff2d8', .5), shaft * al, .045)); c.restore()
_p = {}
def coat(P, name, path, n, size, flow, colour, seed=1, wide=.36, order=None, spill=.35, blunt=False, tip=None):
    """A body covered with feathers, recorded once and then only moved. flow(x, y) gives the direction, colour(x, y, r) the colour."""
    if name not in _p:
        R = np.random.default_rng(seed); b = path.getBounds(); rec = skia.PictureRecorder(); c = rec.beginRecording(skia.Rect.MakeLTRB(b.left() - 200, b.top() - 200, b.right() + 200, b.bottom() + 200)); Q = Pen(c); X = []
        while len(X) < n: x, y = R.uniform(b.left(), b.right()), R.uniform(b.top(), b.bottom()); path.contains(x, y) and X.append((x, y))
        X.sort(key=order or (lambda q: -(q[0] * math.cos(flow(*q)) + q[1] * math.sin(flow(*q)))))
        for x, y in X: r = R.random(); L = size * R.uniform(.75, 1.25); feather(Q, x, y, L, L * wide * R.uniform(.85, 1.15), flow(x, y) + R.normal(0, .11), colour(x, y, r), tip(x, y, r) if tip else None, .35, blunt=blunt)
        _p[name] = rec.finishRecordingAsPicture()
    P.c.drawPicture(_p[name])
def fan(P, x, y, n, L, w, a0, a1, col, tip=None, curve=0., blunt=False):
    """Long feathers side by side, for a wing or a tail."""
    for i in range(n): u = i / max(n - 1, 1); feather(P, x, y, L * (1 - .25 * abs(u - .5)) * (1 + curve * u), w, lerp(a0, a1, u), col if isinstance(col, str) else col(u), tip if isinstance(tip, str) or tip is None else tip(u), .6, blunt=blunt)

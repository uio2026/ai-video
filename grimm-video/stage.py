"""A toy theatre: sheets of cardboard one behind the other, a lens in front of them, and shadows between."""
from cues import *
from gpu import GPU
def S(pts, close=True, k=.5):
    p = [tuple(map(float, q)) for q in pts]; n = len(p); o = skia.Path(); o.moveTo(*p[0]); g = lambda i: p[i % n] if close else p[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3, c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, *c)
    if close: o.close()
    return o
def Z(pts, close=True): o = skia.Path(); o.moveTo(*map(float, pts[0])); [o.lineTo(*map(float, q)) for q in pts[1:]]; close and o.close(); return o
def oval(x, y, a, b=None): b = b or a; o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(x - a, y - b, x + a, y + b)); return o
def box(x, y, w, h, r=0): o = skia.Path(); o.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return o
def mixc(a, b, t): p, q = ([int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] for c in (a, b)); return ''.join(f'{int(round(lerp(x, y, clamp(t)))):02x}' for x, y in zip(p, q))
class Pen:
    """Draws on one sheet, in the measures of the picture (1920 by 1080, with some room outside)."""
    INK = '19100c'
    def __init__(s): s.a, s.sf = surface(2400, 1350); s.c = s.sf.getCanvas()
    def start(s): s.c.restoreToCount(1); s.c.resetMatrix(); s.c.clear(0); s.c.translate(240, 135); return s
    def push(s, x=0, y=0, k=1., r=0., kx=1.): s.c.save(); s.c.translate(x, y); s.c.rotate(math.degrees(r)); s.c.scale(k * kx, k)
    def pop(s): s.c.restore()
    def clip(s, path): s.c.save(); s.c.clipPath(path, skia.ClipOp.kIntersect, True)
    def paint(s, col, a=1., w=0., blur=0., cap=True):
        p = skia.Paint(AntiAlias=True, Color=hexc(col, a))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def fill(s, path, col, a=1., blur=0.): s.c.drawPath(path, s.paint(col, a, 0, blur))
    def line(s, path, col=None, w=4., a=1., blur=0.): path = path if isinstance(path, skia.Path) else S(path, False) if len(path) > 2 else Z(path, False); s.c.drawPath(path, s.paint(col or s.INK, a, w, blur))
    def form(s, path, col, d=22., edge=4., dark=None, sun=(.5, .8)):
        """A shape with a round shadow for the engraver: light from below left."""
        s.fill(path, col); s.clip(path); hole = skia.Path(); b_ = path.getBounds(); m_ = 3.2 * d + 12; hole.addRect(skia.Rect.MakeLTRB(b_.left() - m_, b_.top() - m_, b_.right() + m_, b_.bottom() + m_)); hole.addPath(path); hole.setFillType(skia.PathFillType.kEvenOdd); s.c.save(); s.c.translate(-sun[0] * d, sun[1] * d); s.c.drawPath(hole, s.paint(dark or mixc(col, '1a0f0c', .72), .9, 0, d * .6)); s.c.restore(); s.pop(); edge and s.line(path, None, edge)
    def text(s, tx, x, y, size, col=None, f='Fraktur', wt=None, align=.5, track=0., a=1.): text(s.c, tx, x, y, font(f, size, wt), hexc(col or s.INK, a), align, track=track); return None
F_ = 1700.
class Stage(GPU):
    def __init__(s, w, h): super().__init__(w, h); s.pool, s.pens, s.still = [], [], {}; s.sum = s.target(w, h, 4, 'f2')
    def begin(s, cam=(960, 540), zoom=1., t=0., foot=1., amb=1.): s.cam, s.zoom, s.t, s.foot, s.amb, s.n, s.list = cam, zoom, t, foot, amb, 0, []; f = 1 + .10 * np.array([math.sin(t * 9.1 + i * 2.1) * math.sin(t * 5.3 + i * 4.7) + .5 * math.sin(t * 17. + i) for i in range(9)]); s.lamps = f; return s
    def sheet(s, z, draw=None, key=None, **k):
        """A sheet at the distance z. With a key it is drawn only once."""
        if key is not None and key in s.still: s.list.append((z, s.still[key], k)); return None
        if key is not None: P = Pen()
        else:
            while len(s.pens) <= s.n: s.pens.append(Pen()); s.pool.append(s.tex(2400, 1350, 4, 'f1', True))
            P = s.pens[s.n]; tx = s.pool[s.n]; s.n += 1
        P.start(); draw(P); P.sf.flushAndSubmit()
        if key is not None: tx = s.tex(2400, 1350, 4, 'f1', True); s.still[key] = tx
        tx.write(P.a); tx.build_mipmaps(); s.list.append((z, tx, k))
    def shot(s, frame, fade=1., **lens):
        import moderngl
        g = s.g; s.sum[1].use(); g.clear(.004, .003, .003, 1.); s.list.sort(key=lambda q: -q[0]); zs = [q[0] for q in s.list]
        for i, (z, tx, k) in enumerate(s.list):
            sc = s.zoom * F_ / (F_ + z); base = F_ / (F_ + 0.); cam = (960 + (s.cam[0] - 960), 540 + (s.cam[1] - 540)); g.enable(moderngl.BLEND)
            if i and k.get('cast', .55) > 0: gap = min(max(zs[i - 1] - z, 14.), 260.); g.blend_func = moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.run('cast', s.sum[1], (tx,), cam=cam, zoom=sc * 1.01, off=(gap * .10, -gap * .16), soft=4 + gap * .13, k=k.get('cast', .55))
            g.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.run('card', s.sum[1], (tx,), res=(s.w, s.h), cam=cam, zoom=sc, ang=k.get('ang', .5), line=k.get('line', 6.5), amb=s.amb * k.get('amb', .42), foot=s.foot * k.get('foot', 1.) * max(.15, 1 - max(z, 0) / 1500), lamps=s.lamps, t=s.t, plain=float(k.get('plain', 0)), dim=k.get('dim', 1.), edge=k.get('edge', 3.), tint=k.get('tint', (1., 1., 1.))); g.disable(moderngl.BLEND)
        if getattr(s, 'front', None):      # the front row sits before the lens and is only a shadow
            while len(s.pens) <= s.n: s.pens.append(Pen()); s.pool.append(s.tex(2400, 1350, 4, 'f1', True))
            P = s.pens[s.n]; P.start(); s.front(P); P.sf.flushAndSubmit(); s.pool[s.n].write(P.a); s.pool[s.n].build_mipmaps(); g.enable(moderngl.BLEND); g.blend_func = moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA; s.run('cast', s.sum[1], (s.pool[s.n],), cam=(960, 540), zoom=1., off=(0, 0), soft=3., k=.985); g.disable(moderngl.BLEND)
        s.shoot(lambda f, j: s.run('copy', f, (s.sum[0],), k=1.), 1); return s.develop(frame, **{**dict(focus=1., aper=0., vign=.55, bloom=.9, grain=.010, expo=1.30, fade=fade), **lens})

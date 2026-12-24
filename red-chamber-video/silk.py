"""Needle and thread: shapes are not filled but sewn, each with a direction and in an order."""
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
class Needle:
    """Draws the same shape twice: its colours, and how and when it is sewn. n counts the shapes; 255 at most."""
    def __init__(s, w, h): s.a, s.sa = surface(w, h); s.b, s.sb = surface(w, h); s.c, s.d = s.sa.getCanvas(), s.sb.getCanvas(); s.k = w / 1920; s.path = []
    def start(s, first=1):
        for c in (s.c, s.d): c.restoreToCount(1); c.resetMatrix(); c.clear(0); c.scale(s.k, s.k)
        s.n = first; s.fine = 0; s.tint = 0.; s.marks = {}; s.where = {}; s.rot = [0.]; s.flipx = [1]; s.path = []; return s
    def push(s, x=0, y=0, k=1., r=0., kx=1.):
        for c in (s.c, s.d): c.save(); c.translate(x, y); c.rotate(math.degrees(r)); c.scale(k * kx, k)
        s.rot.append(s.rot[-1] + r * s.flipx[-1]); s.flipx.append(s.flipx[-1] * (1 if kx > 0 else -1))
    def mark(s, name): s.marks[name] = s.n
    def pop(s): s.c.restore(); s.d.restore(); s.rot.pop(); s.flipx.pop()
    def sew(s, path, col, ang=0., to=None, grad=None, step=1, rad=None):
        """ang: direction of the thread in degrees, or rad = (x, y): away from a point. to: a second colour, grad = (x0, y0, x1, y1) from the first to the second."""
        s.n = min(s.n + step, 254); b = path.getBounds(); col, to = (mixc(c_, 'a39a8c', s.tint) if s.tint and c_ else c_ for c_ in (col, to)); m_ = s.c.getTotalMatrix().mapRect(b); s.where.setdefault(s.n, [v / s.k for v in (m_.left(), m_.top(), m_.right(), m_.bottom())]); p = skia.Paint(AntiAlias=True, Color=hexc(col)); q = skia.Paint(AntiAlias=False)
        if to: g = grad or (b.centerX(), b.top(), b.centerX(), b.bottom()); p.setShader(skia.GradientShader.MakeLinear([skia.Point(g[0], g[1]), skia.Point(g[2], g[3])], [hexc(col), hexc(to)]))
        s.c.drawPath(path, p); fine = skia.GradientShader.MakeLinear([skia.Point(b.left(), b.top()), skia.Point(b.right(), b.bottom() + .1)], [skia.Color(0, s.n, 0), skia.Color(0, s.n, 255)])
        if rad: u = math.pi; base = s.rot[-1] / math.pi; m = 8; cs = []; ps = []; fx = s.flipx[-1]
        if rad:      # direction away from a point: a sweep in 48 steps
            q.setShader(fine); s.d.drawPath(path, q); s.d.save(); s.d.clipPath(path, skia.ClipOp.kIntersect, False); R = 2 * max(b.width(), b.height()) + 60; w = skia.Paint(AntiAlias=False, BlendMode=skia.BlendMode.kPlus)
            for i in range(48): a0, a1 = 2 * math.pi * i / 48, 2 * math.pi * (i + 1.02) / 48; am = (a0 + a1) / 2; v = ((am * s.flipx[-1] + s.rot[-1]) / math.pi) % 1; w.setColor(skia.Color(s.code(v), 0, 0)); s.d.drawPath(Z([rad, (rad[0] + R * math.cos(a0), rad[1] + R * math.sin(a0)), (rad[0] + R * math.cos(a1), rad[1] + R * math.sin(a1))]), w)
            s.d.restore()
        else: v = s.code(((math.radians(ang) * s.flipx[-1] + s.rot[-1]) / math.pi) % 1); q.setShader(skia.GradientShader.MakeLinear([skia.Point(b.left(), b.top()), skia.Point(b.right(), b.bottom() + .1)], [skia.Color(v, s.n, 0), skia.Color(v, s.n, 255)])); s.d.drawPath(path, q)
        return s.n
    def thread(s, pts, col, w=5., step=1, smooth=True):
        """One long thread, lying loose or as an outline; it points along itself."""
        s.n = min(s.n + step, 254); q = np.array(pts, 'f8'); col = mixc(col, 'a39a8c', s.tint) if s.tint else col; m_ = s.c.getTotalMatrix(); s.where.setdefault(s.n, [v / s.k for e in (q[0], q[-1]) for v in (lambda z: (z.x(), z.y()))(m_.mapXY(float(e[0]), float(e[1])))])
        if smooth and len(q) > 2:
            o = []
            for i in range(len(q) - 1): a, b, c, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]; v = np.linspace(0, 1, max(int(np.hypot(*(c - b)) / 14), 2), endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * v + (2 * a - 5 * b + 4 * c - d) * v ** 2 + (-a + 3 * b - 3 * c + d) * v ** 3))
            q = np.concatenate(o + [q[-1:]])
        p = skia.Paint(AntiAlias=True, Color=hexc(col), StrokeWidth=w, StrokeCap=skia.Paint.kButt_Cap, StrokeJoin=skia.Paint.kRound_Join, Style=skia.Paint.kStroke_Style); path = skia.Path(); path.moveTo(*q[0]); [path.lineTo(*v) for v in q[1:]]; s.c.drawPath(path, p); m = len(q) - 1
        for i in range(m): an = math.atan2(*(q[i + 1] - q[i])[::-1]) * s.flipx[-1] + s.rot[-1]; s.d.drawLine(*q[i], *(q[i + 1] + (q[i + 1] - q[i]) * .08), skia.Paint(AntiAlias=False, Color=skia.Color(s.code(an / math.pi % 1), s.n, int(255 * i / m)), StrokeWidth=w, StrokeCap=skia.Paint.kButt_Cap))
    def code(s, v): return min(int(v * 127.5), 127) * 2 + s.fine      # the direction, and whether the thread is fine
    def knot(s, x, y, r, col): s.sew(oval(x, y, r), col, rad=(x, y))
    def bytes(s): s.sa.flushAndSubmit(); s.sb.flushAndSubmit(); return s.a, s.b
class Loom(GPU):
    def __init__(s, w, h):
        import moderngl
        super().__init__(w, h); s.cache = {}; s.near = moderngl.NEAREST, moderngl.NEAREST
    def piece(s, key, front, back=None, w=2880):
        """A piece of embroidery, drawn once: front(N) and, for the other side, back(N) with the loose threads."""
        if key not in s.cache:
            T = []
            for f in (front, back):
                N = Needle(w, w * 9 // 16); N.start(); f and f(N)
                for i, x in enumerate(N.bytes()): t = s.tex(w, w * 9 // 16, 4, 'f1', False, x); t.filter = s.near if i else t.filter; T.append(t)
                T += [N.n, N.marks, N.where]
            s.cache[key] = T
            while len(s.cache) > 9: q = next(iter(s.cache)); [x.release() for x in s.cache.pop(q) if hasattr(x, 'release')]      # the oldest goes
        return s.cache[key]
    def show(s, frame, piece, cam=(960, 520), zoom=1., flip=0., prog=1., progb=1., t=0., ground='e2cd9c', gback='b9a67e', light=(-.45, -.55, .72), n=4, fade=1., **k):
        C, D, a, _, _, E, G, b, *_ = piece; g = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]); base = dict(pull=0., wind=.12 * math.sin(t * .21), dim=1., frame_=1., spec=1., night=0., tw=2.45, ghost=.35); sc = lambda p, m: p * (m + 2) / 256
        s.shoot(lambda f, j: s.run('silk', f, (C, D, E, G), res=(s.w, s.h), jit=j, cam=cam, zoom=zoom, flip=flip, prog=sc(prog, a), progb=sc(progb, b), t=t, ground=g(ground), gback=g(gback), light=np.array(light) / np.linalg.norm(light), **{**base, **k}), n); return s.develop(frame, focus=1., aper=0., vign=.40, bloom=.45, grain=.008, expo=1.45, fade=fade, sat=1.06)
def needle(im, piece, prog, cam, zoom, t, side=0, rest=False, col=None):
    """The needle at the shape that is being sewn, with its thread; at rest it only hangs there."""
    h, w = im.shape[:2]; a, wh = piece[2 + 5 * side], piece[4 + 5 * side]; v = prog * a; i = min(int(v) + 1, a); b = wh.get(i) or wh.get(max((k for k in wh if k <= i), default=0)); f = v % 1
    if not b: return im
    x, y = lerp(b[0], b[2], f), lerp(b[1], b[3], f); k = w / 1920 * zoom; X, Y = w / 2 + (x - cam[0]) * k, h / 2 + (y - cam[1]) * k; sw = 0 if rest else abs(math.sin(t * 7.5)); up = (60 + 80 * sw) * w / 1920 * zoom ** .5; an = -.62 + .10 * math.sin(t * 7.5 + .6) * (not rest) + (.05 * math.sin(t * 1.1) if rest else 0); L_ = 190 * w / 1920 * zoom ** .5; ax, ay = X + up * .35, Y - up * .55 + (70 * w / 1920 if rest else 0); bx, by = ax + L_ * math.cos(an), ay + L_ * math.sin(an)
    if not (-300 < X < w + 300 and -300 < Y < h + 300): return im
    r_ = np.dstack([im, np.full((h, w), 255, 'u1')]); sf = skia.Surface(r_, colorType=skia.kRGBA_8888_ColorType); c = sf.getCanvas(); P = lambda q, wd, al=1., bl=0: (lambda p: (bl and p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, bl)), p)[1])(skia.Paint(AntiAlias=True, Color=hexc(q, al), StrokeWidth=wd * w / 1920, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)); tail = S([(bx, by), (bx + 60 * w / 1920, by + 40 * w / 1920 * (1 - sw)), (bx - 10 * w / 1920, by + 120 * w / 1920), (X + 20 * w / 1920, Y + 30 * w / 1920 * (1 - sw)), (X, Y)], False); q = col or 'c8433a'; c.save(); c.translate(9 * w / 1920, 16 * w / 1920); c.drawLine(ax, ay, bx, by, P('000000', 6, .30, 5)); c.drawPath(tail, P('000000', 3.4, .22, 4)); c.restore(); c.drawPath(tail, P(q, 3.6)); c.drawPath(tail, P('ffffff', 1.1, .35)); c.drawLine(ax, ay, bx, by, P('5a6068', 6.4)); c.drawLine(ax, ay, bx, by, P('d8dee2', 3.8)); c.drawLine(ax - 1, ay - 1.4, bx - 1, by - 1.4, P('ffffff', 1.3, .9)); return r_[..., :3].copy()

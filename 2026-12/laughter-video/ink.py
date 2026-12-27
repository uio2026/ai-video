"""A cheap blue ballpoint: every line is drawn anew a few times a second, by the same slightly nervous hand."""
from cues import *
from gpu import GPU
def spline(pts, close=False, k=1.):
    p = np.array(pts, 'f8'); n = len(p)
    if n < 3: return p
    q = np.r_[p[-1:], p, p[:2]] if close else np.r_[2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]; out = []
    for i in range(1, len(q) - 2): v = np.linspace(0, 1, max(int(np.hypot(*(q[i + 1] - q[i])) / 9), 3), endpoint=False)[:, None]; m0, m1 = (q[i + 1] - q[i - 1]) / 2 * k, (q[i + 2] - q[i]) / 2 * k; out.append((2 * v ** 3 - 3 * v ** 2 + 1) * q[i] + (v ** 3 - 2 * v ** 2 + v) * m0 + (-2 * v ** 3 + 3 * v ** 2) * q[i + 1] + (v ** 3 - v ** 2) * m1)
    return np.concatenate(out + ([p[-1:]] if not close else [out[0][:1]]))
class Pen:
    def __init__(s, c): s.c = c; s.sd = 0; s.n = 0; s.M = [np.eye(3)]; s.done = 1e9
    def push(s, x=0, y=0, k=1., r=0., kx=1.): a = np.array([[k * kx * math.cos(r), -k * math.sin(r), x], [k * kx * math.sin(r), k * math.cos(r), y], [0, 0, 1]]); s.M.append(s.M[-1] @ a)
    def pop(s): s.M.pop()
    def tr(s, p): p = np.asarray(p, 'f8').reshape(-1, 2); return (s.M[-1] @ np.c_[p, np.ones(len(p))].T).T[:, :2]
    def line(s, pts, w=4.2, wob=1.7, passes=1, smooth=True, close=False, k=1., ch='ink', a=.92):
        """k: how much of the line is there already."""
        if k <= 0: return
        p = s.tr(spline(pts, close) if smooth else np.array(list(pts) + ([pts[0]] if close else []), 'f8'))
        if not smooth: q = [np.linspace(p[i], p[i + 1], max(int(np.hypot(*(p[i + 1] - p[i])) / 12), 2), endpoint=False) for i in range(len(p) - 1)]; p = np.concatenate(q + [p[-1:]])
        p = p[:max(int(len(p) * min(k, 1)), 2)]; n = len(p); sc = min(max(abs(np.linalg.det(s.M[-1][:2, :2])) ** .5, .45), 1.6)
        for q in range(passes):
            s.n += 1; R = np.random.default_rng(1000 * s.sd + s.n); m = n // 5 + 3; z = np.stack([np.interp(np.arange(n), np.linspace(0, n, m), R.normal(0, 1, m)) for _ in '12'], 1); d = p + z * wob * (1 + .5 * q); pr = np.interp(np.arange(n), np.linspace(0, n, m), R.uniform(.72, 1.12, m)); path = skia.Path(); path.moveTo(*d[0]); [path.lineTo(*v) for v in d[1:]]
            col = {'ink': skia.Color4f(1, 0, 0, a), 'red': skia.Color4f(0, 1, 0, a)}[ch]; pa = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * sc ** .6 * float(pr.mean()), StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, BlendMode=skia.BlendMode.kPlus if ch == 'ink' else skia.BlendMode.kSrcOver); pa.setColor4f(col); s.c.drawPath(path, pa)
    def white(s, pts, close=True, smooth=True):
        """Paper in front of what is already drawn."""
        p = s.tr(spline(pts, close) if smooth else pts); path = skia.Path(); path.moveTo(*p[0]); [path.lineTo(*v) for v in p[1:]]; path.close(); s.c.drawPath(path, skia.Paint(AntiAlias=True, Color=0x00000000, BlendMode=skia.BlendMode.kSrc))
    def body(s, pts, w=4.2, **k): s.white(pts, True, k.get('smooth', True)); s.line(pts, w, close=True, **k)
    def ring(s, x, y, a, b=None, w=4.2, **k): b = b or a; e = np.linspace(-1.9, 2 * math.pi - 1.75, 22); s.line([(x + a * math.cos(v), y + b * math.sin(v)) for v in e], w, **{**dict(wob=min(1.7, .35 + a / 26)), **k})
    def disc(s, x, y, a, b=None, w=4.2, **k): b = b or a; e = np.linspace(0, 2 * math.pi, 14, endpoint=False); s.body([(x + a * math.cos(v), y + b * math.sin(v)) for v in e], w, **k)
    def dot(s, x, y, r=5): s.line([(x + r * .4 * math.cos(v), y + r * .4 * math.sin(v)) for v in np.linspace(0, 12, 14)], r * .9, .4)
    def scrib(s, x, y, a, b, n=9, w=3.4, r=0.):
        """Dark by going round and round."""
        v = np.linspace(0, n * 2 * math.pi, n * 9); q = np.linspace(.15, 1, len(v)); s.push(x, y, 1, r); s.line([(a * u * math.cos(z) + 3 * math.sin(z * 3.3), b * u * math.sin(z)) for u, z in zip(q, v)], w, 1.2, a=.7); s.pop()
    def text(s, tx, x, y, size, f='PatrickHand', align=.5, ch='ink', k=1., twice=True, r=0.):
        if k <= 0: return
        fo = font(f, size); W_ = fo.measureText(tx); M = s.M[-1]; R = np.random.default_rng(s.sd * 7 + len(tx)); s.c.save(); s.c.concat(skia.Matrix.MakeAll(M[0, 0], M[0, 1], M[0, 2], M[1, 0], M[1, 1], M[1, 2], 0, 0, 1)); s.c.translate(x, y); s.c.rotate(math.degrees(r)); k < 1 and s.c.clipRect(skia.Rect.MakeLTRB(-align * W_ - 20, -size * 1.3, -align * W_ + (W_ + 20) * k, size * .5)); pa = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus if ch == 'ink' else skia.BlendMode.kSrcOver); pa.setColor4f({'ink': skia.Color4f(1, 0, 0, .72), 'red': skia.Color4f(0, 1, 0, .85)}[ch])
        for i in range(2 if twice else 1): s.c.drawString(tx, -align * W_ + R.normal(0, .9) + i * 1.3, R.normal(0, .8) + i * .9, fo, pa)
        s.c.restore()
class Bar(GPU):
    def __init__(s, w, h): super().__init__(w, h); s.a, s.sf = surface(w, h); s.b, s.sg = surface(w, h); s.pen, s.gl = Pen(s.sf.getCanvas()), s.sg.getCanvas(); s.ti, s.tg = s.tex(w, h, 4, 'f1', True), s.tex(w, h, 4, 'f1', True); s.k = w / 1920
    def begin(s, sd=0):
        for c in (s.pen.c, s.gl): c.restoreToCount(1); c.resetMatrix(); c.clear(0); c.scale(s.k, s.k)
        s.pen.sd, s.pen.n, s.pen.M = sd, 0, [np.eye(3)]; return s.pen
    def show(s, frame, rings=(), shift=(0., 0.), turn=0., fade=1., warm=1., crease=1., seed=0.):
        s.sf.flushAndSubmit(); s.sg.flushAndSubmit(); s.ti.write(s.a); s.ti.build_mipmaps(); s.tg.write(s.b); s.tg.build_mipmaps(); r = np.zeros((5, 4), 'f4'); ra = np.zeros(5, 'f4')
        for i, (x, y, q, a) in enumerate(rings[:5]): r[i] = x, y, q, 0; ra[i] = a
        s.shoot(lambda f, j: s.run('napkin', f, (s.ti, s.tg), res=(s.w, s.h), shift=shift, turn=turn, t=frame / 30, seed=seed, crease=crease, warm=warm, ring=r, ringa=ra), 1); return s.develop(frame, focus=1., aper=0., vign=.35, bloom=.12, grain=.008, expo=.80, fade=fade, sat=1.02)

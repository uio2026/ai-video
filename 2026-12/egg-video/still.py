"""The still life as a picture: camera, light, objects, brush and varnish, and what is painted by hand."""
from cues import *
from gpu import GPU, look
import egg, functools
def S(pts, close=True, k=.5):
    p = [tuple(map(float, q)) for q in pts]; n = len(p); o = skia.Path(); o.moveTo(*p[0]); g = lambda i: p[i % n] if close else p[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3, c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, *c)
    if close: o.close()
    return o
def oval(x, y, a, b=None): b = b or a; o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(x - a, y - b, x + a, y + b)); return o
class Hand:
    """Whatever is not calculated: letters, threads, a fly."""
    def __init__(s, w, h): s.a, s.sf = surface(w, h); s.c = s.sf.getCanvas(); s.k = w / 1920
    def start(s): s.c.restoreToCount(1); s.c.resetMatrix(); s.c.clear(0); s.c.scale(s.k, s.k); s.used = False; return s
    def paint(s, col, a=1., w=0., blur=0.):
        s.used = True; p = skia.Paint(AntiAlias=True, Color=hexc(col, a))
        if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p
    def fill(s, path, col, a=1., blur=0.): s.c.drawPath(path, s.paint(col, a, 0, blur))
    def line(s, path, col, w, a=1., blur=0.): s.c.drawPath(path if isinstance(path, skia.Path) else S(path, False), s.paint(col, a, w, blur))
    def text(s, tx, x, y, size, col='f4e3bd', f='IMFell', wt=None, align=.5, a=1., track=0., shade=.55):
        if a <= 0: return
        s.used = True; shade and text(s.c, tx, x + 2, y + 3, font(f, size, wt), hexc('120c06', a * shade), align, track=track); text(s.c, tx, x, y, font(f, size, wt), hexc(col, a), align, track=track)
    def bytes(s): s.sf.flushAndSubmit(); return s.a
@functools.lru_cache(4)
def heat():
    """Row = time: 0 to 15 minutes in boiling water, and further down the egg that moves between two baths (32 minutes)."""
    A = egg.cook(100., secs=900); B = egg.cook(BATHS, start=20., secs=1920); peak = np.maximum.accumulate(A, 0); peakb = np.maximum.accumulate(B, 0); return np.concatenate([peak[np.linspace(0, 900, 451).astype(int)], peakb[np.linspace(0, 1920, 321).astype(int)]]) / 100
BATHS = tuple((120, 100. if i % 2 == 0 else 30.) for i in range(16))
def row(minutes): return (minutes * 30 + .5) / 772          # boiled for so many minutes
def rowb(minutes): return (451 + minutes * 10 + .5) / 772
class Table(GPU):
    def __init__(s, w, h): super().__init__(w, h); s.under, s.over, s.dl = Hand(w, h), Hand(w, h), Hand(512, 512); s.tu, s.to, s.face = s.tex(w, h, 4, 'f1', True), s.tex(w, h, 4, 'f1', True), s.tex(512, 512, 4, 'f1', True); H_ = heat(); s.ht = s.tex(H_.shape[1], H_.shape[0], 1, 'f4', False, H_.astype('f4')); s.m1 = s.target(w, h, 4, 'f2', True); s.m2 = s.target(w, h, 4, 'f2', True)
    def paint(s, u, frame, n=4, rad=7.5, fade=1., expo=1., crack=1.):
        """u: camera and objects for table.glsl. Returns the finished picture as RGB."""
        for h, t in ((s.under, s.tu), (s.over, s.to), (s.dl, s.face)): t.write(h.bytes()); t.build_mipmaps()
        s.shoot(lambda f, j: s.run('table', f, (s.ht, s.face), res=(s.w, s.h), jit=j, seed=float(frame % 97) + 3.1 * j[0], **u), n); s.run('mixin', s.m1[1], (s.acc[0], s.tu), expo=expo); s.m1[0].build_mipmaps(); s.run('paint', s.m2[1], (s.m1[0],), res=(s.w, s.h), rad=rad); s.m2[0].build_mipmaps(); s.run('varnish', s.out[1], (s.m2[0], s.to), res=(s.w, s.h), fade=fade, crack=crack); return s.read(s.out[1])
NONE = (0., 0., 0., 0.); OBJ = ('pot', 'pot2', 'loaf', 'cheese', 'grape', 'bowl', 'jug', 'cup', 'dial', 'knife', 'ladle', 'plate', 'peak', 'big', 'big2', 'crumbs')
LAID = dict(pot=(-1.62, 0, -.55, 1.), loaf=(-.02, .02, -1.0, .95), cheese=(1.10, .02, -.85, .80), grape=(-.42, .03, .42, 1.), bowl=(1.62, .02, .02, .82), jug=(2.35, .02, -1.25, .95), cup=(.50, .03, .55, 1.), dial=(2.62, .46, .62, .80), knife=(1.12, .03, 1.18, .9))
WIDE = ((.42, 1.75, 7.6), (.42, .60, 0.), 45.)
def world(cam=WIDE, **k):
    """Everything on the table, and what is changed for this moment."""
    e, a, f = cam; u = look(e, a, f); d = dict(sun=(-.80, .50, .30), sunk=1., sky=1., boil=1., boil2=0., embers=1., peeled=0., cheesecut=0., loafcut=.62, crumbid=8., ring=0., egged=4., spooned=0., ngrape=16., cloth=1., cut=[NONE] * 3, cutk=[NONE] * 3); d.update({o: NONE for o in OBJ}); d.update(LAID); d.update(k); d.update(u); s_ = np.array(d['sun'], 'f8'); d['sun'] = s_ / np.linalg.norm(s_); return d
def spot(u, p):
    """Where a point of the table is on the picture, and how many pixels a unit is there."""
    q = np.array(p, 'f8') - u['ro']; z = q @ u['F']; return 960 + 960 * (q @ u['R']) / z / u['fov'][0], 540 - 540 * (q @ u['U']) / z / u['fov'][1], 960 / z / u['fov'][0]
def fly(H, x, y, k=1., a=0., u=0., wings=0.):
    c = H.c; c.save(); c.translate(x, y); c.rotate(math.degrees(a)); c.scale(k, k); H.fill(oval(3, 9, 19, 6), '000000', .35, 4)
    for i, (dx, l) in enumerate(((-6, 1), (0, 1.1), (7, .9))): w = .8 * math.sin(u * 30 + i * 2) if wings < .1 and (u % 3.) < .7 else 0; [H.line([(dx, 0), (dx + 3 * (i - 1) + w, s * 9 * l), (dx + 7 * (i - 1) + w, s * 14 * l)], '0c0a08', 1.6) for s in (-1, 1)]
    H.fill(oval(-7, 0, 9.5, 6), '15120f'); H.fill(oval(4, 0, 6, 5), '1f1b17'); H.fill(oval(11, 0, 4.2, 4.2), '241a14'); [H.fill(oval(12, s * 2.8, 2.2, 1.8), '6b1f14') for s in (-1, 1)]; H.line([(-14, -2), (-4, -3)], '57615f', 1.3, .7)
    for s in (-1, 1): c.save(); c.rotate(s * (12 + 55 * wings * (.6 + .4 * math.sin(u * 90)))); H.fill(oval(-10, s * 3, 13, 4.6), 'c9d2cf', .42); H.line([(-1, s * 2), (-20, s * 4)], '4b4a44', .8, .6); c.restore()
    c.restore()
def clock(D, minutes, on=1.):
    """A dial of twelve minutes with one hand; six, eight and twelve are marked."""
    c = D.start().c; c.scale(1920 / 512, 1920 / 512); D.fill(oval(256, 256, 256), 'efe6cf'); D.line(oval(256, 256, 238), '3a2a18', 5); D.line(oval(256, 256, 176), '3a2a18', 2)
    for i in range(48): a = 2 * math.pi * i / 48; l = 26 if i % 4 == 0 else 13; D.line([(256 + 234 * math.sin(a), 256 - 234 * math.cos(a)), (256 + (234 - l) * math.sin(a), 256 - (234 - l) * math.cos(a))], '2a1c10', 6 if i % 4 == 0 else 3)
    for m, q in ((3, 'III'), (6, 'VI'), (8, 'VIII'), (12, 'XII')): a = 2 * math.pi * m / 12; D.text(q, 256 + 142 * math.sin(a), 256 - 142 * math.cos(a) + 21, 64, 'a5301c' if m != 3 else '4a3520', 'IMFell', shade=0)
    a = 2 * math.pi * minutes / 12; D.line([(256 - 46 * math.sin(a), 256 + 46 * math.cos(a)), (256 + 188 * math.sin(a), 256 - 188 * math.cos(a))], '17110c', 13); D.fill(oval(256, 256, 19), '17110c')

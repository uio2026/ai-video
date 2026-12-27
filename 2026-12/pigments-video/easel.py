"""An easel that knows what year it is. Everything is painted in amounts of pigment, nothing in colours.

A paint is a recipe such as 'ochre:2 chalk'. Three surfaces hold how much of up to nine pigments lies at every point; the shaders mix
them by the measured curves of paints.py, drag them along the brush and light the wall behind. A pigment from the future is refused."""
import functools
import cv2
from cues import *
from gpu import GPU
from paints import KEYS, PIGMENTS, data, allowed
GROUND = dict(rock=0, plaster=1, panel=2, bark=3, canvas=4, wood=5, paper=6)
def S(pts, close=True, k=.5):
    """A smooth curve through the points."""
    p = [tuple(map(float, q)) for q in pts]; n = len(p); o = skia.Path(); o.moveTo(*p[0]); g = lambda i: p[i % n] if close else p[min(max(i, 0), n - 1)]
    for i in range(n if close else n - 1): a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); o.cubicTo(b[0] + (c[0] - a[0]) * k / 3, b[1] + (c[1] - a[1]) * k / 3, c[0] - (d[0] - b[0]) * k / 3, c[1] - (d[1] - b[1]) * k / 3, *c)
    if close: o.close()
    return o
def Z(pts, close=True): o = skia.Path(); o.moveTo(*map(float, pts[0])); [o.lineTo(*map(float, q)) for q in pts[1:]]; close and o.close(); return o
def oval(x, y, a, b=None): b = b or a; o = skia.Path(); o.addOval(skia.Rect.MakeLTRB(x - a, y - b, x + a, y + b)); return o
def box(x, y, w, h, r=0): o = skia.Path(); o.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r); return o
class Easel:
    def __init__(s, st): s.st = st; s.start(-40000, ['soot', 'chalk'])
    def start(s, year, palette, ground='rock', brush=9., wobble=3., dry=.25, relief=1., light=(.5, .45, 1.2), line='soot', lw=5., boil=8, craq=0.):
        bad = [k for k in palette if k not in allowed(year)]; assert not bad, f'{bad} cannot be had in {year}'; assert len(palette) <= 9
        s.year, s.pal, s.ground, s.brush, s.wobble, s.dry, s.relief, s.light, s.line, s.lw, s.boil, s.craq = year, list(palette), ground, brush, wobble, dry, relief, light, line, lw, boil, craq; s.glow = None; s.key = None; s.shine = .6; s.expo = 1.; s.fade = 1.; s.tilt = .3; s.torch = 0.; s.recipe.cache_clear()
        for c in s.st.cv: c.restoreToCount(1); c.resetMatrix(); c.clear(skia.Color(0, 0, 0)); c.scale(s.st.w / W, s.st.h / H)
    @functools.lru_cache(None)
    def recipe(s, paint):
        w = [0.] * 9
        for q in paint.split():
            n, _, k = q.partition(':'); assert n in s.pal, f'{n} is not on the palette of {s.year}: {paint}'; w[s.pal.index(n)] += float(k or 1)
        t = sum(w); return [tuple(int(round(255 * v / t)) for v in w[i:i + 3]) for i in (0, 3, 6)]
    def paints(s, paint, a=1., w=0., blur=0., cap=True):
        o = []
        for c in s.recipe(paint):
            p = skia.Paint(AntiAlias=True, Color=skia.Color(*c, int(255 * clamp(a))))
            if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
            if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
            o.append(p)
        return o
    def each(s, f): [f(c) for c in s.st.cv]
    def push(s, x=0, y=0, k=1., r=0., kx=None): s.each(lambda c: (c.save(), c.translate(x, y), c.rotate(math.degrees(r)), c.scale((kx or 1.) * k, k)))
    def pop(s): s.each(lambda c: c.restore())
    def clip(s, path): s.each(lambda c: (c.save(), c.clipPath(path, skia.ClipOp.kIntersect, True)))
    def fill(s, path, paint, a=1., blur=0.): [c.drawPath(path, p) for c, p in zip(s.st.cv, s.paints(paint, a, 0, blur))]
    def draw(s, path, paint=None, w=None, a=1., blur=0.): [c.drawPath(path, p) for c, p in zip(s.st.cv, s.paints(paint or s.line, a, w or s.lw, blur))]
    def shape(s, path, paint, w=None, line=None): s.fill(path, paint); s.draw(path, line, w)
    def line_(s, pts, paint=None, w=None, a=1., smooth=True): s.draw(S(pts, False) if smooth and len(pts) > 2 else Z(pts, False), paint, w, a)
    def wash(s, x, y, w, h, top, bottom, pw=1.):
        """A field of paint that changes from one recipe to another; pw > 1 lets the upper one go sooner."""
        P, Q = s.recipe(top), s.recipe(bottom); st = [i / 12 for i in range(13)]
        for c, p, q in zip(s.st.cv, P, Q): k = skia.Paint(Dither=True); k.setShader(skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y + h)], [skia.Color4f(*[(a * (1 - t) ** pw + b * (1 - (1 - t) ** pw)) / 255 for a, b in zip(p, q)], 1.).toColor() for t in st], st)); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), k)
    def halo(s, x, y, r, paint, a=1.):
        for c, p in zip(s.st.cv, s.recipe(paint)): k = skia.Paint(Dither=True); k.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), r, [skia.Color(*p, int(255 * a)), skia.Color(*p, 0)])); c.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), k)
    def text(s, tx, x, y, size, paint=None, f='Alegreya', wt=700, align=.5, track=0., a=1.):
        fo = font(f, size, wt if f in ('Alegreya', 'NotoSerifSC') else None); L = 0
        for c, p in zip(s.st.cv, s.recipe(paint or s.line)): L = text(c, tx, x, y, fo, skia.Color(*p, int(255 * a)), align, track=track)
        return L
class Stage(GPU):
    def __init__(s, w, h):
        super().__init__(w, h); q = [surface(w, h) for _ in '123']; s.a, s.sf = [x[0] for x in q], [x[1] for x in q]; s.cv = [x.getCanvas() for x in s.sf]; s.A = [s.tex(w, h, 4, 'f1', True) for _ in '123']; s.lit = s.tex(w, h, 4, 'f1'); s.dark = np.zeros((h, w, 4), 'u1'); s.pre = s.target(w, h, 4, 'f2'); s.E = Easel(s); s.d = data()
    def finish(s, t, scene_t):
        E = s.E; [f.flushAndSubmit() for f in s.sf]
        if E.key: i = E.pal.index(E.key); E.glow[..., 3] = s.a[i // 3][..., i % 3]      # the screen shows wherever the wall was painted in the key pigment
        for x, a in zip(s.A, s.a): x.write(a); x.build_mipmaps()
        idx = [KEYS.index(k) for k in E.pal] + [0] * (9 - len(E.pal)); s.lit.write(E.glow if E.glow is not None else s.dark); s.lit.use(4); seed = math.floor(scene_t * E.boil + 1e-6)
        s.run('brush', s.pre[1], s.A, res=(s.w, s.h), ks=s.d['ks'][idx].ravel(), st=s.d['st'][idx], band=s.d['rgb'].ravel(), brush=E.brush, wobble=E.wobble, dry=E.dry, seed=float(seed % 997), ground=GROUND[E.ground], tilt=E.tilt)
        s.shoot(lambda fbo, jit: s.run('wall', fbo, (s.pre[0],), res=(s.w, s.h), relief=E.relief, light=E.light, ground=GROUND[E.ground], torch=E.torch, time=scene_t, craq=E.craq, seed=float(seed % 997)), 1); return s.develop(round(t * FPS), focus=1., aper=0., expo=E.expo, vign=.35, bloom=.0 if E.glow is None else E.shine, fade=E.fade, sat=1., grain=.006)

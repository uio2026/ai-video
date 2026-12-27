"""The reliefs: small pictures drawn as heights, for coins, seals and the clay tablet. Every shape is rounded like a cushion."""
import math
import numpy as np, skia, cv2
Z = 512; NAMES = 'lion hen shoe scissors carrot barley clay mug rider cash fishy rosette stick note ingot phone stone'.split()


def mask(draw):
    """A drawing in a square from -1 to 1 (y up), as a mask."""
    a = np.zeros((Z, Z, 4), np.uint8); s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(Z, Z, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a, Z * 4); c = s.getCanvas(); c.translate(Z / 2, Z / 2); c.scale(Z / 2, -Z / 2); draw(c); return a[..., 3]
def P(stroke=0.): p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(stroke), p.setStrokeCap(skia.Paint.kRound_Cap), p.setStrokeJoin(skia.Paint.kRound_Join)) if stroke else None; return p
def poly(*v, close=True, smooth=True):
    """A soft outline through points."""
    b = skia.Path(); n = len(v)
    if not smooth: b.addPoly([skia.Point(*q) for q in v], close); return b
    q = [((v[i][0] + v[(i + 1) % n][0]) / 2, (v[i][1] + v[(i + 1) % n][1]) / 2) for i in range(n)]
    if close: b.moveTo(*q[-1]); [b.quadTo(*v[i], *q[i]) for i in range(n)]; b.close()
    else: b.moveTo(*v[0]); [b.quadTo(*v[i], *q[i]) for i in range(1, n - 1)]; b.lineTo(*v[-1])
    return b
class Pad:
    def __init__(s): s.h = np.zeros((Z, Z), 'f4')
    def up(s, draw, r=.12, top=.5, base=0., how='max'):
        """Lay a cushion on: r is how far its edge is rounded, top how high it is, base what it stands on."""
        d = cv2.distanceTransform((mask(draw) > 127).astype(np.uint8), cv2.DIST_L2, 5) / (Z / 2); k = np.clip(d / r, 0, 1); q = np.sqrt(1 - (1 - k) ** 2); on = d > 0
        s.h = np.where(on, np.maximum(s.h, base + q * top) if how == 'max' else s.h + q * top if how == 'add' else s.h * (1 - q) + top * q, s.h); return s
def oval(x, y, rx, ry, t=0.): return lambda c: (c.save(), c.translate(x, y), c.rotate(t), c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), P()), c.restore())
def path(*v, **k): return lambda c: c.drawPath(poly(*v, **k), P())
def stroke(w, *v, **k): return lambda c: c.drawPath(poly(*v, close=False, **k), P(w))
def both(f): return lambda c: (f(c), c.save(), c.scale(-1, 1), f(c), c.restore())


def lion():
    s = Pad()
    for ring, (n, r, l, w, top) in enumerate(((15, .62, .30, .13, .34), (13, .50, .28, .13, .48))):
        for i in range(n):
            t = math.pi * 2 * (i + .5 * ring) / n + .1; x, y = math.cos(t), math.sin(t); s.up(path((x * (r - l * .8), y * (r - l * .8)), (x * r - y * w, y * r + x * w), (x * (r + l), y * (r + l)), (x * r + y * w, y * r - x * w)), .07, top)
    s.up(both(oval(.34, .36, .14, .14)), .1, .6); s.up(both(oval(.34, .36, .07, .07)), .05, .42, how='set'); s.up(oval(0, .02, .42, .44), .3, .72)
    s.up(both(path((.06, .30), (.18, .32), (.36, .18), (.30, .10), (.12, .20))), .05, .9); s.up(both(oval(.19, .10, .085, .06, 12)), .03, .62, how='set'); s.up(both(oval(.18, .10, .04, .045)), .03, .84)
    s.up(path((-.07, .24), (.07, .24), (.12, -.08), (-.12, -.08)), .08, .95); s.up(both(oval(.12, -.17, .16, .12, -10)), .1, .96); s.up(path((-.12, -.03), (.12, -.03), (.03, -.13), (-.03, -.13)), .05, 1.); s.up(path((-.15, -.28), (.15, -.28), (.10, -.44), (-.10, -.44)), .08, .86); s.up(stroke(.03, (0, -.12), (0, -.24), smooth=False), .015, .55, how='set')
    s.up(both(stroke(.028, (0, -.25), (.12, -.30), (.24, -.22))), .014, .5, how='set')
    for x, y in ((.12, -.14), (.18, -.18), (.11, -.20)): s.up(both(oval(x, y, .012, .012)), .01, .75, how='set')
    return s.h
def hen():
    s = Pad(); [s.up(path((-.35, .05), (-.62 - .05 * i, .55 - .17 * i), (-.80 + .02 * i, .50 - .17 * i), (-.55, -.05)), .06, .35 + .05 * i) for i in range(4)]
    s.up(path((-.55, .0), (-.45, -.42), (.0, -.58), (.42, -.42), (.55, .0), (.52, .42), (.40, .62), (.22, .58), (.12, .22), (-.15, .12), (-.4, .2)), .3, .75); s.up(oval(.40, .52, .19, .18), .15, .85)
    s.up(path((-.32, .0), (-.38, -.25), (-.1, -.42), (.18, -.2), (.1, .05)), .1, .95); [s.up(stroke(.03, (-.3 + .1 * i, -.32 + .02 * i), (-.12 + .1 * i, -.1)), .015, .7, how='set') for i in range(3)]
    s.up(lambda c: [c.drawCircle(x, y, .075, P()) for x, y in ((.30, .72), (.41, .77), (.51, .71))], .06, .8); s.up(path((.55, .56), (.76, .48), (.55, .43), smooth=False), .05, .9); s.up(path((.50, .42), (.60, .30), (.50, .24), (.44, .34)), .05, .8); s.up(oval(.44, .56, .035, .035), .02, .4, how='set')
    s.up(lambda c: [c.drawPath(poly((x, -.5), (x + .03, -.78), close=False, smooth=False), P(.05)) or c.drawPath(poly((x + .17, -.84), (x + .03, -.78), (x - .1, -.84), close=False, smooth=False), P(.045)) for x in (-.12, .12)], .03, .5); return s.h
def shoe():
    s = Pad(); s.up(path((-.74, .46), (-.70, -.30), (-.40, -.40), (.55, -.40), (.80, -.30), (.74, -.02), (.36, .10), (.08, .32), (-.10, .55), (-.40, .60)), .22, .8); s.up(path((-.76, -.30), (.84, -.30), (.84, -.46), (-.30, -.46), (-.34, -.58), (-.74, -.58), smooth=False), .05, .95)
    s.up(oval(-.42, .56, .30, .07, 6), .05, .45, how='set'); s.up(path((-.74, .1), (-.55, .12), (-.50, -.28), (-.76, -.28)), .07, .95)
    for i in range(4): x, y = -.02 + .12 * i, .34 - .085 * i; s.up(stroke(.045, (x - .10, y - .12), (x + .05, y + .04), smooth=False), .02, 1.)
    return s.h
def scissors():
    s = Pad()
    for k in (1, -1): s.up(lambda c: (c.save(), c.scale(k, 1), c.drawPath(poly((-.05, -.02), (.33, .84), (.40, .80), (.12, -.10), smooth=False), P()), c.drawPath(poly((.0, .05), (-.22, -.32), close=False, smooth=False), P(.10)), c.drawOval(skia.Rect.MakeLTRB(-.50, -.76, -.12, -.28), P(.10)), c.restore()), .06, .6 + .2 * (k > 0))
    s.up(oval(.0, .06, .06, .06), .05, 1.); return s.h
def carrot():
    s = Pad(); s.up(path((-.30, .22), (-.05, .40), (.18, .20), (-.02, -.20), (-.30, -.62), (-.52, -.86), (-.50, -.50), (-.40, -.10)), .2, .85)
    for i in range(4): x, y = -.12 - .08 * i, .10 - .20 * i; s.up(stroke(.03, (x - .12, y + .02), (x + .02, y - .03)), .015, .4, how='set')
    for i in range(5): t = 1.9 - .42 * i; s.up(path((-.02, .28), (.10 + .5 * math.cos(t) - .1 * math.sin(t), .32 + .55 * math.sin(t) + .1 * math.cos(t)), (.02 + .74 * math.cos(t), .30 + .74 * math.sin(t)), (.06 + .5 * math.cos(t) + .1 * math.sin(t), .30 + .5 * math.sin(t) - .1 * math.cos(t))), .06, .55 + .05 * i)
    return s.h
def barley():
    s = Pad(); s.up(stroke(.04, (.02, -.9), (-.02, -.3), (.0, .3)), .03, .5)
    for i in range(7):
        y = -.28 + .13 * i
        for k in (1, -1): s.up(stroke(.014, (k * .12, y + .1), (k * (.30 - .015 * i), y + .55)), .01, .35); s.up(oval(k * .10, y, .065, .115, -k * 24), .06, .85)
    s.up(oval(0, .66, .06, .12), .06, .9); s.up(path((.02, -.75), (.22, -.55), (.45, -.52), (.25, -.70)), .05, .5); return s.h
def clay():
    """Rows of wedges, as a reed leaves them. They are not a text."""
    r = np.random.default_rng(29); s = Pad(); s.h += .6
    for j in range(5):
        y = .68 - j * .34; x = -.78
        s.up(stroke(.012, (-.88, y - .17), (.88, y - .17), smooth=False), .006, .48, how='set')
        while x < .74:
            for _ in range(int(r.integers(2, 5))):
                a = r.choice([0., -math.pi / 2, -math.pi / 4]); l = r.uniform(.10, .17); X, Y = x + r.uniform(0, .10), y + r.uniform(-.09, .09); ca, sa = math.cos(a), math.sin(a); s.up(path((X - .035 * sa, Y + .035 * ca), (X + .035 * sa, Y - .035 * ca), (X + l * ca, Y + l * sa), smooth=False), .03, .12, how='set')
            x += r.uniform(.17, .25)
    return s.h
def mug():
    s = Pad(); s.up(stroke(.11, (.34, .30), (.74, .34), (.72, -.32), (.34, -.34)), .06, .5); s.up(path((-.44, .42), (.38, .42), (.42, -.66), (-.48, -.66), smooth=False), .3, .75); [s.up(stroke(.05, (x, .28), (x * 1.06, -.52), smooth=False), .03, .95) for x in (-.27, -.03, .21)]
    s.up(lambda c: [c.drawCircle(x, y, r, P()) for x, y, r in ((-.38, .48, .15), (-.18, .58, .18), (.06, .56, .19), (.28, .50, .16), (-.05, .70, .13))], .14, .95); return s.h
def rider():
    s = Pad(); legs = ((-.40, -.18, -.66, -.44, -.52, -.72), (-.30, -.2, -.30, -.5, -.44, -.74), (.30, -.14, .58, -.30, .54, -.58), (.22, -.16, .44, -.42, .66, -.62)); [s.up(stroke(.085, *zip(q[::2], q[1::2]), smooth=False), .05, .5) for q in legs]
    s.up(path((-.50, .08), (-.46, -.20), (.0, -.20), (.30, -.24), (.42, .05), (.62, .38), (.50, .46), (.30, .18), (-.1, .10)), .16, .75); s.up(path((.46, .48), (.60, .52), (.86, .28), (.80, .20), (.58, .30)), .08, .8); s.up(path((-.46, .06), (-.78, .12), (-.88, -.22), (-.64, -.02)), .06, .5)
    s.up(path((-.16, .50), (.06, .52), (.10, .10), (-.14, .08)), .1, .95); s.up(stroke(.09, (-.02, .12), (.12, -.12), (.02, -.30), smooth=False), .05, .95); s.up(stroke(.07, (.0, .42), (.18, .28), (.36, .30)), .04, .95); s.up(oval(-.04, .62, .10, .11), .08, 1.); s.up(oval(-.04, .71, .24, .045), .03, .95); s.up(path((-.15, .72), (.07, .72), (.05, .88), (-.13, .88)), .05, 1.); return s.h
def cash():
    """An iron coin with a square hole and four characters of no particular reign."""
    import engrave as E; s = Pad(); s.up(lambda c: c.drawCircle(0, 0, .88, P(.12)), .06, .8); s.up(lambda c: c.drawRect(skia.Rect.MakeLTRB(-.25, -.25, .25, .25), P(.09)), .04, .8); f = E.font('zh', .40)
    for ch, x, y in (('通', 0, .53), ('行', 0, -.53), ('川', .53, 0), ('用', -.53, 0)): s.up(lambda c: (c.save(), c.translate(x, y), c.scale(1, -1), c.drawString(ch, -.2, .15, f, P()), c.restore()), .025, .75)
    return s.h
def fishy():
    s = Pad(); s.up(path((-.45, .0), (-.85, .38), (-.72, .0), (-.85, -.38)), .1, .5); s.up(oval(.08, .0, .62, .36), .3, .85); s.up(oval(.42, .10, .07, .07), .05, 1.); s.up(stroke(.03, (.66, -.08), (.55, -.13), (.46, -.12)), .015, .4, how='set'); return s.h
def rosette():
    y, x = np.mgrid[1:-1:Z * 1j, -1:1:Z * 1j]; r, t = np.hypot(x, y), np.arctan2(y, x); return np.where(r < .92, .5 + .5 * np.cos(9 * t + 12 * r) * np.cos(14 * r), 0).astype('f4')
def stick():
    s = Pad(); s.up(path((-.86, .22), (.86, .22), (.86, -.22), (-.86, -.22), smooth=False), .1, .75); s.up(stroke(.02, (-.86, .02), (-.4, -.04), (0, .05), (.4, -.03), (.86, .03)), .01, .3, how='set')
    for x, w in ((-.66, .10), (-.48, .10), (-.30, .10), (-.05, .06), (.10, .06), (.25, .06), (.48, .03), (.58, .03), (.68, .03)): s.up(path((x - w * .7, .24), (x + w * .7, .24), (x, .02), smooth=False), .03, .15, how='set')
    return s.h
def note():
    s = Pad(); s.up(path((-.88, .48), (.88, .48), (.88, -.48), (-.88, -.48), smooth=False), .03, .45); s.up(path((-.78, .38), (.78, .38), (.78, -.38), (-.78, -.38), smooth=False), .03, .28, how='set'); s.up(oval(-.30, 0, .26, .30), .1, .9); s.up(oval(-.30, .02, .12, .16), .06, .5, how='set')
    for i in range(4): s.up(stroke(.05, (.12, .22 - .14 * i), (.62, .22 - .14 * i), smooth=False), .025, .8)
    return s.h
def ingot():
    s = Pad(); s.up(path((-.62, .30), (.62, .30), (.86, -.36), (-.86, -.36), smooth=False), .06, .55); s.up(path((-.50, .22), (.50, .22), (.66, -.22), (-.66, -.22), smooth=False), .12, .95); return s.h
def phone():
    s = Pad(); c_ = lambda c: c.drawRoundRect(skia.Rect.MakeLTRB(-.42, -.80, .42, .80), .1, .1, P()); s.up(c_, .06, .8); s.up(path((-.33, .66), (.33, .66), (.33, -.60), (-.33, -.60), smooth=False), .02, .35, how='set'); s.up(oval(0, -.70, .05, .05), .03, .4, how='set'); [s.up(lambda c, r=r: c.drawArc(skia.Rect.MakeLTRB(-r, -r - .2, r, r - .2), 45, 90, False, P(.055)), .03, .9) for r in (.16, .30, .44)]; return s.h
def stone():
    s = Pad(); s.up(oval(0, 0, .86, .83), .10, .7); s.up(oval(.02, .01, .62, .60), .25, .22, .66); s.up(oval(0, 0, .17, .17), .06, .0, how='set'); return s.h
def atlas(): return np.stack([(np.clip(cv2.GaussianBlur(globals()[n](), (0, 0), 1.6), 0, 1) * 255).astype(np.uint8) for n in NAMES]).copy()


if __name__ == '__main__':
    from PIL import Image; import pathlib; a = atlas(); pathlib.Path('build/check').mkdir(parents=True, exist_ok=True); Image.fromarray(np.vstack([np.hstack(a[i:i + 6]) for i in (0, 6)])).resize((1536, 512)).save('build/check/relief.png')

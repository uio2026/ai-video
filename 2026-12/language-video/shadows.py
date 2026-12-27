"""Everybody in this film is a shadow: people, a camel, a boat, hands. Feet at 0, up is negative, a grown person is 1.7 high."""
from sand import *
def st(p, w): q = skia.Paint(p); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join); return q
def arm(c, p, x, y, a, b, k=1., w=.10):
    """a and b: the angles of the upper and the lower arm, from hanging down, in degrees; positive is outwards on the right."""
    a, b = math.radians(a), math.radians(b); e = (x + .31 * k * math.sin(a), y + .31 * k * math.cos(a)); h = (e[0] + .29 * k * math.sin(b), e[1] + .29 * k * math.cos(b)); c.drawPath(poly([(x, y), e, h]), st(p, w * k)); c.drawCircle(*h, .062 * k, p); return h
def person(l=(-14, -8), r=(14, 8), skirt=False, hair=0, walk=0., k=1., lean=0., hat=False, turn=0.):
    def f(c, p):
        c.save(); c.scale(k, k); c.rotate(lean)
        if skirt: c.drawPath(spl([(-.14, -.95), (-.30, -.22), (0, -.18), (.30, -.22), (.14, -.95)], True, .6), p); [c.drawPath(poly([(sx * .09, -.25), (sx * (.09 + .10 * walk * sx), 0)]), st(p, .09)) for sx in (-1, 1)]
        else: [c.drawPath(poly([(sx * .085, -.86), (sx * .095 + .12 * walk * sx, -.42), (sx * .10 + .20 * walk * sx, -.02), (sx * .10 + .20 * walk * sx + .07, 0)]), st(p, .135)) for sx in (-1, 1)]
        c.drawPath(spl([(-.17, -1.36), (-.20, -1.22), (-.15, -.95), (-.17, -.78), (.17, -.78), (.15, -.95), (.20, -1.22), (.17, -1.36), (.06, -1.42), (-.06, -1.42)], True, .8), p); c.drawPath(poly([(0, -1.4), (0, -1.5)]), st(p, .10)); c.drawOval(skia.Rect(-.108 + .02 * turn, -1.72, .108 + .02 * turn, -1.45), p); turn and c.drawPath(spl([(.09 * turn, -1.63), (.145 * turn, -1.575), (.09 * turn, -1.53)], True), p)
        if hair == 1: c.drawOval(skia.Rect(-.13, -1.76, .13, -1.50), p); c.drawOval(skia.Rect(-.07, -1.86, .07, -1.72), p)
        if hair == 2: c.drawPath(spl([(-.12, -1.70), (0, -1.77), (.12, -1.70), (.16, -1.42), (.10, -1.36), (-.10, -1.36), (-.16, -1.42)], True), p)
        if hat: c.drawPath(spl([(-.26, -1.64), (0, -1.69), (.26, -1.64), (.12, -1.67), (.09, -1.80), (-.09, -1.80), (-.12, -1.67)], True, .8), p)
        arm(c, p, -.165, -1.32, *l); arm(c, p, .165, -1.32, *r); c.restore()
    return f
def child(l=(-20, -10), r=(20, 10), hair=0, k=.62, walk=0., turn=0.):
    def f(c, p):
        c.save(); c.scale(k, k); [c.drawPath(poly([(sx * .09, -.62), (sx * .10 + .16 * walk * sx, -.02), (sx * .10 + .16 * walk * sx + .07, 0)]), st(p, .15)) for sx in (-1, 1)]; c.drawPath(spl([(-.17, -1.10), (-.21, -.80), (-.22, -.52), (.22, -.52), (.21, -.80), (.17, -1.10), (0, -1.16)], True, .8), p); c.drawOval(skia.Rect(-.175, -1.56, .175, -1.16), p); turn and c.drawPath(spl([(.15 * turn, -1.40), (.215 * turn, -1.33), (.15 * turn, -1.28)], True), p); hair == 1 and [c.drawOval(skia.Rect(sx * .19 - .07, -1.62, sx * .19 + .07, -1.46), p) for sx in (-1, 1)]; hair == 2 and c.drawPath(spl([(-.18, -1.52), (0, -1.62), (.18, -1.52), (.23, -1.18), (-.23, -1.18)], True), p); arm(c, p, -.17, -1.04, *l, k=.85, w=.11); arm(c, p, .17, -1.04, *r, k=.85, w=.11); c.restore()
    return f
def baby(up=0.):
    def f(c, p): c.drawPath(spl([(-.26, 0), (-.23, -.26), (-.13, -.42), (.13, -.42), (.23, -.26), (.30, -.04), (.42, 0)], True, .8), p); c.drawOval(skia.Rect(-.17, -.78, .17, -.40), p); c.drawPath(spl([(0, -.77), (.05, -.86), (.02, -.80)], True), p); arm(c, p, -.12, -.36, -40 - 90 * up, -60 - 100 * up, .5, .15); arm(c, p, .12, -.36, 40 + 90 * up, 60 + 100 * up, .5, .15)
    return f
def beast(body, legs, w=.09, extra=None):
    """body: a soft outline; legs: where they are joined, how long, and their beat."""
    def make(u=0., walk=1.):
        def f(c, p): c.drawPath(spl(body, True, .9), p); [c.drawPath(poly([(x, y), (x + .5 * a, y * .48), (x + a, 0)]), st(p, w)) for x, y, ph in legs for a in [walk * .16 * abs(y) * math.sin(u * 5 + ph)]]; extra and extra(c, p, u)
        return f
    return make
horse = beast([(-.92, -1.05), (-.86, -1.28), (-.4, -1.24), (.2, -1.24), (.52, -1.38), (.78, -1.78), (.86, -1.94), (.93, -1.80), (1.20, -1.52), (1.14, -1.42), (.96, -1.52), (.80, -1.26), (.66, -.98), (.2, -.80), (-.4, -.82), (-.80, -.86)], [(-.78, -.95, 0), (-.66, -.95, 3.1), (.42, -.95, 1.6), (.56, -.95, 4.6)], .10, lambda c, p, u: (c.drawPath(spl([(-.88, -1.2), (-1.12, -1.0 + .05 * math.sin(u * 4)), (-1.08, -.55)], False), st(p, .10)), c.drawPath(spl([(.42, -1.30), (.60, -1.72), (.80, -1.92)], False), st(p, .10))))
camel = beast([(-1.0, -1.15), (-.92, -1.42), (-.62, -1.48), (-.42, -1.90), (-.20, -1.52), (.05, -1.50), (.24, -1.92), (.46, -1.46), (.72, -1.28), (.92, -1.42), (1.04, -1.86), (1.14, -2.08), (1.48, -2.02), (1.44, -1.90), (1.24, -1.88), (1.16, -1.50), (.98, -1.10), (.62, -1.0), (0, -.98), (-.72, -.98)], [(-.86, -1.12, 0), (-.72, -1.12, 3.1), (.52, -1.12, 1.6), (.68, -1.12, 4.6)], .10, lambda c, p, u: (c.drawPath(spl([(-.98, -1.3), (-1.16, -1.0), (-1.10, -.80)], False), st(p, .05)), c.drawPath(spl([(-.30, -1.52), (-.42, -1.16), (-.02, -1.12), (.12, -1.50)], True), p)))
dog = beast([(-.62, -.62), (-.55, -.78), (0, -.74), (.34, -.80), (.50, -1.04), (.56, -1.16), (.66, -1.05), (.92, -.92), (.90, -.83), (.68, -.82), (.54, -.62), (.40, -.46), (0, -.44), (-.5, -.46)], [(-.52, -.55, 0), (-.42, -.55, 3.1), (.30, -.55, 1.6), (.40, -.55, 4.6)], .085, lambda c, p, u: c.drawPath(spl([(-.58, -.70), (-.80, -.92), (-.78 + .06 * math.sin(u * 14), -1.12)], False), st(p, .07)))
mouse = beast([(-.42, -.06), (-.40, -.34), (-.10, -.46), (.16, -.38), (.30, -.36), (.56, -.16), (.30, -.05)], [(-.25, -.10, 0), (.2, -.10, 3.)], .05, lambda c, p, u: (c.drawCircle(.20, -.44, .095, p), c.drawPath(spl([(-.40, -.10), (-.70, -.05), (-.92, -.20), (-1.12, -.10)], False), st(p, .035))))
croc = beast([(-1.9, -.05), (-1.2, -.28), (-.5, -.40), (.3, -.40), (.62, -.46), (.72, -.52), (.80, -.44), (1.60, -.24), (1.62, -.16), (.80, -.16), (.3, -.12), (-.6, -.10)], [(-.5, -.2, 0), (-.2, -.2, 3.), (.3, -.2, 1.5), (.5, -.2, 4.5)], .10, lambda c, p, u: [c.drawPath(poly([(-1.2 + .2 * i, -.30 - .02 * i), (-1.1 + .2 * i, -.42 - .012 * i), (-1.0 + .2 * i, -.30 - .02 * i)], True), p) for i in range(7)])
def bird(u=0.):
    def f(c, p): b = .03 * math.sin(u * 6); c.drawPath(spl([(-.62, -.30), (-.25, -.36), (0, -.62), (.16, -.84 + b), (.30, -.84 + b), (.44, -.74 + b), (.32, -.68 + b), (.30, -.44), (.10, -.24), (-.2, -.22)], True, .9), p); [c.drawPath(poly([(q, -.25), (q + .02, 0), (q + .12, 0)]), st(p, .035)) for q in (.02, .10)]
    return f
def phone(ring=0.):
    def f(c, p): c.save(); c.rotate(3 * ring); c.drawPath(spl([(-.50, 0), (-.46, -.30), (-.24, -.52), (.24, -.52), (.46, -.30), (.50, 0)], True, .7), p); c.drawPath(spl([(-.60, -.56), (-.58, -.74), (-.30, -.82), (.30, -.82), (.58, -.74), (.60, -.56), (.38, -.56), (.30, -.66), (-.30, -.66), (-.38, -.56)], True, .7), p); [c.drawPath(poly([(q, -.5), (q, -.70)]), st(p, .07)) for q in (-.17, .17)]; c.restore()
    return f
def boat(u=0.):
    """A sailing canoe with an outrigger."""
    def f(c, p): c.save(); c.rotate(3 * math.sin(u * 1.6)); c.drawPath(spl([(-1.15, -.26), (-.95, -.06), (0, 0), (.95, -.06), (1.2, -.32), (.9, -.18), (0, -.14), (-.9, -.16)], True, .8), p); c.drawPath(poly([(.02, -.1), (.10, -1.75)]), st(p, .045)); c.drawPath(spl([(.02, -.24), (.62, -.70), (.70, -1.45), (.42, -2.05), (.30, -1.5), (.10, -1.0)], True, .7), p); c.drawPath(poly([(.02, -.24), (.42, -2.08)]), st(p, .04)); c.drawOval(skia.Rect(-.52, -.60, -.36, -.42), p); c.drawPath(spl([(-.55, -.12), (-.55, -.42), (-.33, -.42), (-.33, -.12)], True, .6), p); c.restore()
    return f
def ship(u=0.):
    """Three masts, for the company that carried tea."""
    def f(c, p):
        c.save(); c.rotate(2 * math.sin(u * 1.3)); c.drawPath(spl([(-1.25, -.62), (-1.10, -.10), (-.8, 0), (.9, 0), (1.12, -.16), (1.42, -.46), (.9, -.34), (-.6, -.32), (-.75, -.58)], True, .6), p)
        for x, h in ((-.62, 1.5), (.05, 1.95), (.70, 1.6)): c.drawPath(poly([(x, -.2), (x, -h)]), st(p, .045)); [c.drawPath(spl([(x - .30 * q, -a), (x + .30 * q, -a), (x + .36 * q, -b), (x - .24 * q, -b)], True, .35), p) for a, b, q in ((h * .95, h * .70, .75), (h * .66, h * .30, 1.))]
        c.drawPath(poly([(1.2, -.4), (1.75, -.72)]), st(p, .04)); c.restore()
    return f
def bowl(u=0.):
    def f(c, p): c.drawPath(spl([(-.62, -.52), (-.46, -.14), (-.22, -.02), (.22, -.02), (.46, -.14), (.62, -.52)], True, .5), p); c.drawRect(skia.Rect(-.22, -.05, .22, .04), p); [c.drawPath(spl([(q + .06 * math.sin(u * 2 + q * 9 + j), -.66 - .16 * j) for j in range(6)], False), st(p, .06)) for q in (-.28, 0, .28)]; c.drawPath(poly([(.30, -.55), (.80, -1.15)]), st(p, .035)); c.drawPath(poly([(.38, -.55), (.90, -1.10)]), st(p, .035))
    return f
def hand(F=(1, 1, 1, 1, 1), spread=1., r=0., k=1., flip=1):
    """An open hand on its wrist; F is how far each finger is stretched, thumb first."""
    def f(c, p):
        c.save(); c.scale(k * flip, k); c.rotate(r); c.drawPath(poly([(0, .9), (0, -.1)]), st(p, .34)); c.drawPath(spl([(-.25, -.05), (-.30, -.42), (-.24, -.68), (.24, -.70), (.30, -.42), (.22, -.05)], True, .8), p)
        for i, (x, l, a) in enumerate(((-.27, .42, -48), (-.19, .50, -13), (-.05, .56, -4), (.09, .53, 5), (.21, .42, 15))):
            q = math.radians(a * spread); l = l * (.30 + .70 * F[i]); y = -.34 if i == 0 else -.66; c.drawPath(spl([(x, y), (x + .5 * l * math.sin(q), y - .5 * l * math.cos(q)), (x + l * math.sin(q * 1.1), y - l * math.cos(q * 1.1))], False), st(p, .115 if i else .13))
        c.restore()
    return f

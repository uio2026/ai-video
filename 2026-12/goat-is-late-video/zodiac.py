"""The cast. Every animal faces left and is drawn around the middle of its body, on a scale where a pane is 384 by 360."""
import math
from pathlib import Path
import skia
from paper import *
HERE = Path(__file__).resolve().parent; _f = {}
def glyphs(tx, size, font='Chango', track=0.):
    """Lettering as an outline, centred on 0, with its foot on the line."""
    k = tx, size, font, track
    if k not in _f:
        tf = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{font}.ttf')); ft = skia.Font(tf, size); ids = ft.textToGlyphs(tx); W = ft.getWidths(ids); q = skia.Path(); x = 0; parts = []
        for i, w in zip(ids, W):
            p = ft.getPath(i); p = p if p is not None else skia.Path(); r = skia.Path(); p.offset(x, 0, r); parts.append(r); x += w + track
        L = x - track; out = []
        for r in parts: r.offset(-L / 2, 0); out.append(r); q.addPath(r)
        _f[k] = q, out, L
    return _f[k]

# ---------- pieces that several animals share ----------
def eye(b, x, y, r=9., look=(0, 0), lid=0., pupil='round', a=0., brow=None):
    """The white is a hole and the pupil is paper. lid 0 is wide open, 1 is shut, below 0 is startled."""
    o = max(1 - lid, .0); ry = r * (.86 if lid >= 0 else .86 - lid * .28) * o
    with b.push(x, y, a):
        if o < .12: b.slit(spline([(-r, 0), (0, r * .35), (r, 0)], False), w=r * .34); return
        q = circ(0, 0, r * (1 if lid >= 0 else 1 - lid * .12), ry); b.cut(q); b.c.save(); b.c.clipPath(q, True); lx, ly = look[0] * r * .42, look[1] * r * .34
        b.part({'round': lambda: circ(lx, ly, r * .50), 'bar': lambda: box(lx - r * .62, ly - r * .26, r * 1.24, r * .52, r * .2), 'slit': lambda: circ(lx, ly, r * .24, r * .72)}[pupil]()); b.c.restore()
        if brow is not None: b.slit(spline([(-r * 1.25, -ry - r * .45 + brow * r * .5), (0, -ry - r * .75), (r * 1.25, -ry - r * .45 - brow * r * .5)], False), w=r * .30)
def leg(b, hip, foot, l1, l2, w=(30, 19, 12, 13), bend=1, hoof=True, gap=0., fold=True, cut=True):
    k = knee(hip, foot, l1, l2, bend); d = math.atan2(foot[1] - k[1], foot[0] - k[0]); q = ribbon([hip, (lerp(hip[0], k[0], .55), lerp(hip[1], k[1], .55)), k, (lerp(k[0], foot[0], .55), lerp(k[1], foot[1], .55)), foot], (w[0], lerp(w[0], w[1], .6), w[1], w[2], w[2]), 30)
    b.part(q, gap)
    if hoof:
        with b.push(*foot, d - math.pi / 2): h = w[3]; b.part(poly([(-h * .62, -4), (h * .62, -4), (h * .86, h * .95), (-h * .86, h * .95)])); b.slit(poly([(-h, -5), (h, -5)]), w=3.)
    if fold: e = math.atan2(k[1] - hip[1], k[0] - hip[0]); turn = (d - e + math.pi) % math.tau - math.pi; b.pleat(q, k, (e + d) / 2 + (math.pi / 2 if turn > 0 else -math.pi / 2), turn * .8, w[1] * 1.5)
    if cut: b.cut(drop(lerp(hip[0], k[0], .35), lerp(hip[1], k[1], .35), l1 * .46, w[1] * .34, math.atan2(k[1] - hip[1], k[0] - hip[0])))
    return k
GAITS = {'walk': ((0, .5, .75, .25), .62), 'trot': ((0, .5, .5, 0), .5), 'gallop': ((.0, .12, .52, .64), .30)}
def feet(ph, stride, lift, gait='gallop'):
    """Foot offsets (hind far, hind near, fore far, fore near) at phase ph of a stride; the animal goes left."""
    o, duty = GAITS[gait]; out = []
    for q in o:
        u = (ph + q) % 1
        if u < duty: v = u / duty; out.append((lerp(-.5, .5, v) * stride, 0.))
        else: v = (u - duty) / (1 - duty); out.append((lerp(.5, -.5, v * v * (3 - 2 * v)) * stride, -lift * math.sin(math.pi * v) ** .8))
    return out

# ---------- what the Goat eats: the same outline is a decoration, and later a hole ----------
def butterfly(x, y, r, flap=1., a=0.):
    q = []
    for s in (-1, 1):
        W = lambda P: spline([(x + rot(s * u * flap * r, v * r, a)[0], y + rot(s * u * flap * r, v * r, a)[1]) for u, v in P]); q += [W([(.08, -.08), (.30, -.62), (.82, -.86), (1., -.52), (.72, -.08), (.30, .06)]), W([(.08, .08), (.42, .10), (.80, .30), (.76, .66), (.50, .84), (.22, .50)])]
    u, v = rot(0, 1, a); body = ribbon([(x - u * r * .45, y - v * r * .45), (x, y), (x + u * r * .5, y + v * r * .5)], (r * .10, r * .16, r * .06)); f = [ribbon([(x + rot(s * .02 * r, -.42 * r, a)[0], y + rot(s * .02 * r, -.42 * r, a)[1]), (x + rot(s * .22 * r, -.78 * r, a)[0], y + rot(s * .22 * r, -.78 * r, a)[1]), (x + rot(s * .40 * r, -.96 * r, a)[0], y + rot(s * .40 * r, -.96 * r, a)[1])], (r * .05, r * .05, r * .10)) for s in (-1, 1)]
    return join(*q, body, *f)
def fish(x, y, r, wag=0., a=0.):
    P = [(-1, -.02), (-.72, -.30), (-.2, -.44), (.35, -.24), (.62, -.06), (.98, -.44 + wag * .4), (.90, 0 + wag * .3), (1.02, .42 + wag * .4), (.62, .08), (.3, .30), (-.25, .42), (-.72, .24)]; f = lambda u, v: (x + rot(u * r, v * r, a)[0], y + rot(u * r, v * r, a)[1])
    return join(spline([f(*p) for p in P]), spline([f(-.30, -.40), f(-.02, -.74), (*f(.34, -.62), 0), f(.20, -.28)]), spline([f(-.20, .38), f(.04, .66), (*f(.26, .60), 0), f(.14, .30)]))
def fish_cuts(x, y, r, a=0.):
    f = lambda u, v: (x + rot(u * r, v * r, a)[0], y + rot(u * r, v * r, a)[1]); return [circ(*f(-.68, -.06), r * .075)] + [moon(*f(-.36 + .22 * i + .11 * (j % 2), -.18 + .18 * j), r * .10, a + math.pi) for i in range(4) for j in range(3) if i + (j != 1) < 4] + [spline([f(-.50, -.26), f(-.42, 0), f(-.50, .24), f(-.47, 0)])]
def spark(x, y, r, a=0., n=12, inner=.26, burst=0.):
    """A paper firework: long and short rays round a small flower. burst opens it."""
    q = [blossom(x, y, r * inner, 6, a, .1)]
    for k in range(n):
        b = a + k * math.tau / n; l = r * (1 if k % 2 == 0 else .72); g = r * (inner + .10 + burst * .35); q += [drop(x + g * math.cos(b), y + g * math.sin(b), l - g, r * .115, b)]
        if k % 2 == 0: q.append(circ(x + (l + r * .12) * math.cos(b), y + (l + r * .12) * math.sin(b), r * .055))
    return join(*q)
def fu_sheet(x, y, r): return poly([(x, y - r), (x + r, y), (x, y + r), (x - r, y)])
def fu_glyph(x, y, r, a=math.pi):
    """福, upside down as it is often hung: 'upside down' sounds like 'has arrived'."""
    q, _, _ = glyphs('福', r * 1.12, 'MaShanZheng'); m = skia.Matrix(); m.setRotate(math.degrees(a)); m.postTranslate(x, y); o = skia.Path(); bb = q.getBounds(); p = skia.Path(); q.offset(-bb.centerX(), -bb.centerY(), p); p.transform(m, o); return o
def wan_glyph(x, y, s):
    q, _, _ = glyphs('晚', s, 'MaShanZheng'); bb = q.getBounds(); p = skia.Path(); q.offset(x - bb.centerX(), y - bb.centerY(), p); return p
def plume(x, y, r, a=0., open_=1.):
    """The three feathers that the Rooster is missing."""
    q = []
    for i, d in enumerate((-.42, 0., .40)): b = a + d * open_; l = r * (.86, 1., .80)[i]; q.append(ribbon([(x, y), (x + l * .5 * math.cos(b - .16), y + l * .5 * math.sin(b - .16)), (x + l * .9 * math.cos(b + .06), y + l * .9 * math.sin(b + .06)), (x + l * math.cos(b + .34), y + l * math.sin(b + .34))], (r * .07, r * .22, r * .24, r * .04), 22))
    return join(*q)
def glory(x, y, r, a=0., open_=1.):
    """The same feathers, more than it ever had, each with its rib."""
    q = []
    for i, d in enumerate((-.86, -.44, -.04, .36, .74)):
        b = a + d * open_; l = r * (.80, .95, 1.06, .96, .80)[i]; P = [(x + l * u * math.cos(b + v), y + l * u * math.sin(b + v)) for u, v in ((0, 0), (.5, -.13), (.88, .05), (1., .30))]; f = ribbon(P, (r * .05, r * .17, r * .20, r * .03), 24); q.append(skia.Op(f, join(ribbon([(lerp(P[0][0], P[1][0], .5), lerp(P[0][1], P[1][1], .5)), P[1], P[2]], (r * .012, r * .026, r * .010), 16, False), teeth(P[:3], r * .075, n=9, side=1, lean=.9, w=r * .016)), skia.PathOp.kDifference_PathOp))
    return join(*q)
HOLES = {'butterfly': lambda: butterfly(-58, -18, 36, 1., -.12), 'wan': lambda: wan_glyph(-68, 40, 40), 'fish': lambda: fish(-8, 44, 33, 0, .06), 'firework': lambda: spark(10, -20, 34, .1), 'tail': lambda: plume(54, 2, 54, -.86), 'fu': lambda: fu_glyph(62, 38, 44)}

# ---------- the Goat ----------
GOAT = dict(feet=((72, 112), (90, 112), (-68, 112), (-50, 112)), y=0., tilt=0., neck=0., head=0., jaw=0., ear=0., tail=0., beard=0., look=(-.2, 0), lid=.22, brow=None, chew=0.)
def goat(b, eaten=(), extra=None, **pose):
    """The plainest of the twelve: no pattern at all, until it has eaten some."""
    p = GOAT | pose; Y = p['y']; T = p['tilt']; B = lambda x, y: (rot(x, y, T)[0], rot(x, y, T)[1] + Y); hf, hn, ff, fn = p['feet']
    leg(b, B(66, 24), hf, 46, 52, (36, 20, 14, 14), -1, cut=False); leg(b, B(-68, 30), ff, 44, 46, (32, 19, 14, 14), 1, cut=False)
    with b.push(0, Y, T):
        with b.push(100, -34, p['tail']): b.part(spline([(-14, 14), (-6, -8), (12, -30), (32, -38, 0), (30, -16), (12, 10)]))
        with b.push(-80, -24, p['neck']):      # neck and head hang on one another, so that a nod folds the neck
            hx, hy = -26, -62; neck = ribbon([(24, 18), (-4, -20), (hx + 14, hy + 8)], (100, 66, 50), 24); b.part(neck); b.pleat(neck, (12, 2), -.4, p['neck'] * 1.4, 62, 7, 1.5)
            with b.push(hx, hy, p['head'], 1.24):
                horn = lambda dx, dy: ribbon([(-4 + dx, -16 + dy), (4 + dx, -52 + dy), (28 + dx, -78 + dy), (58 + dx, -78 + dy), (76 + dx, -62 + dy)], (21, 18, 13, 8, 2), 30)
                b.part(horn(15, 5))
                with b.push(-16, 16, p['jaw']):       # the jaw, with the beard on it
                    with b.push(-32, 12, p['beard']): b.part(spline([(-14, -4), (12, -6), (10, 14), (12, 32), (-4, 54, 0), (-6, 34), (-16, 16)])); b.cut(ribbon([(-1, 6), (0, 20), (-2, 38)], (1, 4.5, 1)))
                    b.part(spline([(4, -10), (-50, -3), (-58, 4), (-50, 13), (-24, 14), (4, 8)]))
                if extra: extra(b)                     # what it has in its mouth goes between jaw and lip
                b.part(spline([(16, -14), (-4, -30), (-26, -25), (-54, -6), (-75, 3), (-81, 15), (-68, 22), (-44, 18), (-18, 28), (10, 20), (20, 4)])); b.slit(spline([(-79, 18), (-62, 24.5), (-42, 20), (-34, 13)], False), w=2.8)
                b.part(horn(0, 0), 3.2); [b.slit(spline([(x0, y0), ((x0 + x1) / 2 + 2, (y0 + y1) / 2 + 3), (x1, y1)], False), w=2.4) for x0, y0, x1, y1 in ((-7, -34, 9, -30), (-1, -48, 14, -40), (9, -63, 20, -52), (23, -74, 28, -62), (39, -80, 39, -69))]
                with b.push(15, -8, p['ear']): e = spline([(-6, -6), (16, -12), (42, 2), (52, 16, 0), (28, 18), (4, 10)]); b.part(e, 3.2); b.cut(ribbon([(8, 0), (24, 2), (39, 10)], (2, 6, 1)))
                b.cut(ribbon([(-71, 7), (-68, 10), (-63, 9)], (2, 4.4, 2))); eye(b, -25, -3, 13, p['look'], p['lid'], 'bar', .10, p['brow'])
        body = spline([(-108, 0), (-98, -44), (-52, -62), (0, -57), (54, -63), (96, -48), (114, -8), (106, 40), (70, 68), (8, 74), (-60, 68), (-98, 42)]); b.part(body)
    leg(b, B(84, 20), hn, 50, 52, (48, 22, 14, 15), -1, cut=False); leg(b, B(-54, 38), fn, 40, 44, (32, 19, 14, 15), 1, cut=False)
    with b.push(0, Y, T):
        for k in HOLES:
            g = eaten.get(k, 0) if isinstance(eaten, dict) else float(k in eaten)
            if g > .02: q = HOLES[k](); r = q.getBounds(); m = skia.Matrix(); m.setScale(g, g, r.centerX(), r.centerY()); o = skia.Path(); q.transform(m, o); b.cut(o)

# ---------- the other eleven ----------
def rat(b, look=(0, 0), lid=0., head=0., paw=0., tail=0., **_):
    t = tail; b.part(ribbon([(80, 84), (128, 78), (142 + 4 * t, 28), (112 + 10 * t, -18), (120 + 14 * t, -66), (146 + 18 * t, -88)], (16, 14, 11, 9, 6, 3), 40))
    body = spline([(-64, -14), (-30, -46), (22, -42), (72, -4), (100, 50), (96, 96), (58, 108), (-34, 108), (-62, 88), (-58, 44)]); b.part(body)
    b.cut(teeth([(10, -30), (56, -2), (86, 46), (86, 88)], 20, n=13, side=1), spiral(38, 66, 32, 1.5, 7, -.6), *[moon(-40 + 15 * (i % 2), 6 + 15 * i, 9, .3) for i in range(5)]); b.slit(spline([(-8, 98), (-16, 62), (8, 28), (44, 20), (74, 40)], False), w=4)
    b.part(ribbon([(-44, 92), (-66, 106), (-88, 106)], (20, 16, 10)), 0); b.part(ribbon([(20, 100), (-14, 112), (-34, 112)], (22, 16, 10)), 3)
    with b.push(-42, -22, head):
        b.part(circ(30, -48, 27)); b.cut(circ(31, -47, 14)); b.part(spline([(24, 22), (30, -16), (4, -40), (-34, -32), (-68, -6), (-92, 10), (-90, 20), (-60, 30), (-20, 34)]))
        b.part(circ(-2, -54, 30), 4); b.cut(circ(-3, -53, 17), circ(-86, 13, 4)); b.part(blossom(-3, -53, 15, 6)); b.slit(spline([(-84, 23), (-62, 24), (-46, 16)], False), w=3); eye(b, -34, -8, 11, look, lid)
        for i, (u, v) in enumerate(((-128, 0), (-130, 18), (-122, 36))): b.part(ribbon([(-72, 14), (-100, (14 + v) / 2 + 1), (u, v)], (3, 2.6, 1.4), 12, False))
        b.cut(*[drop(6 - i * 9, 22 - i * 1.5, 15, 5, -1.9 - i * .06) for i in range(4)])
    for d in (0, 10): b.part(ribbon([(-30, 26 + d), (-58, 38 + d * .6 + paw), (-82, 26 + d * .4 + paw * 1.4)], (17, 13, 9)), 3)
    b.part(spline([(-98, 18 + paw), (-88, 4 + paw), (-76, 10 + paw), (-74, 24 + paw), (-82, 38 + paw), (-94, 34 + paw)]), 2); b.cut(circ(-87, 15 + paw, 2.6), circ(-83, 27 + paw, 2.6), circ(-90, 27 + paw, 2.4))
OX = dict(feet=((74, 116), (94, 116), (-58, 116), (-36, 116)))
def ox(b, look=(0, 0), lid=.15, head=0., tail=0., feet=None, y=0., snort=0., **_):
    hf, hn, ff, fn = feet or OX['feet']; leg(b, (70, 34 + y), hf, 42, 44, (44, 26, 19, 19), -1, cut=False); leg(b, (-54, 40 + y), ff, 38, 40, (42, 26, 19, 19), 1, cut=False)
    with b.push(0, y):
        with b.push(108, -34, tail): b.part(ribbon([(-8, 0), (14, 8), (20, 44), (14, 74)], (12, 8, 6, 5))); b.part(spline([(14, 66), (26, 86), (16, 112, 0), (4, 88)])); b.cut(ribbon([(15, 80), (16, 100)], (4, 1)))
        body = spline([(-104, 14), (-94, -44), (-50, -86), (-6, -66), (50, -60), (98, -48), (116, -8), (108, 44), (70, 66), (0, 72), (-62, 68)]); b.part(body)
        b.cut(teeth([(-66, -66), (-34, -70), (0, -52), (50, -46), (92, -34)], 15, n=19, side=1), blossom(22, 2, 34, 6, .2), circ(22, 2, 5), spiral(82, 8, 21, 1.5, 6, 3.4), spiral(-38, 8, 21, 1.5, 6, -.3, -1), *[moon(-14 + 17 * i, 50, 8, math.pi / 2) for i in range(6)])
        with b.push(-88, -20, head):
            for s, dx in ((-1, 16), (1, 0)): b.part(ribbon([(-10 + dx, -36), (-38 + dx * 1.6, -52), (-52 + dx * 2.6, -86), (-30 + dx * 2.6, -112)] if s == 1 else [(6, -34), (34, -50), (44, -82), (26, -110)], (26, 23, 14, 2), 26), 3)
            b.part(ribbon([(18, -28), (44, -26), (62, -10)], (10, 20, 3)), 3); b.cut(ribbon([(28, -26), (50, -18)], (2, 6)))
            b.part(spline([(24, -26), (0, -46), (-28, -38), (-40, -8), (-56, 26), (-54, 48), (-34, 58), (-8, 50), (14, 24)]), 4)
            b.cut(blossom(-8, -26, 12, 5), spline([(-50, 32), (-44, 28), (-42, 36), (-47, 40)])); b.slit(spline([(-52, 48), (-34, 44), (-20, 34)], False), w=3.4); b.slit(circ(-46, 58, 11), w=5); b.part(ribbon([(-54, 50), (-60, 66), (-46, 74), (-34, 64), (-38, 50)], (4.5, 5, 5, 5, 4.5), 24, False)); eye(b, -20, -4, 11, look, lid)
    leg(b, (86, 30 + y), hn, 44, 46, (54, 27, 19, 20), -1); leg(b, (-36, 44 + y), fn, 36, 40, (44, 26, 19, 20), 1)
def stripe(P, w): return ribbon(P, (w * .2, w, w * .7, 0), 20, False)
def tiger(b, look=(0, 0), lid=.1, head=0., tail=0., mouth=0., feet=None, y=0., **_):
    hf, hn, ff, fn = feet or ((70, 112), (98, 112), (-44, 112), (-10, 112))
    with b.push(100, -20 + y, tail): b.part(ribbon([(-14, 16), (26, 4), (36, -42), (14, -78), (32, -104)], (20, 18, 17, 16, 10), 40)); b.cut(*[stripe([(u - 9, v + 4), (u, v - 1), (u + 10, v + 3)], 6) for u, v in ((22, -4), (33, -26), (32, -48), (22, -66))])
    leg(b, (72, 34 + y), hf, 38, 42, (48, 28, 24, 0), -1, False, cut=False); leg(b, (-34, 40 + y), ff, 36, 38, (42, 28, 24, 0), 1, False, cut=False)
    with b.push(0, y):
        b.part(spline([(-88, 0), (-70, -46), (-10, -58), (50, -52), (100, -36), (112, 6), (102, 46), (50, 64), (-30, 66), (-80, 40)]))
        b.cut(*[stripe([(u, -54 + abs(u - 30) * .06), (u + 9, -26), (u - 2, 4), (u + 6, 22)], 13) for u in (-2, 24, 50, 76)], *[stripe([(u, 62), (u + 6, 44), (u + 2, 30)], 10) for u in (-14, 12, 38)], blossom(2, 6, 0.1))
    leg(b, (86, 26 + y), hn, 42, 46, (56, 30, 25, 0), -1, False, cut=False); leg(b, (-8, 44 + y), fn, 34, 38, (44, 29, 25, 0), 1, False, cut=False)
    for f in (hf, hn, ff, fn): b.part(circ(f[0] - 7, f[1] - 4, 18, 11)); b.slit(poly([(f[0] - 16, f[1] - 1), (f[0] - 15, f[1] + 7)]), poly([(f[0] - 7, f[1]), (f[0] - 6, f[1] + 8)]), w=2.6)
    b.cut(*[stripe([(hn[0] - 12 + 3 * i, 46 + 16 * i + y), (hn[0] - 2 + 3 * i, 50 + 16 * i + y), (hn[0] + 12, 46 + 16 * i + y)], 7) for i in range(3)])
    with b.push(-66, -24 + y, head):
        for s in (-1, 1): b.part(circ(s * 46, -50, 22)); b.cut(circ(s * 46, -50, 11))
        P = [(0, -66), (44, -56), (70, -18), (66, 22), (36, 52), (0, 60), (-36, 52), (-66, 22), (-70, -18), (-44, -56)]; f = spline(P); b.part(f, 4)
        b.cut(*[drop(s * 66, -6 + 15 * i, 22 - 2 * i, 6, (0 if s < 0 else math.pi) + s * .25 * (1 - i)) for s in (-1, 1) for i in range(4)])
        for i, w in enumerate((30, 24, 34)): b.cut(box(-w / 2, -58 + i * 11, w, 5.5, 2))
        b.cut(box(-2.8, -56, 5.6, 25, 2)); [eye(b, s * 26, -8, 14, look, lid) for s in (-1, 1)]; [b.slit(spline([(s * 8, -26), (s * 26, -29), (s * 44, -20)], False), w=4) for s in (-1, 1)]
        b.cut(spline([(-12, 10), (0, 7), (12, 10), (0, 20)])); b.slit(spline([(-26, 24), (-12, 33), (0, 24), (12, 33), (26, 24)], False), poly([(0, 18), (0, 26)]), w=4)
        if mouth > .05: b.cut(circ(0, 38, 15, 13 * mouth)); b.part(poly([(-10, 26), (-4, 26), (-7, 36)])); b.part(poly([(10, 26), (4, 26), (7, 36)]))
        b.cut(*[circ(s * (18 + 8 * (i % 2)), 16 + 6 * i, 1.9) for s in (-1, 1) for i in range(2)])
def rabbit(b, look=(0, 0), lid=0., ear=0., head=0., **_):
    b.part(circ(108, 50, 24)); b.cut(teeth([(94, 34), (112, 32), (126, 48), (120, 66)], 13, n=8, side=1))
    b.part(ribbon([(70, 96), (30, 108), (-6, 108)], (30, 24, 16))); b.part(ribbon([(-46, 78), (-66, 106), (-86, 108)], (30, 20, 14)))
    b.part(spline([(-70, 20), (-48, -14), (0, -26), (56, -14), (100, 30), (102, 80), (66, 106), (0, 106), (-58, 98), (-76, 60)]))
    b.cut(spiral(52, 56, 36, 1.5, 7.5, .2), blossom(-20, 26, 24, 5, .3), circ(-20, 26, 4), teeth([(0, -14), (46, -4), (84, 30)], 17, n=10, side=1), *[moon(-56 + 16 * i, 76 + 4 * (i % 2), 9, math.pi / 2) for i in range(5)])
    with b.push(-52, -6, head):
        for i, (d, e) in enumerate(((.34, 0), (0, 1))):
            with b.push(8 + 8 * (1 - e), -30, ear * (1 if e else .7) + d): b.part(spline([(-10, 8), (-14, -36), (-2, -88), (14, -100), (24, -80), (22, -36), (12, 8)]), 4 if e else 0); b.cut(spline([(-1, -10), (-3, -42), (7, -84), (14, -60), (10, -20)])) if e else b.cut(ribbon([(4, -20), (8, -74)], (3, 6)))
        b.part(spline([(28, 20), (30, -16), (4, -38), (-30, -32), (-56, -4), (-62, 14), (-46, 30), (-12, 38)]), 4); eye(b, -20, -4, 12.5, look, lid)
        b.cut(spline([(-60, 8), (-53, 5), (-51, 12), (-56, 15)]), *[circ(-36 + 7 * (i % 2), 14 + 5 * i, 1.8) for i in range(3)], *[drop(20 - 8 * i, 30, 14, 5, -1.8 - .1 * i) for i in range(3)]); b.slit(spline([(-56, 18), (-46, 22), (-36, 19)], False), w=3)
        for v in (2, 14, 26): b.part(ribbon([(-46, 14), (-72, 8 + v * .6), (-94, v)], (2.6, 2.4, 1.2), 12, False))
DRAGON = [(-66, -56), (-26, -30), (-30, 14), (-54, 56), (-14, 88), (40, 70), (58, 20), (40, -28), (70, -66), (122, -56), (138, -92)]
def dragon(b, look=(0, 0), lid=0., head=0., beard=0., wave=0., P=None, jaw=0., n=90, w=None, feet_at=((22, -1), (52, -1), (30, -1), (60, -1)), **_):
    P = [(x + 4 * wave * math.sin(i * 1.1), y + 4 * wave * math.cos(i * 1.4)) for i, (x, y) in enumerate(P or DRAGON)]; w = w or (30, 40, 46, 48, 48, 46, 42, 36, 28, 16, 3); X, T = curve(P, n); N = np.c_[-T[:, 1], T[:, 0]]; W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
    E = [tuple(X[i] + N[i] * W[i] * .43) for i in range(2, n - 2, 5)]
    for i, s in feet_at:
        x, y = X[i]; f = (x + (-52 if i < 50 else 36) + (18 if i in (30, 60) else 0), y + (30 if i < 50 else 34)); b.part(ribbon([(x, y), ((x + f[0]) / 2 + 4, (y + f[1]) / 2 - 12), f], (26, 16, 11)), 0); [b.part(ribbon([f, (f[0] + 15 * math.cos(a), f[1] + 15 * math.sin(a))], (8, 1.5), 8, False)) for a in (2.5, 1.9, 1.2, 3.3)]
    b.part(ribbon(P, w, n), 4); b.part(teeth(E, 17, n=round(26 * n / 90), side=1, lean=-.35, w=12))
    for i in range(7, n - 8, 4):
        for j in ((-.24, .02, .28) if i % 8 == 7 else (-.10, .16)): x, y = X[i] + N[i] * W[i] * j; b.cut(moon(x, y, W[i] * .13, math.atan2(T[i, 1], T[i, 0]) + math.pi, .55))
    b.slit(spline([tuple(X[i] - N[i] * W[i] * .32) for i in range(4, n - 10, 5)], False), w=2.6); b.cut(*[ribbon([tuple(X[i] - N[i] * W[i] * .36), tuple(X[i] - N[i] * W[i] * .50)], (2.4, 2.4), 6, False) for i in range(5, n - 12, 3)])
    x, y = X[-1]; b.part(*[spline([(x - 6, y + 10), (x - 22, y - 14), (x - 6, y - 34, 0), (x + 2, y - 14), (x + 20, y - 26, 0), (x + 14, y + 4)])])
    with b.push(P[0][0] - 4, P[0][1] - 6, head):
        for i in range(6): a = -.95 + i * .42; b.part(ribbon([(6, 0), (34 * math.cos(a) + 8, 34 * math.sin(a)), (62 * math.cos(a + .22) + 8, 62 * math.sin(a + .22))], (18, 15, 1.5), 16, False), 2)      # the mane
        for d in (0, 1): b.part(ribbon([(0 + 10 * d, -18), (22 + 10 * d, -44), (26 + 12 * d, -62), (52 + 10 * d, -72)], (9, 8, 6, 2), 20), 3); b.part(ribbon([(20 + 10 * d, -40), (40 + 10 * d, -46)], (6, 1.5), 8), 0)
        with b.push(-8, 14, jaw): b.part(spline([(6, -8), (-30, 2), (-54, 0), (-56, 10), (-34, 18), (0, 14)])); [b.part(ribbon([(-46 + 13 * i, 12), (-44 + 13 * i + 5 * beard, 30), (-52 + 13 * i + 12 * beard, 46)], (9, 7, 1), 14, False), 1.6) for i in range(3)]
        b.part(spline([(18, 14), (20, -14), (0, -28), (-22, -24), (-40, -10), (-58, -18), (-74, -10), (-74, 4), (-56, 10), (-30, 8), (-8, 18)]), 3); b.cut(circ(-66, -6, 3.6), *[moon(6 - 9 * i, 4, 6, -math.pi / 2 - .3) for i in range(2)]); eye(b, -16, -10, 10.5, look, lid); b.slit(spline([(-32, -20), (-18, -27), (0, -22)], False), w=3)
        [b.part(poly([(-66 + 12 * i, 4), (-60 + 12 * i, 5), (-63 + 12 * i, 14)])) for i in range(4)]
        b.part(ribbon([(-66, -10), (-92, -22), (-100, 4), (-118, -4 + 6 * beard)], (5, 4.4, 3.4, 1.4), 24, False)); b.part(ribbon([(-60, -16), (-74, -44), (-98, -46), (-104, -62 + 5 * beard)], (5, 4.4, 3.4, 1.4), 24, False))
def snake(b, look=(0, 0), lid=.05, head=0., tongue=0., sway=0., **_):
    P = [(136, 34), (112, 62), (60, 44), (20, 74), (-30, 92), (-78, 72), (-60, 36), (-4, 34), (52, 20), (62, -16), (18, -34), (-30, -34 + 0 * sway), (-52 + 6 * sway, -66), (-30 + 12 * sway, -100)]; w = (2, 14, 22, 28, 33, 36, 38, 40, 41, 41, 40, 38, 33, 30); X, T = curve(P, 130); N = np.c_[-T[:, 1], T[:, 0]]; W = np.interp(np.linspace(0, 1, 130), np.linspace(0, 1, len(w)), w)
    for a, c in ((0, 62), (56, 100), (94, 130)):      # laid over itself in three stretches, so that every coil has an edge
        i = range(a, c); q = skia.Path(); L = [X[k] + N[k] * W[k] / 2 for k in i]; R = [X[k] - N[k] * W[k] / 2 for k in i]; q.addPoly([skia.Point(*p) for p in L + R[::-1]], True); b.part(q, 4 if a else 0)
        for k in range(max(a + (6 if a else 14), 10), min(c - (6 if c < 130 else 0), 124)):
            if k % 6 == 0: x, y = X[k]; g = W[k] * .27; t = math.atan2(T[k, 1], T[k, 0]); b.cut(poly([(x + rot(*p, t)[0], y + rot(*p, t)[1]) for p in ((-g * 1.05, 0), (0, -g), (g * 1.05, 0), (0, g))])); b.part(circ(x, y, g * .34))
            elif k % 6 == 3: [b.cut(moon(*(X[k] + s * N[k] * W[k] * .34), W[k] * .11, math.atan2(T[k, 1], T[k, 0]) + math.pi / 2 * s, .5)) for s in (-1, 1)]
    with b.push(*X[-1], head):
        if tongue > .02: L = 34 * tongue; b.part(ribbon([(-36, 6), (-36 - L, 9)], (4, 3.4), 10, False)); [b.part(ribbon([(-36 - L, 9), (-50 - L, 9 + s * 8)], (3.2, 1.2), 8, False)) for s in (-1, 1)]
        b.part(spline([(20, 16), (18, -14), (-6, -26), (-34, -14), (-50, 2), (-42, 14), (-12, 22)])); b.slit(spline([(-48, 6), (-28, 9), (-10, 5)], False), w=3); eye(b, -14, -6, 9.5, look, lid, 'slit'); b.cut(circ(-41, -1, 2.2), *[moon(10, -8 + 9 * i, 5, 0) for i in range(3)])
    b.part(join(*[circ(-6 + 15 * math.cos(k * math.tau / 5 - 1.57), 62 + 15 * math.sin(k * math.tau / 5 - 1.57), 12) for k in range(5)]), 4); b.cut(blossom(-6, 62, 21, 5, -1.57), ); b.part(circ(-6, 62, 6))
HORSE = dict(feet=((66, 122), (92, 122), (-78, 92), (-46, 122)), y=0., tilt=0., neck=0., head=0., look=(-.3, 0), lid=.05, tail=0., mane=0., ear=0., jaw=0., brow=None)
def horse(b, extra=None, **pose):
    p = HORSE | pose; Y, T = p['y'], p['tilt']; B = lambda x, y: (rot(x, y, T)[0], rot(x, y, T)[1] + Y); hf, hn, ff, fn = p['feet']; m = p['mane']
    leg(b, B(68, 10), hf, 56, 62, (40, 19, 13, 15), -1, cut=False); leg(b, B(-58, 24), ff, 48, 54, (32, 18, 13, 15), 1, cut=False)
    with b.push(0, Y, T):
        with b.push(94, -36, p['tail']): [b.part(ribbon([(-10, 4 + 3 * i), (22 + 5 * i, -12 + 7 * i), (42 + 3 * i, 20 + 14 * i), (36 + 11 * i, 70 + 7 * i)], (12, 17, 15, 1.5), 26), 2.2 if i else 0) for i in range(4)]; b.cut(teeth([(20, -8), (36, 14), (40, 50)], 16, n=9, side=-1, lean=.6))
        body = spline([(-98, -8), (-84, -46), (-44, -50), (4, -40), (56, -52), (94, -40), (106, -8), (94, 28), (56, 34), (0, 46), (-54, 48), (-90, 28)]); b.part(body)
        b.cut(blossom(66, -8, 28, 6, .2), circ(66, -8, 4), teeth([(-34, 36), (6, 34), (44, 24)], 14, n=11, side=-1), spiral(-48, 8, 23, 1.4, 6, 2.6, -1), *[moon(-8 + 15 * i, -14 - 2 * (i % 2), 8, -math.pi / 2) for i in range(4)])
        sad = spline([(-22, -47), (4, -41), (34, -47), (38, -28), (28, -12), (-10, -10), (-26, -26)])
        with b.push(-70, -26, p['neck']):
            b.part(spline([(34, -8), (22, -44), (2, -84), (-12, -104), (-36, -92), (-44, -66), (-38, -30), (-34, 14), (4, 26)]))
            for i in range(7): u = i / 6; x, y = lerp(-6, 32, u), lerp(-104, -14, u); d = .25 + m * (1 - .4 * u) + .10 * math.sin(i * 1.7); b.part(ribbon([(x - 8, y + 2), (x + 22 * math.cos(d - .5), y + 22 * math.sin(d - .5)), (x + 52 * math.cos(d), y + 52 * math.sin(d) + 6)], (15, 17, 1.5), 18, False), 2.4)
            b.cut(*[drop(-6 + 5.6 * i, -78 + 13 * i, 22, 6, math.pi - .5) for i in range(6)]); b.slit(spline([(-34, 4), (-20, 14), (2, 16)], False), w=4)
            with b.push(-22, -92, p['head']):
                b.part(spline([(6, -14), (10, -34), (22, -44, 0), (24, -20), (16, -6)])); b.part(ribbon([(8, -16), (-10, -34), (-28, -26), (-30, -8)], (10, 12, 9, 1.5), 20, False), 2)
                with b.push(-10, 14, p['jaw']): b.part(spline([(8, -8), (-36, 14), (-52, 28), (-46, 38), (-30, 34), (4, 12)]))
                if extra: extra(b)
                b.part(spline([(20, 2), (8, -20), (-12, -20), (-36, 2), (-62, 24), (-68, 36), (-58, 44), (-42, 36), (-18, 26), (12, 26)])); b.cut(ribbon([(-60, 32), (-57, 35), (-52, 34)], (2, 4.6, 2)))
                eye(b, -10, -1, 11, p['look'], p['lid'], 'round', .3, p['brow']); b.slit(spline([(-30, 0), (-24, 14), (-22, 26)], False), spline([(-50, 16), (-44, 26), (-38, 36)], False), w=3)
    leg(b, B(82, 4), hn, 60, 66, (48, 21, 13, 16), -1); leg(b, B(-48, 26), fn, 46, 52, (34, 19, 13, 16), 1)
def hand(b, x, y, r=9): b.part(circ(x, y, r))
def monkey(b, look=(0, 0), lid=.05, head=0., arm=None, far=None, tail=0., mouth=0., tool=None, tool_a=0., **_):
    b.part(ribbon([(56, 86), (112, 96), (134, 48 + 8 * tail), (108, 8 + 8 * tail), (128, -34), (106, -56), (92, -34)], (14, 13, 11, 10, 9, 8, 6), 50))
    fx, fy = far or (-74, 20); e = knee((-14, -4), (fx, fy), 42, 42, 1); b.part(ribbon([(-14, -4), e, (fx, fy)], (22, 17, 13), 20)); hand(b, fx, fy, 10)
    b.part(ribbon([(34, 74), (-34, 62), (-24, 106), (-58, 108)], (38, 26, 18, 13), 30)); b.part(spline([(-28, -28), (14, -40), (54, -12), (76, 42), (68, 92), (30, 108), (-12, 100), (-24, 60), (-36, 20)]), 0)
    b.cut(teeth([(24, -28), (52, 0), (68, 44), (62, 86)], 18, n=13, side=1), *[moon(-14 + 12 * (i % 2), 0 + 14 * i, 8, .2) for i in range(5)], spiral(34, 70, 22, 1.4, 6, .5)); b.part(ribbon([(38, 88), (-20, 70), (-6, 108), (-40, 112)], (40, 27, 18, 13), 30), 4)
    with b.push(-32, -50, head):
        b.part(circ(32, 2, 16)); b.cut(circ(33, 2, 8)); b.part(spline([(-8, -44), (24, -32), (34, 0), (18, 30), (-12, 38), (-42, 28), (-48, 0), (-36, -32)]), 3); b.part(poly([(-6, -40), (4, -58), (8, -38)])); b.part(poly([(-16, -40), (-12, -56), (-2, -40)]))
        b.cut(join(circ(-28, -8, 16), circ(-2, -8, 17), circ(-17, 14, 21, 17))); [b.part(circ(x + look[0] * 5, -8 + look[1] * 5, 6.5 if lid < .7 else .1)) for x in (-28, -4)]; [b.part(spline([(x - 9, -8), (x, -5), (x + 9, -8), (x + 8, -17), (x - 8, -17)])) for x in (-28, -4) if lid >= .7]
        b.part(circ(-20, 6, 2.6, 2)); b.part(circ(-13, 6, 2.6, 2)); b.part(ribbon([(-31, 15), (-17, 21 + 3 * mouth), (-3, 14)], (2.4, 4 + 7 * mouth, 2.4), 16)); b.part(ribbon([(-44, -22), (-28, -27), (-16, -20)], (3, 6, 4), 12)); b.part(ribbon([(-16, -20), (-2, -28), (14, -20)], (4, 6, 3), 12))
    hx, hy = arm or (-62, 44); s = (18, -8); e = knee(s, (hx, hy), 48, 46, -1); q = ribbon([s, e, (hx, hy)], (28, 20, 14), 24)
    if tool:
        with b.push(hx, hy, tool_a): tool(b)
    b.part(q, 4); hand(b, hx, hy, 11); b.cut(drop(lerp(s[0], e[0], .2), lerp(s[1], e[1], .2), 28, 7, math.atan2(e[1] - s[1], e[0] - s[0])))
def peach(x, y, r): return spline([(x, y - r * .72), (x + r * .55, y - r * .95), (x + r * 1.02, y - r * .25), (x + r * .70, y + r * .62), (x, y + r * 1.05, 0), (x - r * .70, y + r * .62), (x - r * 1.02, y - r * .25), (x - r * .55, y - r * .95)])
def peach_on(b, x, y, r, bite=False):
    b.part(spline([(x + 2, y - r * .7), (x + r * .5, y - r * 1.5), (x + r * 1.3, y - r * 1.35, 0), (x + r * .8, y - r * .75)])); b.part(peach(x, y, r), 3); b.slit(spline([(x, y - r * .6), (x + r * .22, y), (x, y + r * .8)], False), w=3.4); b.cut(*[moon(x - r * .5, y - r * .3 + r * .32 * i, r * .16, math.pi) for i in range(3)], ribbon([(x + r * .3, y - r * .95), (x + r * .9, y - r * 1.2)], (2, 5)))
    if bite: b.cut(bites(x - r * 1.02, y - r * .42, r * .62, 0, 4, 3))
def feather(P, w, comb=1, n=11):
    """A tail feather with a comb cut along one side."""
    return ribbon(P, w, 30), teeth(P, w[1] * .62, n=n, side=comb, lean=.9, w=3.4)
def rooster(b, look=(0, 0), lid=.05, head=0., wing=0., tail=0., mouth=0., bitten=True, neck=0., head_flip=0, **_):
    F = [([(52, 12), (92, -40), (136, -58), (152, -18)], 0), ([(50, 8), (80, -62), (124, -96), (156, -70)], 1), ([(46, 2), (58, -78), (94, -124), (134, -118)], 2), ([(58, 18), (104, -12), (142, -14), (146, 26)], 0), ([(60, 26), (102, 18), (132, 26), (126, 60)], 0)]
    with b.push(48, 16, tail):
        with b.push(-48, -16):
            for P, g in F:
                q, c = feather(P, (16, 27, 23, 2)); b.part(q, 3); b.cut(c)
            if bitten: b.cut(bites(126, -92, 56, 2.55, 6, 2), circ(150, -120, 46), circ(160, -74, 32), circ(112, -134, 20))
    for x, a in ((-6, .06), (22, -.06)): b.part(ribbon([(x, 64), (x + 2, 92), (x, 116)], (18, 9, 7))); [b.part(ribbon([(x, 114), (x + u, 124)], (7, 2), 8, False)) for u in (-24, -10, 16)]
    b.part(spline([(-62, -6), (-50, -44), (-20, -30), (24, -4), (64, -2), (72, 32), (44, 66), (0, 78), (-40, 62), (-62, 30)]))
    b.cut(*[moon(-44 + 13 * i + 5 * (j % 2), 2 + 14 * j, 7.5, math.pi / 2, .5) for j in range(5) for i in range(3 if j < 4 else 2)])
    with b.push(-40, -26, neck):
        b.part(spline([(-24, 24), (-26, -20), (-10, -50), (14, -52), (24, -24), (40, 12), (12, 34)])); b.cut(*[drop(-12 + 9 * i, 18 - 3 * abs(i - 1), 30, 6, -1.75 + .16 * i) for i in range(4)])
        with b.push(-2, -52, head, -1 if head_flip else 1, 1):
            b.part(join(*[circ(-22 + 13 * i, -26 - 5 * (1.6 - abs(i - 1.6)) - 3 * i * .3, 10.5 - .8 * i) for i in range(4)]), 0); b.cut(*[circ(-22 + 13 * i, -27 - 5 * (1.6 - abs(i - 1.6)), 3.6) for i in range(3)])
            with b.push(-20, 6, -.42 * mouth): b.part(poly([(4, -6), (-28, 5), (4, 6)]))
            b.part(poly([(-16, -6), (-52, 2), (-18, 8)])); b.part(circ(-2, -2, 24, 22), 0); b.part(spline([(-18, 14), (-6, 12), (-4, 34), (-14, 42), (-24, 30)]), 3); b.cut(ribbon([(-13, 20), (-14, 34)], (2, 5))); eye(b, -7, -4, 9.5, look, lid)
    with b.push(4, 4, wing): b.part(spline([(-16, -6), (14, -18), (50, 2), (76, 34, 0), (50, 34), (58, 50, 0), (32, 42), (34, 58, 0), (6, 44), (-14, 20)]), 4); b.cut(teeth([(-4, 2), (24, -2), (56, 22)], 17, n=10, side=1, lean=.5), moon(-6, 12, 8, math.pi), moon(4, 24, 8, math.pi))
def bell(b, x, y, r): b.part(circ(x, y, r), 2.5); b.cut(circ(x, y + r * .28, r * .24)); b.slit(poly([(x, y + r * .4), (x, y + r)]), poly([(x - r, y - r * .1), (x + r, y - r * .1)]), w=r * .2)
def dog(b, look=(0, 0), lid=.05, head=0., jaw=0., tail=0., ear=0., **_):
    with b.push(78, -4, tail): b.part(ribbon([(-10, 18), (22, 2), (44, -30), (26, -60), (0, -48), (8, -28)], (20, 24, 24, 20, 14, 6), 40)); b.cut(teeth([(14, 4), (36, -22), (28, -50)], 14, n=9, side=1, lean=.4))
    b.part(ribbon([(58, 40), (84, 70), (72, 92), (80, 112)], (46, 28, 18, 16))); b.part(ribbon([(-46, 40), (-44, 78), (-46, 112)], (32, 20, 17))); b.part(ribbon([(80, 112), (62, 114)], (16, 15), 8)); b.part(ribbon([(-46, 112), (-64, 114)], (16, 15), 8))
    b.part(spline([(-78, -12), (-56, -42), (0, -34), (56, -34), (92, -10), (92, 34), (58, 52), (6, 46), (-44, 62), (-74, 34)]))
    b.cut(blossom(56, 8, 27, 5, .5), circ(56, 8, 4), teeth([(-30, -28), (10, -24), (54, -24), (80, -8)], 13, n=16, side=1), *[moon(-16 + 14 * i, 26 + 3 * (i % 2), 7.5, math.pi / 2) for i in range(4)], spiral(-36, 10, 18, 1.3, 5, 2.4, -1))
    b.part(ribbon([(72, 34), (102, 66), (90, 92), (100, 112)], (54, 30, 19, 17)), 3.5); b.part(ribbon([(-34, 44), (-22, 80), (-26, 112)], (36, 21, 18)), 3.5); b.part(ribbon([(100, 112), (80, 114)], (17, 15), 8)); b.part(ribbon([(-26, 112), (-46, 114)], (17, 15), 8))
    with b.push(-64, -30, head):
        b.part(ribbon([(20, 18), (0, -14)], (74, 60), 12))
        with b.push(-10, 10, jaw): b.part(spline([(6, -8), (-40, 2), (-50, 10), (-40, 20), (-6, 18)])); jaw < -.12 and b.part(spline([(-34, 6), (-20, 4), (-22, 26), (-32, 36), (-42, 26)]), 2)
        b.part(spline([(24, 10), (24, -28), (0, -48), (-24, -42), (-36, -22), (-64, -12), (-70, 2), (-60, 12), (-34, 12), (-8, 22)]), 0); b.cut(spline([(-72, -8), (-60, -12), (-58, -2), (-66, 1)])); b.slit(spline([(-62, 11), (-42, 8), (-30, -2)], False), w=3); eye(b, -18, -20, 11, look, lid)
        with b.push(6, -40, ear): b.part(spline([(-14, 0), (4, -14), (28, 2), (36, 40), (22, 58), (4, 40)]), 4); b.cut(teeth([(6, 2), (20, 14), (24, 40)], 12, n=7, side=1, lean=.4))
        b.slit(spline([(-14, 30), (6, 36), (34, 22)], False), w=4); bell(b, -8, 44, 13)
def pig(b, look=(0, 0), lid=.05, head=0., tail=0., beard=0., horns=0., ear=0., beard_a=0., beard_y=0., y=0., **_):
    b.part(ribbon([(104, -8), (128, -22), (126, -44), (110, -36), (122, -20), (142, -34)], (8, 7, 6, 6, 5, 2), 40))
    for x in (60, -42): b.part(ribbon([(x, 60), (x, 108)], (38, 26))); b.slit(poly([(x - 15, 98), (x + 15, 98)]), poly([(x, 100), (x, 110)]), w=3)
    b.part(spline([(-100, 14), (-88, -40), (-30, -74), (44, -72), (102, -34), (116, 22), (88, 72), (20, 90), (-50, 84), (-92, 54)]))
    b.cut(blossom(46, 0, 42, 6, .26), circ(46, 0, 6), teeth([(-24, -62), (24, -64), (72, -46), (102, -8)], 16, n=18, side=1), *[moon(-12 + 17 * i, 66 - 3 * abs(i - 2), 9, math.pi / 2) for i in range(6)], spiral(-24, 14, 17, 1.3, 5, 2.4, -1)); b.part(blossom(46, 0, 20, 6, 0), 0)
    for x in (84, -16): b.part(ribbon([(x, 58), (x + 2, 110)], (44, 28)), 3.5); b.slit(poly([(x - 14, 100), (x + 18, 100)]), poly([(x + 2, 102), (x + 2, 112)]), w=3)
    with b.push(-72, 4, head):
        b.part(spline([(30, 24), (32, -30), (0, -52), (-34, -38), (-46, -12), (-40, 30), (-10, 46)]), 4); b.part(spline([(-34, -16), (-58, -18), (-66, 0), (-60, 18), (-34, 18)]), 0); b.slit(spline([(-46, -17), (-41, 0), (-46, 18)], False), w=3.4); b.cut(circ(-57, -6, 3, 4.4), circ(-57, 8, 3, 4.4)); b.slit(spline([(-46, 24), (-26, 32), (-8, 24)], False), w=3.4); eye(b, -18, -16, 11.5, look, lid)
        with b.push(8, -40, ear): b.part(spline([(-14, 2), (6, -14), (34, -8), (42, 26, 0), (18, 28), (-6, 20)]), 4); b.cut(ribbon([(4, 0), (20, 4), (32, 18)], (3, 8, 1)))
        if horns > .02:
            for d in (0, 1): b.part(ribbon([(-10 + 17 * d, -44), (-4 + 20 * d, -44 - 34 * horns), (14 + 20 * d, -44 - 58 * horns)], (6, 5, 3), 14), 2.5); b.part(ribbon([(-5 + 20 * d, -44 - 30 * horns), (-18 + 22 * d, -44 - 46 * horns)], (4.5, 2), 8), 0); b.part(drop(8 + 20 * d, -44 - 48 * horns, 16, 9, -.1), 0)
        if beard > .02:
            with b.push(-28, 26 + beard_y, beard_a): b.part(spline([(-18, 0), (18, 0), (16, 26 * beard), (8, 52 * beard), (0, 82 * beard, 0), (-8, 52 * beard), (-16, 26 * beard)]), 3); b.cut(*[ribbon([(u, 12), (u * .6, 40 * beard + 8)], (4, 1), 10) for u in (-8, 0, 8)])
            if beard_y < 4: b.part(ribbon([(-10, 26), (10, 10), (22, -30)], (2, 2, 2), 14, False))
CAST = dict(rat=rat, ox=ox, tiger=tiger, rabbit=rabbit, dragon=dragon, snake=snake, horse=horse, goat=goat, monkey=monkey, rooster=rooster, dog=dog, pig=pig)

# ---------- the lantern of the year, and what hangs on the other windows ----------
LANTERN = 62      # from the hook down to the flame
def lantern(b, bite=0, tassel=0.):
    """A paper lantern that hangs from 0, 0."""
    b.part(ribbon([(0, 0), (0, 22)], (4, 4), 6, False)); b.part(circ(0, 3, 6)); b.cut(circ(0, 3, 2.6)); b.part(poly([(-20, 20), (20, 20), (26, 32), (-26, 32)]))
    b.part(spline([(-24, 31), (24, 31), (47, 46), (54, 62), (47, 78), (24, 93), (-24, 93), (-47, 78), (-54, 62), (-47, 46)])); b.part(poly([(-26, 92), (26, 92), (20, 103), (-20, 103)]))
    b.cut(*[ribbon([(k * 9.5, 37), (k * 17.5, 62), (k * 9.5, 87)], (2, 5.4, 2), 16, False) for k in (-2.35, -1.45, 1.45, 2.35)], blossom(0, 62, 19, 6, .26, .26), circ(0, 62, 4)); b.slit(poly([(-16, 26), (16, 26)]), poly([(-16, 97.5), (16, 97.5)]), w=2.4)
    if bite: b.cut(bites(-56, 78, 44, -.35, 6, 9), circ(-62, 88, 30))
    for i in range(5): b.part(ribbon([(-12 + 6 * i, 102), (-13 + 6.5 * i + 5 * tassel, 124), (-14 + 7 * i + 13 * tassel, 146 - abs(i - 2) * 5)], (4.4, 4, 2.4), 12, False))
def cloud(b, x, y, k=1., flip=1):
    """An auspicious cloud."""
    with b.push(x, y, 0, k * flip, k): b.part(join(circ(-34, 0, 22), circ(-4, -14, 28), circ(30, -2, 21), ribbon([(-60, 16), (0, 18), (66, 14), (96, 4)], (4, 20, 14, 2)))); b.cut(spiral(-34, 0, 14, 1.3, 4.5, 2.4, -1), spiral(-2, -13, 19, 1.5, 5, 2.4, -1), spiral(31, -2, 13, 1.3, 4.5, .6), ribbon([(-44, 18), (0, 21), (60, 16)], (1, 4, 1)))
def sprig(b, x, y, k=1., a=0., n=3):
    """A branch of plum blossom, which flowers in the snow."""
    with b.push(x, y, a, k):
        b.part(ribbon([(0, 0), (40, -20), (84, -18), (130, -48), (170, -50)], (11, 9, 7, 5, 2), 30)); b.part(ribbon([(56, -20), (76, -52), (104, -70)], (7, 5, 2), 16)); b.part(ribbon([(96, -26), (126, -8), (150, -10)], (5, 4, 2), 14))
        for i, (u, v, r) in enumerate(((40, -30, 19), (106, -78, 21), (150, -8, 17), (128, -56, 20), (176, -52, 13), (78, -10, 14))[:n * 2]): b.part(join(*[circ(u + r * .62 * math.cos(q * math.tau / 5 + i), v + r * .62 * math.sin(q * math.tau / 5 + i), r * .52) for q in range(5)]), 2.6); b.cut(blossom(u, v, r * .86, 5, i, .24)); b.part(circ(u, v, r * .16))
def lotus(b, x, y, k=1.):
    with b.push(x, y, 0, k):
        b.part(ribbon([(0, 10), (-6, 70), (8, 130)], (8, 7, 8), 20))
        for a in (-1.15, 1.15, -.72, .72, -.34, .34, 0): q = drop(0, 26, 88 - 14 * abs(a), 40, a - math.pi / 2); b.part(q, 3.2); b.cut(ribbon([(math.sin(a) * 30, 26 - math.cos(a) * 30), (math.sin(a) * (70 - 12 * abs(a)), 26 - math.cos(a) * (70 - 12 * abs(a)))], (5, 1.5), 8))
        b.part(spline([(-14, 20), (0, 10), (14, 20), (18, 34), (-18, 34)]), 3)
def carp(b, x, y, k=1., wag=0., bitten=False, flip=1):
    """年年有余: a fish for every year, because 'fish' sounds like 'plenty'."""
    with b.push(x, y, 0, k * flip, k):
        with b.push(120, 4, wag): b.part(spline([(-30, -14), (20, -34), (74, -92), (112, -86, 0), (74, -18), (72, 10), (112, 76, 0), (60, 74), (14, 30), (-30, 18)])); b.cut(teeth([(26, -20), (62, -52), (92, -76)], 16, n=9, side=1, lean=.5), teeth([(20, 20), (56, 46), (90, 66)], 16, n=9, side=-1, lean=.5))
        b.part(spline([(-40, -58), (0, -98), (56, -92), (76, -52, 0), (30, -46)])); b.cut(teeth([(-24, -64), (14, -66), (58, -58)], 22, n=12, side=-1)); b.part(spline([(-20, 50), (0, 88), (30, 92, 0), (36, 50)])); b.part(spline([(-160, -4), (-130, -44), (-60, -66), (30, -56), (100, -22), (124, 4), (96, 30), (20, 58), (-70, 58), (-134, 34)]), 3)
        b.slit(spline([(-92, -54), (-72, -4), (-94, 48)], False), w=5); eye(b, -122, -12, 13, (-.2, 0)); b.slit(spline([(-158, 6), (-138, 12), (-126, 24)], False), w=4); b.cut(*[moon(-50 + 27 * i + 13.5 * (j % 2), -34 + 18 * j, 11, math.pi, .5) for i in range(6) for j in range(5) if abs(-34 + 18 * j) < 50 - max(i - 2, 0) * 11])
        b.part(ribbon([(-150, 14), (-176, 26), (-186, 48)], (5, 4, 1.5), 14, False))
        if bitten: b.cut(bites(206, -72, 62, 2.4, 5, 4), circ(214, -40, 52), bites(212, 56, 48, 3.2, 5, 6), circ(224, 60, 40))
def bird(b, x, y, k=1., flip=1, bitten=False):
    """A magpie, who brings good news."""
    with b.push(x, y, 0, k * flip, k):
        [b.part(ribbon([(34, 4), (84, 22 + 9 * i), (132, 26 + 22 * i)], (15, 12, 3), 16), 2.4) for i in range(3)]; b.part(spline([(-62, -30), (-44, -52), (-18, -44), (10, -18), (46, 0), (38, 26), (0, 36), (-34, 20), (-50, -8)])); b.part(poly([(-58, -40), (-90, -32), (-58, -26)])); eye(b, -40, -34, 7, (-.2, 0)); b.part(spline([(-14, -10), (20, -26), (72, -20, 0), (44, 6), (4, 14)]), 3); b.cut(teeth([(2, -6), (28, -14), (58, -16)], 13, n=9, side=1, lean=.6), *[moon(-30 + 12 * i, 8 + 4 * i, 6, math.pi / 2, .5) for i in range(4)])
        if bitten: b.cut(bites(120, 44, 46, 2.9, 5, 8), circ(138, 52, 40))

# ---------- where the mouths are, so that things can hang from them ----------
def _chain(pts, p):
    x, y = p
    for ox, oy, a, k in reversed(pts): x, y = rot(x * k, y * k, a); x += ox; y += oy
    return x, y
def horse_mouth(p): p = HORSE | p; return _chain(((0, p['y'], p['tilt'], 1), (-70, -26, p['neck'], 1), (-22, -92, p['head'], 1)), (-56, 37))
def goat_mouth(p): p = GOAT | p; return _chain(((0, p['y'], p['tilt'], 1), (-80, -24, p['neck'], 1), (-26, -62, p['head'], 1.24)), (-68, 21))

"""The show: one function for each shot. s is the shot with its cues, u the time in it, p the stage."""
from puppets import *
G = 866                                                                # the floor the puppets stand on
def turn(p, u, T, d=.42):
    """A change of picture inside a shot, at time T: the old set lifts off the cloth, the new one lands. True once it has changed."""
    if abs(u - T) < d: p.lift = max(p.lift, 1 - ss(0, d, abs(u - T)))
    return u >= T
def flip(u, *k):
    """Which way a puppet faces; it turns edge-on in between, as a flat puppet does."""
    f = keys(u, *k); return f if abs(f) > .04 else .04
def pick(p, u, *T): n = sum(turn(p, u, x) for x in T); return n
def talk(u, on=True, r=7.): return (.5 + .5 * osc(u, r / 2) * osc(u, 1.3, 1.)) * on
def blink(u, k=0.): x = (u + k) % 3.7; return 0. if x < .13 else 1.
def tokens(p, used, u=9, t0=None, y=128, z=0., r=33, glow=False):
    """The three wishes. A spent one goes dark."""
    b = p.at(z)
    for i in range(3):
        k = 1.
        if t0 is not None and i == used - 1: v = u - t0; k = 1 + .9 * math.exp(-v * 5) * (v > 0)
        if glow and i == 2: k = 1.15 + .06 * osc(p.t, .8)
        x = 960 + 96 * (i - 1); star(b.push(x, y, 0, k), 0, 0, r, 'red' if glow and i == 2 else 'amber', 1. if i >= used or (t0 is not None and i == used - 1 and u < t0) else 0.); b.pop()
def nose(x, y, k, f): return x + f * 63 * k, y - 339 * k
def reach(x, y, k, f, a1, a2, sit=False): h = -92 if sit else -166; return x + f * k * (2 + 62 * math.sin(a1) + 72 * math.sin(a2)), y + k * (h - 106 + 62 * math.cos(a1) + 72 * math.cos(a2))
def blaise(b, x, y, k=1., f=1, **h): person(b, x, y, k, f, **(dict(top='red', low='indigo', hat='cap', mus=1, hc='crimson') | h))
def fanchon(b, x, y, k=1., f=1, **h): person(b, x, y, k, f, **(dict(top='green', low='plum', dress=True, hat='scarf', hc='amber', pat=1) | h))
def label(b, en, zh, x, y, z=44, c='ink', a=1., an='m'): b.both(en, zh, x, y, z, c, an, a)
def plate(b, en, zh, x, y, w, z=40, c='cream', k=1., rot=0.): b.push(x, y, rot, k); sign(b, 0, 0, w, z * 2.45, c); b.both(en, zh, 0, -z * .12, z, 'ink'); b.pop()
def clock(b, x, y, r, a, c='cream', sector=None):
    b.part(circ(x, y, r), c, 5, lambda q: [q.hole(circ(x + r * .78 * math.cos(i * pi / 6), y + r * .78 * math.sin(i * pi / 6), r * .05)) for i in range(12)]); sector and b.part(poly([(x, y)] + [(x + r * .66 * math.sin(v), y - r * .66 * math.cos(v)) for v in np.linspace(0, sector, 16)]), 'orange', 0)
    b.ink(poly([(x, y), (x + r * .62 * math.sin(a), y - r * .62 * math.cos(a))], False), w=r * .07); b.ink(poly([(x, y), (x + r * .42 * math.sin(a / 12), y - r * .42 * math.cos(a / 12))], False), w=r * .10)
def god(b, x, y, k, t, a=0., eye=1., look=0.):
    b.push(x, y, 0, -k, k); cloud(b, 0, 66, 1.15, 'blue'); arm(b, 26, -52, 1.0 + a, 1.5 + a, 'cream', 'tan'); b.part(spline([(-52, 30), (-46, -52), (0, -74), (46, -50), (54, 30)]), 'cream', 4.4, lambda q: (petals(q, 0, -18, 22, 7))); b.push(0, -66); head(b, 0, 0, 'tan', hair='grey', do='curly', beard=1.3, eye=eye, look=look, brow=.5); b.pop(); b.push(-8, -178); crown(b, 0, 0, .9); b.pop(); b.pop()
def cottage(p, u, win=True, z=.05):
    b = p.at(z); b.part(poly([(1400, G + 30), (1400, 560), (1470, 500), (1470, 40), (1700, 40), (1700, 500), (1790, 560), (1790, G + 30), (1722, G + 30), (1722, 610), (1468, 610), (1468, G + 30)]), 'brown', 5, lambda q: ([row(q, 1412, y, 1456, y, 3, 4) for y in range(600, 860, 42)], [row(q, 1734, y, 1778, y, 3, 4) for y in range(600, 860, 42)], petals(q, 1595, 560, 34, 8), row(q, 1486, 590, 1704, 590, 13, 4), [q.hole(poly([(1482, y), (1688, y)], False), w=3) for y in range(120, 500, 62)]))
    fire(p.at(.02), 1595, G - 6, 1.35, p.t)
    if win: b.part(poly([(180, 180), (440, 180), (440, 520), (180, 520)]), 'wood', 6, lambda q: [q.hole(rect(x, y, 104, 146, 4)) for x in (200, 318) for y in (198, 356)]); moon(p.at(.09), 262, 276, 44); [star(p.at(.09), x, y, 12, n=5, line=2.6) for x, y in ((380, 250), (350, 420), (236, 446))]
def tablet(b, x, w=250, h=118): table(b, x, G, w, h)
# ---------------------------------------------------------------- the tale
def hearth(s, u, p):
    p.power *= .02 + .98 * ss(.5, 2.4, u) * (1 + .35 * math.exp(-max(u - 1.1, 0) * 3) * (u > 1.1)); heads(p, 1, up=260 * ss(s.c(1) - 1.4, s.c(1), u)); T = s.c(1) - .25; new = turn(p, u, T); b = p.at(0)
    if not new:
        tree(p.at(.07), 330, G + 6, 1.45); tree(p.at(.13), 1720, G + 20, 1.05, 'leaf'); x = keys(u, (.9, -140), (3.9, 700)); w = u < 3.9; k0 = s.c(0); k1 = s.c(0, 1); up = ss(3.7, 4.1, u)
        a = lerp(.5, 2.2 + .35 * osc(u, 1.1), up); blaise(b, x, G, 1.22, 1, walk=u * 6.4 if w else None, arms=((a, a + .5), (a * .8, a * .9 + .5)), mouth=talk(u, up > .5 and u < T), hd=-.24 * up, brow=.6 * up, lean=.10 * (1 - up))
        b.push(x - 34, G - 336, -.35 + .03 * osc(u, 1.6) * w); [b.part(rect(-66, -40 + 15 * i, 150, 13, 6), 'bark' if i % 2 else 'wood', 3.4, lambda q: q.hole(circ(74, -33 + 15 * i, 3.4), w=1.6)) for i in range(5)]; b.ink(poly([(4, -46), (4, 40)], False), w=6); b.pop()
        d = back(k0 + .1, k0 + 1.0, u, 1.1); god(p.at(.02 + .2 * (1 - min(d, 1))), 1400, lerp(-260, 395, d), 1.25, u, .25 * ss(k0 + .8, k0 + 1.3, u) - .1 * osc(u, .5), eye=.45 if u > k1 else 1., look=5 if u > k1 else 0)
        for i in range(3):
            v = u - k0 - 1.0 - .22 * i
            if v > 0: q = back(0, .7, v); star(b.push(lerp(1180, 960 + 96 * (i - 1), q), lerp(360, 128, q) - 60 * math.sin(pi * min(q, 1)), 0, min(1, .3 + v * 2)), 0, 0, 33, 'amber'); b.pop()
        if up > .5 and u < k1 + 1: [comma(b, x + 96 + 34 * i, G - 452 - 26 * i + 5 * osc(u, 2., i), 13 + 3 * i, .3 + .2 * i) or b.part(spline([(x + 90 + 40 * i, G - 440 - 30 * i, 0), (x + 108 + 40 * i, G - 462 - 32 * i), (x + 126 + 42 * i, G - 446 - 30 * i, 0)]), 'red', 3) for i in range(3)]
        return
    cottage(p, u); a1, a2 = s.c(1, 1), s.c(2); e = s.e(2); sitx = 1150; sit = ss(a2 + .1, a2 + .8, u); chair(b, 1138, G, 1.2, f=1); tablet(b, 800, 300)
    fa = keys(u, (a1 - .4, .5), (a1, 1.9), (a1 + 1.2, 1.9), (a1 + 1.6, .4)); sl = ss(a1 + .9, a1 + 1.3, u) * (1 - ss(a2 + .4, a2 + .9, u)); fanchon(b, 560, G, 1.22, 1, arms=((lerp(fa, 1.9, sl), lerp(fa + .7, 2.9, sl)), (lerp(.2, 1.7, sl), lerp(.5, 2.8, sl))), mouth=talk(u, s.c(1) < u < a2), hd=.30 * sl, eye=0. if sl > .6 else blink(u), brow=-.3)
    if sl > .05: b.push(690, 330, 0, sl); bubble(b, 0, 0, 230, 150, -56, 118); moon(b, -62, -8, 34); b.text('z', -4, 26, 44, f='lab'); b.text('z', 30, 6, 54, f='lab'); b.text('z', 70, -14, 66, f='lab'); b.pop()
    dr = ss(s.c(2) + 1.6, s.c(2) + 2.0, u); g = 1.15 + .75 * ss(s.c(2, 1), s.c(2, 1) + .4, u) + .06 * osc(u, .5); wish = u > s.w(2, 'sausage') - .1
    hold = (lambda q: cup(q.push(4, 18, g + .5), 0, 6, 1.1) or q.pop()) if dr > .3 else None
    seat = ss(a2 - .02, a2 + .36, u); on_ = ss(a2 + .1, a2 + .5, u); a_ = (lerp(.4, g, on_), lerp(.8, g + .5, on_)), (lerp(.1, .9, on_), lerp(.3, 1.3, on_))
    blaise(b, lerp(1020 + 130 * ss(a2 - .7, a2 + .1, u), sitx, seat), G + 6 * seat, 1.22, flip(u, (a2 - .85, -1), (a2 - .62, 1)), walk=u * 7 if a2 - .7 < u < a2 else None, seat=seat, arms=a_, hold=hold, eye=0. if s.c(2, 1) + .2 < u < s.w(2, 'sausage') - .2 else blink(u, 1.) if u < a2 else 1., mouth=talk(u, s.c(2, 1) < u < e, 8), hd=(.10 * osc(u, 1.3) * (u > a1 + .6)) * (1 - on_) - .10 * wish, brow=-.8 if u > e + .5 else 0)
    if dr > 0: b.part(rect(672, G - 170, 34, 52, 8), 'green', 4); b.part(rect(682, G - 196, 14, 30, 4), 'green', 3.4)
    tokens(p, 1 if wish else 0, u, s.w(2, 'sausage') - .1 if wish else None); v = u - e - .1
    if v > 0:                                                            # it comes out of the chimney corner like a snake
        k = min(1., .1 + v * 5); x = lerp(1560, 830, ss(0, 1.6, v)); h = ss(1.15, 1.6, v); y = lerp(G - 20, G - 118 - 26, h) - 60 * math.sin(pi * h); sausage(b, x, y, 150, 22, .10 * math.sin(v * 13) * (1 - h) + .0, 16 * math.sin(v * 13 + 1) * (1 - h), k=k)
def nose_(s, u, p):
    p.view = (960, 560, 1.22); cottage(p, u, z=.10); b = p.at(0); k = 1.32; e0 = s.e(0); hit = e0 + .30; c1, c2, c21 = s.c(0, 1), s.c(2), s.c(2, 1); off = c21 + 1.35; X, F = 660, 1240; tablet(b, 950, 210, 124)
    rant = .2 < u < c1 + .4; mad = ss(c1 - .1, c1 + .3, u); king = back(c2 + .5, c2 + 1.2, u, 1.2) * (1 - ss(c21 - .1, c21 + .5, u)); w = u - hit; wob = .9 * math.exp(-1.3 * max(w, 0)) * math.sin(9.5 * max(w, 0)) if w > 0 else 0; stuck = hit < u < off
    jab = keys(u, (c1, .5), (c1 + .4, 1.0), (hit - .25, 1.1), (hit - .05, 1.65), (hit + 1.4, 1.6), (hit + 2.2, .5)); blaise(b, X, G, k, 1, arms=((jab, jab + .15), (.3 + .5 * mad * (u < hit + 1.5), 1.2 * mad * (u < hit + 1.5) + .4)), brow=1. * mad * (u < hit + .5) - .7 * (hit + .5 < u < c2) - .2, mouth=max(talk(u, c1 < u < hit), .9 * (hit + .1 < u < hit + 1.1)), eye=blink(u, 2.), lean=.08 * mad * (u < hit + 1), hd=-.05)
    ra = ss(.1, .4, u) * (1 - ss(c1 + .2, c1 + .6, u)); fa = .7 + ra * (.8 + .7 * osc(u, 1.9)) + 1.4 * ss(hit, hit + .18, u) * (1 - ss(hit + 1.2, hit + 1.7, u)); fanchon(b, F, G, k, -1, arms=((fa, fa + .8), (fa * .8 + .2 * ra * osc(u, 2.3), fa + .4)), brow=1. if rant else (-1. if stuck else .2), mouth=talk(u, rant, 11) if rant else .8 * (0 < w < .9), look=6 if stuck else 0, hd=.10 * osc(u, 1.9) * rant + .12 * wob * stuck - (.05 if stuck else 0), lean=.05 * rant)
    if rant:
        for i in range(16):
            v = (u * 1.25 + i / 16) % 1; a = pi + (rnd(i) - .5) * .9; r = 60 + 420 * v; x, y = nose(F, G, k, -1); kk = min(1, (u - .2) * 1.2, (c1 + .4 - u) * 3); b.push(x + r * math.cos(a), y + 20 + r * math.sin(a) * .8, a + 5 * rnd(i, 2), .5 + v * kk); [b.part(poly([(-12, -4), (4, -13), (0, -3), (14, -6), (-4, 13), (0, 3)]), ('red', 'orange', 'crimson')[i % 3], 2.6, a=min(1, 2.4 * (1 - v)) * max(kk, 0)) for _ in '1']; b.pop()
    nx, ny = nose(F, G, k, -1); ty = G - 124 - 22
    if u < hit: v = ss(hit - .42, hit, u); sausage(b, lerp(950, nx - 88, v), lerp(ty, ny + 6, v) - 90 * math.sin(pi * v), 150, 22, 6.28 * v)
    elif stuck: b.push(nx + 6, ny + 2, .16 + .55 * wob); sausage(b, -92, 0, 150, 22, 0, 14 * math.cos(9.5 * max(w, 0)) * math.exp(-1.3 * w)); b.pop()
    else: v = u - off; f = min(v / .38, 1); hop = 46 * abs(math.sin((v - .38) * 9)) * math.exp(-(v - .38) * 4) if v > .38 else 0; sausage(b, lerp(nx - 86, 950, f), lerp(ny, ty, f * f) - hop, 150, 22, .16 * (1 - f))
    if king > .01:
        z = p.at(.16 * (1 - min(king, 1)), 1 - min(king, 1)); crown(z, X + 4, G - 412 * k, 1.15, -.06); crown(z, F - 8, G - 412 * k, 1.05, .06); z.part(spline([(X - 40, G - 380), (X - 130, G - 120), (X - 170, G + 6, 0), (X - 60, G + 6, 0), (X - 36, G - 180)]), 'red', 4.6, lambda q: (row(q, X - 158, G - 10, X - 66, G - 10, 6, 4), petals(q, X - 98, G - 130, 24, 7)))
    tokens(p, 3 if u > off - .15 else 2 if u > hit - .42 else 1, u, off - .15 if u > off - .15 else hit - .42 if u > hit - .42 else None, y=266, z=0)
def moral(s, u, p):
    T1, T2 = s.c(1) - .3, s.c(2, 1) - .02; n = pick(p, u, T1, T2); b = p.at(0)
    if n == 0:
        t3 = s.w(0, 'three'); marks = [t3 - .15, t3 + .30, t3 + .75]
        for i, x in enumerate((440, 960, 1480)):
            a = back(.1 + .15 * i, .7 + .15 * i, u); b.push(x, 420, 0, max(a, .01)); b.part(circ(0, 0, 205), 'cream', 6, lambda q: [q.dots([(180 * math.cos(j * pi / 14), 180 * math.sin(j * pi / 14)) for j in range(28)], 4.4)])
            if i == 0: sausage(b, 0, 10, 180, 27, .1)
            else: b.push(26, 132, 0, -1.55, 1.55); head(b, 0, 0, hat='scarf', hc='amber', brow=-1. if i == 1 else -.2, look=5 if i == 1 else 0, hair='bark'); b.pop()
            if i == 1: sausage(b, -114, 50, 120, 19, .1 + .05 * osc(u, 1.4))
            b.pop(); star(b, x, 688, 34, 'amber', 0.); v = u - marks[i]
            if v > 0: tick(b, x + 118, 566, 46 * back(0, .3, v, 3), 'green', 20)
        return
    if n == 1:                                                           # a revolving lantern: each old story circles the lamp at its own distance
        lamp(b, 975, G, 1.15); v = u - T1; tale = (genie_jar, broom, goldfish, paw, pot, ring_)
        for i, f in enumerate(tale):
            a = i * pi / 3 - v * .62 + 1.2; z = .10 + .13 * math.sin(a); x = 960 + 700 * math.cos(a); f(p.at(z), 960 + (x - 960) * (1 - z), 350 - 95 * math.sin(a), 1.12, p.t)
        return
    site(p, u - T2)
def genie_jar(b, x, y, k, t): b.push(x, y, 0, k); b.part(spline([(-34, 90, 0), (-56, 30), (-22, -20), (-14, -60, 0), (14, -60, 0), (22, -20), (56, 30), (34, 90, 0)]), 'teal', 4.6, lambda q: (petals(q, 0, 36, 28, 8), row(q, -12, -48, 12, -48, 3, 3))); b.part(spline([(-6, -64, 0), (-40, -100), (10, -130), (-20, -176), (34, -196), (30, -150), (46, -118), (8, -64, 0)]), 'indigo', 3.6, lambda q: [q.hole(circ(6 + 18 * d, -168, 4.5)) for d in (0, 1)]); b.pop()
def broom(b, x, y, k, t, w=None):
    b.push(x, y, .06 * osc(t, 1.4, x), k); b.part(rect(-7, -190, 14, 190, 6), 'wood', 4); b.part(spline([(-14, 0, 0), (14, 0, 0), (44, 92, 0), (24, 84), (0, 96), (-24, 84), (-44, 92, 0)]), 'amber', 4.4, lambda q: [q.hole(poly([(-10 + 5 * i, 16), (-30 + 15 * i, 80)], False), w=3) for i in range(5)]); b.ink(poly([(-16, 8), (16, 8)], False), w=6, c='red')
    for d in (-1, 1): b.ink(spline([(0, -120), (d * 44, -104), (d * 62, -66)], False), w=8, c='wood'); b.part(poly([(d * 62 - 26, -52), (d * 62 + 26, -52), (d * 62 + 19, 0), (d * 62 - 19, 0)]), 'blue', 4, lambda q: row(q, d * 62 - 14, -40, d * 62 + 14, -40, 4, 2.8)); b.ink(spline([(d * 62 - 24, -52), (d * 62, -76), (d * 62 + 24, -52)], False), w=3.4)
    b.pop()
def goldfish(b, x, y, k, t): b.push(x, y, .08 * osc(t, .6), k); b.part(spline([(-52, 0, 0), (-112, -56), (-92, 0), (-112, 56)]), 'orange', 4, lambda q: [q.hole(poly([(-66, 0), (-100, 16 * i)], False), w=3) for i in (-2, 0, 2)]); b.part(spline([(-62, 0, 0), (-10, -50), (56, -34), (86, 0), (56, 34), (-10, 50)]), 'amber', 4.6, lambda q: (q.hole(circ(56, -8, 7)), [q.hole(spline([(-28 + 22 * i, -24), (-16 + 22 * i, 0), (-28 + 22 * i, 24)], False), w=3) for i in range(3)])); b.push(40, -40, .25); crown(b, 0, 0, .7); b.pop(); b.pop()
def paw(b, x, y, k, t): b.push(x, y, .1 * osc(t, .5), k); b.part(spline([(-24, 100, 0), (-30, 20), (-46, -6), (-44, -30), (-24, -16), (-26, -74), (-10, -82), (-4, -30), (0, -92), (16, -94), (16, -30), (28, -80), (42, -74), (34, 10), (24, 100, 0)]), 'bark', 4.6, lambda q: (petals(q, 0, 14, 16, 5), row(q, -18, 86, 18, 86, 5, 3))); b.part(rect(-32, 96, 64, 15, 6), 'red', 3.6); b.pop()
def pot(b, x, y, k, t): b.push(x, y, 0, k); b.part(spline([(-70, -20, 0), (70, -20, 0), (78, 30), (44, 78), (-44, 78), (-78, 30)]), 'dark', 4.6, lambda q: (petals(q, 0, 28, 26, 8), row(q, -58, -8, 58, -8, 9, 3))); b.part(spline([(-76, -18, 0), (-60, -46), (-26, -40), (0, -62), (30, -42), (62, -48), (78, -18, 0), (88, 20), (70, 14), (62, -10), (-60, -10), (-78, 34), (-92, 24)]), 'cream', 3.8); b.pop()
def ring_(b, x, y, k, t): b.push(x, y, .15 * osc(t, .4), k); b.ink(circ(0, 26, 48), w=15, c='amber'); b.ink(circ(0, 26, 57), w=3.4); b.ink(circ(0, 26, 39), w=3.4); b.part(poly([(-28, -34), (-16, -62), (16, -62), (28, -34), (0, -8)]), 'red', 4.4, lambda q: q.hole(poly([(-20, -34), (0, -42), (20, -34)], False), w=3)); b.pop()
def site(p, v):
    """The lamp as a building site."""
    b = p.at(0); up = min(1., ss(0, 3.4, v) + .02); b.c.save(); b.c.clipRect(skia.Rect.MakeLTRB(300, lerp(820, 120, up), 1700, 900)); lamp(b, 930, 820, 3.1); b.c.restore(); f = p.at(.03)
    for x in (470, 700, 1160, 1430): f.part(rect(x - 6, 250, 12, 620, 4), 'wood', 3.4)
    for y in (330, 500, 670): f.part(rect(440, y, 1024, 11, 4), 'wood', 3.4)
    gear(f, 1600, 760, 92, v * .9); gear(f, 1712, 660, 62, -v * .9 * 92 / 62 + .1, 8, 'red'); ladder(f, 580, G, 540, 64, 10); f.ink(poly([(1560, 90), (1560, lerp(300, 236, up))], False), w=5); f.part(rect(1300, 78, 420, 16, 4), 'brown', 4)
    for i, (x, y, w) in enumerate(((540, 330, 1), (800, 330, 0), (1250, 330, 1), (640, 500, 0), (1330, 500, 0), (520, 670, 0), (1240, 670, 1), (360, G, 0), (1480, G, 1), (840, G, 0))): h = osc(v, 1.6, i * 1.7); mini(b, x + (26 * osc(v, .25, i) if not w else 0), y, .98, ('red', 'teal', 'plum', 'green', 'orange')[i % 5], arms=(1.9 + .7 * h) if w else .4, walk=v * 5 + i if not w else None, hat=3, face=1 if i % 2 else -1, extra=(lambda q: (q.push(16, -92, 1.2 + .7 * h), q.part(rect(-3, 0, 7, 58, 2), 'wood', 2), q.part(rect(-13, 48, 27, 15, 3), 'dark', 2), q.pop())) if w else None)
def title(s, u, p):
    heads(p, up=300 * (1 - back(.3, 1.4, u, .8))); b = p.at(0); a = ss(0, 1.2, u); lamp(b, 420, 846, 1.35, rot=.03 * osc(u, 3.) * math.exp(-u)); g = ss(.2, 1.7, u); w = blink(u, 1.2)
    p.genie = dict(spout=(624, 686), head=(lerp(640, 545, g), lerp(640, 305, g)), size=lerp(60, 205, g), a=g, open=ss(1.3, 1.8, u) * max(w, .02), look=(keys(u, (1.9, 0), (2.4, 1.), (4.4, 1.), (4.8, 0)), .1), hands=((lerp(600, 330, g), 560), (lerp(660, 800, g), 575)), smile=.25)
    for i, (tx, x, y, z) in enumerate((('The Third', 1250, 330, 205), ('Wish', 1250, 530, 235))): k = back(.7 + .35 * i, 1.5 + .35 * i, u, 1.1); l = p.at(.4 * (1 - min(k, 1)), 1 - min(1, k * 1.4)); l.text(tx, x, y, z)
    k = back(1.5, 2.2, u, 1.); l = p.at(.4 * (1 - min(k, 1)), 1 - min(1, k * 1.4)); l.text('第三个愿望', 1250, 668, 104, 'crimson', 'zh')
    for i in range(3): k = back(2. + .25 * i, 2.5 + .25 * i, u, 2.); star(b.push(1250 + 104 * (i - 1), 780, 0, max(k, .01) * (1.18 + .05 * osc(u, 1.) if i == 2 else 1)), 0, 0, 33, 'red' if i == 2 else 'amber', 0. if i < 2 else 1.); b.pop()
# ---------------------------------------------------------------- how the lamp is getting on
def sausages(s, u, p):
    t1, t4, t5 = s.c(1) - .3, s.c(4) - .3, s.c(5) - .3; n = pick(p, u, t1, t4, t5); b = p.at(0)
    if n == 0:
        lamp(b, 640, 850, 1.75); job = s.w(0, 'jobs'); v = u - job; g = .5 + .5 * ss(0, 1., v); p.genie = dict(spout=(902, 644), head=(860, 330), size=128, a=.95, open=max(blink(u), .02), look=(.9, .3), hands=((760, 520), (1010, 470 + 8 * osc(u, .7))), smile=.1)
        a = 1.5 + .12 * osc(u, .6); person(b, 1390, G, 1.28, -1, top='teal', low='brown', do='bun', hair='dark', glasses=True, pat=4, arms=((a, a + .1), (.9, 1.8)), mouth=talk(u, u < s.c(1)), eye=blink(u, 1.)); hx, hy = reach(1390, G, 1.28, -1, a, a + .1); paper(b, lerp(hx - 20, 1010, ss(0, .8, v)), lerp(hy - 30, 440, ss(0, .8, v)), 92, 118, 6, .1)
        clock(b, 1640, 270, 96, max(0, u - s.c(0, 1)) * 2.4, sector=min(6.28, max(0.01, (u - s.c(0, 1)) * .8))); return
    if n == 1:
        H = 60.; c3 = s.c(3); v = u - c3 + .4; pan = ss(c3 + 2.2, c3 + 3.6, u); out = ss(c3 + 4.3, c3 + 5.2, u); p.view = (lerp(lerp(960, 2130, pan), 1700, out), 480, lerp(1., .56, out)); fl = p.at(.0); x0 = 520
        b.ink(poly([(x0, 130), (x0, 812)], False), w=5); D = ((2019, 200, 3.2 / 3600, '3 s', '3秒', s.c(1)), (2023, 330, 4 / 60, '4 min', '4分钟', s.c(2)), (2025, 470, 1., '1 h', '1小时', s.c(2, 1)), (2026, 670, 40., '40 h', '40小时', c3))
        for y0, y, h, en, zh, at in D:
            k = back(at - .1, at + .4, u)
            if k <= 0: continue
            b.text(str(y0), x0 - 40, y + 20, 74 * min(k, 1.1), an='r')
            if y0 < 2026: xx = x0 + max(h * H, 8) + 46 + (270 if y0 == 2019 else 0); w_ = b.text(en, xx, y + 16, 56, 'brown', 'lab', 'l'); b.text(zh, xx + w_ + 26, y + 15, 42, 'brown', 'zh', 'l')
            if y0 == 2023: b.part(rect(x0 + 4, y - 11, 4, 22, 2), 'sausage', 1.2)
            if y0 == 2025: sausage(b, x0 + 34, y, 36, 11, 0, 2, links=False)
            if y0 == 2019: person(b, x0 + 190, 300, .56, -1, top='teal', low='brown', do='bun', hair='dark', arms=((1.5, 1.75), (.4, .9)), lean=.30, hd=.1, rods=False, hold=lambda q: (q.push(0, 34), q.ink(circ(0, 20, 25), w=8, c='wood'), q.pop()))
        if v > -.1:
            x = x0 + 4 + 2700 * (1 - ss(0, 2.3, v)); L = 40 * H; wv = 14 * (1 - ss(1.9, 2.6, v)); m = 40; pts = [(x + L * i / m, 670 + wv * math.sin(i * .55 - v * 7)) for i in range(m + 1)]; b.part(spline([(x, 670)] + [(a + (6 if i == 0 else 0), y - 42) for i, (a, y) in enumerate(pts)] + [(x + L + 30, 670)] + [(a, y + 42) for a, y in pts[::-1]]), 'sausage', 5, lambda q: q.hole(spline([(a, y - 20) for a, y in pts[1:-4]], False), w=8)); [b.ink(spline([(a - 10, y + 6), (a + 12, y + 30)], False), w=5, c='crimson') for a, y in pts[2:-1:2]]
            for i in range(17): mx = x + 80 + i * (L - 160) / 16; mini(b, mx, G + 2, 1.02, ('red', 'teal', 'plum', 'green', 'orange', 'blue')[i % 6], arms=2.9, walk=v * 9 + i if v < 2.4 else None, hat=(i * 5) % 4, face=-1)
            k = back(c3 + 1.7, c3 + 2.1, u)
            if k > 0: b.push(x0 + 520, 560 - 0, 0, min(k, 1.1)); b.text('40 h', -90, 26, 88, 'brown', 'lab'); b.text('40小时', 90, 24, 62, 'brown', 'zh'); b.pop()
            k = back(s.c(3, 1) + .2, s.c(3, 1) + .7, u); xx = x0 + L
            if k > 0: b.push(xx - 330, 500, 0, min(k, 1.1) * 1.25); sign(b, 0, 0, 620, 150); b.text('could be 13, could be 2,645', 0, -8, 47, f='lab'); b.text('可能是13，也可能是2645', 0, 44, 38, f='zh'); b.pop()
        return
    if n == 2:
        x = keys(u, (t4, 260), (t4 + 2.4, 760)); w = u < t4 + 2.4; c = s.w(4, 'coin'); pile = 11; person(b, x, G, 1.3, 1, top='orange', low='dark', hat='flat', hc='plum', pat=2, walk=u * 6.6 if w else None, arms=((1.35, 1.75), (1.2, 1.7)), eye=blink(u), mouth=talk(u, u < c), hd=-.12 if u > c else 0); hx, hy = reach(x, G, 1.3, 1, 1.35, 1.75)
        for i in range(pile): paper(b, hx + 24 + 5 * osc(0, 1, i * 2.1) + (4 * i * .1 * osc(u, 1.6) if w else 0), hy + 2 - i * 19, 200, 17, 1, .02 * math.sin(i * 3))
        person(b, 1420, G, 1.3, -1, top='blue', low='plum', do='long', hair='bark', dress=True, pat=3, arms=((.9, 1.6), (.5, 1.2)), eye=blink(u, 2.), brow=-.8 if u > c else 0.); v = max(0, u - c + .2); f = math.cos(v * 13) if v < 2.6 else .35 + .65 * ss(2.6, 2.9, v)
        if v > 0: y = 470 - 250 * math.sin(pi * min(v / 2.6, 1)) + 0; q = b.push(1140, y, 0, max(abs(f), .06) * 1.5, 1.5); q.part(circ(0, 0, 62), 'amber', 5, lambda g: g.dots([(52 * math.cos(j * pi / 9), 52 * math.sin(j * pi / 9)) for j in range(18)], 2.6)); (tick if f > 0 else cross)(b, 0, 0, 25, 'green' if f > 0 else 'crimson', 12); b.pop()
        return
    k = 6.; x0 = 330; y1, y2 = 330, 610; label(b, 'November 2026', '2026年11月', x0, y1 - 110, 46, an='l'); sausage(b, x0 + 120, y1 + 20, 240, 34); b.text('40 h', x0 + 330, y1 + 38, 54, 'brown', 'lab', 'l'); v = u - s.c(5, 0); g = ss(.2, 2.6, v); lim = u > s.c(5, 1)
    z = p.at(.085, .25); w = ss(s.c(5, 1), s.c(5, 1) + 1.2, u); L = 240 + 960 * g; pts = [(x0 + L * i / 24, y2 + 34 + w * 80 * (i / 24) ** 2 * math.sin(i * .5 - u * 3.2)) for i in range(25)]; z.part(spline([(x0 - 26, y2 + 34)] + [(a, y) for a, y in [(a, y - 36) for a, y in pts]] + [(pts[-1][0] + 28, pts[-1][1])] + [(a, y + 36) for a, y in pts[::-1]]), 'rose', 5); label(b, 'July 2027?', '2027年7月？', x0, y2 - 86, 46, an='l', a=.7); b.text('200 h?', x0 + 1262, y2 + 48, 54, 'brown', 'lab', 'l', a=.8)
def proof(s, u, p):
    t1, t2, t3 = s.c(1) - .3, s.c(2, 1) - .4, s.c(3) - .3; n = pick(p, u, t1, t2, t3); b = p.at(0)
    if n == 0:
        op = ss(s.w(0, 'settled') - .1, s.w(0, 'settled') + .5, u); lamp(b, 1420, 850, 1.45, rot=0); p.genie = dict(spout=(1640, 680), head=(1500, 370), size=130, a=.95, open=max(blink(u, 1.), .02), look=(-.9, 0), hands=((lerp(1360, 1190, ss(1.5, 2.2, u)), 470), (1660, 520)), smile=.2)
        a = 1.45 + .05 * osc(u, .8); person(b, 470, G, 1.32, 1, top='indigo', low='dark', do='curly', hair='dark', beard=.3, pat=4, glasses=True, arms=((a, a + .2), (.4, 1.)), eye=blink(u), mouth=talk(u, u < 5)); b.push(930, 520, .04 * osc(u, .5), max(.04, abs(math.cos(pi * op))), 1.); b.part(rect(-150, -190, 300, 380, 20), 'plum' if op < .5 else 'green', 6, lambda q: (row(q, -128, -170, 128, -170, 14, 4), row(q, -128, 170, 128, 170, 14, 4))); b.hole(circ(0, -46, 88)); b.text('?' if op < .5 else '!', 0, 6, 190, c='ink'); b.text('1859', 0, 108, 78, 'white', mode=skia.BlendMode.kSrcOver); b.pop(); b.rod(930, 710, 930, 1000, 9, .8); label(b, 'The Riemann hypothesis', '黎曼猜想', 930, 150, 54); op > 0 and label(b, 'Levent Alpöge and Claude, 2026', '莱文特·阿尔珀格与 Claude，2026年'.replace('·', ' '), 930, 246, 40, 'brown', op); return
    if n in (1, 2):
        v = u - t1; spd = 900 if n == 1 else 120; y = 420 if n == 1 else 470; off = v * spd; hh = 230; b.part(rect(-60, y - hh / 2, 2040, hh, 4), 'cream', 5); b.c.save(); b.c.clipRect(skia.Rect.MakeLTRB(-60, y - hh / 2 + 10, 1980, y + hh / 2 - 10)); w = 92; i0 = int(off // w)
        for i in range(i0, i0 + 23): x = i * w - off; [b.ink(poly([(x + 8 + 14 * (rnd(i, j) > .6), y - 92 + j * 20.5), (x + 30 + 48 * rnd(i, j + 40), y - 92 + j * 20.5)], False), w=5, c=('brown', 'indigo', 'brown', 'crimson')[int(rnd(i, j + 9) * 4)]) for j in range(10)]
        b.c.restore(); [b.part(rect(x, y - hh / 2 - 26, 46, hh + 52, 20), 'wood', 5, lambda q: row(q, x + 23, y - hh / 2, x + 23, y + hh / 2, 9, 4)) for x in (96, 1778)]
        if n == 1:
            c = int(17374215 * ss(.3, s.e(1) - t1 - 1.0, v)); label(b, f'{c:,} lines', f'{c:,} 行', 960, 180, 76); m = back(s.c(1, 1) - .1, s.c(1, 1) + .5, u)
            if m > 0: q = p.at(.0).push(960, lerp(1200, 720, m)); hit = abs(osc(u, 2.6)); q.part(rect(-170, -70, 340, 230, 26), 'teal', 6, lambda g: (petals(g, -96, 40, 40, 8), petals(g, 96, 40, 40, 8), row(g, -150, 118, 150, 118, 14, 4))); q.part(rect(-34, -150 - 60 * hit, 68, 120 + 60 * hit, 8), 'red', 5); q.hole(circ(0, -6, 30)); q.ink(circ(12 * osc(u, .9), -6, 9), w=14); q.pop(); [tick(b, 960 + ((i * 131 - off * .9) % 1700) - 850, y + 4 + 30 * osc(0, 1, i), 26, 'green', 13) for i in range(13) if ((i * 131 - off * .9) % 1700) < 850]
            return
        for i, (x, tp, hr, dd) in enumerate(((430, 'plum', 'grey', 'short'), (960, 'green', 'cream', 'bun'), (1480, 'indigo', 'grey', 'bald'))): lad = i == 1; yy = G if not lad else G - 60; lad and ladder(b, x - 40, G, 200, 80, 4); xx = x + 40 * osc(u, .12, i * 2); person(b, xx, yy, 1.02 if not lad else .95, 1 if i < 2 else -1, top=tp, low='dark', hair=hr, do=dd, beard=1. if i == 2 else 0, old=True, glasses=i == 1, arms=((2.2, 2.7), (.5, 1.3)), hd=-.25, eye=blink(u, i), hold=lambda q: (q.push(0, 30), q.ink(circ(0, 32, 34), w=9, c='wood'), q.pop()))
        seal = 1; b.push(1640, 210, -.2); b.part(circ(0, 0, 84), 'red', 5, lambda q: q.dots([(70 * math.cos(j * pi / 10), 70 * math.sin(j * pi / 10)) for j in range(20)], 4)); b.ink(poly([(-34, 2), (-8, 28), (38, -28)], False), w=16); b.pop(); label(b, 'Right.  But why?', '对。可是，为什么？', 860, 190, 66); return
    v = u - t3; w = s.c(3, 1); hills(p, .14); finish(b, 1610); hx = keys(u, (t3, 380), (t3 + 1.3, 1330)); hare(b, hx, G - 4 - (56 * abs(math.sin(v * 9)) if v < 1.3 else 0), 1.55, u, 1, ('Answer', '答案'), v * 14 if v < 1.3 else None)
    tortoise(b, keys(u, (w - .5, -260), (s.dur, 520)), G, 1.6, u, 1., 1, ('Understanding', '理解'))
def hills(p, z, c='leaf'): b = p.at(z, .35); b.part(spline([(-200, 1000, 0), (-200, 700), (160, 610), (560, 720), (930, 640), (1330, 730), (1700, 600), (2120, 690), (2120, 1000, 0)]), c, 5, lambda q: [petals(q, x, y, 26, 6) for x, y in ((170, 700), (440, 790), (930, 730), (1240, 800), (1690, 700))])
def finish(b, x): b.part(rect(x - 9, 420, 18, G - 414, 4), 'wood', 4); b.part(rect(x + 141, 420, 18, G - 414, 4), 'wood', 4); [b.part(rect(x + 9 + 22 * i, 430 + 22 * j, 22, 22), 'dark', 0) for i in range(6) for j in range(4) if (i + j) % 2]; b.ink(rect(x + 9, 430, 132, 88), w=4)
# ---------------------------------------------------------------- quick and slow
def bench(b, x, y, i, t, on=1.):
    b.part(rect(x - 62, y - 62, 124, 12, 4), 'wood', 3.6); [b.part(rect(x + d * 48 - 5, y - 52, 10, 52, 3), 'wood', 3) for d in (-1, 1)]; gear(b, x + 26, y - 84, 22, t * 3 * on, 8, 'grey'); mini(b, x - 34, y, .86, ('red', 'teal', 'plum', 'green')[i % 4], arms=1.1 + .35 * osc(t, 1.1, i) * on, hat=3)
def motor(b, x, y, k, t): b.push(x, y, 0, k); b.part(rect(-74, -12, 148, 12, 4), 'dark', 4); b.part(rect(-62, -84, 124, 74, 26), 'green', 4.6, lambda q: [q.hole(rect(-40 + 17 * i, -70, 7, 46, 3)) for i in range(6)]); gear(b, 78, -47, 25, t * 7, 10, 'amber'); b.ink(spline([(-62, -46), (-90, -40), (-96, -120), (-116, -170)], False), w=5); b.pop()
def engine(b, x, y, k, t): b.push(x, y, 0, k); b.part(poly([(-150, 0), (-150, -120), (20, -120), (20, 0)]), 'brown', 5, lambda q: [row(q, -136, -104 + 30 * i, 6, -104 + 30 * i, 8, 3.4) for i in range(4)]); b.part(poly([(-128, -120), (-90, -120), (-96, -250), (-122, -250)]), 'dark', 4.6); gear(b, 96, -92, 92, t * 1.6, 16, 'red'); b.ink(poly([(-20, -60), (96 + 56 * math.cos(t * 1.6), -92 + 56 * math.sin(t * 1.6))], False), w=11, c='grey'); [b.part(circ(-108 + 12 * math.sin(v * 5 + i) - 46 * v, -262 - 120 * v, 16 + 30 * v), 'grey', 0, a=.55 * (1 - v)) for i in range(4) for v in ((t * .35 + i / 4) % 1,)]; b.pop()
def factory(s, u, p):
    t1, t2 = s.c(1) - .3, s.c(2) - .2; new = turn(p, u, t1); b = p.at(0); t = p.t
    if not new:
        fl = ss(.9, 1.7, u); b.push(960, 440); b.part(rect(-230, -240, 460, 500, 14), 'cream', 6, lambda q: (row(q, -200, -214, 200, -214, 14, 6))); b.part(rect(-230, -190, 460, 96, 0), 'red', 5); b.text('Tuesday', 0, -118, 88, 'cream', 'lab', mode=skia.BlendMode.kSrcOver); b.text('下周二', 0, 30, 118, f='zh'); b.text('10:00', 0, 170, 100, f='lab'); b.pop(); mini(b, 1330, G, 2.2, 'teal', arms=2.4 + .2 * osc(u, 1.), hat=1, face=-1); return
    e1 = s.c(1, 1); out = ss(e1 - 1.3, e1 - .3, u); inn = ss(e1 - .1, e1 + .6, u); wide = ss(s.c(2, 1) - .9, s.c(2, 1) + 1.0, u); yr = int(lerp(1885, 1925, ss(t2, s.c(2, 1) + .2, u))); lit = ss(s.c(2, 1) - .4, s.c(2, 1) + 1.2, u); p.power *= 1 - .24 * (1 - lit) * ss(t1 + .3, t1 + .8, u); on = 1 - ss(e1 - 1.5, e1 - 1.1, u) + inn; sx = 70 * wide
    wl = 520 - 330 * wide; wr = 1500 + 270 * wide; [b.part(rect(x - 13, 326, 26, G - 320, 3), 'brown', 5, lambda q: row(q, x, 350, x, G - 20, 15, 4)) for x in (wl, wr)]
    b.part(poly([(wl - 30, 330), (wl + 40, 268)] + [q for i in range(5) for q in ((lerp(wl, wr, (i + .5) / 5), 212), (lerp(wl, wr, (i + .62) / 5), 270))] + [(wr + 30, 330)]), 'plum', 5, lambda q: [q.hole(poly([(lerp(wl, wr, (i + .30) / 5), 276), (lerp(wl, wr, (i + .5) / 5) - 6, 234), (lerp(wl, wr, (i + .5) / 5) - 6, 276)])) for i in range(5)] if lit > .5 else row(q, wl, 312, wr, 312, 22, 4))
    if wide < .5: b.part(rect(wl + 20, 392, wr - wl - 40, 12, 5), 'grey', 4)
    for i in range(4):
        x = lerp(640 + 235 * i, 420 + 360 * i, wide); y = G - 10; bench(b, x, y, i, t, max(on, .0) if wide < .3 else 1)
        if wide < .5: gear(b, x + 26, 398, 26, t * 3 * on, 8, 'amber'); [b.ink(poly([(x + 26 + d * 22, 398), (x + 26 + d * 18, y - 84)], False), w=4) for d in (-1, 1)]
        else: motor(b, x + 116, y, .62, t); star(b, x, 392, 26, 'straw')
    if out < 1: b.push(0, 0); engine(b, 330 - 700 * out, G, 1.12, t * on if out < .1 else 0); out < .05 and b.ink(poly([(436, 720), (560, 398)], False), w=5); b.pop()
    if inn > 0 and wide < .5: motor(b, 330, lerp(-200, G, inn), 1.35, t); inn > .95 and b.ink(poly([(436, 800), (560, 398)], False), w=5)
    k = back(t2 - .3, t2 + .1, u, 1.4); k > .02 and (b.push(960, 140, 0, k), b.text(str(yr), 0, 40, 118, 'crimson'), b.pop())
def bones(b, x, y, k, rot=0.):
    """A hand as X-rays see it, with a ring."""
    b.push(x, y, rot, k); q = skia.Path(); fl = [(-92, -96, -.42, .80), (-46, -128, -.15, .97), (4, -136, .02, 1.05), (54, -122, .18, .95), (-108, -8, -1.02, .82)]
    for fx, fy, a, l in fl: m = skia.Matrix(); m.preTranslate(fx, fy); m.preRotate(math.degrees(a)); r = skia.Path(); rect(-29, -218 * l, 58, 262 * l, 29).transform(m, r); q.addPath(r)
    q.addPath(rect(-122, -146, 214, 216, 70)); q.addPath(rect(-74, 20, 124, 260, 40)); q = skia.Simplify(q) or q; b.part(q, 'grey', 0, a=.55); b.part(q, 'snow', 5, a=.6)
    def bone(L, w): b.part(spline([(-w, 0), (-w * .5, L * .22), (-w * .5, L * .78), (-w, L), (0, L + w * .5), (w, L), (w * .5, L * .78), (w * .5, L * .22), (w, 0), (0, -w * .5)]), 'dark', 2.4, a=.82)
    for i, (fx, fy, a, l) in enumerate(fl):
        b.push(fx, fy, a); [(b.push(0, y0 * l), bone(L * l, w), b.pop()) for y0, L, w in ((-198, 44, 11), (-142, 58, 12.5), (-70, 76, 14))[(1 if i == 4 else 0):]]; i == 3 and b.part(rect(-27, -44, 54, 22, 8), 'ink', 3); b.pop()
        b.push(fx * .92, fy + 18, a * .55); bone(118, 13); b.pop()
    [b.part(circ(-70 + 34 * i + 6 * (j % 2), 62 + 30 * j, 15.5), 'dark', 2, a=.75) for i in range(4) for j in range(2)]; [(b.push(d, 128), bone(170, 17), b.pop()) for d in (-42, 18)]; b.pop()
def xray(s, u, p):
    t1, t2, t3 = s.c(1) - .3, s.c(2) - .25, s.c(3) - .3; n = pick(p, u, t1, t2, t3); b = p.at(0); cold = 1 - ss(t3 - .3, t3 + .4, u); p.light = tuple(lerp(a, c, cold) for a, c in zip((1., .74, .40), (.62, .86, .96)))
    if n == 0:
        bones(b, 960, 560, 1.12, .04); a = 1.5 + .1 * osc(u, .5); person(b, 380, G, 1.26, 1, top='cream', low='indigo', do='short', hair='dark', glasses=True, pat=4, arms=((a, a + .2), (.6, 1.3)), eye=blink(u), hd=-.08); st = s.w(0, 'stop'); d = back(st, st + .35, u, 2.)
        b.part(rect(1375, 300, 330, 150, 12), 'cream', 5, lambda q: row(q, 1392, 316, 1688, 316, 12, 4)); label(b, 'Training', '放射科培训', 1540, 372, 54); b.part(rect(1530, 450, 20, G - 446, 4), 'wood', 4); b.push(1410, 730, lerp(-1.25, 0, min(d, 1)) + .05 * math.sin((u - st) * 22) * math.exp(-(u - st) * 5) * (u > st)); b.part(rect(-20, -18, 280, 36, 8), 'cream', 5); [b.part(poly([(20 + 62 * i, -18), (52 + 62 * i, -18), (34 + 62 * i, 18), (2 + 62 * i, 18)]), 'red', 0) for i in range(4)]; b.pop(); return
    if n == 1:
        m = 1 if u < s.c(1, 1) - .3 else 5
        for i in range(m):
            a0 = 0 if i == 0 else s.c(1, 1) - .3 + .22 * i; k = back(a0, a0 + .5, u, 1.) if i else 1; x = 330 + 250 * i; a = 1.7 + .08 * osc(u, .5, i); person(b, x, G + 500 * (1 - min(k, 1)), 1.08, 1, top='cream', low=('indigo', 'plum', 'green', 'brown', 'teal')[i], do=('short', 'bun', 'curly', 'long', 'short')[i], hair=('dark', 'bark', 'dark', 'brown', 'grey')[i], skin=('skin', 'tan', 'brown', 'skin', 'tan')[i], pat=4, glasses=i in (0, 3), arms=((a, a + .5), (.3, .8)), eye=blink(u, i)); hx, hy = reach(x, G, 1.08, 1, a, a + .5); k > .9 and (b.part(rect(hx - 6, hy - 96, 88, 106, 6), 'snow', 4), bones(b, hx + 40, hy - 32, .17))
        for i in range(24):
            a0 = s.c(1, 1) + .8 + .06 * i; k = ss(a0, a0 + .3, u)
            if k > 0: x = 1700 - 118 * (i // 6) * 0 + 6 * math.sin(i * 2.3); y = lerp(-100, G - 24 - 26 * i, k); b.part(rect(x - 74, y - 12, 148, 22, 4), 'snow', 3.4, lambda q: row(q, x - 56, y - 1, x + 56, y - 1, 6, 2.6)) if y > 150 else None
        w = s.c(1, 1) - .7
        if u < w + .4:
            o = 700 * ss(w, w + .4, u) ** 2; bones(b, 1180, 560 + o, 1.05, .04); p.genie = dict(spout=(1760, 860), head=(1600, 400), size=140, a=.95 * (1 - ss(w, w + .3, u)), open=max(blink(u, 1.), .02), look=(-1., .1), hands=((1420, 470), (1740, 560)), smile=.3); k = back(s.w(1, 'pictures') - .1, s.w(1, 'pictures') + .3, u, 2.); k > 0 and tick(b, 1180, 560 + o, 120 * min(k, 1.1), 'green', 34)
        return
    if n == 2:
        c = s.c(2) + .15; tip = ss(c, c + .45, u); a1, a2 = lerp(1.2, 1.75, tip), lerp(2.6, 2.75, tip)
        person(b, 960, G + 330, 1.95, 1, top='dark', low='dark', do='short', hair='grey', old=True, pat=4, arms=((a1, a2), (.2, .5)), lean=.05 * tip, hd=.20 * tip, eye=1 - tip, brow=-.6, hold=lambda q: (q.push(4, 26, a2 - .25 * tip), q.part(poly([(-66, 0), (66, 0), (40, -9), (37, -82), (-37, -82), (-40, -9)]), 'plum', 4, lambda g: g.hole(rect(-37, -24, 74, 8))), q.pop())); return
    v = u - t3; c1, c2 = s.c(3, 1), s.c(3, 2); chars = 'A7字k3&文9x词%e2言?5语B'
    for i, ch in enumerate(chars * 2):
        z = p.at((.0, .06, .13)[i % 3]); r = 1 - ss(c1 + .3, c1 + 1.6, u); x = ((i * 173 + v * (760 + 90 * (i % 5))) % 2300) - 190; y = 150 + lerp(24, 60, r) * (i % 8) + 30 * osc(u, .7, i); f = 'zh' if ord(ch) > 0x3000 else 'lab'; wing = 1 + .22 * osc(u, 4., i); z.push(x, y, .15 * osc(u, .9, i), 1, wing); z.text(ch, 0, 26, 84, ('crimson', 'indigo', 'green', 'ink')[i % 4], f, a=.95 if r > .5 else .95); z.pop()
    for i, (x, w) in enumerate(((430, 'body'), (960, 'permit'), (1490, 'trust'))):
        a0 = [s.w(3, 'body'), s.w(3, 'permit'), s.w(3, "somebody's")][i] - .15; k = back(a0, a0 + .5, u, 1.4)
        if k <= 0: continue
        b.push(x, G, 0, max(k, .01))
        if i == 0: g = ss(a0, s.dur, u); h = 60 + 240 * g; b.part(spline([(-9, 0, 0), (-5, -h * .5), (-7, -h, 0), (7, -h, 0), (6, -h * .5), (10, 0, 0)]), 'green', 4); [b.part(spline([(0, -h * f, 0), (d * 40 * g, -h * f - 34 * g), (d * 92 * g + d * 6, -h * f - 26 * g, 0), (d * 44 * g, -h * f + 4)]), 'leaf', 4) for f, d in ((.35, 1), (.52, -1), (.7, 1), (.86, -1))]; b.part(circ(0, -h, 10 + 26 * g), 'red', 4, lambda q: petals(q, 0, -h, 6 + 20 * g, 7)); b.part(poly([(-70, -46), (70, -46), (52, 24), (-52, 24)]), 'brown', 5, lambda q: row(q, -52, -28, 52, -28, 7, 4))
        if i == 1: st = ss(c2 - .2, c2 + .1, u); b.part(rect(-116, -290, 232, 290, 8), 'cream', 5, lambda q: [q.ink(poly([(-84, -250 + 34 * j), (84 - 40 * (j % 3), -250 + 34 * j)], False), w=6, c='brown') for j in range(5)]); st > .9 and (b.ink(circ(40, -64, 44), w=8, c='red'), tick(b, 40, -64, 20, 'red', 9)); y = -120 - 170 * abs(math.sin((u - a0) * 1.1)) if st < .9 else -330; b.push(40, y); b.part(rect(-34, -20, 68, 24, 5), 'wood', 4); b.part(spline([(-12, -20, 0), (-16, -60), (0, -84), (16, -60), (12, -20, 0)]), 'red', 4); b.pop()
        if i == 2: d = 1 - ss(a0 + .4, c2 + .9, u); person(b, -150 - 60 * d, 0, .92, 1, top='red', low='dark', hat='flat', hc='brown', arms=((lerp(1.35, .5, d), lerp(1.5, .9, d)), (.1, .3)), brow=.8 * d - .4, rods=False); person(b, 150 + 60 * d, 0, .92, -1, top='blue', low='plum', do='bun', dress=True, pat=3, arms=((lerp(1.35, .5, d), lerp(1.5, .9, d)), (.1, .3)), brow=.8 * d - .4, rods=False)
        b.pop()
def forecast(s, u, p):
    T = [s.c(1) - .3, s.c(2) - .3, s.c(3) - .3, s.c(4) - .3, s.c(5) - .3, s.c(6) - .15]; n = pick(p, u, *T); b = p.at(0)
    def bet(en, zh, at, x=1560, y=190, c='red', z=0.):
        k = back(at, at + .3, u, 3.)
        if k > 0: q = p.at(z).push(x, y, -.10, lerp(2.2, 1, min(k, 1)) if k < 1 else 1); q.ink(rect(-190, -70, 380, 140, 16), w=9, c=c); q.text(en, 0, 2, 62, c, 'lab'); q.text(zh, 0, 50, 42, c, 'zh'); q.pop()
    if n == 0:
        for i, (x, z, y) in enumerate(((430, 0., 2030), (960, .13, 2035), (1490, .36, 2050))):
            k = back(.2 + .3 * i, .9 + .3 * i, u); d = ss(s.c(0, 1), s.c(0, 1) + 1.6, u) if i else 1; zz = z * d; q = p.at(zz); x2 = p.L[0] + (x - p.L[0]) * (1 - zz); y2 = p.L[1] + (G - p.L[1]) * (1 - zz); q.push(x2, y2 + 700 * (1 - min(k, 1)), 0, 1 - zz * .55); q.part(rect(-13, -330, 26, 340, 5), 'wood', 4.6); q.part(poly([(-170, -520), (150, -520), (205, -440), (150, -360), (-170, -360)]), ('red', 'amber', 'teal')[i], 5, lambda g: row(g, -148, -502, 140, -502, 14, 4)); q.text(str(y), -8, -404, 122, 'cream', 'lab', mode=skia.BlendMode.kSrcOver); q.pop()
        return
    if n == 1:
        v = u - T[0]; b.part(rect(1040, 330, 520, 330, 18), 'dark', 6, lambda q: q.hole(rect(1064, 354, 472, 282, 8))); b.part(rect(1270, 660, 60, 74, 4), 'dark', 5); tablet(b, 1240, 700, 134); chair(b, 640, G, 1.25); a = 1.5 + .1 * osc(u, 1.1); person(b, 655, G + 4, 1.28, 1, top='teal', low='brown', pose='sit', do='bun', hair='dark', pat=4, arms=((a, a + .1), (1.3, 1.6)), mouth=talk(u, v % 2.6 < .8), eye=blink(u), hd=-.05); f = v % 2.6
        p.genie = dict(spout=(1500, 650), head=(1330, 455), size=74, a=.95, open=max(blink(u, 1.4), .02), look=(-.8, .3), hands=((lerp(1180, 1230, abs(osc(u, .4))), 530), (1440, 540)), smile=.3); k = back(.02, .22, f, 1.6) * (1 - ss(.85, 1.0, f)); k > .02 and (b.push(775, 420, 0, k), bubble(b, 55, -90, 150, 118, -13, 10), b.text('?', 55, -56, 106, 'crimson'), b.pop())
        cnt = int(v / .52); [paper(b, 1690 + 5 * math.sin(i * 2.2), G - 14 - 15 * i, 170, 13, 1, .02 * math.sin(i * 3.1)) for i in range(min(cnt, 30))]; b.text('2030', 300, 240, 150, 'red', 'lab'); bet("I'd bet on it", '我敢打赌', s.w(1, 'bet') - .2, 330, 480); return
    if n == 2:
        gone = s.w(2, 'goes') - .1; f = u - gone; p.power *= .96; ladder(b, 470, G, 700, 150, 8, skip=(0, 1) if f > 0 else (), k=1.); [b.push(470, G - 61 + 640 * max(f - .12 * i, 0) ** 2 * 1.4 - 87 * i, 1.6 * max(f, 0) * (1 if i else -1)) and (b.part(rect(-75, -7, 150, 14, 5), 'wood', 3.8), b.pop()) for i in range(2) if 0 < f < 1.2]
        person(b, 300, G, .98, 1, top='orange', low='indigo', do='curly', hair='dark', pat=2, arms=((2.3, 2.7), (2.1, 2.5)), hd=-.25, brow=-.8 if f > 0 else 0, eye=blink(u)); person(b, 480, G - 440, .8, 1, top='plum', low='dark', hat='top', pat=4, arms=((1.8, 2.6), (1.4, 2.4)), rods=False, look=-6 if f > .5 else 0)
        c = s.c(2, 1); w = s.w(2, 'nineteen') - .1
        for i in range(16):
            k = back(c - .6 + .05 * i, c - .2 + .05 * i, u, 1.); x = 830 + 118 * (i % 8); y = 600 if i < 8 else 852; off = i in (3, 9, 14) and u > w; q = p.at(.10 if off else 0., .55 if off else 0.); k > 0 and mini(q, x, y + 60 * (1 - min(k, 1)), 1.5 * min(k, 1) + .01, 'grey' if off else ('red', 'teal', 'plum', 'green', 'orange')[i % 5], arms=.3 + .1 * osc(u, .7, i), hat=(i * 7) % 4)
        if u > w: k = back(w, w + .4, u, 2.); b.push(1240, 232, 0, k); b.text('−19%', 0, 0, 170, 'crimson', 'lab'); label(b, 'aged 22 to 25, most exposed jobs, United States, 2026', '美国受影响最大的职业，22至25岁，2026年', 0, 58, 37); b.pop()
        return
    if n == 3:
        v = u - T[2]; q = p.at(.035); r = np.random.default_rng(5); base = [(x, j) for j in range(9) for x in range(9 - j)]; m = min(len(base), int(v * 9)); q.text('2035', 330, 250, 150, 'orange', 'lab')
        for i, (x, j) in enumerate(base[:m]): hh = 66; k = ss(i / 9, i / 9 + .35, v); q.part(rect(960 + 86 * x + 43 * j - 40, G - 70 - hh * j - 700 * (1 - k), 80, 62, 6), ('amber', 'teal', 'plum', 'red', 'leaf')[(i * 7) % 5], 4, lambda g: g.hole(rect(960 + 86 * x + 43 * j - 6, G - 70 - hh * j - 700 * (1 - k), 12, 62)))
        a = 1.7 + .15 * osc(u, .5); person(q, 780, G, 1.05, 1, top='cream', low='indigo', do='bun', hair='grey', glasses=True, old=True, pat=4, arms=((a, a + .3), (.4, 1.)), eye=blink(u), hold=lambda g: (g.push(0, 32), g.ink(circ(0, 26, 30), w=9, c='wood'), g.pop())); tortoise(q, 330 + 14 * v, G, 1.35, u, 1., 1, ('Understanding', '理解')); bet('Likely', '很可能', s.w(3, 'likely') - .1, 760, 260, 'orange', .035); return
    if n == 4:
        v = u - T[3]; p.light = (.92, .72, .50); z = p.at(.42); p.at(.09).text('2050', 330, 250, 150, 'teal', 'lab'); a = .16 * osc(u, .11); z.push(980, 470, a, .74 + .02 * v); z.part(spline([(-230, 330, 0), (-250, 60), (-330, -60), (-290, -110), (-190, -20), (-200, -250), (-140, -262), (-104, -40), (-60, -300), (6, -300), (0, -40), (86, -260), (142, -238), (90, -10), (190, -130), (236, -90), (150, 110), (130, 330, 0)]), 'indigo', 6, a=.9); z.part(circ(130, -40, 130, 200), 'plum', 0, a=.5); z.pop(); [mini(b, 300 + 105 * i + 14 * rnd(i, 3), G, 1.25 + .2 * rnd(i, 1), ('red', 'teal', 'plum', 'green', 'orange', 'blue')[i % 6], arms=.2 + (2.2 if i % 5 == 2 else 0) * ss(1, 2, v), hat=(i * 7) % 4, face=1 if i < 7 else -1) for i in range(14)]
        k = ss(s.c(4, 1) + .3, s.c(4, 1) + 1.2, u); k > 0 and p.at(.09, 1 - k).text('?', 980, 520, 330, 'ink'); return
    v = u - T[4]; spin = 0
    if n == 5:
        stop = s.w(5, 'seven') - .1; f = max(0, stop - u); rot = -f * f * 1.4 - .12; R = 300; b.push(960, 470, rot); cs = ('cream', 'straw', 'cream', 'straw', 'cream', 'straw')
        for i in range(7): a0, a1 = 2 * pi * (i - .5) / 7 - pi / 2, 2 * pi * (i + .5) / 7 - pi / 2; b.part(poly([(0, 0)] + [(R * math.cos(x), R * math.sin(x)) for x in np.linspace(a0, a1, 14)]), 'red' if i == 0 else cs[i - 1], 5, lambda q: petals(q, R * .68 * math.cos((a0 + a1) / 2), R * .68 * math.sin((a0 + a1) / 2), 42 if i == 0 else 26, 8))
        b.pop(); gear(b, 960, 470, 44, rot, 8, 'amber'); b.part(poly([(934, 138), (986, 138), (960, 196)]), 'dark', 5); b.part(poly([(930, 780), (990, 780), (1050, G), (870, G)]), 'wood', 5); label(b, 'The fast future', '最快的未来', 400, 430, 66, 'crimson'); label(b, '1 in 7', '七分之一', 1520, 430, 92, 'crimson', ss(stop, stop + .3, u)); return
    c = u - T[5]; k = ss(.5, .75, c); x, y = 960, G; b.part(spline([(560, G - 60, 0), (600, G - 190), (760, G - 210), (840, G - 110), (1180, G - 110), (1330, G - 200, 0), (1380, G - 60, 0)]), 'red', 5, lambda q: (row(q, 620, G - 84, 1340, G - 84, 26, 4), petals(q, 700, G - 142, 32, 8), petals(q, 1262, G - 138, 26, 8))); [gear(b, xx, G - 42, 56, u * 4, 14, 'wood') for xx in (720, 1220)]; person(b, 930, G - 96, 1.24, 1, top='green', low='brown', pose='sit', hat='flat', hc='plum', pat=2, arms=((lerp(2.3, .9, k), lerp(2.7, 1.2, k)), (1.3, 1.7)), eye=blink(u), brow=-.3, rods=False); x0, y0 = 884, G - 372; x1, y1 = lerp(900, 985, k), lerp(G - 372, G - 214, k); b.ink(poly([(x0, y0), (x1, y1)], False), w=17, c='dark'); b.part(rect(x1 - 17, y1 - 13, 34, 26, 5), 'straw', 4)
def stall(b, x, w, c): b.part(rect(x - w / 2, G - 180, w, 180, 4), 'wood', 5, lambda q: [petals(q, x - w / 2 + 60 + i * (w - 120) / 2, G - 86, 34, 8) for i in range(3)]); [b.part(rect(x + d * (w / 2 - 12) - 8, 230, 16, G - 400, 3), 'wood', 4) for d in (-1, 1)]; n = 7; [b.part(spline([(x - w / 2 - 26 + (w + 52) * i / n, 190, 0), (x - w / 2 - 26 + (w + 52) * (i + 1) / n, 190, 0), (x - w / 2 - 26 + (w + 52) * (i + 1) / n, 272, 0), (x - w / 2 - 26 + (w + 52) * (i + .5) / n, 306), (x - w / 2 - 26 + (w + 52) * i / n, 272, 0)]), c if i % 2 == 0 else 'cream', 4) for i in range(n)]
def trio(b, u, k=(1, 1, 1), lab=(0, 0, 0), sad=0.):
    X = (420, 960, 1500)
    if k[0] > 0: a = 1.9 + .25 * osc(u, .7); person(b, X[0], G + 520 * (1 - min(k[0], 1)), 1.24, 1, top='red', low='indigo', do='curly', hair='dark', pat=2, arms=((a, a + .4), (a - .3, a + .2)), hd=-.2, eye=blink(u), mouth=.3)
    if k[1] > 0: person(b, X[1], G + 520 * (1 - min(k[1], 1)), 1.24, -1, top='cream', low='plum', dress=True, do='bun', hair='grey', glasses=True, old=True, pat=4, arms=((1.25, 1.95), (.4, 1.5)), brow=.7, eye=blink(u, 1.), hold=lambda q: (q.push(0, 32), q.ink(circ(0, 28, 32), w=9, c='wood'), q.pop()))
    if k[2] > 0: a = 1.7 + .06 * osc(u, .5); person(b, X[2], G + 520 * (1 - min(k[2], 1)), 1.24, -1, top='green', low='brown', hat='flat', hc='brown', mus=1, pat=0, arms=((a, 3.05), (.2, .5)), brow=-1., eye=blink(u, 2.))
    for i, (en, zh) in enumerate((('wanting', '想要'), ('judging', '判断'), ('answering for it', '承担'))):
        if lab[i] > 0: b.push(X[i], 250, 0, min(lab[i], 1.1)); label(b, en, zh, 0, 0, 68, 'crimson'); b.pop()
def scarce(s, u, p):
    t2, t3 = s.c(2) - .35, s.c(3, 1) - .3; n = pick(p, u, t2, t3); b = p.at(0)
    if n == 0:
        stall(b, 520, 520, 'amber'); stall(b, 1400, 520, 'red'); f = ss(s.c(0, 1) - .8, s.c(1) + 1.2, u); m = int(6 + 34 * f); [paper(b, 300 + 74 * (i % 7) + 6 * math.sin(i), G - 196 - 17 * (i // 7) * 2, 70, 30, 2, .06 * math.sin(i * 2.2)) for i in range(m)]; pr = max(0, int(100 * (1 - f) ** 2.2)); pl = lambda x, tx, c: (b.push(x, 420, .05 * osc(u, .5)), sign(b, 0, 0, 260, 104, 'cream'), b.text(tx, 0, 30, 84, c, 'lab'), b.pop())
        pl(520, f'{pr}', 'green'); pl(1400, f'{int(100 + 9900 * ss(s.c(0, 1), s.c(1) + 2, u) ** 1.6):,}', 'crimson'); label(b, 'answers', '答案', 520, 118, 60); [(b.part(rect(1210 + 130 * i, G - 296, 110, 114, 8), 'plum', 5, lambda q: q.hole(rect(1259 + 130 * i, G - 296, 12, 114))), b.text('?', 1265 + 130 * i, G - 210, 84, 'cream', 'lab', mode=skia.BlendMode.kSrcOver)) for i in range(3)]; label(b, '?', '', 1400, 130, 100, 'crimson'); return
    if n == 1: trio(b, u, tuple(back(s.c(2, i) - .15, s.c(2, i) + .45, u, 1.) for i in range(3)), tuple(back(q - .1, q + .35, u, 2.) for q in (s.w(3, 'wanting'), s.w(3, 'judging'), s.w(3, 'answering')))); return
    v = u - t3; sh = .22 * osc(v, 2.6) * (v > .6) * (v < 2.4); b.push(960, 420, pi + sh, 1); lamp(b, 0, 110, 1.75); b.pop(); [mini(b, x, G, 1.8, c, arms=2.7 + .15 * osc(u, 2.6), hat=h, face=f) for x, c, h, f in ((700, 'red', 1, 1), (1230, 'teal', 3, -1))]; k = back(2.5, 3., v, 1.); k > 0 and label(b, 'nothing', '什么也没有', 960, 720, 70 * min(k, 1.05), 'brown')
# ---------------------------------------------------------------- two ways to lose it
def dots100(b, x, y, n, c='red', k=1., d=34):
    [b.part(circ(x + d * (i % 10 - 4.5), y + d * (i // 10 - 4.5), d * .36), c if i < n else 'cream', 2.6) for i in range(100)]
def pupil(b, x, i, u, on, sad=0.):
    tablet(b, x + 92, 210, 128); chair(b, x - 12, G, .98); a = 1.05 + .10 * osc(u, 2.2, i) * (1 - sad); person(b, x, G + 4, 1.02, 1, pose='sit', top=('red', 'teal', 'orange')[i], low=('indigo', 'brown', 'dark')[i], do=('curly', 'long', 'bun')[i], hair=('dark', 'bark', 'brown')[i], skin=('tan', 'skin', 'brown')[i], pat=(2, 3, 0)[i], arms=((a, a + .5), (.9, 1.5)), hd=.12, brow=-.9 * sad, eye=blink(u, i), rods=False)
def school(s, u, p):
    T = [s.c(1) - .3, s.c(3) - .3, s.c(5) - .3]; n = pick(p, u, *T); b = p.at(0)
    if n == 0:
        sw = .04 * osc(u, .35); p.genie = dict(spout=(1500, 850), head=(1390, 330), size=170, a=.95, open=max(blink(u), .02), look=(-.8, .5), hands=((1130, 640 + 10 * osc(u, .35)), (1560, 600)), smile=.5); b.push(860, 720 + 10 * osc(u, .35), sw); b.part(spline([(-250, -260, 0), (-190, -290), (-140, -240), (-130, -60), (170, -60), (196, -130), (250, -130), (262, -60), (240, 70, 0), (-230, 70, 0), (-262, -60)]), 'red', 6, lambda q: (petals(q, 40, 6, 44, 10), petals(q, -196, -130, 34, 8), row(q, -200, 46, 214, 46, 22, 4))); person(b, -30, 28, 1.32, 1, pose='sit', top='amber', low='indigo', do='short', hair='bark', arms=((.9, 1.35), (.7, 1.1)), lean=-.20, hd=-.16, eye=0. if osc(u, .2) > -.2 else .5, brow=-.8, rods=False); b.pop(); lamp(b, 1330, G, .9); return
    if n == 1:
        t2 = s.c(2); off = ss(t2 + .1, t2 + .9, u); c1 = s.w(1, 'forty') if 'forty' in [w[0].lower().strip('.,') for w in s.lines[1]['words']] else s.c(1, 1); f = ss(s.c(1, 1) - .3, s.c(1, 1) + 1.4, u); g = ss(s.c(2, 0) + 1.6, s.c(2, 1) - .2, u)
        for i, x in enumerate((230, 560, 890)):
            pupil(b, x, i, u, 1 - off, off); y = G - 128 - 760 * off ** 2; lamp(b, x + 122, y, .46); b.rod(x + 122, y - 76, x + 122, -200, 5)
            if off < .1: [b.part(circ(x + 190 + 10 * math.sin(v * 6 + i) + 14 * v, y - 60 - 130 * v, 8 + 16 * v), 'indigo', 0, a=.6 * (1 - v)) for k in range(4) for v in ((u * .5 + k / 4) % 1,)]
        base = 700; H = 2.35; hl, hr = 100, lerp(148 * f + 100 * (1 - f), 83, g); b.ink(poly([(1235, base), (1760, base)], False), w=6)
        for x, h, c, en, zh in ((1370, hl, 'grey', 'never had it', '从没用过'), (1630, hr, 'teal' if g < .5 else 'red', 'had the lamp', '用过灯')): m = int(round(h / 6.2)); [b.part(rect(x - 72 + 3 * math.sin(i * 2.4), base - 6 - (i + 1) * 6.2 * H, 144, 6.2 * H - 2, 3), c, 2.6) for i in range(m)]; label(b, en, zh, x, base + 52, 44)
        k = back(s.c(1, 1) + 1.0, s.c(1, 1) + 1.4, u, 2.) * (1 - ss(t2 - .1, t2 + .2, u)); k > .02 and b.text('+48%', 1630, 250, 104 * k, 'green', 'lab'); k = back(s.c(2, 0) + 2.2, s.c(2, 0) + 2.6, u, 2.); k > 0 and b.text('−17%', 1630, 250 + 90, 104 * min(k, 1.1), 'crimson', 'lab'); label(b, 'practice' if g < .3 else 'exam', '练习' if g < .3 else '考试', 1310, 190, 60, 'brown'); return
    if n == 2:
        c = s.c(3, 1); p.light = (.86, .82, .62); off = ss(c, c + .7, u); g = ss(c + .8, c + 1.6, u); a = 1.45 + .06 * osc(u, .6); person(b, 330, G, 1.24, 1, top='teal', low='teal', hat='nurse', do='short', hair='dark', pat=4, arms=((a, a + .2), (.8, 1.5)), eye=blink(u), brow=-.8 * off, hd=-.05)
        b.part(rect(560, 330, 420, 400, 26), 'dark', 6, lambda q: q.hole(rect(584, 354, 372, 352, 14))); [b.part(circ(770 + 10 * i * math.sin(u * .5), 530 + 6 * i * math.cos(u * .4), 168 - 34 * i), 'rose', 4, a=.75) for i in range(4)]; r = 1 - off; [b.part(circ(770 + 96 * math.cos(q), 530 + 96 * math.sin(q), 13), 'crimson', 2.6) for q in (.5, 2.6, 4.3)]; r > .5 and [b.ink(rect(770 + 96 * math.cos(q) - 26, 530 + 96 * math.sin(q) - 26, 52, 52), w=6, c='green') for q in (.5, 2.6, 4.3)]; b.part(rect(740, 730, 60, G - 734, 4), 'dark', 5); lamp(b, 860, 330 - 520 * off ** 2, .5)
        dots100(b, 1250, 500, 28); q2 = back(c + .7, c + 1.2, u, 1.); 
        if q2 > 0: b.push(1620, 500, 0, max(q2, .01)); dots100(b, 0, 0, 22); b.pop(); label(b, '22 in 100', '百中二十二', 1620, 740, 48, 'crimson')
        label(b, '28 in 100', '百中二十八', 1250, 740, 48); label(b, 'before', '用之前', 1250, 250, 50, 'brown'); q2 > .5 and label(b, 'after, without it', '用过之后，没有它时', 1620, 250, 50, 'brown'); return
    c1, c2 = s.c(5, 1), s.c(5, 2); b2 = p.at(.0); w = .5 + .5 * osc(u, .8); mast = u < c2 + .2; take = ss(c1, c1 + .9, u)
    tablet(b, 760, 330, 150); a = 1.1 + .35 * w * (1 - take); person(b, 520, G, 1.05, 1, top='orange', low='indigo', do='curly', hair='dark', pat=2, arms=((a, a + .5), (.9 + .2 * w * (1 - take), 1.4)), hd=.10, eye=blink(u), brow=-.7 * take)
    gone = ss(c2 - .6, c2 + .1, u); person(p.at(.12 * gone, .85 * gone), 1080, G, 1.24, -1, top='green', low='brown', do='short', hair='grey', beard=.8, old=True, glasses=True, pat=4, arms=((1.2 - .4 * take, 1.7 - .4 * take), (.3, .7)), eye=blink(u, 1.), brow=.2)
    if take < .5: b.push(790, G - 176); b.part(poly([(-60, 0), (-60, -10), (60, -10), (60, 0)]), 'wood', 3.5); b.part(rect(-46, 0, 9, 24), 'wood', 3); b.part(rect(-24 + 70 * w * .3, -26, 40, 16, 4), 'grey', 3.4); b.pop(); label(b, 'slowly', '慢慢来', 760, 330, 60, 'brown')
    if take > 0:
        lamp(b, lerp(2100, 1530, take), G, 1.25); p.genie = dict(spout=(lerp(2290, 1717, take), 718), head=(1500, 360), size=150, a=take, open=max(blink(u, .4), .02), look=(-.7, .5), hands=((1330, 560), (1690, 560)), smile=.5); m = int(max(0, u - c1 - .9) * 2.2)
        for i in range(min(m, 7)): bad = i == 5; xx = 780 + 0 * i; yy = 0; b.push(560 + 150 * (i % 5) if i < 5 else 635 + 150 * (i - 5), 0); k = back(c1 + .9 + i / 2.2, c1 + 1.25 + i / 2.2, u, 2.); b.push(0, 250 + 150 * (i // 5), -.3 if bad else 0, .52 * min(k, 1.1)); chair_bad(b) if bad else chair(b, 0, 90, .9); tick(b, 78, -80, 26, 'green', 13); b.pop(); b.pop()
def chair_bad(b): b.part(poly([(-52, -140), (-36, -140), (-34, 90), (-50, 90)]), 'crimson', 4); b.part(poly([(-52, -20), (62, 20), (62, 36), (-52, -4)]), 'crimson', 4); b.part(poly([(44, 26), (58, 32), (100, 90), (84, 90)]), 'crimson', 4)
def throne(b, x, y, k=1., look=0., t=0., shut=0.):
    b.push(x, y, 0, k); b.part(rect(-250, -8, 500, 30, 6), 'plum', 5, lambda q: row(q, -230, 7, 230, 7, 20, 4)); b.part(poly([(-96, -8), (-96, -300), (-70, -340), (-44, -300), (-44, -8)]), 'red', 5, lambda q: (petals(q, -70, -230, 20, 7), petals(q, -70, -120, 20, 7))); chair(b, -30, -8, 1.02, 'straw'); person(b, -26, -4, 1.02, 1, pose='sit', top='red', low='plum', hat='crown', do='short', hair='grey', beard=1., pat=0, arms=((1.2 + .15 * osc(t, .4), 1.7), (.8, 1.4)), rods=False, eye=1 if look < .5 else .0, hd=-.22 * look); b.pop()
def needed(s, u, p):
    p.fade = 1 - ss(s.dur - .55, s.dur - .04, u)                          # the lamp goes out, and we go round to the back
    T = [s.c(3) - .3, s.c(4) - .3, s.c(5) - .3]; n = pick(p, u, *T); b = p.at(0); tool = {0: lambda q: (q.push(16, -92, 1.0), q.part(rect(-3, -30, 6, 120, 2), 'wood', 2), q.part(spline([(0, 86, 0), (40, 92), (58, 60, 0), (36, 78)]), 'grey', 2.4), q.pop()), 1: lambda q: (q.part(rect(18, -190, 5, 190, 2), 'wood', 2), q.part(poly([(12, -186), (20, -216), (29, -186)]), 'grey', 2.4)), 2: lambda q: (q.part(rect(12, -72, 44, 22, 4), 'dark', 2.4), q.part(rect(18, -98, 32, 30, 2), 'cream', 2.2))}
    if n < 2:
        up = ss(s.c(1) - .2, s.c(1) + .8, u) if n == 0 else 1; p.power *= lerp(.72, 1., ss(.2, 2., u))
        if n == 0:
            ty = 420; throne(b, 960, ty, .92, t=u); hl = [s.w(1, 'harvest'), s.w(1, 'spears'), s.w(1, 'typing')]; vote = ss(s.c(2, 0) + 1.1, s.c(2, 0) + 1.7, u)
            for r, (m, y, sc) in enumerate(((5, 640, 1.5), (8, G, 1.62))):
                for i in range(m): g = (i * 3 // m); x = 960 + (i - (m - 1) / 2) * (104 if r == 0 else 178); hop = 16 * math.exp(-((u - hl[g] - .2) / .28) ** 2); on = u > hl[g] - .1; mini(b, x, y - hop, sc, ('leaf', 'grey', 'teal')[g] if on else ('red', 'teal', 'plum', 'green', 'orange', 'blue')[(i + r) % 6], arms=2.95 if r == 0 or (i in (2, 3, 4, 5) and not on) else lerp(.5, 2.85, vote), hat=(1, 3, 0)[g] if on else 0, extra=tool[g] if on and r else None)
                r == 0 and b.part(rect(590, 640, 740, 20, 5), 'wood', 4)
                if r and vote > 0: [b.part(rect(960 + (i - 3.5) * 178 + 22, G - 244, 44, 32, 3), 'cream', 3, lambda q: q.ink(poly([(960 + (i - 3.5) * 178 + 34, G - 228), (960 + (i - 3.5) * 178 + 42, G - 220), (960 + (i - 3.5) * 178 + 56, G - 238)], False), w=4, c='green'), a=vote) for i in range(8)]
            return
        v = u - T[0]; ty = lerp(560, 432, ss(.6, 2., v)); throne(b, 1110, ty, .92, ss(1.6, 2.4, v), u); h = G - ty; b.part(poly([(1110 - 120, G), (1110 - 40, ty + 22), (1110 + 40, ty + 22), (1110 + 120, G), (1110 + 96, G), (1110, ty + 60), (1110 - 96, G)]), 'dark', 5); [b.ink(poly([(1110 - 112 + 78 * i / 5, G - h * i / 5), (1110 + 100 - 66 * i / 5, G - h * (i + 1) / 5 * .96)], False), w=5) for i in range(5)]; b.push(1470, 700, .28 * osc(u, .45)); b.part(rect(-170, -14, 330, 26, 6), 'brown', 5, lambda q: row(q, -150, -1, 140, -1, 12, 4)); b.part(spline([(150, -40, 0), (196, -20), (200, 40, 0), (150, 24, 0)]), 'dark', 5); b.pop(); b.part(poly([(1420, G), (1462, 700), (1480, 700), (1526, G)]), 'brown', 5); [b.part(spline([(1660, G - 10 - 60 * ((u * .5 + i / 3) % 1), 0), (1646, G + 8 - 60 * ((u * .5 + i / 3) % 1)), (1674, G + 8 - 60 * ((u * .5 + i / 3) % 1))]), 'ink', 0, a=.9) for i in range(3)]
        [mini(b, 200 + 92 * i, G, 1.55, ('leaf', 'grey', 'teal')[i % 3], arms=lerp(2.8, .15, ss(.8 + .1 * i, 1.4 + .1 * i, v)), hat=(1, 3, 0)[i % 3], face=1) for i in range(7)]; return
    if n == 2:
        v = u - T[1]; c = s.c(4, 1); cold = ss(.5, 6., v); p.light = tuple(lerp(a, q, cold) for a, q in zip((1., .74, .40), (.50, .64, .92))); p.power *= lerp(1., .72, ss(c - T[1], s.dur, v)); ty = lerp(560, 432, ss(.3, 2.6, v)) - 620 * ss(c + 1.6 - T[1], c + 5.2 - T[1], v); shut = ss(c + .3, c + 1.4, u)
        lamp(b, 960 - 172, G, 1.15); p.genie = dict(spout=(961, 730), head=(960, ty + 250), size=150, a=.97, open=max(blink(u), .02) * .8, look=(0., -.7), hands=((770, ty + 34), (1150, ty + 34)), smile=0.); throne(b, 960, ty, .92, 1. if u > c else .4, u); z = p.at(lerp(0, .05, ss(c + 1, c + 5, u)), .35 * ss(c + 1, c + 5, u))
        for i in range(12): x = (170 + 100 * i) if i < 6 else (1230 + 100 * (i - 6)); k = 1.55; mini(z, x, G, k, ('leaf', 'grey', 'teal')[i % 3], arms=.12 + .4 * ss(c + 2., c + 3., u) * (i in (3, 8)), hat=(1, 3, 0)[i % 3], face=1 if i < 6 else -1)
        return
    v = u - T[2]; q5 = s.c(5, 1); lamp(b, 1180, 852, 2.0); hs = ('red', 'green', 'blue', 'plum', 'orange')
    for i in range(5): k = back(q5 + .1 + .16 * i, q5 + .6 + .16 * i, u, .9); x = lerp(-420, 838 + 13 * i * (1 if i < 3 else 0), min(k, 1.05)); y = 606 + 37 * i; b.push(x, y, .10 * (i - 2) * -.6); b.part(poly([(-900, -34), (-30, -24), (-30, 24), (-900, 34)]), hs[i], 5, lambda q: row(q, -300, 0, -60, 0, 9, 4)); b.push(-34, 0, -pi / 2, 1.75); hand(b, 0, 0, ('skin', 'tan', 'brown', 'skin', 'tan')[i]); b.pop(); b.pop()
    f = ss(q5 + .8, q5 + 2.4, u); R = 112; cx, cy = 1600, 236; b.part(circ(cx, cy, R), 'cream', 5); f > .01 and b.part(poly([(cx, cy)] + [(cx + R * math.sin(a), cy - R * math.cos(a)) for a in np.linspace(0, 2 * pi * .71 * f, 40)]), 'red', 5, lambda q: petals(q, cx + 44, cy + 26, 30, 8)); b.text(f'{int(71 * f)}%', cx - 150, cy + 30, 104, 'crimson', 'lab', 'r'); label(b, 'of the computing power for AI', '全球 AI 算力', cx - 130, cy + 168, 44); w5 = s.c(5, 0); u < q5 + .2 and label(b, 'not everyone agrees', '并非人人同意', 560, 300, 60, 'brown', 1 - ss(q5 - .3, q5 + .1, u))
# ---------------------------------------------------------------- behind the cloth
def backstage(s, u, p):
    p.apron = 3000.; p.frame = 0.; p.view = (960, 400, .60); b = p.at(0); t = u; p.L = [960., 520.]; p.reach = 820.
    blaise(b, 1250, G, 1.22, -1, arms=((1.1 + .3 * osc(t, .5), 1.7 + .3 * osc(t, .7)), (.4, .8)), rods=False); fanchon(b, 640, G, 1.22, 1, arms=((1. + .3 * osc(t, .6, 1.), 1.7), (.4, .8)), rods=False); tree(b, 180, G, 1.25)
    g = ss(1.2, 3.0, u); c1 = s.c(1); lk = keys(u, (2.6, -.6), (3.4, 0)); p.genie = dict(spout=(1062, 790), head=(lerp(1040, 940, g), lerp(740, 330, g)), size=lerp(50, 235, g), a=g, open=ss(2.4, 2.9, u) * max(blink(u, .6), .02), look=(lk, .05), hands=((lerp(950, 660, g), 640 + 14 * osc(u, .3)), (lerp(1000, 1210, g), 650)), smile=.25 + .4 * ss(s.c(1, 1), s.c(1, 1) + .5, u)); p.light = (1.0, .74, .40)
    f = p.front; c = f.c; O = skia.BlendMode.kSrcOver; room = skia.Path(); room.addRect(skia.Rect.MakeLTRB(0, 0, W, H)); room.addRect(skia.Rect.MakeLTRB(330, 60, 1590, 716)); room.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(room, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(960, 640), 1150, [COL('5a2f17'), COL('2a140b'), COL('0c0504')], [0, .45, 1.])))
    for q, col in ((rect(306, 36, 24, 700), '3a1d0e'), (rect(1590, 36, 24, 700), '3a1d0e'), (rect(306, 36, 1308, 24), '3a1d0e'), (rect(306, 712, 1308, 26), '6b3a1b')): c.drawPath(q, skia.Paint(AntiAlias=True, Color=COL(col)))
    for i in range(9): c.drawPath(poly([(960 + (i - 4.5) * 260, 738), (960 + (i - 4.5) * 262, 738), (960 + (i - 4.5) * 470 + 4, 1080), (960 + (i - 4.5) * 470, 1080)]), skia.Paint(AntiAlias=True, Color=COL('150a05', .8)))
    for x, dx, k in ((1134, .5, 1.), (1090, .7, 2.), (1160, .6, 3.), (768, .6, 4.), (800, .5, 5.), (742, .7, 6.)):
        y = (574, 604, 592, 574, 604, 592)[int(k) - 1]; X = x + 5 * osc(t, dx, k); Y = 880 + 10 * osc(t, dx * 1.3, k); c.drawPath(poly([(X - 2.6, y), (X + 2.6, y), (X + 12 * math.sin(k) + 5, Y), (X + 12 * math.sin(k) - 5, Y)]), skia.Paint(AntiAlias=True, Color=COL('7a4a24'))); c.drawPath(circ(X + 12 * math.sin(k), Y, 9), skia.Paint(AntiAlias=True, Color=COL('c98b45')))
    c.saveLayer(None, None); L = Brush(c); lamp(L, 905, 912, 1.05); flame(L, 1064, 786, 24, t); c.restore(); p.glow = (1064, 752, 30., 1.3); [(c.saveLayer(None, None), fn(), c.restore()) for fn in (lambda: tortoise(L, 1700, 1010, 1.0, 0, 0), lambda: hare(L, 220, 1010, 1.05, u), lambda: sausage(L, 1716, 300, 130, 20, 1.45 + .04 * osc(t, .5), k=1.))]; c.drawPath(poly([(1712, 0), (1716, 0), (1716, 208), (1712, 208)]), skia.Paint(Color=COL('8a5a2c')))
    k = ss(c1 - .1, c1 + .8, u) * (1 - ss(s.c(1, 1) + .6, s.c(1, 1) + 1.6, u))
    if k > 0: c.saveLayer(None, None); x = lerp(2150, 1390, k); L.push(x, 850, -.10); L.part(spline([(0, -40, 0), (300, -66), (900, -120, 0), (900, 160, 0), (300, 74), (0, 42, 0)]), 'indigo', 5, lambda q: (row(q, 60, -30, 60, 46, 5, 5), [comma(q, 170 + 110 * i, 4, 24, .3) for i in range(5)])); L.push(6, 0, pi / 2, 2.9); hand(L, 0, 0, 'skin'); L.pop(); L.push(-112, -20, .06); L.part(rect(-150, -84, 200, 150, 5), 'cream', 5); L.text('A film,', -50, -28, 48, f='lab'); L.text('please', -50, 12, 48, f='lab'); L.text('请拍一部片子', -50, 50, 29, f='zh'); L.pop(); L.pop(); c.restore()
def behind(s, u, p):
    T = [s.c(2) - .35, s.c(4, 1) - .02, s.c(5) - .3, s.c(6) - .3]; n = pick(p, u, *T)
    if n == 0: p.fade = ss(.1, .9, u) * (1 - ss(T[0] - .5, T[0] - .04, u)); backstage(s, u, p); return
    b = p.at(0); p.fade = ss(T[0], T[0] + .4, u)
    if n == 1:
        t0 = s.e(2) + .45 - 9.0; f = min(max((u - t0) / 9., 0), 1); N = 15 * 7; rs = s.c(3) + .5; lost = (58, 66, 67, 73, 74, 59); bx = ss(s.c(3) - .3, s.c(3) + .3, u); gone = int(N * f + .001); b.part(rect(150, 130, 1130, 716, 10), 'wood', 6, lambda q: q.hole(rect(172, 152, 1086, 672, 6)))
        for i in range(N):
            x, y = 214 + 71.5 * (i % 15), 172 + 95 * (i // 15); bk = i >= 75; col = ('red', 'amber', 'teal', 'leaf', 'plum')[(i * 7) % 5] if not bk else 'blue'; v = (u - t0) - 9. * i / N; r_ = u - rs - .030 * (N - 1 - i) if i not in lost else -1
            if v < 0 or r_ > .35: b.part(rect(x - 28, y, 56, 70, 5), col, 3.4, lambda q: (q.hole(rect(x - 16, y + 12, 32, 12, 3)), q.dots([(x, y + 48)], 4)))
            elif r_ > 0: k = ss(0, .35, r_); q = p.at(0); q.push(lerp(1560, x, k), lerp(560, y + 35, k), (1 - k) * 2, .4 + .6 * k); q.part(rect(-28, -35, 56, 70, 5), col, 3.4); q.pop()
            elif v < .5: q = p.at(.06, .3); q.push(x + 40 * v, y + 40 - 160 * v, v * 3, 1 - v * 1.4); q.part(rect(-28, -35, 56, 70, 5), 'grey', 3, a=.7); q.pop()
        [b.part(rect(172, 246 + 95 * i, 1086, 11, 3), 'wood', 3) for i in range(7)]
        if bx > .5: k = (bx - .5) * 2; b.push(1560, 560 + 500 * (1 - k)); b.part(rect(-150, -20, 300, 250, 10), 'blue', 6, lambda q: (row(q, -128, 4, 128, 4, 12, 4), row(q, -128, 206, 128, 206, 12, 4))); b.text('a copy', 0, 108, 84, 'cream', 'lab', mode=skia.BlendMode.kSrcOver); b.text('副本', 0, 172, 58, 'cream', 'zh', mode=skia.BlendMode.kSrcOver); b.pop(); label(b, 'kept by somebody else', '别人留着的', 1560, 330 - 0, 46, 'brown', k); return
        if bx > 0: b.push(0, -900 * (bx * 2) ** 2)
        clock(b, 1560, 330, 150, 2 * pi * f * 9 / 12 * 1, sector=max(.01, 2 * pi * f * 9 / 12)); b.part(rect(1540, 152, 40, 34, 5), 'dark', 4); b.text(f'{9 * f:.1f}', 1560, 600, 150, 'crimson', 'lab'); label(b, 'seconds', '秒', 1560, 652, 44, 'crimson'); label(b, 'customers, bookings' if gone < 75 else 'backups', '客户，预订' if gone < 75 else '备份', 1560, 770, 50, 'brown'); bx > 0 and b.pop(); return
    if n == 2:
        c2 = s.c(4, 2); a = s.w(4, 'So') - .1; away = keys(u, (a - .1, 0), (a + .15, 1.), (a + 1.0, 1.), (a + 1.3, 0)); m = ss(c2 - .2, c2 + .5, u); lamp(b, lerp(960, 420, m) - 170, G, 1.35); hx = lerp(960, 400, m); p.genie = dict(spout=(lerp(992, 452, m), 707), head=(hx, 330), size=lerp(250, 190, m), a=.97, open=max(blink(u, .3), .02) * (1 - .25 * away), look=(-away * 1.2 + m * .9, -.5 * away), hands=((hx - 270, 640), (hx + 270, 640)), smile=-.1)
        for i in range(5): k = back(c2 + .1 + .36 * i, c2 + .5 + .36 * i, u, 1.8); k > 0 and (b.push(840 + 215 * i, G, 0, max(k, .01) * (.42 + .10 * i)), lamp(b, 0, 0, 1., ('grey', 'brown', 'orange', 'amber', 'straw')[i]), b.push(10, -290 - 10 * osc(u, .8, i), -.12), sign(b, 0, 0, 170, 112, 'red'), b.text('new', -30, 16, 64, 'cream', 'lab', mode=skia.BlendMode.kSrcOver), b.text('新', 50, 16, 50, 'cream', 'zh', mode=skia.BlendMode.kSrcOver), b.pop(), b.pop())
        return
    if n == 3:
        c1 = s.c(5, 1); see = ss(c1 + .3, c1 + .7, u) * (1 - ss(s.e(5) - .4, s.e(5) + .1, u)); lamp(b, 420, G, 1.35); p.genie = dict(spout=(622, 707), head=(lerp(640, 600, see), lerp(420, 330, see)), size=lerp(185, 200, see), a=.97, open=lerp(.45, 1.15, see) * max(blink(u, .3), .02), look=(.9, lerp(.5, 0, see)), lean=lerp(.35, 0, see), hands=((lerp(380, 480, see), lerp(690, 610, see)), (lerp(900, 720, see), lerp(690, 610, see))), smile=lerp(.0, .6, see)); see > 0 and b.ink(circ(600, lerp(60, 150, see), 80, 20), w=11, c='amber', a=see)
        x = keys(u, (c1 - .6, 2060), (c1 + .5, 1330)); a = 1.25 + .06 * osc(u, 2.); person(b, x, G, 1.3, -1, top='cream', low='indigo', do='bun', hair='dark', glasses=True, pat=4, walk=u * 7 if x > 1335 else None, arms=((a, a + .5), (1.1, 1.8)), brow=.6, eye=blink(u, 2.), look=0 if see > .3 else -5) if u > c1 - .6 else None; u > c1 - .6 and paper(b, x - 128, G - 372, 100, 130, 6, .12); q = 1 - ss(c1 - .9, c1 - .3, u); q > .01 and b.text('?', 1330, 640, 460 * max(q, .3), 'plum', 'lab', a=q); return
    k = back(T[3] + .2, T[3] + .9, u, .8); lamp(b, 300, G, 1.0); p.genie = dict(spout=(450, 748), head=(470, 300), size=165, a=.97, open=max(blink(u, .3), .02), look=(.9, .1), hands=((280, 560), (820, 420)), smile=.8); b.push(1190, 450 + 700 * (1 - min(k, 1)), .02 * osc(u, .4)); b.part(rect(-370, -270, 740, 540, 14), 'cream', 6, lambda q: ([row(q, -340, y, 340, y, 30, 4.4) for y in (-244, 244)], [row(q, x, -216, x, 216, 19, 4.4) for x in (-344, 344)])); b.text('Certificate', 0, -140, 92, 'crimson'); b.text('证书', 0, -78, 52, 'crimson', 'zh'); b.text('This lamp is quite safe.', 0, 0, 66, 'ink', 'lab'); b.text('本灯十分安全。', 0, 58, 50, 'ink', 'zh'); b.text('Signed: the lamp', -90, 158, 54, 'brown', 'lab'); b.text('签字人：灯', -90, 206, 38, 'brown', 'zh'); star(b, 236, 158, 62, 'red', n=12); b.pop()
# ---------------------------------------------------------------- the third wish
def water(b, y, t, c='blue', ph=0., a=.75): b.part(spline([(-60, 960, 0)] + [(x, y + 9 * math.sin(x * .013 + t * 2.2 + ph)) for x in range(-60, 2000, 80)] + [(1980, 960, 0)]), c, 4, lambda q: [q.hole(spline([(x + 40 * ph, y + 40 + 8 * math.sin(x + t)), (x + 60 + 40 * ph, y + 30 + 8 * math.sin(x + t)), (x + 120 + 40 * ph, y + 40 + 8 * math.sin(x + t))], False), w=5) for x in range(40, 1900, 260)], a=a)
def wiener(s, u, p):
    T = [s.c(1) - .3, s.c(3) - .3, s.c(4) - .25]; n = pick(p, u, *T); b = p.at(0)
    if n == 0:
        tablet(b, 760, 420, 170); chair(b, 470, G, 1.4); person(b, 490, G + 4, 1.42, 1, pose='sit', top='indigo', low='dark', do='bald', hair='grey', beard=.35, glasses=True, old=True, pat=4, arms=((1.15, 1.75), (.9, 1.6)), hd=.10, eye=blink(u), rods=False); b.push(770, G - 176, 0, 1.); [b.part(spline([(0, 0, 0), (d * 60, -26), (d * 132, -14, 0), (d * 132, 2, 0), (0, 10, 0)]), 'cream', 4.6, lambda q: [q.ink(poly([(d * 26, -8 + 0 * i), (d * 110, -8)], False), w=3, c='brown') for i in range(1)]) for d in (-1, 1)]; b.pop(); w = s.c(0, 1)
        for i, f in enumerate((ring_, genie_jar, broom, paw)): k = back(w - .3 + .28 * i, w + .3 + .28 * i, u, 1.3); k > .12 and f(p.at(.03 + .02 * (i % 2)), 990 + 215 * i, lerp(700, 330 + 60 * (i % 2), k) + 10 * osc(u, .4, i), 1.15 * min(max(k, .05), 1.1), u)
        b.text('1960', 330, 260, 130, 'crimson'); return
    if n == 1:
        c = s.c(2, 1); stop = s.w(2, 'stop') - .1; run = u < stop; tt_ = min(u, stop); lv = lerp(930, 560, ss(T[0] + .4, stop, tt_)) + 460 * ss(stop + .2, stop + 1.6, u); m = min(9, 1 + int(max(0, tt_ - T[0] - .8) / .95)); dr = .7 * ss(T[0], stop, tt_)
        for i in range(m):
            k = back(T[0] + .8 + .95 * (i - 1), T[0] + 1.2 + .95 * (i - 1), u, 1.5) if i else 1; x = (820, 520, 1120, 300, 1010, 660, 1290, 420, 930)[i]; hop = 22 * abs(osc(tt_, 1.3, i * .8)) if run else 0; fall = ss(stop + .1 + .05 * i, stop + .7 + .05 * i, u); q = p.at((0., .03, .06)[i % 3]); q.push(x, G - 98 * 1.45 - hop + 20 * fall, (0.08 * osc(tt_, 1.3, i)) * run + 1.35 * fall * (1 if i % 2 else -1) * .0, 1); broom(q, 0, 0, 1.45 * min(max(k, .05), 1.05), tt_); q.pop()
        water(b, lv, u, 'blue', 0.); water(p.at(.05), lv + 26, u, 'teal', 1., .5); pull = back(stop - .3, stop, u, 1.)
        b.part(rect(1440, 470, 150, 420, 10), 'dark', 5, lambda q: (row(q, 1454, 486, 1576, 486, 7, 4), row(q, 1454, 874, 1576, 874, 7, 4), q.hole(rect(1508, 560, 14, 250, 6)))); y = lerp(590, 780, min(pull, 1)); b.part(rect(1470, y - 14, 90, 28, 8), 'red', 5); b.push(1515, 360, 0, 1 + .15 * math.sin(pi * min(max((u - stop) * 3, 0), 1))); star_ = 'red' if u > stop else 'cream'; b.part(poly([(84 * math.cos(pi / 8 + i * pi / 4), 84 * math.sin(pi / 8 + i * pi / 4)) for i in range(8)]), star_, 6); b.text('STOP', 0, 4, 56, 'cream' if u > stop else 'brown', 'lab', mode=skia.BlendMode.kSrcOver); b.text('停', 0, 48, 38, 'cream' if u > stop else 'brown', 'zh', mode=skia.BlendMode.kSrcOver); b.pop()
        a1 = keys(u, (c - .2, .5), (c + .3, 1.75), (stop - .3, 1.75), (stop, 1.15)); a2 = keys(u, (c - .2, .9), (c + .3, 2.0), (stop - .3, 2.0), (stop, 1.0)); x = keys(u, (T[0] + 4., 2060), (T[0] + 5.6, 1712)); person(b, x, G, 1.2, -1, top='red', low='dark', hat='flat', hc='brown', pat=2, walk=u * 7 if T[0] + 4 < u < T[0] + 5.6 else None, arms=((a1, a2), (.3, .8)), eye=blink(u), brow=.6 if u < stop else -.4); return
    if n == 2:
        v = u - T[1]; k31 = s.c(3, 1); blaise(b, 560, G, 1.42, 1, arms=((lerp(.6, 1.9, ss(k31 - .3, k31 + .3, u)), lerp(1., 2.6, ss(k31 - .3, k31 + .3, u))), (.3, .7)), hd=-.14 * ss(k31 - .3, k31 + .3, u), eye=blink(u)); g = ss(k31 - .1, k31 + .6, u)
        sausage(p.at(.05 * g, .5 * g), 1180, 560 + 180 * g, 330, 46, .06 * osc(u, .4))
        for i in range(3): q = p.at(0); x = 900 + 250 * i; y = 300; q.push(x, y, .06 * osc(u, .4) * (i == 2), 1 + (.35 + .06 * osc(u, .9)) * g * (i == 2)); star(q, 0, 0, 92, 'red' if i == 2 and g > .3 else 'amber', 1. if i == 2 else 0.); q.pop()
        return
    v = u - T[2]; heads(p, up=300 * (1 - back(.2, 1.0, v, .6))); k = back(.05, .75, v, 1.2); q = p.at(.4 * (1 - min(k, 1)), 1 - min(k * 1.4, 1)); q.text('Keep the third wish', 960, 560, 200); q.text('留住第三个愿望', 960, 700, 118, 'crimson', 'zh'); b.push(960, 260, .1 * osc(u, .25), 1.15 + .06 * osc(u, .9)); star(b, 0, 0, 100, 'red'); b.pop()
def steps(b, x0, n, w, h): [b.part(rect(x0 + i * w, G - (i + 1) * h, w * (n - i), h, 3), 'brown', 5, lambda q: row(q, x0 + i * w + 16, G - i * h - h / 2, x0 + n * w - 16, G - i * h - h / 2, int((n - i) * 4), 4)) for i in range(n)]
def build(s, u, p):
    T2 = s.c(0, 2) - .25; new = turn(p, u, T2); b = p.at(0)
    if not new:
        steps(b, 420, 5, 240, 92); t1 = s.w(0, 'taken') - .3; path = keys(u, (.3, -.6), (1.0, 0.), (1.9, 1.), (2.8, 2.), (t1, 2.), (t1 + .7, 1.), (t1 + 1.4, 1.)); i = path; x = 540 + 240 * i; y = G - 92 * (max(0, math.floor(i + .5) + 1 if i > -.4 else 0)); f = flip(u, (t1 - .12, 1), (t1 + .08, -1), (t1 + .7, -1), (t1 + .9, 1)); hop = 30 * abs(math.sin(pi * i)); person(b, x, y - hop, 1.0, f, top='orange', low='dark', do='long', hair='dark', dress=False, pat=2, walk=u * 7 if .3 < u < 2.8 or t1 < u < t1 + .7 else None, arms=((1.2, 1.6), (.4, .8)), rods=False)
        [b.push(660 + 240 * j, G - 92 * (j + 1), 0) and (b.part(rect(-10, -190, 14, 190, 4), 'wood', 4), b.part(spline([(6, -186, 0), (64, -160), (6, -130, 0)]), 'green' if u > .6 + .5 * j else 'cream', 3.6), b.pop()) for j in range(4)]; k = back(s.c(0, 1), s.c(0, 1) + .5, u, 1.6)
        if k > 0: b.push(x + 40, y - 520, -.05 + .04 * osc(u, .7), min(k, 1.1)); b.part(rect(-170, -62, 340, 128, 12), 'cream', 5, lambda q: q.hole(circ(-140, 0, 11))); b.text('I approved this.', 16, 0, 50, f='lab'); b.text('是我批准的。', 16, 44, 36, f='zh'); b.pop()
        return
    v = u - T2; lamp(b, 960, G, 1.75); hw = s.w(0, 'homework') - .9
    if u < hw + .2:
        o = ss(hw - .3, hw + .2, u); h = osc(u, 1.4); person(b, 420 - 700 * o, G, 1.2, 1, top='teal', low='brown', hat='flat', hc='plum', mus=1, pat=2, arms=((1.5 + .25 * h, 1.9 + .5 * h), (.6, 1.2)), eye=blink(u), hold=lambda q: (q.push(4, 22, 1.4), q.part(rect(-4, -10, 9, 110, 3), 'wood', 3.4), q.part(rect(-24, 88, 50, 28, 5), 'dark', 3.6), q.pop())); person(b, 1530 + 700 * o, G, 1.2, -1, top='cream', low='plum', dress=True, do='curly', hair='dark', skin='brown', pat=4, arms=((1.42, 1.62), (.8, 1.7)), hd=.12, eye=blink(u, 1.), hold=lambda q: q.part(circ(0, 38, 17), 'grey', 4)); hx, hy = reach(1530 + 700 * o, G, 1.2, -1, 1.42, 1.62); b.ink(spline([(1530 + 700 * o - 24, G - 415), (1440 + 700 * o, G - 280), (hx - 8, hy + 6)], False), w=7, c='dark')
    g = ss(hw - .1, hw + .6, u)
    if g > 0: p.genie = dict(spout=(1222, 660), head=(1190, 330), size=165, a=g, open=max(blink(u), .02), look=(-1., .3), hands=((900, 430), (1420, 560)), smile=.9); b.push(650, 420 + 600 * (1 - g), -.05); b.part(rect(-210, -250, 420, 430, 8), 'cream', 5, lambda q: [q.ink(poly([(-170, -110 + 50 * i), (90 - 30 * (i % 3), -110 + 50 * i)], False), w=6, c='brown') for i in range(6)]); b.text('Homework', -60, -170, 58, 'brown'); b.text('作业', 130, -174, 44, 'brown', 'zh'); m = u - hw; [tick(b, 142, -112 + 50 * i, 20, 'red', 9) for i in range(6) if m > .55 + .1 * i]; k = back(hw + 1.2, hw + 1.5, u, 3.); k > 0 and (b.push(60, 60, -.25, min(k, 1.1)), b.text('100!', 0, 20, 190, 'red', 'lab'), b.pop()); b.pop()
def rules(s, u, p):
    T1 = s.c(1) - .3; new = turn(p, u, T1); b = p.at(0)
    if not new:
        fx = s.w(0, 'bottom') - .2; ladder(b, 960, G, 720, 170, 8, skip=(0, 1) if u < fx + .5 else (1,) if u < fx + 1.0 else ()); hit = abs(osc(u, 1.5)); [person(b, 960 - d * 330, G, 1.12, d, top=tp, low='dark', hat='flat', hc=hc, pat=4, mus=1 if d > 0 else 0, arms=((lerp(1.9, 1.1, hit), lerp(2.6, 1.3, hit)), (.9, 1.5)), lean=.18, hd=.1, eye=blink(u, d), hold=lambda q: (q.push(4, 22, 1.5), q.part(rect(-4, -10, 9, 90, 3), 'wood', 3.4), q.part(rect(-22, 70, 46, 26, 5), 'dark', 3.6), q.pop())) for d, tp, hc in ((1, 'green', 'brown'), (-1, 'blue', 'crimson'))]; u < fx + .5 and b.part(rect(875, lerp(400, G - 68, ss(fx, fx + .5, u)), 170, 14, 5), 'amber', 4); cl = ss(fx + 1.3, s.dur * .9, u); ph = u * 7
        c1 = s.c(0, 1); u > fx + 1.0 and person(b, 960, G - 60 - 330 * ss(c1 - .4, T1 + .3, u) + 520 * (1 - ss(fx + 1.0, fx + 1.5, u)), .92, 1, top='orange', low='indigo', do='curly', hair='dark', pat=2, walk=ph if u > c1 - .4 else None, arms=((2.5 + .3 * osc(u, 1.1), 2.9), (2.3 - .3 * osc(u, 1.1), 2.8)), hd=-.2, rods=False); return
    v = u - T1; b.part(circ(960, 640, 520, 84), 'brown', 6, lambda q: [q.dots([(960 + 480 * math.cos(a), 640 + 70 * math.sin(a))], 5) for a in np.linspace(0, 6.28, 48)]); b.part(poly([(920, 716), (1000, 716), (1060, G), (860, G)]), 'wood', 5); lamp(b, 960, 640, .82)
    for i in range(7):
        x = 420 + 180 * i; a = (i * .9); f = 1 if x < 960 else -1; q = b
        if i == 3: continue
        yb = 640 - 84 * math.sqrt(max(0, 1 - ((x - 960) / 520) ** 2)); k = back(.1 + .1 * i, .6 + .1 * i, v, 1.2); mini(q, x, yb + 4 + 300 * (1 - min(k, 1)), 2.0, ('leaf', 'grey', 'teal', 'red', 'plum', 'orange', 'blue')[i], arms=1.0 + .12 * osc(u, .6, i), hat=(1, 3, 0, 0, 2, 1, 0)[i], face=f); sl = ss(1.2 + .15 * i, 1.7 + .15 * i, v); sl > 0 and b.part(poly([(x + f * 40, 640 + (yb - 640) * .35), (x + f * 116, 624 + (yb - 640) * .35), (x + f * 116, 656 + (yb - 640) * .35)]), 'amber', 3.6, a=sl)
    sand = ss(.3, s.dur - T1, v) * .8; b.push(1650, 300); b.part(poly([(-70, -130), (70, -130), (10, 0), (70, 130), (-70, 130), (-10, 0)]), 'cream', 5); hh = 100 * (1 - sand); b.part(poly([(-52 * (1 - sand) - 4, -hh), (52 * (1 - sand) + 4, -hh), (0, 0)]), 'orange', 0); b.part(poly([(-60, 126), (60, 126), (30 * sand + 6, 126 - 90 * sand), (-30 * sand - 6, 126 - 90 * sand)]), 'orange', 0); [b.part(rect(-86, y, 172, 18, 5), 'wood', 4) for y in (-146, 128)]; b.pop()
def fiddle(b): b.push(-4, 34, -.2, .62); b.part(spline([(0, -70), (34, -60), (30, -14), (44, 26), (30, 66), (0, 72), (-30, 66), (-44, 26), (-30, -14), (-34, -60)]), 'orange', 5, lambda q: (comma(q, -16, 8, 14, 1.4), comma(q, 16, 8, 14, 1.4))); b.part(rect(-7, -190, 14, 130, 4), 'dark', 4); b.pop()
def you(s, u, p):
    T = [s.c(0, 1) + 2.0, s.c(1) - .3, s.c(1, 1) - .3, s.c(2) - .3]; aw = [a for x, a, _ in s.lines[0]['words'] if x == 'Ask']; T[0] = aw[0] - s.start - .3 if aw else T[0]; n = pick(p, u, *T); b = p.at(0)
    if n == 0:
        w = s.w(0, 'think') - .1; w2 = s.w(0, 'ask', 0) - .2; k = back(w, w + .6, u, 1.2); person(b, 480, G, 1.32, 1, top='teal', low='indigo', do='long', hair='dark', dress=True, pat=3, arms=((lerp(1.0, 1.65, ss(w, w + .4, u)), lerp(1.5, 2.85, ss(w, w + .4, u))), (.3, .8)), hd=-.10 * k, eye=blink(u))
        if k > 0: b.push(860, 290, 0, min(k, 1.05)); [b.part(circ(-210 - 26 * i, 130 + 34 * i, 20 - 5 * i), 'cream', 4) for i in range(3)]; q = skia.Path(); [q.addPath(circ(x, y, r)) for x, y, r in ((-120, 10, 90), (0, -40, 110), (130, 0, 100), (20, 50, 100))]; q = skia.Simplify(q) or q; b.part(q, 'cream', 5); [gear(b, x, y, r, u * sp, 10, c) for x, y, r, sp, c in ((-78, 10, 56, 1.2, 'amber'), (28, -30, 48, -1.4, 'red'), (120, 26, 44, 1.5, 'teal'))]; b.pop()
        g = ss(w2, w2 + .7, u); lamp(b, 1480, G + 500 * (1 - g), 1.3); g > .9 and (p.__setattr__('genie', dict(spout=(1675, 712), head=(1560, 390), size=140, a=ss(w2 + .6, w2 + 1.2, u), open=max(blink(u), .02), look=(-.9, .2), hands=((1400, 560), (1720, 560)), smile=.4))); return
    if n == 1:
        v = u - T[0]; lamp(b, 1500, G, 1.3); p.genie = dict(spout=(1695, 712), head=(1580, 370), size=145, a=.97, open=max(blink(u), .02), look=(-1., .4 * ss(.8, 1.2, v)), hands=((1260, 480), (1740, 560)), smile=.1); b.push(960, 430, .03); b.part(rect(-230, -290, 460, 580, 8), 'cream', 5, lambda q: [q.ink(poly([(-180, -230 + 52 * i), (180 - 60 * rnd(i, 4), -230 + 52 * i)], False), w=8, c='brown') for i in range(10)]); r = ss(.9, 1.5, v); r > 0 and b.ink(spline([(170 * math.cos(a) * 1. - 10, 30 + 56 * math.sin(a)) for a in np.linspace(-2.4, -2.4 + 6.6 * r, 26)], False), w=11, c='red'); r > .95 and b.text('?', 200, 60, 150, 'red', 'lab'); b.pop(); a = 1.5 + .25 * math.sin(min(v * 4, 6)); person(b, 470, G, 1.32, 1, top='teal', low='indigo', do='long', hair='dark', dress=True, pat=3, arms=((a, a + .3), (.3, .8)), eye=blink(u), brow=.5, hold=lambda q: q.part(rect(-4, 8, 9, 70, 3), 'red', 3.4)); return
    if n == 2:
        bow = osc(u, .9); person(b, 960, G, 1.5, 1, top='plum', low='dark', do='short', hair='grey', mus=1, pat=0, arms=((1.35 + .22 * bow, 1.0 + .5 * bow), (1.5, 2.15)), hd=.16, eye=0. if osc(u, .3) > -.4 else 1., brow=-.6, hold=lambda q: (q.push(6, 20, -.3), q.part(rect(-150, -4, 240, 8, 3), 'wood', 3.4), q.pop()), hold2=fiddle, lean=.03 * bow)
        for i in range(6): v = (u * .32 + i / 6) % 1; b.push(1230 + 420 * v, 420 - 160 * v + 40 * osc(u, .8, i), .3 * osc(u, .6, i), .8 + .5 * v); b.part(circ(0, 0, 17, 13), ('red', 'teal', 'amber')[i % 3], 3.4, a=min(1, 3 * (1 - v)) * min(1, 6 * v)); b.ink(poly([(15, 0), (15, -64), (40, -48)], False), w=6, a=min(1, 3 * (1 - v)) * min(1, 6 * v)); b.pop()
        label(b, 'slowly', '慢慢来', 480, 330, 66, 'brown'); return
    if n == 3:
        v = u - T[2]; back_ = ss(1.7, 2.3, v); lamp(b, 1330, G, 1.35); p.genie = dict(spout=(1532, 707), head=(1390, 340), size=165, a=.97, open=max(blink(u), .02), look=(-1., .3), hands=((lerp(1010, 1140, back_), 500), (1600, 560)), smile=.5 * (1 - back_)); a = lerp(1.5, -.5, back_); person(b, 560, G, 1.42, 1, top='red', low='indigo', do='curly', hair='dark', pat=2, arms=((a, a + .15), (.2, .5)), brow=.6 * back_, eye=blink(u), hd=-.08 * back_, hold=lambda q: (q.push(0, 26), q.ink(circ(0, 18, 21), w=11, c='amber'), q.part(rect(-5, 38, 11, 76, 2), 'amber', 3.6), q.part(rect(4, 84, 26, 9, 2), 'amber', 3), q.part(rect(4, 100, 20, 9, 2), 'amber', 3), q.pop())); return
    v = u - T[3]; w = s.w(2, 'nose') - .2 if 'nose' in [x[0].lower().strip('.,') for x in s.lines[2]['words']] else s.c(2, 2); one = ss(w, w + .2, u); moon(p.at(.07), 1500, 230, 92); [star(p.at(.07), x, y, 15, n=5, line=2.6) for x, y in ((1330, 170), (1660, 330), (1240, 300), (420, 200), (620, 140))]; p.light = (.80, .74, .62)
    b.part(rect(300, G - 330, 30, 330, 6), 'wood', 5); b.part(rect(1330, G - 230, 30, 230, 6), 'wood', 5); b.part(rect(316, G - 130, 1030, 40, 8), 'wood', 5); b.part(spline([(330, G - 130, 0), (350, G - 208), (470, G - 230), (590, G - 200), (610, G - 130, 0)]), 'cream', 5); br = 8 * osc(u, .28); b.push(520, G - 182, -pi / 2 + .12, 1.35); head(b, 0, -20, hat='scarf', hc='amber', eye=.0 if one < .5 else 1., brow=-.3 if one < .5 else .9, look=0); b.pop(); b.part(spline([(560, G - 130, 0), (580, G - 236 - br), (780, G - 262 - br), (1000, G - 226), (1230, G - 214), (1330, G - 130, 0)]), 'plum', 5, lambda q: ([petals(q, x, y - br * .6, 24, 8) for x, y in ((690, G - 186), (840, G - 196), (990, G - 174), (1150, G - 168))], row(q, 590, G - 144, 1310, G - 144, 26, 4)))
    if one < .5: [b.text('z', 420 + 62 * i + 12 * osc(u, .3, i), G - 440 - 60 * i - 14 * ((u * .7 + i * .3) % 1), 70 + 26 * i, 'indigo', 'lab') for i in range(3)]
    tablet(b, 1560, 210, 150); sausage(b, 1560, G - 176, 140, 21)
def keynes(s, u, p):
    T = [s.c(1) - .3, s.c(2) - .3, s.c(3) - .3]; n = pick(p, u, *T); b = p.at(0)
    if n == 0:
        z = p.at(.05, .15); [mini(z, 1010 + 112 * i, G, 1.35, 'grey', arms=.05, hat=(1, 0, 3)[i % 3], face=1) for i in range(8)]; tablet(b, 640, 400, 165); chair(b, 350, G, 1.38); person(b, 370, G + 4, 1.4, 1, pose='sit', top='dark', low='dark', do='short', hair='bark', mus=1, pat=4, arms=((1.1 + .05 * osc(u, 1.5), 1.62 + .08 * osc(u, 1.5)), (.9, 1.5)), hd=.08, eye=blink(u), rods=False, hold=lambda q: (q.push(6, 22, .5), q.part(rect(-3, 0, 7, 52, 2), 'red', 3), q.pop())); paper(b, 650, G - 172, 150, 12, 1); b.text('1930', 330, 250, 130, 'crimson'); r = s.c(0, 1); m = 1 + int(5.5 * ss(r + .6, r + 2.4, u))
        for i in range(8): k = back(r + .3 + .2 * i, r + .7 + .2 * i, u, 1.6); xx = 880 + 118 * i; k > 0 and (b.push(xx, 330, 0, min(k, 1.05)), b.part(spline([(-46, 26, 0), (-50, -8), (-26, -34), (26, -34), (50, -8), (46, 26, 0)]), 'amber' if i < 4 else 'straw', 4.4, lambda q: [q.hole(spline([(-24 + 22 * j, -20), (-14 + 22 * j, 6)], False), w=5) for j in range(3)]), b.pop())
        k = back(r + 1.0, r + 1.5, u); k > 0 and label(b, '4 to 8 times richer', '富裕四到八倍', 1290, 190, 62 * min(k, 1.05), 'crimson'); k = back(s.w(0, 'right') - .1, s.w(0, 'right') + .3, u, 2.); k > 0 and tick(b, 1690, 176, 44 * min(k, 1.1), 'green', 18); return
    if n == 1:
        d = s.c(1, 1); clock(b, 640, 330, 170, u * 1.2, sector=2 * pi * 15 / 40 * ss(.2, 1.2, u - T[0])); b.text('15 h', 640, 610, 130, 'crimson'); label(b, 'a week', '每周', 640, 668, 48, 'brown'); k = back(d, d + .5, u, 1.4)
        if k > 0: b.push(1330, 380 - 500 * (1 - min(k, 1)), .03 * osc(u, .5)); b.part(rect(-170, -230, 340, 370, 12), 'cream', 6, lambda q: row(q, -146, -206, 146, -206, 11, 6)); b.part(rect(-170, -180, 340, 80, 0), 'red', 5); b.text('due', -40, -122, 62, 'cream', 'lab', mode=skia.BlendMode.kSrcOver); b.text('到期', 56, -124, 46, 'cream', 'zh', mode=skia.BlendMode.kSrcOver); b.text('2030', 0, 60, 150); b.pop()
        m = s.w(1, 'mention') - .4; k = ss(m, m + .5, u); k > 0 and (person(b, 1130 - 600 * (1 - k) * 0, G + 500 * (1 - k), 1.05, 1, top='orange', low='dark', do='bun', hair='dark', pat=2, arms=((1.6, 1.8), (.4, .9)), mouth=talk(u, True), eye=blink(u)), person(b, 1560, G + 500 * (1 - k), 1.15, -1, top='dark', low='dark', hat='top', beard=.5, hair='grey', pat=4, arms=((.3, .6), (.2, .5)), brow=1., eye=blink(u, 1.))); return
    if n == 2:
        t2 = s.c(2, 2); hills(p, .10, 'leaf'); ln = ss(T[1], t2, u); gx = 1420; b.part(circ(gx, 300, 92), 'amber', 5, lambda q: petals(q, gx, 300, 70, 12)); tree(p.at(.02), 1640, G, .9); b.part(rect(430, G - 96, 330, 18, 6), 'wood', 5); [b.part(rect(x, G - 78, 16, 78, 3), 'wood', 4) for x in (470, 704)]; person(b, 560, G + 2, 1.3, 1, pose='sit', top='blue', low='brown', do='short', hair='bark', pat=1, arms=((.7, 1.2), (.6, 1.1)), eye=blink(u), look=4 * osc(u, .12), hd=.06 * osc(u, .15), rods=False); ws = [('wisely', '明智', s.w(2, 'wisely')), ('agreeably', '惬意', s.w(2, 'agreeably')), ('well', '美好', s.w(2, 'well', -1))]
        for i, (en, zh, a) in enumerate(ws): k = back(a - .1, a + .4, u, 1.5); k > 0 and (b.push(420 + 390 * i, 230 + 24 * (i % 2), 0, min(k, 1.05)), label(b, en, zh, 0, 0, 92, 'crimson'), b.pop())
        return
    v = u - T[2]; c2 = s.c(3, 2); lamp(b, 960 - 190, G, 1.3); sh = ss(s.w(3, 'except') - .1, s.w(3, 'except') + .4, u); p.genie = dict(spout=(965, 712), head=(960, 400), size=175, a=.97, open=max(blink(u), .02), look=(0, -.1 + .3 * sh), hands=((lerp(620, 700, sh), lerp(600, 500, sh)), (lerp(1300, 1220, sh), lerp(600, 500, sh))), smile=.3 * (1 - sh)); items = (lambda q: crown(q, 0, 30, 1.2), lambda q: sausage(q, 0, 0, 130, 20), lambda q: gear(q, 0, 0, 52, u, 10), lambda q: goldfish(q, 0, 0, .7, u), lambda q: ring_(q, 0, 0, .95, u), lambda q: q.part(poly([(-60, 50), (-60, -20), (0, -70), (60, -20), (60, 50)]), 'red', 4.4, lambda g: (g.hole(rect(-14, 8, 28, 42)), petals(g, 0, -28, 14, 6))))
    for i, f in enumerate(items): k = back(s.c(3, 2) - .2 + .16 * i, s.c(3, 2) + .3 + .16 * i, u, 1.4) * (1 - ss(s.w(3, 'except') + .1 * i * 0, s.w(3, 'except') + .5, u)); a = pi + pi * (i + .5) / 6; k > .02 and (b.push(960 + 640 * math.cos(a), 640 + 460 * math.sin(a), .1 * osc(u, .4, i), k), f(b), b.pop())
def supper(s, u, p):
    cottage(p, u); b = p.at(0); c1, c2 = s.c(1), s.c(2); e = s.e(2); bite = u > s.w(0, 'sausage') - .1 if 'sausage' in [x[0].lower().strip('.,') for x in s.lines[0]['words']] else u > s.c(0, 1) + 2; tablet(b, 1010, 300, 138); chair(b, 1235, G, 1.2, f=-1); chair(b, 770, G, 1.2); gl = e + .5; cl = ss(gl, gl + .6, u); a = lerp(1.15, 1.5, cl) + .03 * osc(u, .5); f2 = lambda q, a2=0.: None
    hd_ = .0 + .10 * ss(c1, c1 + .5, u); cupf = lambda ang: (lambda q: cup(q.push(4, 18, ang), 0, 6, 1.05) or q.pop()); blaise(b, 1225, G + 6, 1.22, -1, pose='sit', arms=((a, a + .5), (.8, 1.3)), hold=cupf(a + .5), eye=blink(u), brow=-.7, hd=.04 * osc(u, .3)); fanchon(b, 780, G + 6, 1.2, 1, pose='sit', arms=((a, a + .5), (.8, 1.3)), hold=cupf(a + .5), eye=blink(u, 1.4), brow=-.6, hd=.04 * osc(u, .27, 1.))
    y = G - 138 - 21; cut = ss(gl - .9, gl - .5, u) * 1.; b.part(circ(1010, G - 142, 96, 11), 'cream', 4); [sausage(b, 1010 + d * lerp(37, 58, cut), y, 74, 20, d * .10 * cut, 0, links=False) for d in (-1, 1)] if cut > 0 else sausage(b, 1010, y, 140, 20)
    w = ss(c1 - .3, c1 + .5, u) * (1 - ss(c2 - .2, c2 + .5, u))
    if w > 0: z = p.at(.16, 1 - w * .92); z.push(430, 1060, 0, 1); head_ = .10 * osc(u, 1.1); person(z, 0, 0, 1.75, 1, top='dark', low='dark', do='long', hair='brown', old=True, pat=4, arms=((1.35, 1.9 + .1 * osc(u, 2.)), (.6, 1.)), hd=head_, brow=.8, rods=False, hold=lambda q: (q.push(4, 24, 2.6), q.part(spline([(0, 0, 0), (-16, -50), (4, -120, 0), (18, -50)]), 'cream', 3.6), q.pop())); z.pop()
    t0 = e + 1.1; u > t0 and tortoise(b, lerp(-260, 330, ss(t0, s.dur + 1.2, u)), G, 1.15, u, 1., 1, ('Understanding', '理解'))
def ask(s, u, p):
    c1 = s.c(1); b = p.at(0); heads(p, up=260 * (1 - back(.0, .8, u, .6))); dim = ss(c1 + 1.0, s.dur, u); p.power *= 1 - .45 * dim; lamp(b, 960 - 195, G, 1.3); sl = ss(c1 + 1.2, s.dur - .3, u); p.genie = dict(spout=(960, 712), head=(960, lerp(370, 440, sl)), size=lerp(200, 175, sl), a=.97 * (1 - .35 * sl), open=max(blink(u, .5), .02) * (1 - ss(c1 + 1.0, c1 + 2.2, u) * .96), look=(0, .12), hands=((lerp(700, 760, sl), 600), (lerp(1220, 1160, sl), 600)), smile=.35); tokens(p, 2, glow=True, y=122)
def credit(s, u, p):
    b = p.at(0); out = ss(s.dur - 1.5, s.dur - .4, u); p.power *= (.72 + .28 * ss(0, 1., u)) * (1 - out) ** 1.5; heads(p); label(b, 'The Third Wish', '第三个愿望', 960, 230, 130); label(b, 'Uio and Claude Code', 'Uio 与 Claude Code', 960, 424, 54, 'crimson'); finish(b, 1560); tortoise(b, lerp(420, 1500, u / (s.dur - 1.2)), G, 1.35, u * 1.5, 1., 1, ('Understanding', '理解'))
SCENES = dict(hearth=hearth, nose=nose_, moral=moral, title=title, sausage=sausages, proof=proof, factory=factory, xray=xray, forecast=forecast, scarce=scarce, school=school, needed=needed, behind=behind, wiener=wiener, build=build, rules=rules, you=you, keynes=keynes, supper=supper, ask=ask, credit=credit)

"""The puppet box: people with joints, and the things they need."""
from theatre import *
pi = math.pi; pol = lambda r, a: (r * math.cos(a), r * math.sin(a))
@still
def petals(b, x, y, r, n=6, k=.42, rot=0., mid=True):
    """A rosette of cut petals, the commonest ornament on leather puppets."""
    for i in range(n): b.push(x, y, rot + 2 * pi * i / n); b.hole(spline([(r * .28, 0, 0), (r * .66, -r * k * .5), (r, 0, 0), (r * .66, r * k * .5)])); b.pop()
    mid and b.hole(circ(x, y, r * .14))
def comma(b, x, y, r, rot=0.): b.push(x, y, rot); b.hole(spline([(-r, 0, 0), (-r * .2, -r * .42), (r * .8, -r * .1), (r * .25, r * .12)])); b.pop()
def row(b, x0, y0, x1, y1, n, r=3.4): b.dots([(lerp(x0, x1, i / max(n - 1, 1)), lerp(y0, y1, i / max(n - 1, 1))) for i in range(n)], r)
@still
def pin(b, x, y, r=5.5): b.ink(circ(x, y, r), w=2.4); b.dots([(x, y)], 1.8)
@still
def limb(b, x, y, L, w0, w1, c, deco=0, line=4.2):
    holes = {0: None, 1: lambda q: (row(q, -7, 14, -7, 52, 5, 2.4), comma(q, 3, 32, 9, 1.4)), 2: lambda q: row(q, 0, 10, 0, 40, 4, 2.4), 3: lambda q: row(q, -4, 18, -4, 66, 5, 2.6)}[deco]
    b.part(spline([(-w0, -w0 * .55), (0, -w0 * 1.05), (w0, -w0 * .55), (w1 * 1.05, L * .55), (w1, L), (0, L + w1 * .8), (-w1, L), (-w1 * 1.05, L * .55)]), c, line, holes)
@still
def hand(b, x, y, c='skin'): b.part(spline([(-9, -6), (9, -6), (13, 10), (17, 16), (10, 24), (2, 28), (-8, 22), (-11, 8)]), c, 3.8, lambda q: q.ink(spline([(6, 9), (0, 17)], False), w=2.2))
def arm(b, x, y, a1, a2, c, skin='skin', hold=None, k=1., tip=0.):
    """a1 and a2 turn the upper and the lower arm; 0 hangs down, pi/2 points forward."""
    b.push(x, y, -a1, k); limb(b, 0, 0, 62, 17, 13, c, 1); b.push(0, 62, -(a2 - a1)); limb(b, 0, 0, 50, 13.5, 10, c, 2); b.push(0, 58, tip); hold and hold(b); hand(b, 0, 0, skin); b.pop(); pin(b, 0, 0); b.pop(); pin(b, 0, 0); b.pop()
@still
def shoe(b, x, y, c): b.part(spline([(-13, -10, 0), (13, -10, 0), (15, 2), (40, 8), (44, 17, 0), (-15, 17, 0)]), c, 4)
def leg(b, x, y, a1, a2, c, boot='bark', toe=None):
    b.push(x, y, -a1); limb(b, 0, 0, 82, 23, 17, c, 3); b.push(0, 80, -(a2 - a1)); limb(b, 0, 0, 72, 16.5, 12, c); b.push(0, 74, (a2 if toe is None else toe)); shoe(b, 0, 0, boot); b.pop(); pin(b, 0, 0); b.pop(); b.pop()
HEAD = [(13, 10, 0), (17, -8), (31, -14), (43, -19), (42, -29), (38, -34, 0), (46, -39), (41, -46, 0), (60, -53), (56, -60), (38, -69), (40, -82), (31, -99), (2, -111), (-30, -98), (-41, -68), (-28, -32), (-19, 10, 0)]
@still
def head(b, x, y, skin='skin', hair='bark', do='short', hat=None, hc='red', beard=0, mus=0, brow=0., eye=1., mouth=0., look=0., glasses=False, old=False):
    if do == 'long': b.part(spline([(4, -112), (-34, -104), (-50, -64), (-46, -10), (-52, 36), (-20, 44), (-12, 0), (-8, -60)]), hair, 4, lambda q: [q.hole(spline([(-38 + 9 * i, -70), (-42 + 9 * i, -20), (-44 + 10 * i, 26)], False), w=2.2) for i in range(3)])
    if do == 'bun': b.part(circ(-50, -76, 21), hair, 4, lambda q: q.hole(circ(-50, -76, 11), w=2.2))
    H = [tuple(v) for v in HEAD]
    if mouth > 0: H[3] = (43, -19 + 7 * mouth); H[4] = (41, -28 + 5 * mouth); H[5] = (31, -33 + 2 * mouth, 0)
    def face(q):
        q.push(22 + look, -71, .04, 1, max(eye, .08)); q.hole(spline([(-14, 1, 0), (0, -10), (15, -1, 0), (0, 7)])); q.pop(); eye > .3 and q.ink(circ(26 + look, -72, 2.7), w=5.5); q.ink(spline([(8 + look, -72 - 11 * eye, 0), (20 + look, -72 - 13 * eye), (37, -72 - 6 * eye, 0)], False), w=3.)
        q.ink(spline([(6, -88 + 3 * brow), (20, -93 - 1 * brow), (38, -85 + 8 * brow)], False), w=5.); q.hole(circ(12, -44, 7), w=2.4); q.dots([(12, -44)], 2.4); q.ink(spline([(-12, -60), (-20, -52), (-13, -42), (-7, -50)], True), w=2.6)
        if old: q.ink(spline([(34, -60), (31, -48)], False), w=2.); q.ink(spline([(5, -62), (0, -58), (-2, -53)], False), w=1.8)
    b.part(spline(H), skin, 4.2, face)
    if do in ('short', 'bun', 'long'): b.part(spline([(34, -96, 0), (20, -86), (4, -90), (-4, -74), (-12, -62, 0), (-22, -56), (-30, -34, 0), (-44, -66), (-34, -101), (2, -117), (28, -108)]), hair, 4, lambda q: [q.hole(spline([(-30 + 12 * i, -88 - 4 * i), (-18 + 12 * i, -99 - 3 * i), (-4 + 12 * i, -102 - 1 * i)], False), w=2.) for i in range(2)])
    if do == 'curly': [b.part(circ(x, y, r), hair, 3.5) for x, y, r in ((20, -104, 15), (-4, -112, 18), (-30, -98, 18), (-42, -72, 16), (-36, -48, 13))]
    if do == 'bald': b.part(spline([(-12, -66, 0), (-28, -72), (-42, -66), (-32, -36), (-20, -40)]), hair, 3.5)
    if beard: b.part(spline([(-14, -54, 0), (-6, -38), (12, -32), (30, -38), (44, -30), (48, -10), (34, 10 + 22 * beard), (8, 8 + 12 * beard), (-12, -16)]), hair, 4, lambda q: [q.hole(spline([(2 + 11 * i, -22), (6 + 11 * i, 0), (12 + 9 * i, 8 + 8 * beard)], False), w=2.2) for i in range(3)])
    if mus: b.part(spline([(48, -42, 0), (30, -46), (8, -34, 0), (22, -30), (42, -35)]), hair, 3.2)
    if glasses: b.ink(circ(26, -71, 14), w=3.6); b.ink(poly([(12, -72), (-16, -66)], False), w=3.)
    if hat == 'cap': b.part(spline([(40, -92, 0), (34, -112), (6, -134), (-34, -124), (-62, -96), (-72, -66), (-58, -62), (-42, -82), (-10, -92)]), hc, 4.4, lambda q: (petals(q, -4, -111, 13), row(q, -32, -88, 30, -97, 7, 2.6))); b.part(circ(-66, -62, 10), 'straw', 3.5)
    if hat == 'scarf': b.part(spline([(34, -99, 0), (20, -122), (-16, -128), (-48, -104), (-52, -66), (-38, -30), (-24, -10), (-12, -16), (-18, -52), (-2, -88)]), hc, 4.4, lambda q: (petals(q, -24, -96, 14), petals(q, -34, -62, 10, 5), row(q, 26, -99, -8, -88, 5, 2.6), row(q, -8, -80, -19, -28, 6, 2.6))); b.part(spline([(-22, -14, 0), (-46, -2), (-58, 18, 0), (-34, 12), (-26, 26, 0), (-16, 2)]), hc, 4)
    if hat == 'crown': b.part(poly([(36, -98), (44, -140), (22, -118), (2, -150), (-18, -118), (-42, -138), (-38, -98)]), 'straw', 4.2, lambda q: (petals(q, 0, -114, 10, 4), q.dots([(24, -108), (-24, -108)], 4)))
    if hat == 'top': b.part(poly([(48, -95), (30, -98), (32, -160), (-32, -160), (-34, -98), (-54, -92), (-54, -84), (48, -87)]), 'dark', 4, lambda q: q.hole(rect(-31, -112, 61, 7)))
    if hat == 'flat': b.part(spline([(56, -88, 0), (34, -100), (22, -120), (-14, -126), (-46, -108), (-44, -86, 0), (20, -94)]), hc, 4, lambda q: row(q, -34, -96, 20, -102, 6, 2.4))
    if hat == 'straw': b.part(spline([(78, -84, 0), (32, -100), (20, -132), (-22, -132), (-34, -98), (-78, -78, 0), (0, -88)]), 'straw', 4, lambda q: (row(q, -30, -102, 28, -104, 7, 2.6), row(q, -56, -86, 58, -89, 9, 2.2)))
    if hat == 'helm': b.part(spline([(44, -84, 0), (34, -114), (0, -134), (-36, -114), (-46, -70, 0), (-34, -76), (0, -90)]), 'grey', 4, lambda q: row(q, -30, -90, 30, -94, 7, 2.6)); b.part(spline([(0, -132, 0), (-22, -160), (-58, -146), (-66, -110, 0), (-44, -126), (-20, -128)]), 'red', 3.6)
    if hat == 'grad': b.part(poly([(-46, -96), (36, -100), (30, -118), (-36, -114)]), 'dark', 4); b.part(poly([(-62, -118), (0, -138), (64, -122), (0, -104)]), 'dark', 4, lambda q: q.dots([(0, -121)], 4)); b.ink(spline([(0, -121), (-44, -112), (-50, -78)], False), w=3)
    if hat == 'nurse': b.part(spline([(34, -98, 0), (38, -124), (-2, -134), (-40, -118), (-40, -88, 0), (0, -98)]), 'cream', 4, lambda q: (q.hole(rect(-6, -122, 6, 20)), q.hole(rect(-13, -115, 20, 6))))
@still
def trunk(b, x, y, top, low, pat, dress, sit, s):
    sh = -118
    def deco(q):
        if pat == 0: petals(q, 2, -78, 20, 6); row(q, -26, -14, 28, -14, 7, 2.8); q.hole(spline([(-30, -110), (0, -97), (30, -110)], False), w=2.6)
        if pat == 1: [comma(q, -14 + 26 * (i % 2), -96 + 24 * i, 11, .5 + 2.6 * (i % 2)) for i in range(4)]; row(q, -28, -8, 30, -8, 6, 2.8)
        if pat == 2: [q.hole(poly([(-40, -98 + 20 * i), (40, -98 + 20 * i)], False), w=3) for i in range(5)]
        if pat == 3: [q.dots([(-22 + 15 * j + 7 * (i % 2), -100 + 18 * i) for j in range(4)], 3.2) for i in range(6)]
        if pat == 4: q.hole(poly([(0, -116), (0, 0)], False), w=3); q.dots([(10, -92 + 24 * i) for i in range(4)], 3.4)
    if dress:
        if sit: b.part(spline([(-30, -30, 0), (30, -26), (92, 4), (108, 60), (112, 92, 0), (40, 94), (-24, 60), (-40, 10)]), low, 4.4, lambda q: (petals(q, 52, 34, 22, 8), row(q, 44, 84, 104, 82, 7, 3)))
        else: b.part(spline([(-26, -30, 0), (28, -30, 0), (44, 40), (62 + s, 150, 0), (10, 158), (-60 + s, 150, 0), (-42, 40)]), low, 4.4, lambda q: (petals(q, 0, 74, 30, 8), petals(q, -26, 122, 11, 5), petals(q, 30, 122, 11, 5), [comma(q, -18 + 34 * i, 20, 11, 1.3 + .4 * i) for i in range(2)], row(q, -52 + s, 142, 54 + s, 142, 13, 3)))
    b.part(spline([(-24, sh + 4), (0, sh - 8), (25, sh + 4), (34, sh + 34), (30, -34), (33, 6, 0), (0, 11), (-32, 6, 0), (-28, -34), (-33, sh + 34)]), top, 4.4, deco)
def person(b, x, y, k=1., face=1, top='red', low='indigo', pose='stand', seat=0., arms=((.15, .4), (-.1, .25)), walk=None, dress=False, lean=0., hd=0., hold=None, hold2=None, skin='skin', boot='bark', rods=True, pat=0, bob=0., **h):
    """arms: the near and the far arm. walk: phase of a step. pose: stand, sit, kneel, bed."""
    b.push(x, y, 0, k * face, k); hip = -166 + bob; la = ((.0, .0), (.0, .0))
    if walk is not None: s = math.sin(walk); c = math.cos(walk); hip += 5 * abs(s) - 3; la = ((.42 * s, .42 * s - .34 * max(c, 0)), (-.42 * s, -.42 * s - .34 * max(-c, 0)))
    if seat: S_ = ((1.42, .06), (1.50, -.10)); la = tuple(tuple(lerp(m, n, seat) for m, n in zip(v, w)) for v, w in zip(la, S_)); hip = lerp(hip, -92, seat)
    if pose == 'sit': la = ((1.42, .06), (1.50, -.10)); hip = -92 + bob
    if pose == 'kneel': la = ((1.25, .02), (.10, -1.35)); hip = -118 + bob
    rods and (b.rod(-2, hip - 60, -34 * face * 0 - 14, 420, 5), 0)
    b.push(0, hip, lean); sh = -118
    arm(b, -4, sh + 8, arms[1][0], arms[1][1], top, skin, hold2); b.pop(); b.push(0, hip)
    if not dress or walk is not None or pose == 'sit': [leg(b, dx, 0, *a, low if not dress else 'cream', boot) for dx, a in zip((-7, 7), la[::-1])]
    b.pop(); b.push(0, hip, lean)
    trunk(b, 0, 0, top, low, pat, dress, pose == 'sit', 0 if walk is None else round(8 * math.sin(walk))); b.push(3, sh - 2, hd - lean * .6); head(b, 0, 0, skin, **{q: round(v * 12) / 12 if isinstance(v, float) else v for q, v in h.items()}); b.pop(); arm(b, 2, sh + 12, arms[0][0], arms[0][1], top, skin, hold); b.pop(); b.pop()
def mini(b, x, y, k=1., c='dark', arms=0., walk=None, hat=0, face=1, extra=None):
    """A little one-piece figure for crowds."""
    b.push(x, y, 0, k * face, k); s = .5 * math.sin(walk) if walk is not None else .12
    q = skia.Path(); [q.addPath(poly([(-7, -50), (7, -50), (7 + 46 * d, 0), (-5 + 46 * d, 0)])) for d in (s, -s)]; q = skia.Simplify(q) or q
    b.part(q, c, 2.4); b.part(spline([(-14, -92), (0, -99), (14, -92), (17, -46, 0), (-17, -46, 0)]), c, 2.4, lambda g: (g.dots([(0, -80), (0, -68), (0, -56)], 2.2)))
    for d in (-1, 1): b.push(12 * d, -90, -d * arms); b.part(rect(-4, 0, 8, 42, 4), c, 2.2); b.pop()
    b.part(circ(1, -112, 13.5), 'skin' if c != 'dark' else 'dark', 2.6, lambda g: g.dots([(6, -114)], 2.2)); hat and b.part({1: spline([(24, -118, 0), (8, -122), (0, -136), (-14, -122), (-22, -116, 0)]), 2: poly([(-12, -121), (13, -121), (16, -138), (6, -128), (1, -140), (-5, -128), (-14, -138)]), 3: poly([(-14, -121), (15, -121), (10, -142), (-9, -142)])}[hat], 'straw' if hat < 3 else 'red', 2.4); extra and extra(b); b.pop()
# ---------------------------------------------------------------- things
@still
def sausage(b, x, y, L=150, r=22, rot=0., bend=0., k=1., links=True, c='sausage'):
    b.push(x, y, rot, k); n = 9; P = [(-L / 2 + L * i / (n - 1), bend * (1 - (2 * i / (n - 1) - 1) ** 2)) for i in range(n)]; up = [(px, py - r) for px, py in P]; dn = [(px, py + r) for px, py in P][::-1]
    if links: [b.ink(spline([(d * (L / 2 + r * .6), 0), (d * (L / 2 + r * 1.3), -7), (d * (L / 2 + r * 1.9), 5)], False), w=4.5, c='bark') for d in (-1, 1)]
    b.part(spline([(-L / 2 - r * .9, 0)] + up + [(L / 2 + r * .9, 0)] + dn), c, 4.2, lambda q: (q.hole(spline([(px, py - r * .52) for px, py in P[1:-3]], False), w=max(2.2, r * .16)), [q.ink(spline([(px - 4, py + r * .1), (px + 5, py + r * .75)], False), w=3, c='crimson') for px, py in P[2:-1:2]])); b.pop()
@still
def lamp(b, x, y, k=1., c='amber', lit=0., rot=0.):
    """The lamp: spout to the right, handle to the left. The spout's mouth is at (150, -118) in its own units."""
    b.push(x, y, rot, k); b.ink(spline([(-86, -100), (-150, -128), (-168, -78), (-128, -40), (-70, -44)], False), w=17, c='brown'); b.hole(spline([(-86, -100), (-150, -128), (-168, -78), (-128, -40), (-70, -44)], False), w=3)
    b.part(spline([(-96, -78), (-74, -112), (0, -122), (62, -112), (104, -104), (150, -134, 0), (158, -112, 0), (118, -72), (74, -34), (28, -16), (-30, -16), (-76, -40)]), c, 5.4, lambda q: (petals(q, -6, -68, 36, 10, .34), petals(q, -62, -76, 14, 6), petals(q, 52, -76, 16, 6), row(q, 88, -88, 136, -112, 5, 3.4), row(q, -58, -100, 56, -104, 11, 2.8), [comma(q, -30 + 56 * i, -30, 13, pi * i) for i in range(2)]))
    b.part(spline([(-30, -14, 0), (28, -14, 0), (22, -4), (52, 8, 0), (-54, 8, 0), (-24, -4)]), c, 4.6, lambda q: row(q, -36, 2, 36, 2, 7, 2.6)); b.part(spline([(-46, -116, 0), (-30, -140), (0, -148), (30, -140), (44, -117, 0)]), 'red', 4.6, lambda q: (row(q, -30, -124, 28, -125, 6, 3), [comma(q, -10 + 20 * i, -136, 8, .3) for i in range(2)])); b.part(circ(0, -160, 11), 'straw', 4)
    b.pop()
def flame(b, x, y, r, t, c='orange', seed=0.):
    f = lambda k: r * (1 + .10 * osc(t, 3.1, k + seed) + .07 * osc(t, 5.3, k * 2 + seed)); w = 6 * osc(t, 1.9, seed)
    b.part(spline([(0, 0), (-r * .62, -f(1) * .30), (-r * .42, -f(2) * .95), (w, -f(3) * 1.9, 0), (r * .36, -f(4) * .95), (r * .60, -f(5) * .30)]), c, 0); b.push(0, 0); b.part(spline([(0, -r * .1), (-r * .30, -f(2) * .36), (w * .6, -f(6) * 1.15, 0), (r * .28, -f(3) * .36)]), 'straw', 0); b.pop()
def fire(b, x, y, k, t):
    b.push(x, y, 0, k); [(b.push(dx, 0), flame(b, 0, 0, r, t * .9 + dx, c, dx), b.pop()) for dx, r, c in ((-46, 34, 'red'), (44, 36, 'red'), (-20, 50, 'orange'), (22, 46, 'orange'), (0, 62, 'amber'))]
    for i, a in enumerate((-.16, .14)): b.push(0, 6 + 5 * i, a); b.part(rect(-78, -10, 156, 21, 9), 'bark', 4, lambda q: [q.hole(circ(d * 70, 0, 5), w=2) for d in (-1, 1)]); b.pop()
    b.pop()
@still
def chair(b, x, y, k=1., c='wood', f=1): b.push(x, y, 0, k * f, k); b.part(poly([(-52, -230), (-36, -230), (-34, 0), (-50, 0)]), c, 4); b.part(rect(-52, -96, 112, 16, 5), c, 4); b.part(poly([(44, -82), (58, -82), (60, 0), (46, 0)]), c, 4); [b.part(rect(-50, -216 + 42 * i, 13, 26, 4), c, 3) for i in range(0)]; b.pop()
@still
def table(b, x, y, w=260, h=130, c='wood', holes=True): b.part(rect(x - w / 2, y - h, w, 17, 6), c, 4.4, lambda q: row(q, x - w / 2 + 18, y - h + 8, x + w / 2 - 18, y - h + 8, int(w / 22), 2.6)); [b.part(poly([(x + d * w * .40 - 9, y - h + 17), (x + d * w * .40 + 9, y - h + 17), (x + d * w * .44 + 6, y), (x + d * w * .44 - 6, y)]), c, 4) for d in (-1, 1)]
@still
def cup(b, x, y, k=1., c='green'): b.push(x, y, 0, k); b.part(spline([(-17, -52, 0), (17, -52, 0), (13, -26), (4, -18, 0), (4, -5, 0), (15, 0, 0), (-15, 0, 0), (-4, -5, 0), (-4, -18, 0), (-13, -26)]), c, 3.4, lambda q: q.hole(rect(-11, -47, 22, 5))); b.pop()
@still
def star(b, x, y, r, c='straw', on=1., n=8, rot=0., line=4.):
    P = [(x + rr * math.cos(rot + pi * i / n - pi / 2), y + rr * math.sin(rot + pi * i / n - pi / 2)) for i in range(2 * n) for rr in ((r if i % 2 == 0 else r * .52),)]
    if on > .5: b.part(poly(P), c, line, lambda q: petals(q, x, y, r * .5, n))
    else: b.part(poly(P), 'dark', line)
@still
def moon(b, x, y, r): b.part(spline([(x + r * .5, y - r * .86, 0), (x - r * .55, y - r * .72), (x - r, y), (x - r * .55, y + r * .72), (x + r * .5, y + r * .86, 0), (x - r * .1, y + r * .5), (x - r * .32, y), (x - r * .1, y - r * .5)]), 'cream', 4.4, lambda q: [q.dots([(x - r * .66, y + r * .22 * i)], 4) for i in (-1, 0, 1)])
@still
def cloud(b, x, y, k=1., c='blue', a=1.):
    b.push(x, y, 0, k); q = skia.Path(); [q.addPath(circ(cx, cy, r)) for cx, cy, r in ((-130, 0, 50), (-66, -30, 66), (20, -44, 78), (98, -14, 62), (150, 10, 42), (0, 10, 60))]; q.addPath(rect(-170, 4, 350, 48, 24)); q = skia.Simplify(q) or q
    def h(g):
        for cx, cy, r in ((-128, 8, 26), (-62, -24, 36), (26, -38, 42), (102, -6, 32)): sp = [(cx + r * (1 - i / 12) * math.cos(i * .62 + 2.6), cy + r * (1 - i / 12) * math.sin(i * .62 + 2.6)) for i in range(11)]; g.hole(spline(sp, False), w=5)
        row(g, -150, 38, 158, 38, 15, 3.2)
    b.part(q, c, 5, h, a=a); b.pop()
@still
def tree(b, x, y, k=1., c='green'):
    b.push(x, y, 0, k); b.part(spline([(-26, 0, 0), (-14, -80), (-20, -190, 0), (14, -190, 0), (12, -80), (30, 0, 0)]), 'wood', 4.6, lambda q: [q.hole(spline([(-4 + 8 * i, -30), (-6 + 8 * i, -90), (-4 + 6 * i, -150)], False), w=2.6) for i in range(2)]); q = skia.Path(); [q.addPath(circ(cx, cy, r)) for cx, cy, r in ((-86, -230, 64), (0, -300, 92), (84, -232, 68), (0, -210, 70), (-50, -330, 54), (56, -336, 52))]; q = skia.Simplify(q) or q
    b.part(q, c, 5, lambda g: ([petals(g, cx, cy, r, 7) for cx, cy, r in ((-80, -232, 34), (0, -300, 44), (82, -236, 34), (-46, -344, 24), (56, -346, 24), (0, -212, 24))], [comma(g, cx, cy, 13, a) for cx, cy, a in ((-40, -270, .4), (46, -268, 2.4), (-118, -200, 1.), (118, -200, 2.), (4, -372, .2))])); b.pop()
@still
def ladder(b, x, y, h, w=74, n=7, c='wood', skip=(), rot=0., k=1.):
    b.push(x, y, rot, k)
    for i in range(n):
        if i not in skip: b.part(rect(-w / 2, -(i + .7) * h / n - 7, w, 14, 5), c, 3.8)
    [b.part(rect(d * w / 2 - 8, -h, 16, h, 6), c, 4.2, lambda q: row(q, d * w / 2, -h + 14, d * w / 2, -14, int(h / 34), 2.4)) for d in (-1, 1)]; b.pop()
@still
def paper(b, x, y, w, h, n=7, rot=0., c='cream', k=1.):
    b.push(x, y, rot, k); b.part(rect(-w / 2, -h / 2, w, h, 4), c, 3.8, lambda q: [q.ink(poly([(-w * .36, -h * .36 + i * h * .72 / max(n - 1, 1)), (w * (.36 - .22 * rnd(i, n)), -h * .36 + i * h * .72 / max(n - 1, 1))], False), w=max(2.2, h * .022), c='brown') for i in range(n)]); b.pop()
def tick(b, x, y, r, c='green', w=9): b.ink(poly([(x - r, y), (x - r * .25, y + r * .72), (x + r, y - r * .8)], False), w=w, c=c)
def cross(b, x, y, r, c='red', w=9): b.ink(poly([(x - r, y - r), (x + r, y + r)], False), poly([(x + r, y - r), (x - r, y + r)], False), w=w, c=c)
def banner(b, x, y, f, en, zh): b.push(x, y, 0, f, 1); b.text(en, 0, -5, 33 if len(en) < 9 else 28, f='lab'); b.text(zh, 0, 26, 28, f='zh'); b.pop()
def tortoise(b, x, y, k=1., t=0., go=1., f=1, flag=None):
    b.push(x, y, 0, k * f, k); s = [.35 * math.sin(t * 4 + p) * go for p in (0, pi, pi, 0)]
    for dx, a in zip((-62, -40, 42, 62), s): b.push(dx, -34, a); b.part(rect(-12, 0, 24, 36, 9), 'leaf', 3.6); b.pop()
    b.push(78, -46, -.06 + .05 * osc(t, .4)); b.part(spline([(-14, 12), (0, -12), (26, -34), (50, -36), (62, -22), (52, -8), (30, -4), (16, 16)]), 'leaf', 4, lambda q: (q.hole(circ(45, -25, 5)), q.ink(circ(46, -25, 1.8), w=3))); b.pop(); b.part(poly([(-96, -36), (-122, -24), (-92, -24)]), 'leaf', 3.4)
    b.part(spline([(-104, -30, 0), (-84, -84), (0, -124), (80, -84), (98, -30, 0)]), 'wood', 5, lambda q: ([petals(q, cx, cy, r, 6) for cx, cy, r in ((0, -78, 30), (-52, -62, 22), (50, -62, 22))], row(q, -88, -37, 82, -37, 12, 2.8)))
    if flag: b.rod(-20, -112, -20, -262, 7, .9); b.part(spline([(-18, -262, 0), (50, -270 + 5 * osc(t, .7)), (158, -262, 0), (158, -180, 0), (50, -188 + 5 * osc(t, .7)), (-18, -180, 0)]), 'cream', 3.8); banner(b, 66, -214, f, *flag)
    b.pop()
def hare(b, x, y, k=1., t=0., f=1, flag=None, run=None):
    b.push(x, y, 0, k * f, k); r = 0 if run is None else math.sin(run)
    b.part(circ(-70, -62, 15), 'cream', 3.4); b.push(-40, -44, .5 * r); b.part(spline([(-20, -20), (18, -22), (28, 14), (54, 38), (10, 44), (-22, 20)]), 'amber', 4); b.pop(); b.part(spline([(-66, -70), (-20, -106), (34, -92), (58, -60), (30, -30), (-40, -28)]), 'amber', 4.6, lambda q: (petals(q, -10, -64, 24, 7), row(q, -44, -40, 26, -40, 6, 2.6))); b.push(42, -62, -.6 * r); b.part(rect(-9, 0, 18, 62, 8), 'amber', 3.6); b.pop(); b.push(52, -84, .04 * osc(t, .9))
    for a in (-.34, -.10): b.push(2, -36, a + .05 * osc(t, 1.3, a * 9)); b.part(spline([(-8, 0), (-13, -46), (0, -84, 0), (12, -46), (8, 0)]), 'amber', 3.8, lambda q: q.hole(spline([(0, -14), (-2, -62)], False), w=4)); b.pop()
    b.part(spline([(-22, 6), (-20, -32), (8, -46), (36, -28), (46, -10), (32, 4), (4, 12)]), 'amber', 4.2, lambda q: (q.hole(circ(12, -22, 6.5)), q.ink(circ(14, -22, 2), w=4))); b.pop()
    if flag: b.rod(-30, -90, -30, -274, 7, .9); b.part(spline([(-28, -274, 0), (40, -282 + 5 * osc(t, .8)), (128, -274, 0), (128, -192, 0), (40, -200 + 5 * osc(t, .8)), (-28, -192, 0)]), 'cream', 3.8); banner(b, 50, -226, f, *flag)
    b.pop()
@still
def crown(b, x, y, k=1., rot=0.): b.push(x, y, rot, k); b.part(poly([(-46, 0), (-54, -52), (-26, -28), (0, -66), (26, -28), (54, -52), (46, 0)]), 'straw', 4.4, lambda q: (petals(q, 0, -22, 13, 5), q.dots([(-28, -14), (28, -14)], 5))); b.pop()
def gear(b, x, y, r, rot, n=12, c='amber'):
    P = [(rr * math.cos(rot + 2 * pi * (i + d) / n), rr * math.sin(rot + 2 * pi * (i + d) / n)) for i in range(n) for d, rr in ((-.28, r * .84), (-.17, r), (.17, r), (.28, r * .84))]; b.push(x, y); b.part(poly(P), c, 4.2, lambda q: (petals(q, 0, 0, r * .66, 6, .5, rot), q.hole(circ(0, 0, r * .1)))); b.pop()
def bubble(b, x, y, w, h, tx, ty, c='cream'): b.part(poly([(x - 14, y + h * .4), (tx, ty), (x + 22, y + h * .36)]), c, 4); b.part(rect(x - w / 2, y - h / 2, w, h, min(w, h) * .32), c, 4.4)
def sign(b, x, y, w, h, c='cream', r=10, line=4.6, holes=None): b.part(rect(x - w / 2, y - h / 2, w, h, r), c, line, holes)
def heads(p, a=1., n=13, up=0., look=None):
    """The audience: dark heads in front of the stage."""
    b = p.front; t = p.t
    for i in range(n):
        x = 70 + (W - 140) * i / (n - 1) + 26 * (rnd(i, 3) - .5); y = 1086 - 42 * rnd(i, 4) + up + 4 * osc(t, .13 + .1 * rnd(i, 5), i); r = 47 + 13 * rnd(i, 6); q = skia.Path(); q.addPath(circ(x, y - 54, r * .84, r)); q.addPath(spline([(x - r * 1.9, y + 80, 0), (x - r * 1.5, y + 18), (x - r * .4, y - 12), (x + r * .4, y - 12), (x + r * 1.5, y + 18), (x + r * 1.9, y + 80, 0)])); j = int(rnd(i, 7) * 5)
        if j == 1: q.addPath(circ(x, y - 54 - r * .96, r * .42))
        if j == 2: q.addPath(poly([(x - r * 1.3, y - 54 - r * .5), (x + r * 1.3, y - 54 - r * .5), (x + r * .7, y - 54 - r * .72), (x + r * .6, y - 54 - r * 1.35), (x - r * .6, y - 54 - r * 1.35), (x - r * .7, y - 54 - r * .72)]))
        if j == 3: [q.addPath(circ(x + d * r * .8, y - 54 - r * .7, r * .34)) for d in (-1, 1)]
        q = skia.Simplify(q) or q; b.c.drawPath(q, skia.Paint(AntiAlias=True, Color=COL('120804', a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.2)))

"""Everybody and everything, drawn once in plain colours. The engraving comes later, in card.glsl. Feet stand on y = 0."""
from stage import *
RED, BLUE, GOLD, GREEN, SKIN, WOOD, CREAM, PINK = 'b8322a', '3b5a86', 'd9a63c', '5f7d4a', 'f0cda6', '9a6a3c', 'efe3c6', 'e3a39a'
def wires(P, xs, y): [P.line([(x, -900), (x, y)], '2a2018', 2.2) for x in xs]
def eyes(P, x, y, d, r=7., look=0., lid=0., brow=0., lash=False):
    for sx in (-1, 1):
        ex = x + sx * d; P.fill(oval(ex, y, r * 1.35, r), 'fbf3df'); P.line(oval(ex, y, r * 1.35, r), None, 2); P.fill(oval(ex + look * r * .7, y + .5, r * .62), '19100c')
        if lid > 0: P.clip(oval(ex, y, r * 1.35, r)); P.fill(box(ex - 2 * r, y - 2 * r, 4 * r, r + 2 * r * lid), 'c98f77'); P.pop(); P.line([(ex - r * 1.35, y - r + 2 * r * lid), (ex + r * 1.35, y - r + 2 * r * lid)], None, 2.6)
        lash and [P.line([(ex + sx * r * q, y - r * .7), (ex + sx * r * (q + .5), y - r * 1.5)], None, 2) for q in (.5, .9, 1.25)]
        P.line([(ex - r * 1.6, y - r * 2.1 - sx * brow * r), (ex, y - r * 2.9), (ex + r * 1.6, y - r * 2.1 + sx * brow * r)], '3a2418', 5)
def hand(P, x, y, a=0., k=1., col=SKIN):
    P.push(x, y, k, a); P.form(S([(-4, -13), (24, -15), (40, -6), (40, 8), (22, 16), (-4, 13)]), col, 6, 2.8); [P.line([(36, q), (56 - abs(q) * .4, q * 1.4)], None, 9) or P.line([(36, q), (56 - abs(q) * .4, q * 1.4)], col, 5) for q in (-8, 0, 8)]; P.line([(10, -13), (22, -27)], None, 9); P.line([(10, -13), (22, -27)], col, 5); P.pop()
def arm(P, x, y, a, b, col, l=92, w=30, end=True):
    """Shoulder at (x, y); a, b are the directions of the two halves."""
    e = (x + l * math.cos(a), y + l * math.sin(a)); h_ = (e[0] + l * .9 * math.cos(b), e[1] + l * .9 * math.sin(b)); P.line([(x, y), e], None, w + 7); P.line([e, h_], None, w + 3); P.line([(x, y), e], col, w); P.line([e, h_], col, w - 4); P.fill(oval(x, y, 5), GOLD); P.line(oval(x, y, 5), None, 2); end and hand(P, *h_, b, .95); return h_
HATS = ('crown', 'plume', 'hood', 'scarf', None)
def hat(P, kind, x=0, y=0, k=1., r=0.):
    P.push(x, y, k, r)
    if kind == 'crown': P.form(Z([(-46, 0), (-54, -56), (-28, -26), (0, -72), (28, -26), (54, -56), (46, 0)]), GOLD, 9); [P.form(oval(a, b, 7), RED, 3, 2.4) for a, b in ((-54, -58), (0, -75), (54, -58))]; P.line([(-44, -12), (0, -6), (44, -12)], None, 2.6)
    if kind == 'plume':
        for i, (a, c) in enumerate(((-.2, 'd46a4e'), (.25, 'efe3c6'), (.7, RED))): p = [(20 + 150 * v * math.cos(-.95 + a * .9 - v * 1.1), -44 + 150 * v * math.sin(-.95 + a * .9 - v * 1.1)) for v in np.linspace(0, 1, 9)]; P.line(p, None, 40); P.line(p, c, 33); P.line(p, '3a2418', 3); [P.line([q, (q[0] - 14, q[1] + 12)], '3a2418', 2) for q in p[1:]]
        P.form(S([(-128, 4), (-60, -20), (60, -20), (128, 4), (60, 20), (-60, 20)]), '5b2a4a', 14); P.form(S([(-54, -6), (-48, -74), (0, -88), (48, -74), (54, -6), (0, 6)]), '6b3258', 16); P.line([(-53, -20), (0, -10), (53, -20)], GOLD, 13); P.form(box(-14, -30, 28, 28, 3), GOLD, 5, 3)
    if kind == 'hood': P.form(S([(-60, 66), (-66, -10), (-30, -70), (24, -150), (30, -72), (66, -10), (60, 66), (40, 10), (0, -26), (-40, 10)]), '4a5a48', 20)
    if kind == 'scarf': P.form(S([(-58, 74), (-62, -6), (-30, -50), (30, -50), (62, -6), (58, 74), (36, 8), (0, -14), (-36, 8)]), 'b06a4a', 16); P.form(S([(-10, 74), (-34, 104), (0, 92), (34, 104), (10, 74)]), 'b06a4a', 6, 3)
    P.pop()
def diva(P, kind='crown', a1=2.2, b1=1.2, a2=.9, b2=-.6, look=0., lid=.35, brow=.5, say=0., t=0., gown='7a2436', tilt=0.):
    """The actress. She has played them all."""
    P.push(0, 0, 1, tilt); P.form(S([(-46, -330), (-120, -180), (-176, -10), (0, 6), (176, -10), (120, -180), (46, -330)], k=.7), gown, 40); [P.line([(q * 26, -300), (q * 58, -160), (q * 74, -14)], '19100c', 3) for q in (-2, -1, 0, 1, 2)]; P.form(S([(-184, -24), (0, -8), (184, -24), (178, 4), (0, 18), (-178, 4)]), GOLD, 8, 3.4); arm(P, -52, -424, a1, b1, mixc(gown, 'ffffff', .10)); P.form(S([(-58, -444), (-64, -390), (-40, -322), (40, -322), (64, -390), (58, -444), (0, -456)]), gown, 22); P.form(S([(-40, -448), (0, -404), (40, -448), (22, -470), (-22, -470)]), SKIN, 8, 3); [P.form(oval(-36 + 12 * i, -444 + 20 * math.sin(math.pi * i / 6), 6), 'f6efdc', 3, 2) for i in range(7)]; P.line([(0, -396), (0, -330)], GOLD, 5); arm(P, 52, -424, a2, b2, mixc(gown, 'ffffff', .14))
    P.push(0, -520, 1, .03 * math.sin(t * 9) * say); P.form(S([(-16, 40), (-16, 78), (16, 78), (16, 40)]), SKIN, 6, 3); P.form(S([(-62, 20), (-74, -30), (-44, -78), (0, -88), (44, -78), (74, -30), (62, 20), (40, 34), (0, 0), (-40, 34)]), '3a2a30', 14); P.form(S([(-45, -30), (-46, 18), (-24, 52), (0, 60), (24, 52), (46, 18), (45, -30), (24, -60), (-24, -60)]), SKIN, 17); eyes(P, 0, -8, 21, 8.5, look, lid, -brow * .8, True); P.line([(2, -4), (9, 14), (-1, 18)], '3a2418', 3); [P.fill(oval(sx * 28, 20, 9, 7), 'e08a78', .75) for sx in (-1, 1)]; P.fill(oval(24, 31, 2.8), '19100c'); P.fill(S([(-15, 34), (-6, 29), (0, 31), (6, 29), (15, 34), (0, 37 + 13 * say)]), RED); say > .2 and P.fill(oval(0, 35 + 4 * say, 8, 5 * say), '3a0f10'); kind and hat(P, kind, 0, -58 if kind in ('crown', 'plume') else -10); P.pop(); P.pop()
def strike(P, k, w=190, y0=-560, y1=-40, col='c81e1e'):
    """The red pen has been here: one stroke, and one across."""
    def stroke(a, b, q, seed): R = np.random.default_rng(seed); p = [(lerp(a[0], b[0], v) + R.normal(0, 3), lerp(a[1], b[1], v) + R.normal(0, 3)) for v in np.linspace(0, q, 9)]; P.line(p, col, 15); P.line(p, 'f0584a', 4, .7)
    k > 0 and stroke((-w, y0), (w, y1), min(k * 2, 1), 1); k > .5 and stroke((w, y0 + 20), (-w, y1 - 20), k * 2 - 1, 2)
def girl(P, crown=False, look=0., say=0., a1=2.0, b1=1.6, a2=1.1, b2=1.5, t=0., gown=BLUE, big=0., hair=GOLD, lid=.05, braid=None):
    """Rapunzel, the king's daughter, and later Dortchen Wild."""
    w = 1 + .35 * big; P.form(S([(-34 * w, -230), (-80 * w, -120), (-108 * w, -8), (0, 6), (108 * w, -8), (80 * w, -120), (34 * w, -230)], k=.7), gown, 28); arm(P, -40, -296, a1, b1, mixc(gown, 'ffffff', .12), 70, 24); P.form(S([(-42, -312), (-48 * w, -262), (-32 * w, -222), (32 * w, -222), (48 * w, -262), (42, -312), (0, -320)]), gown, 15); [P.line([(-13, -292 + 17 * i), (13, -284 + 17 * i)], CREAM, 3) or P.line([(13, -292 + 17 * i), (-13, -284 + 17 * i)], CREAM, 3) for i in range(4)]; arm(P, 40, -296, a2, b2, mixc(gown, 'ffffff', .16), 70, 24)
    P.push(0, -372, 1, .04 * math.sin(t * 10) * say); P.form(S([(-54, 60), (-62, 0), (-40, -50), (0, -62), (40, -50), (62, 0), (54, 60), (34, 30), (0, 8), (-34, 30)]), hair, 13); P.form(S([(-12, 34), (-12, 62), (12, 62), (12, 34)]), SKIN, 5, 3); P.form(S([(-37, -22), (-36, 16), (-14, 42), (0, 46), (14, 42), (36, 16), (37, -22), (18, -44), (-18, -44)]), SKIN, 13); eyes(P, 0, 0, 16, 7.5, look, lid, .28, True); [P.fill(oval(sx * 22, 19, 8, 6), 'e8907c', .8) for sx in (-1, 1)]; P.line([(0, 4), (4, 14)], '3a2418', 2.4); P.fill(S([(-9, 26), (0, 24), (9, 26), (0, 28 + 11 * say)]), RED); P.form(S([(-40, -20), (-24, -50), (0, -56), (24, -50), (40, -20), (10, -36)]), hair, 7, 3); crown and hat(P, 'crown', 0, -46, .62); P.pop()
    if braid: P.line(braid, None, 41); P.line(braid, hair, 33); [P.line([(braid[i][0] - 14, braid[i][1] - 8), (braid[i][0] + 14, braid[i][1] + 8)], '8a5a1c', 4) for i in range(1, len(braid))]
def frog(P, k=1., say=0., pucker=0., crown=True, squash=0., t=0.):
    P.push(0, 0, k); P.c.scale(1 + .45 * squash, 1 - .35 * squash); [P.form(S([(sx * 40, -30), (sx * 104, -58), (sx * 118, -20), (sx * 70, 0), (sx * 122, 4), (sx * 40, 6)]), GREEN, 11) for sx in (-1, 1)]; P.form(S([(-70, -20), (-64, -90), (-30, -128), (30, -128), (64, -90), (70, -20), (0, 4)]), '6f9150', 24); P.fill(S([(-40, -14), (-38, -70), (0, -84), (38, -70), (40, -14), (0, -2)]), 'dfe0a8', .9); [P.form(oval(sx * 30, -136, 21), '6f9150', 7) for sx in (-1, 1)]
    for sx in (-1, 1): P.fill(oval(sx * 30, -138, 13), 'f7e9b0'); P.line(oval(sx * 30, -138, 13), None, 2.4); (P.line([(sx * 30 - 13, -138), (sx * 30 + 13, -138)], None, 4) if pucker > .5 or squash > .3 else P.fill(oval(sx * 30, -138, 6.5), '19100c'))
    if pucker > .3: P.form(oval(0, -100, 13 * pucker, 11 * pucker), 'd06a60', 5, 3); P.line([(-7, -100), (7, -100)], None, 2.6)
    else: P.line([(-40, -104), (0, -92 + 3 * say), (40, -104)], None, 4); say > .2 and P.fill(S([(-30, -101), (0, -96), (30, -101), (0, -90 + 16 * say)]), '4a1512')
    [P.form(S([(sx * 48, -48), (sx * 60, -10), (sx * 78, 2), (sx * 34, 2), (sx * 40, -20)]), '6f9150', 7, 3) for sx in (-1, 1)]; crown and hat(P, 'crown', 0, -152, .62, .08); P.pop()
def man(P, coat='3a4a63', hair='5a4632', a1=2.0, b1=1.2, a2=1.1, b2=1.9, look=0., t=0., say=0., legs=True):
    """A Grimm: long hair, high collar."""
    legs and [P.form(S([(sx * 14 - 18, -180), (sx * 14 + 18, -180), (sx * 20 + 15, -14), (sx * 20 - 15, -14)], k=.3), 'cbbf9e', 9) or P.form(S([(sx * 20 - 18, -18), (sx * 20 + 16, -18), (sx * 20 + 34, 2), (sx * 20 - 18, 2)], k=.4), '2a2018', 6, 3) for sx in (-1, 1)]; arm(P, -50, -350, a1, b1, mixc(coat, 'ffffff', .08), 82, 28); P.form(S([(-60, -372), (-70, -270), (-64, -150), (-18, -160), (0, -190), (18, -160), (64, -150), (70, -270), (60, -372), (0, -384)]), coat, 24); P.form(Z([(-18, -378), (18, -378), (8, -262), (-8, -262)]), CREAM, 5, 3); P.form(S([(-22, -372), (0, -352), (22, -372), (12, -392), (-12, -392)]), 'f6efdc', 4, 3); arm(P, 50, -350, a2, b2, mixc(coat, 'ffffff', .13), 82, 28)
    P.push(0, -436, 1, .03 * math.sin(t * 9) * say); P.form(S([(-52, 44), (-60, -10), (-36, -58), (0, -66), (36, -58), (60, -10), (52, 44), (30, 30), (0, 0), (-30, 30)]), hair, 12); P.form(S([(-36, -26), (-36, 14), (-18, 42), (0, 50), (18, 42), (36, 14), (36, -26), (0, -42)]), SKIN, 12); eyes(P, 0, -4, 16, 6.5, look, .15, .1); P.line([(1, -2), (8, 15), (0, 18)], '3a2418', 2.8); P.line([(-10, 30), (0, 32 + 3 * say), (10, 30)], '7a3a30', 3.4); P.form(S([(-42, -16), (-30, -52), (4, -58), (38, -44), (43, -14), (14, -34)]), hair, 6, 3); P.pop()
def child(P, boy=True, t=0., look=0.):
    c = '7d6a4a' if boy else 'a8544a'; [P.line([(sx * 12, -60), (sx * 13, -4)], None, 19) or P.line([(sx * 12, -60), (sx * 13, -4)], 'e0c39a', 12) for sx in (-1, 1)]; P.form(S([(-26, -150), (-46, -44), (0, -36), (46, -44), (26, -150)], k=.5), c, 14); P.push(0, -186); P.form(oval(0, 0, 32, 34), SKIN, 10); eyes(P, 0, 2, 12, 5.5, look); P.line([(-6, 19), (0, 17), (6, 19)], '7a3a30', 3); P.form(S([(-35, 4), (-30, -30), (0, -40), (30, -30), (35, 4), (0, -18)]), 'b98a4a' if boy else GOLD, 7, 3); not boy and [P.form(S([(sx * 32, 0), (sx * 48, 30), (sx * 38, 50), (sx * 28, 26)]), GOLD, 5, 3) for sx in (-1, 1)]; P.pop()
def granny(P, t=0.):
    P.form(S([(-60, -210), (-110, -90), (-120, 0), (0, 6), (120, 0), (110, -90), (60, -210)]), '6a5a4a', 30); P.form(S([(-70, -230), (-80, -150), (0, -120), (80, -150), (70, -230), (0, -250)]), '8a6a5a', 18); P.push(0, -270); P.form(oval(0, 0, 40, 44), 'e2b894', 13); eyes(P, 0, -4, 15, 5.5, 0, .4); P.line([(-12, 22), (0, 18), (12, 22)], '7a3a30', 3); hat(P, 'scarf', 0, -4, .82); P.pop()
def quill(P, x, y, r=.52, k=1., wet=1.):
    """The red pen; its tip is at (x, y)."""
    P.push(x, y, k, r); P.form(S([(0, 0), (-9, -46), (-13, -120), (13, -120), (9, -46)], k=.4), 'b9b4a6', 7, 3.4, sun=(.7, .2)); P.line([(0, -10), (0, -74)], None, 2.4); P.fill(oval(0, -78, 4), '19100c'); wet and P.fill(S([(0, 0), (-7, -36), (7, -36)], k=.4), 'c81e1e'); P.form(box(-15, -190, 30, 76, 5), GOLD, 8, 3.4, sun=(.7, .2)); P.form(S([(-14, -186), (-20, -400), (-12, -900), (12, -900), (20, -400), (14, -186)], k=.4), '8a2420', 12, 4, sun=(.7, .2)); P.pop()
def sleeve(P, x, y, a=0., k=1.):
    """A stagehand: only the arm."""
    P.push(x, y, k, a); P.form(Z([(-700, -52), (-60, -34), (-60, 34), (-700, 52)]), 'd8cdb4', 18); P.form(box(-78, -38, 34, 76, 6), 'f3ebd6', 7, 3); P.form(S([(-48, -26), (6, -30), (44, -18), (52, 0), (40, 20), (0, 30), (-48, 26)]), 'e2b894', 12); [P.line([(36, q), (84 - abs(q - 4) * .5, q * .7 + 2)], None, 20) or P.line([(36, q), (84 - abs(q - 4) * .5, q * .7 + 2)], 'e2b894', 13) for q in (-14, 2, 18)]; P.line([(0, -24), (34, -50), (62, -34)], None, 21); P.line([(0, -24), (34, -50), (62, -34)], 'e2b894', 14); P.pop()
def slip(P, x, y, w, h_, r=0., col='f6edd2'): P.push(x, y, 1, r); P.form(Z([(-w / 2, -h_ / 2), (w / 2, -h_ / 2 + 4), (w / 2 - 5, h_ / 2), (-w / 2 + 4, h_ / 2 - 3)]), col, 7, 3.4); P.pop()
def words(P, lines, x, y, size=46, w=None, r=0., gap=1.25, col='19100c', struck=0., f='Fraktur'):
    """A strip of paper with printed words; struck: how far the pen has got through them."""
    fo = font(f, size); ws = [fo.measureText(l) for l in lines]; W_ = (w or max(ws) + size * 1.6); H_ = size * gap * len(lines) + size * .7; slip(P, x, y, W_, H_, r); P.push(x, y, 1, r); n = len(lines)
    for i, l in enumerate(lines): yy = -H_ / 2 + size * (.35 + gap * (i + .78)); P.text(l, 0, yy, size, col, f); k = clamp(struck * n - i); k > 0 and P.line([(lerp(-ws[i] / 2 - 14, ws[i] / 2 + 14, v), yy - size * .27 + 5 * math.sin(v * 23 + i)) for v in np.linspace(0, k, 12)], 'c81e1e', 9)
    P.pop(); k = clamp(struck * n - .0); i = min(int(struck * n), n - 1); q = clamp(struck * n - i); return x + lerp(-ws[i] / 2 - 14, ws[i] / 2 + 14, q), y - H_ / 2 + size * (.35 + gap * (i + .78)) - size * .27
# ------------------------------------------------------------------ what is always there
def arch(P):
    """The front of the theatre. The opening is 1440 by 800."""
    p = box(-240, -135, 2400, 1350); hole = S([(236, 905), (236, 300), (300, 150), (560, 106), (960, 92), (1360, 106), (1620, 150), (1684, 300), (1684, 905)], k=.6); hole = Z([(240, 906), (240, 230), (290, 160), (400, 128), (700, 110), (960, 104), (1220, 110), (1520, 128), (1630, 160), (1680, 230), (1680, 906)]); p.addPath(hole); p.setFillType(skia.PathFillType.kEvenOdd); P.form(p, 'b07a58', 26, 6); [P.line(Z([(960 + sx * 700, 40), (960 + sx * 900, 40), (960 + sx * 900, 150), (960 + sx * 700, 100)]), GOLD, 7) for sx in (-1, 1)]; [P.form(S([(960 + sx * (470 + 34 * i), 30), (960 + sx * (490 + 34 * i), 12), (960 + sx * (512 + 34 * i), 30), (960 + sx * (490 + 34 * i), 62)]), GOLD, 7, 3) for sx in (-1, 1) for i in range(5)]
    for sx in (-1, 1):
        x = 960 + sx * 810; P.form(box(x - 62, 200, 124, 706, 8), 'c9a56a', 22); [P.line([(x - 40 + 20 * i, 240), (x - 40 + 20 * i, 860)], '6a4a2c', 5) for i in range(5)]; P.form(box(x - 84, 850, 168, 60, 6), 'b58a4e', 12); P.form(box(x - 84, 176, 168, 54, 8), 'b58a4e', 12); [P.form(oval(x + q * 58, 204, 25), 'd9b878', 8) for q in (-1, 1)]; P.push(x, 80, 1, 0, sx); P.form(S([(-54, -40), (-46, 34), (0, 70), (46, 34), (54, -40), (0, -58)]), 'e8d2a2', 16); [P.fill(S([(q * 24 - 15, -10), (q * 24, -20), (q * 24 + 15, -8), (q * 24, 0)]), '19100c') for q in (-1, 1)]; P.fill(S([(-28, 22), (0, 40 if sx < 0 else 14), (28, 22), (0, 56 if sx < 0 else 28)]), '19100c'); P.pop()
    P.form(S([(520, 30), (600, 92), (960, 106), (1320, 92), (1400, 30), (1320, -30), (960, -40), (600, -30)], k=.6), 'f0deb0', 18); P.text('Kinder- und Haus-Märchen', 960, 62, 66, '19100c'); [P.form(S([(x, 118), (x + 34, 168 - 14 * abs(i - 4.5) / 4.5), (x + 68, 118)], k=.8), RED, 9, 3) for i, x in enumerate(range(620, 1300, 68))]
def apron(P):
    P.form(box(-240, 898, 2400, 340), '6a4430', 16, 6); [P.line([(-240, 950 + 46 * i), (2160, 950 + 46 * i)], '2a1810', 3) for i in range(4)]
    for i in range(9): x = 160 + 200 * i; P.form(S([(x - 46, 936), (x - 52, 888), (x, 866), (x + 52, 888), (x + 46, 936)]), 'b58a4e', 12, 3.6)
def flames(P, t):
    for i in range(9): x = 160 + 200 * i; h_ = 30 + 7 * math.sin(t * 11 + i * 2.3) + 4 * math.sin(t * 23 + i); P.fill(oval(x, 872, 40, 34), 'ffb347', .35, 16); P.fill(S([(x - 9, 872), (x - 5 + 3 * math.sin(t * 9 + i), 872 - h_ * .7), (x + 2 * math.sin(t * 13 + i), 872 - h_), (x + 8, 872 - h_ * .5), (x + 9, 872)]), 'ffd98a'); P.fill(S([(x - 4, 872), (x, 872 - h_ * .55), (x + 4, 872)]), 'fffbe6')
def boards(P): P.form(Z([(150, 910), (420, 770), (1500, 770), (1770, 910)]), 'a87b4c', 16); [P.line([(960 + (x - 960) * .66, 770), (x, 910)], '5a3a22', 3) for x in range(160, 1780, 90)]
def curtain(P, op):
    """op: 0 closed, 1 open."""
    for sx in (-1, 1):
        w = lerp(760, 150, op); x1 = 960 + sx * 760; x0 = x1 - sx * w; n = 9; P.form(Z([(x0, 60), (x1, 60), (x1, 912), (x0 + sx * 20 * op, 912)]), 'a52a26', 10)
        for i in range(n): a = lerp(x0, x1, (i + .5) / n); P.form(S([(a - w / n * .42, 60), (a - w / n * .3, 500), (a - w / n * .45, 906), (a + w / n * .45, 906), (a + w / n * .3, 500), (a + w / n * .42, 60)], k=.4), 'c03a30', w / n * .28, 2.6)
        P.form(Z([(x0, 880), (x1, 880), (x1, 912), (x0, 912)]), GOLD, 6, 3)
def yearboard(P, old, new, k, x=400, y=262, z=1.):
    """The year, on a board that turns over."""
    q = abs(math.cos(math.pi * k)); P.push(x, y, z); wires(P, (-70, 70), -48); P.c.scale(1, max(q, .04)); P.form(box(-96, -50, 192, 100, 8), 'f0e2ba', 9); P.text(str(old if k < .5 else new), 0, 24, 74, '19100c', 'OldStandard'); P.pop()
# ------------------------------------------------------------------ backdrops
def palace(P):
    P.fill(box(-240, -135, 2400, 1100), 'd8b98a'); [P.form(box(300 + 290 * i, 200, 130, 420, 60), '8fa9bd', 16) or P.line([(365 + 290 * i, 200), (365 + 290 * i, 620)], None, 4) or P.line([(300 + 290 * i, 400), (430 + 290 * i, 400)], None, 4) for i in range(5)]; [P.form(box(238 + 290 * i, 120, 44, 680), 'c98f5a', 12) for i in range(6)]; P.form(box(-240, 690, 2400, 200), 'a87b5c', 14)
def mirror(P): P.form(S([(1290, 800), (1300, 420), (1400, 300), (1500, 420), (1510, 800)]), GOLD, 20); P.form(oval(1400, 520, 78, 150), 'a9c0c8', 24); [P.line([(1360 + 22 * i, 470), (1340 + 22 * i, 560)], 'f4fafa', 6, .8) for i in range(3)]; P.form(box(1270, 780, 260, 40, 6), 'b58a4e', 10)
def study(P):
    P.fill(box(-240, -135, 2400, 1100), 'c9b78e')
    for r in range(4): P.form(box(300, 190 + 130 * r, 640, 16), WOOD, 5, 3); R = np.random.default_rng(r); x = 310; [None for _ in ()]; X = []
    for r in range(4):
        R = np.random.default_rng(r); x = 312
        while x < 900: w = R.uniform(18, 44); h_ = R.uniform(74, 104); P.form(box(x, 190 + 130 * r - h_, w, h_, 2), ('8a4a36', '5a6a4a', 'a88a4e', '4a5a70', '9a6a5a')[int(R.integers(0, 5))], 6, 3); x += w + 3
    P.form(box(1100, 190, 300, 380, 6), '9ab4c6', 16); P.line([(1250, 190), (1250, 570)], None, 6); P.line([(1100, 380), (1400, 380)], None, 6); P.form(box(-240, 700, 2400, 180), '9a7a52', 14)
def desk(P, x=0): P.push(x, 0); P.form(box(560, 640, 560, 34, 4), WOOD, 9); [P.form(box(a, 674, 30, 156), WOOD, 8, 3.4) for a in (590, 1060)]; P.form(Z([(700, 640), (850, 626), (1000, 640), (990, 604), (850, 592), (710, 604)]), 'f6edd2', 7, 3); [P.line([(730 + 6 * i, 606 + 7 * i), (840, 598 + 7 * i)], '5a4a3a', 2) or P.line([(860, 598 + 7 * i), (970 - 6 * i, 606 + 7 * i)], '5a4a3a', 2) for i in range(4)]; P.pop()
def wood_(P, seed=1, near=False):
    R = np.random.default_rng(seed); not near and P.fill(box(-240, -135, 2400, 1100), 'a9b89a')
    for i in range(9 if not near else 4):
        x = (180 + 200 * i + R.uniform(-40, 40)) if not near else (250, 420, 1500, 1690)[i]; w = R.uniform(34, 56) * (1.5 if near else 1); P.form(S([(x - w * .7, 830), (x - w * .4, 400), (x - w * .5, -120), (x + w * .5, -120), (x + w * .4, 400), (x + w * .8, 830)], k=.4), '6a4c38' if near else '7d6a58', 14); [P.form(S([(x + a, y - 60), (x + a - 90, y), (x + a - 40, y + 26), (x + a + 40, y + 26), (x + a + 90, y)]), '5a7046' if near else '7d9272', 18, 3.4) for a, y in ((-40, 230), (50, 150), (0, 60))]
    P.form(box(-240, 770, 2400, 160), '7a8a5a', 14)
def tower(P):
    P.form(Z([(760, 860), (800, 250), (1120, 250), (1160, 860)]), 'b9a98a', 34); [P.line([(790 + 44 * ((i + r % 2) % 8), 300 + 46 * r), (822 + 44 * ((i + r % 2) % 8), 300 + 46 * r)], '6a5a46', 4) for r in range(12) for i in range(8) if not (r < 6 and 2 <= i <= 5)]; P.form(Z([(740, 262), (960, 60), (1180, 262)]), 'a84a3a', 26); P.form(box(846, 300, 228, 266, 60), '3a2c26', 16)
def sky(P): P.fill(box(-240, -135, 2400, 1100), 'b6cbd2'); [P.form(S([(x - 110, y), (x - 60, y - 44), (x, y - 56), (x + 70, y - 40), (x + 120, y), (x, y + 14)]), 'eef0e6', 12, 3) for x, y in ((420, 260), (1450, 220), (1180, 160))]; P.form(S([(-240, 720), (200, 600), (560, 690), (980, 580), (1400, 680), (1900, 600), (2160, 700), (2160, 960), (-240, 960)]), '8aa07a', 24)
def bedroom(P): P.fill(box(-240, -135, 2400, 1100), 'd6a98e'); [P.fill(oval(300 + 120 * i, 180 + 110 * j + 55 * (i % 2), 17), 'b06a5a', .8) for i in range(12) for j in range(5)]; P.form(box(-240, 700, 2400, 200), '9a6a4a', 14)
def bed(P): P.form(box(380, 560, 40, 270, 8), WOOD, 10); P.form(box(860, 620, 34, 210, 8), WOOD, 10); P.form(S([(410, 690), (450, 640), (860, 650), (880, 700), (870, 790), (410, 790)]), 'c9d2e0', 18); P.form(S([(420, 660), (440, 610), (560, 610), (580, 660), (500, 676)]), 'f6f0e0', 14)
def parlour(P): P.fill(box(-240, -135, 2400, 1100), 'cdbf96'); [P.line([(280 + 90 * i, 100), (280 + 90 * i, 690)], 'a8925e', 9) for i in range(16)]; [P.form(oval(x, 300, 74, 92), 'e8d8b0', 14) or P.fill(oval(x, 300, 44, 60), '6a5a4a') for x in (520, 1400)]; P.form(box(-240, 690, 2400, 200), '9a7a5a', 14)
def stove(P): P.form(box(1260, 430, 210, 400, 10), '5f7d6a', 22); [P.form(box(1280, 460 + 90 * i, 170, 76, 6), '6f917c', 10, 3) for i in range(4)]; P.form(box(1330, 130, 70, 310), '4a4a44', 12)

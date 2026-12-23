"""The motel, its guests, and one function for each shot. Every picture is made of tubes that burn or don't."""
from neon import *
G = GROUND; COL = ['cyan', 'orange', 'mint', 'pink', 'yellow', 'violet', 'green', 'rose']
def flick(t, t0=0., sd=0, a=1.):
    """A tube that is switched on: it stutters for a moment and then hums."""
    q = t - t0
    if q < 0: return 0.
    if q < .42: return a * (1. if r_(sd + 5, int(q * 24)).random() > .5 - q else .16)
    return a * (.97 + .03 * sin(t * 41 + sd))
def off(t, t1, a=1.): return a * (1 - ss(t1, t1 + .18, t))
# ---------------------------------------------------------------- people
def person(b, x, y, h, c='cyan', ph=None, kind=0, a=1., look=0., case=False, wave=0., board=True, sad=False):
    """A guest: y is the floor, ph the phase of the walk, look turns the eyes."""
    k = h / 100; w = max(2., 2.7 * k) / k
    with b.at(x, y, k):
        st = 0 if ph is None else sin(ph) * 11; up = 0 if ph is None else -abs(sin(ph)) * 2.5
        with b.at(0, up):
            T = [(-11, -68), (0, -71), (11, -68), (14, -36), (0, -34), (-14, -36)]
            if board: b.board([(-14, -70), (14, -70), (17, -30), (-17, -30)]); b.board([(12 * cos(q), -84 + 13 * sin(q)) for q in np.linspace(0, 6.2, 14)])
            b.tube(T, c, w, a, True); b.ring(0, -85, 10.5, 12, 'white', w, a)
            b.tube([(-6, -35), (-6 + st * .6, -18), (-6 + st, -up)], c, w, a, smooth=False); b.tube([(6, -35), (6 - st * .6, -18), (6 - st, -up)], c, w, a, smooth=False)
            b.tube([(-11, -66), (-18, -52), (-16 - st * .5, -38)], c, w, a)
            hx, hy = (17 + st * .5, -38) if not wave else (24 + 3 * sin(wave), -88); b.tube([(11, -66), (20, -54 if not wave else -66), (hx, hy)], c, w, a)
            for e in (-4, 4): b.dot(e + look * 2.5, -86, 1.7, 'white', a)
            b.tube([(-3 + look * 2, -78.5 + (1 if sad else 0)), (look * 2, -77.5 - (1.5 if sad else 0)), (3 + look * 2, -78.5 + (1 if sad else 0))], 'red', w * .7, a)
            if kind == 1: b.tube([(-15, -93), (15, -93)], 'amber', w, a); b.tube([(-9, -94), (-8, -105), (8, -105), (9, -94)], 'amber', w, a, smooth=False)
            if kind == 2: b.tube([(-11, -84), (-13, -98), (0, -102), (13, -98), (11, -84)], 'amber', w, a); b.ring(0, -106, 4.5, 4.5, 'amber', w, a)
            if kind == 3: [b.tube([(q * 6, -96), (q * 7.5, -104)], 'orange', w, a) for q in (-1, 0, 1)]
            if kind == 4: b.tube([(-10, -92), (-2, -96), (4, -91), (10, -94)], 'violet', w, a); b.tube([(-10, -90), (-14, -76)], 'violet', w, a); b.tube([(10, -90), (14, -76)], 'violet', w, a)
            if case: b.rect(hx - 10, hy + 3, 24, 18, 'yellow', w, a, 3); b.tube([(hx - 2, hy + 3), (hx - 1, hy - 1), (hx + 5, hy - 1), (hx + 6, hy + 3)], 'yellow', w * .8, a)
guest = lambda b, n, x, y, h, a=1., ph=None, **k: person(b, x, y, h, COL[(n * 3 + 1) % 8], ph, (n * 7 + 2) % 5, a, **k)
def clerk(b, x, y, k, t, talk=0., look=0., lids=.45, hand='desk', a=1., bell=0., brow=0.):
    """The receptionist, from the desk up. y is the top of the desk."""
    with b.at(x, y, k):
        br = 2 * sin(t * 1.5)
        with b.at(0, br):
            b.board([(-150, 10), (-128, -120), (-50, -160), (50, -160), (128, -120), (150, 10)]); b.board([(82 * cos(q), -262 + 98 * sin(q)) for q in np.linspace(0, 6.2, 20)], smooth=True)
            b.tube([(-150, 0), (-132, -112), (-60, -146), (-26, -160)], 'mint', 8, a); b.tube([(150, 0), (132, -112), (60, -146), (26, -160)], 'mint', 8, a); b.tube([(-30, -158), (0, -112), (30, -158)], 'mint', 7, a); hand != 'cup' and b.rect(56, -96, 62, 24, 'yellow', 4, a, 4)
            b.tube([(-26, -188), (-26, -160)], 'rose', 6, a); b.tube([(26, -188), (26, -160)], 'rose', 6, a)
            b.tube([(-66, -290), (-68, -230), (-34, -186), (0, -178), (34, -186), (68, -230), (66, -290)], 'rose', 8, a)
            b.tube([(-72, -250), (-90, -330), (-30, -366), (30, -366), (90, -330), (72, -250)], 'orange', 9, a); b.tube([(-66, -292), (-20, -330), (34, -312), (66, -292)], 'orange', 8, a); b.ring(0, -394, 36, 30, 'orange', 9, a); b.tube([(-52, -418), (56, -372)], 'yellow', 5, a)
            for e in (-31, 31):
                b.ring(e, -262, 25, 22, 'cyan', 6, a); b.dot(e + look * 11, -258, 6.5, 'white', a)
                if lids > 0: y_ = -284 + 40 * lids; q = 25 * math.sqrt(max(1 - ((y_ + 262) / 22) ** 2, 0)); b.board([(e - 20, -281), (e + 20, -281), (e + q - 3, y_), (e - q + 3, y_)], a=.96) if lids > .3 else None; b.tube([(e - q + 4, y_), (e + q - 4, y_)], 'cyan', 5, a)
                b.tube([(e - 19, -298 - brow * (10 if e > 0 else 0)), (e, -304 - brow * 14 * (e > 0)), (e + 19, -297 - brow * (6 if e > 0 else 0))], 'orange', 5, a)
            b.tube([(-6, -262), (6, -262)], 'cyan', 5, a); b.tube([(2, -246), (8, -226), (-3, -224)], 'rose', 4, a)
            m = 3 + 13 * talk; b.tube([(-20, -206), (0, -206 - m * .35), (20, -206), (0, -206 + m)], 'red', 6, a, True) if talk > .1 else b.tube([(-19, -205), (0, -202), (20, -207)], 'red', 6, a)
            b.tube([(-132, -100), (-176, -50), (-120, -8)], 'mint', 8, a); b.ring(-108, -8, 13, 10, 'rose', 5, a)
            if hand == 'desk': b.tube([(132, -100), (176, -50), (120, -8)], 'mint', 8, a); b.ring(108, -8, 13, 10, 'rose', 5, a)
            if hand == 'mic': b.board([(60, -215), (180, -215), (180, -110), (110, -110)]); b.tube([(132, -100), (190, -90), (128, -164)], 'mint', 8, a); b.ring(118, -176, 13, 12, 'rose', 5, a); b.tube([(112, -186), (84, -204)], 'white', 9, a); b.ring(70, -212, 15, 15, 'white', 6, a); b.tube([(124, -166), (150, -120), (150, 0)], 'white', 3, a)
            if hand == 'cup': b.board([(66, -170), (170, -170), (170, -90), (66, -90)]); b.tube([(132, -100), (186, -86), (148, -136)], 'mint', 8, a); b.tube([(80, -176), (86, -124), (122, -124), (128, -176)], 'yellow', 7, a, True, False); b.ring(135, -150, 13, 13, 'yellow', 6, a); [b.tube([(94 + q * 18 + 5 * sin(v * .3 + t * 4 + q), -186 - v) for v in (0, 12, 24, 36, 48)], 'white', 3, a * (.35 + .25 * sin(t * 2 + q))) for q in (0, 1)]
            if hand == 'pen': b.tube([(132, -100), (170, -40), (96, -22)], 'mint', 8, a); b.ring(84, -20, 13, 10, 'rose', 5, a); b.tube([(92, -40), (66, -4)], 'yellow', 5, a)
            if hand == 'up': b.tube([(132, -100), (190, -120), (196, -196)], 'mint', 8, a); b.ring(196, -212, 13, 13, 'rose', 5, a); [b.tube([(190 + q * 8, -224), (186 + q * 12, -246)], 'rose', 4, a) for q in (0, 1)]
        b.board([(-300, 0), (300, 0), (300, 240), (-300, 240)]); b.tube([(-310, 0), (310, 0)], 'amber', 10, a); b.tube([(-280, 8), (-280, (G - y) / k)], 'amber', 7, a); b.tube([(280, 8), (280, (G - y) / k)], 'amber', 7, a); b.tube([(-236, 40), (236, 40), (236, (G - y) / k - 24), (-236, (G - y) / k - 24)], 'orange', 4, a, True, False)
        with b.at(222, -4): b.tube([(-34, 0), (-28, -30), (0, -40), (28, -30), (34, 0)], 'white', 7, a); b.tube([(0, -40), (0, -50 + 6 * hop(bell * 4))], 'white', 6, a); [b.tube([(cos(q) * r * 1.0, -26 + sin(q) * r) for q in np.linspace(v - .35, v + .35, 5)], 'yellow', 5, a * hop(bell * 1.4 - .1 * i)) for i, r in enumerate((62, 84, 106)) for v in (-pi / 2 - .9, -pi / 2 + .9)] if 0 < bell < 1.2 else None
def lampman(b, x, y, h, sd, t, a=1., trail=True, face=0., walk=None, c='violet', dir=1):
    """One of the lamp people: a cloak, and a string of lamps round it that goes on for ever."""
    k = h / 100; w = max(2., 2.4 * k) / k; bits = r_(77, sd).random(90) > .5
    with b.at(x, y + (0 if walk is None else -abs(sin(walk)) * 2 * k), k):
        b.board([(-9, -76), (9, -76), (25, 0), (-25, 0)]); b.tube([(-8, -75), (-15, -40), (-25, -2), (0, 1), (25, -2), (15, -40), (8, -75)], c, w, a); b.ring(0, -87, 10, 12, 'white', w, a); b.board([(8 * cos(q), -87 + 10 * sin(q)) for q in np.linspace(0, 6.2, 12)]); [b.dot(e + face * 3, -88, 1.7, 'white', a) for e in (-3.6, 3.6)]; b.tube([(-2.5 + face * 2, -81), (2.5 + face * 2, -81)], 'white', w * .6, a)
        P = []
        for i in range(5): y0 = -66 + i * 13; q = 8 + i * 3.2; P += [(lerp(-q, q, u) * (1 if i % 2 == 0 else -1), y0 + 10 * u) for u in np.linspace(.04, .96, 6)]
        for i, (px, py) in enumerate(P): b.dot(px, py, 1.75, 'yellow', a * (1. if bits[i] else 0))
        if trail:
            for i in range(30, 88): q = (i - 30) / 6; z = 1 / (1 + q * .28); b.dot(dir * (24 + 230 * (1 - z)), -3 - 26 * (1 - z) + sin(q * 2.2) * 2 * z, 1.75 * z + .25, 'yellow', a * (1. if bits[i] else 0))
# ---------------------------------------------------------------- the endless row of rooms
VX, VY = 1850, 560
def spot(k): z = 1 / (1 + .27 * k) if k > -1 else 3; return VX - 1660 * z, VY + (G - 14 - VY) * z, z
def door(b, x, y, h, n='', c='pink', a=1., nc='white', dark=False):
    w = h * .46; q = max(2.2, h * .019); b.board([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)]); b.rect(x - w / 2, y - h, w, h, c, q, a, h * .03)
    if h > 60 and n != '': b.text(str(n), x, y - h * 1.05, h * .145 * min(1, 3.4 / max(len(str(n)), 1)), nc, 'tube', a)
def corridor(b, t, o=0., N=34, a=1., who=None, c=None, lit=99., num=True):
    """Rooms o+1, o+2, ... getting smaller towards the horizon; who(n) says how bright the door is and what colour."""
    f = math.floor(o)
    for i in range(N, -1, -1):
        n = f + 1 + i; x, y, z = spot(n - 1 - o); h = 420 * z
        if n < 1 or x < -260 or h < 5: continue
        cc, aa = c(n) if c else ('pink', 1.); door(b, x, y, h, n if num else '', cc, a * aa * (1 if n - f - 1 < lit else 0)); who and who(n, x, y, h)
def bus(b, x, y, k, t, c='yellow', a=1., n=26, ph=0., faces=True):
    """A bus seen from its front corner, whose windows go on to the horizon."""
    with b.at(x, y + 2 * sin(t * 9 + ph), k):
        b.board([(0, -330), (260, -330), (1500, -150), (1500, -70), (260, 0), (0, 0)]); b.rect(0, -330, 250, 300, c, 9, a, 30); b.rect(24, -290, 202, 130, 'cyan', 6, a, 16); b.ring(46, -80, 20, 20, 'white', 7, a); b.ring(204, -80, 20, 20, 'white', 7, a); b.tube([(86, -60), (164, -60)], c, 6, a); b.text('∞', 125, -300, 1, c) if 0 else b.tube([(125 + 34 * sin(q) , -350 + 14 * sin(2 * q)) for q in np.linspace(0, 2 * pi, 30)], 'pink', 6, a, True)
        e = lambda q: 250 + 1300 * (1 - 1 / (1 + q)); yy = lambda y0, q: lerp(-120, y0, 1 / (1 + q)); Q = np.linspace(0, 14, 24)
        b.tube([(e(q), yy(-322, q)) for q in Q], c, 7, a); b.tube([(e(q), yy(-36, q)) for q in Q], c, 7, a)
        for i in range(n): q0, q1 = .05 + i * .27, .25 + i * .27; b.tube([(e(q0), yy(-286, q0)), (e(q1), yy(-286, q1)), (e(q1), yy(-180, q1)), (e(q0), yy(-180, q0))], 'cyan', max(6 / (1 + q0), 1.5), a, True, False); z = 1 / (1 + q0); faces and i < 12 and (b.ring((e(q0) + e(q1)) / 2, yy(-222 + 4 * sin(t * 8 + i), q0), 19 * z * z + 1, 24 * z, COL[i % 8], max(5 * z, 1.4), a))
        for q in (.35, 1.6): b.ring(e(q), yy(-22, q), 36 / (1 + q) ** 1.6, 40 / (1 + q), 'white', 6 / (1 + q) + 1, a)
def driver(b, x, y, k, t, look=0.):
    with b.at(x, y, k): person(b, 0, 0, 100, 'cyan', None, 0, look=look); b.tube([(-12, -95), (-10, -103), (10, -103), (12, -95), (19, -93)], 'blue', 2.7, 1.); b.board([(8, -92), (30, -92), (30, -60), (12, -60)]); b.tube([(11, -66), (25, -76), (9, -92)], 'cyan', 2.7, 1.)
def says(b, x, y, tx, z=70, c='yellow', a=1., f='tube'): b.text(tx, x, y, z, c, f, a)
def inf(b, x, y, r, c='pink', w=9, a=1.): b.tube([(x + r * sin(q), y + r * .42 * sin(2 * q)) for q in np.linspace(0, 2 * pi, 40)[:-1]], c, w, a, True)
def eq(b, x, y, k, parts, t, t0, gap=.35):
    """∞ + 1 = ∞, one sign after another."""
    for i, (p, dx) in enumerate(parts): a = flick(t, t0 + i * gap, i); inf(b, x + dx * k, y, 66 * k, 'pink', 9 * k, a) if p == 'inf' else b.text(p, x + dx * k, y + 40 * k, 120 * k, 'yellow' if p in '+=' else 'cyan', 'tube', a)
def sign(b, x, y, k, t, no=1., v=1., zh=1., fr=1., bulbs=True):
    """The motel's own sign: an arrow of bulbs that points at the door."""
    with b.at(x, y, k):
        b.tube([(-620, -190), (560, -190), (610, -140), (610, 120), (560, 170), (-560, 170), (-620, 120)], 'violet', 10, fr, True, False); b.text('No', -432, 50, 210, 'pink', 'script', no, w=9); b.text('Vacancy', 120, 50, 210, 'pink', 'script', v, w=9); b.text('客满', 0, -215, 1, 'cyan', 'zh', 0) if 0 else None
        for i, q in enumerate(((-560, -230), (-300, -250), (-40, -262), (220, -250), (480, -230))): z = 24 if i % 2 else 34; b.tube([(q[0] + z * (1 if j % 2 == 0 else .4) * cos(j * pi / 5 - pi / 2), q[1] + z * (1 if j % 2 == 0 else .4) * sin(j * pi / 5 - pi / 2)) for j in range(10)], 'yellow', 5, fr * (.45 + .55 * (int(t * 3) % 2 == i % 2)), True, False)
        b.text('客满', 372, 330, 150, 'cyan', 'zh', zh, w=7)
        if bulbs:
            P = [(-520 + i * 52, 262) for i in range(11)]; n = int(t * 9)
            for i, p in enumerate(P): b.dot(*p, 11, 'amber', fr * (1. if (i - n) % 4 else 0))
            b.tube([(60, 200), (150, 262), (60, 324)], 'amber', 10, fr, smooth=False)
# ---------------------------------------------------------------- the shots
SCENES = {}
def shot(f): SCENES[f.__name__] = f; return f
@shot
def hook(s, t, b):
    b.T = t; bell = s.c(1)
    if t < bell - .35:
        full = s.c(0, 1); n = max(0, (t - .5) * 9)
        def who(n_, x, y, h): h > 26 and guest(b, n_, x, y - h * .02, h * .72, flick(t, full + .1 + min(n_, 14) * .13, n_), look=.6 * sin(t * .8 + n_))
        corridor(b, t, 0, who=who, lit=n); return
    q = t - bell - .75; lo = 1 if q > .35 else 0; clerk(b, 560, 640, 1.12, t, 0, lo * .9, .55 if q < .3 else .1 if q < 1.4 else .5, bell=max(q, 0), brow=1. if .3 < q < 1.6 else 0)
    u = ss(bell - .3, bell + .6, t); person(b, lerp(2050, 1220, u), G - 6, 430, 'cyan', t * 9 if u < 1 else None, 1, look=-.8, case=True) if u > 0 else 0
@shot
def title(s, t, b): b.T = t; a = flick(t, .3, 1); no = flick(t, 1.1, 5) * (0 if 2.7 < t < 2.84 or 3.0 < t < 3.55 else 1); sign(b, 960, 380, 1.12, t, no, flick(t, .7, 3), flick(t, 1.6, 9), a)
@shot
def one(s, t, b):
    b.T = t; c = [s.c(i) for i in range(4)]; go = s.w(1, 'one') if 0 else s.lines[1]['caps'][1]['end'] - s.start - 1.0; tk = s.talk(t)
    if t < c[1] - .2: clerk(b, 560, 640, 1.12, t, tk, .9, .4, 'up' if t > s.c(0, 1) else 'desk'); person(b, 1220, G - 6, 430, 'cyan', None, 1, look=-.8, case=True, sad=t > s.c(0, 1)); a = flick(t, s.c(0, 1) + .4, 3); b.tube([(1500, 420), (1720, 420)], 'red', 12, a); b.tube([(1650, 360), (1720, 420), (1650, 480)], 'red', 12, a, smooth=False); return
    if t < s.c(1, 1) + .1: clerk(b, 760, 640, 1.12, t, tk, 0, .3, 'mic'); [b.tube([(1010 + r * cos(q), 390 + r * sin(q)) for q in np.linspace(-.6, .6, 8)], 'yellow', 7, .3 + .7 * hop((t * 2.4 - i * .2) % 1)) for i, r in enumerate((60, 120, 180, 240))]; return
    if t < c[3] - .1:
        wave = t - go; o = 0. if t < s.c(2, 1) else 9000 * ss(s.c(2, 1), c[3] + .4, t) ** 3.2
        def who(n, x, y, h):
            if h < 22: return
            u = ss(0, 1, (wave - min(n, 12) * .22) / .9) if o < 1 else 1.; x1, y1, z1 = spot(n - 1 - o + u); guest(b, n, x1, y1 - 8 * z1, 420 * z1 * .72, 1., t * 9 if 0 < u < 1 else None, look=.8)
        def col(n): return ('green', 1.) if n == 1 and wave > .8 else ('pink', 1.)
        corridor(b, t, o, who=None, c=col); f = math.floor(o)
        for i in range(24, -1, -1): n = f + i + (0 if o >= 1 else 1); n > 0 and who(n, *spot(n - 1 - o)[:2], 420 * spot(n - 1 - o)[2])
        if t < c[2] - .1: b.text('n', 960, 190, 150, 'cyan', 'tube', flick(t, go - .5, 2)); b.text('→', 1100, 190, 1, 'cyan', 'tube', 0) if 0 else 0; a = flick(t, go - .2, 3); b.tube([(1050, 150), (1190, 150)], 'yellow', 10, a); b.tube([(1150, 110), (1195, 150), (1150, 190)], 'yellow', 10, a, smooth=False); b.text('n+1', 1370, 190, 150, 'pink', 'tube', flick(t, go, 4))
        return
    u = ss(c[3] + .5, c[3] + 2.0, t)
    corridor(b, t, 0, c=lambda n: ('green', 1.) if n == 1 and u < 1 else ('pink', 1.), who=lambda n, x, y, h: guest(b, n - 1, x, y - h * .02, h * .72, 1.) if n > 1 and h > 22 else None); x, y, z = spot(0); person(b, lerp(-160, x, u), y - 8, 302, 'cyan', t * 9 if 0 < u < 1 else None, 1, look=.6, case=True)
    eq(b, 1180, 210, 1., [('inf', 0), ('+', 130), ('1', 230), ('=', 340), ('inf', 480)], t, s.c(3, 1))
@shot
def bus_(s, t, b):
    b.T = t; c = [s.c(i) for i in range(4)]; tk = s.talk(t)
    if t < c[1] - .2: u = ss(.0, 1.8, t); bus(b, lerp(1900, 330, u), G - 8, 1.12, t); b.text('2:00', 1500, 210, 150, 'red', 'tube', 1.); driver(b, 190, G - 6, 3.6, t, .8) if t > s.c(0, 1) - .1 else 0; return
    if t < c[2] - .2:
        a = s.c(1, 1); clerk(b, 560, 640, 1.12, t, tk, .3, .35, 'mic'); b.text('n', 1160, 480, 190, 'cyan', 'tube', flick(t, a + 1.2, 2)); q = flick(t, a + 2.4, 3); b.tube([(1260, 430), (1420, 430)], 'yellow', 11, q); b.tube([(1374, 384), (1424, 430), (1374, 476)], 'yellow', 11, q, smooth=False); b.text('2n', 1600, 480, 190, 'pink', 'tube', flick(t, s.w(1, 'double'), 4)); return
    g0 = c[2] + .1; inn = c[3] + .3
    def move(n):
        g = [s.w(2, 'one'), s.w(2, 'two', 1), s.w(2, 'three')][n - 1] if n < 4 else s.w(2, 'three') + .5 + min(n, 14) * .1
        return ss(0, 1, (t - g) / 1.1)
    done = s.c(2, 1); col = lambda n: ('green', 1.) if n % 2 and t > done and (t - inn - .4 - min(n, 14) * .16) < 0 else ('pink', 1.)
    corridor(b, t, 0, c=col)
    for n in range(16, 0, -1):
        u = move(n); x, y, z = spot(math.exp(lerp(math.log(n), math.log(2 * n), u)) - 1); 420 * z > 22 and guest(b, n, x, y - 8 * z, 420 * z * .72, 1., t * 9 if 0 < u < 1 else None, look=.7)
    if t > inn:
        for n in range(17, 0, -2):
            u = ss(0, 1, (t - inn - min(n, 14) * .16) / .9); x, y, z = spot(n - 1)
            if u > 0: person(b, x, y - 8 * z + (1 - u) * 160 * z, 420 * z * .72, 'yellow', t * 9 if u < 1 else None, n % 5, u)
        eq(b, 1180, 210, 1., [('inf', 0), ('+', 140), ('inf', 280), ('=', 420), ('inf', 560)], t, s.c(3, 1) - .3)
SCENES['bus'] = bus_; SCENES.pop('bus_')
def seat(i, j): return 560 + j * 118, 190 + i * 92
def order(i, j): d = i + j; return d * (d + 1) // 2 + (i if d % 2 == 0 else j)
PATH = [(i, d - i) if d % 2 == 0 else (d - i, i) for d in range(17) for i in range(d + 1)]
@shot
def buses(s, t, b):
    b.T = t; c = [s.c(i) for i in range(5)]
    if t < c[1] - .1:
        for i in range(6, -1, -1): z = 1 / (1 + .42 * i); u = ss(.1 + i * .22, 1.2 + i * .22, t); bus(b, lerp(2000, 90 + 360 * (1 - z) * 2.1, u), 330 + (G - 338) * z, 1.0 * z, t, COL[(i * 3 + 4) % 8], 1., 16, i, i < 3)
        b.text('3:00', 1580, 160, 130, 'red', 'tube', 1.); return
    if t < c[2] - .3: clerk(b, 960, 640, 1.25, t, 0 if t > s.e(1) else s.talk(t), .5 * sin(t * .8), .55, 'cup'); return
    if t < c[4] - .2:
        go = s.c(2, 1); R, Cc = 7, 11; n = max(0., (t - go) * 2.4) if t < c[3] else (c[3] - go) * 2.4 + (t - c[3]) * 14
        for i in range(R):
            a = flick(t, c[2] - .2 + i * .1, i); x, y = seat(i, 0)
            with b.at(330, y, .5): b.rect(-120, -52, 230, 84, COL[(i * 3 + 4) % 8], 9, a, 18); [b.rect(-96 + v * 66, -34, 44, 30, 'cyan', 5, a, 6) for v in range(3)]; b.ring(-60, 36, 15, 15, 'white', 6, a); b.ring(60, 36, 15, 15, 'white', 6, a)
            for j in range(Cc):
                x, y = seat(i, j); k = order(i, j); on = k < n; z = 1.
                b.ring(x, y, 27, 27, 'blue', 4, .62 * flick(t, s.c(2, 0) + 1.2 + j * .1, j)); on and b.text(str(k + 1), x, y + 13, 38, 'yellow', 'tube', 1.)
        P = [seat(*p) for p in PATH[:int(n) + 1]]
        if len(P) > 1: f = n - int(n); q = seat(*PATH[min(int(n) + 1, len(PATH) - 1)]); P = P[-9:] + [(lerp(P[-1][0], q[0], f), lerp(P[-1][1], q[1], f))]; [b.tube([(lerp(p[0], q_[0], .32), lerp(p[1], q_[1], .32)), (lerp(p[0], q_[0], .68), lerp(p[1], q_[1], .68))], 'pink', 6, .3 + .7 * i / len(P)) for i, (p, q_) in enumerate(zip(P, P[1:]))]
        return
    o = (t - c[4]) * .55
    for i in range(16, -1, -1): n = i + 1 + math.floor(o); x, y, z = spot(n - 1 - o); h = 420 * z * .72; x > -200 and (guest(b, n, x, y - 8 * z, h, 1., t * 7 + n, look=-.6), h > 60 and b.text(str(n), x, y - h * 1.3, h * .2, 'yellow', 'tube', 1.))
@shot
def lamps(s, t, b):
    b.T = t; c = [s.c(i) for i in range(4)]; dawn = s.c(0, 1); tk = s.talk(t)
    if t < dawn - .1: clerk(b, 560, 640, 1.12, t, tk, .4, .3, 'cup'); b.text('Always', 1330, 380, 170, 'green', 'script', flick(t, 1., 2), w=8); b.text('room', 1390, 560, 170, 'green', 'script', flick(t, 1.4, 5), w=8); return
    b.amb = 1.6
    if t < c[1] - .1:
        for i in (4, 3, 2, 1, 0): z = 1 / (1 + .3 * i); u = ss(dawn + i * .3, dawn + 1.9 + i * .3, t); lampman(b, lerp(2100, 260 + i * 330, u), 520 + (G - 526) * z, 520 * z, i, t, 1., True, -.8 * (u < 1), t * 5 if u < 1 else None)
        return
    if t < c[2] - .2:
        k = s.c(1, 1)
        if t < k - .1: lampman(b, 560, G - 6, 660, 3, t, 1., True, .4 * sin(t)); b.text('?', 560, 160, 120, 'white', 'tube', 0.) if 0 else 0; return
        w = [s.w(1, 'on', 0), s.w(1, 'off', 0), s.w(1, 'on', 1), s.w(1, 'on', 2), s.w(1, 'off', 1)]; e = s.c(1, 2) if len(s.lines[1]['caps']) > 2 else w[-1] + 1.1
        for i in range(17):
            z = 1 / (1 + .13 * i); x, y = 1800 - 1600 * z, 420; known = i < 5; lit = [1, 0, 1, 1, 0][i] if known else int(r_(3, i).random() > .5); tt = w[i] if known else w[4] + .3 + i * .05; r = 78 * z
            b.tube([(x, 330 - 40 * z), (x, y - r - 14 * z)], 'white', 5 * z, .5); b.ring(x, y, r, r, 'amber' if lit else 'blue', max(7 * z, 2), 1. if t > tt else .3); lit and t > tt and b.tube([(x + r * .4 * cos(q) * (1 if v % 2 else .5), y + r * .4 * sin(q) * (1 if v % 2 else .5)) for v, q in enumerate(np.linspace(0, 2 * pi, 13)[:-1])], 'yellow', max(8 * z, 2), 1., True)
        b.tube([(1800 - 1600 / (1 + .13 * i), 330 - 40 / (1 + .13 * i)) for i in np.linspace(-1, 60, 50)], 'white', 5, .7)
        for i in range(12): a = flick(t, w[4] + .8 + i * .12, i); a and lampman(b, 170 + i * 144, G - 6, 210, 20 + i, t, a, False)
        return
    clerk(b, 520, 640, 1.12, t, 0 if t < c[2] or t > s.c(2, 1) - .1 and t < c[3] else tk, .8 if t < c[3] else 0, .4 if t < c[3] else .8, 'desk'); lampman(b, 1230, G - 6, 560, 3, t, 1., True, -.8); lampman(b, 1560, G - 40, 440, 5, t, 1., False, -.8)
NR, NC = 6, 11
def bit(i, j): return bool(r_(501, i, j).random() > .5)
def cell(i, j): return 420 + j * 122, 132 + i * 92
def bulb(b, x, y, r, on, a=1., c='amber'):
    if on: b.dot(x, y, r * .62, c, a); b.ring(x, y, r, r, c, 4, a * .8)
    else: b.ring(x, y, r, r, 'blue', 4, a * .75)
@shot
def diagonal(s, t, b):
    b.T = t; b.amb = 1.6; c = [s.c(i) for i in range(6)]; NY = 762
    if t < c[4] - .2:
        sw = [s.w(1, 'switch') if 'switch' in [w[0].lower().strip('.,') for w in s.lines[1]['words']] else c[1] + 2.5, s.w(1, 'switch', 1), s.w(1, 'third')] + [s.e(1) + .15 + .22 * i for i in range(NC)]
        cmp = [s.c(3, 0), s.w(3, 'two'), s.c(3, 1)]; row = -1 if t < cmp[0] else 0 if t < cmp[1] else 1 if t < cmp[2] else 4
        for i in range(NR):
            a = flick(t, .3 + i * .45, i); x, y = cell(i, 0); last = i == NR - 1; dim = 1. if row in (-1, i) else .22; nth = row == 4 and i == 4
            b.text('n' if nth else str(i + 1), 210, y + 22, 66, 'pink', 'tube', a * dim); b.ring(300, y - 4, 20, 24, 'white', 5, a * dim); b.dot(293, y - 6, 3.2, 'white', a * dim); b.dot(307, y - 6, 3.2, 'white', a * dim)
            for j in range(NC):
                x, y = cell(i, j); dg = i == j; hot = dg and t > (c[1] + .2 if i == 0 else sw[i] - .9 if i < 3 else sw[i] - .1); bulb(b, x, y, 25, bit(i, j), flick(t, .3 + i * .45 + j * .05, j) * (1. if row == i or row == -1 and (hot or t < c[1]) else .5 if row == -1 else .2)); hot and row in (-1, i) and b.rect(x - 41, y - 38, 82, 76, 'pink', 6, 1., 12)
        if t > c[1]:
            b.tube([(150, 690), (1760, 690)], 'violet', 5, .7); pul = 1.
            for j in range(NC):
                x = cell(0, j)[0]
                if t > sw[j]:
                    m = 1 + .5 * hop((t - sw[j]) / .3); hi = row >= 0 and j == row; bulb(b, x, NY, 25 * m, not bit(j, j), 1. if row < 0 or hi else .35, 'green'); hi and b.rect(x - 41, NY - 38, 82, 76, 'red', 7, 1., 12)
                    j < NR and (t < sw[j] + .7) and b.tube([(x, cell(j, j)[1] + 44), (x, NY - 44)], 'green', 5, 1 - ss(sw[j] + .3, sw[j] + .7, t))
            if t > c[2]: b.text('?', 250, NY + 34, 100, 'green', 'tube', flick(t, c[2] + .3, 8)); 
            if row >= 0: x, y = cell(row, row); b.tube([(x, y + 44), (x, NY - 44)], 'red', 6, 1.); ym = (y + NY) / 2; b.board([(x - 34, ym - 30), (x + 34, ym - 30), (x + 34, ym + 30), (x - 34, ym + 30)]); b.tube([(x - 24, ym - 10), (x + 24, ym - 10)], 'red', 7, 1.); b.tube([(x - 24, ym + 10), (x + 24, ym + 10)], 'red', 7, 1.); b.tube([(x + 13, ym - 26), (x - 13, ym + 26)], 'red', 7, 1.)
        return
    if t < c[5] - .2:
        clerk(b, 480, 640, 1.12, t, s.talk(t), .9 if t < s.c(4, 1) else -.1, .1 if t > s.e(4) else .35, 'pen', brow=1. if t > s.e(4) else 0); lampman(b, 1500, G - 6, 600, 41, t, flick(t, c[4], 4), True, -.8, c='green')
        with b.at(960, 400): b.rect(-120, -190, 240, 330, 'white', 7, 1., 10); [(b.text(str(i + 1), -80, -122 + i * 62, 42, 'pink', 'tube', 1.), [b.dot(-30 + j * 26, -136 + i * 62, 7, 'amber', 1. if bit(i, j) else 0) for j in range(5)]) for i in range(4)]; b.text('…', 0, 122, 60, 'pink', 'tube', 1.)
        return
    v = min(t - c[5], .9 * (int((s.c(5, 1) + .5 - c[5]) / .9) + 1) + .89); n = int(v / .9); q = v % .9
    for i in range(9): x, y, z = spot(i * .9 + .2); n_ = i + n * 7; door(b, x, y, 330 * z, '', 'pink', 1.); lampman(b, x, y - 6 * z, 250 * z, 60 + n_, t, 1. if q > .05 + i * .03 else 0., False)
    lampman(b, 1040, G + 40, 420, 90 + n, t, 1. if q > .28 else 0., True, .3 * sin(t), c='green')
def beard(b, x, y, k, t, who='cantor', a=1.):
    """Two mathematicians: one bald with a full beard, one in a summer hat with a pointed one."""
    with b.at(x, y, k):
        c = 'white'; b.tube([(-190, 190), (-160, 60), (-70, 20), (-50, -10)], 'violet' if who == 'cantor' else 'mint', 9, a); b.tube([(190, 190), (160, 60), (70, 20), (50, -10)], 'violet' if who == 'cantor' else 'mint', 9, a); b.tube([(-60, 20), (0, 110), (60, 20)], 'violet' if who == 'cantor' else 'mint', 7, a)
        b.tube([(-92, -150), (-98, -230), (-60, -300), (0, -318), (60, -300), (98, -230), (92, -150)], c, 8, a); b.ring(-104, -170, 13, 24, c, 6, a, .5 * pi, 1.5 * pi); b.ring(104, -170, 13, 24, c, 6, a, -.5 * pi, .5 * pi)
        for e in (-38, 38): b.dot(e, -186, 7, c, a); b.tube([(e - 22, -212), (e, -220), (e + 22, -212)], 'rose', 6, a)
        b.tube([(0, -186), (12, -146), (-6, -142)], c, 5, a)
        if who == 'cantor': b.tube([(-93, -152), (-108, -96), (-88, -84), (-98, -36), (-66, -34), (-58, 14), (-24, 4), (0, 36), (24, 4), (58, 14), (66, -34), (98, -36), (88, -84), (108, -96), (93, -152)], 'rose', 8, a); b.tube([(0, -122), (-26, -132), (-56, -110), (-72, -84)], 'rose', 8, a); b.tube([(0, -122), (26, -132), (56, -110), (72, -84)], 'rose', 8, a); b.tube([(-22, -94), (0, -88), (22, -94)], 'red', 6, a); b.tube([(-30, -58), (0, -46), (30, -58)], 'rose', 5, a)
        else: b.tube([(-92, -150), (-70, -70), (-34, -48)], c, 8, a); b.tube([(92, -150), (70, -70), (34, -48)], c, 8, a); b.tube([(-42, -122), (0, -132), (42, -122)], 'rose', 8, a); b.tube([(-30, -92), (0, -86), (30, -92)], 'red', 6, a); b.tube([(-36, -70), (0, 24), (36, -70)], 'rose', 8, a, smooth=False); b.board([(-190, -262), (190, -262), (100, -390), (-100, -390)]); b.tube([(-180, -240), (-60, -262), (60, -262), (180, -240)], 'amber', 9, a); b.tube([(-92, -258), (-84, -344), (0, -362), (84, -344), (92, -258)], 'amber', 9, a); b.tube([(-90, -278), (90, -278)], 'orange', 7, a); [b.ring(e, -186, 24, 21, 'cyan', 5, a) for e in (-38, 38)]
def palm(b, x, y, k, t, a=1.):
    with b.at(x, y, k):
        b.tube([(0, 0), (12, -180), (-4, -360), (20, -520)], 'orange', 10, a)
        for i, q in enumerate((-2.9, -2.35, -1.75, -1.15, -.5, .05)): sw = .05 * sin(t * 1.2 + i); L = 190; b.tube([(20, -520), (20 + L * .5 * cos(q + sw), -520 + L * .5 * sin(q + sw) - 26), (20 + L * cos(q + sw), -520 + L * sin(q + sw) * .8 + 40)], 'green', 10, a)
@shot
def cantor(s, t, b):
    b.T = t; c = [s.c(i) for i in range(3)]
    if t < c[1] - .2:
        beard(b, 560, 640, 1.35, t, 'cantor', flick(t, .5, 2)); b.text('Georg Cantor', 1300, 330, 110, 'cyan', 'script', flick(t, s.w(0, 'Georg') - .1, 4), w=6); b.text('1845–1918', 1300, 440, 70, 'white', 'tube', flick(t, s.w(0, 'Georg') + .6, 6)); q = s.c(0, 1); inf(b, 1010, 640, 62, 'pink', 8, flick(t, q, 3)); inf(b, 1410, 640, 290, 'amber', 12, flick(t, q + 1.1, 5)); return
    if t < c[2] - .3:
        ill = s.c(1, 1); beard(b, 960, 650, 1.2, t, 'cantor', lerp(1, .32, ss(ill, ill + 1.5, t)) if t < s.e(1) - .5 else lerp(.32, 0, ss(s.e(1) - .3, s.e(1) + .4, t)))
        for i, (x, d) in enumerate(((260, 1), (520, 1), (1400, -1), (1680, -1))):
            a = flick(t, c[1] + .1 + i * .4, i) * (1 - ss(ill - .2, ill + .5, t)); up = 8 * sin(t * 5 + i)
            if a > .02:
                with b.at(x, G - 6, 4.4 if i in (0, 3) else 3.9): person(b, 0, 0, 100, 'blue', None, 0, a, look=d * .9, sad=True); b.board([(-13, -96), (13, -96), (13, -128), (-13, -128)]); b.tube([(-17, -95), (17, -95)], 'blue', 2.6, a); b.tube([(-10, -96), (-11, -122), (11, -122), (10, -96)], 'blue', 2.6, a, smooth=False); b.board([(d * 12, -72), (d * 28, -72), (d * 28, -36), (d * 15, -36)]); b.tube([(d * 11, -66), (d * 24, -72 + up * .15), (d * 38, -80 + up * .3)], 'blue', 2.6, a)
        if t > ill + 1.: a = min(1, (t - ill - 1.) / 1.2); b.rect(1500, 300, 120, 170, 'amber', 6, a * .9, 4); b.tube([(1560, 304), (1560, 466)], 'amber', 4, a * .8); b.tube([(1504, 385), (1616, 385)], 'amber', 4, a * .8); b.text('Halle, 1918', 1560, 560, 60, 'white', 'tube', flick(t, s.w(1, 'Halle'), 5, .9))
        return
    p = s.w(2, 'paradise') - .3; beard(b, 330, 660, 1.1, t, 'hilbert', flick(t, c[2] - .1, 3)); b.text('David Hilbert', 330, 170, 70, 'mint', 'script', flick(t, c[2] + .3, 6), w=5)
    a = flick(t, p, 7); palm(b, 760, G - 6, 1.05, t, flick(t, c[2] + 1.2, 1)); palm(b, 1790, G - 6, .95, t + 2, flick(t, c[2] + 1.8, 2)); b.tube([(900, G - 6), (900, 470), (1010, 280), (1270, 230), (1530, 280), (1640, 470), (1640, G - 6)], 'pink', 11, flick(t, p - .4, 4)); b.text('Paradise', 1270, 400, 150, 'yellow', 'script', a, w=8); beard(b, 1270, 760, .82, t, 'cantor', flick(t, s.w(2, 'Cantor') - .1, 9))
@shot
def between(s, t, b):
    b.T = t; c = [s.c(i) for i in range(3)]
    if t < c[1] - .2:
        q = s.c(0, 1); [door(b, 180 + i * 130, G - 14, 300 * (1 - .13 * i), i + 1, 'pink', 1.) for i in range(4)]; [lampman(b, 1330 + i * 200, G - 10, 380 - i * 40, 5 + i, t, 1., False, -.6) for i in range(3)]; a = flick(t, q - .8, 4); b.text('<', 760, 610, 170, 'yellow', 'tube', a); b.text('<', 1180, 610, 170, 'yellow', 'tube', a); g = .5 + .5 * sin(t * 2.1); b.text('?', 965, 660, 330, 'cyan', 'tube', flick(t, q - .5, 6) * (.25 + .75 * (r_(9, int(t * 9)).random() > .3))); return
    if t < c[2] - .2:
        k = s.c(1, 1)
        if t < k - .1:
            with b.at(960, 560): b.board([(-420, -260), (420, -260), (420, 210), (-420, 210)]); b.tube([(0, -210), (-200, -262), (-420, -230), (-420, 200), (-200, 168), (0, 220), (200, 168), (420, 200), (420, -230), (200, -262), (0, -210)], 'cyan', 9, 1., False); b.tube([(0, -210), (0, 220)], 'cyan', 7, 1.); [b.tube([(-370, -170 + i * 52), (-60, -160 + i * 52)], 'white', 5, .75) for i in range(6)]; [b.tube([(60, -160 + i * 52), (370, -170 + i * 52)], 'white', 5, .75) for i in range(2)]; b.text('?', 215, 130, 150, 'pink', 'tube', flick(t, c[1] + 1.8, 3))
            return
        n = int((t - k) / .85) % 2; b.text('yes', 560, 520, 230, 'green', 'script', 1. if n == 0 else 0, w=10); b.text('有', 560, 740, 130, 'green', 'zh', 1. if n == 0 else 0, w=7); b.text('no', 1360, 520, 230, 'red', 'script', 1. if n else 0, w=10); b.text('没有', 1360, 740, 130, 'red', 'zh', 1. if n else 0, w=7); b.ring(960, 520, 70, 70, 'white', 7, 1.); q = -2.5 if n == 0 else -.64; b.tube([(960, 520), (960 + 118 * cos(q), 520 + 118 * sin(q))], 'yellow', 16, 1.); return
    clerk(b, 960, 640, 1.25, t, s.talk(t), .8 if t > s.e(2) else 0, .5, 'cup', brow=1. if t > s.e(2) else 0)
@shot
def end(s, t, b):
    b.T = t; b.dawn = .30 * ss(0, 6, t); b.amb = 2.; c = [s.c(0), s.c(0, 1), s.c(1)]
    with b.at(730, 330, .82): sign(b, 0, 0, 1., t)
    door(b, 1500, G - 8, 470, 1, 'green', 1.); b.text('Come in', 1500, 210, 100, 'green', 'script', flick(t, s.w(0, 'come') - .1, 5), w=6)
    u = ss(c[2] - .9, c[2] + .3, t); q = s.e(1) + .2; bk = ss(q + .2, q + 1.4, t)
    if t < c[2] - .4: v = ss(.2, 2.4, t); person(b, lerp(700, 1500, v), G - 14, 330, 'orange', t * 9 if v < 1 else None, 2, 1., look=.8, case=True)
    if u > 0: lampman(b, lerp(-260, 1235, u) - 40 * bk, G + 6, 400, 41, t, 1., True, .9, t * 5 if u < 1 else None, 'green', -1)
@shot
def credit(s, t, b):
    b.T = t; b.dawn = .30; b.amb = 2.; b.text('Uio', 590, 400, 230, 'cyan', 'script', flick(t, .3, 2), w=10); b.dot(850, 350, 13, 'yellow', flick(t, .6, 3)); b.text('Claude', 1230, 400, 230, 'orange', 'script', flick(t, .8, 4), w=10); q = s.e(0) - .2; no = 1. if t < q else 0 if t > q + .5 else float(r_(4, int(t * 20)).random() > .5)
    b.text('No', 700, 680, 140, 'pink', 'script', flick(t, 1.2, 5) * no, w=7); b.text('Vacancy', 1080, 680, 140, 'pink', 'script', flick(t, 1.3, 6), w=7)

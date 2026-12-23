"""The studio: a host, a contestant, a goat, some experts, and one function for each shot. The picture is 1440 by 1080."""
from tube import *
import games
FY = 850; CX = 720; Z = lambda s_: s_
CAR, PICK, STAY = games.doors(); BIRTH, SAME = games.birthdays(); ILL, POS = games.patients()
# ---------------------------------------------------------------- the set
def stripes(b, cx=720, cy=1130, t=0., cols=('rust', 'orange', 'mustard', 'cream', 'mustard', 'orange', 'rust', 'brown'), r0=1330, step=92, bg='brown'):
    b.box(0, 0, PW, PH, bg); [b.ell(cx, cy, r0 - i * step, c=c) for i, c in enumerate(cols)]; b.ell(cx, cy, r0 - len(cols) * step, c='dark')
def rays(b, cx, cy, t, c1='orange', c2='rust', n=16):
    b.box(0, 0, PW, PH, c1)
    for i in range(n): a = 2 * pi * i / n + t * .18; q = 2 * pi / n / 2; b.fill([(cx, cy), (cx + 1500 * cos(a), cy + 1500 * sin(a)), (cx + 1500 * cos(a + q), cy + 1500 * sin(a + q))], c2, smooth=False)
def floor(b, c='rust', y=FY - 40): b.box(0, y, PW, PH - y, c); [b.fill([(CX + (i - 7) * 60, y), (CX + (i - 7 + .5) * 60, y), (CX + (i - 7 + .5) * 260, PH), (CX + (i - 7) * 260, PH)], 'brown', a=.35, smooth=False) for i in range(15)]; b.box(0, y - 6, PW, 12, 'mustard')
def bulbs(b, x, y, w, h, t, n=7, m=5, r=11, sp=6.):
    P = [(x + w * i / n, y) for i in range(n)] + [(x + w, y + h * i / m) for i in range(m)] + [(x + w - w * i / n, y + h) for i in range(n)] + [(x, y + h - h * i / m) for i in range(m)]; [b.bulb(px, py, r, (i + int(t * sp)) % 3 != 0) for i, (px, py) in enumerate(P)]
def curtain(b, u, t):
    """u = 1 is closed."""
    for d in (-1, 1):
        x0 = 0 if d < 0 else PW; w = 760 * u + 60 * (1 - u); n = 9
        for i in range(n): a, c_ = x0 - d * w * i / n, x0 - d * w * (i + 1) / n; k = 10 * sin(t * 1.4 + i); b.fill([(a, 0), (c_, 0), (c_ + k, PH), (a + k, PH)], 'magenta' if i % 2 else (168, 34, 84), smooth=False)
        b.box(x0 - (w if d > 0 else 0), 0, w, 20, 'mustard') if 0 else 0
    [b.fill([(i * 160 - 20, 0), (i * 160 + 160, 0), (i * 160 + 140, 96), (i * 160 + 70, 132), (i * 160, 96)], 'magenta' if i % 2 else (188, 40, 94)) for i in range(9)]; b.line([(0, 96), (PW, 96)], 0.1, 'mustard')
def crowd(b, t, y=1010, up=0., seed=0):
    """The backs of the audience's heads."""
    g = r_(31, seed)
    for i in range(13): x = -20 + i * 124 + g.uniform(-16, 16); h = g.uniform(52, 70); q = 10 * abs(sin(t * 5 + i)) * up; b.ell(x, y - q, h, h * 1.1, (30, 16, 12)); g.random() > .5 and b.ell(x, y - q - h * .3, h * 1.15, h * .95, (38, 20, 14)); up > .3 and [b.ell(x + d * 58, y - 74 - 36 * abs(sin(t * 9 + i * 1.7)), 17, 24, (38, 20, 14)) for d in (-1, 1)]
def applause(b, x, y, on, k=1.):
    with b.at(x, y, k): b.box(-172, -52, 344, 104, 'black', 14); b.box(-162, -42, 324, 84, 'red' if on else (70, 18, 14), 8); b.text('APPLAUSE', 0, -2, 46, 'white' if on else 'rust'); b.text('鼓掌', 0, 32, 30, 'yellow' if on else 'rust', 'zh'); on and b.glow(0, 0, 260, 'red', .32)
# ---------------------------------------------------------------- puppets
def eyes(b, x, y, r, look=(0, 0), blink=False, gap=1.02, lid=0., c='pink'):
    for d in (-1, 1):
        X = x + d * r * gap; b.ell(X, y, r, c='white'); b.ring(X, y, r, w=2.5, c='dark', a=.5); b.ell(X + look[0] * r * .42, y + look[1] * r * .4, r * .36, c='black'); b.ell(X + look[0] * r * .42 - r * .12, y + look[1] * r * .4 - r * .14, r * .11, c='white')
        if blink or lid > 0: q = 1. if blink else lid; b.c.save(); b.c.clipPath(b.oval(X, y, r * 1.04, r * 1.04), skia.ClipOp.kIntersect, True); b.box(X - r * 1.1, y - r * 1.1, r * 2.2, r * 2.2 * q, c, felt=True, shade=False); b.c.restore(); b.line([(X - r, y - r + 2 * r * q), (X + r, y - r + 2 * r * q)], 3, 'dark', .6)
def mouth(b, w, m, c, tongue=True, lip='red', sad=False):
    """A puppet's mouth: the whole lower jaw goes down. Drawn at the origin, w wide, open by m."""
    if m > .06: b.fill([(-w, 0), (-w * .55, -w * .10), (0, -w * .13), (w * .55, -w * .10), (w, 0), (w * .74, w * 1.1 * m), (0, w * 1.45 * m), (-w * .74, w * 1.1 * m)], (74, 12, 20)); tongue and b.ell(0, w * 1.0 * m, w * .46, w * .34 * m, 'red')
    q = 1 if m > .06 or sad else -2.2; b.line([(-w, 0), (-w * .5, -w * .10 * q), (0, -w * .13 * q), (w * .5, -w * .10 * q), (w, 0)], 5, 'dark')
def arm(b, P, w, c, hand='pink'): b.line(P, w + 4, 'dark', .35); b.line(P, w, c); x, y = P[-1]; b.ell(x, y, w * .72, w * .66, hand, felt=True, shade=False)
def host(b, x, y, k, t, talk=0., look=(0, 0), hand=None, mood=0, d=1):
    """Hair, sequins, teeth, and a microphone as long as a fishing rod."""
    bl = (t % 3.4) < .13; bob = 5 * sin(t * 2.2) + 9 * talk
    with b.at(x, y - bob, k * d, k):
        b.fill([(-150, 330), (-164, 60), (-110, -22), (0, -44), (110, -22), (164, 60), (150, 330)], 'magenta', felt=True); g = r_(int(t * 6), 3); q = r_(8); P = q.uniform(-1, 1, (90, 2)); [b.ell(px * 140, 150 + py * 170, 5, c='pink' if (i * 7 + int(t * 6)) % 5 else 'white') for i, (px, py) in enumerate(P) if abs(px) < .5 + .4 * (py + 1) / 2]; b.fill([(-60, -36), (0, 120), (60, -36), (0, -10)], 'white', smooth=False); [b.fill([(e * 14, 0), (e * 74, -46), (e * 116, 30), (e * 40, 130)], (150, 24, 74), felt=True, smooth=False) for e in (-1, 1)]; b.ell(0, 26, 17, 15, 'mustard'); b.fill([(-16, 26), (-62, 0), (-62, 54)], 'mustard'); b.fill([(16, 26), (62, 0), (62, 54)], 'mustard')
        b.fill([(-176, -110), (-214, -250), (-150, -400), (0, -450), (150, -400), (214, -250), (176, -110), (120, -70), (-120, -70)], 'yellow', felt=True); [b.line([(e * 60, -430), (e * 150, -330), (e * 176, -160)], 7, 'mustard', .8) for e in (-1, 1)]; b.fill([(-30, -60), (-30, 10), (30, 10), (30, -60)], 'pink', felt=True, shade=False); h = -190 - 6 * talk
        b.fill([(-116, h - 60), (-88, h - 128), (0, h - 146), (88, h - 128), (116, h - 60), (112, h + 52), (66, h + 118 + 34 * talk), (0, h + 134 + 40 * talk), (-66, h + 118 + 34 * talk), (-112, h + 52)], 'pink', felt=True)
        with b.at(0, h + 42): mouth(b, 72, .12 + .80 * talk if talk > .05 else .0, 'pink'); talk > .05 and b.box(-46, -9, 92, 13, 'white', 5)
        eyes(b, 0, h - 40, 37, look, bl, 1.05, 0., (120, 190, 220)); [b.line([(e * 14, h - 92 - 5 * mood), (e * 44, h - 104 - 14 * mood), (e * 76, h - 88 - 4 * mood)], 8, 'rust') for e in (-1, 1)]; [b.line([(e * (30 + 20 * i), h - 72), (e * (32 + 24 * i), h - 88)], 5, 'black') for e in (-1, 1) for i in range(3)]; b.ell(0, h + 8, 17, 15, 'red', felt=True, shade=False); [b.ell(e * 84, h + 34, 20, 13, 'magenta', a=.45) for e in (-1, 1)]; [b.ell(e * 122, h + 30, 13, 22, 'mustard') for e in (-1, 1)]
        b.fill([(-120, h - 90), (-96, h - 178), (0, h - 196), (96, h - 178), (120, h - 90), (60, h - 134), (-20, h - 128), (-70, h - 140)], 'yellow', felt=True); hx, hy = hand or (96, 96); arm(b, [(-140, 30), (-196, 130), (-120, 190)], 44, 'magenta'); mx, my = (88, h + 74) if hand is None else (hx - 8, hy); arm(b, [(140, 30), (206, 140 if hy > -40 else 60), (hx + 20, hy + 20)], 44, 'magenta')
        if hand is None: b.line([(116, 116), (70, h + 92)], 6, 'silver'); b.ell(68, h + 86, 13, 17, 'black')
def contestant(b, x, y, k, t, look=(0, 0), talk=0., mood=0., d=1, arms=0.):
    bl = ((t + 1.1) % 3.0) < .13
    with b.at(x, y - 4 * sin(t * 2.6) - 16 * hop((t * 2.5) % 1) * (mood > .8), k * d, k):
        b.fill([(-118, 330), (-128, 70), (-84, 0), (0, -16), (84, 0), (128, 70), (118, 330)], 'avocado', felt=True); b.line([(0, 0), (0, 320)], 5, 'dark', .5); [b.ell(12, 60 + i * 60, 8, c='mustard') for i in range(4)]; b.fill([(-54, -14), (0, 46), (54, -14)], 'cream', smooth=False); h = -124; [b.ell(e * 96, h - 30, 48, 62, 'rust', felt=True) for e in (-1, 1)]; b.ell(0, h - 96, 112, 74, 'rust', felt=True)
        b.fill([(-98, h - 40), (-74, h - 104), (0, h - 118), (74, h - 104), (98, h - 40), (90, h + 62), (0, h + 104 + 30 * talk), (-90, h + 62)], (96, 176, 206), felt=True)
        with b.at(0, h + 44): mouth(b, 46, .1 + .8 * talk if talk > .05 else .34 if mood > .8 else 0., 'blue', sad=mood < .1)
        eyes(b, 0, h - 24, 33, look, bl, 1.12, 0, (96, 176, 206)); [b.ring(e * 37, h - 24, 42, w=7, c='brown') for e in (-1, 1)]; b.line([(-6, h - 26), (6, h - 26)], 7, 'brown'); [b.line([(e * 16, h - 80 - 6 * mood), (e * 60, h - 82 - 12 * mood * 1 + (10 if mood < 0 else 0))], 7, 'brown') for e in (-1, 1)]; b.ell(0, h + 12, 13, 12, 'orange', felt=True, shade=False); [b.line([(e * 104, 40), (e * (150 + 20 * arms), 110 - 130 * arms), (e * (96 + 50 * arms), 170 - 300 * arms)], 36, 'avocado') for e in (-1, 1)]; [b.ell(e * (96 + 50 * arms), 170 - 300 * arms, 24, 22, (96, 176, 206), felt=True, shade=False) for e in (-1, 1)]
def goat(b, x, y, k, t, look=(.2, 0), chew=True, d=1, shades=False, hat=False, body=True, blink=None, happy=0.):
    """The only one who came without an opinion."""
    bl = ((t + .6) % 4.1) < .15 if blink is None else blink; q = sin(t * 7) if chew else 0
    with b.at(x, y, k * d, k):
        if body: b.fill([(-104, 330), (-130, 120), (-94, 20), (0, -10), (94, 20), (130, 120), (104, 330)], 'white', felt=True); [b.line([(-60 + i * 24, 70 + 50 * (i % 2)), (-54 + i * 24, 100 + 50 * (i % 2)), (-62 + i * 24, 124 + 50 * (i % 2))], 5, 'silver') for i in range(6)]; b.box(-64, 10, 128, 20, 'red', 9); b.ell(0, 40, 18, c='mustard'); b.line([(0, 40), (0, 54)], 4, 'dark')
        h = -118; [b.fill([(e * 34, h - 96), (e * 60, h - 176), (e * 116, h - 214), (e * 100, h - 160), (e * 74, h - 92)], 'tan', felt=True) for e in (-1, 1)]; [b.line([(e * (48 + 13 * i), h - 122 - 22 * i), (e * (76 + 11 * i), h - 116 - 24 * i)], 4, 'brown', .6) for e in (-1, 1) for i in range(3)]; [b.fill([(e * 70, h - 74), (e * 132, h - 96), (e * 190, h - 54 + 8 * sin(t * 3)), (e * 140, h - 34), (e * 76, h - 44)], 'white', felt=True) for e in (-1, 1)]; [b.fill([(e * 92, h - 72), (e * 134, h - 82), (e * 168, h - 56 + 8 * sin(t * 3)), (e * 132, h - 48)], 'pink') for e in (-1, 1)]
        b.fill([(-30 + 5 * q, h + 96), (30 + 5 * q, h + 96), (16 + 9 * q, h + 176), (4 + 9 * q, h + 196), (-14 + 9 * q, h + 172)], 'silver', felt=True); b.fill([(-54 + 9 * q, h + 60), (54 + 9 * q, h + 60), (44 + 9 * q, h + 112 + 5 * abs(q)), (0 + 9 * q, h + 126 + 5 * abs(q)), (-44 + 9 * q, h + 112 + 5 * abs(q))], 'white', felt=True); b.fill([(-88, h - 70), (-60, h - 112), (0, h - 122), (60, h - 112), (88, h - 70), (74, h + 30), (62, h + 84), (0, h + 100), (-62, h + 84), (-74, h + 30)], 'white', felt=True); b.fill([(-48, h + 34), (0, h + 22), (48, h + 34), (40, h + 78), (0, h + 90), (-40, h + 78)], 'pink', felt=True, shade=False); [b.ell(e * 18, h + 46, 6, 8, 'magenta') for e in (-1, 1)]; b.line([(-40 + 5 * q, h + 74 - 6 * happy), (0 + 4 * q, h + 84 + 6 * happy), (40 + 5 * q, h + 74 - 6 * happy)], 5, 'dark'); [b.line([(-14 + 12 * i, h - 116), (-20 + 14 * i, h - 92), (-10 + 10 * i, h - 78)], 11, 'silver') for i in range(3)]
        if chew: b.line([(38 + 7 * q, h + 78), (70 + 9 * q, h + 92), (92 + 14 * q, h + 78)], 5, 'green'); b.ell(96 + 14 * q, h + 74, 11, c='yellow')
        for e in (-1, 1):
            X = e * 44; b.ell(X, h - 36, 27, c='mustard'); b.ring(X, h - 36, 27, w=3, c='dark', a=.5); b.box(X - 15 + look[0] * 8, h - 41 + look[1] * 8, 30, 11, 'black', 5)
            if bl: b.c.save(); b.c.clipPath(b.oval(X, h - 36, 28, 28), skia.ClipOp.kIntersect, True); b.box(X - 30, h - 66, 60, 60, 'white', felt=True, shade=False); b.c.restore()
        if shades: b.fill([(-84, h - 62), (-8, h - 58), (-14, h - 18), (-44, h - 8), (-76, h - 20)], 'black'); b.fill([(84, h - 62), (8, h - 58), (14, h - 18), (44, h - 8), (76, h - 20)], 'black'); b.line([(-10, h - 50), (10, h - 50)], 8, 'black'); [b.line([(e * 60, h - 50), (e * 46, h - 28)], 5, 'white', .6) for e in (-1, 1)]
        if hat: b.fill([(-46, h - 104), (6, h - 236), (50, h - 100), (0, h - 92)], 'magenta', smooth=False); [b.ell(-10 + 14 * (i % 2), h - 126 - 26 * i, 8, c='yellow') for i in range(4)]; b.ell(6, h - 238, 15, c='yellow')
def guest(b, x, y, k, t, i, look=(0, 0), hat=True, talk=0., mood=0, board=False, body=True):
    """Anybody at all: i decides who."""
    g = r_(i, 71); c = ('orange', 'purple', 'green', 'teal', 'red', 'mustard', 'blue', 'pink')[int(g.integers(0, 8))]; cl = ('cream', 'teal', 'rust', 'navy', 'avocado', 'purple')[int(g.integers(0, 6))]; hr = ('brown', 'yellow', 'black', 'rust', 'silver')[int(g.integers(0, 5))]; w = g.uniform(.86, 1.12); st = int(g.integers(0, 4)); bl = ((t + i * .37) % 3.3) < .13
    with b.at(x, y - 5 * sin(t * 3 + i), k * w, k):
        body and b.fill([(-96, 260), (-104, 70), (-66, 6), (66, 6), (104, 70), (96, 260)], cl, felt=True); st == 0 and b.ell(0, -118, 104, 84, hr, felt=True); st == 1 and [b.ell(e * 80, -70, 36, 66, hr, felt=True) for e in (-1, 1)]; b.fill([(-80, -70), (-58, -140), (0, -156), (58, -140), (80, -70), (66, 6), (0, 30 + 24 * talk), (-66, 6)], c, felt=True); st == 2 and b.fill([(-76, -96), (-50, -158), (20, -166), (76, -104), (30, -128), (-30, -122)], hr, felt=True); st == 3 and [b.line([(-20 + 20 * j, -148), (-34 + 30 * j, -186)], 9, hr) for j in range(3)]
        with b.at(0, -26): mouth(b, 34, .1 + .8 * talk if talk > .05 else 0., c, sad=mood < 0)
        eyes(b, 0, -82, 24, look, bl, 1.05, 0, c); g.random() > .6 and [b.ring(e * 25, -82, 30, w=5, c='dark') for e in (-1, 1)]; b.ell(0, -54, 11, 10, 'red' if c != 'red' else 'orange', felt=True, shade=False); mood < 0 and [b.line([(e * 8, -106), (e * 42, -120)], 7, 'dark') for e in (-1, 1)]
        if hat and not board: q = ('yellow', 'magenta', 'teal', 'orange')[i % 4]; b.fill([(-34, -146), (4, -232), (38, -146)], q, smooth=False); b.ell(4, -232, 11, c='white')
        if board: b.fill([(-96, -158), (0, -196), (96, -158), (0, -122)], 'black', smooth=False); b.box(-46, -156, 92, 24, 'black'); b.line([(0, -158), (70, -146), (74, -100)], 4, 'mustard'); b.ell(74, -96, 8, 14, 'mustard')
def doctor(b, x, y, k, t, talk=0., look=(0, 0), nod=0.):
    bl = (t % 3.6) < .13
    with b.at(x, y + 8 * nod, k):
        b.fill([(-130, 330), (-138, 70), (-90, 0), (90, 0), (138, 70), (130, 330)], 'white', felt=True); [b.fill([(e * 6, 10), (e * 52, -10), (e * 78, 50), (e * 12, 140)], 'silver', smooth=False) for e in (-1, 1)]; b.line([(-50, 0), (-60, 110), (0, 150), (60, 110), (50, 0)], 8, 'black'); b.ell(0, 156, 18, c='silver'); h = -126; b.fill([(-92, h - 40), (-70, h - 110), (0, h - 124), (70, h - 110), (92, h - 40), (80, h + 64), (0, h + 98 + 28 * talk), (-80, h + 64)], 'green', felt=True); [b.ell(e * 88, h - 40, 26, 44, 'silver', felt=True) for e in (-1, 1)]; b.fill([(-46, h + 26), (0, h + 18), (46, h + 26), (30, h + 44), (0, h + 36), (-30, h + 44)], 'silver', felt=True, shade=False)
        with b.at(0, h + 52): mouth(b, 36, .1 + .8 * talk if talk > .05 else 0, 'green')
        eyes(b, 0, h - 24, 28, look, bl, 1.08, 0, 'green'); b.ell(0, h + 8, 12, 11, 'red', felt=True, shade=False); b.ell(0, h - 110, 24, c='silver'); b.ell(0, h - 110, 14, c='white'); b.line([(-80, h - 94), (0, h - 118), (80, h - 94)], 7, 'dark')
def car(b, x, y, k, t, driver=None, go=0., lights=1.):
    """Brand-new. Two doors, eight cylinders, orange."""
    with b.at(x, y + 3 * sin(t * 19) * go, k):
        driver and driver(); b.fill([(-330, 20), (-336, -50), (-300, -76), (-150, -92), (-96, -170), (80, -174), (160, -98), (310, -80), (344, -44), (340, 20)], 'orange', smooth=False); b.fill([(-330, 20), (-336, -50), (-300, -76), (-150, -92), (310, -80), (344, -44), (340, 20)], 'orange', smooth=False); b.fill([(-120, -96), (-82, -156), (-14, -158), (-14, -96)], (178, 214, 220), a=.55 if driver else 1., smooth=False); b.fill([(4, -96), (4, -158), (70, -160), (130, -96)], (178, 214, 220), a=.35 if driver else 1., smooth=False); b.box(-336, -34, 678, 13, 'white'); b.box(-336, -16, 678, 7, 'mustard'); b.line([(-6, -92), (-10, 14)], 4, 'rust'); b.box(20, -76, 40, 9, 'silver', 4); b.box(320, -8, 40, 17, 'silver', 6); b.box(-352, -8, 40, 17, 'silver', 6); b.ell(326, -50, 15, 17, 'white'); lights and b.glow(340, -50, 110, 'yellow', .55); b.box(-338, -60, 14, 24, 'red', 3)
        for X in (-208, 214): b.ell(X, 24, 62, c='black'); b.ell(X, 24, 34, c='silver'); [b.line([(X, 24), (X + 30 * cos(a + t * 12 * go), 24 + 30 * sin(a + t * 12 * go))], 6, 'grey') for a in np.linspace(0, 2 * pi, 6)[:-1]]; b.ell(X, 24, 9, c='red')
def door(b, x, y, w, h, n, op=0., inside=None, hot=0., t=0., lab=True):
    """A door that slides up; whoever is behind it is drawn by inside()."""
    b.box(x - w / 2 - 26, y - h - 26, w + 52, h + 26, 'brown', 16); b.box(x - w / 2 - 15, y - h - 15, w + 30, h + 15, 'mustard' if hot <= 0 else 'yellow', 10); b.box(x - w / 2, y - h, w, h, (58, 24, 40)); [b.fill([(x - w / 2 + i * w / 6, y - h), (x - w / 2 + (i + .5) * w / 6, y - h), (x - w / 2 + (i + .5) * w / 6, y), (x - w / 2 + i * w / 6, y)], (84, 34, 58), smooth=False) for i in range(6)]
    b.c.save(); b.c.clipRect(skia.Rect.MakeLTRB(x - w / 2, y - h, x + w / 2, y)); inside and op > .01 and inside(); H_ = h * (1 - op)
    if op < .995: q = y - h * op - 0; b.box(x - w / 2, y - h - h * op, w, h, ('teal', 'purple', 'red')[(n - 1) % 3]); [b.ring(x, y - h * .5 - h * op, w * (.40 - .09 * i), w * (.40 - .09 * i), 11, ('mustard', 'orange', 'cream')[i % 3]) for i in range(3)]; b.ell(x, y - h * .5 - h * op, w * .20, c='white'); b.text(str(n), x, y - h * .5 - h * op + w * .13, w * .36, 'rust', 'big')
    b.c.restore(); hot > 0 and bulbs(b, x - w / 2 - 14, y - h - 14, w + 28, h + 10, t, 5, 6, 9)
def three(b, t, op=(0, 0, 0), ins=(None, None, None), hot=None, y=FY - 40, w=280, h=440): [door(b, CX + (i - 1) * 430, y, w, h, i + 1, op[i], ins[i], 1 if hot == i else 0, t) for i in range(3)]
def sign_(b, x, y, tx, zh, z=90, c='yellow', a=1., rot=0., out='dark', k=1.):
    if k > .01:
        with b.at(x, y, k, rot=rot): b.text(tx, 0, 0, z, c, 'big', a, out=out, drop='rust'); zh and b.text(zh, 0, z * .95, z * .72, 'white', 'zh', a, out=out, ow=.10)
def score_(b, x, y, n, lab, zh, c='orange', w=330):
    b.box(x - w / 2, y - 100, w, 200, 'black', 20); b.box(x - w / 2 + 10, y - 90, w - 20, 118, (30, 20, 16), 12); b.text(f'{n}', x, y + 8, 116, c, 'disp'); b.glow(x, y - 34, w * .5, c if c in RGB else 'orange', .16); b.text(lab, x, y + 58, 32, 'cream', 'disp'); b.text(zh, x, y + 96, 36, 'yellow', 'zh')
# ---------------------------------------------------------------- the shots
SCENES = {}
def shot(f): SCENES[f.__name__] = f; return f
def bars(b, t):
    for i, c in enumerate(('white', 'yellow', (60, 200, 200), 'green', 'magenta', 'red', 'navy')): b.box(i * PW / 7, 0, PW / 7 + 1, 800, c)
    b.box(0, 800, PW, 280, 'black'); b.ell(CX, 430, 310, c='cream'); b.ring(CX, 430, 310, w=14, c='black'); goat(b, CX, 560, 1.22, t, chew=True, body=False); b.box(CX - 330, 830, 660, 130, 'cream', 16); b.text('PLEASE STAND BY', CX, 896, 62, 'dark'); b.text('请稍候', CX, 944, 40, 'rust', 'zh')
@shot
def hook(s, t, b):
    on = s.c(0) - .5
    if t < .55: b.off = 1 - t / .55
    if t < on: b.tape = .08 + .9 * ss(on - .28, on - .05, t); bars(b, t); return
    T = t - on; b.tape = 1 - ss(0, .3, T); stripes(b); floor(b); applause(b, 1190, 170, (T * 2.2) % 1 < .7); host(b, CX, 610 + 420 * (1 - ss(.1, .7, T)), 1.18, t, s.talk(t), (.3 * sin(t * 1.3), 0), None if t < s.c(0, 1) + 1 else (210, -70), .6); curtain(b, 1 - ss(0, .8, T), t); crowd(b, t, up=ss(.3, .8, T) * (1 - ss(2.2, 3., T)))
@shot
def title(s, t, b):
    z = t * 420
    for i in range(14, -1, -1): r = (i * 130 + z % 910) ; b.ell(CX, 560, max(r, 1), c=('rust', 'orange', 'mustard', 'cream', 'magenta', 'purple', 'teal')[(i - int(z // 910) * 7) % 7])
    k = back(.1, .8, t); k2 = back(.5, 1.2, t); sign_(b, CX, 330, 'Behind', None, 200, 'white', k=k, rot=-.05); sign_(b, CX, 560, 'Door Three', None, 200, 'yellow', k=k2, rot=-.05); k3 = back(1.0, 1.6, t); k3 > .01 and sign_(b, CX, 730, '三号门后', None, 1, k=0) ; 
    if k3 > .01:
        with b.at(CX, 736, k3, rot=-.05): b.text('三号门后', 0, 0, 130, 'white', 'zh', out='dark', ow=.10, drop='rust')
    x = lerp(-260, 1700, ss(1.4, s.dur + .4, t)); goat(b, x, 950 - 26 * abs(sin(t * 7)), .86, t, (.9, 0), True); bulbs(b, 26, 26, PW - 52, PH - 52, t, 14, 10, 12)
def think(b, x, y, k, tx, zh, c='white'):
    if k > .01:
        with b.at(x, y, k): [b.ell(px, py, r, c='white') for px, py, r in ((-90, 0, 70), (0, -34, 86), (90, 0, 70), (0, 30, 84), (-150, 110, 20), (-176, 150, 12))]; b.text(tx, 0, 8, 74, 'rust', 'big'); b.text(zh, 0, 60, 40, 'teal', 'zh')
@shot
def doors(s, t, b):
    c = [s.c(i) for i in range(5)]; stripes(b); floor(b); g3 = lambda: goat(b, CX + 430, 700, .86, t, (-.6, 0)); o3 = s.w(1, 'open') - .1; op3 = ss(o3, o3 + .7, t)
    if t < c[1] - .1:
        three(b, t); a, g = s.w(0, 'car') - .3, s.w(0, 'goats') - .3
        for i, (x, q, f) in enumerate(((CX - 430, a, lambda: car(b, 0, 18, .36, t, lights=0)), (CX, g, lambda: goat(b, 0, 60, .55, t, body=False)), (CX + 430, g + .18, lambda: goat(b, 0, 60, .55, t + 1, body=False)))):
            k = back(q, q + .45, t)
            if k > .01:
                with b.at(x, 190, k, rot=.05 * sin(t * 2 + i)): b.box(-150, -100, 300, 200, 'cream', 22); b.box(-138, -88, 276, 176, 'teal' if i == 0 else 'avocado', 14); f()
        host(b, 1290, 790, .62, t, s.talk(t), (-.7, -.4), (-190, -60), .3, 1) if 0 else crowd(b, t); return
    hot = 0 if t > s.w(1, 'one') - .2 else None
    if t < c[2] - .1: three(b, t, (0, 0, op3), (None, None, g3), hot); k = ss(c[1] - .1, c[1] + .5, t); contestant(b, lerp(-200, 500, k), 830, .62, t, (-.7, -.3) if t < o3 else (.9, 0), mood=.3 if t < o3 else -.2); host(b, 940, 800, .66, t, s.talk(t), (-.6, 0) if t < o3 else (.8, 0), None if t < o3 - .4 else (200, -40), .5); crowd(b, t, up=ss(o3 + .3, o3 + .6, t) * (1 - ss(o3 + 1.3, o3 + 1.8, t))); return
    if t < c[3] - .1:
        q = s.e(2) + .1; rays(b, CX, 540, t, 'purple', (108, 50, 132)); host(b, 400, 700, 1.12, t, s.talk(t), (.9, 0), None, .8); contestant(b, 1040, 730, 1.12, t, (-.8, 0) if t < q else (.7 * sin(t * 2.4), -.7), mood=.2 if t < q else -.5); think(b, 1180, 230, back(q + .1, q + .5, t), '2 ?', '换吗？'); return
    if t < c[4] - .1:
        three(b, t, (0, 0, 1), (None, None, g3), 0); f = s.w(3, 'fifty-fifty') if any(x[0].lower().strip('.,') == 'fifty-fifty' for x in s.lines[3]['words']) else s.c(3, 1) + 1.
        for i, x in enumerate((CX - 430, CX)): k = back(f - .3 + .2 * i, f + .2 + .2 * i, t); sign_(b, x, 200, '50%', None, 130, 'white', k=k)
        crowd(b, t); [guest(b, 260 + 300 * i, 1010, .62, t, 40 + i, (0, -.6), False, s.talk(t + i * .2) * .7) for i in range(4)]; return
    k = back(c[4] - .05, c[4] + .3, t); rays(b, CX, 500, t * 3, 'red', 'orange'); sign_(b, CX, 560, 'SWITCH!', None, 250, 'yellow', k=k, rot=-.06); 
    if k > .01:
        with b.at(CX, 800, k, rot=-.06): b.text('换！', 0, 0, 170, 'white', 'zh', out='dark', ow=.09, drop='rust')
    bulbs(b, 40, 40, PW - 80, PH - 80, t, 12, 9, 13, 10)
def marilyn(b, x, y, k, t, look=(0, 0), smile=0.):
    """The columnist, calm."""
    bl = (t % 3.7) < .13
    with b.at(x, y + 3 * sin(t * 1.6), k): b.fill([(-150, 330), (-150, 70), (-94, 0), (94, 0), (150, 70), (150, 330)], 'navy', felt=True); [b.ell(-44 + 22 * i, 16 + 10 * (2 - abs(i - 2)), 9, c='white') for i in range(5)]; h = -126; b.fill([(-140, h + 70), (-150, h - 60), (-96, h - 150), (0, h - 172), (96, h - 150), (150, h - 60), (140, h + 70), (80, h + 96), (-80, h + 96)], 'brown', felt=True); b.fill([(-88, h - 40), (-66, h - 104), (0, h - 116), (66, h - 104), (88, h - 40), (74, h + 62), (0, h + 94), (-74, h + 62)], 'skin', felt=True); b.fill([(-94, h - 40), (-70, h - 120), (10, h - 130), (92, h - 60), (30, h - 86), (-40, h - 80)], 'brown', felt=True); b.line([(-34, h + 46 - 4 * smile), (0, h + 56 + 6 * smile), (34, h + 46 - 4 * smile)], 7, 'red'); eyes(b, 0, h - 18, 27, look, bl, 1.12, .16, 'skin'); b.ell(0, h + 18, 11, 10, 'pink', felt=True, shade=False)
@shot
def letters(s, t, b):
    c = [s.c(i) for i in range(2)]; ten, phd, right = s.c(0, 1), c[1], s.c(1, 1); stripes(b, bg='navy', cols=('teal', 'blue', 'purple', 'magenta', 'orange', 'mustard')); b.box(0, 800, PW, 280, 'brown'); b.box(0, 790, PW, 22, 'tan'); pile = ss(ten, right, t)
    marilyn(b, CX, 640, 1.15, t, (.5 * sin(t * .9), -.5 if ten < t < right else 0), ss(right, right + .4, t))
    with b.at(330, 700, 1., rot=-.12): b.box(-120, -160, 240, 310, 'cream', 6); b.box(-120, -160, 240, 74, 'red'); b.text('1990', 0, -106, 60, 'white'); b.text('SWITCH', 0, -10, 52, 'dark', 'big'); b.text('换', 0, 66, 70, 'rust', 'zh'); [b.line([(-90, 96 + 16 * i), (90, 96 + 16 * i)], 4, 'grey') for i in range(3)]
    g = r_(55)
    for i in range(170):
        t0 = ten + (i / 170) ** .8 * (right - ten); x, y1 = g.uniform(20, 1420), 960 - 250 * g.random() * (i / 170) ** .7 * (1 if abs(0) == 0 else 1); r0 = g.uniform(-1, 1)
        if abs(x - CX) < 250: y1 = max(y1, 880)
        if t > t0: u = min((t - t0) / .75, 1); y = lerp(-120, y1, u * u); q = r0 * .5 + (1 - u) * r0 * 5; b.at(x + 60 * sin(u * 6 + i) * (1 - u), y, .82, rot=q); b.box(-62, -40, 124, 80, 'white' if i % 3 else 'cream', 3); b.line([(-60, -38), (0, 10), (60, -38)], 3, 'grey', smooth=False); i % 4 == 0 and b.text('NO!', 0, 28, 30, 'red'); b.__exit__()
    if t > phd - .1:
        for i in range(5): k = ss(phd + i * .12, phd + .5 + i * .12, t); x = (130, 330, 1100, 1300, 0)[i] if i < 4 else 0; i < 4 and guest(b, x, 1130 - 330 * k + 40 * ss(right, right + .6, t) * 5, .82, t, 60 + i, (.8 if x < CX else -.8, -.3), False, abs(sin(t * 11 + i)) * (t < right), -1 if t < right else 0, board=True)
    k = back(right + .1, right + .5, t); sign_(b, CX, 220, 'RIGHT', '她是对的', 150, 'yellow', k=k, rot=-.04); f'{int(10000 * ss(ten, phd - .3, t)):,}'; t < right and t > ten and b.text(f'{int(10000 * ss(ten, phd - .3, t)):,}'.replace(',', ' '), CX, 180, 120, 'white', out='dark', ow=.09); phd < t < right and b.text('~1 000 PhD', 1130, 300, 64, 'yellow', out='dark', ow=.10)
@shot
def thousand(s, t, b):
    c = [s.c(i) for i in range(4)]; g3 = lambda: goat(b, CX + 430, 700, .86, t, (-.6, 0))
    if t < c[1] - .1:
        b.box(0, 0, PW, PH, 'navy'); a = s.c(0, 0) + .6; e = s.w(0, 'nineteen') if any(x[0].lower().strip('.,') == 'nineteen' for x in s.lines[0]['words']) else c[1] - 3; n = int(1000 * min(max((t - a) / (e - a), 0), 1) ** 1.3); x0, y0, q = 104, 300, 24.8; b.box(76, 270, 1290, 542, 'black', 18)
        for i in range(n): u, v = i % 50, i // 50; X, Y = x0 + u * q + 8, y0 + v * q + 4; w = STAY[i]; b.box(X - 9, Y - 9, 18, 18, 'mustard' if w else 'orange' if 0 else ('mustard' if w else 'teal'), 4); (n - i) < 30 and b.glow(X, Y, 22, 'white', .5)
        score_(b, 400, 150, int(STAY[:n].sum()), 'STAY', '不换', 'yellow', 420); score_(b, 1040, 150, int((~STAY[:n]).sum()), 'SWITCH', '换', (90, 224, 210), 420); return
    stripes(b); floor(b); mv = s.w(2, 'moved') - .1; op = ss(s.w(2, 'opened') - .2, s.w(2, 'opened') + .5, t); o1 = s.w(3, 'won') - .6 if t >= c[3] - .1 else 99
    if t < c[3] - .1:
        three(b, t, (0, 0, op), (None, None, g3), 0); k1, k2 = back(s.w(1, 'three') - .5, s.w(1, 'three'), t), back(s.c(1, 1), s.c(1, 1) + .5, t); sign_(b, CX - 430, 215, '1/3', None, 130, 'white', k=k1); u = ss(mv, mv + .8, t)
        if k2 > .01: x = lerp(CX + 215, CX, u); w = lerp(330, 150, u); b.line([(x - w, 262), (x - w, 240), (x + w, 240), (x + w, 262)], 10, 'yellow', smooth=False); sign_(b, x, 200, '2/3', None, 150, 'yellow', k=k2 * (1 + .25 * hop((t - mv - .8) / .5)))
        host(b, 1290, 850, .6, t, s.talk(t), (-.6, -.2), None if t < c[2] else (-150, -70), .4) if t > c[2] - .2 and op < .3 else 0; crowd(b, t); return
    oo = ss(o1, o1 + .6, t); hug = ss(o1 + 1.0, o1 + 1.8, t); g1 = lambda: goat(b, CX, 720, 1.05, t, (-.4, .2), happy=1.); three(b, t, (0, 0, 0), y=FY - 40) if 0 else door(b, CX, FY - 40, 420, 640, 1, oo, g1, 1, t); contestant(b, lerp(240, 440, hug), 760, .98, t, (.9, 0), mood=-.5 if t < o1 + 1.2 else .6); t > o1 + .7 and sign_(b, CX, 130, 'A GOAT!', None, 110, 'white', k=back(o1 + .7, o1 + 1.1, t)); host(b, 1160, 780, .92, t, s.talk(t), (-.8, 0), None, .5); crowd(b, t, up=ss(o1 + .6, o1 + .9, t))
def seats(n=23): return [(CX + 560 * cos(2 * pi * i / n - pi / 2), 500 + 330 * sin(2 * pi * i / n - pi / 2)) for i in range(n)]
@shot
def party(s, t, b):
    c = [s.c(i) for i in range(4)]
    if t < c[1] - .1:
        rays(b, CX, 480, t, 'magenta', (176, 38, 96)); [b.line([(x, -10), (x + 40 * sin(x), 120 + 40 * sin(x * 3)), (x + 20, 210 + 50 * cos(x))], 7, ('yellow', 'teal', 'white')[i % 3]) for i, x in enumerate(range(60, 1440, 120))]; n = int(np.clip((t - .3) * 9, 0, 23)); P = [(108 + (i % 8) * 165 + (78 if (i // 8) % 2 else 0) + (80 if i > 15 else 0), 400 + (i // 8) * 205) for i in range(23)]; [guest(b, x, y - 40 * hop((t * 1.5 + i * .3) % 1), .62, t, i, (.5 * sin(t + i), .2)) for i, (x, y) in enumerate(P) if i < n]; sign_(b, CX, 170, 'Round Two', '第二轮', 110, 'yellow', k=back(.1, .5, t) * (1 - ss(s.c(0, 0) + 1.4, s.c(0, 0) + 1.7, t))); k = back(s.c(0, 0) + 1.8, s.c(0, 0) + 2.3, t); b.text('23', CX, 200, 170 * max(k, .01), 'white', out='dark', ow=.09); return
    b.box(0, 0, PW, PH, 'teal'); b.ell(CX, 500, 660, 430, (22, 110, 112)); P = seats()
    if t < c[3] - .1:
        one = t < c[2]; k = s.w(2, 'pairs') - .2; T = max(t - k, 0)
        L = [(0, j) for j in range(1, 23)] if one else [(i, j) for i in range(23) for j in range(i + 1, 23)]; n = int(np.clip((t - s.c(1, 1)) * 14, 0, 22)) if one else int(np.clip(T / 2.4, 0, 1) * 253) if t > k else 0; cols = ('yellow', 'white', 'orange', 'pink', 'mustard'); [b.line([P[i], P[j]], 3.2 if not one else 5, cols[(i + j) % 5], .8, False) for i, j in L[:n]]; [guest(b, x, y + 22, .36, t, i, (np.sign(CX - x) * .7, np.sign(500 - y) * .6), body=False) for i, (x, y) in enumerate(P)]
        if one: b.ring(*P[0], 62, 66, 9, 'red'); b.text('?', CX, 560, 190, 'white', 'big', ss(c[1], c[1] + .4, t), out='dark')
        else: b.text(str(n), CX, 545, 180, 'white', out='dark', ow=.10); b.text('pairs   对', CX, 620, 1, 'yellow') if 0 else 0; b.text('pairs', CX - 60, 625, 62, 'yellow', out='dark'); b.text('对', CX + 80, 625, 62, 'yellow', 'zh', out='dark')
        return
    a = c[3] + .3; e = s.c(3, 1) + .5; n = int(1000 * min(max((t - a) / (e - a), 0), 1)); b.box(0, 0, PW, PH, 'navy'); q = 24.8; b.box(76, 300, 1290, 512, 'black', 18); [b.box(104 + (i % 50) * q - 1, 322 + (i // 50) * 23.6 - 2, 18, 18, 'pink' if SAME[i] else (56, 66, 110), 4) for i in range(n)]; score_(b, CX, 160, int(SAME[:n].sum()), 'ONE CAKE', '一个蛋糕', 'pink', 460)
    if t > e + .3:
        k = back(e + .3, e + .9, t)
        with b.at(CX, 700, k): guest(b, -330, -10, .95, t, 3, (.8, .3), talk=.6 * abs(sin(t * 8))); guest(b, 330, -10, .95, t, 9, (-.8, .3), talk=.6 * abs(cos(t * 8))); goat(b, 0, -30, .8, t, (0, .6), hat=True); b.box(-190, 70, 380, 130, 'white', 20, felt=True); b.box(-190, 70, 380, 44, 'pink', 20); [b.ell(-160 + 46 * i, 116, 22, c='pink') for i in range(8)]; [(b.box(-96 + 60 * i, 20, 14, 54, ('yellow', 'orange', 'white', 'red')[i], 5), b.glow(-89 + 60 * i, 8, 34, 'yellow', .8), b.ell(-89 + 60 * i, 8, 6, 12, 'yellow')) for i in range(4)]
GX, GY, GQ, GC = 108, 290, 25., 50
def people(b, x0, y0, q, r, fn, cols=GC):
    for i in range(1000): c = fn(i); X, Y = x0 + (i % cols) * q, y0 + (i // cols) * q; k = r * (1. if c not in ('red', 'mustard') else 1.45); b.ell(X, Y - k * .55, k * .42, c=c); b.fill([(X - k * .62, Y + k), (X - k * .55, Y + k * .1), (X + k * .55, Y + k * .1), (X + k * .62, Y + k)], c, smooth=False)
@shot
def test(s, t, b):
    """No goat in this round."""
    c = [s.c(i) for i in range(6)]; sick = 611; pale, ink = (214, 226, 220), (30, 66, 78); grid = lambda fn: people(b, GX, GY, GQ, 10.6, fn)
    if t < c[1] - .1:
        b.box(0, 0, PW, PH, 'teal'); b.box(80, 250, 1280, 556, ink, 20); u = ss(s.w(0, 'one'), s.w(0, 'one') + .5, t); grid(lambda i: 'red' if i == sick and u > .5 else pale); X, Y = GX + (sick % GC) * GQ, GY + (sick // GC) * GQ; u > 0 and b.ring(X, Y, 200 - 168 * u, w=7, c='red'); b.text('Round Three', CX - 150, 130, 84, 'yellow', 'big', out='dark'); b.text('第三轮', CX + 330, 130, 80, 'white', 'zh', out='dark'); q = s.c(0, 1); k = back(q, q + .5, t)
        if k > .01:
            with b.at(CX, 560, k): b.box(-330, -150, 660, 300, 'cream', 26); b.box(-314, -134, 628, 268, 'white', 18); b.text('99 / 100', 0, 34, 150, 'teal'); b.text('correct', -80, 104, 54, 'dark'); b.text('准确', 110, 104, 50, 'dark', 'zh')
        return
    if t < c[3] - .1:
        stripes(b, cols=('teal', 'blue', 'teal', 'blue', 'navy', 'teal', 'blue', 'navy'), bg='navy'); floor(b, 'navy'); k = ss(c[1] - .1, c[1] + .5, t); contestant(b, 430, 740, 1.08, t, (.4, .5) if t < c[2] else (.9, 0), mood=-.7, arms=.15)
        with b.at(620, 700 + 300 * (1 - k), 1., rot=.10): b.box(-90, -120, 180, 240, 'white', 8); b.text('+', 0, 50, 220, 'red'); [b.line([(-64, 74 + 18 * i), (64, 74 + 18 * i)], 5, 'grey') for i in range(2)]
        k2 = back(s.w(2, 'ninety-nine') - .3, s.w(2, 'ninety-nine') + .2, t) if any(x[0].lower().strip('.,') == 'ninety-nine' for x in s.lines[2]['words']) else back(c[2] + 1., c[2] + 1.5, t); t > c[2] and sign_(b, CX, 250, '99%', None, 210, 'white', k=k2); d = s.c(2, 1) - .1; t > d and doctor(b, 1070, lerp(1250, 740, ss(d, d + .5, t)), 1.05, t, 0, (-.6, 0), sin(t * 7)); t < d and b.text('?', 1070, 640, 330 * (1 + .04 * sin(t * 4)), 'yellow', 'big', out='dark'); return
    b.box(0, 0, PW, PH, 'teal'); b.box(80, 250, 1280, 556, ink, 20); W10 = np.flatnonzero(POS & ~ILL); f, wr = s.w(3, 'finds') - .2, c[4]; n = int(np.clip((t - s.c(4, 1) + .2) * 9, 0, 10)) if t > c[4] else 0; late = t > c[5] - .1
    X_ = 'forget'; k = ss(c[3], c[3] + .5, t); b.text('99%', 260, 150, 100, 'white', a=1 - k * .6, out='dark') if t < c[4] else 0; t < c[4] and b.line([(150, 150), (lerp(150, 380, k), 90)], 14, 'red')
    lit = set(W10[:n].tolist()); grid(lambda i: 'red' if i == sick else 'mustard' if i in lit else (pale if not late else (92, 122, 126))); X, Y = GX + (sick % GC) * GQ, GY + (sick // GC) * GQ; t > f and not late and b.ring(X, Y, 28, w=6, c='red')
    if t > c[4] and not late: score_(b, 420, 115, n, 'WRONG', '弄错的', 'yellow', 300); score_(b, 1020, 115, 1, 'ILL', '有病的', 'red', 300)
    if late:
        u = ss(c[5], c[5] + .9, t); L = [sick] + W10.tolist(); b.box(80, 330, 1280, 390, ink, 0, a=.90 * u)
        for j, i in enumerate(L): x0, y0 = GX + (i % GC) * GQ, GY + (i // GC) * GQ; x, y = lerp(x0, 170 + j * 110, u), lerp(y0, 480, u); r = lerp(12, 42, u); cc = 'red' if j == 0 else 'mustard'; b.ell(x, y - r * .55, r * .42, c=cc); b.fill([(x - r * .62, y + r), (x - r * .55, y + r * .1), (x + r * .55, y + r * .1), (x + r * .62, y + r)], cc, smooth=False)
        k = back(s.w(5, 'one') - .1, s.w(5, 'one') + .4, t); sign_(b, CX, 160, '1 / 11', None, 150, 'white', k=k); q = s.c(5, 1) + .9; k = back(q, q + .5, t); k > .01 and (b.at(CX, 620, k), b.box(-300, -46, 600, 92, 'cream', 46), b.text('Test again', -90, 18, 58, 'teal'), b.text('再验一次', 180, 18, 50, 'rust', 'zh'), b.__exit__())
RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}; ORDER = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
def roulette(b, x, y, r, t, spin=1., ball=None):
    with b.at(x, y, 1, .82):
        b.ell(0, 0, r * 1.14, c='brown'); b.ell(0, 0, r * 1.06, c='tan'); a0 = t * .9 * spin; q = 2 * pi / 37
        for i, n in enumerate(ORDER):
            a = a0 + i * q; P = [(r * cos(a + v) * k, r * sin(a + v) * k) for k, v in ((1, 0), (1, q / 2), (1, q), (.66, q), (.66, q / 2), (.66, 0))]; b.fill(P, 'green' if n == 0 else 'red' if n in RED else 'black', edge='mustard', ew=2, smooth=False); b.text(str(n), r * .88 * cos(a + q / 2), r * .88 * sin(a + q / 2) + r * .028, r * .082, 'white', rot=a + q / 2 + pi / 2)
        b.ell(0, 0, r * .66, c='rust'); b.ell(0, 0, r * .50, c='orange'); [b.line([(0, 0), (r * .40 * cos(a0 + i * pi / 2), r * .40 * sin(a0 + i * pi / 2))], r * .06, 'mustard') for i in range(4)]; b.ell(0, 0, r * .13, c='yellow'); a, rr = ball if ball else (-t * 3.4, r * 1.01); b.ell(rr * cos(a), rr * sin(a), r * .046, c='white')
@shot
def wheel(s, t, b):
    c = [s.c(i) for i in range(3)]
    if t < c[1] - .1:
        rays(b, 520, 560, t, 'green', (44, 124, 62)); b.text('Final', 330, 150, 110, 'yellow', 'big', out='dark'); b.text('决赛', 590, 150, 90, 'white', 'zh', out='dark'); roulette(b, 500, 540, 300, t); n = int(np.clip((t - s.c(0, 0)) * 3.4, 0, 10)); b.box(980, 80, 330, 720, 'black', 24)
        for i in range(10): on = i < n; X, Y = 1070 + (i % 2) * 150, 160 + (i // 2) * 126; b.ell(X, Y, 50, c=(52, 44, 40)); on and (b.ell(X, Y, 46, c='black'), b.ring(X, Y, 46, w=6, c='white'), b.text(str((15, 4, 2, 17, 6, 13, 11, 8, 10, 24)[i]), X, Y + 17, 46, 'white'))
        q = s.w(0, 'red') - .2; k = back(q, q + .5, t); k > .01 and (b.at(1145, 730, k), b.ell(0, 0, 56, c='red'), b.text('?', 0, 26, 80, 'white', 'big'), b.__exit__()); return
    if t < c[2] - .1:
        b.tint = .12; b.box(0, 0, PW, PH, (150, 138, 116)); [b.box(120 + i * 260, 0, 60, 640, (128, 116, 96)) for i in range(6)]; b.box(0, 640, PW, 440, (70, 82, 66)); T = t - c[1]; roulette(b, CX, 560, 215, t, 1.); n = int(np.clip(10 + T * 2.6, 10, 26)); [guest(b, x, y, .74, t, 90 + i, (np.sign(CX - x) * .7, .5), False, .5 * abs(sin(t * 9 + i)) * (n < 26), 0 if n < 26 else -1) for i, (x, y) in enumerate(((130, 560), (330, 480), (1110, 480), (1310, 560)))]
        for i, (x, y) in enumerate(((130, 560), (330, 480), (1110, 480), (1310, 560))): b.box(x - 62, y - 196, 124, 82, 'black', 6); b.box(x - 92, y - 122, 184, 15, 'black', 7)
        b.box(420, 800, 600, 130, 'red', 14); m = int(ss(0, 7, T) * 60); g = r_(17); [b.ell(440 + g.uniform(20, 560), 900 - 8 * (i // 8) - g.uniform(0, 30), 25, 12, ('cream', 'mustard', 'blue')[i % 3]) or b.ring(440 + 0, -50, 1) for i in range(m)]; score_(b, CX, 160, n, 'BLACK', '黑', 'white', 330); b.text('Monte Carlo, 1913', 250, 90, 46, 'cream', out='dark'); return
    T = t - c[2]; rays(b, CX, 500, t * .3, 'navy', (28, 44, 82)); roulette(b, CX, 480, 380, t * .6, 1., (-1.2 + t * .54, 300)); b.box(0, 0, 0, 0); k = ss(.2, .9, T); b.box(CX - 330, 842 - 0, 0, 0); crowd(b, t, 1050)
@shot
def end(s, t, b):
    c = [s.c(i) for i in range(3)]
    if t < c[1] - .1:
        stripes(b); floor(b); W_ = [s.w(0, 'host') - .4, s.w(0, 'pairs') - .4, s.w(0, 'people') - .4, s.c(0, 1)]; T_ = [('?', '主持人', 'purple'), ('253', '数对子', 'teal'), ('1/11', '数人头', 'blue'), ('0', '没有记性', 'green')]
        for i, (tx, zh, col) in enumerate(T_):
            k = back(W_[i], W_[i] + .45, t); x = 210 + i * 340
            if k > .01:
                with b.at(x, 400, k, rot=.04 * sin(t * 2 + i)): b.box(-148, -210, 296, 420, 'cream', 24); b.box(-134, -196, 268, 392, col, 16); i == 0 and host(b, 0, 40, .42, t, 0, (0, 0)); i == 3 and roulette(b, 0, -36, 104, t); i in (1, 2) and b.text(tx, 0, 10, 110, 'white', out='dark'); b.text(zh, 0, 160, 54, 'yellow', 'zh', out='dark')
        host(b, CX, 900, .62, t, s.talk(t), (0, -.4), None, .5); return
    stripes(b); floor(b); g0 = c[2] - .3; T = t - g0; op = ss(g0 - .5, g0 + .1, t); X = lerp(CX + 60, 1980, ss(.9, 3.2, T) ** 1.4); inside = lambda: car(b, CX + 60, 780, .56, t, lambda: goat(b, -40, -120, .66, t, chew=True, shades=True, body=False), .4)
    door(b, CX - 480, FY - 40, 260, 420, 1, 1.); door(b, CX + 480, FY - 40, 260, 420, 3, 1.); door(b, CX, FY - 40, 480, 480, 2, op, inside if T < .9 else None, 1, t)
    if T >= .9: k = lerp(.56, 1.05, ss(.9, 2.2, T)); car(b, X, lerp(780, 830, ss(.9, 2., T)), k, t, lambda: goat(b, -40, -120, .66, t, chew=True, shades=True, body=False, happy=1), 1.)
    if T < 1.2: q = 1 - ss(.7, 1.2, T); host(b, 330 - 500 * (1 - q), 800, .84, t, s.talk(t), (.2 if T < 0 else .9, 0), None if t < s.c(1, 1) else (-20, 120), -.2); contestant(b, 1130 + 500 * (1 - q), 830, .74, t, (-.4 if T < 0 else -.9, 0), mood=-.6)
    crowd(b, t, up=ss(.3, .8, T))
@shot
def credit(s, t, b):
    for i in range(14, -1, -1): r = (i * 130 + (t * 200) % 910); b.ell(CX, 560, max(r, 1), c=('rust', 'orange', 'mustard', 'cream', 'magenta', 'purple', 'teal')[(i - int(t * 200 // 910) * 7) % 7])
    b.box(230, 150, 980, 430, 'dark', 40); bulbs(b, 230, 150, 980, 430, t, 11, 5, 13); b.text('Uio', CX, 330, 150, 'yellow', 'big', out='rust'); b.text('Claude', CX, 510, 150, 'white', 'big', out='rust'); x = lerp(-420, 1900, ss(0, s.dur - .8, t)); car(b, x, 850, .74, t, lambda: goat(b, -40, -120, .66, t, chew=True, shades=True, body=False, happy=1), 1.); q = s.dur - 1.15; t > q and setattr(b, 'off', min((t - q) / .75, 1.))

"""The people, and one function for each shot. In every shot the thread comes in on the left where it went out on the right."""
from block import *
TY = 640        # the height at which the thread enters and leaves
PALE, MID, DARK = (.98, .30), (.80, .16), (.58, .08)
def head(b, x, y, k=1., skin=PALE, hair='short', d=1, closed=0., look=0., sad=0., child=0., beard=0., wear=None, tilt=0., mouth=0., old=0.):
    """A face, lit from the side d. The origin is between the eyes; it is about 230 units high."""
    hi, lo = skin; c = child
    with b.at(x, y, k, rot=tilt):
        if hair == 'long': b.solid([(-92, -40), (-86, -110), (0, -146), (86, -110), (92, -40), (100, 120), (60, 150), (-60, 150), (-100, 120)]); [b.cut([(e * (20 + 16 * i), -128 + 6 * i), (e * (66 + 6 * i), -60), (e * (74 + 6 * i), 110 - 8 * i)], 3., .75) for e in (-1, 1) for i in range(3)]
        if hair == 'scarf': b.form([(-98, -30), (-90, -112), (0, -150), (90, -112), (98, -30), (112, 130), (60, 190), (-60, 190), (-112, 130)], .75, 1.4, (d * 100, 0), (-d * 100, 0), .20)
        if hair == 'wig': b.form([(-110, -10), (-104, -110), (0, -150), (104, -110), (110, -10), (124, 110), (70, 130), (-70, 130), (-124, 110)], .95, .2); [b.ink([(e * 92, -80 + 46 * i), (e * 124, -70 + 46 * i), (e * 104, -44 + 46 * i)], 6) for e in (-1, 1) for i in range(4)]
        b.form([(-26, 60), (26, 60), (34, 150), (-34, 150)], lo * 1.3 + .05, .1, edge=0); w = 74 + 6 * c; ch = 104 - 14 * c
        b.form([(-w, -34), (-w + 6, -92), (0, -122), (w - 6, -92), (w, -34), (w - 8, 32), (w * .55, ch - 14), (0, ch + 6), (-w * .55, ch - 14), (-w + 8, 32)], hi, 1.25, (d * w, -20), (-d * w * .8, 20), lo)
        [b.form([(e * (w - 2), -16), (e * (w + 14), -14), (e * (w + 12), 18), (e * (w - 2), 26)], hi * .8 if e == d else lo, .8, edge=2.5) for e in (-1, 1)] if hair not in ('long', 'scarf', 'wig') else 0
        for e in (-1, 1):
            X, Y = e * (31 + 2 * c), -4 + 4 * c; rx, ry = 19 + 3 * c, (11 + 4 * c) * (1 - closed)
            b.solid([(X - 27, Y - 4), (X, Y - 21 - 4 * c), (X + 27, Y - 4), (X, Y + 15 + 3 * c)], a=.85 if hi > .7 else .95)
            if closed < .9: b.solid([(X - rx, Y), (X, Y - ry), (X + rx, Y), (X, Y + ry)], 'white'); r = 8.5 + 2 * c; b.solid(b.oval(X + look * 8, Y, r, min(r, ry + 1))); b.solid(b.oval(X + look * 8 + d * 3, Y - 3, 2.4), 'white')
            else: b.cut([(X - rx, Y + 3), (X, Y + 9), (X + rx, Y + 3)], 3.4)
            b.ink([(X - e * 22, Y - 24 - 9 * sad), (X, Y - 34), (X + e * 26, Y - 24 + 7 * sad)], 9 - 2 * c)
        b.ink([(d * -4, -14), (d * -14, 30), (d * -6, 40), (d * 12, 40)], 7); b.solid([(-d * 4, -10), (-d * 24, 34), (-d * 6, 40)], a=.8); b.cut([(d * 3, -10), (d * 7, 28)], 4, .9 if hi > .5 else .7)
        b.ink([(-24, 66 + 3 * sad), (-8, 61), (0, 64), (8, 61), (24, 66 + 3 * sad)], 7); mouth > .05 and b.solid(b.oval(0, 67, 15, 3 + 9 * mouth)); b.cut([(-12, 77), (0, 80), (12, 77)], 4.5, .8); old and [b.ink([(e * 26, 34), (e * 40, 56), (e * 38, 76)], 4) for e in (-1, 1)]; old and [b.ink([(-34, -70 - 9 * i), (0, -75 - 9 * i), (34, -70 - 9 * i)], 3) for i in range(2)]
        if beard: b.solid([(-58, 34), (-24, 52), (24, 52), (58, 34), (50, 100), (0, 124 + 20 * beard), (-50, 100)]); b.cut([(-18, 68), (0, 72), (18, 68)], 4); [b.cut([(-40 + 16 * i, 82), (-34 + 14 * i, 108 + 8 * beard)], 2.6, .7) for i in range(6)]
        if hair in ('short', 'curly', 'long'): b.solid([(-w - 6, -30), (-w - 4, -100), (-40, -138), (30, -140), (w + 2, -104), (w + 6, -30), (w - 12, -72), (20, -92), (-34, -84), (-w + 10, -60)])
        if hair in ('short', 'curly', 'long') and not wear: b.cut([(d * (-w * .2), -140), (d * w * .5, -134), (d * (w + 3), -100), (d * (w + 7), -44)], 4, .7)
        if hair == 'short': [b.cut([(d * (-46 + 20 * i), -128 + 2 * abs(i - 2)), (d * (-34 + 20 * i), -104)], 3, .7) for i in range(6)]
        if hair == 'curly': g = r_(5); [b.cut(b.oval(g.uniform(-60, 60), g.uniform(-126, -96), 5, 5)[:11], 2.4, .55) for _ in range(20)]
        if hair == 'scarf': b.solid([(-w - 4, -20), (-w + 2, -96), (0, -128), (w - 2, -96), (w + 4, -20), (w - 14, -70), (0, -100), (-w + 14, -70)]); b.cut([(-w + 6, -50), (-w + 18, -92), (0, -116), (w - 18, -92), (w - 6, -50)], 4)
        if hair == 'bald': [b.cut([(e * 70, -60), (e * 80, -20)], 3, .6) for e in (-1, 1)]
        if wear == 'bonnet': b.form([(-90, -50), (-96, -110), (-50, -156), (50, -156), (96, -110), (90, -50), (0, -92)], .95, .25); [b.ink([(-70 + 28 * i, -76 - 10 * hop((i + .5) / 6)), (-60 + 24 * i, -140)], 4) for i in range(6)]
        if wear == 'cook': b.form([(-82, -66), (-78, -152), (0, -164), (78, -152), (82, -66), (0, -84)], .95, 1.5, smooth=False); b.ink([(-80, -84), (0, -102), (80, -84)], 5)
        if wear == 'cap': b.form([(-84, -70), (-70, -132), (0, -150), (70, -132), (84, -70), (0, -96)], .55, .3); b.solid([(-20, -84), (90, -80), (118, -62), (0, -72)])
def bust(b, x, y, k=1., v=.5, v2=.1, d=1, ang=.35, wide=1., open_=False):
    """Shoulders, from below the chin to the bottom of the picture. The same origin as the head's."""
    with b.at(x, y, k): b.form([(-40, 128), (40, 128), (120 * wide, 160), (168 * wide, 230), (190 * wide, 420), (190 * wide, 900), (-190 * wide, 900), (-190 * wide, 420), (-168 * wide, 230), (-120 * wide, 160)], v, ang, (d * 170, 150), (-d * 150, 260), v2); open_ and b.ink([(-34, 130), (0, 190), (34, 130)], 7)
def arm_(b, P, w=44, v=.8, v2=.2, w2=None, ang=None):
    """A limb along a line of points."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); ww = np.linspace(w, w2 or w * .7, len(P))[:, None] / 2; A = np.concatenate([P + N * ww, (P - N * ww)[::-1]]); m = P.mean(0); a = math.atan2(*(P[-1] - P[0])[::-1]) + 1.2 if ang is None else ang; up = np.array([0, -w * .6]); b.form(A, v, a, m + up, m - up, v2)
def hand_(b, x, y, k=1., a=0., v=.85, v2=.3, flip=1, point=False):
    """A hand that comes from the left and reaches to the right."""
    with b.at(x, y, k, k * flip, rot=a):
        b.form([(-34, -22), (10, -30), (36, -20), (40, 12), (12, 28), (-34, 20)], v, .5, (0, -30), (0, 30), v2)
        if point: b.form([(28, -24), (92, -26), (98, -16), (92, -8), (28, -4)], v, .3); [b.form([(24, 0 + 11 * i), (50 - 4 * i, 0 + 11 * i), (52 - 4 * i, 9 + 11 * i), (24, 11 + 11 * i)], v2 + .15, .3) for i in range(3)]
        else: [b.form([(28, -24 + 13 * i), (74 - 3 * abs(i - 1.3) * 4, -26 + 14 * i), (80 - 3 * abs(i - 1.3) * 4, -19 + 14 * i), (74 - 3 * abs(i - 1.3) * 4, -12 + 14 * i), (28, -12 + 13 * i)], v if i < 2 else lerp(v, v2, .5), .3, edge=2.6) for i in range(4)]
        b.form([(-6, -24), (22, -46), (42, -46), (40, -34), (20, -18)], v, 1.1, edge=2.6)
def small(b, x, y, h, v=.9, d=0, skirt=False, a=1., lean=0.):
    """A person seen from far away: y is the floor."""
    k = h / 100
    with b.at(x, y, k, rot=lean): b.form(b.oval(0, -88, 10, 12), v, .8, edge=2.4 / k * .5); b.form([(-13, -73), (13, -73), (19 if skirt else 14, -2), (-19 if skirt else -14, -2)], v * .8, 1.4, edge=2.4 / k * .5, smooth=False); skirt or b.ink([(0, -34), (0, 0)], 3.4)
def flow(P): return [(-40, TY)] + list(P) + [(1960, TY)]
def sway(t, a=6.): return a * sin(t * .8)
SCENES = {}
def shot(f): SCENES[f.__name__] = f; return f
@shot
def hook(s, t, b):
    n = 6; X = [170 + i * 300 for i in range(n)]; sk = [PALE, MID, DARK, MID, PALE, DARK]; u = ss(.6, s.c(0, 1) + .6, t); pts = [(-40, TY)]
    for i, x in enumerate(X):
        up = i % 2 == 0; y1 = TY + (22 if up else -22); hi, lo = sk[i]; on = ss(.0 + u * n * 1.05 - i - .6, .5 + u * n * 1.05 - i - .6, .5) if 0 else min(max(u * (n + .6) - i, 0), 1); b.dim = .25 + .75 * on; y0 = 1010 if up else 60; P = [(x - 60 * (1 if up else -1), y0 + (90 if up else -90)), (x - 34 * (1 if up else -1), lerp(y0, y1, .5)), (x, y1 + (60 if up else -60))]; arm_(b, P, 128, hi, lo, 84); q = -pi / 2 if up else pi / 2; hand_(b, x, y1 + (20 if up else -20), 1.35, q, hi, lo); pts.append((x, TY + sway(t + i, 7)))
        ex = 1010 - 0 if up else 60; 
    q = s.c(0, 1); a = ss(q - .3, q + .7, t); b.dim = 1.; end = pts + [(1960, TY)]; b.thread(end, 11, min(u * 1.02, lerp(1.02, .625, a)))
    if a > 0: b.solid([(1180, -10), (1960, -10), (1960, 900), (1240, 900)], smooth=False, a=a); b.dim = a; bust(b, 1560, 400, 1.5, .9, .2, -1, .3); head(b, 1560, 400, 1.5, DARK, 'curly', -1, wear='cook', look=-.2); b.dim = 1.; b.thread([(1200, TY), (1330, TY + 30), (1430, 760 + sway(t)), (1520, 800), (1600, 770)], 11, a)
@shot
def title(s, t, b):
    u = ss(.3, 3.4, t); g = r_(6); b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .10 * ss(0, 1.5, t), .12, smooth=False, edge=0); b.solid([(180, 230), (1740, 230), (1740, 800), (180, 800)], smooth=False); b.text('The Last Case', 960, 500, 236, 'sc', ss(.4, 1.4, t)); b.text('最后一例', 960, 730, 130, 'zh', ss(1.4, 2.4, t)); b.thread([(-40, TY), (200, 600), (430, 560), (700, 590), (960, 574), (1230, 588), (1500, 562), (1720, 600), (1960, TY)], 10, u)
@shot
def monster(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1)]
    if t < c[2] - .2:
        dead = {2, 5, 8}; X = [200 + i * 169 for i in range(10)]; kd = ss(s.w(0, 'three', c[0] + 1.4) - .3, s.e(0) - 3.2 if s.e(0) > 6 else c[1], t); tx = s.w(0, 'three', c[0] + 1.4) - .2
        for i, x in enumerate(X):
            sk = (PALE, MID, DARK, MID, PALE, DARK, MID, PALE, DARK, MID)[i]; f = ss(tx + .35 * sorted(dead).index(i), tx + .9 + .35 * sorted(dead).index(i), t) if i in dead else 0.; b.dim = 1 - .94 * f; y = 380 + 24 * (i % 2); bust(b, x, y, .60, .5, .1, 1, .3 + .2 * (i % 3)); head(b, x, y, .60, sk, ('short', 'long', 'curly', 'scarf', 'bald', 'short', 'long', 'wig', 'curly', 'scarf')[i], 1, closed=f, sad=.6); sc = ss(c[1], c[1] + 1.4, t)
            if i not in dead and sc > 0: g = r_(i, 5); [b.solid(b.oval(x + g.uniform(-34, 34), y + g.uniform(-44, 46), g.uniform(2.4, 4.2)), a=sc) for _ in range(16)]
            if i == 4 and t > c[1] + 1.6: q = ss(c[1] + 1.6, c[1] + 2.3, t); [b.solid(b.oval(x + e * 19, y - 2, 13, 8), 'white', a=q) for e in (-1, 1)]
        b.dim = 1.; b.thread(flow([(x, 640 + sway(t + i, 5) + (26 if i in dead and t > tx + 1 else 0)) for i, x in enumerate(X)]), 9); return
    T = t - c[2]; g = r_(12); n = 34 * 13
    for i in range(n): x, y = 60 + (i % 34) * 54 + (27 if (i // 34) % 2 else 0), 90 + (i // 34) * 60; out = .5 + 3.6 * g.random(); a = 1 - ss(out, out + .5, T); a > .02 and (setattr(b, 'dim', a), small(b, x, y + 40, 50, .95, skirt=i % 3 == 0))
    b.dim = 1.; b.text('300 000 000', 960, 560, 250, 'sc', ss(1.2, 2.4, T), back=True); b.thread(flow([(500, 660), (960, 636 + sway(t)), (1400, 656)]), 9)
@shot
def before(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1)]
    if t < c[1] - .2:
        b.form([(0, 0), (1920, 0), (1920, 900), (0, 900)], .02, .3, smooth=False, edge=0); d = 1; bust(b, 960, 400, 1.75, .6, .1); head(b, 960, 400, 1.75, MID, 'long', 1, look=.1 * sin(t)); g = r_(3); [b.solid(b.oval(960 + 1.75 * g.uniform(-56, 56), 400 + 1.75 * g.uniform(-60, 80), g.uniform(3, 6)), a=.9) for _ in range(26)]; b.thread(flow([(420, 700), (780, 790), (960, 800 + sway(t)), (1160, 780), (1500, 690)]), 10); return
    if t < c[2] - .1:
        N = [('China', '中国', MID, 'bald', None), ('India', '印度', DARK, 'scarf', None), ('Africa', '非洲', DARK, 'curly', None), ('Ottoman Empire', '奥斯曼', PALE, 'scarf', None)]; W_ = [s.w(0, 'china', c[1] + .3), s.w(0, 'india', c[1] + 1), s.w(0, 'africa', c[1] + 1.8), s.w(0, 'ottoman', c[1] + 2.6)]
        for i, (en, zh, sk, hr, wr) in enumerate(N):
            x = 240 + i * 480; a = ss(W_[i] - .3, W_[i] + .4, t); b.dim = a; a > .01 and (b.form([(x - 226, 40), (x + 226, 40), (x + 226, 860), (x - 226, 860)], .16, (.2, 1.1, 1.9, 2.6)[i], smooth=False), bust(b, x, 330, 1.15, .7, .15, 1 if i < 2 else -1, .4 + .3 * i), head(b, x, 330, 1.15, sk, hr, 1 if i < 2 else -1, beard=1. if i == 0 else 0., old=1., look=.4), b.text(en, x, 780, 58 if i < 3 else 46, 'sc', a, back=True), b.text(zh, x, 838, 44, 'zh', a, back=True))
        b.dim = 1.; b.thread(flow([(240, 610 + sway(t)), (480, 650), (720, 612 + sway(t + 1)), (960, 652), (1200, 614 + sway(t + 2)), (1440, 650), (1680, 612)]), 10, ss(c[1] - .1, W_[3] + .8, t)); return
    if t < c[3] - .1: arm_(b, [(-80, 830), (300, 760), (700, 660), (900, 630)], 250, MID[0], MID[1], 150); hand_(b, 960, 620, 2.3, -.1, MID[0], MID[1]); arm_(b, [(2000, 300), (1650, 420), (1330, 560)], 230, DARK[0] + .15, DARK[1], 150); b.at(1290, 580, -1, 1); hand_(b, 0, 0, 2.3, .35, DARK[0] + .15, DARK[1]); b.__exit__(); b.thread(flow([(500, 640), (900, 590 + sway(t, 4)), (1130, 610), (1360, 560), (1700, 610)]), 12); return
    T = t - c[3]; g = {37, 74} if t > s.w(1, 'two', c[3] + 1) - .2 else set(); b.dim = 1.
    for i in range(100): x, y = 250 + (i % 20) * 75, 210 + (i // 20) * 138; b.dim = .10 if i in g else 1.; small(b, x, y + 60, 104, .92, skirt=i % 3 == 1)
    b.dim = 1.; b.thread(flow([(250, 700), (700, 744), (1200, 742 + sway(t, 4)), (1660, 700)]), 9)
def houses(b, y, v=.5, seed=3):
    g = r_(seed); x = -20
    while x < 1940: w, h = g.uniform(130, 210), g.uniform(180, 330); b.form([(x, y), (x, y - h), (x + w, y - h), (x + w, y)], v, g.uniform(0, 3), smooth=False); b.form([(x - 10, y - h), (x + w * .5, y - h - g.uniform(60, 110)), (x + w + 10, y - h)], v * 1.5, .8, smooth=False); [b.solid([(x + w * u - 13, y - h + q), (x + w * u + 13, y - h + q), (x + w * u + 13, y - h + q + 40), (x + w * u - 13, y - h + q + 40)], smooth=False) for u in (.28, .72) for q in (40, 120) if q + 60 < h]; x += w + 8
def ship_(b, x, y, k, t):
    with b.at(x, y + 9 * sin(t * .9), k, rot=.025 * sin(t * .8)):
        b.form([(-300, -30), (-250, 70), (220, 70), (320, -50), (200, -20), (-200, -20)], .55, .1, (0, -50), (0, 80), .12); [b.ink([(-270 + 6 * i, -4 + 24 * i), (0, 10 + 24 * i), (290 - 24 * i, -16 + 24 * i)], 3.4) for i in range(3)]
        for m, h in ((-150, 330), (20, 400), (180, 300)): b.cut([(m, -20), (m, -20 - h)], 8, smooth=False); [b.form([(m - q * .5 - 6, -50 - h * f), (m + q * .5, -50 - h * f), (m + q * .62, -50 - h * f + r), (m - q * .5 - 14, -50 - h * f + r)], .95, 1.5, (m + 60, 0), (m - 70, 0), .35) for f, q, r in ((.86, 90, 78), (.58, 130, 96), (.28, 160, 104))]
def sea(b, y, t, n=9):
    for i in range(n): Y = y + i * i * 3.4 + i * 12; b.cut([(x, Y + (5 + i * 1.6) * sin(x * .012 + t * (.9 + .1 * i) + i * 1.7)) for x in range(-20, 1960, 60)], 2.4 + i * .55, .85 - .04 * i)
@shot
def onesimus(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1), s.c(2), s.c(2, 1)]
    if t < c[1] - .2: houses(b, 640, .42); ship_(b, 520, 720, .85, t); sea(b, 740, t); b.text('Boston, 1721', 960, 150, 116, 'sc', back=True); b.text('波士顿', 1500, 146, 76, 'zh', back=True); b.thread(flow([(300, 660), (520, 700 + 9 * sin(t * .9)), (900, 690), (1400, 650)]), 9); return
    if t < c[4] - .2:
        b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .07, .9, smooth=False, edge=0); k = 1.95; x = 700; bust(b, x, 390, k, .75, .10, 1, .35, open_=True); head(b, x, 390, k, DARK, 'curly', 1, look=.15 if t < c[2] else 0., old=0, mouth=0); q = c[2]
        if t > q - .2: a = ss(s.w(1, 'onesimus', q + 2.5) - .2, s.w(1, 'onesimus', q + 2.5) + .5, t); b.text('“Onesimus”', 1420, 420, 118, 'sc', a * .85, back=True); u = ss(c[3], c[3] + .8, t); u > 0 and b.cut([(1140, 640), (lerp(1140, 1710, u), 640)], 7, smooth=False)
        u = ss(c[1], c[1] + 1.6, t); b.thread([(-40, TY), (260, 700), (430, 780), (560, 830 + sway(t, 4)), (760, 850), (930, 800), (1180, 720), (1960, TY)] if t < c[3] else [(-40, TY), (260, 700), (430, 780), (560, 830 + sway(t, 4)), (760, 850), (930, 800), (1130, 652), (1420, 646), (1720, 650), (1960, TY)], 11, lerp(.2, 1, u)); return
    f = lambda x0, n, cols, dead, a, sz: [(setattr(b, 'dim', a * (.10 if i in dead else 1.)), small(b, x0 + (i % cols) * sz * .62, 250 + (i // cols) * sz * 1.18 + sz, sz, .95, skirt=i % 3 == 1)) for i in range(n)]; a1, a2 = ss(c[4], c[4] + .5, t), ss(c[5] - .1, c[5] + .5, t); d1, d2 = s.e(2) - 3.2, s.e(2) - .7; f(150, 50, 10, {27} if t > s.w(2, 'fifty', c[4] + 2) - .2 else set(), a1, 96); f(1010, 7, 7, {3} if t > s.w(2, 'seven', s.e(2) - .4) - .3 else set(), a2, 190); b.dim = 1.; b.text('1 : 50', 440, 190, 110, 'sc', a1, back=True); b.text('1 : 7', 1370, 190, 110, 'sc', a2, back=True); b.thread(flow([(200, 700), (440, 860), (760, 800), (1000, 600), (1370, 560 + sway(t, 4)), (1750, 600)]), 9)
def cow(b, x, y, k, t):
    with b.at(x, y, k):
        b.form([(60, -110), (240, -170), (620, -160), (680, 400), (60, 400), (20, 60)], .85, 1.0, (100, -160), (500, 300), .15); [b.solid(P) for P in ([(220, -120), (330, -140), (380, -40), (290, 20), (200, -40)], [(430, 40), (540, 20), (600, 120), (500, 190), (420, 130)], [(150, 130), (240, 110), (260, 200), (170, 230)])]
        b.form([(-110, -130), (-60, -190), (40, -180), (90, -110), (60, 20), (20, 130), (-40, 170), (-110, 150), (-140, 60)], .95, 1.3, (-120, -60), (90, 60), .30); b.form([(-120, 80), (-60, 60), (30, 80), (30, 150), (-30, 186), (-110, 160)], .7, .2); [b.solid(b.oval(-84 + 62 * i, 118, 11, 8)) for i in (0, 1)]; b.solid([(-20, -170), (30, -176), (60, -60), (20, 20), (-20, -50)], a=1.); [b.form([(p[0], p[1]), (p[0] + e * 60, p[1] - 30 + 6 * sin(t * 2)), (p[0] + e * 120, p[1] + 10), (p[0] + e * 60, p[1] + 30)], .6, .3) for p, e in (((-90, -140), -1), ((70, -140), 1))]; [b.form([(q - 10, -180), (q + 10, -184), (q + e * 34, -270), (q + e * 20, -268)], .95, 1.5) for q, e in ((-60, -1), (40, 1))]
        for q in (-70, 26): b.solid(b.oval(q, -50, 20, 14)); b.solid(b.oval(q - 5, -55, 5), 'white')
@shot
def jenner(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1), s.c(2), s.c(2, 1)]
    if t < c[2] - .2: b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, .2, smooth=False, edge=0); cow(b, 1320, 470, 1.25, t); bust(b, 520, 370, 1.45, .75, .15, 1, .5); head(b, 520, 370, 1.45, PALE, 'long', 1, wear='bonnet', look=.5); b.text('Sarah Nelmes', 520, 140 - 0, 1, 'sc', 0); arm_(b, [(720, 860), (900, 800), (1000, 720)], 130, .95, .3, 84); hand_(b, 1050, 680, 1.5, -.55, .98, .4); q = ss(s.w(0, 'sore', c[0] + 5) - .3, s.w(0, 'sore', c[0] + 5) + .3, t); q > 0 and b.solid(b.oval(1046, 676, 14 * q), 'black'); b.text('Sarah Nelmes', 900, 190, 80, 'sc', ss(1, 1.8, t), back=True); b.thread(flow([(200, 720), (480, 860 + sway(t, 3)), (760, 800), (1046, 676), (1200, 560), (1290, 640), (1600, 700)]), 10); return
    if t < c[4] - .2:
        b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, 2.2, smooth=False, edge=0); bust(b, 470, 300, 1.5, .5, .06, 1, .4); head(b, 470, 300, 1.5, PALE, 'wig', 1, look=.6, old=0); bust(b, 1420, 470, 1.35, .85, .2, -1, .3, wide=.72); near = t > c[3] - .2; head(b, 1420, 470, 1.35, PALE, 'short', -1, child=1., look=-.6 if not near else 0, sad=.35); arm_(b, [(690, 840), (860, 760), (980, 690)], 130, .7, .15, 80); hand_(b, 1030, 660, 1.35, -.3, .98, .4, point=True); arm_(b, [(1300, 860), (1200, 780), (1130, 690)], 100, .95, .35, 74); b.text('James Phipps', 1420, 160, 74, 'sc', ss(c[3], c[3] + .6, t), back=True); b.text('詹姆斯·菲普斯' if 0 else '八岁', 1420, 236, 54, 'zh', ss(c[3], c[3] + .6, t), back=True); b.thread(flow([(260, 700), (620, 850), (900, 730), (1130, 662 + sway(t, 3)), (1240, 790), (1420, 830), (1700, 720)]), 10); return
    if t < c[5] - .1:
        k = ss(c[4], c[4] + 1.2, t); b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .10 + .12 * k, 1.57, smooth=False, edge=0); b.form(b.oval(960, 470, 420), .30 * k + .02, .8, edge=0); bust(b, 960, 430, 1.9, .9, .25, 1, .3, wide=.75); head(b, 960, 430, 1.9, PALE, 'short', 1, child=1.); b.thread(flow([(420, 720), (760, 880), (960, 890 + sway(t, 3)), (1180, 870), (1500, 710)]), 10); return
    T = t - c[5]; b.form([(0, 0), (1920, 0), (1920, 640), (0, 640)], .30, .05, (0, 0), (0, 640), .06, smooth=False, edge=0); b.form([(1500, 640), (1500, 330), (1560, 330), (1560, 200), (1590, 120), (1620, 200), (1620, 330), (1860, 330), (1860, 640)], .14, 1.5, smooth=False); b.cut([(0, 846), (700, 838), (1920, 848)], 5); x = 200 + 46 * T; b.form([(x + 600, 640), (x + 660, 600), (x + 960, 600), (x + 1010, 640), (x + 960, 690), (x + 660, 690)], .6, .1, (0, 600), (0, 690), .12, smooth=False); [small(b, x + 640 + 90 * i, 840 + 4 * abs(sin(t * 3 + i)), 200, .35) for i in range(5)]; y = 842 - 5 * abs(sin(t * 3)); small(b, x + 330, y, 250, .98); [small(b, x + 150 - 90 * i, 840 - 4 * abs(sin(t * 3 + i)), 200, .35, skirt=i % 2 == 0) for i in range(4)]; b.text('1823', 330, 220, 120, 'sc', ss(.2, .9, T), back=True); b.thread(flow([(x + 120, 690), (x + 330, 700), (x + 560, 676), (x + 800, 640), (1700, 640)]), 9)
NAMES = [('Benito Vélez', 9), ('Andrés Naya', 8), ('Antonio Veredia', 7), ('Cándido', 7), ('Clemente', 6), ('Domingo Naya', 6), ('Francisco Antonio', 9), ('Francisco Florencio', 5), ('Gerónimo María', 7), ('Jacinto', 6), ('José', 3), ('Juan Antonio', 5), ('Juan Francisco', 9), ('José Jorge Nicolás', 3), ('José Manuel María', 6), ('Manuel María', 3), ('Martín', 3), ('Pascual Aniceto', 3), ('Tomás Melitón', 3), ('Vicente Ferrer', 7), ('Vicente María', 3), (None, 0)]
@shot
def children(s, t, b):
    c = [s.c(0), s.c(1), s.c(1, 1), s.c(2), s.c(2, 1), s.c(3), s.c(3, 1), s.c(4), s.c(4, 1)]
    if t < c[1] - .2: sea(b, 560, t, 11); b.form(b.oval(1480, 260, 110), .95, .8, edge=0); hand_(b, 330, 560, 1.7, -.05, .9, .3); arm_(b, [(-60, 640), (120, 600), (270, 566)], 150, .9, .25, 100); u = ss(.4, 2.2, t); f = [(420, 560), (560, 620), (720, 640 + 14 * sin(t * 1.4)), (900, 700 + 14 * sin(t * 1.4 + 1))]; b.thread([(-40, TY), (160, 610), (330, 556)] + f, 10, u); return
    if t < c[2] - .1: b.form(b.oval(1500, 230, 90), .95, .8, edge=0); ship_(b, lerp(800, 1180, ss(c[1], c[2] + 1, t)), 660, 1.35, t); sea(b, 720, t, 9); b.text('1803', 290, 230, 130, 'sc', ss(c[1] + .4, c[1] + 1.1, t), back=True); x = lerp(800, 1180, ss(c[1], c[2] + 1, t)); b.thread(flow([(x - 360, 690), (x - 200, 640 + 9 * sin(t * .9)), (x + 160, 636 + 9 * sin(t * .9)), (x + 420, 690)]), 9); return
    if t < c[3] - .2:
        u = ss(c[2], s.e(1) - .2, t); P = []; rock = .012 * sin(t * .8)
        with b.at(960, 1000, 1., rot=rock): 
            b.cut([(-1000, -170), (1000, -170)], 6, smooth=False); [b.cut([(-1000 + 160 * i, -170), (-1040 + 170 * i, 80)], 3, .6, smooth=False) for i in range(14)]
            for i in range(22): row = i % 2; x = -870 + i * 83; h = 1. - .10 * ((i * 7) % 4); on = min(max(u * 23 - i, 0), 1); b.dim = .42 + .58 * on; y = -470 + 60 * row + 60 * (1 - h); bust(b, x, y, .52 * h, .7, .15, 1, .3 + .4 * row, wide=.7); head(b, x, y, .52 * h, (PALE, MID)[(i * 5) % 3 == 0], ('short', 'curly', 'short')[i % 3], 1, child=1., look=.5 if on < 1 else 0., sad=.2); P.append((960 + x, 1000 + y + 128 * h + 5 * sin(t + i)))
        b.dim = 1.; b.thread(flow(P), 9, u * 1.0 + .001); return
    if t < c[5] - .2:
        b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .05, .3, smooth=False, edge=0); T = t - c[3]; Z = []
        for i, (n, ag) in enumerate(NAMES):
            col, row = i // 8, i % 8; x, y = (222, 850, 1446)[col], 140 + row * 92; a = ss(.12 * i, .12 * i + .6, T) if n else ss(c[4] - .2, c[4] + .6, t)
            if n: b.text(n, x, y, 50, 'sc', a, 'l'); b.text(str(ag), x - 24, y, 40, 'rm', a * .7, 'r')
            else: u = a; b.cut([(x, y - 4), (lerp(x, x + 330, u), y - 4)], 6, smooth=False)
        b.thread([(-40, TY), (60, 560), (110, 200), (118, 480), (130, 800), (440, 846), (752, 770), (764, 440), (770, 130), (1060, 70), (1350, 130), (1362, 440), (1366, 640), (1560, 700), (1760, 670), (1960, TY)], 7, ss(0, 5.5, T)); return
    if t < c[7] - .2: b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, 1.1, smooth=False, edge=0); bust(b, 760, 330, 1.75, .6, .08, 1, .4); head(b, 760, 330, 1.75, PALE, 'scarf', 1, look=.35, sad=.35, old=0); a = ss(c[6] - .3, c[6] + .5, t); b.dim = lerp(.15, 1, a); bust(b, 1290, 560, 1.15, .85, .2, -1, .3, wide=.72); head(b, 1290, 560, 1.15, PALE, 'short', -1, child=1., look=-.3); b.dim = 1.; b.text('Isabel Zendal', 1440, 180, 84, 'sc', ss(c[5], c[5] + .7, t), back=True); b.text('Benito', 1600, 520, 70, 'sc', a, back=True); b.thread(flow([(330, 760), (620, 850), (900, 830 + sway(t, 3)), (1130, 800), (1290, 826), (1560, 730)]), 10); return
    b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .05, 1.6, smooth=False, edge=0); u = ss(c[8] - .2, c[8] + .6, t)
    for i, x in enumerate((480, 960, 1440)): h = (1.0, 1.12, .94)[i]; y = 400 + 30 * (i != 1); bust(b, x, y, 1.25 * h, .55, .08, 1, .35 + .2 * i, wide=.72); head(b, x, y, 1.25 * h, DARK, 'curly', 1, child=.8, sad=.35, look=(.2, 0, -.2)[i]); b.cut([(x - 120, 212 - 40 * (i == 1)), (lerp(x - 120, x + 120, u), 212 - 40 * (i == 1))], 6, smooth=False) if u > 0 else 0
    b.thread(flow([(250, 740), (480, 790 + sway(t, 3)), (720, 770), (960, 800 + sway(t + 1, 3)), (1200, 770), (1440, 790 + sway(t + 2, 3)), (1720, 720)]), 10)
def hut(b, x, y, k, v=.7, ill=False):
    with b.at(x, y, k): b.form([(-42, 0), (-42, -42), (42, -42), (42, 0)], v, 1.5, smooth=False); b.form([(-60, -38), (0, -104), (60, -38)], min(v * 1.25, 1), .9, (-40, -60), (50, -50), v * .4, smooth=False); b.solid([(-12, 0), (-12, -30), (12, -30), (12, 0)], smooth=False)
@shot
def ring(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1), s.c(2)]
    if t < c[1] - .2:
        b.form(b.oval(960, 440, 380), .20, .7, edge=0); R = 360; [b.cut([(960 + R * sin(q) * cos(v), 440 + R * sin(v)) for v in np.linspace(-pi / 2, pi / 2, 15)], 3.4, .8) for q in np.linspace(-1.25, 1.25, 7)]; [b.cut([(960 - R * cos(v), 440 + R * sin(v)), (960, 440 + R * sin(v) + 26), (960 + R * cos(v), 440 + R * sin(v))], 3.4, .8) for v in (-1., -.55, 0, .55, 1.)]; b.cut(b.oval(960, 440, R), 7, close=True); T = t; b.thread([(-40, TY)] + [(960 + (R + 6) * cos(q) * (1 - .0 * q), 440 + 100 * sin(q) + 60 * sin(q * .5 + 1)) for q in np.linspace(pi * .9, -pi * 3.3, 30)] + [(1960, TY)], 9, ss(.1, 4.5, T)); return
    if t < c[2] - .1:
        b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .05, .5, smooth=False, edge=0); n = 40 * 6; k = 14
        for i in range(n): b.dim = .30; small(b, 90 + (i % 40) * 45, 230 + (i // 40) * 110, 78, .8, skirt=i % 3 == 1)
        b.dim = 1.; [small(b, 90 + (i % 40) * 45, 230 + (i // 40) * 110, 78, 1., skirt=i % 3 == 1) for i in range(0, n, 17)]; b.thread(flow([(500, 860), (1000, 846 + sway(t)), (1500, 850)]), 9); return
    g = r_(41); V = []; q = 0
    while len(V) < 44 and q < 4000:
        q += 1; x, y = g.uniform(90, 1830), g.uniform(150, 860)
        if all(math.hypot(x - a, (y - d) * 1.5) > 128 for a, d in V) and math.hypot(x - 960, (y - 500) * 1.4) > 150: V.append((x, y))
    V.sort(key=lambda p: p[1]); ill = ss(c[3] - .3, c[3] + .5, t); rn = ss(c[3] + 1.6, s.e(1) + .4, t); die = ss(s.w(2, 'dies', c[4] + 1.6) - .2, s.w(2, 'dies', c[4] + 1.6) + 1.2, t); R = 330
    for x, y in V:
        near = math.hypot(x - 960, (y - 480) * 1.45) < 460; b.dim = 1. if near and rn > .4 else .55; hut(b, x, y, .92, .75)
    b.dim = 1. - .8 * die; hut(b, 960, 510, 1.25, .95); b.dim = 1.
    if ill > 0 and die < 1: k = (1 - die) * (.9 + .1 * sin(t * 5)); b.th.drawCircle(960, 455, 24 * ill * k, skia.Paint(AntiAlias=True, Color=skia.Color(196, 26, 24, 255)))
    P = [(960 + R * 1.18 * cos(a), 480 + R * .82 * sin(a)) for a in np.linspace(pi * .82, pi * .82 + 2 * pi * 1.02, 40)]; 
    if rn > 0: b.thread([(-40, TY), (300, 660)] + P, 11, lerp(.18, 1, rn)); b.thread([P[-1], (640, 760), (1000, 850), (1500, 760), (1960, TY)], 9, ss(s.e(2), s.dur - .2, t)) if t > s.e(2) else 0
    else: b.thread([(-40, TY), (300, 660)], 11)
@shot
def rahima(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1)]
    if t < c[1] - .2:
        b.form([(0, 0), (1920, 0), (1920, 560), (0, 560)], .22, .06, (0, 560), (0, 100), .02, smooth=False, edge=0); b.form(b.oval(1500, 250, 80), .95, .8, edge=0); sea(b, 560, t, 5); b.form([(120, 760), (500, 640), (1100, 610), (1700, 660), (1960, 760), (1960, 1080), (0, 1080), (0, 800)], .25, .15); [hut(b, x, y, 1.5, .85) for x, y in ((560, 730), (860, 700), (1160, 730))]
        for x, h in ((330, 330), (1420, 380), (1580, 290)): b.cut([(x, 740), (x + 20, 740 - h * .5), (x + 8, 740 - h)], 10); [b.cut([(x + 8, 740 - h), (x + 8 + 90 * cos(a), 740 - h + 60 * sin(a) - 26), (x + 8 + 150 * cos(a), 740 - h + 90 * sin(a) + 30 + 5 * sin(t * 2 + a))], 6) for a in (-2.9, -2.3, -1.5, -.8, -.2, .3, 2.8)]
        b.thread(flow([(400, 700), (900, 760 + sway(t, 3)), (1400, 750)]), 9); return
    if t < c[2] - .2:
        b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, .5, smooth=False, edge=0); bust(b, 760, 360, 1.8, .8, .12, 1, .35, wide=.75); head(b, 760, 360, 1.8, MID, 'long', 1, child=1., look=.7, mouth=.5 * abs(sin(t * 6)) * (t < s.e(0) - 1.5)); arm_(b, [(960, 860), (1150, 760), (1330, 640)], 130, MID[0], MID[1], 84); hand_(b, 1390, 610, 1.6, -.32, MID[0] + .1, MID[1] + .1, point=True); w = s.e(0) - 1.6; b.text('Bilkisunnessa', 1390, 330, 104, 'sc', ss(w, w + .7, t), back=True); b.text('比尔基苏内萨', 1390, 430, 66, 'zh', ss(w, w + .7, t), back=True); b.thread(flow([(330, 780), (640, 880), (960, 840), (1390, 616), (1540, 590), (1760, 640)]), 10); return
    b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, 2.4, smooth=False, edge=0); bust(b, 820, 300, 1.7, .55, .08, 1, .5); head(b, 820, 300, 1.7, MID, 'scarf', 1, look=.4, sad=.4 * (1 - ss(s.e(1) - 1.2, s.e(1), t))); x, y = 1090, 590; b.form([(x - 150, y + 90), (x - 70, y + 60), (x + 110, y + 90), (x + 150, y + 300), (x + 60, y + 480), (x - 190, y + 480)], .9, .4, (x + 100, y), (x - 160, y + 400), .3); head(b, x, y, 1.12, MID, 'curly', 1, child=1.3, look=.1, tilt=-.10, sad=.2 * (1 - ss(s.e(1) - 1., s.e(1), t))); g = r_(9); fd = 1 - ss(s.e(1) - 1.6, s.e(1) - .4, t); fd > 0 and [b.solid(b.oval(x + g.uniform(-60, 60), y + g.uniform(-70, 80), g.uniform(3, 6)), a=fd * .9) for _ in range(22)]; arm_(b, [(560, 860), (800, 900), (1080, 880), (1230, 790)], 150, .75, .15, 100); hand_(b, 1250, 760, 1.5, -.9, MID[0], MID[1]); b.text('Rahima Banu', 1520, 260, 100, 'sc', ss(c[2] + .3, c[2] + 1., t), back=True); b.text('拉希玛·巴努' if 0 else '三岁', 1520, 356, 66, 'zh', ss(c[2] + 1.2, c[2] + 1.9, t), back=True); b.thread(flow([(330, 770), (620, 880), (900, 850), (1110, 830 + sway(t, 3)), (1400, 760), (1680, 680)]), 10)
@shot
def ali(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1), s.c(2), s.c(3), s.c(3, 1)]
    if t < c[2] - .2:
        T = t; b.cut([(0, 780), (900, 772), (1920, 784)], 5); g = r_(7); [b.solid(b.oval(g.uniform(0, 1920), g.uniform(30, 420), g.uniform(1.6, 3.6)), 'white') for _ in range(70)]; stop = ss(0, c[1] - .2, t); x = lerp(-420, 620, stop) + max(t - c[1] - 3.2, 0) ** 1.7 * 60
        b.form([(x + 330, 650), (x + 1300, 560), (x + 1300, 800), (x + 330, 700)], .42, .03, (x + 330, 0), (x + 1200, 0), .03, smooth=False, edge=0); b.form([(x - 300, 740), (x - 300, 560), (x - 250, 470), (x + 130, 470), (x + 190, 570), (x + 330, 600), (x + 340, 740)], .7, .1, (x, 470), (x, 740), .15, smooth=False); [b.solid([(x + p, 560), (x + p + 6, 494), (x + p + 100, 494), (x + p + 104, 560)], smooth=False) for p in (-240, -120, 0)]; [small(b, x - 190 + 50 * i, 562, 54, .95) for i in (0, 1)]; small(b, x + 52, 562, 60, .8); [(b.solid(b.oval(x + p, 742, 58)), b.cut(b.oval(x + p, 742, 40), 5, close=True), b.cut(b.oval(x + p, 742, 12), 5, close=True)) for p in (-190, 220)]; b.solid(b.oval(x + 332, 640, 14, 20), 'white')
        on = t > c[1] + 2.4; ax = 1180 if not on else None; ax and small(b, lerp(1500, 1180, ss(c[1] - .4, c[1] + 1.4, t)) if t > c[1] - .5 else 1500, 790, 270, .98); on and small(b, x + 130, 562, 62, .98); b.thread(flow([(x - 140, 540), (x + 60, 540), (max(x + 260, 0) if on else 1180, 620 if on else 640), (1700, 650)]) if x > 0 else flow([(500, 660), (1200, 650)]), 9); return
    if t < c[5] - .2:
        b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, .8, smooth=False, edge=0); last = t > c[4] - .1; hd = ss(c[3] + 2.2, c[3] + 3.2, t) * (1 - ss(c[4] - .4, c[4] + .4, t)); x = 960 if last else lerp(820, 960, ss(c[4] - .4, c[4], t)); bust(b, x, 370, 1.85, .85, .12, 1, .3); head(b, x, 370, 1.85, DARK, 'curly', 1, wear='cook' if t < c[3] + 1 else None, look=.0 if last else .55 * sin(t * .8) * hd, sad=.15); nm = s.w(1, 'maalin', c[2] + 3) - .8; b.text('Ali Maow Maalin', 1530, 220, 84, 'sc', ss(nm, nm + .7, t), back=True)
        if hd > .02: arm_(b, [(lerp(1500, 1300, hd), 900), (1240, 830), (lerp(1200, 780, hd) + 0, 840)], 130, DARK[0] + .1, DARK[1], 92); b.at(lerp(1160, 740, hd), 838, -1, 1); hand_(b, 0, 0, 1.6, .12, DARK[0] + .12, DARK[1]); b.__exit__()
        e = c[4] + .3; P = [(-40, TY), (330, 760), (560, 850), (700, 846 + sway(t, 3)), (860, 880), (1000, 868)]; b.thread(P + ([(1300, 760), (1960, TY)] if t < e - .4 else []), 11); return
    T = t - c[5]; k = c[6] - .2
    if t < k:
        b.cut([(0, 850), (1920, 852)], 5); X = [330 + i * 330 for i in range(5)]
        for i, x in enumerate(X): b.form([(x - 130, 850), (x - 130, 470), (x + 130, 470), (x + 130, 850)], .32, 1.5, smooth=False); b.form([(x - 150, 474), (x, 380), (x + 150, 474)], .5, .8, smooth=False); op = ss(1.1 * i + .5, 1.1 * i + 1.1, T); b.solid([(x - 46, 850), (x - 46, 620), (x + 46, 620), (x + 46, 850)], smooth=False); op > 0 and (b.form([(x - 46, 850), (x - 46, 620), (x + 46, 620), (x + 46, 850)], .9 * op, .1, smooth=False), small(b, x - 8, 848, 190, .55, skirt=True), small(b, x + 26, 848, 110, .55))
        ax = 200 + min(T * 1.0, 5.) * 300; small(b, ax, 880 - 7 * abs(sin(t * 5)), 290, .98); return
    b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .05, .8, smooth=False, edge=0); q = ss(k + .3, s.dur, t); b.dim = 1 - .35 * q; bust(b, 960, 370, 1.85, .85, .12, 1, .3); head(b, 960, 370, 1.85, DARK, 'curly', 1, old=1., look=0); b.dim = 1.; b.text('1954–2013', 1530, 420, 92, 'sc', ss(k + .4, k + 1.2, t), back=True)
@shot
def janet(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1)]
    if t < c[1] - .1:
        b.form([(560, 860), (560, 120), (1360, 120), (1360, 860)], .30, 1.5, smooth=False); [b.solid([(x, y), (x + 92, y), (x + 92, y + 120), (x, y + 120)], smooth=False) for x in (610, 760, 910, 1070, 1220) for y in (170, 350, 530, 700) if not (x == 910 and y == 700)]; q = ss(1.6, 3., t); b.form([(910, 530), (1002, 530), (1002, 650), (910, 650)], .95, .3, smooth=False); u = ss(3.2, s.e(0) - 4 if s.e(0) > 9 else c[1], t); b.form([(910, 350), (1002, 350), (1002, 470), (910, 470)], .15 + .8 * ss(c[1] - 1., c[1], t), .3, smooth=False); b.text('Birmingham, 1978', 960, 80, 74, 'sc', back=True); b.thread([(956, 640), (930, 600), (980, 560), (940, 510), (970, 460), (948, 420)], 8, q); return
    fin = ss(c[2] + 1.2, s.dur - .3, t); b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .06, 1.3, smooth=False, edge=0); b.dim = 1 - .5 * fin; bust(b, 860, 370, 1.8, .7, .1, 1, .35); head(b, 860, 370, 1.8, PALE, 'long', 1, look=0); 
    with b.at(860, 860, 1.5): b.form([(-80, -50), (-30, -50), (-16, -74), (34, -74), (46, -50), (90, -50), (90, 46), (-80, 46)], .5, .3, smooth=False); b.solid(b.oval(8, 0, 40)); b.cut(b.oval(8, 0, 34), 5, close=True); b.solid(b.oval(20, -12, 7), 'white')
    b.dim = 1.; b.text('Janet Parker', 1450, 330, 110, 'sc', ss(c[1] + .2, c[1] + .9, t), back=True); b.thread([(-40, 1000), (300, 930), (600, 900), (740, 868 + sway(t, 2))], 9)
@shot
def end(s, t, b):
    c = [s.c(0), s.c(0, 1), s.c(1), s.c(1, 1), s.c(2), s.c(2, 1)]
    if t < c[2] - .2: u = ss(.2, 2.2, t); b.form(b.oval(960, 1010, 900, 560), .55 * u + .02, .02, (960, 460), (960, 1010), .05, edge=0); [b.cut([(960 + 640 * cos(a), 940 + 460 * sin(a)), (960 + (900 + 160 * (i % 2)) * cos(a), 940 + (650 + 110 * (i % 2)) * sin(a))], 6, u) for i, a in enumerate(np.linspace(-pi + .15, -.15, 25))]; b.text('1980', 960, 560, 330, 'sc', ss(.6, 1.6, t), back=True); b.cut([(0, 860), (1920, 860)], 6, smooth=False); g = r_(3); [small(b, 80 + i * 74, 862, g.uniform(110, 170), .95, skirt=i % 3 == 1) for i in range(25)]; return
    if t < c[4] - .2:
        W_ = [s.w(1, 'cow', c[2] + .8), s.w(1, 'man', c[2] + 1.8), s.w(1, 'orphans', c[3] - .8), s.w(1, 'girls', c[3] + .5), s.w(1, 'ring', c[3] + 1.6), s.w(1, 'child', c[3] + 2.6)]; X = [190 + i * 308 for i in range(6)]; b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .05, .4, smooth=False, edge=0)
        for i, x in enumerate(X):
            a = ss(W_[i] - .4, W_[i] + .3, t); b.dim = a
            if a < .02: continue
            b.form([(x - 142, 190), (x + 142, 190), (x + 142, 760), (x - 142, 760)], .14, .3 + .5 * i, smooth=False); [(q.save(), q.clipRect(skia.Rect.MakeLTRB(x - 140, 192, x + 140, 758))) for q in b.all]
            if i == 0: cow(b, x - 10, 460, .62, t)
            if i == 1: bust(b, x, 390, .95, .75, .1); head(b, x, 390, .95, DARK, 'curly', 1)
            if i == 2: [(bust(b, x - 96 + 48 * (j % 5) + 20 * ((j // 5) % 2), 300 + 92 * (j // 5), .26, .6, .1, wide=.7), head(b, x - 96 + 48 * (j % 5) + 20 * ((j // 5) % 2), 300 + 92 * (j // 5), .26, PALE, 'short', 1, child=1.)) for j in range(22)]
            if i == 3: [(bust(b, x + dx, 420 + dy, .60, .55, .1, wide=.72), head(b, x + dx, 420 + dy, .60, DARK, 'curly', 1, child=.8)) for dx, dy in ((-78, 0), (78, 0), (0, 70))]
            if i == 4: hut(b, x, 500, 1.1, .95); [hut(b, x + 92 * cos(q), 480 + 150 * sin(q), .55, .7) for q in np.linspace(0, 2 * pi, 8)[:-1]]; b.thread([(x + 122 * cos(q), 466 + 205 * sin(q)) for q in np.linspace(0, 2 * pi, 30)], 7)
            if i == 5: bust(b, x, 400, .95, .8, .12, wide=.75); head(b, x, 400, .95, MID, 'long', 1, child=1., mouth=.6 * abs(sin(t * 6)))
            [q.restore() for q in b.all]
        b.dim = 1.; u = ss(W_[0] - .4, W_[5] + .6, t); b.thread([(-40, TY), (60, 770)] + [(x, 800 + 14 * (-1) ** i + sway(t + i, 3)) for i, x in enumerate(X)] + [(1860, 760)], 9, u); return
    T = t - c[4]; b.form([(0, 0), (1920, 0), (1920, 1080), (0, 1080)], .05, .06, smooth=False, edge=0); arm_(b, [(2000, 420), (1700, 470), (1420, 540)], 250, PALE[0], PALE[1], 160); b.at(1360, 556, -1, 1); hand_(b, 0, 0, 2.5, .16, PALE[0], PALE[1] + .1); b.__exit__(); q = ss(c[5] - .2, c[5] + 1.6, t); f = [(-40, TY), (220, 650), (430, lerp(640, 690, q)), (640, lerp(610, 790, q) + sway(t, 3) * (1 - q)), (800, lerp(560, 850, q)), (930, lerp(520, 858, q))]; b.thread(f, 12); b.solid(b.oval(f[-1][0], f[-1][1], 1), a=0)
@shot
def credit(s, t, b): b.solid([(180, 230), (1740, 230), (1740, 800), (180, 800)], smooth=False); b.text('Uio  &  Claude', 960, 500, 170, 'sc', ss(.3, 1.2, t)); b.thread([(-40, TY), (200, 690), (480, 720), (700, 716 + sway(t, 2)), (820, 730)], 9)

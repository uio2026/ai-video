"""One function for each shot: it gets the shot, the time inside it and a sheet of paper, and may move the camera."""
from cast import *
class Shot:
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]
    return _t
def quote(s, sh, l, x, y, t, size=64, k0=0, gap=1.08, cols=None, dx=1.35, dark=1.1):
    """Zhuangzi's own words, written down the page while they are spoken."""
    import re
    i = 0
    for q in sh.lines[l]['caps'][k0:]:      # one column for each breath
        P = [p for p in re.split('[，。？：；“”、]', q['zh']) if p]; a, b = q['start'] - sh.start, q['end'] - sh.start; n = sum(map(len, P)); m = 0
        for tx in P: u = (t - a - (b - a) * .92 * m / n) / max((b - a) * .92 * len(tx) / n, .1); s.text(tx, x - i * size * dx, y, size, 'MaShan', dark, min(max(u, 0), 1), gap=gap); m += len(tx); i += 1
def flower(s, x, y, t, show, k=1.):
    k *= 1.5
    if show > 0: s.stroke([(x, y), (x + 6, y - 60 * k), (x - 4 + 5 * math.sin(t + x), y - 118 * k)], [3, 2.4, 1.6], .9, dry=.2, show=show); u = ss(.7, 1, show); [s.dot(x - 4 + 5 * math.sin(t + x) + 15 * k * math.cos(a), y - 122 * k + 12 * k * math.sin(a), 12 * k * u, .30, ry=8 * k * u, rot=a, wet=.5) for a in np.linspace(0, 6.283, 7)[:-1]]; s.dot(x - 4 + 5 * math.sin(t + x), y - 122 * k, 5 * k * u, 1.0); s.stroke([(x + 3, y - 30 * k), (x + 34 * k, y - 62 * k), (x + 52 * k, y - 58 * k)], [1, 7, 1], .7, wet=.35, show=show)
def path(t, P): n = len(P) - 1; u = min(max(t, 0), 1) * n; return curve(P, 200)[int(min(u / n, 1) * 199)]
def hook(sh, t, s):
    w, q = sh.c(2) - .2, sh.c(3); fly = path(t / w, [(-80, 260), (330, 420), (560, 300), (820, 470), (1050, 260), (1360, 420), (1500, 640), (1180, 560), (1010, 610), (890, 676)])
    for i, (x, y, k) in enumerate(((300, 860, 1.), (520, 890, .8), (830, 900, 1.1), (1090, 880, .85), (1400, 900, 1.05), (1610, 880, .8), (150, 890, .7))): flower(s, x, y, t, ss(.6 + .55 * i, 2.4 + .55 * i, t) * (1 - ss(w - 3.0, w - 1.4, t)), k)
    a = ss(w - 2.6, w - .4, t)
    if a > 0: s.stroke([(560, 830), (900, 846), (1460, 832)], [3, 9, 4], .9 * a, dry=.5); person(s, 1020, 830, t, 'z', 1.45, pose='lie', eyes=float(t > q - .9), look=.3 * math.sin(t * 2) * (t > q), brow=(t > q) * .8); grass(s, 620, 836, 9, 70, t, .7 * a); grass(s, 1470, 836, 12, 80, t, .7 * a, seed=3); tree(s, 1560, 850, t, .72, ss(w - 2.4, w - .2, t), leaves=1., seed=6, lean=-.25)
    x, y = fly if t < w else (850 + 4 * math.sin(t), 738); butterfly(s, x, y - (0 if t < w else 30 * abs(math.sin((t - q) * 1.2)) * (t > q + .8)), t, 1.25 if t < w else .95, .35 * math.sin(t * 1.3), rest=float(w <= t < q + .8)); z = lerp(1., 1.5, ss(w, w + 2.5, t)); return dict(view=(lerp(960, 960, 0), lerp(540, 640, ss(w, w + 2.5, t)), z))
def title(sh, t, s):
    for i, ch in enumerate('谁在做梦'): s.text(ch, 560 + 268 * i, 230, 270, 'MaShan', 1.35, ss(.3 + .55 * i, 1.2 + .55 * i, t), wet=.3)
    s.text('Who Is Dreaming?', 960, 690, 92, 'Cormorant', 1.1, ss(2.7, 4.0, t), vertical=False, wet=.1); u = ss(2.6, 4.2, t); p = path(u, [(2000, 140), (1700, 330), (1560, 180), (1545, 700)]); mountain(s, -200, 2100, 1090, 200, .32, 260, 12, show=ss(.2, 2.5, t)); butterfly(s, p[0], p[1], t, 1.35, .2 * math.sin(t * 1.7), rest=float(u >= 1))
    return dict(view=(960, 540, 1.02 + .004 * t))
def who(sh, t, s):
    a = ss(.0, 2.4, t); mountain(s, 700, 2100, 560, 330, .34, 420, 21, show=a); X, Y = mountain(s, -200, 1250, 640, 300, .55, 420, 23, show=ss(.5, 3, t)); pines(s, X, Y, (26, 29, 33, 47, 50), 1.1, ss(1.5, 3, t)); s.stroke([(200, 905), (900, 930), (1780, 900)], [3, 10, 4], .8, dry=.55, show=ss(.8, 2.4, t)); h = sh.c(3) - .3; g = sh.c(4) - .2; st = sh.c(2) - .2
    x = lerp(960, 700, ss(h, h + 1.2, t)); person(s, x, 905, t, 'z', 1.45, pose='sit', talk=0, look=.5 * math.sin(t * .8), tilt=-.25 * ss(g + 2.4, g + 3.2, t), eyes=1, arm=(60, -70)); b = ss(sh.c(1, 1) - .2, sh.c(1, 1) + .8, t)
    if b > 0 and t < h + .5:      # a scroll of bamboo slips
        for i in range(int(13 * b)): s.stroke([(x + 215 + 21 * i, 800), (x + 215 + 21 * i, 904)], 7.5, .30, wet=.2); s.stroke([(x + 215 + 21 * i, 812), (x + 214 + 21 * i, 890)], 1.6, .9, dry=.75)
        s.stroke([(x + 205, 826), (x + 215 + 21 * 13 * b, 826)], 1.5, .8); s.stroke([(x + 205, 878), (x + 215 + 21 * 13 * b, 878)], 1.5, .8)
    if st < t < h + .4:
        for i in range(3): u = ss(st + .5 * i, st + .5 * i + .9, t) * (1 - ss(h - .3, h + .3, t)); u > .05 and person(s, 330 + 190 * i - (180 if i == 2 else 0) * 0, 905 + 6 * i, t + i, 'o', .74 * (.7 + .3 * u), pose='sit', arm=(70, -40 + 6 * math.sin(t * 9 + i)), eyes=1., look=.4)
    if t > h: u = ss(h, h + 1.6, t); hx = lerp(2050, 1240, u); ta = float(t > g); person(s, hx, 905, t, 'h', 1.5, face=-1, talk=ta * (t < g + 4.2), arm=(72, -200 + 26 * math.sin(t * 7)) if ta and t < g + 4.4 else (34, -128), walk=t * 7 if u < 1 else None, brow=ta)
    if t > g:
        for i, tx in enumerate(('一', '二', '三')): v = ss(g + .5 + .7 * i, g + .9 + .7 * i, t) * (1 - ss(g + 4, g + 4.8, t)); v > 0 and s.text(tx, 1080 - 6 * i, 470 + 62 * i, 56, 'MaShan', 1.0 * v, 1., vertical=False)
        p = path((t - g - 1.5) / 5, [(300, 330), (520, 470), (640, 380), (760, 520), (690, 560)]); t > g + 1.5 and butterfly(s, p[0], p[1], t, .95, .3 * math.sin(t))
    return dict(view=(960, 560, 1.0 + .004 * t))
def bird(s, x, y, t, k=1., dark=1.2, flap=0.):
    """Peng: two wings that are mostly weather."""
    with s.at((x, y), k):
        f = math.sin(flap)
        for sd in (-1, 1):
            for j in range(9): u = j / 8; L = 700 * (1 - .45 * u); a = [(sd * 30, -10 + 9 * j), (sd * L * .45, -190 * (.5 + .5 * f) * (1 - .3 * u) + 30 * j), (sd * L, -40 - 150 * f * (1 - u * .5) + 42 * j)]; s.stroke(a, [13, 34 - 2 * j, 24 - 1.5 * j, 5], [dark, dark * .85, dark * .6], dry=[.05, .85], wet=.4)
        s.stroke([(-30, 60), (0, 10), (70, -50), (128, -62)], [18, 46, 34, 16], dark * 1.1, wet=.5, dry=.1); s.stroke([(128, -64), (170, -58), (186, -40)], [13, 8, 2], dark, wet=.1); s.dot(134, -72, 5, .02, cover=.99); s.dot(135, -72, 2.4, 1.5); [s.stroke([(-30, 50), (-120 - 20 * i, 90 + 34 * i), (-240 - 30 * i, 100 + 60 * i)], [14, 22, 4], dark * .9, dry=[.1, .8]) for i in range(4)]
def kun(sh, t, s):
    f, b, w, sm, e = sh.c(1) - .3, sh.c(2) - .2, sh.c(3) - .3, sh.c(4) - .4, sh.c(5) - .3
    if t < b + .9:
        a = ss(0, 2.5, t); [s.ribbon([(-60, 430 + 130 * i), (900, 410 + 130 * i), (1980, 440 + 130 * i)], [(-60, 900 + 90 * i), (900, 900 + 90 * i), (1980, 900 + 90 * i)], .30 * a, kind=1, wet=.8) for i in range(3)]; water(s, 440, 1040, t, 16, .5 * a); u = (t - .6) / (b + .5 - .6); X = lerp(3600, -300, u); L = 1500
        if t > .6:
            q = np.linspace(0, 1, 26); P = np.c_[X - 1200 + L * 1.25 * q, 740 + 46 * np.sin(q * 4 - t * 1.4)]; w_ = 190 * np.sin(np.pi * np.clip(q * .92 + .06, 0, 1)) ** .8; s.ribbon(P - np.c_[0 * q, w_], P + np.c_[0 * q, w_ * .8], .95, kind=2, wet=.75, dry=.08); s.ribbon(P - np.c_[0 * q, w_], P + np.c_[0 * q, w_ * .3], .7, kind=1, wet=.6); p = P[-1]; [s.stroke([p + (-20, 0), p + (150, sd * 90), p + (330, sd * 210)], [40, 90, 12], 1.0, dry=[.1, .8], wet=.5) for sd in (-1, 1)]; s.stroke([P[11] - (0, w_[11] * .9), P[13] - (0, w_[13] + 150), P[17] - (0, w_[17] + 30)], [20, 60, 6], .95, dry=[.1, .8]); s.dot(P[3][0], P[3][1] - 34, 13, .02, cover=.99); s.dot(P[3][0], P[3][1] - 34, 6, 1.5); [s.stroke([(P[i][0], P[i][1] - w_[i] * .5), (P[i][0] + 34, P[i][1]), (P[i][0], P[i][1] + w_[i] * .4)], 2.4, .02, cover=.8) for i in range(7, 24, 2)]
        bx, by = 1480 - 10 * t, 438 + 6 * math.sin(t * 1.4); s.stroke([(bx - 44, by - 6), (bx, by + 8), (bx + 46, by - 8)], [2, 6, 2], 1.2); s.stroke([(bx, by), (bx + 2, by - 62)], 1.8, 1.); s.dot(bx + 14, by - 18, 6, 1.1)
        t > f and quote(s, sh, 1, 560, 60, t, 50, dx=1.7, gap=.98); return dict(run=ss(b - .2, b + .9, t), view=(960, 540, 1.0), fade_ink=1 - ss(b + .3, b + .9, t))
    if t < sm:
        u = ss(b + .8, w + .6, t); mountain(s, -200, 1400, 1010, 130, .5, 200, 31, peaks=2.); mountain(s, 900, 2150, 1030, 110, .38, 180, 33, peaks=2.); y = lerp(900, 430, u) + 14 * math.sin(t * 1.1); bird(s, lerp(760, 1050, (t - b) / (sm - b)), y, t, lerp(.7, 1.02, u), 1.25 * u, flap=t * 1.7); [s.stroke([(200 + 380 * i, 300 + 120 * (i % 3)), (420 + 380 * i, 280 + 120 * (i % 3)), (640 + 380 * i, 310 + 120 * (i % 3))], [3, 16, 2], .10, wet=.9) for i in range(4)]; t > w and quote(s, sh, 3, 215, 70, t, 60); return dict(run=1 - ss(b + .8, b + 2.4, t), view=(960, 540, lerp(1.25, 1., ss(b, w + 2, t))))
    s.stroke([(-40, 700), (420, 640), (900, 660), (1420, 600)], [22, 17, 12, 5], 1.05, dry=[.2, .6]); s.stroke([(700, 650), (860, 560), (1010, 540)], [9, 6, 3], 1., dry=.4); [s.stroke([(x, y), (x + 40, y - 34), (x + 104, y - 26)], [2, 17, 2], .8, wet=.5) for x, y in ((1000, 545), (870, 565), (1380, 604), (240, 660), (1180, 625))]; la = float(sm + .8 < t < e); up = ss(e, e + .6, t)
    with s.at((520, 632 - 9 * abs(math.sin(t * 9)) * la), 1.7): s.ribbon([(-40, -16), (0, -38), (44, -24)], [(-40, 4), (0, 6), (44, 0)], .9, kind=2, wet=.35); s.stroke([(-8, -30), (-60, -22), (-108, 4)], [6, 15, 3], .28, wet=.3); s.stroke([(-6, -30), (-64, -26), (-108, 4)], 1.4, .9); s.dot(38, -26, 14, 1.1, ry=12); s.dot(44, -34 - 2 * up, 5, .02, cover=.99); s.dot(45, -34 - 3 * up, 2.2, 1.5); [s.stroke([(x, 0), (x + 5, 10), (x + 2, 18)], 1.6, 1.) for x in (-20, 0, 20)]
    with s.at((1010, 520 - 12 * abs(math.sin(t * 8 + 1)) * la), 1.9, flip=True): s.stroke([(-74, 16), (-30, -6), (8, -22), (34, -36)], [5, 21, 25, 15], .75, wet=.55, dry=.08); s.stroke([(-72, 14), (-110, 30), (-138, 36)], [6, 9, 3], .95, dry=.4); s.stroke([(-2, -20), (-34, -4), (-76, 18)], [5, 13, 3], 1.1, dry=.3); s.dot(38, -44 - 3 * up, 16, .8, ry=15, wet=.4); s.dot(43, -47 - 5 * up, 2.6, 1.6); s.stroke([(52, -44 - 5 * up), (64, -40 - 7 * up + 4 * la * math.sin(t * 12))], [3, 1], 1.2); [s.stroke([(x, -2), (x + 2, 12)], 1.5, 1.) for x in (-4, 8)]
    if t > e: bird(s, lerp(-1100, 3000, (t - e) / 4.6), 330, t, 1.9, .26, flap=t * 1.2)
    return dict(view=(780, 560, 1.12 + .004 * (t - sm)))
def tree_(sh, t, s):
    a, z, n = sh.c(1) - .2, sh.c(2) - .3, sh.c(3) - .3; mountain(s, -200, 1100, 620, 190, .22, 300, 41, wet=.8); s.stroke([(120, 930), (900, 950), (1800, 925)], [4, 12, 5], .85, dry=.55); tree(s, 1010, 940, t, 1.42, ss(.1, 3.4, t), seed=11, lean=.12, depth=5); [grass(s, x, 940, 7, 60, t, .7, seed=x) for x in (820, 1210, 1500)]
    c = (t - sh.c(0, 1) - .2) / 4.2
    if 0 < c < 1 and t < z: x = lerp(2020, -120, c); person(s, x, 962, t, 'o', 1.0, face=-1, walk=t * 7, arm=(40, -160), eyes=1.); s.stroke([(x - 52, 962 - 236), (x + 20, 962 - 190)], [3, 3], 1.1); s.dot(x - 58, 962 - 240, 20, 1.2, ry=11, rot=.5)
    if t < z: person(s, 420, 935, t, 'h', 1.25, talk=float(sh.c(0) < t < a), arm=(86, -206 + 8 * math.sin(t * 3)) if t < a else None, brow=.6); person(s, 640 if t < a else 640, 938, t, 'z', 1.15, pose='sit', talk=float(a < t < z), tilt=-.15)
    else: person(s, 400 if t < n else 420, 935, t, 'h', 1.25, arm=(8, -150), arm2=(20, -160), brow=1. * (t > n), look=.2, eyes=float((t * .8) % 1 > .12)); person(s, 640, 946, t, 'z', 1.1, pose='lie', eyes=float(t < z + 1.4))
    if t > n: p = path((t - n) / 3.6, [(1500, 240), (1250, 420), (900, 700), (532, 844)]); butterfly(s, p[0], p[1], t, .9, .2, rest=float(t > n + 3.6))
    return dict(view=tuple(keys(t, (0, (960, 540, 1.)), (a, (900, 560, 1.03)), (n, (760, 640, 1.18)), (sh.dur, (700, 680, 1.28)))))
def ding(sh, t, s):
    k2, k4, k5, end = sh.c(2) - .3, sh.c(4) - .3, sh.c(5) - .3, sh.c(6) - .3; beat = t * 2 * math.pi / 1.0
    def cook(x, y, f, dance, arm): person(s, x, y - 16 * abs(math.sin(beat / 2)) * dance, t, 'o', 1.4, face=f, arm=arm, lean=.12 * math.sin(beat / 2) * dance, eyes=0. if dance else 1.); ax = x + f * 1.4 * arm[0]; ay = y + 1.4 * arm[1] - 16 * abs(math.sin(beat / 2)) * dance; s.stroke([(ax, ay), (ax + f * 70, ay - 28)], [5, 9, 3], .55, dry=.3); s.stroke([(ax - f * 16, ay + 6), (ax + f * 10, ay - 4)], 4, 1.3)
    if t < k4:
        s.stroke([(150, 900), (900, 925), (1800, 895)], [4, 11, 5], .8, dry=.55); sp = ss(.6, k2 + 3, t) * .55; ox(s, 900, 900, t, 1.35, split=sp, nod=.1 * math.sin(t)); d = 1. if t < k2 else 0; cook(1650 + 30 * math.sin(beat / 4) * d, 905, -1, d, (74, -190 + 40 * math.sin(beat / 2) * d)); person(s, 250, 900, t, 'd', 1.0, pose='sit', eyes=1., brow=.5)
        n1 = ss(sh.c(1), sh.c(1) + .6, t) * (1 - ss(k2 - .4, k2, t))
        if n1 > 0:
            for i in range(14): x = 640 + 48 * i; b = i >= 2 - 1 and t > sh.c(1, 1) + .1 * i or i == 0; b and s.stroke([(x, 200), (x + 10, 130)], [6, 10, 3], .8 * n1, dry=.45)
        t > k2 and quote(s, sh, 2, 1545, 56, t, 56, dx=1.5); t > sh.c(3) and [s.stroke([(700 + 200 * i, 180 + 24 * (i % 2)), (770 + 200 * i, 176 + 24 * (i % 2)), (840 + 200 * i, 186 + 24 * (i % 2))], [15, 8, 16], .12, wet=.3) for i in range(3)]; return dict(view=(960, 560, 1.0))
    if t < end:      # inside a joint, very large
        g = 74; sl = ss(k5, k5 + 1.2, t); u = keys(t, (k4 + .8, 0), (k5 - .4, .50), (k5 + 2.2, .54), (k5 + 3.4, 1.05)); X = np.linspace(-60, 1980, 50); f = lambda x: 520 + 70 * np.sin(x * .0042) + 26 * np.sin(x * .011 + 1); w_ = lambda x: g * (1 - .62 * np.exp(-((x - 1130) / 150) ** 2)) + 6 * np.sin(x * .03)
        s.ribbon(np.c_[X, 0 * X - 80], np.c_[X, f(X) - w_(X)], .13, kind=2, wet=.5); s.ribbon(np.c_[X, f(X) + w_(X)], np.c_[X, 0 * X + 1160], .13, kind=2, wet=.5); s.stroke(np.c_[X, f(X) - w_(X)][::4], [8, 11, 9], 1.1, dry=.35, n=90); s.stroke(np.c_[X, f(X) + w_(X)][::4], [8, 11, 9], 1.1, dry=.35, n=90); [s.stroke([(x, y), (x + 60, y + 14), (x + 130, y)], [2, 5, 1], .35, dry=.6) for x, y in ((200, 180), (560, 260), (980, 150), (1400, 240), (300, 860), (760, 930), (1240, 850), (1620, 920))]
        xk = lerp(-700, 2100, float(u)); q = np.linspace(xk - 900, xk, 40); y = f(q) + 3 * math.sin(t * 9) * sl; s.ribbon(np.c_[q, y - 24 * np.clip((xk - q) / 300, 0, 1) ** .6 - 1.2], np.c_[q, y + 1.5], [.42] * 40, kind=2, wet=.1); s.stroke(np.c_[q, y][::4], [1.6, 2., 1.1], 1.4, n=60, wet=0); return dict(view=(float(keys(t, (k4, 700), (k5, 900), (k5 + 1.2, 1080), (end, 1080))), 540, float(keys(t, (k4, 1.05), (k5, 1.1), (k5 + 1.2, 1.7), (end, 1.55)))))
    s.stroke([(150, 900), (900, 925), (1800, 895)], [4, 11, 5], .8, dry=.55); person(s, 620, 900, t, 'd', 1.45, pose='sit', talk=float(t < sh.e(6) - .1), arm=(70, -90), brow=.6, tilt=.14 * ss(sh.c(6, 1) + .6, sh.c(6, 1) + 1.2, t)); cook(1240, 905, -1, 0, (30, -110)); mountain(s, 300, 2100, 560, 200, .2, 330, 47, wet=.8); return dict(view=(940, 640, 1.18))
def bridge_(sh, t, s):
    c = sh.c; last = c(7) - .3
    if t < last:
        mountain(s, -200, 1300, 420, 210, .22, 300, 51, wet=.85); mountain(s, 1000, 2150, 450, 170, .30, 260, 53, wet=.8); Y = bridge(s, 180, 1740, 760, 215, ss(0, 2.2, t)); water(s, 800, 1050, t, 12, .45); w = ss(.2, c(1) - .3, t); zx, hx = lerp(330, 830, w), lerp(480, 1110, w); mv = t * 6 if w < 1 else None; T_ = lambda a, b=None: float(c(a) < t < sh.e(a)); win = float(c(4) < t < sh.e(4) + .6)
        person(s, zx, Y(zx) + 4, t, 'z', 1.0, talk=T_(1) + T_(3) * (t > c(3, 1)) + T_(5) + T_(6), arm=(74, -96) if t > c(1) and t < c(2) else (70, 20 - 60) if t > c(6) else None, walk=mv, look=.3, tilt=.12 * float(c(1) < t < c(2)) + .1 * float(t > c(6))); person(s, hx, Y(hx) + 4 - 34 * abs(math.sin(t * 7)) * win * (t > c(4, 2) - .2), t, 'h', 1.0, face=-1 if w >= 1 else 1, talk=T_(2) * (t > c(2, 1) - .1) + T_(4), arm=(76, -226) if win else (80, -190 + 12 * math.sin(t * 6)) if T_(2) else None, brow=win + T_(2), walk=mv)
        for i in range(7): a = t * .42 + i * .9; x = 960 + 560 * math.sin(a * .7 + i); y = 868 + 44 * math.sin(a * 1.3 + 2 * i); v = math.cos(a * .7 + i); fish(s, x, y, t + i, 1.0 + .12 * (i % 3), .18 * math.sin(a), .85, flip=v < 0)
        if c(2, 1) - .1 < t < c(3): quote(s, sh, 2, 1690, 70, t, 60, k0=1)
        if c(3, 1) - .1 < t < c(4): quote(s, sh, 3, 250, 70, t, 60, k0=1)
        if win: [s.text(ch, 1290 + 92 * i, 250 + 30 * (i % 2), 66, 'MaShan', 1., ss(c(4, i) if i < 3 else 0, (c(4, i) if i < 3 else 0) + .4, t), vertical=False) for i, ch in enumerate(('一', '二', '三'))]
        return dict(view=tuple(keys(t, (0, (960, 560, 1.)), (c(2), (965, 520, 1.12)), (c(5), (930, 540, 1.16)), (c(6) + 1, (870, 640, 1.2)))))
    water(s, 200, 1000, t, 12, .3); fish(s, 960 + 10 * math.sin(t), 560, t * .8, 6.2, .02 * math.sin(t * 2), .95, stare=1.); u = t - last; [s.stroke(np.c_[1330 + 26 * i + r * np.cos(a := np.linspace(0, 6.28, 12)), 420 - 90 * i - 60 * u + r * np.sin(a)], 1.8, .6, n=36) for i, r in ((0, 12), (1, 18), (2, 9)) if u > 1.2]; return dict(view=(1010, 550, 1.0 + .012 * u))
def official(s, x, y, t, k, f, **a): person(s, x, y, t, 'd', k, face=f, **a)
def turtle_(sh, t, s):
    c = sh.c; b1, b2, m = c(1) - .3, c(2) - .3, c(4, 1) - .5
    if t < b1 or c(3) - .3 < t < m:
        mountain(s, 800, 2150, 430, 260, .26, 330, 61, wet=.85); s.ribbon([(-60, 760), (500, 800), (800, 900), (900, 1140)], [(-60, 1140), (300, 1140), (600, 1140), (800, 1140)], .30, kind=1, wet=.6); water(s, 780, 1040, t, 12, .4, 850, 1920); grass(s, 760, 900, 14, 130, t, .9, 90); person(s, 560, 830, t, 'z', 1.35, pose='sit', talk=float(c(3) + 9 < t), arm=(96, -92), eyes=1.); s.stroke([(690, 706), (980, 560), (1290, 500)], [3.4, 2.4, 1.2], 1.1, dry=.3); s.stroke([(1290, 500), (1300, 700), (1296 + 5 * math.sin(t), 872)], .9, .7); s.dot(1296 + 5 * math.sin(t), 872 + 3 * math.sin(t * 2.3), 6, 1.2)
        u = ss(.3, 2.2, t); wk = t * 7 if t < 2.2 else None; bow = .0 if t < 2.6 else .16 * ss(2.6, 3.2, t); [official(s, lerp(-300, 150 + 150 * i, u), 800 + 8 * i, t + i, 1.08, 1, walk=wk, lean=bow, talk=float(2.8 < t < c(0, 1)) + float(c(3) < t < c(3) + 1.8), arm=(66, -150)) for i in (0, 1)]; return dict(view=(900, 600, 1.05))
    if t < b2:      # the box in the temple
        u = ss(b1, b1 + 1.4, t); [s.stroke([(x, 120), (x + 3, 900)], [22, 19, 23], .75 * u, dry=.5) for x in (360, 1560)]; s.stroke([(200, 150), (960, 96), (1720, 150)], [16, 30, 16], 1.0 * u, dry=.35); s.stroke([(300, 908), (960, 920), (1630, 906)], [6, 14, 6], .9, dry=.5); [s.ribbon([(660 - 60 * i, 730 + 60 * i), (1260 + 60 * i, 730 + 60 * i)], [(660 - 60 * i, 788 + 60 * i), (1260 + 60 * i, 788 + 60 * i)], .16 + .1 * i, kind=2) or s.stroke([(660 - 60 * i, 730 + 60 * i), (1260 + 60 * i, 730 + 60 * i)], 4, 1., dry=.3) for i in range(3)]
        s.ribbon([(760, 540), (1160, 540)], [(760, 730), (1160, 730)], .10, kind=2, cover=.9); [s.stroke(P, 4, 1.1, dry=.2) for P in ([(760, 540), (760, 730)], [(1160, 540), (1160, 730)], [(760, 540), (1160, 540)], [(760, 730), (1160, 730)])]; turtle(s, 960, 724, t, 1.7, dead=True); [s.stroke([(x, 640), (x + 10 * math.sin(t + x), 560), (x - 14 * math.sin(t * .8 + x), 420), (x + 24 * math.sin(t * .6), 300)], [2, 7, 12, 3], .12, wet=1.) for x in (560, 1360)]; [s.dot(x, 660, 16, .9, ry=22) for x in (560, 1360)]; [official(s, x, 1010, t, .9, f, pose='sit', lean=.12 * f, eyes=0.) for x, f in ((420, 1), (1500, -1))]; return dict(view=(960, 600, 1.04 + .006 * (t - b1)))
    if t < m: 
        a, b = c(2, 1), c(2, 2); s.stroke([(960, 180), (954, 520), (962, 880)], [2, 5, 2], .5, dry=.6); s.ribbon([(330, 560), (700, 560)], [(330, 740), (700, 740)], .08, kind=2); [s.stroke(P, 3.6, 1.) for P in ([(330, 560), (330, 740)], [(700, 560), (700, 740)], [(330, 560), (700, 560)], [(330, 740), (700, 740)])]; turtle(s, 515, 730, t, 1.5, dead=True)
        if t > b - .4: x = 1200 + 34 * (t - b); s.stroke([(1040, 742), (1140, 748), (x - 130, 744)], [2, 7, 5], .8, wet=.5, dry=.2); s.ribbon([(1010, 742), (1400, 752), (1800, 740)], [(1010, 840), (1400, 860), (1800, 840)], .55, kind=1, wet=.7); turtle(s, x, 742, t, 1.35, walk=t * 4)
        person(s, 960, 1040, t, 'z', .95, pose='sit', talk=1., look=-.8 if t < b - .3 else .6); return dict(view=(960, 640, 1.06))
    u = t - m; x = 330 + 150 * u; mud = np.linspace(-40, x - 190, 40); s.ribbon([(-60, 760), (900, 776), (1980, 758)], [(-60, 1120), (900, 1140), (1980, 1120)], .55, kind=1, wet=.75); len(mud) and x > 160 and s.stroke(np.c_[mud, 772 + 20 * np.sin(mud * .012) + 9 * np.sin(mud * .031)][::3], [4, 9, 8, 7], 1.25, dry=.25, n=120); turtle(s, x, 778, t, 1.75, walk=u * 4.4); quote(s, sh, 4, 1660, 90, t, 74, k0=1); [grass(s, gx, 800, 8, 90, t, .8, seed=gx) for gx in (1240, 1500)]; return dict(view=(960, 600, 1.02))
def woman(s, x, y, t, u, k=1.):
    """She is painted out of mist, and goes back into it."""
    a = np.sin(np.pi * np.clip(u, 0, 1)) ** .7; W_ = lerp(1., .25, a)
    with s.at((x, y), k): s.ribbon(curve([(-22, -218), (-44, -150), (-58, -70), (-92, 0)], 26), curve([(20, -218), (40, -150), (52, -70), (90, 0)], 26), .22 * a, kind=2, wet=W_); s.stroke([(-22, -218), (-44, -150), (-58, -70), (-92, 0)], [2, 4, 6, 3], .75 * a, wet=W_, dry=.15); s.stroke([(20, -218), (40, -150), (52, -70), (90, 0)], [2, 4, 5, 3], .7 * a, wet=W_, dry=.15); s.stroke([(-30, -190), (10, -150), (44, -168)], [9, 13, 10], .2 * a, wet=W_); s.dot(0, -250, 23, .10 * a, ry=28, wet=W_); s.stroke([(-24, -238), (-14, -278), (12, -280), (23, -250)], [7, 14, 12, 4], 1.0 * a, wet=W_); s.dot(-8, -292, 15, 1.0 * a, ry=12, wet=W_); s.stroke([(3, -250), (8, -248)], .9, .8 * a, wet=W_); s.stroke([(13, -249), (18, -251)], .9, .8 * a, wet=W_)
def wife(sh, t, s):
    c = sh.c; h, q, m, se, la = c(1) - .3, c(3) - .4, c(4) - .4, c(5) - .4, c(6) - .3
    if t < q:
        s.stroke([(380, 890), (950, 906), (1560, 888)], [3, 8, 3], .6 * ss(0, 2, t), dry=.6); a = ss(.2, 1.8, t); beat = (t * 1.35) % 1; sing = float(t > h); a > .1 and person(s, 800, 890, t, 'z', 1.45, pose='sit', talk=sing * (t < c(2)) * .8, arm=(74, -60 + (26 * (1 - ss(0, .18, beat)) if sing and t < c(2) else 0) - 20), eyes=float(sing), tilt=.1 if t < h else 0, look=0)
        if t > h - .5: s.ribbon(curve([(884, 836), (900, 880), (930, 892), (966, 892)], 16), curve([(1048, 836), (1030, 880), (1000, 892), (966, 892)], 16), .5, kind=2, wet=.4); s.dot(966, 836, 82, .12, ry=16); s.stroke([(884, 836), (966, 852), (1048, 836)], 3, 1.); s.stroke([(884, 836), (966, 820), (1048, 836)], 2.4, .9)
        u = ss(h, h + 1.8, t); t > h and person(s, lerp(2050, 1330, u), 894, t, 'h', 1.45, face=-1, walk=t * 6 if u < 1 else None, talk=float(c(2) < t < sh.e(2)), arm=(70, -170) if t > c(2) else None, brow=float(t > c(2)), eyes=1.); return dict(view=(960, 560, 1.02))
    if t < m: person(s, 960, 800, t, 'z', 1.45, pose='sit', eyes=float(t < c(3, 1) + 1.6), talk=float(t < sh.e(3)) * .5, tilt=.12); s.stroke([(700, 802), (960, 812), (1230, 800)], [2, 7, 2], .55, dry=.6); return dict(view=(960, 640, 1.25 + .012 * (t - q)))
    if t < se:
        n0, n1, n2 = c(4, 1), c(4, 1) + 2.6, c(4, 2); u = keys(t, (m, 0), (n0, .06), (sh.c(4, 2) - .6, .5), (n2 + .2, .5), (n2 + 3., 1.)); a = ss(m, m + 1.5, t); [s.dot(960 + 150 * math.sin(i * 1.9 + t * .25) * (1 + .5 * abs(float(u) - .5)), 640 + 120 * math.cos(i * 2.7 + t * .2), 90 + 30 * math.sin(i), .05 * a * (1 - .7 * math.sin(math.pi * float(u))), ry=60, wet=1.) for i in range(9)]; woman(s, 960, 850, t, float(u), 1.75); return dict(view=(960, 610, 1.04))
    if t < la:      # one branch, four seasons
        p = (t - se) / (la - se) * 4.2; T_ = tree(s, 700, 1010, t, 1.35, 1., leaves=ss(1., 1.5, p) * (1 - ss(2.2, 3.0, p)), seed=17, lean=.42, depth=5, bloom=ss(-.2, .25, p) * (1 - ss(.9, 1.4, p)), snow=ss(3.0, 3.6, p)); r = rnd(4)
        if p > 1.9: [s.dot(T_[i % len(T_)][0] + 60 * math.sin(t * 2 + i) + 40 * z, T_[i % len(T_)][1] + 640 * z, 9, .6 * (1 - z), ry=5, rot=t * 2 + i, wet=.3) for i in range(26) for z in [((p - 1.9) * .8 + r.random()) % 1] if p < 3.3]
        if p > 2.9: [s.dot((r.random() * 1980 + 40 * math.sin(t + i)) % 1960, ((r.random() + t * .10) % 1) * 1000, 5 + 3 * r.random(), .16, wet=.4) for i in range(60)]
        [s.text(ch, 1560, 180 + 170 * i, 120, 'MaShan', 1.0, ss(.02 + i * .95, .4 + i * .95, p), vertical=False) for i, ch in enumerate('春夏秋冬')]; return dict(view=(960, 540, 1.0))
    a = ss(la, la + 2.4, t); mountain(s, -300, 1300, 480, 300, .30 * a, 420, 71, wet=.9); mountain(s, 700, 2300, 560, 330, .45 * a, 420, 73, wet=.8); X, Y = mountain(s, -300, 1700, 820, 210, .75 * a, 380, 75, wet=.6); pines(s, X, Y, (30, 33, 52, 55), .9, a); stop = c(6, 2); person(s, 1230, 930, t, 'z', .62, pose='sit', eyes=1., talk=.5 * float(t < stop)); s.stroke([(1080, 932), (1240, 938), (1420, 930)], [2, 5, 2], .6, dry=.6); return dict(view=(lerp(1100, 960, ss(la, la + 7, t)), lerp(700, 560, ss(la, la + 7, t)), lerp(1.5, 1.0, ss(la, la + 7, t))))
def tomb(s, x, y, k=1., a=1.): s.ribbon(curve([(x - 230 * k, y), (x - 130 * k, y - 120 * k), (x, y - 158 * k), (x + 130 * k, y - 118 * k), (x + 230 * k, y)], 30), np.c_[np.linspace(x - 230 * k, x + 230 * k, 30), np.full(30, y + 4)], .38 * a, kind=1, wet=.6); s.stroke([(x - 230 * k, y), (x - 130 * k, y - 120 * k), (x, y - 158 * k), (x + 130 * k, y - 118 * k), (x + 230 * k, y)], [2, 6, 7, 6, 2], .95 * a, dry=.35); s.ribbon([(x - 42 * k, y - 96 * k), (x + 42 * k, y - 96 * k)], [(x - 42 * k, y + 14), (x + 42 * k, y + 14)], .10, kind=2, cover=.99); [s.stroke(P, 3.4, 1. * a, dry=.2) for P in ([(x - 42 * k, y - 96 * k), (x - 42 * k, y + 14)], [(x + 42 * k, y - 96 * k), (x + 42 * k, y + 14)], [(x - 42 * k, y - 96 * k), (x + 42 * k, y - 96 * k)])]; s.text('惠施', x, y - 92 * k, 42 * k, 'MaShan', 1. * a, gap=1.0)
def mason(s, x, y, t, swing, k=1.2, f=-1, old=0.):
    a = lerp(-2.5, .35, swing); hx, hy = 40, -205; L = 120; tip = np.array([hx + L * math.cos(a), hy + L * math.sin(a)]); person(s, x, y, t, 'o', k, face=f, arm=(hx + 24 * math.cos(a), hy + 24 * math.sin(a)), old=old, lean=.05 * (swing - .5))
    with s.at((x, y), k, flip=f < 0): s.stroke([(hx, hy), tip], [3.4, 3], 1.1, dry=.2); n = np.array([-math.sin(a), math.cos(a)]); s.ribbon([tip - n * 6, tip + n * 40 + 0], [tip - n * 6 + (18 * math.cos(a), 18 * math.sin(a)), tip + n * 52 + (26 * math.cos(a), 26 * math.sin(a))], 1.2, kind=2, wet=.15)
def grave(sh, t, s):
    c = sh.c; a, b, w, d, z = c(2) - .4, c(3) - .3, c(3, 1) + .2, c(5) - .4, c(6) - .4
    bg = lambda: (mountain(s, -200, 1500, 520, 200, .18, 320, 81, wet=.9), s.stroke([(160, 900), (950, 918), (1780, 896)], [3, 9, 4], .75, dry=.6))
    if t < a: bg(); tomb(s, 1230, 900, 1.05, ss(.2, 2.2, t)); tree(s, 1520, 905, t, .8, ss(.6, 3, t), leaves=0., seed=23, lean=-.1, depth=4, dark=.9); u = ss(c(1) - .3, c(1) + 2.6, t); x = lerp(-150, 760, u); t > c(1) - .4 and person(s, x, 902, t, 'z', 1.25, old=1., face=1 if t < c(1, 1) + .8 or u < 1 else -1, walk=t * 5 if u < 1 else None, talk=0., eyes=1.); [person(s, x - 260 - 110 * i, 906, t + i, 'o', .95, walk=t * 5 if u < 1 else None) for i in range(2) if t > c(1)]; return dict(view=(960, 560, 1.03))
    if t < d:      # the story
        near = ss(a, a + .8, t) * (1 - ss(b - .2, b + .6, t)); s.stroke([(260, 900), (960, 914), (1660, 896)], [3, 9, 4], .8, dry=.55); sp = t < w + .28; person(s, 760, 900, t, 'o', 1.4, eyes=1.); nx, ny = 760 + 1.4 * 23, 900 - 1.4 * 250; sp and s.dot(nx, ny, 5.4, .02, cover=.99); sp and s.stroke(np.c_[nx + 5.4 * np.cos(q := np.linspace(0, 6.28, 9)), ny + 5.4 * np.sin(q)], .9, .8, n=20)
        if t > b: sw = ss(w, w + .22, t) if t < w + 2.4 else 1 - ss(w + 2.4, w + 3.4, t); mason(s, 1120, 900, t, sw, 1.4)
        g = t - w
        if 0 < g < 2.6: [s.stroke([(1300 - 60 * i, 330 + 40 * i), (900, 480 + 26 * i), (300 - 20 * i, 430 + 60 * i), (-300, 560 + 50 * i)], [6, 40 - 4 * i, 30, 8], .95 * (1 - ss(.5, 2.6, g)), dry=[.45, .95], wet=.2, show=min(g / .22, 1)) for i in range(6)]; [s.dot(nx - 700 * g * (1 + .1 * i), ny - 40 * g + 9 * i, 2.2, .7 * max(1 - g, 0)) for i in range(5)]
        v = tuple(lerp(np.array([960, 560, 1.05]), np.array([800, 560, 3.0]), near)); return dict(view=v)
    if t < z: s.stroke([(260, 900), (960, 914), (1660, 896)], [3, 9, 4], .8, dry=.55); mason(s, 1120, 900, t, .82, 1.4, old=.8); u = ss(c(5, 1), c(5, 2) + 1.5, t); s.dot(760, 898, 70, .16 * u, ry=12, wet=.8); person(s, 330, 902, t, 'd', 1.1, brow=.5, talk=0) if t < c(5, 2) else None; return dict(view=(960, 580, 1.05 + .008 * (t - d)))
    bg(); tomb(s, 1100, 900, 1.05); tree(s, 1390, 905, t, .8, 1., leaves=0., seed=23, lean=-.1, depth=4, dark=.9); person(s, 760, 902, t, 'z', 1.25, old=1., pose='sit', talk=.5 * float(c(6) < t < sh.e(6)) + .5 * float(c(7) < t < sh.e(7)), eyes=float(t < sh.e(7) + .8)); t > c(7) - .2 and quote(s, sh, 7, 330, 120, t, 88); 
    if t > sh.e(7) + .4: p = path((t - sh.e(7) - .4) / 3.2, [(1900, 330), (1560, 520), (1330, 560), (1100, 772)]); butterfly(s, p[0], p[1], t, .95, .2 * math.sin(t))
    return dict(view=(940, 580, 1.05 + .006 * (t - z)))
def dream(sh, t, s):
    c = sh.c; m, e, f = c(2) - .4, c(3) - .3, c(4) - .3; man = 1 - ss(e + 1.5, e + 5.5, t); bf = 1.
    lie = 1. if t < c(1) else 0.
    if man > .02:
        if t < m: s.stroke([(560, 880), (960, 896), (1440, 878)], [3, 8, 3], .7, dry=.55)
        a = 1. if t < m else .5 + .5 * math.sin((t - m) * 1.5 + math.pi / 2)
        if a > .03 or t >= e: person(s, 1010, 880, t, 'z', 1.5, pose='lie', eyes=float(t > c(1) + .1 and t < m), old=.6, brow=.5 * float(t > c(1)))
    if t < m: p = path((t % 6.5) / 6.5, [(700, 560), (900, 380), (1240, 470), (1380, 300), (1040, 330), (760, 420), (700, 560)]); x, y, k = p[0], p[1], 1.25
    else: u = ss(m, m + 2, t); x, y, k = lerp(900, 1000, u), lerp(430, 470, u), lerp(1.25, 3.6, u * (1 - ss(f, f + 1.5, t))); 
    if t > f: p = path((t - f - .8) / 5.5, [(1000, 470), (1200, 380), (1130, 560), (1500, 420), (2080, 200)]); x, y = p; k = lerp(3.6, 1.2, ss(f, f + 1.5, t))
    if t < c(1) - .2 or t > m - .2 or True: butterfly(s, x, y, t, k, .25 * math.sin(t * .9), rest=float(m < t < f), show=1. if t < m or t > e else .55 - .45 * math.sin((t - m) * 1.5 + math.pi / 2))
    t < m + .1 and (quote(s, sh, 0, 1800, 80, t, 58), t > c(1) - .2 and quote(s, sh, 1, 1620, 80, t, 58)); m - .1 < t < e + 1 and quote(s, sh, 2, 380, 80, t, 64); r = 0. if t < e else .9 * ss(e + 1., e + 5, t); return dict(view=(960, 560, 1.04), run=r if t < f else 0., man=man)
def credit(sh, t, s):
    c = sh.c; s.text('本片由 Uio 和 Claude 制作', 960, 400, 84, 'WenKai', 1.1, ss(.6, 3., t), vertical=False, wet=.12); s.text('This video was created by Uio and Claude.', 960, 540, 62, 'Cormorant', 1.05, ss(1.4, 4., t), vertical=False, wet=.05); s.text('感谢观看  ·  Thanks for watching!', 960, 660, 62, 'WenKai', 1.0, ss(c(0, 1), c(0, 1) + 1.6, t), vertical=False, wet=.1); p = path((t - 3.) / 4.5, [(-60, 760), (420, 620), (700, 840), (1150, 760), (1500, 330)]); t > 3 and butterfly(s, p[0], p[1], t, 1.2, .2 * math.sin(t), rest=float(t > 7.5)); mountain(s, -200, 2100, 1090, 190, .28, 240, 12); return dict(view=(960, 540, 1.0))
SCENES = dict(hook=hook, title=title, who=who, kun=kun, tree=tree_, ding=ding, bridge=bridge_, turtle=turtle_, wife=wife, grave=grave, dream=dream, credit=credit)

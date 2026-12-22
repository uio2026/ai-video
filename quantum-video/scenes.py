"""One function for each shot: it paints one moment on a Page. Fifteen paintings a second."""
from wet import *
from waves import game
r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); bez = lambda *P: [tuple(sum(math.comb(len(P) - 1, i) * (1 - u) ** (len(P) - 1 - i) * u ** i * np.array(q, float) for i, q in enumerate(P))) for u in np.linspace(0, 1, 18)]
ell = lambda x, y, rx, ry, a=0., b=2 * math.pi, n=30: [(x + rx * math.cos(q), y + ry * math.sin(q)) for q in np.linspace(a, b, n)]
def cat(p, x, y, t, k=1., look=(0, 0), paw=0., asleep=False, col='ginger', a=1., pen=1., mouth=0., clean=True, flip=1):
    """The cat, sitting and facing us, with its feet at (x, y). It has an opinion."""
    p.on(x, y, (k * flip, k)); w, l = p.w, p.l; sw = 16 * math.sin(t * 1.7); br = 2 * math.sin(t * 2.2); hx = look[0] * 8
    if asleep:
        body = ell(0, -62, 175, 66 + br); clean and p.spare('poly', body); clean and p.spare('oval', -120, -70, 78, 64); w.poly(body, col, a); w.poly(ell(-120, -70, 76, 62), col, a); w.line(bez((165, -40), (240, 10), (60, 22), (-60, -4)), col, 34, a, True); [w.line([(-10 + 46 * i, -122), (0 + 46 * i, -88)], 'brown', 12, .45 * a) for i in range(3)]
        l.line(ell(0, -62, 175, 66 + br, -2.4, 2.6), 'ink', 6, pen, True); l.line(ell(-120, -70, 78, 64, .3, 5.9), 'ink', 6, pen, True); [w.poly([(-120 + d * 62, -108), (-120 + d * 60, -160), (-120 + d * 20, -130)], col, a) for d in (-1, 1)]; [l.line([(-120 + d * 62, -108), (-120 + d * 60, -160), (-120 + d * 20, -130)], 'ink', 6, pen) for d in (-1, 1)]; [l.line(ell(-120 + d * 30, -74, 14, 9, .2, 2.9), 'ink', 5, pen, True) for d in (-1, 1)]; l.line(bez((165, -40), (240, 10), (60, 22), (-60, -4)), 'ink', 5, pen, True); p.off(); return
    tail = bez((95, -30), (210, -10), (215 + sw, -130), (165 + sw, -205)); body = bez((-104, 0), (-122, -130), (-66, -226), (0, -232), (66, -226), (122, -130), (104, 0)); head = ell(hx * .6, -286, 100, 84); ears = [[(d * 90 + hx * .4, -316), (d * 88 + hx * .3, -414), (d * 26 + hx * .4, -360)] for d in (-1, 1)]
    w.line(tail, col, 32, a, True); l.line(tail, 'ink', 38, pen, True); p.rub.line(tail, 'white', 27, 1., True)
    clean and p.spare('poly', body); clean and p.spare('poly', head); clean and [p.spare('poly', e) for e in ears]
    w.poly([(q[0] + 5, q[1] + 4) for q in body], col, a); w.poly([(q[0] + 6, q[1] + 3) for q in head], col, a); [w.poly(e, col, a) for e in ears]; [w.poly([(q[0] * .96, q[1] * .985 + 2) for q in e], 'rose', .7 * a) for e in ears]; [w.line([(d * 92, -150 + 34 * i), (d * 52, -140 + 34 * i)], 'brown', 13, .5 * a) for d in (-1, 1) for i in range(3)]; [w.line([(q * 26 + hx, -362), (q * 20 + hx, -328)], 'brown', 12, .5 * a) for q in (-1, 0, 1)]
    l.line(body[1:], 'ink', 6, pen, True); l.line(ell(hx * .6, -286, 100, 84, -1.28, .9), 'ink', 6, pen, True); l.line(ell(hx * .6, -286, 100, 84, 2.2, 4.42), 'ink', 6, pen, True); l.line(ell(hx * .6, -286, 100, 84, 4.5, 4.93, 6), 'ink', 6, pen, True); [l.line(e, 'ink', 6, pen) for e in ears]
    [l.line(ell(d * 44, -8, 40, 24, 3.0, 6.4), 'ink', 6, pen, True) for d in (-1, 1) if not (paw > .05 and d == 1)]; l.line([(-6, -10), (-6, -60)], 'ink', 5, pen)
    if paw > .02: ax, ay = 118, lerp(-30, -330, paw); arm = bez((52, -120), (110, -110), (ax + 14, lerp(-40, -200, paw)), (ax, ay)); w.line(arm, col, 40, a, True); l.line(arm, 'ink', 48, pen, True); p.rub.line(arm, 'white', 37, 1., True); clean and p.spare('oval', ax, ay - 12, 28, 26); w.oval(ax, ay - 12, 27, 25, col, a); l.line(ell(ax, ay - 12, 29, 27, 2.4, 7.2), 'ink', 6, pen, True); [l.line([(ax + d, ay - 36), (ax + d, ay - 24)], 'ink', 4, pen) for d in (-9, 9)]
    bl = t % 3.7 < .16
    for d in (-1, 1):
        ex, ey = d * 40 + hx, -292 + look[1] * 6
        if bl: l.line([(ex - 17, ey), (ex + 17, ey)], 'ink', 6, pen)
        else: p.spare('oval', ex, ey, 21, 22) if clean else None; w.oval(ex, ey, 19, 20, 'sap', a); l.line(ell(ex, ey, 21, 22), 'ink', 4.5, pen, True); l.oval(ex + look[0] * 8, ey + look[1] * 7, 8, 14, 'ink', pen)
        [l.line([(d * 58 + hx, -254 + 9 * i), (d * 142 + hx, -268 + 20 * i)], 'ink', 2.6, .8 * pen) for i in range(3)]
    l.poly([(hx - 10, -264), (hx + 10, -264), (hx, -252)], 'red', pen); l.line([(hx - 22, -240 + 0), (hx - 10, -236), (hx, -250), (hx + 10, -236), (hx + 22, -240)], 'ink', 4.5, pen, True); mouth > .05 and l.oval(hx, -230, 11, 13 * mouth, 'red', pen); p.off()
def person(p, x, y, t, k=1., hair='bald', coat='indigo', skin='skin', look=(0, 0), arm=0., talk=0., cross=False, glasses=True):
    """Head, shoulders and hands, cut off at the waist at (x, y)."""
    p.on(x, y, k); w, l = p.w, p.l; coat_ = bez((-190, 0), (-196, -190), (-120, -262), (0, -262), (120, -262), (196, -190), (190, 0)); hd = ell(0, -372, 88, 106); hx = look[0] * 9; b = t % 4.1 < .15
    p.spare('poly', coat_); p.spare('poly', hd); w.poly([(a + 6, c + 4) for a, c in coat_], coat); l.line(coat_, 'ink', 6, 1, True); w.poly(hd, skin); [p.spare('oval', d * 92, -370, 16, 26) or w.oval(d * 92, -370, 16, 26, skin) or l.line(ell(d * 92, -370, 17, 27, *((-1.6, 1.6) if d > 0 else (1.6, 4.7))), 'ink', 5, 1, True) for d in (-1, 1)]; l.line(hd, 'ink', 6, 1, True); p.spare('poly', [(-44, -262), (44, -262), (0, -170)]); l.line([(-46, -262), (0, -168), (46, -262)], 'ink', 5)
    if hair == 'bald': w.line(ell(0, -372, 94, 92, 2.9, 3.5), 'grey', 26, 1, True); w.line(ell(0, -372, 94, 92, -.35, .25), 'grey', 26, 1, True); w.line([(-34, -330), (0, -338), (34, -330)], 'brown', 20, 1, True)
    if hair == 'neat': w.poly(ell(0, -430, 92, 52, 3.0, 6.5) + [(70, -414), (-40, -440)], 'brown'); l.poly([(-34, -246), (0, -232), (-34, -216)], 'red'); l.poly([(34, -246), (0, -232), (34, -216)], 'red')
    if hair == 'wild': [(p.white if z_ else w).line([(92 * math.cos(q), -392 + 92 * math.sin(q)), (142 * math.cos(q + .2), -404 + 132 * math.sin(q + .1))], *(('white', 34) if z_ else ('grey', 28))) for z_ in (1, 0) for q in np.linspace(2.75, 6.67, 13)]; w.line([(-42, -324), (0, -338), (42, -324)], 'grey', 30, 1, True)
    if hair == 'red': w.poly(ell(0, -424, 94, 58, 3.0, 6.45), 'orange'); w.poly(ell(0, -330, 88, 68, .1, 3.04) + [(-50, -326), (0, -316), (50, -326)], 'orange')
    if hair == 'bob': w.poly(ell(0, -404, 104, 88, 2.7, 6.75) + [(92, -330), (70, -392), (0, -440), (-70, -392), (-92, -330)], 'dark')
    if hair == 'short': w.poly(ell(0, -426, 92, 56, 3.05, 6.4), 'night')
    for d in (-1, 1): ex = d * 34 + hx; (l.line([(ex - 9, -384), (ex + 9, -384)], 'ink', 5) if b else l.oval(ex + look[0] * 3, -384 + look[1] * 6, 7, 10, 'ink')); glasses and l.line(ell(ex, -384, 26, 25), 'ink', 4.5, 1, True)
    glasses and l.line([(hx - 9, -386), (hx + 9, -386)], 'ink', 4); l.line([(hx, -374), (hx + 9, -352), (hx - 3, -350)], 'ink', 4, 1, True); m = abs(math.sin(t * 11)) * talk; l.oval(hx, -306, 16, 4 + 11 * m, 'red')
    if cross: [l.line(bez((-d * 172, -120), (-d * 120, -30), (d * 60, -104), (d * 96, -90)), 'ink', 6, 1, True) for d in (-1, 1)]
    if arm: d = 1 if arm > 0 else -1; q = bez((d * 160, -120), (d * 236, -120), (d * 250, -210 - 90 * abs(arm))); p.spare('line', q, w=60) if 0 else None; w.line(q, coat, 52, 1, True); l.line(q, 'ink', 5, 0, True); p.spare('oval', q[-1][0], q[-1][1] - 16, 34, 34); w.oval(q[-1][0], q[-1][1] - 16, 32, 32, skin); l.line(ell(q[-1][0], q[-1][1] - 16, 33, 33), 'ink', 5, 1, True)
    p.off()
def crate(p, x, y, k=1., lid=0., inside=False, col='brown'):
    """A box with its floor at (x, y). lid is how far it stands open."""
    p.on(x, y, k); w, l = p.w, p.l; p.spare('box', -230, -330, 460, 330, r=0); w.box(-230, -330, 460, 330, col, 0, .55 if not inside else .22); l.line([(-230, -330), (-230, 0), (230, 0), (230, -330), (-230, -330)], 'ink', 7); not inside and [l.line([(-230, -330 + 82 * i), (230, -330 + 82 * i)], 'ink', 4, .7) for i in (1, 2, 3)]
    p.on(-236, -330, 1., -1.9 * lid); p.spare('box', 0, -44, 472, 44, r=0); w.box(0, -44, 472, 44, col, 0, .8); l.line([(0, -44), (472, -44), (472, 0), (0, 0), (0, -44)], 'ink', 6); p.off(); p.off()
def bubble(p, x, y, w_, h_, en='', zh='', z=70, tip=(0, 120), a=1., c='ink'):
    if a < .05: return
    p.on(x, y, a); p.spare('oval', 0, 0, w_, h_); p.l.line(ell(0, 0, w_, h_, 1.9, 7.6, 40), 'ink', 6, 1, True); p.l.line([(-.32 * w_, h_ * .95), tip, (.25 * w_, h_ * .97)], 'ink', 6); en and p.l.text(en, 0, -4 if zh else z * .3, z, c); zh and p.l.text(zh, 0, z * .95, z * .95, c, 'zh'); p.off()
def label(p, en, zh, x, y, z=90, c='indigo', a=1.): en and p.w.text(en, x, y, z, c, a=a); zh and p.w.text(zh, x, y + z * 1.05, z * .95, c, 'zh', a=a)
def dot(p, x, y, r=17, c='night'): p.d.oval(x, y, r, r, c); p.d.line(ell(x, y, r - 2, r - 2), c, 5, .8, True)
def bloom(p, t, d=1.1, a=0.): p.rev = ss(a - .15, a + d, t) * .97 + .03
pick = lambda x, y: (int(x * 1920 / 480), int(y * 1080 / 270))
def sample(n, seed, wave='slit_end'):
    """Where the thing is found, n times, each time from the same wave."""
    P = np.load(HERE / f'build/waves/{wave}.npy'); P = P.copy(); P[:, :178] = 0; P[:, 470:] = 0; P[232:] = 0; q = r_(seed, 5).choice(P.size, n, p=(P / P.sum()).ravel()); j = r_(seed, 6).uniform(0, 4, (n, 2)); return np.stack([q % 480 * 4 + j[:, 0], q // 480 * 4 + j[:, 1]], 1)
def hook(s, t, p):
    c = s.c; hit, kt = s.w(1, 'dot') - .15, c(2, 1) - .2; f = (t - .9) * 13; g = min(max((t - .8) / .25, 0), 1); p.wet = .8
    if t < .85: y = lerp(-60, 440, (t / .85) ** 2); p.w.oval(960, y, 24, 34, 'indigo'); p.l.line(ell(960, y, 25, 35), 'ink', 4, 1, True)
    p.show('drop', f, 1.25 * g * (1 - ss(hit - .1, hit + .25, t)))
    if t > hit: dot(p, 1178, 372, 20); u = t - hit; u < .5 and p.l.line(ell(1178, 372, 30 + 120 * u, 30 + 120 * u), 'ink', 5, 1 - 2 * u, True)
    if t > kt: u = ss(kt, kt + .7, t); cat(p, 262, 1130 + 480 * (1 - u), t, 1.45, look=(.9, -.3), paw=ss(kt + 1., kt + 1.4, t), mouth=float(t > kt + 1.8) * abs(math.sin(t * 7)))
def title(s, t, p):
    bloom(p, t, 1.7); p.w.text('Nobody Asked', 700, 400, 250, 'indigo'); p.w.text('the Cat', 700, 640, 260, 'indigo'); p.w.text('没人问过那只猫', 700, 850, 150, 'red', 'zh'); p.wet = 1 - ss(2., 4.2, t); cat(p, 1510, 900, t, 1.35, look=(-.8, -.1) if t < 2.6 else (0, 0), paw=ss(1.4, 1.8, t) * (1 - ss(3.6, 4.1, t)))
def lumps(s, t, p):
    c = s.c; pl = c(1) - .3
    if t < pl:
        bloom(p, t); w, l = p.w, p.l; w.poly([(330, 200), (90, 330), (90, 520), (330, 640)], 'ochre'); w.oval(340, 420, 130, 130, 'sun'); l.line(ell(340, 420, 135, 135), 'ink', 6, 1, True); l.line([(330, 180), (80, 320), (80, 530), (330, 660)], 'ink', 6); lu = ss(c(0, 1) - .4, c(0, 1) + .2, t); w.poly([(470, 330), (1920, 150), (1920, 760), (470, 510)], 'sun', .9 * (1 - lu))
        for i in range(34):
            x = 480 + ((i * 197 + t * 330) % 1500); q = (x - 470) / 1450; y = 420 + (r_(i, 2).uniform(-1, 1)) * (80 + 220 * q)
            if lu > .02: r = 27 * lu; w.oval(x, y, r, r, 'orange'); l.line(ell(x, y, r + 1, r + 1, .3, 6.), 'ink', 4, 1, True)
        t > c(0, 1) + 1.3 and [person(p, 1330 + 380 * i, 960, t + i, .8, h, co, look=(-.8, -.3), glasses=False) for i, (h, co) in enumerate((('short', 'teal'), ('neat', 'violet')))]
        return
    u = t - pl; bloom(p, u, .8); person(p, 480, 960, t, 1.15, 'bald', 'dark', look=(.9, -.1), arm=.4 + .3 * math.sin(t * 2)); p.l.text('PLANCK 1900', 480, 170, 80, 'ink'); a = c(1, 1) - pl; X = [860 + 200 * i for i in range(5)]
    [p.w.oval(x, 520 - (0 if i != 2 or u < a else 200 * abs(math.sin((u - a) * 1.7)) ** .8), 52, 52, 'orange') or p.l.line(ell(x, 520 - (0 if i != 2 or u < a else 200 * abs(math.sin((u - a) * 1.7)) ** .8), 54, 54), 'ink', 6, 1, True) for i, x in enumerate(X) if u > .25 * i]; p.l.line([(800, 590), (1720, 590)], 'ink', 7); p.w.text('= OK', 1500, 780, 170, 'sap') if u > 1.6 else None
def wave(s, t, p):
    c = s.c; p.show('wave', 6 + t * 15.4, 1.45); p.wet = .7
    for x, y, r in ((205, 78, 15), (262, 176, 19), (338, 96, 14), (150, 205, 13)): [p.l.line(ell(x * 4, y * 4, r * q, r * q), 'dark', 3, .5, True) for q in (1.6, 3.)]
    t > c(0, 2) - .2 and p.l.text('iħ ∂ψ/∂t = Ĥψ', 1570, 140, 92, 'red', 'cap', a=ss(c(0, 2) - .2, c(0, 2) + .4, t))
    if t > c(1, 1) - .2:
        P = (np.asarray(wavefile('wave')[0][min(int(6 + t * 15.4), 259), ..., 0]).astype('f8')) ** 2; q = [P[:, a:b].sum() / P.sum() * 100 for a, b in ((0, 160), (160, 320), (320, 480))]; [p.l.line([(x, 60 + 40 * i), (x, 82 + 40 * i)], 'red', 4, .8) for x in (640, 1280) for i in range(21)]; [p.l.text(f'{v:.0f} %', 320 + 640 * i, 850, 110, 'red') for i, v in enumerate(q)]
def dots(s, t, p):
    c = s.c; one, two, many = s.w(0, 'dot') - .1, s.w(0, 'somewhere') + .1, c(1) - .1; Q = sample(10000, 4); p.wet = .6; wl = lambda: [p.w.box(166 * 4, a, 34, b, 'dark', 0) or p.l.line([(664, a), (698, a), (698, a + b), (664, a + b), (664, a)], 'ink', 5) for a, b in ((20, 328), (408, 128), (596, 324))]
    wl(); f = lambda a, b: 12 + 54 * min(max((t - a) / (b - a), 0), 1)
    if t < two + .25: a, b = (0, one) if t < c(0, 1) - .1 else (c(0, 1), two); p.show('slit', f(a, b), 1.4 * (1 - ss(b, b + .25, t)) if t > b else 1.4)
    one < t < many and dot(p, *Q[0], 15); two < t < many and dot(p, *Q[1], 15)
    if t > many:
        n = int(min(2 + 4 * (math.exp((t - many) * 1.55) - 1), 10000)); q = skia.Paint(AntiAlias=True, Color=COL('indigo', .62), StrokeWidth=float(lerp(22, 6.5, min(math.log(max(n, 2)) / math.log(10000), 1))), StrokeCap=skia.Paint.kRound_Cap, BlendMode=skia.BlendMode.kMultiply); p.dc.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point(float(x), float(y)) for x, y in Q[:n]], q); p.l.text(f'{n:,}', 330, 480, 130, 'red')
        if t > c(2, 1): dot(p, 330, 660, 24, 'red'); p.l.text('?', 420, 700, 130, 'red')
def squeeze(s, t, p):
    c = s.c; go = c(0, 1) - .2; r2 = c(1, 1) - .3; a = go if t < r2 else r2 + .5; p.show('squeeze', max((t - a) * 17, 0), 1.35, cols=('violet', 'rose')); p.wet = .7; hold = 1 - ss(a, a + .35, t)
    if hold > .02: [p.l.line([(x - r, 448 - r), (x + r, 448 - r), (x + r, 448 + r), (x - r, 448 + r), (x - r, 448 - r)], 'ink', 8, hold) for x, r in ((520, 62), (1400, 190))]
    if t > c(1, 1) - .2:
        q = .5 + .5 * math.sin((t - c(1, 1)) * 2.2)
        for x, en, zh, b in ((500, 'where', '在哪儿', q), (1420, 'how fast', '多快', 1 - q)): [p.l.text(en, x + 70 * b * d, 800, 100, 'ink', a=(.9 if b < .1 else .32)) or p.l.text(zh, x + 70 * b * d, 885, 80, 'ink', 'zh', a=(.9 if b < .1 else .32)) for d in ((0,) if b < .1 else (-1, -.5, 0, .5, 1))]
def device(p, x, y, t, k=1.): p.on(x, y, k); p.w.poly([(-40, 0), (-40, -70), (-14, -100), (-14, -130), (14, -130), (14, -100), (40, -70), (40, 0)], 'sap'); p.l.line([(-40, 0), (-40, -70), (-14, -100), (-14, -130), (14, -130), (14, -100), (40, -70), (40, 0), (-40, 0)], 'ink', 5); p.l.line([(90, 0), (90, -210), (20, -190)], 'ink', 9); p.l.box(-24, -214, 56, 44, 'ink', 6); p.l.line(ell(-12, -40, 10, 10), 'ink', 4); p.l.line(ell(12, -40, 10, 10), 'ink', 4); p.off()
def box(s, t, p):
    c = s.c; b, both, no, fam = c(1) - .2, c(1, 2) - .2, c(2) - .2, c(3) - .2
    if t < b: bloom(p, t, .9); person(p, 960, 980, t, 1.35, 'neat', 'sap', cross=True, look=(0, .1)); q = [(960 + 90 * math.cos(v * 1.7 + 9 * 0) * (1 + .3 * math.sin(v * 3 + t * 5)), 200 + 50 * math.sin(v * 2.3)) for v in np.linspace(0, 14, 70)]; p.l.line(q, 'ink', 5, 1, True); p.l.text('1935', 400, 330, 170, 'red'); return
    if t < both:
        u = t - b; bloom(p, u, .8); crate(p, 960, 880, 1.75, 1., True); at_ = c(1, 1) - .1; cat(p, 780, 872, t, .98, look=(.9, .1) if t > at_ else (0, 0))
        if t > at_: q = t * 3; p.w.oval(1090, 690, 26, 26, 'red'); [p.l.line([(1090 + 74 * math.cos(v) * math.cos(r) - 28 * math.sin(v) * math.sin(r), 690 + 74 * math.cos(v) * math.sin(r) + 28 * math.sin(v) * math.cos(r)) for v in np.linspace(0, 6.4, 26)], 'ink', 4, 1, True) for r in (.4, -.7)]; device(p, 1240, 870, t, .95)
        return
    if t < no:
        crate(p, 960, 880, 1.75, 0., True); v = .5 + .22 * math.sin(t * 2.6); cat(p, 960, 868, t, 1.12, a=v, pen=v, clean=False, look=(0, 0)); cat(p, 960, 868, t, 1.35, asleep=True, col='blue', a=1 - v, pen=1 - v, clean=False); p.show('drop', 60 + 20 * math.sin(t), .35, at=(100, 60, 1720, 1080), cols=('violet', 'sky')); p.wet = .6; return
    if t < fam:
        u = t - no; bloom(p, u, .8); person(p, 520, 980, t, 1.3, 'neat', 'sap', look=(.8, .1), arm=.5, talk=.7); lt = c(2, 1) + 1.0; x, y = 1330, 480; p.on(x, y, 1., -.05); p.spare('box', -330, -330, 660, 700, r=0); p.l.line([(-330, -330), (330, -330), (330, 370), (-330, 370), (-330, -330)], 'ink', 6); [p.l.line([(-270, 60 + 56 * i), (-270 + 540 * min(max((u - .6 - .7 * i) / .6, 0), 1), 60 + 56 * i)], 'dark', 5, .8) for i in range(5) if u > .6 + .7 * i]; p.w.text('ridiculous!', 0, -40, 120, 'dark') if t > c(2, 1) + .2 else None; t > lt and (p.w.box(-290, -290, 580, 150, 'red', 10, .5), p.l.text('COMPLAINT 投', 0, -190, 90, 'ink') if 0 else p.l.text('COMPLAINT', 0, -190, 110, 'red'), p.w.text('投诉信', 0, 350, 110, 'red', 'zh')); p.off(); return
    u = t - fam; ask = c(3, 1) - .2
    if t < ask: bloom(p, u, .8); [(p.on(300 + 440 * i, 280 + 400 * j, 1., (-1) ** (i + j) * .05), p.spare('box', -170, -180, 340, 350, r=0), p.w.box(-150, -160, 300, 310, ('sky', 'mint', 'rose', 'sun')[(i + 2 * j) % 4], 0, .9), p.l.line([(-170, -180), (170, -180), (170, 170), (-170, 170), (-170, -180)], 'ink', 6), cat(p, 0, 140, t + i, .68, look=((-1) ** i * .8, 0)), p.off()) for i in range(4) for j in range(2) if u > .22 * (i + 4 * j)]; return
    bloom(p, t - ask, .6); cat(p, 960, 910, t, 1.8, paw=ss(ask + .9, ask + 1.3, t) * (1 - ss(s.dur - .9, s.dur - .3, t)), look=(0, 0)); bubble(p, 1400, 300, 230, 130, '…', '', 130, (-150, 190), ss(ask + 1.4, ask + 1.7, t) * (1 - ss(s.dur - .9, s.dur - .5, t)))
def eyes(p, x, y, k, tx, ty):
    for d in (-1, 1): ex = x + d * 26 * k; a = math.atan2(ty - y, tx - ex); p.spare('oval', ex, y, 20 * k, 22 * k); p.l.line(ell(ex, y, 20 * k, 22 * k), 'ink', 4, 1, True); p.l.oval(ex + 9 * k * math.cos(a), y + 10 * k * math.sin(a), 8 * k, 9 * k, 'ink')
def warm(s, t, p):
    c = s.c; lk = c(1) - .2; bloom(p, t, .9); w, l = p.w, p.l; w.box(-20, 760, 1960, 340, 'ochre', 0, .5); w.box(130, 160, 260, 320, 'sky', 0); l.line([(130, 160), (390, 160), (390, 480), (130, 480), (130, 160)], 'ink', 6); l.line([(260, 160), (260, 480)], 'ink', 5); w.poly([(1530, 200), (1670, 200), (1740, 380), (1460, 380)], 'sun'); l.line([(1530, 200), (1670, 200), (1740, 380), (1460, 380), (1530, 200)], 'ink', 6); l.line([(1600, 380), (1600, 860), (1520, 870), (1680, 870)], 'ink', 8); w.oval(640, 220, 92, 92, 'mint'); l.line(ell(640, 220, 95, 95), 'ink', 6, 1, True); l.line([(640, 220 - (0 if t > lk else 62)), (640, 220), (682, 240)], 'ink', 6) if t < lk else None
    w.poly([(1210, 700), (1330, 700), (1310, 830), (1230, 830)], 'red', .8); l.line([(1210, 700), (1330, 700), (1310, 830), (1230, 830), (1210, 700)], 'ink', 6); [w.line(bez((1270, 700), (1270 + 60 * d, 560), (1270 + 130 * d, 520 + 40 * abs(d))), 'sap', 34, .9, True) for d in (-1, -.4, .4, 1)]
    X, Y = 890, 880; w.oval(X, Y - 6, 260, 46, 'violet'); cat(p, X, Y - 16, t, 1.12, look=(0, 0) if t < lk else (math.sin((t - lk) * 2.2), -.2))
    for i in range(46):
        r = r_(i, 9); a, v = r.uniform(0, 6.28), r.uniform(.5, 1.1); u = (t * v * .55 + r.random()) % 1; d = 215 + 560 * abs(u - .5) * 2; x, y = X + d * math.cos(a + (.6 if u > .5 else 0)), Y - 230 + d * .8 * math.sin(a + (.6 if u > .5 else 0)); y < 900 and p.d.oval(x, y, 7, 7, 'orange' if i % 3 else 'blue')
    if t > lk: [eyes(p, x, y, k, X, Y - 250) for i, (x, y, k) in enumerate(((195, 320, 1.), (325, 320, 1.) if 0 else (1600, 310, 1.15), (640, 226, 1.2), (1270, 765, 1.))) if t > lk + .25 * i]
def pocket(s, t, p):
    c = s.c; ei, be = c(1) - .2, c(2) - .2
    if t < ei:
        bloom(p, t); w, l = p.w, p.l; w.box(480, 60, 960, 860, 'blue', 0); u = ss(c(0, 1) - .2, c(0, 1) + 1.0, t); y = 360 - 150 * u; dot(p, 880, 470 + 0 * u, 46, 'night') if 0 else None; p.on(1010, y, 1., .06); p.spare('box', -130, -110, 260, 330, r=0); l.line([(-130, 200), (-130, -110), (130, -110), (130, 200)], 'ink', 6); l.text('here', 0, 0, 110, 'red'); l.text('在这儿', 0, 95, 84, 'red', 'zh'); p.off(); q = [(700, 420), (1220, 420), (1220, 740), (960, 860), (700, 740)]; p.spare('poly', q); w.poly(q, 'blue'); w.poly(q, 'sky', .6); l.line(q + [q[0]], 'ink', 7); l.line([(a * .93 + 960 * .07, b * .93 + 620 * .07) for a, b in q[1:] + q[:1]], 'orange', 5); eyes(p, 960, 560, 1.7, 1010, y if t > c(0, 1) else 900); return
    if t < be: u = t - ei; bloom(p, u, .9); w, l = p.w, p.l; ch = bez((420, 960), (380, 300), (620, 210), (960, 210), (1300, 210), (1540, 300), (1500, 960)); w.poly(ch, 'red', .75); l.line(ch, 'ink', 7, 1, True); person(p, 960, 960, t, 1.3, 'wild', 'sky', glasses=False, look=(.2, 0)); [(p.spare('oval', 960 + d * 400, 800, 120, 90), w.oval(960 + d * 400, 800, 118, 88, 'red', .8), l.line(ell(960 + d * 400, 800, 120, 90), 'ink', 6, 1, True)) for d in (-1, 1)]; return
    u = t - be; bloom(p, u, .8); person(p, 560, 980, t, 1.3, 'red', 'teal', look=(.8, 0), arm=.6, talk=.5); p.l.text('BELL 1964', 560, 150, 100, 'ink'); [card(p, 1160 + 330 * i, 520, 1.5 * ss(.6 + .3 * i, 1. + .3 * i, u), co, rot=-.1 + .2 * i) for i, co in enumerate(('red', 'blue')) if u > .6 + .3 * i]
def card(p, x, y, k, col, rot=0.): p.on(x, y, max(k, .01), rot); p.spare('box', -80, -115, 160, 230, r=14); p.w.box(-64, -99, 128, 198, col, 10); p.l.line([(-80, -100), (-66, -115), (66, -115), (80, -100), (80, 100), (66, 115), (-66, 115), (-80, 100), (-80, -100)], 'ink', 5); p.off()
def rooms(p, t, look=0., talk=0.):
    p.w.box(40, 60, 840, 800, 'sun', 0, .55); p.w.box(1040, 60, 840, 800, 'mint', 0, .8); [p.l.line([(x, 60), (x + 840, 60), (x + 840, 860), (x, 860), (x, 60)], 'ink', 7) for x in (40, 1040)]; p.w.box(890, 40, 140, 830, 'dark', 0, .8); person(p, 260, 858, t, .92, 'bob', 'rose', look=(look, 0), glasses=False, talk=talk); person(p, 1660, 858, t + 1, .92, 'short', 'blue', skin='brown', look=(-look, 0), talk=talk)
yes = lambda p, x, y, v, a=1.: bubble(p, x, y, 150, 88, 'yes' if v else 'no', '是' if v else '否', 62, (-60, 128) if x < 960 else (60, 128), a)
def tick(p, x, y, ok, k=1.): p.l.line([(x - 26 * k, y), (x - 6 * k, y + 24 * k), (x + 32 * k, y - 30 * k)], 'sap', 14 * k) if ok else [p.l.line([(x - 26 * k, y - 26 * k * d), (x + 26 * k, y + 26 * k * d)], 'red', 14 * k) for d in (-1, 1)]
def game_(s, t, p):
    c = s.c; ru, pl = c(1) - .2, c(2) - .2
    if t < ru:
        bloom(p, t); rooms(p, t, .8 if t < c(0, 0) + 1.6 else 0., 0.); a = c(0, 1) - .1; q = t - a
        for i, (x, co) in enumerate(((620, 'red'), (1300, 'blue'))):
            if q > 0: f = min(q / 1.1, 1); (p.on(x, 470 - 260 * math.sin(math.pi * f), (1., max(abs(math.cos(q * 14)), .12))), p.w.oval(0, 0, 44, 44, 'ochre'), p.l.line(ell(0, 0, 46, 46), 'ink', 6, 1, True), p.off()) if f < 1 else card(p, x, 560, 1.15, co)
        t > c(0, 2) + .5 and yes(p, 500, 190, 1, ss(c(0, 2) + .5, c(0, 2) + .7, t)); t > c(0, 2) + 1.2 and yes(p, 1420, 190, 0, ss(c(0, 2) + 1.2, c(0, 2) + 1.4, t)); return
    u = t - (ru if t < pl else pl); t < pl and bloom(p, u, .7); b4 = c(1, 1) - .15
    for i, (a, b) in enumerate((('blue', 'blue'), ('blue', 'red'), ('red', 'blue'), ('red', 'red'))):
        y = 165 + 200 * i; xo = 0 if t < pl else -330
        if i < 3 or t > b4: card(p, 760 + xo, y, .74, a); card(p, 1160 + xo, y, .74, b); q = 960 + xo; [p.l.line([(q - 50, y + d * 18), (q + 50, y + d * 18)], 'ink' if i < 3 else 'red', 12) for d in (-1, 1)]; i == 3 and p.l.line([(q - 34, y + 50), (q + 34, y - 50)], 'red', 12)
        if t > pl + .6 + .35 * i: [p.l.text('yes', x, y - 0, 80, 'ink') or p.l.text('是', x, y + 66, 66, 'ink', 'zh') for x in (1080, 1290)]
        if t > c(2, 1) - .1 + .3 * i: tick(p, 1520, y, i < 3, 1.5)
G = None
def play():
    global G
    if G is None: x, y, a, b, plan, pair = game(); G = x, y, a, b, np.cumsum(plan), np.cumsum(pair)
    return G
def pair(s, t, p):
    c = s.c; x, y, a, b, pl, pr = play(); go = c(0, 1) + .4; rooms(p, t, 0., .4 if t > go else 0.); bloom(p, t, .7)
    if t < go: p.show('pair', t * 22, 1.3, at=(0, -190, 1920, 1080), cols=('red', 'violet')); p.wet = .7; return
    u = t - go; n = int(min(1 + 6 * (math.exp(u * 1.5) - 1), 10000)); i = min(int(u * 3), 40); v = u * 3 % 1; big = n == 10000; f = 1 - ss(.12, .42, v); t < c(1) - .5 and (dot(p, lerp(700, 900, f), 560, 15, 'red'), dot(p, lerp(1220, 1020, f), 560, 15, 'red')); card(p, 520, 640, .9, 'red' if x[i] else 'blue'); card(p, 1400, 640, .9, 'red' if y[i] else 'blue'); v > .35 and (yes(p, 480, 190, a[i]), yes(p, 1440, 190, b[i]))
    if t > c(1) - .5: p.spare('box', 620, 235, 680, 440, r=20); p.l.line([(620, 235), (1300, 235), (1300, 675), (620, 675), (620, 235)], 'ink', 6); [(p.l.text(e, 660, yy, 62, 'ink', an='l'), p.l.text(z, 660, yy + 62, 54, 'ink', 'zh', an='l'), p.w.text(f'{q[n - 1] / n * 100:.1f} %', 1100, yy + 46, 124, co)) for e, z, q, co, yy in (('plan', '计划', pl, 'indigo', 335), ('pair', '粒子', pr, 'red', 525))]; p.l.text(f'× {n:,}', 960, 654, 56, 'dark', 'cap')
def bell(s, t, p):
    c = s.c; de, ms = c(1) - .2, c(2) - .2
    if t < de: bloom(p, t, .8); w, l = p.w, p.l; w.box(480, 60, 960, 860, 'blue', 0); u = ss(c(0, 1) - .3, c(0, 1) + .5, t); q = [(700, 420), (1220, 420), (1220, 740), (960, 860), (700, 740)]; w.poly(q, 'blue', .8); l.line(q + [q[0]], 'ink', 7); o = [(720, 420), (1200, 420), (1180, 420 + 330 * u), (960, 420 + 420 * u), (740, 420 + 330 * u)]; u > .05 and (p.spare('poly', o), w.poly(o, 'sun', .5), l.line(o + [o[0]], 'ink', 6), u > .9 and (eyes(p, 960, 560, 1.6, 960, 900), l.line([(930, 680), (990, 680)], 'ink', 6))); u < .05 and eyes(p, 960, 560, 1.6, 960, 300); return
    if t < ms:
        u = t - de; bloom(p, u, .8); w, l = p.w, p.l; w.box(-20, 700, 1960, 400, 'sap', 0, .7); w.line([(-20, 760), (1960, 740)], 'sky', 60)
        for x, co in ((300, 'red'), (1620, 'orange')): p.spare('box', x - 150, 420, 300, 290, r=0); w.box(x - 150, 420, 300, 290, co, 0, .7); l.line([(x - 150, 710), (x - 150, 420), (x + 150, 420), (x + 150, 710), (x - 150, 710)], 'ink', 6); l.line([(x - 170, 420), (x, 310), (x + 170, 420)], 'ink', 6); w.poly([(x - 160, 416), (x, 312), (x + 160, 416)], 'dark', .7); [p.spare('box', x - 100 + 120 * i, 480, 80, 90, r=0) or w.box(x - 100 + 120 * i, 480, 80, 90, 'sun', 0) or l.line([(x - 100 + 120 * i, 480), (x - 20 + 120 * i, 480), (x - 20 + 120 * i, 570), (x - 100 + 120 * i, 570), (x - 100 + 120 * i, 480)], 'ink', 4) for i in (0, 1)]
        k = c(1, 1) - .2; t > k and (l.line([(480, 610), (1440, 610)], 'ink', 5), [l.line([(x, 590), (x, 630)], 'ink', 5) for x in (480, 1440)], l.text('1.3 km', 960, 590, 110, 'red')); z = c(1, 2) - .1
        if t > z: v = min((t - z) / 3.2, 1); x = lerp(480, 1160, v); w.oval(x, 250, 46, 46, 'sun'); w.oval(x, 250, 24, 24, 'orange'); l.text('light 光', x, 170, 1, 'ink') if 0 else (l.text('light', x - 60, 180, 70, 'ink'), l.text('光', x + 60, 180, 70, 'ink', 'zh')); [l.line([(x - 80 - 60 * i, 236 + 14 * i), (x - 60 - 20 * i, 240 + 10 * i)], 'orange', 6) for i in range(3)]; [tick(p, q, 500 - 120 - 130, True, 1.6) for q in (300, 1620) if t > z + .6]
        l.text('DELFT 2015', 960, 850 if 0 else 420, 90, 'ink') if t < z else None; return
    x, y, a, b, _, _ = play(); u = t - ms; bloom(p, u, .7); rooms(p, t, 0, .3); k = int(u * 4)
    for j, (v, X) in enumerate(((a, 430), (b, 1100))): [(p.w.oval(X + 80 * (i % 5) + 30, 180 + 84 * (i // 5), 32, 32, 'ochre' if v[60 + i] else 'grey'), p.l.line(ell(X + 80 * (i % 5) + 30, 180 + 84 * (i // 5), 33, 33), 'ink', 4, 1, True)) for i in range(min(k, 30))]
    t > c(2) + .9 and t < c(2, 1) - .1 and (p.spare('oval', 960, 470, 190, 150), p.l.line(ell(960, 470, 190, 150), 'ink', 7, 1, True), p.w.text('No.', 960, 480, 150, 'red'), p.w.text('不能', 960, 580, 90, 'red', 'zh'))
def means(s, t, p):
    c = s.c; top, wv, wd, qu = c(1) - .2, c(2) - .2, c(2, 1) - .2, c(3) - .2; w, l = p.w, p.l
    if t < wv:
        bloom(p, t, .9); g = ss(top - .1, top + .9, t); l.line([(260, 800), (1680, 800)], 'ink', 7); t < top and (label(p, '1,100 +', '', 960, 420, 230, 'indigo'), None)
        if t > top - .1:
            for i, (v, co, z) in enumerate(((36, 'red', '别问'), (17, 'teal', '只是知识'), (15, 'violet', '多个世界'), (32, 'grey', '其他'))): h_ = 15.5 * v * ss(top + .25 * i, top + .25 * i + .9, t); w.box(330 + 340 * i, 800 - h_, 220, h_, co, 0); (i == 0 or t > c(1, 1)) and l.text(z, 440 + 340 * i, 885, 72, 'ink', 'zh'); i == 0 and l.text('36 %', 440, 780 - h_, 110, 'red')
            t > c(1, 1) and person(p, 1240, 470, t, .84, 'bald', 'dark', look=(-.6, 0)) if 0 else None; t > c(1, 1) + .6 and bubble(p, 980, 220, 250, 120, 'Shh.', '嘘', 90, (-300, 60), ss(c(1, 1) + .6, c(1, 1) + .9, t))
        return
    if t < wd: u = t - wv; bloom(p, u, .7); person(p, 960, 980, t, 1.5, 'bob', 'teal', look=(0, -.8), glasses=True); p.show('drop', 20 + u * 14, 1., at=(620, 20, 680, 400), cols=('teal', 'violet')); p.wet = .5; l.line(ell(960, 205, 330, 185, 1.9, 7.5, 40), 'ink', 6, 1, True); return
    if t < qu:
        u = t - wd; n = 1 if u < 1.0 else 2 if t < c(2, 2) - .3 else 4; W_ = 1760 / n
        for i in range(n):
            x = 80 + W_ * (i + .5); k = (1.6, 1.25, .86)[(1, 2, 4).index(n)]; l.line([(x - W_ * .47, 60), (x + W_ * .47, 60), (x + W_ * .47, 900), (x - W_ * .47, 900), (x - W_ * .47, 60)], 'ink', 6); w.box(x - W_ * .46, 70, W_ * .92, 820, ('sky', 'mint', 'sun', 'rose')[i], 0, .8)
            if i == 0: cat(p, x, 870, t, k, paw=1.)
            elif i == 1: cat(p, x, 870, t, k * 1.15, asleep=True)
            elif i == 2: cat(p, x, 870, t, k, look=(0, -1)); l.poly([(x - 70 * k * 1., 520), (x + 66, 520), (x, 370)], 'red')
            else: cat(p, x, 870, t, k, look=(-.9, 0), col='violet')
        return
    u = t - qu; bloom(p, u, .6); r = r_(3, 3).permutation(100)[:24]
    for i in range(100): x, y = 330 + 140 * (i % 10), 100 + 82 * (i // 10); on = i in r and u > .8; w.oval(x, y, 27, 27, 'red' if on else 'sky'); l.line(ell(x, y, 28, 28), 'ink', 4, 1, True); on and l.line([(x + 24, y - 10), (x + 40, y - 44)], 'ink', 7)
def works(s, t, p):
    c = s.c; su = c(1) - .3; w, l = p.w, p.l
    if t < su:
        bloom(p, t, .9); k = c(0, 1) - .2
        if t > k: w.box(420, 170, 340, 620, 'sky', 40); l.line([(420, 200), (450, 170), (730, 170), (760, 200), (760, 760), (730, 790), (450, 790), (420, 760), (420, 200)], 'ink', 7); w.box(500, 380, 180, 180, 'sap', 8); l.line([(500, 380), (680, 380), (680, 560), (500, 560), (500, 380)], 'ink', 6); [l.line(q, 'ink', 5) for i in range(5) for q in ([(520 + 35 * i, 380), (520 + 35 * i, 350)], [(520 + 35 * i, 560), (520 + 35 * i, 590)], [(500, 400 + 35 * i), (470, 400 + 35 * i)], [(680, 400 + 35 * i), (710, 400 + 35 * i)])]
        if t > c(0, 1) + 1.1: w.oval(1370, 470, 320, 320, 'grey', .8); p.spare('oval', 1370, 470, 165, 165); w.oval(1370, 470, 165, 165, 'sky', .5); [l.line(ell(1370, 470, r, r), 'ink', 7, 1, True) for r in (322, 166)]; x = 1370 - 260 * (1 - ss(c(0, 1) + 1.3, c(0, 1) + 3., t)); w.box(1030, 560, 680, 40, 'teal', 10); l.line([(1030, 560), (1710, 560), (1710, 600), (1030, 600), (1030, 560)], 'ink', 6); cat(p, x, 556, t, .92, asleep=True)
        t < k and label(p, '✓' if 0 else 'It works.', '管用', 960, 470, 230, 'sap'); return
    u = t - su; bloom(p, u, .6); w.oval(-60, 440, 420, 420, 'sun'); w.oval(-60, 440, 330, 330, 'orange', .8); z = c(1, 1) - .8; [p.spare('box', 940, y, 26, 66, r=0) or w.box(940, y, 26, 66, 'brown', 0) or l.line([(940, y), (966, y), (966, y + 66), (940, y + 66), (940, y)], 'ink', 4) for y in range(20, 880, 66)]; p.show('tunnel', max((t - su) * 17 - 2, 0), 1.4, cols=('red', 'ochre')); p.wet = .7
    if u * 17 > 85: a = min((u * 17 - 85) / 20, 1); l.text('9 %', 1720, 330, 130, 'red', a=a); l.line(bez((1640, 330), (1590, 350), (1560, 400)), 'red', 6, a, True)
def ask(s, t, p):
    c = s.c; wi, q, an = c(1) - .2, c(2) - .2, s.e(2) + 1.9
    if t < wi:
        bloom(p, t, .9); k = c(0, 1) - .2; [tick(p, 200 + 170 * (i % 10), 150 + 150 * (i // 10), True, 1.4) for i in range(int(min(t * 7, 20)))]; t > k and [(person(p, 330 + 420 * i, 960, t + i, .85, h, co, look=((-1) ** i * .9, 0), talk=1., glasses=i % 2 == 0), bubble(p, 330 + 420 * i + (-1) ** i * 70, 480, 90, 60, '!' if i % 2 else '?', '', 90, (0, 90), ss(k + .3 * i, k + .3 * i + .2, t))) for i, (h, co) in enumerate((('bald', 'dark'), ('wild', 'sky'), ('bob', 'rose'), ('red', 'teal')))]; return
    b = t - wi; b < 1.2 and bloom(p, b, .7); up = c(1) + 1.9; lid = 1.72 * ss(up, up + .6, t); r = ss(up + .4, up + 1.3, t); p.w.box(-20, 830, 1960, 300, 'ochre', 0, .4); th = an > t > q + 1.6; pw = 0.
    if lid > .5: p.wc.save(); p.wc.clipRect(skia.Rect.MakeXYWH(0, 0, 1920, 380 if r < 1 else 380)); p.lc.save(); p.lc.clipRect(skia.Rect.MakeXYWH(0, 0, 1920, 380)); cat(p, 960, 900 - 300 * r, t, 1.25, look=(.8, .1) if t < q + 1.4 else (-.5, -.9) if th else (0, 0), mouth=(abs(math.sin(t * 9)) if an < t < an + 1.4 else 0)); p.wc.restore(); p.lc.restore()
    crate(p, 960, 890, 1.55, lid)
    if t > q - .1: m = ss(q - .1, q + .5, t); x = 1920 - 640 * m; p.l.line([(x + 700, 640), (x + 90, 380)], 'ink', 16); p.spare('oval', x + 60, 360, 56, 64); p.w.oval(x + 60, 360, 54, 62, 'dark'); p.l.line(ell(x + 60, 360, 56, 64), 'ink', 6, 1, True); [p.l.line([(x + 16, 330 + 26 * i), (x + 104, 330 + 26 * i)], 'ink', 3) for i in range(3)]
    t > an and bubble(p, 440, 210, 330, 165, 'It was a box.', '就是个箱子。', 100, (385, 110), ss(an, an + .2, t))
def credit(s, t, p):
    bloom(p, t, 2.4); label(p, 'This video was created', '', 960, 250, 150, 'indigo'); label(p, 'by Uio and Claude.', '', 960, 410, 150, 'indigo'); t > 3.8 and label(p, 'Thanks for watching!', '感谢观看！', 960, 590, 130, 'red', ss(3.8, 4.8, t)); cat(p, 1560, 900, t, 1.05, asleep=True); p.wet = 1 - ss(2, 5, t); dot(p, 330, 850, 18)
SCENES = dict(hook=hook, title=title, lumps=lumps, wave=wave, dots=dots, squeeze=squeeze, box=box, warm=warm, pocket=pocket, game=game_, pair=pair, bell=bell, means=means, works=works, ask=ask, credit=credit)

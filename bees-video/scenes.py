"""One function for each shot. The window is cut anew twelve times a second."""
from glass import *
r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); HR = 74
def hexes(b, f, R=HR, w=6, seed=0):
    """The background: a comb of panes. f(x, y, i) gives the colour of each."""
    dx, dy = R * math.sqrt(3), R * 1.5
    for j in range(-1, int((Y1 - Y0) / dy) + 3):
        for i in range(-1, int((X1 - X0) / dx) + 3):
            x, y = X0 + i * dx + (dx / 2 if j % 2 else 0), Y0 + j * dy; c = f(x, y, i * 31 + j * 57 + seed)
            if c is not None: b.pane([(x + R * cos(a), y + R * sin(a)) for a in np.arange(6) * pi / 3 + pi / 6], c, w, False)
def day(b, t=0., lo='pale', hi='blue', gr=None, sun=(1500, 190), wob=22):
    b.sun = (*sun, 1.)
    def f(x, y, i): u = (y - Y0) / (Y1 - Y0); R = r_(i, 3); return mix(gr or 'leaf', 'green', R.random()) if gr is not None and u > .80 + .05 * sin(x * .004) else mix(hi, lo, min(max(u * 1.1 + (R.random() - .5) * .28, 0), 1)) + R.normal(0, wob * .4, 3)
    hexes(b, f)
def night(b): b.sun = (1500, 170, .16); b.sunc = (.8, .9, 1.2); b.sky = (.62, .70, 1.0); hexes(b, lambda x, y, i: mix('navy', 'blue', .7 * r_(i, 8).random()))
def comb(b, a='amber', c='honey', sun=(1450, 200), d=.55): b.sun = (*sun, .8); hexes(b, lambda x, y, i: mix(a, c, r_(i, 5).random()) * (1 - d * .35 * r_(i, 6).random()))
def bee(b, x, y, k=1., rot=0., t=0., fly=0., dirt=0., crown=False, w=6, wag=0., tint=None, look=0., legs=True, talk=0.):
    """A bee from above, head up."""
    with b.at(x, y, k, k, rot + .16 * sin(wag * 88 * 1.) * (wag > 0)):
        if legs: [b.lead([(s * 20, -8 + 26 * i), (s * (54 + 6 * i), -22 + 30 * i), (s * (62 + 4 * i), 4 + 34 * i)], w * .9) for s in (-1, 1) for i in range(3)]
        sp = .35 + (.75 + .25 * sin(t * 70)) * fly
        ab = [(0, 24), (30, 34), (38, 74), (26, 116), (0, 140), (-26, 116), (-38, 74), (-30, 34)]; b.pane(ab, ('amber' if tint is None else tint), w); [b.black([(-36 + 3 * abs(i - 1), 56 + 26 * i), (0, 64 + 26 * i), (36 - 3 * abs(i - 1), 56 + 26 * i), (34 - 4 * abs(i - 1), 68 + 26 * i), (0, 76 + 26 * i), (-34 + 4 * abs(i - 1), 68 + 26 * i)]) for i in range(3)]
        for s in (-1, 1):
            for L, a, c in ((118, sp, 'pale'), (84, sp + .5, 'ice')): dx, dy = s * sin(a + .35), cos(a + .35); b.pane([(s * 12, -4), (s * 12 + dx * L * .5 - dy * 20 * s, dy * L * .5 + 14 * abs(dx)), (s * 12 + dx * L, dy * L), (s * 12 + dx * L * .6 + dy * 22 * s, dy * L * .6 - 16 * abs(dx))], c, w * .8)
        b.oval(0, 0, 30, 28, 'soot' if dirt > .5 else 'umber', w); [b.lead([(18 * cos(a), 16 * sin(a)), (25 * cos(a), 23 * sin(a))], w * .5) for a in np.linspace(0, 2 * pi, 10, endpoint=False)]; b.oval(0, -40, 25, 21, 'grey' if dirt > .5 else 'umber', w); [b.oval(s * 17, -44, 9, 12) for s in (-1, 1)]; [b.lead([(s * 8, -58), (s * 20, -80), (s * (36 + 4 * sin(t * 9 + s)), -92)], w * .8) for s in (-1, 1)]; crown and b.pane([(-20, -58), (-26, -92), (-10, -76), (0, -100), (10, -76), (26, -92), (20, -58)], 'gold', w * .8, False)
        if dirt > .5: R = r_(4); [b.oval(R.uniform(-28, 28), R.uniform(-30, 110), R.uniform(3, 8)) for _ in range(16)]
def side(b, x, y, k=1., t=0., flip=1, fly=1., crown=False, dirt=0., talk=0., look=(0, 0), w=7, rot=0., prop=None, legs=True, tint=None, lid=0., brow=0.):
    """A bee from the side, with a face. She looks to the left."""
    with b.at(x, y, k * flip, k, rot):
        legs and [b.lead([(-10 + 34 * i, 40), (-24 + 38 * i, 74), (-14 + 38 * i, 100 + 5 * sin(t * 6 + i))], w) for i in range(3)]; fl = sin(t * 62) * .30 * fly
        b.pane([(40, -30), (90, -52), (160, -34), (206, 14), (196, 44), (130, 60), (60, 44)], ('amber' if tint is None else tint), w); [b.black([(96 + 34 * i, -46 + 8 * i), (112 + 34 * i, -42 + 9 * i), (106 + 32 * i, 52 - 3 * i), (90 + 32 * i, 54 - 3 * i)]) for i in range(3)]; b.lead([(204, 26), (232, 30)], w * 1.1)
        for L, a, c in ((190, -.95 + fl, 'ice'), (230, -1.25 + fl * 1.2, 'pale')): dx, dy = cos(a), sin(a); b.pane([(10, -36), (10 + dx * L * .5 - dy * 40 * -1, -36 + dy * L * .5 + 6), (10 + dx * L, -36 + dy * L), (10 + dx * L * .55 + dy * 34, -36 + dy * L * .6 - 26)], c, w * .9)
        b.oval(8, 0, 56, 50, 'soot' if dirt else 'umber', w); R = r_(2); [b.lead([(8 + 42 * cos(a), 38 * sin(a)), (8 + 53 * cos(a), 48 * sin(a))], w * .55) for a in np.linspace(0, 2 * pi, 16)]; b.pane([(-30, -60), (-84, -66), (-116, -24), (-104, 26), (-60, 42), (-22, 20), (-14, -24)], 'grey' if dirt else 'honey', w)
        ex, ey = -72, -16; b.oval(ex, ey, 25, 29, 'clear', w); (b.lead([(ex - 20, ey), (ex, ey + 7), (ex + 20, ey)], w) if lid else b.oval(ex - 7 + look[0], ey + look[1], 11, 14)); brow and b.lead([(ex - 26, ey - 38 + 10 * brow), (ex + 20, ey - 38 - 8 * brow)], w); (b.oval(-88, 24, 8, 3 + 9 * talk) if talk > .05 else b.lead([(-104, 16), (-90, 26), (-74, 24)], w * .7)); [b.lead([(-66 + 18 * s, -60), (-84 + 22 * s, -100), (-112 + 26 * s, -112 + 6 * sin(t * 5 + s))], w * .8) for s in (0, 1)]
        crown and b.pane([(-90, -62), (-104, -106), (-78, -86), (-62, -118), (-48, -84), (-22, -100), (-32, -56)], 'gold', w * .9, False)
        if dirt: [b.oval(R.uniform(-90, 180), R.uniform(-30, 40), R.uniform(4, 10)) for _ in range(18)]
        prop and prop(b)
_cl = {}
def cluster(b, x, y, k=1., t=0., n=96, heat=0., gone=0., w=5, crown=0., cols=None):
    """The ball of bees under the branch."""
    if n not in _cl: R = r_(n, 1); P = [];  q = [(R.random(), R.random() * 2 * pi, R.random() * 6.28, R.uniform(.8, 1.1)) for _ in range(n)]; _cl[n] = q
    for i, (u, a, r, s_) in enumerate(_cl[n]):
        rr = math.sqrt((i + .5) / n); a = i * 2.39996; px, py = 230 * rr * cos(a) * (1 - .25 * rr * sin(a)), 270 * rr * sin(a) + 30; g = gone * (1.4 + 2 * u); jx, jy = 5 * sin(t * (3 + 3 * heat) + i), 5 * cos(t * (2.6 + 3 * heat) + i * 1.3); sh = 5 * sin(t * 60 + i) * (heat > .02) * (gone <= 0); px, py = px + jx + sh + g * 900 * cos(a + .8 * g), py + jy + g * 700 * sin(a + .8 * g) - 160 * g; bee(b, x + px * k, y + py * k, .44 * k * s_, r + .3 * sin(t + i) + g * 2, t, 1. if gone > .02 else 0., w=w, legs=k > .8 and gone <= 0, tint=(cols[i] if cols else mix(mix('umber', 'honey', .5 + .3 * sin(i)), 'orange', heat)))
    if crown > 0: b.oval(x, y + 30 * k, 120 * k * crown, 120 * k * crown, 'straw', 8); bee(b, x, y + 6 * k, .92 * k * crown, 0., t, 0., crown=True, w=6)
def branch(b, y=196, x0=X0, x1=1240): b.pane([(x0 - 20, y - 26), (x0 + 300, y - 34), (x1 - 420, y - 18), (x1, y - 44), (x1 + 20, y - 30), (x1 - 400, y + 16), (x0 + 300, y + 14), (x0 - 20, y + 26)], 'bark', 9); [leaf(b, x0 + 90 + 170 * i, y - 30 + 44 * (i % 2), .9, -1.9 + 2.6 * (i % 2) + .1 * i, i) for i in range(int((x1 - x0) / 175))]
def leaf(b, x, y, k=1., rot=0., i=0):
    with b.at(x, y, k, k, rot): b.pane([(0, 0), (36, -30), (92, -26), (132, 0), (92, 26), (36, 28)], mix('green', 'leaf', r_(i, 2).random()), 6); b.lead([(6, 0), (118, 0)], 4)
def house(b, x, y, kind, k=1., lit=0., w=7):
    """Five places to live, from the best to the worst."""
    with b.at(x, y, k):
        c = 'gold' if lit else 'soot'
        if kind == 0: b.pane([(-70, 120), (-58, 20), (-74, -120), (-30, -108), (-20, -170), (12, -112), (64, -140), (56, 0), (76, 120)], 'umber', w); [b.lead([(q, 100), (q + 6, 30), (q - 4, -80)], 4) for q in (-34, 36)]; b.oval(0, -30, 20, 25, c, w); [b.oval(px, py, 48, 38, mix('green', 'leaf', u), w) for px, py, u in ((-66, -160, .3), (54, -176, .7), (-6, -206, .5))]
        if kind == 1: b.rect(-76, -60, 152, 180, 'ruby', w); [b.lead([(-76, -60 + 36 * i), (76, -60 + 36 * i)], 4) for i in range(5)]; [b.lead([(-38 + 76 * ((i + j) % 2) * .9, -60 + 36 * i), (-38 + 76 * ((i + j) % 2) * .9, -24 + 36 * i)], 4) for i in range(5) for j in (0,)]; b.rect(-88, -86, 176, 28, 'brown', w); b.oval(0, 10, 18, 18, c, w)
        if kind == 2: b.pane([(-90, -30), (0, -130), (90, -30)], 'orange', w, False); b.rect(-74, -30, 148, 150, 'straw', w); b.rect(-26, 10, 52, 60, c, w); b.lead([(0, 10), (0, 70)], 5)
        if kind == 3: b.pane([(-80, 120), (-92, 0), (-60, -46), (60, -46), (92, 0), (80, 120)], 'teal', w); b.oval(0, -46, 60, 18, c, w)
        if kind == 4: b.pane([(-86, 120), (-86, 40), (-40, 0), (30, -6), (88, 50), (88, 120)], 'grey', w); b.pane([(-30, 120), (-24, 66), (10, 56), (32, 80), (34, 120)], c, w)
SITE = ('gold', 'rose', 'sky', 'leaf', 'lilac')
def hook(s, t, b):
    c = s.c(1); m = s.c(2)
    if t < c - .1: day(b, t); branch(b, 180, X0, 1300); cluster(b, 720, 480, 1.18, t, 110); t > s.c(0, 1) and (b.sign('No roof', 1390, 420, 78, 'clear', '没有房子'), t > s.w(0, 'three') - .2 and b.sign('3 days', 1390, 650, 78, 'straw', '三天的粮'))
    elif t < m - .1: day(b, t, gr='leaf'); [house(b, 330 + 315 * i, 600 + 16 * sin(i * 2), q, 1.12, 0) for i, q in enumerate((3, 1, 0, 4, 2))]; g = ss(s.w(1, 'best') - .2, s.w(1, 'best') + .3, t); g and (b.lead([(960 + 190 * g * cos(a), 560 + 270 * g * sin(a)) for a in np.linspace(0, 2 * pi, 30)], 15), [side(b, 330 + 1500 * ((t * .16 + .23 * i) % 1.), 200 + 60 * i, .5, t + i, -1) for i in range(3)]); g or [side(b, 330 + 1500 * ((t * .16 + .23 * i) % 1.), 200 + 60 * i, .5, t + i, -1) for i in range(3)]
    else: comb(b, 'violet', 'blue', (960, 160)); meeting_(b, t)
def meeting_(b, t, awake=False, sees=None):
    """The other kind of meeting."""
    b.pane([(260, 700), (420, 560), (1500, 560), (1660, 700), (1600, 800), (320, 800)], 'brown', 10, False); R = r_(7)
    for i in range(5):
        x = 420 + 270 * i; z = 1 if awake else i % 2 == 0 and i != 2; y = 400 + (0 if awake else (0, 60, 0, 70, 0)[i]) + 5 * sin(t * 2 + i); c = ('blue', 'ruby', 'soot', 'teal', 'umber')[i]; b.pane([(x - 100, 640), (x - 90, y + 110), (x - 34, y + 76), (x + 34, y + 76), (x + 90, y + 110), (x + 100, 640)], c, 9); b.pane([(x - 22, y + 74), (x + 22, y + 74), (x, y + 140)], 'clear', 6, False); b.oval(x, y, 58, 68, 'skin', 9); b.pane([(x - 60, y - 14), (x - 54, y - 66), (x, y - 90), (x + 54, y - 66), (x + 60, y - 14), (x + 30, y - 44), (x - 30, y - 44)], ('bark', 'soot', 'grey', 'orange', 'umber')[i], 8)
        shut = not awake and i != 2; [(b.lead([(x + q * 22 - 10, y), (x + q * 22, y + 6), (x + q * 22 + 10, y)], 6) if shut else b.oval(x + q * 22, y, 6, 8)) for q in (-1, 1)]; (b.oval(x, y + 36, 14, 5 + 12 * abs(sin(t * 9))) if i == 2 and not awake else b.lead([(x - 14, y + 34), (x, y + (42 if awake else 34)), (x + 14, y + 34)], 6))
        if shut: u = (t * .5 + .37 * i) % 1.; b.text('z', x + 70 + 40 * u, y - 60 - 110 * u, 60 + 40 * u, 'en', 'clear', a=1 - u)
    if not awake: b.pane([(760, 190), (1160, 190), (1160, 270), (760, 270)], 'straw', 8, False); b.text('Any other business?', 960, 250, 52)
def title(s, t, b):
    b.sun = (960, 420, .9 + .1 * sin(t)); hexes(b, lambda x, y, i: mix('amber', 'honey', r_(i, 5).random()) if math.hypot(x - 960, (y - 470) * 1.5) < 1500 * ss(0, 1.6, t) else mix('brown', 'umber', r_(i, 6).random())); b.pane([(960 + 760 * cos(a) , 470 + 330 * sin(a)) for a in np.linspace(0, 2 * pi, 7)[:-1]], 'straw', 14, False); u = ss(.5, 1.2, t); b.text('The Bees', 960, 420, 190, a=u); b.text('Hold a Meeting', 960, 580, 170, a=ss(.9, 1.6, t)); b.text('蜜蜂开会', 960, 720, 110, 'zh', a=ss(1.3, 2., t)); [side(b, 960 + 800 * cos(t * .5 + i * 1.57), 470 + 360 * sin(t * .5 + i * 1.57), .62, t + i, 1 if sin(t * .5 + i * 1.57) > 0 else -1) for i in range(4)]
def leave(s, t, b):
    c = s.c(1); q = s.c(2)
    if t < c - .1:
        day(b, t, gr='leaf', sun=(420, 180)); b.pane([(1040, 880), (1040, 330), (1100, 220), (1280, 160), (1460, 220), (1520, 330), (1520, 880)], 'straw', 12); n = 0
        for j in range(8):
            for i in range(6): x, y = 1100 + 76 * i + 38 * (j % 2), 300 + 66 * j; x < 1500 and b.pane([(x + 42 * cos(a), y + 42 * sin(a)) for a in np.arange(6) * pi / 3 + pi / 6], mix('amber', 'honey', r_(i, j).random()), 5, False)
        o = s.c(0, 1); [bee(b, 1090 + (i * 83) % 400, 300 + (i * 137) % 500, .38, i, t, 0., w=4) for i in range(46 if t < o else 22)]; b.oval(1070, 800, 26, 30)
        if t > o: v = t - o; [side(b, 1040 - 260 * u - 700 * u * u, 790 - 420 * u + 160 * sin(i + u * 5), .36, t + i, 1, w=5) for i in range(20) for u in ((v * .34 - .05 * i),) if 0 < u < 1.15]; u = max(v * .34 - .35, 0); side(b, 1040 - 260 * u - 700 * u * u, 760 - 420 * u, .74, t, 1, crown=True) if u < 1.1 else None; t > s.w(0, 'daughter') - .3 and side(b, 1300, 560, .85, t, 1, 0., crown=True)
    elif t < q - .1: day(b, t); branch(b, 180, X0, 1500); u = min((t - c) / 2.2, 1); cluster(b, 760, 480, 1.18, t, 110, gone=max(1 - u, 0) * .9 if u < 1 else 0.); t > s.c(1, 1) and (b.sign('Agenda: 1. A house', 1440, 480, 74, 'clear', '议程：一、找房子'))
    else: day(b, t); branch(b, 180, X0, 1500); cluster(b, 760, 480, 1.18, t, 110, crown=ss(q - .1, q + .5, t)); t > s.w(2, 'Nobody') and (b.sign('?', 1300, 460, 150, 'clear') if 0 else [b.text('…', 1300, 520, 260, 'en', 'clear')])
def scout(s, t, b):
    c = s.c(1); v = s.c(0, 1)
    if t < c - .1:
        day(b, t, gr='leaf', sun=(1560, 170)); b.pane([(480, 930), (520, 560), (470, 300), (560, 200), (700, 60), (900, 60), (980, 250), (930, 560), (980, 930)], 'umber', 12); [b.lead([(x, 880), (x + 14, 560), (x - 8, 200)], 6) for x in (590, 700, 830, 900)]; [b.oval(420 + 110 * i, 80 + 40 * (i % 2), 100, 70, mix('green', 'leaf', r_(i, 9).random()), 8) for i in range(6)]
        g = t > v; b.oval(740, 400, 150 if g else 40, 190 if g else 48, 'amber' if g else 'soot', 10); g and b.oval(740, 400, 24, 30, 'soot', 8); L = ((s.w(0, 'litres') - .3, '40 litres', '四十升', 1300, 330, 'straw'), (s.w(0, 'small') - .1, 'small door', '小门', 1300, 480, 'clear'), (s.w(0, 'high') - .1, 'high up', '要高', 1300, 630, 'pale'), (s.w(0, 'south') - .3, 'facing south', '朝南', 1300, 780, 'gold')); [b.sign(en, x, y, 62, cc, zh) for a, en, zh, x, y, cc in L if t > a]; [side(b, 1130 + 70 * i + 60 * sin(t * 1.6 + i), 170 + 60 * i, .5, t + i, 1) for i in range(2)] if not g else side(b, 1040 + 14 * sin(t * 3), 380 + 10 * sin(t * 4), .6, t, 1)
    else:
        b.sun = (1520, 300, .55); hexes(b, lambda x, y, i: mix('soot', 'night', r_(i, 4).random())); b.pane([(420, 90), (1500, 90), (1600, 300), (1560, 820), (1300, 880), (560, 880), (340, 760), (320, 260)], 'bark', 14); b.pane([(1490, 240), (1660, 200), (1660, 360), (1540, 370)], 'gold', 10); u = (t - c) * .42; P = lambda q: (950 + 480 * cos(q * 2.1) * (.55 + .45 * sin(q * .73)), 490 + 300 * sin(q * 2.9 + .4) * (.7 + .3 * cos(q * 1.1))); Q = [P(u * k / 90) for k in range(91)]; [b.c.drawCircle(*Q[k], 9, skia.Paint(AntiAlias=True, Color=b.col('honey'))) for k in range(0, 91, 2)]; a, d = P(u), P(u + .02); bee(b, *a, 1.15, math.atan2(d[1] - a[1], d[0] - a[0]) + pi / 2, t); b.sign(f'{int(min((t - c) / 4.6, 1) * 40)} min', 1190 if 0 else 720, 800, 80, 'straw')
def dancer(b, x, y, ang, t, k=1.6, sec=1.0, r=150, on=True, tint=None):
    """The dance: a straight waggling run, then a loop back, to the right and to the left by turns. sec is the length of the run."""
    per = sec + 1.3; u = t % (2 * per); side_ = 1 if u < per else -1; u %= per; L = r * (.7 + .3 * sec); dx, dy = sin(ang), -cos(ang); nx, ny = cos(ang), sin(ang); loop = lambda q, sd: (dx * L * (.5 - q) + nx * sd * r * .62 * sin(pi * q), dy * L * (.5 - q) + ny * sd * r * .62 * sin(pi * q))
    if on: [b.lead([(x + a, y + c) for a, c in (loop(q, sd) for q in np.linspace(0, 1, 22))], 5, .5) for sd in (-1, 1)]; b.lead([(x - dx * L * .5 + nx * 14 * sin(q * 26), y - dy * L * .5 + ny * 14 * sin(q * 26)) if 0 else (x + dx * L * (q - .5) + nx * 13 * sin(q * 30), y + dy * L * (q - .5) + ny * 13 * sin(q * 30)) for q in np.linspace(0, 1, 60)], 6, .8)
    if u < sec: q = u / sec; px, py, a = x + dx * L * (q - .5), y + dy * L * (q - .5), ang + .22 * sin(t * 78)
    else: q = (u - sec) / 1.3; ax, ay = loop(q, side_); bx, by = loop(min(q + .02, 1.02), side_); px, py, a = x + ax, y + ay, math.atan2(by - ay, bx - ax) + pi / 2
    bee(b, px, py, k, a, t, 0., tint=tint); return u < sec
def dance(s, t, b):
    c = [s.c(i) for i in range(5)]
    if t < c[1] - .1: comb(b, 'umber', 'amber', (960, 470), .9); [bee(b, 180 + (i * 211) % 1600, 120 + (i * 149) % 760, .72, i * 1.7, t + i, 0., w=5, tint=mix('umber', 'brown', .4)) for i in range(26)]; b.oval(960, 470, 300, 300, 'straw', 12); dancer(b, 960, 470, .35, t, 1.7, 1.0)
    elif t < c[3] - .1:
        comb(b, 'amber', 'honey', (560, 120), .5); r2 = t > s.c(1, 1) - .1; an = .45 * ss(s.c(1, 1) - .1, s.c(1, 1) + .6, t); sec = 1. if t < c[2] else 2.
        b.oval(560, 480, 350, 350, 'straw', 12); b.lead([(560, 800), (560, 150)], 5, .55); b.pane([(560 + 44 * cos(a) * (1.5 if i % 2 else 1), 122 + 44 * sin(a) * (1.5 if i % 2 else 1)) for i, a in enumerate(np.linspace(0, 2 * pi, 17)[:-1])], 'gold', 7, False); wag = dancer(b, 560, 490, an, t - (c[2] if t > c[2] else 0), 1.5, sec, 170 if sec < 2 else 200)
        day_map(b, t, an, None if t < c[2] else 2. if 0 else (1 if t < c[2] + 2 else 2)); t > c[2] and wag and b.sign(f'{min((t - c[2]) % (sec + 1.3), sec):.1f} s', 560, 850, 72, 'clear')
    else:
        an = -1.05; ans = t > c[4] - .15; comb(b, 'amber', 'honey', (560, 120), .5); b.oval(560, 480, 350, 350, 'straw', 12); b.lead([(560, 800), (560, 150)], 5, .55); b.pane([(560 + 44 * cos(a) * (1.5 if i % 2 else 1), 122 + 44 * sin(a) * (1.5 if i % 2 else 1)) for i, a in enumerate(np.linspace(0, 2 * pi, 17)[:-1])], 'gold', 7, False); wag = dancer(b, 560, 490, an, t - c[3], 1.5, 2., 200); day_map(b, t, an, 2, quiz=True, answer=ans); b.sign('2 s', 560, 850, 72, 'clear')
def day_map(b, t, an, km=None, quiz=False, answer=False):
    """Beside the dance, the country from above: the branch in the middle, the sun at the top."""
    X, Y = 1370, 530; b.pane([(980, 90), (1800, 90), (1800, 880), (980, 880)], 'leaf', 12, False); [b.pane([(980 + 205 * i + 14 * (j % 2), 90 + 158 * j), (980 + 205 * (i + 1), 90 + 158 * j + 10), (980 + 205 * (i + 1) - 10, 90 + 158 * (j + 1)), (980 + 205 * i, 90 + 158 * (j + 1) - 8)], mix(('green', 'leaf', 'moss', 'honey')[(i * 3 + j) % 4], 'leaf', .35), 5, False) for i in range(4) for j in range(5)]; b.pane([(X + 40 * cos(a) * (1.5 if i % 2 else 1), 120 + 40 * sin(a) * (1.5 if i % 2 else 1)) for i, a in enumerate(np.linspace(0, 2 * pi, 17)[:-1])], 'gold', 7, False); b.oval(X, Y, 34, 34, 'umber', 8); b.lead([(X, Y - 40), (X, 190)], 6, .6)
    U = 150; at = lambda a, d: (X + U * d * sin(a), Y - U * d * cos(a))
    if quiz: [house(b, *at(a, d), q, .46, lit=float(answer and i == 1)) for i, (a, d, q) in enumerate(((-.35, 1.9, 1), (-1.05, 2., 0), (-1.05, 1., 3), (1.05, 2., 2), (-2.2, 1.7, 4)))]
    if not quiz or answer: d = 1.6 if km is None else km * (1 if not quiz else ss(0, .6, t - 0) if 0 else 1); e = at(an, d * (.86 if quiz else 1)); b.lead([(X + 34 * sin(an), Y - 34 * cos(an)), e], 15); b.black([(e[0] + 34 * sin(an), e[1] - 34 * cos(an)), (e[0] + 24 * cos(an), e[1] + 24 * sin(an)), (e[0] - 24 * cos(an), e[1] - 24 * sin(an))], False)
    if km and not quiz: [b.text(f'{i} km', at(an, i)[0] + 86, at(an, i)[1] + 16, 58, 'en', 'clear') for i in range(1, km + 1)]
    if answer: x, y = at(an, 2.); b.lead([(x + 74 * cos(a), y - 6 + 92 * sin(a)) for a in np.linspace(0, 2 * pi, 30)], 11)
    elif quiz: b.text('?', X + 250, 330, 210, 'en', 'clear')
def dirty(s, t, b):
    c = s.c(0, 1); d = s.c(1); m = s.c(1, 1)
    if t < c - .1: comb(b, 'violet', 'lilac', (1300, 260), .5); b.oval(960, 470, 330, 330, 'straw', 14); portrait(b, 960, 520, 'grey', 'soot', glasses=False); b.oval(1330, 640, 120, 120, 'gold', 12); b.text('Nobel', 1330, 640, 70); b.text('1973', 1330, 700, 70)
    elif t < m - .1: comb(b, 'umber', 'amber', (700, 420), .8); portrait(b, 1440, 560, 'bark', 'teal', glasses=True, look=-1); b.oval(700, 470, 330, 330, 'straw', 14); dancer(b, 700, 470, .5, t, 1.7, 1., tint='umber') if 0 else bee(b, 700, 440 + 8 * sin(t * 7), 2.5, .3 + .1 * sin(t * 40) * (sin(t * 3) > 0), t, 0., dirt=1., w=4); t > d + .1 and [b.c.drawCircle(700 + 250 * cos(i * 2.4) * ((t * .8 + i * .13) % 1.), 440 + 260 * ((t * .8 + i * .13) % 1.), 8, skia.Paint(AntiAlias=True, Color=b.col('soot'))) for i in range(14)]
    else:
        day(b, t, 'straw', 'grey', sun=(1300, 260), wob=10); [ruin(b, x, h, c_, i) for i, (x, h, c_) in enumerate(((160, 420, 'ruby'), (520, 610, 'umber'), (900, 360, 'ruby'), (1220, 540, 'brown'), (1560, 430, 'ruby')))]; b.pane([(60, 880), (300, 820), (700, 850), (1100, 810), (1500, 850), (1860, 820), (1860, 930), (60, 930)], 'umber', 9); b.rect(640, 210, 90, 150, 'bark', 8); [side(b, 1020 + 330 * i + 26 * sin(t * 2 + i), 250 + 90 * (i % 2) + 14 * sin(t * 3 + i), .72, t + i, 1, dirt=1., look=(-2, 3)) for i in range(2)]; side(b, 690 + 0, 150 + 14 * sin(t * 3), .62, t, 1, dirt=1.); b.sign('München, 1949', 330, 150, 66, 'clear')
def ruin(b, x, h, c, i): b.pane([(x, 900), (x, 900 - h), (x + 60, 900 - h - 40), (x + 110, 900 - h + 60), (x + 170, 900 - h + 10), (x + 230, 900 - h + 120), (x + 260, 900 - h * .6), (x + 260, 900)], c, 9, False); [b.pane([(x + 40 + 100 * j, 900 - h * .5 + 110 * k), (x + 100 + 100 * j, 900 - h * .5 + 110 * k), (x + 100 + 100 * j, 900 - h * .5 + 70 + 110 * k), (x + 40 + 100 * j, 900 - h * .5 + 70 + 110 * k)], 'pale' if (i + j + k) % 3 else 'soot', 7, False) for j in range(2) for k in range(2)]
def portrait(b, x, y, hair, coat, glasses=False, look=0, awake=True): b.pane([(x - 210, y + 390), (x - 190, y + 200), (x - 70, y + 140), (x + 70, y + 140), (x + 190, y + 200), (x + 210, y + 390)], coat, 10); b.pane([(x - 46, y + 136), (x + 46, y + 136), (x, y + 260)], 'clear', 8, False); b.oval(x, y, 112, 136, 'skin', 11); b.pane([(x - 116, y - 20), (x - 108, y - 120), (x, y - 176), (x + 108, y - 120), (x + 116, y - 20), (x + 70, y - 92), (x - 70, y - 92)], hair, 10); [b.oval(x + s_ * 44 + 10 * look, y - 4, 10, 13) for s_ in (-1, 1)]; glasses and ([b.lead([(x + s_ * 44 + 32 * cos(a), y - 4 + 30 * sin(a)) for a in np.linspace(0, 2 * pi, 20)], 7) for s_ in (-1, 1)], b.lead([(x - 12, y - 4), (x + 12, y - 4)], 7)); b.lead([(x, y + 6), (x - 10 + 6 * look, y + 44), (x + 8, y + 46)], 7); b.lead([(x - 34, y + 78), (x, y + 92), (x + 34, y + 78)], 8)
def rules(s, t, b):
    c = [s.c(i) for i in range(4)]
    if t < c[1] - .1:
        comb(b, 'umber', 'amber', (960, 180), .7); L = t > s.w(0, 'better') - .2
        for i, q in enumerate((0, 2, 4)):
            x = 380 + 580 * i; b.oval(x, 600, 225, 225, 'straw', 11); house(b, x, 235, q, .95); dancer(b, x, 600, (.4, -.7, 2.2)[i], t + i, 1.05, (1.7, 1., .5)[i] if L else 1., 105, tint=(SITE[0], SITE[2], SITE[4])[i]); L and [b.rect(x - 200, 846, 400 * (1., .5, .18)[i] * ss(s.w(0, 'better') - .2, s.w(0, 'longer') + .3, t), 34, SITE[q], 7)]
    elif t < c[2] - .1: comb(b, 'umber', 'amber', (700, 300), .7); v = t - c[1]; k = min(int(v / 1.15), 4); b.oval(620, 480, 330, 330, 'straw', 12); dancer(b, 620, 480, .4, t, 1.6, max(1.6 - .34 * k, .35), 150, tint='gold'); [b.rect(1080, 200 + 120 * i, 640 * (1 - .22 * i), 76, mix('gold', 'umber', .12 * i), 9) for i in range(k + 1)]
    elif t < c[3] - .1: day(b, t, gr='leaf', sun=(420, 180)); house(b, 1450, 560, 0, 1.9); u = ss(c[2] + .2, c[3] - 1., t); side(b, lerp(260, 1160, u), 480 - 130 * sin(pi * u), 1.15, t, -1, look=(-3, 0)); u < .35 and side(b, 300, 700, .9, t + 1, -1, 0., talk=abs(sin(t * 9))); b.lead([(300 + 860 * q, 480 - 130 * sin(pi * q)) for q in np.linspace(0, max(u, .01), 20)], 5, .5)
    else: comb(b, 'umber', 'amber', (960, 300), .7); v = t - c[3]; h = s.w(3, 'butt') - .05; r = min(max((t - h) / .22, 0), 1); back = max(t - h - .22, 0); x = lerp(1680, 1130, r) + 130 * min(back * 3, 1); hit = back > 0; side(b, 700 - 60 * min(back * 5, 1) * (back < .8), 520 + (0 if hit else 10 * sin(t * 60)), 1.75, t, 1, 0., look=(-3, 0) if not hit else (8, -4), tint='rose', legs=True, rot=-.12 * hop(back / .5)); side(b, x, 470, 1.75, t, 1, .4, tint='gold', brow=1.); hit and back < 1.6 and (b.pane([(960 + 120 * cos(a) * (1.7 if i % 2 else 1), 330 + 90 * sin(a) * (1.7 if i % 2 else 1)) for i, a in enumerate(np.linspace(0, 2 * pi, 25)[:-1])], 'gold', 8, False), b.text('beep', 960, 358, 92))
_H = None
def hist():
    global _H
    if _H is None: d = json.loads((HERE / 'build/meeting.json').read_text()); _H = (np.array(d['hist']), d['wins'])
    return _H
def clock(s, t):
    """How the hours of the meeting are laid over the seconds of the shot."""
    H_, _ = hist(); sup = H_[:, :5] + H_[:, 5:]; first = float(np.argmax(sup[:, 0] >= 3)); over = float(np.flatnonzero(sup[:, 1] > sup[:, 0]).max()); return keys(t, (2.6, 0), (s.c(1) - .1, first), (s.c(1) + 1.6, over)) if t < s.c(1) + 1.6 else lerp(over, len(H_) - 1, ss(0, 1, (t - s.c(1) - 1.6) / (s.c(2) - s.c(1) - 2.2)))
def debate(s, t, b):
    H_, wins = hist(); c = s.c(2)
    if t < c - .1:
        m = clock(s, t); i = int(m); h = H_[i]; comb(b, 'umber', 'brown', (960, 430), .6); X = [300, 630, 960, 1290, 1620]; order = [2, 1, 0, 3, 4]
        for x, q in zip(X, order):
            sup = h[q] + h[q + 5]; b.oval(x, 230, 150, 150, 'straw' if sup else 'grey', 10); house(b, x, 250, q, .78, lit=float(q == 0 and i >= len(H_) - 1)); n = int(h[q]); [bee(b, x + 150 * cos(-pi / 2 + .27 * (k - (n - 1) / 2)), 230 + 150 * sin(-pi / 2 + .27 * (k - (n - 1) / 2)) * 1., .26, .27 * (k - (n - 1) / 2), t + k, 0., w=4, legs=False, tint=SITE[q]) for k in range(min(n, 23))]
            hgt = 12.4 * sup; hgt and b.rect(x - 60, 850 - hgt, 120, hgt, SITE[q], 9); b.text(str(int(sup)), x, 838 - hgt, 84, 'en', 'clear')
        [bee(b, X[order.index(q)] + 95 * (-1 if k % 2 else 1) * (1 + .0 * k), 800 - 58 * (k // 2), .40, (.4, -.6, 1.2, 2.2, -1.4)[q] + .22 * sin(t * 70 + k), t, 0., w=4, legs=False, tint=SITE[q]) for q in range(5) for k in range(min(int(h[q + 5]), 14))]; b.sign(f'{i // 60}:{i % 60:02d}', 172, 520, 84, 'clear')
    else:
        b.sun = (1500, 200, .6); hexes(b, lambda x, y, i: 'night'); w = sum(wins) ; n = int(ss(c - .1, s.w(2, 'won') - .2, t) * 1000); R = 21.5; dx, dy = R * math.sqrt(3), R * 1.5; J = r_(12).permutation(1000)
        cols = [SITE[0]] * wins[1] + [SITE[1]] * wins[2] + [SITE[2]] * wins[3]
        for k in range(1000): j, i = divmod(k, 40); q = J[k]; x, y = 170 + i * dx + (dx / 2 if j % 2 else 0), 92 + j * dy; k < n and b.pane([(x + R * cos(a), y + R * sin(a)) for a in np.arange(6) * pi / 3 + pi / 6], cols[q], 4, False)
        t > s.w(2, 'won') - .1 and (b.pane([(1660 + 190 * cos(a), 480 + 190 * sin(a)) for a in np.arange(6) * pi / 3 + pi / 6], 'gold', 10, False), b.text('821', 1660, 500, 160), b.text('/ 1000', 1660, 580, 76))
def quorum(s, t, b):
    c = [s.c(i) for i in range(3)]
    if t < c[1] - .1: day(b, t, gr='leaf', sun=(400, 170)); house(b, 960, 520, 0, 2.7); n = int(keys(t, (s.c(0, 1) - .8, 4), (s.w(0, 'thirty') + .2, 25))); [(bee(b, 960 + (150 + 46 * (k % 3)) * cos(k * 2.4), 440 + (130 + 40 * (k % 3)) * sin(k * 2.4), .55, k * 2.4 + pi / 2, t + k, 0., w=5, tint='gold')) for k in range(n)]; b.sign(str(n), 1560, 470, 190, 'gold' if n >= 25 else 'clear')
    elif t < c[2] - .1: v = t - c[1]; day(b, t); branch(b, 150, X0, X1); cluster(b, 760, 500, 1.3, t, 110, heat=.12 + .2 * ss(1, 4, v)); u = (v * .55) % 1.; x = 1900 - 1900 * u; y = 470 + 150 * sin(u * 9); [b.lead([(x + 200 + 40 * i, y - 40 + 40 * i), (x + 420 + 60 * i, y - 40 + 40 * i)], 8, .8) for i in range(3)]; side(b, x, y, 1.05, t, 1, tint='gold', brow=1., talk=.8); t > s.c(1, 1) and b.sign('Warm up!', 1480, 780, 90, 'orange', '热身！')
    else: v = t - c[2]; g = s.w(2, 'apart') - .3; day(b, t); branch(b, 150, X0, X1); T = min(35, 18 + 17 * (t - c[2]) / (s.c(2, 1) - c[2])); cluster(b, 760, 500, 1.3, t, 110, heat=ss(0, 2.4, v), gone=max(t - g, 0) * .42); b.oval(1560, 780, 56, 56, 'ruby', 9); b.rect(1532, 250, 56, 500, 'clear', 9); hh = 430 * (T - 10) / 28; b.rect(1536, 750 - hh, 48, hh, 'ruby', 5); b.sign(f'{T:.0f} °C', 1560, 190, 80, 'straw')
def swarm_(b, t, n=60, x=960, y=420, sp=1., k=.5, seed=1):
    R = r_(seed, 77)
    for i in range(n): a, r, z, f = R.random() * 6.28, math.sqrt(R.random()), R.uniform(.7, 1.2), R.uniform(1.5, 3); side(b, x + 760 * sp * r * cos(a) + 60 * sin(t * f + i), y + 330 * sp * r * sin(a) + 40 * cos(t * f * 1.3 + i), k * z * .62, t + i, 1 if sin(t * .8 + i) > -.6 else -1, w=5, legs=False)
def fly(s, t, b):
    c = s.c(1)
    if t < c - .1: day(b, t, gr='leaf', sun=(300, 170)); [b.pane([(x - 60, 820), (x, 700), (x + 60, 820)], 'green', 7, False) for x in ((i * 340 - t * 260) % 2100 - 60 for i in range(6))]; swarm_(b, t, 44); [(b.lead([(x + 60, y), (x + 330, y)], 9, .8), side(b, x, y, .85, t, 1, tint='gold', brow=1.)) for i in range(3) for u in ((t * .8 + .33 * i) % 1.,) for x, y in ((2000 - 2100 * u, 260 + 190 * i + 0 * u),)]; t > s.w(0, 'pointing') - .3 and (b.sign('this way', 1010, 160, 84, 'gold', '这边！'), b.pane([(800, 128), (800, 90), (690, 160), (800, 230), (800, 192), (860, 192), (860, 128)], 'gold', 9, False))
    else: v = t - c; day(b, t, gr='leaf', sun=(1500, 190)); house(b, 620, 480, 0, 2.6, lit=1.); [side(b, lerp(1700 + 90 * (i % 7), 640, u), lerp(180 + 90 * (i % 6), 400, u) - 60 * sin(pi * u), .55 * (1 - .55 * u), t + i, 1, w=5, legs=False) for i in range(46) for u in (min(max(v * .62 - .035 * i, 0), 1),) if u < 1]
def lesson(s, t, b):
    c = [s.c(i) for i in range(4)]
    if t < c[1] - .1: day(b, t, sun=(1500, 200)); branch(b, 170, X0, 960); cluster(b, 480, 450, .95, t, 90); portrait(b, 1330, 520, 'grey', 'green', glasses=True, look=-1); b.pane([(1130, 850), (1130, 700), (1330, 720), (1330, 870)], 'clear', 9, False); [b.lead([(1160, 740 + 26 * i), (1300, 752 + 26 * i)], 4) for i in range(4)]; t > s.c(0, 1) and b.sign('Chair', 1330, 180, 80, 'gold', '主席')
    elif t < c[2] - .1: comb(b, 'teal', 'sky', (960, 180), .4); meeting_(b, t, True); L = ((c[1] - .05, 'Be honest', '说实话', 480, 'gold'), (s.w(1, 'Then') - .1, 'Stop', '停', 960, 'rose'), (s.c(1, 1) - .1, 'Go and see', '自己去看', 1440, 'leaf')); [b.sign(en, x, 190, 84, cc, zh) for a, en, zh, x, cc in L if t > a]
    else:
        v = t - c[2]; night(b); q = t > c[3] - .15; b.pane([(300, 930), (380, 520), (250, 200), (520, 40), (1400, 40), (1660, 240), (1540, 560), (1620, 930)], 'bark', 14); b.oval(960, 470, 430, 370, 'orange', 14); b.sun = (960, 470, .75); b.sunc = (1., .72, .36); b.sky = (.62, .66, .86)
        for j in range(6): L = 330 * (1 - abs(j - 2.5) / 4.4) * ss(.2 + .3 * j, 1.6 + .3 * j, v); [b.pane([(700 + 104 * j + 44 * (k % 2) * .9 + 30 * cos(a), 150 + 52 * k + 30 * sin(a)) for a in np.arange(6) * pi / 3 + pi / 6], mix('honey', 'gold', r_(j, k).random()), 5, False) for k in range(int(L / 52))]
        [bee(b, 640 + (i * 97) % 640, 420 + (i * 61) % 330, .42, i * 1.3 + .2 * sin(t + i), t + i, 0., w=4) for i in range(34)]; q and (b.oval(960, 560, 210, 175, 'straw', 11), side(b, 960, 580, 1.15, t, 1, 0., crown=True, look=(5 * sin(t * 2.6), -5), brow=-.6 if t < s.e(3) else 0.))
def credit(s, t, b): comb(b, 'amber', 'honey', (960, 420), .5); b.pane([(960 + 700 * cos(a), 460 + 290 * sin(a)) for a in np.linspace(0, 2 * pi, 7)[:-1]], 'straw', 14, False); b.text('Uio  ·  Claude', 960, 500, 170); [bee(b, 960 + 820 * cos(t * .35 + i * .785), 470 + 370 * sin(t * .35 + i * .785), .8, t * .35 + i * .785 + pi, t + i, 0.) for i in range(8)]
SCENES = dict(hook=hook, title=title, leave=leave, scout=scout, dance=dance, dirty=dirty, rules=rules, debate=debate, quorum=quorum, fly=fly, lesson=lesson, credit=credit)

"""One function for each shot: it draws the chart for one moment and may move the camera. Fifteen charts a second."""
from knit import *
r_ = lambda *a: np.random.default_rng([abs(int(v)) % 99991 for v in a]); hop = lambda u, h=60: h * math.sin(math.pi * min(max(u, 0), 1))
BASE = dict(A='red', T='gold', C='blue', G='green'); MATE = dict(A='T', T='A', C='G', G='C'); SEQ = ''.join(r_(5, 3).choice(list('ACGT'), 400))
def eyes(b, x, y, k=1., look=(0, 0), blink=False, gap=34):
    for sd in (-1, 1):
        if blink: b.box(x + sd * gap * k - 18 * k, y - 4, 36 * k, 10, 'ink', 0)
        else: b.oval(x + sd * gap * k, y, 23 * k, 27 * k, 'white'); b.oval(x + sd * gap * k + look[0] * 9 * k, y + look[1] * 11 * k, 11 * k, 14 * k, 'ink')
def helix(b, x0, x1, y, amp, t, seq=0, step=58, tw=.0125, w=26, open_=0., back='cream', ends=False):
    """Two strands with coloured rungs. open_ is where the strands come apart, as a share of the length."""
    X = np.arange(x0, x1 + 1, 16.); ph = lambda x: (x - t * 60) * tw; f = lambda x: 1 - ss(open_ - .10, open_ + .02, 1 - (x - x0) / (x1 - x0)) if open_ > 0 else 1.
    def yy(x, s_): u = f(x); return y + s_ * (amp * math.sin(ph(x)) * u + (1 - u) * (amp * 1.9))
    i0 = int(math.ceil((x0 - t * 60) / step)); i1 = int((x1 - t * 60) // step)
    for i in range(i0, i1 + 1):
        x = i * step + t * 60; a, c = yy(x, 1), yy(x, -1); u = f(x); n = SEQ[(i + seq) % 400]
        if u > .55: abs(a - c) > 26 and (b.line([(x, a), (x, (a + c) / 2)], BASE[n], 20), b.line([(x, (a + c) / 2), (x, c)], BASE[MATE[n]], 20))
        else: b.line([(x, a), (x, a - 74)], BASE[n], 20); b.line([(x, c), (x, c + 74)], BASE[MATE[n]], 20)
    A, B_ = [(x, yy(x, 1)) for x in X], [(x, yy(x, -1)) for x in X]; b.line(B_, 'plum', w, 1, True); b.line(A, 'rose', w, 1, True)
def cell(b, x, y, r, t, c='sky', dna=1., look=None, squash=0.):
    b.oval(x, y, r * (1 + squash), r * (1 - squash), 'teal'); b.oval(x, y, r * (1 + squash) - 24, r * (1 - squash) - 24, c); n = r * .46; b.oval(x, y + r * .12, n + 16, n + 16, 'plum'); b.oval(x, y + r * .12, n, n, 'pink')
    if dna > 0: q = np.linspace(0, 1, 90); P = [(x + n * .72 * math.sin(u * 23 + t * .4) * math.cos(u * 9), y + r * .12 + n * .72 * math.cos(u * 17 + t * .3)) for u in q[:max(int(90 * dna), 2)]]; b.line(P, 'red', 15, 1, True)
def knitter(b, x, y, t, k=1., busy=1., look=(0, .6), c='orange'):
    """Whoever does the knitting: a ball of wool with two needles."""
    b.c.save(); b.c.translate(x, y); b.c.scale(k, k); a = .16 * math.sin(t * 9) * busy
    for sd in (-1, 1): b.c.save(); b.c.translate(sd * 92, 46); b.c.rotate(math.degrees(sd * (.80 + a * sd))); b.box(-9, -190, 18, 220, 'tan', 0); b.oval(0, -196, 20, 20, 'red'); b.c.restore()
    b.oval(0, 0, 130, 122, 'brown'); b.oval(0, 0, 116, 108, c); [b.line([(-92 + 30 * i, -58 + 8 * i), (-20 + 22 * i, 62)], 'gold', 11, 1, True) for i in range(4)]; eyes(b, 0, -14, 1.05, look, (t + x * .01) % 3.6 < .16); b.c.restore()
def jumper(b, x, y, k=1., c='red', trim='cream', sleeves=2, wave=0., third='gold', motif=True, hold=0.):
    b.c.save(); b.c.translate(x, y); b.c.scale(k, k)
    for sd in (-1, 1): b.line([(sd * 96, -96), (sd * 188, 20 - 0 * wave), (sd * 206, 118)], c, 76); b.line([(sd * 203, 104), (sd * 208, 134)], trim, 78)
    if sleeves > 2: a = wave; b.line([(70, 30), (220 + 30 * a, -30 - 60 * a), (300 + 10 * a, -120 - 70 * a)], third, 70); b.line([(292 + 10 * a, -110 - 66 * a), (306 + 10 * a, -134 - 74 * a)], trim, 72)
    b.box(-128, -136, 256, 310, c, 26); b.box(-128, 146, 256, 34, trim, 0); b.oval(0, -134, 64, 32, trim); b.oval(0, -142, 42, 20, 'ink')
    motif and [b.oval(-90 + 45 * i, -10, 13, 13, trim) for i in range(5)]; motif and [b.poly([(-104 + 52 * i, 74), (-78 + 52 * i, 34), (-52 + 52 * i, 74)], trim) for i in range(4)]; b.c.restore()
def person(b, x, y, t, k=1., c='red', hair='brown', skin='skin', sleeves=2, wave=0., look=(0, 0), face=0, **kw):
    b.c.save(); b.c.translate(x, y); b.c.scale(k, k); [b.box(-86 + 100 * i, 170, 70, 150, 'navy', 0) for i in range(2)]; jumper(b, 0, 0, 1., c, sleeves=sleeves, wave=wave, **kw); [b.oval(sd * 212, 158, 32, 32, skin) for sd in (-1, 1)]; sleeves > 2 and b.oval(312 + 10 * wave, -166 - 74 * wave, 32, 32, skin); b.oval(0, -238, 88, 98, skin); b.oval(0, -304, 94, 52, hair); eyes(b, 0, -236, .92, look, t % 3.9 < .14); b.box(-22, -190, 44, 12 + 10 * face, 'red', 0); b.c.restore()
def bg(b, c='cream', dots='pink', t=0.):
    b.box(-10, -10, 1940, 1100, c, 0)
    if dots: [b.box(60 + 160 * i + 80 * (j % 2), 40 + 128 * j, 16, 13, dots, 0) for i in range(12) for j in range(9)]
def label(b, en, zh, x, y, z=100, c='ink'): en and b.text(en, x, y, z, c); zh and b.text(zh, x, y + z * 1.25, z * 1.22, c, 'zh')
def hook(s, t, b):
    c = s.c; l, f = c(1) - .2, c(2) - .2
    if t < l: bg(b, 'navy', 'blue'); cell(b, 960, 470, 400 * ss(-.4, .9, t), t, look=1, squash=.03 * math.sin(t * 2)); return (960, 500, lerp(1., 1.5, ss(0, l, t)))
    if t < f: bg(b, 'cream', None); u = ss(c(1, 1) - .1, c(1, 1) + 2.2, t); w = lerp(1900, 300, u); helix(b, 960 - w / 2, 960 + w / 2, 430, lerp(120, 60, u), t, tw=lerp(.0125, .06, u), step=lerp(58, 26, u)); u > .6 and b.oval(960, 430, 190 * ss(.6, 1, u), 170 * ss(.6, 1, u), 'plum'); u > .6 and b.oval(960, 430, 160 * ss(.6, 1, u), 140 * ss(.6, 1, u), 'pink'); u < .3 and (b.box(80, 690, 1760, 30, 'gold', 0), [b.box(80 + 174 * i, 660, 14, 60, 'ink', 0) for i in range(11)], label(b, '2 m', '', 960, 640, 110)); return None
    bg(b, 'mint', 'cream'); person(b, 960, 560, t, 1.15, 'red', look=(.0, .5)); t > c(2, 1) - .1 and [b.text('?', x, y, 190, col) for x, y, col in ((330, 420, 'plum'), (1590, 380, 'blue'), (470, 800, 'orange'), (1480, 800, 'green'))]; return None
def title(s, t, b):
    bg(b, 'red', None); [b.box(0, y, 1920, 26, 'cream', 0) for y in (90, 960)]; [b.poly([(80 * i, 70 + 940 * j), (80 * i + 40, 30 + 940 * j + 0), (80 * i + 80, 70 + 940 * j)], 'gold') for i in range(24) for j in (0, 1)]; n = 'TWO METRES'; k = min(int(t * 9), 20); b.text('TWO METRES'[:k], 960, 400, 240, 'cream'); b.text('OF WOOL'[:max(k - 10, 0)], 960, 630, 240, 'cream'); b.text('两米毛线', 960, 870, 220, 'gold', 'zh', a=1.) if t > 2.4 else None; return (960, 540, 1.0 + .012 * t)
def stitches(s, t, b):
    c = s.c; two, ap = c(1) - .2, c(2) - .2
    if t < two:
        bg(b, 'cream', None); [(b.box(190 + 400 * i, 200 - hop((t - .5 - .28 * i) / .4, 60), 330, 330, BASE[ch], 0), b.text(ch, 355 + 400 * i, 450 - hop((t - .5 - .28 * i) / .4, 60), 280, 'white')) for i, ch in enumerate('ACGT') if t > .4 + .28 * i]
        if t > c(0, 1) - .1: k = int((t - c(0, 1)) * 260); [b.box(24 * i, 640 + 58 * j, 24, 46, BASE[SEQ[(i + 80 * j + k) % 400]], 0) for i in range(80) for j in range(4)]
        return None
    bg(b, 'cream', None); helix(b, -40, 1960, 450, 190, t, step=112, tw=.0068, w=44, open_=ss(ap + .4, ap + 3.6, t) * .75 if t > ap + .4 else 0.)
    if t < ap: t > c(1, 1) - .1 and (b.box(250, 770, 620, 130, 'white', 0), b.text('A + T', 560, 880, 130, 'red'), b.box(1050, 770, 620, 130, 'white', 0), b.text('C + G', 1360, 880, 130, 'blue'))
    return None
def copy(s, t, b):
    c = s.c; p = c(1) - .2; e = c(2) - .2
    if t < p:      # one cell becomes two
        bg(b, 'navy', 'blue'); u = ss(.8, p - .3, t); [cell(b, 960 + sd * 330 * u, 450, lerp(330, 300, u), t, look=1) for sd in (-1, 1)]; return None
    bg(b, 'cream', None); k = t - p; helix(b, -40, 700, 440, 130, t, step=80, tw=.009, w=34); X = 1000
    for r_i, sd in enumerate((-1, 1)): helix(b, 1060, 1960, 440 + sd * 230, 90, t, seq=7, step=80, tw=.011, w=30)
    b.line([(700, 440), (1060, 210)], 'rose', 34); b.line([(700, 440), (1060, 670)], 'plum', 34); knitter(b, 880, 440, t, 1.15, look=(.6, 0)); x = 1420 + 60 * math.sin(k * 1.1)
    b.oval(x, 640, 96, 90, 'dark'); b.oval(x, 640, 82, 76, 'grey'); eyes(b, x, 620, .95, (0, .7)); [b.oval(x + d * 34, 620, 31, 34, 'ink', line=9) for d in (-1, 1)]; w = c(1, 1) - .1      # the proofreader wears glasses
    if w < t < e: q = (t - w) % 1.5; b.box(x - 26, 760 - hop(q / .8, 190), 52, 42, 'orange', 0); b.text('✗' if False else '×', x + 150, 760, 170, 'red')
    t > e and (b.box(180, 760, 1000, 190, 'white', 0), b.text('1 : 1,000,000,000', 680, 890, 128, 'red')); return None
def read(s, t, b):
    c = s.c; th, fo = c(1) - .2, c(2) - .2; bg(b, 'mint', None)
    if t < th: jumper(b, 1450, 480, 1.35, 'red') if t < c(0, 1) - .1 else knitter(b, 1400, 480, t, 1.7, look=(-.7, .2)); b.box(170, 170, 780, 690, 'white', 0); [b.box(230 + 48 * i, 230 + 48 * j, 44, 40, BASE[SEQ[(i * 7 + j * 13) % 400]], 0) for i in range(14) for j in range(12)]; t < c(0, 1) - .1 and b.text('≠', 1090, 560, 240, 'ink', 'en') if False else None; return None
    n = max(int((t - th) / .62), 0); f = ((t - th) / .62) % 1; x0 = 960; off = (n + ss(.3, 1, f)) * 210
    for i in range(-6, 60):
        for j in range(3): x = x0 + i * 210 + j * 62 - off + 210 * 1 - 60; -60 < x < 1980 and b.box(x, 690, 56, 110, BASE[SEQ[(i * 3 + j) % 400]], 0)
        x = x0 + i * 210 - off + 150; -260 < x < 1980 and b.box(x - 6, 812, 192, 16, 'ink', 0)
    COLS = ('gold', 'rose', 'blue', 'orange', 'plum', 'white', 'teal'); fold = ss(fo, fo + 2.4, t); B_ = min(n + 1, 22)
    for i in range(B_):
        a = i; lx, ly = 960 - 0 + (i - B_ + 1) * -0 + (B_ - 1 - i) * 74, 470 - 26 * math.sin((B_ - 1 - i) * .9 + t * 2) - 120; g = i * 2.4; r = 34 * math.sqrt(i + .5); gx, gy = 1400 + r * math.cos(g + t * .3), 330 + r * .9 * math.sin(g + t * .3); b.oval(lerp(lx, gx, fold), lerp(ly, gy, fold), 40, 38, COLS[SEQ[i * 3].__hash__() % 7 if False else (i * 5 + ord(SEQ[i * 3])) % 7])
    knitter(b, 960, 540, t, 1.25, 1., (0, .8)); t > c(2, 1) and fold > .9 and eyes(b, 1400, 330, 1.1, (-.5, .2)); return None
def same(s, t, b):
    c = s.c; bm, ne, be = c(1) - .2, c(1, 1) - .2, c(2) - .2; bg(b, 'sky', None)
    b.oval(470, 400, 330, 210, 'ink'); b.oval(470, 400, 306, 188, 'white'); b.oval(470, 400, 140, 140, 'teal'); b.oval(470 + 40 * math.sin(t), 400, 66, 66, 'ink'); b.oval(440 + 40 * math.sin(t), 370, 20, 20, 'white')
    b.box(1220, 330, 480, 420, 'skin', 150); b.box(1280, 230, 360, 300, 'ink', 110); b.box(1298, 248, 324, 270, 'pink', 100); eyes(b, 1460, 400, 1.2, (-.8 if t < ne else 0, .1 if t < be else .8), t % 3.1 < .15 or (ne < t < ne + 1.2))
    for x, col in ((470, 0), (1460, 1)):
        b.box(x - 210, 780, 420, 190, 'white', 0); [b.box(x - 190 + 40 * i, 800 + 50 * j, 36, 34, BASE[SEQ[(i + 10 * j) % 400]], 0) for i in range(10) for j in range(3)]
        if t > bm: h_ = 90 * ss(bm, bm + .5, t); [b.box(x - 190 + 80 * i + (40 if col else 0), 780 - h_, 34, h_ + 40, ('red', 'gold', 'green', 'plum', 'orange')[(i * 2 + col) % 5], 0) for i in range(5) if (i + col) % 2 == 0 or i == 4]
    ne < t < be and (b.box(990, 90, 330, 130, 'white', 0), b.text('NO.', 1155, 200, 140, 'red')); return None
def photo(s, t, b):
    c = s.c; sh, pr = c(1) - .2, c(2) - .3
    if t < sh:
        bg(b, 'dark', None); u = ss(c(0, 1) - 1.2, c(0, 2) + .8, t); b.box(610, 130, 700, 700, 'grey', 0); b.box(640, 160, 640, 640, 'cream', 0); b.oval(960, 480, 250, 250, 'white'); [b.oval(960 + sx * d * 52 * 1., 480 + sy * d * 58, 28 - 2 * d, 20 - 1.5 * d, 'ink') for d in range(1, 6) for sx in (-1, 1) for sy in (-1, 1) if d != 4 and u * 6 > d]; u > .5 and [b.line([(960 + 300 * math.cos(q), 480 + sy * 290) for q in np.linspace(1.1, 2.04, 8)], 'ink', 34) for sy in (-1, 1)]; b.text('FRANKLIN', 300, 420, 104, 'rose'); b.text('GOSLING', 300, 620, 104, 'gold'); b.text('1952', 1610, 520, 150, 'cream'); return None
    if t < pr:
        bg(b, 'tan', None); m = ss(c(1, 1) - .1, c(1, 1) + .8, t); x = lerp(560, 1100, ss(sh + .3, sh + 1.6, t)); 
        if m < .5: person(b, 480, 520, t, 1., 'plum', 'dark', look=(.8, 0)); person(b, 1440, 520, t, 1., 'green', 'tan', look=(-.8, 0)); b.box(x - 100, 300, 200, 220, 'cream', 0); [b.oval(x + sx * d * 20, 410 + sy * d * 22, 11, 10, 'ink') for d in range(1, 4) for sx in (-1, 1) for sy in (-1, 1)]
        else: Y = np.linspace(110, 900, 60); f = lambda y, p: 960 + 190 * math.sin(y * .013 + p); [b.line([(f(y, 0), y), (f(y, math.pi), y)], ('red', 'gold', 'blue', 'green')[i % 4], 18) for i, y in enumerate(np.arange(130, 900, 62)) if abs(f(y, 0) - f(y, math.pi)) > 40]; b.line([(f(y, math.pi), y) for y in Y], 'plum', 34, 1, True); b.line([(f(y, 0), y) for y in Y], 'rose', 34, 1, True); person(b, 340, 620, t, .85, 'green', 'tan', look=(.8, -.2)); person(b, 1590, 620, t, .85, 'orange', 'brown', look=(-.8, -.2)); t > c(1, 2) - .1 and (b.box(700, 420, 520, 170, 'cream', 0), b.text('FRANKLIN', 960, 545, 112, 'red'))
        return None
    bg(b, 'navy', None); [(b.box(300 + 330 * i, 560, 260, 400, 'dark', 0), b.oval(430 + 330 * i, 440, 86, 86, 'gold'), b.oval(430 + 330 * i, 440, 58, 58, 'yellow')) for i in range(3)]; b.text('1962', 760, 250, 170, 'cream'); b.box(1430, 640, 230, 320, 'dark', 0); t > c(2, 1) - .2 and b.text('1958', 1545, 560, 120, 'rose'); return (960, 560, 1.0 + .012 * (t - pr))
def misprint(s, t, b):
    c = s.c; mo, ha, th = c(1) - .2, c(1, 1) - .2, c(2) - .3
    if t < th:
        bg(b, 'cream', None); k = 26 * t; dim = ss(ha, ha + .8, t); odd = {(9, 3), (17, 6), (3, 8), (20, 1), (13, 9), (6, 5)}
        for i in range(24):
            for j in range(11): o = (i, j) in odd and t > c(0) + .4; b.box(80 * i + (14 if o else 0) * math.sin(t * 6), 70 + 78 * j, 72, 62, 'ink' if o and dim > .5 and (i, j) == (13, 9) else 'orange' if o else ('sky', 'white')[(i + j) % 2] if (i // 3 + j // 2) % 2 else 'mint', 0)
        t > c(0, 1) - .1 and t < mo and (b.box(690, 380, 540, 250, 'white', 0), b.text('70', 960, 590, 260, 'orange')); return (lerp(960, 1080, dim), lerp(540, 800, dim), lerp(1., 2.4, dim))
    bg(b, 'mint', 'cream'); u = t - c(2, 1) + .2; person(b, 900, 540, t, 1.25, 'red', sleeves=3 if u > 0 else 2, wave=.5 + .5 * math.sin(t * 5), look=(.9, -.4) if u > .6 else (0, 0)); return None
def milk(s, t, b):
    c = s.c; g, af = c(0, 2) - .3, c(1) - .2; bg(b, 'sky' if t < af else 'gold', None); b.box(0, 780, 1920, 320, 'green' if t < af else 'olive', 0)
    def cow(x, y, k, col, spot, horn=0): b.c.save(); b.c.translate(x, y); b.c.scale(k, k); b.box(-190, -140, 380, 210, col, 60); [b.box(-160 + 90 * i, 50, 44, 130, col, 0) for i in (0, 1, 2.6, 3.3)]; b.oval(-60, -60, 60, 46, spot); b.oval(80, -20, 50, 40, spot); b.oval(236, -140, 82, 72, col); horn and [b.line([(236 + sd * 40, -196), (236 + sd * 100, -270), (236 + sd * 60, -350)], 'cream', 24) for sd in (-1, 1)]; eyes(b, 240, -150, .8, (.4, 0), (t + x) % 3.3 < .15); b.oval(262, -92, 48, 28, 'pink'); b.oval(-40, 78, 40, 26, 'pink'); b.c.restore()
    if t < af: cow(470, 640, 1.35, 'white', 'brown'); person(b, 1330, 560, t, 1.05, 'blue', 'tan', sleeves=3 if t > g else 2, wave=.4 + .4 * math.sin(t * 3), look=(-.3, .3)); t > g and (b.box(1330 + 298 * 1.05 - 30, 560 - 1.05 * (230 + 70 * (.4 + .4 * math.sin(t * 3))) - 40, 90, 130, 'white', 0))
    else: cow(500, 640, 1.35, 'brown', 'tan', 1); person(b, 1330, 560, t, 1.05, 'orange', 'ink', 'brown', sleeves=3, wave=.4 + .4 * math.sin(t * 3 + 1), look=(-.3, .3), third='green'); b.box(1330 + 283, 560 - 1.05 * (230 + 70 * (.4 + .4 * math.sin(t * 3 + 1))) - 40, 90, 130, 'white', 0)
    return None
def banana(s, t, b):
    c = s.c; six = c(0, 1) - .1; j = c(1, 1) - .2; bg(b, 'pink', None); person(b, 430, 560, t, 1.05, 'blue', look=(.8, 0)); x, y = 1470, 480; A = [(x - 230, y - 260), (x - 130, y + 120), (x + 120, y + 270), (x + 330, y + 210)]; b.line([(x - 236, y - 330), (x - 230, y - 250)], 'brown', 52); b.line(A, 'gold', 200, 1, True); b.line([(p[0] + 26, p[1] - 18) for p in A], 'yellow', 120, 1, True); b.oval(x + 352, y + 200, 34, 40, 'brown'); eyes(b, x - 60, y + 40, 1.2, (-.8, -.1), t % 3.5 < .15); b.box(x - 30, y + 124, 70, 18, 'brown', 0)
    if t > six: [b.box(720 + 76 * (i % 5), 170 + 90 * (i // 5), 62, 72, 'red' if i < 6 * ss(six, six + 1.2, t) / 1. else 'white', 0) for i in range(10)]
    t > j and [(b.box(700, 480 + 130 * i, 420, 112, 'white', 0), b.text(zh, 910, 580 + 130 * i, 104, col, 'zh')) for i, (zh, col, at) in enumerate((('烧糖', 'orange', 0), ('分裂', 'blue', .9), ('活着', 'red', 1.7))) if t > j + at]; return None
def rest(s, t, b):
    c = s.c; oth, jk, mat = c(1) - .2, c(1, 1) - .2, c(2) - .2; bg(b, 'navy', None); r = r_(3, 8); P_ = list(r.permutation(20 * 9)); used = set(P_[:3]); marks = set(P_[3:20]); jokes = set(P_[20:90])
    for i in range(180):
        x, y = 40 + 92 * (i % 20), 60 + 92 * (i // 20); col = 'dark'
        if i in used: col = 'gold'
        elif i in marks and t > oth: col = 'teal'
        elif i in jokes and t > jk and (i * 7) % 90 < 90 * ss(jk, jk + 3.5, t): col = 'rose'
        if t > mat: k = .08 if t < c(2, 1) + (c(2, 2) - c(2, 1)) * .5 else .8; col = ('gold' if P_.index(i) < 180 * k else 'dark')
        b.box(x, y, 78, 74, col, 0); col == 'rose' and (b.box(x + 16, y + 20, 14, 14, 'ink', 0), b.box(x + 46, y + 20, 14, 14, 'ink', 0), b.box(x + 18, y + 48, 40, 12, 'ink', 0))
    if t > mat and t < c(2, 2) + 9: tx = '8 %' if t < c(2, 1) + (c(2, 2) - c(2, 1)) * .5 else '80 %' if t < c(2, 2) - .1 else '?'; b.box(620, 330, 680, 300, 'cream', 0); b.text(tx, 960, 575, 280, 'red')
    return None
def scissors(s, t, b):
    c = s.c; w = c(1) - .2; bg(b, 'cream', None); helix(b, -40, 1960, 420, 170, 0 if t < c(0, 1) else 0, step=112, tw=.0068, w=44); a = abs(math.sin(t * 2.4)) * .42 + .08 if t < c(0, 1) or t > c(1, 1) else .08; k = 1. if t < c(1, 1) - .2 else 1.18; x, y = 960, 420 if k == 1 else 360
    b.c.save(); b.c.translate(x + 60, y + 330); b.c.scale(k, k); 
    for sd in (-1, 1): b.c.save(); b.c.rotate(math.degrees(sd * a)); b.poly([(-22, 0), (22, 0), (sd * 6, -330)], 'grey'); b.oval(-sd * 70, 130, 74, 86, 'red', line=34); b.line([(0, 0), (-sd * 40, 70)], 'red', 34); b.c.restore()
    b.oval(0, 0, 22, 22, 'ink'); b.c.restore(); c(0, 1) - .1 < t < w and (person(b, 380, 600, t, .85, 'green', look=(.4, 0), face=1)); return None
def you(s, t, b):
    c = s.c; k = c(1) - .2
    if t < k: bg(b, 'gold', None); b.box(780, 110, 360, 470, 'brown', 0); b.box(808, 138, 304, 414, 'sky', 0); op = int(t * 1.4) % 2 and t > c(0, 2) - .2; b.box(808 if not op else 960, 138, 152, 414, 'white', 0); b.box(946, 138, 28, 414, 'brown', 0); [person(b, x, 560, t + i, 1.05, 'red', look=(sd * .8, -.2), face=float(t > c(0, 2) - .2) * abs(math.sin(t * 9 + i * 2)) * 2) for i, (x, sd) in enumerate(((400, 1), (1520, -1)))]; return None
    z = 0 if t < c(1, 1) - .1 else 1 if t < c(1, 2) - .1 else 2; bg(b, ('pink', 'navy', 'sky')[z], None)
    if z == 0: knitter(b, 960, 470, t, 2., look=(0, .7))
    elif z == 1: b.oval(960, 200, 330, 110, 'grey'); b.oval(760, 230, 180, 90, 'grey'); [b.box((97 * i + 40 * int(t * 12)) % 1920, (173 * i + 90 * int(t * 12)) % 1080, 12, 46, 'sky', 0) for i in range(60)]; jumper(b, 960, 640, 1.25, 'red', wave=0)
    else: b.poly([(0, 900), (430, 340), (760, 700), (1180, 220), (1920, 900)], 'plum'); b.poly([(1050, 372), (1180, 220), (1330, 356), (1240, 400), (1160, 350)], 'white'); b.box(0, 800, 1920, 300, 'green', 0); b.line([(0, 1010), (600, 900), (1100, 900), (1400, 800)], 'tan', 46, 1, True); person(b, 420 + 90 * (t - c(1, 2)), 700, t, .62, 'red', look=(.8, -.2))
    return None
def end(s, t, b):
    c = s.c; tu = c(1) - .2
    if t < tu: bg(b, 'ink', None); [b.box((211 * i) % 1920, (137 * i * i) % 1000, 9, 8, 'white', 0) for i in range(50)]; b.oval(1690, 430, 210, 210, 'orange'); b.oval(1690, 430, 176, 176, 'gold'); b.oval(190, 560, 96, 96, 'blue'); b.oval(170, 530, 40, 30, 'green'); b.oval(214, 596, 30, 22, 'green'); u = min(max(t - c(0, 1) + .4, 0) / 3.6, 1); n = 13; k = u * n; P = [(290 if i % 2 == 0 else 1450, 250 + 46 * i) for i in range(n + 1)]; Q = P[:int(k) + 1]; i = int(k); i < n and Q.append((lerp(P[i][0], P[i + 1][0], k - i), lerp(P[i][1], P[i + 1][1], k - i))); len(Q) > 1 and [b.line([p, q], ('red', 'rose')[j % 2], 20) for j, (p, q) in enumerate(zip(Q, Q[1:]))]; return None
    bg(b, 'mint', 'cream'); b.box(1130, 130, 640, 700, 'white', 0); b.box(1130, 130, 640, 130, 'red', 0); b.text('TUESDAY', 1450, 235, 116, 'white'); b.text('星期二', 1450, 440, 170, 'ink', 'zh'); t > c(1, 1) + .3 and b.text('?', 1450, 760, 260, 'red'); person(b, 520, 560, t, 1.2, 'red', sleeves=3, wave=.35 + .35 * math.sin(t * 4) * (t > c(1, 1) + .8), look=(.8, -.1)); return None
def credit(s, t, b):
    bg(b, 'red', None); [b.box(0, y, 1920, 26, 'cream', 0) for y in (60, 980)]; k = int(t * 14); L = [('This video was created', 260, 128), ('by Uio and Claude.', 430, 128), ('Thanks for watching!', 660, 150)]; n = k
    for tx, y, z in L: b.text(tx[:max(n, 0)], 960, y, z, 'cream' if y < 600 else 'gold'); n -= len(tx)
    t > 5. and b.text('感谢观看！', 960, 860, 160, 'gold', 'zh'); return (960, 540, 1.02)
SCENES = dict(hook=hook, title=title, stitches=stitches, copy=copy, read=read, same=same, photo=photo, misprint=misprint, milk=milk, banana=banana, rest=rest, scissors=scissors, you=you, end=end, credit=credit)

"""One function for each shot. It gets the shot, the time inside it and the whole time, and returns what to light:
a painted board, or the globe. The clay moves on twos, fifteen times a second; the camera moves smoothly."""
from clayworks import *
_b = {}
def board(s, t, fn, *a):
    """Paint the board anew on every second frame only."""
    k = int(t * 15 + 1e-6); key = s.id, fn.__name__, k, a
    if _b.get('k') != key: _b['k'], _b['b'] = key, fn(s, k / 15, int(k), *a)
    return _b['b']
def drift(t, x, y, z, dz=.004, dx=0.): return (x + dx * t, y, z * (1 + dz * t))
noise1 = lambda x, s=0.: .5 * np.sin(x * .021 + s) + .3 * np.sin(x * .053 + 1.7 * s + 1) + .2 * np.sin(x * .117 + s * 2.3)
def globe(age, lon, zoom=3.7, h=.35, look=(0, -.06, 0), **k): return dict(age=age, lon=lon, cam=cam((0, h, -zoom), look, k.pop('fov', 36)), **k)

# ---- the ground, cut open
def shell(b, x, y, z=1., rot=0., c='white', base=0.):
    """A fan shell with ribs."""
    a = np.linspace(-1.25, 1.25, 15); R = 11 * z * (1 + .05 * np.cos(a * 14)); p = np.c_[np.sin(a) * R, -np.cos(a) * R]; p = np.r_[p, [[2.6 * z, 3 * z], [-2.6 * z, 3 * z]]]; q, w = math.cos(rot), math.sin(rot); M = np.array([[q, w], [-w, q]]); b.poly(p @ M + (x, y), c, r=3 * z, h=5 * z, base=base, boil=.3)
    for k in np.linspace(-.95, .95, 5): b.coil(np.array([[0, 1.5 * z], [math.sin(k) * 9.3 * z, -math.cos(k) * 9.3 * z]]) @ M + (x, y), .55 * z, 'pink', r=.6 * z, h=1.6 * z, base=base + 4.6 * z, boil=0)
SH = [(30, .1), (62, -.5), (95, .4), (126, -.2), (158, .7), (190, -.6), (222, .2)]
def section(b, p, sky='sky', shells=True, sea=True, asia=True, snow=True):
    """India comes from the left. p from 0 to 1 closes the sea, from 1 to 2 folds the land."""
    m = ss(0, 1, p) if p < 1 else 1.; f = max(p - 1, 0); xi = lerp(330, 640, m) + 26 * f; X = np.linspace(-40, 1320, 150); xa = lerp(700, 652, m); top = 392
    b.box(-60, 560, 1400, 220, 'lava', r=30, h=6); b.box(-60, 596, 1400, 200, 'rust', r=20, h=7)
    if sea and f < .5: b.box(-40, 366 + 40 * f, 1360, 170, 'sea', r=10, h=10)
    ux = np.linspace(xi - 60, xi + 520, 60); d = np.maximum(ux - xa + 20, 0); uy = 470 + d ** 1.55 * .034 + 30 * f; sink = lerp(1, .0, ss(.2, .9, f))
    if f < .95: b.coil(np.c_[ux, uy + 190 * f], 20 * (1 - .5 * f), 'deep', h=17, r=9)      # the old sea floor goes under
    env = lambda x, w=125.: np.exp(-((x - 655) / w) ** 2); up = lambda x, k: f ** 1.15 * 218 * env(x, 118) * k + f * (17 * np.sin(x * .085 + 1) + 9 * np.sin(x * .19)) * env(x, 135) * k ** .5
    if asia:
        x = np.linspace(xa, 1340, 90); y = top - 8 + 4 * noise1(x, 3); b.poly(np.r_[np.c_[x, y - up(x, .98)], np.c_[x[::-1], 566 + 62 * f * env(x[::-1], 170)]], 'green', r=16, h=26); b.poly(np.r_[np.c_[x, y + 44 - up(x, .72)], np.c_[x[::-1], 566 + 62 * f * env(x[::-1], 170)]], 'ochre', r=10, h=9, base=21)
    x = np.linspace(-50, xi, 110); bend = 14 * ss(xi - 90, xi, x[0]) if False else 0; L = lambda off, k: np.c_[x, top + off + 3 * noise1(x, 1) - up(x, k) * ss(-50, 420, 420)]
    bot = np.c_[x, 562 + 58 * f * env(x, 170)]; round_ = lambda P, r=16: P - np.c_[0 * P[:, 0], 0 * P[:, 0]]
    for off, k, c, base in ((40, .74, 'brown', 0), (22, .87, 'india', 4), (0, 1., 'cream', 8)):
        nxt = {40: bot + np.c_[90 * f * ss(xi - 260, xi, 0) + 90 * f * np.clip((x - xi + 260) / 260, 0, 1) ** 2, 0 * x], 22: L(40, .74), 0: L(22, .87)}[off]; b.poly(np.r_[L(off, k), nxt[::-1]], c, r=12 if off else 6, h=24 if off else 12, base=base if off else 18)
    if shells:
        for d_, r in SH: xx = xi - d_ * (1 - .42 * f); y = top + 9 + 3 * noise1(np.array([xx]), 1)[0] - up(np.array([xx]), 1.)[0]; sl = (up(np.array([xx + 3]), 1.)[0] - up(np.array([xx - 3]), 1.)[0]) / 6; shell(b, xx, y + 4, .62, r - math.atan(sl), base=28)
    return top
def clouds(b, t, L, base=0.):
    for x, y, z, v in L:
        for dx, dy, r in ((-34, 6, 22), (0, -6, 31), (34, 5, 24), (12, 10, 27)): b.oval(x + v * t + dx * z, y + dy * z, r * z * 1.15, r * z * .8, 'white', r=r * z * .8, h=r * z * .75, base=base, mx=True)
PEAK = np.array([(470, 700), (540, 520), (596, 428), (622, 350), (648, 300), (676, 236), (700, 200), (722, 222), (748, 286), (770, 330), (812, 398), (858, 520), (930, 700)], 'f8')
def summit(b, t, z=1.):
    """The top of the mountain, close: grey rock below, a yellow band, and pale limestone with shells above."""
    fine = np.array([lerp(PEAK[int(i)], PEAK[min(int(i) + 1, 12)], i % 1) for i in np.linspace(0, 12, 90)]); fine[:, 0] += 5 * np.sin(np.arange(90) * 1.3); fine[:, 1] += 4 * np.sin(np.arange(90) * 1.9)
    b.poly(fine, 'grey', r=34, h=40)
    def cap(y0, c, base, h): p = fine[fine[:, 1] < y0]; x = np.linspace(p[-1, 0], p[0, 0], 26); b.poly(np.r_[p, np.c_[x, y0 + 6 * np.sin(x * .09) + (x - 700) * .10]], c, r=22, h=h, base=base)
    cap(404, 'ochre', 8, 36); cap(376, 'cream', 14, 36)
    for x, y, a, z_, c in ((690, 262, .2, 1.25, 'pink'), (720, 300, -.7, .9, 'white'), (668, 318, .8, .8, 'white'), (705, 344, 2.6, .85, 'white'), (742, 340, .3, .7, 'white')): shell(b, x, y, z_, a, c, base=47)
    for x, y in ((650, 350), (730, 262), (684, 300)):      # stems of sea lilies, like tiny stacks of coins
        for k in range(5): b.oval(x + k * 4.2, y + k * 1.6, 2.1, 4.2, 'pale', rot=.35, r=2, h=3, base=49, boil=.1)
def hook(s, t, T):
    def paint(s, t, k):
        b = Board('sky', k); clouds(b, t, ((250, 420, 1.5, 3), (1020, 330, 1.2, 4), (930, 560, 1.7, 3), (330, 610, 1.6, 2.4))); summit(b, t); clouds(b, t, ((560, 640, 1.8, 2.6), (840, 660, 1.6, 3)), 30)
        u = ss(s.c(2) - .2, s.c(2) + .8, t)
        if u > 0: sheet(b, lerp(1330, 905, u), 120, 330, 430, .05, small=True)
        return b
    z = float(keys(t, (0, 4.6), (s.c(0, 1) + 1, 4.0), (s.c(1) + 1.6, 1.12), (s.dur, 1.02))); u = (4.6 - z) / 3.6; return dict(board=board(s, t, paint), view=(lerp(695, 640, u), lerp(292, 372, u), z), key=(260, -200, 460))
def title(s, t, T):
    def paint(s, t, k):
        b = Board('deep', k); p = ss(.2, 1.9, t); g = lerp(210, 0, p); f = ss(1.7, 4.2, t); X = np.linspace(0, 1, 40); fold = lambda x: 1 + 0 * x
        for side, c, c2 in ((-1, 'india', 'cream'), (1, 'green', 'ochre')):
            e = 640 + side * (g + 6 + 5 * np.sin(np.linspace(0, 9, 40) + side)); y = np.linspace(110, 610, 40); far = 640 + side * 760; b.poly(np.r_[np.c_[e, y], [[far, 610], [far, 110]]], c, r=26, h=26); 
        for j in range(5): w = f * (30 - 4 * j); y = np.linspace(118, 602, 30); (w > 2) and b.coil(np.c_[640 + (j - 2) * 24 * f + 7 * np.sin(y * .02 + j * 1.7), y], w * .55, ('cream', 'india', 'cream', 'green', 'ochre')[j], h=22 + 16 * f - 5 * abs(j - 2), base=10)
        a = ss(1.8, 2.6, t); 
        if a > 0: b.text('The Slowest Crash', 640, 352, 118, 'cream', 'big', r=9, h=17 * a, base=34); b.text('最慢的车祸', 640, 478, 84, 'yellow', 'zhbig', r=7, h=13 * a, base=34, gap=16)
        return b
    sh = math.exp(-max(t - 1.9, 0) * 5) * math.sin(t * 60) * 5 * (t > 1.9); return dict(board=board(s, t, paint), view=(640 + sh, 360, 1.02 + .006 * t))

# ---- the insurer's form
def sheet(b, x, y, w, h, rot=0., small=False): b.box(x, y, w, h, 'paper', e=3, rot=rot, r=3, h=4, base=14, boil=.15, a=0.); [b.box(x + w * .12, y + h * (.2 + .1 * i), w * (.72 - .2 * (i % 3 == 2)), 5, 'grey', e=2, rot=rot, r=2, h=.3, base=18, boil=0, a=0.) for i in range(7)] if small else None
def tickmark(b, x, y, u, c='red'):
    if u > 0: p = np.array([[-15, 0], [-4, 13], [21, -20]]); q = np.array([lerp(p[int(i)], p[min(int(i) + 1, 2)], i % 1) for i in np.linspace(0, 2 * min(u, 1), 14)]); b.coil(q + (x, y), 5, c, h=9, base=20)
def form(b, t, a1=0., a2=0., a3=0., stamp=0.):
    """The claim. a1 to a3 write the answers, from 0 to 1."""
    b.box(208, 34, 864, 690, 'paper', e=4, r=4, h=5, base=8, boil=0, a=0.); tx = lambda *a, **k: b.text(*a, flat=True, **k)
    tx('MUTUAL ASSURANCE OF CONTINENTS', 252, 92, 25, 'ink', 'slab', 'ls'); tx('大陆互助保险公司', 1030, 92, 22, 'grey', 'zh', 'rs'); b.box(252, 106, 778, 3, 'ink', e=1, r=1, h=.2, base=13, boil=0, a=0.)
    tx('Claim for damage to a continent', 252, 156, 36, 'ink', 'slab', 'ls'); tx('大陆损坏理赔申请', 1030, 156, 27, 'ink', 'zh', 'rs')
    for i, (q, z) in enumerate((('1  Date of the accident', '事故日期'), ('2  Is the vehicle still moving?', '车辆是否仍在移动？'), ('3  Whose fault was it?', '责任在哪一段？'))):
        y = 222 + i * 128; tx(q, 252, y, 28, 'ink', 'form', 'ls'); tx(z, 1030, y, 23, 'grey', 'zh', 'rs')
        if i != 1: b.box(252, y + 66, 778, 2, 'grey', e=1, r=1, h=.2, base=13, boil=0, a=0.)
    for x, a, z in ((290, 'yes', '是'), (520, 'no', '否')): b.box(x - 19, 384, 38, 38, 'ink', e=3, r=2, h=1, base=13, boil=0, a=0.); b.box(x - 15, 388, 30, 30, 'white', e=2, r=2, h=.4, base=13, boil=0, a=0.); tx(a, x + 34, 413, 28, 'ink', 'form', 'ls'); tx(z, x + 98, 413, 24, 'grey', 'zh', 'ls')
    w = lambda s_, y, u, z=50: tx(s_[:round(len(s_) * u)], 262, y, z, 'blue', 'hand', 'ls'); w('about 50 million years ago', 279, a1); tickmark(b, 290, 402, a2); w('faults: several thousand', 535, a3)
    if stamp > 0: b.text('PENDING', 880, 440, 54, 'red', 'slab', r=3, h=3, base=13, rot=-.22)
    return b
def claim(s, t, T):
    def paint(s, t, k): return form(Board('wood', k), t, ss(s.c(1, 1), s.c(1, 1) + 1.3, t) if t < s.c(1, 1) + 1.3 else 1, (t - s.c(2, 1)) / .35, 0, t > s.c(3) + .35)
    v = keys(t, (0, (640, 372, 1.0)), (s.c(1) - .3, (640, 350, 1.0)), (s.c(1) + .8, (560, 262, 1.55)), (s.c(2) - .4, (560, 262, 1.55)), (s.c(2) + .6, (520, 380, 1.7)), (s.c(3), (520, 380, 1.72)), (s.c(3) + .9, (640, 366, 1.04)))
    return dict(board=board(s, t, paint), view=tuple(v), key=(100, -300, 700))
def fit(s, t, T): a = float(keys(t, (0, 0), (s.c(0, 1) - .2, 0), (s.c(0, 1) + 3.0, 132), (s.c(1) + 1.0, 132), (s.c(1, 1) + 2.6, 0))); return globe(a, lerp(-18, -22, a / 132) + 1.2 * t, 2.95, lerp(-.35, -.95, a / 132), tilt=.0)

# ---- Wegener
def reptile(b, x, y, z=1., t=0., c='brown', base=30.):
    u = np.linspace(0, 1, 34); P = np.c_[(u - .5) * 170 * z, 13 * z * np.sin(u * 7.5 + t * 2.2) * (.35 + u)] + (x, y); w = z * np.interp(u, (0, .10, .16, .24, .42, .58, 1), (3.2, 5.4, 4.6, 8, 10.5, 7, 1.4))
    for i, sg in ((10, 1), (10, -1), (18, 1), (18, -1)): p = P[i]; a = .5 * math.sin(t * 3 + i + sg); b.coil([p, p + np.array([6 + 7 * a, 15 * sg]) * z, p + np.array([15 + 9 * a, 24 * sg]) * z], 2.8 * z, c, base=base, h=6)
    b.coil(P, w, c, base=base, h=13); [b.coil([P[i] + (0, -w[i] * .7), P[i] + (0, w[i] * .7)], 1.1 * z, 'ochre', base=base + 11, h=2.4, boil=.1) for i in range(8, 27, 2)]; b.oval(P[3][0], P[3][1] - 3 * z, 1.6 * z, 1.6 * z, 'black', r=1.5, h=3, base=base + 10)
def coast(b, side, gap, c, c2):
    y = np.linspace(-20, 740, 60); e = 640 + side * gap + 34 * np.sin(y * .013) + 12 * np.sin(y * .041 + 1); b.poly(np.r_[np.c_[e, y], [[640 + side * 900, 740], [640 + side * 900, -20]]], c, r=22, h=26); return lambda yy: 640 + side * gap + 34 * math.sin(yy * .013) + 12 * math.sin(yy * .041 + 1)
def wegener(s, t, T):
    A, Z, P, E, D, G = s.c(0), s.c(1), s.c(3) - .3, s.c(4) - .3, s.c(5) - .3, s.c(6) - .4
    if P <= t < E: a = float(keys(t, (P, 0), (P + 3.6, 200), (s.c(3, 1) + .4, 200), (E, 90))); return globe(a, float(keys(t, (P, -30), (P + 3.6, 5), (E, 18))), 3.35, .25)
    def coasts(s, t, k):
        b = Board('sea', k); g = lerp(215, 250, ss(0, 14, t)); l = coast(b, -1, g, 'land', 0); r = coast(b, 1, g, 'ochre', 0); b.text('Brazil', 150, 88, 40, 'cream', 'slab', h=7, base=26); b.text('巴西', 150, 136, 30, 'cream', 'zh', h=5, base=26, r=3); b.text('Africa', 1130, 88, 40, 'cream', 'slab', h=7, base=26); b.text('非洲', 1130, 136, 30, 'cream', 'zh', h=5, base=26, r=3)
        u = ss(Z - .2, Z + .6, t)
        if u > 0: reptile(b, 235, 285, .5 + .5 * u, t); reptile(b, 1050, 285, .5 + .5 * u, t + 1.1)
        v = ss(s.c(1, 2), s.c(1, 2) + 1.8, t)
        if 0 < v < 1 or (v == 1 and t < s.c(2) - .2): x = lerp(l(285) - 40, 610, v) ; b.text('?', 640, 330, 130, 'cream', 'big', h=14 * v, r=9, base=8)
        m = lambda k_: ss(s.c(2, k_) - .1, s.c(2, k_) + 1.5, t)
        for side, q in ((-1, m(0)), (1, m(1))):
            for i in range(int(7 * q + .99)):
                x = (l(470) - 40 - 58 * (6 - i)) if side < 0 else (r(470) + 45 + 58 * i); z = 1 if i < int(7 * q) else 7 * q % 1; hh = (34 + 13 * ((i * 7) % 4)) * z; b.poly([(x - 40 * z, 505), (x - 14 * z, 505 - hh * .8), (x, 505 - hh * 1.5), (x + 16 * z, 505 - hh * .7), (x + 40 * z, 505)], ('grey', 'brown')[i % 2], r=14, h=24, base=22)
        return b
    def engine(s, t, k):
        b = Board('wood', k); u = ss(s.c(4) + .3, s.c(4) + 1.2, t); push = max(math.sin((t - s.c(4, 1)) * 5), 0) * 12 * (s.c(4, 1) < t < s.c(4, 2) + 1.2); x = 200 + push
        b.poly(np.c_[760 + 330 * np.cos(np.linspace(0, 6.28, 50)) + 22 * np.sin(np.linspace(0, 37, 50)), 330 + 190 * np.sin(np.linspace(0, 6.28, 50)) + 14 * np.sin(np.linspace(0, 50, 50))], 'land', r=40, h=46); b.text('one continent', 760, 326, 40, 'cream', 'slab', base=46); b.text('一块大陆', 760, 376, 32, 'cream', 'zh', base=46, r=3)
        b.box(x, 296, 120, 84, 'grey', r=10, h=30); b.box(x + 14, 262, 34, 40, 'dark', r=8, h=24); b.box(x + 60, 270, 26, 30, 'dark', r=8, h=22); b.oval(x + 28, 382, 20, 20, 'black', h=26, r=10); b.oval(x + 92, 382, 20, 20, 'black', h=26, r=10); a = t * 6; [b.coil([(x + 60, 338), (x + 60 + 27 * math.cos(a + i * 2.09), 338 + 27 * math.sin(a + i * 2.09))], 6, 'yellow', base=28, h=8) for i in range(3)]; b.coil([(x + 118, 338), (446 + push * .1, 338)], 8, 'red', h=18)
        for i in range(3): z = (t * 1.1 + i / 3) % 1; push and b.oval(x + 30 - 60 * z, 250 - 70 * z, 7 + 15 * z, 6 + 12 * z, 'cream', h=10, r=10)
        return b
    def bin_(s, t, k):
        b = Board('ochre', k); a = ss(s.c(5, 1) - .1, s.c(5, 1) + .9, t); f = lambda x0, y0, x1, y1, u: (lerp(x0, x1, u), lerp(y0, y1, u) - 190 * math.sin(math.pi * u)); x, y = f(300, 470, 648, 360, a)
        b.box(552, 330, 200, 34, 'dark', r=8, h=8)
        x2, y2 = f(985, 470, 652, 360, ss(s.c(5, 1) + .1, s.c(5, 1) + 1.1, t))
        if a < 1: r_ = a * 2; b.box(x - 60, y - 42, 120, 84, 'grey', r=10, h=30, base=20, rot=r_); b.oval(x, y, 24, 24, 'yellow', r=8, h=8, base=48)
        if ss(s.c(5, 1) + .1, s.c(5, 1) + 1.1, t) < 1: [b.box(x2 - 62 + 7 * i, y2 - 46 - 7 * i, 124, 92, ('paper', 'cream', 'white')[i], r=3, h=5, base=20 + 5 * i, a=0., rot=.05 * i + a) for i in range(3)]; reptile(b, x2 + 14, y2 - 12, .55, 0, base=38)
        b.poly([(536, 356), (768, 356), (742, 590), (562, 590)], 'blue', r=16, h=44, base=14); [b.coil([(588 + 42 * i, 380), (594 + 39 * i, 570)], 4, 'deep', base=56, h=5) for i in range(4)]
        if a < .02: b.text('evidence', 985, 560, 36, 'ink', 'slab'); b.text('证据', 985, 602, 28, 'ink', 'zh', r=3); b.text('engine', 300, 560, 36, 'ink', 'slab'); b.text('发动机', 300, 602, 28, 'ink', 'zh', r=3)
        return b
    def ice(s, t, k):
        b = Board('night', k); x = np.linspace(-30, 1310, 60); b.poly(np.r_[np.c_[x, 330 + 16 * noise1(x, 2)], [[1310, 760], [-30, 760]]], 'cream', r=40, h=18); b.poly(np.r_[np.c_[x, 440 + 22 * noise1(x, 5)], [[1310, 760], [-30, 760]]], 'white', r=40, h=14, base=16)
        for i in range(2): b.coil([(810 + 26 * i, 512), (790 + 26 * i, 372)], 3.4, 'brown', h=12, base=28)      # a pair of skis marks the place
        R = np.random.default_rng(3)
        for i in range(46): q = (R.random() + t * (.05 + .05 * R.random())) % 1; b.oval((R.random() * 1400 - 40 * t) % 1340 - 30, q * 640, 3, 3, 'white', r=3, h=4, base=34, boil=0)
        return b
    if t < P: z = float(keys(t, (0, 1.0), (Z, 1.05), (s.c(2) - .3, 1.05), (s.c(2) + 1, 1.0))); return dict(board=board(s, t, coasts), view=(640, 340, z))
    if t < D: return dict(board=board(s, t, engine), view=drift(t - E, 640, 350, 1.04))
    if t < G: return dict(board=board(s, t, bin_), view=drift(t - D, 640, 360, 1.02))
    return dict(board=board(s, t, ice), view=drift(t - G, 660, 380, 1.1, .008), key=(250, -100, 330), dim=.8)

# ---- the Atlantic
def ridge(x, j):
    """The floor of the Atlantic from side to side: a broad chain of mountains with a crack along its top."""
    c = 640 + 46 * math.sin(j * .55) + 14 * j - 70; d = x - c; R = np.random.default_rng(j); r = sum(a * np.sin(x * f + R.random() * 6) for a, f in ((4, .06), (3, .13), (2.2, .27))); y = 78 * np.exp(-(d / 210) ** 2) + r * (1 + .9 * np.exp(-(d / 260) ** 2)) - 44 * np.exp(-(d / 15) ** 2); e = np.minimum(x - 90, 1190 - x); return y + 70 * np.exp(-(e / 55) ** 2), c
def tharp(s, t, T):
    def desk(s, t, k):
        b = Board('wood', k); N = 11; a = float(keys(t, (.4, 0), (s.c(2, 1) + .4, N))); x = np.linspace(90, 1190, 150); b.box(60, 40, 1160, 590, 'deep', r=6, h=6, a=1.); crack = ss(s.c(2, 1), s.c(2, 1) + 1.4, t); pins = s.c(4, 1) - .2
        for j in range(N):
            u = min(max(a - j, 0), 1)
            if u <= 0: break
            y, c = ridge(x, j); n = max(int(150 * u), 3); Y = 150 + 42 * j; q = np.c_[x, Y - y][:n]; b.coil(q, 6.2, ('sea', 'sky')[j % 2] if j % 2 else 'sea', h=15, base=6)
            if u < 1: b.coil([q[-1], q[-1] + (36, -62)], 6, 'yellow', h=16, base=24); b.coil([q[-1], q[-1] + (7, -12)], 5, 'ink', h=14, base=24)
            if crack * N > j and u >= 1: yc = Y - (78 - 44) + 4; b.oval(c, yc, 9, 13, 'red', r=8, h=10, base=20)
            z = (t - pins - j * .22) / .18
            if z > 0 and u >= 1: r = max(1 + .6 * (1 - z), 1); b.oval(c, Y - 40, 11 * r, 11 * r, 'yellow', r=11, h=20, base=26 + 30 * max(1 - z, 0))
        g = ss(s.c(3, 1), s.c(3, 1) + .5, t) * (1 - ss(s.c(4) - .3, s.c(4) + .1, t))
        if g > 0: b.box(806, 86, 330, 96, 'cream', e=30, r=16, h=20 * g, base=30); b.poly([(860, 176), (906, 176), (846, 222)], 'cream', r=8, h=18 * g, base=30); b.text('“girl talk”', 970, 150, 48, 'ink', 'hand', r=2, h=2, base=50)
        return b
    z = keys(t, (0, (420, 250, 1.75)), (s.c(1), (640, 330, 1.22)), (s.c(2) + 1, (640, 340, 1.02)), (s.c(2, 1), (640, 340, 1.05)), (s.c(2, 1) + 2, (660, 350, 1.7)), (s.c(3, 1) - .3, (660, 350, 1.72)), (s.c(3, 1) + .5, (760, 260, 1.4)), (s.c(4), (690, 340, 1.12)), (s.c(5), (690, 340, 1.2)), (s.dur, (690, 360, 2.0))); w = (t - s.c(5, 1)) * .8 if t > s.c(5, 1) else 0; return dict(board=board(s, t, desk), view=tuple(z), key=(180, -240, 480))
FLIPS = [0, .773, .990, 1.070, 1.180, 1.215, 1.775, 1.934, 2.116, 2.140, 2.595, 3.032, 3.116, 3.207, 3.330, 3.596, 4.187, 4.300, 4.493, 4.631, 4.799, 4.896, 4.997, 5.235, 6.033, 6.252, 6.436]      # when the field turned over, in millions of years
def stripes(s, t, T):
    def floor(s, t, k):
        b = Board('deep', k); now = float(keys(t, (0, .0), (s.c(1), .75), (s.c(2) - .2, 1.1), (s.e(2) - .5, 5.4), (s.dur, 6.2))); X = 92.; j = lambda y, q: 7 * np.sin(y * .021 + q * 2) + 3 * np.sin(y * .07 + q); y = np.linspace(46, 606, 40)
        for i in range(len(FLIPS) - 1):
            a0, a1 = FLIPS[i], FLIPS[i + 1]; d0, d1 = max(now - a1, 0), now - a0
            if d1 <= 0: continue
        born = lambda x: now - x / X      # the model time when a strip at distance x set
        ed = sorted({0., now * X} | {(now - (6.436 - f)) * X for f in FLIPS if 0 < now - (6.436 - f) < now}); 
        for lo, hi in zip(ed, ed[1:]):
            mid = 6.436 - born((lo + hi) / 2); n = bisect.bisect_right(FLIPS, mid) - 1; c = ('ochre', 'purple')[n % 2]
            for sd in (-1, 1): p = np.r_[np.c_[640 + sd * lo + j(y, 0), y], np.c_[640 + sd * hi + j(y, 0), y][::-1]]; b.poly(p, c, r=7, h=20 - min((lo + hi) / 2 * .012, 8), base=5)
        for sd in (-1, 1): p = np.r_[np.c_[640 + sd * now * X + j(y, 0), y], [[640 + sd * 800, 606], [640 + sd * 800, 46]]]; b.poly(p, 'grey', r=10, h=13, base=3)
        b.coil(np.c_[640 + j(y, 0), y], 9 + 2.5 * np.sin(y * .09 + t * 3), 'lava', h=18, base=12, r=8)
        u = ss(s.c(1) - .2, s.c(1) + .4, t)
        if u > 0:
            n = bisect.bisect_right(FLIPS, 6.436 - now) - 1; fl = [6.436 - f for f in FLIPS]; a = 0.
            for f in fl: a += math.pi * ss(f - .05, f + .05, now)
            a += math.pi * (sum(1 for f in fl if f < 0)); x, y0 = 1120, 128; b.oval(x, y0, 66 * u, 66 * u, 'cream', r=12, h=20, base=26); q = np.array([math.sin(a), -math.cos(a)]); e = np.array([-q[1], q[0]]); o = np.array([x, y0]); b.poly([o + q * 50 * u, o + e * 13 * u, o - e * 13 * u], 'red', r=6, h=10, base=45); b.poly([o - q * 50 * u, o + e * 13 * u, o - e * 13 * u], 'dark', r=6, h=10, base=45)
        v = ss(s.c(3) - .1, s.c(3) + .5, t) * (1 - ss(s.c(4) - .5, s.c(4), t))
        if v > 0: b.box(430, 238, 420, 170, 'dark', e=20, r=14, h=26 * v, base=26); [(b.oval(cx, 318, 54, 54, 'cream', r=8, h=8, base=50), [b.coil([(cx + 14 * math.cos(t * 2 + i * 2.09), 318 + 14 * math.sin(t * 2 + i * 2.09)), (cx + 36 * math.cos(t * 2 + i * 2.09), 318 + 36 * math.sin(t * 2 + i * 2.09))], 6, 'dark', base=56, h=5) for i in range(3)]) for cx in (530, 750)]; b.poly([(626, 300), (626, 340), (660, 320)], 'red', r=6, h=10, base=50)
        p = t - s.c(4)
        if p > -.2:
            for i, (nm, zh, st) in enumerate((('Morley', '莫利', 0), ('Vine & Matthews', '瓦因与马修斯', s.c(4, 1) - s.c(4)))):
                q = ss(st - .1, st + .5, p); x = lerp((-420, 1300)[i], (150, 730)[i], q); b.box(x, 200, 400, 210, 'paper', e=3, r=3, h=4, base=36, boil=.1, a=0.); b.text(nm, x + 200, 280, 44, 'ink', 'slab', flat=True); b.text(zh, x + 200, 324, 28, 'grey', 'zh', flat=True)
                tt = (s.w(4, 'turned') - s.c(4) + .15, s.c(4, 2) - s.c(4) + .35)[i]
                if p > tt: b.text(('RETURNED', 'PRINTED')[i], x + 200, 384, 40, ('red', 'green')[i], 'slab', r=2, h=3, base=39, rot=-.10)
        return b
    v = keys(t, (0, (640, 330, 2.3)), (s.c(1), (640, 330, 1.8)), (s.c(1) + 1.2, (700, 320, 1.12)), (s.dur, (640, 340, 1.0))); return dict(board=board(s, t, floor), view=tuple(v), key=(260, -200, 420))
def sink(s, t, T):
    G, Y = s.c(3, 2) - .15, s.c(4) - .3; F = s.c(5) - .2
    def cut(s, t, k):
        b = Board('sky', k); b.box(-40, 330, 1360, 300, 'lava', r=20, h=6); b.box(-40, 430, 1360, 400, 'rust', r=20, h=7); b.box(-40, 300, 1000, 90, 'sea', r=8, h=9); go = t * 24; dive = ss(s.c(1) - .6, s.c(2, 2) + 1.4, t); q = np.linspace(0, 1, 120); L = lerp(700, 1130, dive); d = q * L; bend = np.maximum(d - 640, 0); ang = np.minimum(bend / 210, 1.02); st = L / 119; x = 180 + np.cumsum(np.cos(ang)) * st; y = 356 - 22 * np.exp(-d / 120) + np.cumsum(np.sin(ang)) * st
        b.coil(np.c_[x, y + 9], 25, 'deep', h=26, r=14, base=6)
        for i in range(-1, 34):
            c = i * 52 + go % 104; j = np.searchsorted(d, c); c + 30 < L and c > 0 and b.coil(np.c_[x, y][j:min(j + 7, 119)] + (0, -4), 9, ('ochre', 'purple')[i % 2], h=9, base=27, r=6)
        lx = np.linspace(-40, 176, 20); b.poly(np.r_[np.c_[lx, 344 + 0 * lx], np.c_[lx, 386 + 0 * lx][::-1]], 'deep', r=14, h=26, base=6); hh = 10 * math.sin(t * 3); b.poly([(150, 380), (160, 336 + hh * .3), (178, 318), (196, 336 - hh * .3), (208, 380)], 'lava', r=12, h=26, base=12)
        xx = np.linspace(838, 1330, 50); top = 306 - 74 * np.exp(-((xx - 985) / 70) ** 2) + 5 * noise1(xx, 2); b.poly(np.r_[np.c_[xx, top], [[1330, 440], [980, 432], [880, 380]]], 'green', r=20, h=34, base=18); smoke = [(985 + 9 * math.sin(i + t), 222 - ((t * 26 + i * 24) % 96)) for i in range(4)]; [b.oval(a, c, 10 + (222 - c) * .16, 8 + (222 - c) * .12, 'cream', r=9, h=10, base=20) for a, c in smoke]; b.poly([(955, 262), (975, 226), (996, 226), (1016, 262)], 'brown', r=9, h=16, base=44); b.oval(985, 228, 12, 5, 'lava', r=4, h=5, base=56)
        if s.c(3) - .2 < t: u = ss(s.c(3) + .2, s.c(3) + 1., t); a = np.array([1000, 545.]); e = a + np.array([62, 106]) * u; b.coil([a, e], 10, 'yellow', h=14, base=34); u > .5 and b.poly([e + (17, 28), e + (-26, 6), e + (22, -20)], 'yellow', r=8, h=16, base=36)
        if t < s.c(0, 2) - .1: b.text('?', 520, 220, 120, 'cream', 'big', r=8, h=12)
        return b
    def cloth(s, t, k):
        u = t - G; b = Board('ochre', k); sl = 26 * max(u, 0) ** 1.9; b.box(180, 300, 640, 40, 'wood', r=8, h=34); b.box(230, 330, 40, 320, 'brown', r=8, h=26); b.box(730, 330, 40, 320, 'brown', r=8, h=26); L = 560; e = 836; xs = np.linspace(210 + sl, 210 + sl + L, 90); d = np.maximum(xs - e, 0); X = np.minimum(xs, e) + 16 * np.minimum(d / 20, 1) + 4 * np.sin(d * .06 + t * 6) * (d > 0); Yy = 290 + d; b.coil(np.c_[X, Yy], 12, 'red', h=22, r=9, base=24)
        for i in range(0, 88, 8): b.coil(np.c_[X, Yy][i:i + 4], 11, 'white', h=5, base=44, r=5)
        for i, xc in enumerate((330, 470, 590)):      # cups go with it
            x = xc + sl; dy = max(x - e, 0); x > e + 60 or b.box(x - 22, 236 + dy * 1.5, 44, 42, ('blue', 'cream', 'green')[i], r=9, h=26, base=20, rot=min(dy * .02, 1.5))
        return b
    def ages(s, t, k):
        b = Board('deep', k); u = ss(s.c(4) + .2, s.c(4, 1) + 1.6, t); v = ss(s.c(4, 2), s.c(4, 2) + 1.8, t); b.text('sea floor', 150, 196, 40, 'cream', 'slab', 'ls'); b.text('海底', 372, 194, 30, 'cream', 'zh', 'ls', r=3); b.box(150, 220, 46 * u + 6, 76, 'sky', r=12, h=26); u > .9 and b.text('under 200 million years', 222, 270, 32, 'sky', 'slab', 'ls', r=3, h=6); u > .9 and b.text('不到两亿年', 640, 269, 27, 'sky', 'zh', 'ls', r=3, h=5)
        if v > 0: b.text('land', 150, 396, 40, 'cream', 'slab', 'ls'); b.text('陆地', 262, 394, 30, 'cream', 'zh', 'ls', r=3); b.box(150, 420, 980 * v + 6, 76, 'ochre', r=12, h=30); v > .95 and b.text('4 billion years', 520, 470, 38, 'brown', 'slab', base=30, h=6); v > .95 and b.text('四十亿年', 800, 469, 32, 'brown', 'zh', base=30, h=5, r=3)
        return b
    def milk(s, t, k):
        b = Board('wood', k); u = ss(s.c(5, 1), s.dur - .8, t); b.oval(640, 340, 430, 262, 'blue', r=24, h=30); b.oval(640, 340, 384, 222, 'white', r=10, h=6, base=16); g = lerp(120, 4, u); R = np.random.default_rng(5); a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
        for sd, c in ((-1, 'cream'), (1, 'skin')): b.poly(np.c_[640 + sd * (g + 118) + (124 - 10 * u) * np.cos(a) + 11 * np.sin(a * 5 + sd), 340 + 116 * np.sin(a) + 9 * np.sin(a * 7)], c, r=16, h=15, base=17)
        for i in range(int(7 * u)): y = np.linspace(262 + 6 * i, 420 - 6 * i, 14); b.coil(np.c_[640 + (i - 3) * 13 + 4 * np.sin(y * .06 + i), y], 5.5, ('cream', 'skin')[i % 2], h=14, base=30)
        return b
    if t < G: return dict(board=board(s, t, cut), view=tuple(keys(t, (0, (560, 330, 1.0)), (s.c(1), (600, 330, 1.05)), (s.c(2, 1), (840, 380, 1.35)), (s.c(3), (820, 400, 1.2)), (G, (760, 380, 1.12)))))
    if t < Y: return dict(board=board(s, t, cloth), view=drift(t - G, 620, 390, 1.1))
    if t < F: return dict(board=board(s, t, ages), view=drift(t - Y, 640, 340, 1.0))
    return dict(board=board(s, t, milk), view=drift(t - F, 640, 360, 1.05))

# ---- the accident
def india(s, t, T):
    A, B_ = s.c(3) - .3, s.c(6) - .35
    if t < A: a = float(keys(t, (0, 128), (s.c(1, 1), 122), (s.c(2) - .1, 62), (A, 52))); return globe(a, lerp(74, 78, t / A), float(keys(t, (0, 3.4), (s.c(1), 3.0), (A, 2.75))), float(keys(t, (0, -1.3), (s.c(1, 1), -1.3), (s.c(2), -.1), (A, .35))), india=ss(.3, 1.6, t), tilt=.05)
    def meet(s, t, k):
        p = float(keys(t, (A, .10), (s.c(4) - .3, .48), (s.c(4) + 1.3, 1.0), (s.c(5) - .1, 1.03), (s.e(5) + 2.3, 2.)))
        b = Board('sky', k); clouds(b, t, ((190, 170, 1.0, 5), (1010, 150, 1.25, 4), (560, 110, .8, 5))); section(b, p); return b
    def top(s, t, k): b = Board('sky', k); clouds(b, t, ((250, 420, 1.5, 3), (1020, 330, 1.2, 4))); summit(b, t); clouds(b, t, ((560, 640, 1.8, 2.6), (840, 660, 1.6, 3)), 30); return b
    if t < B_: return dict(board=board(s, t, meet), view=tuple(keys(t, (A, (330, 380, 1.7)), (s.c(3, 1), (260, 392, 2.5)), (s.c(4) - .5, (330, 392, 2.4)), (s.c(4) + .8, (640, 370, 1.35)), (s.c(5, 1), (640, 340, 1.12)), (B_, (640, 300, 1.25)))))
    return dict(board=board(s, t, top), view=tuple(keys(t, (B_, (690, 290, 2.0)), (s.dur, (690, 285, 2.25)))), key=(260, -200, 460))
def still(s, t, T):
    A, B_ = s.c(0, 1) - .2, s.c(1) - .3
    def f(s, t, k): return form(Board('wood', k), t, 1, 1.)
    def nail(s, t, k):
        b = Board('sky', k); g = 22 + 52 * ss(A + .8, B_, t); a = np.linspace(-np.pi / 2, np.pi / 2, 16); y0 = 330; b.poly(np.r_[[[120, y0 - 92]], np.c_[560 + 92 * np.cos(a), y0 + 92 * np.sin(a)], [[120, y0 + 92]]], 'skin', r=70, h=58); b.poly(np.r_[[[486, y0 - 56]], np.c_[560 + g + 56 * np.cos(a), y0 + 56 * np.sin(a)], [[486, y0 + 56]]], 'pink', r=20, h=9, base=52); b.poly(np.r_[np.c_[590 + 40 * np.cos(a), y0 + 56 * np.sin(a)], np.c_[560 + g + 56 * np.cos(a), y0 + 56 * np.sin(a)][::-1]], 'white', r=9, h=9, base=54)
        for i in range(2): x = 330 + 22 * i; b.coil(np.c_[x + 5 * np.sin(np.linspace(0, 3, 10)), np.linspace(y0 - 44, y0 + 44, 10)], 3, 'rust', h=3, base=56)
        q = ss(A + .6, B_, t); b.poly([(1300, 210), (900 - 40 * q, 210), (850 - 48 * q, 330), (900 - 40 * q, 450), (1300, 450)], 'india', r=30, h=44); b.text('India', 1070, 326, 52, 'cream', 'slab', base=42); b.text('印度', 1070, 380, 36, 'cream', 'zh', base=42, r=3)
        b.box(470, 520, 420, 44, 'yellow', r=6, h=16); [b.coil([(490 + i * 19, 526), (490 + i * 19, 546 if i % 5 else 556)], 1.5, 'ink', h=3, base=16, boil=0) for i in range(21)]; b.text('4–5 cm a year', 950, 556, 34, 'ink', 'slab', 'ls', r=3, h=6); return b
    def river(s, t, k):
        b = Board('sky', k); section(b, 2., sea=False); u = t - s.c(1, 1); n = int(max(u, 0) * 12)
        for sd in (-1, 1): x = np.linspace(0, 1, 40); px = 650 + sd * (26 + 330 * x); py = 385 - 200 * np.exp(-((px - 655) / 128) ** 2) + 5; m = int(40 * ss(0, 1.6, u)); m > 3 and b.coil(np.c_[px, py + 5 * np.sin(x * 26)][:m], np.linspace(3, 9, 40)[:m], 'sky', h=9, base=44); [b.oval(*(np.array([650 + sd * (26 + 330 * z), 385 - 200 * math.exp(-((26 + 330 * z) * sd - 5) ** 2 / 128 ** 2) - 2])), 5, 5, 'grey', r=5, h=9, base=50) for z in ((t * .28 + i / 5) % 1 for i in range(5)) if u > 1]
        q = ss(B_ + .1, B_ + .8, t) * (1 - ss(s.c(1, 1) - .3, s.c(1, 1), t)); q > 0 and (b.coil([(655, 128), (655, 128 - 56 * q)], 9, 'yellow', h=16, base=20), b.poly([(655, 38), (626, 80), (684, 80)], 'yellow', r=9, h=18, base=20)); return b
    if t < A: return dict(board=board(s, t, f), view=drift(t, 520, 380, 1.62, .012), key=(100, -300, 700))
    if t < B_: return dict(board=board(s, t, nail), view=drift(t - A, 640, 365, 1.0))
    return dict(board=board(s, t, river), view=drift(t - B_, 650, 320, 1.15))
def quake(s, t, T):
    hit = s.c(0, 1) + 2.35
    def land(s, t, k):
        b = Board('night', k); z = t > hit; sh = 26 if z else 0; b.box(-40, 330 - sh * .2, 690, 420, 'dark', r=22, h=30); b.box(634, 330 + sh, 700, 420, 'dark', r=22, h=30 - sh * .3); y = np.linspace(322, 640, 26); b.coil(np.c_[640 + 9 * np.sin(y * .05) + 5 * np.sin(y * .13), y], 2.2 + 3.2 * z, 'black', h=2, base=16)
        lamps = min(max((t - s.c(1)) / 3.2, 0), 1); H_ = [(110, 44), (190, 60), (262, 40), (350, 66), (430, 48), (520, 56), (742, 50), (820, 64), (905, 42), (985, 58), (1070, 46), (1150, 60)]
        for i, (x, w) in enumerate(H_): yb = 334 + (sh if x > 640 else -sh * .2); hh = w * .9; b.box(x - w / 2, yb - hh, w, hh, 'grey', e=3, r=6, h=22, base=8); b.poly([(x - w * .64, yb - hh + 3), (x, yb - hh - w * .5), (x + w * .64, yb - hh + 3)], 'brown', r=6, h=24, base=8); on = (not z) or lamps * 12 > (i * 5) % 12; b.box(x - 7, yb - hh * .62, 14, 16, 'yellow' if on else 'black', e=2, r=3, h=3, base=29, a=.85 if on else 1., boil=0)
        return b
    k = math.exp(-max(t - hit, 0) * 1.5) * (t > hit); return dict(board=board(s, t, land), view=(640 + 11 * k * math.sin(t * 47), 330 + 8 * k * math.sin(t * 61), 1.06 + .004 * t), key=(240, 20, 300), dim=.55, glow=1.5)
def edges(s, t, T):
    A, B_ = s.c(2) - .2, s.c(3) - .3
    if t < A: return globe(0, float(keys(t, (0, 150), (A, 60))), float(keys(t, (0, 3.6), (A, 3.3))), .3, pins=float(keys(t, (.2, 0), (s.c(1) + .5, 1))))
    if t < B_: return globe(0, float(keys(t, (A, -28), (A + 1.6, -20), (s.c(2, 1) - .2, -18), (s.c(2, 1) + 1.2, 140), (s.c(2, 1) + 2.0, 140), (B_ - .3, 285))), 2.3, 0, pins=1., tilt=float(keys(t, (A, -.0), (A + 1, .0))), look=(0, float(keys(t, (s.c(2, 1) - .2, .72), (s.c(2, 1) + 1.2, .45), (s.c(2, 1) + 2, .45), (B_, -.35))), 0))
    def slide(s, t, k):
        b = Board('sea', k); u = max(t - s.c(3, 1), 0) * 20; e = lambda y: 660 - (y - 330) * .62; y = np.linspace(-60, 760, 40); dx, dy = -.527 * 0 + .53, -.85
        b.poly(np.r_[np.c_[e(y) + 4, y], [[1400, 760], [1400, -60]]], 'ochre', r=16, h=26); b.poly(np.r_[np.c_[e(y) - 4, y], [[lerp(260, 0, 0), 760], [150, 420], [260, 160], [420, -60]]], 'land', r=16, h=30); [b.coil([(e(q) - 60, q + 30), (e(q) - 60 + .53 * 40, q + 30 - .85 * 40)], 4, 'cream', base=30, h=6) for q in ((90 + 130 * i - u * .85) % 780 - 40 for i in range(6))]
        lx, ly = 432 + .53 * u, 480 - .85 * u; tower = lambda x, y, c: [b.box(x + dx_ - 11, y - h_, 22, h_, c, e=3, r=5, h=22, base=28) for dx_, h_ in ((-26, 42), (0, 66), (26, 50))]; tower(lx, ly, 'red'); b.text('Los Angeles', lx, ly + 36, 32, 'ink', 'slab', base=28, r=3, h=6); b.text('洛杉矶', lx, ly + 68, 25, 'ink', 'zh', base=28, r=3, h=5)
        tower(930, 170, 'blue'); b.text('San Francisco', 930, 206, 32, 'ink', 'slab', base=25, r=3, h=6); b.text('旧金山', 930, 238, 25, 'ink', 'zh', base=25, r=3, h=5)
        q = (t - s.c(3, 2)) / .15
        if q > 0: x, y0 = lx - 150, ly - 40; b.coil([(x, y0 + 90), (x, y0 - 10)], 5, 'brown', h=14, base=28); b.box(x - 74, y0 - 74, 148, 72, 'white', e=4, r=4, h=8, base=40); b.text('FOR SALE', x, y0 - 34, 27, 'red', 'slab', base=46, r=2, h=3); b.text('出售', x, y0 - 10, 20, 'red', 'zh', base=46, r=2, h=3)
        return b
    return dict(board=board(s, t, slide), view=drift(t - B_, 640, 340, 1.04))
def future(s, t, T):
    A, B_, D = s.c(1) - .2, s.c(1, 1) - .2, s.c(2) - .2; tag = [('A GUESS', '只是猜测')]
    if t < A: return globe(0, -60 + 5 * t, 3.5, .3, tag=tag * (t > s.c(0, 1)))
    if t < B_: return globe(ss(A, B_ + .2, t) * 39.9, float(keys(t, (A, -40), (B_, -170))), 3.4, .55, map='future0', step=1, tag=tag)
    if t < D: return globe(ss(B_ + .3, D - .2, t) * 39.9, float(keys(t, (B_, -45), (D, 10))), 3.4, .35, map='future1', step=1, tag=tag)
    if t < s.c(2, 1) - .1: return globe(39.9, 10 + 5 * (t - D), 3.4, .35, map='future1', step=1, tag=tag)
    return globe(200, 4 + 4 * (t - s.c(2, 1)), 3.4, .1, tag=[('200 million years ago', '两亿年前')])
def fault(s, t, T):
    A = s.c(2) - .35
    def f(s, t, k): return form(Board('wood', k), t, 1, 1., ss(s.c(1), s.c(1, 1) + .9, t) if t < s.c(1, 1) + .9 else 1.)
    def top(s, t, k): b = Board('sky', k); clouds(b, t, ((250, 420, 1.5, 3), (1020, 330, 1.2, 4), (930, 560, 1.7, 3), (330, 610, 1.6, 2.4))); summit(b, t); clouds(b, t, ((560, 640, 1.8, 2.6), (840, 660, 1.6, 3)), 30); return b
    if t < A: return dict(board=board(s, t, f), view=drift(t, 560, 500, 1.5, .01), key=(100, -300, 700))
    return dict(board=board(s, t, top), view=tuple(keys(t, (A, (640, 372, 1.05)), (s.dur, (692, 280, 3.6)))), key=(260, -200, 460))
def credit(s, t, T): return globe(0, 40 + 7 * t, 3.9, .3, look=(0, -.12, 0))
SCENES = {f.__name__: f for f in (hook, title, claim, fit, wegener, tharp, stripes, sink, india, still, quake, edges, future, fault, credit)}

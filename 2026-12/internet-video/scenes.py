"""One function for each shot. It returns what to paint, where the camera stands in the world, and how close it is."""
from world import *
SH = {s.id: s for s in timeline()['S']}
hop = lambda u, h=40: h * math.sin(math.pi * min(max(u, 0), 1))
def flat_(b, a, z, t):
    """The block of flats, cut open: the brother's room on the left, the kitchen on the right, a wall between them."""
    for o in wrap(a, z, -100, 1900):
        b.c.save(); b.c.translate(o, 0); b.box(40, 40, 1660, 700, 'cream', 4); b.box(20, 14, 1700, 40, 'brick', 4); b.box(100, 230, 760, 420, 'teal', 0, .35); b.box(900, 230, 760, 420, 'pink', 0, .45); b.box(40, 650, 1660, 34, 'brown', 0); b.box(862, 54, 36, 600, 'brick', 0); [b.box(x, 90, 110, 96, 'navy', 5) for x in (180, 420, 660, 960, 1200, 1440)]; [b.line([(x, 90), (x, 186)], 'cream', 6) for x in (235, 475, 715, 1015, 1255, 1495)]; b.box(40, 206, 1660, 22, 'brown', 0)
        b.box(140, 560, 330, 90, 'plum', 20); b.box(140, 480, 60, 130, 'plum', 20); b.box(560, 430, 230, 14, 'brown', 3); [b.box(572 + 24 * i, 430 - 60 - 9 * (i % 3), 18, 60 + 9 * (i % 3), ('red', 'yellow', 'blue', 'green')[i % 4], 2) for i in range(8)]; b.box(620, 270, 120, 90, 'white', 3); b.oval(680, 318, 28, 24, 'orange')      # his room
        b.box(1390, 470, 230, 180, 'white', 5); b.box(1380, 458, 250, 16, 'brown', 3); b.oval(1450, 452, 34, 10, 'dark'); b.box(1424, 412, 52, 38, 'red', 8); b.box(1560, 250, 18, 90, 'dark', 3); b.oval(1569, 350, 44, 20, 'yellow'); b.box(940, 380, 210, 14, 'brown', 3); router(b, 1040, 380, t, .62, (.4, .5), 0, 'blue'); b.line([(1100, 372), (1180, 420), (1700, 610), (1760, 690)], 'ink', 7, 1, True); b.c.restore()
def town(b, a, z, t):
    for o in wrap(a, z, 1700, 6600):
        b.c.save(); b.c.translate(o, 0); [house(b, x, w, h, c, r, x) for x, w, h, c, r in ((1960, 230, 330, 'ochre', 'dark'), (2240, 180, 210, 'white', 'brick'), (2470, 260, 380, 'pink', 'dark'), (2790, 200, 230, 'mint', 'plum'), (3290, 240, 300, 'cream', 'dark'), (3580, 190, 200, 'orange', 'brown'), (3840, 280, 420, 'grey', 'dark'), (4190, 210, 240, 'yellow', 'brick'), (5250, 330, 250, 'white', 'teal'), (5680, 170, 180, 'pink', 'plum'))]; [(b.line([(x, G), (x, G - 90)], 'brown', 15), b.oval(x, G - 130, 52, 62, 'green'), b.oval(x + 20, G - 146, 30, 34, 'olive')) for x in (2200, 3090, 3540, 4150, 5120, 5950, 6120)]; x = 2100 + (t * 70) % 3600; b.box(x, G - 62, 150, 46, 'red', 14); b.box(x + 30, G - 96, 84, 42, 'red', 14); b.box(x + 42, G - 88, 60, 28, 'mint', 6); [b.oval(x + d, G - 12, 17, 17, 'ink') for d in (34, 116)]; b.c.restore()
def sea(b, a, z, t):
    x0, x1 = max(6860, a - 40), min(13190, z + 40)
    if x1 <= x0: return
    X = np.arange(x0, x1 + 39, 40); b.poly([(X[0], 492), *((x, 490 + 6 * math.sin(x * .02 + t * 1.4)) for x in X), (X[-1], 1200), (X[0], 1200)], 'sea'); b.poly([(X[0], 668), *((x, 672 + 14 * math.sin(x * .006 + t * .3)) for x in X), (X[-1], 1200), (X[0], 1200)], 'deep', .75); b.poly([(X[0], 1200), *((x, sea_floor(x) + 26) for x in X), (X[-1], 1200)], 'sand'); b.poly([(X[0], 1200), *((x, sea_floor(x) + 74 + 9 * math.sin(x * .02)) for x in X), (X[-1], 1200)], 'soil')
    for i in range(int(x0 // 260), int(x1 // 260) + 1):
        q = r_(i, 21); x = i * 260 + 180 * q.random(); f = sea_floor(x) + 26
        if 7600 < x < 12500: [b.line([(x + 16 * j, f), (x + 16 * j + 14 * math.sin(t * 1.3 + j + i), f - 46 - 30 * q.random()), (x + 16 * j + 22 * math.sin(t * 1.3 + j + i), f - 96 - 40 * q.random())], ('green', 'olive', 'brick')[i % 3], 9, 1, True) for j in range(3)]
    for i, (x, y, k, c, v) in enumerate(((8100, 560, .8, 'orange', 26), (8700, 700, .55, 'yellow', -34), (9300, 620, 1.1, 'pink', 18), (9900, 760, .7, 'orange', -22), (10600, 580, .6, 'mint', 40), (11400, 690, .95, 'red', -26), (12100, 610, .7, 'yellow', 30))): fish(b, x + 200 * math.sin(t * v * .004 + i), y + 12 * math.sin(t + i), t, k, c, math.cos(t * v * .004 + i) * v < 0)
    b.poly([(8960, 418), (9370, 418), (9320, 496), (9010, 496)], 'red'); b.box(9060, 350, 90, 70, 'white', 5); b.line([(9240, 418), (9240, 310)], 'dark', 9)
def country(b, a, z, t):
    """The way home: hills, a village, sheep and a windmill."""
    for o in wrap(a, z, 16400, 23900):
        b.c.save(); b.c.translate(o, 0)
        for i, x in enumerate(range(16700, 23700, 760)):
            if not a - 900 < x + o < z + 900 or 18600 < x < 21000: continue
            q = r_(i, 31); b.poly([(x - 560, G + 6), (x - 260, G - 120 - 90 * q.random()), (x, G - 190 - 90 * q.random()), (x + 280, G - 110), (x + 600, G + 6)], ('mint', 'olive', 'green')[i % 3], .8, True)
        [(b.line([(x, G), (x, G - 60)], 'brown', 12), b.poly([(x - 44, G - 46), (x, G - 178), (x + 44, G - 46)], 'green'), b.poly([(x - 34, G - 100), (x, G - 208), (x + 34, G - 100)], 'teal')) for x in (16620, 16740, 17780, 18010, 18420, 21080, 21180, 22560, 23260)]; [house(b, x, w, h, c, r, x) for x, w, h, c, r in ((17380, 170, 150, 'white', 'brick'), (22270, 180, 160, 'cream', 'teal'), (23000, 160, 150, 'pink', 'brown'))]
        for i, x in enumerate((17640, 17710, 18230, 21330, 21420, 22900)): y = G - 34 - 5 * abs(math.sin(t * 2 + i)); [b.line([(x + d, y + 14), (x + d, G)], 'ink', 6) for d in (-15, 15)]; b.oval(x, y, 34, 23, 'white'); b.oval(x + 34, y - 9, 14, 12, 'ink')
        x = 21680; b.poly([(x - 46, G + 4), (x - 28, G - 210), (x + 28, G - 210), (x + 46, G + 4)], 'white'); b.poly([(x - 34, G - 206), (x, G - 252), (x + 34, G - 206)], 'red'); [b.line([(x, G - 196), (x + 140 * math.cos(u), G - 196 + 140 * math.sin(u))], 'brown', 13) for u in (t * .7 + j * math.pi / 2 for j in range(4))]; b.c.restore()
def base(b, a, z, t):
    ground(b, a, z); [land(b, a, z, x0 + o, x1 + o, c) for o in (-P, 0, P) for x0, x1, c in ((-50, 6900, 'green'), (13150, P + 50, 'olive'))]; sea(b, a, z, t); town(b, a, z, t); country(b, a, z, t); pipe(b, a, z, 1700, 6900); pipe(b, a, z, 13150, 23800); flat_(b, a, z, t)
    if z > 7000 and a < 13200: X = np.arange(max(6900, a - 60), min(13150, z + 60) + 29, 30); len(X) > 1 and (b.line([(x, sea_floor(x) + 14) for x in X], 'ink', 30), b.line([(x, sea_floor(x) + 11) for x in X], 'dark', 20), b.line([(x, sea_floor(x) + 6) for x in X], 'grey', 4, .8))
def runners(b, xs, t, k=1., **kw): [packet(b, n, x, cable(x) - 6 + dy, t, k, **kw) for n, x, dy in xs]
def bubble(b, x, y, en, zh, z=34, c='white', tail=1):
    L = max(skia.Font(tface(*FT['en']), z).measureText(en), skia.Font(tface(*FT['zh']), z * .85).measureText(zh)) + 60; b.box(x - L / 2, y - z * 2.9, L, z * 2.9, c, 24); b.poly([(x + tail * 30 - 20, y - 6), (x + tail * 30 + 20, y - 6), (x + tail * 52, y + 34)], c); b.both(en, zh, x, y - z * 1.55, z)
def hook(s, t):
    c = s.c; u = ss(.4, 1.0, t); sad = t > c(1) - .1; px = lerp(500, 700, u); py = 470 - hop((t - .4) / .6, 160)
    def f(b, a, z): base(b, a, z, t); person(b, 420, 650, t, 'bro', 1., (.6, .1) if t > .5 else (.3, .4), sit=False); t > .4 and packet(b, 2, px, py + 130, t, 1.5 * u + .1, .0 if t > 1.2 else 1., (.0, .1) if not sad else (.3, .8), sad=float(sad)); .6 < t < c(1) - .2 and bubble(b, 700, 420, 'It only wanted to get next door!', '它只是想去隔壁！', 36); c(2) - .1 < t and bubble(b, 700, 440, 'I run fast. Sorry.', '我跑得快，抱歉。', 34)
    return f, 560, keys(t, (0, 1.35), (2.4, 1.35), (c(1) + 1, 1.15)), (900, 560)
TT = 'PUNCHLINE FIRST'
def title(s, t):
    r = r_(4, 1); perm = r.permutation(len(TT)); L = [i for i, ch in enumerate(TT) if ch != ' ']
    def f(b, a, z):
        base(b, a, z, t); b.box(2420, 60, 1360, 300, 'white', 10); b.box(2440, 80, 1320, 260, 'navy', 6); [b.line([(x, 360), (x, G)], 'brown', 18) for x in (2560, 3640)]
        for j, i in enumerate(L): X = lambda q: 2520 + 82 * q; u = ss(1.3 + .13 * (j % 5), 2.5 + .13 * (j % 5), t); q0 = int(perm[i]); show = ss(.2 + .07 * j, .5 + .07 * j, t); show > 0 and b.text(TT[i], lerp(X(q0), X(i), u), 205 - hop(u, 70 * (1 if j % 2 else -.7)) - 300 * (1 - show), 92, ('yellow', 'pink', 'mint', 'orange')[i % 4], rot=.08 * math.sin(t * 6 + i) * (1 - u))
        b.text('包袱先到', 3100, 305, 82, 'cream', 'zh', a=ss(2.9, 3.5, t)); runners(b, [(n, 2500 + 190 * i + 130 * t, 0) for i, n in enumerate((3, 1, 4, 2))], t, .9)
    return f, 3100, 1.0, (960, 540)
def send(s, t):
    c = s.c; cut, env, go = c(1) - .1, c(1, 1) - .1, c(2, 1) - .3; q = ['Why did the parcel', 'It only wanted', '(laugh here)', 'cross the ocean?']; zh = ['包裹为什么', '它只是想', '（此处笑）', '横渡大洋？']
    def f(b, a, z):
        base(b, a, z, t); person(b, 1240, 650, t, 'mia', 1., (.5, .3)); t < cut and t > c(0, 1) - .2 and (b.box(1330, 300, 420, 120, 'white', 20), b.poly([(1350, 416), (1390, 416), (1326, 460)], 'white'), b.text('A joke!  一个笑话！', 1540, 372, 40, 'ink', 'zh'))
        if t > cut:
            for i, n in enumerate((1, 4, 2, 3)):
                e = ss(env + .12 * i, env + .5 + .12 * i, t); g = ss(go + .28 * i, go + 1.3 + .28 * i, t); x0, y0 = 1420 + 150 * i * (1 + .15 * ss(cut, cut + .5, t)), 330; x, y = lerp(x0 - 60, 1050, g), lerp(y0 + 16 * math.sin(t * 3 + i), 330, g) - hop(g, 90)
                if e < .5: b.box(x - 74, y - 34, 146, 74, 'white', 5); j = (1, 4, 2, 3).index(n); d = (0, 3, 1, 2)[j]; b.text(q[d], x, y - 2, 16); b.text(zh[d], x, y + 24, 21, 'brick', 'zh')
                elif g < 1: packet(b, n, x, y, t, lerp(1.15, .3, ss(.5, 1, g)), g > 0, (.3, .2), legs=True); e > .9 and g == 0 and t > c(1, 2) - .2 and b.text('to: 203.0.113.7   from: 198.51.100.4', x0 - 60, y + 96, 13, 'dark') if False else None
            t > c(1, 2) - .2 and t < go and (b.box(1300, 158, 640, 96, 'white', 16), b.both('to · from · number', '收信地址 · 寄信地址 · 编号', 1620, 200, 38, 'ink'))
    return f, keys(t, (0, 1240), (cut, 1240), (env, 1500)), keys(t, (0, 1.3), (cut, 1.3), (env, 1.25)), (960, 520)
def name(s, t):
    c = s.c; ask, ans, thx = c(1) - .2, c(1, 1) + .3, c(2, 1) - .1
    def f(b, a, z):
        base(b, a, z, t); b.box(2360, 560, 560, 270, 'cream', 14); b.box(2360, 540, 560, 40, 'red', 8); b.text('NAMES TO NUMBERS  名字换号码', 2640, 572, 28, 'white', 'zh'); [b.box(2700 + 52 * (i % 4), 600 + 50 * (i // 4), 46, 44, 'ochre', 3) or b.oval(2723 + 52 * (i % 4), 622 + 50 * (i // 4), 5, 5, 'ink') for i in range(16)]; router(b, 2580, 800, t, 1.05, (-.6, .4) if t < ans else (-.7, .2), .9 * ss(ask + .4, ask + 1, t) * (1 - ss(ans, ans + .4, t)), 'plum'); x = lerp(1900, 2330, ss(.2, 1.8, t)) if t < thx else lerp(2330, 3500, ss(thx, thx + 3.2, t)); packet(b, 1, x, 790, t, 1.1, float(x not in (2330,)), (.7, .1))
        c(0, 1) - .1 < t < ans and bubble(b, 2230, 700, 'chat.example?', '聊天服务在哪儿？', 32, tail=1); ans < t < thx + .6 and bubble(b, 2560, 540, '203.0.113.7', '给你号码', 36, 'lamp', tail=0)
    return f, 2480, 1.15, (960, 620)
RT = [(2320, 'blue'), (3080, 'teal'), (3860, 'plum'), (4640, 'olive')]
def street(s, t):
    c = s.c; X = keys(t, (0, 1500), (c(0, 1), 2250), (c(1), 2900), (c(2) - .2, 3300), (c(2, 1), 3760), (s.dur, 4500))
    def f(b, a, z):
        base(b, a, z, t); [(b.box(x - 120, 536, 240, 110, 'cream', 12), router(b, x, 640, t, .95, (.5 * (1 if X > x else -1), .3), ss(x - 200, x + 40, X) * (1 - ss(x + 300, x + 500, X)), col, ('Not here. Try her.', '不是这儿，问问她。') if abs(X - x + 40) < 250 and t > c(1) else None)) for x, col in RT]; runners(b, [(n, X - 60 - 130 * i, 0) for i, n in enumerate((1, 4, 2, 3))], t, 1.0)
        if t < c(1): [b.box(1780 + 40 * i, 480 + 30 * i, 60, 14, 'grey', 2) for i in range(6)]
    return f, X + 80, 1.12, (960, 600)
def forms(s, t):
    c = s.c; g = [c(0, 1) + .2, c(0, 2) - .1, c(0, 2) + 1.9]; X = keys(t, (0, 4500), (g[0], 4760), (g[1], 5140), (g[2], 5560), (c(1), 5900), (s.dur, 6250))
    def f(b, a, z):
        base(b, a, z, t); 
        for x, en, zh, col in ((4760, 'radio wave', '无线电波', 'pink'), (5160, 'electricity', '电', 'yellow'), (5580, 'light', '光', 'lamp')): b.box(x - 26, 560, 24, 230, col, 6); b.box(x + 190, 560, 24, 230, col, 6); b.box(x - 26, 530, 240, 44, col, 8); b.text(f'{en}  {zh}', x + 94, 563, 27, 'ink', 'zh')
        for i, n in enumerate((1, 4, 2, 3)):
            x = X - 40 - 150 * i; y = cable(x) - 6; k = np.linspace(-1, 1, 30)
            if 4740 < x < 4960: b.line([(x + 95 * q, y + 34 * math.sin(q * 14 - t * 22)) for q in k], PC[n], 11, 1, True); eyes(b, x, y - 40, .9, (.8, 0))
            elif 5140 < x < 5370: b.line([(x + 95 * q, y + 30 * (-1) ** j) for j, q in enumerate(k[::3])], PC[n], 10); eyes(b, x, y - 46, .9, (.8, 0))
            elif x > 5560: b.line([(x - 120, y), (x + 70, y)], 'white', 24, .9); b.line([(x - 200, y), (x + 60, y)], PC[n], 11); eyes(b, x + 34, y - 30, .9, (.8, 0))
            else: packet(b, n, x, y, t)
        t > c(1) and bubble(b, X - 60, 470, 'Why did the parcel… no?', '包裹为什么……不好笑？', 32)
    return f, X, 1.15, (960, 620)
def sea_(s, t):
    c = s.c; sat, cab, fsh = c(1) - .2, c(2) - .2, c(3) - .3; X = keys(t, (0, 6100), (c(0, 2), 7300), (sat, 8300), (cab, 9500), (fsh, 10700), (s.dur, 11300))
    def f(b, a, z):
        base(b, a, z, t); [(b.line([(X - 300 - 170 * i, cable(X - 220 - 170 * i) + 4), (X - 160 - 170 * i, cable(X - 220 - 170 * i) + 4)], 'white', 12, .9), packet(b, n, X - 180 - 170 * i, cable(X - 220 - 170 * i) - 24, t, .95, .6)) for i, n in enumerate((1, 4, 2, 3))]
        if t < c(1): k = ss(c(0, 2) - .1, c(0, 2) + .4, t); k and (b.box(6777, 190, 26, 290, 'brown', 4), b.box(6620, 200, 340, 62, 'white', 8), b.text('down the road  附近', 6790, 242, 30, 'ink', 'zh'), b.box(6620, 280, 340, 62, 'lamp', 8), b.text('9,000 km  大洋对岸', 6790, 322, 30, 'ink', 'zh'))
        if sat < t < cab: k = ss(sat, sat + .5, t); x = X + 260; y = 170; b.box(x - 38, y - 30, 76, 60, 'grey', 6); [b.box(x + sd * 100 - 52, y - 22, 104, 44, 'blue', 3) for sd in (-1, 1)]; eyes(b, x, y - 4, .8, (0, .8)); t > sat + .8 and [b.line([(x - 170 * sg, y - 90), (x + 170 * sg, y + 90)], 'red', 17) for sg in (-1, 1)]
        if cab < t < fsh:
            k = ss(cab, cab + .6, t); x, y = X + 330, 480; b.oval(x, y, 250 * k, 250 * k, 'cream'); b.oval(x, y, 226 * k, 226 * k, 'dark'); b.oval(x, y, 180 * k, 180 * k, 'grey'); [b.oval(x + 138 * k * math.cos(u), y + 138 * k * math.sin(u), 21 * k, 21 * k, 'stone') for u in np.linspace(0, 6.283, 15)[:-1]]; b.oval(x, y, 96 * k, 96 * k, 'ochre'); b.oval(x, y, 72 * k, 72 * k, 'white'); L = c(2, 2) - .1 if len(s.lines[2]['caps']) > 2 else c(2, 1) + 1.6; [b.oval(x + 38 * k * math.cos(u), y + 38 * k * math.sin(u), 11 * k, 11 * k, 'lamp' if t > L and int(t * 6 + j) % 2 else 'blue') for j, u in enumerate(np.linspace(0, 6.283, 7)[:-1])]
        if t > fsh: fish(b, X + 250, 560, t * .4, 3.1, 'orange', True, (0, 0), 1.)
    return f, X, 1.0, (960, 540)
def racks(b, a, z, t, x0=14000):
    b.box(x0 - 60, 120, 2500, 360, 'grey', 6); b.box(x0 - 90, 96, 2560, 34, 'dark', 4); b.box(x0 - 30, 160, 2440, 312, 'navy', 0)
    for i in range(26):
        x = x0 + i * 94
        if a - 100 < x < z + 100: b.box(x, 190, 74, 282, 'dark', 5); [(b.box(x + 8, 202 + 26 * j, 58, 17, 'ink', 2), b.oval(x + 18, 210 + 26 * j, 4, 4, 'mint' if (int(t * 6) + i * 3 + j * 7) % 5 else 'red'), b.oval(x + 32, 210 + 26 * j, 4, 4, 'lamp' if (int(t * 4) + i * 5 + j * 3) % 3 else 'dark')) for j in range(10)]
def hall(s, t):
    c = s.c; cl, one = c(1) - .2, c(2) - .3; X = keys(t, (0, 13500), (c(0, 1) + 1, 14700), (one, 15300), (s.dur, 15900))
    def f(b, a, z):
        base(b, a, z, t); racks(b, a, z, t); (b.box(14640, 20, 1120, 84, 'ink', 8), b.text('SOMEBODY ELSE\'S COMPUTERS  别人的电脑', 15200, 80, 52, 'lamp', 'zh')); [(b.box(14400 + 700 * i, 480, 60, 190, 'dark', 4)) for i in range(3)]; cl < t < one + .5 and cloud(b, 15000, 330 - 260 * ss(cl + 2.2, cl + 3.6, t), 1.5 * ss(cl, cl + .5, t))
        if t < one: runners(b, [(n, X - 120 - 150 * i, 0) for i, n in enumerate((1, 4, 2, 3))], t)
        else: router(b, 15400, 472, t, 1.15, (-.5, .7), ss(one + 2.2, one + 2.8, t), 'teal', ('For her brother. Next!', '给她哥哥的。下一个！') if c(2) + 1 < t else None); [packet(b, n, 15180 - 130 * i + 900 * ss(one + 2.8 + .2 * i, s.dur + 1, t), 560 + 100 * ss(one + 2.8, one + 3.4, t), t, 1., t > one + 2.6) for i, n in enumerate((1, 4, 2, 3))]
    return f, X, keys(t, (0, 1.), (one, 1.), (one + 1, 1.12)), (960, 560)
def lost(s, t):
    c = s.c; fall, note, re_ = c(0) + .8, c(1) - .2, c(1, 2) - .2; X = keys(t, (0, 16600), (fall, 17100), (note, 17500), (s.dur, 18150))
    def f(b, a, z):
        base(b, a, z, t); hx = 17150; b.oval(hx, 760, 110, 30, 'ink'); router(b, hx + 240, 660, t, 1.15, (-.6, .7), 0, 'brick', ('Too busy!', '忙不过来！') if c(0, 1) - .1 < t < note else ('It is in the rules.', '规则里写着呢。') if False else None); [b.box(hx + 170 + 22 * (i % 6), 520 - 26 * (i // 6) - 6 * (i % 2), 60, 34, ('cream', 'pink', 'mint')[i % 3], 3, rot=.2 * math.sin(i)) for i in range(18)]
        u = ss(fall, fall + 1.2, t); x3 = lerp(16700, hx, ss(0, fall, t)); u < 1 and packet(b, 3, x3, lerp(cable(x3) - 6, 1050, u * u), t, 1. - .4 * u, 1., (.2, .9 * (u > 0)), rot=2.6 * u); runners(b, [(n, X + 60 - 150 * i, -90 * math.sin(math.pi * min(max((X + 60 - 150 * i - hx + 190) / 380, 0), 1))) for i, n in enumerate((1, 4, 2))], t)
        if note < t: q = ss(note, note + 3.2, t); x = lerp(X + 700, X - 1100, q); b.box(x - 150, 540, 300, 84, 'lamp', 8); b.text('I have 1, 2, 4.', x, 578, 33); b.text('一、二、四收到了', x, 610, 28, 'brick', 'zh')
        t > re_ and packet(b, 3, lerp(X - 1100, X - 430, ss(re_, re_ + 2.2, t)), cable(X) - 6, t, 1., 1.5)
    return f, X, 1.05, (960, 560)
def lo(s, t):
    c = s.c; L_, O_, G_ = s.w(1, 'L') if any(w[0].strip('.') == 'L' for w in s.lines[1]['words']) else c(1), 0, c(1, 1) - .1; L_ = c(1) + .5; O_ = c(1) + 2.2; bang = G_ + 1.6
    def f(b, a, z):
        base(b, a, z, t)
        for x, en, zh in ((19050, 'Los Angeles  1969', '洛杉矶'), (20350, 'Stanford', '斯坦福')): b.box(x, 90, 620, 390, 'cream', 6); b.box(x + 20, 110, 580, 350, 'ochre', 4, .55); b.box(x, 66, 620, 30, 'brown', 3); b.both(en, zh, x + 310, 30, 44, 'ink'); [b.box(x + 60 + 130 * i, 190, 112, 270, 'teal' if x < 20000 else 'plum', 5) for i in range(3)]; [(b.oval(x + 116 + 130 * i + 0, 250, 34, 34, 'dark'), b.line([(x + 116 + 130 * i, 250), (x + 116 + 130 * i + 30 * math.cos(t * 4 * (x < 20000 or t < bang)), 250 + 30 * math.sin(t * 4 * (x < 20000 or t < bang)))], 'cream', 5)) for i in range(3)]
        b.box(19480, 330, 130, 100, 'dark', 8); b.text('L O G'[:1 + 2 * int(t > O_) + 2 * int(t > G_ + .3)] if t > L_ else '_', 19545, 392, 40, 'mint'); person(b, 19420, 478, t, 'mia', 0, (.6, .2), k=.95) if False else router(b, 19420, 470, t, .8, (.7, .1), .5 * abs(math.sin(t * 5)), 'blue'); b.line([(19670, 400), (19760, 400), (19820, 690)], 'ink', 9, 1, True); b.line([(20230, 690), (20290, 400), (20360, 400)], 'ink', 9, 1, True)
        for ch, t0 in (('L', L_), ('O', O_), ('G', G_ + .3)):
            u = ss(t0, t0 + 1.4, t)
            if 0 < u < 1: x = lerp(19820, 20230, u); b.oval(x, 690 - hop(u, 30), 44, 44, 'lamp'); b.text(ch, x, 708 - hop(u, 30), 54, 'red')
        b.box(20790, 300, 150, 110, 'dark', 8); b.text(('L' if t > L_ + 1.4 else '') + ('O' if t > O_ + 1.4 else '') if t < bang or t > c(2) - .3 else '#!?', 20865, 372, 50, 'mint' if t < bang else 'red')
        if t > bang: [b.oval(20500 + 60 * i + 20 * math.sin(t + i), 170 - ((t * 60 + i * 50) % 240), 26 + ((t * 60 + i * 50) % 240) * .16, 22 + ((t * 60 + i * 50) % 240) * .12, 'dark', .55) for i in range(6)]
        k = ss(c(2), c(2) + .7, t); k > 0 and (b.text('“lo”', 20030, 330, 230 * k, 'red'))
    return f, keys(t, (0, 19600), (L_, 19900), (s.dur, 20020)), keys(t, (0, 1.05), (L_, .92), (s.dur, .90)), (960, 560)
def jam(s, t):
    c = s.c; y86, cure, bil = c(1) - .2, c(2) - .3, c(3) - .3; r = r_(3, 7)
    def f(b, a, z):
        base(b, a, z, t); p = ss(cure + 1, bil, t); full = ss(0, c(0, 2) + 1, t); n = int(lerp(12, 46, full) * (1 - .70 * p)); sp = lerp(lerp(230, 6, full), 260, p); L = 2200 / max(n, 1)
        for i in range(n): x = 20900 + (i * L + t * 0 + PH(s, t)) % 2200; packet(b, 1 + i % 4, x, cable(x) - 6 - (26 * ((i * 7) % 3) if p < .5 else 0), t, .95, min(sp / 150, 1.), (.5, .6 if p < .3 else 0), sad=float(p < .4 and full > .6))
        for x in (21250, 22050, 22800): router(b, x, 600, t, 1., (0, .8) if p < .5 else (.5, .2), .6 * p, 'blue' if x != 22050 else 'olive', None)
        if y86 < t < cure: b.box(21550, 120, 860, 210, 'white', 14); b.both('1986:  ÷ 1,000', '1986年：慢到千分之一', 21980, 210, 72, 'red')
        if t > cure + .3: b.box(21420, 120, 1100, 230, 'lamp', 14); b.both('After you.   No, after you.', '您先请。 不不，您先。', 21970, 215, 66, 'ink')
    return f, keys(t, (0, 21700), (s.dur, 22100)), 1.0, (960, 540)
_ph = {}
def PH(s, t):
    """How far the traffic has moved: fast, stuck, then steady."""
    if s.id not in _ph:
        c = s.c; T = np.arange(0, s.dur + 1, .02); v = [lerp(lerp(230, 6, ss(0, c(0, 2) + 1, x)), 260, ss(c(2) + .7, c(3) - .3, x)) for x in T]; _ph[s.id] = T, np.cumsum(v) * .02
    return float(np.interp(t, *_ph[s.id]))
def back(s, t):
    c = s.c; cutx = 22700; X = keys(t, (0, 22000), (c(0, 2), 22750), (c(1), 23500), (c(2) - .2, 24250), (s.dur, 24320)); done = c(2) - .2
    def f(b, a, z):
        base(b, a, z, t); b.poly([(cutx, 640), (cutx + 60, 660), (cutx + 40, 770), (cutx - 30, 760)], 'soil'); b.box(cutx - 90, 560, 220, 60, 'yellow', 6); b.text('CUT  断了', cutx + 20, 602, 36, 'ink', 'zh'); b.line([(cutx - 220, 720), (cutx - 180, 880), (cutx + 220, 880), (cutx + 260, 720)], 'ink', 60, 1, True); b.line([(cutx - 220, 720), (cutx - 180, 880), (cutx + 220, 880), (cutx + 260, 720)], 'dark', 48, 1, True); router(b, cutx - 330, 640, t, 1.05, (.4, .9), -.6, 'teal', ('That way!', '走那边！') if c(0, 1) + .8 < t < c(1) else None)
        for i, n in enumerate((2, 4, 1, 3)):
            x = X + 40 - 170 * i; dip = 170 * ss(cutx - 230, cutx - 150, x) * (1 - ss(cutx + 190, cutx + 270, x)); x < 24170 and t < done and packet(b, n, x, cable(x) - 6 + dip, t)
        person(b, 24420, 650, t, 'bro', 1., (.4, .3)); [packet(b, n, 24560 + 95 * i, 300 - 90 * (1 - ss(at, at + .3, t)), t, .8, 0., legs=False) for i, (n, at) in enumerate(zip((2, 4, 1, 3), [c(2) + .42 * j for j in range(4)])) if t > at and t < c(2, 1) + .3]
        if t > c(2, 1) + .3: [packet(b, n, lerp(24560 + 95 * i, 24560 + 95 * (n - 1), ss(c(2, 1) + .4, c(2, 1) + 1.3, t)), 300 - hop(ss(c(2, 1) + .4, c(2, 1) + 1.3, t), 70 * (-1) ** i), t, .8, 0., legs=False) for i, n in enumerate((2, 4, 1, 3))]
    return f, X, 1.1, (960, 560)
def joke(s, t):
    c = s.c; two, q, sis = c(1) - .1, c(2) - .2, c(3) - .4
    def f(b, a, z):
        base(b, a, z, t); person(b, 24420, 650, t, 'bro', 1., (.5, .2) if t < two else (0, 0), talk=0.); person(b, 25240, 650, t, 'mia', 1. if t < sis else .6, (.4, .2) if t < sis else (-.9, 0)); b.box(24550, 262, 330, 72, 'white', 18) if t < sis else None; t < sis and (b.text('Why did the parcel cross the ocean?', 24715, 294, 18), b.text('包裹为什么要横渡大洋？', 24715, 322, 22, 'brick', 'zh')); two < t < sis and (b.box(24550, 346, 330, 72, 'white', 18), b.text('It only wanted to get next door.', 24715, 378, 19), b.text('它只是想去隔壁。', 24715, 406, 22, 'brick', 'zh')); c(2, 0) < t < sis and b.text('0.25 s', 24715, 480, 60, 'red'); [packet(b, n, 24540 + 80 * n, 628, t, .72, .0, (.3, -.9) if t < sis else (.9, -.3), sad=float(t > c(2, 2))) for n in (1, 2, 3, 4)]
        t > sis + .3 and bubble(b, 25330, 400, 'Did you get it?', '收到了没有？', 36, tail=-1)
    return f, keys(t, (0, 24560), (sis, 24560), (sis + 1.3, 24880), (s.dur, 24880)), keys(t, (0, 1.45), (sis, 1.45), (sis + 1.3, 1.08), (s.dur, 1.02)), (960, 520)
W1 = ['This', 'video', 'was', 'created', 'by', 'Uio', 'and', 'Claude.']
def credit(s, t):
    order = [5, 1, 7, 0, 3, 6, 2, 4]
    def f(b, a, z):
        base(b, a, z, t)
        for i, w in enumerate(W1): u = ss(1.0 + .1 * i, 2.6 + .1 * i, t); j = order[i]; x = lerp(24900 - 700 + 200 * j, 24900 - 700 + 200 * i, u); y = 860 - hop(u, 120 * (-1) ** i); packet(b, 1 + i % 4, x, y, t, 1., float(0 < u < 1), (0, -.6)); b.box(x - 86, y - 128, 172, 70, 'white', 8); b.line([(x + 30, y - 60), (x + 30, y - 30)], 'brown', 8); b.text(w, x, y - 80, 40, 'ink')
        k = ss(s.c(0, 1), s.c(0, 1) + .6, t); k > 0 and (b.box(24500, 300, 800, 150, 'lamp', 20, k), b.both('Thanks for watching!', '感谢观看！', 24900, 368, 62, 'red', a=k)); person(b, 24330, 650, t, 'bro', .4, (.6, .1)); person(b, 25440, 650, t, 'mia', .4, (-.6, .1))
    return f, 24900, .98, (960, 600)
SCENES = dict(hook=hook, title=title, send=send, name=name, street=street, forms=forms, sea=sea_, hall=hall, lost=lost, lo=lo, jam=jam, back=back, joke=joke, credit=credit)

"""The shots up to the whale. Each function draws one shot on the layers and returns the material, the light and the camera."""
import math
import matter as M
from matter import W, H, at, bump, carve, clamp, dot, ease, ell, glyph, inn, lerp, line, noise, on, out, pop, ramp, rect, rnd, scratch, shape, text, tw
SCENES = {}
def scene(fn): SCENES[fn.__name__.rstrip('_')] = fn; return fn
def sheet_():
    with on('body'): rect(-50, -50, W + 100, H + 100, 'white')
def body(pts, smooth=True):
    with on('body'): shape(pts, 'white', smooth=smooth)
def label(en, zh, x, y, z=46, a=1., color='white', al='c', gap=.92, zc='#ffeec2'):
    """A museum label, on top of the picture."""
    if a <= 0: return
    dark = color in ('black', 'red', 'blue')                 # dark words on light paper need no shadow
    with on('top'):
        if not dark: M.c.saveLayer(None, M.skia.Paint(ImageFilter=M.skia.ImageFilters.DropShadow(0, 2, 7, 7, M.col('#050403', 1))))
        text(en, x, y, z, color, a, 'head', al); zh and text(zh, x, y + z * gap, z * .70, zc, a, cjk(zh), al)
        if not dark: M.c.restore()
def cjk(q):
    """The traditional face where it has every character, else the simplified one."""
    return 'tc' if all(M.face('tc').unicharToGlyph(ord(ch)) for ch in q if ord(ch) > 0x2e80) else 'zh'
def lead(x0, y0, x1, y1, a=1., prog=1.):
    with on('top'): line([(x0, y0), (x1, y1)], 2.5, 'white', .8 * a, prog); prog > .95 and dot(x1, y1, 5, 'white', a)
def fragment(x, y, k=1., r=0., seed=0, n=11, sy=.7): return [(x + k * (260 + 90 * noise(i * 1.9, seed)) * math.cos(i * math.tau / n + r), y + k * sy * (260 + 90 * noise(i * 1.9, seed)) * math.sin(i * math.tau / n + r)) for i in range(n)]
PLASTRON = [(0, -400), (120, -392), (230, -330), (262, -210), (236, -96), (222, 0), (244, 110), (262, 226), (214, 330), (140, 392), (70, 360), (0, 338), (-70, 360), (-140, 392), (-214, 330), (-262, 226), (-244, 110), (-222, 0), (-236, -96), (-262, -210), (-230, -330), (-120, -392)]
def plastron(x, y, k=1., rot=0., seams=True):
    """The belly side of a turtle shell, with its natural seams."""
    ca, sa = math.cos(rot), math.sin(rot); T = lambda p: (x + k * (p[0] * ca - p[1] * sa), y + k * (p[0] * sa + p[1] * ca)); body([T(p) for p in PLASTRON])
    if seams:
        for q in ([(0, -398), (3, -200), (-3, 0), (2, 180), (0, 338)], [(-250, -190), (-120, -160), (0, -190), (120, -160), (250, -190)], [(-222, 0), (-90, 22), (0, 4), (90, 22), (222, 0)], [(-250, 200), (-110, 176), (0, 204), (110, 176), (250, 200)]):
            with on('cut'): line([T(p) for p in q], 5 * k, 'carve', .40)
            line([T(p) for p in q], 3 * k, '#5a3c20', .35)
def scapula(x, y, k=1.):
    """An ox shoulder blade."""
    body([(x + k * a, y + k * b) for a, b in ((-40, 400), (40, 400), (74, 330), (58, 230), (100, 60), (190, -180), (240, -350), (150, -410), (0, -390), (-170, -400), (-236, -340), (-170, -150), (-90, 80), (-60, 240), (-76, 330))])
    with on('cut'): line([(x + k * a, y + k * b) for a, b in ((150, -380), (110, -160), (60, 60), (30, 240))], 26 * k, 'raise', .5)
def slips(n=16, off=0., cords=True):
    """Bamboo slips tied together."""
    w = W / n
    with on('body'): rect(-60, -60, W + 120, H + 120, 'white')
    with on('cut'): [rect(i * w - 5 + off % w, -60, 10, H + 120, 'carve', 1) for i in range(-1, n + 2)]
    for i in range(-1, n + 2): rect(i * w - 4 + off % w, -60, 8, H + 120, '#120a04', .85)
    if cords:
        for y in (120, 800):
            with on('cut'): line([(-20, y), (W + 20, y)], 15, 'raise'); [dot(i * w + off % w, y, 11, 'raise') for i in range(-1, n + 2)]
            line([(-20, y), (W + 20, y)], 13, '#6b2a1c', .95)
def crosshalberd(x, y, k, r, prog=1.):
    """A dagger-axe on its pole."""
    with at(x, y, k, r): scratch([(0, 170), (0, -170)], 11, prog=prog); prog > .5 and scratch([(-14, -120), (110, -104), (128, -90), (20, -78), (24, -20), (0, -30)], 9, prog=ramp(prog, .5, 1))
def turtle(form, x, y, z, u, walk=0., layer='carve', **k):
    """The turtle, in whatever form it has at the time."""
    with at(x, y + walk * -9 * abs(math.sin(u * 5.4)), 1, walk * .07 * math.sin(u * 5.4)):
        if layer == 'carve': carve(form, 0, 0, z, **k)
        else: glyph(form, 0, 0, z, layer, **k)


@scene
def packet(s, u):
    buy, ground_, B, C, wr = s.line(1)[0] - .25, s.cap(1, 1), s.line(2)[0] - .3, s.cap(2, 1), s.line(3)[0]; presc = s.cap(0, 2) - .2
    if u < buy:                                             # a wall of medicine drawers
        sheet_(); z = ease(u, 0, buy); names = '甘草 當歸 黃芪 人參 茯苓 白朮 川芎 半夏 陳皮 桂枝 柴胡 麻黃 杏仁 大黃 黃連 枸杞 龍骨 牡蠣 厚朴 防風 細辛 五味 桔梗 薄荷'.split()
        for j in range(4):
            for i in range(6):
                x, y = 60 + i * 304, 40 + j * 236; it = j * 6 + i; pull = ease(u, presc, presc + .8) if it == 16 else 0
                with on('cut'): rect(x - 9, y - 9, 298, 230, 'carve', 1, 6); rect(x + 6 - 8 * pull, y + 6 - 6 * pull, 268 + 16 * pull, 200 + 16 * pull, 'raise', .55 + .45 * pull, 5); dot(x + 140, y + 166, 17, 'raise')
                rect(x + 72, y + 30, 136, 92, 'paper' if it != 16 else '#f7dfae', .95); [text(q, x + 107 + 66 * h, y + 95, 58, 'black' if it != 16 else 'red', f='kai') for h, q in enumerate(names[it])]
        a = bump(u, .5, s.cap(0, 1) + .8, .4)
        with on('top'): M.c.drawRect(M.skia.Rect.MakeXYWH(0, 250, W, 330), M.skia.Paint(Shader=M.skia.GradientShader.MakeLinear([(0, 250), (0, 580)], [M.col('#050403', 0), M.col('#050403', .86 * a), M.col('#050403', .86 * a), M.col('#050403', 0)], [0, .3, .7, 1])))
        label('BEIJING, 1899', '北京', 960, 430, 110, a); k = lerp(1, 1.5, ease(u, presc - .2, buy)); return dict(mat='wood', light=(lerp(.15, .72, z), .35, .7), cam=(lerp(0, 430, ease(u, presc - .2, buy)), lerp(0, 120, ease(u, presc - .2, buy)), .02, k), thick=6)
    if u < B:                                               # the packet
        v = u - buy; k = 1 + .03 * v; pts = [(960 + (x - 960) * k, 450 + (y - 450) * k) for x, y in ((610, 170), (1310, 150), (1340, 740), (590, 760))]; body(pts, False)
        with on('cut'): [line([(960 + (a - 960) * k, 450 + (b - 450) * k) for a, b in q], 10, 'raise', .8, smooth=False) for q in ([(610, 170), (960, 470), (1310, 150)], [(590, 760), (960, 470), (1340, 740)])]; line([(560, 455), (1360, 455)], 9, 'raise'); line([(960, 120), (960, 780)], 9, 'raise')
        line([(560, 455), (1360, 455)], 7, 'red'); line([(960, 120), (960, 780)], 7, 'red'); rect(846, 300, 228, 330, '#c5332a', .96); text('龍', 960, 440, 138, '#f7e6c0', f='kaib'); text('骨', 960, 580, 138, '#f7e6c0', f='kaib'); label('DRAGON BONE', '龙骨，冲服', 1670, 420, 62, ease(v, .3, .7) * 1.); q = ease(u, ground_, ground_ + .5)
        with on('top'): [dot(960 + 620 * (rnd(i, 1) - .5) * q * 2, 800 + 60 * rnd(i, 2), 2 + 4 * rnd(i, 3), '#e8d9b4', .8 * q) for i in range(60)]
        return dict(mat='paper', light=(.3, .1, .5), cam=(0, 0, .12, 1.), thick=12, bg=(.20, .10, .06))
    found = ease(u, C, wr); lx = lerp(-.25, .56, ease(u, B + .2, wr + .6)); body(fragment(960, 470, 1.75, .3, 4)); body(fragment(230, 790, .55, 1., 6)); body(fragment(1700, 240, .5, 2., 8)); body(fragment(1690, 860, .42, 0, 9))      # the light finds the writing
    for i, (g, x, y) in enumerate((('雨-oracle', 700, 380), ('貞-oracle', 860, 420), ('卜-oracle', 1010, 330), ('月-oracle', 1160, 410), ('來-oracle', 760, 590), ('王-oracle', 930, 620), ('日-oracle', 1090, 610))): carve(g, x, y, 150, a=.15 + .85 * found, stain=.75 * ease(u, wr - .6 + .05 * i, wr + .3 + .05 * i))
    return dict(mat='bone', light=(lx, .30, .34), lcol=(1.25, 1.05, .8), cam=(0, 0, .10, 1 + .10 * ease(u, B, s.dur)), seed=2.)


@scene
def title(s, u):
    body([(180, 210), (560, 120), (1100, 150), (1640, 110), (1790, 380), (1730, 760), (1300, 850), (760, 810), (330, 860), (130, 560)]); w = 1400; x = 960 - w / 2
    for i, ch in enumerate('DRAGON BONES'):
        z = 190; X = x + (tw('DRAGON BONES'[:i], z, 'head') + (70 if i > 6 else 0)) * w / (tw('DRAGON BONES', z, 'head') + 70); k = ease(u, .5 + .17 * i, .85 + .17 * i)
        if k > 0:
            with on('cut'): text(ch, X, 450, z * 1.08, 'carve', k, al='l')
            text(ch, X, 450, z * 1.08, '#3a2414', .6 * k, al='l')
    carve('龍@kai', 850, 640, 200, prog=ease(u, 2.4, 3.2), stain=.7); carve('骨@kai', 1070, 640, 200, prog=ease(u, 2.9, 3.7), stain=.7)
    return dict(mat='bone', light=(lerp(.1, .75, ease(u, 0, s.dur)), .15, .45), cam=(0, 0, .10, 1 + .02 * u), seed=5.)


def scholar(x, y, k, u, sip=0.):
    """A scholar in ink, with a cup."""
    with at(x, y, k):
        shape([(-210, 330), (-190, 60), (-90, -40), (90, -40), (190, 60), (210, 330)], '#2b2a33', .92); shape([(-40, -40), (0, 90), (40, -40)], 'paper', .9, False); shape(ell(0, -130, 84, 104), '#e6cfa8'); shape([(-86, -170), (-60, -236), (0, -256), (60, -236), (86, -170), (0, -196)], 'black'); dot(0, -262, 15, 'red')
        [line([(q * 34 - 13, -146), (q * 34 + 13, -146)], 5) for q in (-1, 1)]; [line([(q * 34 - 19, -170), (q * 34 + 16, -174 - 8 * sip)], 6) for q in (-1, 1)]; line([(4, -140), (12, -112), (-2, -106)], 4); line([(-40, -88), (-10, -80), (0, -84), (10, -80), (40, -88)], 6); shape([(-20, -58), (20, -58), (8, 40), (-6, 40)], 'black', .85)
        a = lerp(60, -56, sip); line([(170, 130), (210, 60 + a * .5), (110, a)], 44, '#2b2a33'); shape([(50, a - 34), (128, a - 34), (112, a + 16), (66, a + 16)], '#6f8f8a', smooth=False); [line([(74 + 20 * i, a - 48), (68 + 20 * i + 8 * math.sin(u * 3 + i), a - 76), (76 + 20 * i, a - 104)], 4, 'grey', .5) for i in range(3)]
@scene
def legend(s, u):
    A, B = s.line(1)[0] - .2, s.line(2)[0] - .25; ox, tu = s.cue('ox'), s.cue('turtle'); near = s.cap(0, 2)
    if u < B:
        sheet_(); m = ease(u, A, A + .8); sip = .9 * bump(u, near, near + 1.9, .5)
        for i in range(3):
            q = m if i != 1 else 1
            if q <= 0: continue
            x = 960 + (i - 1) * 560 * m; k = lerp(1.25, .86, m); scholar(x, 500 if m < .5 else lerp(500, 470, m), k * (1 if i == 1 else q), u + i, sip if m < .1 else .5 + .5 * math.sin(u * 1.6 + i * 2))
        label('WANG YIRONG', '王懿榮', 430, 330, 66, bump(u, .4, A, .3), 'black', zc='red')
        for i, (en, zh) in enumerate((('from a chemist', '得自药铺'), ('from a dealer', '得自古董商'), ('from a servant', '仆人带回'))): label(en, zh, 400 + i * 560, 830, 50, ease(u, A + .5 + .25 * i, A + .8 + .25 * i), 'black', zc='red')
        return dict(mat='paper', light=(.3, .1, .8), cam=(0, 0, .03, 1.0), seed=3.)
    v = u - B; k1, k2 = out(u, ox - .5, ox + .1), out(u, tu - .5, tu + .1); body(fragment(960, 440, 1.2 * (1 - k1) + .001, .4, 4)); scapula(600, lerp(1500, 460, k1), .95); plastron(1320, lerp(1500, 460, k2), .98); label('OX', '牛肩胛骨', 330, 440, 70, ease(u, ox, ox + .3)); label('TURTLE', '龟腹甲', 1690, 440, 70, ease(u, tu, tu + .3))
    v < ox - B and label('NOT DRAGON', '不是龙', 960, 780, 60, bump(u, s.cue('dragon') - .3, ox + .1, .2)); return dict(mat='bone', light=(.45 + .1 * math.sin(v * .5), .1, .45), seed=6.)


@scene
def turtle_(s, u):
    rem, char, L3 = s.line(0)[1] - 1.2, s.cue('character'), s.line(2)[0]; go = s.cap(2, 2); body([(150, 160), (800, 90), (1500, 130), (1810, 330), (1770, 760), (1200, 850), (500, 830), (120, 640)]); w = ease(u, go + .5, s.dur + .8); x = 960 + 1150 * w
    turtle('龜-oracle', x, 460 + 26 * math.sin(w * 9), 640, u, walk=float(w > 0), prog=ease(u, .3, 1.7) if u < 2 else 1, stain=.75)
    parts = (('HEAD', '头', 960, 210, 560, 180), ('SHELL', '壳', 1080, 440, 1480, 380), ('LEGS', '腿', 870, 470, 480, 520), ('TAIL', '尾', 965, 730, 1420, 720))
    for (en, zh, ax, ay, lx, ly), w_ in zip(parts, ('head', 'shell', 'legs', 'tail')):
        t = s.cue(w_); a = ease(u, t - .1, t + .15) * (1 - ease(u, go + .1, go + .5)); sd = 1 if lx > ax else -1; lead(lx - sd * 70, ly - 14, ax, ay, a, ease(u, t - .1, t + .25)); label(en, zh, lx, ly, 56, a)
    return dict(mat='bone', light=(lerp(.2, .7, ease(u, 0, s.dur)), .12, .45), cam=(0, 0, .10, 1.04), seed=8.)


@scene
def ask(s, u):
    A, win, tooth = s.line(1)[0], s.cue('win'), s.cap(1, 1); H0, hot, wait = s.line(2)[0] - .2, s.cap(2, 1), s.cap(2, 2); cr, ch = s.line(3)[0] - .55, s.line(4)[0]; pok = s.cue('pok')
    if u < H0:
        body([(120, 190), (700, 110), (1300, 140), (1810, 200), (1780, 720), (1200, 830), (560, 800), (150, 700)]); carve('王-oracle', 960, 420, 330, a=1 - ease(u, A - .4, A), prog=ease(u, .8, 1.7)); label('KING', '王', 960, 700, 50, bump(u, 1., A - .1, .2))
        carve('雨-oracle', 440, 400, 330, prog=ease(u, A - .1, A + .7)); crosshalberd(900, 410, 1.0, .5, ease(u, win - .3, win + .3)); crosshalberd(1000, 410, 1.0, -.5, ease(u, win - .1, win + .5)); k = ease(u, tooth - .1, tooth + 1.2)
        with at(1470, 410, 1.15): scratch([(-90, -90), (-50, -120), (0, -100), (50, -120), (90, -90), (92, 0), (70, 120), (40, 140), (22, 40), (-22, 40), (-40, 140), (-70, 120), (-92, 0), (-90, -90)], 11, prog=k, smooth=True); k > .8 and [scratch([(q * 130, -60 - 40 * j), (q * 172, -80 - 52 * j)], 9, prog=ramp(k, .8, 1)) for q in (-1, 1) for j in (0, 1)]; k > .8 and scratch([(-6, -60), (10, -40), (-8, -22), (6, 0)], 8, prog=ramp(k, .8, 1), smooth=False)
        for w_, en, zh, x in ((A, 'RAIN?', '下雨？', 440), (win - .2, 'WAR?', '打仗？', 950), (tooth, 'TOOTHACHE?', '牙疼？', 1470)): label(en, zh, x, 670, 52, ease(u, w_, w_ + .3))
        return dict(mat='bone', light=(.3 + .3 * ease(u, 0, H0), .1, .42), cam=(0, 0, .10, 1.03), seed=11.)
    v = u - H0; z = ease(u, H0, cr); m = ease(u, ch - .1, ch + .7); plastron(960, 440, 1.0 + .06 * z, seams=True); X, Y = 1000, 400; heat = ease(u, hot, hot + .8) * (1 - ease(u, cr + .1, cr + 1.4)); p = ramp(u, cr, cr + .10); fl = .85 + .15 * noise(u * 14)
    with on('cut'): dot(X, Y, 46 + 16 * heat, 'heat', .85 * heat * fl); (1 - m) > 0 and dot(X, Y, 30, 'carve', .5 * ease(u, hot, hot + .8) * (1 - m))
    dot(X, Y, 78, '#21120a', .62 * ease(u, hot, cr) * (1 - .8 * m))
    if p > 0 and m < 1: a = 1 - m; scratch([(X, Y - 170), (X + 6, Y - 80), (X - 5, Y), (X + 5, Y + 90), (X - 2, Y + 185)], 9, a, p, smooth=True); scratch([(X, Y + 4), (X + 60, Y - 14), (X + 100, Y - 44), (X + 168, Y - 62)], 8, a, ramp(u, cr + .05, cr + .22), smooth=True); line([(X, Y - 170), (X + 6, Y - 80), (X - 5, Y), (X + 5, Y + 90), (X - 2, Y + 185)], 4, '#1a0d06', .9 * a, p); line([(X, Y + 4), (X + 60, Y - 14), (X + 100, Y - 44), (X + 168, Y - 62)], 4, '#1a0d06', .9 * a, p)
    carve('卜-oracle', X + 40, Y + 6, 430, a=m, stain=.8, to='卜@kai', k=ease(u, s.cap(4, 1) + .9, s.cap(4, 1) + 2.)); label('bǔ', '卜   占卜', 1530, 400, 78, ease(u, ch, ch + .4)); label('POK', '噗', 1530, 640, 120 * pop(u, pok - .05, .3) + 1, float(u > pok - .05)); sh = 9 * math.exp(-max(0, u - cr) * 9) * (u > cr) * math.sin(u * 90)
    return dict(mat='bone', light=(.62, .12, .42), cam=(sh, 0, .10, 1.02), seed=9.)


@scene
def hao(s, u):
    A, luck, B, no, girl, C = s.line(1)[0], s.cap(1, 1), s.line(2)[0], s.cap(2, 1), s.cap(2, 2), s.line(3)[0]
    with at(620, 440, .83): plastron(0, 30, 1.24)
    for j, (x, col) in enumerate(((780, '貞女好子'), (680, '卜日月王'), (520, '月日雨卜'), (420, '王來貞日'))): [carve(f'{g}-oracle', 620 + (x - 620) * .86, 225 + i * 108, 84, prog=ease(u, .2 + .28 * (j * 4 + i) * .5, .6 + .28 * (j * 4 + i) * .5), stain=.7) for i, g in enumerate(col)]
    if u < C:
        for t, en, zh, y in ((A, 'Lady Hao will give birth.', '婦好娩', 190), (A + 1.9, 'Will it be good?', '嘉？', 300), (luck, 'The king: on these days, very good…', '王占曰：其惟丁娩，嘉', 410), (B, 'Thirty-one days later', '三旬又一日', 550)): label(en, zh, 1010, y, 50, ease(u, t, t + .4), al='l')
        label('Not good.', '不嘉', 1010, 670, 66, ease(u, no, no + .2), '#ff9d7e', al='l'); label('A girl.', '惟女', 1330, 670, 66, ease(u, girl, girl + .2), '#ff9d7e', al='l'); pass
    else:
        k = ease(u, C, C + .5); label('LADY HAO', '婦好', 1400, 330, 110, k); label('general', '统兵的将领', 1400, 500, 56, ease(u, C + 1., C + 1.4))
        with on('top'): [line([(1130 + i * 90, 760 - 6 * abs(math.sin(u * 5 + i))), (1130 + i * 90, 570 - 6 * abs(math.sin(u * 5 + i)))], 7, '#c9973c', ease(u, C + .3 + .1 * i, C + .5 + .1 * i)) or line([(1130 + i * 90, 600), (1172 + i * 90, 607), (1132 + i * 90, 620)], 7, '#c9973c', ease(u, C + .3 + .1 * i, C + .5 + .1 * i)) for i in range(7)]
    return dict(mat='bone', light=(.22 + .12 * ease(u, 0, s.dur), .15, .45), cam=(0, 0, .08, 1.), seed=12.)


def pair(old, new, x, y, z, t, u, name=None, zh=None, k2=.55):
    carve(f'{old}-oracle', x, y, z, prog=ease(u, t, t + .6), stain=.7)
    if name: label(f'{name}', f'{new}', x, y + z * .5 + 74, 50, ease(u, t + .1, t + .4), gap=1.25)
@scene
def pictures(s, u):
    A, B, R, D, E = s.line(1)[0] - .2, s.line(2)[0] - .2, s.line(3)[0] - .2, s.line(4)[0], s.line(5)[0]; body([(90, 150), (700, 90), (1400, 110), (1840, 180), (1830, 740), (1200, 840), (560, 800), (100, 740)]); fa = lambda a, b: 1 - ease(u, b - .15, b + .1)
    if u < A: [carve(f'{g}-oracle', 330 + i * 315, 430 + 40 * math.sin(i * 2), 250, prog=ease(u, .3 + .3 * i, 1. + .3 * i), stain=.7) for i, g in enumerate('人魚羊目水')]
    elif u < B: [pair(g, g, 330 + i * 420, 380, 300, s.cue(w) - .15, u, w.upper()) for i, (g, w) in enumerate(zip('日月山馬', ('sun', 'moon', 'mountain', 'horse')))]
    elif u < R: [pair(g, g, 420 + i * 540, 380, 340, t, u, n) for i, (g, t, n) in enumerate(zip('木林森', (s.cap(2, 0), s.cap(2, 1), s.cap(2, 2)), ('TREE', 'WOOD', 'FOREST')))]
    elif u < D: pair('休', '休', 960, 380, 460, R + .3, u, None); label('REST', '休', 1500, 420, 90, ease(u, s.cap(3, 1), s.cap(3, 1) + .3))
    else:
        for i, g in enumerate('日月山馬木林森人魚羊目休'): k = ease(u, D + .1 * i, D + .1 * i + .5) if u < E else 1; x, y = 290 + (i % 6) * 268, 300 + (i // 6) * 310; carve(f'{g}-oracle', x, y, 215, prog=k, stain=.7 if u < E else .5)
    return dict(mat='bone', light=(.25 + .5 * ease(u, 0, s.dur), .1, .30 if u > E else .45), cam=(0, 0, .10, 1.03), seed=14., lcol=(1.12, 1., .84) if u < E else (.62, .60, .62))


@scene
def stuck(s, u):
    A = s.line(1)[0] - .2; body([(120, 140), (800, 90), (1480, 110), (1820, 260), (1800, 740), (1200, 840), (500, 820), (110, 700)])
    if u < A:
        for i in range(3):
            t = s.cap(0, i); x = 440 + i * 520; k = ease(u, t, t + .5); q = 170; scratch([(x - q, 420 - q), (x + q, 420 - q), (x + q, 420 + q), (x - q, 420 + q), (x - q, 420 - q)], 8, prog=k); f = bump(u, t + .5, A + .1, .3)
            sc = [(x + 90 * math.sin(j * 1.3 + i), 420 + 80 * math.cos(j * 1.9 + i * 2)) for j in range(9)]; scratch(sc, 6, .6 * f, ease(u, t + .6, t + 1.8), smooth=True); label(('BECAUSE', 'PERHAPS', 'THE DAY AFTER TOMORROW')[i], ('因为', '也许', '后天')[i], x, 690, (54, 54, 42)[i], k); label('?', '', x, 460, 150, ease(u, t + 1.5, t + 1.8))
    else:
        for i in range(100):
            x, y = 330 + (i % 20) * 66, 220 + (i // 20) * 118; k = ease(u, A + .008 * i, A + .2 + .008 * i); hit = {23: '日', 47: '馬', 68: '木', 91: '山'}.get(i); m = ease(u, s.cue('few', 0) - .1, s.cue('few', 0) + .4)
            if hit: carve(f'{hit}-oracle', x, y, 54 + 60 * m, a=k, stain=.7)
            else:
                with on('cut'): dot(x, y, 13, 'carve', .8 * k * (1 - .6 * m))
                dot(x, y, 10, '#3a2414', .5 * k * (1 - .7 * m))
    return dict(mat='bone', light=(.3 + .3 * ease(u, 0, s.dur), .1, .42), cam=(0, 0, .10, 1.03), seed=17.)


def ear(x, y, k, u, grow=1.):
    """An ear of wheat in ink."""
    with at(x, y, k, .05 * math.sin(u * 1.3)):
        line([(0, 330), (6, 100), (0, -120)], 9, '#6d5a1e', 1, grow)
        for i in range(7):
            g = ease(grow, .4 + .07 * i, .6 + .07 * i)
            for q in (-1, 1): g > 0 and shape(ell(q * 34, -110 + i * 38, 42 * g, 15 * g, rot=-q * .9), '#a9801f', .95); g > 0 and line([(q * 50, -130 + i * 38), (q * 96, -220 + i * 32)], 3, '#a9801f', .8 * g)
        for q in (-1, 1): line([(4, 190), (q * 80, 110), (q * 120, 210)], 11, '#6f7a2c', 1, ease(grow, .3, .8))
@scene
def wheat(s, u):
    A, wh, B, pun, W2, E = s.line(1)[0], s.cap(1, 2) - .1, s.line(2)[0], s.line(3)[0] - .2, s.line(4)[0] - .2, s.line(5)[0] - .2; joke = s.cap(4, 2)
    if u < pun:
        body([(150, 160), (780, 90), (1460, 130), (1800, 300), (1760, 740), (1180, 840), (480, 820), (120, 660)]); q = ease(u, wh, wh + 1.); u < A and label('?', '', 960, 500, 330, bump(u, .3, A, .3)); m = ease(u, B - .1, B + .7)
        if u > wh: ear(lerp(960, 560, m), 440, 1.05, u, q); carve('來-oracle', 1300, 430, 480, prog=ease(u, B - .1, B + .9), stain=.75); label('WHEAT', '麦子', 760, 700, 50, ease(u, wh + .3, wh + .6) * (1 if m > .9 else 1 - bump(m, .05, .95, .2))); label('“COME”', '来', 1300, 770, 70, ease(u, s.cue('come', 1) - .1, s.cue('come', 1) + .2))
        return dict(mat='bone', light=(.3, .1, .45), cam=(0, 0, .10, 1.03), seed=19.)
    if u < W2:
        v = u - pun; body([(150, 160), (780, 90), (1460, 130), (1800, 300), (1760, 740), (1180, 840), (480, 820), (120, 660)]); k = 1 + .06 * math.sin(v * 7) * math.exp(-v)
        turtle('來-oracle', 700, 440, 520 * k, u, walk=1., stain=.8); label('A PUN', '谐音梗', 1330, 480, 190 * pop(v, .5, .4) + 1, float(v > .5)); return dict(mat='bone', light=(.5, .1, .45), cam=(0, 0, .10, 1.03), seed=19.)
    if u < E:
        for i, w_ in enumerate(('egypt', 'mesopotamia', 'maya')):
            t = s.cue(w_) - .2; k = out(u, W2 + .2 + .2 * i, W2 + .7 + .2 * i); x, y = 400 + i * 560, lerp(1500, 430, k); k > 0 and body([(x - 230, y - 270), (x + 220, y - 280), (x + 232, y + 250), (x - 222, y + 262)], False)
            with on('cut'):
                if i == 0: duck(x, y - 20, 1.25)
                if i == 1: reed(x, y - 20, 1.2)
                if i == 2: [rect(x - 180 + 30 * j, y + 130 - 62 * j, 360 - 60 * j, 58, 'carve', 1) for j in range(5)]; rect(x - 40, y - 190, 80, 70, 'carve')
            label(('EGYPT', 'MESOPOTAMIA', 'THE MAYA')[i], ('埃及', '美索不达米亚', '玛雅')[i], x, 770, 52, ease(u, t, t + .3))
        for x, en, zh, t in ((400, 'duck  →  son', '鸭 → 儿子', joke - .1), (960, 'reed  →  repay', '芦苇 → 偿还', joke + .3)): label(en, zh, x, 640, 46, ease(u, t, t + .3))
        return dict(mat='stone', light=(.4 + .2 * ease(u, W2, E), .08, .42), lcol=(1.35, 1.2, 1.), cam=(0, 0, .10, 1.), seed=20.)
    ask_, l1, l2 = s.cap(5, 1), s.cap(5, 2), s.cue('lunch'); body([(150, 160), (780, 90), (1460, 130), (1800, 300), (1760, 740), (1180, 840), (480, 820), (120, 660)]); turtle('來-oracle', 960, 430, 520, u, walk=bump(u, l1, l2 - .1, .2), stain=.8); label('COMING?', '要来？', 430, 440, 76, ease(u, l1, l1 + .3)); label('LUNCH?', '要吃？', 1500, 440, 76, ease(u, l2 - .1, l2 + .2)); return dict(mat='bone', light=(.45, .1, .45), cam=(0, 0, .10, 1.03), seed=19.)
def duck(x, y, k):
    with at(x, y, k): shape([(-130, 20), (-60, -30), (10, -34), (52, -80), (60, -128), (92, -140), (112, -122), (146, -112), (112, -100), (100, -60), (84, 0), (40, 46), (-40, 50), (-100, 40), (-160, 48)], 'carve'); line([(-20, 46), (-24, 110), (14, 112)], 13, 'carve', smooth=False); line([(20, 44), (18, 104), (56, 106)], 13, 'carve', smooth=False)
def reed(x, y, k):
    with at(x, y, k): line([(-120, 150), (-20, 20), (40, -150)], 15, 'carve'); [line([(-20 + 24 * i, 20 - 62 * i), (70 + 22 * i, 10 - 62 * i), (120 + 10 * i, 60 - 62 * i)], 12, 'carve') or line([(-34 + 24 * i, 34 - 62 * i), (-104 + 20 * i, -20 - 60 * i)], 12, 'carve') for i in range(3)]


# ---- the two-part machine: meaning in red, sound in blue-black
CUT = {'媽': (.0, .0, .44, 1.), '嗎': (.0, .0, .345, 1.), '碼': (.0, .0, .40, 1.), '螞': (.0, .0, .415, 1.), '鯨': (.0, .0, .475, 1.), '江': (.0, .0, .36, 1.)}
def split(ch, x, y, z, apart=0., a=1., red=1., blue=1.):
    """A character with its two parts in two colours, drawn a little apart."""
    q = CUT[ch][2]; g = f'{ch}@kai'; glyph(g, x - 130 * apart, y, z, 'red', a * red, part=(0, 0, q, 1)); glyph(g, x + 130 * apart, y, z, 'blue', a * blue, part=(q, 0, 1, 1))
def waves(x, y, u, a=1., color='blue'): [line([(x + 24 * i + 26 * math.cos(q), y + (34 + 26 * i) * math.sin(q)) for q in (-.8, -.4, 0, .4, .8)], 7, color, a * clamp(1.4 - ((u * 2.2 - i * .33) % 1) * 1.2)) for i in range(3)]
@scene
def machine(s, u):
    two, A, B, tog, C = s.cap(0, 1), s.line(1)[0], s.line(2)[0], s.cap(2, 2), s.line(3)[0]; sheet_(); snd = s.cap(1, 1)
    if u < B - .1:
        for i, t in enumerate((s.cap(0, 0) + .5, two)):
            k = pop(u, t - .3, .45); x = 640 + i * 640; r = .15 * math.sin(u * 1.4 + i * math.pi)
            with at(x, 430, max(k, .001), r * .25): rect(-230, -230, 460, 460, 'red' if i == 0 else 'blue', .95, 26); rect(-206, -206, 412, 412, 'paper', 1, 16); [rect(230 if i == 0 else -270, -60 + 80 * j, 40, 40, 'red' if i == 0 else 'blue', .95) for j in (0, 1)]
        label('MEANING', '意思', 640, 450, 74, ease(u, A, A + .3), 'red', zc='red'); label('SOUND', '读音', 1280, 450, 74, ease(u, snd, snd + .3), 'blue', zc='blue'); u > snd and waves(1550, 430, u)
    elif u < C - .1:
        wm = s.cap(2, 1); k = ease(u, tog - .1, tog + .5); a = 1 - k
        if k < 1: glyph('女@kai', lerp(620, 860, k), 420, 460 * lerp(1, .8, k), 'red', a * ease(u, wm - .1, wm + .3)); glyph('馬@kai', lerp(1300, 1060, k), 420, 460 * lerp(1, .8, k), 'blue', a * ease(u, B, B + .4)); label('woman', '女', 620, 760, 60, a * ease(u, wm, wm + .3), 'red', zc='red'); label('mǎ, horse', '馬', 1300, 760, 60, a * ease(u, B + .2, B + .5), 'blue', zc='blue')
        if k > 0: split('媽', 960, 420, 640, 0, k); label('mā · mother', '妈妈', 1480, 440, 76, ease(u, s.cue('mother') - .1, s.cue('mother') + .2), 'black', zc='red')
    else:
        split('媽', 560, 440, 560); x, y = 1330, 520; no = ease(u, s.cap(3, 1), s.cap(3, 1) + .3)                              # what it does not mean
        with at(x, y, 1.05, .02 * math.sin(u * 4)): shape([(-190, 60), (-150, -40), (-40, -60), (60, -50), (120, 0), (130, 90), (60, 120), (-120, 120)], '#8a5a34'); [line([(q, 100), (q + 10 * math.sin(u * 5 + q), 250)], 26, '#8a5a34') for q in (-140, -80, 50, 104)]; line([(-180, 20), (-240, 90), (-230, 170)], 18, 'black'); shape([(50, -30), (66, -190), (128, -190), (124, 10)], 'red'); dot(98, -240, 54, '#e6cfa8'); shape(ell(98, -276, 60, 34), 'black'); dot(140, -262, 26, 'black'); [dot(98 + q, -238, 5, 'black') for q in (-4, 26)]; line([(92, -214), (108, -208), (122, -216)], 4, 'red')
        line([(1090, 230), (1600, 760)], 26, 'red', .9, no); line([(1600, 230), (1090, 760)], 26, 'red', .9, ease(u, s.cap(3, 1) + .25, s.cap(3, 1) + .55))
    return dict(mat='paper', light=(.35, .1, .85), cam=(0, 0, .02, 1.), seed=22.)


@scene
def voice(s, u):
    Q, st_, ins = s.cap(0, 0), s.cap(0, 1), s.cap(0, 2); A, B = s.line(1)[0] - .2, s.line(2)[0] - .2; sheet_()
    if u < A:
        for i, (ch, t, en, zh) in enumerate((('嗎', Q, 'ma?  (a question)', '口 + 馬'), ('碼', st_, 'mǎ, number', '石 + 馬'), ('螞', ins, 'mǎ, ant', '虫 + 馬'))): k = ease(u, t + .1, t + .5); split(ch, 420 + i * 540, 410, 400, .35 * (1 - ease(u, t + .7, t + 1.2)), k); label(en, zh, 420 + i * 540, 740, 54, ease(u, t + .6, t + .9), 'black', zc='red')
    elif u < B:
        h = s.cap(1, 1); k = ease(u, h - .2, h + .3); [split(ch, lerp(420 + i * 540, 330 + i * 250, k), lerp(410, 230, k), lerp(400, 190, k), 0, 1, lerp(1, .28, k)) for i, ch in enumerate('嗎碼螞')]
        with at(1250, 480, k + .001): turtle('馬-oracle', 0, 0, 480, u, walk=.6, layer='blue'); line([(-330, 260), (-330, -10)], 13, 'black'); line([(-330, -10), (-250, -60)], 11, 'black'); shape(ell(-222, -78, 44, 30, rot=-.5), 'black'); waves(-140, -90, u); rect(-420, 252, 180, 18, 'black')
        label('HIRED FOR ITS VOICE', '专职配音', 560, 620, 54, k, 'black', zc='red')
    else:
        e, p2, p3 = B, s.cap(2, 1), s.cap(2, 2)
        for i in range(100): k = pop(u, B + .006 * i, .25); x, y = 330 + (i % 10) * 62, 180 + (i // 10) * 62; r = i < 82; rect(x - 24 * k, y - 24 * k, 24 * k, 48 * k, 'red' if r else 'grey', .95 if r else .35); rect(x, y - 24 * k, 24 * k, 48 * k, 'blue' if r else 'grey', .95 if r else .35)
        label('more than 80 in 100', '一百个里，超过八十个', 610, 850, 0.1, 0); label('HALF A SOUND', '一半是声音', 1400, 380, 84, ease(u, p3 - .1, p3 + .2), 'blue', zc='blue'); label('HALF A HINT', '一半是提示', 1400, 580, 84, ease(u, s.cue('hint') - .3, s.cue('hint')), 'red', zc='red')
    return dict(mat='paper', light=(.35, .1, .85), cam=(0, 0, .02, 1.), seed=22.)


@scene
def whale(s, u):
    f, j, so, W_, nob, O, gas, sheep, sg, OX, kit = s.cap(1, 0), s.cap(1, 1), s.cap(1, 2), s.line(2)[0], s.line(3)[0], s.line(4)[0] - .2, s.cap(4, 1), s.cue('underneath'), s.cap(4, 2), s.line(5)[0], s.cap(5, 1); sheet_()
    if u < O:
        ap = .35 * ease(u, f - .3, f + .1) * (1 - ease(u, so, so + .5)); up = ease(u, W_ - .1, W_ + .6); x, y, z = 960, lerp(420, 300, up), lerp(560, 330, up)
        if u < f - .1: glyph('鯨@kai', x, y, z, 'black', ease(u, .3, .8), prog=ease(u, .3, 1.8))
        else: split('鯨', x, y, z, ap)
        label('fish', '魚', 560, 760, 62, bump(u, f, W_, .3), 'red', zc='red'); label('jīng', '京', 1360, 760, 62, bump(u, j, W_, .3), 'blue', zc='blue'); u > j and u < W_ and waves(1500, 740, u); label('…?', '', 960, 790, 90, bump(u, s.line(1)[1] + .2, W_, .2), 'black')
        if up > 0: swim(lerp(2300, 960, out(u, W_ - .1, W_ + 1.3)), 640, 1.15, u); label('WHALE', '鲸', 1500, 300, 84, ease(u, W_ + .1, W_ + .4), 'black', zc='red')
    else:
        a = ease(u, O, O + .4); x, y = 960, 400; glyph('氧@kai', x, y, 560, 'red', a); glyph('氧@kai', x, y, 560, 'blue', a * ease(u, sheep - .1, sheep + .3), part=OXY); label('gas', '气', 1440, 250, 62, ease(u, gas, gas + .3), 'red', zc='red'); label('yáng, sheep', '羊', 480, 600, 62, ease(u, sheep, sheep + .3), 'blue', zc='blue'); u > sg and u < OX and waves(1330, 560, u); label('OXYGEN', '氧', 1440, 560, 96, ease(u, OX - .05, OX + .25), 'black', zc='red')
        if u > OX: [M.c.save() or line(ell(420 + 60 * math.sin(i * 2.1 + u) + 1100 * rnd(i), 820 - ((u - OX) * 120 + 700 * rnd(i, 2)) % 760, 12 + 22 * rnd(i, 3)) + [ell(420 + 60 * math.sin(i * 2.1 + u) + 1100 * rnd(i), 820 - ((u - OX) * 120 + 700 * rnd(i, 2)) % 760, 12 + 22 * rnd(i, 3))[0]], 4, 'sky', .8) or M.c.restore() for i in range(16)]
    return dict(mat='paper', light=(.35, .1, .85), cam=(0, 0, .02, 1.), seed=24.)
OXY = (.0, .47, .66, 1.)
def swim(x, y, k, u):
    with at(x, y, k, .03 * math.sin(u * 1.7)):
        t = 26 * math.sin(u * 2.2); shape([(-430, -10), (-400, -110), (-240, -160), (0, -150), (220, -90), (380, -30 + t * .4), (470, -80 + t), (520, -120 + t), (520, -30 + t), (560, 40 + t), (480, 20 + t), (380, 20 + t * .4), (180, 70), (-60, 110), (-280, 110), (-410, 70)], '#2d4a66'); shape([(-425, 20), (-300, 40), (-100, 60), (60, 60), (-60, 108), (-280, 108), (-405, 68)], '#dfe6e2', .95); [line([(-380 + 50 * i, 46 + 3 * i), (-370 + 50 * i, 96)], 4, '#9fb2b8') for i in range(6)]; shape([(-140, 80), (-60, 180), (0, 200), (-40, 90)], '#223a52'); dot(-330, -10, 9, 'black'); dot(-327, -13, 3, 'white'); [line([(-250, -160), (-250 + q * 40, -230), (-250 + q * 84, -190)], 8, 'sky', .8) for q in (-1, 1)]

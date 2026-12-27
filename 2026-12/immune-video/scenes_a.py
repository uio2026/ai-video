"""The shots from the letter to the false ending."""
import math
import poster as P, cells as C
from poster import W, H, at, blend, box, bump, cam, clamp, clip, disc, dot, ease, ell, ground, hit, inn, jelly, lerp, line, noise, out, pop, ramp, rays, rect, rnd, shadow, shape, spray, star, text
from scenes import scene


# ---------- the outside world ----------
def hand(cut=0., bead=0., swell=0.):
    """A hand reaching in from the right, its fingertip at (0, 0)."""
    rect(560, -40, 700, 270, 'navy', shade='deep'); rect(520, -28, 60, 246, 'cream', shade='sand')
    shape([(250, -36), (380, -60), (540, -20), (545, 190), (420, 236), (270, 190), (232, 80)], 'flesh', shade='blush')
    for i, (x, y) in enumerate(((258, 92), (276, 142), (300, 188))): shape(ell(x, y, 62, 29, rot=.08), 'flesh', shade='blush'); line([(x - 40, y - 12), (x - 6, y - 17)], 4, 'blush')
    line([(36, 2), (150, 0), (310, 24)], 74 + 14 * swell, 'flesh')
    if swell: line([(36, 2), (120, 0)], 74 + 14 * swell, 'coral', .55 * swell)
    shape([(-2, -20), (24, -31), (46, -26), (46, -8), (20, -6)], 'pale'); line([(150, -20), (158, 14)], 4, 'blush'); line([(420, -20), (330, 60), (262, 66)], 58, 'flesh'); line([(268, 40), (320, 44)], 4, 'blush')
    if cut: line([(38, 24), (96, 17)], 6, 'brick', prog=cut)
    if bead: shape([(66, 22), (66 + 11 * bead, 22 + 20 * bead), (66, 22 + 30 * bead), (66 - 11 * bead, 22 + 20 * bead)], 'coral')
def envelope(open_=0., zh=True):
    rect(-330, -190, 660, 400, 'black', .25); rect(-342, -204, 660, 400, 'paper', shade='sand', sa=.7, frm=(-100, -100), to=(330, 230)); line([(-342, 196), (-60, -10), (40, -10), (318, 196)], 4, 'sand', smooth=False)
    if open_: rect(-290, -204 - 150 * open_, 556, 160 * open_ + 4, 'white'); [rect(-250, -180 - 150 * open_ + 34 * i, 420 - 70 * (i == 2), 8, 'grey', .6) for i in range(int(4 * open_))]
    k = 1 - 2 * ease(open_, 0, .5); shape([(-342, -204), (318, -204), (-12, -204 + 210 * k)], 'cream' if k > 0 else 'sand', smooth=False, shade='sand', sa=.6)
    rect(212, 60, 78, 94, 'coral'); rect(220, 68, 62, 78, 'brick'); text('5', 251, 128, 60, 'cream')
def granny(x, y, k=1., shock=0.):
    with at(x, y, k):
        rect(-122, -152, 260, 322, 'black', .25); rect(-134, -164, 260, 322, 'amber', shade='brick'); rect(-108, -138, 208, 270, 'teal', shade='sea')
        with clip(box(-108, -138, 208, 270)): shape(ell(-4, 118, 96, 66), 'plum', shade='wine'); dot(-4, -88, 34, 'pale'); shape(ell(-4, -24, 66, 74), 'pale')
        shape(ell(-4, -4, 50, 60), 'flesh', shade='blush'); C.eyes(-4, -8, 20, 6 + 2.5 * shock, (.8, .5), 90, 'wide' if shock else 'ok', blink=not shock); [P.c.drawCircle(-4 + s * 20, -8, 15, P.skia.Paint(AntiAlias=True, Style=P.skia.Paint.kStroke_Style, StrokeWidth=3.5, Color=P.col('navy'))) for s in (-1, 1)]
        C.mouth(-4, 28, 13, 5 * (1 - shock), .55 * shock); [line([(-4 + s * 30, -34 - 12 * shock), (-4 + s * 10, -32 - 12 * shock)], 4, 'grey') for s in (-1, 1)]


@scene
def cut(s, u):
    ow = s.line(1)[0]; wave, word, forget = s.cue('wave'), s.cue('word'), s.cue('forget'); inside = s.line(3)[0]
    z = inn(u, inside + .3, s.dur); fx, fy = 960, 470
    with cam(1 + 26 * z, lerp(W / 2, fx + 66, ease(z, 0, .25)), lerp(H / 2, fy + 22, ease(z, 0, .25))):
        ground('mustard', blend('mustard', 'amber', .7), .9); [rect(90 + i * 300, 0, 120, 690, blend('mustard', 'cream', .16)) for i in range(7)]; rect(-20, 690, W + 40, 420, 'brick', shade='wine', frm=(0, 720), to=(0, 1080)); rect(-20, 690, W + 40, 16, 'wine')
        granny(330, 260, 1., bump(u, word + .2, inside - .2, .15) if u > word else 0)
        op = ease(u, .8, ow - .1); jig = hit(u, ow, .7)
        with at(760 + 20 * jig, 590, 1, -.07 + .03 * jig): envelope(op)
        if ow - .02 < u < ow + .5: rays(fx, fy, 'coral', .8 * (1 - ramp(u, ow, ow + .5)), 12, u)
        # the hand slides along the flap, jumps, waves, and then behaves as if nothing had happened
        x, y, r = lerp(1130, 700, 0), 0, 0
        x = lerp(620, 960, ease(u, .5, ow)); y = lerp(424, 404, ease(u, .5, ow)); k = out(u, ow, ow + .25); x += 90 * k; y = lerp(y, 330, k) + 60 * jig
        w = bump(u, wave - .1, word + .5, .25); r = .32 * math.sin(u * 23) * w; q = ease(u, forget - .2, forget + .8); x = lerp(x, fx, q); y = lerp(y, fy, q)
        with at(x, y, 1, r, px=0, py=0): hand(ramp(u, ow, ow + .12), ease(u, ow + .4, ow + 1.6) * (1 - .4 * q))
        if u > ow: b = bump(u, ow, ow + 1.1, .08); text('OW!', 1330, 260, 190 * (.8 + .2 * pop(u, ow)), 'brick', b) ; text('哎哟！', 1330, 352, 80, 'brick', b, f='zhead')
        b = pop(u, word + .15, .3) * (1 - ease(u, forget - .3, forget))
        if b > 0:
            with at(1360, 210, b): shape(ell(0, 0, 230, 104, 20), 'paper', shade='sand', sa=.5); shape([(60, 80), (120, 170), (130, 66)], 'paper', smooth=False); [text(ch, -150 + i * 60, 30 + 6 * math.sin(u * 20 + i), 92, ('brick', 'navy', 'teal')[i % 3], f='bold') for i, ch in enumerate('#@&!?%')]
        if u > forget + .5: n = u - forget; [dot(1500 + 40 * i, 220 - 60 * (n - i * .3) + 16 * math.sin(n * 4 + i), 13, 'navy', bump(n, i * .3, i * .3 + 1.5, .3)) for i in range(3)]
    if z > 0: P.c.drawPaint(P.fill('wine', ease(z, .25, .8))); P.c.drawPaint(P.fill('black', ease(z, .75, 1)))


@scene
def title(s, u):
    ground('teal', 'deep'); rays(W / 2, 470, 'cream', .10, 16, u * .10); k = ease(u, 2.3, 2.6)
    if k < 1:
        with at(W / 2, 430, 1.06 - .02 * u, a=1 - k):          # a fingerprint where other studios have a globe
            dot(0, 0, 268, 'deep'); dot(0, 0, 250, 'mustard')
            for i in range(9): R = 26 + 25 * i; line([(R * .82 * math.cos(q), R * math.sin(q) - 6 * i * math.cos(q * 2)) for q in [.5 + .9 * noise(i, 3) + j * .24 for j in range(int((26 - 2 * (i % 3)) * ease(u, .1 + i * .08, 1.0 + i * .08)))]], 11, 'brick')
        for i in (-1, 1): shape([(W / 2 + i * 300, 700), (W / 2 + i * 830, 640), (W / 2 + i * 760, 730), (W / 2 + i * 830, 820), (W / 2 + i * 300, 830)], 'brick', 1 - k, smooth=False, shade='wine')
        rect(W / 2 - 560, 680, 1120, 170, 'coral', 1 - k, shade='brick'); text('THE BODY NEWSREEL', W / 2, 775, 104, 'cream', 1 - k, sp=6); text('人体新闻短片', W / 2, 832, 50, 'mustard', 1 - k, f='zhead', sp=8)
    if k > 0:
        d = pop(u, 2.4, .5); x = ramp(u, 3.1, 3.42); gap = 9 * out(u, 3.3, 3.7)
        for half in (-1, 1):                                # the title is itself cut
            y0 = lambda x: 470 - (x - W / 2) * .14; pts = [(-20, y0(-20) + (0 if half > 0 else 0)), (W + 20, y0(W + 20)), (W + 20, H if half > 0 else 0), (-20, H if half > 0 else 0)]
            with clip(pts):
                with at(W / 2 + half * gap * .8, 470 + half * gap, d): text('A VERY SMALL CUT', 0, 70, 290, 'cream', k, sp=4); text('一道小伤口', 0, 232, 128, 'mustard', k, f='zhead', sp=22)
        if 0 < x: X = lerp(-300, W + 300, x); Y = 470 - (X - W / 2) * .14; line([(max(-20, X - 2400), 470 - (max(-20, X - 2400) - W / 2) * .14), (min(X, W + 20), 470 - (min(X, W + 20) - W / 2) * .14)], 5 + gap * .8, 'coral', smooth=False); x < 1 and shape([(X, Y), (X + 260, Y - 240), (X + 420, Y - 300), (X + 300, Y - 40)], 'paper', smooth=False, shade='sand')


# ---------- the skin in section ----------
TOP, LIVE, DERM, VES = 270, 372, 640, 770
def wedge(g, y0=TOP - 6, y1=DERM + 30): return [(960 - 190 * g, y0), (960 + 190 * g, y0), (960 + 60 * g, y1), (960, y1 + 34 * g), (960 - 60 * g, y1)]
def skin(u, g=0., wide=0., leak=0., flow=1., sky=('pale', 'sky'), red=0., cells=16):
    """The skin from the side: outside air, dead plates, living cells, and a blood vessel below. g opens the cut."""
    ground(sky[0], sky[1], .8, (W / 2, 0), (W / 2, 900), False)
    def body():
        rect(-20, LIVE - 20, W + 40, H, 'blush', shade='brick', frm=(0, 520), to=(0, 1080))
        for r in range(4):
            for i in range(11): x = -60 + i * 200 + 100 * (r % 2); y = LIVE + 24 + r * 66; shape([(x - 92, y - 26), (x, y - 33), (x + 92, y - 26), (x + 96, y + 20), (x, y + 29), (x - 96, y + 20)], blend('flesh', 'coral', .10 * r + .3 * red), shade='blush'); shape(ell(x, y, 17, 12), 'brick', .55)
        for r in range(4):
            for i in range(10): x = -60 + i * 236 + 118 * (r % 2); y = TOP + 10 + r * 26; shape([(x - 116, y), (x - 60, y - 12), (x + 60, y - 12), (x + 116, y), (x + 60, y + 11), (x - 60, y + 11)], ('sand', 'cream')[(i + r) % 2], shade='amber', sa=.6)
        h = 62 + 62 * wide; rect(-20, VES + 40 - h - 14, W + 40, 2 * h + 28, 'wine'); rect(-20, VES + 40 - h, W + 40, 2 * h, 'brick', shade='wine', frm=(0, VES), to=(0, VES + 40 + h))
        for i in range(cells):
            x = (i * 2100 / cells + u * 210 * flow + 60 * rnd(i, 1)) % 2100 - 90; y = VES + 40 + (rnd(i, 2) - .5) * (h * 1.3)
            with at(x, y, .62): C.redcell(u * 1.3 + i)
    if g > 0:
        shape(wedge(g), 'wine', smooth=False, shade='black', frm=(960, 300), to=(960, 760))
        with clip(wedge(g), invert=True): P.c.save(); body(); P.c.restore()
        line(wedge(g)[:1] + wedge(g)[4:5] + [wedge(g)[3]] + wedge(g)[2:3] + wedge(g)[1:2], 9, 'coral', .8, smooth=False)
    else: body()
    if leak: [dot(lerp(200, 1720, rnd(i, 5)), VES - 60 - (u * 50 * (.5 + rnd(i, 6)) + 160 * rnd(i, 7)) % 170, 7 + 7 * rnd(i, 8), 'mustard', .7 * leak) for i in range(34)]


@scene
def wall(s, u):
    dead, hard, sheet = s.cue('dead'), s.cue('hard'), s.cue('sheet'); just = s.cue('just'); g = out(u, just - .05, just + .45)
    shake = 16 * hit(u, just, .5); z = 1 + .55 * bump(u, dead - .8, s.line(1)[0] - .1, .5)
    with cam(z, lerp(W / 2, 1000, (z - 1) / .55), H / 2 - 160 * (z - 1) / .55 + shake):
        skin(u, g)
        for i, (x, y) in enumerate(((838, 306), (1074, 306), (956, 280), (1192, 280), (720, 280))):          # the dead ones
            k = ease(u, dead - .1 + i * .08, dead + .2 + i * .08)
            if k and not (g and 760 < x < 1160): [line([(x + e * 24 - 8 * k, y - 8 * k * d), (x + e * 24 + 8 * k, y + 8 * k * d)], 4, 'navy', smooth=False) for e in (-1, 1) for d in (-1, 1)]; line([(x - 9, y + 8), (x + 9, y + 8)], 3, 'navy')
        a = u - hard - .1                                    # an arrow finds this out
        if 0 < a < 2.6: q = min(1, a / .3); X, Y = lerp(1560, 1086, q), lerp(20, 274, q); r = math.atan2(254, -474); wob = .2 * math.exp(-(a - .3) * 4) * math.sin(a * 40) if a > .3 else 0; line([(X, Y), (X + 210, Y - 112 + 120 * wob)], 9, 'brick', 1 - ramp(a, 2.2, 2.6), smooth=False); shape([(X + 190, Y - 118), (X + 250, Y - 160), (X + 262, Y - 118), (X + 214, Y - 92)], 'teal', 1 - ramp(a, 2.2, 2.6), smooth=False)
        n = s.line(1)[0]                                     # the guests are turned away
        for i in range(4):
            t = u - n + .1 - i * .28
            if t > 0: x = 330 + i * 130 + (i > 1) * 660; b = abs(math.cos(t * 4.2)) * math.exp(-t * .9); y = TOP - 62 - 150 * b if t > .374 else lerp(-120, TOP - 62, (t / .374) ** 2); q = at(x + 30 * t, y, .72, .5 * math.sin(t * 5) * math.exp(-t)); q.__enter__(); C.germ(i, mood='wide' if t < 1 else 'cross', case=i % 2 == 0); q.__exit__()
        p = inn(u, sheet - .1, just); back = ease(u, just + .35, just + 1.1)      # and then, a sheet of paper
        if u > sheet - .1:
            with at(960, lerp(-1000, 0, p) - 1300 * back, 1, .05 * (1 - p)): shape([(-560, -640), (560, -760), (60, 560), (6, 690), (-60, 540)], 'white', smooth=False, shade='sand', frm=(-100, -300), to=(500, 500)); [rect(-330 + 20 * i, -420 + i * 74, 560 - 70 * i, 14, 'grey', .5) for i in range(7)]


# ---------- inside the cut ----------
def cavern(u, dim=0.):
    ground('brick', 'wine', 1., (W / 2, 260), (W / 2 + 1150, 1000))
    shape([(-20, -20), (560, -20), (470, 190), (300, 430), (190, 700), (-20, 800)], 'wine', smooth=True, shade='black'); shape([(W + 20, -20), (1360, -20), (1450, 190), (1620, 430), (1730, 700), (W + 20, 800)], 'wine', shade='black')
    shape([(700, -20), (1220, -20), (1160, 90), (960, 130), (760, 90)], 'pale', .95)
    shape([(-20, 800), (300, 760), (700, 800), (1180, 762), (1600, 806), (W + 20, 770), (W + 20, H + 20), (-20, H + 20)], 'coral', shade='wine', frm=(0, 760), to=(0, 1060))
    for i in range(9): x = (i * 240 + u * 14) % 2100 - 90; line([(x, 850 + 14 * (i % 3)), (x + 60, 844 + 14 * (i % 3)), (x + 130, 852 + 14 * (i % 3))], 7, 'flesh', .5)
SPOTS = [(960, 690), (690, 700), (1230, 700), (460, 720), (1470, 716), (820, 560), (1100, 566), (580, 590), (1350, 590), (960, 440), (700, 446), (1220, 446), (330, 640), (1600, 640), (470, 480), (1450, 476), (840, 330), (1090, 330), (600, 330), (1330, 330)]


@scene
def germs(s, u):
    these, warm, wet, free, rel = s.cue('these'), s.cue('warm'), s.cue('wet'), s.cue('free'), s.cue('relatives'); z = 1 + .04 * u / s.dur
    with cam(z):
        cavern(u); ease_ = lambda i: ease(u, .2 + i * .5, 1.7 + i * .5)
        shape([(930, -20), (1016, -20), (1010, 180), (980, 250), (940, 180)], 'paper', 1, smooth=False, shade='sand')          # the paper is still there, as a gangplank
        for i in range(3):
            k = ease_(i); x0, y0 = SPOTS[i]; x = lerp(975, x0, ease(k, .45, 1)); y = lerp(-90, y0, k)
            sit = u > rel - 1.5
            with at(x, y + 5 * math.sin(u * 3 + i), .95 + .1 * (i == 0), .06 * math.sin(u * 4 + i)): C.germ(i, look=((-1) ** i * .5, .2), walk=1. * (.02 < k < .98), case=not sit)
        for w, z_, x, y, t in (('WARM', '温暖', 420, 300, warm), ('WET', '湿润', 420, 420, wet), ('FREE FOOD', '管饭', 420, 540, free)):
            if u > t - .05: q = pop(u, t - .05); a = 1 - ease(u, rel - .5, rel - .1); at_ = at(x, y, q, -.05, a=a) if a < 1 else at(x, y, q, -.05); at_.__enter__(); rect(-190, -50, 380, 100, 'cream', shade='sand', sa=.5); text(w, -165, 26, 70, 'brick', al='l'); text(z_, 165, 22, 48, 'teal', al='r', f='zhead'); at_.__exit__()
        inv = s.line(1)[0] + s.lines[1]['caps'][2]['start'] - s.lines[1]['start'] if len(s.lines[1]['caps']) > 2 else rel
        for i in range(3, 20):
            t = rel - .9 + (i - 3) ** .72 * .26; q = pop(u, t, .35)
            if q > 0: x, y = SPOTS[i]; src = SPOTS[i % 3 if i < 6 else i - 5]; m = out(u, t, t + .4); at_ = at(lerp(src[0], x, m), lerp(src[1], y, m) + 6 * math.sin(u * 3 + i), .78 * q, .08 * math.sin(u * 5 + i)); at_.__enter__(); C.germ(i, look=(rnd(i) * 2 - 1, .2), case=i % 3 == 0, hat=i % 4 != 1); at_.__exit__()
        C.badge('BACTERIA', '细菌', 1560, 300, out(u, these + .3, these + .6) * (1 - ease(u, rel - 1, rel - .7)), 'moss')


@scene
def platelets(s, u):
    first, crumbs, jump, stick, good = s.cue('platelets'), s.cue('crumbs'), s.cue('jump'), s.cue('stick'), s.cue('good'); g = 1.
    with cam(1.25, W / 2, 470):
        skin(u, g, sky=('pale', 'sky'))
        for i in range(12):                                  # blood on its way out, until it can't be
            t = (u * .8 + i / 12) % 1; k = 1 - ease(u, jump + .3, stick + .4)
            if k > .02: at_ = at(960 + 70 * math.sin(i * 2.2 + t * 3) * (.4 + t), lerp(700, 190, t), .55 * k); at_.__enter__(); C.redcell(u * 2 + i); at_.__exit__()
        with clip(wedge(g)):
            n = 0
            for r in range(9):
                y = 670 - r * 52; w = 70 + (670 - y) * .33; m = max(1, int(w * 2 / 62))
                for i in range(m):
                    n += 1; t = jump - .25 + n * .035; q = ramp(u, t, t + .34)
                    if q > 0: x = 960 - w + (i + .5) * 2 * w / m; at_ = at(x + 200 * (1 - q) * math.cos(n), lerp(y - 420, y, q * q), .95, 5 * (1 - q) + .5 * math.sin(n)); at_.__enter__(); C.platelet(n, 'shut' if u > stick else 'cross'); at_.__exit__()
            if u > stick - .1:                               # threads
                for i in range(15): y = 250 + i * 30; line([(700, y + 30 * math.sin(i * 2)), (960, y + 40 * math.sin(i)), (1220, y - 30 * math.sin(i * 1.4))], 5, 'cream', .85, prog=ramp(u, stick - .1 + i * .03, stick + .4 + i * .03))
        for i in range(5):                                   # the volunteers, on parade before the jump
            k = out(u, first - .3 + i * .12, first + .3 + i * .12); q = 1 - ramp(u, jump - .2 + i * .06, jump + .1 + i * .06)
            if k > 0 and q > 0: at_ = at(lerp(1900, 1190 + i * 96, k), TOP - 56 - 60 * math.sin((1 - q) * math.pi) - 9 * abs(math.sin(u * 7 + i)), 1. * q ** .3, .1 * math.sin(u * 7 + i)); at_.__enter__(); C.platelet(i + 50); at_.__exit__()
    C.badge('PLATELETS', '血小板', 420, 190, out(u, first, first + .3), 'navy'); C.badge('CRUMBS', '碎屑', 420, 330, out(u, crumbs - .1, crumbs + .2) * (1 - ease(u, jump - .3, jump)), 'brick')
    k = pop(u, s.line(1)[0] + .3, .4)                        # the plan
    if k > 0:
        with at(1560, 330, k, .04): rect(-226, -206, 460, 420, 'black', .28); rect(-234, -214, 460, 420, 'paper', shade='sand', sa=.5, frm=(0, 0), to=(230, 260)); text('THE PLAN', -4, -140, 74, 'navy'); text('计划', -4, -96, 36, 'brick', f='zhead'); text('1  JUMP  跳', -190, -8, 66, 'teal', al='l', prog=ramp(u, jump - .1, jump + .2)); text('2  STICK  粘', -190, 82, 66, 'teal', al='l', prog=ramp(u, stick - .1, stick + .2)); C.stampmark('APPROVED', '同意', clamp((u - good) * 3), 'coral', 0, 152, -.10, 62)


# ---------- the first form ----------
def bell(x, y, r, ring=0.):
    with at(x, y, 1, .22 * math.sin(P.now * 60) * ring): dot(0, 0, r + 9, 'black', .3); dot(0, 0, r, 'coral'); P.c.drawCircle(0, 0, r, spray((-r * .3, -r * .4), (r * .9, r), 'brick')); dot(0, 0, r * .24, 'mustard')
    for i in range(3 if ring else 0): R = r + 30 + ((P.now * 160 + i * 60) % 180); P.c.drawCircle(x, y, R, P.skia.Paint(AntiAlias=True, Style=P.skia.Paint.kStroke_Style, StrokeWidth=9, Color=P.col('coral', ring * (1 - (R - r - 30) / 180))))
def cone(x, y, k=1.): shape([(x - 34 * k, y), (x - 9 * k, y - 84 * k), (x + 9 * k, y - 84 * k), (x + 34 * k, y)], 'coral', smooth=False); shape([(x - 23 * k, y - 30 * k), (x - 17 * k, y - 52 * k), (x + 17 * k, y - 52 * k), (x + 23 * k, y - 30 * k)], 'cream', smooth=False); rect(x - 44 * k, y - 6, 88 * k, 12, 'brick')
def roadsign(x, y, k):
    if k <= 0: return
    with at(x, y, k): rect(-8, 0, 16, 190, 'grey'); shape([(0, -190), (170, 60), (-170, 60)], 'coral', smooth=False); shape([(0, -140), (126, 38), (-126, 38)], 'cream', smooth=False); dot(-14, -60, 15, 'navy'); line([(-14, -42), (-4, -6), (-34, 26)], 13, 'navy'); line([(-4, -6), (22, 26)], 13, 'navy'); line([(-12, -34), (32, -8), (50, 24)], 9, 'navy'); shape([(36, 26), (92, 26), (64, -4)], 'navy', smooth=False)


@scene
def mast(s, u):
    f1 = s.line(1)[0]; pull = s.cue('hits') + .25; L3 = s.line(3)[0]; wide, leak = s.cue('widen'), s.cue('leak'); isnt, works = s.cue('isnt'), s.cue('roadworks'); ring = ramp(u, pull, pull + .1) * (1 - ease(u, L3 + .8, L3 + 1.6)); W2 = ease(u, L3 - .1, L3 + .5)
    if W2 < 1:                                               # the office by the hole
        sh = 10 * ring
        with cam(1 + .03 * ring, W / 2 + sh * math.sin(u * 70), H / 2 + sh * math.cos(u * 57)):
            ground('sand', 'amber', .8); shape([(-20, -20), (330, -20), (250, 260), (300, 560), (220, 820), (-20, 860)], 'blush', shade='brick'); shape([(-20, 330), (170, 370), (215, 470), (170, 570), (-20, 610)], 'wine', shade='black'); text('HOLE', 90, 480, 70, 'cream', .9); text('洞', 90, 530, 40, 'mustard', f='zhead')
            [P.c.drawPaint(P.fill('coral', .22 * ring * (math.sin(u * 14) > 0)))]
            rect(-20, 850, W + 40, 260, 'brick', shade='wine'); at_ = at(680, 640 + 5 * math.sin(u * 2), 1.75); at_.__enter__(); C.mast('wide' if ring else 'happy' if u < f1 - 1.4 else 'ok', (-.9 if u < s.cue('waiting') else .8, .1 if u < f1 - 2 else .4), talk=.8 * ring); at_.__exit__()
            rect(360, 790, 760, 44, 'plum', shade='wine'); rect(400, 834, 40, 260, 'wine'); rect(1040, 834, 40, 260, 'wine'); C.paperstack(990, 790, 5, 150, 3)
            line([(790, 700), (880, 740 + 8 * math.sin(u * 22) * bump(u, s.cue('fills') - .2, f1 - .2)), (930, 770)], 34, 'plum')
            line([(560, 640), (430, lerp(620, 520, ease(u, pull - .4, pull - .1)) + 90 * ramp(u, pull - .06, pull)), (330, lerp(640, 330, ease(u, pull - .4, pull - .1)) + 130 * ramp(u, pull - .06, pull))], 34, 'plum') if u > pull - .5 else None
            rect(306, 230, 50, 200, 'navy', r=8); y = 300 + 110 * ramp(u, pull - .06, pull); rect(290, y, 82, 34, 'coral', r=8); bell(331, 150, 62, ring)
            C.badge('MAST CELL', '肥大细胞', 760, 200, out(u, s.cue('mast') - .1, s.cue('mast') + .25), 'plum')
            k = out(u, s.cue('fills') - .5, s.cue('fills') + .1)
            with at(lerp(2300, 1460, k), 470, 1.08, .03): C.form('FORM 1', 'NOTIFICATION OF A HOLE', '破洞通知单', fillin=ramp(u, s.cue('fills') + .1, f1 + 1.4), stampt=('URGENT', '紧急', clamp((u - f1 - 2.0) * 3)))
    if W2 > 0:                                               # what the alarm does
        P.c.save(); P.c.clipPath(disc(W / 2, 420, 1250 * W2), P.skia.ClipOp.kIntersect, True); w = ease(u, wide - .1, wide + 1.2)
        with cam(1.12, W / 2, 610):
            skin(u, 0, w, ease(u, leak - .1, leak + .5), 1 + .3 * w, sky=('sand', 'amber'), red=w)
            for i in range(46):                              # histamine, spreading from the left
                t = (u - L3) * 330 - i * 26
                if t > 0 and u < isnt + .5: q = rnd(i, 1) * 1.5 - .4; x, y = 60 + t * math.cos(q), 470 + t * math.sin(q); y < 900 and x < 2000 and dot(x, y, 10 + 5 * rnd(i, 3), 'mustard', .95)
            q = ease(u, isnt, isnt + .4)
            if q > 0: [cone(x, VES - 74, pop(u, isnt + i * .1)) for i, x in enumerate((560, 700, 1220, 1360))]; roadsign(960, VES - 250, pop(u, works - .25, .45))
            if q > 0:
                for i, x in enumerate((830, 1100)):
                    if u > works - .1 + i * .2: at_ = at(x, VES - 120, .95 * pop(u, works - .1 + i * .2)); at_.__enter__(); C.redcell(.2); C.eyes(0, -4, 17, 6, seed=i); shape([(-48, -30), (-30, -66), (30, -66), (48, -30)], 'mustard'); rect(-60, -34, 120, 10, 'mustard', r=5); at_.__exit__()
        k = ease(u, leak + .2, leak + .8) * (1 - ease(u, isnt - .1, isnt + .2))
        if k > 0:
            with at(1220, 270, .86, a=k):
                rect(-380, -230, 1100, 400, 'deep', .94, r=14); at_ = at(-190, -50, .95); at_.__enter__(); P.c.save(); P.c.clipRect(P.skia.Rect.MakeXYWH(-190, -180, 1130, 390)); hand(1, 0, ease(u, s.cue('swollen') - .3, s.cue('swollen') + .5)); P.c.restore(); at_.__exit__()
                for i, (en, zh, x) in enumerate((('red', '红', -290), ('warm', '热', -70), ('swollen', '肿', 190), ('sore', '痛', 470))): q = pop(u, s.cue(en) - .05); q > 0 and text(en.upper(), x, 142, 64 * q, 'coral', al='c'); q > 0 and text(zh, x + P.tw(en.upper(), 64) / 2 + 34, 138, 48 * q, 'mustard', f='zhead')
        if u > works: C.badge('ROADWORKS', '道路施工', 1560, 190, out(u, works, works + .3), 'coral')
        P.c.restore()


# ---------- the soldiers ----------
def road(u, y=700, flow=1.):
    ground('brick', 'wine', .9, (W / 2, 200), (W / 2, 1150), False); shape([(-20, 90), (480, 130), (960, 96), (1440, 134), (W + 20, 92), (W + 20, -20), (-20, -20)], 'wine', shade='black'); rect(-20, y, W + 40, 420, 'coral', shade='brick', frm=(0, y), to=(0, 1080)); rect(-20, y, W + 40, 12, 'wine', .5)
    for i in range(7): x = (i * 330 - u * 0 * flow) % 2310 - 150; rect(x, y + 70, 170, 14, 'flesh', .55)
    for i in range(10): at_ = at((i * 230 + u * 90 * flow) % 2200 - 120, 200 + 70 * rnd(i, 3), .5); at_.__enter__(); C.redcell(u + i); at_.__exit__()


@scene
def neutro(s, u):
    A, B, D = s.line(1)[0] - .15, s.line(2)[0] - .15, s.line(3)[0] - .15; n = s.cue('neutrophils')
    if u < A:
        road(u)
        for r in range(2):
            for i in range(8): x = -260 + u * 330 - i * 235 + r * 118 + 700; at_ = at(x, 600 + r * 120, .95 + .12 * r); at_.__enter__(); shadow(0, 128, 74); C.neutrophil(i + 9 * r, 'cross' if i % 3 else 'ok', (.9, 0), walk=1.); at_.__exit__()
        C.badge('NEUTROPHILS', '中性粒细胞', 1560, 260, out(u, n - .1, n + .2), 'teal')
    elif u < B:                                              # the recruitment poster, the training and the career
        v = u - A; ground('teal', 'sea'); rays(500, 400, 'cream', .08, 14, v * .15); tr, car = s.cue('training'), s.cue('career')
        with at(500, 420, 1.1): line([(-300, 60), (300, -60)], 120, 'paper'); [dot(x, y, 74, 'paper') for x, y in ((-320, 20), (-290, 110), (320, -110), (290, -20))]; line([(-190, 38), (190, -38)], 58, 'coral')
        for i in range(12): t = (v * .55 + i / 12) % 1; at_ = at(lerp(500, 820 + 80 * rnd(i, 2), t), 420 + 60 * math.sin(i) + 420 * t * t - 180 * t, .30 + .25 * t, t * 2); at_.__enter__(); C.neutrophil(i, 'happy'); at_.__exit__()
        num = f'{int(1e11 * out(v, .2, 2.6)):,}'; rect(150, 660, 760, 170, 'deep', .9, r=8); text(num, 530, 752, 92, 'mustard'); text('NEUTROPHILS A DAY  每天', 530, 810, 34, 'cream', f='zh')
        k = pop(u, tr - .1)
        if k > 0:
            with at(1400, 260, k): rect(-370, -150, 740, 290, 'paper', shade='sand', sa=.5); rect(-370, -150, 740, 76, 'coral'); text('TRAINING', -340, -94, 62, 'cream', al='l'); text('培训', 340, -98, 44, 'cream', al='r', f='zhead'); [(rect(-338 + i * 98, -50, 86, 150, 'sand', .7), text('一二三四五六日'[i], -295 + i * 98, -10, 34, 'navy', f='zhead'), u > tr + .2 + i * .13 and line([(-322 + i * 98, 46), (-300 + i * 98, 74), (-268 + i * 98, 16)], 11, 'teal', smooth=False)) for i in range(7)]
        k = pop(u, car - .1)
        if k > 0:
            m = ramp(u, car + .2, s.cue('shorter') + .4)
            with at(1400, 610, k): rect(-370, -150, 740, 290, 'paper', shade='sand', sa=.5); rect(-370, -150, 740, 76, 'brick'); text('CAREER', -340, -94, 62, 'cream', al='l'); text('职业生涯', 340, -98, 44, 'cream', al='r', f='zhead')
            with at(1400, 610, k):
                h = 120 * (1 - .82 * m); line([(-250, 116), (-150, 116)], 16, 'amber'); rect(-216, 108 - h, 32, h, 'cream', shade='sand'); shape([(-200, 62 - h), (-184, 92 - h), (-200, 106 - h), (-216, 92 - h)], 'mustard'); at_ = at(60, 60, .62); at_.__enter__(); C.neutrophil(3, 'wide' if m > .5 else 'happy', (-1, 0)); at_.__exit__(); text('NOT LONG', 240, 40, 70, 'brick', ramp(m, .75, .95)); text('不长', 240, 92, 44, 'brick', ramp(m, .75, .95), f='zhead')
    elif u < D:                                              # the fight
        sw, po, net = s.cue('swallow'), s.cue('poison'), s.cue('throw'); cavern(u)
        def en(x, y, k, i, mood='wide', r=0.): q = at(x, y, k, r); q.__enter__(); C.germ(i, mood=mood, case=False, hat=False); q.__exit__()
        q = ease(u, sw - .1, sw + .5); at_ = at(420, 600, 1.45 + .12 * hit(u, sw + .5, .4)); at_.__enter__(); C.neutrophil(1, 'cross' if q < 1 else 'happy', (.8, 0), talk=(1.6 if q < 1 else 0)); at_.__exit__(); q < 1 and en(lerp(740, 420, q), lerp(600, 625, q), .9 * (1 - .75 * q), 1)
        q = ease(u, po - .1, po + .7); at_ = at(960, 610, 1.3); at_.__enter__(); C.neutrophil(2, 'cross', (.8, 0)); line([(80, 20), (120, 6)], 26, 'cream'); rect(110, -14, 60, 34, 'navy', r=5); at_.__exit__()
        [dot(1190 + 230 * ((u * 1.6 + i / 14) % 1), 610 + (rnd(i) - .5) * 150 * ((u * 1.6 + i / 14) % 1), 10 + 14 * ((u * 1.6 + i / 14) % 1), 'mustard', .8 * (1 - (u * 1.6 + i / 14) % 1)) for i in range(14) if po - .1 < u < net - .3]; en(1400, 610, .9, 2, 'shut' if q > .6 else 'wide', 1.6 * ease(q, .5, 1))
        if u > net - .4:
            k = out(u, net - .1, net + .7); [en(1180 + i * 150, 300 + 46 * (i % 2), .7, 4 + i, 'wide') for i in range(4)]
            with at(700, 330, 1.15): C.neutrophil(4, 'cross', (.9, 0), helmet=True)
            line([(780, 330), (lerp(800, 1130, k), 300)], 9, 'lilac')
            for i in range(9): line([(lerp(800, 1080 + i * 80, k), lerp(320, 190, k)), (lerp(800, 1070 + i * 82 + 14 * math.sin(u * 3 + i), k), lerp(320, 320, k)), (lerp(800, 1080 + i * 80, k), lerp(320, 440, k))], 7, 'lilac', .95)
            for i in range(4): line([(lerp(800, 1080 + j * 80, k), lerp(320, 200 + i * 78 + 13 * math.sin(j * 1.4 + u * 2), k)) for j in range(9)], 7, 'lilac', .95)
            C.badge('NET MADE OF DNA', 'DNA织成的网', 1400, 540, out(u, s.cue('dna') - .1, s.cue('dna') + .2), 'plum')
    else:                                                    # a moment of respect
        v = u - D; ground('mustard', 'coral', 1., (W / 2, 80), (W / 2, 900), False); dot(W / 2, 560, 250, 'cream', .75); shape([(-20, 740), (420, 640), (960, 600), (1500, 640), (W + 20, 740), (W + 20, H), (-20, H)], 'cream', shade='amber', frm=(0, 640), to=(0, 1080))
        for i in range(11):
            x = 200 + i * 152; y = 700 - 62 * math.cos((x - 960) / 760 * 1.4)
            with at(x, y, .8, .10 * math.sin(i * 2.3)): shape([(-84, 0), (-62, -56), (0, -76), (62, -56), (84, 0)], 'teal', shade='sea'); rect(-104, -8, 208, 15, 'sea', r=7)
        r = s.cue('respect'); q = ease(u, r - .7, r - .1)
        with at(960, 500, 1.25): C.neutrophil(7, 'shut' if q > .6 else 'tired', (0, .5), helmet=False)
        with at(lerp(960, 1085, q), lerp(500, 540, q), 1.25, .5 * q): shape([(-84, -36), (-62, -92), (0, -112), (62, -92), (84, -36)], 'teal', shade='sea'); rect(-104, -44, 208, 15, 'sea', r=7)
        C.badge('PUS', '脓液', 420, 260, out(u, s.cue('pus') - .1, s.cue('pus') + .2) * (1 - ease(u, r - .8, r - .4)), 'brick')


@scene
def macro(s, u):
    eats = [s.cue('eats', i) for i in range(3)]; big = s.cue('big'); b = s.cue('builders'); rep = s.cue('report'); end = s.line(3)[0]
    step = hit(u, .45, .4) + hit(u, .95, .4) + hit(u, 1.5, .5)
    with cam(1, W / 2, H / 2 + 14 * step):
        cavern(u); x = lerp(2250, 1080, out(u, .1, 1.7)); op = max([bump(u, t - .25, t + .75, .16) for t in eats] + [0]); chew = .16 * abs(math.sin(u * 13)) * (eats[0] < u < b - .3)
        fill_ = ease(u, b - .1, end - .3)                    # the wall goes up behind it
        if fill_ > 0:
            for r in range(6):
                for i in range(6):
                    q = pop(u, b - .1 + (r * 6 + i) * .05, .25); q > 0 and rect(150 + i * 92 + 46 * (r % 2) + 42 * (1 - q), 740 - r * 62 + 26 * (1 - q), 84 * q, 54 * q, ('flesh', 'blush')[(i + r) % 2], r=8, shade='coral', sa=.5)
            for i in range(3): at_ = at(210 + i * 210 + 30 * math.sin(u * 3 + i), 790 - 8 * abs(math.sin(u * 9 + i)), .62); at_.__enter__(); shape(jelly(76, 60 + i), 'flesh', shade='blush'); C.eyes(0, -6, 20, 8, (.3, -.6), i); shape([(-62, -34), (-40, -84), (40, -84), (62, -34)], 'mustard', shade='amber'); rect(-78, -40, 156, 13, 'amber', r=6); line([(66, 10), (110, -30 - 40 * abs(math.sin(u * 9 + i)))], 15, 'blush'); rect(92, -66 - 40 * abs(math.sin(u * 9 + i)), 44, 30, 'grey', r=3); at_.__exit__()
        with at(x, 560, 1.55 + .03 * step): C.macrophage('happy' if chew and not op else 'ok', (-.8, .4), max(op, chew), fork=1.)
        for i, t in enumerate(eats):                         # dinner arrives
            q = inn(u, t - .15, t + .5)
            if u > t - .5 and q < 1:
                for j in range(3):
                    X, Y = lerp(200 + j * 90, x + 12, q), lerp(420 + 110 * j, 600, q); at_ = at(X, Y, .9 * (1 - .7 * q), u * 4 + j); at_.__enter__(); (C.germ(j, hat=False, case=False, mood='wide') if i == 0 else C.neutrophil(j, 'shut') if i == 1 else shape([(-60, -30), (30, -44), (64, 6), (10, 40), (-52, 26)], 'flesh', smooth=False, shade='blush')); at_.__exit__()
        C.badge('MACROPHAGE', '巨噬细胞', 420, 200, out(u, s.cue('macrophage') - .1, s.cue('macrophage') + .2), 'teal'); C.badge('“BIG EATER”', '“大胃王”', 420, 336, out(u, s.cue('eater') - .3, s.cue('eater')) * (1 - ease(u, eats[0] - .3, eats[0])), 'brick')
        k = out(u, rep - .4, rep + .1)
        if k > 0:
            with at(1590, lerp(-500, 400, k), .92, -.05): C.form('FORM 2', 'INCIDENT REPORT', '事件报告', fillin=ramp(u, rep, rep + 1.2), stampt=('CLOSED', '结案', clamp((u - end - .5) * 3), 'teal'))


@scene
def theend(s, u):
    ex = s.line(0)[0]; more = s.line(1)[0]; up = ease(u, ex - .1, ex + .8)
    ground('deep', 'black', .9); shape([(0, 900), (560, 240), (1360, 240), (W, 900)], 'navy', smooth=False); shape([(560, 900), (820, 0), (1100, 0), (1360, 900)], 'mustard', .22, smooth=False); shape(ell(960, 800, 420, 66), 'mustard', .30)      # caught in a searchlight
    go = ease(u, ex + .7, s.cue('away') + .3)
    for i in range(3):
        fz = u > s.cue('away') + .2; at_ = at(lerp(-300, 760, go) + i * 200, 690 - (0 if fz else 16 * abs(math.sin(u * 8 + i))), 1.02, 0 if fz else .06 * math.sin(u * 8 + i)); at_.__enter__(); C.germ(i, mood='wide' if fz else 'ok', look=(0, 0) if fz else (.9, 0), walk=0 if fz else 1); at_.__exit__()
    for i in range(5):                                       # and down come the forms
        t = more + .05 + i * .30; q = inn(u, t - .22, t); k = u > t - .22
        if k: at_ = at(420 + i * 270, lerp(-700, 430 + 14 * hit(u, t, .3), q), .82, (-.12, .08, -.05, .11, -.07)[i]); at_.__enter__(); C.form(f'FORM {3 + i * 9}', ('SAMPLE OF INTRUDER', 'REQUEST FOR A MATCH', 'REQUEST FOR HEATING', 'SECOND SIGNATURE', 'LABEL ORDER')[i], ('入侵者样本', '配对申请', '供暖申请', '第二签名', '标签订单')[i], fillin=0); at_.__exit__()
    if up < 1:                                               # the card that says it's over
        with at(0, -1150 * up):
            ground('teal', 'deep'); rays(W / 2, 470, 'cream', .10, 16, u * .1); d = pop(u, .3, .5); rect(-20, 1070, W + 40, 60, 'black', .5)
            with at(W / 2, 470, d): rect(-520, -230, 1040, 440, 'deep', .5, r=6); text('THE END', 0, 60, 300, 'cream', sp=10); text('剧 终', 0, 170, 96, 'mustard', f='zhead')

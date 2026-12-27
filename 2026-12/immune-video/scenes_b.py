"""The shots from the courier to the archive."""
import math
import poster as P, cells as C
from poster import W, H, at, blend, box, bump, cam, clamp, clip, disc, dot, ease, ell, ground, hit, inn, jelly, lerp, line, noise, out, pop, ramp, rays, rect, rnd, shadow, shape, spray, star, text
from scenes import scene, clock
from scenes_a import cavern, hand


def put(fn, x, y, k=1., r=0., f=1, a=1., **kw):
    with at(x, y, k, r, f, a=a): fn(**kw)
def corridor(u, tone='teal', door=True):
    """An office corridor in one-point perspective."""
    ground(tone, 'deep', .8, (W / 2, 420), (W / 2 + 1200, 1000)); shape([(-20, -20), (620, 250), (620, 640), (-20, 900)], blend(tone, 'sea', .6), smooth=False, shade='deep'); shape([(W + 20, -20), (1300, 250), (1300, 640), (W + 20, 900)], blend(tone, 'sea', .6), smooth=False, shade='deep')
    shape([(-20, H + 20), (-20, 880), (620, 640), (1300, 640), (W + 20, 880), (W + 20, H + 20)], 'sand', smooth=False, shade='brick', frm=(W / 2, 700), to=(W / 2, 1080)); rect(620, 250, 680, 390, blend(tone, 'cream', .10)); shape([(-20, -20), (W + 20, -20), (1300, 250), (620, 250)], 'deep', smooth=False)
    for i in range(3): k = .35 + i * .5; shape([(W / 2 - 110 * k, 240 - 130 * k + 20), (W / 2 + 110 * k, 240 - 130 * k + 20), (W / 2 + 130 * k, 226 - 130 * k + 20), (W / 2 - 130 * k, 226 - 130 * k + 20)], 'cream', .85, smooth=False)


@scene
def courier(s, u):
    fight, samples, eats, tears, pins, leaves = (s.cue(w) for w in ('fight', 'samples', 'eats', 'tears', 'pins', 'leaves')); lead = s.line(2)[0] - .15; office = s.line(3)[0] - .2
    if u < lead:
        cavern(u); shape(ell(1490, 800, 190, 44), 'black'); shape(ell(1490, 800, 190, 44), 'deep', .4); text('DRAIN', 1560, 640, 60, 'cream'); text('下水道', 1560, 690, 40, 'mustard', f='zhead'); shape([(1540, 706), (1580, 706), (1560, 738)], 'mustard', smooth=False)
        go = ease(u, leaves - .1, leaves + .9); q = inn(u, leaves + .75, leaves + 1.2); x = lerp(lerp(-250, 820, out(u, .1, 1.5)), 1490, go); y = 560 - 120 * math.sin(go * math.pi) + 420 * q
        e = inn(u, eats, eats + .45)
        for i in range(3):
            if i == 0 and e >= 1: continue
            X, Y = 1080 + i * 122, 716 - (i % 2) * 40; X, Y = (lerp(X, x, e), lerp(Y, 570, e)) if i == 0 else (X + 900 * ease(u, eats + .1, eats + 1.4), Y); put(C.germ, X, Y, .72 * (1 - .75 * e if i == 0 else 1), .08 * math.sin(u * 5 + i), mood='wide' if u > eats - .5 else 'ok', case=i > 0, look=(-1, 0), walk=1. if i and u > eats else 0)
        st = ease(u, tears, tears + .4); pn = ease(u, pins, pins + .35)
        with clip(box(-50, -50, W + 100, 852) if q > 0 else box(-50, -50, W + 100, H + 100)):
            with at(x, y, 1.5 + .1 * hit(u, eats + .45, .4), .04 * math.sin(u * 3)): C.dendritic('happy' if u > tears else 'ok', (.8 if u < eats else 0, .3), badge=pop(u, pins + .1, .35), walk=go * (1 - q), talk=1.6 * bump(u, eats - .1, eats + .5, .1), hold=st * (1 - pn))
        C.badge('DENDRITIC CELL', '树突状细胞', 420, 210, out(u, .9, 1.2), 'navy')
        k = bump(u, fight - .1, samples + 1.1, .25)
        if k > 0: put(lambda: (rect(-250, -90, 500, 180, 'cream', shade='sand', sa=.5), text('FIGHTING', -220, -16, 62, 'navy', al='l'), text('SAMPLES', -220, 62, 62, 'navy', al='l'), [rect(150, y, 56, 56, 'sand') for y in (-68, 10)], u > fight + .1 and [line([(158, -60), (198, -20)], 9, 'coral', smooth=False), line([(198, -60), (158, -20)], 9, 'coral', smooth=False)], u > samples + .1 and line([(158, 38), (174, 58), (204, 14)], 9, 'teal', smooth=False)), 420, 390, k)
    elif u < office + .1:
        v = u - lead; ground('sky', 'teal', .8); rays(1500, 200, 'cream', .16, 16, v * .05); el, ar = s.cue('elbow') - lead, s.cue('armpit') - lead
        shape([(1560, 1100), (1500, 520), (1540, 280), (1700, 160), (W + 40, 120), (W + 40, 1100)], 'flesh', shade='blush'); pts = [(330, 640), (640, 560), (960, 640), (1290, 470), (1600, 380)]
        line([(420, 640), (960, 660)], 118, 'flesh'); line([(960, 660), (1620, 330)], 158, 'flesh'); line([(1000, 700), (1040, 716)], 5, 'blush'); shape([(330, 580), (420, 570), (440, 700), (330, 710), (270, 670), (280, 610)], 'flesh', shade='blush')
        for i, (a, b) in enumerate(((588, 146), (624, 150), (660, 160), (692, 190))): line([(300, a + 16), (b, a - 10 + i * 6)], 32, 'flesh')
        line([(330, 690), (290, 752)], 34, 'flesh'); route = [(150, 584), (300, 606), (440, 636), (700, 640), (960, 655), (1180, 560), (1400, 440), (1600, 372)]; line(route, 15, 'teal', prog=ease(v, .1, max(.6, ar - .2))); dot(150, 584, 15, 'coral')
        for (x, y), t, en, zh in (((968, 650), el, 'ELBOW', '手肘'), ((1600, 372), ar, 'ARMPIT', '腋窝')):
            k = pop(v, t - .15); [shape(ell(x + dx * k, y + dy * k, 25 * k, 19 * k), 'mustard', shade='amber') for dx, dy in ((0, 0), (34, 20), (-28, 26), (12, -30))]; C.badge(en, zh, x, y - 150, out(v, t - .1, t + .2), 'navy')
        k = ease(v, .3, ar - .1) * (len(route) - 1); i = min(int(k), len(route) - 2); q = k - i; put(C.dendritic, lerp(route[i][0], route[i + 1][0], q), lerp(route[i][1], route[i + 1][1], q) - 46, .42, .1 * math.sin(u * 9), walk=1)
    else:
        v = u - office; op = ease(v, .45, 1.2); ground('teal', 'deep'); rect(-20, 760, W + 40, 340, 'sand', shade='brick', frm=(0, 760), to=(0, 1080)); z = 1 + .10 * v
        with cam(z, W / 2, 470):
            rect(690, 170, 540, 610, 'deep'); rect(716, 196, 488, 584, 'mustard'); shape([(716, 780), (1204, 780), (1500, 1100), (420, 1100)], 'mustard', .35 * op, smooth=False); [put(C.tcell, 800 + i * 110, 640 + 20 * (i % 2), .5, kind=C.KEYS[i], seed=i, paper=False, a=op) if op < 1 else put(C.tcell, 800 + i * 110, 640 + 20 * (i % 2), .5, kind=C.KEYS[i], seed=i, paper=False) for i in range(4) if op > 0]
            w = 488 * (1 - .86 * op); rect(716, 196, w, 584, 'brick', shade='wine'); w > 200 and [rect(716 + w * .14, 240, w * .72, 250, 'pale', .85), text('OFFICE', 716 + w / 2, 372, 96 * w / 488, 'navy'), text('办公室', 716 + w / 2, 436, 52 * w / 488, 'brick', f='zhead')]; dot(716 + w - 26 * w / 488, 540, 15, 'mustard')
            rect(740, 60, 440, 86, 'navy', r=6); text('LYMPH NODE', 860 + 30, 122, 58, 'cream'); text('淋巴结', 1100, 118, 40, 'mustard', f='zhead'); put(C.dendritic, lerp(520, 640, ease(v, 0, .6)), 650, 1.0, walk=1 - op)


GEN = [(1, 1), (2, 1), (2, 2), (4, 2), (4, 4), (8, 4), (8, 8), (16, 8), (24, 12), (32, 16), (40, 20)]
@scene
def hiring(s, u):
    one, two, four, few, thou, right = s.cue('one', 1) if len([1 for w in s.words if w[0] == 'one']) > 2 else s.cue('becomes'), s.cue('two'), s.cue('four'), s.cue('few'), s.cue('thousands'), s.cue('right')
    days, ill = s.line(1)[0], s.cue('ill'); slow, hire = s.line(2)[0], s.cue('hiring')
    ts = [-9, two - .1, four - .1, four + .75, four + 1.35] + [lerp(few, thou + .5, i / 5) for i in range(6)]; g = sum(u > t for t in ts) - 1; k = ease(u, ts[g], ts[g] + .28) if g else 1.
    ground('teal', 'deep'); rays(W / 2, 420, 'mustard', .13, 18, u * .08); m, n = GEN[g]; pm, pn = GEN[max(g - 1, 0)]; cell = min(1300 / m, 700 / n, 330); back = 1 - .72 * ease(u, days - .3, days + .2)
    with at(W / 2, 440, 1, a=back) if back < 1 else at(W / 2, 440):
        for j in range(n):
            for i in range(m):
                x1, y1 = (i - (m - 1) / 2) * cell, (j - (n - 1) / 2) * cell; pc = min(1300 / pm, 700 / pn, 330); x0, y0 = (i * pm // m - (pm - 1) / 2) * pc, (j * pn // n - (pn - 1) / 2) * pc; x, y = lerp(x0, x1, k), lerp(y0, y1, k); q = cell / 300 * lerp(pc / cell, 1, k) if g else 1.05
                if g < 6: put(C.tcell, x, y + 26 * q, q, .05 * math.sin(u * 6 + i + j), kind='star', mood='happy' if u > right else 'ok', seed=i + 8 * j, arm=ease(u, right - .2, right + .2))
                else: r = cell * .36; dot(x, y, r, 'sky'); C.key('star', x, y, r * .55, 'moss')
    k = ease(u, days - .1, days + .4) * (1 - ease(u, slow - .1, slow + .3))
    if k > 0:                                                # a week of it
        with at(W / 2, 330, 1, a=k) if k < 1 else at(W / 2, 330):
            for i in range(7):
                q = pop(u, days + i * .16); on = 3 <= i
                if q > 0: put(lambda: (rect(-96, -110, 206, 236, 'black', .25), rect(-104, -118, 206, 236, 'paper', shade='sand', sa=.5), rect(-104, -118, 206, 54, 'coral' if on else 'teal'), text('DAY', 0, -76, 42, 'cream'), text(str(i + 1), 0, 70, 150, 'brick' if on else 'navy')), (i - 3) * 232, 0, q)
        q = out(u, ill - .7, ill - .2) * k
        if q > 0:                                            # someone in bed
            with at(W / 2, lerp(1100, 660, q)): rect(-420, 20, 840, 120, 'brick', shade='wine'); rect(-440, -110, 36, 270, 'wine', r=8); rect(410, -30, 32, 190, 'wine', r=8); shape(ell(-290, -8, 116, 50), 'paper', shade='sand'); shape(ell(-280, -46, 62, 66), 'flesh', shade='blush'); C.eyes(-276, -50, 21, 6.5, seed=3, mood='tired', lid='flesh'); C.mouth(-276, -16, 13, -5); line([(-262, -14), (-196, -48)], 9, 'cream'); dot(-196, -48, 8, 'coral'); shape([(-215, 26), (-160, -46), (120, -70 + 5 * math.sin(u * 2)), (390, -30), (404, 60), (-215, 70)], 'navy', shade='deep'); [line([(-120 + 130 * i, -48), (-140 + 130 * i, 50)], 12, 'mustard', .8) for i in range(4)]
    q = pop(u, hire - .15, .4)
    if q > 0: put(lambda: (rect(-470, -170, 960, 360, 'black', .3), rect(-480, -180, 960, 360, 'coral', shade='brick'), rect(-456, -156, 912, 312, 'cream', shade='sand', sa=.5), text('NOW HIRING', 0, 50, 200, 'brick'), text('正在招人', 0, 130, 74, 'navy', f='zhead')), W / 2, 420, q, -.05)


@scene
def fever(s, u):
    writes, more, up, shiver, cold = s.cue('writes'), s.cue('heating'), s.cue('turns'), s.cue('shiver'), s.cue('cold'); L2 = s.line(2)[0]; isnt, man = s.cue('isnt'), s.cue('management'); hot = ease(u, up + .3, up + 1.4)
    ground(blend('plum', 'brick', .8 * hot), 'deep', .85); rect(-20, 780, W + 40, 320, 'wine', shade='black', frm=(0, 780), to=(0, 1080))
    jit = 5 * math.sin(u * 58) * ease(u, shiver, shiver + .2) * (1 - ease(u, L2, L2 + .3))
    with at(600 + jit, 470 + 5 * math.sin(u * 1.6), 1.25):   # the brain, in charge
        lobe = [(-190, 40), (-210, -60), (-140, -150), (-40, -178), (70, -170), (170, -120), (214, -20), (190, 70), (90, 104), (-60, 108), (-150, 96)]; shape([(x * (1 + .012 * math.sin(u * 2 + i)), y * (1 + .012 * math.sin(u * 2 + i))) for i, (x, y) in enumerate(lobe)], 'blush', shade='brick')
        for q in ([(-150, -70), (-100, -110), (-60, -70), (-110, -40)], [(-20, -140), (20, -100), (70, -130)], [(100, -90), (150, -60), (120, -20), (170, 10)], [(-170, 20), (-130, 40), (-140, 80)], [(40, -60), (80, -40), (60, -8)]): line(q, 9, 'brick', .75)
        C.eyes(-20, -10, 42, 13, (.9, -.1) if u < L2 else (0, .2), 60, 'ok' if u < man - .2 else 'cross', blink=True); C.mouth(-20, 44, 24, 6, .7 * bump(u, man - .1, man + .6, .1)); shape([(-60, 104), (20, 104), (4, 128), (-44, 128)], 'cream', smooth=False); shape([(-34, 126), (-6, 126), (8, 214), (-20, 240), (-48, 214)], 'coral', smooth=False, shade='brick')
        q = ease(u, up - .3, up); line([(170, 60), (lerp(230, 330, q), lerp(120, 0, q)), (lerp(250, 430, q), lerp(150, -20, q))], 30, 'blush')
    rect(1050, 160, 330, 440, 'black', .3); rect(1040, 150, 330, 440, 'cream', r=12, shade='sand', sa=.6); text('THERMOSTAT', 1205, 222, 50, 'navy'); text('恒温器', 1205, 262, 32, 'brick', f='zhead'); dot(1205, 400, 108, 'navy'); dot(1205, 400, 90, 'paper')
    for i in range(9): a = math.pi * (.8 + i * .175); line([(1205 + 72 * math.cos(a), 400 + 72 * math.sin(a)), (1205 + 86 * math.cos(a), 400 + 86 * math.sin(a))], 5, 'navy' if i < 5 else 'coral', smooth=False)
    a = math.pi * lerp(1.15, 1.85, hot); line([(1205, 400), (1205 + 62 * math.cos(a), 400 + 62 * math.sin(a))], 11, 'coral'); dot(1205, 400, 15, 'navy'); text(f'{lerp(37, 39, hot):.1f} °C', 1205, 566, 54, 'brick' if hot > .3 else 'navy', f='bold')
    k = out(u, writes - .1, more + .2)                        # the letter
    if k < 1 or u < up:
        with at(lerp(2150, 860, k), lerp(180, 640, k) - 160 * math.sin(k * math.pi), .55, .3 * (1 - k)): C.form('FORM 21', 'REQUEST FOR HEATING', '供暖申请', h=520, lines=4)
    q = pop(u, shiver - .5) * (1 - ease(u, L2 - .1, L2 + .2))
    if q > 0:                                                # the citizen
        with at(1640 + 7 * math.sin(u * 61), 600, 1.15 * q): shape([(-150, 220), (-140, 40), (-70, -20), (70, -20), (140, 40), (150, 220)], 'teal', shade='sea'); dot(0, -80, 82, 'flesh'); P.c.drawCircle(0, -80, 82, spray((-20, -110), (80, 0), 'coral')); shape([(-88, -100), (-60, -172), (30, -186), (88, -104), (40, -130), (-30, -126)], 'wine'); C.eyes(0, -82, 28, 8, seed=71, mood='wide'); rect(-28, -50, 56, 18, 'white', r=4); [line([(-28 + 8 * i, -50 + 9 * (i % 2)), (-20 + 8 * i, -50 + 9 * ((i + 1) % 2))], 3, 'navy', smooth=False) for i in range(7)]; line([(-84, 0), (0, 22), (84, 0)], 34, 'coral'); [line([(s_ * 178, y), (s_ * 196, y + 12), (s_ * 178, y + 24), (s_ * 196, y + 36)], 6, 'pale', smooth=False) for s_ in (-1, 1) for y in (-120, 20)]
        u > cold - .2 and text('冷 COLD', 1640, 380, 62 * pop(u, cold - .2), 'pale')
    C.badge('FEVER', '发烧', 1205, 690, out(u, s.cue('fever') - .1, s.cue('fever') + .2), 'navy')
    if u > isnt - .3:
        q = pop(u, isnt - .3); put(C.germ, 1640, 600, 1.35 * q, .05 * math.sin(u * 7), mood='wide' if u < man else 'happy', look=(-.6, 0), case=False); text('NOT ME', 1640, 440, 64, 'bile', bump(u, isnt + .1, man, .15)); text('不是我', 1640, 490, 40, 'cream', bump(u, isnt + .1, man, .15), f='zhead')
    q = out(u, man - .1, man + .2); q > 0 and put(lambda: (rect(-210, -44, 420, 96, 'mustard', shade='amber'), text('MANAGEMENT', -190, 24, 58, 'navy', al='l'), text('管理层', 190, 20, 38, 'brick', al='r', f='zhead')), 600, 810, q)


@scene
def bcell(s, u):
    fits, once, but, second = s.cue('fits'), s.cue('once'), s.line(1)[0], s.cue('signature'); joke, helper, app = s.line(2)[0], s.cue('helper'), s.line(3)[0]; corridor(u)
    b = s.cue('b')
    C.badge('B CELL', 'B细胞', 470, 200, out(u, b - .1, b + .2), 'plum'); k = pop(u, fits - .5, .5); red = ease(u, app, app + .3)
    with at(470, 560 + 6 * math.sin(u * 2), 1.5): C.bcell('star', 'happy' if u < but or u > app else 'tired', (.8, .1), piece=k)
    go = out(u, helper - .3, helper + 1.6); x = lerp(2150, 1590, go)       # the helper, with a pen
    if go > 0:
        sg = ease(u, app - 1.1, app - .8) * (1 - ease(u, app - .1, app + .2))
        with at(x, 640 - 10 * abs(math.sin(u * 9)) * (go < .98), 1.35): C.tcell('star', 'happy' if u > app else 'ok', (-.8, .1), 3, paper=False); line([(-70, 20), (-130 - 40 * sg, 0 - 50 * sg)], 17, 'sky'); line([(-126 - 40 * sg, 10 - 50 * sg), (-166 - 40 * sg, -24 - 50 * sg + 8 * math.sin(u * 30) * sg)], 10, 'coral')
        C.badge('HELPER T CELL', '辅助T细胞', 1610, 250, out(u, helper, helper + .3), 'brick')
    q = out(u, but - .5, but)
    if q > 0:
        with at(1010, lerp(1500, 440, q), 1.0 + .03 * hit(u, app + .1, .4)):
            C.form('FORM 30', 'START OF PRODUCTION', '开工许可', h=640, lines=2, fillin=1)
            for i, (en, zh) in enumerate((('1 · B CELL', 'B细胞'), ('2 · HELPER T CELL', '辅助T细胞'))):
                x0 = -200 + i * 216; bl = i == 1 and but < u < app - 1 and math.sin(u * 7) > 0; rect(x0 - 6, 128, 196, 100, 'coral' if bl else 'sand', .55 if bl else .35, r=4); line([(x0 + 6, 200), (x0 + 176, 200)], 3, 'navy', smooth=False); text(en, x0 + 92, 250, 27, 'navy'); text(zh, x0 + 92, 282, 25, 'brick', f='zhead')
                pr = 1. if i == 0 else ramp(u, app - 1.0, app - .3); line([(x0 + 20 + j * 9, 184 + (13 + 9 * rnd(j, i)) * math.sin(j * 1.5 + i)) for j in range(17)], 4.5, 'teal' if i == 0 else 'coral', prog=pr)
            C.stampmark('APPROVED', '批准', clamp((u - app) * 4), 'teal', 0, 30, -.14, 104)
    if joke - .1 < u < helper - .2: a = bump(u, joke, helper - .2, .2); text('NOT A JOKE', 1590, 420, 100, 'coral', a); text('这不是玩笑', 1590, 490, 54, 'cream', a, f='zhead')


def plant(x, y, k, u, on=1.):
    """The B cell as a factory; conveyor to the right."""
    with at(x, y, k):
        for i, cx in enumerate((-250, -160)):
            rect(cx, -430, 54, 260, 'brick', shade='wine'); rect(cx - 6, -430, 66, 22, 'wine')
            for j in range(5): t = (u * .45 + j / 5 + i * .1) % 1; dot(cx + 27 + 90 * t + 10 * math.sin(j + u), -450 - 170 * t, 20 + 44 * t, 'pale', .8 * (1 - t) * on)
        shape([(-320, 190), (-320, -170), (-190, -250), (-190, -170), (-60, -250), (-60, -170), (70, -250), (70, -170), (200, -250), (200, 190)], 'plum', smooth=False, shade='wine'); [rect(-290 + i * 118, 60, 78, 96, 'mustard', .9 if math.sin(u * 3 + i * 2) > -.6 else .5) for i in range(4)]
        with at(-60, -70, .82): C.bcell('star', 'happy', (.8, .3))


@scene
def factory(s, u):
    fac, anti, thou = s.cue('factory'), s.cue('antibodies'), s.cue('thousands'); A = s.line(1)[0] - .15; lab, B, this = s.cue('label'), s.line(2)[0] - .15, s.line(3)[0]
    if u < A:
        ground('mustard', 'coral', .95, (W / 2, 60), (W / 2, 1000), False); rect(-20, 770, W + 40, 330, 'wine', shade='black', frm=(0, 770), to=(0, 1080)); m = ease(u, fac - .5, fac)
        if m < 1: put(C.bcell, 520, 500, 1.5 * (1 - .3 * m), kind='star', mood='happy')
        if m > 0: plant(520, 580, 1.08 * pop(u, fac - .5, .6), u, ease(u, fac, fac + .5))
        on = ease(u, anti - .4, anti)
        if on > 0:
            rect(730, 690, 1250, 34, 'navy', r=16); [dot(760 + i * 110, 707, 13, 'grey') for i in range(12)]
            for i in range(14): t = (u * 1.5 + i) % 14 * 1.0; X = 700 + t * 106; X < 1960 and put(C.antibody, X, 622, .86 * on, .05 * math.sin(u * 8 + i))
        C.badge('ANTIBODIES', '抗体', 1400, 180, out(u, anti - .1, anti + .2), 'navy'); k = pop(u, thou - .15)
        if k > 0: put(lambda: (rect(-300, -86, 600, 180, 'deep', r=8), text(f'{int(1000 + 900 * rnd(int(u * 12))) + int(900 * ease(u, thou, thou + 1)):,}', 0, 14, 116, 'mustard'), text('PER SECOND  每秒', 0, 70, 34, 'cream', f='zh')), 1400, 400, k)
    elif u < B:
        v = u - A; ground('teal', 'deep'); rays(W / 2, 430, 'cream', .09, 16, v * .1); y_ = s.cue('y') - A
        with at(620, 430, 3.3 * pop(v, .1, .5), .06 * math.sin(v * 1.6)): C.antibody()
        text('Y', 1150, 560, 420, 'cream', ease(v, y_ - .1, y_ + .15) * (1 - ease(u, lab - .5, lab - .2)))
        for (x0, y0, x1, y1, en, zh, t) in ((760, 262, 1000, 230, 'FITS THE ENEMY', '与敌人对得上', lab - A - .1), (640, 600, 1000, 640, 'CALLS THE EATERS', '召唤大胃王', lab - A + .35)):
            k = ease(v, t, t + .3); line([(x0, y0), (x1 - 20, y1)], 6, 'mustard', prog=k, smooth=False); text(en, x1, y1 + 10, 78, 'cream', k, al='l'); text(zh, x1, y1 + 64, 46, 'mustard', k, al='l', f='zhead')
    else:
        v = u - B; cavern(u); cl = ease(v, 0, 1.4)
        for i in range(5):
            q = i * math.tau / 5 + .3; X, Y = 640 + 205 * math.cos(q) * lerp(1.5, 1, cl), 540 + 150 * math.sin(q) * lerp(1.3, 1, cl)
            with at(X, Y, .92, .3 * math.sin(i * 3 + u * (1 - cl) * 3)):
                C.germ(i, mood='wide' if cl > .6 else 'ok', hat=i % 2 == 0, case=False)
                for j in range(6):
                    a = j * math.tau / 6 + .4; d = lerp(420, 0, out(v, .1 + .13 * j + .08 * i, .6 + .13 * j + .08 * i))
                    if d < 415: put(C.antibody, (104 + d) * math.cos(a), (76 + d) * math.sin(a), .5, a - math.pi / 2 + math.pi)
        x = lerp(2300, 1440, out(u, this - 1.0, this)); op = ease(u, this + .1, this + .35) * (1 - ease(u, this + .85, this + 1.0))
        with at(x, 540, 1.5): C.macrophage('happy', (-.9, .2), op, fork=1)
        k = pop(u, this - .02, .3); k > 0 and [shape([(640 - 60 * k, 60 + 14 * math.sin(u * 12)), (640 + 60 * k, 60 + 14 * math.sin(u * 12)), (640 + 60 * k, 170 + 14 * math.sin(u * 12)), (640 + 120 * k, 170 + 14 * math.sin(u * 12)), (640, 290 + 14 * math.sin(u * 12)), (640 - 120 * k, 170 + 14 * math.sin(u * 12)), (640 - 60 * k, 170 + 14 * math.sin(u * 12))], 'mustard', smooth=False), text('THIS ONE', 960, 330, 110, 'cream'), text('吃这个', 960, 402, 60, 'mustard', f='zhead')]


@scene
def victory(s, u):
    A = s.line(1)[0] - .2; die, exp = s.cue('die'), s.cue('expensive'); D = s.line(2)[0] - .1; keep = s.cue('file')
    ground('cream', 'sand', .9); rays(W / 2, 600, 'coral', .13, 18, u * .07); rect(-20, 780, W + 40, 320, 'amber', shade='brick', frm=(0, 780), to=(0, 1080)); par = 1 - ease(u, A - .3, A + .2)
    for i in range(70 if u < A + 1 else 0): x = (rnd(i, 1) * W + 40 * math.sin(u * 2 + i)); y = ((rnd(i, 2) * 1100 + u * (150 + 120 * rnd(i, 3))) % 1150) - 60; put(lambda: rect(-9, -5, 18, 10, ('coral', 'mustard', 'plum', 'cream', 'brick')[i % 5], par), x, y, 1, u * 3 + i)
    if par > 0:
        with at(0, 500 * (1 - par)):
            text('VICTORY', W / 2, 250, 230, 'brick'); text('胜 利', W / 2, 350, 90, 'navy', f='zhead'); cast = [lambda: C.platelet(1, 'happy'), lambda: C.neutrophil(1, 'happy'), lambda: C.mast('happy'), lambda: C.macrophage('happy', fork=0), lambda: C.dendritic('happy'), lambda: C.tcell('star', 'happy', paper=False), lambda: C.bcell('star', 'happy')]
            for i, f in enumerate(cast): put(f, 180 + i * 262, 680 - 26 * abs(math.sin(u * 6 + i * .9)), .78 if i != 3 else .72)
    if u > A - .1:
        q = ease(u, A + .15, A + .75); mv = ease(u, D - .1, D + .6)
        for i in range(10):
            gone = i != 6; k = ease(u, die - .5 + i * .07, die + .3 + i * .07) if gone else 0; x, y = lerp(190 + i * 171, 640, mv if not gone else 0), 560 + (1 - q) * 500
            if k < 1: put(C.tcell, x, y - 60 * k, lerp(.86, 1.35, mv if not gone else 0), 0, a=1 - k, kind='star', mood='shut' if k > 0 else 'ok' if u < D else 'happy', seed=i, paper=not gone)
        k = pop(u, exp - .3) * (1 - ease(u, D - .2, D + .1))
        if k > 0: put(lambda: (rect(-230, -100, 460, 200, 'paper', shade='sand', sa=.5), text('WAGES', -200, -30, 62, 'navy', al='l'), text('工资', 200, -34, 42, 'brick', al='r', f='zhead'), line([(-200, 0), (200, 0)], 4, 'grey'), text('¥ $ € £', 0, 72, 70, 'coral', f='bold')), 1500, 250, k, .05)
        if u > D:
            C.cabinet(1010, 780, 210, 5, opened=2, k=ease(u, keep - .3, keep + .2)); C.badge('MEMORY CELL', '记忆细胞', 640, 200, out(u, s.cue('memory') - .1, s.cue('memory') + .2), 'navy')
            q = ease(u, keep - .5, keep + .2); a = 1 - ease(u, keep + .1, keep + .3); a > 0 and put(C.form, lerp(780, 1115, q), lerp(560, 470, q), .24, 0, no='FORM 30', title='THE FILE', zh='档案', shape_='star', a=a)


@scene
def archive(s, u):
    lived, nine, had = s.cue('lived'), s.line(1)[0], s.cue('had'); ninety = s.line(2)[0]; still = s.cue('still')
    A = s.cue('researchers') - .3; ground('deep', 'black', .8); dolly = ease(u, 0, 4) * .0
    if u < nine - .2 or u > ninety - .2:                      # the aisle, and the one drawer
        late = u > ninety - .2; v = u - ninety + .2 if late else u; z = 1 + (.04 * v if not late else .10 * ease(v, 0, 2))
        with cam(z, 960, 440):
            rect(-200, 830, W + 400, 400, 'navy', shade='black', frm=(0, 830), to=(0, 1080)); off = -v * 60 if not late else 0
            for i in range(-1, 9):
                x = 40 + i * 240 + (off % 240 if not late else 0); yr = 1910 + i * 2
                C.cabinet(x, 830, 214, 6, 'sea', 'deep', opened=2 if late and i == 4 else None, k=ease(v, .15, .9) if late and i == 4 else 0, labels=[str(1888 + i * 2 + j * 11) if not late else str(1918 + (i - 4) * 6 + (j - 2)) for j in range(6)])
            shape([(760, -40), (1300, -40), (1420, 860), (620, 860)], 'mustard', .13, smooth=False)
            if late:
                k = pop(u, still - .3, .5); k > 0 and [dot(1108, 330, 150 * k, 'mustard', .25), put(C.form, 1108, 330, .40 * k, .06 * math.sin(u * 2), no='1918', title='INFLUENZA', zh='流感', shape_='hex', lines=5)]; line([(1010, 410), (1040, 440), (1090, 432)], 3, 'pale', .5)
                with at(560, 650, 1.35): C.tcell('hex', 'happy', (.9, -.3), 8, paper=False); line([(-42, 10), (-30, 62), (0, 84), (30, 62), (42, 10), (0, 30)], 14, 'cream'); shape([(-40, 22), (0, 34), (40, 22), (26, 74), (0, 96), (-26, 74)], 'cream', shade='sand')
        if not late: a = ease(u, A, A + .4); P.c.drawPaint(P.fill('black', .62 * a)); text('2008', 960, 250, 260 * (.9 + .1 * a), 'cream', a); text('1918', 960, 560, 260, 'coral', ease(u, s.cue('influenza') - .1, s.cue('influenza') + .4)); text('INFLUENZA  大流感', 960, 640, 56, 'mustard', ease(u, s.cue('influenza') + .1, s.cue('influenza') + .5), f='zh')
        else: text('90 YEARS', 900, 128, 130, 'cream', ease(v, 0, .3)); text('九十年', 1190, 118, 74, 'mustard', ease(v, 0, .3), f='zhead')
    else:                                                    # thirty-two of them
        v = u - nine + .2; ground('wine', 'black', .8); hv = had - nine + .2
        for i in range(32):
            c_, r_ = i % 8, i // 8; x, y = 330 + c_ * 180, 170 + r_ * 185; k = pop(v, .05 + i * .035, .3)
            if k > 0:
                with at(x, y, .82 * k): dot(0, 0, 88, ('teal', 'plum', 'amber', 'sea')[(i * 7) % 4]); shape(ell(0, 74, 60, 34), ('coral', 'navy', 'sand')[i % 3]); shape(ell(0, -14, 54, 58), 'pale' if i % 3 else 'grey'); shape(ell(0, 0, 41, 47), ('flesh', '#c98a63', '#8d5a3c', '#f3cdb0')[(i * 3) % 4], shade='brick', sa=.35); C.eyes(0, -2, 16, 4.6, seed=i, mood='happy' if i % 4 == 0 else 'ok'); C.mouth(0, 22, 11, 5, lw=4)
                q = pop(v, hv + i * .02, .3); q > 0 and put(C.antibody, x + 58, y + 46, .40 * q, .2)
        text('32', 158, 480, 190, 'cream', ease(v, .1, .5)); text('AGE 91–101', 158, 540, 44, 'mustard', ease(v, .3, .7)); text('九十多岁到百岁', 158, 586, 30, 'mustard', ease(v, .3, .7), f='zhead')

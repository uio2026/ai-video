"""The shots from the school to the end."""
import math
import poster as P, cells as C
from poster import W, H, at, blend, box, bump, cam, clamp, clip, disc, dot, ease, ell, ground, hit, inn, jelly, lerp, line, noise, out, pop, ramp, rays, rect, rnd, shadow, shape, spray, star, text
from scenes import scene, counter_room, counter_desk, clock
from scenes_a import cavern, hand, envelope, granny, bell
from scenes_b import put, corridor


@scene
def school(s, u):
    lives, sch, organ, exam = s.cue('lives'), s.cue('school'), s.cue('breastbone'), s.cue('exam'); f1, f2, pas = s.cue('fail', 0), s.cue('fail', 1), s.line(3)[0]; A = s.line(1)[0] - .15; B = organ + .9
    if u < A:                                                # the army, at home
        ground('teal', 'deep'); shape([(660, 1100), (640, 640), (720, 470), (870, 420), (870, 360), (1050, 360), (1050, 420), (1200, 470), (1280, 640), (1260, 1100)], 'flesh', shade='blush'); shape(ell(960, 250, 122, 142), 'flesh', shade='blush'); C.eyes(960, 240, 42, 11, (0, .9 if u > lives else 0), 80, 'wide' if u > lives else 'ok'); C.mouth(960, 306, 24, 8 if u < lives else -6)
        for i in range(22): x = 700 + 520 * rnd(i, 1); y = 520 + 330 * rnd(i, 2); put(C.neutrophil, x + 14 * math.sin(u * 2 + i), y, .34, seed=i, mood='cross')
        rect(1360, 300, 400, 170, 'cream', shade='sand', sa=.5, a=ease(u, lives - .1, lives + .2)); a = ease(u, lives - .1, lives + .2); text('YOU ARE HERE', 1560, 372, 62, 'brick', a); text('您在此处', 1560, 436, 46, 'navy', a, f='zhead'); line([(1360, 400), (1240, 560)], 7, 'coral', a, smooth=False)
        return
    if u < B:                                                # where the school is
        v = u - A; ground('sky', 'teal'); shape([(420, 1100), (440, 520), (640, 380), (820, 330), (830, 200), (1090, 200), (1100, 330), (1280, 380), (1480, 520), (1500, 1100)], 'flesh', shade='blush')
        for i in range(5): [line([(960 + s_ * 26, 430 + i * 84), (960 + s_ * 200, 400 + i * 84), (960 + s_ * 300, 470 + i * 84)], 26, 'cream', .85) for s_ in (-1, 1)]
        k = pop(v, organ - A - .5); shape([(960 - 120 * k, 380), (960 - 14 * k, 420), (960 + 14 * k, 420), (960 + 120 * k, 380), (960 + 90 * k, 580), (960, 540), (960 - 90 * k, 580)], 'plum', shade='wine'); rect(936, 370, 48, 440, 'paper', .75, r=18, shade='sand'); C.badge('THYMUS', '胸腺', 1420, 300, out(v, organ - A - .3, organ - A), 'plum'); line([(1320, 330), (1050, 460)], 6, 'navy', prog=ease(v, organ - A - .2, organ - A + .2), smooth=False); return
    v = u - B; ground('sand', 'amber', .8); rect(-20, 720, W + 40, 380, 'brick', shade='wine', frm=(0, 720), to=(0, 1080)); rect(300, 90, 860, 380, 'amber', shade='brick'); rect(322, 112, 816, 336, 'sea', shade='deep'); text('FINAL EXAM', 730, 196, 84, 'cream'); text('期末考试', 730, 250, 44, 'mustard', f='zhead')
    r1, r2 = s.line(2)[0], s.lines[2]['caps'][2]['start'] - s.start if len(s.lines[2]['caps']) > 2 else f1 + .4
    for i, (en, zh, t) in enumerate((('1  RECOGNISE SOMETHING', '认得出东西', r1), ('2  DO NOT ATTACK THE EXAMINER', '不许攻击考官', r2))): a = .55 + .45 * ease(u, t, t + .2); text(en, 352, 324 + i * 74, 52, 'cream', a, al='l'); text(zh, 1110, 322 + i * 74, 30, 'mustard', a, al='r', f='zhead')
    with at(1420, 500 + 14 * hit(u, f2 - .5, .5), 1.35, .10 * hit(u, f2 - .5, .5)): shape(jelly(100, 44, .03), 'flesh', shade='blush'); C.eyes(0, -16, 28, 9, (-.6, .3), 44, 'cross' if u > f2 - .5 else 'ok', lid='flesh'); C.mouth(0, 22, 16, -4); shape([(-90, -76), (0, -116), (92, -76), (0, -44)], 'navy', smooth=False); line([(80, -76), (96, -30)], 5, 'mustard'); dot(96, -26, 8, 'mustard'); dot(-44, 50, 15, 'coral'); text('SELF', -44, 86, 24, 'brick')
    rect(1290, 640, 300, 40, 'plum', shade='wine')
    def pupil(x, i, drop, mood='ok', kind='round', bite=0., conf=0.):
        q = inn(u, drop, drop + .6); y = 660 + 640 * q
        if u > drop - .05: shape(ell(x, 772, 96, 26), 'black')
        with clip(box(-50, -50, W + 100, 830) if q else box(-50, -50, W + 100, H + 100)): put(C.tcell, x + bite, y, .9, .4 * q, kind=kind, mood='wide' if q else mood, seed=i, paper=False, look=(.8, -.4)); conf and text('?', x, y - 190, 100 * conf, 'brick')
    for i in range(4 if u < pas - .2 else 0):
        if i == 0: pupil(330, 0, f1, 'tired', 'bar', conf=pop(u, r1 + .3) * (u < f1))
        elif i == 3: lunge = ease(u, f2 - .9, f2 - .5); pupil(lerp(1050, 1250, lunge), 3, f2, 'cross' if u > r2 - .2 else 'ok', 'round')
        else: put(C.tcell, 330 + i * 240, 660, .9, kind=C.KEYS[i + 1], seed=i, paper=False, look=(.8, -.4), mood='wide' if u > f1 else 'ok')
    if u > pas - .2:                                         # five in a hundred
        rect(180, 500, 1060, 330, 'deep', .94 * ease(u, pas - .2, pas), r=10)
        for i in range(100): k = pop(u, pas - .1 + i * .006, .25); ok = i in (17, 42, 68, 91); x, y = 226 + (i % 20) * 51, 540 + (i // 20) * 62; f = ease(u, s.cue('few') + .1, s.cue('few') + .5); dot(x, y, 19 * k * (1 + .25 * f * ok), 'mustard' if ok and f > .5 else 'sky', 1 - .78 * f * (not ok))


@scene
def pollen(s, u):
    even = s.line(0)[0]; here = s.line(1)[0] - .2; flower = s.cue('flower'); L2 = s.line(2)[0] - .1; file_, arms, nxt, full = s.cue('file'), s.cue('arms'), s.cue('next'), s.cue('full'); L3 = s.line(3)[0] - .1; em = s.cue('emergency')
    if u < L2:
        ground('sky', 'teal', .8); rays(300, 180, 'cream', .22, 14, u * .06); dot(300, 180, 92, 'mustard'); shape([(-20, 760), (500, 700), (1100, 770), (1600, 712), (W + 20, 760), (W + 20, H + 20), (-20, H + 20)], 'moss', shade='sea', frm=(0, 700), to=(0, 1080)); g = out(u, here, here + 1.6)
        for i in range(7): x = 120 + i * 300; y = 730 - 20 * (i % 2); line([(x, 900), (x + 10 * math.sin(u + i), y - 110)], 9, 'sea'); [shape(ell(x + 10 * math.sin(u + i) + 30 * math.cos(q), y - 110 + 30 * math.sin(q), 21, 13, rot=q), 'cream' if i % 2 else 'coral') for q in [j * math.tau / 7 for j in range(7)]]; dot(x + 10 * math.sin(u + i), y - 110, 15, 'mustard')
        with at(lerp(-200, 960, g), 430 + 34 * math.sin(u * 1.8), 1.35, .14 * math.sin(u * 1.4)):
            C.pollen('ok', (.7 * math.sin(u * 1.5), .3)); line([(74, 20), (128, 0)], 11, 'amber'); [line([(128, 6), (128 + d, -52)], 5, 'moss') for d in (-20, 4, 28)]; [dot(128 + d, -58, 13, 'coral') for d in (-20, 4, 28)]; line([(-74, 20), (-124, 24)], 11, 'amber')
            with at(-150, 24, 1, -.1): rect(-44, -36, 88, 72, 'paper'); line([(-34, 18), (-8, -14), (14, 8), (32, -20)], 5, 'coral', dash=(9, 8)); line([(24, -28), (40, -12)], 5, 'brick', smooth=False); line([(40, -28), (24, -12)], 5, 'brick', smooth=False)
        C.badge('POLLEN', '花粉', 960, 170, out(u, s.cue('pollen') - .1, s.cue('pollen') + .2), 'navy'); return
    if u < L3:                                               # the file, the arms, the alarm
        al = ramp(u, full - .1, full); fl = math.sin(u * 14) > 0; ground(blend('sand', 'coral', .55 * al * fl), 'amber', .8); rect(-20, 800, W + 40, 300, 'brick', shade='wine')
        k = out(u, L2, L2 + .5) * (1 - ease(u, arms - .2, arms + .2))
        if k > 0: put(C.form, W / 2, lerp(1500, 440, k), 1.08, -.02, no='FORM 88', title='PROHIBITED VISITOR', zh='禁止入内者', fillin=ramp(u, L2 + .3, file_ + 1.2), stampt=('WANTED', '通缉', clamp((u - file_ - .35) * 3), 'coral', 30, 120)); put(C.pollen, W / 2 - 150, 330, .42 * k)
        q = ease(u, arms - .3, arms + .2)
        if q > 0:
            for i in range(3):
                x = 360 + i * 600; sh = 9 * al * math.sin(u * 60 + i)
                with at(x + sh, lerp(1300, 590, q), 1.35):
                    for j in range(7): a = -math.pi / 2 + (j - 3) * .46; d = 116 + 240 * (1 - out(u, arms + .1 * j, arms + .4 + .1 * j)); put(C.antibody, d * math.cos(a), d * math.sin(a), .42, a + math.pi / 2, tip='tri')
                    C.mast('wide' if al else 'cross', (0, -.7), grains=1 - .8 * ease(u, full, full + 1.2), talk=.9 * al)
                if al: [dot(x + (150 + 420 * ((u * .9 + j / 9) % 1)) * math.cos(j * .7 + i), 590 + (150 + 420 * ((u * .9 + j / 9) % 1)) * math.sin(j * .7 + i), 12, 'mustard', 1 - (u * .9 + j / 9) % 1) for j in range(9)]
            m = ease(u, nxt - .2, full); u > nxt - .3 and put(C.pollen, lerp(2100, 960, m), lerp(180, 330, m), .8, .3 * math.sin(u * 3), mood='wide' if al else 'ok', look=(-.5, .4)); al and [bell(x, 120, 58, 1) for x in (180, W - 180)]
        return
    v = u - L3; ground('navy', 'black', .8); a1, a2 = s.cue('response') - .1, s.cue('visitor') - .1; e = ease(u, em - .9, em - .4)
    text('RIGHT RESPONSE', W / 2 - 480, 330, 112, 'sky', ease(u, a1 - .2, a1 + .1) * (1 - e)); text('反应正确', W / 2 - 480, 410, 62, 'cream', ease(u, a1 - .2, a1 + .1) * (1 - e), f='zhead'); text('WRONG VISITOR', W / 2 + 480, 330, 112, 'coral', ease(u, a2 - .3, a2) * (1 - e)); text('对象错误', W / 2 + 480, 410, 62, 'cream', ease(u, a2 - .3, a2) * (1 - e), f='zhead')
    e < 1 and (put(C.mast, W / 2 - 480, 640, 1.1, a=max(.01, 1 - e), mood='cross', look=(.9, 0)), put(C.pollen, W / 2 + 480, 640, 1.0, a=max(.01, 1 - e), look=(-.9, 0)))
    if e > 0: r = 1 + .02 * math.sin(u * 5); put(lambda: (rect(-150, -46, 300, 92, 'coral', r=8), rect(-46, -150, 92, 300, 'coral', r=8)), W / 2, 380, 1.1 * r, a=max(.01, e)); text('EMERGENCY', W / 2, 690, 130, 'cream', e); text('急 症', W / 2, 780, 70, 'coral', e, f='zhead')


@scene
def self_(s, u):
    """No jokes here, and no faces."""
    opens = s.cue('opens'); cues = [s.cue('diabetes'), s.cue('multiple'), s.cue('rheumatoid')]; nob = s.line(2)[0]; close = s.cue('close'); ground('deep', 'black', .75); g = ease(u, .2, 1.4)
    fold = ease(u, opens - .8, opens + .4); mv = ease(u, cues[0] - .9, cues[0] - .2) * (1 - ease(u, nob - .3, nob + .6)); y0 = lerp(440, 1010 + 200, mv)
    if mv < 1:
        with at(W / 2, y0, 1.15, a=g) if g < 1 else at(W / 2, y0, 1.15):
            rect(-300, -190, 600, 400, 'black', .4); shape([(-310, -200), (-150, -200), (-120, -240), (60, -240), (90, -200), (290, -200), (290, 200), (-310, 200)], 'amber', smooth=False, shade='brick'); op = fold
            rect(-280, -180 - 60 * op, 540, 340, 'paper', op, shade='sand'); [rect(-110, -140 - 60 * op + i * 40, 330 - 60 * (i % 2), 10, 'grey', .6 * op) for i in range(5)]; shape(ell(-200, -92 - 60 * op, 36, 42), 'grey', .7 * op); shape([(-262, 20 - 60 * op), (-240, -36 - 60 * op), (-160, -36 - 60 * op), (-138, 20 - 60 * op)], 'grey', .7 * op, smooth=False)
            shape([(-310, -150 + 90 * op), (290, -150 + 90 * op), (310 + 10 * op, 200), (-330 - 10 * op, 200)], 'mustard', smooth=False, shade='amber'); text('SELF', 0, 90 + 30 * op, 120, 'navy'); text('自己', 0, 158 + 18 * op, 52, 'brick', f='zhead')
    if mv > 0:
        for i, (en, zh) in enumerate((('TYPE 1 DIABETES', '1型糖尿病'), ('MULTIPLE SCLEROSIS', '多发性硬化'), ('RHEUMATOID ARTHRITIS', '类风湿关节炎'))):
            k = ease(u, cues[i] - .5, cues[i] + .2) * mv; x = 400 + i * 560; w = ease(u, cues[i] + .6, cues[i] + 3.2)
            if k <= 0: continue
            with at(x, 400, 1, a=k) if k < 1 else at(x, 400):
                dot(0, 0, 222, 'navy'); P.c.save(); P.c.clipPath(disc(0, 0, 222), P.skia.ClipOp.kIntersect, True)
                if i == 0:                                   # an islet among the other cells of the pancreas
                    for j in range(60): q = j * 2.4; r = 27 * math.sqrt(j); isl = j < 16; a = 1 if not isl else 1 - .82 * ramp(w, (j % 8) / 9, (j % 8) / 9 + .2) * (j % 5 != 0); dot(r * math.cos(q), r * math.sin(q), 24, 'mustard' if isl else blend('flesh', 'navy', .45), a)
                if i == 1:                                   # a nerve losing its coat
                    line([(-240, 60), (-80, 10), (80, 30), (240, -40)], 15, 'mustard')
                    for j in range(5): t = -190 + j * 95; y = 30 - 18 * math.sin((t + 240) / 90) - t * .08; a = 1 - .85 * ramp(w, j / 6, j / 6 + .35) * (j != 0); shape(ell(t, y, 40, 27, rot=-.12), 'pale', a, shade='sky')
                if i == 2:                                   # a joint
                    shape([(-70, -240), (70, -240), (74, -90), (96, -40), (60, -12), (-60, -12), (-96, -40), (-74, -90)], 'cream', shade='sand'); shape([(-70, 240), (70, 240), (74, 90), (96, 44), (60, 14), (-60, 14), (-96, 44), (-74, 90)], 'cream', shade='sand'); [shape(ell(d * (118 + 16 * w), 2, 34 + 22 * w, 62 + 20 * w), 'coral', .35 + .6 * w) for d in (-1, 1)]; line([(-72, 0), (72, 0)], 13 * (1 - .75 * w), 'sky')
                P.c.restore(); text(en, 0, 306, 58, 'cream'); text(zh, 0, 362, 42, 'mustard', f='zhead')
    if u > nob: a = ease(u, nob, nob + 1.); P.c.save(); P.c.drawPaint(P.skia.Paint(Shader=P.skia.GradientShader.MakeRadial((W / 2, 380), 900, [P.col('mustard', .16 * a), P.col('mustard', 0)]))); P.c.restore()


@scene
def drill(s, u):
    fill_, burg = s.cue('fill'), s.cue('burglar'); A = s.line(1)[0] - .15; piece, dont = s.cue('piece'), s.cue("dont"); B = s.line(2)[0] - .1; run, ask, hire, file_ = s.cue('run'), s.cue('ask'), s.cue('hire'), s.cue('file'); D = s.line(3)[0] - .1; vac, fire, sore, stairs = s.cue('vaccine'), s.cue('fire'), s.cue('sore'), s.cue('stairs')
    if u < A:
        ground('navy', 'black', .8); rect(-20, 800, W + 40, 300, 'deep'); rect(1310, 200, 400, 610, 'deep'); rect(1334, 224, 352, 586, 'sea', shade='deep'); dot(1650, 530, 13, 'mustard'); q = ease(u, burg - .4, burg + .3)
        with at(1510, 640 + 4 * math.sin(u * 5), 1.2 * max(q, .01), a=1): q > 0 and C.germ(2, mood='ok', hat=False, case=True, look=(-.8, 0)); q > 0 and (rect(-62, -28, 128, 32, 'black', r=8), C.eyes(4, -12, 19, 7, (-.8, 0), 2, color='white', blink=False))
        dot(1510, 640, 0, 'black'); shape([(0, 0), (900, 0), (760, 800), (140, 800)], 'mustard', .13, smooth=False); k = out(u, .1, .7)
        with at(620, lerp(1500, 430, k), 1.08, -.03): C.form('FORM 1', 'NOTIFICATION OF A HOLE', '破洞通知单', fillin=ramp(u, fill_ - .1, burg - .2), stampt=('IN ADVANCE', '预先办理', clamp((u - burg) * 3), 'teal', 20, 130, -.12, 72))
        r = ramp(u, fill_ - .1, burg - .2) * 6; i = int(min(r, 5)); f = r - i; X, Y = 620 + 1.08 * (-60 + 200 * f), 430 + 1.08 * (-68 + i * 56)
        if u < burg: line([(X + 4, Y), (X + 120, Y - 150)], 20, 'coral'); line([(X, Y + 6), (X + 12, Y - 14)], 10, 'navy')
        return
    if u < B:
        v = u - A; cavern(u); x = lerp(-300, 620, out(v, 0, .8)); t1 = ease(u, piece - .4, piece + .1); nod = u > dont - .1
        with at(x, 560, 1.4): C.dendritic('wide' if u > piece else 'ok', (.9, 0), badge=pop(u, dont - .2), talk=.6 * bump(u, piece, piece + .6))
        for i in range(2):                                   # cardboard germs on sticks
            k = out(u, piece - .5 + i * .7, piece + i * .7)
            if k > 0:
                with at(1200 + i * 330, lerp(1300, 560, k), 1.15, .07 * math.sin(u * 3 + i)):
                    line([(0, 40), (0, 340)], 20, 'amber'); i == 1 and rect(-120, -84, 240, 170, 'black', .0)
                    if i == 0: C.key('star', 0, 0, 78, 'bile')
                    else: shape(ell(0, 0, 118, 74, 18), 'bile', shade='moss'); C.eyes(4, -10, 19, 7, seed=9, mood='shut'); C.mouth(6, 16, 14, -5); [C.key('star', *q, 'mustard') for q in ((-62, -20, 16), (66, 22, 14))]; line([(-100, 60), (100, -60)], 13, 'coral', smooth=False)
                    text(('A PIECE', 'HARMLESS')[i], 0, -190, 60, 'cream', ramp(k, .8, 1)); text(('一块碎片', '无害')[i], 0, -138, 42, 'mustard', ramp(k, .8, 1), f='zhead')
        a = bump(u, dont, B - .1, .2); text('SHH.', 620, 270, 130, 'cream', a); text('嘘——', 620, 340, 60, 'mustard', a, f='zhead'); return
    if u < D:                                                # everything again, quickly
        ground('deep', 'black', .8)
        for i, (t, en, zh, tone) in enumerate(((run, 'RUN', '跑', 'coral'), (ask, 'ASK', '问', 'mustard'), (hire, 'HIRE', '招', 'teal'), (file_, 'FILE', '存', 'plum'))):
            k = pop(u, t - .1, .3)
            if k <= 0: continue
            with at(276 + i * 456, 430, k):
                P.c.save(); P.c.clipRect(P.skia.Rect.MakeXYWH(-212, -320, 424, 640)); rect(-212, -320, 424, 640, tone, shade='deep', frm=(-212, -100), to=(-100, 330))
                if i == 0: [line([(-200, y), (-90 - 30 * math.sin(u * 20 + y), y)], 7, 'cream', .7) for y in (-60, 0, 60)]; put(C.dendritic, 30 + 16 * math.sin(u * 16), 0, 1.0, .1 * math.sin(u * 16), walk=1)
                if i == 1: put(C.dendritic, -96, -40, .72, hold=1, badge=0, f=1); put(C.tcell, 110, 90, .74, kind='star', mood='happy', look=(-.8, -.3), paper=False)
                if i == 2: n = min(5, int((u - t) / .12) + 1); [put(C.tcell, -140 + 93 * (j % 4), -120 + 130 * (j // 4), .44, kind='star', seed=j, paper=False, mood='happy') for j in range(min(12, n * 3))]
                if i == 3: C.cabinet(-76, 250, 152, 4, opened=1, k=pop(u, t + .1, .4))
                rect(-212, 176, 424, 150, 'deep', .85); text(en, -30, 282, 104, 'cream'); text(zh, 120, 276, 78, 'mustard', f='zhead'); P.c.restore()
        return
    v = u - D; ground('teal', 'deep'); st = ease(u, fire - .2, fire + .4)
    if st < 1:
        with at(W / 2, 420 - 900 * st, 1 + .02 * math.sin(u * 3)): rays(0, 0, 'cream', .12, 16, u * .15); k = pop(u, vac - .3); text('VACCINE', 0, 60, 250 * k, 'cream'); text('疫 苗', 0, 180, 100 * k, 'mustard', f='zhead')
    if st > 0:                                               # a staircase inside an arm
        with at(0, 900 * (1 - st)):
            sw = .5 + .5 * math.sin(u * 4); shape([(300, -60), (820, -60), (1010, 260), (1300, 470), (1960, 640), (1960, 1100), (1250, 1010), (760, 830), (380, 420)], 'flesh', shade='blush', frm=(700, 200), to=(1400, 1100)); hot = ease(u, sore - .2, sore + .3); P.c.drawCircle(600, 180, 330, P.skia.Paint(AntiAlias=True, Shader=P.skia.GradientShader.MakeRadial((600, 180), 330, [P.col('coral', .75 * hot * (.7 + .3 * sw)), P.col('coral', 0)]))); shape([(300, -60), (820, -60), (800, 60), (320, 90)], 'coral', shade='brick')
            steps = [(520 + i * 118, 190 + i * 62) for i in range(11)]; line([p for x, y in steps for p in ((x, y), (x + 118, y))] , 15, 'brick', smooth=False)
            with at(462, 208, 1, -.35): rect(-96, -34, 192, 68, 'sand', r=30, shade='amber'); rect(-34, -34, 68, 68, 'cream'); [dot(-16 + 16 * i, -10 + 20 * j, 4, 'amber') for i in range(3) for j in range(2)]
            cast = [lambda: C.dendritic('wide', (.9, .4), badge=1), lambda: C.tcell('star', 'wide', (.9, .4)), lambda: C.neutrophil(2, 'wide', (.9, .4), walk=1), lambda: C.bcell('star', 'wide', (.9, .4)), lambda: C.mast('wide', (.9, .4)), lambda: C.platelet(4, 'wide')]
            for i in range(13):
                t = ((u - fire) * 1.9 - i * .92)
                if t > 0: n = t % 12.5; j = int(n); f = n - j; x = 560 + (j + f) * 118; y = 190 + (j + f) * 62 - 66 - 46 * math.sin(f * math.pi); put(cast[i % 6], x, y, .50 if i % 6 != 5 else .85, .10 * math.sin(u * 12 + i))
            rect(1330, 130, 430, 150, 'black', .25); rect(1320, 120, 430, 150, 'brick'); text('FIRE DRILL', 1535, 200, 84, 'cream'); text('消防演习', 1535, 252, 42, 'mustard', f='zhead'); bell(1240, 194, 52, 1)
            hot > 0 and (text('SORE ARM', 1535, 390, 84, 'cream', hot), text('胳膊酸痛', 1535, 446, 46, 'mustard', hot, f='zhead'))


@scene
def again(s, u):
    A = s.line(1)[0] - .2; env, same = s.cue('envelope'), s.cue('bacteria'); B = s.cue('far') - .5; L2 = s.line(2)[0]; st = L2 + 1.15
    if u < A:
        ground('mustard', blend('mustard', 'amber', .7), .9); [rect(90 + i * 300, 0, 120, 690, blend('mustard', 'cream', .16)) for i in range(7)]; rect(-20, 690, W + 40, 420, 'brick', shade='wine', frm=(0, 720), to=(0, 1080)); granny(330, 260, 1., bump(u, env + .2, same - .2, .1) if u > env else 0); j = hit(u, env + .5, .5)
        with at(780 + 16 * j, 590, 1, .04 + .03 * j): envelope(ease(u, .2, env)); rect(-342, -204, 660, 400, 'sky', .22)
        with at(lerp(700, 1010, out(u, env + .5, env + .8)), lerp(424, 360, out(u, env + .5, env + .8)) + 50 * j, 1): hand(ramp(u, env + .5, env + .6), ease(u, env + .7, env + 1.3))
        a = bump(u, .2, env + .2, .2); text('SOME MONTHS LATER', 1330, 180, 92, 'navy', a); text('几个月以后', 1330, 244, 50, 'brick', a, f='zhead'); b = bump(u, env + .5, env + 1.4, .08) if u > env + .5 else 0; text('OW! AGAIN.', 1420, 250, 130, 'brick', b); text('又来！', 1420, 322, 64, 'brick', b, f='zhead'); return
    if u < B:
        cavern(u); shape([(930, -20), (1016, -20), (1010, 180), (980, 250), (940, 180)], 'sky', smooth=False, shade='teal'); c1 = s.cue('comfortable')
        for i in range(3):
            k = ease(u, A + i * .15, A + .7 + i * .15); x, y = 620 + i * 340, 640; sit = ease(u, c1 - .5, c1 - .1)
            if sit > 0: line([(x - 110, y + 90), (x + 60, y + 60), (x + 130, y - 50)], 17 * sit, 'cream'); line([(x - 80, y + 130), (x + 30, y + 50)], 12 * sit, 'amber'); line([(x - 10, y + 60), (x + 70, y + 130)], 12 * sit, 'amber')
            put(C.germ, lerp(975, x, k), lerp(-100, y - 4 * sit, k), 1.05, .20 * sit + .03 * math.sin(u * 2 + i), seed=i, mood='happy' if sit else 'ok', case=not sit)
        return
    counter_room(u, 1); clock(560, 170, 78, u * .25); counter_desk(); k = ease(u, B, B + 1.0); fz = u > st; sh = 14 * hit(u, st, .5)
    with at(0, sh):
        g = ease(u, st + .1, s.dur - .2)                     # someone large has been told
        put(C.macrophage, lerp(-420, 190, g), 560, 1.9, mood='happy', look=(.9, .1), op=.9 * ease(u, st + .7, st + 1.2), fork=1, f=-1)
        for i in range(3): put(C.germ, lerp(-500, 560, k) + i * 215, 700 - 14 * abs(math.sin(u * 8 + i)) * (k < 1), .98, seed=i, mood='wide' if fz else 'ok', look=(-1, 0) if fz and i < 2 else (.9, -.3), walk=1. * (k < 1))
        C.cabinet(1690, 556, 170, 3, opened=1, k=ease(u, L2 - .5, L2 - .1)); mv = ease(u, L2 - .3, L2 + .2)
        with at(1450, 470, 1.1): C.tcell('star', 'happy' if u > L2 else 'ok', (-.8, .4), 6, paper=False, talk=.9 * bump(u, *s.line(2), .1) * abs(math.sin(u * 13))); shape([(-60, 22), (0, 40), (60, 22), (50, 40), (0, 56), (-50, 40)], 'brick'); rect(-34, 48, 68, 26, 'paper'); text('MEMORY', 0, 68, 20, 'navy')
        if mv > 0: put(C.form, lerp(1770, 1130, mv), lerp(380, 330, mv), .62 * mv + .1, -.05, no='FORM 30', title='YOUR FORM', zh='您的表格', shape_='star', stampt=('ALREADY DONE', '已办结', clamp((u - st) * 4), 'coral', 10, 110, -.14, 86))


@scene
def finger(s, u):
    A = s.line(1)[0] - .3; noth = s.cue('all'); B = s.line(2)[0] - .2; let = s.cue('letter'); doc, tet, due = s.cue('doctor'), s.cue('tetanus'), s.cue('due'); fm = s.line(4)[0]
    if A < u < B:                                            # everyone, listening for good news
        v = u - A; ground('navy', 'black', .8); rays(W / 2, 1000, 'mustard', .08, 20, v * .04)
        for r in range(5):
            for i in range(13):
                x, y = 100 + i * 146 + 73 * (r % 2) - 40, 800 - r * 118; k = .30 + .05 * (4 - r); q = (i * 7 + r * 3) % 6; hush = ease(u, noth - .4, noth); m = 'shut' if hush > .5 and (i + r) % 3 else 'ok' if hush < .5 else 'happy'; b = 8 * abs(math.sin(u * 7 + i * 2 + r)) * (1 - hush)
                put((lambda: C.neutrophil(i, m)) if q == 0 else (lambda: C.tcell(C.KEYS[i % 8], m, seed=i)) if q == 1 else (lambda: C.dendritic(m)) if q == 2 else (lambda: C.bcell('star', m)) if q == 3 else (lambda: C.mast(m)) if q == 4 else (lambda: C.macrophage(m)), x, y - b, k * (.62 if q == 5 else 1.) * 1.4)
        a = ease(u, noth - .5, noth - .1); text('“          ”', W / 2, 220, 260, 'cream', a); return
    ground('mustard', blend('mustard', 'amber', .7), .9); [rect(90 + i * 300, 0, 120, 690, blend('mustard', 'cream', .16)) for i in range(7)]; rect(-20, 690, W + 40, 420, 'brick', shade='wine', frm=(0, 720), to=(0, 1080)); rect(-20, 690, W + 40, 16, 'wine')
    if u <= A:
        with cam(1.15, 1000, 480):
            granny(330, 260, 1.)
            with at(900 + 5 * math.sin(u), 480 + 6 * math.sin(u * 1.4)): hand(.35)
            for i in range(3): n = (u * .8 + i / 3) % 1; dot(1450 + 60 * i + 14 * math.sin(n * 6), 250 - 120 * n, 13, 'navy', math.sin(n * math.pi)); line([(1462 + 60 * i + 14 * math.sin(n * 6), 250 - 120 * n), (1462 + 60 * i + 14 * math.sin(n * 6), 200 - 120 * n)], 5, 'navy', math.sin(n * math.pi))
        return
    op = ease(u, let - .1, let + .8); k = out(u, let + .5, doc + .1); granny(330, 260, 1., .0)
    put(envelope, 900, 640, 1., -.05, open_=1)
    if k > 0:                                                # the letter
        with at(1010, lerp(900, 430, k), .6 + .5 * k, .03):
            rect(-330, -330, 680, 700, 'black', .25); rect(-340, -340, 680, 700, 'paper', shade='sand', sa=.5, frm=(0, 0), to=(340, 380)); put(lambda: (rect(-42, -13, 84, 26, 'coral', r=4), rect(-13, -42, 26, 84, 'coral', r=4)), -262, -262, .9); text('YOUR DOCTOR', -200, -262, 62, 'navy', ease(u, doc - .3, doc), al='l'); text('您的医生', -200, -212, 36, 'brick', ease(u, doc - .3, doc), al='l', f='zhead'); line([(-300, -180), (300, -180)], 4, 'grey')
            text('TETANUS BOOSTER', 0, -70, 84, 'navy', ease(u, tet - .1, tet + .2)); text('破伤风加强针', 0, -6, 48, 'brick', ease(u, tet - .1, tet + .2), f='zhead'); C.stampmark('DUE', '到期', clamp((u - due) * 4), 'coral', 0, 130, -.1, 120)
    q = out(u, fm - .15, fm + .25)
    if q > 0: put(C.form, lerp(2300, 1500, q), 450, 1.0, .05 + .04 * hit(u, fm + .25, .5), no='FORM 1', title='BOOSTER APPOINTMENT', zh='加强针预约单', fillin=0)


@scene
def credit(s, u):
    ground('navy', 'black', .8); rays(W / 2, 520, 'mustard', .10, 16, u * .10); rect(-20, 790, W + 40, 310, 'brick', shade='wine', frm=(0, 790), to=(0, 1080)); k = pop(u, .2, .5); text('A VERY SMALL CUT', W / 2, 200, 170 * k, 'cream', sp=3); text('一道小伤口', W / 2, 296, 72 * k, 'mustard', f='zhead', sp=10); text('UIO  ×  CLAUDE', W / 2, 390, 56, 'cream', ease(u, 1, 1.5), sp=6)
    cast = [lambda m: C.redcell(.2), lambda m: C.platelet(1, m), lambda m: C.mast(m), lambda m: C.neutrophil(1, m), lambda m: C.macrophage(m, fork=0), lambda m: C.dendritic(m), lambda m: C.tcell('star', m, paper=False), lambda m: C.bcell('star', m), lambda m: C.germ(0, mood=m)]
    for i, f in enumerate(cast):
        bow = bump(u, 3.2 + i * .06, 4.6 + i * .06, .3); a = pop(u, .3 + i * .08, .4)
        with at(150 + i * 203, 790, a * (.62 if i == 4 else .80), .16 * bow, sy=1 - .22 * bow): P.c.translate(0, {0: -62, 1: -42, 4: -176, 5: -150, 8: -84}.get(i, -100)); f('shut' if bow > .5 else 'happy')

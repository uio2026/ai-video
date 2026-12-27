"""The shots, second half: from the sentence that finds itself to the credit."""
import math
import press as P
from press import W, PIC, arc, arrow, at, card, clamp, clerk, clip, counter, dot, draw, ease, fill, hand, hat, inn, lerp, line, mark, out, oval, person, pie, poly, pop, ramp, rect, ring, rnd, stamp, text, tw
from scenes import G, NOPROOF, SCENES, SIGNS, bumpy, clock, desk, gear, office, path, pigeonholes, scene, sheet, tile, walker


@scene
def mirror(s, t):
    b, c, d, e = [s.line(i)[0] - .3 for i in (1, 2, 3, 4)]
    if t < b:
        fill('gold'); rect(-50, 790, W + 100, 80, 'orange'); k = s.cue('allowed'); rect(1090, 110, 470, 640, 'black', r=20); rect(1112, 132, 426, 596, 'sky', r=12)
        with P.clip(1112, 132, 426, 596): G(1310, 790, t, ['?'], w=270, h=200, size=110, tilt=-3); poly([(1112, 420), (1420, 132), (1500, 132), (1112, 500)], 'paper', .5)
        G(700, 850, t, ['?'], w=300, h=220, size=120, tilt=3 + 2 * math.sin(t * 2), arms=((-176, -30), (190, -120)))
        q = pop(t, s.cue('say') + .1); z = s.cue('i')
        with at(330, 330, 0, q): text('I', 0, 90, 260, 'black', f='heavy'); ring(0, 0, 160, 26, 'red'); line([(-113, 113), (113, -113)], 26, 'red')
        return
    fill('blue' if t < d else 'red'); A = ('has no proof when it', 'follows its own quotation'); z = 92; q1, q2 = c + .1, s.cap(2, 1) - .1; g = ease(t, c, c + .5) if t >= c else 0
    if t < c:
        rect(230, 180, 1460, 420, 'paper', r=8); w = s.cap(1, 1) - .2; n = int(ramp(t, w, w + 2.6) * 60)
        for i, y in enumerate((360, 490)): m = clamp(n - 20 * i, 0, len(A[i])); text(A[i][:int(m)], 960 - tw(A[i], z) / 2, y, z, 'black', al='l')
        r = s.cue('recipe') - .1; mark('RECIPE', 1500, 230, 74 * pop(t, r) + .01, 1, 8, 'red') if t > r else None; text('some words that need a subject', 960, 700, 54, 'gold', ease(t, w + 1.2, w + 1.6), 'body')
    elif t < e:
        h = .5; rect(130, 60, 1660, 660, 'paper', r=8)
        for j, (k0, col) in enumerate(((q1, 'red'), (q2, 'black'))):
            n = int(ramp(t, k0 + .15, k0 + 1.35) * 56) if t < d else 99
            L = ('“' + A[0], A[1] + '”') if j == 0 else A
            for i in (0, 1): m = clamp(n - 28 * i, 0, 99); text(L[i][:int(m)], 960 - tw(L[i], 100) / 2, 215 + 118 * i + 285 * j, 100, col, al='l')
        if t >= d:
            a1, a2, a3 = s.line(3)[0], s.cap(3, 1), s.cap(3, 2) - .1; k = ramp(t, a2 - .1, a2 + .5) if t < a3 else 1
            text('1  the quotation', 430, 812, 46, 'gold', ease(t, a1, a1 + .3), 'body'); text('2  the same words again', 960, 812, 46, 'paper', ease(t, a1 + .4, a1 + .7), 'body'); text('=  this very page', 1510, 812, 46, 'gold', ease(t, a3, a3 + .3), 'heavy')
            arrow([(1740, 600), (1870, 600), (1870, 200), (1770, 200)], 16, 'gold', 1, k); w = 1 + .5 * math.sin(t * 9) if t > a3 else 0; draw(lambda c_, p: c_.drawRoundRect(P.skia.Rect.MakeXYWH(116, 46, 1688, 688), 14, 14, p), 'gold', ease(t, a3, a3 + .2), Style=P.skia.Paint.kStroke_Style, StrokeWidth=18)
    else:
        fill('gold'); rect(-50, 790, W + 100, 80, 'orange'); k = s.cue('numbers') - .3; f = [s.cue('i'), s.cue('this'), s.cue('me')] if t < e else [s.cue('no', i) for i in (1, 2, 3)]
        no = [a for x, a, _ in s.words if x == 'no' and a > e][:3]
        for i, z in enumerate(('I', 'this', 'me')): x = 640 + 330 * i; q = pop(t, no[i]); text(z, x, 330, 130 * q, 'black', f='heavy'); line([(x - 110, 290), (x + 110, 290)], 18, 'red', 1, ramp(t, no[i] + .25, no[i] + .4))
        person(290, 866, 1.7, 'red', glasses=True, look=.6, t=t); x = 1200; q = pop(t, k); rect(620, 440, 1160, 250 * min(q, 1), 'paper', r=8)
        if q > .5: text('The sentence with number g has no proof.', 1200, 545, 54, 'black', f='head'); text('Its own number:', 1090, 645, 54, 'black', f='body'); text('g', 1330, 645, 74 * pop(t, k + .7), 'red', f='heavy')
@scene
def counter(s, t):
    b = s.line(1)[0]; p1, dn1, p2, dn2 = s.line(2)[0], s.line(3)[0], s.line(4)[0], s.line(5)[0]; fact = s.cap(2, 2); red = t > dn1 + 1
    office(t)
    R0, U = (150, 214), (205, 120); pk1, pk2 = ease(t, p1 + .2, p1 + 1) - ease(t, dn1 + .2, dn1 + 1.0), ease(t, p2 + .1, p2 + .8) - ease(t, dn2 + .2, dn2 + 1.); k = max(pk1, pk2, 0); shake = 1.6 * math.sin(t * 26) * k * (t > (fact if not red else s.cap(4, 1)))
    rx, ry = lerp(R0[0], 236, k), lerp(R0[1], 70, k) + shake
    for i, c in enumerate(('blue', 'red')):
        if not ((i == 0 and pk1 > .02) or (i == 1 and pk2 > .02)): stamp(690 + 118 * i, 592, 1, c)
    sad = ease(t, dn2 + .8, dn2 + 1.6); clerk(560, 400, 1.12, t, look=lerp(.9, .1, sad), nod=.9 * sad + .2 * bumpy(t, b + 1, b + 3), brow=k, L=(-190, 214), R=(rx, ry), hold=(lambda x, y: stamp(x, y - 6, .95, 'blue' if pk1 > pk2 else 'red')) if k > .02 else None); desk(1010)
    x, mv = path(t, [(s.line(0)[0] + .5, 2150), (s.line(0)[0] + 2.2, 1230)]); say = s.cap(1, 2) - .3; op = pop(t, say) > .4; hop = abs(math.sin(ramp(t, say, say + .5) * math.pi)) * 26
    w = lerp(290, 440, ease(t, say, say + .3)); G(x, 850 - hop, t, NOPROOF if op else ['?'], w=w, h=lerp(210, 260, ease(t, say, say + .3)), size=54 if op else 116, walk=x if mv else None, ticket=None if op else 'G', arms=((-w / 2 - 26, -30), (w / 2 + 26, -30 if op else -80)), hatup=50 * bumpy(t, s.line(0)[0] + 2.6, s.line(0)[0] + 3.1), lift=t > dn2 + 1.5)
    def note(x0, L, col, t0, t1):
        a = ramp(t, t0, t0 + .12) * (1 - ramp(t, t1, t1 + .2))
        if a > 0:
            rect(1110, 18, 720, 60 + 78 * len(L), 'paper', a, r=8); rect(1110, 18, 18, 60 + 78 * len(L), col, a)
            for i, (z, k0, c) in enumerate(L): text(z, 1160, 100 + 78 * i, 50, c, a * ramp(t, k0, k0 + .12), 'heavy' if i in (0, len(L) - 1) else 'body', 'l')
    note(0, (('Stamp it PROVED?', p1, 'blue'), ('Then it has a proof.', s.cap(2, 2), 'black'), ('So it is false.', s.cap(2, 2) + 1.4, 'black'), ('We proved a falsehood!', s.cap(2, 3), 'red')), 'blue', s.cap(2, 1) - .1, dn1 + .4)
    note(0, (('Stamp it DISPROVED?', p2, 'red'), ('“There is a proof.”', s.cap(4, 1), 'black'), ('There isn’t one.', s.cap(4, 2), 'black'), ('False as well!', s.cap(4, 2) + 1.3, 'red')), 'red', p2 - .1, dn2 + .4)
@scene
def true(s, t):
    b = s.line(1)[0] - .15; h = s.cap(0, 1) - .1; r = s.cap(0, 2) - .1
    if t < b:
        fill('black'); poly([(960, -60), (560, 870), (1360, 870)], 'gold'); oval(960, 852, 400, 60, 'orange'); G(960, 850, t, NOPROOF, w=520, h=300, size=64)
        for q, z, a in ((-1, 'PROVED', 0), (1, 'DISPROVED', .25)): f = .9 + a; mark(z, 960 + q * 660, 420, 78, .9 * ramp(t, f, f + .1), -8 * q); [line([(960 + q * 660 - 190 * j, 320), (960 + q * 660 + 190 * j, 480)], 16, 'paper', 1, ramp(t, f + .5, f + .7)) for j in (-1, 1)]
        text('no proof here', 330, 720, 60, 'paper', ease(t, h, h + .3), 'body'); text('exactly what it says', 1590, 720, 60, 'gold', ease(t, r, r + .3), 'body')
    else:
        fill('gold'); k = t - b; [poly([(960, 560), (960 + 1700 * math.cos(a), 560 + 1700 * math.sin(a)), (960 + 1700 * math.cos(a + .13), 560 + 1700 * math.sin(a + .13))], 'orange') for a in [i * math.tau / 24 + k * .05 for i in range(24)]]
        G(960, 850 - 40 * abs(math.sin(min(k * 5, math.pi * 2))), t, NOPROOF, w=640, h=360, size=80, hatup=90 * math.sin(math.pi * ramp(k, .1, .9)), arms=((-390, -330), (390, -330)))
@scene
def theorem(s, t):
    b, c, d = s.line(1)[0] - .3, s.line(1)[0], s.line(2)[0] - .2; q = [c + .6, s.cap(1, 1) - .1, s.cap(1, 2) - .1]
    if t < b:
        fill('red'); text('THE FIRST', 960, 250, 110, 'paper', ease(t, .3, .5), 'heavy', sp=10); text('INCOMPLETENESS', 960, 430, 190, 'black', ease(t, .5, .7), 'heavy', sp=4); text('THEOREM', 960, 590, 150, 'paper', ease(t, .8, 1.), 'heavy', sp=14); rect(480, 660, 960 * ease(t, 1.2, 1.7), 14, 'gold'); text('Kurt Gödel, 1931', 960, 760, 60, 'gold', ease(t, 1.6, 1.9), 'body'); return
    fill('blue' if t < d else 'black'); u = ease(t, d, d + .5)
    for i, (z, z2) in enumerate((('CHECKABLE', 'a machine could follow the rules'), ('ABLE', 'it can do a little arithmetic'), ('CONSISTENT', 'it never contradicts itself'))):
        x = 340 + 620 * i; k = pop(t, q[i]); y = 380 - 130 * u
        with at(x, y, 0, k * (1 - .2 * u)):
            rect(-260, -270, 520, 560, 'paper', r=10)
            if i == 0: gear(-50, -60, 120, t * .8, 'red', 12, 'paper'); gear(103, 38, 80, -t * 1.2 + .2, 'black', 8, 'paper')
            if i == 1: [rect(-190 + 100 * j, 60 - 60 * (j + 1), 80, 60 * (j + 1), ('gold', 'orange', 'red', 'blue')[j]) for j in range(4)]; text('1  2  3  4', 0, 118, 60, 'black', f='heavy')
            if i == 2: stamp(-96, -50, 1.7, 'blue'); stamp(96, -50, 1.7, 'red'); line([(0, -160), (0, 90)], 14, 'black')
            text(z, 0, 190, 56, 'black', f='heavy', sp=3); text(z2, 0, 244, 32, 'black', f='body')
    if t > d: G(960, 862, t, ['neither proved', 'nor disproved'], w=430, h=170, size=54, s=pop(t, s.cap(2, 1) - .1) or .001, hatup=0); a = ease(t, d + .2, d + .5); text('always at least', 330, 720, 60, 'gold', a, 'heavy'); text('one sentence', 330, 790, 60, 'gold', a, 'heavy'); text('more than one, in fact', 1600, 760, 50, 'paper', ease(t, s.cap(2, 1) + 1.4, s.cap(2, 1) + 1.8), 'body')
def block(x, y, w, h, c, n, t, lit=1., num=None, clerkup=True):
    """One office building; (x, y) is the middle of its foot."""
    rect(x - w / 2, y - h, w, h, c); rect(x - w / 2 - 10, y - h - 14, w + 20, 18, 'black'); rect(x - w * .13, y - h * .26, w * .26, h * .26, 'black')
    for i in range(3):
        for j in range(n): a = x - w / 2 + w * (.14 + .29 * i); yy = y - h * .92 + j * h * .52 / n; rect(a, yy, w * .15, h * .34 / n, ('paper' if c == 'gold' else 'gold') if rnd(i, j, w) < .75 * lit else 'black')
    if num: rect(x - w * .24, y - h * .32 - w * .125, w * .48, w * .155, 'black'); text(num, x, y - h * .32, w * .14, 'paper', f='heavy')
@scene
def add(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3; dn = s.cue('done') - .1
    if t < b:
        fill('red'); p = s.cue('put') - .1; sl = out(t, .1, .6)
        with at(960, 460 + 800 * (1 - sl), -2):
            rect(-430, -390, 860, 800, 'paper'); text('AGREED', 0, -270, 110, 'red', f='heavy', sp=8); [(dot(-350, -190 + 82 * i, 14, 'black'), rect(-310, -198 + 82 * i, 600 - 140 * (i % 2), 18, 'black')) for i in range(4)]
            m = ramp(t, p + .3, p + 1.); z = 'This one has no proof in this office.'; dot(-350, 156, 14, 'red', m); text(z[:int(len(z) * m)], -310, 172, 42, 'red', f='heavy', al='l')
        if t > dn: line([(1480, 420), (1560, 520), (1740, 270)], 44, 'gold', 1, ramp(t, dn, dn + .25))
        stamp(330, 470 + 20 * math.sin(t * 2), 2.4, 'blue', -8)
    elif t < c:
        n = s.cap(1, 1); o = s.cap(1, 2); x = s.cap(1, 2) - .1; office(t, sign='OFFICE OF PROOFS No. 2'); clerk(560, 400, 1.12, t, look=.9, L=(-190, 214), R=(150, 214)); [stamp(690 + 118 * i, 592, 1, k) for i, k in enumerate(('blue', 'red'))]; desk(1010)
        rect(1115, 190, 760, 100, 'red', ramp(t, n - .1, n)); text('UNDER NEW MANAGEMENT', 1495, 258, 48, 'paper', ramp(t, n - .1, n), 'heavy', sp=2)
        k, mv = path(t, [(o - .4, 2200), (o + 1.3, 1290)]); card(k, 850, ['This sentence', 'has no proof', 'in office No. 2.'], w=440, h=260, size=54, walk=k if mv else None, t=t, hatc='red', hatup=50 * bumpy(t, o + 1.6, o + 2.))
    else:
        fill('blue'); rect(-50, 700, W + 100, 200, 'night'); z = 1 / (1 + 2.2 * ease(t, c + .3, s.dur)); m = 14
        for i in range(m):
            x = 330 + 560 * i; x = 250 + (x - 250) * z; f = c + .2 + .22 * i; k = min(pop(t, f), 1.08)
            if x < 2100 and k > 0: block(x, 720, 420 * z, 480 * z * k, ('red', 'gold', 'orange', 'plum', 'green')[i % 5], 4, t, num=f'No. {i + 1}'); card(x + 250 * z, 740 + 26 * z, '?', w=230, h=170, size=84, hatc='red', t=t + i, s=.62 * z * min(k, 1))
@scene
def second(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3
    if t < b:
        office(t); ask = s.cap(0, 1); clerk(560, 400, 1.12, t, look=.9, nod=.3 * bumpy(t, 1.6, 2.), brow=ease(t, ask, ask + .5), L=(-190, 214), R=(150, 214)); [stamp(690 + 118 * i, 592, 1, k) for i, k in enumerate(('blue', 'red'))]; desk(1010); x, mv = path(t, [(.4, 2300), (1.9, 1520)])
        person(x, 850 - (abs(math.sin(x / 40)) * 8 if mv else 0), 1.75, 'plum', hair='black', hatc='black', look=-1, beard=None, t=t, arms=((-150, -70), None)); hx, hy = x - 262, 850 - 122; line([(hx, hy), (hx - 20, hy - 70)], 20, 'black'); ring(hx - 40, hy - 150, 78, 18, 'black'); dot(hx - 40, hy - 150, 70, 'sky', .55)
        a = ramp(t, ask, ask + .12); rect(1105, 130, 780, 170, 'paper', a, r=8); text('CERTIFICATE', 1495, 196, 50, 'red', a, 'heavy', sp=6); text('This office never contradicts itself.', 1495, 262, 44, 'black', a, 'body')
    elif t < c:
        fill('red'); th = s.cue('second') - .1; w = s.cue('own'); clerk(420, 470, 1.5, t, look=.6, nod=.5, brow=1, L=(-150, 250), R=(170, 160)); rect(-50, 800, W + 100, 80, 'black')
        with at(1270, 440, 2):
            rect(-470, -320, 940, 640, 'gold'); rect(-440, -290, 880, 580, 'paper'); text('CERTIFICATE', 0, -170, 96, 'black', f='heavy', sp=8); text('This office never contradicts itself.', 0, -70, 50, 'black', f='body'); rect(-300, 160, 600, 6, 'black'); text('signed: this office', 0, 215, 38, 'grey', f='body')
            if t > w: mark('NOT VALID', 0, 90, 110 * (1.5 - .5 * out(t, w, w + .15)), 1, -9, 'red')
        text('THE SECOND THEOREM', 1270, 60, 1, 'paper')
    else:
        fill('blue'); g = s.cue('certificate') - .2; h = s.cue('worried') - .1; k = ease(t, g - .8, g); clerk(400, 440, 1.6, 0.3, look=.3 * math.sin(t * 9) * (t > h), brow=-3, L=(-150, 280), R=(lerp(150, 330, k), lerp(250, 60, k)), hold=(lambda x, y: sheet_cert(x, y)) if k > .05 else None); rect(-50, 800, W + 100, 80, 'red')
        text('VERY', 1590, 340, 108 * pop(t, h - .5), 'gold', f='heavy', sp=6); text('WORRIED', 1590, 470, 108 * pop(t, h), 'paper', f='heavy', sp=4)
def sheet_cert(x, y):
    with at(x + 70, y - 60, 6): rect(-120, -90, 240, 170, 'gold'); rect(-110, -80, 220, 150, 'paper'); text('CERTIFICATE', 0, -30, 28, 'red', f='heavy'); [rect(-80, 0 + 20 * i, 160, 6, 'black') for i in range(3)]
@scene
def letter(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3; m = s.cap(0, 1) - .1
    if t < b:
        fill('gold'); g = ease(t, m, m + .4)
        rect(620, 80, 640, 260, 'black'); text('EPISTEMOLOGY OF THE', 940, 180, 42, 'paper', f='body', sp=3); text('EXACT SCIENCES', 940, 250, 62, 'paper', f='head', sp=4)
        for i, (x, kw) in enumerate(((220, dict(coat='black', beard='black')), (500, dict(coat='blue', hair='orange')), (800, dict(coat='plum', hair='paper', beard='paper')))): person(x, 715, 1.35, look=[1, -1, 1][i], t=t + i, **kw); [text('z', x + 80 + 26 * j, 380 - 40 * j - 14 * ((t * .7 + i * .3) % 1), 44 + 14 * j, 'black', bumpy(t, .6 + .2 * j, m + .5), 'heavy') for j in range(2)]
        if g > 0: rect(-50, 0, W + 100, PIC, 'black', .84 * g); poly([(1110, -40), (880, 870), (1360, 870)], 'gold', g); text('JOHN', 1610, 260, 60, 'gold', g, 'heavy', sp=5); text('VON NEUMANN', 1610, 335, 60, 'gold', g, 'heavy', sp=5); text('26', 1610, 500, 150, 'paper', g, 'heavy')
        person(1110, lerp(715, 740, g), lerp(1.35, 1.7, g), 'black', look=lerp(-1, .9, g), t=t); f = s.cap(0, 2)
        if t > f: [gear(1110 + 210 * math.cos(a), 250 + 130 * math.sin(a), 40 + 14 * (i % 3), t * (5 if i % 2 else -5), ('red', 'paper', 'blue')[i % 3], 9, 'black') for i, a in enumerate((-2.9, -2.2, -1.57, -.95, -.25)) if t > f + .12 * i]
        oval(960, 850, 1300, 160, 'plum'); oval(960, 832, 1300, 150, 'orange')
    elif t < c:
        fill('blue'); w = s.cue('wrote') - .2; rect(-50, 700, W + 100, 180, 'black'); rect(1579, 330, 22, 380, 'gold'); poly([(1470, 400), (1530, 290), (1650, 290), (1710, 400)], 'gold'); person(420, 710, 1.75, 'black', look=.8, arms=(None, (150 + 12 * math.sin(t * 16), 10)), t=t); rect(160, 700, 900, 26, 'orange')
        rect(640, 660, 320, 42, 'paper'); [rect(655, 668 + 11 * i, 280 * ramp(t, b + .3 + .5 * i, b + .8 + .5 * i), 5, 'black') for i in range(3)]; z = pop(t, b + .9); rect(960, 110, 500 * z, 170 * z, 'paper', r=8); text('no office can vouch', 1210, 185, 44 * z, 'black', f='head'); text('for itself!', 1210, 240, 44 * z, 'red', f='heavy'); k = ramp(t, w, w + 1.1); x, y = lerp(800, 2100, k), 640 - 330 * math.sin(math.pi * k * .8)
        if k > 0:
            with at(x, y, -10): rect(-90, -58, 180, 116, 'paper'); line([(-86, -54), (0, 14), (86, -54)], 7, 'black'); dot(0, 16, 14, 'red'); [line([(-130, -30 + 30 * i), (-240 - 30 * i, -26 + 30 * i)], 8, 'gold') for i in range(3)]
    else:
        fill('red'); h = s.cue('three') - .1
        for i, (n, who, k, col) in enumerate(((17, 'GÖDEL', b, 'blue'), (20, 'VON NEUMANN', b, 'black'))):
            x = 520 + 880 * i
            with at(x, 0, 2 - 4 * i): rect(-230, 90, 460, 540, 'black', r=10); rect(-212, 108, 424, 504, 'paper'); text('NOVEMBER 1930', 0, 186, 40, 'red', f='heavy', sp=2); text(str(n), 0, 500, 300, 'black', f='heavy', sp=-6); [ring(q, 94, 20, 8, 'gold') for q in (-120, 120)]
            text(who, x, 730, 66, 'paper', f='heavy', sp=4)
        arrow([(790, 400), (1130, 400)], 18, 'gold', 1, ramp(t, h, h + .4), smooth=False); text('3 days', 950, 350, 70 * pop(t, h + .1), 'gold', f='heavy')
@scene
def not_(s, t):
    b, c, d, e = [s.line(i)[0] - .3 for i in (1, 2, 3, 4)]
    if t < b:
        fill('plum'); [(line([(130 + 280 * i, -10), (270 + 280 * i, 90), (410 + 280 * i, -10)], 6, 'paper', smooth=True), [poly([(x - 34, 44 + 18 * (j == 1)), (x + 34, 44 + 18 * (j == 1)), (x, 120 + 18 * (j == 1))], ('red', 'gold', 'blue')[(i + j) % 3]) for j, x in enumerate((190 + 280 * i, 270 + 280 * i, 350 + 280 * i))]) for i in range(7)]
        rect(-50, 760, W + 100, 110, 'orange'); m = lambda i: 12 * abs(math.sin(t * 4 + i)); g = s.cue('mean') - .4
        for i, (x, kw) in enumerate(((210, dict(coat='gold', hair='orange')), (500, dict(coat='blue', hair='black', beard='black')), (1440, dict(coat='red', hair='paper')), (1720, dict(coat='gold', hair='black', glasses=True)))): person(x, 800 - m(i), 1.35, look=1 if x < 900 else -1, t=t + i, **kw); z = pop(t, .7 + .35 * i); q = ('Nothing is true!', 'It’s all relative!', 'The soul!', 'My horoscope!')[i]; rect(x - 175, 160 + 120 * (i % 2) + 40, 350 * z, 84 * z, 'paper', r=20); text(q, x, 256 + 120 * (i % 2), 42 * z, 'black', f='body')
        G(965, 850, t, ['Gödel’s', 'theorem'], w=340, h=230, size=70, hatc='gold', tilt=2 * math.sin(t * 6), arms=((-200, -40), (205, -150)))
    elif t < c:
        fill('gold'); k = b + .3; text('“Nothing is certain”', 960, 200, 96, 'black', 1, 'body'); line([(500, 172), (1420, 172)], 18, 'red', 1, ramp(t, s.cue('nothing') + .4, s.cue('nothing') + .8))
        rect(-50, 790, W + 100, 80, 'orange'); q = ('2', '+', '2', '=', '4'); f = s.cue('fine') - .1
        for i, z in enumerate(q): x = 480 + 240 * i; j = 40 * abs(math.sin((t - k) * 6 - i * .6)) * (t > f); w = pop(t, k + .1 * i); card(x, 830 - j, z, w=170, h=200, size=130, s=max(w, .001), t=t + i, hatc='red' if z in '24' and i != 2 else 'black')
    elif t < d:
        fill('night'); m = s.cue('moon') - .2; [dot(rnd(i, 7) * 1900, rnd(i, 8) * 520, 4, 'paper') for i in range(40)]; dot(1330, 330, 230, 'gold'); [dot(1330 + x, 330 + y, z, 'orange') for x, y, z in ((-80, -60, 44), (60, 40, 60), (-30, 110, 30), (110, -90, 26))]
        text('“Anything goes”', 520, 190, 90, 'paper', 1, 'body'); line([(210, 162), (840, 162)], 18, 'red', 1, ramp(t, s.cue('goes') + .1, s.cue('goes') + .5)); person(480, 866, 1.9, 'orange', hair='gold', look=1, arms=(None, (150, -230)), t=t); z = pop(t, m)
        if z > 0: rect(800, 610, 560 * z, 130 * z, 'paper', r=26); text('It’s cheese.', 1080, 698, 76 * z, 'black', f='heavy')
    elif t < e:
        n = s.cue('door') - 1.6; here = s.cap(3, 1); fill('sky'); rect(-50, 760, W + 100, 110, 'black'); block(480, 770, 620, 590, 'gold', 4, t, num='No. 1'); block(1400, 770, 620, 690, 'blue', 5, t, num='No. 2'); nx = s.cue('next') - .3; x, mv = path(t, [(d, 480), (nx, 480), (nx + 1.3, 1400)]); st = nx + 1.75
        G(x, 850, t, NOPROOF[:2] + ['in office No. 1.'], w=400, h=240, size=52, walk=x if mv else None, marks=(lambda: mark('PROVED', 0, -112, 70, 1, -12)) if t > st else None); y = lerp(-200, 560, inn(t, st - .3, st)) if t < st else lerp(560, -300, ease(t, st + .15, st + .5)); stamp(1400, y, 2., 'blue') if t > st - .3 else None
        a = ramp(t, here, here + .1) * (1 - ramp(t, nx, nx + .2)); text('can be proved…', 960, 90, 1, 'black', a)
    else:
        fill('blue'); rect(-50, 760, W + 100, 110, 'night'); n = s.cue('single') - .2
        for i in range(9): k = pop(t, e + .1 + .1 * i); block(110 + 212 * i, 770, 180, (250 + 330 * rnd(i, 3)) * k, ('red', 'gold', 'orange', 'plum', 'green')[i % 5], 4, t, num=f'No. {i + 1}'); card(110 + 212 * i + 40, 852, '?', w=150, h=110, size=70, s=.8 * max(k, .001), hatc='red', t=t + i, legs=.7)
@scene
def turing(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3; n = s.cue('no') - .1
    if t < b:
        fill('gold'); rect(-50, 790, W + 100, 80, 'orange'); rect(640, 260, 640, 480, 'black', r=20); rect(670, 290, 580, 130, 'paper', r=8); text('WILL IT GET A STAMP?', 960, 371, 43, 'black', f='heavy', sp=1); [gear(800 + 160 * i, 560, 88, t * (2 if i % 2 else -2) + .16 * i, ('red', 'paper', 'blue')[i], 10, 'black') for i in range(3)]; rect(560, 680, 90, 24, 'black'); rect(1270, 680, 90, 24, 'black')
        for i in range(4): x = (t * 260 + 260 * i) % 1040 - 420; card(x, 850, ('6 > 2', '5 + 5 = 9', '4 is even', '?')[i], w=170, h=120, size=40, walk=x, t=t, hatc='red' if i == 3 else 'black', legs=.8) if x < 590 else None
        k = s.cue('pick') if any(w[0] == 'pick' for w in s.words) else b - 1; [(rect(1370, 330 + 200 * i, 470, 150, ('blue', 'red')[i], r=8), text(('YES', 'NEVER')[i], 1605, 436 + 200 * i, 92, 'paper', f='heavy', sp=6)) for i in (0, 1)]
    else:
        fill('blue' if t < c else 'red'); y = 610; off = (t * 1.6 // 1 + ease(t * 1.6 % 1, .2, .8)) * 150; rect(-50, y - 80, W + 100, 170, 'black')
        for i in range(-1, 15): x = i * 150 - off % 150; j = int(i + off // 150); rect(x + 6, y - 68, 138, 146, 'paper'); text('01'[int(rnd(j, 4) * 2)], x + 75, y + 42, 110, 'black', f='heavy')
        poly([(960, y - 90), (900, y - 170), (1020, y - 170)], 'gold'); rect(800, y - 330, 320, 170, 'gold', r=8); [dot(870 + 90 * i, y - 245, 26, 'black' if int(t * 5) % 3 != i else 'red') for i in range(3)]
        if t < c: person(330, y - 80, 1.5, 'gold', hair='black', look=.8, t=t); text('ALAN TURING, 1936', 1500, 250, 60, 'paper', ease(t, b + .4, b + .7), 'heavy', sp=3); text('24', 1500, 420, 130, 'gold', ease(t, s.cue('twentyfour') - .1, s.cue('twentyfour') + .1), 'heavy')
        else: k = pop(t, n); text('NO.', 420, 420, 270 * k, 'paper', f='heavy'); g = s.cue('computer') - .1; text('(the computer)', 1510, 360, 76, 'gold', ease(t, g, g + .3), 'heavy')
def bump(n, b):
    """Write n in hereditary base b and turn every b into b + 1."""
    r = e = 0
    while n: n, d = divmod(n, b); r += d * (b + 1) ** bump(e, b); e += 1
    return r
def good(n, k):
    L, b = [n], 2
    for _ in range(k): n = bump(n, b) - 1; b += 1; L.append(n)
    return L
RUN = good(4, 60)
def power(x, y, L, z, a=1., c='black', hot='red'):
    """A sum such as 2·3²+2·3+2: pieces are (text, size step, is a base)."""
    w = sum(tw(q, z * (.6 if u else 1), 'heavy') for q, u, h in L); x -= w / 2
    for q, u, h in L: k = z * (.6 if u else 1); text(q, x, y - (z * .46 if u else 0), k, hot if h else c, a, 'heavy', 'l'); x += tw(q, k, 'heavy')
@scene
def goodstein(s, t):
    b, c, d, e, f = [s.line(i)[0] - .3 for i in (1, 2, 3, 4, 5)]
    if t < b:
        fill('gold'); rect(-50, 790, W + 100, 80, 'orange'); k = s.cap(0, 2) - .2; x, mv = path(t, [(k, 600), (k + 1.6, -300)]); G(x, 850, t, NOPROOF, w=440, h=260, size=54, walk=x if mv else None, tilt=-3 * (t > s.cue('cares') - .3) * (not mv)); x, mv = path(t, [(k + .4, 2150), (k + 2.0, 1180)]); card(x, 850, ['Every run', 'ends at zero.'], w=460, h=260, size=62, walk=x if mv else None, t=t, hatc='blue', hatup=50 * bumpy(t, k + 2.3, k + 2.7)); z = pop(t, s.cue('cheating') - .1)
        if z > 0 and t < k + .5: rect(960, 200, 560 * z, 150 * z, 'paper', r=26); text('That’s cheating!', 1240, 295, 64 * z, 'black', f='body')
    elif t < d:
        fill('blue'); w, th, sv, tk = s.cue('twos') - .1, s.cue('three') - .1, s.cue('twentyseven') - .1, s.cap(1, 2) - .1; q = [w, th, sv, tk, c + .5, s.cue('four', 1) - .1, s.cap(2, 1) - .1, s.cap(2, 2) - .1]
        if t < c:
            text('4', 380, 300, 260 * pop(t, b + .5), 'gold', f='heavy'); text('=', 640, 280, 130, 'paper', ramp(t, w, w + .1), 'heavy'); power(960, 300, [('2', 0, 1), ('2', 1, 1)], 230, ramp(t, w, w + .1), 'paper', 'red')
            if t > th: arrow([(930, 330), (930, 385)], 14, 'gold', 1, ramp(t, th, th + .3), smooth=False); power(960, 660, [('3', 0, 1), ('3', 1, 1)], 230, ramp(t, th + .2, th + .3), 'paper', 'gold')
            text('= 27', 1330, 650, 170, 'paper', ramp(t, sv, sv + .1), 'heavy'); text('− 1  =  26', 1330, 800, 120, 'gold', ramp(t, tk, tk + .1), 'heavy')
        else:
            m = [c + .4, s.cue('four', 1) - .2, s.cap(2, 1) - .1, s.cap(2, 2) - .1]; text('26', 210, 230, 130, 'gold', f='heavy'); text('=', 370, 225, 90, 'paper', ramp(t, m[0], m[0] + .1), 'heavy'); power(900, 230, [('2·', 0, 0), ('3', 0, 1), ('2', 1, 0), (' + 2·', 0, 0), ('3', 0, 1), (' + 2', 0, 0)], 130, ramp(t, m[0], m[0] + .1), 'paper', 'red')
            if t > m[1]: arrow([(900, 262), (900, 320)], 12, 'gold', 1, ramp(t, m[1], m[1] + .3), smooth=False); power(900, 470, [('2·', 0, 0), ('4', 0, 1), ('2', 1, 0), (' + 2·', 0, 0), ('4', 0, 1), (' + 2', 0, 0)], 130, ramp(t, m[1] + .2, m[1] + .3), 'paper', 'gold')
            text('= 42 − 1', 1610, 470, 100, 'paper', ramp(t, m[2], m[2] + .1), 'heavy')
            for i, z in enumerate(('4', '26', '41', '60', '83')): a = [c, c, *[s.cue(k) - .1 for k in ('fortyone', 'sixty', 'eightythree')]][i]; g = pop(t, a) if i > 1 else 1; rect(120 + 350 * i, 610, 290, 180 * g, 'paper' if i < 4 else 'gold', r=8); text(z, 265 + 350 * i, 735, 120 * g, 'black' if i < 2 else 'red' if i < 4 else 'black', f='heavy')
    elif t < e:
        g = s.cap(3, 1) - .2; h = s.cap(3, 2) - .1
        if t < g:
            fill('red'); n = 1 + int(ramp(t, d, g) ** 1.3 * 58); m = max(RUN[:n + 1]); pts = [(140 + 1640 * i / max(n, 1), 770 - 600 * RUN[i] / m) for i in range(n + 1)]; w = 1640 / max(n, 1); [rect(x - w * .4, y, w * .8, 790 - y, 'gold' if i % 2 else 'orange') for i, (x, y) in enumerate(pts)]; rect(-50, 790, W + 100, 80, 'black'); text(format(RUN[n], ','), 380, 230, 150, 'paper', f='heavy'); text(f'step {n}', 380, 320, 60, 'black', f='body')
        elif t < h:
            fill('black'); u = t - g; [text(''.join(str(int(rnd(j, i + int(u * 6)) * 10)) for i in range(44)), 960, 120 + 78 * j, 70, ('gold', 'orange', 'red')[j % 3], .5, 'heavy') for j in range(10)]; rect(330, 300, 1260, 250, 'paper', r=8); text('121,210,695 digits', 960, 410, 120, 'black', f='heavy'); text('in the number of steps', 960, 500, 64, 'red', f='body')
        else:
            fill('gold'); k = inn(t, h + .2, h + 1.6); rect(-50, 790, W + 100, 80, 'orange'); line([(120, 780), (900, 160), (1040, 120), (1180, 160), (1600, 775)], 22, 'red', 1, 1, True); x, y = lerp(1040, 1600, k), lerp(120, 770, k ** 1.2); dot(x, y - 26, 36, 'black'); text('0', 1740, 780, 260 * pop(t, h + 1.6), 'blue', f='heavy')
    elif t < f:
        fill('mint'); r = s.cap(4, 2) - .1; rect(-50, 790, W + 100, 80, 'green')
        for i in range(7): x = 150 + 270 * i; hh = 160 + 60 * i; line([(x - 110, 790), (x - 20, 780 - hh), (x + 10, 770 - hh), (x + 40, 780 - hh), (x + 110, 790)], 12, 'blue' if i % 2 else 'red', 1, ramp(t, e + .2 + .12 * i, e + .9 + .12 * i), True); text(str(i + 2), x, 850, 54, 'paper', f='heavy'); text('0', x + 112, 780, 50, 'black', ramp(t, e + 1. + .12 * i, e + 1.1 + .12 * i), 'heavy')
        a = ramp(t, r, r + .15); rect(180, 90, 980, 230, 'paper', a, r=8); text('TRUE', 390, 190, 90, 'blue', a * 1, 'heavy', sp=4); text('for every starting number', 830, 185, 48, 'black', a, 'body'); g = s.cue('prove') - .5; text('No proof in ordinary arithmetic', 670, 280, 56, 'red', a * ramp(t, g, g + .1), 'heavy')
    else:
        fill('blue'); rect(-50, 760, W + 100, 110, 'night'); q = s.cap(5, 1); block(520, 770, 700, 730 * min(1, out(t, f, f + .5)), 'gold', 6, t, num='No. 2'); mark('PROVED', 520, 300, 110, ramp(t, f + 1.0, f + 1.05), -9, 'blue')
        for i in range(6): x, mv = path(t, [(q - .3 + .12 * i, 2200 + 200 * i), (q + 1.1 + .12 * i, 1010 + 170 * i)]); card(x, 850, '?', w=150, h=120, size=74, hatc='red', walk=x if mv else None, t=t + i)
@scene
def end(s, t):
    a, b, c, d = [s.line(i)[0] for i in range(4)]; ab = s.cap(0, 1); office(t, wall='gold'); ct = s.cue('counter')
    st = max(0, 1 - abs((t * .9) % 1 - .5) / .3); busy = 0 if t > c - .3 else 1; e = st * busy
    clerkx = path(t, [(c + .9, 560), (c + 2.0, 1250)]) if t > c else (560, False); X = clerkx[0]; K = c + 1.0
    if t < d - .9: clerk(560, 400, 1.12, t, look=.9 if t < c else .4, nod=.8 * e, L=(-190, 214), R=(lerp(230, 330, e), lerp(150, 176, e)), hold=lambda x, y: stamp(x, y - 6, .95, 'blue' if int(t * .9) % 3 else 'red'))
    desk(1010)
    Q = ('1 + 1 = 2', '9 > 4', '7 is prime', '5 is even', '12 = 3 × 4', '8 = 2 × 4', '3 + 4 = 7')
    for i in range(16):
        k = .35 + i / .9 * 1.0; w = Q[i % 7]
        if k < c - .5: ok = 'even' not in w; x, mv = path(t, [(k - 1.1, 1750), (k - .2, 1010), (k + .25, 1010), (k + 1.5, -260)]); (card(x, 850, w, walk=x if mv else None, t=t, marks=(lambda: mark('PROVED' if ok else 'DISPROVED', 0, -64, 30, 1, -12)) if t > k + .1 else None) if k - 1.1 < t < k + 1.5 else None)
    # Hilbert's words over the door, then the chair
    g = ramp(t, c, c + .1) * (1 - ease(t, d - .7, d - .4)); rect(1130, 170, 700, 210, 'black', g); text('WE MUST KNOW.', 1480, 255, 66, 'paper', g, 'heavy', sp=3); r = s.cap(2, 0) + 1.3; text('WE WILL KNOW.', 1480, 340, 66, 'gold', g * ramp(t, r, r + .1), 'heavy', sp=3)
    sit = ease(t, d + 1.6, d + 2.1); cx = lerp(1180, 1560, ease(t, d - .2, d + 1.0)); kx = 1000 + 0 * cx
    if t >= d - .9:
        up = ease(t, d - .9, d - .4); w = lerp(700, 1210, ease(t, d - .2, d + 1.)) if t < d + 3 else 1210; clerk(w, 610 + (abs(math.sin(w / 36)) * 7 if d - .2 < t < d + 1 else 0), 1., t, look=.9, nod=.5 * bumpy(t, d + 2.1, d + 2.5), L=(-120, 200), R=(lerp(190, 240, sit), 60 + 50 * sit)); line([(w - 40, 850), (w - 40, 800)], 1, 'black')
    chair = t > d - .2; x0 = 1590
    if chair: X = lerp(960, x0, ease(t, d - .2, d + 1.)); rect(X - 110, 726, 220, 20, 'red'); [rect(X + q, 740, 14, 112, 'black') for q in (-104, 90)]; rect(X + 92, 520, 16, 220, 'black'); rect(X + 78, 530, 30, 120, 'red')
    w = 300
    with at(0, 0): G(lerp(1590 if t < d - .2 else 1590, x0, sit), 850 - 30 * sit * 0 - (0 if not chair else 60 * math.sin(math.pi * ramp(t, d + .7, d + 1.4)) if t < d + 1.4 else 0) + 0 - (26 * ease(t, d + .7, d + 1.4) if chair else 0), t, ['?'] if 0 else NOPROOF, w=330, h=220, size=44, legs=lerp(1, .98, sit) if not chair else lerp(1, .12, ease(t, d + .9, d + 1.5)) , ticket='G' if t < d else None, lift=t < c, hatup=60 * bumpy(t, d + 2.3, d + 2.8)) if not chair or t < d + .9 else None
    if chair and t >= d + .9:
        u = ease(t, d + .9, d + 1.4); G(x0, lerp(850, 732, u), t, NOPROOF, w=330, h=220, size=44, legs=lerp(1, .05, u), hatup=60 * bumpy(t, d + 2.3, d + 2.8), arms=((-215, -90 - 40 * bumpy(t, d + 2.9, d + 3.6)), (192, -40)))
        for q in (-1, 1): sw = 14 * math.sin(t * 3 + q); line([(x0 + q * 52, 748), (x0 + q * 52 - 4, 790), (x0 + q * 52 + sw, 826)], 11, 'black', u); poly([(x0 + q * 52 + sw - 12, 836), (x0 + q * 52 + sw - 12, 820), (x0 + q * 52 + sw + 12, 820), (x0 + q * 52 + sw + 30, 836)], 'black', u)
        k = ease(t, d + 2.4, d + 2.9)
        if k > 0: hx, hy = x0 - 215, 732 - 100 - 40 * bumpy(t, d + 2.9, d + 3.6); rect(hx - 34, hy - 46, 52, 42, 'paper', k, r=6); ring(hx - 40, hy - 26, 13, 6, 'paper', k); rect(hx - 44, hy - 4, 74, 7, 'black', k); [line([(hx - 20 + 18 * i, hy - 58), (hx - 26 + 18 * i, hy - 74), (hx - 16 + 18 * i, hy - 92)], 5, 'black', .5 * k, 1, True) for i in range(2)]
@scene
def credit(s, t):
    fill('blue'); rect(-50, 760, W + 100, 110, 'night'); dot(960, 400, 330, 'night'); a = .5; text('UIO + CLAUDE', 960, 380, 128, 'paper', ease(t, a, a + .2), 'heavy', sp=4); mark('PROVED', 960, 560, 96, ramp(t, s.cap(0, 1), s.cap(0, 1) + .05), -8, 'red')
    q = s.cap(0, 1) + .5; G(330, 820, t, ['Thanks', 'for watching.'], w=360, h=230, size=58, hatup=70 * math.sin(math.pi * ramp(t, q, q + 1))); clerk(1620, 560, 1.1, t, look=-.6, nod=.5 * bumpy(t, q + .5, q + 1.), L=(-170, 200), R=(140, 200)); rect(1370, 780, 500, 26, 'black'); rect(1390, 806, 460, 80, 'red')

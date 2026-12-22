"""The shots, first half: from the radio to the numbers. Each function draws one shot at u seconds from its start."""
import math
import press as P
from press import W, PIC, arc, arrow, at, card, clamp, clerk, clip, counter, dot, draw, ease, fill, hand, hat, inn, lerp, line, mark, out, oval, person, pie, poly, pop, ramp, rect, ring, rnd, stamp, text, tw
SCENES = {}
def scene(f): SCENES[f.__name__.rstrip('_')] = f; return f
def path(t, K):
    """A position from (time, x) stops: returns x and whether it is moving."""
    if t <= K[0][0]: return K[0][1], False
    for (a, x), (b, y) in zip(K, K[1:]):
        if t < b: k = ramp(t, a, b); return lerp(x, y, k * k * (3 - 2 * k) if abs(y - x) < 500 else k), x != y
    return K[-1][1], False
def walker(t, K, y, words, **kw): x, mv = path(t, K); card(x, y, words, walk=abs(x) if mv else None, t=t, **kw); return x
def G(x, y, t, words='?', **kw):
    """The sentence that waits."""
    kw = dict(dict(hatc='red', w=230, h=170, size=84 if words == '?' else 34), **kw); card(x, y, words, t=t, **kw)
NOPROOF = ['This sentence', 'has no proof', 'in this office.']
def gear(x, y, r, rot, color, n=10, hole=None):
    pts = []
    for i in range(n):
        for a, q in ((-.30, r * .80), (-.17, r), (.17, r), (.30, r * .80)): b = rot + (i + a) * math.tau / n; pts.append((x + q * math.cos(b), y + q * math.sin(b)))
    poly(pts, color)
    if hole: dot(x, y, r * .3, hole)
def clock(x, y, r, t, fast=1.):
    dot(x, y, r, 'black'); dot(x, y, r * .87, 'paper'); [line([(x + r * .7 * math.sin(i * math.tau / 12), y - r * .7 * math.cos(i * math.tau / 12)), (x + r * .8 * math.sin(i * math.tau / 12), y - r * .8 * math.cos(i * math.tau / 12))], r * .05, 'black') for i in range(12)]
    m = t * fast * .1; [line([(x, y), (x + r * L * math.sin(a), y - r * L * math.cos(a))], r * w, 'black') for a, L, w in ((m, .66, .06), (m / 12 + 2, .44, .09))]; dot(x, y, r * .09, 'red')
def pigeonholes(x, y, n, m, seed=0, c='orange', z=64):
    rect(x - 8, y - 8, n * z + 16, m * z + 16, c)
    for i in range(n):
        for j in range(m):
            rect(x + i * z + 5, y + j * z + 5, z - 10, z - 10, 'black')
            for k in range(int(rnd(seed, i, j) * 4.5)): rect(x + i * z + 10, y + (j + 1) * z - 14 - k * 9, z - 20 - rnd(seed, i, j, k) * 10, 6, ('paper', 'gold', 'sky')[int(rnd(seed, j, i, k) * 3)])
def office(t, wall='gold', sign='OFFICE OF PROOFS', end=960, k=1.):
    """Wall, sign, shelves, clock and the counter with its window; the floor runs to the right."""
    fill(wall); rect(-50, 790, W + 100, 80, 'orange' if wall == 'gold' else 'black'); pigeonholes(60, 200, 4, 5, 1); clock(1010, 250, 74, t)
    w = tw(sign, 58, 'heavy', 6) + 70
    with at(620, lerp(-140, 0, k)): line([(-w * .4, -40), (-w * .4, 40)], 6, 'black'); line([(w * .4, -40), (w * .4, 40)], 6, 'black'); rect(-w / 2, 36, w, 88, 'black'); text(sign, 0, 100, 58, 'gold' if wall != 'gold' else 'paper', f='heavy', sp=6)
def desk(end=960, y=640): rect(-50, y, end + 50, 26, 'black'); rect(-50, y + 26, end + 20, PIC, 'blue'); [rect(60 + 230 * i, y + 62, 170, PIC, 'night') for i in range(4)]
def sheet(x, y, w, h, rot=0, n=0, color='paper', s=1.):
    with at(x, y, rot, s): rect(-w / 2, -h / 2, w, h, color); [rect(-w / 2 + 16, -h / 2 + 20 + 20 * i, (w - 32) * (.6 + .4 * rnd(i, n)), 6, 'black') for i in range(n)]
def waves(x, y, t, n=7, r=1300, w=15, color='sky', a0=0.):
    for i in range(n): q = (i + t * .55) % n / n; arc(x, y, 60 + r * q, -90 + a0, 90 + a0, w * (1 - q * .6), color, min(1, 4 * q) * (1 - q) ** .6)


@scene
def radio(s, t):
    b, c = s.line(2)[0] - .35, s.line(3)[0] + 1.6; cal = s.line(3)[0] - .4
    if t < b:
        fill('blue'); w = s.cap(1, 2); m = 1420
        with clip(0, 0, W, PIC): waves(610, 470, t)
        for i in range(9): h = 90 + rnd(i) * 170; rect(700 + i * 142, PIC - h, 120, h, 'night'); rect(700 + i * 142 + 44, PIC - h - 40 * (i % 3), 32, 60, 'night'); [rect(720 + i * 142 + 34 * q, PIC - h + 26, 16, 26, 'gold') for q in range(3) if rnd(i, q) > .4]
        nod = .5 * max(0, math.sin(t * 5)) * (t > s.line(1)[0]); person(330, 870, 2.05, 'black', hair=None, beard='paper', hatc='paper', look=.7, t=t)
        line([(600, 870), (600, 560)], 14, 'black'); dot(600, 520, 48, 'black'); [line([(562, 500 + 18 * i), (638, 500 + 18 * i)], 5, 'gold') for i in range(3)]
        k = 1 - ease(t, w - .5, w - .1); text('KÖNIGSBERG', 1230, 190, 124, 'paper', k * ease(t, .5, .8), 'heavy', sp=8); text('8 SEPTEMBER 1930', 1230, 290, 66, 'gold', k * ease(t, 1.2, 1.5), sp=8)
        for i, z in enumerate(('WIR MÜSSEN WISSEN.', 'WIR WERDEN WISSEN.')):
            t0 = w + (1.15 if i else .05); text(z, 1230, 210 + 138 * i, 108 * (1.25 - .25 * out(t, t0, t0 + .25)), ('paper', 'gold')[i], ramp(t, t0, t0 + .12), 'heavy', sp=2)
    elif t < cal:
        fill('mint'); rect(-50, 700, W + 100, 200, 'green'); dot(1480, 260, 130, 'gold'); q = out(t, b, b + .5)
        for x, z in ((250, 1.), (1690, 1.25), (1480, .8)): poly([(x, 720 - 460 * z), (x - 92 * z, 720), (x + 92 * z, 720)], 'green'); rect(x - 9, 700, 18, 50, 'black')
        with at(960, 780, 0, 1, q): rect(-330, -420, 660, 430, 'slate'); pie(0, -410, 330, 180, 360, 'slate'); rect(-390, -30, 780, 60, 'black'); text('DAVID HILBERT', 0, -420, 56, 'paper', f='head', sp=8); text('1862 – 1943', 0, -350, 40, 'paper', f='body', sp=4); text('WIR MÜSSEN WISSEN', 0, -220, 50, 'gold', f='head', sp=3); text('WIR WERDEN WISSEN', 0, -145, 50, 'gold', f='head', sp=3)
        [(line([(x, 800), (x, 770)], 6, 'black'), dot(x, 762, 13, k)) for x, k in ((560, 'red'), (600, 'gold'), (1335, 'red'), (1372, 'paper'))]
    elif t < c + .5:
        fill('red'); f = s.cue('before') - .1; n = 7 if t > f + .25 else 8; k = ramp(t, f, f + .5); sy = abs(1 - 2 * k)
        rect(690, 90, 540, 690, 'black', r=10); rect(710, 110, 500, 650, 'paper'); text('SEPTEMBER', 960, 200, 70, 'red', f='heavy', sp=6)
        with at(960, 230, 0, 1, max(sy, .02)): rect(-250, 0, 500, 530, 'paper'); text(str(n), 0, 440, 480, 'black', f='heavy'); text('MONDAY' if n == 8 else 'SUNDAY', 0, 508, 50, 'black', f='body', sp=8)
        [ring(x, 96, 24, 9, 'gold') for x in (800, 1120)]
    else:
        fill('gold'); rect(160, 60, 330, 380, 'sky'); rect(320, 60, 10, 380, 'paper'); rect(160, 240, 330, 10, 'paper'); rect(620, 80, 640, 260, 'black'); text('EPISTEMOLOGY OF THE', 940, 180, 42, 'paper', f='body', sp=3); text('EXACT SCIENCES', 940, 250, 62, 'paper', f='head', sp=4)
        k = s.cue('mentioned'); up = ease(t, k - .5, k); turn = ease(t, k + 1.6, k + 2.2)
        for i, (x, kw) in enumerate(((220, dict(coat='black', beard='black')), (500, dict(coat='blue', hair='orange')), (800, dict(coat='plum', hair='paper', beard='paper')), (1090, dict(coat='black', hair='black')))): person(x, 700 + 6 * math.sin(t * 2.1 + i), 1.35, look=[1, -1, 1, lerp(-1, 1.3, turn)][i], t=t + i, **kw)
        person(1560, 715, 1.22, 'red', glasses=True, look=-.4, arms=(None, (130, lerp(-60, -270, up))), t=t); oval(960, 830, 1300, 160, 'plum'); oval(960, 812, 1300, 150, 'orange'); [sheet(300 + 270 * i, 762 + 14 * (i % 2), 130, 46, 6 * (i % 3 - 1), 2) for i in range(6)]
        q = pop(t, k + .1, .35)
        with at(1660, 330, 0, q): rect(-215, -130, 430, 160, 'paper', r=26); poly([(-60, 22), (-10, 22), (-72, 78)], 'paper'); text('It can’t work.', 0, -28, 58, 'black', f='body')
@scene
def title(s, t):
    fill('gold'); dot(1330, 420, 400 * out(t, .1, .7), 'blue'); rect(-50, 800, W + 100, 90, 'orange')
    for i, (w, z, y) in enumerate((('THIS', 190, 210), ('SENTENCE', 190, 385), ('HAS NO', 190, 560), ('PROOF', 190, 735))): a = .5 + .32 * i; text(w, 110 - 60 * (1 - out(t, a, a + .3)), y, z, ('black', 'black', 'red', 'black')[i], ramp(t, a, a + .1), 'heavy', 'l', sp=2)
    [text(z, 1800, 190 + 116 * i, 104, 'black', ramp(t, 2. + .1 * i, 2.1 + .1 * i), 'zhb') for i, z in enumerate('此句无法证明')]
    x, mv = path(t, [(1.7, 2100), (3.3, 1400)]); G(x, 822, t, w=300, h=220, size=130, walk=x if mv else None, tilt=4 * math.sin(t * 3) * (not mv) * (t < 3.7), hatup=60 * math.sin(math.pi * ramp(t, 3.9, 4.6)), arms=((-176, -30), (176, -30 - 190 * math.sin(math.pi * ramp(t, 3.8, 4.7)))))
@scene
def office_(s, t):
    a, m = s.line(2)[0] - .3, s.line(3)[0] - .4; L, B, S = s.cue('list'), s.cue('book'), s.cue('stamps')
    if t < a or t >= m:
        office(t, k=out(t, .2, .8) if t < a else 1.); g = ease(t, m + .4, m + 1.) if t >= m else 0; up = out(t, 1.6, 2.2); lk = -.8 if L - .2 < t < B else .8 if B < t < a else 0
        x, y = 560, lerp(900, 400, up)
        if g < .5: clerk(x, y, 1.12, t, look=lk, L=(-190, 214), R=(190, 214), nod=max(0, math.sin(t * 4)) * .2)
        else:
            clerk(x, y, 1.12, .3, L=(-190, 200 + 20 * math.sin(t * 6)), R=(190, 200 - 20 * math.sin(t * 6))); rect(x - 66, y + 66, 132, 190, 'black'); r = t * 2.2; gear(x - 14, y + 116, 46, r, 'gold', hole='black'); gear(x + 40, y + 176, 38, -r * 46 / 38 + .3, 'red', 9, hole='black'); gear(x - 26, y + 220, 30, r * 1.5, 'paper', 8, hole='black')
            with at(x + 122, y + 60, 0, math.cos(r * 1.4), 1): rect(-8, -8, 60, 16, 'black'); ring(70, -24, 24, 14, 'black'); ring(70, 24, 24, 14, 'black')
        desk(1010)
        q = pop(t, L - .1)
        with at(270, 560, -5, q): rect(-105, -150, 210, 230, 'paper'); text('AGREED', 0, -108, 34, 'red', f='heavy', sp=3); [(dot(-78, -70 + 36 * i, 6, 'black'), rect(-60, -74 + 36 * i, 130 - 26 * (i % 2), 8, 'black')) for i in range(4)]
        q = pop(t, B - .1)
        with at(850, 630, 0, q): rect(-92, -140, 184, 140, 'red'); rect(-92, -140, 22, 140, 'black'); text('RULES', 12, -58, 46, 'paper', f='heavy', sp=2)
        for i, k in enumerate(('blue', 'red')): stamp(455 + 210 * i, 590 - 900 * (1 - out(t, S - .1 + .15 * i, S + .25 + .15 * i)), 1, k)
        if t >= m:
            q = pop(t, s.cue('no') - .1); text('A MACHINE COULD DO IT', 1500, 330, 54, 'black', ease(t, m + .8, m + 1.1), 'heavy')
            with at(1470, 520, -3, q): rect(-375, -76, 750, 126, 'red'); text('NO GENIUS REQUIRED', 0, 12, 56, 'paper', f='heavy', sp=3)
        elif t > L: text('A FEW THINGS', 1470, 330, 58, 'black', ease(t, L, L + .2), 'heavy'); text('A BOOK OF RULES', 1470, 430, 58, 'black', ease(t, B, B + .2), 'heavy'); text('TWO STAMPS', 1470, 530, 58, 'red', ease(t, S, S + .2), 'heavy')
    else:
        d = s.cue('disproved') - .05; p = s.cue('proved') - .05; i = t > d - .3; k = d if i else p; fill('red' if i else 'blue'); z = 0 if t < k else math.exp(-(t - k) * 9) * 14 * math.sin(t * 60)
        with at(960, 430 + z, -4): rect(-620, -250, 1240, 480, 'paper'); [(rect(-560, -190 + 70 * j, 1120 * (.5 + .5 * rnd(j, i)), 14, 'grey')) for j in range(6)]
        if t > k: mark('DISPROVED' if i else 'PROVED', 960, 470 + z, 170, 1, -10)
        y = lerp(-240, 360, inn(t, k - .25, k)) if t < k else lerp(360, -400, ease(t, k + .18, k + .5)); stamp(960, y, 4.2, 'red' if i else 'blue', -10)
@scene
def queue(s, t):
    office(t); P1, P2 = s.cue('proved'), s.cue('disproved'); M = s.line(4)[0]; E = s.line(5)[0]
    st, col = 0, 'blue'
    for k, c in ((P1, 'blue'), (P2, 'red'), *((M + .5 + 1.05 * i, ('blue', 'blue', 'red', 'blue', 'red', 'blue')[i]) for i in range(6))):
        if abs(t - k) < .42: st = 1 - abs(t - k) / .42; col = c
        elif t > k: col = c
    e = st * st * (3 - 2 * st); hx, hy = lerp(230, 345, e), lerp(150, 60 + 118 * (e > .97), e); clerk(560, 400, 1.12, t, look=.9 if t < E or t > E + 1 else .2, nod=e * .8, L=(-190, 214), R=(hx, hy), hold=lambda x, y: stamp(x, y - 6, .95, col)); desk(1010)
    def done(k, w, z=30): return (lambda: mark(w, 0, -64, z, 1, -12)) if t > k else None
    K = lambda k, a, x0: [(a, x0), (a + .9, 1010), (k + .45, 1010), (k + 1.7, -260)]
    walker(t, [(s.line(0)[0] - .2, 1500), (s.line(0)[0] + 1.2, 1010), (P1 + .5, 1010), (P1 + 1.9, -260)], 850, '7 is prime', marks=done(P1, 'PROVED'))
    walker(t, [(P1 + .4, 1850), (P1 + 1.5, 1010), (P2 + .5, 1010), (P2 + 1.9, -260)], 850, '2 + 2 = 5', marks=done(P2, 'DISPROVED'))
    for i, (z, w) in enumerate((('9 is a square', 1), ('6 is perfect', 1), ('8 is odd', 0), ('1 + 1 = 2', 1), ('3 > 4', 0), ('12 = 3 × 4', 1))):
        k = M + .5 + 1.05 * i; walker(t, [(k - 1.5, 2150), (k - .3, 1010), (k + .2, 1010), (k + 1.5, -260)], 850, z, marks=done(k, 'PROVED' if w else 'DISPROVED'))
    x, mv = path(t, [(E - .6, 2150), (E + .9, 1540)]); T = s.cue('ticket'); hp = s.cue('happy')
    G(x, 850, t, w=270, h=200, size=110, walk=x if mv else None, lift=t > hp, ticket='90' and 'G' if t > T - .2 else None, arms=((-160, -30), (165, lerp(-20, -150, bumpy(t, T, T + 1.2)))), hatup=46 * math.sin(math.pi * ramp(t, hp + .4, hp + 1.1)), tilt=2 * math.sin(t * 2))
def bumpy(t, a, b): return ease(t, a - .2, a + .2) * (1 - ease(t, b - .2, b + .2))
@scene
def liar(s, t):
    a, b, c = s.line(1)[0] - .3, s.line(2)[0] - .3, s.line(3)[0] - .3; r = s.cap(3, 2) - .3
    if t < a:
        fill('red'); q = ease(t, .5, 1.6); fr = s.cue('fright'); j = 0 if t < fr else math.exp(-(t - fr) * 3) * 20 * math.sin(t * 50)
        with at(960 + j, 860, 0): poly([(-360, 0), (-360, -330), (0, -560), (360, -330), (360, 0)], 'paper'); poly([(-410, -310), (0, -590), (410, -310), (370, -290), (0, -545), (-370, -290)], 'black'); [rect(-300 + 170 * i, -290, 80, 290, 'gold') for i in range(4)]; text('MATHEMATICS', 0, -345, 50, 'black', f='heavy', sp=2)
        if t > fr: k = out(t, fr, fr + .12); line([(960, 270), (930, 420), (990, 480), (930, 620), (980, 700), (950, 858)], 17, 'red', 1, k); [text('!', 380 + 1160 * i, 470, 330 * pop(t, fr + .1 * i, .3), 'gold', f='heavy') for i in (0, 1)]
    elif t < b:
        fill('blue'); f = s.cue('true', 1) + .1; v = [(s.cue('true') - .1, 1), (s.cue('false', 1) - .1, 0), (f, 1)] + [(f + .55 * (i + 1), i % 2) for i in range(9)]; n = sum(t > x for x, _ in v); T = n and v[n - 1][1]; p = (0 if n < 2 else 12 if v[n - 2][1] else -12)
        ang = lerp(p, 12 if T else -12, out(t, v[n - 1][0], v[n - 1][0] + .3)) if n else 0
        poly([(960, 640), (840, 860), (1080, 860)], 'gold')
        with at(960, 640, ang):
            rect(-700, -14, 1400, 28, 'paper'); card(0, -14, ['This sentence', 'is false.'], w=430, h=210, size=54, t=t, legs=.6); mark('TRUE', 560, -80, 96, 1 if n and T else .22, 0, 'gold'); mark('FALSE', -560, -80, 96, 1 if n and not T else .22, 0, 'red')
    elif t < r:
        fill('green'); w = s.cue('themselves') - .8
        for j in range(3):
            rect(90, 270 + 235 * j, 820, 16, 'gold')
            for i in range(11): h = 130 + 60 * rnd(i, j); rect(110 + i * 72, 270 + 235 * j - h, 60, h, ('blue', 'orange', 'black', 'plum', 'gold')[int(rnd(j, i) * 5)]); rect(122 + i * 72, 270 + 235 * j - h + 24, 36, 34, 'paper')
        k = out(t, b + .2, b + .8)
        with at(1360, 470 + 700 * (1 - k)):
            rect(-330, -340, 660, 680, 'red'); rect(-300, -316, 600, 632, 'paper'); text('CATALOGUES THAT DO', 0, -240, 46, 'black', f='heavy'); text('NOT LIST THEMSELVES', 0, -186, 46, 'black', f='heavy')
            for i, z in enumerate(('Birds of Bohemia', 'Trams', 'Hats, 1901 – 1910', 'Lost umbrellas')): q = b + 1.6 + .5 * i; text(z, -250, -96 + 66 * i, 44, 'black', ramp(t, q, q + .1), 'body', 'l')
            q = s.line(2)[0] + (s.cap(2, 2) - s.line(2)[0]); f = 0
            if t > q - .1:
                on = t < c + .3 or (t > s.cap(3, 1) + .9); col = 'red'; text('This catalogue', -250, 200, 50, col, 1 if t < c + .3 else (0 if t < s.cap(3, 1) + .9 else 1), 'heavy', 'l'); text('?', 230, 290, 150 * pop(t, q), 'red', f='heavy')
                if c + .3 < t < s.cap(3, 1) + .9: line([(-250, 184), (120, 184)], 9, 'red', 1, ramp(t, c + .3, c + .5)); text('This catalogue', -250, 200, 50, 'grey', 1, 'heavy', 'l'); line([(-256, 184), (110, 184)], 9, 'red', 1, ramp(t, c + .3, c + .5))
    else:
        fill('gold'); rect(-50, 790, W + 100, 80, 'orange'); person(330, 800, 1.7, 'black', hair='paper', look=.8, arms=(None, (150, -60)), t=t); text('BERTRAND RUSSELL', 330, 230, 44, 'black', ease(t, r + .3, r + .6), 'heavy', sp=2); text('1902', 960, 230, 90, 'red', ease(t, r + .3, r + .6), 'heavy', sp=6)
        l = s.cap(3, 3); person(1500, 800, 1.5, 'plum', beard='black', hair='black', look=-1, t=t + 1); text('GOTTLOB FREGE', 1500, 230, 44, 'black', ease(t, l - .4, l), 'heavy', sp=2); k = ease(t, r + .5, l + .2); x, y = lerp(560, 1290, k), 640 - 260 * math.sin(math.pi * k)
        with at(x, y, 12 * math.sin(k * 7)): rect(-70, -46, 140, 92, 'paper'); line([(-66, -42), (0, 12), (66, -42)], 6, 'black'); dot(0, 14, 12, 'red')
        [rect(1690 - 6 * (i % 2), 770 - 34 * i, 150, 30, 'red' if i % 2 else 'blue') for i in range(11)]
        [rect(1702 - 6 * (i % 2), 782 - 34 * i, 90, 6, 'paper') for i in range(11)]
@scene
def rules(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3
    if t < b:
        fill('plum'); a = s.cue('one'); v = s.cue('page'); n = int(lerp(1, 379, ease(t, a - 1.2, v + 1.2))); fl = (t * 7) % 1 if n < 379 else 1
        rect(330, 130, 1260, 670, 'red'); rect(360, 150, 600, 620, 'paper'); rect(960, 150, 600, 620, 'paper'); rect(957, 150, 6, 620, 'grey')
        for q in (0, 1): [rect(410 + 600 * q, 230 + 38 * i, 500 * (.35 + .65 * rnd(i, q, n // 9)), 11, 'grey') for i in range(12 if not (q and n == 379) else 5)]
        if n < 379: w = math.cos(math.pi * fl) * 590; poly([(960, 150), (960 + w, 120), (960 + w, 740), (960, 770)], 'paper'); poly([(960 + w - 3, 120), (960 + w + 3, 120), (960 + w + 3, 740), (960 + w - 3, 740)], 'grey')
        else: k = pop(t, v + 1.2); text('1 + 1 = 2', 1260, 600, 120 * k, 'red', f='heavy')
        text(str(n), 1500, 735, 46, 'black', f='head', al='r'); text('PRINCIPIA MATHEMATICA', 660, 205, 32, 'black', f='head', sp=2)
    elif t < c:
        office(t); x = s.cue('counter'); clerk(560, 400, 1.12, t, look=.9, nod=-.3, L=(-190, 214), R=(190, 214)); desk(1010); n = s.cue('no', 1)
        for i, (z, k) in enumerate((('NO LOOSE TALK', s.cue('no')), ('NO SENTENCES', n), ('ABOUT SENTENCES', n), ('NUMBERS ONLY', s.cue('discuss')))): rect(1160, 210 + 92 * i, 640, 78, ('black', 'red', 'red', 'blue')[i], ramp(t, k, k + .08)); text(z, 1480, 268 + 92 * i, 54, 'paper', ramp(t, k, k + .08), 'heavy', sp=2)
        q = s.cue('sentences', 1); x, mv = path(t, [(q + .3, 1180), (q + 2.4, 2150)]); card(x, 850, ['This sentence', 'is false.'], w=270, h=140, size=36, t=t, walk=x if mv else None, tilt=-4 if mv else 0)
    else:
        fill('blue'); dot(960, 430, 400, 'gold'); f = s.cue('found'); person(960, 860, 2.6, 'red', glasses=True, look=lerp(-.2, .0, ease(t, f, f + .3)), t=t); g = ease(t, f - .2, f + .3)
        with at(960, lerp(690, 800, g)): poly([(0, -20), (-300, -90), (-300, 150), (0, 210)], 'paper'); poly([(0, -20), (300, -90), (300, 150), (0, 210)], 'paper'); rect(-4, -20, 8, 230, 'black'); [poly([(q * 40, 10 + 34 * i), (q * 260, -42 + 34 * i), (q * 260, -34 + 34 * i), (q * 40, 18 + 34 * i)], 'grey') for q in (-1, 1) for i in range(5)]; text('RULES', 0, -130, 1, 'red')
        [hand(960 + q * 190, 660, 960 + q * 290, lerp(690, 790, g), 62, 'red', 'skin', None, bend=-q) for q in (-1, 1)]
        text('KURT GÖDEL', 300, 170, 66, 'paper', ease(t, c + .4, c + .7), 'heavy', sp=4); text('24', 1650, 230, 170, 'paper', ease(t, c + .6, c + .9), 'heavy'); e = s.cue('every') ; [(rect(1590, 330 + 84 * i, 50, 50, 'paper'), line([(1600, 354 + 84 * i), (1612, 370 + 84 * i), (1634, 334 + 84 * i)], 9, 'red', 1, ramp(t, e + .22 * i, e + .2 + .22 * i))) for i in range(4)]
SIGNS = (('0', 1, 'zero'), ('=', 2, 'equals'), ('S', 3, 'the next one after'), ('+', 4, 'plus'))
def tile(x, y, ch, n=None, z=150, color='paper', a=1., tc='black', nk=1.):
    rect(x - z / 2, y - z / 2, z, z, color, a, r=8); text(ch, x, y + z * .26, z * .76, tc, a, 'heavy')
    if n is not None and nk > 0: dot(x + z * .5, y - z * .5, z * .27 * nk, 'blue', a); text(str(n), x + z * .5, y - z * .5 + z * .12, z * .34 * nk, 'paper', a, 'heavy')
@scene
def number(s, t):
    b, c, d = s.line(2)[0] - .3, s.line(3)[0] - .2, s.line(4)[0]
    if t < b:
        fill('red'); a = s.line(1)[0] - .3
        if t < a:
            q = [(rnd(i, 1) * 1700 + 110, rnd(i, 2) * 640 + 130) for i in range(14)]
            for i, (x, y) in enumerate(q): k = .5 + .09 * i; x, y = 160 + 270 * (i % 7), 260 + 350 * (i // 7); [lambda: pie(x, y + 60, 80, 180, 360, 'gold'), lambda: poly([(x, y - 70), (x - 80, y + 60), (x + 80, y + 60)], 'blue'), lambda: dot(x, y, 74, 'black'), lambda: rect(x - 64, y - 64, 128, 128, 'orange'), lambda: hat(x, y + 40, 1.6)][i % 5](); r = pop(t, k, .3); rect(x - 46, y + 76, 92, 58 * r, 'paper', r=4); text(str(i + 1), x, y + 121, 46 * r, 'black', f='heavy')
        else:
            Z, E, O = s.cue('zero'), s.cue('equals'), s.cap(1, 2); text('THE SIGNS AND THEIR NUMBERS', 960, 150, 60, 'paper', ease(t, a + .2, a + .5), 'heavy', sp=6)
            for i, (ch, n, z) in enumerate(SIGNS): k = (Z, E, O, O + .3)[i] - .1; x = 330 + 420 * i; q = pop(t, k); tile(x, 400, ch, n, 230 * q, nk=pop(t, k + .5 if i < 2 else k + .25)); text(z, x, 620, 46, 'paper', ease(t, k, k + .3), 'body')
            text('…', 1800, 700, 90, 'gold', ease(t, O + .6, O + .9), 'heavy')
    else:
        fill('gold'); rect(-50, 700, W + 100, 200, 'orange'); two, thr, fiv, nin = s.cap(3, 1) + .5, s.cap(3, 2), s.cue('five'), s.cue('ninety')
        up = ease(t, c, c + .6); sq = 1 - ease(t, nin - .35, nin)
        for i, (ch, n, pr, k) in enumerate((('0', 1, 2, two), ('=', 2, 3, thr), ('0', 1, 5, fiv))):
            x = 960 + (i - 1) * lerp(270, 440, up); e = s.cue(('one', 'two', 'one')[i], (0, 0, 1)[i]) - .05; q = pop(t, s.cue('zero') + .25 * i - .1); tile(x, lerp(400, 230, up), ch, n, 220 * q, nk=pop(t, e))
            if t > k - .1: z = pop(t, k - .1); text(str(pr), x - 24, 600, 210 * z * sq, 'black', f='heavy'); text(str(n), x + 76 * max(sq, .01), 500, 100 * z * sq, 'blue', f='heavy')
            if i and t > k - .1: text('×', x - 215, 580, 110 * sq, 'black', f='heavy')
        if t > nin - .1: z = pop(t, nin - .1, .5); text('90', 960, 690, 400 * z, 'red', f='heavy')
        if t > d + 1.2: text('0 = 0', 330, 640, 100, 'black', ease(t, d + 1.2, d + 1.5), 'heavy'); arrow([(500, 606), (640, 606)], 12, 'black', 1, ramp(t, d + 1.4, d + 1.8)); text('the sentence', 330, 690, 1)
@scene
def back(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3
    if t < b:
        fill('blue'); A = s.cue('apart'); ks = [s.cue('two') - .4, s.cue('threes') - .4, s.cue('five') - .3]; q = pop(t, .2); text('90', 960, 230, 250 * q, 'gold', f='heavy'); X = (420, 960, 1500); R = s.cap(0, 2)
        for i, (p, n, ch) in enumerate(((2, 1, '0'), (3, 2, '='), (5, 1, '0'))):
            k = ks[i]; line([(960, 260), (X[i], 350)], 10, 'paper', 1, ramp(t, k - .3, k))
            for j in range(n): z = pop(t, k + .18 * j); x = X[i] + (j - (n - 1) / 2) * 150; dot(x, 420, 68 * z, 'paper'); text(str(p), x, 420 + 34, 96 * z, 'black', f='heavy')
            e = R + .42 * i; z = pop(t, e); text(str(n), X[i], 610, 110 * z, 'red' if 0 else 'gold', f='heavy'); e = s.cap(0, 2) + 1.7 + .3 * i; tile(X[i], 740, ch, z=max(1, 170 * pop(t, e)))
    elif t < c:
        fill('red'); w = s.cue('only')
        for i, (n, z) in enumerate(((90, '0 = 0'), (120, None), (360, None))[:1]): pass
        L = ((90, '0 = 0'), (7350, 'S0 = 0'), (7413105346902255000, 'S0 + S0 = SS0'))
        L = (('90', '0 = 0'), ('360', None), ('1 350', None))
        k = s.cap(1, 1); text('ONE NUMBER, ONE SENTENCE', 960, 170, 70, 'paper', ease(t, b + .3, b + .6), 'heavy', sp=5)
        for i, x in enumerate((360, 960, 1560)): f = b + .6 + .35 * i; n = (90, 9000, 720720)[i]; z = pop(t, f); card(x, 780, ('0 = 0', 'S0 = S0', 'a third one')[i] if i < 2 else '0 + 0 = 0', w=330, h=190, size=60, t=t + i, s=z, ticket=None); y = 330; rect(x - 205, y - 62, 410, 92, 'gold', ramp(t, f + .3, f + .4)); text((format(CODE[i], ',')), x, y + 6, 58 if i < 1 else 44, 'black', ramp(t, f + .3, f + .4), 'heavy'); line([(x, y + 34), (x, 460)], 8, 'black', ramp(t, f + .3, f + .4))
    else:
        fill('gold'); n = s.cue('nineteen'); rect(-50, 690, W + 100, 200, 'orange'); Z = 'S0+S0=SS0'
        for i, ch in enumerate(Z): tile(960 + (i - 4) * 166, 230, ch, {'0': 1, '=': 2, 'S': 3, '+': 4}[ch], 132 * pop(t, c + .3 + .06 * i, .3))
        text('1 + 1 = 2', 960, 420, 70, 'black', ease(t, c + .9, c + 1.2), 'body'); d = format(7413105346902255000, ','); m = int(ramp(t, n - .8, n + .6) * len(d)); text(d[:m], 960 - tw(d, 122, 'heavy') / 2, 610, 122, 'red', f='heavy', al='l')
        x = path(t, [(n + .4, 2150), (n + 2.2, 1560)]); hp = 0; clerk(330, 846, 1.05, t, look=.9 * ramp(t, n - .8, n + .4), nod=-.6, brow=1, L=(-150, 260), R=(150, 260))
def _code(z): return math.prod(p ** {'0': 1, '=': 2, 'S': 3, '+': 4, '(': 5, ')': 6}[c] for p, c in zip((2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41), z))
CODE = [_code('0=0'), _code('S0=S0'), _code('0+0=0')]
@scene
def proofs(s, t):
    b, c = s.line(1)[0] - .3, s.line(2)[0] - .3
    if t < b:
        fill('blue'); L = ('S0+0=S0', 'S0+S0=S(S0+0)', 'S0+S0=SS0'); q = s.cue('list'); r = s.cap(0, 1) + 1.6; k = ease(t, r - .2, r + .3); x0 = lerp(1080, 820, k); person(250, 866, 1.6, 'red', glasses=True, look=.8, arms=(None, (150, lerp(-60, -170, bumpy(t, .3, q)))), t=t)
        text('NOW FOR THE CLEVER PART', 1080, 420, 76, 'gold', 1 - ease(t, q - .9, q - .6), 'heavy', sp=4)
        for i, z in enumerate(L): f = q - .4 + .35 * i; w = pop(t, f, .3); rect(x0 - 330, 170 + 190 * i, 660, 140 * min(w, 1), 'paper', r=8); text(z.replace('+', ' + ').replace('=', ' = '), x0, 262 + 190 * i, 58 * w, 'black', f='heavy')
        [arrow([(x0, 314 + 190 * i), (x0, 338 + 190 * i)], 8, 'gold', ramp(t, q + .9, q + 1.1), smooth=False, head=2.6) for i in range(2)]
        if k > 0:
            line([(x0 + 350, 175), (x0 + 392, 200), (x0 + 392, 400), (x0 + 425, 430), (x0 + 392, 460), (x0 + 392, 660), (x0 + 350, 685)], 14, 'gold', k, k); text('A PROOF', 1590, 230, 84, 'paper', k, 'heavy', sp=6)
            for i, z in enumerate(L): e = r + .3 + .25 * i; a = ramp(t, e, e + .15); text((' ', '×', '×')[i], 1310, 370 + 120 * i, 66, 'gold', a, 'heavy'); text('235'[i], 1375, 370 + 120 * i, 100, 'paper', a, 'heavy'); d = format(_code(z), ','); text(d if len(d) < 16 else d[:17] + '…', 1408, 316 + 120 * i, 40, 'gold', a, 'head', 'l')
            text('one enormous number', 1590, 730, 52, 'paper', ease(t, r + 1.1, r + 1.4), 'body')
    elif t < c:
        office(t); q = [s.cue('list'), s.cue('rules'), s.cue('sums')]; clerk(560, 400, 1.12, t, look=.5 * math.sin(t * 2.4), nod=.8, L=(-150 + 24 * math.sin(t * 9), 196), R=(150 + 24 * math.sin(t * 8 + 1), 196)); desk(1010)
        for i in range(3): rect(380, 470 + 44 * i, 1, 1, 'black')
        with at(560, 640): rect(-190, -96, 380, 96, 'red'); rect(-174, -84, 348, 72, 'paper'); [(line([(-170, -72 + 24 * i), (170, -72 + 24 * i)], 4, 'black'), [dot(-150 + 26 * j + (110 if (j + int(t * 5 + i * 2.3) % 7) > 5 else 0), -72 + 24 * i, 10, ('blue', 'black', 'red')[i]) for j in range(7)]) for i in range(3)]
        for i, z in enumerate(('On the list?', 'Follows the rules?', 'All of it is sums.')): k = ramp(t, q[i] - .5, q[i] - .3); rect(1130, 220 + 130 * i, 690, 104, ('paper', 'paper', 'blue')[i], k, r=6); text(z, 1230 if i < 2 else 1475, 290 + 130 * i, 56, 'black' if i < 2 else 'paper', k, 'head', 'l' if i < 2 else 'c'); (line([(1160, 270 + 130 * i), (1178, 294 + 130 * i), (1206, 246 + 130 * i)], 13, 'red', 1, ramp(t, q[i] + .3, q[i] + .6)) if i < 2 else None)
    else:
        fill('gold'); rect(-50, 790, W + 100, 80, 'orange'); D = s.cue('office') - .4; o = ease(t, D, D + .6); g = s.cue('gossip'); w = s.cue('whole')
        rect(1130, 90, 620, 710, 'blue'); rect(1190, 220, 500, 580, 'black'); rect(1190, 220, 500, 580, 'pale' if o > .1 else 'black', o); [rect(1190 + (0 if q else lerp(250, 460, o)), 220, lerp(250, 40, o), 580, 'red') for q in (0, 1)]; rect(1250, 114, 380, 80, 'black'); text('NUMBERS ONLY', 1440, 170, 42, 'paper', f='heavy', sp=2)
        x, mv = path(t, [(c + .1, -200), (c + 1.9, 700), (D + .4, 700), (D + 2.2, 1440)]); n = t > w - .1
        G(x, 850 if x < 1200 else 830, t, ['This one has', 'no proof.'] if not n else ['a fact about', 'numbers'], w=360, h=220, size=52, walk=x if mv else None, color='paper', tcol='black' if not n else 'blue')
        text('GOSSIP', 420, 330, 110, 'red', bumpy(t, g - .3, g + 1.0), 'heavy', sp=4); line([(210, 292), (640, 292)], 14, 'black', bumpy(t, g - .1, g + 1.), ramp(t, g + .2, g + .5))

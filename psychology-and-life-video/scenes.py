"""One function for each shot: what stands on the pages, and where the camera is.

fn(s, u, o): s is the shot, u seconds into it, o how far the spread is open (1, or falling to 0 as the page turns).
"""
from kit import *
import kit
from script import WORDS
THIN = .02


# ---- helpers
def pop(u, t0, o=1., dur=.85): return spring(u, t0, dur) * o
def up(x, z, k, yaw=0., lean=0., y=0.):
    """A card that stands up out of the page as k goes from 0 to 1."""
    return stand(x, z, k, yaw, lean, y) @ S(max(.0005, min(1., 2.5 * k)))
def talk(s, u, by=None):
    """Whether a word is being spoken now, for mouths."""
    for l in s.lines:
        if by and l['by'] != by: continue
        for w, a, b in l['words']:
            if a - s.start - .02 <= u <= b - s.start and math.sin((u - a + s.start) * 21) > -.35: return True
    return False
def blink(u, seed=0): return 'shut' if (u * .31 + seed * .37) % 1 < .035 else 'c'
def art(h, num='', title='', zh='', seed=1, ink=INK, a=.16):
    """The printed page under a pop-up."""
    def d(c):
        c.drawRect(skia.Rect.MakeWH(2000, 1300), fill(h)); r = np.random.default_rng(seed)
        for x, w in ((90, 380), (520, 380), (1100, 380), (1530, 380)): greek(c, x, 1010 if num and x < 900 else 880, w, 9 if num and x < 900 else 14, ink, a, seed=seed + x)
        if num: text(c, num, 90, 960, 190, ink, 'big', 'l'); x = 90 + tw(num, 190, 'big') + 36; text(c, title, x, 884, 74, ink, 'slab', 'l'); text(c, zh, x, 960, 60, ink, 'zh', 'l')
        c.drawRect(skia.Rect.MakeXYWH(90, 70, 820, 5), fill(ink, a)); c.drawRect(skia.Rect.MakeXYWH(1090, 70, 820, 5), fill(ink, a))
    return ((h, num, title, seed), d)
def hand_card(key, w, h, d, M, **k): return card(key, w, h, d, M, **k)
def zig(c, x, y, w, n, h, hh, p):  c.drawPath(path(*[(x + w * i / n, y + (h if i % 2 else 0)) for i in range(n + 1)], (x + w, y + hh), (x, y + hh)), p)
def floats(u, i): return .12 * math.sin(u * 1.3 + i * 1.7)
def house(M, lit, u=0., big=1., tags=False, glow=.55):
    """The head with sixteen windows. lit: how bright each window is, 0 to 1."""
    w, h = 9.2, 10.2; M = M @ S(big * .9)
    card('house', w, h, lambda c: (c.drawPath(head_path(10, 10, w * 100 - 20, h * 100 - 14), fill('#fff4dd')), c.drawPath(head_path(10, 10, w * 100 - 20, h * 100 - 14), pen('#d9c49a', 8))), M)
    for i, (x, y) in enumerate(windows()):
        a = lit[i]; b = .5 + .5 * a; W_ = M @ T(-w / 2 + .1 + x * (w - .2) + .42, h - .1 - y * (h - .14) - .48, .10)
        card(('win', i, a > .5), 1.02, 1.12, lambda c, i=i, on=a > .5: _window(c, i, on), W_ @ S(1 + .14 * math.sin(math.pi * min(1, a)) * (a < 1)), ay=.5, tint=(b, b, b), glow=glow * a, thick=.03)
def _window(c, i, on):
    rr(c, 0, 0, 102, 112, 12, fill('#fffaf0')); rr(c, 7, 7, 88, 98, 8, fill(ROOMS[i] if on else '#59607a')); k = INK if on else '#3c4259'; p = pen(k, 6); f = fill(k); X, Y = 51, 56
    if i == 0: c.drawPath(path((X - 26, Y + 22), (X, Y - 8), (X + 26, Y + 22), close=False), p); oval(c, X, Y - 18, 12, 12, f)
    if i == 1: oval(c, X - 5, Y - 6, 19, 19, p); c.drawLine(X + 9, Y + 9, X + 26, Y + 27, pen(k, 9))
    if i == 2: oval(c, X - 11, Y, 17, 24, p); oval(c, X + 11, Y, 17, 24, p); c.drawLine(X, Y - 20, X, Y + 20, p)
    if i == 3: c.drawPath(path((X - 32, Y), (X, Y - 20), (X + 32, Y), (X, Y + 20), smooth=True), p); oval(c, X, Y, 9, 9, f)
    if i == 4: c.drawPath(path((X + 4, Y - 28), (X - 24, Y - 4), (X - 6, Y + 26), (X + 22, Y + 18), (X - 4, Y + 4), smooth=True), f)
    if i == 5: oval(c, X, Y, 26, 26, p); c.drawPath(path((X - 9, Y - 9), (X + 9, Y - 9), (X + 9, Y + 9), (X - 9, Y + 9)), f)
    if i == 6: [rr(c, X - 24 + 7 * j, Y - 22 + 11 * j, 36, 26, 4, fill(k if j % 2 == 0 else ROOMS[i] if on else '#59607a')) for j in range(3)]
    if i == 7: oval(c, X, Y - 9, 18, 18, p); rr(c, X - 9, Y + 12, 18, 15, 4, f)
    if i == 8: [rr(c, X - 28 + 20 * j, Y + 22 - 16 * j - 12, 14, 16 * j + 14, 3, f) for j in range(3)]
    if i == 9: [(oval(c, X - 24 + 22 * j, Y - 8 - 7 * j + 14, 5 + 2 * j, 5 + 2 * j, f), rr(c, X - 28 + 21 * j, Y + 8 - 3 * j + 6, 9 + 4 * j, 12 + 3 * j, 3, f)) for j in range(3)]
    if i == 10: c.drawPath(path((X - 6, Y + 28), (X + 10, Y - 2), (X - 4, Y - 2), (X + 10, Y - 30), (X - 18, Y + 6), (X - 4, Y + 6)), f)
    if i == 11: c.drawPath(path((X, Y + 26), (X - 27, Y - 4), (X - 16, Y - 22), (X, Y - 9), (X + 16, Y - 22), (X + 27, Y - 4)), f)
    if i == 12: oval(c, X, Y, 26, 26, p); c.drawLine(X - 12, Y - 6, X - 12, Y - 5, pen(k, 9)); c.drawLine(X + 12, Y - 6, X + 12, Y - 5, pen(k, 9)); c.drawPath(path((X - 12, Y + 9), (X, Y + 14), (X + 12, Y + 9), close=False, smooth=True), p)
    if i == 13: c.drawPath(path((X - 28, Y + 4), (X - 14, Y - 18), (X, Y + 16), (X + 12, Y - 22), (X + 28, Y + 8), close=False), p)
    if i == 14: rr(c, X - 7, Y - 25, 14, 50, 4, f); rr(c, X - 25, Y - 7, 50, 14, 4, f)
    if i == 15: [(oval(c, X + d, Y - 12 + abs(d) * .2, 9, 9, f), rr(c, X + d - 10, Y + 1 + abs(d) * .2, 20, 22, 7, f)) for d in (-23, 0, 23)]


# ---- 1 the twelve words
def words(s, u, o):
    t = [s.line(2 + i)[0] - .22 for i in range(12)] + [s.line(14)[0] - .15]; base = 2 * TH + .06
    def first(c): rr(c, 0, 0, 900, 520, 26, fill(CREAM)); rr(c, 22, 22, 856, 476, 16, pen(RED, 8)); text(c, 'EXPERIMENT 1', 450, 190, 92, RED, 'big'); text(c, 'Subject: you', 450, 310, 96, INK, 'slab'); text(c, '实验一 · 受试者：你', 450, 430, 72, INK, 'zh')
    def last(c): rr(c, 0, 0, 900, 520, 26, fill(GOLD)); text(c, 'TEST LATER', 450, 260, 112, INK, 'big'); text(c, '待会儿考试', 450, 400, 104, INK, 'zh')
    def word(c, i): rr(c, 0, 0, 900, 520, 26, fill(CREAM)); [c.drawLine(50, y, 850, y, pen(TEAL, 3, .3)) for y in (120, 210, 300, 390, 480)]; w, z = WORDS[i]; text(c, w, 450, 278, 190, INK, 'big', maxw=780); text(c, z, 450, 440, 124, '#b5472f', 'zh')
    n = sum(u >= x for x in t); lift = 14 * ease(u, s.dur - .62, s.dur - .05) ** 1.4; drop = 9 * (1 - out(u, .25, .8)) if u < .8 else 0
    for i in range(14):
        if i > n + 2: continue
        k = ease(u, t[i], t[i] + .34) if i < n and i < 13 else 0; b = 0
        if i < n and i < 13 and u > t[i] + .34: b = 5 * math.exp(-9 * (u - t[i] - .34)) * abs(math.sin(16 * (u - t[i] - .34)))
        M = T(0, base + .07 * min(i, 13) * (k > .5) + drop + lift, 1.0 - .09 * (i - n + 2) * (1 if i >= n else 1)) @ R('x', -7 + (94 - b) * k)
        d = first if i == 0 else last if i == 13 else (lambda c, i=i: word(c, i - 1)); card(('flash', i), 9., 5.2, d, M)
def words_cam(s): a = dict(eye=(0, 14.2, 27.5), target=(0, 4.9, 0), fov=31.5, lens=.14); return [(0, dict(WIDE_, eye=(0, 19, 33))), (2.2, a), (s.dur - .9, dict(a, eye=(0, 13.6, 26.4))), (s.dur, {})]
WIDE_ = dict(eye=(0, 17.6, 30.4), target=(0, 2.7, -.4), fov=31.5, lens=.16)


# ---- 2 the title
def title(s, u, o):
    for i, (ch, x, h) in enumerate((('Y', -5.4, RED), ('O', -.1, NAVY), ('U', 5.2, RED))): letter(ch, up(x, -2.9 + .5 * (i == 1), pop(u, 1.15 + .14 * i, o, 1.)), z=640, h=h)
    k = pop(u, 1.75, o); person(up(-.1, .1, k), 'you', eyes=blink(u, 1), arms=((14, 6), (150 + 14 * math.sin(u * 6), 16)) if 2.3 < u < 5.2 else ((14, 6), (14, 6)), scale=.62)
    k = pop(u, s.line(0)[0] + .2, o)
    if k > 0: label('in Sixteen Chapters', up(0, 2.7, k, lean=-12), z=112, zh='十六章里的你', pad=44, h=CREAM)
    k = pop(u, s.line(0)[1] + .5, o)
    if k > 0:
        for x, a, b in ((-6.6, 'Psychology and Life', '《心理学与生活》'), (6.6, 'Zimbardo · Gerrig', '津巴多 · 格里格')): label(a, up(x, 4.1, k, yaw=-x * 1.6, lean=-20), z=46, zh=b, h=RED, ink=CREAM)
def title_cam(s): return [(0, {}), (1.0, {}), (3.4, dict(eye=(0, 11.5, 23), target=(0, 4.1, -.6), lens=.2)), (s.dur - 1.0, dict(eye=(0, 11, 22.2), target=(0, 4.1, -.6), lens=.2)), (s.dur, {})]


# ---- 3 Ruch and eight editions
EDS = [(1937, RED), (1941, TEAL), (1948, GOLD), (1953, PLUM), (1958, LEAF), (1963, SKY), (1967, PINK), (1971, NAVY)]
def spine(c, i): y, h = EDS[i]; rr(c, 0, 0, 640, 84, 10, fill(h)); rr(c, 40, 0, 12, 84, 0, fill(CREAM, .7)); rr(c, 588, 0, 12, 84, 0, fill(CREAM, .7)); k = INK if h in (GOLD, SKY, PINK, LEAF) else CREAM; text(c, f'{i + 1}', 110, 64, 62, k, 'big'); text(c, str(y), 330, 63, 60, k, 'slab')
def helmet(c): c.drawPath(path((10, 150), (22, 70), (110, 14), (200, 14), (288, 70), (300, 150)), fill('#66713f')); rr(c, 0, 138, 310, 28, 12, fill('#525c32')); c.drawPath(path((60, 166), (90, 210), (220, 210), (250, 166), close=False), pen('#3c4424', 9))
def pad_(c): rr(c, 0, 0, 220, 60, 5, fill('#f2d65a')); [c.drawLine(8, y, 212, y, pen('#c9a935', 3)) for y in (14, 26, 38, 50)]
def manuscript(c): rr(c, 0, 0, 260, 330, 8, fill('#fffaf0')); greek(c, 26, 40, 208, 10, seed=5, gap=28); [text(c, q, x, y, 74, RED, 'big') for q, x, y in (('?', 60, 120), ('!', 190, 190), ('?!', 110, 300))]
def ruch(s, u, o):
    c = s.cue; n67 = s.line(2)[0] + .1; giv = s.line(4)[0]; hand = s.line(5)[0]; keep = c('except'); war = s.line(1)[0] + .3
    times = [.95, 2.6, 3.0, 3.4, 3.8, 4.2, n67 + .3, giv + .3]; times[1:6] = [s.line(0)[1] + .1] + [war + 3.4 + .35 * j for j in range(4)]
    B = up(0, -2.6, pop(u, .85, o))
    for i, t0 in enumerate(times):
        if u < t0: continue
        d = max(0, 1 - (u - t0) / .34); w = .05 * math.sin(i * 2.4); card(('spine', i), 6.4, .84, lambda c, i=i: spine(c, i), B @ T(w * 6, .84 * i + 7 * d * d, .1 * (i % 2)) @ R('z', w * 9), thick=.5)
    if war < u < n67: k = out(u, war, war + .4); q = ease(u, war + 3.0, war + 3.5); card('helmet', 3.1, 2.2, helmet, B @ T(.2 + 6.2 * q, mix(1.28, -.2, q) + 5 * (1 - k) + 1.8 * math.sin(math.pi * q), .5) @ R('z', -50 * math.sin(math.pi * q)) @ S(max(.001, 1 - ease(u, n67 - .5, n67 - .05))), thick=.08)
    if war + .5 < u < war + 3.4: label('Manual EM 426', up(0, 1.6, pop(u, war + .5, o) * (1 - ease(u, war + 2.9, war + 3.3))), z=62, zh='陆军部教育手册', h='#d8d3ac')
    rk = pop(u, 1.15, o); wr = 8 * math.sin(u * 9) if u < war else 0
    person(up(-6.6, -.4, rk), 'ruch', eyes='r' if n67 < u < hand else blink(u), brow=-1 if u > keep else 0, mouth='wry' if n67 < u < hand else 'smile', arms=((14, 8), (30 + wr, 60)) if u < keep else ((14, 8), (92, 6)))
    if u < war: label('Floyd L. Ruch', up(-6.6, 2.4, pop(u, 1.6, o), lean=-14), z=50, zh='弗洛伊德·鲁赫')
    if n67 < u < giv + .6:                              # five readers and one manuscript
        for j, w in enumerate(('p3', 'p5', 'p1', 'p2')): person(up((4.2, 5.4, 7.9, 9.1)[j], .7 + .5 * (j % 2), pop(u, n67 + .15 * j, o) * (1 - ease(u, s.line(3)[0], s.line(3)[0] + .5))), w, eyes='l' if u > n67 + 2 else blink(u, j), brow=-1 if j % 2 else 1, mouth=('flat', 'wry', 'o', 'frown')[j], scale=.55)
        card('manu', 2.6, 3.3, manuscript, up(-3.3, 2.6, pop(u, n67 + .9, o) * (1 - ease(u, giv - .4, giv)), lean=-16))
    z0 = s.line(3)[0] + .2; k = pop(u, n67 + .5, o)
    if k > 0:
        w = 12 * math.sin(u * 13) if u > hand and u < keep else 0; g = ease(u, z0 - .2, z0 + .6); person(up(mix(6.65, 6.2, g), mix(1.0, 2.7, g), k), 'zim', scale=mix(.55, 1, g), eyes='l' if u < hand else 'c', brow=1 if u < giv + .8 else 0, mouth='open' if giv < u < giv + 1.4 else 'smile', arms=((26, 40 + w), (14, 6)))
        if u < giv: label('Philip Zimbardo', up(6.2, 4.6, pop(u, s.cue('named'), o), lean=-18), z=50, zh='菲利普·津巴多')
    if u > hand:                                       # legal pads pile up
        m = int(ramp(u, hand + .5, keep) * 13); P = up(2.6, 2.6, min(1, o)); [card('pad', 2.2, .6, pad_, P @ T(.12 * math.sin(j * 3), .17 * j, .02 * j) @ R('x', -72) @ R('z', 3 * math.sin(j * 5)), thick=.14) for j in range(m)]
    if u > keep:
        def one(c): rr(c, 0, 0, 200, 260, 6, fill('#fffaf0')); greek(c, 20, 60, 160, 7, seed=9, gap=26); text(c, 'PAGE', 100, 46, 36, RED, 'big')
        k = pop(u, keep, o); card('one', 2., 2.6, one, up(-4.35, .1, k, y=2.1) @ R('z', 4 * math.sin(u * 5)), thick=.03)
def ruch_cam(s): a = dict(eye=(-.6, 9.5, 22.5), target=(-.2, 4.0, -1), lens=.2); return [(1.0, {}), (3.0, a), (s.line(2)[0], a), (s.line(3)[1], dict(eye=(2.2, 9.5, 21.5), target=(1.2, 3.9, -.4), lens=.22)), (s.line(5)[0], dict(eye=(.6, 9.8, 22.6), target=(.4, 4.0, -.6), lens=.2)), (s.dur - 1.1, dict(eye=(0, 9.6, 22), target=(0, 3.9, -.6), lens=.2)), (s.dur, {})]


# ---- 4 Zimbardo
def tenement(c, h, n, sd):
    c.drawRect(skia.Rect.MakeXYWH(0, 30, n * 90 + 40, 900), fill(h)); rr(c, -6, 14, n * 90 + 52, 34, 6, fill(mixc(h, '#000000', .25))); r = np.random.default_rng(sd)
    for i in range(n):
        for j in range(6): rr(c, 32 + i * 90, 90 + j * 128, 48, 72, 4, fill('#ffd98a' if r.random() < .4 else mixc(h, '#000000', .38)))
def bed(c): rr(c, 0, 40, 26, 180, 8, fill('#8f98a6')); rr(c, 316, 90, 24, 130, 8, fill('#8f98a6')); rr(c, 14, 120, 312, 60, 14, fill('#f4f6f8')); rr(c, 30, 92, 86, 44, 16, fill('#ffffff')); rr(c, 110, 108, 212, 52, 14, fill('#9fc3cf'))
def tv(c): rr(c, 0, 0, 760, 620, 60, fill('#8a5a35')); rr(c, 24, 24, 712, 572, 46, fill('#a46d42')); rr(c, 60, 60, 520, 430, 60, fill('#dfeef0')); [oval(c, 655, y, 36, 36, fill('#3b2a20')) for y in (130, 240)]; [c.drawLine(620, y, 690, y, pen('#6d4527', 8)) for y in (330, 356, 382, 408, 434)]; text(c, 'PSYCH-TV', 320, 556, 46, CREAM, 'big')
def zimbardo(s, u, o):
    c = s.cue; hs = s.line(1)[0] - .2; ex = s.line(4)[0] - .1; hosp = c('five') - .2; A = 1 - ease(u, hs - .35, hs + .15); B = 1 - ease(u, ex - .35, ex + .15); H = ease(u, hosp, hosp + .5)
    if A > 0:
        for i, (x, z, n, h) in enumerate(((-6.6, -4.6, 4, '#a9573f'), (-1.9, -5.2, 5, '#7f4a45'), (3.2, -4.8, 4, '#b8733f'), (7.4, -5.1, 4, '#8d5148'))): card(('ten', i), n * .9 + .4, 6.4 + i % 2 * .9, lambda c, n=n, h=h, i=i: tenement(c, h, n, i), up(x, z, pop(u, .8 + .1 * i, o) * A))
        k = pop(u, 1.5, o) * A; person(up(mix(-1, 4.0, H), 1.2, k), 'boy', eyes=blink(u) if u < hosp else 'l', mouth='smile' if u < hosp else 'flat', brow=0 if u < hosp else .5, scale=.6, arms=((14, 6), (14, 6)))
        if u > hosp:
            for i in range(5): card('bed', 3.4, 2.2, bed, up(-7.2 + 3.1 * i if i < 3 else -5.6 + 3.1 * (i - 3), 1.4 if i < 3 else 3.7, pop(u, hosp + .25 + .16 * i, o) * A), thick=.12)
            label('6 months', up(6.6, 3.4, pop(u, c('six'), o) * A, lean=-14), z=66, zh='半年', h='#dfe9ec')
    if hs < u and B > 0:
        def board(c): rr(c, 0, 0, 1240, 560, 16, fill('#8a5a35')); rr(c, 26, 26, 1188, 508, 8, fill('#2f4a42')); text(c, 'James Monroe High School', 620, 110, 66, '#eaf0e6', 'slab'); text(c, '布朗克斯 · 詹姆斯·门罗高中', 620, 180, 48, '#cfdccf', 'zh')
        card('board', 12.4, 5.6, board, up(0, -4.6, pop(u, hs, o) * B, y=1.6)); vol = c('convince') - .1; sh = u > c('electric') - .1
        for x, w, a, b, t0 in ((-3.4, 'boy', 'MOST POPULAR', '最受欢迎', c('popular') - .3), (3.4, 'stan', 'SMARTEST', '最聪明', c('smartest') - .1)):
            person(up(x, .2, pop(u, hs + .2 + (x > 0) * .25, o) * B), w, eyes='r' if sh and x < 0 else blink(u, x), brow=1 if sh and x < 0 else 0, mouth='o' if sh and x < 0 else 'smile' if x < 0 else 'wry', scale=.95, arms=((14, 6), (130 + 8 * math.sin(u * 5), 20)) if x < 0 and not sh else ((60, 40), (14, 6)) if x > 0 and u > vol else ((14, 6), (14, 6)))
            if u > t0: label(a, up(x, 2.6, pop(u, t0, o) * B, lean=-14), z=62, zh=b, h=GOLD if x < 0 else SKY)
        if u > c('one'): label('Stanley Milgram', up(6.6, .2, pop(u, c('one'), o) * B, lean=-10, y=1.6), z=52, zh='斯坦利·米尔格拉姆')
        if u > vol:
            def box_(c): rr(c, 0, 0, 260, 170, 14, fill('#6b7280')); [oval(c, 40 + 45 * i, 60, 14, 14, fill(RED if i > 2 else GOLD)) for i in range(5)]; text(c, 'VOLTS', 130, 140, 46, CREAM, 'big')
            card('volts', 2.6, 1.7, box_, up(.75, .9, pop(u, vol, o) * B), thick=.3)
            if sh and math.sin(u * 23) > -.2: card('bolt', 1.6, 2.6, lambda c: c.drawPath(path((90, 0), (10, 150), (70, 150), (40, 258), (150, 90), (85, 90), (130, 0)), fill('#ffd84a')), up(.75, 1.0, B, y=1.9), glow=.5)
    if u > ex:
        off = ease(u, s.line(5)[0], s.line(5)[0] + 1.2); k = pop(u, ex, o); M = up(0, -1.6, k); card('tv', 7.6, 6.2, tv, M, thick=.6); b = 1 - .72 * off; say = talk(s, u)
        X = M @ T(-.6, 1.25, .36); card('scr', 5.0, 4.1, lambda c: rr(c, 0, 0, 500, 410, 50, fill('#bfe0e2')), X, tint=(b, b, b), glow=.3 * (1 - off)); person(X @ T(0, -.02, .1) @ S(.88), 'zimold', eyes=blink(u, 3), mouth='open' if say and off < .1 else 'smile', legs=False, arms=((18, -62), (14 + (30 + 14 * math.sin(u * 2.2)) * (1 - off), -62 + 152 * (1 - off))), tint=(b, b, b))
        for i, (w, a, b_) in enumerate((('shyness', 'Shyness Clinic', '害羞诊所'), ('television', 'Discovering Psychology', '电视系列片'), ('fifty', '50 years of Psych 1', '五十年入门课'))):
            t0 = c(w); 
            if u > t0: label(a, up((-6.8, 6.9, -6.2)[i], (-1.4, -1.4, 3.3)[i], pop(u, t0, o), yaw=(9, -9, 9)[i], lean=-8), z=48, zh=b_, h=(PINK, SKY, GOLD)[i])
        if u > s.line(5)[0]: label('1933 – 2024', up(6.2, 3.3, pop(u, s.line(5)[0] + .4, o), yaw=-6, lean=-10), z=74, f='slab', h=CREAM)
def zim_cam(s): c = s.cue; a = dict(eye=(0, 8.6, 21.5), target=(0, 3.7, -1), lens=.22); return [(1.0, {}), (2.8, a), (c('five'), dict(eye=(-.6, 9, 19.5), target=(-.4, 2.9, 0), lens=.24)), (s.line(1)[0], a), (s.line(2)[1], dict(eye=(.4, 7.6, 18.5), target=(.3, 3.7, -.8), lens=.24)), (s.line(4)[0] + .3, dict(eye=(0, 9.2, 22), target=(0, 3.6, -.6), lens=.2)), (s.dur - 1.0, dict(eye=(0, 8.4, 20), target=(0, 3.6, -.6), lens=.2)), (s.dur, {})]


# ---- 5 Gerrig, and will he be president?
def curtain(c): [c.drawPath(path((i * 62, 0), (i * 62 + 62, 0), (i * 62 + 56, 780), (i * 62 + 6, 780)), fill(mixc('#b1392f', '#000000', .16 * (i % 2)))) for i in range(4)]
def arch(c):
    p = path((0, 860), (0, 0), (1420, 0), (1420, 860), (1220, 860), (1220, 210), (1040, 160), (710, 140), (380, 160), (200, 210), (200, 860)); c.drawPath(p, fill('#e0a63a')); c.drawPath(path((200, 210), (380, 160), (710, 140), (1040, 160), (1220, 210), close=False, smooth=True), pen('#b1392f', 26)); text(c, 'A STORY', 710, 104, 84, '#8b2a22', 'big')
def chair(c): rr(c, 20, 0, 190, 190, 26, fill(NAVY)); rr(c, 40, 22, 150, 140, 16, fill('#c9382c')); text(c, '1', 115, 134, 110, GOLD, 'big'); rr(c, 0, 170, 230, 50, 12, fill(NAVY)); rr(c, 10, 214, 26, 120, 6, fill(NAVY)); rr(c, 194, 214, 26, 120, 6, fill(NAVY))
def gerrig(s, u, o):
    c = s.cue; st = s.line(1)[0]; go = s.line(2)[0]; yes = s.line(3)[0]; end = s.line(4)[0]; k = pop(u, .8, o)
    card('arch', 14.2, 8.6, arch, up(1.6, -4.4, k)); [card('curt', 2.5, 7.8, curtain, up(x, -4.7, k)) for x in (-3.6, 6.8)]
    q = ease(u, go, yes - .15); q = .93 * (ramp(u, go, yes - .1) ** .8) if u < yes else 1; w = (2 + 13 * q) * math.sin(u * 4.4) * (1 - ease(u, yes - .1, yes + .1)) if u > go else 0
    pk = pop(u, st + .3, o); P = up(1.6, -1.2, pk)
    if pk > 0:
        card('plank', 8.4, .5, lambda c: (rr(c, 0, 0, 840, 42, 6, fill('#b98a55')), [c.drawLine(x, 6, x + 90, 8, pen('#8d6436', 3)) for x in (60, 260, 480, 690)]), P @ T(-.4, 1.9, 0) @ R('z', w * .10), thick=.8); [card('post', .5, 2., lambda c: rr(c, 0, 0, 50, 200, 6, fill('#8d6436')), P @ T(x, 0, 0), thick=.4) for x in (-4.1, 3.3)]
        card('chair', 2.3, 3.3, chair, P @ T(5.2, 1.0 * 0 + .9, -.2) @ S(1.05), thick=.12)
        x = mix(-3.9, 2.6, q) if u < yes else mix(2.6, 5.2, out(u, yes, yes + .35)); y = 2.35 + (1.5 * math.sin(math.pi * ramp(u, yes, yes + .35)) if u > yes else 0) - .35 * (u > yes + .3); a = 70 + 3 * w
        person(P @ T(x, y, .45) @ R('z', -w), 'george', eyes='wide' if go < u < yes else blink(u), brow=1 if go < u < yes else 0, mouth='o' if go < u < yes else 'smile', scale=.72, arms=((a, 10), (a - 5 * w, 10)) if go - .2 < u < yes else ((14, 6), (150, 15)) if u > yes + .3 else ((14, 6), (14, 6)))
        if u < go + 1.2: label('will he?', P @ T(5.3, 5.0, .2) @ S(max(.01, pop(u, go - .6) * (1 - ease(u, go + .9, go + 1.2)))), z=60, zh='能不能？', h=GOLD)
    if u > yes + .25:
        label('1789', P @ T(5.3, 6.0, .3) @ S(pop(u, yes + .3) * o), z=90, f='big', h=GOLD); r = np.random.default_rng(4)
        for i in range(46):
            v = u - yes - .25; x0, vx, vy, sp = r.uniform(-1, 1), r.uniform(-2.4, 2.4), r.uniform(3.5, 8), r.uniform(-500, 500); y = 4.5 + vy * v * .9 - 3.1 * v * v
            if v < 3 and y > .1 and o > .9: card(('conf', i % 5), .24, .3, lambda c, i=i: c.drawRect(skia.Rect.MakeWH(24, 30), fill((RED, GOLD, TEAL, PINK, SKY)[i % 5])), P @ T(5 + x0 + vx * v, y, .8 + r.uniform(-1, 1)) @ R('z', sp * v) @ R('x', sp * v), ay=.5, thick=THIN)
    k = pop(u, 1.15, o); rd = st < u < end; H = person(up(-7.0, 1.6, k), 'gerrig', eyes='shut' if rd and (u * .4) % 1 < .06 else 'r' if rd else blink(u), mouth='open' if rd and talk(s, u) else 'smile', arms=((16, -40), (38, -96)) if rd else ((14, 6), (14, 6)))
    if rd: card('sbook', 1.7, 1.3, lambda c: (rr(c, 0, 0, 170, 130, 8, fill(RED)), rr(c, 12, 10, 146, 110, 4, fill(CREAM)), greek(c, 22, 26, 126, 4, gap=22, z=7)), up(-6.5, 2.3, pop(u, st, o), y=1.6, lean=-18))
    label('Richard J. Gerrig', up(-6.9, 3.6, pop(u, 1.6, o), lean=-16), z=52, zh='理查德·格里格')
def gerrig_cam(s): g = s.line(2)[0]; a = dict(eye=(-1.2, 8.2, 21.5), target=(-.4, 3.7, -1), lens=.22); return [(1.0, {}), (2.8, a), (g - .4, a), (g + 1.6, dict(eye=(1.8, 5.8, 15.5), target=(2.2, 4.3, -1.2), lens=.26)), (s.line(3)[1] + .6, dict(eye=(3, 6.0, 15.5), target=(3.4, 4.3, -1.2), lens=.26)), (s.line(4)[0] + .5, a), (s.dur - .9, a), (s.dur, {})]


# ---- 6 the house of sixteen chapters
LIGHTS = [('what', 0), ('how', 0), ('brain', 0), ('senses', 0), ('Consciousness', 0), ('Learning', 0), ('Memory', 0), ('Thinking', 0), ('Intelligence', 0), ('growing', 0), ('wanting', 0), ('feeling', 0), ('somebody', 0), ('wrong', 0), ('help', 0), ('other', 0)]
NAMES = [('Psychology and Life', '生活中的心理学'), ('Research Methods', '研究方法'), ('Biology', '生物基础'), ('Perception', '感觉与知觉'), ('Consciousness', '意识'), ('Learning', '学习'), ('Memory', '记忆'), ('Thinking', '认知'), ('Intelligence', '智力'), ('Life Span', '毕生发展'), ('Motivation', '动机'), ('Emotion & Stress', '情绪与压力'), ('Personality', '人格'), ('Disorders', '心理障碍'), ('Therapies', '治疗'), ('Social Psychology', '社会心理学')]
def hou(s, u, o):
    t = [s.cue(w, n) for w, n in LIGHTS]; go = s.line(6)[0]; lit = [ramp(u, x, x + .3) for x in t]
    if u > go: lit = [1 if i in (3, 5, 6, 15) else 1 - .75 * ease(u, go + .3, go + .8) for i in range(16)]
    house(up(0, -2.4, pop(u, .8, o, 1.1)), lit, u); cur = max([i for i in range(16) if u >= t[i] - .05], default=None)
    if cur is not None and u < go + .1:
        L = cur % 4 < 2; t0 = t[cur]; end = t[cur + 1] if cur < 15 else go
        a, b = NAMES[cur]; k = pop(u, t0 - .05, o, .6); label(a, up(-7.1 if L else 7.1, 1.2, k, yaw=8 if L else -8, lean=-8), z=54, zh=b, h=ROOMS[cur], ink=CREAM if ROOMS[cur] in (TEAL, PLUM, RED) else INK); text_n(str(cur + 1), up(-7.1 if L else 7.1, -.2, k, yaw=8 if L else -8, y=1.6))
    if u > go: [label(str(n), up(x, 1.4, pop(u, go + .5 + .14 * i, o), lean=-6), z=170, h=ROOMS[n - 1], ink=INK) for i, (n, x) in enumerate(((4, -8.2), (6, -5.7), (7, 5.5), (16, 8.2)))]
    person(up(-3.3, .8, pop(u, 1.3, o)), 'you', eyes=blink(u, 2) if u > go or cur is None else 'r', brow=.5, scale=.55, mouth='o' if u > t[15] and u < go else 'smile')
def text_n(n, M): letter(n, M, z=300, h=INK, side=CREAM)
def hou_cam(s): return [(1.0, {}), (3.2, dict(eye=(0, 10.6, 23.4), target=(0, 5.2, -1.4), lens=.2)), (s.line(6)[0], dict(eye=(0, 9.8, 21.4), target=(0, 5.3, -1.5), lens=.2)), (s.dur - .8, dict(eye=(0, 10.6, 23), target=(0, 5.1, -1.4), lens=.2)), (s.dur, {})]


# ---- 7 the top hat
def tophat(c): k = '#23232c'; c.drawPath(path((190, 560), (165, 14), (435, 14), (410, 560)), fill(k)); c.drawPath(path((168, 14), (300, 0), (432, 14), (300, 28), smooth=True), fill('#34343f')); rr(c, 183, 440, 234, 84, 0, fill('#c9382c')); c.drawPath(path((0, 522), (150, 560), (300, 566), (450, 560), (600, 522), (590, 574), (450, 598), (300, 600), (150, 598), (10, 574), smooth=False), fill(k))
def hat(s, u, o):
    m = s.line(2)[1] - .5; k = pop(u, .85, o); M = up(0, -1.2, k); card('tophat', 6.0, 6.0, tophat, M, thick=.12); a = ease(u, m + .9, m + 2.0); show = pop(u, m, o) * (1 - ease(u, s.line(4)[1] + .1, s.line(4)[1] + .6))
    if show > .01:                                     # one strip of paper measures the height, then lies along the brim
        ang = -90 * a; X = M @ T(mix(-3.55, 0, a), mix(3.0, .32, a) + 1.0 * math.sin(math.pi * a), .35) @ R('z', ang) @ S(1, max(.02, show), 1)
        def strip(c): rr(c, 0, 0, 46, 600, 4, fill(GOLD)); [c.drawLine(0, y, 24, y, pen(INK, 4)) for y in range(50, 600, 50)]
        card('strip', .46, 6.0, strip, X, ay=.5)
    say = s.line(1)[0]; th = u > say; person(up(-6.6, 1.0, pop(u, 1.2, o)), 'you', eyes='r', brow=1 if m + 1.8 < u < s.line(5)[0] else -.5 if th else 0, mouth='o' if m + 1.8 < u < m + 3.2 else 'wry' if u > s.line(5)[0] else 'smile', arms=((14, 6), (20, 120)) if say < u < m else ((14, 6), (14, 6)), scale=.9)
    w = s.line(6)[0]
    if say - .1 < u < m: label('taller than wide?', up(6.5, 1.4, pop(u, say, o) * (1 - ease(u, m - .3, m)), yaw=-6, lean=-8), z=56, zh='高大于宽？', h=GOLD)
    if s.line(3)[0] < u < w - .2: label('6 = 6', up(6.5, 1.4, pop(u, s.line(3)[0], o) * (1 - ease(u, w - .5, w - .2)), yaw=-6, lean=-8), z=110, f='big', h=GOLD)
    if u > w:
        label('best guess', up(6.5, 1.2, pop(u, s.cue('guess') - .3, o), yaw=-6, lean=-8), z=70, zh='最好的猜测', h=PINK) if u > s.cue('guess') - .3 else None
def hat_cam(s): f = dict(eye=(0, 5.6, 41), target=(0, 4.35, -1.2), fov=15.5, lens=.1); return [(1.0, {}), (2.9, f), (s.line(6)[0] - .3, f), (s.line(6)[0] + 2.6, dict(eye=(-1, 8, 23), target=(-.3, 3.8, -.8), lens=.2)), (s.dur - .9, dict(eye=(-1, 8, 22.4), target=(-.3, 3.8, -.8), lens=.2)), (s.dur, {})]


# ---- 8 the raccoon
RF, RD, RL = '#8b8f98', '#3a3c45', '#e6e4de'
def rac_body(c): c.drawPath(path((40, 40), (170, 0), (300, 40), (336, 330), (300, 400), (40, 400), (4, 330), smooth=True), fill(RF)); oval(c, 170, 250, 92, 130, fill(RL)); [oval(c, x, 396, 50, 15, fill(RD)) for x in (92, 248)]
def rac_head(c, eyes, mouth):
    [c.drawPath(path((x, 100), (x - 8 * d, 6), (x + 74 * d, 52)), fill(RD)) for x, d in ((52, 1), (308, -1))]; c.drawPath(path((20, 150), (70, 60), (180, 34), (290, 60), (340, 150), (290, 236), (180, 280), (70, 236), smooth=True), fill(RF)); c.drawPath(path((180, 100), (250, 120), (330, 158), (268, 214), (180, 200), (92, 214), (30, 158), (110, 120), smooth=True), fill(RD)); c.drawPath(path((180, 48), (204, 130), (228, 210), (180, 270), (132, 210), (156, 130), smooth=True), fill(RL)); oval(c, 180, 214, 24, 17, fill('#17171c'))
    for x in (112, 248):
        if eyes == 'shut': c.drawPath(path((x - 16, 160), (x, 168), (x + 16, 160), close=False, smooth=True), pen(RL, 7))
        else: oval(c, x, 160, 20, 21, fill('#fffaf0')); dx, dy = {'down': (0, 7), 'l': (-8, 0), 'r': (8, 0)}.get(eyes, (0, 0)); oval(c, x + dx, 160 + dy, 10, 11, fill('#17171c'))
    c.drawPath(path(*{'flat': ((160, 246), (180, 248), (200, 246)), 'smile': ((152, 240), (180, 256), (208, 240)), 'wry': ((156, 248), (184, 250), (210, 238))}[mouth], close=False, smooth=True), pen('#17171c', 6))
def tail(c): c.drawPath(path((60, 420), (10, 260), (40, 60), (120, 10), (170, 90), (150, 260), (130, 420), smooth=True), fill(RF)); c.save(); c.clipPath(path((60, 420), (10, 260), (40, 60), (120, 10), (170, 90), (150, 260), (130, 420), smooth=True), skia.ClipOp.kIntersect, True); [rr(c, 0, y, 200, 42, 10, fill(RD)) for y in (20, 112, 204, 296)]; c.restore()
def pig(c): oval(c, 210, 170, 180, 130, fill(PINK)); [rr(c, x, 260, 46, 80, 14, fill(mixc(PINK, '#000000', .1))) for x in (110, 270)]; c.drawPath(path((90, 90), (70, 20), (150, 62)), fill(mixc(PINK, '#000000', .1))); oval(c, 52, 180, 40, 50, fill(mixc(PINK, '#000000', .14))); [oval(c, 52, y, 8, 11, fill('#8a4a44')) for y in (166, 196)]; oval(c, 118, 140, 12, 13, fill(INK)); rr(c, 180, 48, 96, 14, 6, fill('#6a3732')); c.drawPath(path((388, 150), (420, 120), (404, 170), (430, 160), close=False, smooth=True), pen(mixc(PINK, '#000000', .15), 12))
def coin(c): oval(c, 45, 45, 44, 44, fill('#d9a02c')); oval(c, 45, 45, 34, 34, fill('#f3c955')); text(c, '1', 45, 66, 58, '#a8741a', 'big')
def pellets(c): c.drawPath(path((10, 60), (290, 60), (250, 160), (50, 160)), fill(TEAL)); [oval(c, 60 + 36 * i, 52 - 14 * (i % 2), 24, 20, fill('#a9743f' if i % 2 else '#c08a50')) for i in range(6)]
def raccoon(s, u, o):
    c = s.cue; bank = s.line(1)[0]; one = s.line(2)[0]; two = s.line(3)[0]; rub = s.line(4)[0]; dip = c('dipped') - .1; tk = c('took'); more = c('rubbed', 1); wash = s.line(5)[0]; pagew = s.line(6)[0]; k = pop(u, .85, o)
    M = up(-1.2, -2.0, k); br = .06 * math.sin(u * 2); drp = ease(u, one + .9, one + 1.5)
    card('tail', 1.8, 4.3, tail, M @ T(1.9, .2, -.3) @ R('z', -28 + 9 * math.sin(u * 1.7)), ay=.02); card('rbody', 3.4, 4.1, rac_body, M); rb = rub < u < dip or u > more
    ey = 'shut' if blink(u) == 'shut' else 'r' if bank < u < rub or dip < u < tk else 'down' if rb and u < pagew else 'l' if u < bank else 'c'; mo = 'wry' if two < u < wash else 'smile' if u > one + 1.5 or u < bank else 'flat'
    card(('rhead', ey, mo), 3.6, 2.9, lambda c: rac_head(c, ey, mo), M @ T(0, 3.35 + br, .16) @ R('z', (4 * math.sin(u * 14) if rb and u < pagew else 0) + (3 if ey == 'r' else 0)))
    B = up(4.7, .1, pop(u, bank + .5, o)); card('pig', 4.4, 3.5, pig, B @ R('z', 3 * math.sin(30 * (u - one - 1.5)) * math.exp(-4 * (u - one - 1.5)) if u > one + 1.5 else 0), thick=.4)
    slot = (4.85 + .1, 3.45)
    def paw(px, py, sd, z=1.4):                        # two straight segments from the shoulder to the paw
        sx, sy = -1.2 + sd * 1.25, 2.9; d = math.hypot(px - sx, py - sy); L = 1.75; d = min(d, 2 * L - .02); a = math.atan2(py - sy, px - sx); b = math.acos(d / 2 / L); el = (sx + L * math.cos(a + sd * b), sy + L * math.sin(a + sd * b)); X = up(0, -1.75, k)
        for (x0, y0), (x1, y1), kk in (((sx, sy), el, 'u'), (el, (px, py), 'f')): card(('rarm', kk), .78, 2.05, lambda c, kk=kk: (rr(c, 4, 0, 70, 200, 34, fill(RF if kk == 'u' else mixc(RF, '#000000', .08))), oval(c, 39, 176, 34, 30, fill(RD)) if kk == 'f' else None), X @ T(x0, y0, .25 + .06 * (kk == 'f')) @ R('z', math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90), ay=.92)
        card('pin', .24, .24, kit._pin, X @ T(sx, sy, .38), ay=.5)
    rest = lambda sd: (-1.2 + sd * .9, 1.35)
    def put(x, y, sp=0): card('coin', .9, .9, coin, up(0, -1.75, k) @ T(x, y, .5) @ R('z', sp), ay=.5, thick=.10)
    L_, R_ = rest(-1), rest(1)
    if one - .2 < u < two:                             # one coin, reluctantly
        a = ease(u, one, one + .8); h = .25 * math.sin(u * 16) * (.3 < a < 1) * 0; x, y = mix(.2, slot[0], a), mix(2.0, slot[1] + .8, a) + 1.2 * math.sin(math.pi * a); R_ = (min(x, 2.2), y)
        if drp < 1: put(x if a < 1 else slot[0], y - 1.6 * drp, 0)
        if drp > 0: R_ = (mix(2.2, rest(1)[0], drp), mix(slot[1] + .8, rest(1)[1], drp))
    if u >= two:                                       # two coins, never
        q = .34 * math.sin(u * 15); hx, hy = -1.05, 2.35
        if dip < u < tk + .5: a = ease(u, dip, dip + .5) * (1 - ease(u, tk, tk + .5)); hx, hy = mix(-1.05, 2.0, a), mix(2.35, 3.9, a) - .5 * abs(math.sin((u - dip) * 5)) * a
        if two < u < rub: hx, hy, q = -1.05, 2.5 + .1 * math.sin(u * 3), .1
        if not rb and u > rub: q = .12
        L_, R_ = (hx - .55, hy + q), (hx + .55, hy - q); put(hx - .22, hy + q, u * 60 * rb); put(hx + .26, hy - q, -u * 60 * rb)
    paw(*L_, -1); paw(*R_, 1)
    if u > bank + .8: card('pell', 3.0, 1.7, pellets, up(-6.2, 1.8, pop(u, c('return') if u < one else one + 1.8, o) if u < one + .5 or u > one + 1.8 else o), thick=.3) if u > c('return') else None
    if bank < u < one: label('Keller & Marian Breland', up(-4.9, 4.4, pop(u, bank + .4, o) * (1 - ease(u, one - .5, one - .1)), yaw=5, lean=-12), z=44, zh='布里兰夫妇 · 1961')
    if u > pagew: label('not blank', up(5.6, 3.6, pop(u, c('blank') - .3, o), yaw=-5, lean=-12), z=74, zh='不是白纸', h=GOLD) if u > c('blank') - .3 else None
def rac_cam(s): a = dict(eye=(.4, 7.4, 20), target=(.4, 3.4, -.6), lens=.24); z = dict(eye=(.6, 6.4, 16.2), target=(.6, 3.9, -.8), lens=.28); return [(1.0, {}), (2.8, a), (s.line(2)[0] - .5, a), (s.line(2)[0] + .6, z), (s.line(5)[0], dict(eye=(.2, 6.2, 15.4), target=(.4, 3.8, -.8), lens=.28)), (s.line(6)[0], a), (s.dur - .9, a), (s.dur, {})]


# ---- 9 the test
def flash(c, i, ok=None):
    w, z = (*WORDS, ('Sleep', '睡觉'))[i]; rr(c, 0, 0, 760, 460, 24, fill(CREAM)); [c.drawLine(40, y, 720, y, pen(TEAL, 3, .3)) for y in (110, 190, 270, 350)]; text(c, w + '?', 380, 240, 150, INK, 'big', maxw=660); text(c, z + '？', 380, 390, 110, '#b5472f', 'zh')
def lst(c):
    rr(c, 0, 0, 860, 640, 20, fill(CREAM)); text(c, 'The list', 410, 84, 60, RED, 'slab', 'r'); text(c, '名单', 450, 82, 52, RED, 'zh', 'l')
    for i, (w, z) in enumerate(WORDS): x, y = 60 + 400 * (i // 6), 170 + 80 * (i % 6); text(c, w, x, y, 52, INK, 'slab', 'l'); text(c, z, x + 215, y, 46, '#b5472f', 'zh', 'l')
def mark(s, u, t0, ok, M):
    k = spring(u, t0, .5)
    if k > 0: card(('mark', ok), 2.2, 2.0, lambda c: c.drawPath(path((20, 110), (80, 170), (200, 24), close=False), pen(LEAF, 44)) if ok else (c.drawLine(40, 30, 180, 170, pen(RED, 44)), c.drawLine(180, 30, 40, 170, pen(RED, 44))), M @ S(k), ay=.5)
def test(s, u, o):
    T_ = [(5, s.line(1)[0], s.line(2)[0], True), (4, s.line(3)[0], s.line(4)[0], True), (12, s.line(5)[0], s.line(6)[0], False)]; go = s.line(7)[0]; st = s.line(8)[0]; mem = s.line(9)[0]
    for j, (i, a, b, ok) in enumerate(T_):
        e = T_[j + 1][1] - .3 if j < 2 else st - .3
        if a - .15 < u < e + .4: M = up((0, 0, -4.6 * ease(u, go - .2, go + .5))[j], -.6, pop(u, a - .15, o) * (1 - ease(u, e, e + .35)), lean=-3); card(('flashq', i), 7.6, 4.6, lambda c, i=i: flash(c, i), M); mark(s, u, b, ok, M @ T(3.3, 4.2, .2))
    if go < u < mem: k = pop(u, go + .3, o) * (1 - ease(u, mem - .4, mem)); card('lst', 8.6, 6.4, lst, up(4.4 if u < st - .1 else mix(4.4, 4.4, 1), -1.4, k, yaw=-5)); 
    if st < u < mem: label('≈ 1 in 2', up(-4.8, .4, pop(u, s.cue('half') - .9, o) * (1 - ease(u, mem - .4, mem)), yaw=5, lean=-6), z=130, f='big', h=GOLD) if u > s.cue('half') - .9 else None; label('Roediger & McDermott, 1995', up(-4.8, 2.6, pop(u, st + .4, o) * (1 - ease(u, mem - .4, mem)), lean=-12), z=42)
    if u > mem - .1:                                   # a head full of bricks, and one brick too many
        w, h = 7.4, 8.2; k = pop(u, mem, o); M = up(1.0, -2.4, k); card('mhead', w, h, lambda c: (c.drawPath(head_path(10, 10, w * 100 - 20, h * 100 - 14), fill(NAVY))), M); reb = s.cue('rebuilds'); add = s.cue('adds')
        for i in range(12):
            q = out(u, reb - .5 + .09 * i, reb + .1 + .09 * i); x, y = -1.95 + 1.62 * (i % 3) + (.35 if (i // 3) % 2 else 0), 3.1 + .82 * (i // 3)
            card(('brick', i), 1.55, .74, lambda c, i=i: (rr(c, 0, 0, 155, 74, 9, fill((GOLD, SKY, PINK, LEAF, CREAM)[i % 5])), text(c, WORDS[i][0], 77, 48, 38, INK, 'slab')), M @ T(x + (1 - q) * 5 * (-1) ** i, y + (1 - q) * 3, .14 + (1 - q)) @ R('z', (1 - q) * 50), tint=(1, 1, 1)) if q > 0 else None
        if u > add: q = out(u, add, add + .9); card('sbrick', 1.75, .74, lambda c: (rr(c, 0, 0, 175, 74, 9, fill(RED)), text(c, 'Sleep', 87, 50, 44, CREAM, 'slab')), M @ T(mix(-7.6, -.33, q), mix(2.6, 6.38, q) + math.sin(math.pi * q), .3) @ R('z', 10 * (1 - q)))
        person(up(-6.4, 1.0, pop(u, mem + .3, o)), 'you', eyes='r', brow=1 if u > add else 0, mouth='o' if u > add else 'smile', arms=((14, 6), (120, 10)) if add < u < add + 1 else ((14, 6), (14, 6)), scale=.9)
    else: person(up(-7.2, 1.6, pop(u, 1.0, o)), 'you', eyes='r' if u > s.line(1)[0] else blink(u), brow=1 if u > s.line(6)[0] else -.5 if s.line(5)[0] < u else 0, mouth='o' if s.line(6)[0] < u < go else 'flat' if s.line(5)[0] < u < s.line(6)[0] else 'smile', scale=.8) if u < go else None
    if u > s.line(9)[1] - 1.0: stamp('KEEPS WORKING', '反复验证有效', 5.6, 1.5, 2.8, u - s.line(9)[1] + .6, h=TEAL, scale=.58)
def test_cam(s): a = dict(eye=(-.6, 8.4, 20.5), target=(-.4, 3.5, -.8), lens=.2); return [(1.0, {}), (2.8, a), (s.line(6)[1], dict(eye=(0, 7.4, 17.5), target=(-.2, 3.1, -.8), lens=.2)), (s.line(7)[0] + .8, dict(eye=(0, 8.6, 20.5), target=(0, 3.7, -.8), lens=.2)), (s.line(9)[0], dict(eye=(0, 8.4, 20.8), target=(0, 3.9, -.8), lens=.2)), (s.dur - .9, dict(eye=(.2, 7.8, 19.6), target=(0, 3.9, -.8), lens=.2)), (s.dur, {})]


# ---- 10 the crash
def car(c, h): c.drawPath(path((70, 110), (130, 24), (300, 24), (370, 110)), fill(h)); c.drawPath(path((108, 106), (146, 44), (208, 44), (208, 106)), fill('#d9ecf0')); c.drawPath(path((224, 106), (224, 44), (288, 44), (330, 106)), fill('#d9ecf0')); rr(c, 6, 100, 440, 96, 34, fill(h)); rr(c, 0, 160, 452, 18, 8, fill('#cfd3d8')); oval(c, 430, 136, 14, 14, fill('#fff2b0')); rr(c, 120, 122, 40, 9, 4, fill('#ffffff', .6))
def wheel(c): oval(c, 45, 45, 44, 44, fill('#25262c')); oval(c, 45, 45, 22, 22, fill('#cfd3d8')); c.drawLine(45, 26, 45, 64, pen('#7b808a', 6)); c.drawLine(26, 45, 64, 45, pen('#7b808a', 6))
def vehicle(M, h, u, f=1):
    M = M @ (R('y', 180) if f < 0 else np.eye(4)); z = 1 if f > 0 else -1; card(('car', h), 4.5, 2.1, lambda c: car(c, h), M @ T(0, .25, 0), thick=.5, core=0.); [card('wheel', .9, .9, wheel, M @ T(x, .45, .34 * z) @ R('z', -u * 400), ay=.5, thick=.08, core=0.) for x in (-1.35, 1.4)]
def dots(c, n, h, title):
    rr(c, 0, 0, 660, 480, 18, fill(CREAM)); text(c, title, 330, 74, 60, h, 'big')
    for i in range(50): x, y = 60 + 60 * (i % 10), 140 + 62 * (i // 10); (oval(c, x, y, 23, 23, fill(h)) if i < n else oval(c, x, y, 21, 21, pen('#b9ad92', 5)))
def crash(s, u, o):
    c = s.cue; film = c('film') - .4; hit = c('hit') - .1; sm = c('smashed') - .1; wk = s.line(3)[0]; no = s.line(4)[0]; fin = s.line(5)[0]; A = 1 - ease(u, wk - .4, wk)
    if u < wk and A > 0:
        k = pop(u, film - .8, o) * A
        def road(c): rr(c, 0, 0, 1700, 640, 20, fill('#bcd9d6')); zig(c, 0, 330, 1700, 9, -90, 310, fill('#8fb58a')); c.drawRect(skia.Rect.MakeXYWH(0, 470, 1700, 170), fill('#666b75')); [rr(c, 60 + 210 * i, 548, 110, 14, 4, fill('#f4e9c9')) for i in range(8)]
        if u > film - .8: card('road', 17., 6.4, road, up(0, -4.4, k))
        def go(t0, hard):                               # one run of the film, arriving at t0
            v = u - t0; d = 9.5 * max(0, -v) ** 1.0 * (1.5 if hard else .8); b = (0 if v < 0 else (.9 if hard else .12) * out(v, 0, .5)); tl = (11 if hard else 2) * out(v, 0, .25) if v > 0 else 0; j = (.10 * math.sin(v * 60) * math.exp(-5 * v) if v > 0 and hard else 0)
            for f, h, x in ((1, RED, -2.45 - d - b), (-1, TEAL, 2.45 + d + b)): vehicle(up(max(-13, min(13, x)), -1.6, k, y=j) @ R('z', -f * tl * -1), h, (u if v < 0 else t0) * (2 if hard else 1), f)
            if v > 0: M = up(0, -.9, k, y=1.6); (card('boom', 4.4, 3.6, lambda c: (c.drawPath(path(*[(220 + (210 if i % 2 else 120) * math.cos(i * .3927), 180 + (172 if i % 2 else 96) * math.sin(i * .3927)) for i in range(16)]), fill(GOLD)), c.drawPath(path(*[(220 + (140 if i % 2 else 80) * math.cos(i * .3927), 180 + (112 if i % 2 else 62) * math.sin(i * .3927)) for i in range(16)]), fill(CREAM))), M @ S(spring(v, 0, .4) * 1.15), ay=.5) if hard else None); bubble('SMASHED!' if hard else 'hit', M @ T(0, 2.1 if hard else 1.4, .3) @ S(spring(v, .05, .5)), z=122 if hard else 84, h=RED if hard else CREAM, ink=CREAM if hard else INK, zh='猛撞' if hard else '碰上')
        if u > film: go(film + .9 if u < s.line(1)[0] else hit if u < s.line(2)[0] - .15 else sm, u > s.line(2)[0] - .15) if u < s.line(1)[0] - .2 or u > s.line(1)[0] else None
    if u > wk - .1:
        n = s.cue('group') - .2; a = ramp(u, n, n + 1.3); B = 1
        for x, h, t_, m in ((-4.5, TEAL, 'hit 碰上', 7), (4.5, RED, 'smashed 猛撞', 16)): card(('dots', m, round(a * m)), 6.6, 4.8, lambda c, h=h, t_=t_, q=round(a * m): dots2(c, q, h, t_), up(x, -2.2, pop(u, wk + .1, o) * B, yaw=-x))
        if wk < u < n + 3: label('Did you see broken glass?', up(0, 2.6, pop(u, wk + .5, o) * (1 - ease(u, n + .8, n + 1.2)), lean=-14), z=64, zh='你看见碎玻璃了吗？', h=GOLD)
        if a >= 1 and u < fin: [label(t_, up(x, .7, pop(u, n + 1.3, o), lean=-10), z=70, h=CREAM) for x, t_ in ((-4.5, '7 / 50'), (4.5, '16 / 50'))]
        if no < u:
            for i in range(9):                          # the glass was never there
                v = u - no - .05 * i; f = ease(v, .5, 1.2); 
                if 0 < v and f < 1: card(('glass', i % 3), .9, 1.0, lambda c, i=i: c.drawPath(path(*[((10, 90), (40, 5), (82, 70)), ((5, 40), (70, 8), (60, 95)), ((20, 20), (85, 40), (30, 92))][i % 3]), fill('#a9d9e6')), up(-2.4 + .6 * i, 2.9 + .4 * (i % 2), 1, y=.1 + 2.6 * f) @ R('z', 40 * i + 90 * f) @ S(1 - f), ay=.5, thick=.03)
        if u > fin: stamp('KEEPS WORKING', '反复验证有效', -4.6, 1.7, 2.6, u - s.cue('working') - .1, h=TEAL, scale=.66); stamp('RETEST PENDING', '等待复查', 4.6, 1.7, 2.6, u - s.cue('retest') + .1, h='#b5792f', tilt=7, scale=.66); label('word list', up(-4.6, 3.9, pop(u, fin, o), lean=-20), z=48, zh='背单词'); label('car crash', up(4.6, 3.9, pop(u, s.cue('famous'), o), lean=-20), z=48, zh='撞车') if u > s.cue('famous') else None
def dots2(c, n, h, t):
    a, b = t.split(' '); rr(c, 0, 0, 660, 480, 18, fill(CREAM)); w = tw(a, 62, 'big'); z = tw(b, 52, 'zh'); x = 330 - (w + z + 22) / 2; text(c, a, x, 76, 62, h, 'big', 'l'); text(c, b, x + w + 22, 74, 52, h, 'zh', 'l')
    for i in range(50): x, y = 60 + 60 * (i % 10), 150 + 66 * (i // 10); (oval(c, x, y, 23, 23, fill(h)) if i < n else oval(c, x, y, 21, 21, pen('#b9ad92', 5)))
def crash_cam(s): a = dict(eye=(0, 7.4, 20.5), target=(0, 3.1, -1.4), lens=.22); return [(1.0, {}), (2.6, a), (s.line(3)[0] - .4, dict(eye=(0, 7.0, 19), target=(0, 3.0, -1.4), lens=.22)), (s.line(3)[0] + .8, dict(eye=(0, 9.4, 21), target=(0, 3.0, -.4), lens=.2)), (s.dur - .9, dict(eye=(0, 9, 20), target=(0, 2.9, -.2), lens=.2)), (s.dur, {})]


# ---- 11 everyone says A
CROWD = ('p1', 'p5', 'p4', 'p2', 'p3')
def asch(s, u, o):
    c = s.cue; q0 = s.line(1)[0]; b = c('B') - .1; says = [s.line(3 + i)[0] for i in range(5)]; you = s.line(8)[0]; rev = s.line(9)[0]; third = s.line(10)[0]; quart = c('quarter') - .4; swiss = s.line(11)[0]; A = 1 - ease(u, third - .4, third)
    if A > 0:
        k = pop(u, .85, o) * A
        def left(c): rr(c, 0, 0, 260, 480, 14, fill(CREAM)); rr(c, 122, 110, 16, 300, 3, fill(INK))
        def right(c, g): rr(c, 0, 0, 640, 480, 14, fill(CREAM)); [(rr(c, x - 8, 410 - h, 16, h, 3, fill(TEAL if g and n == 'B' else INK)), text(c, n, x, 466, 52, TEAL if g and n == 'B' else INK, 'big')) for x, h, n in ((130, 215, 'A'), (320, 300, 'B'), (510, 370, 'C'))]
        g = b < u < s.line(2)[0] + .3; card('aleft', 2.6, 4.8, left, up(-3.9, -4.8, k, y=4.6)); card(('aright', g), 6.4, 4.8, lambda c: right(c, g), up(1.7, -4.8, k, y=4.6)); [card('post2', .4, 4.8, lambda c: rr(c, 0, 0, 40, 480, 4, fill('#8d6436')), up(x, -4.9, k)) for x in (-3.9, -.4, 3.8)]
        for i, w in enumerate(CROWD):
            on = says[i] - .05 < u; x = -7.6 + 2.35 * i; cur = on and u < says[i] + .5; person(up(x, .6, pop(u, 1.0 + .1 * i, o) * A), w, eyes=('r' if you < u < rev + 1.5 else 'shut' if cur and i != 4 else blink(u, i)), brow=1 if i == 4 and says[4] - .3 < u < says[4] + .4 else 0, mouth='open' if cur else 'smile' if rev < u else 'flat', scale=.78, nod=4 * math.sin(math.pi * ramp(u, says[i], says[i] + .4)))
            if on and u < rev + .2: bubble('A', up(x + .3, .9, 1, y=4.1) @ S(max(.01, pop(u, says[i] - .05, dur=.5) * A)), z=96)
        n = sum(u > t for t in says); sweat = n * .2 + (u > you) * .3
        person(up(5.6, 1.2, pop(u, 1.6, o) * A), 'you', eyes=('l' if says[0] < u < you else 'c' if u < you else 'wide' if u < rev else 'l'), brow=1 if n > 1 else 0, mouth=('smile' if n == 0 else 'flat' if n < 3 else 'frown' if u < rev else 'o'), scale=.86, nod=1.2 * math.sin(u * 30) * (you < u < rev), arms=((14, 6), (20, 130)) if n > 2 and u < rev else ((14, 6), (14, 6)))
        if b < u < says[2]: bubble('B', up(6.3, 1.5, 1, y=4.6) @ S(max(.01, pop(u, b, dur=.5) * (1 - .45 * ramp(u, says[0], says[2])) * A)), z=96, h=TEAL, ink=CREAM)
        if you < u < rev: bubble('…?', up(6.3, 1.5, 1, y=4.6) @ S(max(.01, pop(u, you + .3, dur=.5) * A)), z=96, h=TEAL, ink=CREAM)
        def table(c): rr(c, 0, 0, 1640, 150, 14, fill('#9a6236')); rr(c, 0, 0, 1640, 34, 10, fill('#b67a48'))
        card('table', 16.4, 1.5, table, up(-.6, 1.9, k), thick=.3)
        if rev + 1.2 < u: label('Solomon Asch', up(5.8, 3.4, pop(u, c('Solomon') - .1, o) * A, lean=-14), z=50, zh='所罗门·阿施') if u > c('Solomon') - .1 else None
    else:
        for i in range(12):                             # twelve answers: a third go along
            w = i % 3 == 1; t0 = third + .1 + .05 * i; fl = ease(u, third + 1.6, third + 2.0) if w else 0
            if u < quart: bubble('A' if fl > .5 else 'B', up(-7.0 + 2.8 * (i % 6), -2.6 + 3.4 * (i // 6), pop(u, t0, o) * (1 - ease(u, quart - .4, quart)), y=.2) @ S(max(.02, abs(1 - 2 * fl)), 1, 1), z=140, h=RED if fl > .5 else TEAL, ink=CREAM)
        if quart < u:
            B = 1
            for i in range(4): nv = i == 3 and u > c('never') - .1; person(up(-6.6 + 3.1 * i, -1.2, pop(u, quart + .1 + .1 * i, o)), 'you', eyes=blink(u, i) if nv or u < c('never') else 'l' if i else 'r', brow=-1 if nv else 0, mouth='wry' if nv else 'flat', arms=((-28, -100), (-28, -100)) if nv else ((14, 6), (14, 6)), tint=(1, 1, 1) if nv or u < c('never') else (.55, .55, .6))
            if u > c('never') and u < swiss: bubble('B', up(3.4, -.8, 1, y=5.2) @ S(max(.01, pop(u, c('once') - .2, dur=.5))), z=100, h=TEAL, ink=CREAM) if u > c('once') - .2 else None
        if u > swiss:
            label('1950s  37%', up(-4.4, 2.8, pop(u, swiss + .2, o), lean=-12), z=70, zh='阿施', h=GOLD); label('2023  33%', up(1.2, 2.8, pop(u, c('almost') - .4, o), lean=-12), z=70, zh='瑞士', h=SKY) if u > c('almost') - .4 else None; stamp('HOLDS UP', '经得起重做', 6.9, 2.4, 1.2, u - s.line(11)[1] - .1, h=TEAL, scale=.72)
def asch_cam(s): L = s.line; a = dict(eye=(0, 8.8, 23.6), target=(-.3, 4.9, -1), lens=.2); return [(1.0, {}), (2.8, a), (L(1)[0], dict(eye=(-.6, 9.0, 21.0), target=(-.3, 5.5, -2), lens=.2)), (L(2)[0], a), (L(5)[0], a), (L(8)[0] + .2, dict(eye=(4.8, 5.0, 12.5), target=(4.6, 4.1, .6), lens=.3)), (L(9)[0] - .1, dict(eye=(5.0, 4.9, 11.4), target=(5.1, 4.2, .8), lens=.3)), (L(9)[0] + 1.4, a), (L(10)[0] - .5, a), (L(10)[0] + .8, dict(eye=(0, 9.4, 21.5), target=(0, 3.2, -.6), lens=.2)), (s.dur - .9, dict(eye=(0, 8.8, 20.5), target=(0, 3.1, -.4), lens=.2)), (s.dur, {})]


# ---- 12 the prison
def bars(c): rr(c, 0, 0, 900, 40, 6, fill('#4a505d')); rr(c, 0, 620, 900, 40, 6, fill('#4a505d')); [rr(c, 20 + 86 * i, 20, 22, 620, 6, fill('#5a616f')) for i in range(11)]
def recorder(c): rr(c, 0, 0, 640, 420, 26, fill('#6a6f7a')); rr(c, 24, 24, 592, 270, 14, fill('#868c98')); rr(c, 60, 326, 520, 60, 8, fill('#3a3e48')); [rr(c, 80 + 90 * i, 338, 64, 36, 6, fill('#b9bec8')) for i in range(5)]; c.drawLine(190, 236, 450, 236, pen('#3a2a20', 7))
def reel(c): oval(c, 120, 120, 118, 118, fill('#d7dae0')); oval(c, 120, 120, 84, 84, fill('#5b4334')); [(c.save(), c.translate(120, 120), c.rotate(a), rr(c, -13, -78, 26, 60, 10, fill('#d7dae0')), c.restore()) for a in (0, 120, 240)]; oval(c, 120, 120, 26, 26, fill('#d7dae0')); oval(c, 120, 120, 8, 8, fill('#3a3e48'))
def prison(s, u, o):
    c = s.cue; aug = s.line(1)[0]; ch = c('Chance'); wk = s.line(2)[0]; les = s.line(3)[0]; quo = c('No'); rec = s.line(4)[0] - .1; br = s.line(5)[0] - .1; de = s.line(6)[0] - .1; fin = s.line(7)[0]
    A = 1 - ease(u, les - .5, les); g = (.55, .57, .62)
    if A > 0:
        k = pop(u, aug - .2, o, 1.4) * A
        if u > aug - .2:
            def wall(c): rr(c, 0, 0, 1700, 760, 8, fill('#7d8492')); [c.drawLine(0, y, 1700, y, pen('#6c7380', 5)) for y in range(76, 760, 76)]; [c.drawLine(x + 60 * ((y // 76) % 2), y, x + 60 * ((y // 76) % 2), y + 76, pen('#6c7380', 5)) for y in range(0, 760, 76) for x in range(40, 1700, 130)]
            card('wall', 17., 7.6, wall, up(0, -5.2, k)); low = ease(u, wk + 3.0, wk + 5.5)
            for i in range(3): person(up(-5.3 + 2.4 * i, -2.7, pop(u, ch + 1.6 + .1 * i, o, 1.2) * A), 'prisoner', scale=.86, nod=-14 * low * (i != 1) + 8 * low * (i == 1), arms=((14 - 6 * low, 6), (14 - 6 * low, 6)))
            card('bars', 9.0, 6.6, bars, up(-3.0, -1.6, k), thick=.12)
            for i in range(2): person(up(4.4 + 2.9 * i, -.8, pop(u, ch + .7 + .12 * i, o, 1.2) * A), 'guard', scale=1.0, arms=((20 + 22 * low * (i == 0), 10 + 50 * low * (i == 0)), (14, 6)))
            if u > wk: label('planned 14 days · stopped after 6', up(0, 3.2, pop(u, wk + .2, o, 1.2) * A, lean=-14), z=52, zh='原定两周 · 六天叫停', h='#cfd3d8')
    if les < u and u < de + .1:
        B = 1 - ease(u, de - .5, de); f = 1 - ease(u, rec - .4, rec + .1)
        if u < rec + .1: quote(up(0, -2.0, pop(u, quo - .3, o, 1.3) * f), 1) if u > quo - .3 else None
        if u > rec:
            M = up(mix(0, -4.6, ease(u, br - .2, br + .6)), -1.2, pop(u, rec, o, 1.3) * B); card('recorder', 6.4, 4.2, recorder, M, thick=.8); [card('reel', 2.4, 2.4, reel, M @ T(x, 2.75, .46) @ R('z', -u * (70 if u < br + 7 else 40)), ay=.5, thick=.05) for x in (-1.45, 1.45)]
            if u < br: label('Stanford archive', up(0, 2.6, pop(u, c('archive') - .4, o, 1.2), lean=-14), z=52, zh='斯坦福档案', h='#cfd3d8') if u > c('archive') - .4 else None
        if u > br:
            def bb(c): rr(c, 0, 0, 760, 560, 14, fill('#5c4a3a')); rr(c, 22, 22, 716, 516, 6, fill('#2c3532')); text(c, 'Guard orientation', 380, 104, 60, '#e6e9e2', 'slab'); text(c, '看守说明会 · 1971年8月14日', 380, 164, 42, '#c4cbc0', 'zh')
            M = up(4.0, -2.2, pop(u, br + .1, o, 1.3) * B, y=.9, yaw=-6); card('bb', 7.6, 5.6, bb, M); [card('easel', .4, 3.4, lambda c: rr(c, 0, 0, 40, 340, 4, fill('#5c4a3a')), M @ T(x, -.92, -.1)) for x in (-2.6, 2.6)]
            for i, (a, z_, w) in enumerate((('what we hope to see', '我们想看到什么', 'looking'), ('boredom · fear', '无聊 · 恐惧', 'ideas'), ('powerlessness', '无力感', 'powerless'))): card(('chalk', i), 6.6, 1.15, lambda c, a=a, z_=z_: (text(c, a, 20, 54, 54, '#f3efe2', 'ital', 'l'), text(c, z_, 22, 98, 36, '#e8cf8a', 'zh', 'l')), M @ T(0, 2.62 - 1.16 * i, .06), thick=.01, core=0.) if u > c(w) - .1 else None
    if u > de:
        E = 1 - ease(u, fin - .5, fin); 
        if E > 0:
            def desk_(c): c.drawPath(path((0, 0), (420, 0), (380, 330), (40, 330)), fill('#5c4a3a')); rr(c, -4, 0, 428, 34, 6, fill('#7a644f'))
            person(up(0, -1.4, pop(u, de, o, 1.2) * E, y=1.25), 'zimold', eyes=blink(u, 5), brow=.5, mouth='open' if talk(s, u) else 'flat', arms=((30, 70), (40 + 10 * math.sin(u * 2), 80))); card('lect', 4.2, 3.3, desk_, up(0, -.6, pop(u, de, o, 1.2) * E), thick=.2)
        else:
            card('bars', 9.0, 6.6, bars, up(0, -2.4, pop(u, fin, o, 1.4)), thick=.12); stamp('DISPUTED', '仍有争议', 0, 2.2, 1.6, u - s.line(7)[1] - .1, h='#a33a30', tilt=-5, scale=.95)
    d = .62 if A <= 0 or u > aug else mix(1, .62, ease(u, aug - 1.2, aug)); d = mix(1, .62, ease(u, .9, 2.8)); return dict(light=dict(key=(2.05 * d, 1.86 * d, 1.62 * d), dome=(.40 * d, .47 * d, .60 * d), size=.07, spot=mix(17, 12, 1 - (1 - d) / .38 * 0 - (d > .99))), grade=(mix(1, .93, (1 - d) / .38), 1, mix(1, 1.08, (1 - d) / .38)))
def quote(M, k):
    def q(c): rr(c, 0, 0, 1180, 470, 16, fill('#efe7d3')); text(c, '“', 80, 170, 200, '#a33a30', 'big'); text(c, 'No one taught the participants', 610, 150, 74, INK, 'ital'); text(c, 'to play their roles.', 610, 236, 74, INK, 'ital'); text(c, '“没有人教过参与者如何扮演自己的角色。”', 610, 324, 52, INK, 'zh'); text(c, 'Psychology and Life, 19th edition, p. 557 (scan)' if 0 else 'Psychology and Life, 19th edition, chapter 16', 610, 412, 40, '#6d6656', 'slab')
    card('quote', 11.8, 4.7, q, M)
def prison_cam(s): L = s.line; a = dict(eye=(0, 7.4, 21), target=(0, 3.3, -1.4), lens=.2); return [(1.0, {}), (4.2, a), (L(2)[0], dict(eye=(.4, 6.8, 19.6), target=(0, 3.3, -1.4), lens=.22)), (L(3)[0], dict(eye=(0, 6.6, 18.4), target=(0, 3.2, -1.4), lens=.22)), (L(3)[1] + .4, dict(eye=(0, 6.0, 16.4), target=(0, 2.8, -1.6), lens=.2)), (L(4)[0] + 2, dict(eye=(0, 6.4, 16.8), target=(0, 2.7, -.8), lens=.24)), (L(5)[0] + .8, a), (L(6)[0], dict(eye=(0, 7.0, 19.8), target=(0, 3.2, -1.2), lens=.22)), (L(7)[0], dict(eye=(0, 6.6, 17.6), target=(0, 3.2, -1), lens=.22)), (s.dur - 1.4, dict(eye=(0, 7.6, 20), target=(0, 3.0, -.6), lens=.2)), (s.dur, {})]


# ---- 13 a hundred studies again
QS = [('Who was asked?', '问的是谁？', 'Who', GOLD), ('What were they told?', '事先说了什么？', 'What', SKY), ('Compared with what?', '跟什么比较？', 'Compared', PINK), ('Did anyone try again?', '有人重做吗？', 'anyone', '#bcd98f')]
def check(s, u, o):
    c = s.cue; hun = s.line(1)[0]; n97 = c('Of') - .1; n36 = s.line(2)[0]; look_ = s.line(4)[0]; how = s.line(5)[0]; A = 1 - ease(u, look_ - .4, look_ + .1)
    if hun < u and A > 0:
        M = up(0, -3.0, pop(u, hun, o) * A); card('cboard', 15.4, 6.6, lambda c: (rr(c, 0, 0, 1540, 660, 20, fill('#5a4636')), rr(c, 20, 20, 1500, 620, 12, fill('#74594a'))), M, thick=.15); order = np.random.default_rng(11).permutation(100); r = np.argsort(order); keep = set(order[:36]); bad = set(order[97:])
        for i in range(100):
            x, y = -6.85 + .721 * (i % 20), 5.75 - 1.22 * (i // 20); a = ramp(u, hun + .4 + .012 * i, hun + .7 + .012 * i)
            if a <= 0: continue
            on = 0. if i in bad else ramp(u, n97 + .6 + .008 * r[i], n97 + .8 + .008 * r[i]); off = 0. if i in keep or i in bad else ease(u, n36 + .2 + .018 * (i % 20) + .03 * (i // 20), n36 + .5 + .018 * (i % 20) + .03 * (i // 20)); st = 'g' if on > .5 and off < .5 else 'x' if on > .5 or i in bad and u > n97 + .8 else 'n'; f = abs(1 - 2 * on) if 0 < on < 1 else abs(1 - 2 * off) if 0 < off < 1 else 1
            card(('stud', st), .60, 1.04, lambda c, st=st: (rr(c, 0, 0, 60, 104, 7, fill({'g': '#a5cf6b', 'x': '#cfc6b4', 'n': '#fff6e2'}[st])), c.drawPath(path((14, 54), (26, 68), (46, 36), close=False), pen('#2f6b34', 9)) if st == 'g' else c.drawLine(18, 52, 42, 52, pen('#8f8672', 8)) if st == 'x' else greek(c, 9, 24, 42, 4, gap=17, z=5, a=.35)), M @ T(x, y, .14) @ S(a * max(.03, f), a, 1), ay=.5, thick=.03)
        if u > n97 + .8: label('97%' if u < n36 + .3 else '36%', up(0, 1.6, pop(u, n97 + .9 if u < n36 + .3 else n36 + .3, o) * A, lean=-10), z=150, f='big', h=LEAF if u < n36 + .3 else GOLD)
        if u < n97: label('100 studies, done again', up(0, 1.6, pop(u, hun + 1.2, o), lean=-10), z=64, zh='一百项研究，重做一遍', h=CREAM)
    if u < hun: person(up(0, -1.0, pop(u, .95, o) * (1 - ease(u, hun - .4, hun))), 'you', eyes=blink(u, 4), brow=-1, mouth='wry', arms=((14, 6), (24, 125))); letter('?', up(3.4, -1.6, pop(u, 1.3, o) * (1 - ease(u, hun - .4, hun))), z=420, h=RED)
    if look_ < u < how + .1:
        B = 1 - ease(u, how - .35, how)
        for i, (x, w) in enumerate(((-5.4, 'p4'), (-1.8, 'p5'), (1.8, 'p1'), (5.4, 'p2'))):
            H = person(up(x, -.6, pop(u, look_ + .12 * i, o) * B), w, eyes=('r', 'l', 'r', 'l')[i], brow=-.5, mouth='flat', arms=((14, 6), (96, 30)) if i % 2 == 0 else ((96, 30), (14, 6))); M = up(x + (1.75 if i % 2 == 0 else -1.75), -.1, pop(u, look_ + .3 + .12 * i, o) * B, y=2.9); card('lens', 1.9, 2.8, lens_, M @ R('z', 0 if i % 2 == 0 else 0), core=0.) if i in (0, 2) else None
    if u > how:
        for i, (a, z_, w, h) in enumerate(QS):
            t0 = c(w, 1 if w == 'What' and 0 else 0) - .1
            if u > t0: label(a, up((-1.8, 4.9, -1.8, 4.9)[i], (-3.4, -3.4, 2.5, 2.5)[i], pop(u, t0, o), lean=-7), z=59, zh=z_, h=h, pad=28)
        person(up(-7.9, 1.6, pop(u, how + .2, o)), 'you', eyes='r', brow=.5, mouth='smile', scale=.86, arms=((14, 6), (100, 20))); card('lens', 1.9, 2.8, lens_, up(-5.8, 1.9, pop(u, how + .5, o), y=1.7) @ R('z', -10 + 6 * math.sin(u * 1.6)), core=0.)
def lens_(c): c.drawLine(95, 170, 95, 262, pen('#7a4a2a', 26)); oval(c, 95, 92, 78, 78, pen('#33363f', 20)); oval(c, 95, 92, 68, 68, fill('#d7eef2')); c.drawPath(path((56, 84), (72, 54), (100, 44), close=False, smooth=True), pen('#ffffff', 10))
def check_cam(s): L = s.line; a = dict(eye=(0, 8.6, 21), target=(0, 3.6, -1), lens=.2); return [(1.0, {}), (2.8, a), (L(1)[0] + .5, a), (L(2)[1], dict(eye=(0, 7.8, 18.8), target=(0, 3.5, -1.6), lens=.2)), (L(4)[0], a), (L(5)[0], a), (s.dur - .9, dict(eye=(0, 8.2, 20), target=(-.6, 3.2, -.8), lens=.2)), (s.dur, {})]


# ---- 14 then and now
THEN, NOW = dict(mug=0, plant=0, duck=0, pencil=0, wood=0.), dict(mug=1, plant=1, duck=1, pencil=1, wood=1.)
def reveal(s, u, st, t):
    import film; L = s.line; W_ = film.WIDE; sw = lambda i, d=.18: L(i)[1] + d; ls = dict(film.LIGHT); near = lambda e, g, f=26: dict(eye=e, target=g, fov=f, lens=.10); now, cam, tag = True, dict(W_), True
    if u < L(1)[0] - .15: desk(st, t); book(SCENES['check']['art'], open_=1 - ease(u, .1, 1.05)); (check(s.prev, s.prev.dur + u, 1 - ease(u, 0, .5)) if u < .5 else None); return film.camera(u, [(0, {}), (s.dur, {})]), ls, {}
    shots_ = [(1, None), (3, near((-11, 7.5, 12), (-13.2, 1.9, -2.6))), (4, near((20.5, 8.4, 12), (13.7, 3.4, -4.4), 30)), (5, near((10.2, 6.4, 15.6), (12.8, 2.3, 3.2))), (6, None), (7, near((-10.5, 11, 15.5), (-12.6, .4, 3.9), 27)), (8, None)]
    i, c_ = [q for q in shots_ if u >= L(q[0])[0] - .15][-1]; a = L(i)[0] - .15; cam = dict(c_ or W_)
    if i == 1: now = u >= L(2)[0] - .1; a = a if not now else L(2)[0] - .1; cam['eye'] = (0, 17.6 - .05 * u, 30.4 - .08 * u)
    elif i == 7: now = u >= s.cue('has') + .15; a = a if not now else s.cue('has') + .15
    elif i == 8: v = u - L(8)[0]; now = int(v / .62) % 2 == 1; a = L(8)[0] + .62 * int(v / .62)
    else: now = u >= sw(i); a = a if not now else sw(i)
    e = np.array(cam['eye']); g = np.array(cam['target']); cam['eye'] = tuple(e + (g - e) * .035 * (u - L(i)[0]) / 3); z = NOW if now else THEN; desk(z, t); book(SCENES['words']['art'], open_=0.); return cam, ls, dict(tag=('NOW' if now else 'THEN', '现在' if now else '开场', PLUM if now else TEAL, .75 + .25 * spring(u, a, .45)))


# ---- 15 the door, and the other narrator
def door_(c): rr(c, 0, 0, 440, 700, 8, fill('#8b5a34')); [rr(c, x, y, 160, 250, 6, fill('#a06b40')) for x in (40, 240) for y in (50, 370)]; oval(c, 400, 360, 15, 15, fill(GOLD))
def mini(c, h, miss): oval(c, 60, 48, 40, 42, fill('#f0c39c')); c.drawPath(path((24, 96), (96, 96), (112, 240), (8, 240)), fill(h)); [oval(c, x, 46, 5, 6, fill(INK)) for x in (46, 74)]; (c.drawPath(path((46, 66), (60, 72), (74, 66), close=False, smooth=True), pen(INK, 5)) if miss else oval(c, 60, 70, 8, 10, fill('#7c2f2a')))
def mic(M, h, who, open_, u):
    """A narrator."""
    def m(c): rr(c, 85, 330, 50, 250, 12, fill('#3a3e48')); rr(c, 20, 556, 180, 30, 12, fill('#3a3e48')); rr(c, 20, 10, 180, 330, 88, fill(h)); [c.drawLine(28, y, 192, y, pen('#ffffff', 4, .28)) for y in range(60, 180, 24)]
    def f(c, op, sh):
        for x in (70, 150): (c.drawPath(path((x - 14, 212), (x, 220), (x + 14, 212), close=False, smooth=True), pen(INK, 7)) if sh else (oval(c, x, 212, 17, 19, fill('#fffaf0')), oval(c, x, 213, 8, 9, fill(INK))))
        if who == 'B': [oval(c, x, 212, 28, 27, pen('#23272f', 7)) for x in (70, 150)]; c.drawLine(98, 212, 122, 212, pen('#23272f', 7))
        else: c.drawPath(path((110, 254), (80, 246), (48, 262), (78, 274), (110, 264), (142, 274), (172, 262), (140, 246), smooth=True), fill('#3a2a20'))
        (oval(c, 110, 290, 20, 15, fill('#7c2f2a')) if op else c.drawPath(path((90, 286), (110, 293), (130, 286), close=False, smooth=True), pen(INK, 6)))
    sh = blink(u, 1 if who == 'A' else 2) == 'shut'; card(('mic', who), 2.2, 5.9, m, M, thick=.1); card(('micf', who, open_, sh), 2.2, 5.9, lambda c: f(c, open_, sh), M @ T(0, .04 if open_ else 0, .08), thick=.02, core=0.)
def doorway(s, u, o):
    c = s.cue; bar = c('barged') - .2; sw = c('swapped'); eig = s.line(1)[0]; you = s.line(2)[0]; hello = s.line(3)[0]; A = 1 - ease(u, eig - .4, eig); C = 1 - ease(u, you - .4, you)
    if A > 0:
        x = mix(-13, 0, ease(u, bar, bar + 1.6)) + .5 * math.sin(max(0, u - bar - 1.4) * .9) if u < sw + .3 else mix(.4, 15, ease(u, sw + .3, sw + 2.0)); k = pop(u, 1.2, o) * A; after = u > sw - .3
        person(up(-2.4, -1.6, k), 'm2' if after else 'm1', eyes='r', mouth='open' if (u * 3) % 1 < .5 and u < bar else 'smile', arms=((14, 6), (70 + 12 * math.sin(u * 3), 40)), scale=.96 if after else 1.04)
        person(up(2.5, -1.6, pop(u, 1.4, o) * A), 'p3', eyes='l', brow=.5 if bar < u < sw + 1 else 0, mouth='smile', arms=((24, 6) if u < bar else (14, 6), (30, 110)))
        if u < bar: card('map', 2.2, 1.6, lambda c: (rr(c, 0, 0, 220, 160, 6, fill('#e9ddb5')), c.drawPath(path((20, 130), (70, 60), (120, 100), (200, 24), close=False, smooth=True), pen(RED, 8)), c.drawLine(110, 0, 110, 160, pen('#c9b98a', 4))), up(0, -.9, pop(u, 1.6, o), y=2.0))
        if bar - .05 < u < sw + 2.1 and abs(x) < 13.5: X = up(x, .9, A, y=.25 + .10 * abs(math.sin(u * 7))); card('door', 4.4, 7.0, door_, X @ S(1.45, .92, 1), thick=.25); person(up(x - 4.4, .8, A, y=.08 * abs(math.sin(u * 7))), 'p2', eyes='r', arms=((14, 6), (62, 30)), brow=-.5, mouth='flat'); person(up(x + 4.4, .8, A, y=.08 * abs(math.sin(u * 7 + 1))), 'p5', eyes='r', arms=((62, 30), (14, 6)), brow=-.5, mouth='flat')
        label('Simons & Levin, 1998', up(-5.6, 3.9, pop(u, 1.9, o) * A, lean=-14), z=44)
    if u > eig - .05 and C > 0:
        for i in range(15): miss = i in (0, 2, 3, 6, 8, 9, 12, 13); hl = miss and u > eig + .5; card(('mini', i % 5, miss), 1.2, 2.4, lambda c, i=i, miss=miss: mini(c, (TEAL, RED, GOLD, PLUM, '#5b7b9a')[i % 5], miss), up(-7.0 + 1.0 * i, -.6 + .5 * (i % 2), pop(u, eig + .03 * i, o) * C, y=.7 * math.sin(math.pi * ramp(u, eig + .5 + .03 * i, eig + .9 + .03 * i)) * miss), tint=(1, 1, 1) if hl or u < eig + .5 else (.42, .42, .46))
        label('8 of 15 noticed nothing', up(0, 2.4, pop(u, eig + .7, o) * C, lean=-12), z=66, zh='十五人中八人毫无察觉', h=GOLD) if u > eig + .7 else None
    if u > you:
        b = talk(s, u, 'B'); a = talk(s, u, 'A'); mic(up(mix(3.0, 4.6, ease(u, s.line(5)[0], s.line(5)[0] + .8)), -1.2, pop(u, you, o)), '#7fb2d9', 'B', b, u); h = pop(u, hello - .25, o)
        if h > 0: mic(up(mix(-3.0, -4.6, ease(u, s.line(5)[0], s.line(5)[0] + .8)), -1.2, h), '#e5796a', 'A', a, u)
        if u > hello + 1.6: [label(t_, up(x * mix(1, 4.6 / 3, ease(u, s.line(5)[0], s.line(5)[0] + .8)), 1.9, pop(u, hello + 1.6, o), lean=-12), z=52, zh=z_, h=h_) for x, t_, z_, h_ in ((-3.0, 'narrator 1', '前半场', PINK), (3.0, 'narrator 2', '后半场', SKY))]
        if u > s.line(5)[0]: label('change deafness', up(0, -.6, pop(u, s.line(5)[0] + .8, o), lean=-20), z=60, zh='变化失聪', h=GOLD) if u > s.line(5)[0] + .8 else None
def door_cam(s): L = s.line; a = dict(eye=(0, 7.4, 21), target=(0, 3.5, -1), lens=.2); return [(1.0, {}), (2.6, a), (L(2)[0] - .3, a), (L(3)[0] - .2, dict(eye=(1.6, 6, 16.5), target=(1.4, 3.6, -1), lens=.24)), (L(3)[0] + .6, dict(eye=(0, 6.4, 17.5), target=(0, 3.5, -.8), lens=.24)), (s.dur - .8, dict(eye=(0, 6.8, 18), target=(0, 3.3, -.6), lens=.22)), (s.dur, {})]


# ---- 16 and 17 the end
def close(s, u, o):
    shut = s.line(2)[0]; q = 1 - ease(u, shut - .35, shut + .15); house(up(1.6, -2.8, pop(u, .75, o) * q), [1] * 16, u, .95); n = lambda w: s.cue(w)
    if q > .02: person(up(-5.2, .6, pop(u, 1.0, o) * q), 'you', eyes=blink(u, 1), brow=1 if u < s.line(1)[0] else 0, mouth='flat' if u < s.line(1)[0] else 'smile', arms=((14 + 34 * ease(u, n('everything'), n('everything') + .4) * (u < s.line(1)[0]), 40), (14 + 34 * ease(u, n('everything'), n('everything') + .4) * (u < s.line(1)[0]), 40)))
    e = s.line(3)[0]
    if u > shut + .9: a = ease(u, shut + 1.0, shut + 2.0); push = u > e - .2 and u < e + 1.6; person(T(mix(11, 6.9, a), .05 * abs(math.sin(u * 9)) * (a < 1), 7.6) @ S(.62), 'you', eyes='l' if a > .9 and u < e + 1.7 else 'c', brow=-1 if push else 1 if u > e + 1.6 else 0, mouth='flat' if push else 'o' if u < e else 'wry', nod=3 * math.sin(u * 40) * push, arms=((88, 4), (14, 6)) if push else ((14, 6), (14, 6)))
def close_open(s, u): shut = s.line(2)[0]; return 1 - ease(u, shut, shut + .75)
def close_cam(s): sh = s.line(2)[0]; return [(1.0, {}), (2.8, dict(eye=(0, 9.4, 21.5), target=(0, 4.2, -1), lens=.2)), (sh - .6, dict(eye=(0, 9, 20.6), target=(0, 4.2, -1), lens=.2)), (sh + .7, {}), (s.line(3)[0], {}), (s.dur, dict(eye=(1, 14.5, 26.5), target=(.6, 2.4, 0)))]
def credit(s, u, o):
    k = spring(u, .35, .8); base = 2 * TH + .06
    def t(c): rr(c, 0, 0, 860, 420, 24, fill(CREAM)); rr(c, 20, 20, 820, 380, 14, pen(RED, 7)); text(c, 'Uio & Claude', 430, 150, 104, RED, 'big'); text(c, 'Thanks for watching!', 430, 256, 74, INK, 'slab'); text(c, '感谢观看！', 430, 348, 76, '#b5472f', 'zh')
    card('thanks', 8.6, 4.2, t, T(0, base, .2) @ R('x', -90 + 84 * k)) if k > .01 else None
    m = s.dur - 2.4; person(T(6.9, 0, 7.6) @ S(.62), 'you', eyes='l' if u > m else blink(u, 1), brow=1 if u > m else 0, mouth='o' if u > m else 'smile', arms=((14, 6), (150 + 16 * math.sin(u * 7), 14)) if u < m - .2 else ((14, 6), (14, 6)))
def credit_cam(s): return [(0, dict(eye=(1, 14.5, 26.5), target=(.6, 2.4, 0))), (1.6, dict(eye=(0, 15, 28), target=(0, 3.2, -.4))), (s.dur, dict(eye=(0, 15.6, 28.8), target=(0, 3.0, -.4)))]


SCENES = {
    'words': dict(art=art('#f3e6c8', seed=3), fn=words, cam=words_cam, turn=False, open=lambda s, u: 0.),
    'title': dict(art=art('#8fc9c4', seed=4), fn=title, cam=title_cam, turn=False, fold=False, open=lambda s, u: ease(u, .05, 1.15)),
    'ruch': dict(art=art('#f2c65c', seed=5), fn=ruch, cam=ruch_cam), 'zimbardo': dict(art=art('#8dbfd6', seed=6), fn=zimbardo, cam=zim_cam), 'gerrig': dict(art=art('#ec9d86', seed=7), fn=gerrig, cam=gerrig_cam),
    'house': dict(art=art('#4f6a94', seed=8, ink='#f7ecd6', a=.2), fn=hou, cam=hou_cam), 'hat': dict(art=art('#9fd0b2', '4', 'Perception', '感觉与知觉', 9), fn=hat, cam=hat_cam), 'raccoon': dict(art=art('#e8b65e', '6', 'Learning', '学习', 10), fn=raccoon, cam=rac_cam),
    'test': dict(art=art('#b79ccb', '7', 'Memory', '记忆', 11), fn=test, cam=test_cam), 'crash': dict(art=art('#a8cbd8', '7', 'Memory', '记忆', 12), fn=crash, cam=crash_cam), 'asch': dict(art=art('#ec8f7c', '16', 'Social Psychology', '社会心理学', 13), fn=asch, cam=asch_cam),
    'prison': dict(art=art('#8b93a1', '16', 'Social Psychology', '社会心理学', 14), fn=prison, cam=prison_cam), 'check': dict(art=art('#a9cf9a', '2', 'Research Methods', '研究方法', 15), fn=check, cam=check_cam), 'reveal': dict(art=art('#a9cf9a', '2', 'Research Methods', '研究方法', 15), fn=reveal, own=True),
    'door': dict(art=art('#f0c069', '4', 'Perception', '感觉与知觉', 16), fn=doorway, cam=door_cam, turn=False, fold=False, open=lambda s, u: ease(u, .05, 1.1)), 'close': dict(art=art('#8fc9c4', seed=17), fn=close, cam=close_cam, open=close_open), 'credit': dict(art=art('#8fc9c4', seed=17), fn=credit, cam=credit_cam, turn=False, open=lambda s, u: 0.),
}

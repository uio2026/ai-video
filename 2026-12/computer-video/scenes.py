"""The sixteen shots. Each takes (shot, seconds since it began, seconds since the film began) and returns a picture (BGRA)."""
import math
from functools import lru_cache
import cv2, numpy as np, skia
import city as C
from city import *
SCENES = {}; PI = math.pi
def scene(f): SCENES[f.__name__] = f; return f
def fade(a, b, k): return a if k <= 0 else b if k >= 1 else cv2.addWeighted(a, 1 - k, b, k, 0)
SKIN = (.74, .52, .33); LEAF = (.32, .58, .52); SAND = (.80, .66, .46); SLATE = (.22, .27, .36)
def ground(S, col=CLAY, y=0., r=90.): S.box(0, y - 1, 0, r, 1, r, col, 0, .02)
def on(t, a, b=1e9, f=.12): return ramp(t, a, a + f) * (1 - ramp(t, b, b + f))


# ---------- things that come back ----------
def finger(S, x, y, z, k=1.):
    """A wooden finger whose tip is at x, y, z."""
    a = .62; L = .62 * k; S.box(x, y + .13 * k + math.sin(a) * L, z + math.cos(a) * L, .135 * k, .135 * k, L + .14 * k, SKIN, 0, .13 * k, 0, True, -a); S.box(x, y + .13 * k + math.sin(a) * L * 2.9, z + math.cos(a) * L * 2.9, .15 * k, .15 * k, L * .9, SKIN, 0, .14 * k, 0, True, -a); S.box(x, y + .13 * k + math.sin(a) * L * 1.94, z + math.cos(a) * L * 1.94, .15 * k, .15 * k, .15 * k, WOOD, 0, .14 * k, 0, True)
def mouse(S, x, z, press, lift=0.):
    S.box(x, .20, z, .40, .19, .64, WHITE, 0, .17, 0, True); S.box(x - .19, .37 - .035 * press, z - .30, .175, .04, .27, (.86, .84, .82), .5 * press, .04, 0, True); S.box(x + .19, .37, z - .30, .175, .04, .27, (.86, .84, .82), 0, .04, 0, True); S.box(x, .40, z - .34, .035, .06, .10, INK, 0, .035, 0, True); finger(S, x - .19, .41 - .035 * press + lift, z - .36)
CABLE = [(2.4, .04, .55), (2.4, .04, -2.7), (-3.9, .04, -2.7), (-3.9, .04, -2.5)]
def desk(S, press=0., lift=0., signal=0., glow=.35):
    ground(S, (.50, .66, .66)); S.on(0, 0, -2.6, .9, .05, .55, STEEL, 0, .05); S.on(0, 0, -2.75, .13, .55, .10, STEEL, 0, .05); S.box(0, 1.95, -2.6, 2.75, 1.60, .10, SLATE, 0, .08); S.box(0, 1.95, -2.49, 2.60, 1.46, .02, (.86, .92, .96), glow, .02); mouse(S, 2.4, 1.2, press, lift)
    S.wire(CABLE, (0, signal), .04); S.on(-3.9, 0, -1.5, .85, .55, 1.05, WHITE, 0, .08); [S.box(-3.9 + .12 * i, .55, -.445, .03, .32, .02, SLATE, 0, .01) for i in range(-5, 6)]; S.box(-3.25, .92, -.44, .05, .05, .02, ONE, 2., .02)
SCREEN = ((-2.60, 3.41, -2.465), (5.2, 0, 0), (0, -2.92, 0))
def window(p, a=1., pushed=False, done=0.):
    """What is on the monitor: a page of 1040 by 584."""
    c = p.c; c.drawRect(skia.Rect.MakeWH(1040, 584), P((206, 226, 236), a)); c.drawRoundRect(skia.Rect.MakeXYWH(170, 70, 700, 440), 22, 22, P((250, 248, 242), a)); c.drawRoundRect(skia.Rect.MakeXYWH(170, 70, 700, 62), 22, 22, P(NAVY, a)); [c.drawCircle(204 + 32 * i, 101, 9, P(q, a)) for i, q in enumerate(((236, 98, 84), (244, 190, 70), (110, 190, 130)))]
    if done < .5: p.two('Do you want to see it?', '想看看吗？', 520, 232, 44, a, 'body', glow=0); c.drawRoundRect(skia.Rect.MakeXYWH(380, 340 + 6 * pushed, 280, 104), 26, 26, P(HOT, a)); p.two('Yes', '想', 520, 386 + 6 * pushed, 42, a, 'body', CREAM, glow=0, zk=.70)
    else: c.drawRoundRect(skia.Rect.MakeXYWH(415, 190, 210, 210), 44, 44, P((250, 190, 40), a)); [c.drawRoundRect(skia.Rect.MakeXYWH(470 + 72 * i, 250, 26, 56), 12, 12, P(NAVY, a)) for i in (0, 1)]; p.two('Hello.', '你好。', 520, 448, 40, a, 'body', glow=0, zk=.7)
    if done < .5: q = skia.Path(); q.addPoly([skia.Point(*z) for z in ((560, 398), (560, 446), (572, 435), (581, 454), (590, 450), (581, 431), (597, 431))], True); c.drawPath(q, P((255, 255, 255), a, 6)); c.drawPath(q, P((10, 10, 10), a))
def bottle(S, x, z, k=1., y=0.): S.on(x, y, z, .16 * k, .27 * k, .16 * k, (.95, .95, .93), 0, .07 * k, 0, True); S.on(x, y + .48 * k, z, .075 * k, .13 * k, .075 * k, (.95, .95, .93), 0, .06 * k, 0, True); S.on(x, y + .70 * k, z, .09 * k, .045 * k, .09 * k, BLUE, 0, .03 * k, 0, True); S.on(x, y + .20 * k, z, .165 * k, .10 * k, .165 * k, BLUE, 0, .05 * k, 0, True)
@lru_cache(4)
def town(n=70, seed=3, gap=.9):
    """Rows of numbers for a city: houses, and roads that are lit here and there."""
    r = np.random.default_rng(seed); A = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if i % 5 == 0 or j % 4 == 0: continue
            d = r.random(); h = .12 + 1.1 * r.random() ** 3 + (1.2 * r.random() if (i // 5 * 7 + j // 4 * 3) % 11 == 0 else 0); c = mix(WHITE, CLAY, r.random()) if d < .9 else mix(LEAF, WHITE, .4); A.append((i * gap, h / 2, j * gap, 0, .37 * gap * (.75 + .25 * r.random()), h / 2, .37 * gap * (.75 + .25 * r.random()), .035, *c, 0, 0, 0))
    return np.array(A, 'f4')
def traffic(S, t, n=60, gap=.9, w=.075, dens=.6, seed=5, y=.03, rows=(4, 5), span=26, power=1.):
    """Pulses that run along the roads of the city."""
    for i in range(-n, n + 1):
        for ax, m in ((0, rows[0]), (1, rows[1])):
            if i % m or rnd(i, ax, seed) > dens: continue
            v = (2.5 + 4 * rnd(i, ax, seed, 1)) * (1 if rnd(i, ax, seed, 2) < .5 else -1); L = n * gap
            for q in range(4):
                c = ((t * v * .8 + q * L / 2 + 40 * rnd(i, ax, 9)) % (2 * L)) - L; l = 1.2 + 3 * rnd(i, q, 4); S.box(*((c, y, i * gap) if ax == 0 else (i * gap, y, c)), *((l, w * .6, w) if ax == 0 else (w, w * .6, l)), ONE, 1.9 * power, w * .5)
def roads(S, n=60, gap=.9, rows=(4, 5), w=.07):
    for i in range(-n, n + 1):
        if i % rows[0] == 0: S.box(0, .01, i * gap, n * gap, .012, w, ZERO, 0, .01)
        if i % rows[1] == 0: S.box(i * gap, .01, 0, w, .012, n * gap, ZERO, 0, .01)


@scene
def click(s, u, t):
    L = [s.line(i) for i in range(6)]; S = Scene(); press = ease(u, 1.5, 1.62); m = L[3][1] + .15; back = m + 1.0; hop = ramp(u, L[2][0] - .7, L[2][0] + .1); desk(S, press, signal=0); r = 0.; x, z, y, yaw, look = .9, .1, 0., .35, 0.
    if hop <= 0: x = 99
    elif hop < 1: x, z, y = lerp(-1.1, .9, hop), lerp(-1.9, .1, hop), 1.5 * math.sin(PI * hop) + .3 * (1 - hop); yaw = .9
    if m < u < m + .55: k = (u - m) / .55; x, r, yaw = .9 + 12 * k * k, 1., PI / 2
    elif m + .55 <= u < back: x = 99
    elif back <= u < back + .45: k = 1 - (u - back) / .45; x, r, yaw = .9 + 12 * k * k, 1., -PI / 2
    if u > back + .45: yaw = .25
    if x < 90: S.idiot(x, y, z, yaw, 1.25, r, t, look=.05 * math.sin(u * 1.3))
    n = int(clamp((u - back - .40) / .07, 0, 6)) if u > back else 0
    for i in range(n): bottle(S, -2.55 + .5 * i, 1.75 + .10 * math.sin(i * 2), 1.15, 1.2 * (1 - ramp(u, back + .40 + .07 * i, back + .58 + .07 * i)) ** 2)
    e = ease(u, L[4][0] + 1.2, L[4][0] + 1.6)
    if e > 0: S.on(-3.3, 0, 1.9, .55 * e, .07, .38 * e, (.62, .66, .60), 0, .06, .2, True); [S.box(-3.3 + (-.33 + .33 * i), .24 * e, 1.9 + (-.16 + .32 * j) - .06 * (i - 1), .12 * e, .15 * e, .12 * e, (.93, .84, .72), 0, .12, 0, True) for i in range(3) for j in range(2)]
    e_, a_ = path(u, (0, (4.0, 1.5, 3.3)), (3.0, (3.9, 1.7, 4.0)), (L[1][1], (2.2, 2.3, 7.4)), (L[2][0], (1.2, 2.1, 7.6)), (L[2][1], (.6, 1.7, 5.4)), (L[3][1], (.2, 2.0, 7.2)), (L[4][1], (-.6, 2.0, 7.0)), (s.cap(5, 1) + .5, (-.8, 2.3, 7.6)), (s.cap(5, 2), (-1.4, 2.0, 5.6)), (33.7, (-3.2, 3.1, 3.0))), path(u, (0, (2.35, .35, .9)), (3.0, (2.0, .5, .5)), (L[1][1], (.5, 1.2, -.8)), (L[2][1], (.2, .7, .4)), (L[3][1], (.1, .9, .3)), (L[4][1], (-.9, .8, .9)), (s.cap(5, 2), (-.6, .7, .6)), (33.7, (-3.9, .8, -1.0)))
    im = shoot(S, (e_, a_, 36), 'day', ap=7, area=9); p = Pen(im); hide = u > m - .1 or L[2][0] - .7 < u   # the idiot stands before the screen
    def note(q): q.c.drawRect(skia.Rect.MakeWH(1040, 584), P((206, 226, 236))); q.two('Do you want to see it?', '想看看吗？', 520, 130, 1, 0); k3 = u < m + .1; q.two('1 milk.' if k3 else 'Wait here.', '一瓶牛奶。' if k3 else '在这儿等着。', 520, 170 if k3 else 270, 84, ease(u, L[3][0], L[3][0] + .2) if k3 else ease(u, L[4][0] + .9, L[4][0] + 1.2), glow=0); q.two('If eggs: 6.', '有鸡蛋：六个。', 520, 390, 84, k3 * ease(u, s.cap(3, 1), s.cap(3, 1) + .2), glow=0)
    p.plane(*SCREEN, 1040, 584, (lambda q: window(q, 1, press > .5)) if u < L[2][0] - .7 else note)
    k = ramp(u, L[1][0] + 1.2, s.cap(1, 2) - .3)
    if L[1][0] + .6 < u < L[2][0]: a = bump(u, L[1][0] + .8, L[1][1] + .6, .3); v = int(1.6e9 * k ** 2.2); p.plane((-2.15, .012, -1.0), (3.8, 0, 0), (0, 0, 1.6), 1000, 420, lambda q: (q.text(f'{v:,}', 500, 190, 128, a, 'big', NAVY), q.two('instructions, while the button is down', '条指令，按钮还没松开', 500, 270, 46, a, 'body', glow=0, zk=.9)))
    h = project((x, y + 1.06, z)) if x < 90 else None; q = s.cap(2, 1)
    if h: p.chip('the idiot', '傻瓜', h[0] + 230, h[1] - 90, 44, bump(u, L[2][0] + .5, L[3][0] - .3, .2), tail=(h[0], h[1]))
    p.chip('Waiting.', '等着呢。', *(h[0] + 190, h[1] - 60) if h else (0, 0), 40, bump(u, s.cap(5, 2) + .7, 33.6, .2), tail=h) if h else None
    return p.im


@scene
def title(s, u, t):
    S = Scene(); ground(S, (.46, .63, .62)); S.many(town()); roads(S); traffic(S, t); x = -9 + 4.2 * u; S.idiot(x, .02, 3.6, PI / 2, 1.5, 1., t); im = shoot(S, (path(u, (0, (0, 11, 15)), (6, (0, 8.6, 13.4))), (0, .4, 1.6), 38), 'day', ap=6, area=17, focus=11); p = Pen(im); a = ease(u, .3, .8); p.text('A Very Fast', 960, 300, 130, a, 'big', CREAM, glow=1, gcol=NAVY); p.text('Idiot', 960, 480, 200, a, 'big', (255, 196, 40), glow=1, gcol=NAVY); p.text('飞快的傻瓜', 960, 600, 84, ease(u, .7, 1.2), 'zh', CREAM, sp=10, glow=1, gcol=NAVY); return p.im


@lru_cache(1)
def board():
    r = np.random.default_rng(4); A, B = [], []
    for _ in range(150):
        x, z = r.uniform(-9, 9), r.uniform(-7, 7); w, d, h = r.choice([.12, .2, .35, .5]), r.choice([.12, .25, .4]), r.uniform(.06, .3)
        if abs(x) < 2.3 and abs(z) < 2.3 or any(abs(x - q[0]) < w + q[4] + .1 and abs(z - q[2]) < d + q[6] + .1 for q in A): continue
        A.append((x, h, z, 0, w, h, d, .03, *(INK if r.random() < .5 else STEEL if r.random() < .5 else (.72, .60, .36)), 0, 0, 0))
    for i in range(-14, 15):                                   # roads that leave the chip on every side and turn once
        for q in range(4): a, L = i * .13, 2.6 + 1.6 * r.random() + abs(i) * .12; b = a + np.sign(i or 1) * r.uniform(.3, 2.4); P_ = [(a, -1.8), (a, -L), (b, -L), (b, -8.)]; B.append([((-1) ** (q > 1) * (x if q % 2 == 0 else z), (-1) ** (q in (1, 2)) * (z if q % 2 == 0 else x)) for x, z in P_])
    return np.array(A, 'f4'), B
def field(S, t, n=26, k=0.):
    """Rows and rows of the same small switch."""
    A = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1): f = float(rnd(i, j, int(t * 3 + rnd(i, j) * 9)) < .45) * (1 - k); x, z = i * 1.0, j * .8; A += [(x - .26, .10, z, 0, .16, .10, .22, .03, *CLAY, 0, 0, 0), (x + .26, .10, z, 0, .16, .10, .22, .03, *CLAY, 0, 0, 0), (x, .27, z, 0, .11, .05, .30, .03, *mix(ZERO, ONE, f), 1.7 * f, 0, 0), (x, .11, z, 0, .12, .03, .10, .02, *mix(SLATE, ONE, f), 1.5 * f, 0, 0)]
    S.many(np.array(A, 'f4'))
@scene
def dive(s, u, t):
    L = [s.line(i) for i in range(4)]; c1, c2 = s.cap(1, 1) - .4, L[3][0] - .7
    def one():
        S = Scene(); ground(S, (.16, .42, .36)); A, B = board(); S.many(A); S.on(0, 0, 0, 1.85, .10, 1.85, INK, 0, .04); S.on(0, .2, 0, 1.35, .09, 1.35, STEEL, 0, .05)
        for i, b in enumerate(B): S.wire(b, 0., .028, .02, .012, (.45, .62, .42))
        for i, b in enumerate(B):
            if rnd(i, 8) < .5: k = (t * (.3 + .4 * rnd(i, 6)) + rnd(i)) % 1; q = [math.dist(x, y) for x, y in zip(b, b[1:])]; T = sum(q); d = k * T; j = 0
            else: continue
            while j < 2 and d > q[j]: d -= q[j]; j += 1
            x, z = (lerp(m, n, d / q[j]) for m, n in zip(b[j], b[j + 1])); S.box(x, .05, z, .07, .035, .07, ONE, 2.2, .03)
        lid = out(u, .1, 1.7)
        if lid < 1: S.box(-16 * lid, 5.2, 0, 9, .1, 8, WHITE, 0, .08)
        return shoot(S, (path(u, (0, (0, 13.5, 8.5)), (3.4, (2.2, 7.5, 8.0)), (L[1][0], (.6, 5.4, 4.6)), (c1 + .5, (0, 1.6, .7))), path(u, (0, (0, 0, .5)), (c1 + .5, (0, .3, 0))), 40), 'day', ap=6, area=12)
    def two():
        S = Scene(); ground(S, (.46, .60, .62)); S.many(town()); roads(S); traffic(S, t); k = u - c1; return shoot(S, (path(k, (0, (0, 34, 13)), (3.2, (3, 11, 17)), (c2 - c1, (-1, 4.2, 9))), path(k, (0, (0, 0, 0)), (c2 - c1, (0, .3, -1))), 40), hour('day', 'late', ease(k, 1, 7)), ap=7, area=24)
    def three():
        S = Scene(); ground(S, SLATE); field(S, t); k = u - c2; return shoot(S, (path(k, (0, (3.5, 6.5, 9)), (5.4, (.25, 1.5, 1.7))), path(k, (0, (0, 0, 0)), (5.4, (0, .15, 0))), 38), hour('dusk', 'night', ease(k, 0, 4)), ap=9, area=10)
    im = one() if u < c1 else two() if u < c2 else three()
    if c1 <= u < c1 + .4: im = fade(one(), im, (u - c1) / .4)
    if c2 <= u < c2 + .4: im = fade(two(), im, (u - c2) / .4)
    p = Pen(im); a = bump(u, L[2][0], c2 - .1, .3); q = s.cap(2, 1); p.text('28,000,000,000', 960, 170, 118, a, 'big', NAVY, glow=.9); p.chip(f'counted: {max(0, int((u - q) / .55)):,}', f'数到：{max(0, int((u - q) / .55)):,}', 560, 300, 44, bump(u, q, c2 - .1, .2)); p.chip('time left: 887 years', '还需要：887年', 1330, 300, 44, bump(u, s.cap(2, 2), c2 - .1, .2), HOT); p.chip('the main board', '主板', 960, 170, 50, bump(u, .9, L[0][1] + .3, .25)); p.chip('the chip', '芯片', 960, 170, 50, bump(u, L[1][0], c1 - .1, .2)); return p.im


def trans(S, x, z, k, o, y=0., thru=None):
    """A transistor: two shores, a gap, and a gate above it. o is the charge on the gate; thru is how much current runs."""
    th = o if thru is None else thru; S.on(x, y, z, 1.75 * k, .12 * k, 1.0 * k, SLATE, 0, .05 * k); S.on(x - 1.05 * k, y + .24 * k, z, .55 * k, .22 * k, .62 * k, CLAY, 0, .08 * k, 0, k > .6); S.on(x + 1.05 * k, y + .24 * k, z, .55 * k, .22 * k, .62 * k, CLAY, 0, .08 * k, 0, k > .6)
    S.box(x, y + .42 * k, z, .52 * k, .09 * k, .36 * k, mix((.10, .12, .17), ONE, o), 1.5 * o, .04 * k); S.on(x, y + .84 * k, z, .42 * k, .13 * k, .80 * k, mix((.45, .55, .66), ONE, o), 1.4 * o, .08 * k, 0, k > .6)
def flow(S, x, z, k, th, u, y=0.):
    for i in range(16):
        f = (i / 16 + u * .35 * (th > .5)) % 1 if th > .5 else (i * .618) % .36; xx = x + k * lerp(-1.5, 1.5, f); h = .80 if abs(xx - x) > .5 * k else .66; j = 0 if th > .5 else .05 * math.sin(u * 7 + i * 3)
        if th > .5 or f < .35: S.ball(xx, y + h * k, z + k * (.30 * math.sin(i * 2.4) + j), .065 * k, (.55, .80, 1.), 1.6)
@scene
def switch(s, u, t):
    L = [s.line(i) for i in range(5)]; c, d = s.cue('sand') - .3, L[4][0] - .4; go, no = s.cap(2, 1) - .1, s.cap(2, 3) - .1
    if u < c:
        S = Scene(); ground(S, (.13, .17, .26)); o = ramp(u, go - .5, go) * (1 - ramp(u, no - .25, no)) if u < L[3][0] else float(int((u - L[3][0]) / .55) % 2 == 0); trans(S, 0, 0, 1., o); flow(S, 0, 0, 1., o, u); S.wire([(0, 1.0, -.8), (0, 1.0, -9)], o, .09, em=1.6); S.wire([(-1.6, .5, 0), (-12, .5, 0)], .55, .09); S.wire([(1.6, .5, 0), (12, .5, 0)], o * .9, .09)
        im = shoot(S, (path(u, (0, (.4, 2.3, 4.4)), (L[1][0], (1.6, 2.2, 5.6)), (c, (-1.4, 2.4, 5.2))), (0, .55, 0), 38), 'night', ap=8, area=7); p = Pen(im); a = bump(u, L[0][0], L[1][0] - .2, .25); p.chip('transistor', '晶体管', 960, 170, 60, a, CREAM, NAVY); q = project((0, .5, .35)); p.chip('the gap', '缺口', q[0] + 20, q[1] + 230, 44, bump(u, s.cap(1, 1), L[2][0] - .1, .2), CREAM, NAVY, q); q = project((0, 1.12, 0)); p.chip('the gate', '栅极', q[0] + 330, q[1] - 110, 44, bump(u, L[2][0] + .5, go - .3, .2), CREAM, NAVY, q); p.two('ON', '开', 960, 210, 130, bump(u, go, no - .3, .08), 'big', (255, 140, 60)); p.two('OFF', '关', 960, 210, 130, bump(u, no, L[3][0] + .1, .08), 'big', (150, 176, 210)); return p.im
    if u < d:
        S = Scene(); ground(S, (.30, .36, .46)); k = ease(u, s.cue('cleaned') - .3, s.cue('cleaned') + 1.2); m = 0; bad = None; w = ease(u, s.cue('wrong') - 1.0, s.cue('wrong') - .6)
        for i in range(13):
            for j in range(9):
                for h in range(5):
                    r_, a = 3.0 * math.sqrt(rnd(i, j, h)), 6.28 * rnd(j, h, i, 1); hh = (3.0 - r_) * .55 * rnd(h, i, j, 2); A = (r_ * math.cos(a), .15 + hh, r_ * math.sin(a) * .8); B = ((i - 6) * .5, .3 + h * .46, (j - 4) * .5); x, y, z = (lerp(p_, q_, k) for p_, q_ in zip(A, B)); it = (i, j, h) == (8, 8, 3); c_ = mix(mix(SAND, (.55, .40, .24), rnd(i, j, h, 5)), (.50, .60, .74), k); S.ball(x, y, z, lerp(.13, .19, k) * (1 + .35 * w * it), mix(c_, PINK, w * it), 1.2 * w * it); bad = (x, y, z) if it else bad
        im = shoot(S, (path(u, (c, (2.6, 2.8, 7.4)), (d, (1.2, 2.2, 6.6))), (0, 1.0, 0), 38), 'dusk', ap=7, area=7); p = Pen(im); p.chip('sand', '沙子', 960, 160, 56, bump(u, c + .1, s.cue('cleaned') - .2, .2), CREAM, NAVY); q = project(bad); p.chip('1 in 1,000,000,000', '十亿分之一', q[0] + 260, q[1] - 170, 50, w * (1 - ease(u, d - .3, d)), HOT, CREAM, q); return p.im
    S = Scene(); ground(S, (.13, .17, .26)); w = s.cue('press') - .35; f = s.cap(4, 1); x0 = -7.2
    for i in range(7): o = ramp(u, w + .32 * i, w + .32 * i + .12); x = x0 + 2.75 * i; trans(S, x, 0, .72, o); flow(S, x, 0, .72, o, u + i); S.wire([(x + 1.1, .60, 0), (x + 1.37, .60, 0), (x + 1.37, .60, -1.1), (x + 2.75, .60, -1.1), (x + 2.75, .60, -.5)], (0, ramp(u, w + .32 * i + .10, w + .32 * i + .32)), .06)
    if u < w + .6: k = ease(u, d, d + .7); finger(S, x0, .72 + .1 * (1 - ramp(u, w - .2, w)) + 1.6 * (1 - k) + 4 * ramp(u, f - .1, f + .5), .30, .9)
    im = shoot(S, (path(u, (d, (x0 + 1.6, 2.4, 4.4)), (w, (x0 + 2.6, 2.4, 5.6)), (w + 2.2, (6.0, 3.0, 7.0))), path(u, (d, (x0 + .2, .7, 0)), (w, (x0 + 1.6, .6, 0)), (w + 2.2, (3.8, .4, 0))), 38), 'night', ap=8, area=11); p = Pen(im); p.chip('no finger needed', '不用手指', 960, 170, 54, bump(u, f, w - .1, .2), CREAM, NAVY); return p.im


def nand(a, b): return 1. - a * b
def house(S, x, z, k, a, b, o, col=WHITE, name=None):
    """A gate as a small building: two lamps where the wires come in, one where they leave."""
    S.on(x, 0, z, .62 * k, .36 * k, .52 * k, col, 0, .07, 0, True); S.on(x, .72 * k, z, .46 * k, .05 * k, .38 * k, mix(SLATE, ONE, o), 1.3 * o, .04, 0, True); [S.lamp(x - .84 * k, 0, z + q * k, v, .10 * k) for q, v in ((-.28, a), (.28, b))]; S.lamp(x + .84 * k, 0, z, o, .10 * k)
def lampword(p, q, v, a=1.): p.text(str(int(v > .5)), q[0], q[1] - 34, 46, a, 'mono', HOT if v > .5 else NAVY, glow=.9)
@scene
def gate(s, u, t):
    L = [s.line(i) for i in range(4)]; hr = hour('dusk', 'dawn', ease(u, 0, 14)); c, d = L[2][0] - .4, L[3][0] - .4
    if u < c:
        S = Scene(); ground(S, (.36, .42, .54)); dk = s.cue('dark') - .5; K = [(0, (0, 0)), (1.6, (1, 0)), (dk - 1.7, (0, 1)), (dk, (1, 1)), (L[1][0] + 1.2, (0, 1)), (L[1][0] + 2.4, (1, 1)), (L[1][0] + 3.6, (0, 0)), (L[1][0] + 4.6, (1, 1))]; j = max(i for i, q in enumerate(K) if u >= q[0]); f = ramp(u, K[j][0], K[j][0] + .15); A, B = (lerp(K[j - 1][1][i] if j else 0, K[j][1][i], f) for i in (0, 1)); o = nand(A, B)
        trans(S, -1.6, 0, .8, A, thru=A); trans(S, 1.6, 0, .8, B, thru=B); S.wire([(-7, .4, 0), (-2.8, .4, 0)], 0, .07, dead=INK); S.wire([(-.3, .4, 0), (.3, .4, 0)], nand(A, 1) * B * .0 + (1 - A) * B, .07); S.wire([(2.9, .4, 0), (5.2, .4, 0)], o, .07); S.lamp(5.6, 0, 0, o, .42); S.wire([(3.9, .4, 0), (3.9, .4, -3)], 1., .05)
        for x, v in ((-1.6, A), (1.6, B)): S.wire([(x, .80, .6), (x, .80, 1.7), (x, .1, 1.7), (x, .1, 2.6)], v, .06); S.lamp(x, 0, 2.9, v, .24)
        im = shoot(S, (path(u, (0, (-1, 4.2, 9.4)), (c, (1.4, 3.9, 8.8))), (1.0, .4, .7), 40), hr, ap=6, area=10); p = Pen(im); [lampword(p, project((x, .62, 2.9)), v) for x, v in ((-1.6, A), (1.6, B))]; q = project((5.6, 1.0, 0)); lampword(p, (q[0], q[1] - 10), o); p.two('not both', '不能两个都是', 760, 190, 104, bump(u, L[1][0], c - .1, .15), 'big'); p.chip('NAND', '与非门', 1420, 190, 60, bump(u, s.cue('nand') - .1, c - .1, .2), HOT); return p.im
    if u < d:
        S = Scene(); ground(S, (.46, .52, .60)); j = int((u - c) / .85) % 4; A, B = (float(q) for q in ((0, 0), (1, 0), (0, 1), (1, 1))[j]); z1, z2 = 1.7, -1.7; w2 = u > s.cap(2, 0) + 1.2; n1 = nand(A, B); an = nand(n1, n1)
        house(S, -3.2, z1, .9, A, B, n1); S.wire([(-2.4, z1), (-1.1, z1)], n1); house(S, -.2, z1, .9, n1, n1, an); S.wire([(.6, z1), (2.4, z1)], an); S.lamp(2.8, 0, z1, an, .32); na, nb = nand(A, A), nand(B, B); orr = nand(na, nb); house(S, -3.2, z2 - .85, .9, A, A, na); house(S, -3.2, z2 + .85, .9, B, B, nb); S.wire([(-2.4, z2 - .85), (-1.6, z2 - .85), (-1.6, z2 - .25), (-1.1, z2 - .25)], na); S.wire([(-2.4, z2 + .85), (-1.6, z2 + .85), (-1.6, z2 + .25), (-1.1, z2 + .25)], nb); house(S, -.2, z2, .9, na, nb, orr); S.wire([(.6, z2), (2.4, z2)], orr); S.lamp(2.8, 0, z2, orr, .32)
        im = shoot(S, (path(u, (c, (-.6, 6.4, 8.0)), (d, (.4, 5.8, 7.6))), (-.1, .1, .1), 40), hour('dawn', 'day', ease(u, c, d) * .5), ap=5, area=9); p = Pen(im)
        for (x, z), v in (((-4.0, z1 - .25), A), ((-4.0, z1 + .25), B), ((-4.0, z2 - .85), A), ((-4.0, z2 + .85), B)): q = project((x - .35, 0, z)); p.text(str(int(v)), q[0] - 14, q[1] + 14, 42, 1, 'mono', HOT if v else NAVY, glow=.8)
        for z, en, zh, a in ((z1, 'AND', '与', ease(u, c + .6, c + .9)), (z2, 'OR', '或', ease(u, s.cue('three') - .1, s.cue('three') + .2))): q = project((4.0, .3, z)); p.two(en, zh, q[0] + 40, q[1], 74, a, 'big')
        return p.im
    S = Scene(); ground(S, (.50, .66, .66)); k = out(u, d, d + .7); S.box(0, .06 + 3 * (1 - k), 0, 2.05, .035, 2.7, (.97, .95, .90), 0, .02, .10); [S.box(-3.4 + .0 * i, .16, -1.8 + 1.2 * i, .5, .16, .4, WOOD, 0, .05) or S.box(-3.4, .42 + .05 * math.sin(t * 9 + i), -1.8 + 1.2 * i, .36, .05, .12, (.75, .55, .25), 0, .03, 0, False, 0, .12 * (int(t * 2 + i) % 2)) for i in range(4)]; S.box(3.0, .1, .4, .07, .07, 1.3, (.85, .30, .15), 0, .06, .5, True)
    im = shoot(S, (path(u, (d, (.6, 6.2, 4.6)), (32, (-.5, 6.0, 4.6))), (0, 0, .55), 40), hour('dawn', 'day', .6), ap=5, area=7); p = Pen(im); ca, sa = math.cos(.10), math.sin(.10); at = lambda x, z: (x * ca + z * sa, .10, -x * sa + z * ca)
    def page(q): q.text('1937', 400, 170, 130, 1, 'big', NAVY); q.text('Switches', 400, 330, 74, 1, 'head', NAVY); q.text('can do logic', 400, 415, 74, 1, 'head', NAVY); q.text('开关可以做逻辑', 400, 510, 66, 1, 'zh', NAVY); [q.c.drawLine(110, 590 + 44 * i, 690 - (180 if i == 6 else 40 * (i % 3)), 590 + 44 * i, P(NAVY, .35, 7)) for i in range(9)]; a = ramp(u, s.cue('homework') - .1, s.cue('homework') + .12); q.c.save(); q.c.translate(560, 640); q.c.rotate(-12); q.c.scale(2 - a, 2 - a); q.c.drawRoundRect(skia.Rect.MakeXYWH(-190, -80, 380, 150), 20, 20, P(HOT, a, 10)); q.two('HANDED IN', '已交作业', 0, -8, 52, a, 'head', HOT, glow=0, zk=.8); q.c.restore()
    if k > .97: o = np.array(at(-2.0, -2.65)); p.plane(o, np.array(at(2.0, -2.65)) - o, np.array(at(-2.0, 2.65)) - o, 800, 1060, page)
    return p.im


def bits(n, k=8): return [n >> i & 1 for i in range(k)]
def adder(a, b, time):
    """Eight full adders in a row. Each one has to wait for the carry of the one before; time counts in stages."""
    A, B = bits(a), bits(b); c, S_, C_ = 0, [], []
    for i in range(8):
        real = A[i] ^ B[i] ^ c; early = A[i] ^ B[i]; done = time >= i + 1; S_.append(real if done else early if time > 0 else 0); c = A[i] & B[i] | c & (A[i] ^ B[i]); C_.append(c if done else 0)
    return A, B, S_, C_
@scene
def add(s, u, t):
    L = [s.line(i) for i in range(4)]; c, d = L[2][0] - .4, L[3][0] - .3
    if u < c:
        S = Scene(); ground(S, (.62, .66, .62)); q = [(L[1][0], 0, 0), (s.cue('one') if False else L[1][0] + 1.9, 1, 0), (s.cap(1, 1), 1, 1)]; v = float(int(u / .7) % 2)
        if u < L[1][0] - .3: S.lamp(-1.1, 0, 0, 0., .62); S.lamp(1.1, 0, 0, 1., .62); im = shoot(S, (path(u, (0, (-.7, 2.3, 6.9)), (7, (.7, 2.1, 5.9))), (0, .7, 0), 36), hour('dawn', 'day', .7), ap=6, area=6); p = Pen(im); [p.text(k, project((x, 0, .9))[0], 800, 150, ease(u, c_, c_ + .2), 'big', col, glow=.8) for k, x, c_, col in (('0', -1.1, .5, NAVY), ('1', 1.1, .9, HOT))]; p.two('two fingers', '两根手指', 960, 180, 70, bump(u, .5, s.cap(0, 1) + .2, .2)); return p.im
        for i, (c_, a, b) in enumerate(q):
            k = out(u, c_ - .3, c_ + .1); z = (i - 1) * 1.95
            if k > 0:
                y = 2 * (1 - k); e = u > c_ + .7; S.lamp(-3.0, y, z, a, .34); S.lamp(-1.0, y, z, b, .36); S.lamp(2.9, y + 1.6 * (1 - out(u, c_ + .55, c_ + .8)), z, float((a + b) % 2), .36) if u > c_ + .55 else None
                if i == 2 and u > s.cap(1, 2) - .1: S.lamp(1.5, 1.6 * (1 - out(u, s.cap(1, 2) - .1, s.cap(1, 2) + .15)), z, 1., .36)
        im = shoot(S, (path(u, (5.5, (-.5, 7.7, 6.3)), (13, (.5, 7.5, 5.8))), (0, .1, .45), 36), hour('dawn', 'day', .8), ap=4, area=7); p = Pen(im)
        for i, (c_, a, b) in enumerate(q): z = (i - 1) * 1.95; w = ease(u, c_, c_ + .2); [p.text(tx, *project((x, .45, z + .28))[:2], 90, w, 'big', glow=.8) for tx, x in (('+', -2.0), ('=', .3))]; [p.text(str(v), project((x, 0, z))[0], project((x, 0, z + .72))[1], 50, w * o, 'mono', HOT if v else NAVY, glow=.9) for v, x, o in ((a, -3.0, 1), (b, -1.0, 1), ((a + b) % 2, 2.9, u > c_ + .7), *(((1, 1.5, u > s.cap(1, 2)),) if i == 2 else ()))]
        q = project((1.5, 1.0, 1.95)); p.chip('carry', '进位', q[0], q[1] - 70, 40, ease(u, s.cap(1, 2), s.cap(1, 2) + .2), HOT); return p.im
    if u < d:
        S = Scene(); ground(S, (.56, .68, .66)); T = (u - s.cap(2, 1) - .3) / .155; A, B, R, K = adder(27, 15, T); k = ramp(u, c, c + .8)
        for i in range(8):
            x = (3.5 - i) * 1.35; S.on(x, 0, 0, .50, .20, .50, WHITE, 0, .07, 0, True); on_ = 0 <= T - i < 1.4; S.on(x, .40, 0, .34, .05, .34, mix(SLATE, ONE, on_), 1.5 * on_, .04, 0, True); S.wire([(x - .2, -1.9), (x - .2, -.5)], float(A[i]), .045); S.wire([(x + .2, -1.4), (x + .2, -.5)], float(B[i]), .045); S.lamp(x - .2, 0, -2.1, A[i], .17); S.lamp(x + .2, 0, -1.55, B[i], .17); S.wire([(x, .5), (x, 1.4)], float(R[i]) * (T > i), .05); S.lamp(x, 0, 1.75, R[i] * (T > i), .30)
            if i < 7: S.wire([(x - .5, .22, 0), (x - .85, .22, 0)], float(K[i]), .06)
        im = shoot(S, (path(u, (c, (1.8, 6.6, 7.4)), (d, (-.5, 7.0, 7.6))), (0, .1, .45), 40), 'day', ap=5, area=9); p = Pen(im)
        for i in range(8): [p.text(str(v), *project((x, .02, z))[:2], 46, 1, 'mono', HOT if v else NAVY, glow=.9) for x, z, v in (((3.5 - i) * 1.35, 2.75, R[i] * (T > i)),)]
        w = s.cap(2, 1); p.text('27', 600, 200, 130, ease(u, w, w + .2), 'big', glow=.8); p.text('+', 780, 195, 110, ease(u, w + .5, w + .7), 'big', glow=.8); p.text('15', 950, 200, 130, ease(u, w + .7, w + .9), 'big', glow=.8); g = s.cap(2, 2); p.text('=', 1130, 195, 110, ease(u, g, g + .2), 'big', glow=.8); p.text('42', 1320, 200, 150, ease(u, g + .1, g + .3), 'big', HOT, glow=.9); return p.im
    S = Scene(); ground(S, (.80, .70, .58)); R = bits(42); f = s.cue('fell') - .3
    for i in range(8):
        for j in range(12): x, z = (3.5 - i) * 1.1, (j - 5.5) * .52; k = ease(u, f + .10 * j + .05 * (7 - i), f + .10 * j + .05 * (7 - i) + .25) * R[i]; a = -1.22 * k; S.box(x, .42 * math.cos(a) + .07 * k, z + .42 * math.sin(-a) , .34, .42, .055, mix(WHITE, ONE, .85 * k), .5 * k, .03, 0, True, a)
    im = shoot(S, (path(u, (d, (3.4, 2.6, 6.8)), (f, (2.0, 4.2, 7.6)), (27, (0, 10.6, 7.4))), path(u, (f, (0, .2, .1)), (27, (0, .2, .35))), 40), 'day', ap=6, area=8); p = Pen(im); a = ease(u, s.cue('shape') - .1, s.cue('shape') + .2); [p.text(str(R[i]), *project(((3.5 - i) * 1.1, .3, -3.5))[:2], 62, a, 'mono', HOT if R[i] else NAVY, glow=.9) for i in range(8)]; p.text('= 42', 1650, 520, 130, a, 'big', HOT, glow=.9); return p.im


@scene
def memory(s, u, t):
    L = [s.line(i) for i in range(5)]; c = L[3][0] - .4
    if u < c:
        S = Scene(); ground(S, (.62, .72, .70)); st = L[1][0] - .5; v = float(u > st); ph = ((u - st) * .55) % 1 if v else 0; house(S, 0, -1.5, 1.35, v, v, v); house(S, 0, 1.5, 1.35, v, v, v)
        for side, pts in ((0, [(1.15, -1.5), (3.2, -1.5), (3.2, 2.9), (-2.4, 2.9), (-2.4, 1.9), (-1.3, 1.9)]), (1, [(1.15, 1.5), (2.4, 1.5), (2.4, 0), (-2.4, 0), (-2.4, -1.15), (-1.3, -1.15)])):
            S.wire(pts, v * .55, .055)
            if v: q = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; dd = ((ph * 2 - side) % 2) * sum(q); j = 0
            if v and dd < sum(q):
                while dd > q[j]: dd -= q[j]; j += 1
                x, z = (lerp(m, n, dd / q[j]) for m, n in zip(pts[j], pts[j + 1])); S.ball(x, .16, z, .16, (1., .45, .15), 3.)
        im = shoot(S, (path(u, (0, (-1.0, 5.6, 7.8)), (c, (1.4, 5.0, 7.4))), (.1, .2, .3), 40), hour('dawn', 'day', ease(u, 0, 6) * .3 + .7), ap=5, area=8); p = Pen(im)
        for i in range(3): a = s.cap(1, i); q = project((0, 1.1, (-1.5, 1.5)[i % 2])); p.chip('You said one.', '你说的是一。', q[0] + (330 if i % 2 else -330), q[1] - 40, 46, bump(u, a, a + 1.5, .12), HOT if i % 2 else NAVY, CREAM, q)
        p.chip('1 bit', '一位', 960, 150, 64, bump(u, L[2][0], c - .1, .2)); return p.im
    S = Scene(); cut = s.cue('trips') + .15; dead = ramp(u, cut, cut + .25); ground(S, (.62, .72, .70)); n = 0
    for i in range(16):
        for j in range(10):
            x, z = (i - 7.5) * .78, (j - 5) * .78; v = rnd(i, j, 3) < .55; ph = ((u * .9 - j * .1) % 1); lev = (1 - .62 * ph) * v if u < cut else (1 - .62 * ((cut * .9 - j * .1) % 1)) * v * (1 - ramp(u, cut, cut + .8 + .8 * rnd(i, j))); S.on(x, 0, z, .27, .05, .27, STEEL, 0, .03); [S.on(x + a * .27, 0, z, .03, .14, .30, WHITE, 0, .02) or S.on(x, 0, z + a * .27, .30, .14, .03, WHITE, 0, .02) for a in (-1, 1)]
            if lev > .02: S.on(x, .10, z, .215, .36 * lev, .215, ONE, 1.3 * lev, .04)
            if v and u < cut and ph < .10: S.box(x, 1.05, z, .07, .10, .07, ONE, 2.4, .06)
    if u < cut: r = ((u * .9) % 1) / .1; S.box(0, 1.35, (r - 5) * .78, 6.6, .05, .12, STEEL, 0, .04)
    k = ease(u, L[4][0], cut); S.on(7.6, 0, 1.6, .5, .3, .5, WHITE, 0, .06); S.box(7.6 + 1.6 * dead, .34 + .4 * math.sin(PI * dead), 3.0 + .9 * dead, .22, .16, .3, INK, 0, .08, .6 * dead, True); S.wire([(7.6, .3, 2.1), (7.6, .3, 2.7)], 1 - dead, .05)
    im = shoot(S, (path(u, (c, (-1.5, 3.4, 7.6)), (L[4][0], (1.6, 4.4, 9.0)), (33, (.6, 5.2, 9.8))), path(u, (c, (0, .4, .3)), (33, (1.0, .3, .3))), 40), hour('day', 'night', dead), ap=6, area=11); p = Pen(im); p.chip('leaks', '会漏', 520, 170, 54, bump(u, s.cue('leaks') - .1, s.cap(3, 1), .15)); p.chip('refilled 15 times a second', '每秒补满15次', 960, 170, 54, bump(u, s.cap(3, 1), L[4][0] - .1, .2)); e = s.cue('essay') - .1; a = bump(u, L[4][0], e + .45, .25)
    if a > 0: q = 1 - .0 * a; p.c.save(); p.c.translate(1450, 330 + 30 * (1 - a)); p.c.rotate(4); r_ = skia.Rect.MakeXYWH(-200, -250, 400, 500); p.c.drawRoundRect(r_, 10, 10, P((252, 250, 244), a)); p.two('My essay', '我的论文', 0, -170, 48, a, 'head', glow=0); [p.c.drawLine(-160, -70 + 34 * i, 160 - 50 * (i % 3), -70 + 34 * i, P(NAVY, .35 * a, 6)) for i in range(8)]; p.text('not saved', 0, 225, 34, a, 'body', HOT); p.c.restore()
    return p.im


@scene
def clock(s, u, t):
    L = [s.line(i) for i in range(3)]; c = L[2][0] - .3; S = Scene(); sy = s.cue('tick') - .1
    if u < s.cap(2, 1) - .3:
        ground(S, (.62, .72, .74)); rate = 1. if u < c else lerp(1.2, 9, ramp(u, c, c + 2.5)); ph = (u - sy) * 1.0 if u < c else (c - sy) + (u - c) * lerp(1.2, 5, ramp(u, c, c + 2.5)); beat = ph % 1; n = int(ph)
        for i in range(-15, 16):
            for j in range(-9, 8):
                if u < sy: a = rnd(i, j, int(u * (3 + 4 * rnd(i, j)) + 9 * rnd(j, i))) < .5; h = .3 + .25 * rnd(i, j, int(u * 5 + 9 * rnd(j, i, 2))); k = float(a)
                else: hp = math.exp(-beat * 5); h = .30 + .42 * hp * (beat > .0); k = float((i + j + n) % 2 == 0)
                S.on(i * .72, 0, j * .72, .24, h / 1.4, .24, mix(WHITE, ONE, k), (.35 + 1.1 * (0 if u < sy else hp)) * k, .05)
        a = .55 * math.cos(PI * ph) if u > sy else .55; S.on(5.2, 0, -7.6, 1.2, 2.3, .5, WOOD, 0, .1, 0, True); S.box(5.2 + math.sin(a) * 1.3, 2.3 + math.cos(a) * 1.2, -6.9, .05, 1.6, .05, STEEL, 0, .03, 0, False, 0, -a); S.box(5.2 + math.sin(a) * 1.9, 2.3 + math.cos(a) * 1.75, -6.85, .22, .28, .12, ONE, .6, .08, 0, True, 0, -a)
        im = shoot(S, (path(u, (0, (3.5, 3.6, 8.2)), (c, (-1.5, 5.2, 10.2))), (0, .8, -1.6), 42), 'day', ap=5, area=14); p = Pen(im); p.two('tick', '嘀嗒', 760, 190, 120, (math.exp(-beat * 3.2) if sy < u < c else 0), 'big'); p.text('4,000,000,000', 620, 180, 104, bump(u, s.cue('four') - .1, s.cap(2, 1) - .3, .2), 'big', glow=.9); p.two('ticks a second', '每秒的次数', 620, 250, 44, bump(u, s.cue('four') + .2, s.cap(2, 1) - .3, .2), 'body', glow=.9); return p.im
    k0 = s.cap(2, 1) - .3; ground(S, (.62, .72, .74)); S.on(0, 0, 1.6, 4.6, .06, .55, (.96, .94, .88), 0, .03); [S.box(-4.1 + 1.0 * i - .5 * 0, .13, 1.6 - .32 * (1), .02, .012, .16, INK, 0, .01) for i in range(9)]
    for i in range(4): S.box(-4.1 + .94 + 1.875 * i, .55, -2.4 - .25 * abs(i - 1.4), .86, .52, 2.7 - .3 * abs(i - 1.4), SKIN, 0, .50, 0, True)
    w = (u - k0 - .5) % 1.9 / 1.9; e = -4.1 + 7.5 * clamp(w * 1.5); S.ball(e, .42, .95, .16, (1., .8, .4), 4.); S.box((-4.1 + e) / 2, .42, .95, max(.02, (e + 4.1) / 2), .035, .035, (1., .7, .3), 2.2, .03)
    im = shoot(S, (path(u, (k0, (.6, 7.6, 6.6)), (24, (-.4, 6.6, 6.0))), (-.2, .2, -.1), 42), 'day', ap=4, area=9); p = Pen(im); [p.text(str(i), *project((-4.1 + i, .14, 1.98))[:2], 44, 1, 'mono') for i in range(9)]; q = project((3.4, .5, .95)); p.chip('one tick: 7.5 cm', '一响之间：7.5厘米', 1590, 150, 54, ease(u, s.cap(2, 2) - .2, s.cap(2, 2) + .2), HOT); p.chip('light', '光', 300, 150, 54, ease(u, s.cue('light') - .1, s.cue('light') + .2)); return p.im


PROGRAM = [('put 10 in N', '把 10 放进 N', 0b00011010), ('add N to S', '把 N 加到 S', 0b00100001), ('take 1 from N', 'N 减去 1', 0b00110001), ('N not 0? to line 2', 'N 不是 0？回第 2 行', 0b01000010), ('show S', '显示 S', 0b01010000)]
BUTTON = [('hide the question', '收起问题', 0b01100001), ('paint it yellow', '涂成黄色', 0b01110001), ('add two eyes', '加两只眼睛', 0b01110010), ('write “Hello.”', '写上“你好。”', 0b01110011), ('wait again', '继续等着', 0b01000101)]
@lru_cache(1)
def run():
    """The program, really run. Every step is (line, S, N) after the line has been done."""
    pc, S_, N, out_ = 0, 0, 0, []
    while pc < 5:
        k = pc; pc += 1
        if k == 0: N = 10
        if k == 1: S_ = (S_ + N) % 256
        if k == 2: N -= 1
        if k == 3 and N: pc = 1
        out_.append((k, S_, N))
    return out_
def workshop(S, st, t, u, bang=0., look=0.):
    """The idiot at its desk: the list on the left, two rows of lamps on the right."""
    k, a, n = st; ground(S, (.56, .68, .70)); S.on(0, 0, .3, 5.6, .42, 1.3, (.70, .52, .38), 0, .08); S.idiot(-.35, .84, -.35, .12, 1.35, 0, t, look=look, squash=1 - .05 * abs(math.sin(u * 5))); S.box(-3.0, 2.15, -.55, 1.75, 1.28, .06, (.97, .96, .92), 0, .05); S.on(-3.0, .84, -.55, .9, .06, .3, STEEL, 0, .04)
    y = 3.12 - .47 * k; S.box(-1.12, y - .02, -.42, .20, .085, .07, ONE, 1.5, .05, 0, True)
    for j, v in ((0, a), (1, n)):
        S.on(2.25, .84, .62 - 1.05 * j + .1, 1.75, .05, .34, SLATE, 0, .04)
        for i, b in enumerate(bits(v)): S.lamp(2.25 + (3.5 - i) * .40, .94, .72 - 1.05 * j, b, .15)
    if bang: S.on(.95, .84, -.7, .12, .5, .12, STEEL, 0, .05); S.ball(.95, 2.05, -.7, .26, (1., .1, .1), 2.4 * bang)
def listing(q, k, codes=0., prog=PROGRAM):
    for i, (en, zh, c) in enumerate(prog):
        y = 92 + 118 * i
        if i == k: q.c.drawRoundRect(skia.Rect.MakeXYWH(14, y - 66, 822, 112), 18, 18, P((255, 214, 120), 1))
        q.text(str(i + 1), 44, y, 46, .5, 'mono', align=.5); q.text(en, 92, y - 12, 49, 1 - codes, 'mono', align=0); q.text(zh, 92, y + 35, 35, 1 - codes, 'zh', align=0); q.text(f'{c:08b}', 440, y + 16, 84, codes, 'mono', HOT, sp=6)
LISTP = ((-4.68, 3.38, -.485), (3.36, 0, 0), (0, -2.46, 0))
@scene
def cpu(s, u, t):
    L = [s.line(i) for i in range(4)]; R = run(); a, b = L[3][0], s.cap(3, 2) - .1; w = s.cap(1, 0), s.cap(1, 1) + .1, s.cap(1, 2)
    if u < w[0]: st, i = (0, 0, 0), 0
    elif u < a: i = 0 if u < w[1] else 1 + int(clamp((u - w[1]) / 1.55, 0, 3)); i = min(i, 3); st = R[i]
    else: k = ramp(u, a, b); i = 3 + int(clamp(28 * (.25 * k + .75 * k ** 2.0), 0, 28)); st = R[min(i, 31)]
    S = Scene(); workshop(S, st, t, u, look=-.05); im = shoot(S, (path(u, (0, (1.6, 3.5, 9.0)), (L[1][0], (.2, 3.4, 8.8)), (L[2][0], (.0, 3.2, 8.9)), (a, (.4, 3.5, 8.9)), (30, (.7, 3.4, 8.6))), path(u, (0, (.35, 1.45, 0)), (L[2][0], (.3, 1.55, 0)), (a, (.35, 1.5, 0))), 40), 'noon', ap=4, area=9); p = Pen(im)
    co = ease(u, s.cue('numbers', 1) - .3, s.cue('numbers', 1) + .3) * (1 - ease(u, a - .5, a)); p.plane(*LISTP, 850, 622, lambda q: listing(q, st[0], co)); [p.text(f'{n} = {v}', *project((4.15, .95, .72 - 1.05 * j + .1))[:2], 62, 1, 'mono', HOT if n == 'S' and u > b else NAVY, 0, glow=.9) for j, (n, v) in enumerate((('S', st[1]), ('N', st[2])))]
    q = project((2.5, 1.3, .7)); p.chip('room for a few numbers', '只放得下几个数', q[0], q[1] - 250, 42, bump(u, s.cap(0, 1), s.cap(0, 2), .2), tail=q); q = project((-1.12, 3.1, -.42)); p.chip('the finger', '手指', q[0] + 210, q[1] - 90, 42, bump(u, s.cap(0, 2), L[1][0] - .1, .2), HOT, CREAM, q)
    x = s.cue('add'); q = project((-1.7, 2.65, -.4)); p.chip('add', '加', q[0] + 330, q[1], 46, bump(u, x - .1, s.cap(2, 1), .15), HOT, CREAM, q); q = project((-1.7, 1.71, -.4)); p.chip('back to line 2', '回到第2行', q[0] + 640, q[1] - 40, 46, bump(u, s.cap(2, 1) + .8, a - .4, .15), HOT, CREAM, q); p.text('55', 1330, 330, 260, ease(u, b, b + .15), 'big', HOT, glow=1); return p.im


def rocket(S, x, y, z, lean=0., flame=1., t=0., k=1.):
    ca, sa = math.cos(lean), math.sin(lean); at = lambda a, b: (x + k * (a * ca + b * sa), y + k * (b * ca - a * sa), z); B = lambda a, b, hx, hy, col, r, em=0.: S.box(*at(a, b), hx * k, hy * k, hx * k, col, em, r * k, 0, True, 0, -lean); B(0, 2.6, .42, 1.9, WHITE, .1); B(0, 4.7, .42, .75, WHITE, .42); [B(q * .68, 1.7, .22, 1.35, (.84, .82, .78), .20) for q in (-1, 1)]; B(0, .55, .30, .22, SLATE, .08)
    if flame > 0:
        for i in range(12): f = (t * 3.1 + i / 12) % 1; a = (i % 3 - 1) * .68; B(a + .06 * math.sin(t * 40 + i), .3 - 2.6 * f * flame, .22 * (1 - .65 * f), .3 * (1 - .5 * f), (1., .50 + .3 * (1 - f), .15), .2, 3.5 * (1 - f))
@scene
def exact(s, u, t):
    L = [s.line(i) for i in range(4)]; c, d = s.cap(1, 2) - .3, L[3][0] - .4; e = L[2][0] - .3; S = Scene(); off = s.cue('took') - .1
    if u < L[1][0] - .3:
        ground(S, (.56, .68, .70)); S.idiot(0, 0, 0, .1, 1.8, 0, t, look=.05 * math.sin(u * 2)); im = shoot(S, (path(u, (0, (.8, 1.9, 6.4)), (6, (0, 1.7, 5.4))), (0, 1.15, 0), 36), 'noon', ap=7, area=6); p = Pen(im); p.chip('what you said', '你说的', 480, 330, 54, ease(u, s.cue('say') - .2, s.cue('say'))); p.chip('what you meant', '你想要的', 1440, 330, 54, ease(u, s.cue('meant') - .2, s.cue('meant')), HOT); p.two('≠', '', 960, 330, 120, ease(u, s.cue('not') - .1, s.cue('not') + .1), 'mono', HOT); return p.im
    if u < c:
        h = max(0, u - off); y = .5 * 1.05 * h * h; ground(S, (.60, .66, .58)); S.on(0, 0, 0, 1.6, .12, 1.6, STONE, 0, .05); S.on(-2.3, 0, -.6, .3, 2.7, .3, STEEL, 0, .04); [S.box(-1.7, 1. + 1.2 * i, -.6, .5, .06, .1, STEEL, 0, .03) for i in range(4)]; rocket(S, 0, .3 + y, 0, 0, 1. if u > off - .4 else 0, t)
        for i in range(40):
            a = h * 1.2 - rnd(i) * 1.5
            if a > 0: r_ = 1.0 + 2.2 * (1 - math.exp(-a)) * (.5 + rnd(i, 2)); an = 6.28 * rnd(i, 3); S.ball(r_ * math.cos(an), .3 + .25 * a * rnd(i, 4), r_ * math.sin(an) * .8, .28 + .32 * (1 - math.exp(-a)), (.92, .91, .90))
        im = shoot(S, (path(u, (L[1][0], (4.4, 1.6, 11.5)), (c, (3.4, 2.4, 13.5))), (0, 2.6 + y * .92, 0), 40), 'day', ap=4, area=12 + y, centre=(0, 0, 0) if y < 6 else (0, y, 0)); p = Pen(im); p.chip('1996', '', 380, 180, 70, bump(u, L[1][0], s.cap(1, 1), .2)); p.chip('old software', '旧软件', 480, 360, 50, bump(u, s.cue('software') - .1, s.cap(1, 1), .2)); p.chip('faster', '更快', 1420, 300, 60, bump(u, s.cap(1, 1) + .4, c - .1, .2), HOT); return p.im
    if u < e:
        ground(S, (.62, .70, .72)); v = int(path(u, (c, 21000), (s.cue('big') - .1, 32767))) if u < s.cue('big') - .1 else 32768; over = u > s.cue('big'); S.on(0, 0, 0, 5.2, .16, .75, SLATE, 0, .06)
        for i, b in enumerate(bits(v if not over else 32768, 16)): S.lamp((7.5 - i) * .62, .32, 0, b, .23, (1., .06, .06) if over else ONE)
        im = shoot(S, (path(u, (c, (.8, 3.4, 8.4)), (e, (-.4, 3.0, 7.8))), (0, .9, 0), 40), 'day', ap=4, area=8); p = Pen(im); p.chip('room for 32,767', '最多放得下 32,767', 960, 800, 48, ease(u, c, c + .3)); p.text(f'{v:,}' if not over else '32,768 …', 960, 400, 170, 1, 'big', HOT if over else NAVY, glow=.9); p.chip('sideways speed', '横向速度', 960, 160, 44, 1); return p.im
    if u < d:
        ground(S, (.58, .64, .68)); m = s.cap(2, 0) + 2.0; k = ease(u, m, m + 1.6); st = s.cue('steered') - .1; a = 1.25 * ease(u, st, st + .8); S.on(-4.2, 0, 0, 1.2, .8, .9, WHITE, 0, .1, 0, True); S.on(-4.2, 1.6, .2, .16, .16, .16, STEEL, 0, .06, 0, True); S.lamp(-4.2, 1.62, .2, 1. if u < s.cue('stopped') else 0, .22); S.on(4.0, 0, 0, 1.3, .8, .9, WHITE, 0, .1, 0, True); S.box(4.0, 2.55, .3, .95, .95, .06, (.96, .95, .9), 0, .4, 0, True); S.box(4.0 + .36 * math.sin(a), 2.55 + .36 * math.cos(a), .42, .06, .42, .04, (1., .1, .08), .6, .04, 0, True, 0, -a); S.wire([(-3, .5, 0), (2.7, .5, 0)], (0, k), .07, live=(1., .06, .05)); x = lerp(-2.4, 2.0, k); S.box(x, 1.05, .2, .72, .30, .10, (1., .12, .08), .5, .08, 0, True) if .02 < k < .98 else None
        im = shoot(S, (path(u, (e, (-1.4, 3.0, 10.2)), (d, (1.0, 2.8, 9.8))), path(u, (e, (-.3, 1.5, 0)), (d, (.2, 1.5, 0))), 40), 'late', ap=5, area=8); p = Pen(im); q = project((x, 1.0, .32)); p.text('ERROR', q[0], q[1] + 16, 46, 1. if .02 < k < .98 else 0, 'mono', CREAM); p.plane((-5.3, 1.35, .905), (2.2, 0, 0), (0, -1.1, 0), 440, 220, lambda q: q.two('guidance', '导航', 220, 100, 72, glow=0, f='body')); p.plane((2.8, 1.35, .905), (2.4, 0, 0), (0, -1.1, 0), 480, 220, lambda q: q.two('main computer', '主计算机', 240, 100, 68, glow=0, f='body')); p.chip('“ERROR” — certainly.', '“报错”——遵命。', 880, 190, 50, ease(u, s.cap(2, 1) + 1.0, s.cap(2, 1) + 1.3)); return p.im
    k = u - d; lean = 1.1 * ease(k, .2, 3.4); y, x = 2.4 + .8 * k, .55 * k * ease(k, .3, 3); gone = ramp(k, 3.0, 3.8); ground(S, (.62, .56, .52), -30, 200)
    if gone < 1: rocket(S, x, y, 0, lean, 1 - gone, t, .55 * (1 - .4 * gone))
    if 2.9 < k < 4.4: [S.ball(1.9 + a_ * 1.5 * out(k, 2.9, 3.9), 5.1 + b_ * 1.3 * out(k, 2.9, 3.9), (c_ - .5) * 1.2, .34 * (1 - ease(k, 3.0, 4.4)) * (.5 + rnd(i, 9)), (1., .40, .08), 2.4) for i in range(34) for a_, b_, c_ in ((rnd(i, 5) * 2 - 1, rnd(i, 6) * 2 - 1, rnd(i, 7)),)]
    for i in range(70): a = k - 7.5 * i / 70; q = 7.5 * i / 70; S.ball(.55 * q * ease(q, .3, 3) * (q < 3.4) + (q >= 3.4) * (1.9 + 1.6 * (rnd(i) - .5) * out(k, 3, 6) * 2.2), (2.4 + .8 * min(q, 3.4)) * 1. + (q >= 3.4) * (rnd(i, 2) - .5) * 3.4 * out(k, 3, 6), (q >= 3.4) * (rnd(i, 3) - .5) * 2, .16 + .10 * min(a, 3), (.93, .90, .88)) if a > 0 and (q < 3.4 or k > 3.2) else None
    im = shoot(S, ((1.2, 2.2, 16), (1.0, 4.4, 0), 36), 'late', ap=3, area=14, fog=(60, 120)); p = Pen(im); p.chip('nobody on board', '无人在箭上', 480, 230, 50, ease(u, L[3][0], L[3][0] + .3)); p.chip('39 seconds', '39秒', 480, 380, 50, ease(u, s.cue('forty') - .4, s.cue('forty') - .1)); return p.im


@scene
def layers(s, u, t):
    L = [s.line(i) for i in range(4)]; S = Scene(); ground(S, (.56, .68, .70)); q = L[1][0]; T = [q, s.cue('gates') - .1, s.cap(1, 1) - .1, s.cue('add') + .1, s.cap(1, 3) - .1, s.cap(3, 0)]; T[3] = s.cap(1, 2) - .1; H_ = 2.1
    for f in range(6):
        k = out(u, T[f] - .6, T[f] + .2) if f else 1.; y = f * H_ + 5 * (1 - k)
        if k <= 0: continue
        S.on(0, y, 0, 4.0, .10, 2.0, mix(WHITE, (.62, .76, .74), f % 2), 0, .06); [S.on(a * 3.7, y + .2, b * 1.7, .09, H_ / 2 - .1, .09, STEEL, 0, .03) for a in (-1, 1) for b in (-1, 1)] if f < 5 else None; y += .2
        if f == 0: [trans(S, -2.6 + 1.3 * i, -.8 + 1.1 * j, .30, float(rnd(i, j, int(t * 3 + i)) < .5), y) for i in range(5) for j in range(2)]
        if f == 1:
            for i in range(4): a, b = (float(rnd(i, z, int(t * 2 + i * .3)) < .5) for z in (1, 2)); x = -2.4 + 1.6 * i; o = nand(a, b); S.on(x, y, 0, .42, .28, .42, WHITE, 0, .06, 0, True); S.on(x, y + .56, 0, .3, .05, .3, mix(SLATE, ONE, o), 1.3 * o, .03); S.lamp(x - .2, y, .8, a, .10); S.lamp(x + .2, y, .8, b, .10)
        if f == 2: n = int(t * 1.6); a, b = 1 + n * 37 % 99, 1 + n * 53 % 99; [S.lamp(-2.4 + .68 * (7 - i), y, z, v, .17) for z, w in ((-1.0, a), (-.2, b), (.95, a + b)) for i, v in enumerate(bits(w))]
        if f == 3: [S.box(-2.7 + 1.8 * i, y + .55, 0, .75, .5, .05, (.97, .96, .92), 0, .05) for i in range(4)]
        if f == 4: S.box(0, y + .72, 0, 2.9, .66, .06, (.14, .17, .26), 0, .08)
        if f == 5: S.on(0, y, 0, 1.0, .12, 1.0, SLATE, 0, .1, 0, True); pr = bump(u, s.cap(3, 0) + 1.6, 99, .1) * .08; S.on(0, y + .22 - pr, 0, .72, .16, .72, (1., .16, .06), .35, .16, 0, True); finger(S, 0, y + .56 - pr + 2.2 * (1 - ease(u, s.cap(3, 0) + .6, s.cap(3, 0) + 1.6)), .1, 1.2)
    yc = path(u, (0, .8), (T[1] - .3, .8), (T[1] + .4, 1.7), (T[2] + .4, 3.0), (T[3] + .4, 4.8), (T[4] + .4, 7.0), (L[2][0], 5.0), (L[2][1], 6.0), (T[5] + .6, 9.6), (30, 9.9)); d = path(u, (0, 8.5), (T[1], 9.), (T[4], 9.5), (L[2][0], 19), (L[2][1], 18), (T[5] + .8, 9.)); im = shoot(S, ((1.5 + .15 * d, yc + .22 * d, d), (.55, yc + .3, 0), 40), 'day', ap=5, area=10, centre=(0, yc, 0)); p = Pen(im); names = (('switches', '开关'), ('gates', '门'), ('“add”', '“加”'), ('numbers', '数字'), ('words', '词语'), ('a button', '按钮'))
    if u > T[3] + .1: [p.plane((-3.45 + 1.8 * i, 3 * H_ + 1.25, .056), (1.5, 0, 0), (0, -1.0, 0), 300, 200, lambda q: q.text(f'{PROGRAM[i][2]:08b}'[:4], 150, 125, 92, out(u, T[3], T[3] + .3), 'mono', HOT)) for i in range(4)]
    if u > T[4] + .1: p.plane((-2.9, 4 * H_ + 1.58, .066), (5.8, 0, 0), (0, -1.32, 0), 1160, 264, lambda q: q.text('show("Hello.")', 580, 160, 96, 1, 'mono', (255, 214, 120)))
    far = ease(u, L[2][0] - .4, L[2][0] + .3) * (1 - ease(u, L[3][0] - .4, L[3][0]))
    for f, (en, zh) in enumerate(names):
        c = project((-4.0, f * H_ + .9, 1.6)); near = bump(u, T[f], (T[f + 1] if f < 5 else 99) - .1, .2) if f else bump(u, .6, T[1] - .1, .2); p.chip(en, zh, max(190, c[0] - 60), c[1], lerp(46, 34, far), max(near, far * (f < 5)), HOT if f % 2 else NAVY)
    p.two("You don't have to know.", '你不需要知道。', 1560, 480, 46, bump(u, s.cap(2, 1) - .1, L[3][0] - .2, .2)); return p.im


@scene
def many(s, u, t):
    L = [s.line(i) for i in range(3)]; S = Scene(); ground(S, (.72, .62, .54)); TB = [((i - 3) * 2.3 + .5 * (j % 2), (j - 2.2) * 2.0) for j in range(5) for i in range(7)]; r0 = L[1][0]; ph = 1.6 * max(0, u - r0) if u < L[2][0] else 1.6 * (L[2][0] - r0) + (lambda q: 1.6 * q + 5 * q * q)(u - L[2][0]); order = [(i * 11 + 3) % 35 for i in range(35)]; cur = order[int(ph) % 35]
    for i, (x, z) in enumerate(TB):
        a = i == cur or u > L[2][0] + 1.5 and (int(ph) - order.index(i)) % 35 < 10; S.on(x, 0, z, .12, .28, .12, STEEL, 0, .04); S.on(x, .56, z, .62, .05, .62, (.97, .95, .92), 0, .05, 0, True); col = [BLUE, PINK, GREEN, (.55, .40, .75), (.95, .60, .25)][i % 5]; bob = .05 * abs(math.sin(t * 6 + i)) * a; S.on(x, .66 + bob, z, .27, .24, .27, col, .9 * a, .09, .3 * math.sin(i), True); S.lamp(x + .42, .66, z + .38, float(a), .07)
    if u < r0 - .1: S.idiot(-5.2 + 2.2 * u, 0, 4.0, PI / 2, 1.15, 1., t)
    else:
        g = 1 if u < L[2][0] else 1 + int(5 * ramp(u, L[2][0], L[2][0] + 2.5))
        for q in range(g): f = ph - q * (.0 if g == 1 else 1.37); i = int(f); a, b = TB[order[(i - 1) % 35]], TB[order[i % 35]]; k = ease(f - i, 0, .35); x, z = lerp(a[0], b[0], k), lerp(a[1], b[1], k) + .95; S.idiot(x, 0, z, PI if k >= 1 else math.atan2(b[0] - a[0], b[1] - a[1]), 1.05, float(k < 1), t + q)
    im = shoot(S, (path(u, (0, (0, 5.0, 11.5)), (r0, (1.6, 6.0, 11.0)), (22, (-1.2, 7.4, 11.6))), (0, .5, -.2), 40), 'late', ap=5, area=12); p = Pen(im); p.chip('50 programs', '五十个程序', 620, 160, 56, bump(u, s.cue('fifty') - .2, r0 - .2, .2)); p.chip('a handful of idiots', '几个傻瓜', 1300, 160, 56, bump(u, s.cap(0, 1) + .5, r0 - .2, .2), HOT)
    for w, en, zh in ((s.cue('stop'), 'Stop.', '停。'), (s.cue('remember'), 'Remember.', '记住。'), (s.cue('next'), 'Next.', '下一个。')): p.two(en, zh, 960, 190, 100, bump(u, w - .1, w + .75, .1), 'big', CREAM, glow=1)
    p.chip('0.004 s each', '每个 0.004 秒', 960, 160, 54, bump(u, s.cue('thousandths') - .6, s.cue('stop') - .2, .2)); return p.im


@lru_cache(1)
def picture():
    """The picture that the pixels make: 64 by 36 colours."""
    im = np.zeros((H, W, 4), np.uint8); p = Pen(im); c = p.c; c.scale(W / 1040, H / 584); window(p, 1, done=1.); return (cv2.resize(p.im, (64, 36), interpolation=cv2.INTER_AREA)[..., [2, 1, 0]] / 255.) ** 2.2
@scene
def again(s, u, t):
    L = [s.line(i) for i in range(6)]; S = Scene(); c1, c2, c3, c4, c5 = L[2][0] - .3, L[3][0] - .3, s.cap(3, 1) + 1.0, L[4][0] + 1.4, L[5][0] - .5
    if u < c1 or u >= c5:
        pr = ease(u, 3.2, 3.6) if u < c1 else 1 - ease(u, L[5][0] + 1.2, L[5][0] + 3.4) ; lift = 0 if u < c1 else .5 * ease(u, L[5][0] + 1.4, L[5][0] + 4.5); desk(S, pr, lift + (.12 * (1 - pr) if u < c1 else 0), ramp(u, s.cap(1, 1) + .3, c1 + .3) if u < c1 else 0.); im = shoot(S, (path(u, (0, (3.9, 1.5, 3.4)), (s.cap(1, 1), (4.2, 1.7, 3.6)), (c1, (1.2, 3.2, 6.4))), path(u, (0, (2.35, .45, .9)), (s.cap(1, 1), (2.2, .4, .4)), (c1, (0, .6, -1.4))), 36) if u < c1 else (path(u, (c5, (2.4, 2.4, 6.6)), (35, (3.6, 1.8, 4.6))), path(u, (c5, (1.0, 1.2, -.6)), (35, (2.0, .7, .4))), 36), 'day', ap=6, area=9); p = Pen(im)
        if u >= c5: p.plane(*SCREEN, 1040, 584, lambda q: window(q, 1, done=1.)); return p.im
        if u > s.cap(1, 1): p.plane(*SCREEN, 1040, 584, lambda q: window(q, ease(u, s.cap(1, 1), s.cap(1, 1) + .3), True))
        p.two('slowly', '慢慢来', 960, 190, 90, bump(u, s.cue('slowly') - .4, L[1][0] - .1, .2), 'big'); q = project((2.21, .5, .9)); p.chip('click', '点击', q[0] - 330, q[1] - 120, 50, bump(u, 3.4, s.cap(1, 1), .15), HOT, CREAM, q); p.chip('left button: 1', '左键：1', 260, 190, 50, bump(u, s.cap(1, 1) + .4, c1 - .05, .2)); return p.im
    if u < c2:
        b = ramp(u, c1 + .3, c1 + .4) * (.6 + .4 * math.sin(u * 14)); R = run(); st = R[(3 + int(u * 12)) % 30] if u < c1 + .4 else R[13]; workshop(S, st, t, u if u < c1 + .4 else 0, b, look=.07 if u > c1 + .5 else -.05); im = shoot(S, (path(u, (c1, (.4, 2.8, 8.0)), (c2, (.9, 2.5, 6.4))), (.1, 1.6, 0), 40), 'noon', ap=4, area=9); p = Pen(im); p.plane(*LISTP, 850, 622, lambda q: listing(q, st[0])); w = s.cue('stop'); p.two('Stop.', '停。', 960, 190, 100, bump(u, w - .1, w + .9, .1), 'big', HOT, glow=1); a = bump(u, s.cap(2, 1), c2 - .05, .2); p.chip('something was pressed', '有人按了什么', 960, 170, 50, bump(u, s.cap(2, 1), s.cue('where', 1) - .15, .15), HOT); p.chip('arrow at 1204, 655', '箭头在 1204, 655', 960, 170, 50, bump(u, s.cue('where', 1), c2 - .05, .15)); return p.im
    if u < c3:
        ground(S, (.52, .64, .74)); WN = [(-4.2, -2.4, 1.6, 1.1, PINK), (.2, -2.7, 1.9, 1.0, GREEN), (4.4, -1.8, 1.5, 1.3, (.55, .40, .75)), (-3.6, 1.3, 1.9, 1.2, (.95, .60, .25)), (2.0, 1.5, 2.3, 1.35, WHITE)]; T0, T1 = L[3][0], s.cue('button') - .2; ph = clamp((u - T0) / (T1 - T0)) * 4; i = min(int(ph), 3); k = ease(ph - i, .35, 1.); a, b = WN[i], WN[i + 1]; x, z = lerp(a[0], b[0], k), lerp(a[1], b[1], k); done = u > T1
        for j, (wx, wz, hx, hz, col) in enumerate(WN): S.on(wx, 0, wz, hx, .10, hz, (.96, .95, .92), .12 * (j == 4 and done), .06, 0, True); S.on(wx, .2, wz - hz + .18, hx, .05, .18, col if j < 4 else SLATE, 0, .04, 0, True); [S.on(wx - hx * .2, .2, wz + .1 + .3 * q, hx * .55, .012, .05, STONE, 0, .01) for q in range(2)] if j < 4 else None
        S.on(2.0, .2, 1.9, .75, .10, .32, (1., .16, .05), .4 + 1.2 * done, .09, 0, True); S.idiot(x + (.0 if not done else -.0), .2, z + (.35 if not done else -.15), .2 if done else math.atan2(b[0] - a[0], b[1] - a[1]), 1.05, float(0 < k < 1), t); im = shoot(S, (path(u, (c2, (-1.5, 6.6, 9.2)), (c3, (1.6, 4.4, 7.0))), path(u, (c2, (0, .2, -.2)), (c3, (1.6, .3, .8))), 40), 'day', ap=5, area=10); p = Pen(im); q = project((2.0, .5, 1.9)); p.chip('here', '在这儿', q[0] + 260, q[1] - 40, 50, ease(u, T1, T1 + .15), HOT, CREAM, q); return p.im
    if u < c4:
        f = L[4][0]; R = run(); st = (0, 0, 0) if u < f else (int((u - f) / .3) % 5, *R[1 + int((u - f) * 14) % 29][1:]); workshop(S, st, t, u, look=-.05); im = shoot(S, (path(u, (c3, (-1.6, 2.6, 7.0)), (c4, (-.2, 2.8, 7.8))), (-.6, 1.7, 0), 40), 'noon', ap=4, area=9); p = Pen(im); p.plane(*LISTP, 850, 622, lambda q: listing(q, st[0], 0., BUTTON)); return p.im
    ground(S, (.40, .50, .60)); I = picture(); K = ramp(u, c4 + .2, s.cap(4, 2) + .3) ** 1.6 * 2304; A = []
    for j in range(36):
        for i in range(64): n = j * 64 + i; f = clamp((K - n) / 26); A.append(((i - 31.5) * .16, .3 + (35 - j) * .16 + .08, .25 * (1 - f) * (f > 0), 0, .072, .072, .05, .014, *mix((.10, .13, .19), I[j, i], f), .18 * f + 1.6 * (0 < f < 1), 0, 0))
    S.many(A); j, i = divmod(int(min(K, 2303)), 64); S.idiot((i - 31.5) * .16, .3 + (35 - j) * .16 + .2, .34, .1, .42, 1., t) if K < 2300 else S.idiot(5.9, 0, .8, -.4, 1.2, 0, t); im = shoot(S, (path(u, (c4, (-1.6, 5.2, 8.2)), (c5, (.3, 3.4, 9.6))), path(u, (c4, (-.6, 4.0, 0)), (c5, (0, 3.0, 0))), 40), 'day', ap=5, area=9); p = Pen(im); p.chip('2,073,600 dots', '2,073,600 个点', 1560, 130, 44, bump(u, s.cue('million') - .2, c5, .2)); return p.im


@scene
def clever(s, u, t):
    L = [s.line(i) for i in range(4)]; c1, c2, c3 = L[1][0] - .4, L[2][0] - .4, L[3][0] - .5; S = Scene()
    if u < c1:
        ground(S, (.40, .30, .26)); n = int(u * 2.2); f = ease(u * 2.2 - n, 0, .5)
        for i in range(-5, 6):
            for j in (0, 1, 2):
                x, z = i * 1.15 + .5 * (j % 2), -1.6 * j; S.on(x, 0, z, .07, 1.9, .07, STEEL, 0, .03)
                for h in range(9): v = rnd(i, j, h) * 10 + (n + f) * (h == n % 9 or rnd(i, j, h, n // 9) < .25); [S.on(x, .25 + .38 * h, z, .42, .10, .17, mix((.72, .46, .14), (.46, .26, .08), rnd(h, i)), 0, .03, v * PI / 5 + g * PI / 3) for g in range(3)]
        im = shoot(S, (path(u, (0, (-3.2, 2.2, 6.4)), (c1, (2.6, 3.2, 7.2))), (0, 1.8, -.6), 38), 'late', ap=8, area=9); p = Pen(im); p.chip('1843', '', 330, 170, 74, bump(u, .5, c1 - .1, .2), CREAM, NAVY); a = bump(u, s.cap(0, 1) + .8, c1 - .1, .3); p.text('“whatever we know how', 960, 330, 66, bump(u, s.cap(0, 2) - .1, c1 - .1, .3), 'head', CREAM, glow=1); p.text('to order it to perform”', 960, 420, 66, bump(u, s.cap(0, 2) - .1, c1 - .1, .3), 'head', CREAM, glow=1); p.two('Ada Lovelace', '埃达·洛夫莱斯', 960, 530, 58, a, 'body', CREAM, glow=1); return p.im
    if u < c2:
        ground(S, (.13, .17, .27)); N = (5, 8, 9, 8, 5); r = np.random.default_rng(3); q = int(u * 1.4); f = u * 1.4 - q; v = (np.random.default_rng(q).random(5) > .4).astype(float); P0 = [[((l - 2) * 2.9, .35, (i - (n - 1) / 2) * .95) for i in range(n)] for l, n in enumerate(N)]; V = [v]
        for a, b in zip(N, N[1:]): w = r.normal(size=(b, a)); V.append(np.tanh(np.maximum(w @ V[-1], 0)))
        for l in range(4):
            for i, A in enumerate(P0[l]):
                for j, B in enumerate(P0[l + 1]):
                    e = V[l][i] * V[l + 1][j] * ease(f * 5 - l, 0, 1); S.wire([A, B], e * .9, .014 + .016 * e, em=1.5, dead=(.20, .26, .36))
        for l, pts in enumerate(P0): [S.box(*A, .22, .22, .22, mix((.45, .55, .68), ONE, V[l][i] * ease(f * 5 - l + 1, 0, 1)), 1.8 * V[l][i] * ease(f * 5 - l + 1, 0, 1), .07, 0, True) for i, A in enumerate(pts)]
        im = shoot(S, (path(u, (c1, (-4, 5.2, 9.4)), (c2, (2.4, 6.6, 9.6))), (0, .2, .2), 40), 'night', ap=5, area=10); p = Pen(im); p.chip('add, multiply, next line', '相加，相乘，下一行', 960, 150, 52, bump(u, s.cap(1, 2) - .1, c2 - .1, .2), CREAM, NAVY); return p.im
    if u < c3:
        ground(S, (.36, .48, .58)); Q = []; k = ease(u, s.cap(2, 1) - .6, s.cap(2, 1) + 1.6); g = [(x, z) for z, row in enumerate((' xxxxx ', 'xx   xx', 'xx   xx', '     xx', '    xx ', '   xx  ', '   xx  ', '       ', '   xx  ', '   xx  ')) for x, ch in enumerate(row) if ch == 'x']
        for i, (gx, gz) in enumerate(g): a, d = 6.28 * rnd(i, 1), 3 + 4 * rnd(i, 2); x, z = lerp(d * math.cos(a), (gx - 3) * .95, k), lerp(d * math.sin(a), (gz - 4.5) * .92, k); S.idiot(x, 0, z, lerp(6 * rnd(i, 4), .0, k), .95, float(0 < k < 1), t + i * .13)
        im = shoot(S, (path(u, (c2, (0, 4.2, 10)), (c3, (0, 11.5, 6.4))), (0, 0, .2), 40), hour('dusk', 'dawn', .5), ap=4, area=9); return im
    ground(S, (.10, .11, .20)); A = []; r = np.random.default_rng(8); X = r.normal(size=(2600, 3)); X /= np.linalg.norm(X, axis=1)[:, None]; w = 1 + .07 * np.sin(X[:, 0] * 14 + 3 * np.sin(X[:, 2] * 9)) - .16 * np.exp(-(X[:, 2] / .07) ** 2) * (X[:, 1] > -.2); X *= w[:, None] * np.array([1.95, 1.35, 1.45]); X[:, 1] = np.where(X[:, 1] < -.6, -.6 + .35 * (X[:, 1] + .6), X[:, 1]); a = .25 * (u - c3) - .5; ca, sa = math.cos(a), math.sin(a); f = np.random.default_rng(int(u * 9)).random(2600) < .06
    for i, (x, y, z) in enumerate(X): A.append((x * ca + z * sa, y + 2.1, -x * sa + z * ca, 0, .062, .062, .062, .062, *mix((.80, .48, .52), ONE, float(f[i])), 2.6 * f[i] + .04, 0, 0))
    S.many(A); im = shoot(S, (path(u, (c3, (0, 2.8, 7.6)), (32, (0, 2.7, 6.6))), (0, 2.35, 0), 38), 'night', ap=6, area=6); p = Pen(im); p.text('86,000,000,000', 960, 150, 96, bump(u, L[3][0] + .2, 31.6, .3), 'big', CREAM, glow=.8); p.chip('books read: 0', '读过的书：0', 960, 830, 50, ease(u, s.cue('book') - .2, s.cue('book') + .1), CREAM, NAVY); return p.im


@scene
def end(s, u, t):
    L = [s.line(i) for i in range(4)]; S = Scene(); desk(S, 0, 9); [bottle(S, -2.55 + .5 * i, 1.75 + .10 * math.sin(i * 2), 1.15) for i in range(6)]; g = L[2][1] + .5; x, z, r, yaw = .9, .1, 0., .25
    if u > g: x, r, yaw = .9 + 9 * (u - g) ** 1.3, 1., PI / 2
    for a in (L[3][0] - .5, L[3][1] + .55):
        if a < u < a + 1.3: x, r, yaw, z = -9 + 17 * (u - a), 1., PI / 2, .1
    S.idiot(x, 0, z, yaw, 1.25, r, t, look=.05 * math.sin(u * .9)) if abs(x) < 30 else None
    if u < g: S.on(x, 1.022, z, .30, .022, .27, (.62, .60, .58), 0, .02, yaw)
    elif u < g + .8: [S.ball(.9 + (rnd(i) - .5) * 1.2, 1.3 + .5 * rnd(i, 1) - .9 * (u - g), .1 + (rnd(i, 2) - .5), .035, (.62, .60, .58)) for i in range(24)]
    im = shoot(S, (path(u, (0, (-.9, 1.9, 5.8)), (L[1][1], (.0, 2.0, 6.4)), (g, (-.2, 1.9, 6.4)), (15, (-.2, 2.0, 7.2))), path(u, (0, (.3, 1.0, .4)), (L[1][1], (.1, 1.3, .2)), (15, (.1, 1.0, .4))), 37), hour('late', 'dusk', .25), ap=6, area=9); p = Pen(im); a = bump(u, s.cap(1, 1), L[2][0] - .1, .2); p.plane(*SCREEN, 1040, 584, lambda q: (window(q, 1, done=1.), q.c.drawRect(skia.Rect.MakeWH(1040, 584), P((206, 226, 236), a)), q.text('1,500,000,000,000', 520, 200, 70, a, 'big'), q.two('ticks of waiting', '声嘀嗒，都在等', 520, 290, 54, a, 'body', glow=0, zk=.8))); return p.im


@scene
def credit(s, u, t):
    st = s.line(1)[0] + .15; v = min(u, st); off = ramp(u, st, st + .12); S = Scene(); ground(S, (.20, .27, .36)); S.many(town()); roads(S); traffic(S, s.start + v, power=1 - off) if off < 1 else None; S.idiot(-7.0 + 2.6 * v, .02, 3.6, PI / 2, 1.5, 1., s.start + v, blink=False); im = shoot(S, ((0, 9.5 - .03 * u, 13.6), (0, .4, 1.6), 38), hour('dusk', 'night', .35 + .65 * off), ap=6, area=17, focus=11); p = Pen(im); a = ease(u, .3, .7) * (1 - off * .55); p.text('A Very Fast Idiot', 960, 250, 104, a, 'big', CREAM, glow=1, gcol=NAVY); p.text('飞快的傻瓜', 960, 350, 60, a, 'zh', CREAM, sp=8, glow=1, gcol=NAVY); p.text('Uio & Claude', 960, 460, 50, a, 'body', (255, 196, 40), glow=1, gcol=NAVY); return p.im

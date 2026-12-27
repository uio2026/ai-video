"""The seventeen shots. Each takes (shot, seconds since it began, seconds since the film began) and returns a picture (BGRA)."""
import math
import numpy as np, skia
import engrave as E, relief
from engrave import W, H, NX, NY, NW, NH, ease, out, ramp, lerp, bump, clamp, rnd, cut, spot, tw
from note import Note, RED, P, curve, rosette
SCENES = {}
def scene(f): SCENES[f.__name__] = f; return f
R = {k: i for i, k in enumerate(relief.NAMES)}; CX, CY = NX + NW / 2, NY + NH / 2; PI = math.pi
def wave(x, z, t, k): return k * (.34 * math.sin(x * .8 + z * .35 + t * 1.5) + .20 * math.sin(x * 1.5 - z * 1.1 + t * 2.1) + .11 * math.sin(z * 2.6 + x * .7 - t * 2.6))
def gnd(x, z): return .05 + .04 * math.sin(x * .9 + math.sin(z * .7) * 1.3) + .012 * math.sin(x * 3.7 + z * 2.1 + math.sin(z * 3))
def path(t, *k):
    """Numbers that glide from one key to the next: (time, value or tuple)."""
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: q = ease(t, a, b); return tuple(lerp(i, j, q) for i, j in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, q)
    return k[-1][1]


# ---------- places that come back ----------
def bed(t, eye, at, fov=34, stone=None, fish=None):
    """The bottom of the sea. The fish turns to look at whatever is said."""
    st = stone or (-.4, .92, 0, 1.15, .32, -.26, 0); f = fish or (1.95, 1.15, .7, .82, .35, 0, 0); f = (f[0] + .10 * math.sin(t * .6), f[1] + .06 * math.sin(t * .9), *f[2:]); return cut('bed', (eye, at, fov), t, [st, f])
def voyage(t, k, cam, rope=1., stone=None, dark=0., flash=0., drift=0.):
    """The canoe with the raft behind it, on waves of strength k."""
    bx, rx = 1.7, -2.2 - drift; hb, hr = wave(bx, 0, t, k), wave(rx, .3, t, k); tb, tr = math.atan((wave(bx + .9, 0, t, k) - wave(bx - .9, 0, t, k)) / 1.8), math.atan((wave(rx + .7, .3, t, k) - wave(rx - .7, .3, t, k)) / 1.4)
    s = stone or (rx, hr + .42, .3, .92, 0, -PI / 2 + .10, tr); return cut('sea', cam, t, [(bx, hb + .12, 0, 1, .12, .05 * math.sin(t * 1.7), tb), (rx, hr + .16, .3, 1, .1, 0, tr), s], [k, flash, rope, dark])
STONES = [(-2.7, 1.02, .8, 1.05, .30, -.12), (-.55, .76, 1.5, .75, .10, -.12), (1.25, .98, .8, 1.0, -.2, -.1), (3.05, .62, 1.7, .6, -.4, -.1)]
def island(t, cam, crowd=(), cross=0., night=0., stones=STONES, pole=None, house=True, sky=0.):
    o = [*stones] + [(0, 0, 0, 0)] * (6 - len(stones)) + [(.55, .05, -3.0, 1.12 if house else 0, 1.02), (3.9, 0, -1.6, 3.7), (-4.9, 0, -1.4, 3.1)] + [(x, gnd(x, z), z, s, 0, 0, l) if len(q) else 0 for q in crowd for x, z, s, l in [(*q, 0.)[:4]]]
    if pole: o += [(0, 0, 0, 0)] * (30 - len(o)) + [(*pole[0], 0), (*pole[1], 0)]
    a = [0.] * 32; a[0], a[1], a[2], a[30] = cross, night, float(bool(pole)), sky; return cut('island', cam, t, o, a, sun=(-.5, .7, .5) if night else (.5, .8, .45))
def medals(cam, items, crowd=(), floor=False, sun=(.45, .75, .6)):
    """items: (x, y, z, radius, relief, yaw, pitch, depth)."""
    o, a = [], [0.] * 32
    for i, q in enumerate(items): x, y, z, r, k, yaw, pit, d = (*q, *(0, 0, 0, 1, 0, 0., 0., 1.)[len(q):]); o.append((x, y, z, r, yaw, pit)); a[i], a[8 + i] = R[k] if isinstance(k, str) else k, d
    for i, q in enumerate(items): a[16 + i] = float(q[4] == 'cash')
    o += [(0, 0, 0, 0)] * (8 - len(o)) + [(*q, 1.)[:4] for q in crowd]; a[24] = float(floor); return cut('medals', cam, 0., o, a, sun)
def head(p, s): return spot((p[0], gnd(p[0], p[1]) + p[2] * .86, p[1]))[:2]


@scene
def storm(s, u, t):
    st, cu = s.cue('storm'), s.cue('cut') + .5; L = [s.line(i)[0] for i in range(6)]; n = Note('sea', t, '1', 'STONE')
    if u < cu + 1.0:
        k = lerp(.42, 1.0, ease(u, st - .6, st + 2.2)); d = ease(u, st - .8, st + 1.2); fl = max([bump(u, a, a + .22, .07) * b for a, b in ((st + .5, 1), (st + .85, .6), (cu - .9, 1.), (cu + .5, .7))]); dr = 1.5 * ease(u, cu, cu + 2.4); go = clamp(u - cu, 0, 9)
        stone = None if u < cu + .25 else (-2.4 - dr, .25 - 1.5 * max(0, go - .25) ** 1.6, .5, .92, 0, -PI / 2 + 1.2 * ease(go, .2, 1.2), .3 * go)
        e = path(u, (0, (-1.6, 1.5, 9.8)), (st, (.2, 1.4, 8.8)), (cu, (-.5, 1.45, 8.0))); q = path(u, (0, (.2, 1.0, 0.)), (cu, (-.5, .75, 0.))); n.print(voyage(t, k, (e, q, 33, .05 * d * math.sin(t * 1.3)), 1. if u < cu else 1 - ramp(u, cu, cu + .35), stone, d, fl, dr))
        if u < cu: a = bump(u, s.cap(0, 1) + .2, st - .5); n.tag('a very large sum', '一大笔钱', *(np.array(spot((-2.2, .7, .3))[:2]) + (-60, -190)), 44, a, tail=spot((-2.2, .55, .3))[:2])
    elif u < L[2] + 1.6:
        g = u - cu - 1.0; T_ = L[2] + .6 - cu; y = lerp(3.4, .92, out(g, 0, max(T_ * .8, 1))); k = 1 - ramp(g, 0, max(T_ * .8, 1)); n.print(bed(t, (.4, 1.3, 5.6), (0, 1.15, 0), 36, (-.4 + .5 * k * math.sin(g * 2), y, 0, 1.15, .32 + 1.4 * k, -.26 + 1.1 * k, .5 * k), (4.2, 1.2, -.6, .8, PI * .9)), ease(g, 0, .3))
    elif u < L[4] - .1:
        v = u - L[2] - 1.6; nod = ease(u, s.cue('agreed') - .1, s.cue('agreed') + .3); C = [(-2.0 + .62 * i + .2 * math.sin(i * 5), 3.0 + .35 * math.sin(i * 2.3), .60 + .06 * math.sin(i * 7), .16 * math.sin(t * 2 + i * 2) * (1 - nod) + .10 * math.sin(t * 7 + i) * nod) for i in range(8)]
        e = path(v, (0, (1.6, 1.5, 9.2)), (14, (.3, 1.35, 7.6))); n.print(island(t, (e, (.1, 1.15, 0), 36), C), ease(v, 0, .3))
        a = ease(u, s.cue('splendid') - .1, s.cue('splendid') + .3) * (1 - ease(u, L[3] - .4, L[3] - .1)); h = head(C[2], s); n.tag('It was splendid.', '那石头极好！', h[0] + 30, h[1] - 170, 42, a, tail=(h[0], h[1] - 24)); a = ease(u, s.cue('water'), s.cue('water') + .4); n.stamp('AGREED', '一致同意', CX + 420, CY - 210, 84, ramp(u, s.cue('agreed') + .1, s.cue('agreed') + .4))
    else:
        v = u - L[4] + .1; lk = ease(u, s.cue('ridiculous') + .2, s.cue('ridiculous') + 1.0); x = lerp(4.6, 1.95, out(v, .2, 2.6)); n.print(bed(t, path(v, (0, (.7, 1.25, 6.2)), (15, (.5, 1.0, 4.5))), path(v, (0, (.2, 1.0, 0.)), (15, (.35, .95, 0.))), 34, None, (x, 1.15, .7, .82, lerp(PI * .92, PI * 1.62, lk), 0, 0)), ease(v, 0, .3))
        p = spot((-.4, 2.0, 0)); n.tag('still theirs', '还是他们的', p[0] - 330, p[1] + 60, 46, ease(u, s.cue('owned'), s.cue('owned') + .3) * (1 - ease(u, L[5] - .2, L[5] + .2)), tail=(p[0] - 110, p[1] + 150)); n.stamp('PAID', '已付', p[0] + 60, p[1] + 330, 96, ramp(u, s.cue('spending') + .15, s.cue('spending') + .45) if u < L[5] + .1 else 0)
    return n.finish()


@scene
def title(s, u, t):
    n = Note('sea', t, '1', 'STONE'); n.print(bed(t, path(u, (0, (.6, 2.4, 6.4)), (6, (.5, 2.2, 5.7))), (.35, 1.75, 0), 36, None, (lerp(-3.2, 3.1, ramp(u, -.6, 7)), 1.0, 1.5, .55, 0)), ease(u, 0, .4))
    a = ease(u, .3, .9); n.text('The Stone at the', CX, 236, 118, a, sp=2); n.text('Bottom of the Sea', CX, 366, 142, a, 'num', sp=2); n.text('海 底 的 石 币', CX, 452, 62, ease(u, .7, 1.3), 'zh', sp=6); return n.finish()


@scene
def yap(s, u, t):
    L = [s.line(i)[0] for i in range(5)]; n = Note('yap', t, '1', 'STONE')
    if u < L[1] - .1:
        n.print(voyage(t, .42, (path(u, (0, (1.2, 1.5, 9.5)), (8, (-1.4, 1.5, 8.6))), (.0, .95, 0), 33)), ease(u, 0, .3)); a = ease(u, s.cue('four') - .1, s.cue('four') + .4); x0, x1 = CX - 560, CX + 560; k = ease(u, s.cue('four') - .1, s.cue('four') + 1.4); n.line(x0, 190, x1, 190, 9, a, n.pap, k); n.line(x0, 190, x1, 190, 3.4, a, None, k)
        for x, en, zh in ((x0, 'Palau', '帕劳'), (x1, 'Yap', '雅浦')): n.c.drawCircle(x, 190, 13, P(n.ink, a if x == x0 or k > .95 else 0)); n.two(en, zh, x, 250, 44, a if x == x0 or k > .95 else 0)
        n.two('400 km', '四百公里', CX, 172, 54, a, 'num', zk=.5, gap=1.4)
    elif u < L[4] - .1:
        v = u - L[1] + .1; C = [(-.2, 2.6, .66, .05 * math.sin(t * 2)), (1.0, 2.9, .62, .05 * math.sin(t * 2.3 + 1))]; big = [(-1.8, 1.52, .6, 1.55, .28, -.10), *STONES[2:]]; kn = ease(u, L[3] - .2, L[3] + .6); C += [(-3.0 + .52 * i, 3.6 + .3 * math.sin(i * 4), .56, .05 * math.sin(t * 2 + i)) for i in range(5)] + [(1.75 + .42 * i, 3.1 + .3 * math.sin(i * 3), .56, .05 * math.sin(t * 2 + i)) for i in range(4)] if kn > 0 else []
        for i in range(2, len(C)): q = C[i]; C[i] = (q[0] + (1 - out(u, L[3] - .2, L[3] + 1.2)) * (5 if q[0] > 0 else -5), *q[1:])
        n.print(island(t, (path(v, (0, (1.4, 1.5, 9.4)), (14, (-.2, 1.45, 8.0))), (.0, 1.35, 0), 37), C, stones=big, house=False), ease(v, 0, .3)); p = spot((-1.8, 2.4, .9)); sw = u > s.cue('hers') - .05; a = ease(u, s.cue('owners') - .2, s.cue('owners') + .2) if not sw else 1.
        n.tag(*(('HERS', '她的') if sw else ('HIS', '他的')), p[0] + 330, p[1] - 10, 52 + 10 * (bump(u, s.cue('hers') - .05, s.cue('hers') + .4, .15)), a * (1 - ease(u, L[4] - .5, L[4] - .1)), RED if sw else None, tail=(p[0] + 60, p[1] + 60))
        if kn > .3:
            h = [head(q, s) for q in C]
            for i in range(len(h)):
                for j in range(i + 1, len(h)):
                    if rnd(i, j, 3) < .5: n.arc(h[i], h[j], 60 + abs(h[i][0] - h[j][0]) * .22, 2.4, .9, RED, ease(u, s.cue('everybody') + .06 * i, s.cue('everybody') + .9 + .06 * i))
    else:
        v = u - L[4] + .1; go = max(0, u - s.cue('twenty')) * .32; x0 = -1.4 + go; by = .10 * abs(math.sin(t * 5)); C = [(x0 + (-1.7 + .38 * i if i < 10 else -1.7 + .38 * (i - 10)), .9 if i < 10 else 1.9, .62, .10 * math.sin(t * 5 + i)) for i in range(20)]; k = ease(u, s.cue('twenty') - .6, s.cue('twenty') + .3)
        C = [(q[0] - 6 * (1 - k), *q[1:]) for q in C]; lift = .55 * k; big = [(x0 + .02, 1.16 + lift + by * k, 1.4, 1.1, 0, 0), (3.2, .98, -.2, 1.0, -.2, -.1)]; n.print(island(t, ((.4, 1.5, 9.4), (.1, 1.3, 0), 37), C, 0., 1., big, ((x0 - 2.0, 1.16 + lift + by, 1.4), (x0 + 2.1, 1.16 + lift + by, 1.4)) if k > .5 else None, True), ease(v, 0, .3))
        a = ease(u, s.cue('quiet'), s.cue('quiet') + .3); n.tag('shhh', '嘘……', CX + 330, 230, 50, a)
    return n.finish()


@scene
def barter(s, u, t):
    L = [s.line(i)[0] for i in range(5)]; n = Note('barter', t, '?', '')
    if u < L[2] - .1:
        q = [('hen', s.cue('chicken')), ('shoe', s.cue('shoes')), ('scissors', s.cue('haircut')), ('carrot', s.cue('vegetarian'))]; X = (-2.55, -.85, .85, 2.55); it = []
        for i, (k, c) in enumerate(q): a = out(u, c - .35, c + .35); it.append((X[i], .1 + 2.4 * (1 - a) ** 2, 0, .74 if a > 0 else 0, k, (1 - a) * 5 + .16 * math.sin(t * .8 + i), -.12, .9))
        n.print(medals(((0, .35, 7.2), (0, .02, 0), 33), it), ease(u, 0, .3)); b = 1 - ease(u, L[1] - .3, L[1]); n.two('Once upon a time', '很久很久以前', CX, CY, 118, ease(u, .3, .8) * b)
        for i, (k, c) in enumerate(q[1:]): x = CX + (X[i] + X[i + 1]) / 2 * 193; a = ease(u, c + .2, c + .5); n.arc((x - 62, 260), (x + 62, 260), 46, 5, a, None, ease(u, c + .1, c + .6)); n.line(x + 62, 260, x + 46, 240, 5, a); n.line(x + 62, 260, x + 38, 262, 5, a)
        a = ease(u, s.cue('vegetarian') + .3, s.cue('vegetarian') + .7); x = CX + X[0] * 193
        for k in (1, -1): n.line(x - 110 * k, CY - 125, x + 110 * k, CY + 95, 26, a, n.pap); n.line(x - 110 * k, CY - 125, x + 110 * k, CY + 95, 13, a, RED)
        for i, (en, zh) in enumerate((('me', '我'), ('shoemaker', '鞋匠'), ('barber', '理发师'))): n.two(en, zh, CX + (X[0], X[1], X[2])[i] * 193, 730, 46, ease(u, (s.cue('chicken'), s.cue('shoemaker'), s.cue('barber'))[i], (s.cue('chicken'), s.cue('shoemaker'), s.cue('barber'))[i] + .3))
    elif u < L[4] - .1:
        v = u - L[2] + .1; x = lerp(-3.4, 3.2, ramp(v, 0, L[4] - L[2])); k = math.sin(t * 5); n.print(island(t, (path(v, (0, (-1.0, 1.6, 9.0)), (14, (1.4, 1.5, 7.6))), (x * .25, 1.1, 0), 36), [(x, 2.4, .8, .10 * k), (x - .75, 2.0, .7, .10 * math.sin(t * 5 + 2))], stones=[], house=False), ease(v, 0, .3)); p = head((x, 2.4, .8), s); n.text('?', p[0] + 10, p[1] - 50, 110, .5 + .5 * math.sin(t * 3) ** 2, 'num', RED)
        n.tag('to the barter economy', '前方：物物交换经济', CX + 330, 250, 40, ease(u, s.cue('looking', 0) - 2.2, s.cue('looking', 0) - 1.8))
    else:
        v = u - L[4] + .1; g = ease(u, s.cue('take') - .1, s.cue('take') + 1.0); n.print(medals(((0, 1.15, 6.6), (0, .95, 0), 33), [(lerp(-.9, .9, g), 1.25 + .5 * math.sin(g * PI), .3, .52, 'shoe', .15 * math.sin(t), -.05, .9)], [(-2.0, 0, 0, 1.5), (2.0, 0, 0, 1.4)], True), ease(v, 0, .3)); a = ease(u, s.cue('owe') - .1, s.cue('owe') + .3); n.tag('I owe you one.', '欠你一次。', CX + 385, 200, 50, a, tail=(CX + 440, 330))
    return n.finish()


@scene
def clay(s, u, t):
    L = [s.line(i)[0] for i in range(6)]; n = Note('clay', t, '3000', 'BC')
    if u < s.cue('barley') - .5:
        w = u - L[0]; rx, ry = .55 + .28 * math.sin(u * 1.9), .1 + .30 * math.sin(u * 1.1); wr = 1 - ease(u, L[1] - .3, L[1] + .5); n.print(cut('tablet', (path(u, (0, (.7, 1.3, 5.6)), (12, (-.3, .5, 4.2))), (.1, .02, 0), 31), t, [(0, 0, 0, 1, .15 + .12 * math.sin(u * .3), -.30, 0), (rx + 1.6 * (1 - wr), ry - .05 + .06 * abs(math.sin(u * 9)) * wr + 2.4 * (1 - wr), .42 + 1.2 * (1 - wr), 1, 0, .3, -.55)]), ease(u, 0, .3))
        n.tag('Kushim', '库辛', CX + 520, 260, 64, ease(u, s.cue('kushim') - .1, s.cue('kushim') + .3), RED, tail=(CX + 170, 400))
        for w_, en, zh, y in (('king', 'king', '国王', 250), ('poet', 'poet', '诗人', 430)): c = s.cue(w_); a = ease(u, c - .1, c + .2) * (1 - ease(u, s.cue('kushim') - .4, s.cue('kushim') - .1)); n.two(en, zh, CX - 600, y, 62, a); n.line(CX - 700, y - 16, CX - 500, y - 16, 8, a, RED, ease(u, c + .15, c + .45))
    elif u < L[3] - .1:
        v = u - s.cue('barley') + .5; b = out(u, s.cue('beer') - .4, s.cue('beer') + .3); n.print(medals(((0, .3, 6.4), (0, 0, 0), 33), [(lerp(0, -1.25, b), .05, 0, 1.12, 'barley', .15 * math.sin(t), -.08, .95), (1.25 + 3 * (1 - b), .05, .0, 1.12 if b > 0 else 0, 'mug', (1 - b) * 5 + .12 * math.sin(t + 1), -.08, .95)]), ease(v, 0, .3)); a = ease(u, s.cue('barley'), s.cue('barley') + .3); x = CX + lerp(0, -1.25, b) * 215; n.two('barley', '大麦', x, 770, 54, a); n.two('beer', '啤酒', CX + 1.25 * 215, 770, 54, ease(b, .6, 1))
    elif u < L[5] - .1:
        v = u - L[3] + .1; a = ease(v, 0, .3); b = out(u, s.cue('three') - .3, s.cue('three') + .4); pay = ease(u, s.cue('barley', 2) - .2, s.cue('barley', 2) + .3); cnt = ease(u, s.cue('silver', 1) - .2, s.cue('silver', 1) + .3)
        n.print(medals(((0, .3, 6.4), (0, 0, 0), 33), [(-1.35, .05, 0, .55 + .06 * cnt, 'rosette', t * .5, -.1, .5), (1.45, .05, 0, 1.02 * b + .06 * pay, 'barley', .15 * math.sin(t), -.08, .95)]), a); n.text('=', CX - 30, CY + 40, 170, b, 'num'); n.two('1 shekel of silver', '一舍客勒白银', CX - 330, 720, 50, a); n.two('300 litres of barley', '三百升大麦', CX + 330, 770, 50, b); n.tag('for counting', '用来计算', CX - 330, 220, 44, cnt); n.tag('for paying', '用来付账', CX + 330, 170, 44, pay)
    else:
        v = u - L[5] + .1; a = ease(v, 0, .3); x0, x1, y = CX - 640, CX + 640, CY + 90; k = ease(u, L[5], L[5] + 3.6); n.line(x0, y, x1, y, 5, a, None, k); n.two('3000 BC', '公元前3000年', x0, y + 76, 44, a, 'num'); n.two('600 BC', '公元前600年', x1, y + 76, 44, ease(k, .9, 1), 'num')
        for i in range(25): x = x0 + (x1 - x0) * i / 24; n.line(x, y - 14, x, y, 3, a * (k * 24 >= i))
        for i, (w_, en, zh) in enumerate((('prices', 'prices', '价格'), ('loans', 'loans', '贷款'), ('interest', 'interest', '利息'))): c = s.cue(w_); n.tag(en, zh, CX - 420 + 420 * i, CY - 110, 56, ease(u, c - .1, c + .2), tail=(CX - 420 + 420 * i, y))
        c = s.cue('coin'); n.tag('coins: 0', '硬币：0', CX, CY - 290, 62, ease(u, c - .5, c - .1), RED)
    return n.finish()


@scene
def coin(s, u, t):
    L = [s.line(i)[0] for i in range(3)]; n = Note('coin', t, '1', 'LION')
    if u < L[1] - .1:
        w = s.cue('stranger'); C = [(-2.7 + .55 * i, .3 * math.sin(i * 3), 0, 0) for i in range(5)]; k = out(u, w - .8, w + .8); go = max(0, u - s.cue('somewhere')) * 1.0; b = [(q[0], 0, q[1], 1.0) for q in C] + [(5.5 - 3.4 * k + go * .9, 0, .4 + .1 * go, 1.25)]; n.print(medals(((0, 1.2, 7.4), (0, .75, 0), 33), [], b, True), ease(u, 0, .3)); h = [spot((q[0], .9, q[2]))[:2] for q in b]
        for i in range(5): [n.arc(h[i], h[j], 40 + 26 * (j - i), 3, .9, RED, ease(u, .5 + .1 * i, 1.4 + .1 * i)) for j in range(i + 1, 5)]
        n.text('?', h[5][0], h[5][1] - 70, 120, ease(u, w, w + .3), 'num')
    elif u < L[2] - .1:
        v = u - L[1] + .1; c = s.cue('hit') + .12; y = 1.55 + .15 * math.sin(v * 2) if u < c - .75 else lerp(1.7, 2.4, ease(u, c - .75, c - .2)) if u < c - .2 else lerp(2.4, .06, ramp(u, c - .2, c) ** 2) if u < c else .06 + 2.4 * ease(u, c + .25, c + 1.1); jig = .05 * math.exp(-6 * max(0, u - c)) * math.sin(60 * (u - c)) if u > c else 0; k = float(u >= c)
        n.print(cut('anvil', (path(u, (L[1], (2.2, 1.9, 6.2)), (c, (1.4, 1.9, 5.4)), (c + 2.2, (.5, 2.4, 3.2))), path(u, (L[1], (.1, .3, 0.)), (c, (.1, .2, 0.)), (c + 2.2, (0., -.25, 0.))), 34), t, [(0, y + jig, 0, 1), (0, -.30 + jig, 0, .55)], [k]), ease(v, 0, .3))
        if u > c: [n.line(CX + math.cos(a) * r0 - 60, CY + 120 + math.sin(a) * r0 * .5, CX + math.cos(a) * (r0 + 70) - 60, CY + 120 + math.sin(a) * (r0 + 70) * .5, 5, 1 - ramp(u, c, c + .35), RED) for a in np.linspace(0, 2 * PI, 16)[:-1] for r0 in (180 + 700 * (u - c),)]
    else:
        v = u - L[2] + .1; tr = max(0, 1 - v / 1.4); n.print(medals((path(v, (0, (0, .3, 6.8)), (8, (0, .1, 4.4))), (0, 0, 0), 33), [(0, 0, 0, 1.25, 'lion', 7 * tr * tr + .28 * math.sin(t * .9), -.05, 1.)], sun=(.45 + .5 * math.sin(t * .5), .75, .6)), ease(v, 0, .3)); n.tag('checked', '验过了', CX - 610, 270, 56, ease(u, s.cue('checked') - .1, s.cue('checked') + .2)); a = ease(u, s.cue('me') - .1, s.cue('me') + .2); n.tag('me', '我', CX + 610, 270, 56, a); n.line(CX + 545, 270, CX + 675, 270, 9, a, RED, ease(u, s.cue('me') + .1, s.cue('me') + .4)); n.tag('the lion', '这头狮子', CX + 610, 620, 56, ease(u, s.cue('lion', 1) - .1, s.cue('lion', 1) + .2), RED)
    return n.finish()


@scene
def tally(s, u, t):
    L = [s.line(i)[0] for i in range(3)]; n = Note('tally', t, '1/2', 'STICK'); b = s.cue('burn')
    if u < b - .4:
        k = ease(u, s.cue('split') - .1, s.cue('split') + .5) * (1 - ease(u, s.cue('grain') - .5, s.cue('grain') + .1)) + .7 * ease(u, L[1] - .1, L[1] + .6); n.print(cut('tally', (path(u, (0, (1.6, 1.3, 6.8)), (16, (-.6, 1.6, 5.6))), (0, 0, 0), 34), t, [(0, .52 * k, 0, 1, .1, .25, .10 * k), (0, -.52 * k, .15 * k, 1, .1, .25, -.05 * k)]), ease(u, 0, .3)); a = ease(u, s.cue('half') - .4, s.cue('half')) * (1 - ease(u, s.cue('grain') - .5, s.cue('grain') - .2)); n.tag('yours', '你的', CX + 610, CY - 190, 50, a); n.tag('mine', '我的', CX + 610, CY + 190, 50, a); n.stamp('A PERFECT FIT', '严丝合缝', CX, 700, 58, ramp(u, s.cue('never') - .1, s.cue('never') + .2) if u < L[1] else 0, -4); n.two('700 years', '七百年', CX, 720, 96, ease(u, s.cue('seven') - .1, s.cue('seven') + .3) * (1 - ease(u, s.cue('then') - .2, s.cue('then'))), 'num'); n.two('1834', '', CX, 740, 120, ease(u, s.cue('then'), s.cue('then') + .3), 'num')
    else:
        v = u - b + .4; f = ease(u, s.cue('underneath') - .2, s.cue('underneath') + 1.8); n.print(cut('palace', (path(v, (0, (1.8, 1.0, 10.2)), (10, (.4, 1.3, 7.8))), (.4, 1.75, 0), 34), t, [], [f], sun=(.5, .8, .5)), ease(v, 0, .3)); n.text('1834', NX + 190, 230, 110, 1 - ease(u, s.cue('underneath') - .2, s.cue('underneath') + .4), 'num'); n.stamp('RECORDS DESTROYED', '账本已销毁', CX - 60, 730, 74, ramp(u, L[2] + .9, L[2] + 1.2), -5)
    return n.finish()


@scene
def paper(s, u, t):
    L = [s.line(i)[0] for i in range(5)]; n = Note('paper', t, '1024', '')
    PILES = [(-3.1, 0, -.4, 13), (-2.25, 0, -1.0, 9), (-2.35, 0, .3, 6), (3.3, 0, -.6, 15), (2.5, 0, -1.2, 10)] + [(0, 0, 0, 0)] * 5
    if u < L[2] - .1:
        r = s.cue('receipt'); nb = s.cue('receipt', 1) if len([1 for w in s.words if w[0] == 'receipt']) > 1 else r + 4; left = ease(u, s.cue('left') - .2, s.cue('left') + .6); h = lerp(3, 26, ease(u, s.cue('iron') - 1.5, s.cue('exercise'))); x = lerp(2.2, -1.1, ramp(u, 0, L[1])); wob = .05 * math.sin(t * 6); P_ = list(PILES)
        if left > .5: P_[5] = (.7, 0, -.2, 24); h = 0
        o = P_ + [(x, .02, .7, 1.15, 0, 0, wob * (1 - left))]; o += [(lerp(-.2, x + .1, out(u, r - .3, r + .4)), 1.75 + .06 * math.sin(t * 2), .9, 1. if u > r - .3 else 0, .1, 1.15, .06 * math.sin(t))]; a = [h, 0, 0, 0]; n.print(cut('iron', (path(u, (0, (.6, 1.8, 8.4)), (17, (-.4, 1.7, 7.0))), (0, 1.35, 0), 35), t, o, a), ease(u, 0, .3)); n.tag('exercise', '健身', CX + 420, 230, 50, bump(u, s.cue('exercise') - .1, L[1] - .1, .2)); c = s.cue('wanted') if any(w[0] == 'wanted' for w in s.words) else r + 3; p = spot((.7, 1.4, -.2)); n.tag('nobody wants it', '没人要', p[0] + 260, p[1] - 160, 44, bump(u, c - .1, L[2] - .2, .2), tail=(p[0] + 30, p[1] + 10))
    else:
        v = u - L[2] + .1; al = s.cue('stop'); hh = .25 + .10 * v + 5.5 * ramp(u, al + .2, L[4] + 8) ** 1.3; m = 10; o = [(0, 0, 0, 0)] * 10 + [(-2.3, .02, .4, 1.2, 0, 0, .04 * math.sin(t * 3))]
        for i in range(m): c = (v * .55 + i / m) % 1; o.append((lerp(-3.8, 1.2, c) + .3 * math.sin(i * 4), 3.4 - .4 * c + 1.0 * math.sin(c * PI) - (3.2 - min(hh, 2.6)) * c * c, lerp(-.8, .3, c) + .4 * math.sin(i * 3), 1, .5 * math.sin(i + t), .5 + .5 * math.sin(i * 2 + t * 1.3), .4 * math.sin(i * 5 + t)))
        n.print(cut('iron', (path(v, (0, (.4, 1.6, 7.6)), (9, (.0, 1.8, 7.2)), (18, (-.4, 2.3, 8.4))), path(v, (0, (-.3, 1.4, 0.)), (18, (-.1, 1.9, 0.))), 36), t, o, [0, hh, 1.2, .3]), ease(v, 0, .3)); n.two('1024', '', NX + 230, 240, 120, ease(v, .3, .7) * (1 - ease(u, L[3] - .3, L[3])), 'num'); n.tag('Marco Polo', '马可·波罗', NX + 420, 330, 50, bump(u, s.cue('marco'), L[4] - .2, .25), tail=(NX + 420, 480)); n.stamp('STOP', '停', NX + 330, 300, 110, ramp(u, al - .05, al + .2))
    return n.finish()


GOLD = [(-1.35, .17, 0, 1), (0, .17, 0, 1), (1.35, .17, 0, 1), (-.68, .52, 0, 1, .05), (.68, .52, 0, 1, -.04), (0, .87, 0, 1, .1)]
@scene
def bank(s, u, t):
    L = [s.line(i)[0] for i in range(8)]; n = Note('bank', t, '1650' if u < L[3] else '1000', '')
    def slip(x, y, w=190, deg=0., a=1., owe=False):
        if a <= .01: return
        n.c.save(); n.c.translate(x, y); n.c.rotate(deg); r = skia.Rect.MakeXYWH(-w / 2, -w * .3, w, w * .6); n.c.drawRect(r, P(n.pap, a)); n.c.drawRect(r, P(RED if owe else n.ink, a, 3)); rosette(n.c, -w * .27, 0, w * .19, RED if owe else n.ink, a * .9, 1., t * .5, (12, 5, 2)); n.text('1 bar', w * .16, 2, w * .15, a, 'body', RED if owe else None, halo=0); n.text('金条一根', w * .16, w * .13, w * .10, a, 'zh', RED if owe else None, halo=0); n.c.restore()
    if u < L[3] - .1:
        o = [(q[0], q[1] + 2.6 * (1 - out(u, .2 + .3 * i, .9 + .3 * i)) ** 2, *q[2:]) if u > .2 + .3 * i else (0, 0, 0, 0) for i, q in enumerate(GOLD)] + [(0, 0, 0, 0)] * 6; back = bump(u, L[1] + 1.4, L[2] - .1, .5); o += [(-3.0, 0, .7, 1.25, 0, 0, .04 * math.sin(t * 2)), (2.8 + 1.2 * (1 - back), 0, .8, 1.1 if back > .02 else 0, 0, 0, .06 * math.sin(t * 5))]
        n.print(cut('gold', (path(u, (0, (1.6, 1.8, 7.6)), (19, (-.4, 1.6, 6.6))), (0, .95, 0), 34), t, o), ease(u, 0, .3)); r = s.cue('receipts'); m = 6 + int(clamp((u - s.cue('receipts', 1)) / .45, -.01, 4.99) + 1) if u > s.cue('receipts', 1) else 6
        for i in range(m): c = r + .16 * i if i < 6 else s.cue('receipts', 1) + .45 * (i - 6); k = out(u, c, c + .4); lend = ease(u, s.cue('lend') - .1 + .1 * (i - 6), s.cue('lend') + .8 + .1 * (i - 6)) if i >= 6 else 0; slip(CX - 560 + 224 * (i % 6) + (110 if i >= 6 else 0) + 900 * lend, 190 + 130 * (i // 6) - 200 * (1 - k), 200, 4 * math.sin(i * 4) + 14 * lend, ease(u, c, c + .2), i >= 6)
        a = ease(u, r + .8, r + 1.2) * (1 - ease(u, s.cue('that') - .2, s.cue('that')) if u > L[2] else 1); n.tag(f'gold: 6   receipts: {m}', f'黄金：6　收据：{m}', CX, 800, 46, a * (u < s.cue('bank') - .05), RED if m > 6 else None); n.stamp('A BANK', '银行', CX, 720, 104, ramp(u, s.cue('bank') - .1, s.cue('bank') + .2), -5)
    elif u < L[4] - .1:
        v = u - L[3] + .1; d = ease(u, s.cue('drawer') - .5, s.cue('drawer') + .5); n.print(cut('vault', (path(v, (0, (1.0, .9, 6.6)), (7, (-.5, .8, 5.4))), (0, 0, 0), 36), t, [(-1.56, .02, .55 * d, 1 if d > .2 else 0)], [1.0 * d, 0]), ease(v, 0, .3)); n.tag('borrow 1,000', '借一千块', CX, 210, 62, ease(u, s.cue('thousand') - .4, s.cue('thousand')) * (1 - ease(u, s.cue('nobody') + .2, s.cue('nobody') + .5))); c = s.cue('savings'); a = ease(u, c - .4, c)
        for k in (1, -1): n.line(CX - 330 - 130 * k, CY - 110, CX - 330 + 130 * k, CY + 150, 30, a, n.pap); n.line(CX - 330 - 130 * k, CY - 110, CX - 330 + 130 * k, CY + 150, 16, a, RED)
    else:
        # the book: two lines
        v = u - L[4] + .1; a = ease(v, 0, .3); fade = 1 - .0; n.c.save(); r = skia.Rect.MakeLTRB(CX - 700, 150, CX + 700, 800); n.c.drawRect(r, P(n.pap, a)); n.c.drawRect(r, P(n.ink, a, 4)); [n.line(CX - 700, 150 + 65 * i, CX + 700, 150 + 65 * i, 1.2, a * .5) for i in range(1, 10)]; n.line(CX + 250, 150, CX + 250, 800, 2, a); n.c.restore()
        x1, x2 = s.cue('you'), s.cue('owes'); lines = ((s.line(4)[0] + s.cap(4, 1) - s.line(4)[0], 'You owe the bank', '你欠银行', 370), (s.cap(4, 2), 'The bank owes you', '银行欠你', 590)); gone = ease(u, s.cue('crossed') - .1, s.cue('crossed') + .7); van = ease(u, s.cue('gone') - .1, s.cue('gone') + .8); back = ease(u, L[7] - .2, L[7] + .5)
        for i, (c, en, zh, y) in enumerate(lines):
            k = ramp(u, c, c + .8); b = 1 - van; col = RED if i and u > s.cue('money') - .1 and gone < .5 else None; n.text(en[:int(len(en) * k + .01)], CX - 650, y, 74, b, 'mono', col, 0, halo=0); n.text(zh, CX - 650, y + 62, 42, b * ease(k, .6, 1), 'zh', col, 0, halo=0); n.text('1,000', CX + 640, y, 92, b * ease(k, .8, 1), 'num', col, 1, halo=0); n.line(CX - 670, y - 22, CX + 660, y - 22, 9, b, None, gone)
        n.stamp('THIS IS MONEY', '这就是钱', CX + 40, 690, 66, ramp(u, s.cue('money') - .05, s.cue('money') + .2) if u < L[6] - .1 else 0, -4)
        for i, (w_, en, zh) in enumerate((('rules', 'rules', '监管'), ('rates', 'interest rates', '利率'), ('pay', 'people who pay you back', '会还钱的人'))): c = s.cue(w_, 1 if w_ == 'pay' and sum(w[0] == 'pay' for w in s.words) > 1 else 0); n.tag(en, zh, CX, 290 + 165 * i, 56, ease(u, c - .1, c + .25) * (1 - ease(u, s.cue('most') - .3, s.cue('most'))))
        n.two('most of the money there is', '世上大部分的钱', CX, 480, 92, ease(u, s.cue('most'), s.cue('most') + .4))
    return n.finish()


@scene
def hungary(s, u, t):
    L = [s.line(i)[0] for i in range(5)]; lost = ease(u, s.cue('gone') - .3, s.cue('gone') + 2.0); n = Note('hungary', t, '1946' if lost < .5 else '', '')
    z = int(1 + 19.99 * ease(u, L[1] + .5, s.cue('zeros'))); num = '1' + '0' * z; g = ' '.join([num[max(0, i - 3):i] for i in range(len(num), 0, -3)][::-1]); size = min(230, 230 * 1500 / tw(g, 230, 'num')); a = ease(u, L[1], L[1] + .5) * (1 - lost); k = 1 - .85 * lost
    rosette(n.c, CX, CY, 390, n.ink, .55 * k * ease(u, .2, 1.2), 1.2, t * (.25 + .9 * ramp(u, L[2], L[3])), (36, 9, 4)); [rosette(n.c, CX + 560 * q, CY, 210, n.ink, .45 * k * ease(u, .4, 1.4), 1., -t * .3 * q, (22, 7, 3)) for q in (-1, 1)]
    n.text(g, CX, CY + size * .34, size, a, 'num')
    c = s.cue('double'); m = max(0, u - c + .2); p = 2 ** int(min(m / .55, 9)); n.tag(f'price × {p}', f'物价 × {p}', CX, 230, 58, ease(u, c - .3, c) * (1 - ease(u, L[3] - .4, L[3] - .1)))
    n.two('one hundred quintillion', '一万亿亿', CX, 720, 64, bump(u, s.cue('words') - .3, L[4] - .1, .3), 'body')
    if lost > 0: n.c.drawRect(skia.Rect.MakeLTRB(NX + 7, NY + 7, NX + NW - 7, NY + NH - 7), P(n.pap, .5 * lost))
    return n.finish()


@scene
def crosses(s, u, t):
    L = [s.line(i)[0] for i in range(6)]; n = Note('yap', t, '1', 'STONE'); c = s.cue('cross') - .3; w = s.cue('wipes') - .1; cr = ramp(u, c, c + 1.6) if u < w else 1 - ramp(u, w, w + 1.3); work = ease(u, s.cue('mend') - .3, s.cue('mend') + .5) * (1 - ease(u, L[4] + .8, L[4] + 1.6))
    man = path(u, (L[2] - .3, 5.6), (c, -1.9), (c + 1.8, 2.4), (L[3], 5.8), (L[4], 5.8), (w, -1.9), (w + 1.5, 2.6), (L[5], 5.8)); C = [(-3.4 + .85 * i + .5 * work * math.sin(t * .7 + i * 2), 3.1 + .35 * math.sin(i * 2.3), .60 + .05 * math.sin(i * 7), (.05 + .30 * work) * math.sin(t * (2 + 3 * work) + i * 2)) for i in range(8)]
    if L[2] - .3 < u < L[3] or L[4] < u < L[5]: C.append((man, 2.35, .95, .03 * math.sin(t * 6)))
    n.print(island(t, (path(u, (0, (1.8, 1.55, 9.6)), (L[2], (.6, 1.45, 8.6)), (L[3], (-.4, 1.35, 7.6)), (37, (.6, 1.5, 9.0))), (.1, 1.15, 0), 36), C, clamp(cr)), ease(u, 0, .3)); n.two('1900', '', NX + 230, 240, 110, ease(u, .3, .7) * (1 - ease(u, L[1] - .3, L[1])), 'num')
    if len(C) > 8: h = head(C[8], s); n.text('GOVERNMENT', h[0], h[1] - 52, 34, 1, 'sc', RED, sp=2); n.text('政府', h[0], h[1] - 90, 30, 1, 'zh', RED)
    p = s.cue('poor'); r = s.cue('rich'); n.tag('fine as it is', '挺好的', CX - 330, 230, 46, bump(u, s.cue('fine') - .2, L[2] - .1, .25)); n.tag('poor', '穷', CX, 210, 74, bump(u, p - .1, L[4] + .2, .2)); n.tag('rich', '富', CX, 210, 74, ease(u, r - .1, r + .2) * (1 - ease(u, L[5] - .2, L[5] + .1)), RED); return n.finish()


@scene
def gold(s, u, t):
    L = [s.line(i)[0] for i in range(4)]; n = Note('gold', t, '1932', ''); mv = ease(u, s.cue('moved') - .3, s.cue('moved') + 1.3); d0, d1 = ease(u, L[1] + 1.6, L[1] + 2.6) * (1 - ease(u, s.cue('label') + .4, s.cue('label') + 1.2)), ease(u, L[1] + 1.9, L[1] + 2.9) * (1 - ease(u, s.cue('label') + .4, s.cue('label') + 1.2)); bx = lerp(-1.56, 1.56, mv); by = .02 + .85 * math.sin(mv * PI) ** .8; dep = lerp(d0, d1, mv); news = bump(u, L[2] - .1, s.cue('metres') - 1.6, .4) if u > L[2] - .2 else 0
    n.print(cut('vault', (path(u, (0, (1.6, 1.2, 7.4)), (L[1], (.8, 1.0, 6.6)), (L[2], (.5, .8, 5.2)), (L[3], (.9, .6, 5.0)), (28, (1.35, .35, 3.4))), path(u, (0, (0., .1, 0.)), (L[2], (0., .05, 0.)), (L[3], (.4, .05, 0.)), (28, (1.56, .06, 0.))), 36), t, [(bx, by, .60 * dep if mv in (0, 1) else .62, 1 if dep > .15 else 0, .3 * math.sin(mv * PI))], [d0, d1]), ease(u, 0, .3))
    for x, en, zh, c in ((-1.56, 'USA', '美国', L[1] + .6), (1.56, 'FRANCE', '法国', s.cue('label') - .1)): z = d0 if x < 0 else d1; p, q = spot((x, .12, z + .05)), spot((x + .29, .12, z + .05)); k = (q[0] - p[0]) / 100; n.text(en, p[0], p[1] + 10 * k, 44 * k, ease(u, c, c + .3), 'num', RED if x > 0 else None, halo=0); n.text(zh, p[0], p[1] + 27 * k, 17 * k, ease(u, c, c + .3), 'zh', RED if x > 0 else None, halo=0)
    n.tag('$  →  gold', '美元 → 黄金', CX, 220, 60, bump(u, s.cue('change') - .3, L[1] - .1, .3))
    if news > 0:
        n.c.save(); n.c.translate(CX - 60, CY); n.c.rotate(-4 + 300 * (1 - ease(news)) ** 2); n.c.scale(ease(news), ease(news)); r = skia.Rect.MakeXYWH(-560, -300, 1120, 600); n.c.drawRect(r, P(n.pap)); n.c.drawRect(r, P(n.ink, 1, 4)); n.text('THE DAILY ALARM', 0, -226, 46, 1, 'sc', sp=6, halo=0); n.line(-530, -200, 530, -200, 3); n.line(-530, -192, 530, -192, 1.4); n.text('AMERICA IS LOSING', 0, -100, 92, 1, 'num', halo=0); n.text('ITS GOLD!', 0, 2, 112, 1, 'num', RED, halo=0); n.text('美国的黄金正在流失！', 0, 74, 50, 1, 'zh', halo=0); [n.line(-520 + 360 * k, 116 + 24 * i, -200 + 360 * k - (90 if i == 6 else 0), 116 + 24 * i, 6, .5) for k in range(3) for i in range(7)]; n.c.restore()
    n.tag('a few metres', '几米', CX, 200, 56, bump(u, s.cue('metres') - .4, L[3] - .1, .25)); c = s.cue('cross'); p = spot((1.56, .10, .06)); z = 250 * ease(u, c - .1, c + .5)
    for k in (1, -1): b = ramp(u, c - .1 + .25 * (k < 0), c + .15 + .25 * (k < 0)); n.line(p[0] - 150 * k, p[1] - 110, p[0] + 150 * k, p[1] + 110, 34, .92, (18, 18, 20), b)
    return n.finish()


@scene
def nixon(s, u, t):
    L = [s.line(i)[0] for i in range(3)]; n = Note('nixon', t, '1971', ''); off = ease(u, L[2] - .05, L[2] + .25); n.print(cut('tv', (path(u, (0, (2.6, .6, 7.6)), (L[1], (1.4, .5, 6.6)), (23, (.7, .45, 6.4))), (.35, .32, 0), 36), t, [(2.75, -1.0, .7, 1, -.3)], [off]), ease(u, 0, .3))
    a = ease(u, s.cue('thirtyfive') - .2, s.cue('thirtyfive') + .2) * (1 - ease(u, s.cue('gold', 1) + .5, s.cue('gold', 1) + .9) if u > L[2] else 1); p = spot((2.75, -.75, .7)); n.tag('$35 = 1 oz', '35美元 = 1盎司', p[0] - 10, p[1] - 210, 50, a, tail=(p[0], p[1] - 20)); b = ease(u, L[2] + .3, L[2] + .7); n.line(p[0] - 170, p[1] - 214, p[0] + 150, p[1] - 214, 12, a, RED, b); n.two('Sunday, 15 August', '8月15日，星期天', NX + 370, 190, 58, bump(u, L[1], s.cue('worried') - .1, .3))
    if off > .5: q = spot((-.28, .03, .6)); n.text('WE INTERRUPT', q[0], q[1] - 30, 46, 1, 'num', halo=0); n.text('THIS PROGRAMME', q[0], q[1] + 22, 42, 1, 'num', halo=0); n.text('节目临时中断', q[0], q[1] + 74, 36, 1, 'zh', halo=0)
    c = s.cue('dollar'); k = max(0, u - c + .2)
    if k > 0: x, y = CX + 640 - 40 * k + 60 * math.sin(k * 1.7), 640 - 105 * k - 30 * math.sin(k * 2.4); n.c.save(); n.c.translate(x, y); n.c.rotate(10 * math.sin(k * 2.4)); r = skia.Rect.MakeXYWH(-150, -72, 300, 144); a = ease(k, 0, .4); n.c.drawRect(r, P(n.pap, a)); n.c.drawRect(r, P(n.ink, a, 5)); r.inset(12, 12); n.c.drawRect(r, P(n.ink, a, 1.5)); rosette(n.c, 0, 0, 62, n.ink, a, 1.1, t); n.c.drawCircle(0, 0, 32, P(n.pap, a)); n.text('1', 0, 17, 50, a, 'num', halo=0); n.c.restore()
    return n.finish()


@scene
def now(s, u, t):
    L = [s.line(i)[0] for i in range(4)]; n = Note('now', t, '1', '♪'[:0]); b = s.cue('beeps')
    if u < L[2] - .1:
        k = ease(u, .3, b - .1) * (1 - .5 * ease(u, L[1], L[1] + 1.2)); n.print(cut('phone', (path(u, (0, (2.6, 2.1, 8.6)), (10, (1.2, 2.0, 7.8))), (0, 1.35, 0), 34), t, [(lerp(1.9, .22, k), lerp(2.6, 1.66, k), lerp(1.8, .92, k), 1, -.35, -.55, .22)], [clamp(u - b, 0, 1.4)]), ease(u, 0, .3)); n.tag('beep', '嘀', CX + 360, 250, 66, bump(u, b - .05, L[1] + .2, .12), RED)
        for x, w_, sg, en, zh, v0 in ((-580, 'down', -1, 'you', '你', 104), (580, 'up', 1, 'the shop', '商店', 260)): c = s.cue(w_); a = ease(u, s.cue('somewhere') - .2, s.cue('somewhere') + .3); v = v0 + sg * 4 * (u > c); n.tag(en, zh, CX + x, 240, 50, a); n.text(f'{v}', CX + x, 460, 130 + 16 * bump(u, c, c + .5, .12), a, 'num', RED if u > c else None)
    elif u < L[3] - .1:
        v = u - L[2] + .1; k = ease(v, 0, .3); p = [(CX + 640 * math.cos(2 * PI * i / 9 + .1 * v) * (.92 + .08 * math.sin(i * 3)), CY + 5 + 275 * math.sin(2 * PI * i / 9 + .1 * v)) for i in range(9)]; g = ease(u, s.cue('agree') - .4, s.cue('agree') + .2)
        for i in range(9): [n.line(*p[i], *p[j], 1.8, k * (.35 + .4 * g), RED if g > .5 else None) for j in range(i)]
        for i, (x, y) in enumerate(p):
            a = ease(v, .06 * i, .06 * i + .3); r = skia.Rect.MakeXYWH(x - 95, y - 72, 190, 144); n.c.drawRect(r, P(n.pap, a)); n.c.drawRect(r, P(n.ink, a, 3)); m = int(3 + v * 1.2)
            for j in range(4): q = (m + j) if u > s.cue('list') + .05 * i else j; n.text(f'{chr(65 + q * 7 % 26)} > {chr(65 + q * 11 % 26)}   {q * 37 % 90 + 3}', x, y - 38 + 31 * j, 25, a, 'mono', halo=0)
        n.stamp('AGREED', '一致同意', CX, CY + 20, 84, ramp(u, s.cue('agree'), s.cue('agree') + .25))
    else:
        v = u - L[3] + .1; C = [(-3.2 + .8 * i, 3.0 + .35 * math.sin(i * 2.3), .60, .05 * math.sin(t * 2 + i)) for i in range(9)]; n.theme = 'yap'; n.print(island(t, (path(v, (0, (1.2, 1.5, 9.4)), (6, (.2, 1.4, 8.0))), (.1, 1.15, 0), 36), C), ease(v, 0, .3)); h = [head(q, s) for q in C]; c = s.cue('neighbours'); [n.arc(h[i], h[j], 50 + abs(h[i][0] - h[j][0]) * .25, 2.4, .9, RED, ease(u, c - .3 + .05 * i, c + .5 + .05 * i)) for i in range(9) for j in range(i + 1, 9) if rnd(i, j, 3) < .45]
    return n.finish()


@scene
def agree(s, u, t):
    L = [s.line(i)[0] for i in range(3)]; n = Note('all', t, '∞'[:0] or '1', ''); names = ('clay', 'lion', 'stick', 'cash', 'note', 'ingot', 'phone'); cue = [s.cue(k) for k in ('clay', 'lions', 'sticks', 'iron', 'paper', 'gold', 'beep')]; f = s.cue('same'); it = []; X = [(-2.7, .85), (-.9, .85), (.9, .85), (2.7, .85), (-1.8, -.85), (0, -.85), (1.8, -.85)]; c5 = L[2]
    for i, k in enumerate(names):
        a = out(u, cue[i] - .3, cue[i] + .3); yaw = PI * 2 * (1 - a) + PI * ease(u, f - .2 + .12 * i, f + .7 + .12 * i); q = .12 * math.sin(t * .8 + i); back = math.cos(yaw) < 0; it.append((X[i][0], X[i][1] + .04 * math.sin(t + i) - .0, 0, .76 if a > 0 else 0, 'stone' if back else k, yaw + q + (PI if back else 0), -.08, .9 if k != 'clay' else .7))
    n.print(medals(((0, .3, lerp(8.2, 7.2, ease(u, 0, 21))), (0, 0, 0), 33), it), ease(u, 0, .3) * (1 - .55 * ease(u, c5 - .3, c5 + .5)))
    k = ease(u, s.cue('remember') - .2, s.cue('remember') + 1.8); h = [spot((*x, 0))[:2] for x in X]
    if k > 0: [n.arc(h[i], h[j], 70 * math.sin(i * 3 + j), 2.6, .85, RED, ease(k, .05 * i, .4 + .05 * i)) for i in range(7) for j in range(i + 1, 7) if rnd(i, j, 5) < .62]
    c = s.cue('five'); n.two('5,000 years', '五千年', CX, CY + 20, 190, ease(u, c - .2, c + .3), 'num', zk=.45); return n.finish()


@scene
def end(s, u, t):
    n = Note('sea', t, '1', 'STONE'); L = [s.line(i)[0] for i in range(3)]; n.print(bed(t, path(u, (0, (2.6, 2.6, 8.8)), (12, (.45, 1.05, 4.9))), path(u, (0, (.2, 1.4, 0.)), (12, (.3, .95, 0.))), 34, None, (path(u, (L[1], 4.4), (L[2] + .3, 1.95)), 1.15, .7, .82, path(u, (L[2] - .5, PI * .95), (L[2] + 1.2, PI * 1.62)), 0, 0)), ease(u, 0, .5)); n.stamp('VALID', '有效', CX - 170, CY + 40, 120, ramp(u, s.cue('good') + .35, s.cue('good') + .65)); return n.finish()


@scene
def credit(s, u, t):
    n = Note('sea', t, '1', 'STONE'); n.print(bed(t, (.5, 2.3, 6.2), (.35, 1.8, 0), 36, None, (lerp(3.2, -3.6, ramp(u, 0, 9)), 1.05, 1.5, .55, PI)), ease(u, 0, .4)); a = ease(u, .3, .8); n.text('The Stone at the Bottom of the Sea', CX, 230, 78, a, sp=1); n.text('海底的石币', CX, 306, 48, a, 'zh', sp=6); n.two('Uio & Claude', '', CX, 400, 56, a, 'body'); return n.finish()

"""What the beam draws in each shot: python film.py ... shows it. A shot gives a list of lines and the speed of the beam."""
import functools
from lines import *
from tube import Tube, path, part_of
T = timeline()['by']; FULL = 760000.                                                 # how far the beam gets in a second
def mir(L): return L + [(p * (-1, 1), w) for p, w in L]
def man(look=0., lid=0., brow=0., mouth=0., w=1.):
    """His face, seen from the front, about 330 high."""
    o = [curve([(-86, -70), (-92, 0), (-86, 62), (-64, 112), (-30, 142), (0, 149), (30, 142), (64, 112), (86, 62), (92, 0), (86, -70)], w), curve([(-86, -66), (-98, -112), (-72, -158), (-18, -178), (44, -174), (84, -142), (97, -98), (86, -66)], w), curve([(-80, -72), (-62, -112), (-14, -128), (46, -120), (74, -98), (80, -70)], .8 * w), curve([(-14, -128), (10, -156), (50, -170)], .5 * w)] + mir([curve([(-90, -14), (-107, -24), (-111, 14), (-99, 44), (-88, 40)], .8 * w), curve([(-64, -34 - 6 * brow), (-42, -44 - 4 * brow), (-17, -35 + 7 * brow)], w), curve([(-58, 18), (-42, 24), (-24, 19)], .35 * w), curve([(-32, 46), (-44, 70), (-42, 92)], .45 * w)])
    for sx in (-40, 40): o += [curve([(sx - 20, -9), (sx, -21 + 11 * lid), (sx + 20, -9)], w), curve([(sx - 17, -6), (sx, 0), (sx + 17, -6)], .7 * w)] + ([ring(sx + 9 * look, -10, 6.5, .9 * w, n=10)] if lid < .7 else [])
    return o + [curve([(-7, -18), (-10, 24), (-20, 44), (-9, 54), (0, 57), (9, 54), (20, 44)], .9 * w), curve([(-30, 88 + 3 * mouth), (-9, 84), (0, 87), (9, 84), (30, 88 + 3 * mouth)], w), curve([(-14, 100), (0, 103), (14, 100)], .5 * w)] + mir([curve([(-52, 128), (-58, 182)], .8 * w), curve([(-58, 170), (-20, 214), (0, 236)], .9 * w), curve([(-58, 176), (-150, 214), (-236, 246), (-272, 330), (-286, 430)], w), line((-118, 204), (-232, 240), (-226, 262), (-112, 226), (-118, 204), w=.7 * w), ring(-190, 236, 5, .8 * w, n=8), ring(-160, 226, 5, .8 * w, n=8), curve([(0, 236), (-36, 300), (-46, 430)], .6 * w)]) + [line((0, 236), (0, 430), w=.6 * w), line((-10, 214), (10, 214), (14, 300), (0, 320), (-14, 300), (-10, 214), w=.7 * w)]
def side(phone=1., mouth=0., lid=.2, w=1.):
    """The same man from the side, looking right, with the telephone at his ear."""
    o = [curve([(-20, -176), (30, -168), (62, -132), (68, -92), (64, -62), (72, -46), (70, -30), (84, 4), (100, 28), (92, 40), (76, 42), (80, 56), (92 + 3 * mouth, 64 - 3 * mouth), (80, 72), (92 + 3 * mouth, 82 + 6 * mouth), (78, 92 + 5 * mouth), (84, 116 + 5 * mouth), (66, 140 + 4 * mouth), (30, 142), (-14, 116), (-38, 78)], w), curve([(-20, -176), (-78, -160), (-114, -112), (-116, -54), (-98, 0), (-86, 34), (-86, 90), (-100, 150), (-150, 196), (-236, 236), (-280, 330), (-292, 430)], w), curve([(62, -124), (24, -112), (-6, -92), (-18, -60), (-30, -36)], .8 * w), curve([(36, -46), (54, -58), (70, -54)], w), curve([(34, -28), (52, -38 + 10 * lid), (64, -26)], w), curve([(36, -24), (50, -18), (62, -24)], .6 * w), curve([(26, 142), (22, 190), (60, 240), (100, 300), (116, 430)], w), curve([(-80, 172), (-20, 214), (22, 196)], .8 * w), curve([(70, 34), (58, 44), (62, 62)], .5 * w)]
    if lid < .7: o.append(ring(55, -27, 5, .9 * w, n=8))
    if phone > 0:
        dx, dy, r = 170 * (1 - phone), 210 * (1 - phone), .7 * (1 - phone); h = handset(1.12); o += move(h, -20 + dx, 34 + dy, 1, 1.18 + r, w=w); o += [curve([(x + dx, y + dy) for x, y in q], .9 * w) for q in ([(-58, -4), (-20, -14), (14, 0), (8, 16), (-24, 8)], [(-58, 22), (-18, 14), (22, 26), (14, 42), (-22, 34)], [(-54, 48), (-14, 40), (24, 54), (14, 68), (-18, 60)], [(-46, 72), (-10, 66), (20, 78), (10, 92), (-22, 84)], [(-58, -6), (-76, 34), (-62, 96), (-40, 128)], [(-22, 86), (10, 128)])] + [curve([(-40 + dx, 128 + dy), (-30 + dx * .4, 230), (-96, 330), (-60, 430)], w), curve([(10 + dx, 128 + dy), (50 + dx * .4, 230), (40, 330), (60, 430)], w)]
    return o
def handset(k=1.): return move([curve([(-92, -20), (-74, -34), (-40, -34), (40, -34), (74, -34), (92, -20), (96, 20), (92, 34), (56, 34), (50, 12), (40, -8), (-40, -8), (-50, 12), (-56, 34), (-92, 34), (-96, 20)], 1., True, 4)], k=k)
def telephone(lift=0., w=1.):
    """A plain desk telephone without a dial, about 400 wide."""
    return [curve([(-170, 120), (-150, -10), (-110, -40), (110, -40), (150, -10), (170, 120)], w), line((-170, 120), (170, 120), (170, 138), (-170, 138), (-170, 120), w=w), ring(0, 52, 44, .7 * w, n=20), line((-110, -40), (-104, -62), (-72, -62), (-66, -40), w=.8 * w), line((110, -40), (104, -62), (72, -62), (66, -40), w=.8 * w)] + move(handset(1.45), 90 * lift, -96 - 190 * lift, 1, -.35 * lift, w=w) + ([curve([(170, 100), (240, 150), (290, 90), (250, 40), (300, 0), (260 + 60 * lift, -110)], .6 * w)] if lift > .02 else [curve([(170, 100), (230, 140), (300, 130), (380, 170)], .6 * w)])
def seat(w=1., sit=1.):
    """The chair from behind, and whoever is in it."""
    o = [curve([(-120, 0), (-134, -170), (-104, -250), (0, -268), (104, -250), (134, -170), (120, 0)], w), line((-120, 0), (120, 0), w=w), curve([(-96, -20), (-108, -160), (-84, -226), (0, -240), (84, -226), (108, -160), (96, -20)], .45 * w), line((0, 0), (0, 90), w=w)] + [line((0, 90), (x, 128), w=.8 * w) for x in (-110, -46, 46, 110)] + mir([line((-128, -70), (-176, -70), (-176, -86), (-130, -86), w=.8 * w)])
    if sit > 0: o += dim([curve([(-52, -338), (-60, -396), (-42, -446), (0, -462), (42, -446), (60, -396), (52, -338), (40, -304), (30, -288)], w), curve([(-52, -338), (-40, -304), (-30, -288)], w), curve([(-46, -340), (0, -322), (46, -340)], .6 * w), curve([(-30, -290), (-44, -264), (-130, -240), (-176, -190), (-182, -92)], w), curve([(30, -290), (44, -264), (130, -240), (176, -190), (182, -92)], w), curve([(-62, -376), (-74, -384), (-74, -350), (-60, -342)], .7 * w), curve([(62, -376), (74, -384), (74, -350), (60, -342)], .7 * w)], sit)
    return o
def clock(h, m, s, x=960, y=880, size=44, w=.8): return write(f'{int(h):02d}:{int(m):02d}:{int(s):02d}', x, y, size, w)
def room_(eye, screens=1., racks=6, w=1.):
    """The hall: a wall with maps, rows of desks with small screens."""
    o = [(np.array([(-9, 0, -12), (9, 0, -12), (9, 4.6, -12), (-9, 4.6, -12), (-9, 0, -12)], 'f8'), .7 * w), (np.array([(-9, 0, -12), (-9, 0, 6)], 'f8'), .5 * w), (np.array([(9, 0, -12), (9, 0, 6)], 'f8'), .5 * w), (np.array([(-9, 4.6, -12), (-9, 4.6, 6)], 'f8'), .5 * w), (np.array([(9, 4.6, -12), (9, 4.6, 6)], 'f8'), .5 * w)] + [(np.array([(x, 1.5, -11.9), (x + 3.8, 1.5, -11.9), (x + 3.8, 4.1, -11.9), (x, 4.1, -11.9), (x, 1.5, -11.9)], 'f8'), .8 * w) for x in (-6.4, -1.9, 2.6)]
    for z in (-8.4, -5.6):
        for i in range(racks): x = -7.2 + 2.5 * i; o += cube(x, 0, z, 1.9, .8, .8, .55 * w) + cube(x + .5, .8, z + .15, .9, .65, .5, .6 * w)
    return eye(o)
def label(tx, sub, x, y, size, w=1., upto=None): return write(tx, x, y, size, w, upto=upto)
# ------------------------------------------------------------------ the shots
def dark(s, u):
    a, b, c = s.c(1) - .4, s.c(2) - .4, s.c(2, 2) - .3
    if u < a:                                            # a point; it moves, and there is a horizon, and something under it
        V = lerp(500, 30000, ss(1.6, 6., u) ** 2.2); trees = []; R = np.random.default_rng(3)
        for i in range(17): x = 90 + 112 * i + R.uniform(-30, 30); h = R.uniform(150, 290); q = [line((x, 380), (x + R.uniform(-8, 8), 380 - h))]; q += [line((x, 380 - h * v), (x + sg * h * .26 * (1.1 - v), 380 - h * v - h * .16)) for v in (.35, .5, .65, .8) for sg in (-1, 1)]; trees += dim(q, .55) if not 760 < x < 1160 else []
        sky = [ring(1500, 110, 34, .7, n=26)] + [line((x, y), (x + 1, y), w=1.6) for x, y in R.uniform((60, 20), (1860, 150), (26, 2))]; hut = [line((880, 380), (880, 322), (1040, 322), (1040, 380)), line((868, 322), (960, 288), (1052, 322)), line((940, 380), (940, 340), (980, 340), (980, 380))]; shaft = [line((936, 380), (936, 640), w=.8), line((984, 380), (984, 640), w=.8)] + [line((936, 400 + 24 * i), (984, 400 + 24 * i), w=.35) for i in range(10)]; hall = [line((500, 640), (936, 640)), line((984, 640), (1420, 640), (1420, 860), (500, 860), (500, 640)), line((484, 624), (936, 624), w=.6), line((984, 624), (1436, 624), (1436, 876), (484, 876), (484, 624), w=.6)]; inside = [rect(560 + 150 * i, 690, 110, 70, .7) for i in range(3)] + [q for i in range(6) for q in (rect(560 + 140 * i, 810, 90, 50, .5), rect(580 + 140 * i, 784, 50, 26, .5))]
        first = [line((960 - 860 * 1, 380), (960 + 860, 380))]; L = [line((960, 540), (960 + .5, 540), w=2.2 * ss(.4, 1.2, u))] if u < 1.7 else first + trees + sky + hut + shaft + hall + inside; k = ss(1.7, a - .6, u) ** 1.6; return (L if u < 1.7 else reveal(L, .035 + .965 * k)), FULL
    if u < b: q = u - a; z = lerp(5.6, 2.3, ss(0, b - a, q)); e = Eye((0, 2.0, z), (0, 1.7, -8), 58); sit = ss(s.w(1, 'filling') - 1.2, s.w(1, 'filling') - .2, u); cx, cy = 960, 700 + 90 * ss(0, b - a, q); return reveal(room_(e), ss(0, 1.6, q)) + move(seat(1.3, sit), cx, cy, lerp(.62, 1.02, ss(0, b - a, q))), FULL
    q = u - b; p = ss(s.c(2, 1) - .2, s.c(2, 1) + .8, u); r = ss(c, c + .9, u); x = lerp(960, 600, r); return reveal(move(man(.45 * math.sin(u * .6), .9 if (u % 3.9) < .14 else .1), x, 400 + 3.5 * math.sin(u * 1.7), 1.42 + .006 * math.sin(u * 1.7)), ss(0, 1.5, q)) + reveal(move(telephone(), 1330, 560, 1.25), r) + (write('26.09.1983', 1330, 300, 40, .6, upto=int(max(q - 1.2, 0) * 9)) if r < .05 else dim(write('26.09.1983', 1330, 300, 40, .6), 1 - r)), FULL
def title(s, u):
    k = ss(.1, 2.4, u); g = 1 - ss(s.dur - .7, s.dur - .1, u); return dim(reveal(write('THE MAN WHO', 960, 380, 120, 1.2, track=1.7) + write('DID NOTHING', 960, 570, 120, 1.2, track=1.7), k) + reveal(outline('什么都没做的人', 960, 770, 116, .9, wt=300, track=22), ss(1.9, 3.6, u)), g), FULL
def nmap(lon, lat, lon0=172., lat0=52., k=1500.):
    """The North Pacific, seen from straight above."""
    a, b = np.radians(np.asarray(lon, 'f8') - lon0), np.radians(np.asarray(lat, 'f8')); p = math.radians(lat0); return np.stack([960 + k * np.cos(b) * np.sin(a), 470 - k * (math.cos(p) * np.sin(b) - math.sin(p) * np.cos(b) * np.cos(a))], 1), math.sin(p) * np.sin(b) + math.cos(p) * np.cos(b) * np.cos(a)
def pacific(w=.7):
    o = []
    for c in coast(): p, f = nmap(c[:, 0], c[:, 1]); ok = (f > .3) & (p[:, 0] > -200) & (p[:, 0] < 2100) & (p[:, 1] > -200) & (p[:, 1] < 1300); ok.sum() > 4 and o.extend(split(p, ok, w))
    return o
def gc(a, b, n=50): A, B = ball(*map(np.array, a)), ball(*map(np.array, b)); th = math.acos(A @ B); t = np.linspace(0, 1, n)[:, None]; p = (np.sin((1 - t) * th) * A + np.sin(t * th) * B) / math.sin(th); return np.degrees(np.arctan2(-p[:, 2], p[:, 0])), np.degrees(np.arcsin(p[:, 1]))
def autumn(s, u):
    a, b, c, d = s.c(0, 1) - .3, s.c(1) - .2, s.c(2) - .5, s.c(2, 1) - .3
    if u < c:
        k = reveal(pacific(.75), ss(.1, 2.2, u)); plan = dash((nmap(*gc((-150., 61.2), (127., 37.5)))[0], .55), 9, 13); real = [nmap(np.array([-150., -160., 180., 168., 158., 150., 143.5, 141.4]), np.array([61.2, 60.6, 58.4, 56.6, 54.6, 51.6, 47.8, 46.5]))[0]]; g = ss(s.w(0, 'Korean') - 1.2, s.e(0) - .2, u); o = k + (plan if u > a + .8 else []) + [cut(curve(real[0], 1.4), g)]
        e = real[0][-1]; o += [] if g <= 0 else [ring(*cut(curve(real[0], 1.4), g)[0][-1], 9, 1.4 if u < b else .0, n=12)] if g < 1 else []
        if g >= 1: hold = 1 - ss(c - .8, c - .1, u); o = dim(k, .30 * hold + .15) + [curve(real[0], 1.1 * hold)] + dim([line((e[0] - 13, e[1] - 13), (e[0] + 13, e[1] + 13)), line((e[0] - 13, e[1] + 13), (e[0] + 13, e[1] - 13))], hold) + (dim(write('269', 1180, 690, 120, 1.2), hold) if u > b else [])
        return o + dim(write('01.09.1983', 960, 880, 34, .6), 1 if u < c - .5 else 0), FULL
    if u < d:
        q = u - c; an = -1.75 + .05 * q; e = Eye((3.3 * math.cos(an), 1.9, -3.3 * math.sin(an)), (0, .28, 0), 40); L = globe(e, .7, .22); t = np.linspace(0, 2 * math.pi, 90); o = []
        for i in range(4):
            om = math.radians(40 + 90 * i); ec, sa = .70, 1.72; P = np.stack([sa * (np.cos(t) - ec), sa * math.sqrt(1 - ec * ec) * np.sin(t)], 1); inc = math.radians(63.4); X = np.stack([-P[:, 1] * math.cos(om) - P[:, 0] * -math.cos(inc) * math.sin(om) * -1, -P[:, 0] * math.sin(inc), P[:, 1] * math.sin(om) - P[:, 0] * -math.cos(inc) * math.cos(om) * -1], 1); o += dim(e([(X, 1.)]), .30); j = int((q * 3 + 22 * i + 34) % 90); m = e([(np.stack([X[j], X[j]]), 1.)])
            if m: x, y = m[0][0][0]; o += [rect(x - 9, y - 9, 18, 18, 1.1), line((x - 34, y), (x - 9, y)), line((x + 9, y), (x + 34, y)), rect(x - 34, y - 6, 20, 12, .7), rect(x + 14, y - 6, 20, 12, .7)]; f = e([(np.stack([X[j], ball(np.array([MON[0]]), np.array([MON[1]]))[0]]), 1.)]); o += [r_ for l_ in f for r_ in dash(l_, 6, 16, 40 * q)] if i in (1, 2) else []
        return reveal(L, ss(0, 1.4, q)) + reveal(o, ss(.8, 2.2, q)) + spot(e, *MON, 9, 1.2), FULL
    q = u - d; e = Eye((.1 * q - .2, 1.9, 4.4), (0, 1.25, -4), 50); o = []; done = ss(s.c(2, 2) - .2, s.c(2, 2) + .2, u)
    for i in range(6):
        z = -1.6 - 1.5 * (i // 2); x = (-2.9, 1.5)[i % 2]; o += cube(x, 0, z, 1.4, 2.5, 1.0, .8); fx = x + 1.4 if i % 2 == 0 else x; o += [(np.array([(fx, .3 + .36 * j, z + .1), (fx, .3 + .36 * j, z + .9)], 'f8'), .5) for j in range(6)]; o += [(np.array([(fx, .45 + .36 * j, z + .18 + .1 * ((k * 3 + int(u * 6) * (j + 1)) % 7)), (fx, .48 + .36 * j, z + .18 + .1 * ((k * 3 + int(u * 6) * (j + 1)) % 7))], 'f8'), 1.5) for j in range(6) for k in range(2)]
    if done > 0: R = np.random.default_rng(8); o += [(np.array([(-1.5 + .05 * np.sin(t * 3), 2.5 - 1.9 * np.sin(t * math.pi) * R.uniform(.5, 1.), -1.4 - 1.2 * i + .9 * t) for t in np.linspace(0, 1, 14)], 'f8'), .8) for i in range(4)] + [(np.array([(-.9 + .3 * i, 0, 1.0 - .2 * i), (-.9 + .3 * i, .02, 1.15 - .2 * i), (-.6 + .3 * i, .02, 1.2 - .2 * i), (-.6 + .3 * i, 0, 1.05 - .2 * i), (-.9 + .3 * i, 0, 1.0 - .2 * i)], 'f8'), .8) for i in range(3)]
    return reveal(e(o), ss(0, 1.1, q)), FULL
def missiles(e, n, h=.34, w=1.4, spread=2.2): return [l_ for i, u in enumerate(n) if u > 0 for l_ in arc(e, (MON[0] + spread * (i - 2), MON[1] + .8 * (i % 2)), (MOS[0] + .6 * (i - 2), MOS[1]), h + .03 * i, u, w)]
def pole(q=0.): return Eye((1.15 * math.cos(-1.55 + .02 * q), 2.75, -1.15 * math.sin(-1.55 + .02 * q)), (0, .24, .06), 46)
def start_(x, y, size, w=1.2, on=1.): return (write('СТАРТ', x, y, size, w, track=1.9) + [rect(x - size * 2.75, y - size * 1.42, size * 5.5, size * 1.84, .6 * w), rect(x - size * 2.85, y - size * 1.52, size * 5.7, size * 2.04, .4 * w)]) if on else []
ALARM = T['alarm'].start + 1.6
def alarm(s, u):
    a, b, c = s.c(1) - .4, s.c(1, 1) - .3, s.c(2) - .5; on = 1.6
    if u < on: e = Eye((0, 2.0, 2.3), (0, 1.7, -8), 58); return room_(e) + move(seat(1.3), 960, 790, 1.02) + clock(0, 14, 58 + u, 960, 360, 50, .9), FULL
    if u < a: q = u - on; blink = (q * 1.4) % 1 < .62 or q > 4; return start_(960, 450, 200, 1.5, blink) + move(seat(1.), 960, 850, .52), FULL
    if u < b: q = u - a; e = pole(q); return globe(e, .62, .2) + missiles(e, [.05 + .035 * q], w=1.6) + spot(e, *MON, 10, 1.) + spot(e, *MOS, 10, 1.) + write('1', 210, 300, 150, 1.3), FULL
    if u < c: q = u - b; g = s.c(1, 2) - .1 - b; return reveal(write('ДОСТОВЕРНОСТЬ', 960, 380, 84, .9), ss(0, 1.1, q)) + ([] if q < g else write('ВЫСШАЯ', 960, 620, 170, 1.6) + [rect(500, 420, 920, 236, .7)]) + [line((430, 720), (430 + 1060 * ss(.4, g, q), 720), w=1.2)] + [line((430 + 106 * i, 706), (430 + 106 * i, 734), w=.6) for i in range(11)], FULL
    q = u - c; e = pole(3 + q); return globe(e, .55, .2) + dim([x for l_ in arc(e, MON, MOS, .34, 1., .9) for x in dash(l_, 8, 14)], .7) + missiles(e, [.09 + .02 * q], w=1.6) + spot(e, *MOS, 10 + 5 * math.sin(q * 4), 1.2) + write(f'00:{29 - int(q // 60):02d}:{59 - int(q * 1.) % 60:02d}', 960, 880, 60, 1.1), FULL
def phone(s, u):
    a, b, c = s.c(0, 1) - .3, s.c(1) - .3, s.c(2) - .5
    if u < a: q = u; return reveal(move(telephone(), 960, 540, 1.9), ss(0, 1.2, q)), FULL
    if u < b:
        n = [ss(t - .2, t + .5, u) for t in (s.w(0, 'picks'), s.w(0, 'somebody'), s.w(0, 'wake'))]; o = move(telephone(ss(a, a + .5, u)), 290, 690, .95); P = [(290, 690), (740, 560), (1190, 430), (1640, 300)]
        for i, k in enumerate(n):
            if k > 0: (x0, y0), (x1, y1) = P[i], P[i + 1]; o += [cut(line((x0 + 150, y0 - 40), (x1 - 190, y1 + 60), w=.9), k)] + (reveal(move(telephone(.0), x1, y1, .95 - .12 * i), k) if i < 2 else reveal([line((1470, 400), (1810, 400), (1850, 450), (1430, 450), (1470, 400)), line((1460, 450), (1460, 540)), line((1820, 450), (1820, 540))] + [q for j in range(3) for q in (ring(1540 + 100 * j, 330, 24, 1., n=16), curve([(1500 + 100 * j, 400), (1512 + 100 * j, 366), (1540 + 100 * j, 356), (1568 + 100 * j, 366), (1580 + 100 * j, 400)], 1.))], k))
        return o, FULL
    if u < c: q = u - b; e = pole(6); return globe(e, .4, .15) + missiles(e, [.16 + .02 * q], w=1.6) + write(f'00:{27 - int(q * 1.) // 60:02d}:{40 - int(q):02d}', 960, 880, 60, 1.1), FULL
    q = u - c; k = lerp(1.5, 1.72, ss(0, 5, q)); return move(man(0, .85 if 1.9 < q < 2.05 else 0., .7, 1.2), 960, 430, k) + clock(0, 15, 41 + q, 960, 1040, 1, .0), FULL
HITS = [T['more'].start + .15, *(T['more'].start + T['more'].c(1) - .35, T['more'].start + T['more'].c(2) - .35, T['more'].start + T['more'].c(2, 1) - .3)]
def more(s, u):
    """Five of them, and more to draw than the beam can manage."""
    t = s.start + u; n = 1 + sum(t >= h for h in HITS); at_ = max([h for h in HITS if t >= h], default=s.start); q = t - at_; m = s.c(3) - .4; e = pole(8 + .5 * u); prog = [.20 + .01 * u] + [ss(0, 3., t - h) * .10 + .008 * max(t - h, 0) if t >= h else 0 for h in HITS]
    if u < m: L = globe(e, .7, .35) + missiles(e, prog, w=1.7) + spot(e, *MON, 10, 1.) + spot(e, *MOS, 10, 1.) + write(str(n), 210, 300, 170, 1.4) + start_(1500, 300, 84, 1.2, (q * 1.6) % 1 < .6 or q > 2.4); return L * 1 + globe(e, .5, .5) * max(n - 3, 0) + [x for i in range(n) for x in move(start_(0, 0, 30, .8), 300 + 330 * i, 980)], FULL * .8
    v = u - m; g = write('РАКЕТНОЕ', 960, 420, 168, 1.5, track=1.7) + write('НАПАДЕНИЕ', 960, 680, 168, 1.5, track=1.7) + [rect(150, 200, 1620, 540, .8), rect(134, 184, 1652, 572, .6)]; e2 = Eye((0, 2.2, 4.6), (0, 1.9, -8), 62); return g + room_(e2, w=.7) + globe(e, .30, .3) + g + [x for i in range(5) for x in move(start_(0, 0, 34, .9), 260 + 350 * i, 900)] + [x for i in range(5) for x in move(start_(0, 0, 34, .9), 260 + 350 * i, 130)], FULL * .75
def think(s, u):
    a, b, c, d, e_, f = s.c(1) - .3, s.c(1, 1) - .3, s.c(1, 2) - .2, s.c(2) - .4, s.c(3) - .4, s.c(4) - .5
    if u < a: k = 1 - ss(0, 1.3, u); return move(side(0, 0, .8 * ss(1.2, 1.7, u) * (1 - ss(2.6, 3.1, u)) + .1), 900, 430, 1.5) + (dim(room_(Eye((0, 2.2, 4.6), (0, 1.9, -8), 62), w=.8) * 2 + write('РАКЕТНОЕ НАПАДЕНИЕ', 960, 160, 70, 1.), k) if k > 0 else []), FULL
    if u < d:
        q = u - a; e = pole(q); R = np.random.default_rng(6); g = globe(e, .5, .15)
        if u < b: return g + missiles(e, [.32] * 5, w=1.3) + spot(e, *MOS, 10, 1.), FULL
        if u < c: n = min(int(260 * ss(b, b + 1.6, u)) + 1, 260); v = R.uniform(0, 1, (260, 6)); return g + [l_ for i in range(n) for l_ in arc(e, (-112 + 18 * v[i, 0], 34 + 15 * v[i, 1]), (30 + 60 * v[i, 2], 48 + 14 * v[i, 3]), .2 + .25 * v[i, 4], .3 + .65 * v[i, 5], .8)], FULL
        return g + missiles(e, [.36] * 5, w=1.5) + write('5', 210, 300, 170, 1.4), FULL
    if u < e_:
        q = u - d; e = Eye((.5 + .16 * q, 1.8, 4.4), (.35, 1.15, -3), 48); o = []
        for i in range(4): x = -2.6 + 1.7 * i; o += cube(x, 0, -2.4, 1.3, 2.4, .9, .8); o += [(np.array([(x + .1, .3 + .3 * j, -1.5), (x + 1.2, .3 + .3 * j, -1.5)], 'f8'), .5) for j in range(7)] if i != 2 else [(np.array([(x + .2 + .13 * j, 2.0, -1.6), (x + .15 + .13 * j + .1 * math.sin(j), 1.2, -1.3), (x + .3 + .1 * j, .1, -1.0 + .1 * (j % 3))], 'f8'), .8) for j in range(8)]
        o += cube(-.1, 0, -.6, 1.25, 2.3, .06, .8); o += [(np.array([(1.7, .0, -.6), (1.75, .75, -1.5)], 'f8'), 1.), (np.array([(2.05, 0, -.6), (2.1, .75, -1.5)], 'f8'), 1.)] + [(np.array([(1.7 + .01 * j, .12 * j, -.6 - .15 * j), (2.05 + .01 * j, .12 * j, -.6 - .15 * j)], 'f8'), .8) for j in range(1, 6)]; return reveal(e(o), ss(0, 1.2, q)), FULL
    if u < f:
        q = u - e_; hz = ss(s.c(3, 1) + .5, s.c(3, 1) + 1.4, u); R_ = 2600; cy = 760 + R_; X = np.linspace(-200, 2120, 60); ground = (np.stack([X, cy - np.sqrt(R_ ** 2 - (X - 420) ** 2)], 1), 1.); dishx = 420; o = [ground] + [line((dishx - 40, 760), (dishx, 640), (dishx + 40, 760)), line((dishx, 640), (dishx, 610)), curve([(dishx - 54, 548), (dishx - 16, 612), (dishx + 58, 640)], 1.3), line((dishx - 16, 612), (dishx + 40, 570))]; sw = (q * .9) % 1; ray = lambda an, w: line((dishx + 40, 570), (dishx + 40 + 1700 * math.cos(an), 570 - 1700 * math.sin(an)), w=w); o += [ray(.03 + .5 * i / 6, .28) for i in range(7)] + [ray(.03 + .5 * sw, 1.2)]; o += dash(ray(.03, .8), 16, 14) if hz > 0 else []; mx, my = 1690, 760 + 260; o += dim(dash(curve([(1960, 1180), (1800, 1000), (1690, 905)], 1.), 10, 10) + [ring(1690, 905, 12, 1.4, n=12)], hz) if hz > 0 else []; o += [ring(1600, 230, 130, .8), line((1600, 230), (1600 + 130 * math.cos(q * 1.6), 230 + 130 * math.sin(q * 1.6)), w=1.3), ring(1600, 230, 65, .35), line((1470, 230), (1730, 230), w=.35), line((1600, 100), (1600, 360), w=.35)]; return reveal(o, ss(0, 1., q)), FULL
    q = u - f; sw = 230 * math.sin(q * 1.7) * math.exp(-q * .10); return [ring(960, 700, 420, 1., a0=math.pi * 1.12, a1=math.pi * 1.88), ring(960, 700, 380, .5, a0=math.pi * 1.12, a1=math.pi * 1.88)] + [line((960 + 380 * math.cos(v), 700 + 380 * math.sin(v)), (960 + 420 * math.cos(v), 700 + 420 * math.sin(v)), w=.8) for v in np.linspace(math.pi * 1.12, math.pi * 1.88, 11)] + [line((960, 700), (960 + 366 * math.sin(sw / 260), 700 - 366 * math.cos(sw / 260)), w=1.8), ring(960, 700, 16, 1.2, n=14)], FULL
SAID = T['decide'].start + T['decide'].c(0, 1)
def decide(s, u):
    """He picks up the telephone. Then there is one line, and it stands still."""
    a = s.w(0, 'telephone') - .6; b = s.e(0) + .55; h = ss(a, a + .9, u); t = s.start + u; w = next((x for x in s.lines[0]['words'] if x[1] <= t <= x[2] and x[1] >= SAID - .1), None); m = .7 * abs(math.sin(u * 12)) if w else 0; k = 1 - ss(b, b + 1.1, u); f = ss(b + .1, b + 1.3, u); return dim(move(side(h, m, .15), 900, 430, 1.5), k) + ([line((960 - 760 * f, 540), (960 + 760 * f, 540), w=1.5)] if f > 0 else []), FULL
def wait(s, u):
    a = s.c(1) - .3; q = u - s.e(0) - .6; m = clamp((u - .5) / (a - .6)); sec = 21 * 60 + lerp(20, 17 * 60 + 40, m ** 1.5); o = [line((200, 540), (1720, 540), w=1.5)]
    if u < a: o += clock(0, sec // 60, sec % 60, 960, 760, 58, .9 * ss(.6, 1.6, u)); r = ss(3.6, 5.0, u) * (1 - ss(a - 2.2, a - 1.2, u)); an = u * 1.5; o += dim([ring(960, 290, 150, .8), ring(960, 290, 75, .4), line((960, 290), (960 + 150 * math.cos(an), 290 + 150 * math.sin(an)), w=1.3), line((810, 290), (1110, 290), w=.35), line((960, 140), (960, 440), w=.35)], r) if r > 0 else []
    else: o += clock(0, 39, 0 + (u - a), 960, 760, 58, .9 * (1 - ss(a + .8, a + 1.8, u)))
    return o, FULL
def sun(s, u):
    a, b = s.c(0, 1) - .4, s.c(1) - .5
    if u < b:
        q = u; R_ = 1500; cx, cy = 700, 2120 - 60 * ss(0, 8, q); k = ss(a, a + 2.2, u); X = np.linspace(-100, 2020, 80); lim = (np.stack([X, cy - np.sqrt(R_ ** 2 - (X - cx) ** 2)], 1), 1.2); f = lambda x: cy - math.sqrt(R_ ** 2 - (x - cx) ** 2); sx = 1330; sy = f(sx) - lerp(-120, 26, k); o = [lim, (lim[0] - (0, 16), .4)]; r = 62; vis = [ring(sx, sy, r, 1.6, a0=math.pi * 1. , a1=math.pi * 2.)] if sy < f(sx) + 60 else []; o += dim(vis + [line((sx + (r + 16) * math.cos(v), sy + (r + 16) * math.sin(v)), (sx + (r + 44 + 16 * math.sin(q * 3 + i)) * math.cos(v), sy + (r + 44 + 16 * math.sin(q * 3 + i)) * math.sin(v)), w=1.2) for i, v in enumerate(np.linspace(math.pi * 1.06, math.pi * 1.94, 13))], k)
        o += [rect(300, 170, 60, 60, 1.), line((230, 200), (300, 200)), line((360, 200), (430, 200)), rect(150, 178, 80, 44, .8), rect(430, 178, 80, 44, .8), line((330, 230), (330, 262)), ring(330, 276, 14, 1., n=12)] + (dash(line((338, 288), (sx - 300, f(sx - 300) - 50), w=.7), 10, 16, 60 * q) if u > a - 1.5 else []); c = ss(s.c(0, 2) - .3, s.c(0, 2) + 1., u); o += [curve([(sx - 390 + 74 * i + 20 * j, f(sx - 390 + 74 * i) - 34 - 8 * math.sin(i * 2.1) - (12 if j in (1, 2) else 0)) for j in range(4)], 1.) for i in range(6)] if c > 0 else []; o += [ring(sx - 360 + 74 * i, f(sx - 360 + 74 * i) - 50, 6 + 5 * abs(math.sin(q * 5 + i)), 2. * c, n=10) for i in range(5)] if c > 0 else []; return reveal(o, ss(0, 1.3, q)), FULL
    q = u - b; o = []; R = np.random.default_rng(12)
    for gx in range(15): o.append(line((180 + 112 * gx + 60, 180), (180 + 112 * gx - 260, 900), w=.30))
    for gy in range(8): o.append(line((240 - 45 * gy, 180 + 103 * gy), (1808 - 45 * gy, 180 + 103 * gy), w=.30))
    P = [(560, 360), (820, 610), (1130, 330), (1290, 640), (1010, 480)]
    for i, (x, y) in enumerate(P): k = ss(.6 + .25 * i, 1.2 + .25 * i, q); o += [ring(x, y, 12, 1., n=12), line((x - 22, y), (x + 22, y), w=.7), line((x, y - 22), (x, y + 22), w=.7)]; cl = np.array([(-96, 26), (-74, -20), (-30, -40), (8, -66), (52, -44), (92, -28), (106, 18), (56, 42), (-10, 36), (-56, 48)], 'f8') * (1 + .1 * i % 3) + (x + 26 - 12 * q + 8, y - 60); o += dim([curve(cl, 1., True), curve(cl * .985 + (4, -9), .5, True)], k)
    return reveal(o, ss(0, 1.2, q)), FULL
def book(e, w=1.):
    o = [(np.array([(-2.1, 0, -1.45), (0, .10, -1.45), (2.1, 0, -1.45), (2.1, 0, 1.45), (0, .10, 1.45), (-2.1, 0, 1.45), (-2.1, 0, -1.45)], 'f8'), w), (np.array([(0, .10, -1.45), (0, .10, 1.45)], 'f8'), .8 * w)]; o += [(np.array([(sx * .18, .09, z), (sx * 1.95, .01, z)], 'f8'), .42 * w) for sx in (-1, 1) for z in np.linspace(-.85, 1.25, 12)]; o += [(np.array([(x, .02 + .04 * (2.1 - abs(x)) , -.98), (x, .02 + .04 * (2.1 - abs(x)), 1.32)], 'f8'), .4 * w) for x in (-1.5, -.6, .6, 1.5)]; return o + on_wall(write('26.09.1983', 0, 0, 1, 1.), -1.05, .06, -1.08, .16, (1, 0, 0), (0, 0, -1)) + on_wall(write('ЖУРНАЛ', 0, 0, 1, .8), 1.05, .06, -1.08, .16, (1, 0, 0), (0, 0, -1))
def fist(w=1.): return [curve([(-60, -46), (-20, -56), (30, -54), (62, -40), (66, -16), (30, -10), (-30, -14)], w), curve([(62, -18), (70, 4), (34, 14), (-26, 10)], w), curve([(66, 8), (66, 32), (30, 38), (-24, 34)], w), curve([(60, 34), (54, 56), (20, 60), (-26, 56)], w), curve([(-60, -46), (-86, -10), (-84, 40), (-60, 86), (-50, 200), (-56, 330)], w), curve([(20, 60), (34, 96), (40, 200), (48, 330)], w), curve([(-40, -50), (-6, -76), (34, -84), (56, -74), (40, -58)], .9 * w)]
def log(s, u):
    a, b, c = s.c(0, 1) - .3, s.c(1) - .3, s.c(2) - .4
    if u < a: q = u; return move(man(.1, .1, -.4, -1.6), 700, 420, 1.35) + reveal(move([curve([(-80, 120), (-60, 40), (-20, 0), (60, -10), (130, 20), (150, 60), (60, 60), (10, 80), (70, 110), (40, 150), (-30, 170)], 1.)], 1300, 520, 1.5), ss(.3, 1.2, q)) , FULL
    if u < b: q = u - a; e = Eye((.5 - .1 * q, 5.9 - .12 * q, 4.1 - .1 * q), (0, -.3, .10), 40); return reveal(e(book(e)), ss(0, 1.2, q)), FULL
    if u < c:
        k1 = ss(s.w(1, 'telephone') - .5, s.w(1, 'telephone') + .3, u); k2 = ss(s.w(1, 'intercom') - .5, s.w(1, 'intercom') + .3, u); k3 = ss(s.c(1, 2) + .2, s.c(1, 2) + 1.2, u) * (1 - ss(s.e(1) + .1, s.e(1) + .9, u)); mic = [curve([(-34, -190), (-40, -240), (0, -268), (40, -240), (34, -190)], 1.), line((-34, -190), (34, -190)), line((-22, -190), (-18, -40), (18, -40), (22, -190)), curve([(18, 60), (60, 160), (20, 230), (70, 320)], .6)] + [line((-32, -216 + 12 * i), (32, -216 + 12 * i), w=.5) for i in range(-2, 3)]
        o = move(fist(), 520, 520, 1.15) + move(handset(1.5), 506, 500, 1, -1.35) if k1 >= 1 else reveal(move(fist(), 520, 520, 1.15) + move(handset(1.5), 506, 500, 1, -1.35), k1); o += reveal(move(fist(), 1400, 520, 1.15, kx=-1) + move(mic, 1390, 560, 1.2), k2); return o + dim([x for l_ in reveal(move(fist(), 960, 520, 1.15), clamp(k3 * 1.05)) for x in dash(l_, 9, 13)], .85 * k3 if k3 > .02 else 0), FULL
    q = u - c; r = [rect(560, 150, 800, 680, 1.), line((560, 150), (560, 150))] + write('ВЫГОВОР', 960, 330, 86, 1.2) + [line((640, 420 + 48 * i), (1280 - 170 * (i % 3 == 2), 420 + 48 * i), w=.5) for i in range(6)] + [curve([(1040, 760), (1080, 720), (1100, 770), (1140, 730), (1170, 764), (1250, 740)], .9)]; return reveal(r, ss(0, 1.2, q)) + dim([ring(760, 740, 60, 1.), ring(760, 740, 48, .6)], ss(1.2, 1.4, q)), FULL
def others(s, u):
    a, b = s.c(0, 2) - .3, s.c(1) - .3; e = Eye((0, .8, 6.5), (0, 1.1, -6), 50); d1 = ss(0, 1.2, u)
    if u < a: k = s.c(0, 1) - .2; n = 3 + 2 * (u > k) + (int((u - k) * 1.5) % 2 if u > k else 0); g = pole(u); return globe(g, .5, .15) + missiles(g, [.3 + .02 * i for i in range(min(n, 6))], w=1.4) + write(('1', '5', '6')[int(u * .9) % 3] if u > k else '5', 210, 300, 170, 1.3) + write('?', 0, 0, 1, 0), FULL
    q = u - a; P = [(960, 800, 1.), (960, 610, .8), (760, 450, .66), (1160, 450, .66), (960, 310, .54), (660, 330, .5), (1260, 330, .5), (960, 190, .44)]; o = []; fade = ss(s.e(1) - 1.2, s.e(1) + 1.0, u)
    for i, (x, y, k) in enumerate(P):
        z = ss(.2 + .28 * i, .8 + .28 * i, q); f = 1. if i == 0 else 1 - fade; z > 0 and o.extend(dim(reveal(move([ring(0, -78, 26, 1., n=18), curve([(-52, 0), (-44, -34), (0, -48), (44, -34), (52, 0)], 1.), line((-90, 0), (90, 0)), line((-80, 0), (-80, 40), w=.7), line((80, 0), (80, 40), w=.7), rect(48, -24, 26, 24, .8)], x, y, k * 1.25), z), f)); i and z > 0 and o.append(cut(line((P[0 if i == 1 else 1 if i in (2, 3) else 2 if i == 5 else 3 if i == 6 else 1 if i == 4 else 4][0], P[0 if i == 1 else 1 if i in (2, 3) else 2 if i == 5 else 3 if i == 6 else 1 if i == 4 else 4][1] - 130 * k), (x, y + 46 * k), w=.4 * f + 1e-3), z))
    return o, FULL
def end(s, u):
    a, b, c = s.c(1) - .5, s.c(1, 1) - .2, s.e(2) + 1.1
    if u < a:
        off = s.w(0, 'flat') + 1.6; sw = 2.2 * math.sin(u * 1.4) + math.sin(u * 3.1); o = [rect(560, 150, 800, 740, .9), line((300, 890), (1620, 890), w=.8)]; o += [rect(610 + 118 * i, 200 + 128 * j, 62, 70, .6) for i in range(6) for j in range(5)]; k = 1 - ss(off, off + .5, u); x, y = 610 + 118 * 4, 200 + 128 * 2; o += dim([line((x + 4, y + 6 + 5 * i), (x + 58, y + 6 + 5 * i), w=1.1) for i in range(12)] + [line((x + 31, y), (x + 31, y + 70))], k) if k > 0 else []; o += [line((930, 890), (930, 820), (990, 820), (990, 890), w=.8)] + [line((x_, 890), (x_ + 2 * sw, 800), (x_ + 4 + 7 * sw, 700), w=.6) for x_ in (420, 1500)] + [line((x_ + 1.6 * i * sw, 890 - 40 * i), (x_ + sg * 44 + 2.6 * i * sw, 850 - 40 * i), w=.5) for x_ in (420, 1500) for i in range(2, 5) for sg in (-1, 1)]; m = ss(s.c(0, 1) - .3, s.c(0, 1) + .4, u); return reveal(o, ss(0, 1.4, u)), FULL
    q = u - a; k = 1 - ss(c, c + 1.0, u); st = lambda x, ph: [curve([(x + 9 * math.sin(v * 5 + q * 2 + ph), 560 - 150 * v) for v in np.linspace(0, 1, 9)], .45), curve([(x + 26 + 8 * math.sin(v * 5 + q * 2.3 + ph + 1), 560 - 120 * v) for v in np.linspace(0, 1, 9)], .35)]; cup = lambda x: [line((x - 44, 580), (x - 34, 660), (x + 34, 660), (x + 44, 580), w=1.), ring(x, 580, 44, 1., ry=10, n=26), curve([(x + 42, 596), (x + 70, 600), (x + 66, 640), (x + 37, 638)], .8), ring(x, 668, 62, .7, ry=11, n=26)]; table = [line((360, 690), (1560, 690)), line((330, 716), (1590, 716)), line((360, 690), (330, 716)), line((1560, 690), (1590, 716)), line((400, 716), (380, 930), w=.8), line((1520, 716), (1540, 930), w=.8)]; chair = lambda x, sg: [line((x, 930), (x, 420), w=.8), line((x, 440), (x + sg * 16, 420), w=.6), line((x, 700), (x + sg * 130, 700), w=.8), line((x + sg * 130, 700), (x + sg * 130, 930), w=.8), line((x, 500), (x + sg * 10, 500), w=.6)]
    lamp = [line((960, 0), (960, 170), w=.6), curve([(850, 250), (890, 190), (960, 170), (1030, 190), (1070, 250)], 1.), line((850, 250), (1070, 250), w=.8)]; return dim(reveal(table + cup(700) + cup(1220) + st(690, 0) + st(1210, 2) + chair(270, 1) + chair(1650, -1) + lamp, ss(0, 1.6, q)), k) + ([line((960 - 700 * (1 - ss(c + .6, c + 1.9, u)), 540), (960 + 700 * (1 - ss(c + .6, c + 1.9, u)) + .5, 540), w=1.4 * ss(c, c + .6, u))] if u > c else []), FULL
def credit(s, u):
    g = 1 - ss(s.dur - 2.2, s.dur - 1.6, u); p = max(1 - ss(.0, .5, u), ss(s.dur - 2., s.dur - 1.5, u)) * (1 - ss(s.dur - .7, s.dur - .15, u)); o = dim(reveal(write('CREATED BY UIO AND CLAUDE', 960, 460, 46, .9), ss(.4, 2., u)) + reveal(outline('由 Uio 和 Claude 制作', 960, 580, 50, .8, wt=300, track=5), ss(1.2, 2.6, u)) + reveal(write('THANKS FOR WATCHING', 960, 710, 26, .7) + outline('谢谢观看', 960, 780, 32, .7, wt=300, track=8), ss(2., 3., u)), g); return o + ([line((960, 540), (960.5, 540), w=2.4 * p)] if p > .02 else []), FULL
SCENES = dict(dark=dark, title=title, autumn=autumn, alarm=alarm, phone=phone, more=more, think=think, decide=decide, wait=wait, sun=sun, log=log, others=others, end=end, credit=credit)
def lines_at(t): s = at(t); L, V = SCENES[s.id](s, t - s.start); return path([q for q in L if q[1] > .004]), V
_st = {}; _at = {}; _b = None
def beam(i):
    """Where the beam starts in frame i; from build/beam.npy, which beam.py works out for the whole film."""
    global _b
    if _b is None: f = HERE / 'build/beam.npy'; _b = np.load(f) if f.exists() else np.zeros((0, 3))
    return float(_b[i, 2]) if i < len(_b) else (i * .37) % 1
def picture(t, w=W, h=H):
    if (w, h) not in _st: _st[w, h] = Tube(w, h)
    st = _st[w, h]; i = round(t * FPS); last = _at.get((w, h), -99)
    if i == last: return st.show(i)
    if i != last + 1: st.reset()
    for j in range(i if i == last + 1 else max(i - 36, 0), i + 1): (S, W_, L), V = lines_at(j / FPS); n = V / FPS / max(L.sum(), 1.); st.step(*part_of(S, W_, L, beam(j), n))
    _at[w, h] = i; return st.show(i)

"""One evening, one napkin after another: python film.py ... shows it. Drawn twelve times a second with a ballpoint that costs nothing."""
import cv2
from doodles import *
T = timeline()['by']; FL = 812
def say(s, u, who=None):
    t = s.start + u; l = next((l for l in s.lines if l['start'] - .05 <= t <= l['end'] and (who is None or l.get('who') in who)), None)
    if not l: return 0.
    return next((.35 + .65 * abs(math.sin(u * 12)) for w in l['words'] if w[1] - .03 <= t <= w[2] + .03), 0.)
def put(P, x, f, *a, y=FL, k=1., r=0., kx=1., **kw): P.push(x, y, k, r, kx); f(P, *a, **kw); P.pop()
def audience(P, u, laugh=0., n=9, gone=0., y=905):
    """gone: how far they have turned out to be cardboard."""
    for i in range(n):
        x = 262 + 175 * i; q = clamp(gone * 1.6 - .07 * i); P.push(x, y + 260 * ss(.35, 1, q), 1 - 0 * q, .9 * ss(.2, 1, q) * (1 if i % 2 else -1)); head(P, i, u, laugh * (1 - q)); q > 0 and P.line([(0, 6), (0, 160)], 6); P.pop()
SPOT = lambda x, a=1., r=250: (x, 640, r, a)
def slide(d, u, s, seed=0):
    """A new napkin for every number: it is pushed in, and the next one comes over it."""
    k = out(clamp(u / .55)); return dict(shift=((1 - k) * 1900 * (1 if seed % 2 else -1), (1 - k) * 60), turn=(.012 * math.sin(seed * 2.3) + (1 - k) * .10), seed=float(seed))
def story(P, u, k_man=1., k_doc=1., said=0., nxt=0., look=0., mouth=0., x=1190, ghost=False):
    k_man > 0 and put(P, x, man, u, look, mouth=mouth, dashed=ghost); k_doc > 0 and put(P, x + 270, doctor, u, head=nxt, mouth=.7 * abs(math.sin(u * 12)) * (0 < nxt < 1), look=-.5 if nxt < .5 else 1.); said > 0 and (bubble(P, x - 50, 420, 158, 66, (x - 8, 520)), P.text('Nobody notices me.', x - 50, 414, 38, k=said), P.text('谁都不理我。', x - 50, 460, 32, 'LXGW', k=said)); nxt > 0 and (bubble(P, x + 300, 360, 118, 62, (x + 296, 492)), P.text('Next!', x + 300, 360, 58, k=nxt), P.text('下一位！', x + 300, 402, 34, 'LXGW', k=nxt))
def joke(d, s, u, t):
    P = d.begin(int(u * 6)); c = [s.c(0, i) for i in range(3)]; x = lerp(-160, 560, clamp((u - .5) / 2.0)); put(P, x, prof, u, say(s, u), 2.3, 1.4 if u < s.c(1) else 1.0 - .5 * abs(math.sin(u * 2.2)), brow=.3, look=.4 if u > c[1] else 0); put(P, 660, mic); nx = clamp((u - s.w(0, 'Next')) / .3); story(P, u, 1. if u > s.w(0, 'man') - .1 else 0, 1. if u > s.w(0, 'doctor') - .1 else 0, clamp((u - s.w(0, 'nobody')) / .8), nx, mouth=.6 * (s.w(0, 'nobody') < u < c[2] - .1) * abs(math.sin(u * 12))); audience(P, u)
    e = s.c(1)
    if u > e: q = [clamp((u - s.w(1, w)) / .5) for w in ('notice', 'complained', 'funny')]; P.line([(1060, 300), (1240, 296), (1180, 270), (1244, 296), (1186, 324)], 5, k=q[0], ch='red'); P.text('(1)', 1000, 312, 48, ch='red', k=q[0]); P.ring(1160, 440, 196, 100, 5, k=q[1], ch='red'); P.text('(2)', 930, 452, 48, ch='red', k=q[1]); P.text('(1) + (2) = ha', 1290, 214, 62, ch='red', k=q[2])
    return d.show(d.f, rings=(SPOT(620, ss(.2, .8, u)), (1560, 300, 120, .8)), **{**slide(d, u + 9, s, 1)})
def title(d, s, u, t):
    P = d.begin(int(u * 6)); P.text('Why Is That Funny?', 960, 420, 190, k=clamp((u - .5) / 1.6)); P.text('有什么好笑的？', 960, 560, 104, 'LXGW', k=clamp((u - 1.9) / 1.)); [face(P, 420 + 180 * i, 706, 44, 1.2 if i != 3 else -.6, u=u, k=clamp((u - 1.4 - .16 * i) / .3)) for i in range(7)]; P.line([(330, 462), (960, 474), (1600, 458)], 5, k=clamp((u - 2.2) / .5)); return d.show(d.f, rings=((1560, 640, 190, 1.), (330, 260, 130, .7)), **slide(d, u, s, 2))
def count(d, s, u, t):
    P = d.begin(int(u * 6)); b, c, e = s.c(1) - .3, s.c(1, 1) - .3, s.c(2) - .3; put(P, 330, prof, u, say(s, u), 2.2, .9 - .6 * (u < b), k=.92, look=.6)
    if u < b: n = int(60 * ss(s.w(0, '1200') - .4, b, u)); [P.line([(640 + 26 * (i % 5) + 176 * (i // 5 % 6) - (118 if i % 5 == 4 else 0), 250 + 150 * (i // 30)), (640 + 26 * (i % 5) + 176 * (i // 5 % 6) - (0 if i % 5 == 4 else 6), 340 + 150 * (i // 30) - (70 if i % 5 == 4 else 0))], 4.6) for i in range(n)]; P.text('1200', 1560, 660, 130, k=clamp((u - s.w(0, '1200')) / .5)); P.text('× ha', 1590, 760, 80, k=clamp((u - s.w(0, 'laughs')) / .4))
    elif u < c: [face(P, 720 + 190 * i, 420, 70, 1., u=u) for i in range(5)]; k = clamp((u - s.w(1, 'one')) / .5); P.ring(720, 420, 104, 104, 6, ch='red', k=k); P.text('joke', 720, 590, 62, ch='red', k=k); P.text('笑话', 720, 650, 46, 'LXGW', ch='red', k=k); [P.text('?', 910 + 190 * i, 590, 70, k=clamp((u - s.w(1, 'one') - .8 - .2 * i) / .2)) for i in range(4)]
    elif u < e: k = clamp((u - s.w(1, 'It')) / 1.2); lf = ss(s.e(1) + .1, s.e(1) + .4, u) * (1 - ss(s.e(1) + 1.8, s.e(1) + 2.2, u)); put(P, 900, man, u, .6, wave=1, smile=1); put(P, 1420, man, u, -.6, smile=1, kx=-1); bubble(P, 1130, 330, 330, 92, (930, 520)); P.text('It was nice meeting you, too.', 1130, 326, 52, k=k); P.text('我也很高兴认识您。', 1130, 382, 42, 'LXGW', k=k); [P.text('ha', x, y - 20 * ha(u, i), z, r=.3 * math.sin(i), k=lf) for i, (x, y, z) in enumerate(((1540, 480, 70), (1610, 560, 90), (1520, 640, 60), (760, 500, 60), (700, 590, 76)))]
    else: put(P, 880, man, u, .7, mouth=0 if u % .8 > .4 else .5, smile=1); put(P, 1380, man, u, -.7, smile=0, kx=-1); k = clamp((u - e - .3) / .6); [P.text('ha', 800 + 60 * i, 420 - 36 * i + 8 * ha(u, i), 74, k=k) for i in range(4)]; P.text('ha', 1470, 440, 50, k=k); P.text('+46 %', 1140, 330, 78, ch='red', k=clamp((u - e - 1.2) / .5))
    return d.show(d.f, rings=(SPOT(330, .9, 230), (1500, 700, 150, .6)), **slide(d, u, s, 3))
def company(d, s, u, t):
    P = d.begin(int(u * 6)); b = s.c(0, 1) - .2; wv = u > s.w(0, 'waving') - .4
    for i in range(30): a = i * 2.39996; r = 34 * i ** .5 + 30; x, y = 760 + r * 1.55 * math.cos(a), 450 + r * .98 * math.sin(a); face(P, x, y, 27, 1. + .5 * ha(u, i), 1 if wv else 0, u + i, k=clamp((u - .3 - .04 * i) / .2))
    face(P, 1480, 470, 27, .1, 1 if wv else 0, u); P.text('30 ×', 760, 800, 92, k=clamp((u - s.w(0, 'thirty')) / .5)); P.text('1 ×', 1480, 800, 92, k=clamp((u - s.w(0, 'alone')) / .4)); P.line([(1240, 170), (1246, 480), (1238, 800)], 4.6, k=clamp((u - .8) / .5))
    if b < u < s.w(0, 'more') - .1: k = clamp((u - b - .4) / .4); P.text('8/10', 1480, 330, 90, ch='red', k=k); P.line([(1390, 340), (1570, 280)], 7, ch='red', k=clamp((u - s.w(0, 'verdict') - .4) / .3))
    return d.show(d.f, rings=((1480, 470, 120, 1.),), **slide(d, u, s, 4))
def rat_(d, s, u, t):
    P = d.begin(int(u * 6)); b = s.c(1) - .3; low = s.c(0, 2) + 1.2; back = s.c(1, 2) - .2; tk = 1. if .8 < u < s.c(0, 2) or s.e(0) - .2 < u < b - .3 or u > back + 1.1 else 0
    if u < back: put(P, 760, rat, u, True, 1., k=1.5); put(P, 720 + 24 * math.sin(u * 6) * tk, hand, u * 9 if tk else 0, y=598 - 40 * (1 - tk) - 60 * (u > b), k=1.05)
    else: x = lerp(1720, 980, ss(back, back + .9, u)); put(P, x, rat, u, False, 1. * (u > back + 1.), k=1.5, kx=-1, y=FL - 24 * abs(math.sin(u * 15)) * (u < back + .9)); put(P, 560 + 14 * math.sin(u * 6), hand, u * 9, y=560, k=1.05)
    if u < b: k = clamp((u - s.w(0, 'chirps')) / .5); f = lerp(1., .16, ss(low - .6, low + .5, u)); x = np.linspace(0, 560, 260); k > 0 and P.line(np.stack([1090 + x, 430 + 60 * np.sin(x * .55 * f - u * 9) * np.sin(math.pi * x / 560)], 1), 4, .5, smooth=False, k=k); P.text('50 000 Hz' if u < low else 'for us  给我们听', 1370, 580, 56, k=k)
    else: q = [clamp((u - s.w(1, 'laughter') + .3) / .5), clamp((u - s.w(1, 'Others') - .2) / .5)]; P.text('laughter?', 1330, 330, 96, k=q[0]); P.text('笑？', 1330, 410, 62, 'LXGW', k=q[0]); u < back + .2 and P.text('hm.', 1500, 540, 80, ch='red', k=q[1])
    return d.show(d.f, rings=((790, 700, 260, .9), (1540, 240, 120, .6)), **slide(d, u, s, 5))
def tickle(d, s, u, t):
    P = d.begin(int(u * 6)); b = s.c(1) - .3; try_ = b < u < s.c(1, 1) + 1.6; look_ = u > s.c(1, 1) + .5; put(P, 560, prof, u, say(s, u), 2.3, 1.5 if not try_ else 1.75, None, 2.6 + .25 * math.sin(u * 14) if try_ else None, look=0 if not look_ else 1.); P.ring(1240, 380, 210, 160, 4.6); [P.line([(1080 + 46 * i, 330 + 22 * math.sin(i * 2.)), (1110 + 46 * i, 370 + 26 * math.sin(i * 1.7)), (1090 + 46 * i, 420 + 18 * math.sin(i))], 3.8) for i in range(7)]; k = clamp((u - s.c(0, 1) - .1) / .6); k2 = clamp((u - s.w(0, 'edge') + .3) / .5); P.line([(780, 640), (900, 560), (1040, 470)], 4.6, k=k); P.text('hand →', 890, 700, 52, k=k); P.line([(1420, 460), (1530, 560), (1600, 640)], 4.6, k=k2); P.line([(1500, 500), (1580, 600)], 7, ch='red', k=k2); P.line([(1580, 500), (1500, 600)], 7, ch='red', k=k2); P.text('it’s only me', 1240, 610, 52, k=k2); P.text('是我自己', 1240, 662, 40, 'LXGW', k=k2)
    if look_:      # everybody is
        op = ss(s.c(1, 1) + .5, s.c(1, 1) + .8, u) * (1 - ss(s.e(1) + 1.5, s.e(1) + 1.7, u))
        for i in range(17): a = i * 2.39996; x, y = 960 + 770 * math.cos(a) * (.55 + .45 * ((i * .37) % 1)), 460 + 340 * math.sin(a) * (.6 + .4 * ((i * .61) % 1)); op > .2 and (P.white([(x - 34, y), (x, y - 20), (x + 34, y), (x, y + 20)]), P.line([(x - 34, y), (x, y - 20 * op), (x + 34, y)], 4.2), P.line([(x - 34, y), (x, y + 20 * op), (x + 34, y)], 4.2), P.scrib(x + 10 * (560 - x) / 900, y + 7 * (520 - y) / 500, 9, 9, 4))
    return d.show(d.f, rings=(SPOT(560), (1590, 750, 100, .6)), **slide(d, u, s, 6))
def theories(d, s, u, t):
    P = d.begin(int(u * 6)); st = [s.c(i) - .3 for i in (1, 3, 5, 7)] + [s.c(9) - .3]; rp = [s.c(i) - .1 for i in (2, 4, 6, 8)]; n = sum(u > x for x in st) - 1
    if n < 0: put(P, 480, prof, u, say(s, u), 2.3, 1.0); [P.text(f'{i + 1}.', 900 + 210 * i, 430, 140, k=clamp((u - s.w(0, 'four') - .16 * i) / .25)) for i in range(4)]; [P.ring(935 + 210 * i, 390, 84, 90, 4.6, k=clamp((u - s.w(0, 'theories') - .1 * i) / .3)) for i in range(4)]
    elif n < 4:
        r = u > rp[n]; q = u - st[n]; x = lerp(-150, 560, clamp(q / .7)); put(P, x, philosopher, n, u, say(s, u, ('grand',)) if not r else 0, r=.02 * math.sin(u * 3)); P.text(f'{n + 1}.', 300, 300, 110); put(P, 1640, prof, u, say(s, u, ('prof',)), 2.4, .8, kx=-1, k=.86); put(P, 1535, mic, k=.86)
        if n == 0:
            sl = s.e(1) + .1; k = clamp((u - st[0] - 1.2) / (sl - st[0] - 1.2)); f_ = clamp((u - sl) / .45); X = lerp(720, 1010, k); u < rp[0] and (P.line([(1040, 806), (1064, 786), (1092, 806), (1066, 796), (1040, 806)], 5), put(P, X + 40 * f_, man, u, r=-1.45 * f_, y=FL - 70 * math.sin(math.pi * f_) - 14 * f_ - 8 * abs(math.sin(u * 9)) * (f_ == 0), smile=f_ == 0)); r and put(P, 1080, cucumber, u, 0, y=FL + 300 * (1 - out(clamp((u - rp[0] - .2) / .4))), k=1.25)
        if n == 1: put(P, 1060, kettle, u, 1.5 if r else .6, laugh=1. * (u > rp[1] + 1.6), k=1.35); not r and [P.text('ha', 780 - 26 * i, 300 - 40 * i, 46 + 8 * i, k=clamp((u - s.c(3) - .4 - .2 * i) / .2)) for i in range(3)]
        if n == 2:
            if not r: P.body([(960, 560), (960, 760), (1220, 760), (1220, 560)], 4.8, smooth=False); k = clamp((u - s.w(5, 'another')) / .3); P.line([(1090, 560 - 10 * k), (1080, 560 - 90 * k), (1100, 560 - 150 * k)], 4.6, k=1. if k > 0 else 0); k > 0 and (P.scrib(1100, 400, 30, 26, 6), P.text('?!', 1230, 430, 100, ch='red', k=k))
            else: put(P, 1080, man, u, look=0, k=1.1); [P.line([(x_, y_), (x_ - 9, y_ + 40)], 3.6) for i in range(46) for x_, y_ in [(880 + 440 * (i * .618034 % 1), 190 + (600 * (i * .754878 % 1) + u * 700) % 610)]]; P.line([(940, 210), (980, 160), (1060, 150), (1120, 130), (1190, 160), (1230, 210), (940, 210)], 4.6)
        if n == 3: put(P, 1000, sock, 0, y=640, k=1.5); put(P, 1200, sock, 1, y=640, k=1.5); r and u > s.e(8) + .6 and P.text('…', 1100, 330, 120, k=clamp((u - s.e(8) - .6) / .3))
    else: [put(P, 480 + 250 * i, philosopher, i, u, 0, k=.92) for i in range(4)]; put(P, 1540, prof, u, say(s, u), 2.4, .8, kx=-1, k=.86); k = clamp((u - s.w(9, 'point') + .3) / .5); [P.text('!', 480 + 250 * i, 366, 90, ch='red', k=k) for i in range(4)]
    return d.show(d.f, rings=((620, 640, 230, .8), (1100, 660, 200, .5), (1680, 640, 180, .8)), **slide(d, u, s, 7))
def tape(d, s, u, t):
    P = d.begin(int(u * 6)); a = [s.w(0, 'doctor') + .3, s.w(0, 'me') + .2, s.e(0) + .05]; l = max(max(0, 1 - max(u - x, 0) / 1.1) * (u > x) for x in a); g = ss(s.c(1, 1) + .1, s.c(1, 1) + 1.6, u); e = s.c(2) - .3; put(P, 480, prof, u, say(s, u), 2.3, 1. if u < s.c(1, 1) else -.2, look=0 if u < s.c(1, 1) else .8, brow=.4 * (u > s.c(1, 1))); put(P, 580, mic)
    if u < s.c(1): story(P, u, 1. * (u > s.w(0, 'man') - .1), 1. * (u > s.w(0, 'doctor') - .1), clamp((u - s.w(0, 'Nobody')) / .6), clamp((u - s.w(0, 'Next')) / .3))
    elif u < e: put(P, 1300, recorder, u * 3 * (u < s.e(1)), 1., y=FL - 40, k=1.35 * out(clamp((u - s.w(1, 'afraid')) / .3)) + .001)
    else: k = clamp((u - s.w(2, 'forty')) / .8); [face(P, 860 + 84 * (i % 10), 300 + 104 * (i // 10), 32, lerp(-.5, 1.1, ss(s.w(2, 'funnier') - .4 + .012 * i, s.w(2, 'funnier') + .1 + .012 * i, u)), u=u, k=clamp(k * 40 - i)) for i in range(40)]; P.text('40 ×', 1240, 770, 80, k=k); u > s.c(3) and P.text('(me too)', 1560, 780, 50, ch='red', k=clamp((u - s.w(3, 'bad')) / .3))
    audience(P, u, l, gone=g); return d.show(d.f, rings=(SPOT(540), (1600, 240, 130, .6)), **slide(d, u, s, 8))
GUESTS = [('cuke', 205), ('kettle', 400), ('rat', 1180), ('philo', 1400), ('doc', 1650)]
def guests(P, u, arr, laugh, skip=()):
    """Everybody who was drawn tonight comes in and sits down."""
    for i, (n_, x) in enumerate(GUESTS):
        k = clamp((u - arr - .45 * i) / .7)
        if k <= 0 or n_ in skip: continue
        X = x + (1 - out(k)) * (900 if x > 900 else -700); y = FL + 40 - 14 * abs(math.sin(u * 11 + i)) * (k < 1) - 10 * ha(u, i) * laugh
        if n_ == 'cuke': put(P, X, cucumber, u, laugh, y=y, k=.85)
        if n_ == 'kettle': put(P, X, kettle, u, laugh, laugh, y=y, k=.72)
        if n_ == 'rat': put(P, X, rat, u, False, laugh, y=y, k=1.05, kx=-1)
        if n_ == 'philo': put(P, X, philosopher, 1, u, laugh * ha(u), laugh, y=y, k=.72)
        if n_ == 'doc': put(P, X, philosopher, 0, u, laugh * ha(u, 2), laugh, y=y, k=.72)
def lose(d, s, u, t):
    P = d.begin(int(u * (6 if u < s.c(1) else 9))); a, b = s.c(1), s.c(2); L_ = ss(a + .3, a + 1.4, u); sit = ss(b + .4, b + 1.4, u); put(P, 620, prof, u, say(s, u), lerp(2.3, 1.9, L_), lerp(1.0, 1.25, L_), None if L_ < .5 else .6, None if L_ < .5 else 2.6, laugh=L_, sit=sit * .9); put(P, 760, mic, r=.12 * L_); u > .6 and put(P, 980, man, u, 0, k=.92); u < a + 1.5 and u > s.w(0, 'doctor') and put(P, 1230, doctor, u, k=.86); guests(P, u, b + .9, ss(b + 2.0, b + 3.2, u))
    if L_ > .4: [P.text('ha', 420 + 130 * i + 20 * math.sin(i * 5), 250 + 40 * (i % 2) - 14 * ha(u, i), 60 + 16 * (i % 3), r=.3 * math.sin(i * 3), k=clamp((u - a - .6 - .3 * i) / .2)) for i in range(5)]
    q = slide(d, u, s, 9); q['turn'] += .004 * math.sin(u * 13) * L_; return d.show(d.f, rings=(SPOT(670), (980, 700, 120, .5)), **q)
YELL = lambda s: s.e(0) + .45
def again(d, s, u, t):
    P = d.begin(int(u * 6)); y = YELL(s); l = ss(y + .1, y + .4, u) * (1 - ss(s.c(1) - .3, s.c(1) + .6, u) * .75); n = clamp((u - y) / .16); put(P, 620, prof, u, say(s, u), 2.3, 1.0 if u < y - .1 else -.6, look=.5, laugh=.42 * l); put(P, 745, mic); guests(P, u + 9, 0, l); put(P, 980, man, u, 0 if u < y else 1. * math.sin(u * 3), smile=u > y + .5, wave=u > y + .9, k=.86)
    if u > y - .02:
        z = .4 + .6 * out(n); P.push(1190, 300, z, -.04); P.text('NEXT!', 0, 0, 260); P.text('下一位！', 0, 104, 104, 'LXGW'); P.pop(); [P.line([(1190 + (430 + 30 * (i % 2)) * math.cos(v), 270 + (150 + 10 * (i % 2)) * math.sin(v)), (1190 + (500 + 40 * (i % 2)) * math.cos(v), 270 + (190 + 16 * (i % 2)) * math.sin(v))], 6, k=clamp((u - y) / .2)) for i, v in enumerate(np.linspace(math.pi * 1.0, math.pi * 2.0, 9))]
    return d.show(d.f, rings=(SPOT(670), (980, 700, 120, .9 * ss(y + .8, y + 1.6, u))), **slide(d, u + 9, s, 9))
def credit(d, s, u, t): P = d.begin(int(u * 6)); P.text('Uio & Claude', 960, 340, 170, k=clamp((u - .5) / .9)); P.text('由 Uio 和 Claude 制作', 960, 432, 60, 'LXGW', k=clamp((u - 1.3) / .7)); P.text('Thanks for watching', 960, 580, 92, k=clamp((u - 1.9) / .8)); P.text('谢谢观看', 960, 664, 66, 'LXGW', k=clamp((u - 2.6) / .5)); put(P, 1500, man, u, -.6, smile=1, wave=1, k=.9); u > 3.4 and put(P, 430, rat, u, False, 1., k=.9); P.text('Next, please.', 700, 740, 46, k=clamp((u - 3.8) / .5)); return d.show(d.f, rings=((1500, 700, 130, .8), (420, 260, 150, .7)), **slide(d, u, s, 10))
SCENES = dict(joke=joke, title=title, count=count, company=company, rat=rat_, tickle=tickle, theories=theories, tape=tape, lose=lose, again=again, credit=credit); _s = {}; _l = {}
def over(d, s, u, im):
    """The new napkin is pushed over the old one: where it lies, it hides it, and beside it there is its shadow."""
    k = s.id, d.w
    if _o.get('k') != k:
        S = timeline()['S']; p = S[[q.id for q in S].index(s.id) - 1]; v = math.floor((p.end - p.start) * 12 - 1) / 12; f = d.f; d.f = round((p.start + v) * 30); _o['old'] = SCENES[p.id](d, p, v, p.start + v).astype('f4'); d.f = f; _o['k'] = k
    d.begin(0); bare = d.show(d.f, rings=(), shift=(9000., 0.), turn=0., seed=0.).astype('f4'); new = im.astype('f4'); m = (np.abs(new - bare).max(2) > 45).astype('u1'); n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return _o['old'].astype('u1')
    p, _ = cv2.findContours((lb == 1 + int(np.argmax(st[1:, 4]))).astype('u1'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); a = np.zeros(m.shape, 'u1'); cv2.fillConvexPoly(a, cv2.convexHull(np.concatenate(p)), 255); a = cv2.GaussianBlur(a, (0, 0), .8).astype('f4')[..., None] / 255; dark = np.clip((new + 3).mean(2, keepdims=True) / (bare + 3).mean(2, keepdims=True), 0, 1); return np.clip(_o['old'] * cv2.GaussianBlur(dark, (0, 0), 2)[..., None] * (1 - a) + new * a + .5, 0, 255).astype('u1')
_o = {}
def picture(t, w=W, h=H):
    if (w, h) not in _s: _s[w, h] = Bar(w, h)
    d = _s[w, h]; s = at(t); u = math.floor((t - s.start) * 12 + 1e-4) / 12; key = s.id, u, w
    if _l.get('k') != key: d.f = round((s.start + u) * 30); im = SCENES[s.id](d, s, u, t); _l['im'] = over(d, s, u, im) if u < .62 and s.id not in ('joke', 'again') else im; _l['k'] = key
    D = timeline()['duration']; f = ss(0, .8, t) * (1 - ss(D - 1.1, D - .1, t)); return _l['im'].copy() if f >= 1 else (_l['im'] * f).astype('u1')

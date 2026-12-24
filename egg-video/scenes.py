"""The film, painted: python film.py ... shows it. Each time the cook speaks we see the same table from the same place, and something has gone."""
from still import *
GOLD, PALE, RED = 'e9c980', 'f4e3bd', 'c8452a'; NOW = 'start', 0, 'Now'; T_ = timeline()['by']
def now(): return T_['start'].start + T_['start'].w(0, 'Now')
def minutes(t): return max(t - now(), 0) / 60
CLEAR = {k: NONE for k in ('pot', 'loaf', 'cheese', 'grape', 'bowl', 'jug', 'cup', 'dial', 'knife')}
GONE = [dict(), dict(ngrape=10.), dict(ngrape=4., loafcut=.30), dict(ngrape=0., loafcut=-.05, crumbs=(.35, .035, -.80, .35)), dict(ngrape=0., loafcut=-.45, cheesecut=.55, crumbs=(.1, .035, -.80, .55)), dict(ngrape=0., loaf=NONE, cheesecut=1.05, crumbs=(-.05, .035, -.85, .7)), dict(ngrape=0., loaf=NONE, cheese=NONE, spooned=1., egged=4., crumbs=(.0, .035, -.75, .9), knife=(.72, .03, .98, .9))]
def sun(t): D = timeline()['duration']; k = t / D; return (-.80, .50 - .05 * k, .40 - .27 * k)
def on(u, d): return world(**{**dict(sun=sun(d['t']), t=d['t']), **u})
def mv(a, b, k): k = ss(0, 1, k); return tuple(tuple(lerp(x, y, k) for x, y in zip(p, q)) if isinstance(p, tuple) else lerp(p, q, k) for p, q in zip(a, b))
def label(H, en, zh, x, y, size=86, a=1., col=GOLD, align=.5): H.text(en, x, y, size, col, 'IMFell', align=align, a=a); zh and H.text(zh, x, y + size * .62, size * .46, col, 'NotoSerifSC', 600, align=align, a=a * .92)
def wide(d, n): return on(dict(**GONE[n]), d)
CUP = ((.55, 1.05, 2.9), (.52, .55, .5), 32.); POT = ((-1.3, 2.35, 3.3), (-1.62, 1.12, -.55), 40.); STOVE = ((-1.2, .95, 2.7), (-1.6, .50, -.55), 34.); DIAL = ((3.55, .95, 3.35), (3.00, .36, .62), 32.); DIAL2 = ((3.50, .92, 3.15), (2.98, .37, .62), 32.)
def face(d, m): clock(d['dl'], m)
# ------------------------------------------------------------------
def hook(s, u, d):
    q = [s.w(0, 'egg') - .2, s.w(0, 'Water') - .15, s.w(0, 'Heat') - .15, s.c(1) - .35, s.c(2) - .35]; n = sum(u > x for x in q); U, O = d['u'], d['o']
    if n in (0, 5):
        v = on(dict(cam=mv(((.42, 1.55, 6.4), (.42, .75, 0.), 45.), WIDE, u / q[0])), d) if n == 0 else wide(d, 0); x, y, k = spot(v, (.95 + .03 * min(u, 5), .04, 1.05 - .03 * min(u, 5))); fly(U, x, y, k / 240, -2.2, u); return v
    if n == 1: return on(dict(cam=mv(CUP, ((.55, 1.0, 2.6), (.52, .60, .5), 32.), (u - q[0]) / 2)), d)
    if n == 2: return on(dict(cam=POT, boil=1.2), d)
    if n == 3: return on(dict(cam=STOVE, embers=1.5), d)
    k = (u - q[3]) / (q[4] - q[3]); a = ss(.8, 1.4, u - q[3]); b = ss(s.c(1, 1) - .1, s.c(1, 1) + .4, u); v = on(dict(cam=mv(((.55, 1.0, 3.0), (.52, .47, .5), 32.), ((.55, .95, 2.75), (.52, .47, .5), 32.), k)), d); O.text('85°', 330, 430, 140, PALE, 'IMFell', a=a); O.text('65°', 1590, 430, 140, '6e2a10', 'IMFell', a=a, shade=0); O.line([(330 - 90, 392), (330 + 100, 372)], RED, 9, .9 * b) if b > 0 else None; O.line([(1590 - 90, 372), (1590 + 100, 392)], RED, 9, .9 * b) if b > 0 else None; return v
def title(s, u, d): v = on(dict(cam=mv(((.42, 1.75, 7.6), (.42, 1.35, 0.), 45.), ((.42, 1.75, 7.4), (.42, 1.40, 0.), 45.), u / 5.4)), d); O = d['o']; O.text('How to Boil an Egg', 960, 270, 176, GOLD, 'IMFellItalic', a=ss(.4, 1.3, u)); O.text('如何煮一个鸡蛋', 960, 392, 84, PALE, 'NotoSerifSC', 700, a=ss(1.3, 2.1, u), track=16); return v
def start(s, u, d):
    n_ = s.w(0, 'Now'); b = s.c(1) - .3
    if u < s.w(0, 'lower') - .3 and u < n_: return on(dict(cam=mv(((1.45, 1.35, 2.7), (1.60, .45, .0), 34.), ((1.5, 1.25, 2.5), (1.60, .45, .0), 34.), u / 4)), d)
    if u < b: a = s.w(0, 'lower') - .3; y = lerp(2.55, 1.42, ss(a, n_ - .1, u)) - .62 * ss(n_ + .05, n_ + .8, u) + 1.6 * ss(n_ + 1.3, n_ + 2.2, u); return on(dict(cam=mv(POT, ((-1.35, 2.25, 3.0), (-1.62, 1.12, -.55), 40.), (u - a) / 5), boil=1., ladle=(-1.66 + .8 * ss(n_ + 1.4, n_ + 2.3, u), y, -.5, .9)), d)
    k = u - b; face(d, minutes(d['t'])); label(d['o'], 'Your egg', '您的鸡蛋', 1460, 330, 104, ss(.3, .9, k)); return on(dict(cam=mv(DIAL, DIAL2, k / 3)), d)
ONE = ((.0, .60, 2.75), (.0, .245, 0.), 30.); ONE2 = ((.0, .58, 2.55), (.0, .255, 0.), 30.)
def one(row_, d, run=0., cam=ONE, x=0., **k): return on({**CLEAR, **dict(cam=cam, plate=(0, .02, 0, .9), cut=[(x, .335, .05, 1.), NONE, NONE], cutk=[(row_, 0., run, .10), NONE, NONE]), **k}, d)
def two(s, u, d):
    b, c = s.c(1) - .3, s.c(2) - .3; O = d['o']
    if u < b: v = one(row(7.4), d, cam=mv(ONE, ONE2, u / b)); label(O, '85°', '蛋白', 420, 420, 124, ss(s.w(0, 'white') - .1, s.w(0, 'white') + .5, u), PALE); label(O, '65°', '蛋黄', 1500, 420, 124, ss(s.w(0, 'yolk') - .1, s.w(0, 'yolk') + .5, u)); return v
    if u < c: return wide(d, 1)
    O.text('100°', 1500, 330, 170, GOLD, 'IMFell', a=ss(s.c(2, 1) - .1, s.c(2, 1) + .3, u)); return on(dict(cam=mv(((-.9, 1.75, 3.9), (-1.25, .95, -.55), 42.), ((-.9, 1.7, 3.6), (-1.25, .95, -.55), 42.), (u - c) / 4), boil=1.1, **GONE[1]), d)
_t = {}
def yarn(i):
    """One protein: as a ball, and undone."""
    if i not in _t:
        R = np.random.default_rng(40 + i); n = 90; v = np.linspace(0, 1, n); a = v * 2 * math.pi * R.uniform(5.5, 7); th = v * R.uniform(8, 11) + R.random() * 6; r = 74 * (.55 + .45 * np.sin(v * 9 + R.random() * 6)); ball = np.stack([r * np.cos(a) * np.cos(th * .3) - r * .4 * np.sin(a) * np.sin(th), r * np.sin(a) + r * .3 * np.cos(th)], 1); w = np.cumsum(R.normal(0, 1, (n, 2)), 0); from scipy.ndimage import gaussian_filter1d as g; w = g(w, 7, axis=0); w -= w.mean(0); w *= 1.25 * np.array([250, 170]) / np.abs(w).max(0); w += np.stack([26 * np.sin(v * R.uniform(20, 34) + i), 26 * np.cos(v * R.uniform(20, 34))], 1); _t[i] = ball, w, R.uniform(0, 6)
    return _t[i]
HOME = [(330, 250), (700, 190), (1090, 260), (1480, 200), (1690, 430), (1300, 520), (900, 470), (520, 520), (230, 640), (720, 730), (1130, 720), (1560, 690)]
def threads(s, u, d):
    m = s.c(3) - .35
    if u > m: return wide(d, 2)
    U = d['u']; w0 = s.c(1); k = ss(w0, s.c(1, 1) + .4, u); g = ss(s.c(1, 1) - .1, s.c(1, 2) + .3, u); a = s.lines[2]['caps'][1]['start'] - s.start if len(s.lines) > 2 and len(s.lines[2]['caps']) > 1 else 1e9; back = .55 * ss(a + .4, a + 3.4, u); k, g = k * (1 - back), g * (1 - .8 * back); R = np.random.default_rng(3); cols = ('e8d3a4', 'd9b98a', 'cdb7a0', 'e5c08a', 'c9c3b0', 'dfae7c')
    v = on({**CLEAR, **dict(cam=((0., 3., 3.2), (0., 3., -2.7), 40.), boil=0., sunk=0., sky=.8 + .5 * k, cloth=0.)}, d)
    for i in range(150): x, y, z = R.uniform(0, 1920), R.uniform(80, 900), R.uniform(0, 6); h = 1 - .55 * g; U.fill(oval(x + 26 * h * math.sin(u * 1.3 * (1 + k) + z), y + 20 * h * math.cos(u * 1.1 * (1 + k) + 2 * z), 4.4), '9fb9c6', .55)
    P_ = []
    for i, (x, y) in enumerate(HOME):
        ball, loose, ph = yarn(i); j = clamp(k * 1.5 - .5 * (i % 4) / 3); e = ss(0, 1, j); sh = (1 - g) * (9 + 9 * k); c = np.array([lerp(x, 960 + (x - 960) * .86, g) + sh * math.sin(u * (1.1 + k) + ph), lerp(y, 455 + (y - 455) * .84, g) + sh * math.cos(u * (1.3 + k) + ph * 2)]); wob = 7 * (1 - g) * np.stack([np.sin(u * 3 + np.arange(90) * .3 + ph), np.cos(u * 2.6 + np.arange(90) * .27 + ph)], 1) * e; p = ball * (1 - e) + loose * e * (1.15 + .25 * g) + wob + c; P_.append(p); col = cols[i % 6]; U.line([(q[0] + 4, q[1] + 7) for q in p[::2]], '0a0705', 11, .45, 3); U.line(p[::2], '5e4630', 10.5); U.line(p[::2], col, 7.5); U.line([(q[0] - 1.2, q[1] - 1.6) for q in p[::2]], 'fff3d6', 1.8, .55)
    if g > 0:
        for i in range(12):
            for j in range(i + 1, 12):
                D2 = ((P_[i][::6, None] - P_[j][None, ::6]) ** 2).sum(-1); a_, b_ = np.unravel_index(D2.argmin(), D2.shape); x, y = (P_[i][a_ * 6] + P_[j][b_ * 6]) / 2; D2.min() < 2600 and (U.fill(oval(x, y, 13 * g), '7a2a18'), U.fill(oval(x - 3, y - 4, 5 * g), 'e0906a'))
    return v
def late(s, u, d):
    b = s.c(2) - .3; O = d['o']
    if u > b: return wide(d, 3)
    m = 4 * clamp((u - .5) / (s.c(1) + .4)); A = egg.cook(100., secs=900); v = one(row(m), d, cam=mv(ONE, ONE2, u / b)); a = ss(s.c(1) - .1, s.c(1) + .3, u); label(O, f'{m:.0f} min', None, 400, 215, 92, 1, PALE); label(O, f'{egg.at(A, m * 60, "skin"):.0f}°', '外面', 400, 440, 124, ss(s.w(1, 'outside') - .1, s.w(1, 'outside') + .4, u), PALE); label(O, f'{egg.at(A, m * 60, "middle"):.0f}°', '正中间', 1520, 420, 124, ss(s.w(1, 'middle') - .1, s.w(1, 'middle') + .4, u)); return v
def trio(d, **k): return on({**CLEAR, **dict(cam=((.0, .74, 3.0), (.0, .26, 0.), 40.), plate=(0, .02, 0, .9), cut=[(-.62, .335, .05, 1.), (0, .335, .05, 1.), (.62, .335, .05, 1.)], cutk=[(row(6), 0., 1., .10), (row(8), 0., 0., .10), (row(12), 0., 0., .10)]), **k}, d)
def three(s, u, d):
    c = [s.c(i) - .3 for i in range(6)]; O = d['o']; n = sum(u > x for x in c); near = lambda k: mv(ONE, ONE2, k)
    if n <= 1:
        q = s.c(0, 1) - .2
        if u < q: face(d, 12 * ss(.6, q, u)); return on(dict(cam=DIAL2, **GONE[3]), d)
        k = u - q; return on(dict(cam=mv(POT, ((-1.35, 2.25, 3.0), (-1.62, 1.12, -.55), 40.), k / 4), ladle=(-1.66, lerp(1.95, .78, ss(.6, 2.0, k)), -.5, .9), **{x: y for x, y in GONE[3].items()}), d)
    if n == 2: r_ = ss(s.c(1, 1) - .2, s.e(1) + .5, u); label(O, '6 min', '六分钟', 400, 420, 118); return one(row(6), d, r_, near((u - c[1]) / 5))
    if n == 3: label(O, '8 min', '八分钟', 400, 420, 118); return one(row(8), d, 0., near((u - c[2]) / 5))
    if n == 4: k = ss(s.c(3, 1) - .1, s.c(3, 1) + 1.4, u); label(O, '12 min', '十二分钟', 400, 420, 118, 1 - k); label(O, '15 min', '十五分钟', 400, 420, 118, k, 'a9b79a'); return one(row(12 + 3 * k), d, 0., near((u - c[3]) / 9), ring=.85 * k)
    if n == 5: v = trio(d); [label(O, x, None, spot(v, (.62 * i, .335, .05))[0], 175, 96) for i, x in ((-1, '6'), (0, '8'), (1, '12'))]; return v
    return wide(d, 4)
def changes(s, u, d):
    q = [s.c(0, 1) - .2, s.c(0, 2) - .2, s.c(1) - .35, s.c(2) - .35]; n = sum(u > x for x in q); O = d['o']; low = ((.35, .95, 3.3), (.35, .20, .2), 34.); bare = {**CLEAR, 'cam': low}
    if n < 2: k = ss(q[0], q[0] + .5, u); label(O, '+30 s', '大一点', 640, 200, 108, k); return on({**bare, 'big': (-.12, .20, .35, 1.), 'big2': (lerp(1.9, .78, out(k)), .27, .22, 1.24)}, d)
    if n == 2: k = ss(q[1] + .2, q[1] + .7, u); label(O, '–50 s', '放暖了', 1400, 330, 108, k); return on({**bare, 'big': (.20, .20, .35, 1.), 'grape': NONE, 'sunk': 1.25}, d)
    if n == 3: k = ss(q[2] + .4, q[2] + 1.6, u); a = ss(s.w(1, 'ninety') - .2, s.w(1, 'ninety') + .3, u); b = ss(s.c(1, 1) - .1, s.c(1, 1) + .4, u); O.text('3000 m', 420, 300, 104, PALE, 'IMFell', a=ss(q[2] + .8, q[2] + 1.4, u)); O.text('90°', 420, 430, 124, GOLD, 'IMFell', a=a); label(O, '+1¼ min', '高山', 1500, 330, 108, b); return on({**CLEAR, 'cam': ((.2, 1.9, 6.3), (.2, 1.0, -.2), 41.), 'peak': (.2, .0, -.3, .02 + .98 * k), 'pot': (.2, lerp(.0, 1.56, k), -.3, .42), 'boil': .8}, d)
    k = u - q[3]; O.text('100°', 480, 250, 124, GOLD, 'IMFell', a=ss(.8, 1.3, k)); O.text('100°', 1440, 250, 124, GOLD, 'IMFell', a=ss(1.3, 1.8, k)); return on({**CLEAR, 'cam': ((.0, 2.7, 5.0), (.0, .95, -.5), 44.), 'pot': (-1.05, 0, -.55, 1.), 'pot2': (1.05, 0, -.55, 1.), 'boil': 2.3, 'boil2': .25, 'cloth': 0.}, d)
def peel(s, u, d):
    b = s.c(1) - .3; O = d['o']
    if u < b: k = .30 + .55 * ss(.5, b, u); return on({**CLEAR, 'cup': LAID['cup'], 'jug': LAID['jug'], 'cam': mv(((.55, 1.1, 2.9), (.52, .52, .5), 33.), ((.60, .95, 2.4), (.52, .56, .5), 33.), u / b), 'peeled': k, 'crumbs': (.60, .045, .74, .48), 'crumbid': 14.}, d)
    label(O, '12 min', '十二分钟', 400, 420, 118, ss(s.w(1, 'twelve') - .2, s.w(1, 'twelve') + .2, u)); return one(row(12), d)
X65 = 1420
def chart(O, m, a):
    """Both temperatures against the minutes, as the calculation has them."""
    if a <= 0: return
    B = egg.cook(BATHS, start=20., secs=1920); X = lambda q: 230 + 800 * q / 32; Y = lambda T: 640 - 4.6 * (T - 20); O.c.saveLayerAlpha(None, int(255 * a)); [O.line([(X(0), Y(T)), (X(32), Y(T))], PALE, 1.6, .35) or O.text(f'{T}°', X(0) - 20, Y(T) + 15, 46, PALE, align=1., shade=.4) for T in (30, 65, 100)]
    Q = np.arange(0, max(int(m * 60), 2), 6); O.line([(X(q / 60), Y(egg.at(B, q, .90))) for q in Q], PALE, 4.2) if len(Q) > 2 else None; O.line([(X(q / 60), Y(egg.at(B, q, 'middle'))) for q in Q], 'f0a030', 6) if len(Q) > 2 else None; O.text('white 蛋白', X(0) + 8, Y(103), 38, PALE, 'NotoSerifSC', 600, 0.); O.text('yolk 蛋黄', X(32), Y(20) + 6, 38, 'f0a030', 'NotoSerifSC', 600, 1.); O.c.restore()
def naples(s, u, d):
    q = [s.c(2) - .3, s.c(3) - .3]; O = d['o']; a, z = s.c(1) - .2, s.e(1) + .1
    if q[0] < u < q[1]: return wide(d, 5)
    if u < q[0]:
        k = clamp((u - a) / (z - a)) * 9; i = min(int(k), 8); f = k - i; go_ = ss(.55, 1., f) if u > a else 0; x = (-1.05, 1.05); p0, p1 = x[i % 2], x[(i + 1) % 2]; lx = lerp(p0, p1, go_); ly = lerp(.86, .86, go_) + 1.35 * math.sin(math.pi * go_) ** .7; O.text('100°', 480, 250, 124, GOLD, 'IMFell', a=ss(s.w(0, 'hundred') - .3, s.w(0, 'hundred') + .2, u)); O.text('30°', 1440, 250, 124, 'a9c4cf', 'IMFell', a=ss(s.w(0, 'thirty') - .3, s.w(0, 'thirty') + .2, u)); u > a and O.text(f'{min(2 * i + 2, 32) if u < s.c(1, 1) else round(lerp(2 * i + 2, 32, ss(s.c(1, 1), z, u)))} min', 960, 180, 84, PALE, 'IMFell'); return on({**CLEAR, 'cam': ((.0, 2.7, 5.0), (.0, .95, -.5), 44.), 'pot': (-1.05, 0, -.55, 1.), 'pot2': (1.05, 0, -.55, 1.), 'boil': 1.2, 'boil2': 0., 'cloth': 0., 'ladle': (lx, ly if u > a else 2.9 - 2.04 * ss(a - 1.2, a, u), -.45, .85)}, d)
    k = clamp((u - q[1]) / (s.c(3, 2) - q[1])); m = 32 * k; chart(O, m, ss(q[1] + .1, q[1] + .6, u)); f = ss(s.c(5) - .1, s.c(5) + .3, u) if len(s.lines) > 5 else 0; O.text('65°', X65, 190, 150, 'f0a030', 'IMFell', a=f); return one(rowb(m), d, cam=((-.10, .66, 3.0), (-.16, .26, 0.), 34.), x=.42, sunk=.9)
def perfect(s, u, d):
    c = [s.c(i) - .3 for i in range(1, 5)]; g = GONE[6]; far = ((2.1, 1.35, 3.6), (1.75, .55, .0), 36.); near = ((.62, 1.02, 2.35), (.53, .60, .5), 32.); a = s.c(0, 2)
    if u < c[1]: return on(dict(cam=mv(far, near, clamp((u - .2) / (a + 1.1))), **g), d)
    if u < c[2]: return wide(d, 6)
    if u < c[3]:
        v = on(dict(cam=((.05, 1.0, 1.9), (.0, .06, -.72), 34.), **g), d); x, y, k = spot(v, (.10 + .05 * (u - c[2]), .04, -.55)); fly(d['u'], x, y, k / 420, -.6, u); return v
    return wide(d, 6)
def end(s, u, d):
    b = s.c(1) - .9; face(d, minutes(d['t']))
    if u < b: a = ss(s.w(0, 'halfway') - .1, s.w(0, 'halfway') + .4, u); label(d['o'], '3 of 6 min', '还有三分钟', 1460, 330, 104, a); return on(dict(cam=mv(DIAL, DIAL2, u / b), **GONE[6]), d)
    k = u - b; e = s.e(1) - b; x = lerp(1.6, -.75, ss(0., 1.5, k)) + 2.2 * ss(e - .1, e + .5, k); return on(dict(cam=((-1.0, 2.1, 3.7), (-1.25, 1.10, -.55), 42.), ladle=(x, 1.75 - .1 * math.sin(k * 5), -.35, .9), **GONE[6]), d)
def credit(s, u, d): v = on(dict(cam=((.42, 1.75, 7.5), (.42, 1.40, 0.), 45.), **GONE[6]), d); O = d['o']; face(d, minutes(d['t'])); O.text('Painted by Uio & Claude', 960, 205, 112, GOLD, 'IMFell', a=ss(.3, 1., u)); O.text('Uio 与 Claude 绘制', 960, 285, 48, PALE, 'NotoSerifSC', 600, a=ss(.7, 1.4, u), track=6); O.text('Thanks for watching  ·  谢谢观看', 960, 385, 50, PALE, 'NotoSerifSC', 600, a=ss(1.6, 2.3, u)); return v
SCENES = dict(hook=hook, title=title, start=start, two=two, threads=threads, late=late, three=three, changes=changes, peel=peel, naples=naples, perfect=perfect, end=end, credit=credit)
_s = {}
def picture(t, w=W, h=H, n=None):
    if (w, h) not in _s: _s[w, h] = Table(w, h)
    T = _s[w, h]; s = at(t); d = dict(t=t, u=T.under.start(), o=T.over.start(), dl=T.dl); clock(T.dl, minutes(t)); v = SCENES[s.id](s, t - s.start, d); D = timeline()['duration']; return T.paint(v, round(t * FPS), n or (5 if w >= 1900 else 4), fade=ss(0, .9, t) * (1 - ss(D - 1.2, D - .1, t)))

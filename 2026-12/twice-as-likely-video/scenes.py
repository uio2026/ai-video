"""One function for each shot. The rice is the same rice from shot to shot: a headline is made of the very grains that are counted after the knock."""
from look import *
HEARD = set()                                                  # what each shot does, so that score.py can give it its sound
def cam(x, y, wide, tilt=34., fov=30., turn=0.):
    """Looking down on a part of the table that is so many centimetres wide, from the side where the reader sits."""
    d = wide / 2 / (math.tan(math.radians(fov) / 2) * W / H); a, b = math.radians(tilt), math.radians(turn); return dict(eye=(x + d * math.sin(a) * math.sin(b), y - d * math.sin(a) * math.cos(b), d * math.cos(a)), to=(x, y, 0.), fov=fov)
def fly(t, *K, fov=30.):
    """From camera to camera: (time, (x, y, wide, tilt, turn)). The width changes evenly to the eye."""
    q = keys(t, *[(a, (v[0], v[1], math.log(v[2]), v[3], v[4] if len(v) > 4 else 0.)) for a, v in K]); w = math.exp(q[2]); return cam(q[0] + .003 * w * math.sin(t * .37), q[1] + .003 * w * math.sin(t * .29 + 1), w, q[3], fov, q[4])
def chain(t, first, *steps):
    """The rice at time t: (time, arrangement, how it gets there) one after the other."""
    a = first; b_ = first
    for t0, b, o in steps: HEARD.add(('way', b_, b, round(t0, 4), tuple(o.items()))); b_ = b
    for i, (t0, b, o) in enumerate(steps):
        if t < t0: break
        if i + 1 == len(steps) or t < steps[i + 1][0]: return moved(a, b, t - t0, **o)
        a = b
    return moved(a, a, 0)
KNOCK = dict(high=3.4, hops=4, wait=.05, shrink=.26); WALK = dict(high=.42, hops=11, wait=.9, shrink=.985); SHIVER = dict(high=.55, hops=3, wait=.35, shrink=.45, seed=5)
def thump(t, *at_):
    """What the table does when somebody knocks on it."""
    [HEARD.add(('knock', round(a, 4))) for a in at_]; return sum(.55 * math.exp(-(t - a) * 11) * math.sin((t - a) * 62) for a in at_ if t >= a)
def turn(P, red, ids, t, t0, each=0., seed=3):
    """These grains hop, and come down red."""
    ids = np.atleast_1d(ids); HEARD.add(('red', len(ids), round(t0, 4), each, float(P[ids, 0].mean()))); a = t0 + np.arange(len(ids)) * each; u = np.clip((t - a) / .42, 0, 1); P[ids, 3] += 4 * 1.0 * u * (1 - u); P[ids, 4] += np.pi * u * (u < 1); red[ids] = np.maximum(red[ids], np.clip((t - a - .10) / .22, 0, 1))
def back(P, red, ids, t, t0, each=0.):
    ids = np.atleast_1d(ids); a = t0 + np.arange(len(ids)) * each; u = np.clip((t - a) / .42, 0, 1); P[ids, 3] += 4 * 1.0 * u * (1 - u); P[ids, 4] += np.pi * u * (u < 1); red[ids] *= 1 - np.clip((t - a - .10) / .22, 0, 1)
def none(P): return np.zeros(len(P), 'f4')
T1 = states()['field'][ONE]; T2 = states()['field'][TWO]
HEAD = (0, -1.6, 82, 27); ALL = (0, .6, 92, 36)

def cold(s, t):
    k = s.c(1, 1) + .5; go = s.e(3) + 2.3; P = chain(t, 'head', (k, 'field', KNOCK)); r = none(P); r[ONE] = ss(k, k + .6, t) if t > k else 0.; two = s.w(4, 'doubled') + .1; turn(P, r, TWO, t, two)
    return dict(P=P, red=r, **fly(t, (0, (0, -1.6, 74, 22)), (k - .3, HEAD), (k + 2.6, ALL), (go, (-2, 1.4, 84, 38)), (s.c(4) + .3, (T1[0] + 1.7, T1[1] - 1.1, 9.5, 48, -14)), (s.dur, (T1[0] + 1.9, T1[1] - 1.2, 8.4, 50, -4))), shake=thump(t, k), aper=lerp(4, 9, ss(go, s.c(4), t)), veil=.6 * ss(go + .6, s.c(4), t), down=.55)
def title(s, t):
    k = .25; P = chain(t, 'field', (k, 'title', WALK)); r = none(P); r[[ONE, TWO]] = 1.
    return dict(P=P, red=r, **fly(t, (0, (0, 1.6, 100, 40)), (3.4, (0, 1.2, 84, 27)), (s.dur, (0, 1.2, 78, 23))))
def field(t, one=9., two=9.):
    P = moved('field', 'field', 0); r = none(P)
    if one < 9: r[ONE] = 1.
    return P, r
def label(x, y, wide, *it): return words((x, y, wide), *it)
def near(P, dx, dy, wide, tilt, turn=0.): return P[0] + dx, P[1] + dy, wide, tilt, turn
def pill(s, t):
    k = .15; j = s.w(3, 'double'); P = chain(t, 'title', (k, 'field', KNOCK), (j, 'field', SHIVER)); r = none(P); r[[ONE, TWO]] = 1.; back(P, r, [ONE, TWO], t, k + 1.2, .12); a1, a2 = s.w(1, 'one') - .05, s.w(1, 'two') - .05; turn(P, r, ONE, t, a1); turn(P, r, TWO, t, a2)
    f = lambda tx, x: (tx, x, -17.6, 2.1, .5, 600, 'Archivo'); g = s.c(2) - .5
    return dict(P=P, red=r, print_=label(0, 0, 90, f('Older pills: 1 in 7,000', -19.5), f('Newer pills: 2 in 7,000', 19.5)), ink=ss(g + 1.2, g + 1.8, t), veil=.55 * bump(t, 2.6, g + 1.5, .8), **fly(t, (0, (0, 1.2, 84, 27)), (3.4, (12, 8, 40, 60, 16)), (s.c(1) - .2, near(T1, 5, .5, 26, 57, 4)), (s.c(1, 1) + .4, near(T1, 1.6, -1.2, 12.5, 50, -10)), (g, near(T1, 1.9, -1.1, 11.2, 50, -4)), (g + 2.1, (0, -4, 94, 32)), (s.dur, (0, -4.2, 91, 28))), shake=thump(t, k), aper=lerp(5, 8, bump(t, s.c(1), g, .8)), down=.55)
def cost(s, t):
    P, r = field(t); r[[ONE, TWO]] = 1.; return dict(P=P, red=r, **fly(t, (0, (-24, 10, 30, 62, -18)), (s.dur, (14, 9, 40, 58, 14))), dim=lerp(.66, .54, ss(0, s.dur, t)), sunc=(2.2, 2.35, 2.6), aper=7, veil=.6, down=.6)
def names(s, t):
    """The shouted name fills the table. The counted one is a grain. Then a guide that has both: the good news in rice, the bad news in small print."""
    S = states(); k0, k1 = s.w(0, 'shouting') - .5, s.c(0, 2) + .1; k2 = s.c(2, 1) - .5; k3 = s.c(4, 1) + .1; P = chain(t, 'field', (k0, 'hundred', WALK), (k1, 'field', KNOCK), (k2, 'fewer', WALK), (k3, 'apart', KNOCK)); r = none(P); w = s.w(0, 'one', 2) if len([x for x in s.lines[0]['words'] if x[0].lower().strip(',.:') == 'one']) > 2 else k1 + 1.4
    if t < k1: r[[ONE, TWO]] = 1 - ss(k0, k0 + .4, t)
    turn(P, r, ONE, t, w); r[ONE] *= 1 - ss(k2, k2 + .4, t); pr, ink = None, 0.; veil = .6 * bump(t, k1 + .8, k2 - .2, .8)
    if k2 < t < k3: pr = label(0, 0, 90, ('Cancer of the womb: 30 in 10,000, instead of 8', 0, -14.4, 1.35, .5, 440, 'Archivo')); ink = ss(s.c(3) + .3, s.c(3) + .9, t)
    if t >= k3:
        L_, Q = S['apL'], S['apR']; w5 = lambda x, n=0: s.w(5, x, n); a, b, e, g = w5('thirtythree') - .1, w5('seventeen') - .1, w5('five', 1) - .1, w5('eleven') - .1; turn(P, r, L_[:33], t, a, .022); back(P, r, L_[17:33], t, b, .04); turn(P, r, Q[:5], t, e, .05); turn(P, r, Q[5:11], t, g, .09)
        f = lambda tx, x, y=-12.4, h=1.75, w_=640: (tx, x, y, h, .5, w_, 'Archivo'); n1, n2 = ('33 → 17' if t > b + .7 else '33'), ('5 → 11' if t > g + .6 else '5'); it = [f('Breast cancer', -13.2, 14.3, 1.15, 480), f('Cancer of the womb', 13.2, 14.3, 1.15, 480)] + ([f(f'{n1} in 1,000', -13.2)] if t > a + .4 else []) + ([f(f'{n2} in 1,000', 13.2)] if t > e + .2 else []); pr = label(0, 0, 60, *it); ink = ss(s.c(5) - .1, s.c(5) + .4, t)
    return dict(P=P, red=r, print_=pr, ink=ink, veil=veil, **fly(t, (0, (0, -4.0, 91, 28)), (k0 + 1.2, (0, .2, 92, 24)), (k1 - .1, (0, .2, 88, 23)), (k1 + 1.7, near(T1, 1.2, -.9, 11, 52, 10)), (k2 - 1.4, near(T1, .9, -.7, 9, 54, 16)), (k2 + .9, (0, -.6, 92, 25)), (k3 - .1, (0, -1.6, 86, 24)), (k3 + 1.5, (0, -3.2, 66, 29)), (s.c(6), (0, -3.2, 63, 27)), (s.dur, (0, -3.2, 61, 25))), shake=thump(t, k1, k3), down=.55)
def two(s, t, word, k, L_, Q, t1, t2, each1, each2, l1, l2, n1, n2, start=0., K=None):
    """A headline of two thousand grains, a knock, and the two thousands that it was made of."""
    P = chain(t, word, (k, 'two', KNOCK)); r = none(P); turn(P, r, L_, t, t1, each1); turn(P, r, Q, t, t2, each2); f = lambda tx, x, y=-12.4, h=1.75, w=640: (tx, x, y, h, .5, w, 'Archivo'); e1, e2 = t1 + each1 * len(L_) + .3, t2 + each2 * len(Q) + .3
    pr = label(0, 0, 60, f(l1, -13.2, 14.3, 1.15, 480), f(l2, 13.2, 14.3, 1.15, 480), *([f(n1, -13.2)] if t > e1 else []), *([f(n2, 13.2)] if t > e2 else [])); return dict(P=P, red=r, print_=pr, ink=ss(t1 - 1.6, t1 - 1.1, t), shake=thump(t, k), down=.55, **fly(t, *(K or ((0, (0, -2.6, 46, 20)), (k, (0, -2.4, 52, 24)), (k + 1.6, (0, -3.0, 65, 30)), (s.dur, (0, -3.2, 61, 26))))))
def sausage(s, t):
    S = states(); k = s.c(2) - .35; a, b = s.w(4, 'fiftysix') - .3, s.w(4, 'sixtysix') - .3
    d = two(s, t, 'sausage', k, S['redL'][:56], S['redR'][:66], a, b, .012, .014, 'Hardly any processed meat', 'The most', '56 in 1,000', '66 in 1,000'); d['fade'] = 1.
    if t < 3.: d['P'] = chain(t, 'two', (.15, 'sausage', WALK), (99, 'two', {})); d['red'] = none(d['P'])
    return d
def lottery(s, t):
    k = s.c(1) - .4; go = s.c(2, 0) - .2; a, b = s.w(1, 'buy') - .1, s.w(1, 'two') - .05; S = states(); P = chain(t, 'jackpot', (k, 'two', KNOCK)) if t > 1.9 else chain(t, 'two', (.05, 'jackpot', WALK)); r = none(P); i, j = near2(); turn(P, r, i, t, a); turn(P, r, j, t, b)
    if t < go: return dict(P=P, red=r, shake=thump(t, k), veil=.6 * ss(k + .4, a, t), down=.55, **fly(t, (0, (0, -1.6, 72, 24)), (k, (0, -1.0, 68, 22)), (go, (-13, 1.8, 13, 48, -8))))
    c = states()['tile'][:2000].copy(); X, Y = plain2(); P = np.concatenate([X, np.zeros((2, 1))], 1); r = np.ones(2); u = (t - go) / (s.dur - go); return dict(P=P, red=r, plain=(5, 7), down=.55, veil=.72 * (1 - ss(s.e(3) + .3, s.e(3) + .8, t)), crowd=.75, area=(0, 10 + 60 * u ** 2, lerp(12, 150, u ** 2)), **fly(t, (go - .01, (0, 0, 10, 50, -6)), (go + 1.6, (0, 1, 20, 54, -3)), (s.dur, (0, 34, 170, 66, 0))))
@lru_cache(1)
def near2(): P = states()['two']; d = np.hypot(P[:, 0] + 13.6, P[:, 1] - 2.2); return tuple(np.argsort(d)[[0, 9]])
@lru_cache(1)
def plain2(): return np.array([[-1.1, .4, .5, .33], [1.2, -.5, 2.2, .33]]), None
def smoke(s, t):
    S = states(); k = s.c(2) - .4; a, b = s.w(2, 'six') - .1, s.c(3, 0) + 1.2
    d = two(s, t, 'lungs', k, S['redL'][:6], S['redR'][:140], a, b, .06, .034, 'Never smoked', 'Still smoking', '6 in 1,000', '140 in 1,000', K=((0, (0, -2.6, 50, 20)), (k, (0, -2.4, 54, 24)), (k + 1.6, (0, -3.0, 65, 30)), (b, (0, -3.2, 63, 27)), (s.c(4) - .3, (0, -3.2, 62, 27)), (s.dur, (8.4, -3.9, 52, 30, 5))))
    if t < 3.: d['P'] = chain(t, 'two', (.05, 'lungs', WALK)); d['red'] = none(d['P'])
    if t > s.c(4): d['down'] = .5
    return d
RIM, UP = 12.4, 5.5
def sieve(s, t):
    S = states(); ill, alarm, held = S['ill'], S['alarm'], S['held']; A, B = S['sieve'], S['under']; lift = s.c(4) + .2; go = s.e(4) + .6; n = 1000; u = ss(lift, go, t); a = s.w(0, 'ten') - .1; stay = np.zeros(n, bool); stay[held] = True
    z0 = UP * u + 1.1; P = np.concatenate([A, np.zeros((n, 1))], 1); P[:, 3] += z0; jig = ss(go, go + .3, t) * (1 - ss(go + 3.4, go + 3.9, t)); sx, sy = 1.0 * math.sin(t * 15.) * jig, .5 * math.sin(t * 15. + 1.4) * jig; P[:, 0] += sx + jig * .4 * np.sin(t * 15 + 6.3 * SEED[:n]); P[:, 1] += sy + jig * .4 * np.cos(t * 13 + 6.3 * SEED[1:n + 1]); P[:, 3] += jig * .5 * np.abs(np.sin(t * 23 + 20 * SEED[:n])); P[:, 2] += jig * np.sin(t * 9 + 9 * SEED[:n]) * .8
    t0 = go + .25 + 3.0 * SEED[n:2 * n] ** 1.2; q = np.clip(t - t0, 0, None); h = np.maximum(0, z0 - .5 * 420 * q ** 2); T0 = np.sqrt(2 * z0 / 420); w = np.clip(q / (T0 + .3), 0, 1); f = ~stay & (q > 0); bounce = np.clip(q - T0, 0, None); hb = np.where((bounce > 0) & (bounce < .14), 4 * 1.0 * (bounce / .14) * (1 - bounce / .14), 0)
    P[f, 0] = (A[:, 0] + (B[:, 0] - A[:, 0]) * w)[f]; P[f, 1] = (A[:, 1] + (B[:, 1] - A[:, 1]) * w)[f]; P[f, 2] = (A[:, 2] + (B[:, 2] - A[:, 2]) * w)[f]; P[f, 3] = (h + hb + RAD * .93)[f]; P[f, 4] = ((1 - np.clip(q / T0, 0, 1)) * 2.4)[f]
    off = ss(s.c(5) - .9, s.c(5) + .5, t); mv = np.array([16.5 * off, 2.6 * off, -UP * .97 * off]); P[stay, 0] += mv[0]; P[stay, 1] += mv[1]; P[stay, 3] += mv[2]; left = -12.6 * off; P[~stay, 0] += left
    r = none(P); turn(P, r, ill, t, a, .06); it = []; a9 = s.w(5, 'nine') - .1; f = lambda tx, x, y=-15.6, h=1.9, w_=640: (tx, x, y, h, .5, w_, 'Archivo')
    if t > a9: it = [f('9 of 98', 11.0, -13.6, 2.0)]
    K = ((0, (0, -1.2, 44, 42)), (s.c(1), (0, -.8, 40, 46)), (s.c(2) + 1.5, (0, -.4, 34, 50)), (lift, (0, 0.2, 40, 50)), (go, (0, .6, 56, 52)), (s.c(5) - .9, (0, .6, 56, 52)), (s.c(5) + .7, (3.4, -3.4, 66, 38)), (s.c(5, 1) - .5, (14, 0, 44, 30)), (s.c(5, 1) + .7, (16.5, -1.3, 41, 22)), (s.c(6) - .4, (16.5, -1.2, 39.5, 22)), (s.c(6) + 1.6, (6.5, -4.6, 62, 34)), (s.c(7) + 1, (7, -4.8, 60, 32)), (s.c(8, 1) - .3, (4, -4.6, 62, 34)), (s.c(8, 1) + 1.6, (MISS()[0] - 12.6 + 1.2, MISS()[1] - 1.4, 17, 46)), (s.dur, (MISS()[0] - 12.6 + 1.2, MISS()[1] - 1.4, 15, 48)))
    return dict(P=P, red=r, sieve=(sx + mv[0], sy + mv[1], z0 + mv[2], 0.), print_=label(0, 0, 60, *it) if it else None, ink=ss(s.c(6) - .2, s.c(6) + .4, t), veil=.5 * ss(s.c(8, 1) + .6, s.c(8, 1) + 1.6, t), down=.55, aper=4, **fly(t, *K))
def MISS(): S = states(); return S['under'][S['missed'][0]]
def keep(s, t):
    a = s.w(0, 'out') - 1.2; P = chain(t, 'field', (a, 'ask', WALK)); r = none(P); r[ONE] = 1.; q = states()['ask'][ONE]; go = s.c(2) - .6
    return dict(P=P, red=r, aper=lerp(4, 10, ss(go, s.dur, t)), down=.55, **fly(t, (0, (0, -.6, 94, 32)), (a + 2., (0, -1.8, 92, 25)), (go, (0, -1.8, 88, 24)), (s.c(2, 1) + 1.6, (q[0] - 1.2, q[1] - 1.2, 8.5, 52, -16)), (s.dur, (q[0] - .7, q[1] - .7, 5.6, 58, -8))))
def end(s, t):
    k = s.e(0) + 3.3; h = s.e(2) + .1; P = chain(t, 'ask', (.3, 'head', WALK), (k, 'field', KNOCK), (h, 'bratwurst', WALK)); r = none(P); r[ONE] = 1 - ss(.3, .8, t) if t < k else ss(k, k + .5, t); turn(P, r, TWO, t, k + .75); r *= 1 - ss(h, h + .5, t)
    return dict(P=P, red=r, shake=thump(t, k), down=.55, fade=1 - ss(s.dur - 1.1, s.dur - .1, t), **fly(t, (0, (0, -1.0, 92, 30)), (2.4, HEAD), (k - .2, HEAD), (k + 1.8, ALL), (h, (0, 1, 88, 34)), (h + 3, (0, -.5, 80, 24)), (s.dur, (0, -.5, 76, 22))))
SCENES = dict(cold=cold, title=title, pill=pill, cost=cost, names=names, sausage=sausage, lottery=lottery, smoke=smoke, sieve=sieve, keep=keep, end=end)
def picture(t, size=(W, H), caps=True):
    s = at(t); k = SCENES[s.id](s, t - s.start); veil = k.pop('veil', 0.); im = shoot(**k, time=t, size=size)
    if veil: a = veil * np.array([ss(size[1] * .70, size[1] * .82, y) for y in range(size[1])], 'f4')[:, None, None]; im = (im * (1 - a) + np.array([5, 14, 44], 'f4') * a).astype('u1')
    return caption(im, t) if caps and size == (W, H) else im

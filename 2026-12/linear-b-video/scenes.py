"""One function for each shot: which slips lie on the desk and where they are going. plan() holds the moments that the sounds need too."""
from look import *
from art import GRID, CONS, VOW
from things import BOX
def out(u): u = clamp(u); return 1 - (1 - u) ** 3
def pose(t, t0, a, b, d=.55, high=2.6):
    """On its way from a to b, each (x, y, turn): lifted, carried, and put down."""
    u = out((t - t0) / d); q = clamp((t - t0) / d); return lerp(a[0], b[0], u), lerp(a[1], b[1], u), .03 + high * (1 - u) * (1.15 if q > 0 else 1), lerp(a[2], b[2], u)
def lay(item, t, t0, b, a=None, d=.55, high=2.6, z=0., **k):
    """A slip that is put down at t0 + d; before t0 it isn't there."""
    if t < t0: return []
    a = a or (b[0] + 16, b[1] - 24, b[2] + 24); x, y, h, r = pose(t, t0, a, b, d, high); u = clamp((t - t0) / d); return [slip(item, x, y, h + z, r, curl=.05 + .5 * (1 - u), curl2=.4 * (1 - u), **k)]
def at_(i, j, gap=0.): return (i - 2) * (CW + gap), (.5 - j) * (CH + gap)
def cell(i, j, t, t0=-9., gap=0., frm=None, sound=None, flip=0., lift=0., d=.6, ox=0., oy=0., s=1., tilt=0.):
    """One of the ten slips of the table. sound: from when on its sound is written on it; it never is before the film has earned it."""
    if t < t0: return []
    x, y = at_(i, j, gap); b = (x + ox, y + oy, tilt); a = frm or (b[0] * 1.6 + 6, b[1] - 26, 20.); X, Y, z, r = pose(t, t0, a, b, d); m = 0. if sound is None else clamp((t - sound) / .45); f = math.sin(math.radians(min(flip, 180.))) * CW * .52 if flip else 0.
    return [slip('s.' + GRID[i, j], X, Y, z + lift + f, r, flip=flip, curl=.02 + .4 * (1 - clamp((t - t0) / d)) + .5 * math.sin(math.radians(flip)), back=piece(i, j), to='s.' + GRID[i, j] + '+' if m > 0 else None, m=m)]
def pencil(x, y, turn, z=0.): M = move(x, y, z) @ qmat(quat((0, 0, 1), turn)); return [thing('pencil', M, (.95, .60, .06), .30), thing('wood', M, (.86, .66, .42)), thing('lead', M, (.08, .08, .10), .3), thing('rubber', M, (.86, .22, .16))]
def scissors(x, y, turn, open_, z=0.): q = move(x, y, z) @ qmat(quat((0, 0, 1), turn)); L, R = q @ qmat(quat((0, 0, 1), open_)), q @ qmat(quat((0, 0, 1), -open_)); return [thing('blade.left', L, (.72, .76, .80), .9), thing('blade.right', R, (.72, .76, .80), .9), thing('ring.left', L, (.012, .06, .36), .5), thing('ring.right', R, (.012, .06, .36), .5)]
def clay(k, x, y, turn=0., s=1., bake=1., z=0.): return thing(k, move(x, y, z) @ qmat(quat((0, 0, 1), turn)) @ scale(s, s, s), kind=1, tx=k, bake=bake)
def carton(x, y, turn=0.): return thing('carton', move(x, y, 0) @ qmat(quat((0, 0, 1), turn)), kind=2, tx='carton')
@lru_cache(12)
def filled(x, y, seed, n=104, gap=None):
    """A carton full of slips, standing one behind the other. gap: leave room at this place."""
    R = np.random.default_rng(seed); o = []
    for i in range(n):
        u = -BOX[0] / 2 + .6 + (BOX[0] - 1.2) * i / (n - 1); u += (0 if gap is None else .5 * math.copysign(1, u - gap) * math.exp(-abs(u - gap) / 2.2)); lean = R.normal(0, 3) + 6; q = qmul(quat((0, 1, 0), 90 - lean), quat((0, 0, 1), 90)); it = f'b.{int(R.integers(0, 12))}'; e = slip(it, x + u, y + R.normal(0, .14), 3.05 + R.uniform(0, .9) + .25, back=patch(int(R.integers(0, 10)))); e[8:12] = q; e[4], e[5] = 7.62, 5.08; e[24] = 0.; w = e[12:16]; o.append(e)
    return o
@lru_cache(None)
def plan(i):
    s = timeline()['by'][i]; c, e, w = s.c, s.e, s.w
    if i == 'hook': return dict(land=[.5, 1.1, 1.7])
    if i == 'title': R = np.random.default_rng(6); return dict(land=[.15 + .075 * k + R.uniform(0, .05) for k in range(21)], zh=[2.1 + .13 * k for k in range(4)])
    if i == 'fire': return dict(burn=c(1) - .1, baked=c(1, 1) + .2, many=c(2) - .1, go=c(2, 1) + 1.0)
    if i == 'desk': return dict(tally=[c(0) + .9 + .62 * k for k in range(int((e(1) - c(0) - .9) / .62) + 1)][:18], card=c(2) + .2, snip=[lerp(c(2) + 1.15, c(3) - 3.1, k / 4) for k in range(5)], turn=c(3) - 2.55, boxes=c(3) - .25, guess=[c(4) + .1, c(4) + .75, c(4) + 1.4], away=c(4, 1) - .1, one=c(4, 1) + .9)
    if i == 'turn': return dict(a=[c(0) - .55 + .5 * k for k in range(3)], under=c(1, 1) + .1, b=[c(2) + .1 + .4 * k for k in range(3)], under2=c(2, 1) + .3)
    if i == 'pair': return dict(buo=c(0) - .5, bua=c(0) + .2, clear=c(1) - .4, word=c(1) - .1, ti=c(1) + 1.0, to=c(1) + 1.6, click=c(1, 1) + 1.0, si=c(2) - .2, so=c(2) + .3, click2=c(2) + 1.1, join=c(3) + .5)
    if i == 'grid': return dict(rest=[c(0) + .3 + .42 * k for k in range(6)], print_=c(0) - .2, wave=c(1) + .2, dim=e(1) + .9)
    if i == 'guess': return dict(etr=c(0, 2) - .1, more=[c(1) + .1 + .09 * k for k in range(18)], clear=c(2) - .5, a=c(2) - .1, a2=w(2, 'AH'), ni=c(3) - .1, ni2=c(3, 1), mi=c(4) + .3, so=c(4) + .8, word=c(4, 1), no=w(5, 'NO') - .1, so2=c(5, 1) + .5, si=w(5, 'SI') - .1, mi2=c(6) + .3, mo=c(6) + 1.1)
    if i == 'read': return dict(land=[c(0) - .1, c(0) + .3, c(0) + .7], ko=c(2), name=w(2, 'Knossos') + .1, tab=c(3) - .1, bbc=c(4, 1) - .1)
    if i == 'sheep': return dict(first=c(0) - .55, pa=c(1), here=c(1, 1) - .1, n=[c(2) + .1, c(3, 1) + .5, c(4, 1) + .5, c(5) + .9], second=c(4) - .2, third=c(5) - .2, all=c(6) - .25, table=c(7) - .25)
    if i == 'back': return dict(turn=[c(0, 1) + .2 + .17 * k for k in range(10)])
    if i == 'end': return dict(file=c(0) + .4, down=c(1) + .2)
    return {}

# ---------------------------------------------------------------- the shots
class Q:
    def __init__(s, cam, slips=(), things=(), **k): s.cam, s.slips, s.things, s.k = cam, list(slips), list(things), k
def drift(t, a, b, D): return mixv(a, b, clamp(t / D))
def hook(s, t):
    p = plan('hook')['land']; S = []
    for k, (it, x, r) in enumerate((('s.ko', -6.3, 2.), ('s.no', 0., -1.5), ('s.so', 6.3, 1.))): S += lay(it, t, p[k], (x, .4, r))
    return Q(Cam(drift(t, (-1.5, -15, 22), (1., -12.5, 19.5), s.dur), (0, -1.5, 0), 34, aper=30), S, pencil(-19, -9.5, 28) if False else [])
ROWS = ((8, 5.9), (8, .3), (5, -5.3))
def title_at():
    o = []
    for n, y in ROWS: o += [((k - 3.5) * 4.55 + (1.3 if n == 8 and y > 5 and k > 0 else 0) - (1.3 if y > 5 and k == 0 else 0), y) for k in range(n)]
    return o
TXT = title_at()
def title(s, t):
    p = plan('title'); R = np.random.default_rng(2); S = []
    for k, (x, y) in enumerate(TXT): S += lay(f't.{k}', t, p['land'][k], (x, y, R.uniform(-3.5, 3.5)), (x + R.uniform(-8, 8), y - 26, R.uniform(-80, 80)), d=.5, high=5, back=patch(k))
    for k in range(4): S += lay(f'z.{k}', t, p['zh'][k], (6.9 + 3.4 * k, -5.3, R.uniform(-3, 3)), d=.45, back=patch(k + 3), s=.70)
    return Q(Cam(drift(t, (0, -20, 46), (0, -17, 43), s.dur), (0, -.3, 0), 31, aper=16), S)
def fire(s, t):
    p = plan('fire'); b = ss(p['burn'] + .6, p['baked'] + .6, t); f = ss(p['burn'], p['burn'] + .6, t) * (1 - ss(p['baked'] - .1, p['baked'] + 1.3, t)); fl = 1 + f * (.10 * math.sin(t * 7.1) + .05 * math.sin(t * 11.3 + 1) + .02 * math.sin(t * 29))
    if t < p['many']: return Q(Cam(drift(t, (-6, -15, 20), (3, -14, 21), p['many']), drift(t, (-1.5, -1, 0), (.5, -1.2, 0), p['many']), 36, aper=26), [], [clay('Dn1094', 0, .8, 4, 1., b)], fire=f, power=fl * (1 - .22 * f), amb=1 - .80 * f, lamp=mixv(LAMP, (-24, 26, 26), f))
    u = t - p['many']; T_ = []; K = list(TABLETS)
    for k in range(15):
        i, j = k % 5, k // 5; stay = k in (6, 7, 8); x, y = (i - 2) * 11.6 + (j % 2) * 1.2, (1 - j) * 7.6 + 1.6; a = out((u - .05 * k) / .5); go = 0 if stay else ss(p['go'] - p['many'] + .05 * (4 - i), p['go'] - p['many'] + .9 + .05 * (4 - i), u); T_.append(clay(K[(k * 3 + j) % 5], x + 74 * go, y - 30 * (1 - a), [4, -6, 2, -3, 7][(k * 2) % 5], .60, 1., 4 * (1 - a)))
    return Q(Cam(drift(u, (0, -27, 45), (0, -23, 41), 14), (0, .2, 0), 34, aper=16), [], T_)
def desk(s, t):
    p = plan('desk')
    if t < p['card'] - .25:
        S = []
        for k, a in enumerate(p['tally']): S += lay(f'b.{k % 12}', t, a, ((k % 6 - 2.5) * 6.1 - .6 * (k // 6), 8.6 - 8.6 * (k // 6), [2, -3, 1, 4, -2, 0][k % 6]), d=.45, back=patch(k))
        return Q(Cam(drift(t, (-7, -31, 40), (3, -25, 42), 14), drift(t, (-1, 1, 0), (0, .3, 0), 14), 35, aper=15), S, pencil(-4 + 1.2 * math.sin(t * 2.1), -16.2, 16) + scissors(27, 6, 200, 9) + [carton(-33, 19, 38)])
    if t < p['boxes']:
        S = []; n = p['snip']; tu = p['turn']; sc = []; cuts = [('v', 1), ('v', 3), ('h', 0), ('v', 2), ('v', 4)]
        for i in range(5):
            for j in range(2):
                gx = sum(.42 * ss(n[q] + .2, n[q] + .5, t) * (1 if i >= v else -1) * .5 for q, (h, v) in enumerate(cuts) if h == 'v'); gy = .42 * ss(n[2] + .2, n[2] + .5, t) * (.5 if j == 0 else -.5); w = ss(tu, tu + .7, t); x, y = at_(i, j, .75 * w); k = i + 5 * j; f = 180 * (1 - ss(tu + .25 + .08 * k, tu + .80 + .08 * k, t)); a = out((t - p['card']) / .7); R_ = [2, -2, 3, -1, 1.5, -3, 2, 1, -2, 2.5][k] * w
                S.append(slip(f'b.{k}', x + gx, y + gy + 1.4 - 40 * (1 - a), .03 + 3 * (1 - a) + math.sin(math.radians(f)) * 2.7, R_, flip=f, curl=.03 + .5 * math.sin(math.radians(f)), back=piece(i, j, 1)))
        for q, (h, v) in enumerate(cuts):
            if n[q] - .32 <= t < n[q] + .34:
                u = clamp((t - n[q] + .2) / .42); o_ = 5 + 13 * abs(math.cos((t - n[q]) * 15)); sc = scissors((v - 2.5) * CW, 1.4 - 17.5 + 13 * u, 90, o_, .3) if h == 'v' else scissors(-22.5 + 24 * u, 1.4, 0, o_, .3)
        return Q(Cam(drift(t - p['card'], (0, -20, 37), (0, -17, 34), 9), (0, .1, 0), 35, aper=16), S, sc)
    if t < p['guess'][0] - .3:
        u = t - p['boxes']; S, T_ = [], []; rows = 4; cols = 4
        for j in range(rows):
            for i in range(cols): x, y = (i - 1.5) * 31, 40 - 17 * j - 16; T_.append(carton(x, y)); S += filled(x, y, i + 9 * j, 92)
        return Q(Cam(drift(u, (-15, -44, 34), (10, -40, 42), 7.5), drift(u, (-9, -5, 2), (3, 3, 0), 7.5), 38, aper=20), S, T_, amb=1.45)
    S = []
    for k, (x, y, r) in enumerate(((-13.5, 1.5, 5), (0, -1., -3), (13.5, 2., 4))): g = p['guess'][k]; o = ss(p['away'] + .1 * k, p['away'] + .8 + .1 * k, t); S += [q for q in lay(f'g.{k}', t, g, (x + 0 * o, y + 34 * o, r + 30 * o), back=patch(k + 4))]
    S += lay('s.to', t, p['one'], (0, .4, -1), d=.7); return Q(Cam(drift(t - p['guess'][0], (0, -20, 34), (0, -15.5, 27), 11), (0, -.8, 0), 34, aper=20), S, pencil(-6, -8.4, 5) if t > p['one'] else [])
A_, B_ = ('ru-ki-ti-ja', 'ru-ki-ti-jo', 'ru-ki-to'), ('ko-no-si-ja', 'ko-no-si-jo', 'ko-no-so')
def words(t, W_, T0, under, x, turn=(1., -1., .6)):
    o = []
    for k, w in enumerate(W_): m = clamp((t - under - .28 * k) / .4); o += lay('w.' + w, t, T0[k], (x, 6.6 - 5.5 * k, turn[k]), to='w.' + w + '+' if m > 0 else None, m=m)
    return o
def turn(s, t):
    p = plan('turn'); u = ss(p['b'][0] - .5, p['b'][0] + .5, t); S = words(t, A_, p['a'], p['under'], -8.6 * u); S += words(t, B_, p['b'], p['under2'], 8.6, (-1., .8, -.5)); return Q(Cam(keys(t, (0, (0, -17, 27)), (p['b'][0] - .6, (0, -15, 25.5)), (p['b'][0] + .6, (0, -19, 36)), (s.dur, (0, -17, 34))), (0, .1, 0), 34, aper=18), S)
def pair(s, t):
    p = plan('pair')
    if t < p['clear']: S = lay('l.no', t, p['buo'], (0, 3.6, 1.)) + lay('l.na', t, p['bua'], (0, -2.4, -1.)); return Q(Cam(drift(t, (0, -16, 25), (0, -14, 23), 9), (0, -.6, 0), 34, aper=20), S)
    j = ss(p['join'], p['join'] + .7, t); w = p['word']; g = 1.5 * (1 - ss(p['click'], p['click'] + .45, t)); g2 = 1.5 * (1 - ss(p['click2'], p['click2'] + .45, t)); xo = lerp(-4.2, 2 * CW - CW / 2, j); x2 = lerp(4.2, CW - CW / 2 + 0., j); S = []; up = lerp(0, 0, j)
    S += lay('w.ru-ki-ti-jo+', t, w, (-24.2 + 5.4, 4.0, 2.)) + lay('w.ru-ki-to+', t, w + .25, (-24.2 + 5.4, -1.6, -1.5)) + lay('w.ko-no-si-jo+', t, p['si'] - .5, (18.8, 4.0, -2.)) + lay('w.ko-no-so+', t, p['si'] - .25, (18.8, -1.6, 1.5))
    for (i, jj, t0, gg, X) in ((0, 0, p['ti'], g, -4.2), (0, 1, p['to'], g, -4.2), (1, 0, p['si'], g2, 4.2), (1, 1, p['so'], g2, 4.2)):
        x = lerp(X, -CW / 2 if i == 0 else CW / 2, j); y = (.5 - jj) * (CH + gg); S += lay('s.' + GRID[i, jj], t, t0, (x, y, 0.), (-16 if i == 0 else 16, y, 8), d=.6)
    return Q(Cam(keys(t, (w, (0, -20, 37)), (p['join'], (0, -18, 35)), (p['join'] + 2.5, (0, -14, 25))), (0, -.7, 0), 34, aper=18), S)
def grid(s, t):
    p = plan('grid'); S = []; order = [(2, 0), (2, 1), (3, 0), (3, 1), (4, 0), (4, 1)]; d = ss(p['dim'], p['dim'] + 2.0, t); x0 = 1.5 * CW * (1 - ss(p['rest'][0] - .2, p['rest'][0] + 1.4, t))
    for (i, j) in GRID:
        k = order.index((i, j)) if (i, j) in order else -1; l = .55 * math.sin(math.pi * clamp((t - p['wave'] - .12 * (i + 5 * j)) / .5)); S += cell(i, j, t, -9. if k < 0 else p['rest'][k], ox=x0, lift=max(l, 0))
    S += lay('1948', t, p['print_'], (18.9, 4.4, -5), back=patch(3), s=.82)
    return Q(Cam(keys(t, (0, (0, -14, 25)), (2.6, (2.2, -19, 35)), (p['dim'], (1., -17.5, 33)), (s.dur, (0, -16, 31))), keys(t, (0, (0, -.7, 0)), (2.6, (2.2, -1.2, 0)), (s.dur, (0, -1.2, 0))), 34, aper=18), S, pencil(-18.6, -9.6, 82), power=1 - .80 * d, amb=1 - .52 * d, cold=.55 * d)
RING = [(i, -1) for i in range(-2, 7)] + [(-1, 0), (-1, 1), (5, 0), (5, 1), (-2, 0), (-2, 1), (6, 0), (6, 1)]
def guess(s, t):
    p = plan('guess'); S = []; far = ss(p['clear'], p['clear'] + .7, t); snd = {(2, 0): p['ni2'], (2, 1): p['no'], (1, 1): p['so2'], (1, 0): p['si'], (3, 0): p['mi2'], (3, 1): p['mo']}
    for (i, j) in GRID: S += cell(i, j, t, sound=snd.get((i, j)))
    for k, (i, j) in enumerate(RING): x, y = at_(i, j); S += [q for q in lay(f'b.{(k * 5) % 12}', t, p['more'][k], (x, y + 40 * far, 0.), d=.5, back=patch(k))]
    S += lay('g.0', t, p['etr'], (0, -11.4, 3 + 20 * far), s=.85) if t < p['clear'] + .6 else []; Y = -14.2
    if t > p['clear'] + .6 or True:
        for k, (it, t0, m0) in enumerate((('s.a', p['a'], p['a2']), ('s.mi', p['mi'], p['word'] + .35), ('s.ni', p['ni'], p['ni2']), ('s.so', p['so'], p['word'] + 1.0))): m = clamp((t - m0) / .45); S += lay(it, t, t0, ((k - 1.5) * 5.9, Y, [1.5, -2, 1, -1][k]), to=it + '+' if m > 0 else None, m=m)
    cam = Cam(keys(t, (0, (0, -16, 32)), (p['etr'], (0, -22, 39)), (p['more'][0], (0, -22, 41)), (p['more'][-1], (0, -20, 57)), (p['clear'] + .1, (0, -20, 56)), (p['clear'] + .8, (0, -27, 43)), (p['word'] + 1.5, (0, -27, 42)), (p['no'], (0, -26, 41)), (s.dur, (0, -25, 39))), keys(t, (0, (0, -1.2, 0)), (p['etr'], (0, -5.4, 0)), (p['more'][-1], (0, -.2, 0)), (p['clear'] + .1, (0, -.2, 0)), (p['clear'] + .8, (0, -8.6, 0)), (p['word'] + 1.5, (0, -8.6, 0)), (p['no'], (0, -8.4, 0)), (s.dur, (0, -8.2, 0))), 35, aper=16); return Q(cam, S)
def read(s, t):
    p = plan('read'); S = []; go = ss(p['tab'], p['tab'] + .7, t)
    for k, (it, x, r) in enumerate((('s.ko', -6.3, 2.), ('s.no', 0., -1.5), ('s.so', 6.3, 1.))): m = clamp((t - p['ko']) / .45) if k == 0 else clamp((t - s.c(0, 1) - .3 - .5 * (k - 1)) / .45); S += lay(it, t, p['land'][k], (x, 2.4 + 32 * go, r), to=it + '+' if m > 0 else None, m=m)
    S += lay('knossos', t, p['name'], (0, -5.0 + 32 * go, -2.), s=.8) if t < p['tab'] + .8 else []; T_ = [clay('Dn1092', 0, 3.4 - 30 * (1 - out((t - p['tab'] - .1) / .7)), 2., 1.)] if t > p['tab'] else []
    S += lay('bbc', t, p['bbc'], (7.5, -3.6, 4.), back=patch(0), z=1.5); return Q(Cam(keys(t, (0, (0, -16, 26)), (p['ko'], (0, -14.5, 24)), (p['tab'], (0, -15, 25)), (s.dur, (0, -17, 27))), (0, -.9, 0), 34, aper=20), S, T_)
SHEET = [('A', 'Dn1094'), ('B', 'Dn1096')]
def sheep(s, t):
    p = plan('sheep'); n = p['n']
    if t < p['second']:
        a = out((t - p['first']) / .8); S = lay('r.1509', t, n[0], (-7.6, -5.6, 1.2), s=.82) + lay('r.2440', t, n[1], (7.6, -5.8, -1.5), s=.82); T_ = [clay('Dn1094', 0, 3.4 - 30 * (1 - a), 0., 1.12)] if t > p['first'] else []
        for k, it in enumerate(('s.pa+', 's.i+', 's.to+')): S += lay(it, t, p['pa'] + .30 * k, (-14.6, 8.0 - 4.9 * k, [3, -3, 2][k]), s=.60, z=.05 * k)
        z = ss(p['here'] - .4, p['here'] + .3, t) * (1 - ss(n[0] - .3, n[0] + .5, t)); return Q(Cam(mixv(drift(t, (0, -19, 32), (0, -17, 30), 16), (-1.0, -5, 14), z), mixv((0, -1.2, 0), (-.2, 3.2, 1.4), z), 35, aper=18), S, T_)
    if t < p['third']: u = t - p['second']; return Q(Cam(drift(u, (3, -17, 27), (0, -15, 25), 7), (0, -.9, 0), 34, aper=20), lay('r.904', t, n[2], (0, -5.2, -1.), s=.88), [clay('Dn1096', 0, 3.4 - 30 * (1 - out(u / .7)), -2., 1.08)])
    if t < p['all']: u = t - p['third']; return Q(Cam(drift(u, (-3, -17, 27), (0, -15, 25), 7), (0, -.9, 0), 34, aper=20), lay('r.19200', t, n[3], (0, -4.6, 1.), s=.88), [clay('Dn1088', 0, 3.0 - 30 * (1 - out(u / .7)), 2., 1.08)])
    if t < p['table']:
        u = t - p['all']; T_ = []; K = list(TABLETS); R = np.random.default_rng(5)
        for k in range(84): i, j = k % 7, k // 7; T_.append(clay(K[int(R.integers(0, 5))], (i - 3) * 12.4 + R.uniform(-.7, .7), 44 - j * 7.7 + R.uniform(-.4, .4), R.uniform(-7, 7), .64))
        return Q(Cam(drift(u, (-10, -28, 17), (8, -34, 44), 7.5), drift(u, (-4, -10, 0), (0, 0, 0), 7.5), 38, aper=18), [], T_)
    u = t - p['table']; S = []; N_ = (1509, 2440, 904, 330, 2390, 2252, 517, 19200); g = out(u / .8); C0 = [(-8.75, 'h.A'), (8.75, 'h.B')]
    for x, it in C0: S.append(slip(it, x, 9.6 + 20 * (1 - g), .03, curl=.01))
    for j in range(4): S.append(slip(f'h.{j + 1}', -19.2 - 20 * (1 - g), 5.5 - 5.0 * j, .03, curl=.01)); [S.append(slip(f'r.{N_[j + 4 * i]}', x + (1 - out((u - .1 * j) / .7)) * (30 if i else -30), 5.5 - 5.0 * j, .03, curl=.01)) for i, (x, _) in enumerate(C0)]
    return Q(Cam(drift(u, (-1, -14, 41), (-1, -13, 38), 7), (-1, -3.4, 0), 36, aper=14), S)
def back(s, t):
    p = plan('back')['turn']; S = []; snd = {(2, 0), (2, 1), (1, 0), (1, 1), (3, 0), (3, 1)}
    for (i, j) in GRID: f = 180 * ss(p[i + 5 * j], p[i + 5 * j] + .62, t); S += cell(i, j, t, sound=-9. if (i, j) in snd else None, flip=f)
    return Q(Cam(drift(t, (0, -15, 32), (0, -9, 28.5), 12), drift(t, (0, -2.2, 0), (0, -2.0, 0), 12), 36, aper=12), S)
def end(s, t):
    p = plan('end'); T_ = [carton(0, 0)] + [carton(x, y) for x, y in ((-31.5, 1.2), (31.5, -.8), (0, 13), (-31.5, 14), (31.5, 12.6))]; S = filled(0, 0, 77, 92, 3.0) + [q for k, (x, y) in enumerate(((-31.5, 1.2), (31.5, -.8), (0, 13), (-31.5, 14), (31.5, 12.6))) for q in filled(x, y, 40 + k, 86)]
    u = ss(p['file'], p['file'] + .8, t); d = ss(p['down'], p['down'] + 1.5, t); e = slip('grave', 0, 0, back=patch(6), s=.72); face_ = qmul(quat((1, 0, 0), 48), quat((0, 0, 1), -2)); edge = qmul(quat((0, 1, 0), 84), quat((0, 0, 1), 90)); q = face_ * (1 - ss(p['down'], p['down'] + .7, t)) + edge * ss(p['down'], p['down'] + .7, t) * (1 if face_ @ edge > 0 else -1); q /= np.linalg.norm(q)
    pos = mixv((16, -34, 12), (0, -8.2, 9.4), u); pos = mixv(pos, (3.0, 0, 13.2), ss(p['down'], p['down'] + .75, t)); pos = mixv(pos, (3.0, 0, 4.0), ss(p['down'] + .75, p['down'] + 1.45, t)); e[0:3] = pos; e[8:12] = q; e[24] = .02
    if t >= p['file']: S = S + [e]
    return Q(Cam(keys(t, (0, (0, -31, 21)), (p['down'], (-1, -29, 20)), (p['down'] + 2.6, (-7, -26, 27)), (s.dur, (4, -33, 38))), keys(t, (0, (0, -4., 5.5)), (p['down'], (0, -4.6, 5.8)), (p['down'] + 2.6, (1.5, -2, 4)), (s.dur, (0, 0, 2))), 36, aper=16), S, T_, amb=1.45, fade=1 - ss(s.dur - .9, s.dur - .05, t))
SCENES = dict(hook=hook, title=title, fire=fire, desk=desk, turn=turn, pair=pair, grid=grid, guess=guess, read=read, sheep=sheep, back=back, end=end)
def picture(t, caps=True):
    s = at(t); u = t - s.start; q = SCENES[s.id](s, u); im = shoot(q.cam, q.slips, q.things, seed=t, **q.k); hot = s.id == 'fire' and plan('fire')['burn'] + .3 < u < plan('fire')['baked'] + .9; dark = (s.id == 'grid' and u > plan('grid')['dim'] + .6); return caption(im, t, dark, (255, 222, 180) if hot else HALO) if caps else im

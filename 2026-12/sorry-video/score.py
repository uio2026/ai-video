"""The sound: porcelain, a cello and the noises of a kitchen.

A cracked plate sounds dull. Every piece that goes back in adds one note to a figure of six, and rings a little longer. The sixth note is missing
all through the end of the film, because the sixth piece isn't the narrator's to put in. It comes as the very last sound.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline, falling, fall, ss
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
FIG = [62, 66, 69, 71, 74, 78]                                  # the figure of the six pieces: D, F sharp, A, B, D, and at last F sharp
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
# ---------------------------------------------------------------- porcelain: a struck plate has overtones that fit no scale; a crack takes away the high ones and the ringing
def china(f, ring=1., d=2.6, seed=0, hard=1.):
    R = np.random.default_rng(seed); t = tt(d); o = np.zeros(len(t))
    for k, (q, a, dec) in enumerate(((1, 1., 2.4), (2.31, .62, 3.6), (3.89, .42, 5.2), (5.76, .30, 7.5), (8.1, .20, 10.), (10.9, .13, 14.))): dq = dec / max(ring, .04) + 1.; w = q * (1 + R.normal(0, .004)); o += a * hard ** k * (np.sin(2 * np.pi * f * w * t) + .55 * np.sin(2 * np.pi * f * w * 1.0035 * t + 1)) * np.exp(-t * dq)
    return fade(o * np.minimum(t / .0006, 1) + bp(R.normal(0, 1, len(t)), 2500, 9000) * np.exp(-t * 260) * .5, .0005, .05)
def shards(events, d, seed=1, low=1., dull=.10):
    """Many knocks of broken china: (time, how hard, size)."""
    R = np.random.default_rng(seed); o = np.zeros(int((d + 1.2) * SR))
    for t, g, z in events:
        x = china(R.uniform(900, 2100) / z * low, dull * R.uniform(.6, 1.7), .7 / low ** .5, int(R.integers(1e6)), .95); i = int(t * SR)
        if 0 <= i < len(o) - len(x): o[i:i + len(x)] += x * g
    return o
SIZE = (1.15, .9, 1.5, 1.3, 1.1, .8)
def knocks(name, rate, secs, slow=1., t0=0.):
    """When the simulated pieces hit something, read from the recorded fall: a sudden change of speed is a knock."""
    A = fall(name)[:, :, :3]; dt = 1 / rate; v = np.diff(A, axis=0) / dt / 100; e = []
    for i in range(6):
        j = np.linalg.norm(np.diff(v[:, i], axis=0), axis=1); last = -9
        for k in np.argsort(-j)[:60]:
            t = (k + 1) * dt / slow + t0
            if j[k] > .22 and t < secs and all(abs(t - x[0]) > .035 for x in e if x[2] == SIZE[i]): e.append((t, min(j[k] * .5, 1.) ** .8, SIZE[i]))
    return e
def crash(seed=4, d=1.6, n=60):
    R = np.random.default_rng(seed); e = [(0, 1.3, 1.9), (.004, 1.1, 1.2), (.012, 1., .8)] + [(float(abs(R.normal(0, .16)) + .01), float(R.uniform(.1, .6)), float(R.uniform(.45, 1.2))) for _ in range(n)] + [(.34 + .11 * k - .006 * k * k, .35 * .82 ** k, 1.25) for k in range(9)]; x = shards(e, d, seed); t = tt(.3); k = bp(R.normal(0, 1, len(t)), 70, 500) * np.exp(-t * 26) * 2.2; x[:len(k)] += k; return x

def bar(t, root, ch, v=1., beat=.52, tune=()):
    """Four sly beats: plucked bass, two taps on a cup, and a clarinet that has nothing to do with it."""
    put('pizz', t, root, 78 * v, .3); put('pizz', t + 2 * beat, root + (7 if root < 45 else -5), 66 * v, .3)
    for k in (1, 3): [put('pizz', t + k * beat, x, 44 * v, .2) for x in ch]
    [put('clar', t + a * beat, k, 62 * v, l * beat * .9) for a, k, l in tune]; TAPS.extend([(t + (k + .5) * beat, 1500 if k % 2 else 1180, .5 * v) for k in range(4)])
TAPS = []
SLY = [(38, (57, 62, 65), ((0, 69, .5), (.5, 70, .5), (1, 69, .5), (2, 65, .5), (2.5, 67, .5), (3, 62, 1))), (43, (58, 62, 67), ((0, 70, .5), (1, 67, .5), (1.5, 70, .5), (2, 74, 1.5))), (45, (57, 61, 67), ((.5, 73, .5), (1, 70, .5), (1.5, 67, .5), (2.5, 64, .5), (3, 61, .8))), (38, (57, 62, 65), ((0, 62, .5), (1, 65, .5), (1.5, 69, .5), (2, 74, .4), (3, 62, .4)))]
def sly(a, b, first=0, v=1.):
    """From a on, as many beats as fit before b, where the narrator is found out and it stops."""
    t, k = a, first
    while t + .9 < b:
        r, c, m = SLY[k % 4]; bt = .52
        if t + 4 * bt <= b: bar(t, r, c, v, bt, m if k % 2 == 0 or v > .8 else ())
        else: put('pizz', t, r, 70, .3)
        t += 4 * bt; k += 1
def drops(a, b, n, v=1., step=.62, ring=1.):
    """The figure of the pieces, with silence where a piece is missing."""
    t, k = a, 0
    while t < b:
        i = k % 8
        if i < n and i < 6: CUPS.append((t, FIG[i], .55 * v * (1.1 if i == 0 else .85), ring * (.25 + .15 * n)))
        t += step; k += 1
CUPS = []
CH = dict(D=(50, 57, 62, 66), G=(43, 55, 59, 62), A=(45, 57, 61, 64), Bm=(47, 54, 62, 66), Em=(40, 55, 59, 64), F=(42, 57, 62, 66))
def chords(a, names, each, v=1., play=('cello', 'piano')):
    for k, n in enumerate(names):
        c = CH[n]; t = a + k * each
        if 'cello' in play: put('cello', t, c[0], 56 * v, each * 1.02)
        if 'strings' in play: [put('strings', t, x, 40 * v, each * 1.04) for x in c[1:]]
        if 'piano' in play: put('piano', t, c[0], 50 * v, each); [put('piano', t + .5 * each * j / 3 + .04 * j, x, 40 * v, each * .8) for j, x in enumerate(c[1:])]
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k); w = lambda i, l, x, n=0: T[i].start + T[i].w(l, x, n)
    sly(c('cold', 1) - .7, c('cold', 2) - .5, v=.8)
    sly(s('mat') + .1, c('mat', 1) + 1.2); sly(s('tape') + .1, e('tape', 0) + .25, 1); sly(s('new') + .1, e('new', 0) + .5, 2); sly(c('new', 1), T['new'].end - .8, 0, .7); sly(s('glue') + .1, c('glue', 1, 1) - .3, 3); 
    b = s('but'); K = w('but', 1, 'But'); chords(b + .2, ('D', 'G', 'A')[:3], max((K - b - .4) / 3, 1.), .9, ('piano', 'strings')); 
    for i in range(5): CUPS.append((b + .2 + (T['but'].e(0) - 1.3) * i / 4 + 1.0, FIG[i], .6, .35))
    Y = T['why']; y = [Y.start + Y.c(i) - .3 for i in range(6)]
    [put('cello', a, k, 58, l) for a, k, l in ((Y.start + .3, 38, 5.), (Y.start + 5.3, 41, 4.4), (y[2], 45, y[3] - y[2]), (y[3], 44, y[4] - y[3]), (y[4], 43, y[5] - y[4]), (y[5], 45, 4.4), (y[5] + 4.4, 38, max(Y.end - y[5] - 5.2, 1)))]
    for k in range(int(Y.dur / 2.9)): CUPS.append((Y.start + 1.4 + 2.9 * k, (74, 69, 65, 70, 67)[k % 5], .28, .5))
    X = T['six']; chords(X.start + .5, ('D', 'A'), (X.dur - .3) / 2, .8)
    [CUPS.append((X.start + X.c(1) + .1 + .28 * i + 1.1, FIG[i], .42, .22)) for i in range(6)]
    R = T['regret']; a = LAND[0]; drops(a + .9, R.end - .3, 1, .8, .62); put('cello', a, 50, 60, 4.4)
    a = LAND[1]; drops(a + .62, T['truth'].end, 2, .9); V = T['truth']; k = V.start + V.c(1); [put('pizz', k + .9 * i, (38, 38, 41, 38, 43, 38, 44)[i % 7], 50, .3) for i in range(int((V.w(1, 'caught') - V.c(1)) / .9))]
    F = T['fault']; chords(LAND[2], ('D', 'G', 'A'), (F.end - LAND[2]) / 3, 1.1, ('cello', 'piano', 'strings')); drops(LAND[2] + .62, F.end - .2, 3, .9)
    F = T['again']; chords(F.start, ('Bm', 'G'), F.dur / 2, .9, ('cello', 'piano', 'strings')); drops(LAND[3] + .62, F.end - .2, 4, .85)
    F = T['repair']; chords(F.start, ('Em', 'A', 'D'), F.dur / 3, 1., ('cello', 'piano', 'strings')); drops(LAND[4] + .62, F.end - .2, 5, .85)
    F = T['forgive']; q = F.c(1) - .3; chords(F.start + q, ('G', 'A', 'D'), (F.dur - q) / 3, 1., ('cello', 'piano', 'strings')); drops(F.start + .4, F.start + q - .4, 5, .6); drops(F.start + q + 2.6, F.end - .4, 5, .7)
    C = T['cannot']; p = C.start + C.c(2) - .4; chords(C.start + .5, ('Bm', 'G', 'Em', 'A'), (p - C.start - .5) / 4, .62, ('piano', 'cello')); put('cello', p, 47, 54, C.c(2, 2) - C.c(2)); put('cello', C.start + C.c(2, 2), 42, 50, 4.6)
    U = T['yours']; drops(U.start + .6, U.start + U.c(1) - .4, 5, .55); drops(U.start + U.e(1) + .4, U.start + U.c(2) - .3, 5, .4); put('cello', U.start + U.c(3), 45, 50, U.dur - U.c(3))
    Z = T['end']; a = Z.start + .3; chords(a, ('D', 'G'), (Z.start + CR - a) / 2 - .05, .9, ('piano', 'strings')); drops(a, Z.start + CR - .3, 5, .8); a = Z.start + Z.c(2, 1) + 1.6; m = (Z.end - 1.7 - a) / 3; chords(a, ('G', 'A', 'D'), m, .9, ('piano', 'strings', 'cello')); drops(a, Z.end - 3.6, 5, .75); CUPS.append((Z.end - 2.5, FIG[5], .95, 2.6))
CR = T['end'].c(1) - 3.6 if T['end'].c(1) > 7 else T['end'].e(0) + 1.4                                                      # something falls in the next room
def _land(i): S, a, d = [(T['regret'], T['regret'].c(0) - .55, 1.2), (T['truth'], T['truth'].e(2) + .10, 1.05), (T['fault'], T['fault'].c(0) - .1, 1.7), (T['again'], T['again'].c(0) - .1, 1.3), (T['repair'], T['repair'].c(0, 1) - .3, 1.5)][i]; return S.start + a + d
LAND = [_land(i) for i in range(5)]
PROG = dict(pizz=(45, -.1, -26), clar=(71, .35, -30), cello=(42, -.2, -27), piano=(0, .15, -29), strings=(49, 0, -33))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the kitchen
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def thud(R, f=110, d=.35): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - .5 * t)) * np.exp(-t * 26) + bp(rnd(R, d), 200, 1800) * np.exp(-t * 60) * .4
def cloth(R, d=1.6): t = tt(d); return bp(rnd(R, d), 700, 6000) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8 * (.7 + .3 * np.sin(2 * np.pi * 9 * t))
def rip(R, d=.45): t = tt(d); return bp(rnd(R, d), 1200, 9000) * (np.sin(2 * np.pi * (70 + 120 * t / d) * t) > -.2) * np.minimum(t / .02, 1) * (1 - t / d) ** .3
def squelch(R, d=.5): t = tt(d); f = 260 + 330 * np.sin(np.pi * t / d) + 60 * np.sin(2 * np.pi * 11 * t); return bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + rnd(R, d) * .35, 200, 2400) * np.sin(np.pi * t / d) ** 1.4
def rolling():
    """The plate on its edge: a low rumble that follows its speed, and the glaze singing a little."""
    R = np.random.default_rng(2); d = scenes.GONE; t = tt(d); u, P, far, _ = scenes._track(); v = np.interp(t, u, np.gradient(far, u)); v = v / v.max(); ph = np.interp(t, u, far) / 13
    r = bp(rnd(R, d), 90, 700) * v ** 1.2 * (.65 + .35 * np.sin(ph * 2)) + .35 * bp(rnd(R, d), 1500, 5200) * v ** 1.6 * (.5 + .5 * np.sin(ph + 1)); k = ss_(3.5, 6.2, t); w = np.sin((t - 3.4) * 5.2); return r + k * .5 * np.sin(2 * np.pi * 1180 * t) * np.abs(w) ** 6 * .25
def ss_(a, b, t): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def purr(R, d=3.): t = tt(d); return bp(rnd(R, d), 60, 420) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 25 * t))) * (.55 + .45 * np.sin(2 * np.pi * .55 * t)) * np.sin(np.pi * t / d) ** .5
def chirp(R, d=.11, f=3600): t = tt(d); return np.sin(2 * np.pi * (f * t + R.uniform(-5200, 5200) * t * t)) * np.sin(np.pi * t / d) ** 2
def noises():
    o = np.zeros((2, L + SR * 8)); far = np.zeros_like(o); R = np.random.default_rng(9)
    def add_(x, t, g, p=0., to=None): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); q = o if to is None else to; q[:, i:i + len(x)] += pan(x * g, p)[:, :q.shape[1] - i]
    C = T['cold']; add_(rolling(), 0, .10, -.05); add_(crash(4), scenes.CRASH, .85, .35); add_(crash(4), scenes.CRASH, .34, .3, far); k = C.start + C.c(1) - .3; add_(purr(R, 3.4), k + .4, .030, .2)
    I = T['title']; k = I.w(1, 'break') + .10; add_(china(640, 1.4), I.start + .35, .05); add_(shards([(0, 1.2, 1.7), (.006, 1., .9)] + knocks('spring', 240, 4., .62), 5., 6), I.start + k, .30); 
    M = T['mat']; add_(cloth(R, 1.8), M.start + .5, .06, .3); m = M.start + M.c(1) - .9 + .78; add_(thud(R, 130), m, .16, .15); [add_(china(2300, .06, .3, i), m + .02 + .05 * i, .035 / (i + 1), .1) for i in range(4)]; add_(cloth(R, .7), M.start + M.e(1) + .3, .02, .2)
    S = T['tape']; b = S.e(0) + .30; [add_(rip(R), S.start + .05 + .32 * i, .05, -.2 + .2 * i) for i in range(2)]; add_(china(420, .12, .5), S.start + .75, .05); add_(rip(R, .3), S.start + b, .06); add_(shards([x for x in knocks('tape', 240, 2.5)], 3.4, 7), S.start + b, .27)
    W = T['new']; add_(cloth(R, 1.3), W.start + .35, .045, -.5); add_(china(260, .05, .4, 2, .5), W.start + 1.55, .09, -.4); add_(china(270, .05, .4, 3, .5), W.start + 1.72, .04, -.4)
    U = T['glue']; [add_(squelch(R, d), U.start + a, .05, p) for a, d, p in ((.4, .6, -.4), (1.5, .4, -.3), (2.9, .7, -.1), (4.6, .35, .2), (6.2, .6, .1), (8.4, .5, -.2))]
    B = T['but']; [add_(china(520 + 60 * i, .14 + .04 * i, .8, i), B.start + .2 + (B.e(0) - 1.3) * i / 4 + 1., .06, (.4, .2, -.1, .3, -.4)[i]) for i in range(5)]; k = B.w(1, 'But') + .06; h = B.e(0) + 1.05; [add_(china(2100, .05, .2, i), B.start + h + .13 * i, .025) for i in range(max(int((k - h) / .13), 1))]; add_(shards([(0, 1.3, 1.8), (.005, 1., .9)] + knocks('spring', 240, 3.6, .8), 4.6, 8), B.start + k, .34)
    X = T['six']; [add_(china(560 + 50 * i, .10, .5, i), X.start + X.c(1) + .1 + .28 * i + 1.1, .035, -.3 + .12 * i) for i in range(6)]
    for i, (a, f, g) in enumerate(zip(LAND, (520, 600, 330, 450, 560), (.07, .07, .12, .08, .08))): add_(china(f, (.12, .18, .32, .5, .75)[i], 1.8, i), a, g); add_(thud(R, 150), a, g * .5)
    V = T['truth']; w = V.start + V.w(1, 'caught') + .35; f = w + 1.15; hit = f + 1.25; add_(cloth(R, 1.0), w - .7, .035, .1); add_(china(700, .5, .6), w, .05, .2); add_(bp(rnd(R, .45), 300, 2500) * np.sin(np.pi * tt(.45) / .45), w + .05, .03, .3)
    E = [(0, 1.4, 1.6), (.01, 1., 1.)] + [(a * .5, g, z) for a, g, z in knocks('floor', 1250, 9., 1 / 14.)][:70]; x = shards(E, 9., 9, .42, .55); add_(x, hit, .42); y = crash(4, 1.6); add_(y, hit, .26, 0, far); t = tt(1.25); add_(bp(rnd(R, 1.25), 60, 500) * (t / 1.25) ** 3, f, .06)
    F = T['fault']; add_(purr(R, 3.4), F.start + F.w(1, 'cat') + .2, .028, .2); G = T['forgive']; a = G.c(1) - .3; b = G.c(1, 1) - .35; add_(china(480, .8, 1.4), G.start + a + .55, .04); [add_(china(480, .9, 1.6), G.start + a + x_, .06) for x_ in (2.6, 3.1)]; add_(china(480, .75, 1.6), G.start + b + 1.45, .08); add_(china(980, .18, .8), G.start + b + 2.85, .06, .35)
    Z = T['end']; z = Z.start + CR; add_(crash(11, 2.4, 90), z, .30, .75, far); add_(thud(R, 75, .6), z - .02, .10, .7, far); [add_(china(1300, .3, 1.6), z + 1.0 + .10 * i - .004 * i * i, .05 * .86 ** i, .7, far) for i in range(14)]; add_(purr(R, 4.), Z.start + Z.c(1) + 1.0, .026, .2)
    n = o.shape[1]; k = np.arange(n) / SR; hum = bp(R.normal(0, 1, n), 90, 260) + .6 * np.sin(2 * np.pi * 100 * k) * .4; e = np.interp(k, [0, 1, T['why'].start, T['why'].start + 2, T['six'].start, T['six'].start + 3, DUR], [.4, 1, 1, .6, .5, .35, .35]); o += np.stack([hum, hum]) / rms(hum) * db(-56) * e
    a = T['six'].start; [add_(chirp(R, R.uniform(.06, .14), R.uniform(3000, 5200)), t_ + .16 * j, g_, p_, far) for t_, g_, p_ in zip(np.sort(R.uniform(a + 1, DUR - 3, 46)), R.uniform(.004, .011, 46), R.uniform(-.9, .9, 46)) for j in range(int(R.integers(2, 6)))]
    tick = np.zeros((2, n)); [add_(china(3100 if i % 2 else 2700, .03, .08, i), T['why'].start + .5 + i, .012, -.5) for i in range(int(T['why'].dur))]
    for t_, k_, g, r in CUPS: add_(china(hz(k_), r, 2.6 if r > .4 else 1.3, k_), t_, .085 * g, .1)
    for t_, f, g in TAPS: add_(china(f, .05, .15, int(f)), t_, .026 * g, .35)
    return (o + room(o, .7, 250, 6500, 3) * .22 + flt(room(far, 1.6, 150, 3200, 5), 2800) * .9 + flt(far, 1700) * .5)[:, :L]
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / 1.4, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 70, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .35, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: m = sum(ex.map(layer, N.items()))
    m = m * .92 + room(m, 1.3, 200, 6000, 5) * .24; n = noises(); d = duck(v); x = m * d * db(4) + n * (.45 + .55 * d) + np.stack([v, v]) + hall * .05
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); master(x)

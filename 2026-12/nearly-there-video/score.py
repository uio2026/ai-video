"""The sound: a walking tune for concertina and plucked bass that always gets as far as its last chord, and then there is another hill.

The tune is in G. Every time it ought to come home, it stops, or goes somewhere else. It comes home once, in the second in which the counter
gets to zero for the third time. Steps are taken from the walker's own feet.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline, hour
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; M = TL['marks']; L = int(round(DUR * SR)); N = {}
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
# eight bars of six quavers: bass and chord, and the tune as (quaver, key, length). The eighth bar hangs on the dominant.
CH = dict(G=(43, 59, 62, 67), D=(38, 57, 62, 66), D7=(38, 57, 60, 66), C=(36, 55, 60, 64), Em=(40, 55, 59, 64), Am=(45, 57, 60, 64), B7=(47, 57, 63, 66), Eb=(39, 55, 58, 63), Bm=(47, 54, 59, 62))
TUNE = [('G', ((0, 74, 2), (2, 71, 1), (3, 67, 2), (5, 69, 1))), ('G', ((0, 71, 2), (2, 74, 1), (3, 79, 3))), ('C', ((0, 76, 2), (2, 79, 1), (3, 76, 2), (5, 74, 1))), ('D', ((0, 71, 1), (1, 69, 1), (2, 67, 1), (3, 69, 3))),
        ('G', ((0, 74, 2), (2, 71, 1), (3, 67, 2), (5, 69, 1))), ('Em', ((0, 71, 2), (2, 74, 1), (3, 79, 2), (5, 81, 1))), ('Am', ((0, 83, 1), (1, 81, 1), (2, 79, 1), (3, 76, 2), (5, 72, 1))), ('D7', ((0, 74, 2), (2, 72, 1), (3, 69, 2), (5, 66, 1)))]
def tune(a, b, q=.215, v=1., first=0, lead='box', full=True, up=0):
    """As many bars as fit between a and b; returns the time of the next bar and its number."""
    t, k = a, first
    while t + 6 * q <= b + .01:
        nm, m = TUNE[k % 8]; c = CH[nm]; put('bass', t, c[0], 70 * v, q * 2.4); put('bass', t + 3 * q, c[0] + 7 if c[0] < 43 else c[0] - 5, 58 * v, q * 2.2)
        if full: [put('guitar', t + j * q, x, (44 if j in (1, 4) else 36) * v, q * 1.3) for j in (1, 2, 4, 5) for x in c[1:]]
        if lead: [put(lead, t + j * q, x + up, 66 * v, l * q * .94) for j, x, l in m]
        t += 6 * q; k += 1
    return t, k
def hold(t, name, l, v=1., who='box'): [put(who, t, x, 46 * v, l) for x in CH[name][1:]]; put('bass', t, CH[name][0], 60 * v, l)
def fit(a, b, bars, **o): return tune(a, b, q=(b - a) / bars / 6, **o)
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k); w = lambda i, l, x, n=0: T[i].start + T[i].w(l, x, n); z = lambda i: T[i].end
    put('box', .5, 74, 50, .5); a = 1.1; stop = c('walk', 1) - .3; n = round((stop - a) / 1.30); fit(a, stop, n)                              # off we go, until nothing can go wrong
    a = c('walk', 3) - .2; [put('guitar', a + .43 * i, x, 40, .6) for i, x in enumerate((43, 50, 55, 59))]
    a = s('students') + .3; q = 1.55
    for i, nm in enumerate((('Em', 'C', 'G', 'D') * 9)[:int((z('students') - a - 1.5) / q)]): r = CH[nm]; put('bass', a + i * q, r[0], 46, q * .9); [put('guitar', a + i * q + .39 * (j + 1), r[1 + j % 3], 32, .5) for j in range(3)]
    d, n1, n2 = T['students'], int(scenes.GUESS), int(scenes.REAL); u0, u1 = s('students') + d.c(1) - .1, s('students') + d.c(1, 1) + .7; [put('glock', u0 + (u1 - u0) * i / scenes.GUESS, 79 + (0, 2, 4, 7, 9)[i % 5], 34, .3) for i in range(n1)]; u0, u1 = s('students') + d.c(2) + .1, s('students') + d.c(2, 1) + 1.; [put('glock', u0 + (u1 - u0) * i / scenes.REAL, 76 + (0, 2, 3, 7, 8)[(i * 3) % 5] - (i > scenes.WORST) * 5, 34, .3) for i in range(n2)]
    a = s('check') + .1; fit(a, z('check') - .3, round((z('check') - .4 - a) / 1.3), v=.9)
    a = s('book') + .4; B = [a, c('book', 1) - .2, c('book', 2) - .2, c('book', 3) - .3, c('book', 4) - .3, c('book', 5) - .3, c('book', 5, 1) - .2, c('book', 6) - .2]; [hold(x, nm, y - x - .1, .62, 'reed') for x, y, nm in zip(B, B[1:], ('Em', 'C', 'Am', 'B7', 'Em', 'Bm', 'C'))]; b = c('book', 6) + .15; [put('pizz', b + .24 * i, (40, 43, 47, 52, 55, 59, 64, 67)[i], 58, .4) for i in range(8)]; hold(b + 1.92, 'Em', 1.6, .9, 'strings')
    a = s('opera') + .4; X = [(a, 'G'), (c('opera', 0, 1) - .1, 'C'), (c('opera', 1) - .3, 'Eb'), (c('opera', 1) + 1.9, 'D')]; [hold(x, nm, 2.8, .9, 'strings') for x, nm in X]; [put('voices', c('opera', 1) - .3 + .7 * i, k, 54, .8) for i, k in enumerate((75, 79, 82, 78, 81))]; b = c('opera', 2) - .2; [put('pizz', b + .43 * i, (38, 45, 42, 45)[i % 4], 46, .3) for i in range(int((z('opera') - b - 2.2) / .43))]
    a = s('top') + .2; zero = M['three'] + 180; n = round((zero - a) / 1.26); fit(a, zero, n, v=1.05, first=(8 - n) % 8); [put('box', zero - 1.2, x, 60, 1.15) for x in (60, 66, 69)]     # the last bar before zero is the dominant; and then nothing
    a = M['one'] + .3; b = w('why', 0, 'rain') - .3; fit(a, b, round((b - a) / 1.3), v=.8); a = c('why', 1) - .2; b = w('why', 1, 'wardrobe') - .35; fit(a, b, max(round((b - a) / 1.3), 1), v=.7, first=2); a = c('why', 1, 1) + 1.6; b = c('why', 3) - .4; fit(a, b, round((b - a) / 1.36), v=.62, first=4, lead=None)
    a = c('why', 3); [hold(a + 2.6 * i, nm, 2.5, .6, 'reed') for i, nm in enumerate(('C', 'Am')) if a + 2.6 * i < c('why', 4) - 1]; a = c('why', 5) - .2; b = s('zero') + T['zero'].c(0) - .5; fit(a, b, round((b - a) / 1.3), v=.75, first=1)
    put('bass', c('zero', 1) - .4, 38, 44, 2.); put('box', c('zero', 1) + 2.0, 66, 34, 1.2)
    a = s('law') + .3; [put('pizz', a + .43 * i, (43, 50, 46, 50, 45, 50, 47, 50)[i % 8], 46, .3) for i in range(int((c('law', 1) - .5 - a) / .43))]; [put('clar', c('law', 1) + 1.8 + .22 * i, k, 44, .2) for i, k in enumerate((62, 61, 60, 59))]
    a = s('others') + .3; b = c('others', 3) - 1.1; Q = ('G', 'Em', 'C', 'D', 'G', 'Bm', 'Am'); [hold(a + (b - a) / 7 * i, nm, (b - a) / 7 * .98, .6, 'reed') for i, nm in enumerate(Q)]; [put('pizz', a + .43 * i, (55, 59, 62, 59)[i % 4], 34, .3) for i in range(int((b - a) / .43))]
    a = s('question') + .3; Q = [a, c('question', 0, 1) - .2, c('question', 1) - .3, c('question', 1) + 2.4, c('question', 2) - .2, c('question', 2, 1) - .2, c('question', 3) - .3, c('question', 3, 1) - .2, c('question', 4) - .2, z('question')]
    for x, y, nm in zip(Q, Q[1:], ('Em', 'B7', 'G', 'C', 'Am', 'D', 'Em', 'C', 'Am')): put('bass', x, CH[nm][0], 52, y - x); [put('guitar', x + .35 * j, CH[nm][1 + (j * 2) % 3], 38, .8) for j in range(1, int((y - x) / .35))]
    [put('glock', c('question', 1) + .1 + .16 * i, k, 44, .6) for i, k in enumerate((79, 83, 86))]
    a = s('turn') + T['turn'].e(0) + .4; b = s('last') + .4; H = ('G', 'Bm', 'C', 'G', 'Am', 'D', 'Em', 'D'); q = (b - a) / len(H); [hold(a + q * i, nm, q * 1.03, .95, 'strings') for i, nm in enumerate(H)]; [put('box', a + 6 * q / 6 * (j / 6 + i), x, 52, l * q / 6) for i, (_, m) in enumerate(TUNE) for j, x, l in m]                                    # the whole tune at half speed
    a = c('last', 0); b = c('last', 1) - .2; [put('pizz', a + .43 * i, (43, 50, 47, 50)[i % 4], 42, .3) for i in range(int((b - a) / .43))]
    # the last seventy seconds: bars counted backwards from the end, so that the last chord falls into the last second
    a = M['last']; home = M['last'] + 70; n = 8 * 6; q = (home - a - .4) / n; k = 0
    for part_, v, o in ((0, .72, {}), (8, .72, {}), (16, .60, dict(lead='clar', up=-12)), (24, .64, {}), (32, .55, dict(lead='clar', up=-12)), (40, .75, {})):
        t0 = a + .4 + part_ * q; tune(t0, t0 + 8 * q, q=q / 6, v=v, **o)
        if part_ >= 24: [hold(t0 + i * q, TUNE[i][0], q, .5, 'strings') for i in range(8)]
    [put(w_, home, x, v, 2.2) for w_, X_, v in (('box', (67, 71, 74, 79), 58), ('strings', (55, 59, 62, 67), 48), ('bass', (31, 43), 74), ('guitar', (55, 59, 62, 67, 71), 50), ('glock', (91,), 48)) for x in X_]
PROG = dict(box=(23, -.12, -26), guitar=(24, .28, -30), bass=(32, 0, -26), pizz=(45, .15, -28), reed=(20, .05, -31), strings=(48, 0, -31), clar=(71, .1, -27), glock=(9, .35, -32), voices=(52, 0, -29))
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- feet, a sheep, weather and furniture
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def baa(R, f=215., d=.95, open_=1.):
    """A saw tooth that trembles, through the mouth of a sheep."""
    t = tt(d); u = t / d; p = f * (1 + .10 * np.sin(np.pi * np.minimum(u * 2.2, 1)) - .16 * u) * (1 + .035 * np.sin(2 * np.pi * 8.5 * t)); ph = np.cumsum(p) / SR; x = 2 * (ph % 1) - 1 + .15 * R.normal(0, 1, len(t)); o = 1.0 * bp(x, 520 * open_, 820 * open_) + .8 * bp(x, 1150, 1500) + .35 * bp(x, 2300, 3000) + .1 * bp(x, 180, 400); return fade(o * (.62 + .38 * np.sin(2 * np.pi * 8.5 * t + 1)) * np.minimum(t / .05, 1) * np.minimum((d - t) / .22, 1), .01, .02)
def step(R, soft=1.): t = tt(.16); return bp(rnd(R, .16), 90, 900 * soft + 200) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * 72 * t) * np.exp(-t * 40)
def pull(R): t = tt(.11); return bp(rnd(R, .11), 1500, 6000) * np.sin(np.pi * t / .11) ** 2
def thump(R, f=58, d=.7): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - .2 * t)) * np.exp(-t * 7) + bp(rnd(R, d), 120, 1400) * np.exp(-t * 30) * .6
def ping(f=2093., d=2.2): t = tt(d); return sum(a * np.sin(2 * np.pi * f * q * t) * np.exp(-t * k) for q, a, k in ((1, 1, 2.6), (2.76, .5, 4.5), (5.4, .25, 9)))
def tick(R): t = tt(.05); return bp(rnd(R, .05), 1800, 7000) * np.exp(-t * 190)
def feet():
    """The moments at which a foot comes down, out of the pictures themselves."""
    out, old = [], None
    for i in range(int(DUR * 30)):
        t = i / 30; s = next((x for x in TL['S'] if x.start <= t < x.end), None); k = scenes.SCENES[s.id](s, t - s.start); w = k.get('walk'); n = None if not w or w[1] < .6 else int(np.floor(w[0] / np.pi + .5))
        if n is not None and old is not None and n == old + 1: out.append(t)
        old = n
    return out
def noises():
    o = np.zeros((2, L + SR * 8)); R = np.random.default_rng(12); n = o.shape[1]; k = np.arange(n) / SR
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, p)[:, :o.shape[1] - i]
    s = lambda i: T[i].start; c = lambda i, *q: T[i].start + T[i].c(*q); w = lambda i, l, x, m=0: T[i].start + T[i].w(l, x, m); e = lambda i, j: T[i].start + T[i].e(j); z = lambda i: T[i].end
    F = feet(); print(len(F), 'steps'); [add_(step(R, R.uniform(.7, 1.2)), t, R.uniform(.030, .045), .12 * (-1) ** i) for i, t in enumerate(F)]
    [add_(baa(R, f, d, q), t, g, p) for t, f, d, g, p, q in ((e('walk', 1) + 1.3, 215, 1.0, .085, .05, 1.), (e('check', 0) + .6, 225, .7, .040, -.5, 1.05), (e('top', 1) + .35, 205, .9, .060, .4, .95), (e('why', 4) + .25, 212, 1.0, .085, 0, 1.), (e('zero', 1) + .3, 230, .5, .05, .4, 1.1), (e('turn', 0) + 5.3, 200, .8, .035, -.4, .95), (c('tea', 1) - 2.2, 215, .9, .07, .4, 1.), (e('tea', 1) + .9, 208, .6, .07, .4, 1.), (e('tea', 2) + 2.0, 196, 1.1, .05, .3, .9))]
    S = T['students']; [add_(pull(R), S.start + a, .010, .3) for q0, q1, m in ((S.c(1) - .1, S.c(1, 1) + .7, scenes.GUESS), (S.c(2) + .1, S.c(2, 1) + 1., scenes.REAL)) for a in np.linspace(q0, q1, int(m))]
    a = c('book', 2) + .8; [add_(thump(R, 180, .2), a + .14 * i + .2, .022, -.6 + .13 * i) for i in range(10)]; a = c('book', 3) + .6; [add_(np.sin(2 * np.pi * 300 * tt(.4) * (1 - .7 * tt(.4))) * np.exp(-tt(.4) * 7), a + .35 * i, .03, (-.5, 0, .2, .6)[i]) for i in range(4)]
    a = c('opera', 1) - .6; [add_(thump(R, 70 + 6 * i, .5), a + 3.2 * ((i + .9) / 8), .05, -.4 + .1 * i) for i in range(8)]; add_(thump(R, 46, 1.4), c('opera', 2, 1) + .1, .06)
    for m, d in (('three', 180), ('one', 60)): add_(ping(), M[m] + d, .075, .5); [add_(tick(R), M[m] + d - i, .020 - .0014 * i, .5) for i in range(1, 11)]
    [add_(tick(R), M['last'] + 70 - i, .012 - .0008 * i, .5) for i in range(1, 11)]
    q0, q1 = w('why', 0, 'rain') - .1, c('why', 1) - .3; g = np.clip((k - q0) / .5, 0, 1) * np.clip((q1 - k) / .25, 0, 1); o += np.stack([bp(R.normal(0, 1, n), 900, 7000) for _ in range(2)]) * g * .012; [add_(np.sin(2 * np.pi * R.uniform(500, 1100) * tt(.06)) * np.exp(-tt(.06) * 60), t, .012, R.uniform(-.7, .7)) for t in R.uniform(q0 + .2, q1, 46)]; add_(thump(R, 40, 2.2), w('why', 0, 'rain') + .1, .06)
    a = w('why', 1, 'wardrobe') + .05; add_(thump(R, 52, .9), a, .16); add_(thump(R, 90, .3), a + .3, .05); [add_(tick(R), a + .12 + .07 * i, .03) for i in range(4)]
    X = T['why']; a1, a2 = X.start + X.c(4, 1) - .1, X.start + X.c(4, 1) + (X.c(4, 2) - X.c(4, 1)) * .52; b2 = X.start + X.c(4, 2) - .1; g = ((k > a1) & (k < a2)) * 1.; o += np.stack([bp(R.normal(0, 1, n), 900, 6000) for _ in range(2)]) * g * .008; t = tt(b2 - a2); pr = bp(np.sign(np.sin(2 * np.pi * 62 * t)) * (np.sin(2 * np.pi * 3.1 * t) > -.2) + .5 * R.normal(0, 1, len(t)), 300, 2600); add_(fade(pr, .02, .02), a2, .022)
    a = c('last', 3, 1) - .1; t = tt(DUR - a); boil = bp(R.normal(0, 1, len(t)), 700, 2600) * (.6 + .4 * np.sin(2 * np.pi * 7 * t) * np.sin(2 * np.pi * 1.3 * t)); add_(fade(boil * np.interp(t, [0, 2, 6, len(t) / SR], [0, 1, .5, .25]), .3, 1), a, .014, -.1)
    Q = e('tea', 1) + 3.3; [add_(ping(f, .5), x, .028, p) for x, f, p in ((Q + 1.2, 3100, -.3), (Q + 1.35, 3520, .2))]; t = tt(1.6); add_(bp(rnd(R, 1.6), 500, 2400) * (.5 + .5 * np.sin(2 * np.pi * 11 * t)) * np.sin(np.pi * t / 1.6), Q - .7, .022, -.2)
    u = np.array([0., s('students'), M['three'] + 180, M['three'] + 183, M['one'], s('turn'), s('turn') + T['turn'].e(0) + 2, s('last'), DUR]); wind = np.stack([bp(R.normal(0, 1, n), 160, 900) for _ in range(2)]); wind = wind / rms(wind) * (.55 + .45 * np.sin(2 * np.pi * k / 7.3 + np.array([[0.], [.9]])) * np.sin(2 * np.pi * k / 11.9)); o += wind * np.interp(k, u, [.5, .35, .5, 1.5, .8, .6, 1.3, .6, .3]) * db(-43)
    for t in np.sort(R.uniform(2, M['three'] + 170, 26)): f = R.uniform(3200, 4600); add_(np.concatenate([np.sin(2 * np.pi * np.cumsum(f * (1 + .12 * np.sin(2 * np.pi * 14 * tt(.09)))) / SR) * np.sin(np.pi * tt(.09) / .09) * (.7 + .3 * j) for j in range(3)]), t, .006, R.uniform(-.8, .8))                # a lark, somewhere
    return (o + room(o, .6, 250, 5000, 3) * .12)[:, :L]
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / 1.0, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 75, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); out = room(np.stack([v, v]), .25, 300, 5000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = noises(); m = sum(j)
    m = m * .95 + room(m, .9, 200, 5500, 5) * .18; d = duck(v, .75); x = m * d * db(1) + n * (.5 + .5 * d) + np.stack([v, v]) + out * .04
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(1))[:, said]), '| noises', q(n)); master(x)

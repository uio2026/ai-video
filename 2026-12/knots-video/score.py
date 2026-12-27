"""The sound: a small dry band (marimba, plucked strings, upright bass, brushes, a clarinet), the creak of the rope, footsteps, and the mix.

The tune goes over and under itself: the marimba has it, and the clarinet has the same tune upside down. In the granny's part both go the
same way and the band stumbles; with the reef knot they cross and fit.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(DUR * SR); Q = .52       # one beat
# (root, chord): one bar each, in G
WALK = [(43, (0, 4, 7, 9)), (40, (0, 3, 7, 10)), (45, (0, 3, 7, 10)), (38, (0, 4, 7, 10))]; SOFT = [(48, (0, 4, 7, 11)), (43, (0, 4, 7, 9)), (45, (0, 3, 7, 10)), (38, (0, 4, 7, 10))]; DARK = [(40, (0, 3, 7, 10)), (45, (0, 3, 7, 10)), (40, (0, 3, 7, 10)), (47, (0, 4, 7, 10))]
TUNE = [(0, .5, 0), (.5, .5, 2), (1, 1, 4), (2.5, .5, 2), (3, .5, 0), (3.5, .5, -3), (4, 1.5, 0), (6, .5, -1), (6.5, .5, 0), (7, 1, 2), (8, .5, 4), (8.5, .5, 5), (9, 1, 7), (10.5, .5, 5), (11, .5, 4), (11.5, .5, 2), (12, 2, 2), (14.5, .5, -1), (15, 1, 2)]
N = {}
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
def section(a, b, H, play, v=1., late=0.):
    n = int((b - a) / Q); n -= n % 4; R = np.random.default_rng(int(a * 10)); sw = lambda x: x + (.10 if abs(x % 1 - .5) < .01 else 0.)
    for i in range(n):
        t = a + i * Q + R.uniform(0, .008); r, c = H[(i // 4) % len(H)]; w = i % 4; C = sorted((r + x - 55) % 12 + 55 for x in c)
        if 'bass' in play and w in (0, 2): put('bass', t, r - 12 + (7 if w == 2 else 0) + (12 if r < 41 else 0), 78 * v, .8 * Q)
        if 'pizz' in play and w % 2: [put('pizz', t, x, 52 * v, .3) for x in C[1:]]
        if 'guitar' in play: put('guitar', t, C[w % len(C)], 50 * v, Q); put('guitar', t + .55 * Q, C[(w + 2) % len(C)] + 12 * (w == 3), 42 * v, Q)
        if 'brush' in play: put('kit', t, 42, 30 * v, .1); (w % 2 and put('kit', t, 40, 26 * v, .1))
        if 'pad' in play and w == 0: [put('pad', t, x, 46 * v, 4.02 * Q) for x in C[:3]]
    for k in range(n // 16 + 1):
        for o, l, x in TUNE:
            if o + 16 * k + l > n: continue
            t = a + (sw(o) + 16 * k) * Q
            if 'marimba' in play: put('marimba', t, 67 + x, 78 * v, l * Q)
            if 'clarinet' in play: put('clarinet', t + late, 71 - x + (0 if x not in (5, 2) else -0), 62 * v, l * Q * .9)
            if 'vibes' in play and o % 1 == 0: put('vibes', t, 79 + x, 48 * v, 2 * Q)
    return a + n * Q
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); w = lambda i, *k: T[i].start + T[i].w(*k)
    section(.4, c('cold', 1) - .5, WALK, ('pizz', 'bass'), .85); section(c('cold', 1) + 3.8, s('title') - .2, DARK, ('guitar',), .8); section(s('title') + .1, s('look') - .2, WALK, ('marimba', 'bass', 'pizz', 'brush'), 1.05)
    section(c('look', 1) - .3, c('look', 2) - .3, WALK, ('marimba', 'clarinet', 'bass', 'pizz'), .9); section(c('look', 2) - .2, s('fix') - .4, DARK, ('bass', 'clarinet'), .85)
    section(s('fix') + .1, s('two') - .3, WALK, ('marimba', 'bass', 'pizz', 'brush'), .95); section(s('two') + .2, w('two', 2, 'pull') - .4, SOFT, ('guitar', 'bass'), .9); section(c('two', 3) - .2, c('two', 4) - .4, SOFT, ('guitar', 'pad', 'vibes'), .9)
    section(c('two', 4) - .2, c('two', 5) - .4, WALK, ('marimba', 'clarinet', 'bass'), .85, late=.16); section(c('two', 5) - .2, s('walk') - .3, WALK, ('marimba', 'clarinet', 'bass', 'pizz'), .95)
    section(s('walk') + .1, c('walk', 1) - .4, WALK, ('bass', 'brush', 'pizz'), .95); section(c('walk', 1) - .2, c('walk', 1, 2) - .2, DARK, ('guitar', 'pad'), .8)
    section(s('grip') + .2, s('bowline') - .3, SOFT, ('guitar', 'bass', 'vibes'), .95); section(s('bowline') + .1, c('bowline', 1) - .4, WALK, ('marimba', 'bass', 'pizz', 'brush')); section(c('bowline', 1) - .1, c('bowline', 2) - .3, WALK, ('pizz', 'marimba', 'clarinet'), .85); section(c('bowline', 3) - .2, c('bowline', 4) - .4, WALK, ('bass', 'marimba', 'pizz', 'brush'), .95); section(c('bowline', 4) - .1, s('truck') - .3, SOFT, ('guitar', 'pad'), .8)
    section(s('truck') + .1, s('care') - .3, WALK, ('marimba', 'bass', 'pizz', 'brush', 'clarinet'), .95); [put('pad', s('care') + .3, x, 42, T['care'].dur - .8) for x in (40, 52, 59)]
    section(s('end') + .1, c('end', 2) - .5, WALK, ('marimba', 'clarinet', 'bass', 'pizz')); z = DUR - 4.6; section(c('end', 2) - .3, z, SOFT, ('guitar', 'pad', 'vibes'), .85); [put('pad', z, x, 44, 4) for x in (43, 55, 59, 62)]; [put('guitar', z + .12 * i, x, 52, 3) for i, x in enumerate((55, 59, 62, 67))]; put('marimba', z + .9, 79, 60, 1); put('bass', z, 31, 70, 3)
PROG = dict(bass=(32, 0, -24), pizz=(45, .35, -28), guitar=(24, -.25, -25), marimba=(12, .15, -23), clarinet=(71, -.35, -27), vibes=(11, .4, -28), pad=(48, 0, -31), kit=(128, .1, -33))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- rope, shoe, floor
def creak(R, d=.8, f=90.):
    """Rope under load: it sticks and slips, many small clicks that quicken."""
    n = int(d * SR); o = np.zeros(n + 2000); t = 0.
    while t < d - .02: i = int(t * SR); m = 700; o[i:i + m] += R.normal(0, 1, m) * np.exp(-np.arange(m) / 90) * R.uniform(.4, 1) * np.sin(np.pi * t / d) ** .5; t += R.uniform(.7, 1.3) / (f * (.6 + .8 * t / d))
    return bp(o[:n], 350, 3200) + bp(o[:n], 900, 1300) * .8
def slide(R, d=.6): t = tt(d); return bp(R.normal(0, 1, len(t)), 500, 5200) * np.sin(np.pi * t / d) ** 1.2 * (.7 + .3 * np.sin(2 * np.pi * 27 * t))
def step(R): t = tt(.35); return np.sin(2 * np.pi * 74 * t * (1 - .5 * t)) * np.exp(-t * 26) + bp(R.normal(0, 1, len(t)), 200, 1800) * np.exp(-t * 34) * .5
def tap(R, f=420): t = tt(.12); return np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + bp(R.normal(0, 1, len(t)), 900, 4000) * np.exp(-t * 110) * .3
def noises():
    o = np.zeros((2, L + SR * 6)); R = np.random.default_rng(4); s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); w = lambda i, *k: T[i].start + T[i].w(*k)
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, p)[:, :o.shape[1] - i]
    e = T['cold'].e(0); add_(slide(R, 1.6), .5, .07, -.2); add_(slide(R, 1.4), 1.9, .06, .2); add_(creak(R, 1.2), 3.0, .07); a, b = c('cold', 1) - .2, c('cold', 2) - .4; [add_(step(R), a + (b - a) * (k * 26 + 1) / 234, .26 if k < 7 else .2) for k in range(9)]; add_(slide(R, 1.3), a + (b - a) * .72, .09)
    add_(slide(R, .5), c('title', 0, 1), .06, .3); add_(tap(R), c('title', 0, 1) + 1., .07, .3)
    f = lambda i, k: T[i].start + k; [add_(creak(R, .9), q, .05) for q in (w('fix', 0, 'Change') + 1.6, w('fix', 1, 'start', 1) + 1.7, w('fix', 1, 'do') + 1.7)]; q = c('fix', 2) - .2; add_(slide(R, 1.4), q + .4, .05); add_(creak(R, 1.1), q + 2.3, .06)
    q = w('two', 2, 'pull'); add_(slide(R, 1.0), q, .08); add_(creak(R, 2.0, 70), q + .7, .12)
    W = T['walk']; b = W.c(1) - .2; [add_(step(R), W.start + b * (k * 26 + 1) / 104, .24) for k in range(4)]; add_(step(R), W.start + b + .3, .16); [add_(step(R), W.start + W.c(1, 2) + x, .24) for x in (.1, 1.0, 1.95)]; add_(slide(R, 1.7), W.start + W.c(1, 2) + .5, .10)
    G = T['grip']; [add_(creak(R, 1.1, 60 + 12 * i), G.start + x, .08) for i, x in enumerate((G.c(1, 1) - .5, G.w(1, 'two') - .2, G.c(1, 2) - .3))]
    B = T['bowline']; [add_(slide(R, .7), B.start + x, .05, p) for x, p in ((B.c(1) + .4, -.2), (B.c(1, 1) + .3, 0), (B.w(1, 'runs'), .2), (B.w(1, 'goes'), 0))]; add_(creak(R, 1.8), B.start + B.c(3) + .9, .11); add_(slide(R, .9), B.start + B.c(3, 1) + 1.2, .07)
    K = T['truck']; add_(slide(R, 1.6), K.start + K.w(1, 'round'), .06, .3); add_(slide(R, .8), K.start + K.c(1, 1), .06); [add_(creak(R, .8, 100), K.start + K.c(2) + 1.2 + 2.42 * i, .08) for i in range(4)]
    C = T['care']; add_(creak(R, 1.4, 60), C.start + C.w(0, 'roll') - .3, .10); add_(slide(R, 1.2), C.start + C.w(0, 'roll') + 1.6, .10)
    E = T['end']; add_(slide(R, 1.3), E.start + E.c(0, 1), .05); add_(creak(R, 1.1), E.start + E.c(0, 1) + 1.4, .06); add_(tap(R, 300), E.start + E.c(1) - .1, .08)
    return (o + room(o, .5, 250, 6000, 3) * .18)[:, :L]
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / 1.2, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 70, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .35, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: m = sum(ex.map(layer, N.items()))
    m = m * .92 + room(m, 1.1, 200, 6000, 5) * .20; n = noises(); d = duck(v); x = m * d * db(-1.5) + n * (.5 + .5 * d) + np.stack([v, v]) * 1. + hall * .05
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(-1.5))[:, said]), '| noises', q(n)); master(x)

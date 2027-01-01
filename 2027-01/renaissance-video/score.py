"""The sound: dances on the old grounds of the Renaissance, a few things that break, and a hen.

The chords are real: romanesca, passamezzo antico and moderno, folia, the patterns on which lute players of the sixteenth century improvised.
The tune over them was written for this film. It is played on the lute first, and each chapter gives it to somebody else. One chapter has no
tune and no joke. At the last painting everybody plays together for the first time.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
from scenes import all_beats
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
def note(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(np.clip(v, 1, 120)), float(l)))
# the grounds in G: (bass, three voices) for each bar
Gm, F_, D_, Bb, C_, G_, Cm, Eb = (43, 58, 62, 67), (41, 57, 60, 65), (38, 57, 62, 66), (46, 58, 62, 65), (48, 60, 64, 67), (43, 59, 62, 67), (48, 60, 63, 67), (39, 58, 63, 67)
GROUND = dict(romanesca=(Bb, F_, Gm, D_, Bb, F_, Gm, D_, Gm), antico=(Gm, F_, Gm, D_, Bb, F_, Gm, D_), moderno=(G_, C_, G_, D_, G_, C_, D_, G_), folia=(Gm, D_, Gm, F_, Bb, F_, Gm, D_), still=(Gm, Eb, Bb, F_, Cm, Gm, D_, Gm))
# the tune in steps over the chord: (which voice, how many steps of the scale above it, beats). It fits any of the grounds
TUNE = (((2, 0, 1.5), (2, 1, .5), (3, 0, 1)), ((3, 0, 1.5), (2, 1, .5), (2, 0, 1)), ((2, 0, .5), (2, 1, .5), (3, 0, .5), (3, 1, .5), (3, 0, 1)), ((2, 0, 2), (1, 0, 1)), ((3, 0, 1.5), (3, 1, .5), (3, 0, 1)), ((3, 0, .5), (2, 1, .5), (2, 0, .5), (2, -1, .5), (1, 0, 1)), ((2, 0, 1), (3, 0, .5), (2, 1, .5), (2, 0, 1)), ((2, 0, 3),))
def step(k, n, major):
    """n steps up or down the scale from the key k."""
    S = (0, 2, 4, 5, 7, 9, 11) if major else (0, 2, 3, 5, 7, 8, 10); d = 1 if n > 0 else -1
    while n:
        k += d
        if (k - 7) % 12 in S: n -= d
    return k
def go(a, b, beat, ground, how, acc, bass=None, tune=None, pad=None, v=1., up=0, tv=58, rest=0, drum=0.):
    """Music from a to b, three beats in a bar. how: pluck, run, dance, long, slow."""
    G = GROUND[ground]; bar = 3 * beat; n = max(int(round((b - a) / bar)), 1); bar = (b - a) / n; beat = bar / 3; major = ground == 'moderno'; R = np.random.default_rng(int(a * 10))
    for i in range(n):
        x = a + i * bar; c = G[i % len(G)] if i < n - 1 else G[0 if ground != 'romanesca' else -1]; q = lambda l, t, k, vv, d: t < b - .05 and note(l, t + R.uniform(0, .008), k, vv * v * R.uniform(.93, 1.05), min(d, b - t + .5)); last = i == n - 1
        if bass: q(bass, x, c[0], 60, bar * .9); how == 'dance' and not last and q(bass, x + 2 * beat, c[0] + (7 if c[0] < 44 else -5), 46, beat * .8)
        if acc and last: [q(acc, x + .035 * j, k, 50, bar * 1.6) for j, k in enumerate((c[0] + 12, *c[1:]))]
        elif acc:
            if how == 'pluck': [q(acc, x + o * beat, k, w, beat * 1.6) for o, k, w in ((0, c[1], 52), (.5, c[2], 38), (1, c[3], 44), (1.5, c[2], 36), (2, c[1] + 12, 44), (2.5, c[3], 36))]
            if how == 'run': [q(acc, x + j * beat / 4, step(c[1 + (0, 1, 2, 1)[j // 3 % 4]], (0, 1, 2)[j % 3], major), 50 if j % 4 == 0 else 36, beat * .5) for j in range(12)]
            if how == 'dance': [q(acc, x + o * beat + .012 * j, k, w, beat * .45) for o, w in ((0, 50), (1, 40), (1.5, 34), (2, 44)) for j, k in enumerate(c[1:])]
            if how == 'long': [q(acc, x + .03 * j, k, 42, bar * 1.05) for j, k in enumerate(c[1:])]
            if how == 'slow': [q(acc, x + j * beat, k, 46 - 3 * j, bar) for j, k in enumerate(c[1:])]
        if pad: [q(pad, x, k, 40, bar * 1.04) for k in c[1:]]
        if drum: [note_drum(x + o * beat, g * drum) for o, g in ((0, 1.), (1, .45), (1.5, .35), (2, .6))]
        if tune and not (rest and (i // len(TUNE)) % (rest + 1)):
            y = x
            for vo, st, d in TUNE[i % 8] if not last else ((2, 0, 3),): q(tune, y, step(c[vo] + up, st, major), tv, d * beat * .94); y += d * beat
DRUMS = []
def note_drum(t, g): DRUMS.append((t, g))
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end; w = lambda i, l, q, n=0: T[i].start + T[i].w(l, q, n)
    go(c('egg', 1) - .2, c('egg', 3) - .3, .50, 'antico', 'pluck', 'lute', None, v=.74); go(c('egg', 3) + .1, c('egg', 4) + .2, .46, 'folia', 'slow', 'lute', 'viol', v=.66); go(c('egg', 5) - .2, c('egg', 6) + .1, .42, 'moderno', 'pluck', 'lute', 'viol', v=.74); note('lute', c('egg', 6, 1) + 1.0, 55, 50, 2); note('lute', c('egg', 6, 1) + 1.0, 62, 46, 2)
    go(s('title') + .1, z('title') + .2, .30, 'moderno', 'dance', 'lute', 'cello', 'recorder', 'harpsi', v=1.12, up=12, tv=72, drum=1.)
    go(s('box') + .5, z('box') - .2, .44, 'moderno', 'pluck', 'lute', 'viol', v=.72)
    go(s('florence') + .2, c('florence', 2) - .3, .34, 'moderno', 'dance', 'lute', 'cello', 'recorder', v=.76, up=12, tv=46, rest=1, drum=.4); go(c('florence', 2) - .1, c('florence', 3) - .3, .72, 'still', 'long', 'viols', 'cello', v=.66); go(c('florence', 3) - .1, c('florence', 5) - .2, .42, 'antico', 'pluck', 'lute', 'cello', v=.72); go(c('florence', 5) - .1, z('florence') - .2, .40, 'romanesca', 'dance', 'harpsi', 'cello', 'recorder', 'viols', v=.78, up=12, tv=48)
    go(s('ovo') + .2, c('ovo', 2) - .2, .60, 'antico', 'slow', 'harp', 'cello', v=.72); go(c('ovo', 2) - .1, c('ovo', 4) - .2, .52, 'folia', 'pluck', 'harp', 'viol', 'oboe', v=.70, tv=44, rest=1); go(c('ovo', 4) - .1, c('ovo', 7) - .2, .40, 'antico', 'run', 'lute', 'cello', v=.66); go(c('ovo', 7) - .1, z('ovo') - .2, .36, 'moderno', 'dance', 'harpsi', 'bassoon', v=.78)
    go(s('yolk') + .2, c('yolk', 3) - .2, .44, 'moderno', 'pluck', 'lute', 'viol', 'recorder', v=.72, up=12, tv=42, rest=1); go(c('yolk', 3) - .1, c('yolk', 5) - .3, .42, 'romanesca', 'run', 'harpsi', 'cello', v=.62)
    t = c('yolk', 5) + .9; go(t, z('yolk') - .2, .90, 'still', 'long', 'choir', 'cello', None, 'viols', v=.78)
    go(s('hang') + .2, c('hang', 2) - .2, .56, 'romanesca', 'slow', 'harp', 'viol', v=.72); go(c('hang', 2) - .1, c('hang', 3) - .3, .50, 'romanesca', 'run', 'harp', 'cello', 'recorder', v=.76, up=12, tv=44); go(c('hang', 3) - .1, c('hang', 5) - .2, .48, 'antico', 'pluck', 'lute', 'viol', v=.68); go(c('hang', 5) - .1, c('hang', 7) - .2, .38, 'folia', 'dance', 'harpsi', 'cello', 'oboe', v=.74, tv=46, rest=1, drum=.35); go(c('hang', 7) - .1, z('hang') - .2, .46, 'moderno', 'pluck', 'lute', 'bassoon', v=.72)
    go(s('oil') + .2, c('oil', 2) - .2, .56, 'antico', 'slow', 'harp', 'cello', 'clarinet', v=.72, tv=42); go(c('oil', 2) - .1, c('oil', 4) - .5, .50, 'romanesca', 'pluck', 'harp', 'viol', 'clarinet', v=.74, tv=46); go(c('oil', 4) - .1, z('oil') - .2, .36, 'moderno', 'dance', 'lute', 'cello', 'recorder', v=.76, up=12, tv=46, rest=1, drum=.35)
    go(s('white') + .2, c('white', 1) + 3.2, .60, 'romanesca', 'long', 'choir', 'cello', v=.66); go(w('white', 1, 'Mainz') - .1, c('white', 5) - .2, .34, 'antico', 'run', 'harpsi', 'cello', 'oboe', v=.72, tv=46, rest=1, drum=.3); go(c('white', 5) - .1, z('white') - .2, .46, 'moderno', 'pluck', 'lute', 'viol', 'clarinet', v=.72, tv=44)
    go(s('leda') + .2, c('leda', 3) - .2, .58, 'romanesca', 'run', 'harp', 'viol', 'flute', v=.68, up=12, tv=42, rest=1); go(c('leda', 3) - .1, c('leda', 5) - .2, .42, 'folia', 'pluck', 'lute', 'bassoon', v=.72); go(c('leda', 5), c('leda', 6) - .2, .86, 'still', 'long', 'viols', 'cello', v=.62); go(c('leda', 6) - .1, z('leda') - .1, .62, 'folia', 'slow', 'viols', 'cello', 'oboe', 'choir', v=.84, tv=50)
    go(s('columbus') + .2, c('columbus', 1) + .5, .42, 'moderno', 'pluck', 'lute', 'viol', v=.72); go(c('columbus', 2) - .1, c('columbus', 3) - .4, .40, 'antico', 'dance', 'lute', 'bassoon', v=.68); [note('cello', c('columbus', 4) - .3 + 4.6 * i, k, 34, 5.2) for i, k in enumerate((43, 43, 41, 39, 38, 43)) if c('columbus', 4) - .3 + 4.6 * i < z('columbus') - 3]; t = e('columbus', 6) - 2.; note('choir', t, 55, 34, 4.5); note('choir', t, 62, 34, 4.5)
    go(s('rome') + .2, c('rome', 2) - .2, .36, 'romanesca', 'dance', 'harpsi', 'cello', 'trumpet', 'viols', v=.80, tv=42, rest=1, drum=.5); go(c('rome', 2) - .1, c('rome', 3) - .3, .58, 'romanesca', 'long', 'choir', 'cello', v=.74); go(c('rome', 3) - .1, z('rome') - .2, .42, 'moderno', 'pluck', 'lute', 'cello', 'recorder', v=.74, up=12, tv=44)
    go(s('luther') + .2, c('luther', 1) - .2, .40, 'moderno', 'dance', 'harpsi', 'bassoon', v=.70); go(c('luther', 1) - .1, c('luther', 3) - .2, .36, 'antico', 'run', 'harpsi', 'cello', None, 'viols', v=.74, drum=.5); go(c('luther', 3) - .1, c('luther', 6) - .3, .44, 'folia', 'pluck', 'lute', 'bassoon', 'clarinet', v=.72, tv=44, rest=1); go(c('luther', 6), z('luther') - .1, .70, 'folia', 'long', 'organ', 'cello', v=.62)
    go(s('open') + .2, c('open', 2) - .2, .44, 'antico', 'run', 'lute', 'cello', v=.68); go(c('open', 2) - .1, c('open', 3) + .2, .50, 'romanesca', 'slow', 'harp', 'viol', v=.70); go(c('open', 4) - .1, z('open') - .2, .48, 'romanesca', 'pluck', 'lute', 'cello', 'oboe', 'viols', v=.76, tv=46)
    go(s('kepler') + .2, c('kepler', 3) - .2, .46, 'folia', 'run', 'harp', 'cello', 'flute', v=.68, up=12, tv=42, rest=1); go(c('kepler', 3), c('kepler', 4, 2) - .1, .42, 'folia', 'dance', 'lute', 'bassoon', v=.70); go(c('kepler', 4, 2), z('kepler') - .1, .50, 'moderno', 'run', 'harp', 'cello', 'flute', 'viols', v=.86, up=12, tv=50)
    go(c('left', 1) - .1, c('left', 3) - .2, .78, 'still', 'slow', 'lute', 'cello', v=.66); go(c('left', 3) - .1, c('left', 5) - .4, .46, 'romanesca', 'pluck', 'lute', 'viol', 'recorder', v=.72, up=12, tv=44); go(c('left', 5, 1) - .2, c('left', 7) - .2, .66, 'romanesca', 'slow', 'lute', 'cello', 'oboe', v=.76, tv=46); go(c('left', 7) - .1, c('left', 9) - .2, .64, 'romanesca', 'long', 'viols', 'cello', 'clarinet', 'choir', v=.82, tv=50); go(c('left', 9) - .1, z('left') + .4, .60, 'romanesca', 'slow', 'harp', 'cello', 'recorder', 'viols', v=.92, up=12, tv=54)
    go(e('end', 0) + 1.3, c('end', 1) + .1, .30, 'moderno', 'dance', 'lute', 'cello', None, v=.7); go(c('end', 1) + .1, DUR - 1.2, .30, 'moderno', 'dance', 'lute', 'cello', 'recorder', 'harpsi', v=.92, up=12, tv=60, drum=.8)
PROG = dict(lute=(24, -.12, -26), harp=(46, -.30, -27), harpsi=(6, .25, -29), cello=(42, .10, -27), viol=(43, .15, -28), viols=(48, 0., -30), recorder=(74, .22, -27), flute=(73, .25, -28), oboe=(68, -.22, -28), clarinet=(71, -.2, -27), bassoon=(70, .2, -26), trumpet=(59, .3, -30), choir=(52, 0., -30), organ=(19, 0., -31))
def even(x, dbfs): e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- what one hears of the world
R = np.random.default_rng(41); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def ping(f, d, k, g=1.): t = tt(d); return g * np.sin(2 * np.pi * f * t + R.uniform(0, 6)) * np.exp(-t * k)
def tap(f=1900, g=1.): return add(ping(f, .05, 110, .6), ping(f * 1.62, .04, 150, .4), bp(rnd(.03), 1500, 9000) * np.exp(-tt(.03) * 190) * .5) * g          # shell on marble
def crack():
    """Eggshell that gives way: many small breaks, close together."""
    o = np.zeros(int(.42 * SR))
    for i in range(26): t0 = abs(R.normal(0, .055)) + .004; x = bp(rnd(.012), 1800, 12000) * np.exp(-tt(.012) * 420) * R.uniform(.2, 1.); i0 = int(t0 * SR); o[i0:i0 + len(x)] += x
    x = add(ping(240, .09, 48, .9), tap(1500, .7)); o[:len(x)] += x; return o
def roll(d): n = int(d * SR); t = np.arange(n) / SR; x = bp(R.normal(0, 1, n), 250, 1700); return x * (.5 + .5 * np.sin(2 * np.pi * 4.2 * t) ** 2) * np.sin(np.pi * t / d) ** .6
def hen(f0=430, seed=1, long=False):
    """A hen that has something to say: short notes, and sometimes a long one that goes up."""
    Q = np.random.default_rng(seed); o = []
    for d in ([.09, .08, .10, .09, .44] if long else [.10, .09, .15]):
        t = tt(d); f = f0 * Q.uniform(.92, 1.08) * (1 + (.55 if d > .3 else .12) * np.sin(np.pi * np.minimum(t / d * (1.15 if d > .3 else 1.), 1)) ** 1.3); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(ph * h) * g for h, g in ((1, .6), (2, 1.), (3, .8), (4, .5), (5, .35), (6, .2))) + .12 * bp(Q.normal(0, 1, len(t)), 800, 5000); o += [x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5, np.zeros(int(Q.uniform(.05, .16) * SR))]
    return bp(np.concatenate(o), 300, 5200)
def tabor(g=1.): t = tt(.30); return g * (np.sin(2 * np.pi * (92 * t + 22 * (1 - np.exp(-t * 26)) / 26 * 2)) * np.exp(-t * 15) + .22 * bp(rnd(.30), 500, 5000) * np.exp(-t * 34))
def quill(d): n = int(d * SR); t = np.arange(n) / SR; return bp(R.normal(0, 1, n), 2400, 9500) * np.clip(np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * .9 * t + 1), 0, 1) ** .7
def heart():
    """Two soft beats."""
    o = np.zeros(int(.5 * SR))
    for f, t0, g in ((58, 0., 1.), (72, .17, .7)): x = ping(f, .16, 30, g); i = int(t0 * SR); o[i:i + len(x)] += x
    return o
def press_(): x = np.zeros(int(1.1 * SR)); y = warp(saw(118, .5, 900), .05, 6.) * np.hanning(int(.5 * SR)) * .25; x[:len(y)] += y; k = int(.55 * SR); z = add(ping(74, .25, 18, 1.), bp(rnd(.12), 150, 1500) * np.exp(-tt(.12) * 40) * .6); x[k:k + len(z)] += z; return x
def sizzle(d): n = int(d * SR); x = bp(R.normal(0, 1, n), 2500, 11000) * .25; [x.__setitem__(slice(i, i + 240), x[i:i + 240] + bp(R.normal(0, 1, 240), 1500, 9000) * np.exp(-np.arange(240) / 45) * R.uniform(.3, 1.4)) for i in R.integers(0, n - 300, int(d * 34))]; return fade(x, 1.2, 1.5)
def world():
    n = L + 3 * SR; o = np.zeros((2, n)); c = lambda i, l, k=0: T[i].start + T[i].c(l, k); w = lambda i, l, q, m=0: T[i].start + T[i].w(l, q, m); e = lambda i, l: T[i].start + T[i].e(l)
    def put(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x); y = pan(x / max(np.abs(x).max(), 1e-9) * g * 1.9, p); y = y[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    put(tap(1700), .55, .05); put(roll(.5), .6, .02); a = c('egg', 4) - .28; put(tap(), a + .95, .05); put(roll(1.0), a + 1.1, .05); put(tap(1500), a + 2.1, .08); put(tap(1700), a + 2.24, .03); put(crack(), c('egg', 4, 1) - .30, .17)
    put(hen(430, 3), T['title'].end - .9, .035, .5)
    for l in ((1, 1),): put(tap(900), c('box', *l) - .1, .06, -.3)
    put(quill(3.6), c('hang', 3, 1), .018, .3); put(quill(2.6), c('oil', 3) + .3, .020, -.2); put(quill(3.), c('ovo', 3), .014, .2)
    for i in range(4): put(press_(), c('white', 1, 1) + .9 + 1.45 * i, .055, .25)
    for i in range(3): put(press_(), c('luther', 2) - .1 + 1.25 * i, .05, -.25)
    put(hen(450, 5), e('oil', 7) + .12, .055, .45); put(crack(), T['leda'].start + .35, .07, .3); put(crack(), T['luther'].start + T['luther'].w(4, 'hatched'), .08, .2); put(tap(), c('columbus', 1, 1) - .1, .06)
    put(crack(), c('open', 2, 1) + 1.2, .08, .2); x = T['open']; t = x.start + x.c(3, 1) - .2
    while t < x.start + x.c(4) - .3: put(heart(), t, .14); t += .78
    for i, l in enumerate(((0, 1),)): put(tap(1000), T['left'].start + .4, .05, .4); put(roll(.5), T['left'].start + .45, .03, .4)
    a = c('left', 5, 1) - .3; z = e('left', 9) + .4; y = sizzle(z - a); put(y, a, .030, -.15)
    b = T['end'].start + T['end'].e(0); put(roll(1.2), b + .15, .018); put(tap(1900), b + .2, .03); put(hen(440, 8, True), DUR - 2.0, .075, .35)
    for t, g in DRUMS: put(tabor(), t, .036 * g, -.1)
    return (o + room(o, 1.1, 200, 6000, 3) * .25)[:, :L]
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / .4, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav', dtype='float32'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .5, 250, 6000, 11); m = np.zeros((2, L), 'f4')
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(layer, N.items()): m += x[:, :L]
    n = world(); m = (m + room(m, 1.7, 180, 6000, 5) * .30) * 1.2; d = duck(v, .52); x = m * d + n * 1.5 * (.6 + .4 * d) + np.stack([v, v]) + hall * .06; said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| world', q(n)); print({k: len(a) for k, a in N.items()}); master(x)

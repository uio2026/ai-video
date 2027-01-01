"""The sound: four instruments, one for each ring, and the visitors.

The cello plucks the first ring, the flute sings the second, the marimba is the dust of the third, and the harp is the middle. They come in one
after the other as the film goes inwards, and where a flower has no petals, the flute is silent. The music counts as the flowers do: most of it
has five beats in a bar, the lilies have three and the cabbages four. In the quiz one hears what is missing before it is said.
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
# chords in D: bass and three voices
D, Dj, G, Em, Bm, A, Fm, Gj, As, C9 = (38, 57, 62, 66), (38, 57, 61, 66), (43, 59, 62, 67), (40, 59, 64, 67), (47, 59, 62, 66), (45, 57, 61, 64), (42, 57, 61, 66), (43, 57, 59, 66), (45, 57, 62, 64), (48, 55, 62, 64)
BRIGHT, CALM, NIGHT, OLD = (D, Gj, Bm, As, Dj, Em, G, A), (Dj, Gj, Dj, Em, Bm, Gj, As, A), (Bm, Gj, Em, Bm, C9, G, Em, As), (Em, C9, G, D, Em, Bm, C9, As)
SCALE = (0, 2, 4, 6, 7, 9, 11)                                                          # with a raised fourth, which sounds like a greenhouse
def step(k, n):
    """n steps up or down the scale of D from the key k."""
    d = 1 if n > 0 else -1
    while n:
        k += d
        if (k - 2) % 12 in SCALE: n -= d
    return k
# the flute's tune for a bar of three, four and five beats: (voice of the chord, steps from it, beats)
TUNES = {5: (((3, 0, 1.5), (3, 1, .5), (3, 0, 1), (2, 0, 2)), ((2, 0, 1), (2, 1, 1), (3, 0, 1), (3, 2, 2)), ((3, 2, 1.5), (3, 1, .5), (3, 0, 1), (2, 1, 1), (2, 0, 1)), ((2, 1, 3), (0, 0, 2)), ((3, 0, .5), (3, 1, .5), (3, 2, 1), (3, 4, 2), (3, 2, 1)), ((3, 3, 1.5), (3, 2, .5), (3, 1, 1), (3, 0, 2)), ((2, 0, 1), (3, 0, 1), (3, 1, 1), (3, 0, 1), (2, 1, 1)), ((2, 0, 4), (0, 0, 1))),
         4: (((3, 0, 1), (3, 1, 1), (3, 2, 2)), ((3, 1, 1), (3, 0, 1), (2, 0, 2)), ((2, 0, 1), (3, 0, 1), (3, 2, 1), (3, 1, 1)), ((3, 0, 3), (0, 0, 1))),
         3: (((3, 0, 2), (3, 1, 1)), ((3, 2, 2), (3, 0, 1)), ((3, 1, 1), (3, 0, 1), (2, 1, 1)), ((2, 0, 3),))}
def go(a, b, beat, on, chords=BRIGHT, meter=5, v=1., tv=54, rest=1, pad=False, up=12):
    """Music from a to b. on: which rings play, as letters s p t c (sepals, petals, stamens, carpels); tv is how loud the flute is, rest how many of its phrases it leaves out."""
    bar = meter * beat; n = max(int(round((b - a) / bar)), 1); bar = (b - a) / n; beat = bar / meter; R = np.random.default_rng(int(a * 10)); U = TUNES[meter]; strong = {5: (0, 3), 4: (0, 2), 3: (0,)}[meter]
    for i in range(n):
        x = a + i * bar; last = i == n - 1; c = chords[i % len(chords)] if not last else chords[0]; q = lambda l, t, k, w, d: t < b - .03 and note(l, t + R.uniform(0, .008), k, w * v * R.uniform(.92, 1.06), d)
        if 's' in on: [q('sepals', x + o * beat, c[0] + (0 if j == 0 else 7 if c[0] < 45 else -5), 62 if j == 0 else 48, beat * .8) for j, o in enumerate(strong if not last else (0,))]
        if 'c' in on and last: [q('carpels', x + .05 * j, k, 50, bar) for j, k in enumerate((c[0] + 12, *c[1:], c[1] + 12))]
        elif 'c' in on: [q('carpels', x + j * beat / 2, (c[0] + 12, c[1], c[2], c[3], c[1] + 12, c[3], c[2], c[1], c[2], c[3])[j], 50 if j == 0 else 36, beat * 1.6) for j in range(2 * meter)]
        if 't' in on and not last: [q('stamens', x + j * beat / 2 + (beat / 4 if j % 3 == 2 else 0), c[1 + (j * 2 + i) % 3] + (12 if j % 4 == 1 else 0), 46 if j % 4 == 0 else 33, .12) for j in range(2 * meter) if R.random() < .82]
        if 'p' in on and not (rest and (i // len(U)) % (rest + 1)):
            y = x
            for vo, st, d in U[i % len(U)] if not last else ((2, 0, meter),):
                if vo: q('petals', y, step(c[vo] + up, st), tv, d * beat * .95)
                y += d * beat
        if pad: [q('strings', x, k, 38, bar * 1.05) for k in c[1:]]
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end; w = lambda i, l, q, n=0: T[i].start + T[i].w(l, q, n)
    go(c('daisy', 1) + .3, c('daisy', 4) - .3, .46, 'c', CALM, v=.74); go(s('title') + .1, z('title') + .2, .27, 'sptc', BRIGHT, v=1.16, tv=72, rest=0, pad=True)
    t = c('plan', 0); [note(l, w('plan', 0, q) - .05, k, 74, 1.4) for l, q, k in (('sepals', 'Sepals', 50), ('petals', 'Petals', 78), ('stamens', 'Stamens', 69), ('carpels', 'Carpels', 62))]; go(c('plan', 1), c('plan', 3) - .3, .36, 'sc', BRIGHT, v=.7)
    go(s('sepals') + .3, c('sepals', 2) - .2, .40, 's', BRIGHT, v=.96); go(c('sepals', 2) - .1, c('sepals', 5) - .2, .44, 's', CALM, v=.9); go(c('sepals', 5) - .1, c('sepals', 7) - .3, .32, 's', BRIGHT, v=.94); note('sepals', w('sepals', 6, 'now') + .35, 50, 80, 1.5); go(c('sepals', 7), c('sepals', 8) - .1, .66, 'sc', NIGHT, v=.74); go(c('sepals', 8), z('sepals') - .2, .52, 's', NIGHT, v=.84)
    go(s('petals') + .3, c('petals', 2) - .2, .40, 'sp', BRIGHT, v=.84, tv=54, rest=0); go(c('petals', 2) - .1, c('petals', 4) - .3, .46, 'sp', CALM, v=.74, tv=44); go(c('petals', 4) - .1, c('petals', 5) - .2, .28, 'sp', BRIGHT, v=.80, tv=52); go(c('petals', 5) - .1, c('petals', 7) - .3, .56, 'sp', NIGHT, v=.72, tv=42); go(c('petals', 7) - .1, c('petals', 9) - .4, .40, 's', NIGHT, v=.9)
    go(c('petals', 9) - .1, c('petals', 11) - .3, .36, 'sp', BRIGHT, v=.78, tv=46); go(c('petals', 11) - .1, c('petals', 14) - .2, .50, 'sp', CALM, v=.80, tv=48, pad=True); go(c('petals', 14) - .1, z('petals') - .2, .44, 's', OLD, 3, v=.80)
    go(s('stamens') + .3, c('stamens', 2) - .2, .40, 'st', CALM, v=.84); go(c('stamens', 2) - .1, c('stamens', 3) - .2, .30, 'st', BRIGHT, v=.92); go(c('stamens', 3) - .1, c('stamens', 5) - .2, .36, 'spt', BRIGHT, v=.80, tv=46); go(c('stamens', 5) - .1, z('stamens') - .2, .42, 'spt', CALM, v=.78, tv=46)
    go(s('carpels') + .3, c('carpels', 2) - .2, .48, 'stc', NIGHT, v=.74); go(c('carpels', 2) - .1, c('carpels', 4) - .2, .40, 'stc', CALM, v=.76); go(c('carpels', 4) - .1, z('carpels') - .2, .40, 'sptc', BRIGHT, v=.76, tv=48)
    go(s('origin') + .4, c('origin', 1) - .1, .80, 's', OLD, v=.8); go(c('origin', 1), c('origin', 3) - .2, .52, 'sc', OLD, v=.74); go(c('origin', 3) - .1, z('origin') - .2, .48, 'sptc', OLD, 3, v=.72, tv=46, pad=True)
    go(s('families') + .2, c('families', 1) - .15, .36, 'sptc', BRIGHT, 3, v=.84, tv=54, rest=0); go(c('families', 1) - .1, c('families', 2) - .15, .34, 'sptc', BRIGHT, 4, v=.84, tv=54, rest=0); go(c('families', 2) - .1, c('families', 4) - .2, .33, 'sptc', BRIGHT, 5, v=.84, tv=54, rest=0); go(c('families', 4) - .1, z('families') - .1, .28, 'sptc', BRIGHT, 5, v=.90, tv=56, rest=0, pad=True)
    go(s('used') + .3, c('used', 3) - .2, .38, 'sptc', BRIGHT, v=.74, tv=46); go(c('used', 3) - .1, c('used', 4) - .2, .46, 'sc', CALM, v=.70); go(c('used', 4), c('used', 6) - .2, .80, 'c', NIGHT, v=.62); go(c('used', 6) + .1, c('used', 8) - .3, .40, 'sptc', BRIGHT, v=.76, tv=50); go(c('used', 8) - .1, z('used') - .2, .62, 'sc', CALM, v=.70, pad=True)
    go(s('quiz') + .2, c('quiz', 1) - .2, .30, 's', BRIGHT, v=.9)
    for l, on, m in ((1, 'sptc', 5), (3, 'sptc', 5), (5, 'stc', 5), (7, 'sptc', 5), (9, 'sptc', 5)): go(e('quiz', l) + .15, c('quiz', l + 1) - .1, .36, on, BRIGHT, m, v=.94, tv=66, rest=0)
    t = c('quiz', 10) - .05; [note('carpels', t + .07 * i, k, 64, 2.) for i, k in enumerate((62, 66, 69, 74, 78))]
    go(s('back') + .3, c('back', 1) - .2, .50, 'sc', CALM, v=.72); go(c('back', 1) - .1, c('back', 2) - .2, .44, 'stc', CALM, v=.72); go(c('back', 2) - .1, z('back') + .1, .56, 'sptc', BRIGHT, v=.84, tv=54, rest=0, pad=True); go(c('end', 0) - .2, DUR - 1.1, .27, 'sptc', BRIGHT, v=.96, tv=62, rest=0, pad=True)
PROG = dict(sepals=(45, -.12, -25), petals=(73, .18, -27), stamens=(12, .32, -29), carpels=(46, -.30, -27), strings=(48, 0., -31))
def even(x, dbfs): e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the visitors
R = np.random.default_rng(41); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def ping(f, d, k, g=1.): t = tt(d); return g * np.sin(2 * np.pi * f * t + R.uniform(0, 6)) * np.exp(-t * k)
def wings(d, f, rough=.25, slide=.06, seed=1):
    """Something that beats its wings f times a second and doesn't fly straight."""
    Q = np.random.default_rng(seed); n = int(d * SR); w = np.interp(np.arange(n), np.linspace(0, n, max(int(d * 7), 4)), Q.normal(0, 1, max(int(d * 7), 4))); ph = 2 * np.pi * np.cumsum(f * (1 + slide * w)) / SR; x = sum(np.sin(h * ph + Q.uniform(0, 6)) / h ** .8 for h in range(1, 9)); return bp(x * (1 + rough * Q.normal(0, 1, n)), f * .8, min(f * 14, 6000)) * (.7 + .3 * np.sin(np.arange(n) / SR * 9 + w))
def go_by(x, close=.5): n = len(x); u = np.linspace(-1, 1, n); return x * np.exp(-(u * 2.1) ** 2)
def crickets(d):
    t = tt(d); o = np.zeros(len(t))
    for f, r, p in ((4300, 2.1, 0), (4650, 1.7, 1.3), (3950, 2.6, 2.2)): o += np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 31 * t) > .1) * (np.sin(2 * np.pi * r * t + p) > .35)
    return fade(flt(o, 2500, 'high'), .8, .8)
def wind(d): n = int(d * SR); t = np.arange(n) / SR; x = bp(R.normal(0, 1, n), 180, 900) + .5 * bp(R.normal(0, 1, n), 900, 3200); return fade(x * (.55 + .45 * np.sin(2 * np.pi * .23 * t + 1) * np.sin(2 * np.pi * .11 * t)), .6, .8)
def bat():
    """A call that we can hear, because it is five times too low, and its echo from the leaf."""
    t = tt(.035); f = np.linspace(11000, 5200, len(t)); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(len(t)); o = np.zeros(int(.30 * SR)); o[:len(x)] += x; i = int(.115 * SR); o[i:i + len(x)] += x * .62; return o
def crunch(): o = np.zeros(int(.3 * SR)); [o.__setitem__(slice(i, i + 500), o[i:i + 500] + bp(R.normal(0, 1, 500), 500, 7000) * np.exp(-np.arange(500) / 70) * R.uniform(.3, 1)) for i in (abs(R.normal(0, .05, 24)) * SR).astype(int)]; return o
def pluck_(): return add(bp(rnd(.03), 1200, 6000) * np.exp(-tt(.03) * 170), ping(1250, .05, 90, .25))
def birds(d, seed=3):
    Q = np.random.default_rng(seed); o = np.zeros(int(d * SR) + SR); t0 = .2
    while t0 < d - .5:
        f = Q.uniform(2600, 4400)
        for k in range(Q.integers(2, 6)):
            l = Q.uniform(.05, .12); t = tt(l); y = np.sin(2 * np.pi * np.cumsum(f * (1 + Q.uniform(-.25, .3) * np.sin(np.pi * t / l))) / SR) * np.hanning(len(t)) * Q.uniform(.3, 1); i = int(t0 * SR); o[i:i + len(y)] += y; t0 += l + Q.uniform(.02, .07)
        t0 += Q.uniform(.4, 1.6)
    return o[:int(d * SR)]
def world():
    n = L + 3 * SR; o = np.zeros((2, n)); c = lambda i, l, k=0: T[i].start + T[i].c(l, k); w = lambda i, l, q, m=0: T[i].start + T[i].w(l, q, m); e = lambda i, l: T[i].start + T[i].e(l)
    def put(x, t, g, p=0., p1=None):
        i = max(int(t * SR), 0); x = np.asarray(x); x = x / max(np.abs(x).max(), 1e-9) * g * 1.9; y = pan(x, p) if p1 is None else np.stack([x * np.cos((np.linspace(p, p1, len(x)) + 1) * np.pi / 4), x * np.sin((np.linspace(p, p1, len(x)) + 1) * np.pi / 4)]) * 1.3; y = y[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    put(fade(birds(c('daisy', 2)), .5, 2.), 0, .022, .3); put(go_by(wings(3.4, 215, seed=2)), .1, .030, -.9, .9)
    put(crickets(c('sepals', 8) - c('sepals', 7) + .6), c('sepals', 7) - .3, .016, -.2); a, z = c('petals', 2), c('petals', 3) + 1; put(go_by(wings(3.6, 225, seed=3)), a, .035, .8, -.7); put(wings(c('petals', 5) - c('petals', 4), 46, .35, .05, 4), c('petals', 4) - .2, .040, .1)
    put(crickets(c('petals', 7) - c('petals', 5)), c('petals', 5), .013, .3); put(fade(wings(3.5, 72, .3, .04, 5), .4, .6), c('petals', 5, 1), .030, -.1); [put(bat(), e('petals', 6) + .05 + .42 * i, .05, -.3 + .3 * i) for i in range(2)]
    for i in range(4): put(go_by(wings(2.4, 185 + 14 * i, .3, .09, 10 + i)), c('petals', 7, 1) + 1.1 * i, .034, (-.9, .8, -.3, .9)[i], (.8, -.6, .9, -.9)[i])
    put(go_by(wings(3., 240, seed=6)), c('petals', 10), .034, -.9, .1); put(fade(wings(2.6, 250, seed=7), .1, .5), c('petals', 10, 1), .022, .1); put(wind(c('petals', 15) - c('petals', 14) + 3), c('petals', 14) - .2, .034)
    put(fade(wings(1.5, 168, .15, .01, 8), .05, .2), w('stamens', 4, 'hums') + .1, .050, .1); put(go_by(wings(2.5, 220, seed=9)), c('stamens', 3), .030, .9, -.2)
    put(wind(c('origin', 1) - c('origin', 0) + .5), c('origin', 0) - .2, .028); put(crunch(), w('carpels', 5, 'Cut') + .1, .10, .1); put(go_by(wings(2.2, 220, seed=12)), w('used', 7, 'bee') - .1, .045, -1., 1.); put(wind(c('quiz', 7) - c('quiz', 5)), c('quiz', 5), .026); put(go_by(wings(2., 46, .35, .05, 14)), e('quiz', 7) + .2, .035, -.8, .8)
    t = c('back', 0, 1); [put(pluck_(), t + .62 * i, .05, .1) for i in range(5)]; put(fade(birds(DUR - c('back', 2, 2), 5), 1., 1.), c('back', 2, 2), .020, -.3); put(go_by(wings(2.6, 190, .3, .09, 15)), DUR - 2.9, .050, -1., .9)
    return (o + room(o, .9, 200, 6000, 3) * .18)[:, :L]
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

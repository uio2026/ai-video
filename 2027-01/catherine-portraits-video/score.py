"""The sound: one melody that grows older with her, and a walk through a quiet gallery.

The girl has it on a flute, the bride on a harpsichord, the Empress with trumpets; in the end one cello plays it alone. It stays away while the film
tells of the people who were sold. Between the pictures there are steps on parquet, and with each document a sheet of paper.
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
# her melody in G minor and in G major: (key, beats); eight bars of three beats, a minuet
MIN = ((74, 1), (67, .5), (69, .5), (70, .5), (72, .5), (74, 1), (67, 1), (67, 1), (75, 1), (72, .5), (74, .5), (75, .5), (77, .5), (79, 1), (67, 1), (67, 1), (72, 1), (74, .5), (72, .5), (70, .5), (69, .5), (70, 1), (72, .5), (70, .5), (69, .5), (67, .5), (66, 1), (67, .5), (69, .5), (70, .5), (66, .5), (67, 3))
TUNES = {'min': ((79, 1), (74, .5), (75, .5), (74, 1), (72, .5), (70, .5), (72, 2), (74, 1), (70, .5), (69, .5), (70, 1), (67, 3), (75, 1), (74, .5), (72, .5), (74, 1), (70, 1), (72, .5), (70, .5), (69, 1), (70, 1), (69, 1), (66, 1), (67, 3)),
         'maj': ((79, 1), (74, .5), (76, .5), (74, 1), (72, .5), (71, .5), (72, 2), (74, 1), (71, .5), (69, .5), (71, 1), (67, 3), (76, 1), (74, .5), (72, .5), (74, 1), (71, 1), (72, .5), (71, .5), (69, 1), (71, 1), (69, 1), (66, 1), (67, 3))}
CH = {'min': ((43, 58, 62, 67), (48, 60, 63, 67), (50, 57, 62, 65), (43, 58, 62, 67), (48, 60, 63, 67), (46, 58, 62, 65), (50, 57, 60, 66), (43, 58, 62, 67)), 'maj': ((43, 59, 62, 67), (48, 60, 64, 67), (50, 57, 62, 66), (43, 59, 62, 67), (48, 60, 64, 67), (47, 59, 62, 67), (50, 57, 60, 66), (43, 59, 62, 67))}
def play_(a, b, beat, mode='min', tune=None, acc='cembalo', bass='pizz', pad=None, v=1., up=0, tv=58, rest=2):
    """The minuet from a to b. tune: who has the melody, or None; acc: who breaks the chords; rest: after how many rounds the melody is silent for one."""
    t, n, bar = a, 0, 3 * beat
    while t < b - bar * .6:
        for i, c in enumerate(CH[mode]):
            x = t + i * bar
            if x > b - bar * .6: break
            bass and note(bass, x, c[0] + (12 if bass == 'pizz' else 0), 64 * v, bar * .9); bass == 'pizz' and note('cello', x, c[0], 34 * v, bar * .95)
            if acc: [note(acc, x + beat * (1 + j), k, 44 * v, beat * .8) for j in (0, 1) for k in c[1:]] if acc in ('pizzhi',) else [note(acc, x + beat * .5 * j, c[1 + (0, 1, 2, 1, 2, 1)[j]] + (12 if acc in ('celesta', 'harp') else 0), (50 if j == 0 else 40) * v, beat * .6) for j in range(6)]
            pad and [note(pad, x, k, 40 * v, bar * 1.02) for k in c[1:]]
        if tune and n % (rest + 1) < rest or n == 0 and tune:
            x = t
            for k, d in TUNES[mode]:
                if x + d * beat > b - .2: break
                note(tune, x, k + up, tv * v, d * beat * .95); x += d * beat
        t += 8 * bar; n += 1
def hold(a, b, keys, layer='strings', v=1., each=4.2):
    """Long quiet chords."""
    t, i = a, 0
    while t < b - 1.: [note(layer, t, k, 40 * v, min(each, b - t) * 1.05) for k in keys[i % len(keys)][1:]]; note('cello', t, keys[i % len(keys)][0], 46 * v, min(each, b - t)); t += each; i += 1
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end; w = lambda i, l, q, n=0: T[i].start + T[i].w(l, q, n); A = CH['min']; D = CH['maj']
    hold(s('burned') + 1., c('burned', 2) - .4, (A[0], A[1]), v=.62); play_(c('burned', 2), e('burned', 3), .52, 'min', 'flute', 'celesta', None, v=.72, tv=52, rest=9); hold(c('burned', 4), e('burned', 4) + .5, (A[1], A[6]), v=.7); play_(c('burned', 5) - .1, z('burned') - .1, .44, 'min', None, 'cembalo', 'pizz', v=.66)
    play_(s('title') + .1, z('title') + .2, .30, 'maj', 'oboe', 'cembalo', 'pizz', 'strings', v=1.15, tv=72, rest=9); [note('timpani', s('title') + .1 + .9 * i, 43 if i % 2 == 0 else 38, 62, .6) for i in range(5)]
    play_(c('fike', 0), c('fike', 4) - .4, .40, 'maj', 'flute', 'cembalo', 'pizz', v=.78, tv=54); hold(c('fike', 4) - .1, c('fike', 5) - .3, (D[3], D[1]), v=.7); play_(c('fike', 5), c('fike', 8) - .3, .27, 'maj', 'bassoon', 'cembalo', 'pizz', v=.8, up=-24, tv=64); hold(c('fike', 8) - .1, c('fike', 10) - .2, (A[0], A[4], A[6]), v=.72); play_(c('fike', 10), z('fike') - .1, .40, 'maj', 'flute', 'cembalo', 'pizz', 'strings', v=.76, tv=52)
    play_(c('bride', 0), c('bride', 2) - .3, .44, 'min', 'violin', 'cembalo', 'pizz', v=.76, tv=50); hold(c('bride', 2) - .1, c('bride', 4) - .3, (A[0], A[2], A[4], A[6]), v=.66); play_(c('bride', 4), c('bride', 7) - .3, .42, 'maj', 'flute', 'cembalo', 'pizz', v=.72, tv=46); hold(c('bride', 7) - .1, z('bride') - .1, (A[0], A[1], A[2], A[6]), v=.74, each=4.8)
    play_(c('pair', 0), c('pair', 3) - .3, .40, 'min', 'violin', 'cembalo', 'pizz', v=.74, tv=48); hold(c('pair', 3) - .1, c('pair', 5) - .4, (A[0], A[4], A[6]), 'tremolo', .72); play_(c('pair', 5), c('pair', 6) - .3, .40, 'min', None, 'cembalo', 'pizz', v=.66); play_(c('pair', 6), e('pair', 7) + .2, .27, 'min', 'bassoon', 'cembalo', 'pizz', v=.8, up=-24, tv=62); note('cembalo', e('pair', 8) + .25, 67, 50, .3); note('bassoon', e('pair', 8) + .55, 43, 62, 1.)
    play_(c('horse', 0) - .2, c('horse', 1) - .3, .30, 'min', 'trumpet', 'cembalo', 'pizz', 'strings', v=.95, up=-5 if False else 0, tv=54); play_(c('horse', 1), c('horse', 3) - .3, .27, 'min', None, 'cembalo', 'pizz', 'strings', v=.86); [note('timpani', c('horse', 2) + .81 * i, 43 if i % 2 == 0 else 38, 50, .5) for i in range(int((c('horse', 3) - c('horse', 2)) / .81))]; hold(c('horse', 3), c('horse', 4, 1) - .3, (D[0], D[4]), v=.74); hold(c('horse', 4, 1) - .1, c('horse', 6) - .4, (A[0], A[1], A[6]), v=.62, each=6.); play_(c('horse', 6), z('horse') - .1, .44, 'min', 'trumpet', None, 'cello', 'strings', v=.72, tv=42)
    play_(c('mirror', 0), c('mirror', 1) - .6, .42, 'maj', 'flute', 'cembalo', 'pizz', v=.72, tv=50); play_(c('mirror', 2) - .1, c('mirror', 8, 1) - .3, .40, 'maj', 'oboe', 'cembalo', 'pizz', v=.72, tv=48, rest=1); hold(c('mirror', 8, 1) - .1, c('mirror', 10) - .3, (A[0], A[1], A[2], A[6]), v=.70, each=5.4); play_(c('mirror', 10), e('mirror', 11) + .2, .42, 'maj', 'flute', 'cembalo', 'pizz', v=.62, tv=46); note('cello', c('mirror', 12) + .2, 43, 52, 4.)
    play_(c('profile', 0), c('profile', 5) - .3, .42, 'maj', 'violin', 'cembalo', 'pizz', v=.72, tv=46, rest=1); play_(c('profile', 5), c('profile', 6) - .3, .52, 'min', 'cellohi', 'harp', 'cello', 'strings', v=.72, up=-12, tv=54); play_(c('profile', 6), c('profile', 7) - .3, .40, 'maj', None, 'cembalo', 'pizz', v=.6); play_(c('profile', 7), z('profile') - .1, .40, 'maj', 'oboe', 'cembalo', 'pizz', 'strings', v=.76, tv=50)
    play_(c('pretender', 0), c('pretender', 3) - .3, .44, 'min', 'bassoon', 'cembalo', 'pizz', v=.66, up=-24, tv=56); hold(c('pretender', 3), c('pretender', 5) - .4, (A[0], A[1], A[6]), 'tremolo', .74); note('cello', c('pretender', 5), 43, 50, 5.); note('cello', c('pretender', 7), 41, 46, 5.)            # while people are sold there is hardly any music, and never her melody
    hold(c('pretender', 8), c('pretender', 10) - .4, (A[0], A[6]), v=.60, each=5.); [note('timpani', c('pretender', 10) + 1.9 * i, 43, 44 - 5 * i, 1.) for i in range(3)]
    play_(c('goddess', 0) - .1, c('goddess', 4) - .3, .36, 'maj', 'trumpet', 'cembalo', 'pizz', 'strings', v=.86, tv=46, rest=1); play_(c('goddess', 4), c('goddess', 5) - .3, .36, 'maj', 'flute', 'cembalo', 'pizz', v=.74, tv=52); play_(c('goddess', 5), c('goddess', 7) - .3, .34, 'min', 'trumpet', 'cembalo', 'pizz', 'strings', v=.84, tv=44); play_(c('goddess', 7), c('goddess', 9) - .5, .38, 'maj', 'oboe', 'cembalo', 'pizz', v=.72, tv=48); hold(c('goddess', 9), z('goddess') - .6, (A[0], A[1], A[2], A[4], A[6]), v=.74, each=5.2)
    play_(c('walk', 0), c('walk', 2) - .5, .50, 'maj', 'cellohi', 'harp', None, 'strings', v=.72, up=-12, tv=54); hold(c('walk', 2), c('walk', 5) - .4, (A[0], A[1], A[2], A[6]), 'tremolo', .66, 5.); hold(c('walk', 5), c('walk', 6) - .2, (D[0], D[4]), v=.60, each=6.); note('bell', c('walk', 6) + .3, 55, 46, 4.); hold(c('walk', 6, 1), z('walk') - .1, (A[0], A[4], A[6], A[0]), v=.66, each=5.4)
    play_(c('sum', 0), z('sum') - .1, .46, 'min', 'violin', 'harp', 'pizz', 'strings', v=.70, tv=44); play_(c('epitaph', 1) - .2, e('epitaph', 4) + .8, .62, 'maj', 'cellohi', 'harp', None, 'strings', v=.72, up=-12, tv=58); x = c('epitaph', 5)
    for k, d in TUNES['maj']: note('cellohi', x, k - 12, 50, d * .60 * .96); x += d * .60
    note('cello', x - 1.8, 43, 44, 4.); [note('harp', x - 1.8 + .09 * i, k, 40, 3.) for i, k in enumerate((55, 59, 62, 67, 71))]
PROG = dict(cello=(42, .05, -26), cellohi=(42, .12, -25), pizz=(45, .2, -28), cembalo=(6, -.3, -29), strings=(48, 0., -30), tremolo=(44, .1, -32), oboe=(68, .3, -27), flute=(73, -.25, -27), bassoon=(70, .2, -25), violin=(40, -.2, -28), trumpet=(56, .25, -30), celesta=(8, .35, -29), harp=(46, -.35, -28), timpani=(47, .1, -29), bell=(14, .2, -33))
def even(x, dbfs): e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the gallery
R = np.random.default_rng(31); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def step(): t = tt(.22); return bp(rnd(.22), 500, 3200) * np.exp(-t * 70) * .6 + np.sin(2 * np.pi * (128 * t + 1.1 * (1 - np.exp(-t * 45)))) * np.exp(-t * 34)
def plank(d=.38): t = tt(d); f = R.uniform(240, 420); return bp(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(np.pi * t / d))) / SR * .2)), 500, 2600) * np.sin(np.pi * t / d) ** 2
def paper(d=.55): t = tt(d); k = np.interp(t, np.linspace(0, d, 30), R.uniform(0, 1, 30) ** 2); return bp(rnd(d), 900, 9000) * k * np.sin(np.pi * t / d)
def fire_(d):
    t = tt(d); x = bp(rnd(d), 60, 900) * (.7 + .3 * np.interp(t, np.linspace(0, d, int(d * 9) + 2), R.uniform(0, 1, int(d * 9) + 2))); o = x / rms(x) * .3
    for i in R.integers(0, len(t) - 1200, int(d * 17)): m = int(R.integers(80, 700)); o[i:i + m] += R.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 5)) * R.exponential(.9)
    return o * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7
PAPERS = ('copybook', 'letters', 'memoirs', 'williams', 'senate', 'peter_letter', 'advert')
def gallery():
    n = L + 3 * SR; o = np.zeros((2, n))
    def put(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g * 1.9, p)[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    air = np.stack([bp(R.normal(0, 1, n), 60, 420) for _ in range(2)]); o += air / rms(air) * db(-58); B = all_beats(); last = None
    for i, b in enumerate(B):
        z = B[i + 1]['at'] if i + 1 < len(B) else DUR
        if b['kind'] == 'wall':
            move = abs(b['cam'][-1][1] - b['cam'][0][1]) + .35 * abs(b['cam'][-1][3] - b['cam'][0][3]); m = max(int(move / .42), 2) if b['sid'] != 'title' else 0; t = b['at'] + .3
            for j in range(min(m, 9)): put(step(), t, .060 * R.uniform(.7, 1.), R.uniform(-.25, .25)); j % 3 == 1 and put(plank(), t + .12, .012, R.uniform(-.3, .3)); t += R.uniform(.62, .80)
        if b['k'] in PAPERS and b['k'] != last: put(paper(), b['at'] + .1, .055, R.uniform(-.2, .2))
        if b.get('words'): put(fire_(b['words'][2] - b['words'][1] + 1.8), b['words'][1] - .2, .12)
        last = b['k']
    x = T['pair']; put(fire_(x.c(8) - x.c(7) + 1.), x.start + x.c(7) + .3, .06, .2); return (o + room(o, 1.2, 200, 6000, 3) * .30)[:, :L]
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
    music(); v, _ = sf.read(HERE / 'build/voice.wav', dtype='float32'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .6, 250, 6000, 11); m = np.zeros((2, L), 'f4')
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(layer, N.items()): m += x[:, :L]
    n = gallery(); m = (m + room(m, 1.5, 180, 6000, 5) * .28) * 1.2; d = duck(v, .52); x = m * d + n * 1.7 * (.6 + .4 * d) + np.stack([v, v]) + hall * .07; said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| gallery', q(n)); print({k: len(a) for k, a in N.items()}); master(x)

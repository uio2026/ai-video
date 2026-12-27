"""The sound: a small church band over a repeating bass, a bell, the stone and the chair, and the mix. python score.py

The band plays in D. While ten days are thrown away it leaves out ten notes; while half of Europe disagrees, its second lute is a step
behind; and the trumpet, for which this church was famous, waits until the Sun has said that it never moved.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(DUR * SR); Q = .70       # one beat
MAJOR = [(50, 'M'), (45, 'M'), (47, 'm'), (42, 'm'), (43, 'M'), (50, 'M'), (43, 'M'), (45, 'M')]; MINOR = [(47, 'm'), (42, 'm'), (43, 'M'), (38, 'M'), (40, 'm'), (47, 'm'), (43, 'M'), (42, 'M')]
TUNE = [(0, 1.5, 78), (1.5, .5, 76), (2, 1, 74), (3, 1, 76), (4, 2, 73), (6, 1, 71), (7, 1, 69), (8, 1.5, 71), (9.5, .5, 73), (10, 1, 74), (11, 1, 71), (12, 2, 73), (14, 2, 69), (16, 1.5, 71), (17.5, .5, 73), (18, 1, 74), (19, 1, 76), (20, 1.5, 78), (21.5, .5, 76), (22, 2, 74), (24, 1, 79), (25, 1, 78), (26, 1, 76), (27, 1, 74), (28, 3, 73), (31, 1, 74)]
N = {}      # layer: notes
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
def tones(r, q): return [r, r + (4 if q == 'M' else 3), r + 7]
def near(r, q, lo): return sorted((x - lo) % 12 + lo for x in tones(r, q))
def section(a, b, H, play, v=1.):
    """The band from a to b seconds: four beats to a chord. The last chord is held."""
    n = int((b - a) / Q); R = np.random.default_rng(int(a * 10)); n -= n % 4
    for i in range(n):
        t = a + i * Q + R.uniform(0, .010); r, q = H[(i // 4) % len(H)]; C = near(r, q, 57); w = i % 4
        if 'bass' in play and w in (0, 2): put('pizzbass', t, (r - 12 if r > 45 else r) + (7 if w == 2 and r < 45 else 0), 74 * v, .9 * Q)
        if 'cello' in play and w == 0: put('cello', t, r - 12 if r > 47 else r, 62 * v, 3.9 * Q)
        if 'organ' in play and w == 0: [put('organ', t, x, 44 * v, 3.95 * Q) for x in C]
        if 'strings' in play and w == 0: [put('strings', t, x, 56 * v, 4.02 * Q) for x in [r] + near(r, q, 62)]
        if 'lute' in play: P = (C[0] - 12 if w == 0 else C[1], C[2]) if w % 2 == 0 else (C[0] + 12, C[2]); [put('lute', t + .5 * Q * j, x, (58 if j == 0 else 48) * v, Q * 1.2) for j, x in enumerate(P)]
        if 'late' in play: P = (C[0] + 12, C[1] + 12); [put('lute2', t + .5 * Q * (j + .72), x, 50 * v, Q) for j, x in enumerate(P)]
        if 'harpsi' in play: P = (C[0], C[1], C[2], C[0] + 12); [put('harpsi', t + .25 * Q * j, P[(j + w) % 4], (50 if j == 0 else 40) * v, .5 * Q) for j in range(4)]
        if 'pizz' in play and w % 2: [put('pizz', t, x, 46 * v, .4) for x in C]
    for nm, prog in (('flute', 'flute'), ('trumpet', 'trumpet'), ('violin', 'violin')):
        if nm in play: [put(prog, a + (o + 32 * k) * Q, x - (12 if nm == 'violin' else 0), (66 if nm != 'trumpet' else 72) * v, l * Q * .96) for k in range(n // 32 + 1) for o, l, x in TUNE if o + 32 * k + l <= n]
    return a + n * Q
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); w = lambda i, *k: T[i].start + T[i].w(*k)
    [put('organ', .8, x, 38, c('cold', 1) - 1.) for x in (50, 57, 62)]; [put('organ', c('cold', 1) - .4, x, 44, s('title') - c('cold', 1) - .2) for x in (45, 57, 61, 64)]; put('cello', c('cold', 1) - .4, 45, 50, 8)
    section(s('title'), s('line') - .3, MAJOR, ('bass', 'harpsi', 'strings', 'violin')); section(s('line') + .2, c('line', 2) - .4, MAJOR, ('lute', 'cello'), .9); section(c('line', 2) - .2, s('year') - .2, MAJOR, ('lute', 'bass', 'pizz'), .95)
    section(s('year'), s('count') - .3, MAJOR, ('harpsi', 'cello', 'strings', 'flute'), .95); section(s('count') + .2, s('mm') - .2, MAJOR, ('bass', 'pizz', 'lute'), .85)
    section(s('mm') + .2, c('mm', 3) - .3, MAJOR, ('organ',), .8); section(c('mm', 3) - .1, s('ten') - .2, MINOR, ('bass', 'harpsi', 'strings'), 1.)
    gap = w('ten', 3, 'throw') - .1; section(s('ten') + .2, gap, MINOR, ('lute', 'cello'), .95); section(gap + 5 * Q, c('ten', 4) - .5, MINOR, ('lute', 'cello'), .95)      # ten notes are missing
    t = c('ten', 4) - .1; [put('organ', t, x, 40, 5.4) for x in (47, 59, 62, 66)]; [put('organ', t + 5.2, x, 38, s('rule') - t - 5.) for x in (43, 59, 62, 67)]
    section(s('rule') + .1, s('world') - .3, MAJOR, ('lute', 'cello', 'pizz'), .9); section(s('world') + .1, s('cassini') - .3, MAJOR, ('lute', 'late', 'bass'), .95)
    section(s('cassini') + .1, c('cassini', 2) - .4, MINOR, ('harpsi', 'cello', 'violin'), .9); section(c('cassini', 2) - .1, c('cassini', 4) - .4, MINOR, ('organ', 'cello'), .85); section(c('cassini', 4) - .1, c('cassini', 5) - .3, MAJOR, ('harpsi', 'strings', 'bass'), 1.)
    a = c('twist', 1) + .3; [put('strings', s('twist') + .3, x, 40, a - s('twist') - .3) for x in (45, 57, 64)]; e = section(a, s('end') - .1, MAJOR, ('bass', 'harpsi', 'strings', 'trumpet'), 1.05)
    section(s('end') + .3, c('end', 2) - .3, MAJOR, ('lute', 'cello', 'flute'), .9); section(c('end', 2) - .1, c('end', 3) - .5, MAJOR, ('lute', 'organ'), .85); z = DUR - 5.8; b = c('end', 3); section(b, z, MAJOR, ('lute', 'strings', 'cello'), .9); [put('strings', z, x, 54, 4.6) for x in (38, 50, 57, 62, 66)]; [put('lute', z + .10 * i, x, 58, 4) for i, x in enumerate((50, 57, 62, 66, 74))]
PROG = dict(organ=(19, 0, -31), strings=(48, 0, -28), cello=(42, -.2, -27), pizzbass=(43, .1, -25), lute=(24, .3, -25), lute2=(25, -.5, -27), harpsi=(6, -.3, -29), pizz=(45, .4, -29), flute=(73, .2, -25), violin=(40, -.25, -25), trumpet=(56, .15, -24))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; prog = 32 if nm == 'pizzbass' else prog; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- what is not music
def bell(f=147., d=9.): return sum(a * np.sin(2 * np.pi * f * r * tt(d) + i) * np.exp(-tt(d) * k) for i, (r, a, k) in enumerate(((.5, .5, .35), (1, 1, .55), (1.19, .6, .8), (1.5, .4, 1.0), (2, .7, 1.3), (2.74, .3, 2.2), (3.76, .2, 3.4), (5.1, .12, 5.)))) * np.minimum(tt(d) / .003, 1)
def stone(R, f=130, d=.35): t = tt(d); return np.sin(2 * np.pi * f * t * (1 - .2 * t)) * np.exp(-t * 22) + bp(R.normal(0, 1, len(t)), 700, 3800) * np.exp(-t * 60) * .35
def scrape(R, d=.55): t = tt(d); return bp(R.normal(0, 1, len(t)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * (38 + 14 * t) * t))), 260, 2100) * np.sin(np.pi * t / d) ** .7
def noises():
    o = np.zeros((2, L + SR * 12)); R = np.random.default_rng(4); s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); w = lambda i, *k: T[i].start + T[i].w(*k)
    def add_(x, t, g, p=0.): i = int(t * SR); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, p)[:, :o.shape[1] - i]
    add_(bell(), .35, .11, -.3); add_(bell(), w('line', 1, 'Really') - .1, .12, -.2); add_(bell(131), c('ten', 4) - .4, .09, .2); add_(bell(), c('end', 3) - .5, .12, -.2)
    m = c('line', 2, 1); [add_(scrape(R), m - .2 + 1.15 * i, .10, .1 - .12 * i) for i in range(4)]; g = w('ten', 3, 'throw') - .2; [add_(stone(R, 150 - 6 * i), g + .12 * i + .1, .15, -.4 + .08 * i) for i in range(10)]; add_(scrape(R, 1.3), w('ten', 3, 'got') - 1., .06)
    for i, q in (('count', 'Sixtyfour'), ('count', 'Sixtyfive')): add_(stone(R, 210), w(i, 1, q) - .1, .07, .2)
    [add_(stone(R, 190), w('rule', 0, k) - .1, .10, p) for k, p in (('1700', 0), ('1800', .4), ('1900', -.4), ('2000', 0), ('2100', .4))]; add_(stone(R, 90, .5), w('world', 1, 'thirtieth') - .2, .16, .3); add_(stone(R, 80, .6), w('end', 2, 'twentyninth') + .1, .13)
    a, b = c('twist', 1) + .2, s('end') - .4; t = tt(b - a); add_(flt(R.normal(0, 1, len(t)), 95, 'low', 3) * np.sin(np.pi * t / t[-1]) ** .6, a, .16)
    n = np.stack([flt(flt(R.normal(0, 1, o.shape[1]), 420, 'low', 1), 60, 'high', 1) for _ in (0, 1)]); return (o + room(o, 3.2, 150, 3500, 3) * .35 + n / rms(n) * db(-58))[:, :L]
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
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 70, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), 2.4, 250, 4200, 11)
    with ProcessPoolExecutor(3) as ex: m = sum(ex.map(layer, N.items()))
    m = m * .8 + room(m, 2.8, 180, 5000, 5) * .42; n = noises(); d = duck(v); x = m * d * db(-1.5) + n * (.5 + .5 * d) + np.stack([v, v]) * 1. + hall * .085
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(-1.5))[:, said]), '| noises', q(n)); master(x)

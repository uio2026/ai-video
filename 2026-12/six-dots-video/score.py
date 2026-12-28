"""The sound: a stylus that goes through paper, a finger that reads, and a felted piano that plays the dots.

Each of the six places in a cell has its own note, so every letter is a small chord and every word a tune. The first thing that one hears is the last
line of the film, and nobody says so. Taps come from the pictures: where a dot rises, it sounds.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline, cells, LAST, CODE
import scenes
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
NOTE6 = {'1': 77, '2': 72, '3': 65, '4': 81, '5': 76, '6': 69}        # F C F on the left, A E A on the right
def put(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), int(k), int(v), float(l)))
def word(tx, t, step, v=1., up=0, who='piano', roll=.07, given=None):
    """Letters as they are written: the dots of each one, from 1 to 6, one after the other."""
    for i, c in enumerate(given or cells(tx)): [put(who, t + i * step + j * roll, NOTE6[d] + up, (52 - 3 * j) * v, step * 1.5) for j, d in enumerate(c)]
    return t + len(given or cells(tx)) * step
def pad(t, keys, l, v=1., who='cello'): [put(who, t, k, 48 * v, l) for k in keys]
C = dict(F=(41, 53, 60, 65), Dm=(38, 50, 57, 65), Bb=(34, 46, 58, 65), C=(36, 48, 55, 64), Am=(45, 52, 60, 64), Gm=(43, 50, 58, 62), A=(33, 45, 52, 61), Eb=(39, 51, 58, 67))
def bed(a, b, names, v=1., low='cello', high='strings', keys='piano', each=None):
    q = (b - a) / len(names)
    for i, n in enumerate(names):
        k = C[n]; put(low, a + i * q, k[0] + (12 if k[0] < 36 else 0), 50 * v, q * 1.02)
        if high: [put(high, a + i * q, x, 38 * v, q * 1.03) for x in k[1:]]
        if keys: [put(keys, a + i * q + (each or q / 4) * (j + 1), k[1 + (j * 2) % 3] + 12, 34 * v, 1.4) for j in range(int(q / (each or q / 4)) - 1)]
def music():
    s = lambda i: T[i].start; c = lambda i, *k: T[i].start + T[i].c(*k); e = lambda i, k: T[i].start + T[i].e(k); w = lambda i, l, x, n=0: T[i].start + T[i].w(l, x, n); z = lambda i: T[i].end
    a = c('cold', 1) + .5; b = z('cold') - .3; word(LAST, a, (b - a) / len(LAST), .82); pad(a, (41,), 7., .8); pad(a + 7, (38,), b - a - 7, .8)
    a = s('title') + .7; [put('piano', a + .38 * i, NOTE6[d], 62, 2.4) for i, d in enumerate('123456')]; pad(a + 1.9, (41, 53), 2.6, 1.); pad(a + 1.9, (60, 65, 69), 2.6, .8, 'strings')
    a = s('awl') + .3; g = w('awl', 2, 'slips') + .16; bed(a, c('awl', 2) - .5, ('Dm', 'Bb', 'F', 'C'), .8, high=None, each=.52); put('piano', g + .02, 26, 74, 5.); put('piano', g + .02, 27, 60, 5.); a = c('awl', 3) - .2; bed(a, z('awl'), ('Dm', 'Gm', 'Bb', 'C'), .72)
    a = s('letters') + .4; bed(a, c('letters', 1) + 1.6, ('F', 'Am', 'Bb'), .8, low='organ', high='organ', keys=None); a = c('letters', 1) + 1.8; b = c('letters', 2) - .3; [put('cello', a + 1.35 * i, (41, 43, 45, 46, 45, 43, 41, 40)[i % 8] + 12, 44, 1.2) for i in range(int((b - a) / 1.35))]; bed(c('letters', 2) - .1, z('letters') - .3, ('Bb', 'F', 'Gm', 'C'), .75)
    a = s('twelve') + .4; bed(a, c('twelve', 2) - .4, ('Dm', 'F', 'Gm', 'Am', 'Bb'), .7, each=.66); g = c('twelve', 2, 1) + .25; [put('piano', g + .17 * i, 65 + 2 * i, 48, .8) for i in range(4)]; [put('piano', g + .95 + .17 * i, 77 + 2 * i, 48, .8) for i in range(2)]; a = c('twelve', 3) - .2; b = c('twelve', 4) - .4; bed(a, b, ('F', 'C', 'Bb', 'F'), .95, each=.40); g = c('twelve', 4) + .5; [put('piano', g + .12 * i, 60 + (0, 1, 2, 3, 4)[i % 5] * 2 + 12 * (i // 5), 46, .6) for i in range(10)]
    a = s('six') + .4; six = c('six', 1, 1) - .15; bed(a, six - .3, ('Dm', 'Bb', 'Gm', 'A'), .8, keys=None); [put('piano', six + .25 + .24 * i, NOTE6[d], 72, 3.) for i, d in enumerate('123456')]; pad(six + 1.5, (41, 53, 60), 5., 1.); pad(six + 1.5, (65, 69, 72, 77), 5., .9, 'strings')
    K = T['learn']; W = scenes.when(K); [word(ch, K.start + t0 - .1, .4, .95, roll=.09) for ch, t0 in W.items()]; bed(s('learn') + .3, z('learn'), ('F', 'Dm', 'Bb', 'C', 'F', 'Am', 'Bb', 'C'), .5, keys=None)
    Y = T['try']; [word(ch, Y.start + t0, .4, 1., roll=.10) for ch, t0 in (('j', .3), ('t', Y.w(0, 't')), ('h', Y.w(1, 'h') - .1), ('e', Y.w(1, 'e') - .1))]; word('the', e('try', 2) + .15, .42, 1.); a = s('try') + Y.e(3) + .9; b = c('try', 4) - .9; word('light', a, (b - a) / 4, .9, roll=.16); pad(a - .4, (41,), b - a + 1, .7); word('light', c('try', 4) + .75, .30, 1.05); bed(c('try', 4, 1) - .1, z('try'), ('Bb', 'F'), .8, keys=None)
    O = T['no']; a = s('no') + .2; bed(a, c('no', 1) - .3, ('F', 'C', 'Dm', 'Bb'), 1., each=.36); pad(c('no', 1), (45,), 4.6, .6); i0 = c('no', 2) + 1.7; pad(c('no', 2) - .2, (38, 45), c('no', 3) - c('no', 2), .8); pad(i0, (39, 51), 4., .8, 'organ'); g = c('no', 4) + .15; word('we go on', g, .30, .9, up=-12); word('we go on', g + 3.0, .30, .7, up=-12); pad(c('no', 4) - .2, (38,), c('no', 5) - c('no', 4), .7)
    a = c('no', 5) - .2; b = c('no', 6) - .5; bed(a, b, ('Bb', 'C', 'Am', 'Dm', 'Gm', 'C', 'F'), .95, each=.42); a = c('no', 6); pad(a - .2, (38, 50, 57), 4.6, .85); g = c('no', 6, 1); bed(g, z('no') - .2, ('Bb', 'F'), 1., keys=None); word('1854', g + .55, .38, .95)
    X = T['now']; bed(s('now') + .3, c('now', 1) - .4, ('F', 'Am', 'Bb'), .8, each=.36); g = w('now', 1, 'ni'); word('', g, .42, 1., given=['1345', '24', '', '125', '235']); pad(c('now', 1) - .2, (43, 50), 7, .7); a = c('now', 2) - .3; b = c('now', 3) - .5; [put('pizz', a + .21 * i, (65, 69, 72, 77, 76, 72, 69, 67)[i % 8] - 12 * (i % 16 > 7), 40, .2) for i in range(int((b - a) / .21))]; bed(a, b, ('F', 'Dm', 'Bb', 'C'), .6, keys=None); bed(b + .3, z('now') - .2, ('Dm', 'Gm', 'Bb', 'Am'), .75)
    bed(s('fault') + .4, c('fault', 1) - .4, ('Dm', 'A'), .6, high=None, keys=None); a = c('fault', 1) - .2; bed(a, z('fault'), ('Bb', 'F', 'Gm', 'C'), .85, each=.9)
    a, b = s('last') + 3.5, s('last') + 21.; word(LAST, a, (b - a) / len(LAST), 1., roll=.10); q = (b - a) / 6; [pad(a + i * q, (k,), q * 1.03, .75) for i, k in enumerate((41, 38, 46, 43, 48, 48))]; [pad(a + i * q, ks, q * 1.03, .55, 'strings') for i, ks in enumerate(((60, 65), (57, 65), (58, 65), (58, 62), (55, 64), (58, 64)))]
    pad(b + .1, (41, 53), 6.6, .8); pad(b + .1, (57, 60, 65), 6.6, .6, 'strings'); g = s('last') + scenes.OUT + 1.6; [put('piano', g + .34 * i, NOTE6[d], 40, 3.) for i, d in enumerate('123456')]
PROG = dict(piano=(0, .08, -25), cello=(42, -.18, -27), strings=(48, .1, -33), organ=(19, 0, -32), pizz=(45, .25, -31))
def layer(a):
    nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; x = x * g
    if nm == 'piano': x = np.stack([flt(flt(y, 1700, 'low', 1), 5200, 'low', 1) for y in x])                              # felt between the hammers and the strings
    return even(x, lv)

# ---------------------------------------------------------------- the paper
rnd = lambda R, d: R.normal(0, 1, len(tt(d)))
def prick(R): t = tt(.10); f = R.uniform(170, 230); return bp(rnd(R, .10), 1400, 6500) * np.exp(-t * 150) + .8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + .35 * bp(rnd(R, .10), 300, 1200) * np.exp(-t * 55)
def cane(R): t = tt(.16); return np.sin(2 * np.pi * R.uniform(410, 470) * t) * np.exp(-t * 48) + .6 * np.sin(2 * np.pi * 980 * t) * np.exp(-t * 80) + .4 * bp(rnd(R, .16), 500, 3500) * np.exp(-t * 120)
def pin(R): t = tt(.04); return bp(rnd(R, .04), 2500, 9000) * np.exp(-t * 260)
def switch(R): t = tt(.2); return bp(rnd(R, .2), 700, 5000) * np.exp(-t * 130) + .7 * np.sin(2 * np.pi * 150 * t) * np.exp(-t * 45) + np.roll(bp(rnd(R, .2), 1500, 7000) * np.exp(-t * 200), int(.035 * SR)) * .6
def events():
    """Where and when a dot begins to rise, and how the finger of light moves, both read from the pictures."""
    out, F, old, prev = [], [], set(), None
    for i in range(int(DUR * 30)):
        t = i / 30; s = next((x for x in TL['S'] if x.start <= t < x.end), TL['S'][-1]); k = scenes.SCENES[s.id](s, t - s.start); d = {(round(q[0], 1), round(q[1], 1)) for q in k.get('dots', ()) if q[2] > .02}; new = d - old if (s.id, k['rect']) == prev or len(d - old) <= 3 else set()
        out += [(t, s.id, x / k['rect'][2] * 1.6) for x, _ in sorted(new)[:14]]; old = d; prev = (s.id, k['rect']); p = k.get('pool'); F.append((p[0], p[1], k.get('poolk', (0, 0, 1))[2]) if p else (0., 0., 0.))
    F = np.array(F); v = np.hypot(np.gradient(F[:, 0]), np.gradient(F[:, 1])) * 30; v[v > 90] = 0; return out, np.clip(v / 14, 0, 1.3) * F[:, 2]
def noises():
    o = np.zeros((2, L + SR * 8)); R = np.random.default_rng(6); n = o.shape[1]; k = np.arange(n) / SR
    def add_(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); o[:, i:i + len(x)] += pan(x * g, float(np.clip(p, -.9, .9)))[:, :o.shape[1] - i]
    s = lambda i: T[i].start; c = lambda i, *q: T[i].start + T[i].c(*q); w = lambda i, l, x, m=0: T[i].start + T[i].w(l, x, m); E, V = events(); last = {}; print(len(E), 'dots', {q: sum(e[1] == q for e in E) for q in T})
    for t, q, x in E:
        t += R.uniform(0, .028)
        if q == 'awl': add_(cane(R), t, .050, x)
        elif q == 'now' and c('now', 2) - .5 < t < c('now', 3) - .3: add_(pin(R), t, .020, x)
        else: add_(prick(R), t, .055 * R.uniform(.7, 1.1), x)
    v = np.interp(k, np.arange(len(V)) / 30, V, right=0); v = flt(v, 6, 'low', 1); rub = np.stack([bp(R.normal(0, 1, n), 900, 4200) for _ in range(2)]); rub /= rms(rub); o += rub * np.maximum(v, 0) * db(-43) * (1 + .5 * np.sin(2 * np.pi * 9 * k))
    g = w('awl', 2, 'slips') + .1; t = tt(.24); add_(bp(rnd(R, .24), 900, 6000) * np.sin(np.pi * t / .24) ** .6, g, .10); t = tt(.5); add_(np.sin(2 * np.pi * 82 * t * (1 - .3 * t)) * np.exp(-t * 11) + bp(rnd(R, .5), 300, 2500) * np.exp(-t * 60), g + .20, .17)
    a = c('no', 2) + 1.8; [add_(bp(rnd(R, .30), 2600, 8000) * np.sin(np.pi * tt(.30) / .30) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 23 * tt(.30))), a + .21 * i, .012, -.4 + .1 * i) for i in range(8)]
    q = s('last') + scenes.OUT; add_(switch(R), q, .14, .3)
    # in the dark a finger goes along the line once more
    t = tt(3.6); y = bp(rnd(R, 3.6), 700, 3600) * np.sin(np.pi * t / 3.6) ** .7 * (.75 + .25 * np.sin(2 * np.pi * 7 * t)); m = np.stack([y * np.cos((.5 * t / 3.6 + .0) * np.pi), y * np.sin((.5 * t / 3.6) * np.pi)]); i = int((q + .9) * SR); o[:, i:i + len(t)] += (m / np.abs(m).max() * .035)[:, :o.shape[1] - i]
    air = np.stack([bp(R.normal(0, 1, n), 80, 500) for _ in range(2)]); o += air / rms(air) * db(-56); return (o + room(o, .5, 250, 6000, 3) * .16)[:, :L]
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / .25, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .4, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = noises(); m = sum(j)
    m = m * .95 + room(m, 1.7, 200, 5000, 5) * .30; d = duck(v, .65); x = m * d * db(-1.5) + n * (.55 + .45 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d * db(-1.5))[:, said]), '| noises', q(n)); master(x)

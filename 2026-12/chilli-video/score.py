"""The sound: a kitchen as a heat camera might hear it, near and soft and without high notes, and a small band with a muted trumpet and a cuíca.

One thing alone is allowed to be high: whenever the gate opens, a smoke detector joins in. It beeps on G, and the band is in G, so it is in the right key.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
from scenes import plan
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}; P = lambda i, k: T[i].start + plan(i)[k]
def note(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), midi(k), int(np.clip(v, 1, 127)), float(l)))
C = dict(Gm=(43, 58, 62, 65, 67), Cm=(48, 58, 60, 63, 67), D=(38, 57, 60, 63, 66), Eb=(39, 58, 62, 65, 67), F=(41, 57, 60, 64, 67), Bb=(46, 58, 62, 65, 69), Am=(45, 55, 60, 63, 67), G=(43, 59, 62, 66, 69), C=(48, 59, 62, 64, 67), Em=(40, 59, 62, 66, 67), A7=(45, 55, 61, 64, 66), D7=(38, 57, 60, 64, 66))
def bossa(a, b, names, v=1., beat=.50, keys=True, shaker=True):
    """Bass on one and the push before two, chords off the beat, and something soft that shakes."""
    n = max(int((b - a) / beat), 1); per = max(n / len(names), 1)
    for i in range(n):
        q = C[names[min(int(i / per), len(names) - 1)]]; t = a + i * beat
        if i % 2 == 0: note('bass', t, q[0], 62 * v, beat * 1.3); note('bass', t + 1.5 * beat, q[0] + (7 if i % 4 == 0 else 0), 48 * v, beat * .5)
        if keys and i % 4 in (0, 2, 3): u = t + (.5 * beat if i % 4 == 2 else 0); [note('rhodes', u, k, (40 if i % 4 else 46) * v, beat * (.5 if i % 4 == 3 else 1.2)) for k in q[1:]]
        if shaker: SH.extend((t + j * beat / 2, (.9, .4)[j] * v) for j in (0, 1))
SH = []
def horn(t, line, beat=.25, v=62):
    """The muted trumpet: (key, beats), None for a rest."""
    for k, b in line:
        if k: note('trumpet', t, k, v, b * beat * .92)
        t += b * beat
def pad(t, name, l, v=1.): [note('rhodes', t, k, 34 * v, l) for k in C[name][1:]]; note('bass', t, C[name][0], 46 * v, l)
CU = []
def cuica(t, *K): """The drum that laughs: from one pitch to the next, in hertz."""; CU.append((t, K))
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end; w = lambda i, l, x, n=0: T[i].start + T[i].w(l, x, n)
    bossa(.5, c('cold', 2) - .3, ('Gm', 'Cm', 'Gm', 'D'), .55, .52); note('bass', c('cold', 2) + .1, 'G2', 50, 2.); b = P('cold', 'bite'); [note('rhodes', b + .9 + .22 * i, k, 34 + 7 * i, .25) for i, k in enumerate((62, 63, 65, 66))]; cuica(b + 1.75, 300, 520, 430); horn(b + 2.0, [('D5', 1), ('Eb5', 1), ('D5', 1), ('Eb5', 3)], .13, 70); pad(c('cold', 3) + .2, 'Gm', 3.6)
    a = s('title') + .25; bossa(a, z('title') + .1, ('Gm', 'Cm', 'D', 'Gm'), 1.1, .42); horn(a + .42, [('G4', 1), ('Bb4', 1), ('D5', 2), ('C5', 1), ('Bb4', 1), ('C5', 2), ('F#4', 1), ('A4', 1), ('C5', 2), ('Bb4', 4)], .28, 74); cuica(a + 3.9, 280, 480, 380, 520)
    bossa(c('gate', 0), P('gate', 'warm'), ('Gm', 'Eb', 'Cm', 'D'), .48, .54, shaker=False); [note('rhodes', P('gate', 'warm') + .20 * i, 55 + i, 30 + 3 * i, .25) for i in range(max(int((P('gate', 'open1') - P('gate', 'warm')) / .2), 1))]; horn(P('gate', 'hot1'), [('G5', 1), ('F#5', 1), ('G5', 1), ('F#5', 1), ('G5', 2)], .15, 72); cuica(P('gate', 'hot1') + .1, 420, 640, 420, 640); bossa(c('gate', 3), P('gate', 'mol'), ('Gm', 'Cm', 'D', 'Gm'), .6, .50)
    m = P('gate', 'mol'); [note('vibes', m + .35 * i, k, 34, 1.2) for i, k in enumerate((79, 74, 70, 69, 67, 63, 62, 58)) if m + .35 * i < P('gate', 'open2')]; horn(P('gate', 'open2') + .15, [('G5', 1), ('F#5', 1), ('G5', 1), ('F#5', 1), ('G5', 2)], .15, 72); cuica(P('gate', 'open2') + .2, 420, 640, 420, 640); horn(P('gate', 'hot2') + .1, [('G5', 1), ('F#5', 1), ('G5', 2)], .15, 66); pad(c('gate', 6), 'Cm', 2.6, .9); pad(c('gate', 6, 1), 'Gm', 3., .9)
    bossa(c('found', 0) - .3, w('found', 1, 'nothing') - .5, ('Gm', 'Bb', 'Eb', 'Cm', 'D'), .50, .54); [note('bass', a_, 'D2', 60, .3) for a_ in (w('found', 1, 'nothing', i) for i in range(3))]; a = P('found', 'lit'); [note('vibes', a + .07 * i, k, 58, 2.) for i, k in enumerate((67, 71, 74, 78, 79))]; a = P('found', 'again'); [note('vibes', a + .07 * i, k, 60, 2.4) for i, k in enumerate((67, 71, 74, 78, 79, 83))]; bossa(c('found', 3) - .1, z('found'), ('G', 'C', 'Em', 'D7'), .6, .48); horn(c('found', 3) + 1.0, [('B4', 2), ('D5', 2), ('E5', 1), ('D5', 3)], .24, 50)
    bossa(s('bird') + .3, P('bird', 'mouse') - .1, ('G', 'C', 'G', 'Am', 'D7', 'G'), .62, .44); [note('flute', s('bird') + .5 + .11 * i, k, 54, .1) for i, k in enumerate((86, 91, 86, 91, 93, 91))]; [note('flute', P('bird', 'back') + .2 + .11 * i, k, 54, .1) for i, k in enumerate((86, 91, 93, 95, 91))]; a = P('bird', 'mouse'); [note('pizz', a + .16 * i, 50 + (i * 5) % 12, 48, .1) for i in range(8)]; pad(a + 1.8, 'Em', 2.4, .7); bossa(P('bird', 'back'), z('bird') - .2, ('G', 'D7', 'G'), .6, .44)
    a = s('mould'); [pad(a + .4 + 3.4 * i, nm, 3.5, .75) for i, nm in enumerate(('Cm', 'Am', 'D', 'Gm', 'Eb', 'Cm', 'D', 'Gm')) if a + 3.4 * i < z('mould') - 2]; [note('pizz', P('mould', 'sting') + d, k, 58, .1) for d, k in ((0, 74), (.10, 75))]
    bossa(c('help', 0), P('help', 'drink')[0] - .4 + s('help') if False else s('help') + plan('help')['drink'][0] - .5, ('Gm', 'Cm', 'D'), .5, .52); [note('vibes', s('help') + a_, 67 + (0, 2, 4, 7, 9, 12, 14)[i], 52, 1.) for i, a_ in enumerate(plan('help')['drink'])]; bossa(c('help', 1), P('help', 'milk') - .1, ('C', 'D7'), .55, .48); pad(P('help', 'milk'), 'G', 3.0, 1.2); pad(P('help', 'milk') + 3., 'C', 3.0, 1.1); pad(P('help', 'cherry'), 'Em', 3., 1.1); bossa(c('help', 3), z('help') - .3, ('Am', 'D7', 'G'), .5, .50); cuica(e('help', 3) + .25, 260, 420, 300)
    a = s('mint') + .3; [note('vibes', a + .44 * i, k, 40, 2.5) for i, k in enumerate((83, 86, 81, 90, 83, 86, 81, 78) * 4) if a + .44 * i < z('mint') - .5]; pad(a, 'Em', 6., .7); pad(a + 6, 'C', z('mint') - a - 6.4, .7)
    bossa(s('taste') + .2, P('taste', 'take') - .2, ('Gm', 'D'), .5, .52); R_ = [s('taste') + r for r in plan('taste')['reads']]; cuica(R_[0] + 1.25, 300, 360); cuica(R_[1] + 1.5, 330, 520, 360); cuica(R_[2] + 2.0, 360, 700, 420, 760, 380); horn(R_[2] + 2.1, [('G5', 1), ('F#5', 1), ('G5', 1), ('F#5', 1), ('G5', 1), ('F#5', 1)], .11, 74)
    [note('rhodes', R_[0] + 1.4 + .30 * i, 55 + (i // 2) % 13, 26 + i, .2) for i in range(int((T['taste'].end - R_[0] - 1.6) / .30))]
    bossa(s('again') + .1, z('again') + .1, ('Gm', 'Cm', 'D', 'Gm', 'Eb', 'Cm', 'D', 'Gm'), .72, .40); horn(w('again', 0, 'orders') + .9, [('G4', 1), ('Bb4', 1), ('D5', 2), ('C5', 1), ('Bb4', 1), ('C5', 2)], .20, 56); cuica(e('again', 1) + .3, 300, 520, 360)
    a = c('face', 0) - .2; n = 0
    while a < c('face', 3) - .5: pad(a, ('Eb', 'Gm', 'Cm', 'Bb')[n % 4], 4.1, .85); [note('vibes', a + .5 + .7 * j, C[('Eb', 'Gm', 'Cm', 'Bb')[n % 4]][1 + j] + 12, 32, 2.5) for j in range(4)]; a += 4.; n += 1
    pad(c('face', 3), 'Cm', 3.0, 1.); pad(c('face', 3, 1), 'G', 4.2, 1.1); note('trumpet', c('face', 3, 1) + 1.5, 'B4', 44, 2.6)
    pad(c('end', 0), 'Em', 3., .7); pad(c('end', 1), 'Am', 3., .7); note('bass', c('end', 1, 1), 'D2', 44, 1.6); bossa(c('end', 2) - .1, e('end', 2) + .4, ('G', 'C', 'D7', 'G'), .7, .42); a = P('end', 'milk') + .5; horn(a, [('G4', 1), ('B4', 1), ('D5', 2), ('E5', 1), ('D5', 1), ('G5', 4)], .20, 60); [note('rhodes', a + 1.2, k, 46, 2.4) for k in C['G'][1:]]; note('bass', a + 1.2, 'G2', 60, 2.4)
PROG = dict(bass=(32, -.05, -22), rhodes=(4, -.2, -27), trumpet=(59, .25, -24), vibes=(11, .3, -27), flute=(73, .3, -29), pizz=(45, -.3, -28))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the kitchen
R = np.random.default_rng(21); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def crunch(): return sum(np.pad(bp(rnd(.09), 500, 5200) * np.exp(-tt(.09) * r) * g, (int(a * SR), int(.5 * SR) - int(a * SR)))[:int(.55 * SR)] for a, r, g in ((0, 60, 1.), (.035, 90, .8), (.08, 70, .7), (.15, 110, .4), (.24, 120, .3)))
def pat(): return (np.sin(2 * np.pi * (88 + 30 * np.exp(-tt(.3) * 40)) * tt(.3)) + .3 * bp(rnd(.3), 200, 1500)) * np.exp(-tt(.3) * 24)
def beep(d=.42): t = tt(d); return (np.sin(2 * np.pi * 3135.96 * t) + .18 * np.sin(2 * np.pi * 2 * 3135.96 * t)) * np.clip(t / .004, 0, 1) * np.clip((d - t) / .01, 0, 1)
def shutter(): return bp(rnd(.12), 400, 3500) * np.exp(-tt(.12) * 90) + np.pad(bp(rnd(.06), 500, 3000) * np.exp(-tt(.06) * 120) * .7, (int(.05 * SR), 0))[:int(.12 * SR)]
def drip(f=700): t = tt(.18); return np.sin(2 * np.pi * (f * t + 900 * t * t)) * np.exp(-t * 26)
def clink(): t = tt(.6); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k, a in ((1810, 9, 1.), (2930, 14, .5), (690, 18, .5)))
def laugh(K):
    d = .13 * len(K) + .05; t = tt(d); f = np.interp(t, np.linspace(0, d, len(K)), K); y = 2 * ((np.cumsum(f) / SR) % 1) - 1; return fade(bp(y, 250, 2200) * (.6 + .4 * np.sin(2 * np.pi * 7 * t)), .012, .06)
def kitchen():
    n = L + 3 * SR; o = np.zeros((2, n)); hi = np.zeros((2, n)); k = np.arange(n) / SR
    def put(x, t, g, p=0., to=None): to = o if to is None else to; i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g, p)[:, :n - i]; to[:, i:i + y.shape[1]] += y
    hum = np.stack([bp(R.normal(0, 1, n), 60, 420) for _ in range(2)]); hum = hum / rms(hum) * db(-52); hum += np.sin(2 * np.pi * 98 * k) * db(-56) * (1 + .3 * np.sin(k * .7)); o += hum          # a refrigerator, two octaves below the band's G
    for s in TL['S'][1:]: put(shutter(), s.start - .02, .045, .1)                                      # the camera closes its shutter for a moment, as they do, whenever it looks at something new
    s = T['cold']; p = plan('cold'); put(shutter(), p['cut'] - .02, .045); put(crunch(), p['bite'] - .3, .24, .15); put(pat(), p['take'] - .1, .05, .1)
    from look import letters
    for a, _ in letters(720, 300): put(pat(), T['title'].start + a, .055, -.2)
    p = plan('gate'); a0 = T['gate'].start
    for a, b, g in ((p['open1'], p['shut1'], .050), (p['open2'], p['hot2'] + 2.4, .050)):
        q = a0 + a
        while q < a0 + b: [put(beep(.16), q + .26 * j, g * (.45 if T['gate'].c(2) + a0 < q < a0 + T['gate'].e(2) or q > a0 + p['hot2'] - 1.5 else 1.), .2, hi) for j in range(3) if q + .26 * j < a0 + b]; q += 1.45
        put(pat(), a0 + a, .12); put(pat(), a0 + a + .10, .07)
    p = plan('found'); a0 = T['found'].start; [put(drip(620 + 60 * i), a0 + a - .06, .06) for i, a in enumerate((*p['try_'], p['lit'] - .1))]
    p = plan('bird'); a0 = T['bird'].start; [put(crunch(), a0 + a + .08, .07, -.3) for a in p['peck']]; [put(drip(400 + 30 * i), a0 + p['fall'] + .13 * i + .45, .022, .1) for i in range(9)]; [put(pat(), a0 + p['mouse'] + .09 * i, .018, .5 - .05 * i) for i in range(12)]; [put(crunch(), a0 + p['mouse'] + 1.3 + .45 * i, .022, 0.) for i in range(6)]
    p = plan('help'); a0 = T['help'].start; [put(clink(), a0 + a, .045, -.6 + .2 * i) for i, a in enumerate(p['drink'])]; [put(clink(), a0 + a + .9, .05, .2) for a in (p['milk'], p['milk'] + .12, p['cherry'])]
    a = T['mint'].start + T['mint'].c(1) - .5
    while a < T['mint'].end - 1.4: x = bp(rnd(1.3), 300, 2400) * np.sin(np.pi * tt(1.3) / 1.3) ** 1.4; put(x, a, .035, .3); a += 3.4
    p = plan('taste'); a0 = T['taste'].start; put(pat(), a0 + p['take'], .05); put(crunch(), a0 + p['bite'], .26); r = p['reads'][1]
    while a0 + r < T['taste'].end - .7: [put(beep(.16), a0 + r + 1.2 + .26 * j, .040, .2, hi) for j in range(3) if a0 + r + 1.2 + .26 * j < T['taste'].end - .1]; r += 1.45
    p = plan('again'); [put(pat(), T['again'].start + a, .05, -.4 + .2 * i) for i, a in enumerate(p['grab'])]; [put(crunch(), T['again'].start + a + 1.3, .05, .3) for a in p['grab'][:-1]]
    p = plan('face'); a0 = T['face'].start; [put(drip(500 + 90 * (i % 4)), a0 + p['sweat'] + 1.2 + .8 * i, .022, -.3 + .1 * i) for i in range(7)]
    put(clink(), P('end', 'milk') + 1.5, .09, .3)
    for t, K in CU: put(laugh(K), t, .085, .35)
    q = np.zeros(n)
    for t, v in SH: i = int((t + .012 * R.uniform(-1, 1)) * SR); x = bp(rnd(.07), 1500, 4200) * np.sin(np.pi * tt(.07) / .07) ** 2 * v * .012; q[i:i + len(x)] += x[:max(n - i, 0)]
    o += pan(q, .4); o = np.stack([flt(x, 4200, 'low', 2) for x in o]); o = o + hi; return (o + room(o, .5, 180, 4500, 3) * .18)[:, :L]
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
    NOTE.update(Bb=10, Eb=3); music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .35, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = kitchen(); m = sum(j)
    m = np.stack([flt(x, 4200, 'low', 2) for x in m]); m = m + room(m, .8, 180, 4000, 5) * .22; d = duck(v, .65); x = m * d + n * (.55 + .45 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); master(x)

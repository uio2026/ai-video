"""The sound: a house at a quarter past seven, and a string quartet that behaves like a court. It sits down, turns its pages, and has fewer notes each week.

Everything that can be heard happens where scenes.plan() says that it happens: the door, the shoes, the letterbox, the kettle, the car.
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
# the court, in G minor: first violin, second violin, viola, cello
CH = dict(Gm=('G5', 'D5', 'Bb4', 'G2'), D7=('F#5', 'C5', 'A4', 'D3'), Eb=('G5', 'Eb5', 'Bb4', 'Eb3'), Cm=('Eb5', 'C5', 'G4', 'C3'), A7=('G5', 'C#5', 'E4', 'A2'), Bb=('F5', 'D5', 'Bb4', 'Bb2'), F=('F5', 'C5', 'A4', 'F2'), G=('G5', 'D5', 'B4', 'G2'), D=('F#5', 'D5', 'A4', 'D3'), C=('G5', 'E5', 'C5', 'C3'), Em=('G5', 'E5', 'B4', 'E3'), Am=('E5', 'C5', 'A4', 'A2'), GB=('G5', 'D5', 'G4', 'B2'))
NOTE.update(Bb=10, Eb=3); WHO = ('violin', 'second', 'viola', 'cello')
def chord(t, name, l, v=52, who=WHO):
    for w, k in zip(WHO, CH[name]):
        if w in who: note(w, t, k, v * (1.1 if w == 'violin' else .9), l)
def pomp(t, names, beat=.62, v=54, dotted=True, who=WHO):
    """The entrance of the court: dotted chords, as in a French overture."""
    for i, nm in enumerate(names):
        a = t + i * 2 * beat; chord(a, nm, beat * 1.35, v, who)
        if dotted: chord(a + 1.5 * beat, nm, beat * .42, v * .8, who)
def pluck(t, names, beat=.42, v=46, who=WHO, n=4):
    """Sceptical plucking under a speech: the bass on the beat, the others after it."""
    for i, nm in enumerate(names):
        for j in range(n // 2): a = t + (i * n + j * 2) * beat; k = CH[nm]; 'cello' in who and note('pcello', a, k[3], v * 1.1, .3); [note('pizz', a + beat, k[q], v * (.8 - .1 * q), .2) for q in range(1, 3) if WHO[q] in who]
def fall(t, keys, beat=.13, v=50, w='violin'): [note(w, t + i * beat, k, v + 2 * i, beat * 1.1) for i, k in enumerate(keys)]
def tune(t, rows, beat, v=46):
    """Rows of (instrument, [(key, beats), ...])."""
    for w, r in rows:
        a = t
        for k, b in r:
            if k: note(w, a, k, v, b * beat * 1.03)
            a += b * beat
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end
    pomp(c('d1', 0) - 1.0, ('Gm',), .5, 60); pluck(c('d1', 1) + .1, ('Gm', 'Cm', 'D7', 'Gm', 'Eb', 'A7'), .40); chord(c('d1', 2, 1), 'Eb', 2.2, 40); chord(c('d1', 2, 1) + 2.3, 'D7', 1.6, 40)
    a = s('title') + .35; pomp(a, ('Gm', 'D7', 'Gm', 'Cm'), .40, 66); fall(a + 3.05, ('G5', 'A5', 'Bb5', 'C6', 'D6'), .07, 60); chord(a + 3.5, 'D7', .5, 66); chord(a + 4.05, 'Gm', 1.1, 70)
    pluck(s('d2') + .3, ('Gm', 'D7'), .40, 44); pluck(c('d5', 0), ('Cm', 'Gm', 'Eb', 'D7', 'Gm', 'Cm', 'D7'), .42, 44); chord(c('d5', 1), 'Gm', 2.4, 36, ('viola', 'cello')); pluck(c('d8', 0), ('Eb', 'Cm', 'Gm', 'D7'), .42, 42); chord(c('d8', 1), 'A7', 1.4, 40); chord(c('d8', 1, 1), 'D7', 2.0, 40); pluck(c('d8', 2), ('Gm', 'Cm', 'Eb', 'D7', 'Gm'), .42, 42)
    pomp(c('d12', 0, 1) - .2, ('Bb', 'F', 'Gm', 'D7'), .46, 58); pluck(c('d16', 0), ('Gm', 'A7'), .42, 44); note('viola', c('d16', 0, 1) + .9, 'F#4', 44, .25); note('viola', c('d16', 0, 1) + 1.2, 'G4', 40, .7); note('pcello', e('d16', 1) + .25, 'G2', 56, .5)
    pomp(c('d21', 0) - .9, ('Gm', 'Cm', 'D7', 'Gm', 'Eb', 'Cm'), .60, 58); chord(c('d21', 1), 'A7', 1.8, 44); chord(c('d21', 1, 1), 'D7', 2.4, 44); chord(c('d21', 2) + .7, 'Gm', 1.1, 66); pluck(c('d21', 4) + .1, ('Cm', 'Gm', 'Eb', 'Cm', 'D7', 'Gm'), .44, 36, ('viola', 'cello', 'second')); chord(c('d21', 6), 'Eb', 3., 34, ('viola', 'cello')); note('cello', c('d21', 7), 'D3', 40, 2.6)
    # the best day of his life: a waltz, very sorry indeed
    a = c('d30', 2) - .1; b = .30; tune(a, [('violin', [('D5', 2), ('G5', 1), ('B5', 2), ('A5', 1), ('G5', 2), ('E5', 1), ('D5', 3), ('E5', 2), ('A5', 1), ('C6', 2), ('B5', 1), ('A5', 2), ('F#5', 1), ('G5', 3), ('B5', 2), ('D6', 1), ('D6', 2), ('C6', 1), ('A5', 2), ('C6', 1), ('B5', 3)])], b, 54); [(note('pcello', a + i * 3 * b, CH[nm][3], 54, .4), note('pizz', a + (i * 3 + 1) * b, CH[nm][2], 40, .2), note('pizz', a + (i * 3 + 2) * b, CH[nm][1], 38, .2)) for i, nm in enumerate(('G', 'G', 'C', 'G', 'Am', 'Am', 'D', 'G', 'G', 'C', 'D', 'G', 'G', 'D')) if a + i * 3 * b < P('d30', 'drop') - .2]
    chord(c('d30', 6), 'Em', 3., 32, ('viola', 'cello')); chord(c('d30', 6, 1), 'Cm', 3., 30, ('viola', 'cello')); chord(c('d30', 7), 'G', 2.6, 34, ('second', 'viola', 'cello')); note('cello', c('d30', 8), 'D3', 36, 4.)
    # from here on somebody is missing each time
    pluck(s('d34') + .2, ('Gm',), .40, 42, ('second', 'viola', 'cello')); pluck(s('d38') + .2, ('Gm',), .40, 40, ('viola', 'cello')); pluck(s('d41') + .2, ('Cm',), .42, 38, ('viola', 'cello')); note('pcello', s('d45') + .3, 'D3', 44, .4); note('pcello', e('d45', 0) + .2, 'G2', 44, .4)
    chord(s('d49') + .4, 'G', 5.6, 30, ('viola', 'cello')); note('violin', c('d49', 0) + .3, 'D6', 26, 4.); note('pcello', s('d53') + .4, 'D3', 40, .4); note('pcello', s('d57') + .3, 'D3', 36, .4); note('pizz', s('d61') + .1, 'D4', 40, .2)
    a = c('d66', 1) + .1; [chord(a + i * 3.6, nm, 3.7, 27, ('viola', 'cello')) for i, nm in enumerate(('GB', 'C', 'Am', 'D', 'GB', 'Em')) if a + i * 3.6 < c('d66', 4) - 2]; chord(c('d66', 4), 'C', 3.6, 28, ('second', 'viola', 'cello')); chord(c('d66', 4, 1), 'D', 3., 28, ('second', 'viola', 'cello')); note('cello', c('d66', 5), 'G2', 34, 9.); note('viola', c('d66', 5, 1), 'D4', 30, 5.)
    # the door opens
    o = P('sun', 'open'); q = 1.05; tune(o + .15, [('violin', [('D5', 1), ('G5', 1), ('B5', 2), ('A5', 1), ('G5', 1), ('E6', 3), ('D6', 1), ('B5', 2), ('C6', 1), ('B5', 1), ('A5', 2), ('G5', 4)]), ('second', [('B4', 2), ('D5', 2), ('C5', 2), ('C5', 2), ('B4', 2), ('G5', 2), ('E5', 2), ('F#5', 2), ('B4', 4)]), ('viola', [('G4', 4), ('E4', 2), ('G4', 2), ('G4', 2), ('E4', 2), ('C5', 2), ('C5', 2), ('D4', 4)]), ('cello', [('G2', 4), ('C3', 4), ('B2', 2), ('E3', 2), ('A2', 2), ('D3', 2), ('G2', 4)])], .62 * q, 46)
    pomp(e('end', 2) + .15, ('Gm',), .30, 50); chord(e('end', 2) + .95, 'D7', .9, 54)
PROG = dict(violin=(40, -.45, -24), second=(40, -.18, -27), viola=(41, .20, -26), cello=(42, .45, -24), pizz=(45, -.1, -27), pcello=(45, .40, -25))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the house
R = np.random.default_rng(66); rnd = lambda d: R.normal(0, 1, len(tt(d)))
ring = lambda d, *F: sum(a * np.sin(2 * np.pi * f * tt(d) + i) * np.exp(-tt(d) * k) for i, (f, k, a) in enumerate(F))
def thud(): return ring(1.1, (58, 9, 1.), (91, 13, .7), (147, 22, .4), (236, 30, .25)) + bp(rnd(1.1), 90, 900) * np.exp(-tt(1.1) * 32) * .8 + .10 * bp(rnd(1.1), 2500, 6000) * np.exp(-((tt(1.1) - .10) / .03) ** 2) + .12 * bp(rnd(1.1), 300, 1600) * np.exp(-((tt(1.1) - .16) / .05) ** 2)          # wood, then the glass that rattles in it
def latch(g=1.): return ring(.25, (2300, 60, .5), (3900, 80, .4), (820, 45, .5)) + bp(rnd(.25), 1200, 7000) * np.exp(-tt(.25) * 120) * g
def click(): return ring(.12, (1500, 90, .6), (3300, 140, .4)) + bp(rnd(.12), 900, 8000) * np.exp(-tt(.12) * 260)
def creak(d=.45): t = tt(d); f = 330 + 240 * t / d + 40 * np.sin(t * 31); x = np.sign(np.sin(2 * np.pi * np.cumsum(f * .22) / SR)) * (.4 + .6 * np.abs(np.sin(t * 47))); return fade(bp(x, 500, 2600) + .4 * bp(x, 900, 1300), .05, .12)
def laces(d=1.2):
    o = np.zeros(int(d * SR))
    for a, l in ((.0, .22), (.30, .16), (.52, .26), (.86, .20)): x = bp(rnd(l), 1800, 7500) * np.sin(np.pi * tt(l) / l) ** 1.5 * (.6 + .4 * np.sin(tt(l) * 160)); i = int(a * SR); x = x[:max(len(o) - i, 0)]; o[i:i + len(x)] += x
    return o
def step(g=1.): return bp(rnd(.22), 70, 700) * np.exp(-tt(.22) * 34) + .25 * bp(rnd(.22), 1500, 5000) * np.exp(-tt(.22) * 55) * g
def flapdown(): return ring(.5, (640, 18, .5), (1180, 22, .4), (2050, 28, .4), (3300, 34, .25)) + bp(rnd(.5), 800, 6000) * np.exp(-tt(.5) * 70) * .7
def paper(): return bp(rnd(.35), 1500, 9000) * np.exp(-((tt(.35) - .03) / .03) ** 2) * .8 + bp(rnd(.35), 120, 600) * np.exp(-tt(.35) * 60)
def alarm(d): t = tt(d); g = ((t % 1.0) < .5) * ((t % .125) < .07); return flt(np.sign(np.sin(2 * np.pi * 1960 * t)) * g, 4200) * .5
def bird(seed):
    """A blackbird, more or less: a few slow fluted notes and a scribble at the end."""
    Q = np.random.default_rng(seed); o = np.zeros(int(2.4 * SR)); a = 0.
    for i in range(Q.integers(4, 7)): l = Q.uniform(.12, .30); t = tt(l); f = Q.uniform(1700, 2700); y = np.sin(2 * np.pi * (f * t + Q.uniform(-500, 500) * t * t / l) + 1.5 * np.sin(2 * np.pi * Q.uniform(15, 40) * t)) * np.sin(np.pi * t / l) ** .7; k = int(a * SR); o[k:k + len(y)] += y; a += l + Q.uniform(.02, .10)
    l = .35; t = tt(l); y = np.sin(2 * np.pi * 4800 * t + 60 * np.sin(2 * np.pi * 24 * t)) * np.sin(np.pi * t / l) * .4; k = int(a * SR); y = y[:len(o) - k]; o[k:k + len(y)] += y; return o
def house():
    n = L + 3 * SR; o = np.zeros((2, n)); k = np.arange(n) / SR
    def put(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g, p)[:, :n - i]; o[:, i:i + y.shape[1]] += y
    def bed(a, b, x, g, fa=.25, fb=.25): i, j = int(a * SR), min(int(b * SR), n); m = j - i; e = np.clip(np.arange(m) / (fa * SR), 0, 1) * np.clip((m - np.arange(m)) / (fb * SR), 0, 1); o[:, i:j] += x[:, :m] * e * g
    two = lambda lo, hi: np.stack([bp(R.normal(0, 1, n), lo, hi) for _ in range(2)]); street, water, hiss = two(60, 380), two(700, 6500), two(300, 2600); street /= rms(street); water /= rms(water); hiss /= rms(hiss); o += street * db(-56)
    for i, a in enumerate(np.arange(.5, DUR, 1.)): put(ring(.05, (2900 if i % 2 else 2500, 160, 1.), (1100, 130, .6)), a, .009 if i % 2 else .011, -.7)                                                       # the clock in the kitchen
    put(alarm(2.0), .1, .035, -.75); put(click(), 2.05, .05, -.7); put(click(), 2.28, .06, -.6)
    for s in TL['S']:
        p = plan(s.id); a = s.start
        if s.id in ('d3', 'd34'):
            bed(a, s.end, water, db(-37 if s.id == 'd3' else -39), .3, .3); [put(bp(rnd(.05), 900, 5000) * np.exp(-tt(.05) * 160), t, R.uniform(.004, .022), R.uniform(-.5, .3)) for t in R.uniform(a, s.end, int(26 * s.dur))]
        if p['kettle']:
            f, c = p['kettle']; g = np.clip((k - a - f) / 2., 0, 1) * (k < a + (c or s.dur)); m = (k >= a + f) & (k < a + (c or s.dur) + .8); g = np.where(k < a + (c or s.dur), g, np.exp(-np.maximum(k - a - (c or s.dur), 0) * 6)); o[:, m] += (hiss * g)[:, m] * db(-45) * np.array([[1.25], [.45]])
            if c: put(click(), a + c, .085, -.6)
        for x0, d, way in p['cars']: u = np.clip((k - a - x0 + .4) / (d + .8), 0, 1); e = np.sin(np.pi * u) ** 2.2; m = e > 0; q = np.clip((u * 2 - 1) * way, -1, 1); o[:, m] += ((street * db(-31) + water * db(-47)) * e * np.stack([np.sqrt(.5 - .45 * q), np.sqrt(.5 + .45 * q)]) * 1.3)[:, m]
        if p.get('lace'): put(laces(1.0 if s.id not in ('d66',) else .5), a + p['lace'], .035, .35); [put(step(), a + p['off'] - .30 + j * .24, .05, .2 - .2 * j) for j in range(2)]
        if p.get('off'): put(click(), a + p['off'], .05, -.55)
        if p.get('go'): put(latch(), a + p['go'] + .02, .07, -.05); put(creak(), a + p['go'] + .08, .018, -.2); bed(a + p['go'], a + p['shut'], street * 1. + (water * .35 if s.id in ('d3', 'd34') else 0), db(-36), .08, .05)
        if p.get('shut'): put(thud(), a + p['shut'] - .02, .30, -.12); put(latch(), a + p['shut'] + .03, .05, -.05); [put(step(.4), a + p['shut'] + .35 + .46 * j, .022 * .72 ** j, -.15) for j in range(5)]
        if p.get('drop'): put(flapdown(), a + p['drop'] + .02, .09, -.15); put(paper(), a + p['drop'] + .53, .07, -.15); put(flapdown(), a + p['drop'] + .34, .05, -.15)
        if p.get('open'): q = a + p['open']; put(latch(), q - .10, .07, -.05); put(creak(.7), q + .02, .022, -.2); bed(q, DUR + 1, street, db(-41), .5, .5); [put(step(), q + 1.3 + .42 * j, .05, -.2 + .1 * j) for j in range(4)]; put(laces(.7), T['end'].start - .2, .03, .3); put(step(), T['end'].start + .45, .06, .3); put(step(), T['end'].start + .72, .05, .35)
    for i, (d, g) in enumerate((('d38', .004), ('d45', .007), ('d49', .014), ('d53', .010), ('d57', .012), ('d61', .010))): put(flt(bird(i), 5000), T[d].start + .5, g, .5)
    a = T['d66'].start + 2.8; i = 0
    while a < DUR - 3: put(flt(bird(10 + i), 5000 if a < P('sun', 'open') else 9000), a, .010 if a < P('sun', 'open') else .030, .55 if i % 3 else -.5); a += R.uniform(3.4, 7.5); i += 1
    wet = room(o, .55, 180, 5200, 3) * .22; return (o + wet)[:, :L]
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
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .5, 220, 5000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = house(); m = sum(j)
    m = m * .8 + room(m, 1.5, 200, 5500, 5) * .32; d = duck(v, .65); x = m * d + n * (.6 + .4 * d) + np.stack([v, v]) + hall * .08
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); master(x)

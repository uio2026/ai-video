"""The sound: paper, scissors, a pencil, clay, one fire, and a small band.

Up to the moment when the signs begin to speak, the clarinet and the others play in keys that lie a half-step apart. The first word that can be read
brings them together. After that the narrator hopes for poetry each time, with a harp, and a bassoon knows better.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
from scenes import plan
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}; P = lambda i, k: (lambda v: [T[i].start + x for x in v] if isinstance(v, list) else T[i].start + v)(plan(i)[k])
def note(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), midi(k), int(np.clip(v, 1, 120)), float(l)))
C = dict(D=(38, 57, 62, 66, 69), G=(43, 55, 62, 67, 71), A=(45, 57, 61, 64, 69), Bm=(47, 54, 59, 62, 66), Em=(40, 55, 59, 64, 67), F=(41, 57, 60, 65, 69), Dm=(38, 57, 62, 65, 69), Gm=(43, 58, 62, 67, 70), Eb=(39, 58, 63, 67, 70), Ab=(44, 56, 60, 63, 68), Bb=(46, 58, 62, 65, 70), Cm=(48, 55, 60, 63, 67), Fsm=(42, 57, 61, 66, 69))
def walk(a, b, names, beat=.46, v=1., off=0, keys=True):
    """Plucked bass and short chords, one name for each four beats."""
    n = max(int((b - a) / beat), 1)
    for i in range(n):
        q = C[names[(i // 4) % len(names)]]; t = a + i * beat; note('bass', t, q[0] + (0, 7, 12, 7)[i % 4] - (12 if q[0] + (0, 7, 12, 7)[i % 4] > 52 else 0) + off, 60 * v, beat * .8)
        if keys and i % 4 in (1, 3): [note('pizz', t, k + off, 42 * v, .12) for k in q[2:]]
def line(layer, t, K, beat=.23, v=58, off=0):
    for k, b in K:
        if k: note(layer, t, midi(k) + off, v, b * beat * .94)
        t += b * beat
    return t
ASK = [('A4', 2), ('D5', 1), ('F5', 1), ('E5', 2), ('C#5', 1), ('D5', 3)]; ASK2 = [('D5', 1), ('E5', 1), ('F5', 2), ('A5', 1), ('G#5', 1), ('A5', 4)]; TUNE = [('A4', 2), ('D5', 1), ('F#5', 1), ('E5', 2), ('C#5', 1), ('D5', 3), (None, 2), ('B4', 2), ('E5', 1), ('G5', 1), ('F#5', 2), ('D5', 1), ('E5', 3)]
def pad(t, name, l, v=1., off=0): [note('strings', t, k + off, 40 * v, l) for k in C[name][1:]]; note('cello', t, C[name][0] + off, 46 * v, l)
def harp(t, name, up=True, v=1., n=9, step=.075): K = sorted(C[name][1:] + tuple(k + 12 for k in C[name][1:]) + tuple(k + 24 for k in C[name][1:3])); K = K if up else K[::-1]; [note('harp', t + step * i, k, (40 + 2 * i) * v, 1.6) for i, k in enumerate(K[:n])]
def fagott(t, v=70): line('bassoon', t, [('D3', 1), ('A2', 1), ('D2', 3)], .19, v)
TAPS = []
def typing(a, b, seed=0, rate=.115, v=1.):
    R = np.random.default_rng(seed); t = a
    while t < b: R.random() < .74 and TAPS.append((t, v * R.uniform(.6, 1.))); t += rate
def music():
    c = lambda i, l, k=0: T[i].start + T[i].c(l, k); e = lambda i, l: T[i].start + T[i].e(l); s = lambda i: T[i].start; z = lambda i: T[i].end
    for i, t in enumerate(P('hook', 'land')): note('celesta', t + .5, ('D5', 'F5', 'A5')[i], 56, 1.8)
    line('clarinet', c('hook', 0, 1) + .3, ASK, .30, 46, 1); pad(c('hook', 1), 'Dm', 3.4, .7); line('clarinet', c('hook', 1, 1) + 1.2, ASK2[:5], .22, 44, 1)
    a = s('title') + .2; walk(a, z('title') + .1, ('Dm', 'Gm', 'A', 'Dm'), .27, 1.1); line('clarinet', a + .27 * 4, ASK + ASK2, .20, 72, 0); typing(a, a + 2.2, 1); note('bell', a + 2.35, 'A6', 66, 1.2)
    pad(c('fire', 0), 'Dm', 4.6, .8); pad(c('fire', 0) + 4.6, 'Bb', max(P('fire', 'burn') - c('fire', 0) - 4.8, 1.), .75); b = P('fire', 'burn'); [note('strings', b + .13 * i, 45 + (i % 2) + i // 4, 40 + 2 * i, .12) for i in range(20)]; pad(P('fire', 'baked'), 'Gm', 2.6, .9); walk(c('fire', 2) - .1, P('fire', 'go') - .1, ('Dm', 'Gm', 'Eb', 'A'), .42, .8); line('clarinet', P('fire', 'go'), [('A5', 1), ('G#5', 1), ('G5', 1), ('F#5', 1), ('F5', 1), ('E5', 1), ('Eb5', 1), ('D5', 3)], .115, 62); note('bass', P('fire', 'go') + 1.3, 'D2', 66, .4)
    a = c('desk', 0); walk(a, c('desk', 2) - .1, ('Dm', 'Dm', 'Gm', 'A', 'Bb', 'Gm', 'A', 'Dm'), .46, .72); [line('clarinet', a + 3.7 * i + 1.8, (ASK, ASK2)[i % 2], .23, 42, 1) for i in range(int((c('desk', 2) - a - 3) / 3.7))]
    walk(c('desk', 2), P('desk', 'boxes') - .1, ('Bb', 'Eb', 'Gm', 'A'), .42, .8); b = P('desk', 'boxes'); [pad(b + 2.2 * i, nm, 2.3, 1.) for i, nm in enumerate(('Dm', 'Bb', 'Gm', 'A')) if b + 2.2 * i < P('desk', 'guess')[0] - .5]; [harp(b + 2.2 * i + .1, nm, True, .75, 8, .11) for i, nm in enumerate(('Dm', 'Bb', 'Gm')) if b + 2.2 * i < P('desk', 'guess')[0] - 1]
    for i, t in enumerate(P('desk', 'guess')): line('clarinet', t + .35, [(('A4', 'B4', 'C#5')[i], 1), (('E5', 'F#5', 'G#5')[i], 2)], .16, 60, i); note('pizz', t + .4, 50 + i, 60, .1)
    pad(P('desk', 'away') + .5, 'Dm', 3.4, .7); note('celesta', P('desk', 'one') + .7, 'D6', 46, 2.); walk(c('desk', 4, 1) + 1.0, z('desk'), ('Dm', 'Gm'), .5, .6)
    for i, t in enumerate(P('turn', 'a')): note('celesta', t + .5, ('A5', 'G5', 'D5')[i], 52, 1.4)
    for i, t in enumerate(P('turn', 'b')): note('celesta', t + .5, ('Bb5', 'Ab5', 'Eb5')[i], 52, 1.4)
    a = c('turn', 1) - .1; walk(a, P('turn', 'b')[0] - .1, ('Dm', 'Gm'), .5, .6); a = c('turn', 2, 1) - .1; walk(a, z('turn'), ('Eb', 'Eb', 'Ab', 'Dm', 'Gm', 'A'), .48, .62); line('clarinet', c('turn', 3) + 1., ASK, .25, 40, 1)
    walk(c('pair', 0) - .1, P('pair', 'clear'), ('F', 'Bb', 'Cm', 'F'), .44, .66); line('clarinet', c('pair', 0) + .6, [('C5', 1), ('A4', 1), ('C5', 1), ('F5', 3), (None, 2), ('C5', 1), ('A4', 1), ('C5', 1), ('E5', 3)], .22, 44)
    for k, nm in (('click', 'Bb'), ('click2', 'Gm')): t = P('pair', k) + .42; [note('celesta', t, q + 12, 54, 1.6) for q in C[nm][2:4]]; note('bass', t, C[nm][0], 62, .6)
    t = P('pair', 'join') + .68; [note('celesta', t, q + 12, 58, 2.4) for q in C['F'][1:]]; pad(t, 'F', 3.6, .8); walk(c('pair', 1) + .2, P('pair', 'click') - .1, ('Dm', 'Gm'), .46, .55); walk(P('pair', 'click2') + 1., t - .5, ('Gm', 'A', 'Dm'), .46, .55)
    for i, x in enumerate(P('grid', 'rest')): note('celesta', x + .55, ('A5', 'C6', 'Bb5', 'D6', 'C6', 'F6')[i], 50, 1.4)
    a = P('grid', 'rest')[-1] + .8; walk(a, P('grid', 'wave') - .2, ('Bb', 'Gm'), .46, .6); w = P('grid', 'wave'); [note('celesta', w + .12 * i + .2, k, 46, 1.2) for i, k in enumerate((77, 81, 84, 86, 89, 72, 76, 77, 81, 84))]; pad(w + .4, 'F', 2.6, .8); d = P('grid', 'dim'); note('clarinet', c('grid', 2) - .2, 'D5', 34, 2.4); note('clarinet', d + .9, 'A4', 30, 3.2); note('cello', d + 1.2, 'D2', 36, 3.6)
    a = c('guess', 0) - .1; walk(a, P('guess', 'clear'), ('Dm', 'Gm', 'Eb', 'A', 'Dm', 'Bb', 'Gm', 'A'), .40, .8); [line('clarinet', a + 3.2 * i + 1., (ASK, ASK2)[i % 2], .20, 46, 1) for i in range(4)]; [note('pizz', x + .45, 57 + (i * 5) % 13, 44, .1) for i, x in enumerate(P('guess', 'more'))]
    note('celesta', P('guess', 'a2') + .1, 'A5', 54, 2.); note('celesta', P('guess', 'ni2') + .1, 'B5', 54, 2.); pad(c('guess', 2), 'A', 4.4, .55); pad(c('guess', 3), 'Em', 4.6, .6)
    w = P('guess', 'word'); [note('celesta', w + .30 * i, k, 60, 2.2) for i, k in enumerate(('A5', 'D6', 'E6', 'F#6'))]; harp(w + 1.2, 'D', True, 1.1); pad(w + 1.2, 'D', 3.2, 1.); line('clarinet', w + 1.5, TUNE[:6], .26, 60)          # here everybody has found the same key
    for k, nm in (('no', 'G'), ('so2', 'A'), ('si', 'Bm'), ('mi2', 'Em'), ('mo', 'A')): t = P('guess', k); [note('celesta', t, q + 12, 54, 1.6) for q in C[nm][2:5]]; note('bass', t, C[nm][0], 58, .7)
    a = c('guess', 6) + 1.6; pad(a, 'D', z('guess') - a + .3, .9); line('clarinet', a, TUNE[6:], .2, 50)
    for i, t in enumerate(P('read', 'land')): note('celesta', t + .5, ('D5', 'F#5', 'A5')[i], 56, 1.8)
    pad(c('read', 1) - .1, 'Bm', 3.0, .7); pad(c('read', 1, 1), 'Em', 2.6, .7); a = P('read', 'name'); harp(a - .1, 'D', True, 1.2, 10); pad(a, 'D', 3.0, 1.2); line('clarinet', a + .5, TUNE[:6], .24, 66); walk(P('read', 'tab'), z('read'), ('G', 'D', 'Em', 'A', 'D', 'Bm', 'G', 'A'), .42, .75); line('oboe', P('read', 'tab') + 1.6, TUNE, .24, 48); line('clarinet', P('read', 'bbc') + 1.4, TUNE[7:], .22, 46)
    n = P('sheep', 'n'); harp(c('sheep', 0, 1) - .1, 'G', True, .9); line('oboe', c('sheep', 0, 1) + .8, [('B4', 1), ('D5', 1), ('G5', 3), ('F#5', 1), ('E5', 3)], .24, 46); pad(c('sheep', 0, 1), 'G', 3.0, .8); [note('celesta', P('sheep', 'pa') + .3 * i + .4, k, 48, 1.4) for i, k in enumerate(('D5', 'F#5', 'A5'))]; fagott(e('sheep', 1) + .1); fagott(e('sheep', 2) + .15, 62)
    walk(c('sheep', 3) - .1, e('sheep', 3), ('D', 'G', 'A', 'D'), .44, .7); fagott(e('sheep', 3) + .1); harp(P('sheep', 'second') + .1, 'Bm', True, 1.1, 10, .09); pad(P('sheep', 'second') + .1, 'Bm', 2.4, .9); line('violin', P('sheep', 'second') + .3, [('F#5', 2), ('B5', 3), ('A5', 1), ('G5', 2)], .24, 48); fagott(e('sheep', 4) + .1, 76); harp(c('sheep', 5), 'Em', True, .7, 7); pad(c('sheep', 5), 'Em', 3.4, .7); line('bassoon', e('sheep', 5) - .1, [('D3', 1), ('A2', 1), ('D2', 1), ('A2', 1), ('D2', 3)], .16, 74)
    a = P('sheep', 'all'); [pad(a + 2.2 * i, nm, 2.3, 1.05) for i, nm in enumerate(('D', 'G', 'A', 'D')) if a + 2.2 * i < P('sheep', 'table') - .4]; line('oboe', a + .6, TUNE, .26, 50); a = P('sheep', 'table'); walk(a, z('sheep'), ('G', 'A', 'D', 'D'), .36, .85); typing(a + .1, a + 1.6, 5); note('bell', a + 1.75, 'A6', 60, 1.2); fagott(e('sheep', 7) + .1, 72)
    pad(c('back', 0), 'G', 4.4, .7); [note('celesta', t + .5, k, 56, 2.) for t, k in zip(P('back', 'turn'), (74, 78, 81, 83, 86, 69, 74, 78, 81, 90))]; a = P('back', 'turn')[-1] + .5; harp(a, 'D', True, 1.1, 10); pad(a, 'D', 3.6, 1.1); line('oboe', a + .4, TUNE[:6], .24, 60); fagott(e('back', 0) + 3.6, 66); walk(c('back', 1), z('back'), ('G', 'A', 'D', 'D'), .44, .7)
    a = c('end', 0) - .2; pad(a, 'G', 3.6, .8); pad(a + 3.6, 'Em', max(c('end', 1) - a - 3.6, 1.), .8); pad(c('end', 1), 'A', 2.0, .9); pad(c('end', 1) + 2.0, 'D', 3.2, 1.); line('clarinet', c('end', 0) + .8, TUNE[:6], .36, 40); line('clarinet', c('end', 1) + 1.6, [('F#5', 2), ('E5', 1), ('D5', 5)], .34, 48); walk(c('end', 2), e('end', 2) + .4, ('G', 'A', 'D', 'D'), .40, .75); harp(c('end', 3) + .1, 'G', True, .8, 8); t = e('end', 3) + .15; fagott(t, 70); [note('celesta', t + 1.5, k, 44, 2.) for k in (74, 78, 81)]
PROG = dict(bass=(32, -.05, -22), pizz=(45, .3, -29), clarinet=(71, .25, -24), celesta=(8, -.3, -27), strings=(48, 0., -29), cello=(42, .1, -27), harp=(46, -.35, -26), bassoon=(70, .15, -23), oboe=(68, -.2, -26), violin=(40, -.25, -27), bell=(14, .4, -34))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- the desk
R = np.random.default_rng(12); rnd = lambda d: R.normal(0, 1, len(tt(d)))
def slide(d=.35): t = tt(d); return bp(rnd(d), 1400, 8000) * np.sin(np.pi * t / d) ** 1.3 * (.6 + .4 * np.interp(t, np.linspace(0, d, 14), R.uniform(0, 1, 14)))
def pat(): t = tt(.10); return bp(rnd(.10), 300, 3800) * np.exp(-t * 62) + .5 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 55)
def paper(d=.42): t = tt(d); k = np.interp(t, np.linspace(0, d, 26), R.uniform(0, 1, 26) ** 2); return bp(rnd(d), 900, 9000) * k * np.sin(np.pi * t / d)
def pencil_(d=.42): t = tt(d); return bp(rnd(d), 1800, 6500) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 5.5 * t))) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .05, 0, 1)
def snip(): t = tt(.34); return add(bp(rnd(.34), 2600, 10000) * (np.exp(-((t - .10) / .05) ** 2) + .8 * np.exp(-((t - .22) / .035) ** 2)), np.pad(np.sin(2 * np.pi * 4200 * tt(.10)) * np.exp(-tt(.10) * 60) * .35, (int(.24 * SR), 0)))
def thud(): t = tt(.30); return np.sin(2 * np.pi * (74 * t + 1.2 * (1 - np.exp(-t * 40)))) * np.exp(-t * 17) + .4 * bp(rnd(.30), 200, 2600) * np.exp(-t * 40)
def click(): t = tt(.05); return bp(rnd(.05), 1500, 7000) * np.exp(-t * 130) + .3 * np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 120)
def key(): t = tt(.07); return bp(rnd(.07), 700, 6500) * np.exp(-t * 95) + .4 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 80)
def fire_(d):
    t = tt(d); x = bp(rnd(d), 60, 900) * (.7 + .3 * np.interp(t, np.linspace(0, d, int(d * 9)), R.uniform(0, 1, int(d * 9)))); o = x / rms(x) * .3
    for i in R.integers(0, len(t) - 1200, int(d * 17)): m = int(R.integers(80, 700)); o[i:i + m] += R.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 5)) * R.exponential(.9)
    return o * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7
def tram(): d = 5.; t = tt(d); return bp(rnd(d), 50, 420) * np.sin(np.pi * t / d) ** 2 + .05 * sum(np.pad(np.sin(2 * np.pi * 1320 * tt(.8)) * np.exp(-tt(.8) * 6), (int(a * SR), 0))[:len(t)] if len(np.pad(tt(.8), (int(a * SR), 0))) >= len(t) else np.pad(np.pad(np.sin(2 * np.pi * 1320 * tt(.8)) * np.exp(-tt(.8) * 6), (int(a * SR), 0)), (0, len(t) - int(a * SR) - len(tt(.8)))) for a in (1.6, 1.9))
def baa(d=.75, f=225.):
    """A sheep, very far away: a buzzing voice through two resonances, with a tremble."""
    t = tt(d); ph = 2 * np.pi * np.cumsum(f * (1 + .035 * np.sin(2 * np.pi * 8.5 * t)) * (1.06 - .16 * t / d)) / SR; x = sum(np.sin(k * ph) / k for k in range(1, 22)); y = bp(x, 520, 900) + .8 * bp(x, 1500, 2100) + .15 * x; return fade(y * (.65 + .35 * np.sin(2 * np.pi * 8.5 * t)), .05, .16)
def desk():
    n = L + 2 * SR; o = np.zeros((2, n))
    def put(x, t, g, p=0.): i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g * 1.9, p)[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    air = np.stack([bp(R.normal(0, 1, n), 80, 600) for _ in range(2)]); o += air / rms(air) * db(-58)
    def land(t, d=.55, g=1., p=0.): put(slide(d * .8), t, .045 * g, p); put(pat(), t + d * .72, .10 * g, p)
    [land(t, .55, 1., -.4 + .4 * i) for i, t in enumerate(P('hook', 'land'))]; [land(t, .5, .8, R.uniform(-.6, .6)) for t in P('title', 'land') + P('title', 'zh')]
    b = P('fire', 'burn'); put(fire_(P('fire', 'baked') - b + 2.6), b, .15); [put(thud(), P('fire', 'many') + .05 * k + .35, .055, (k % 5 - 2) * .3) for k in range(15)]; put(slide(1.0), P('fire', 'go'), .12, .5); [put(thud(), P('fire', 'go') + .08 * k + .3, .04, .7) for k in range(9)]
    [land(t, .45, .8, (k % 6 - 2.5) * .22) for k, t in enumerate(P('desk', 'tally'))]; [put(pencil_(.16), t + .55, .020, 0) for t in P('desk', 'tally')[::2]]; put(tram(), T['desk'].start + .5, .085, -.6); put(tram(), T['grid'].start + T['grid'].c(2) + 1.0, .06, .5); land(P('desk', 'card'), .7, 1.2); [put(snip(), t - .1, .15, (-.3, .2, -.1, 0, .3)[k]) for k, t in enumerate(P('desk', 'snip'))]; [put(paper(.4), P('desk', 'turn') + .25 + .08 * k, .05, (k % 5 - 2) * .3) for k in range(10)]
    [land(t) for t in P('desk', 'guess')]; put(slide(.9), P('desk', 'away'), .08); land(P('desk', 'one'), .7)
    [land(t) for k in ('a', 'b') for t in P('turn', k)]; [put(pencil_(.35), P('turn', k) + .28 * i, .05, (-.2, .3)[j]) for j, k in enumerate(('under', 'under2')) for i in range(3)]
    [land(P('pair', k)) for k in ('buo', 'bua', 'word', 'ti', 'to', 'si', 'so')]; [put(click(), P('pair', k) + .42, .14, p) for k, p in (('click', -.2), ('click2', .2))]; put(slide(.6), P('pair', 'join'), .06); put(click(), P('pair', 'join') + .66, .17)
    [land(t, .6) for t in P('grid', 'rest')]; [put(click(), t + .56, .10) for t in P('grid', 'rest')]; land(P('grid', 'print_'))
    land(P('guess', 'etr')); [land(t, .5, .55, R.uniform(-.6, .6)) for t in P('guess', 'more')]; put(slide(.8), P('guess', 'clear'), .09); [land(P('guess', k)) for k in ('a', 'ni', 'mi', 'so')]; [put(pencil_(.42), t, .060, p) for t, p in ((P('guess', 'a2'), -.4), (P('guess', 'ni2'), .1), (P('guess', 'word') + .35, -.1), (P('guess', 'word') + 1., .4), (P('guess', 'no'), 0), (P('guess', 'so2'), -.2), (P('guess', 'si'), -.2), (P('guess', 'mi2'), .2), (P('guess', 'mo'), .2))]
    [land(t) for t in P('read', 'land')]; r = T['read']; [put(pencil_(.42), r.start + r.c(0, 1) + .3 + .5 * k, .055, .2 * k) for k in range(2)]; put(pencil_(.42), P('read', 'ko'), .06, -.3); land(P('read', 'name'), .55, 1.3); put(thud(), P('read', 'tab') + .6, .12); land(P('read', 'bbc'))
    put(thud(), P('sheep', 'first') + .55, .14); [land(P('sheep', 'pa') + .3 * k, .55, .7, -.5) for k in range(3)]; [land(t) for t in P('sheep', 'n')]; [put(thud(), P('sheep', k) + .5, .13) for k in ('second', 'third')]; [put(thud(), P('sheep', 'all') + .06 * k, .022, R.uniform(-.7, .7)) for k in range(14)]; [land(P('sheep', 'table') + .1 * j, .5, .7) for j in range(5)]
    [put(paper(.5), t + .05, .075, (k % 5 - 2) * .3) for k, t in enumerate(P('back', 'turn'))]; [put(pat(), t + .58, .07, (k % 5 - 2) * .3) for k, t in enumerate(P('back', 'turn'))]; b = T['back']; put(baa(), b.start + b.e(0) + 2.9, .026, .35)
    land(P('end', 'file'), .8); put(paper(.5), P('end', 'down') + .7, .07, .1); put(pat(), P('end', 'down') + 1.42, .12, .1); e = T['end']; put(baa(.8, 205.), e.start + e.e(3) + 1.0, .022, -.4)
    for t, v in TAPS: put(key(), t, .045 * v, .35)
    return (o + room(o, .6, 200, 7000, 3) * .16)[:, :L]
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
    NOTE.update(Bb=10, Eb=3, Ab=8); music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .4, 250, 6000, 11)
    with ProcessPoolExecutor(4) as ex: j = ex.map(layer, N.items()); n = desk(); m = sum(j)
    m = m + room(m, 1.1, 180, 6000, 5) * .24; d = duck(v, .52); x = m * d + n * (.6 + .4 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); master(x)

"""The sound: a small band with a tune that begins by knocking three times, and the noises of card, chocolate and locks.

At the beginning nobody answers the knock. The band is silent behind the ninth door, and holds only chords for the farewells. At the end the tune gets its answer.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from band import *
from look import timeline
TL = timeline(); T = TL['by']; DUR = TL['duration']; L = int(round(DUR * SR)); N = {}
def note(layer, t, k, v, l):
    if 0 <= t < DUR: N.setdefault(layer, []).append((float(t), midi(k), int(np.clip(v, 1, 127)), float(l)))
NOTE.update(Bb=10, Eb=3, Ab=8, Db=1)
CH = dict(Dm=(38, 57, 62, 65), Gm=(43, 58, 62, 67), A7=(45, 57, 61, 67), Bb=(46, 58, 62, 65), F=(41, 57, 60, 65), C7=(48, 58, 60, 64), Am=(45, 57, 60, 64), E7=(40, 56, 59, 62), Em=(40, 55, 59, 64), D7=(38, 57, 60, 66), Fm=(41, 56, 60, 65), Csus=(48, 55, 60, 65))
S = lambda i: T[i].start; Z = lambda i: T[i].end; C = lambda i, l, k=0: T[i].start + T[i].c(l, k); E = lambda i, l: T[i].start + T[i].e(l); X = lambda i, l, w, n=0: T[i].start + T[i].w(l, w, n)
SH = []
def walk(a, b, names, v=1., beat=.46, bass=True, pizz=True, shake=True, comp='pizz'):
    """Bass on one and three, plucked chords in between, and something soft that shakes."""
    n = max(int((b - a) / beat), 1); per = max(n / len(names), 1)
    for i in range(n):
        q = CH[names[min(int(i / per), len(names) - 1)]]; t = a + i * beat
        if bass and i % 2 == 0: note('bass', t, q[0] + (7 if i % 4 == 2 else 0), 60 * v, beat * 1.2)
        if pizz and i % 2 == 1: [note(comp, t + .008 * j, k, 44 * v, .12) for j, k in enumerate(q[1:])]
        if pizz and i % 8 == 6: note(comp, t + beat * .5, q[1] + 12, 38 * v, .1)
        if shake: SH.extend((t + j * beat / 2, (.35, .8)[i % 2] * v * (1 if j == 0 else .5)) for j in (0, 1))
def tip(a, b, names, v=1., beat=.30):
    """On tiptoe: one plucked note after the other."""
    n = max(int((b - a) / beat), 1); per = max(n / len(names), 1)
    for i in range(n):
        q = CH[names[min(int(i / per), len(names) - 1)]]
        if i % 8 in (0, 2, 3, 5, 6): note('pizz', a + i * beat, q[1 + (i * 2) % 3] + (12 if i % 8 == 5 else 0), (40 if i % 8 else 48) * v, .1)
        if i % 8 == 0: note('bass', a + i * beat, q[0], 50 * v, beat * 2.5)
def pad(t, nm, l, v=1., lay='strings'): [note(lay, t, k, 40 * v, l) for k in CH[nm][1:]]; note('bass', t, CH[nm][0], 34 * v, l) if lay == 'strings' else None
def line(lay, t, K, beat=.23, v=60):
    for k, b in K:
        if k: note(lay, t, k, v, b * beat * .95)
        t += b * beat
    return t
KNOCK = [('A4', 1), ('A4', 1), ('A4', 1), (None, 1)]
TUNE1 = KNOCK + [('F5', 2), ('E5', 1), ('D5', 1), ('C5', 2), ('A4', 2)]; TUNE2 = [('Bb4', 1), ('Bb4', 1), ('Bb4', 1), (None, 1), ('G5', 2), ('F5', 1), ('E5', 1), ('D5', 2), ('Bb4', 2)]; TUNE3 = KNOCK + [('E5', 2), ('F5', 1), ('G5', 1), ('A5', 3), (None, 1)]; TUNE4 = [('A5', 1), ('A5', 1), ('A5', 1), (None, 1), ('G5', 1), ('F5', 1), ('E5', 1), ('C5', 1), ('D5', 5)]
def theme(t, lay=('celesta',), beat=.23, v=62, parts=(TUNE1, TUNE2, TUNE3, TUNE4), shift=0):
    for p in parts:
        for l_ in lay: line(l_, t, [(None if k is None else midi(k) + shift, b) for k, b in p], beat, v)
        t += sum(b for _, b in p) * beat
    return t
def music():
    # nobody answers
    [note('bass', S('hook') + .3 + 2.4 * i, k, 40, 2.2) for i, k in enumerate((38, 38, 36))]; tip(C('hook', 0), C('hook', 1) - .5, ('Dm', 'Gm', 'A7'), .8); walk(C('hook', 2) + .2, S('title') + .3, ('Dm', 'Bb', 'Gm', 'A7'), .75, .44)
    a = S('title') + .5; walk(a, C('cal', 0) - .1, ('Dm', 'Gm', 'Bb', 'A7', 'Dm'), 1.05, .46); theme(a, ('celesta', 'clarinet'), .23, 66, (TUNE1, TUNE2)); walk(C('cal', 0), Z('cal'), ('Dm', 'F', 'Bb', 'C7', 'F', 'Gm', 'A7', 'Dm'), .62, .46); theme(C('cal', 1, 1) - .2, ('celesta',), .23, 40, (TUNE1,)); [note('celesta', C('cal', 2, 1) + .25 + .32 * i, k, 56, .3) for i, k in enumerate((74, 77, 79, 82))]
    tip(S('locks') + .5, X('locks', 2, 'broken') - .3, ('Dm', 'Gm', 'Dm', 'A7', 'Bb', 'Gm', 'A7'), .85); pad(X('locks', 2, 'broken') + .3, 'Fm', 3.6, .8); walk(X('locks', 3, 'new'), C('locks', 4) - .2, ('F', 'Bb', 'C7', 'F'), .7); tip(C('locks', 4), Z('locks'), ('Dm', 'Gm', 'A7'), .85)
    tip(S('claude') + .4, C('claude', 1) - .1, ('Bb', 'Gm', 'C7'), .8); [note('vibes', C('claude', 1, i) + .1, k, 54, 1.6) for i, k in enumerate((69, 73, 76))]; [note('vibes', C('claude', 1, 2) + 1.2, k, 46, 2.5) for k in (62, 69, 77)]; tip(C('claude', 2) - .4, X('claude', 2, 'refuse') - .1, ('Dm', 'Gm'), .8); pad(X('claude', 2, 'refuse') + .5, 'Em', 3.4, .75); tip(C('claude', 3), Z('claude'), ('Gm', 'A7'), .75)
    walk(S('no') + .2, C('no', 2) - .4, ('Dm', 'Gm', 'A7'), .6, .46, shake=False)
    for l, n in ((2, 0), (2, 1), (3, 0)): t = X('no', l, 'No', n); note('bassoon', t + .10, 'D2', 74, .5); note('bassoon', t + .10, 'A2', 60, .5); [note('pizz', t - 1.3 + .22 * i, 'A4', 50, .1) for i in range(3)]
    y = X('no', 3, 'yes'); [note('celesta', y + .06 * i, k, 60, .8) for i, k in enumerate((74, 78, 81, 86))]; tip(C('no', 4), C('no', 5) - .2, ('Bb', 'Gm', 'Dm', 'A7'), .75); [note('clarinet', X('no', 5, 'pulling') + .15 * i, 62 + 2 * i, 46, .14) for i in range(12)]
    tip(S('horse') + .5, X('horse', 0, 'hidden') - .2, ('Dm', 'Fm'), .7, .34); pad(X('horse', 0, 'hidden'), 'Fm', 3.2, .8); [note('bassoon', C('horse', 0, 2) + .5 * i, k, 52, .3) for i, k in enumerate((41, 44, 42, 45, 43, 38))]; tip(C('horse', 1), C('horse', 2) - .2, ('Dm', 'Gm', 'A7'), .75, .34); pad(C('horse', 2), 'Dm', 4.2, .55); pad(C('horse', 2, 1), 'Gm', 4., .55); tip(C('horse', 3), C('horse', 4) - .2, ('Bb', 'C7'), .75); line('clarinet', C('horse', 4, 1) + 1.2, KNOCK + [('D4', 3)], .2, 50)
    a = S('open') + .8; walk(a, C('open', 3) - .3, ('F', 'Bb', 'F', 'C7', 'F', 'Gm', 'Bb', 'C7'), .8, .42); theme(a + .3, ('marimba',), .21, 46, (TUNE1,), 0); a = C('open', 3, 1) - .5; walk(a, C('open', 6) - .2, ('Bb', 'F', 'Gm', 'Dm', 'Gm', 'A7'), .62, .5, comp='bassoon'); walk(C('open', 6, 1) - .4, Z('open'), ('F', 'C7', 'F'), .8, .42)
    walk(S('labs') + .6, C('labs', 2) - .3, ('Bb', 'F', 'Gm', 'C7', 'F', 'Bb', 'C7'), .75, .40); [note('celesta', X('labs', 0, 'Skydive') + .4 + .8 * i, k, 54, .4) for i, k in enumerate((77, 79, 81, 84))]; [note('vibes', X('labs', 1, w) - .1, k, 58, 1.5) for w, k in (('Helium', 77), ('Titanium', 72))]; pad(C('labs', 2), 'Dm', 3., .7); tip(C('labs', 2, 1) - .3, Z('labs'), ('Gm', 'A7'), .8, .24)
    tip(S('party') + .3, C('party', 1) - .2, ('Dm', 'Gm', 'A7'), .7); b = .285; a = X('party', 1, 'dozens') - .3; [note('marimba', a + b * i, 62 + (0, 0, 3, 0, 5, 0, 3, 0)[i % 8], 44, .1) for i in range(max(int((X('party', 1, 'poetry') - .4 - a) / b), 1))]
    a = X('party', 1, 'poetry') - .1; q = X('party', 2, 'daughter') - .2; n = 0
    while a < q - .4: nm = ('Bb', 'F', 'Gm', 'C7')[n % 4]; [note('harp', a + .16 * j, k + 12 * (j > 2), 46, 1.2) for j, k in enumerate(CH[nm] + CH[nm][1:])]; line('clarinet', a, [((70, 72, 74), (72, 69, 65), (67, 70, 74), (72, 70, 67))[n % 4][j] and (((70, 72, 74), (72, 69, 65), (67, 70, 74), (72, 70, 67))[n % 4][j], 2) for j in range(3)], .2, 46); a += 1.25; n += 1
    pad(q, 'F', 2.6, .7); [note('musicbox', q + .22 * i, k, 60, .9) for i, k in enumerate((77, 81, 84, 81, 89))]
    a = C('party', 3) - .1; end = X('party', 5, 'stopped') + .1; b = .29; W_ = ('F', 'F', 'C7', 'F', 'Bb', 'F', 'C7', 'F'); M_ = (77, 0, 77, 81, 0, 79, 79, 0, 76, 77, 0, 72, 82, 0, 81, 81, 79, 77, 79, 0, 76, 77, 0, 0); n = 0                    # a small wedding waltz
    while a + b * n < end:
        k = CH[W_[(n // 3) % 8]]; t = a + b * n
        if n % 3 == 0: note('bass', t, k[0], 60, .3)
        else: [note('pizz', t, q_, 40, .1) for q_ in k[1:]]
        if M_[n % 24]: note('musicbox' if (n // 24) % 2 == 0 else 'clarinet', t, M_[n % 24], 56, b * .95)
        n += 1
    pad(end + .3, 'Gm', 3., .7); tip(end + 3.4, Z('party'), ('Gm', 'A7'), .6)
    a = S('maths') + .8; n = 0
    while a < C('maths', 4) - .4: nm = ('Dm', 'Am', 'Bb', 'F', 'Gm', 'Dm', 'E7', 'A7')[n % 8]; [note('vibes', a + .24 * j, k + 12, 38, .9) for j, k in enumerate((CH[nm][1], CH[nm][2], CH[nm][3], CH[nm][2] + 12, CH[nm][3], CH[nm][2]))]; note('bass', a, CH[nm][0], 44, 1.3); a += 1.44; n += 1
    pad(C('maths', 4), 'Bb', 2.8, .7); [note('celesta', E('maths', 4) + .25 + .16 * i, k, 54, .5) for i, k in enumerate((81, 81, 81, 0, 74)) if k]
    tip(S('broken') + .3, X('broken', 0, 'Somebody') - .1, ('Dm',), .8); walk(C('broken', 1) - .4, C('broken', 3) - .3, ('Dm', 'Dm', 'Gm', 'Dm', 'Bb', 'A7'), .75, .40, comp='bassoon'); walk(C('broken', 3), C('broken', 4) - .2, ('Gm', 'Dm', 'E7', 'A7'), .7, .40); a = X('broken', 4, 'every'); [note('pizz', a + (E('broken', 4) - .1 - a) * i / 15, 57 + i, 50, .08) for i in range(14)]; walk(C('broken', 5) - .1, Z('broken'), ('F', 'Bb', 'C7', 'F'), .7, .44)
    a = S('eye') + .8; [note('bassoon', a + .62 * i, k, 50, .4) for i, k in enumerate((50, 53, 52, 49, 50))]; tip(C('eye', 1) - .1, C('eye', 2) - .2, ('Dm', 'Gm', 'Dm', 'E7', 'A7'), .75, .32); walk(C('eye', 2, 1) - .1, C('eye', 3) - .2, ('Bb', 'C7', 'F'), .75, .40); tip(C('eye', 3), C('eye', 4) - .2, ('Gm', 'Dm', 'A7'), .75); [note('vibes', C('eye', 4) + .30 * i, (65, 69, 72, 69, 74, 72, 69, 65)[i % 8], 42, .6) for i in range(max(int((Z('eye') - .8 - C('eye', 4)) / .30), 1))]; note('bass', C('eye', 4), 'F2', 44, 2.); note('bass', C('eye', 4) + 2.4, 'Bb1', 44, 2.)
    a = S('library') + .9; n = 0; q = X('library', 2, 'locked') - .2
    while a < q - .5: nm = ('F', 'Am', 'Bb', 'F', 'Gm', 'Dm', 'C7')[n % 7]; [note('harp', a + .22 * j, k, 44, 1.6) for j, k in enumerate((CH[nm][0] + 12, CH[nm][1], CH[nm][2], CH[nm][3], CH[nm][1] + 12))]; a += 2.; n += 1
    pad(q + .2, 'Dm', 3.6, .85); pad(q + 3.9, 'Gm', C('library', 3) - q - 4.2, .7) if C('library', 3) - q > 5 else None; a = X('library', 3, 'copied') - .3; [note('celesta', a + .11 * i, (74, 77, 81, 84, 86, 82, 79, 77)[i % 8] + 12 * (i % 16 > 7), 40, .3) for i in range(34)]; pad(a, 'Bb', 3., .7); pad(a + 3.1, 'F', max(Z('library') - a - 3.2, 1.), .7)
    walk(S('fee') + .3, X('fee', 0, 'kept') - .3, ('F', 'Bb', 'C7'), .75, .42); note('bassoon', X('fee', 0, 'kept') + .5, 'D2', 66, .7); a = X('fee', 1, 'back'); [note('celesta', a + .08 * i, k, 58, .6) for i, k in enumerate((77, 81, 84, 89))]
    note('strings', S('cuba') + 2.2, 'D3', 34, Z('cuba') - S('cuba') - 2.6)                                      # one low note, and no more
    a = S('people') + 1.; walk(a, X('people', 0, 'Gyurareru') - .4, ('F', 'Dm', 'Gm', 'C7'), .7, .44); line('clarinet', C('people', 1, 1) + .4, [(69, 2), (67, 2), (65, 2), (62, 5)], .3, 48); a = X('people', 2, 'exhausted'); [note('bassoon', a + .42 * i, 57 - i, 52, .42) for i in range(9)]; walk(C('people', 3) - .2, C('people', 4) - .2, ('F', 'Bb', 'C7', 'F'), .85, .36); pad(C('people', 4), 'Bb', 2.2, .7); pad(C('people', 4, 1), 'F', 2.6, .7)
    P = ('Bb', 'F', 'Gm', 'Dm', 'Bb', 'Am', 'Gm', 'F', 'Csus', 'C7'); a = S('bye') + 1.2; n = max(int((Z('bye') - a) / 3.7), 1); [pad(a + 3.7 * i, P[i % 10], 3.8, .72) for i in range(n)]; [note('vibes', C('bye', l, k) - .3, q, 40, 3.) for l, k, q in ((1, 0, 77), (1, 1, 74), (2, 0, 72), (2, 1, 70), (3, 0, 69), (3, 1, 65))]
    a = S('made') + 1.; walk(a, C('made', 1) - .3, ('F', 'Bb', 'C7', 'F', 'Dm', 'C7'), .9, .42); theme(a, ('celesta', 'marimba'), .21, 56, (TUNE1, TUNE2, TUNE3)); a = C('made', 1) - .2; ct = X('made', 1, 'caught'); [note('strings', a, k, 44, ct - a) for k in (53, 57, 60, 65)]; [note('glock', ct - .2 + .9 * i, k, 58, 1.) for i, k in enumerate((84, 89))]; walk(C('made', 2) - .1, C('made', 4) - .2, ('F', 'Dm', 'Bb', 'C7', 'F'), .8, .40); line('bassoon', C('made', 4) + .3, [(53, 2), (57, 1), (60, 3), (58, 2), (55, 1), (53, 3)], .24, 56); walk(C('made', 4), Z('made'), ('F', 'C7', 'F'), .6, .48)
    a = X('help', 0, 'On') + .3; n = 0; q = C('help', 4) - .4
    while a < q: nm = ('F', 'Am', 'Bb', 'C7', 'Dm', 'Bb', 'Gm', 'C7')[n % 8]; [note('harp', a + .27 * j, k, 40, 1.8) for j, k in enumerate((CH[nm][0] + 12, CH[nm][1], CH[nm][2], CH[nm][3], CH[nm][2] + 12, CH[nm][3]))]; note('strings', a, CH[nm][1], 26, 1.9); note('strings', a, CH[nm][2], 26, 1.9); a += 1.85; n += 1
    pad(C('help', 4), 'Dm', 2.6, .6); pad(C('help', 4, 1), 'Gm', 2.4, .55); pad(C('help', 4, 2), 'Csus', X('help', 4, 'opens') - C('help', 4, 2), .55)
    a = X('help', 4, 'opens') + .05; b = .245; e = theme(a, ('celesta', 'clarinet'), b, 64, (TUNE1, TUNE2, TUNE3, TUNE4), 0); walk(a, e - .5, ('F', 'F', 'Bb', 'Gm', 'C7', 'C7', 'A7', 'Dm', 'Bb', 'C7'), .85, 2 * b); [note('strings', a + 4 * b * 3 * i, k, 34, 12 * b) for i, nm in enumerate(('F', 'Bb', 'C7', 'Bb')) for k in CH[nm][1:]]
    q = max(e - .3, C('end', 0, 1) + .2); [note('strings', q, k, 40, DUR - q - .6) for k in (41, 57, 60, 65, 69)]; line('celesta', q + .3, [(69, 1), (69, 1), (69, 1), (None, 1), (77, 6)], .26, 60); [note('harp', q + 1.35 + .07 * i, k, 48, 3.) for i, k in enumerate((41, 53, 57, 60, 65, 69, 72, 77))]          # somebody answers
PROG = dict(bass=(32, -.05, -23), pizz=(45, -.25, -26), celesta=(8, .25, -27), vibes=(11, .3, -27), clarinet=(71, .15, -27), bassoon=(70, -.3, -27), marimba=(12, .35, -27), strings=(48, 0., -29), harp=(46, -.35, -27), musicbox=(10, .1, -28), glock=(9, .3, -30))
def even(x, dbfs):
    e = np.sqrt((x[:, :x.shape[1] // 2400 * 2400] ** 2).mean(0).reshape(-1, 2400).mean(1)); e = e[e > e.max(initial=0) * .06]; return x * (db(dbfs) / np.sqrt((e ** 2).mean()) if len(e) else 0.)
def layer(a): nm, notes = a; prog, p, lv = PROG[nm]; x = play((prog, notes, DUR)); g = np.array([[np.cos((p + 1) * np.pi / 4)], [np.sin((p + 1) * np.pi / 4)]]) * 1.414; return even(x * g, lv)

# ---------------------------------------------------------------- card, chocolate, locks
R = np.random.default_rng(12); rnd = lambda d: R.normal(0, 1, len(tt(d))); at_ = lambda x, t: np.pad(x, (int(t * SR), 0))
def tear(d=.42): n = 16; return add(bp(rnd(d), 500, 2600) * np.sin(np.pi * tt(d) / d) ** .6 * .12, *(at_(bp(rnd(.012), 1500, 7000) * np.exp(-tt(.012) * 300) * R.uniform(.4, 1.), d * (i + R.uniform(0, .7)) / n) for i in range(n)))
def swish(d=.45, lo=180, hi=1400): return bp(rnd(d), lo, hi) * np.sin(np.pi * tt(d) / d) ** 2
def knock(f=150): t = tt(.22); return np.sin(2 * np.pi * (f * t - 60 * t * t)) * np.exp(-t * 34) + .5 * bp(rnd(.22), 350, 1500) * np.exp(-t * 90) + .35 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 60)
def snap(): c = lambda g, r: bp(rnd(.09), 900, 7500) * np.exp(-tt(.09) * r) * g; return add(c(1., 110), at_(c(.7, 140), .018), at_(c(.45, 150), .047), np.sin(2 * np.pi * 210 * tt(.1)) * np.exp(-tt(.1) * 55) * .5)
def tok(f=420): t = tt(.10); return np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + .35 * bp(rnd(.10), 500, 3000) * np.exp(-t * 130)
def thud(): t = tt(.3); return np.sin(2 * np.pi * (95 * t + 12 * np.exp(-t * 30))) * np.exp(-t * 17) + .4 * bp(rnd(.3), 150, 900) * np.exp(-t * 45)
def click(): return add(bp(rnd(.03), 2200, 7000) * np.exp(-tt(.03) * 260), at_(bp(rnd(.04), 1200, 5000) * np.exp(-tt(.04) * 190) * .9, .07), at_(np.sin(2 * np.pi * 2350 * tt(.1)) * np.exp(-tt(.1) * 60) * .25, .07))
def bells(F, d=.9, k=6.): t = tt(d); return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * (k + 2 * i)) / (1 + .4 * i) for i, f in enumerate(F))
def keys_(): return add(*(at_(bells((3100 * r, 4700 * r, 6300 * r), .5, 11.) * g, a) for a, r, g in ((0, 1., 1.), (.07, 1.13, .7), (.16, .94, .6), (.25, 1.21, .35))))
def coin(): return bells((2480, 4110, 5930, 7770), 1.3, 4.)
def ring(): t = tt(1.1); return (np.sin(2 * np.pi * 1320 * t) + np.sin(2 * np.pi * 1660 * t) + .4 * np.sin(2 * np.pi * 3300 * t)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 21 * t))) * np.exp(-np.maximum(t - .8, 0) * 14)
def squeak(): t = tt(.3); return np.sin(2 * np.pi * np.cumsum(780 + 160 * np.sin(2 * np.pi * 5 * t)) / SR) * np.sin(np.pi * t / .3) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 60 * t))
def rustle(d=.5): return bp(rnd(d), 2500, 9000) * np.abs(bp(rnd(d), 5, 40)) * 4 * np.sin(np.pi * tt(d) / d)
def room_():
    n = L + 3 * SR; o = np.zeros((2, n))
    def put(x, t, g, p=0.):
        i = max(int(t * SR), 0); x = np.asarray(x) / max(np.abs(x).max(), 1e-9); y = pan(x * g, p)[:, :max(n - i, 0)]; o[:, i:i + y.shape[1]] += y
    air = np.stack([bp(R.normal(0, 1, n), 80, 700) for _ in range(2)]); o += air / rms(air) * db(-58)
    import direct as D
    from layout import DOORS
    [put(knock(150 - 6 * i), .85 + .24 * i, .30, -.2) for i in range(3)]                                                    # and nobody opens
    put(tear(.8), C('hook', 0, 1), .05, -.2); q = D.opens('locks'); put(tear(.3), q, .16, -.2); put(swish(), q + .05, .10, -.4); put(snap(), X('hook', 1, 'Now') + .22, .34)
    for d in DOORS[1:12]: q = D.opens(d[0]); g = .05 if d[0] in ('world', 'farewell') else .13; put(tear(), q - .05, g, -.1); put(swish(.6), q + .15, g * .7, -.4); put(swish(1.0, 120, 800), D.leaves(d[0]) + .1, .035, .3)
    for i, d in enumerate(D.PEEK): p = C('cal', 2, 1) + .25 + .32 * i; put(swish(.25), p, .05, .3); put(tok(240), p + .85, .05, .3)
    s = 'locks'; [put(tok(380 + 60 * i), C(s, 0, 1) + .25 * i, .06, .2) for i in range(4)]; [put(click(), C(s, 0, 2) + .18 * i, .06, .2) for i in range(4)]; put(tok(300), X(s, 1, 'how') - .3, .06, .3); put(snap(), X(s, 2, 'broken'), .32); [put(snap(), X(s, 2, 'broken') + .15 * i + .1, .07, .2) for i in range(4)]; put(thud(), X(s, 3, 'new') + .2, .14); [put(click(), X(s, 3, 'new') + .55 + .2 * i, .09, .2) for i in range(4)]; put(keys_(), C(s, 4) - .1, .07); put(swish(1.4, 200, 1500), X(s, 4, 'stop'), .06)
    s = 'claude'; [put(tear(.35), C(s, 1, k) - .1, .09) for k in (1, 2)]; put(keys_(), C(s, 1, 2) + .6, .06, .2); [put(tok(330 + 40 * i), C(s, 2) + .5 + .16 * i, .07, .2) for i in range(6)]; [put(thud(), X(s, 2, 'refuse') + .32 + .09 * i, .15, -.2 + .15 * i) for i in range(5)]; [put(bells((3600 + 180 * (i % 5),), .2, 25), X(s, 3, 'ideas') + .07 * i, .012, R.uniform(-.6, .6)) for i in range(34)]
    s = 'no'; [put(tok(300 + 30 * i), S(s) + .3 + .15 * i, .06) for i in range(3)]; [put(click(), X(s, 0, w), .09, .2) for w in ('biology', 'hacking', 'cryptography')]
    for l, k in ((2, 0), (2, 1), (3, 0)): [put(knock(190), C(s, l, k if l == 2 else 0) + a, .12, .2) for a in (0, .2, .45)]; put(thud(), X(s, l, 'No', k if l == 2 else 0) + .12, .26, .1)
    put(swish(.5), X(s, 3, 'ID'), .07, .4); put(tear(.25), X(s, 3, 'yes'), .08); [put(thud(), C(s, 4) + .55, .09) for _ in (0,)]; put(keys_(), C(s, 4, 2), .06); [put(tok(260 + 22 * i), X(s, 5, 'pulling') + .16 * i, .055, .4) for i in range(11)]
    s = 'horse'; [put(squeak(), S(s) + .15 + .33 * i, .045, .5 - .15 * i) for i in range(3)]; put(tear(.5), X(s, 0, 'hidden') - .1, .08); put(tok(200), X(s, 0, 'hidden') + .7, .09); [put(tok(420), t, .06) for t in (X(s, 1, 'test'), X(s, 2, 'details'), X(s, 2, 'details') + .3, X(s, 2, 'details') + .6)]; put(rustle(.5), X(s, 3, 'licence') - .3, .07, .3); put(knock(210), C(s, 4, 1) + .5, .13)
    s = 'open'; [put(tok(330 + 25 * (i % 7)), S(s) + .95 + .06 * i, .045, -.3 + .04 * i) for i in range(16)]; [put(thud(), X(s, 1, w) + .1, .13) for w in ('Amazon', 'DeepSeek', 'Mistral')]; put(swish(.7), X(s, 2, 'laptop') - .9, .06); put(tok(420), X(s, 2, 'eleven'), .07); put(thud(), C(s, 3, 1) + .1, .15); put(tok(400), X(s, 4, 'check') - .1, .08); put(click(), X(s, 4, 'Chinese') + .05, .11); put(swish(.5), C(s, 5, 1) - .3, .06, .4); put(tok(300), X(s, 5, 'papers') + .3, .09, .3); put(thud(), X(s, 6, 'Nvidia') + .1, .15); [put(tok(360 + 40 * i), X(s, 6, 'bake') - .2 + .15 * i, .09) for i in range(4)]
    s = 'labs'; put(thud(), X(s, 0, 'GPT63'), .14); [put(tok(520 + 40 * i), X(s, 0, 'Skydive') + .4 + .8 * i, .08, -.2 + .2 * i) for i in range(4)]; [put(tok(300 + 20 * i), C(s, 1) - .4 + .05 * i, .05) for i in range(12)]; [put(tok(440), X(s, 1, w) - .05, .10) for w in ('Helium', 'Titanium')]; [put(tok(620 - 30 * i), X(s, 1, 'run') + .1 * i, .035) for i in range(5)]; [put(swish(1.8, 160, 900), C(s, 2, 1) + d, .07, -.5) for d in (0, .5)]
    s = 'party'; put(click(), X(s, 0, 'locked') - .1, .12); put(thud(), X(s, 0, 'locked') + 1.0, .12); [put(rustle(.3), X(s, 1, 'poetry') - .3 + .22 * i, .035, -.4 + .13 * i) for i in range(7)]; put(tok(660), X(s, 2, 'daughter') - .1, .10); [put(bells((3300 + 230 * (i % 6),), .15, 30), C(s, 3) + .7 + .06 * i, .010, R.uniform(-.7, .7)) for i in range(60)]; put(click(), X(s, 5, 'stopped'), .16); put(thud(), X(s, 5, 'monitoring') + .7, .16, -.4)
    s = 'maths'; [put(tok(300 + 35 * i), S(s) + 1.35 + .12 * i, .06) for i in range(7)]; [put(rustle(.15), X(s, 0, 'million') - .2 + .08 * i, .03) for i in range(7)]; put(swish(.7), X(s, 1, 'solved'), .06); [put(snap(), t, .15, p) for t, p in ((X(s, 1, 'three') + .1, 0), (X(s, 1, 'more') + .35, -.2), (X(s, 1, 'claimed') + .3, .1))]; put(tok(300), X(s, 2, 'fortyone'), .08); put(thud(), X(s, 2, 'abc'), .15); [put(tok(700), X(s, 3, 'yes') - .5 + .18 * i, .05) for i in range(3)]
    s = 'broken'; [put(rustle(.2), X(s, 0, 'Somebody') + .3 + .4 * i, .02) for i in range(3)]; put(swish(.6), C(s, 1) - .4, .06, -.3); [put(tok(700 + 300 * R.random()), X(s, 1, 'robbed') + .04 * i, .022, R.uniform(-.1, .6)) for i in range(70)]; put(tok(380), X(s, 1, '274'), .08); [put(thud(), X(s, 2, 'shut') + .2 + .02 * i, .13, -.2 + .1 * i) for i in range(4)]; put(tok(330), X(s, 3, 'July'), .07, -.2); put(swish(.6), X(s, 3, 'Linux') - .5, .06, .4); put(snap(), X(s, 3, 'hole', 1), .12, .2); a, b = X(s, 4, 'every'), E(s, 4) - .1; [put(tok(420), a + (b - a) * i / 15, .06, -.3 + .2 * (i % 4)) for i in range(14)]; put(tear(.3), a + (b - a) * 13 / 15, .12); [put(keys_(), C(s, 5) - .1 + .2 * i, .03) for i in range(3)]
    s = 'eye'; put(tok(180), C(s, 0, 1), .06); [put(tok(420), C(s, 1) - .4 + .3 * i, .07) for i in range(2)]; [put(tok(300 + 30 * i), X(s, 1, 'six') - .5 + .16 * i, .07) for i in range(6)]; put(thud(), C(s, 2, 1) + .1, .10); [put(tok(210), X(s, 2, 'packing') + .6 + .17 * i, .07, -.1 - .1 * i) for i in range(6)]; [put(thud(), X(s, 3, 'glasses') + .6 + .06 * i, .11, -.2 + .1 * i) for i in range(5)]; put(ring(), X(s, 4, 'speak') - .3, .035)
    s = 'library'; [put(tok(260 + 20 * (i % 8)), S(s) + .75 + .03 * i, .035, -.3 + .03 * i) for i in range(21)]; [put(tok(200 - 3 * i), X(s, 2, 'locked') - .1 + .07 * i, .05, -.3 + .03 * i) for i in range(21)]; put(knock(110), X(s, 2, 'locked') + 1.6, .22); [put(tok(500 + 60 * (i % 9)), X(s, 3, 'copied') - .3 + .035 * i, .016, R.uniform(-.7, .7)) for i in range(96)]
    s = 'fee'; put(coin(), X(s, 0, 'gave') + .5, .06, .2); put(coin(), X(s, 0, 'kept') + .35, .06, .2); put(coin(), X(s, 1, 'back') + .55, .07, .2)
    s = 'people'; [put(tok(300 + 30 * (i % 5)), S(s) + .95 + .05 * i, .045) for i in range(12)]; [put(tok(360 + 40 * i), X(s, 0, 'Gyurareru') - .05 + .13 * i, .07) for i in range(5)]; put(swish(3., 90, 500), X(s, 2, 'exhausted') + .2, .05); [put(tok(300 + 50 * (i % 8)), C(s, 3) - .3 + .055 * i, .028, R.uniform(-.4, .6)) for i in range(84)]
    s = 'made'; [put(tok(330 + 45 * i), S(s) + 1.4 + .05 * i, .05) for i in range(12)]; q = X(s, 1, 'caught'); put(swish(1.4, 90, 700), q - 1.4, .10, -.3); put(swish(1.4, 90, 700), q - .5, .10, -.4); put(thud(), q - .15, .18, -.3); put(thud(), q + .75, .18, -.4); [put(tok(620), C(s, 2) + .25 * i, .03, .2) for i in range(4)]
    s = 'help'; q = C(s, 0) - .75; [put(knock(170), q + .22 * i, .26, .3) for i in range(3)]; put(tear(.3), D.opens('last'), .08, .3); [put(tok(320 + 40 * i), X(s, 1, 'asked') + .15 * i, .06, .1 * i) for i in range(6)]; put(tok(300), X(s, 1, 'job'), .09); put(tok(460), X(s, 1, 'doctor'), .09); [put(tok(420), X(s, 2, 'nine') - .6 + .11 * i, .05) for i in range(9)]; [put(tok(560 + 30 * i), X(s, 3, 'train') - .3 + .2 * i, .06) for i in range(5)]; put(keys_(), C(s, 4), .06); [put(knock(160), X(s, 4, 'knock') + .18 + .22 * i, .28) for i in range(3)]
    f = D.finale(); [put(tear(.3), f + .035 * np.hypot(*(np.array(D.R_[d[0]][:2]) - D.R_['last'][:2])), .035, (D.R_[d[0]][0]) / 40) for d in DOORS[:12]]; put(swish(1.2, 100, 900), f + .1, .09)
    return (o + room(o, .55, 180, 5000, 3) * .22)[:, :L]
def duck(v, depth=.85): e = np.sqrt(np.maximum(flt(v ** 2, 2.0, 'low', 1), 0)); e = np.maximum(e, np.roll(e, -int(.12 * SR))); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, lufs=-16.):
    k = np.arange(L) / SR; x = x * np.minimum(k / .05, 1) * np.clip((DUR - k) / 1.1, 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(errors='replace'); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / 'build/mix.wav', x.T, SR, 'PCM_24'); (HERE / 'build/premix.wav').unlink(); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}')
if __name__ == '__main__':
    music(); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 65, 'high'); v = v / rms(v[np.abs(v) > .01]) * db(-19); hall = room(np.stack([v, v]), .35, 250, 5000, 11)
    with ProcessPoolExecutor(3) as ex: j = ex.map(layer, N.items()); n = room_(); m = sum(j)
    m = m + room(m, 1.1, 180, 5500, 5) * .24; d = duck(v, .75); x = m * d * 1.05 + n * (.55 + .45 * d) + np.stack([v, v]) + hall * .06
    said = np.abs(v) > .01; q = lambda y: round(20 * np.log10(rms(y)), 1); print('voice', q(v[said]), '| music under it', q((m * d)[:, said]), '| noises', q(n)); master(x)

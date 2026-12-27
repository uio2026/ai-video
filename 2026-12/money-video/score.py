"""The sound: original music, the noises of the money, and the mix. python score.py writes build/mix.wav.

There is one tune in the whole film, eight bars on five notes. Every place plays it on its own instrument: marimba on the
island, harp for the clay, a lute for the wooden sticks, a zither for the iron coins, a harpsichord for the bankers, a guitar
for the Western. At the end they all play it together, because it was the same thing all along. Under it, coins and presses
keep time. The stone has only one low chord, and the chord comes back whenever we are at the bottom of the sea.
"""
import math, pathlib, re, subprocess
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
import engrave as M
HERE = pathlib.Path(__file__).parent; SR = 48000
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), '5': (0, 7, 14), 'o': (0, 3, 6, 9)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(mar=(0, 0, 12, 52), flute=(1, 0, 73, 74), bsn=(2, 0, 70, 54), harp=(3, 0, 46, 46), lute=(4, 0, 24, 76), zith=(5, 0, 15, 50), hpsi=(6, 0, 6, 80), cello=(7, 0, 42, 60), strs=(8, 0, 48, 64), vibe=(10, 0, 11, 80), gtr=(11, 0, 25, 48), harm=(12, 0, 22, 78), ep=(13, 0, 4, 58), pizz=(14, 0, 45, 42), bass=(15, 0, 32, 64), kit=(9, 128, 0, 64))
EV, TICKS = [], []                                       # notes (time, instrument, key, velocity, length); clicks of the coins
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

# The number after the last dot is the length in beats: C5 is one beat, C5.5 a half, C5.1.5 one and a half. Four beats to a bar.
TUNE = 'G4.1.5 A4.5 C5 E5|D5.1.5 C5.5 A4.2|G4 C5 D5 E5|D5.3 r|G4.1.5 A4.5 C5 E5|G5.1.5 E5.5 D5.2|C5 D5.5 C5.5 A4 B4|C5.3 r'
CS = 'C F6 C G C Am7 F6 C'.split()
POOR = TUNE.replace('A4', 'Ab4').replace('E5', 'Eb5'); POOR_C = 'Cm Fm Cm G Cm Cm7 Fm Cm'.split()


def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.92):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); t = t0 + b * beat
        if m[1] != 'r' and t < t1 - .08: note(t, ins, midi(m[1]) + tr, v + 4 * (b % 4 == 0), min(d * beat * leg, max(.08, t1 - t)))
        b += d
    return b
def comp(cs, t0, t1, beat, kind, v, tr=0, ch=None):
    n = int((t1 - t0) / beat + .02)
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, 4); root, q_ = chord(cs[bar % len(cs)]); lo = 28 + (root + tr - 4) % 12; hi = sorted((lambda k: k + 12 * (k < 54))(48 + (root + tr + x) % 12) for x in q_); c = ch or 'pizz'
        if kind == 'march':
            if b % 2 == 0: note(t, 'bass', lo + 7 * (b == 2 and lo < 34) + 12 * (lo < 31), v + 6, beat * .7)
            else: [note(t, c, h, v - 10, beat * .4) for h in hi[:3]]; TICKS.append((t, .8))
            if b == 3 and bar % 2: TICKS.append((t + beat / 2, .5))
        if kind == 'roll':
            if b == 0: note(t, 'bass', lo + 12, v, beat * 3.2)
            for q in (0, 1): note(t + q * beat / 2, c, hi[(2 * b + q) % len(hi)] + 12 * (b == 2), v - 8 - 6 * q, beat * 1.4)
        if kind == 'pad' and b == 0: [note(t, 'strs', h, v - 14, beat * 3.9) for h in hi[:3]]; note(t, 'cello', lo + 12, v, beat * 3.8)
        if kind == 'gallop':
            note(t, 'bass', lo + 12 + 7 * (b % 2) - 12 * (lo + 19 * (b % 2) > 44), v + 4, beat * .5); [note(t + q * beat, c, h, v - 6 - 12 * (q > 0), beat * .2) for q in (0, .5, .75) for h in hi[:3]]; note(t, 'kit', 37, v - 22, .1); note(t + beat / 2, 'kit', 42, v - 24, .1); note(t + beat * .75, 'kit', 42, v - 28, .1)
        if kind == 'swing':
            note(t, 'bass', lo + 12 * (lo < 31) + (0, 4, 7, 9)[b], v + 4, beat * .9); note(t, 'kit', 51, v - 26, .3)
            if b % 2: note(t + beat * .67, 'kit', 51, v - 32, .2); [note(t, c, h, v - 14, beat * .5) for h in hi]
        if kind == 'full':
            if b == 0: [note(t, 'strs', h, v - 8, beat * 3.9) for h in hi[:3]]
            if b % 2 == 0: note(t, 'bass', lo + 7 * (b == 2 and lo < 34) + 12 * (lo < 31), v + 6, beat * .9)
            for q in (0, 1): note(t + q * beat / 2, ('harp', 'mar', 'lute', 'zith')[bar % 4], hi[(2 * b + q) % len(hi)] + 12 * (b >= 2), v - 4 - 6 * q, beat)
            TICKS.append((t + beat / 2, .7))
def tune(t0, t1, beat, kind, lead, v, tr=0, low=-6, ch=None, s=TUNE, cs=CS):
    """Play the tune round and round until t1, at a tempo near the one asked for that ends on a bar line."""
    if t1 - t0 < 1.5: return
    b = (t1 - t0) / max(4, 4 * round((t1 - t0) / beat / 4)); t = t0
    while t < t1 - .3:
        for ins, oc, dv in lead: melody(s, t, b, ins, v + dv, tr + 12 * oc, t1)
        t += 32 * b
    comp(cs, t0, t1, b, kind, v + low, tr, ch)
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]
def deep(t, d, v=62): hold('C2 G2', t, d, 'cello', v); hold('C2 G3 D4', t + .3, d - .3, 'strs', v - 10)      # the chord of the stone
def clock(): S = {s.id: s for s in M.shots()}; return S, lambda i, w, n=0: S[i].start + S[i].cue(w, n), lambda i, k, e=0: S[i].start + S[i].line(k)[e], lambda i, k, j: S[i].start + S[i].cap(k, j), lambda i: S[i].start, lambda i: S[i].end


def compose():
    S, C, L, K, st, en = clock(); Q, J = 60 / 88, 60 / 116
    # the storm: the tune on a calm sea, then nothing but low strings, then the stone's chord
    a, c = C('storm', 'storm') - .4, C('storm', 'cut') + .5; tune(.5, a, Q, 'roll', (('mar', 0, 0),), 64, ch='mar'); [note(a + .24 * i, 'cello', 36 + (0, 3, 6)[i % 3] + (i // 6), 60 + 3 * i, .3) for i in range(int((c - a) / .24))]; hold('C3 Gb3 C4 Eb4', a, c - a, 'strs', 72); note(c, 'kit', 49, 74, 1.); deep(c + .9, L('storm', 2) + 1.7 - c - .9, 66)
    tune(L('storm', 2) + 1.6, L('storm', 3) - .1, Q, 'roll', (('flute', 0, 0),), 58, ch='mar'); tune(L('storm', 3) - .1, C('storm', 'difference') + .6, Q, 'march', (('bsn', -1, 6),), 62, ch='mar'); deep(L('storm', 4) - .2, L('storm', 5) - L('storm', 4), 58); tune(C('storm', 'case') - .1, en('storm') - .2, Q, 'march', (('bsn', -1, 8),), 60, ch='pizz')
    t = st('title'); deep(t + .1, 5.2, 74); melody('G4.5 A4.5 C5 E5|D5.1.5 C5.5 A4', t + .7, .52, 'mar', 84); melody('G4.5 A4.5 C5 E5|D5.1.5 C5.5 A4', t + .7, .52, 'harp', 72)
    tune(st('yap') + .2, L('yap', 1) - .3, Q, 'roll', (('flute', 0, 0),), 62, ch='mar'); tune(L('yap', 1) - .1, L('yap', 3) - .3, Q, 'march', (('mar', 0, 8),), 66, ch='mar'); hold('C3 G3 E4 A4', L('yap', 3) - .1, L('yap', 4) - L('yap', 3) - .4, 'strs', 58); [note(C('yap', 'everybody', 1) + .11 * i, 'mar', k, 76, .6) for i, k in enumerate((60, 64, 67, 69, 72, 76, 79, 81))]
    a = C('yap', 'twenty') - .3; [note(a + .42 * i, 'pizz', 36 + (0, 7, 3, 7)[i % 4], 62, .3) for i in range(int((en('yap') - a) / .42) - 1)]
    # the fairy tale of barter, on a bassoon that believes every word
    v = L('barter', 2); tune(st('barter') + .2, L('barter', 1) - .3, Q, 'roll', (('flute', 0, 0),), 62, ch='harp'); tune(L('barter', 1) - .1, C('barter', 'barber') - .2, J, 'march', (('bsn', -1, 12),), 68); hold('B2 F3 Ab3 D4', C('barter', 'vegetarian') + .1, 1.4, 'pizz', 84); tune(v - .1, K('barter', 2, 1) - .3, Q, 'roll', (('flute', 0, 0),), 60, ch='harp'); [note(K('barter', 2, 1) + .4 * i, 'pizz', (48, 55)[i % 2], 58 - 3 * i, .3) for i in range(6)]; tune(L('barter', 3) - .1, L('barter', 4) - .3, Q, 'pad', (('bsn', -1, 6),), 58); tune(L('barter', 4) - .1, en('barter') - .1, J, 'march', (('bsn', -1, 10), ('mar', 0, 0)), 64)
    tune(st('clay') + .2, C('clay', 'oldest') - 1.0, Q * 1.1, 'roll', (('harp', 0, 8),), 62, -3, ch='harp'); tune(C('clay', 'oldest') - .8, C('clay', 'barley') - .5, Q * 1.1, 'pad', (('harp', 0, 12),), 58, -3); tune(C('clay', 'barley') - .4, L('clay', 3) - .3, J, 'march', (('bsn', -1, 10), ('harp', 0, 6)), 66, -3); tune(L('clay', 3) - .1, L('clay', 5) - .2, Q, 'roll', (('harp', 1, 8),), 60, -3, ch='harp'); a = L('clay', 5); [note(a + .15 * i, 'harp', 57 + (0, 3, 5, 7, 10)[i % 5] + 12 * (i // 5 % 2), 54 + i, .8) for i in range(24)]; hold('A2 E3 G3', a, 3.6, 'strs', 54); note(C('clay', 'coin') + .1, 'pizz', 'A2', 80, .5)
    # the lion
    h = C('coin', 'hit') + .12; tune(st('coin') + .2, L('coin', 1) - .3, Q, 'march', (('lute', 0, 6),), 60, 2); hold('D3 A3 C4', L('coin', 1), h - L('coin', 1) - .8, 'strs', 52); [note(h - .8 + .1 * i, 'cello', 38 + i, 60 + 5 * i, .12) for i in range(7)]; hold('D3 A3 D4 F#4', h, 1.6, 'strs', 80); note(h, 'vibe', 'D5', 90, 3); note(h, 'kit', 49, 70, 1); tune(L('coin', 2) - .1, en('coin') - .1, Q, 'full', (('vibe', 0, 10), ('flute', 0, 4)), 70, 2)
    b = C('tally', 'burn'); f = C('tally', 'underneath'); tune(st('tally') + .2, L('tally', 1) - .2, Q, 'roll', (('flute', 0, 2),), 62, -5, ch='lute'); tune(L('tally', 1) - .1, b - .5, Q, 'march', (('lute', 0, 12), ('flute', 0, 0)), 64, -5, ch='lute'); hold('G2 D3 Bb3', b - .4, f - b, 'strs', 58); hold('G2 D3 Bb3 E4', f, 2.6, 'strs', 80); [note(f + .1 * i, 'cello', 43 + i, 70, .2) for i in range(12)]; [note(L('tally', 2) + 1.2 + .3 * i, 'bsn', k, 74, .28) for i, k in enumerate((50, 49, 48, 43))]
    tune(st('paper') + .2, L('paper', 1) - .2, J, 'march', (('zith', 0, 12),), 66, -2, ch='zith'); tune(L('paper', 1) - .1, L('paper', 2) - .3, Q, 'roll', (('zith', 0, 10), ('flute', 0, -2)), 64, -2, ch='zith'); p = C('paper', 'stop'); tune(L('paper', 2) - .1, p - .3, J * .92, 'march', (('zith', 0, 12), ('flute', 0, 2)), 68, -2, ch='zith'); note(p, 'kit', 40, 80, .2); tune(p + 1., en('paper') - .1, J * .8, 'march', (('zith', 0, 10),), 62, -2, ch='zith')
    # the bankers
    x = C('bank', 'crossed') - .1; g = C('bank', 'gone'); tune(st('bank') + .2, L('bank', 2) - .2, J, 'march', (('hpsi', 0, 6),), 62, 5, ch='hpsi'); tune(L('bank', 2) - .1, C('bank', 'bank') - .3, J * .92, 'march', (('hpsi', 0, 8), ('bsn', -1, 2)), 66, 5, ch='hpsi'); hold('F3 A3 C4 F4', C('bank', 'bank'), .5, 'hpsi', 88); tune(L('bank', 3) - .1, L('bank', 4) - .2, Q, 'roll', (('hpsi', 0, 0),), 58, 5, ch='pizz'); a = K('bank', 4, 1); [hold(k, a + d, 2.4, 'strs', 62) for k, d in (('F3 A3 C4', 0), ('F3 A3 D4 F4', K('bank', 4, 2) - a))]; tune(L('bank', 5) - .1, x - 1.2, Q, 'march', (('hpsi', 0, 6),), 62, 5); [note(x + .09 * i, 'hpsi', 89 - i * 2, 70 - 2 * i, .1) for i in range(16)]; note(g + .2, 'pizz', 'F2', 80, .5); tune(L('bank', 7) - .1, en('bank') - .1, J, 'march', (('hpsi', 0, 6), ('bsn', -1, 0)), 62, 5, ch='hpsi')
    # Hungary: the tune in the minor on one cello, and at the end it stops in the middle
    e = C('hungary', 'gone', 0); tune(L('hungary', 1) - .5, L('hungary', 3) - .3, Q * 1.25, 'pad', (('cello', -1, 14),), 58, 0, s=POOR, cs=POOR_C); melody(POOR, L('hungary', 3), Q * 1.35, 'cello', 72, -12, e - .3); hold('C3 G3 Eb4', L('hungary', 3), e - L('hungary', 3), 'strs', 40)
    # the crosses: rich, poor and rich again, and not a stone has moved
    c, p, w, r = C('crosses', 'cross') - .3, L('crosses', 3), C('crosses', 'wipes'), C('crosses', 'rich'); tune(st('crosses') + .3, L('crosses', 2) - .2, Q, 'march', (('mar', 0, 10),), 64, ch='mar'); tune(L('crosses', 2) - .1, p - .2, J, 'march', (('bsn', -1, 10),), 64, ch='pizz'); tune(p - .1, L('crosses', 4) - .2, Q * 1.2, 'march', (('mar', -1, 10), ('cello', -1, 4)), 62, s=POOR, cs=POOR_C, ch='mar'); tune(L('crosses', 4) - .1, r - .3, J, 'march', (('bsn', -1, 8),), 62, ch='pizz'); tune(r - .1, en('crosses') - .1, J, 'march', (('mar', 0, 14), ('flute', 0, 6)), 70, ch='mar')
    m, n = C('gold', 'moved') - .3, L('gold', 2); tune(st('gold') + .2, m, 60 / 104, 'swing', (('vibe', 0, 6),), 62, 3, ch='gtr'); [note(m + .13 * i, 'pizz', 51 + (0, 4, 7, 9)[i % 4] + 12 * (i // 4 % 2), 70, .2) for i in range(12)]; hold('Eb3 G3 C4 Gb4', n - .1, 1.8, 'strs', 80); tune(n + 1.8, L('gold', 3) - .3, 60 / 104, 'swing', (('vibe', 0, 4),), 60, 3, ch='gtr'); melody('G4.1.5 Ab4.5 C5 Eb5|D5.3', L('gold', 3) - .1, .5, 'mar', 80, -12)
    # the Western, which is interrupted
    o = C('nixon', 'anyway') ; tune(st('nixon') + .2, L('nixon', 2) - .05, 60 / 112, 'gallop', (('harm', 0, 4), ('gtr', 0, 8)), 64, -5, ch='gtr'); q = C('nixon', 'dollar'); tune(q - .3, en('nixon') - .1, Q, 'swing', (('vibe', 0, 0),), 58, -5, ch='gtr')
    tune(st('now') + .2, L('now', 2) - .2, Q, 'roll', (('ep', 0, 6),), 60, 2, ch='ep'); a = L('now', 2); g = C('now', 'agree'); [note(a + .15 * i, 'ep', 62 + (0, 7, 4, 12, 9, 7, 16, 14)[i % 8], 58, .2) for i in range(int((g - a) / .15))]; hold('D3 A3 D4 F#4', g, 1.6, 'strs', 66); tune(L('now', 3) - .1, en('now') - .1, Q, 'march', (('mar', 0, 10), ('ep', 0, 0)), 62, 0, ch='mar')
    # each thing once on its own instrument, and then all of them together
    ks = (('clay', 'harp'), ('lions', 'vibe'), ('sticks', 'lute'), ('iron', 'zith'), ('paper', 'zith'), ('gold', 'gtr'), ('beep', 'ep')); [note(C('agree', w), i, 60 + (0, 4, 7, 9, 12, 16, 19)[j], 92, 1.4) for j, (w, i) in enumerate(ks)]
    tune(C('agree', 'same') - .2, C('agree', 'fragile') - 1.4, Q, 'full', tuple((i, 0, 0) for i in ('harp', 'lute', 'zith', 'mar')) + (('flute', 1, -6), ('cello', -1, 0)), 66); hold('C3 G3', C('agree', 'fragile') - 1.3, 2.4, 'strs', 44); f = C('agree', 'five') - .1; hold('C3 G3 C4 E4 G4', f, 2.8, 'strs', 80); hold('C2 C3', f, 2.4, 'bass', 82); melody('G4.5 A4.5 C5 E5|G5.2', f, .34, 'vibe', 84); melody('G4.5 A4.5 C5 E5|G5.2', f, .34, 'harp', 84)
    g = C('end', 'good'); deep(st('end') + .2, L('end', 2) - st('end') - .4, 66); melody('G4.1.5 A4.5 C5 E5|D5.1.5 C5.5 A4.2', L('end', 0) + 1.2, .8, 'harp', 58); deep(L('end', 2), g + 3.0 - L('end', 2), 60); note(g + .5, 'mar', 'C3', 88, 1.); melody('A4.5 B4.5 C5.2', g + 1.3, .34, 'mar', 82)
    a, z = st('credit') + .1, en('credit') - 2.8; tune(a, z, J, 'full', (('mar', 0, 10), ('flute', 0, 2), ('harp', 0, 4)), 70); hold('C3 G3 C4 E4 G4', z, 2.4, 'strs', 74); hold('C4 G4 C5 E5', z, 2.4, 'harp', 80); note(z, 'mar', 'C3', 90, 1.2)


def play(total):
    """Play all notes with the sound font."""
    import tinysoundfont as tsf
    y = tsf.Synth(samplerate=SR); f = y.sfload(str(HERE / 'build/sf/MuseScore_General.sf3'))
    for c, bank, p, pan in BAND.values(): y.program_select(c, f, bank, p, bank == 128); y.control_change(c, 10, pan)
    ev = [(t, 1, BAND[i][0], k, v) for t, i, k, v, d in EV] + [(t + max(.04, d), 0, BAND[i][0], k, 0) for t, i, k, v, d in EV]; ev.sort(); out_, n = [], 0
    for t, on, c, k, v in ev + [(total, 0, 0, 0, 0)]:
        m = min(int(t * SR), int(total * SR))
        while m > n: q = min(m - n, 48000); out_.append(np.frombuffer(y.generate(q), 'f4').copy().reshape(-1, 2)); n += q
        y.noteon(c, k, v) if on else y.noteoff(c, k)
    return np.concatenate(out_)

# ---- effects, all made here
rng = np.random.default_rng(51); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def sine(f, t): return np.sin(2 * np.pi * f * t)
def coin(f=3100): t = tt(.5); return sum(a * sine(f * m, t) * np.exp(-t * d) for a, m, d in ((.5, 1, 13), (.4, 1.48, 17), (.3, 2.07, 22), (.2, 2.9, 30)))
def iron(f=900): t = tt(.35); return sum(a * sine(f * m, t) * np.exp(-t * d) for a, m, d in ((.6, 1, 24), (.4, 1.7, 30), (.3, 2.6, 40))) + .2 * hiss(.35, 800, 5000) * np.exp(-t * 60)
def clang(): t = tt(1.8); return sum(a * sine(f, t) * np.exp(-t * d) for a, f, d in ((.6, 640, 4), (.5, 1190, 5), (.4, 2130, 7), (.3, 3370, 9))) + 1.2 * hiss(1.8, 300, 6000) * np.exp(-t * 45) + sine(70, t) * np.exp(-t * 14)
def stamp(): t = tt(.4); return 1.2 * np.sin(2 * np.pi * (58 * t + 10 * (1 - np.exp(-t * 45)))) * np.exp(-t * 13) + .8 * hiss(.4, 250, 2600) * np.exp(-t * 42)
def press(d=.6): t = tt(d); return hiss(d, 500, 4200) * np.sin(np.pi * np.minimum(1, t / d)) ** 2 * .7 + .5 * sine(46, t) * np.exp(-((t - d * .85) / .05) ** 2)
def paper(d=.28): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2) * (.6 + .4 * np.sin(t * 190))
def key(): t = tt(.12); return hiss(.12, 900, 6000) * np.exp(-t * 70) + .5 * sine(190, t) * np.exp(-t * 50)
def bell(): t = tt(1.2); return (sine(2350, t) + .5 * sine(4730, t)) * np.exp(-t * 5)
def pen(d=.4): t = tt(d); return hiss(d, 2500, 9000) * (.5 + .5 * sine(8, t)) * np.sin(np.pi * t / d)
def crack(): t = tt(.7); return hiss(.7, 500, 7000) * np.exp(-t * 26) * 1.4 + sum(np.roll(hiss(.7, 900, 6000) * np.exp(-t * 90), int(k * SR)) * a for k, a in ((.07, .7), (.12, .5), (.2, .4)))
def slide(d=.9): t = tt(d); x = hiss(d, 140, 900) * np.sin(np.pi * t / d); q = stamp()[:len(x)]; x[len(x) - len(q):] += .6 * q; return x
def splash(): t = tt(2.2); return hiss(2.2, 250, 5000) * np.minimum(1, t * 40) * np.exp(-t * 2.4) + sine(52, t) * np.exp(-t * 6)
def bubbles(d): x = np.zeros(int(d * SR) + SR); [x.__setitem__(slice(i, i + len(b)), x[i:i + len(b)] + b) for i in rng.integers(0, int(d * SR), int(d * 7)) for f in (rng.uniform(260, 900),) for u in (tt(.12),) for b in (np.sin(2 * np.pi * (f * u + f * 2.2 * u * u)) * np.exp(-u * 32) * rng.uniform(.3, 1),)]; return x[:int(d * SR)]
def env(d, a=1., b=1.): t = tt(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / b, 0, 1)
def sea(d, hard=0.): t = tt(d); return (hiss(d, 120, 900) * (.55 + .45 * sine(.17, t)) + .5 * hiss(d, 900, 4500) * (.5 + .5 * sine(.17, t - 1.2)) ** 2 + hard * hiss(d, 60, 1800) * (.7 + .3 * sine(.6, t))) * env(d)
def under(d): t = tt(d); return (hiss(d, 45, 190) * 1.5 + .25 * sine(48, t) * (.6 + .4 * sine(.23, t))) * env(d)
def thunder(): t = tt(3.4); return hiss(3.4, 35, 420) * 2.2 * np.minimum(1, t * 18) * np.exp(-t * 1.4) * (.7 + .3 * sine(3.1, t)) + hiss(3.4, 900, 6000) * np.exp(-t * 16)
def fire(d): x = hiss(d, 200, 1500) * .5 * env(d); c = np.zeros_like(x); c[rng.integers(0, len(c), int(d * 38))] = rng.uniform(2, 9, int(d * 38)); return x + band(c, 900, 7000)
def crickets(d): t = tt(d); return sine(4300, t) * (np.sin(2 * np.pi * 21 * t) > 0) * (np.sin(2 * np.pi * .9 * t) > .2) * env(d, .4, .4)
def shh(): t = tt(.8); return hiss(.8, 2200, 9000) * np.sin(np.pi * t / .8) ** 1.5
def brush(d): t = tt(d); return hiss(d, 700, 3800) * np.abs(sine(1.3, t)) * env(d, .05, .1)
def static(d): return hiss(d, 700, 9000) * env(d, .01, .05)
def beep(f=2093): t = tt(.16); return sine(f, t) * np.minimum(1, t * 300) * np.minimum(1, (.16 - t) * 300)
def tick(): t = tt(.06); return hiss(.06, 1400, 6000) * np.exp(-t * 110)


def effects(total):
    buf = np.zeros((int((total + 2) * SR), 2)); S, C, L, K, st, en = clock()
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    for t, g in TICKS: put(t, coin(rng.uniform(2700, 3500)), .055 * g, rng.uniform(-.5, .5))
    for s in list(S.values())[1:]: put(s.start - .05, press(), .30, -.4)       # every new note comes out of the press
    a, c = C('storm', 'storm'), C('storm', 'cut') + .5; u = c + 1.; put(0, sea(a + 1.), .30); put(a - 1., sea(u - a + 1.6, 1.4), .55); [put(a + d, thunder(), g, p) for d, g, p in ((.5, .8, -.3), (c - a - .9, .9, .4), (c - a + .5, .6, 0))]; put(c, crack(), .8, -.2); put(c + .4, splash(), .7, -.3); put(u - .2, under(L('storm', 2) + 1.6 - u + .4), .5); put(u, bubbles(2.4), .25); put(u + 1.5, stamp(), .5); put(L('storm', 2) + 1.4, sea(L('storm', 4) - L('storm', 2) - 1.4), .13); [put(L('storm', 2) + 1.8 + .37 * i, tick(), .3, -.6 + .13 * i) for i in range(9)]; put(C('storm', 'agreed') + .35, stamp(), .7, .4); d = L('storm', 4) - .2; put(d, under(en('storm') - d), .42); put(d + .5, bubbles(3.), .13, .5); put(C('storm', 'spending') + .4, stamp(), .6); put(C('storm', 'ridiculous') + .5, bubbles(.8), .4, .4)
    put(st('title'), under(5.6), .5); put(st('title') + .4, bubbles(4.6), .18); put(st('yap'), sea(L('yap', 4) - st('yap')), .16); put(C('yap', 'hers') - .05, stamp(), .4, -.3); q = L('yap', 4) - .1; put(q, crickets(en('yap') - q), .025, .4); [put(C('yap', 'twenty') + .31 * i, tick(), .4, -.4 + .06 * i) for i in range(12)]; put(C('yap', 'quiet') + .1, shh(), .35, .4)
    [put(C('barter', w) - .1, coin(2300 + 200 * i), .16, -.6 + .4 * i) for i, w in enumerate(('chicken', 'shoes', 'haircut', 'vegetarian'))]; [put(C('barter', 'vegetarian') + .3 + .2 * i, pen(.2), .8, -.5) for i in (0, 1)]; put(L('barter', 2), sea(L('barter', 4) - L('barter', 2)), .10); put(C('barter', 'take') + .9, stamp(), .3, .3)
    a, b = st('clay') + 2., C('clay', 'barley') - 1.6; [put(a + .7 * i + .1 * (i % 3), key(), .22, .1) for i in range(int((b - a) / .7))]; [put(C('clay', w) + .15, pen(.3), .8, -.5) for w in ('king', 'poet')]; [put(C('clay', w) - .2, coin(f), .14, p) for w, f, p in (('barley', 2100, -.3), ('beer', 2500, .3), ('three', 2300, .3))]; [put(L('clay', 5) + .15 * i, tick(), .22, -.7 + .06 * i) for i in range(24)]
    h = C('coin', 'hit') + .12; put(h, clang(), .75); [put(L('coin', 2) + .12 * i * (1 + .1 * i), coin(2900), .12) for i in range(8)]; put(C('coin', 'me') + .1, pen(.3), .8, .5)
    p = C('tally', 'split'); [put(C('tally', 'cut') - .1 + .22 * i, key(), .4, -.4 + .15 * i) for i in range(5)]; put(p, crack(), .7); put(C('tally', 'never') + .1, stamp(), .7); put(L('tally', 1), crack(), .25); f = C('tally', 'underneath'); put(f - .3, fire(en('tally') - f + .2), .5); put(f, splash(), .5); put(L('tally', 2) + 1.05, stamp(), .9)
    a = st('paper'); [put(a + .3 + .24 * i, iron(rng.uniform(700, 1050)), .16, rng.uniform(-.4, .4)) for i in range(int((C('paper', 'exercise') - a) / .24))]; put(C('paper', 'left') + .2, sum(np.roll(np.pad(iron(rng.uniform(600, 1000)), (0, SR)), int(i * SR * .05)) for i in range(14)), .22); put(C('paper', 'receipt') - .2, paper(.5), .6); g = L('paper', 2); [put(g + .33 * i, press(.3) if i % 2 else paper(), .30, .5 - .9 * (i % 2)) for i in range(int((en('paper') - g) / .33))]; put(C('paper', 'stop') - .02, stamp(), 1.)
    [put(st('bank') + .9 + .3 * i, stamp(), .28, -.2 + .08 * i) for i in range(6)]; [put(C('bank', 'receipts') + .16 * i, paper(), .4, -.6 + .2 * i) for i in range(6)]; r = C('bank', 'receipts', 1); [(put(r + .45 * i, paper(), .5, -.4 + .2 * i), put(r + .45 * i + .1, pen(.25), .6, -.4 + .2 * i)) for i in range(5)]; put(C('bank', 'lend'), press(.9), .4, .7); put(C('bank', 'bank') + .05, stamp(), 1.); d = C('bank', 'drawer') - .5; put(d, slide(1.), .7, -.3); put(C('bank', 'savings') - .3, pen(.3), .9, -.3)
    for j in (1, 2): q = K('bank', 4, j); [put(q + .8 * i / 16, key(), .42, -.5 + .05 * i) for i in range(16)]; put(q + .86, bell(), .10, .5)
    put(C('bank', 'money') + .1, stamp(), .8); put(C('bank', 'crossed') - .1, pen(.8), 1.1); [put(C('bank', w), key(), .3) for w in ('rules', 'rates')]
    a, b = L('hungary', 1) + .5, C('hungary', 'zeros'); n = 20; [put(a + (b - a) * (i + .5) / n, press(.35), .30, -.5 + i / n) for i in range(n)]; put(C('hungary', 'gone') - .5, press(1.6), .22)
    c, w = C('crosses', 'cross') - .3, C('crosses', 'wipes') - .1; put(st('crosses'), sea(en('crosses') - st('crosses')), .13); put(c, brush(1.7), .6); put(w, brush(1.4), .5); [put(L('crosses', 3) + .5 + .4 * i, tick(), .45, -.6 + .1 * (i * 5 % 13)) for i in range(16)]
    m = C('gold', 'moved') - .3; q = L('gold', 1); put(q + 1.6, slide(1.), .6, -.4); put(q + 1.9, slide(1.), .6, .4); put(m, slide(1.7), .35); put(m + 1.55, stamp(), .5, .4); put(C('gold', 'label') - .1, paper(.4), .7, .4); put(C('gold', 'label') + .4, slide(.9), .6); n_ = L('gold', 2); put(n_ - .1, press(.5), .6); put(n_ + .3, stamp(), .7); k = C('gold', 'cross'); put(k - .1, brush(.35), 1.2, .1); put(k + .15, brush(.35), 1.2, .1)
    o = L('nixon', 2) - .05; put(o, static(.32), .35); put(o + .3, beep(1000), .10); put(C('nixon', 'thirtyfive'), coin(2600), .15, .4); [put(st('nixon') + .3 + .268 * i, key(), .10, -.2) for i in range(int((o - st('nixon')) / .268))]; b = C('now', 'beeps'); put(b, beep(), .16, .1); put(b + .19, beep(2637), .16, .1); put(C('now', 'down'), tick(), .8, -.6); put(C('now', 'up'), tick(), .8, .6); g = L('now', 2); [put(g + .11 * i, key(), .09, rng.uniform(-.8, .8)) for i in range(int((C('now', 'agree') - g) / .11))]; put(C('now', 'agree') + .1, stamp(), .7); put(L('now', 3), sea(en('now') - L('now', 3)), .14)
    for w, x, g in (('clay', key(), .5), ('lions', clang(), .25), ('sticks', crack(), .3), ('iron', iron(), .5), ('paper', paper(), .6), ('gold', coin(2400), .25), ('beep', beep(), .12)): put(C('agree', w), x, g)
    f = C('agree', 'same') - .2; [put(f + .12 * i + .3, stamp(), .22, -.5 + .16 * i) for i in range(7)]; put(st('end'), under(en('end') - st('end') + .6), .55); [put(L('end', 0) + 1.8 * i, bubbles(.9), .14, .6 - .3 * i) for i in range(5)]; put(C('end', 'good') + .5, stamp(), 1.); put(C('end', 'good') + 1.7, bubbles(.7), .35, .4); put(st('credit'), under(en('credit') - st('credit')), .35); put(st('credit') + .5, bubbles(5.), .12)
    return buf[:int(total * SR)]


def main():
    v, r = sf.read(HERE / 'build/voice.wav'); assert r == SR; total = round(M.timeline()['duration'] * 30) / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v)
    compose(); m = np.pad(play(total), ((0, 2), (0, 0)))[:n]; fx = effects(total)[:n]; fx = np.pad(fx, ((0, n - len(fx)), (0, 0)))
    t = tt(1.4); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 5.5)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; f = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(f(np.where(env, 1., 0.), .55) * 1.35, 0, 1)      # the band steps back while someone speaks
    lv = np.sqrt(np.maximum(f((m ** 2).mean(1), 1.6), 0)) + 1e-5; m *= np.clip((np.median(lv[lv > .001]) / lv) ** .62, .3, 5.)[:, None]      # a solo cello and a full band end up nearer each other
    m *= .050 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.25 - .85 * duck)[:, None]; x = room(fx, .07) * (.62 - .22 * duck)[:, None]
    y = v[:, None] + w + x; fade = np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.5 * SR)))[:, None]; y *= fade
    sf.write(HERE / 'build/premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    q = int(.004 * SR); gain = uniform_filter1d(np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]
    sf.write(HERE / 'build/mix.wav', y, SR, subtype='PCM_24'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}'); R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6) if len(z) else -99
    for s in M.shots(): i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; print(f'{s.id:10} voice {R(v[i:j][a]):6.1f}  music under it {R(w[i:j][a]):6.1f}  effects under it {R(x[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main()

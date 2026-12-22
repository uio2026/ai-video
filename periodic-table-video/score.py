"""The sound: original dinner music, the noises of the room, and the mix. python score.py writes build/mix.wav.

The music is written here as notes and played by a sound font (tinysoundfont). The tune is in D minor and has two holes in
it: two beats where nobody plays. They are filled when the two missing guests, gallium and germanium, sit down, and from then
on the tune is whole. The families of elements have their own instruments: plucked strings for the metals that fizz, a
harpsichord for the halogens, a glass harmonica for the gases that do nothing, and an oboe for hydrogen, who has no family.
"""
import math, pathlib, re, subprocess
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
import table as M
HERE = pathlib.Path(__file__).parent; SR = 48000
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), 'o': (0, 3, 6, 9)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(harp=(0, 0, 46, 50), pizz=(1, 0, 45, 40), hpsi=(2, 0, 6, 82), glass=(3, 0, 98, 64), oboe=(4, 0, 68, 74), viol=(5, 0, 40, 46), strs=(6, 0, 48, 64), cello=(7, 0, 42, 70), bass=(8, 0, 43, 64), cel=(10, 0, 8, 84), flute=(11, 0, 73, 54), timp=(12, 0, 47, 60), clar=(13, 0, 71, 78), piano=(14, 0, 0, 60), bell=(15, 0, 14, 64), kit=(9, 128, 0, 64))
EV = []                                                  # (time, instrument, key, velocity, length)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

# The number after the last dot is the length in beats: C5 is one beat, C5.5 a half, C5.1.5 one and a half. Four beats to a bar.
# An x marks the two notes that are missing until their guests arrive.
TUNE = 'D5.1.5 E5.5 F5 A5|Bb5.1.5 A5.5 G5 xD6|C6 Bb5.5 A5.5 G5 E5|F5.2 xC6 A5|D5.1.5 E5.5 F5 Bb5|A5.5 G5.5 F5 E5 G5|E5.2 C#5 E5|D5.3 r'
TUNE_C = 'Dm Gm C7 F Bb Gm A7 Dm'.split()
COURT = 'D5.5 F5.5 A5 D5.5 F5.5 A5|G5.5 A5.5 Bb5 A5.5 G5.5 F5|E5.5 G5.5 C6 E5.5 G5.5 Bb5|A5.5 G5.5 F5 r.2|D5.5 F5.5 Bb5 F5.5 D5.5 F5|E5.5 F5.5 G5 F5.5 E5.5 D5|C#5.5 E5.5 A5 G5.5 E5.5 C#5|D5 A4 D5 r'
COURT_C = 'Dm Gm C7 F Bb Gm A7 Dm'.split()
HUSH = 'A4.3 D5|F5.3 E5|D5.3 C5|Bb4.4|G4.3 Bb4|D5.3 C5|A4.2 G4 E4|F4.4'
HUSH_C = 'Dm Bb Gm Gm Eb Bb A7 Dm'.split()
SUN = 'D5.1.5 E5.5 F#5 A5|B5.1.5 A5.5 G5 D6|C#6 B5.5 A5.5 G5 E5|F#5.2 C#6 A5|D5.1.5 E5.5 F#5 B5|A5.5 G5.5 F#5 E5 G5|E5.2 C#5 E5|D5.3 r'
SUN_C = 'D G A7 D Bm Em A7 D'.split()
WHOLE = 1e9                                              # when the tune is complete


def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.92, holes=None):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(x?)(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[3] else .5 if m[3] == '5' else float(m[3]); t = t0 + b * beat
        if m[2] != 'r' and t < t1 - .08 and (not m[1] or t > WHOLE): note(t, 'cel' if m[1] else ins, midi(m[2]) + tr, v + 4 * (b % 4 == 0) + 10 * bool(m[1]), min(d * beat * leg, max(.08, t1 - t)))
        b += d
    return b
def comp(cs, t0, t1, beat, kind, v, tr=0, bass='bass'):
    n = int((t1 - t0) / beat + .02)
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, 4); root, ch = chord(cs[bar % len(cs)]); lo = 28 + (root + tr - 4) % 12; hi = sorted((lambda k: k + 12 * (k < 54))(48 + (root + tr + x) % 12) for x in ch)
        if kind == 'candle':
            if b == 0: note(t, bass, lo + 12, v - 4, beat * 3.6)
            for q in (0, 1): note(t + q * beat / 2, 'harp', (lo + 24 if b + q == 0 else hi[(2 * b + q) % len(hi)] + 12 * (b == 2)), v - 8 * q - 3 * (b % 2), beat * 1.6)
        if kind == 'court':
            if b % 2 == 0: note(t, 'pizz', lo + 12 + 7 * (b == 2 and lo < 34), v + 4, beat * .5)
            else: [note(t, 'hpsi', h, v - 12, beat * .4) for h in hi[:3]]
        if kind == 'pad' and b == 0: [note(t, 'strs', h, v - 14, beat * 3.9) for h in hi[:3]]; note(t, 'cello', lo + 12, v, beat * 3.8)
        if kind == 'full':
            if b == 0: [note(t, 'strs', h, v - 8, beat * 3.9) for h in hi[:3]]; note(t, bass, lo + 12, v + 4, beat * 3.6); note(t, 'timp', lo + 12, v - 14, .7) if bar % 2 == 0 else None
            for q in (0, 1): note(t + q * beat / 2, 'harp', hi[(2 * b + q) % len(hi)] + 12 * (b >= 2), v - 6 * q, beat * 1.4)
def tune(s, cs, t0, t1, beat, kind, lead, v, tr=0, low=-6):
    """Play a tune round and round until t1, at a tempo near the one asked for that ends on a bar line."""
    b = (t1 - t0) / max(4, 4 * round((t1 - t0) / beat / 4)); t = t0
    while t < t1 - .3:
        for ins, oc, dv in lead: melody(s, t, b, ins, v + dv, tr + 12 * oc, t1)
        t += 32 * b
    comp(cs, t0, t1, b, kind, v + low, tr); return b
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]


def compose():
    global WHOLE
    S = {s.id: s for s in M.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; K = lambda i, k, j: S[i].start + S[i].cap(k, j); st = lambda i: S[i].start; en = lambda i: S[i].end
    WHOLE = C('arrivals', 'gallium') - .2; Q = 60 / 84; J = 60 / 126
    # the letter: hushed, then the number that is wrong, then the number that is right
    tune(HUSH, HUSH_C, .4, C('letter', 'four') - .5, Q, 'candle', (('clar', 0, 0),), 62); hold('D3 A3 C#4', C('letter', 'wrong'), 2.2, 'strs', 74); tune(HUSH, HUSH_C, L('letter', 2) + 1.4, L('letter', 4) - .3, Q, 'pad', (('oboe', 0, 0),), 62); k = C('letter', 'five', 1); hold('D3 A3 D4 F#4 A4', k, 2.2, 'strs', 72); hold('D5 F#5 A5 D6', k, 2., 'cel', 74)
    # the title: candle after candle, up the scale of D minor
    t = st('title'); ks = [62 + 12 * (i // 7) + (0, 2, 3, 5, 7, 8, 10)[i % 7] for i in range(22)]; [note(t + .5 + .115 * i, 'harp', k, 58 + i, 1.4) for i, k in enumerate(ks)]; [note(t + .5 + .23 * i, 'glass', k, 50, .8) for i, k in enumerate(ks[::2])]; hold('D3 A3 D4 F4', t + .5, 4.6, 'strs', 62); hold('D2 D3', t + .5, 4., 'bass', 70); melody('A5.5 D6.5 F6 E6 D6.2', t + 3.0, .42, 'viol', 78)
    a = K('party', 2, 0); tune(TUNE, TUNE_C, st('party') + .3, a - .5, Q, 'candle', (('flute', 0, 0),), 64)
    x = C('party', 'explodes'); tune(COURT, COURT_C, a - .1, x - .1, J, 'court', (('hpsi', 0, 6), ('clar', 0, 0)), 70); note(x, 'timp', 'D2', 112, 1.4); note(x, 'kit', 49, 72, 1.2); tune(COURT, COURT_C, x + 1., C('party', 'each') - .3, J, 'court', (('hpsi', 0, 6), ('clar', 0, 0)), 68); tune(TUNE, TUNE_C, C('party', 'each') - .1, en('party') - .1, Q, 'candle', (('viol', 0, 0),), 68)
    # one at a time; the metals that fizz are plucked
    tune(COURT, COURT_C, st('line') + .2, L('line', 1) - .3, J * 1.15, 'court', (('pizz', 0, 10),), 64); tune(TUNE, TUNE_C, L('line', 1) - .1, en('line') - .1, Q * .92, 'candle', (('pizz', 0, 14), ('clar', -1, -4)), 60)
    for i, q in enumerate((C('line', 'fizzes'), C('line', 'fizzes', 1), C('line', 'back'))): [note(q + .07 * j, 'pizz', k + 12 * (i > 1), 84 + 6 * i, .5) for j, k in enumerate((62, 69, 74, 78, 81))]
    # the scale itself, one note for every guest, and the same notes in alphabetical order
    import scenes; who = scenes.QUEUE[1:16]; al = sorted(who, key=lambda i: M.SYM[i]); n = C('octaves', 'notes') - .2; pit = lambda j: 62 + 12 * (j // 7) + (0, 2, 4, 5, 7, 9, 11)[j % 7]
    tune(HUSH, HUSH_C, st('octaves') + .2, n - .3, Q, 'pad', (('cello', 0, 6),), 60); [note(n + .15 * j, 'piano', pit(j), 84, .5) for j in range(15)]; [note(n + .15 * j, 'cel', pit(j) + 12, 66, .5) for j in range(15)]; g = C('octaves', 'alphabetical') + 1.3; p = L('octaves', 2) - .5; [note(g + .14 * b, 'piano', pit(who.index(i)), 80, .3) for b, i in enumerate(al) if g + .14 * b < p]; [note(g + .14 * b, 'hpsi', pit(who.index(i)), 74, .3) for b, i in enumerate(al) if g + .14 * b < p]
    tune(HUSH, HUSH_C, L('octaves', 2) + .1, C('octaves', 'gave') - .1, Q, 'pad', (('oboe', 0, 0),), 58); melody('A4.5 D5.5 F#5.5 A5.1.5', C('octaves', 'medal') - .1, .22, 'flute', 80); hold('D3 A3 D4 F#4', C('octaves', 'medal') - .1, 1.2, 'strs', 64)
    f = C('fold', 'start') - .2; tune(TUNE, TUNE_C, st('fold') + .2, L('fold', 2) - .3, Q * .85, 'candle', (('viol', 0, 0),), 66); q = C('fold', 'fizz') - .2; r = C('fold', 'bleach') - .2; [note(q + .16 * j, 'pizz', k, 88, .6) for j, k in enumerate((62, 65, 69, 74, 69, 74, 77, 81))]; [note(r + .16 * j, 'hpsi', k, 88, .4) for j, k in enumerate((69, 74, 77, 81, 79, 76, 73, 74))]
    tune(TUNE, TUNE_C, st('mendeleev') + .3, L('mendeleev', 1) - .4, Q, 'pad', (('cello', -1, 10),), 64); a, e = L('mendeleev', 1) - .2, C('mendeleev', 'evidence'); [note(a + .19 * i, ('harp', 'glass', 'cel')[i % 3], 62 + (0, 4, 7, 11, 14, 18, 21, 25)[(i * 5) % 8] + (i // 8) % 2 * 2, 58, 1.6) for i in range(int((e - a) / .19))]; hold('G2 D3 B3 F#4', a, e - a, 'strs', 54); tune(COURT, COURT_C, L('mendeleev', 3) - .1 if len(S['mendeleev'].lines) > 3 else e + 1.2, en('mendeleev') - .1, J * 1.1, 'court', (('clar', 0, 0),), 62)
    # the gap: the tune with its two holes, then silence round two empty chairs
    m, h = C('gap', 'moved') - .1, C('gap', 'left') - .1; tune(TUNE, TUNE_C, st('gap') + .3, L('gap', 2) - .4, Q, 'candle', (('clar', 0, 0),), 62); tune(TUNE, TUNE_C, L('gap', 2) - .1, h - .4, Q, 'pad', (('viol', 0, 0),), 64); note(h + .5, 'bell', 'D4', 56, 3); note(h + 1.4, 'bell', 'A3', 52, 3); tune(TUNE, TUNE_C, L('gap', 4) - .2, en('gap') - .1, Q * 1.1, 'candle', (('flute', 0, 0),), 60)
    tune(COURT, COURT_C, st('neighbours') + .3, L('neighbours', 1) - .3, J * 1.2, 'court', (('hpsi', 0, 0),), 62); q = L('neighbours', 2); tune(TUNE, TUNE_C, L('neighbours', 1) - .1, q - .3, Q, 'candle', (('clar', 0, 0),), 60)
    for i, (w, ins, k) in enumerate((('heavier', 'cello', 'D3'), ('lighter', 'flute', 'A5'), ('softer', 'pizz', 'F4'), ('shinier', 'cel', 'D6'))): note(C('neighbours', w), ins, k, 84, 1.6)
    hold('D3 A3 E4 F4', q, 6., 'strs', 52); m = C('neighbours', 'somewhere'); hold('D3 G3 Bb3 D4', m + .4, 2.4, 'strs', 66); note(m + .6, 'cel', 'G5', 78, 2.)
    # they arrive, and the holes are filled
    ga, sc, ge = C('arrivals', 'gallium'), C('arrivals', 'scandium'), C('arrivals', 'germanium'); [(note(t, 'cel', k, 92, 2.), note(t, 'glass', k, 80, 2.4), hold(c, t, 2.4, 'strs', 72)) for t, k, c in ((ga, 'D6', 'G3 Bb3 D4'), (sc, 'A5', 'F3 A3 D4'), (ge, 'C6', 'F3 A3 C4'))]
    tune(COURT, COURT_C, ga + 1.6, sc - .6, J * 1.1, 'court', (('clar', 0, 0),), 60); tune(COURT, COURT_C, ge + 1.8, L('arrivals', 3) - .3, J * 1.1, 'court', (('clar', 0, 0), ('hpsi', 0, 0)), 62); tune(TUNE, TUNE_C, L('arrivals', 3) - .1, en('arrivals') + 0., Q * .8, 'full', (('viol', 0, 6),), 74)
    tune(COURT, COURT_C, st('wrong') + .2, L('wrong', 1) - .3, J * 1.1, 'court', (('clar', -1, 6),), 62); tune(HUSH, HUSH_C, L('wrong', 1) - .1, C('wrong', 'coming') - .2, Q, 'pad', (('flute', 1, 0),), 56); melody('A4 G4 E4 D4.2', C('wrong', 'coming') + .3, .3, 'clar', 72, -12)
    # the lazy ones: a glass harmonica that has all the time in the world
    tune(TUNE, TUNE_C, st('noble') + .3, C('noble', 'gas') - .4, Q, 'candle', (('clar', 0, 0),), 60); a = C('noble', 'argon'); hold('D3 A3', C('noble', 'gas') - .2, a - C('noble', 'gas'), 'strs', 46); tune(HUSH, HUSH_C, a, C('noble', 'family') - .4, Q * 1.25, 'pad', (('glass', 1, 16),), 56); f = C('noble', 'family') - .2; [note(f + .5 + .28 * j, 'glass', k, 92, 3.) for j, k in enumerate(('D5', 'F5', 'A5', 'C6', 'E6'))]; tune(TUNE, TUNE_C, C('noble', 'whole') - .3, en('noble') - .1, Q, 'candle', (('glass', 0, 24), ('viol', -1, -4)), 62)
    # a step for every element
    tune(HUSH, HUSH_C, st('moseley') + .2, L('moseley', 1) + .1, Q, 'pad', (('oboe', 0, 0),), 58); y = L('moseley', 2); tune(TUNE, TUNE_C, y - .1, C('moseley', 'measured') - .2, Q * .9, 'candle', (('clar', 0, 0),), 62); a, b = C('moseley', 'measured'), C('moseley', 'steps'); [note(a + (b - a) * j / 10, 'piano', 62 + j, 78, .9) for j in range(11)]; two = C('moseley', 'two'); [note(two + .42 * (j - 1), 'cel', 74 + j, 74, .8) for j in range(11)]; hold('D3 A3 D4', b, 6, 'strs', 50)
    w = C('moseley', 'empty') - .4; tune(TUNE, TUNE_C, L('moseley', 4) - .1, w - .1, Q * .85, 'full', (('viol', 0, 0),), 66); [note(w + .3 * j, 'bell', k, 60, 1.6) for j, k in enumerate(('D4', 'F4', 'A4', 'D5'))]; note(L('moseley', 5) + 2.0, 'cello', 'D3', 56, 3.2)
    # layers: two, eight, eight, eighteen
    for w_, m_, k in (('two', 0, 2), ('eight', 0, 8), ('eight', 1, 8), ('eighteen', 0, 18)): q = C('shells', w_, m_); [note(q + .055 * j, 'harp', 62 + (0, 3, 7, 10)[j % 4] + 12 * (j // 4 % 3), 76, .7) for j in range(k)]
    e = C('shells', 'electrons') - .2; tune(TUNE, TUNE_C, e, L('shells', 2) - .3, Q, 'candle', (('clar', 0, 0),), 60); tune(COURT, COURT_C, L('shells', 2) - .1, L('shells', 3) - .2, J * 1.15, 'court', (('pizz', 0, 8),), 60); hold('D3 A3 E4', L('shells', 3) - .1, 4., 'strs', 52); hold('D5 A5 E6', C('shells', 'none') + .1, 3.4, 'glass', 82); tune(TUNE, TUNE_C, L('shells', 4) - .1, en('shells') - .1, Q * .9, 'candle', (('viol', 0, 0),), 64)
    # hydrogen, looking for a seat
    a, b, d = L('hydrogen', 1) - .3, L('hydrogen', 2) - .2, C('hydrogen', 'never') - .2; tune(COURT, COURT_C, st('hydrogen') + .2, a, J * 1.1, 'court', (('oboe', 0, 6),), 62); tune(COURT, COURT_C, a + .1, b - .3, J, 'court', (('oboe', 0, 8),), 62, 2); tune(HUSH, HUSH_C, b, d - .1, Q, 'pad', (('oboe', 0, 6),), 60); melody('A4.5 D5.5 F5.5 E5.5 C#5 r|A4.5 D5.5 F5.5 G5.5 E5.2', d, .30, 'oboe', 78)
    f, u, sh, og = L('made', 1), L('made', 2), L('made', 3), C('made', 'handful') - .3; tune(HUSH, HUSH_C, st('made') + .2, f - .3, Q, 'pad', (('clar', 0, 0),), 58); hold('Bb2 F3 D4 A4', C('made', 'found'), 3., 'strs', 66); note(C('made', 'found'), 'cel', 'A5', 88, 2); tune(COURT, COURT_C, f + 3.6, u - .3, J * 1.1, 'court', (('clar', 0, 0),), 60)
    [note(u + .9 + .16 * j, 'piano', 50 + j, 70 + j, .35) for j in range(26)]; tune(TUNE, TUNE_C, u - .1, sh - .3, Q * .8, 'candle', (('viol', 0, 0),), 64); [note(sh + .2 * i * (1 + .02 * i), 'cel', 93 - (i * 7) % 12 - i // 3, 66 - i, .15) for i in range(24)]; hold('D3 A3 C4 E4', sh, og - sh, 'strs', 50); [note(og + q, 'glass', 'D7', 110, .15) for q in (.3, 1.2, 2., 2.4, 3.4, 5.2, 6.4)]; melody('D5.5 C#5.5 D5', C('made', 'coats') + .3, .26, 'pizz', 86)
    # everybody is here: the tune in the major
    a = st('full') + .1; n = C('full', 'next') - .3; tune(SUN, SUN_C, a, L('full', 1) - .2, Q * .72, 'full', (('viol', 0, 10), ('flute', 0, 6)), 82); tune(HUSH, HUSH_C, L('full', 1), en('full') - .1, Q, 'pad', (('clar', 0, 0),), 58)
    m = C('end', 'mendelevium'); tune(HUSH, HUSH_C, st('end') + .3, m - .5, Q, 'candle', (('cello', 0, 8),), 60); hold('D3 A3 D4 F#4', m, 2.6, 'strs', 72); hold('D5 A5 D6', m, 2.6, 'cel', 82); a, h = L('end', 2) - .1, L('end', 4); tune(SUN, SUN_C, a, L('end', 3) - .2, Q, 'candle', (('viol', 0, 4),), 68); hold('A2 E3 G3 C#4', L('end', 3), 1.4, 'strs', 62); hold('D2 D3 A3 D4 F#4 A4', C('end', 'right'), 2.6, 'strs', 80); hold('D4 F#4 A4 D5', C('end', 'right'), 2.4, 'harp', 84)
    melody('A4.5 D5.5 F#5.5 E5.5 C#5 r|A4.5 D5.5 F#5.5 G5.5 E5.2', h + .9, .28, 'oboe', 80)
    a, z = st('credit') + .1, en('credit') - 3.0; tune(SUN, SUN_C, a, z, Q * .8, 'full', (('viol', 0, 6), ('oboe', 0, 0)), 76); hold('D2 D3 A3 D4 F#4 D5', z, 2.6, 'strs', 78); hold('D4 A4 D5 F#5 A5 D6', z, 2.6, 'harp', 80); note(z, 'cel', 'D6', 84, 2.4)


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
rng = np.random.default_rng(50); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def flare(d=.55): t = tt(d); return hiss(d, 200, 2400) * np.minimum(1, t * 30) * np.exp(-t * 6) + .35 * hiss(d, 2500, 9000) * np.exp(-t * 30)       # a wick taking fire
def scrape(d=.5): t = tt(d); f = 170 + 60 * np.sin(2 * np.pi * 1.1 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) > .7) * np.sin(np.pi * t / d) * .5 + hiss(d, 300, 1800) * np.sin(np.pi * t / d) * .6       # a chair on boards
def thud(f=62): t = tt(.4); return np.sin(2 * np.pi * (f * t + 12 * (1 - np.exp(-t * 40)))) * np.exp(-t * 14) + .3 * hiss(.4, 200, 1500) * np.exp(-t * 50)
def clink(f=2300): t = tt(.9); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((.6, 1, 7), (.4, 2.32, 11), (.25, 4.25, 18)))
def fizz(d=1.4): t = tt(d); return hiss(d, 3000, 11000) * np.minimum(1, t * 12) * np.exp(-t * 2.2) * (.6 + .4 * (rng.random(len(t)) > .5))
def boom(): t = tt(2.); return hiss(2., 60, 900) * np.exp(-t * 3.4) * 1.4 + np.sin(2 * np.pi * (44 * t + 9 * (1 - np.exp(-t * 20)))) * np.exp(-t * 3) + .4 * hiss(2., 1500, 7000) * np.exp(-t * 7)
def paper(d=.28): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2) * (.6 + .4 * np.sin(t * 190))
def drop(): t = tt(.2); return np.sin(2 * np.pi * (520 * t + 1900 * t * t)) * np.exp(-t * 22)
def puff(d=.5): t = tt(d); return hiss(d, 250, 2200) * np.minimum(1, t * 25) * np.exp(-t * 8)
def rumble(d): t = tt(d); return hiss(d, 40, 260) * np.sin(np.pi * t / d)
def spark(): t = tt(.08); return hiss(.08, 2000, 12000) * np.exp(-t * 60)
def tick(): t = tt(.06); return hiss(.06, 1400, 6000) * np.exp(-t * 110)
def pen(d=.4): t = tt(d); return hiss(d, 2500, 9000) * (.5 + .5 * np.sin(2 * np.pi * 8 * t)) * np.sin(np.pi * t / d)


def effects(total):
    buf = np.zeros((int((total + 2) * SR), 2)); S = {s.id: s for s in M.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; K = lambda i, k, j: S[i].start + S[i].cap(k, j); st = lambda i: S[i].start; en = lambda i: S[i].end
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    put(.3, flare(), .5, -.1); put(C('letter', 'melts'), drop(), .4); [put(C('letter', 'melts') + .5 + .5 * i, drop(), .22, .1 * i) for i in range(3)]; put(C('letter', 'publishes') - .1, pen(), .6, .5); put(C('letter', 'wrong'), pen(.3), 1.1, .5); put(C('letter', 'russian') - .3, paper(.4), .8, .5); put(C('letter', 'five', 1) - .05, clink(1900), .16, .4)
    t = st('title'); [put(t + .5 + .042 * j, flare(.3), .13, -.7 + 1.4 * j / 62) for j in range(62)]
    put(K('party', 0, 1), scrape(), .5, .1); a = K('party', 2, 0); r_ = rng.uniform(size=(40, 3)); [put(a + (C('party', 'explodes') - a) * x, (clink(1700 + 1500 * y), scrape(.35), thud(90))[int(z * 3)], (.07, .22, .2)[int(z * 3)], 2 * y - 1) for x, y, z in r_]; x = C('party', 'explodes'); put(x, boom(), 1.3); put(x + .3, fizz(2.), .5); put(C('party', 'plates') - .1, clink(1500), .4); put(C('party', 'plates') + .1, clink(2600), .3, .3); [put(C('party', 'soup') + .15 * i, drop(), .4, .1 * i) for i in range(3)]; [put(C('party', 'each') + .25 * j, spark(), .3, .6) for j in range(4)]
    [put(C('line', 'weigh') + .1 * j, tick(), .4, -.6 + .1 * j) for j in range(12)]; put(C('line', 'fizzes'), fizz(), .5); put(C('line', 'fizzes', 1), fizz(1.8), .7); put(C('line', 'back'), boom(), .9); put(C('line', 'back') + .2, fizz(2.), .5); [put(C('line', 'seven', q) + .13 * j, tick(), .7, -.4 + .1 * j) for q in (0, 1) for j in range(7)]
    k0 = C('octaves', 'alphabetical') - .3; [put(k0 + .1 * i, scrape(.45), .24, -.8 + .11 * i) for i in range(15)]; k1 = L('octaves', 2) - .5; [put(k1 + .08 * i, scrape(.35), .16, -.8 + .11 * i) for i in range(15)]; put(C('octaves', 'print') - .1, paper(.4), .8); put(C('octaves', 'medal') - .05, clink(2100), .22)
    f = C('fold', 'start') - .2; [put(f + .10 * j, scrape(.5), .2, -.8 + .1 * j) for j in range(16)]; [put(f + 1.2 + .1 * j, thud(80), .2, -.7 + .09 * j) for j in range(16)]; put(C('fold', 'fizz') - .1, fizz(), .4, -.6); put(C('fold', 'bleach') - .1, puff(), .6, .6)
    put(C('mendeleev', 'writing'), pen(.8), .5, -.3); a, e = C('mendeleev', 'cards'), C('mendeleev', 'evidence'); [put(a - .5 + .11 * i, paper(.2), .30, rng.uniform(-.8, .8)) for i in range(26)]; [put(e + .4 + .03 * i, paper(.15), .22, rng.uniform(-.8, .8)) for i in range(26)]
    m, h = C('gap', 'moved') - .1, C('gap', 'left') - .1; put(m, scrape(1.6), .6, .2); put(m + 1.7, thud(), .5, .4); put(h, rumble(1.6), 1.); put(h + 1.55, thud(50), .7); [put(C('neighbours', w) - .3, paper(.4), .7, p) for w, p in (('aluminium', -.3), ('silicon', .2))]; q = C('neighbours', 'neighbours') - .6; put(q, rumble(1.4), .6); put(C('neighbours', 'somewhere') + .5, clink(1700), .14)
    for w, p in (('gallium', -.1), ('scandium', -.3), ('germanium', .1)): put(C('arrivals', w) - .35, scrape(.6), .6, p); put(C('arrivals', w), flare(), .8, p)
    [put(C('wrong', 'nine') + .06 * j, tick(), .5) for j in range(9)]; l = C('wrong', 'laid'); put(l, rumble(1.2), .8); put(l + 1.15, thud(50), .6); put(C('wrong', 'coming'), rumble(1.6), .9)
    put(C('noble', 'argon'), flare(.9), .6, .2); f = C('noble', 'family') - .2; put(f, rumble(2.2), .7); [put(f + .28 * j + .85, thud(56 + 4 * j), .35, .2) for j in range(5)]; [put(f + .28 * j + .55, flare(), .35, .2) for j in range(5)]
    a, b = C('moseley', 'measured'), C('moseley', 'steps'); [put(a + (b - a) * j / 10, spark(), .8, -.5 + .1 * j) for j in range(11)]; w = C('moseley', 'empty') - .4; [put(w + .3 * j, thud(70), .4, -.4 + .25 * j) for j in range(4)]; put(L('moseley', 5) + 2.6, puff(.8), .35)
    a, b, d = C('hydrogen', 'belongs') - .4, C('hydrogen', 'never') - .8, C('hydrogen', 'sits') ; put(a, scrape(2.), .5, -.2); put(a + 2., thud(), .4, .4); put(b, scrape(1.8), .45, 0); f = C('made', 'found'); put(C('made', 'gone'), puff(), .5); put(f - .4, scrape(.6), .5); put(f, flare(), .7); u, sh, og = L('made', 2), L('made', 3), C('made', 'handful') - .3; [put(u + .9 + .16 * j, spark(), .4, -.7 + .05 * j) for j in range(26)]; [put(sh + .5 + .23 * i, puff(.25), .16, rng.uniform(-.7, .7)) for i in range(20)]; [put(og + q, spark(), 1.1, .1) for q in (.3, 1.2, 2., 2.4, 3.4, 5.2, 6.4)]
    t = st('full'); [put(t + .15 + .012 * i, flare(.3), .07, -.7 + 1.4 * i / 118) for i in range(0, 118, 2)]; r = C('full', 'row') - .5; put(r, rumble(1.8), .9, -.5); put(r + 1.4, thud(48), .7, -.5); put(C('end', 'mendelevium') - .3, scrape(.6), .5); put(C('end', 'mendelevium'), flare(.9), .9); h = L('end', 4); put(h - .3, thud(), .3, .2); [put(st('credit') + 2.6 + .052 * j, puff(.22), .08, rng.uniform(-.8, .8)) for j in range(0, 118, 2)]
    return buf[:int(total * SR)]


def main():
    v, r = sf.read(HERE / 'build/voice.wav'); assert r == SR; total = round(M.timeline()['duration'] * 30) / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v)
    compose(); m = np.pad(play(total), ((0, 2), (0, 0)))[:n]; fx = effects(total)[:n]; fx = np.pad(fx, ((0, n - len(fx)), (0, 0)))
    t = tt(1.4); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 5.5)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; f = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(f(np.where(env, 1., 0.), .55) * 1.35, 0, 1)      # the band steps back while someone speaks
    lv = np.sqrt(np.maximum(f((m ** 2).mean(1), 1.6), 0)) + 1e-5; m *= np.clip((np.median(lv[lv > .001]) / lv) ** .62, .3, 5.)[:, None]      # a solo clarinet and a full band end up nearer each other
    m *= .050 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.25 - .85 * duck)[:, None]; x = room(fx, .07) * (.62 - .22 * duck)[:, None]
    y = v[:, None] + w + x; fade = np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.5 * SR)))[:, None]; y *= fade
    sf.write(HERE / 'build/premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    q = int(.004 * SR); gain = uniform_filter1d(np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]
    sf.write(HERE / 'build/mix.wav', y, SR, subtype='PCM_24'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}'); R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6) if len(z) else -99
    for s in M.shots(): i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; print(f'{s.id:10} voice {R(v[i:j][a]):6.1f}  music under it {R(w[i:j][a]):6.1f}  effects under it {R(x[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main()

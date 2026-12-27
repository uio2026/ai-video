"""The sound: an original cafe waltz, the office's noises, and the mix. python score.py writes build/mix.wav.

The music is written here as notes and played by a sound font (tinysoundfont): piano, violin, accordion, clarinet and
bass, in F. The waltz always stops on the chord before the last one. The last chord comes once, near the end of the film,
when somebody finally brings the waiting sentence a chair.
"""
import math, pathlib, re, subprocess
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
import press as M
HERE = pathlib.Path(__file__).parent; SR = 48000
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), 'o': (0, 3, 6, 9)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(piano=(0, 0, 0, 58), viol=(1, 0, 40, 46), acc=(2, 0, 21, 82), clar=(3, 0, 71, 76), bass=(4, 0, 32, 64), harp=(5, 0, 46, 50), pizz=(6, 0, 45, 54), cel=(7, 0, 8, 84), strs=(8, 0, 48, 64), kit=(9, 128, 0, 64), bsn=(10, 0, 70, 44), wood=(11, 0, 115, 88), mute=(12, 0, 59, 40), timp=(13, 0, 47, 64))
EV = []                                                  # (time, instrument, key, velocity, length)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

# The number after the last dot is the length in beats: C5 is one beat, C5.5 a half, C5.1.5 one and a half. Three beats to a bar.
WALTZ = 'A4.2 C5|F5.2 E5|D5.2 A4|C5.3|Bb4.2 D5|G5.2 F5|E5.2 D5|C5.3|A4.2 C5|F5.2 A5|G5.2 F5|D5.3|Bb4 D5 G5|F5.2 D5|C5 D5 E5|G5.2 r'
WALTZ_C = 'F F Dm F Gm Gm C7 C7 F F Bb Gm Gm Bb C7 C7'.split()
OFFICE = 'C5.5 C5.5 A4 A4|D5.5 D5.5 Bb4 Bb4|C5.5 Bb4.5 A4.5 G4.5 F4|G4.2 r|C5.5 C5.5 A4 A4|D5.5 D5.5 F5 D5|C5.5 D5.5 E5.5 F5.5 G5|E5.2 r'
OFFICE_C = 'F Bb F C7 F Bb C7 C7'.split()
DOUBT = 'D5.3|F5.2 E5|D5.2 Bb4|A4.3|G4.2 Bb4|A4.2 F4|E4.2 C#5|A4.3'
DOUBT_C = 'Dm Dm Gm Dm Gm Dm A7 A7'.split()
NUMBER = 'F5.5 A5.5 C6.5 A5.5 G5.5 A5.5|D5.5 F5.5 Bb5.5 F5.5 E5.5 F5.5|C5.5 E5.5 G5.5 Bb5.5 A5.5 G5.5|A5 F5 r|F5.5 A5.5 C6.5 A5.5 D6.5 C6.5|Bb5.5 A5.5 G5.5 F5.5 E5.5 D5.5|C5.5 D5.5 E5.5 G5.5 Bb5.5 A5.5|G5.2 r'
NUMBER_C = 'F Bb C7 F F Gm C7 C7'.split()


def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.90):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); t = t0 + b * beat
        if m[1] != 'r' and t < t1 - .08: note(t, ins, midi(m[1]) + tr, v + 6 * (b % 2 == 0), min(d * beat * leg, max(.08, t1 - t)))
        b += d
    return b
def comp(cs, t0, t1, beat, kind, v, tr=0, ins='piano', bass='bass', drums=1.):
    """The left hand of the band until t1: one low note, two chords."""
    n = int((t1 - t0) / beat + .02)
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, 3); root, ch = chord(cs[bar % len(cs)]); lo = 28 + (root + tr - 4) % 12; hi = sorted((lambda k: k + 12 * (k < 54))(48 + (root + tr + x) % 12) for x in ch)
        if kind == 'waltz':
            if b == 0: note(t, bass, lo + 7 * (bar % 2 and lo < 34), v + 6, beat * .8)
            else: [note(t, ins, h, v - 12 - 3 * (b == 2), beat * .42) for h in hi]
            if drums: note(t, 'kit', 44 if b else 36, (v - 26 + 4 * (b == 0)) * drums, .1)
        if kind == 'office':
            if b == 0: note(t, bass, lo, v + 4, beat * .4); note(t, 'bsn', lo + 12, v - 10, beat * .3)
            else: [note(t, 'pizz', h, v - 8, beat * .3) for h in hi[:3]]
            if drums: note(t, 'wood', 62 if b == 0 else 70, (v - 14) * drums, .05); note(t + beat / 2, 'wood', 70, (v - 24) * drums, .05)
        if kind == 'still':
            if b == 0: note(t, 'harp', lo + 12, v, beat * 2.8)
            else: note(t, 'harp', hi[(b + bar) % len(hi)], v - 10, beat * 2)
        if kind == 'dark':
            if b == 0: note(t, bass, lo, v + 4, beat * 2.6); [note(t, 'strs', h, v - 20, beat * 2.9) for h in hi[:3]]
            if b == 2 and drums: note(t, 'timp', lo + 12, v - 14, .5)
def fit(t0, t1, beat, per=3):
    """A tempo near the one asked for that ends on a bar line."""
    return (t1 - t0) / max(per, per * round((t1 - t0) / beat / per))
def tune(s, cs, t0, t1, beat, kind, lead, v, tr=0, loop=48, low=-6, **k):
    b = fit(t0, t1, beat); t = t0
    while t < t1 - .3:
        for ins, oc, dv in lead: melody(s, t, b, ins, v + dv, tr + 12 * oc, t1)
        t += loop * b
    comp(cs, t0, t1, b, kind, v + low, tr, **k); return b
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]
def run(t, ks, ins, v, gap=.09): [note(t + gap * i, ins, k, v + 2 * i, .8) for i, k in enumerate(ks.split())]


def compose():
    S = {s.id: s for s in M.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; K = lambda i, k, j: S[i].start + S[i].cap(k, j); st = lambda i: S[i].start; en = lambda i: S[i].end
    W, O = 60 / 152, 60 / 138; lead = (('viol', 0, 0), ('acc', 0, -14)); cafe = (('acc', 0, 0), ('clar', 0, -8))
    def hang(t, v=70): hold('C3 Bb3 E4 G4', t, 1.1, 'piano', v); note(t, 'viol', 'G5', v, 1.1)                       # the chord before the last
    # the radio: a dance band far away, a solemn moment for the famous line, then an awkward stop
    a = K('radio', 1, 2) - .1; tune(WALTZ, WALTZ_C, .3, a - .5, W, 'waltz', (('clar', 0, 0), ('acc', 0, -8)), 66)
    hold('F3 C4 F4 A4', a, 1.2, 'strs', 76); hold('Bb2 F3 Bb4 D5', a + 1.2, 1.6, 'strs', 82); note(a, 'timp', 'F2', 84, 1.2); note(a + 1.2, 'timp', 'Bb2', 88, 1.4)
    tune(WALTZ, WALTZ_C, L('radio', 2) - .2, C('radio', 'before') - .4, W * 1.25, 'still', (('viol', 0, 0),), 62); tune(DOUBT, DOUBT_C, C('radio', 'before') + .4, en('radio') - .1, W * 1.3, 'dark', (('clar', 0, 0),), 62)
    # the title: the tune in full, and no last chord
    t = st('title') + .35; b = (S['title'].dur - 1.4) / 12; melody('C5.5 C5.5 F5 A5|G5.5 F5.5 D5 F5|E5 G5 Bb5|A5.5 G5.5 E5.2', t, b, 'viol', 90); melody('C5.5 C5.5 F5 A5|G5.5 F5.5 D5 F5|E5 G5 Bb5|A5.5 G5.5 E5.2', t, b, 'acc', 74, -12); comp('F Bb C7 C7'.split(), t, t + 11 * b, b, 'waltz', 78); note(t, 'kit', 49, 74, 1)
    # the office keeps office hours
    tune(OFFICE, OFFICE_C, st('office') + .4, L('office', 2) - .5, O, 'office', (('clar', 0, 0),), 68, loop=24); tune(OFFICE, OFFICE_C, L('office', 3) - .2, en('office') - .1, O, 'office', (('clar', 0, 0), ('cel', 1, -14)), 68, loop=24)
    tune(OFFICE, OFFICE_C, st('queue') + .1, L('queue', 4) - .3, O, 'office', (('clar', 0, 0),), 66, loop=24); tune(WALTZ, WALTZ_C, L('queue', 4) - .1, L('queue', 5) - .5, W * .9, 'waltz', lead, 72); e = L('queue', 5); melody('A4.2 C5|F5.2 E5|D5.2 A4|C5.3|Bb4.2 D5|G5.3', e + .3, (en('queue') - e - .6) / 18, 'clar', 64); comp(['F', 'F', 'Dm', 'F', 'Gm', 'C7'], e + .3, en('queue') - .3, (en('queue') - e - .6) / 18, 'still', 58)
    # a fright
    f = C('liar', 'fright'); tune(WALTZ, WALTZ_C, st('liar') + .2, f - .15, W, 'waltz', cafe, 66); hold('D2 Ab2 D3 F4 B4', f, 2., 'strs', 92); note(f, 'timp', 'D2', 104, 1.6)
    a, z = L('liar', 1) - .2, L('liar', 2) - .4; tune(DOUBT, DOUBT_C, a, z, W * 1.1, 'office', (('bsn', -1, 6), ('clar', 0, -4)), 64, loop=24); tune(DOUBT, DOUBT_C, z + .2, K('liar', 3, 2) - .3, W * 1.15, 'office', (('clar', 0, 0),), 62, loop=24); tune(DOUBT, DOUBT_C, K('liar', 3, 2) - .1, en('liar') - .1, W * 1.3, 'dark', (('viol', 0, 0),), 64, loop=24)
    tune(OFFICE, OFFICE_C, st('rules') + .2, L('rules', 1) - .3, O * .92, 'office', (('bsn', -1, 8),), 66, loop=24); tune(OFFICE, OFFICE_C, L('rules', 1) - .1, L('rules', 2) - .4, O, 'office', (('mute', 0, -4),), 66, loop=24); tune(WALTZ, WALTZ_C, L('rules', 2) - .1, en('rules') - .1, W * 1.15, 'waltz', (('clar', 0, 0),), 64, drums=0)
    # numbers: a musical box
    for i in ('number', 'back'): tune(NUMBER, NUMBER_C, st(i) + .3, en(i) - .15, W * 1.02, 'waltz', (('cel', 0, 0), ('pizz', 0, -16)), 64, loop=24, drums=.6)
    tune(NUMBER, NUMBER_C, st('proofs') + .2, L('proofs', 1) - .3, W * 1.02, 'waltz', (('cel', 0, 0),), 64, loop=24, drums=.6); tune(OFFICE, OFFICE_C, L('proofs', 1) - .1, L('proofs', 2) - .4, O * .9, 'office', (('clar', 0, 0), ('cel', 1, -10)), 66, loop=24); tune(WALTZ, WALTZ_C, L('proofs', 2) - .1, en('proofs') - .1, W, 'waltz', lead, 66)
    # the sentence and its mirror image: the tune in canon with itself
    a, z = st('mirror') + .2, L('mirror', 2) - .3; b = fit(a, z, W * 1.35, 3); melody(DOUBT + '|' + DOUBT, a, b, 'clar', 62, 0, z); melody(DOUBT + '|' + DOUBT, a + 3 * b, b, 'cel', 52, 12, z); comp(DOUBT_C, a, z, b, 'still', 56)
    a, z = L('mirror', 2) - .1, L('mirror', 4) - .3; b = fit(a, z, W * 1.1, 3); melody(WALTZ, a, b, 'viol', 66, 0, z); melody(WALTZ, a + 6 * b, b, 'clar', 60, 0, z); comp(WALTZ_C, a, z, b, 'still', 60); tune(WALTZ, WALTZ_C, L('mirror', 4) - .1, en('mirror') - .1, W, 'waltz', cafe, 66)
    # next, please: nothing but the clock, then the clerk's dilemma
    tune(OFFICE, OFFICE_C, L('counter', 1) - .2, K('counter', 1, 2) - .3, O, 'office', (('bsn', -1, 0),), 62, loop=24)
    for q, z, k in ((L('counter', 2) - .1, L('counter', 3) - .3, 0), (L('counter', 4) - .1, L('counter', 5) - .3, 2)): tune(DOUBT, DOUBT_C, q, z, W * 1.12, 'dark', (('clar', 0, 0), ('pizz', 0, 6)), 64 + k, k, loop=24)
    melody('A4 F4 D4|A3.3', L('counter', 3) + .5, .3, 'bsn', 66, -12); melody('A4 F4 D4|A3.3', L('counter', 5) + .5, .34, 'bsn', 70, -12)
    hold('D3 A3 D4', st('true') + .2, 5.5, 'strs', 56); tune(WALTZ, WALTZ_C, K('true', 0, 1) - .2, L('true', 1) - .5, W * 1.4, 'still', (('viol', 0, 0),), 58); r = L('true', 1) - .1; [note(r, 'kit', k, 84, 1) for k in (49, 36)]; b = (en('true') - r) / 9; melody('F5 A5 C6|Bb5 G5 E5|G5.3', r, b, 'viol', 90); melody('F5 A5 C6|Bb5 G5 E5|G5.3', r, b, 'acc', 78); comp(['F', 'C7', 'C7'], r, en('true') - .1, b, 'waltz', 78)
    a = st('theorem') + .3; [note(a + .2 * i, 'timp', k, 82 + 5 * i, .8) for i, k in enumerate(('F2', 'C3', 'F2'))]; tune(WALTZ, WALTZ_C, a + .7, L('theorem', 1) - .4, W * 1.1, 'waltz', lead, 74); tune(NUMBER, NUMBER_C, L('theorem', 1) - .2, L('theorem', 2) - .3, W * 1.1, 'still', (('cel', 0, 0),), 60, loop=24); hold('C3 G3 Bb3 E4', L('theorem', 2), en('theorem') - L('theorem', 2) - .2, 'strs', 66); melody('G4.2 Bb4|E5.2 D5|G5.3', L('theorem', 2) + .3, .42, 'clar', 66)
    tune(WALTZ, WALTZ_C, st('add') + .2, C('add', 'done') + .1, W * .95, 'waltz', cafe, 68); q = K('add', 1, 2); tune(OFFICE, OFFICE_C, L('add', 1) + .1, q - .3, O, 'office', (('clar', 0, 0),), 62, loop=24)
    a, z = L('add', 2) - .2, en('add') - .05; b = fit(a, z, W * .9, 3); n = int((z - a) / b / 6)
    for i in range(n + 1): melody('A4.2 C5|F5.2 E5', a + 6 * b * i, b, ('viol', 'clar', 'acc')[i % 3], 72, i, z); comp(['F', 'C7'], a + 6 * b * i, min(z, a + 6 * b * (i + 1)), b, 'waltz', 66, i)      # one office after another, each a step higher
    tune(DOUBT, DOUBT_C, st('second') + .3, L('second', 1) - .3, W * 1.15, 'office', (('bsn', -1, 6), ('mute', 0, -6)), 66, loop=24); tune(DOUBT, DOUBT_C, L('second', 1) - .1, L('second', 2) - .3, W * 1.2, 'dark', (('viol', 0, 0),), 64, loop=24); h = C('second', 'worried'); tune(OFFICE, OFFICE_C, L('second', 2) - .1, h - .5, O, 'office', (('cel', 1, 0),), 62, loop=24); hold('B2 F3 Ab3 D4', h, 1.6, 'strs', 84); note(h, 'timp', 'B1', 90, 1.2)
    m = K('letter', 0, 1); tune(DOUBT, DOUBT_C, st('letter') + .2, m - .2, W * 1.4, 'dark', (('bsn', -1, 4),), 58, drums=0); tune(WALTZ, WALTZ_C, m, L('letter', 2) - .3, W * .78, 'waltz', (('viol', 0, 0), ('cel', 1, -16)), 70); q = L('letter', 2); melody('G5 E5 C5|Bb4 G4 E4|C4.3', q, .36, 'clar', 68); comp(['C7', 'C7', 'C7'], q, q + 3.2, .36, 'still', 60)
    tune(WALTZ, WALTZ_C, st('not') + .1, L('not', 1) - .3, W * .86, 'waltz', (('acc', 0, 4), ('viol', 1, -6)), 78); tune(OFFICE, OFFICE_C, L('not', 1) - .1, L('not', 2) - .3, O * .9, 'office', (('clar', 0, 0),), 66, loop=24); tune(WALTZ, WALTZ_C, L('not', 2) - .1, L('not', 3) - .3, W * 1.3, 'still', (('cel', 1, 0),), 60); tune(OFFICE, OFFICE_C, L('not', 3) - .1, L('not', 4) - .3, O, 'office', (('clar', 0, 0),), 64, loop=24); tune(WALTZ, WALTZ_C, L('not', 4) - .1, en('not') - .1, W, 'waltz', lead, 70)
    tune(NUMBER, NUMBER_C, st('turing') + .2, L('turing', 1) - .3, W * .95, 'office', (('clar', 0, 0),), 64, loop=24); tune(NUMBER, NUMBER_C, L('turing', 1) - .1, L('turing', 3) - .3, W, 'office', (('cel', 0, 0), ('pizz', -1, 0)), 64, loop=24) if len(S['turing'].lines) > 3 else tune(NUMBER, NUMBER_C, L('turing', 1) - .1, L('turing', 2) - .3, W, 'office', (('cel', 0, 0), ('pizz', -1, 0)), 64, loop=24); q = C('turing', 'no'); hold('A2 E3 G3 C#4', q, 1.2, 'strs', 84); note(q, 'timp', 'A2', 92, 1.); tune(NUMBER, NUMBER_C, q + 1.3, en('turing') - .1, W * 1.1, 'still', (('cel', 0, 0),), 60, loop=24)
    # the climb: the same tune, a step higher every four bars, and then all the way down
    tune(WALTZ, WALTZ_C, st('goodstein') + .2, L('goodstein', 1) - .4, W, 'waltz', cafe, 66); tune(NUMBER, NUMBER_C, L('goodstein', 1) - .1, L('goodstein', 3) - .5, W * 1.05, 'waltz', (('cel', 0, 0), ('pizz', 0, -14)), 62, loop=24, drums=.6)
    a, z = L('goodstein', 3) - .3, K('goodstein', 3, 2) - .15; b = fit(a, z, W * .92, 3); n = math.ceil((z - a) / b / 6)
    for i in range(n): melody('A4 C5 F5|G5.5 A5.5 G5 E5', a + 6 * b * i, b, 'viol', 66 + 3 * i, 2 * i, z); melody('A4 C5 F5|G5.5 A5.5 G5 E5', a + 6 * b * i, b, 'acc', 56 + 3 * i, 2 * i, z); comp(['F', 'C7'], a + 6 * b * i, min(z, a + 6 * b * (i + 1)), b, 'waltz', 62 + 3 * i, 2 * i)
    [note(z + .3 + .055 * i, 'cel', 101 - i, 74 - i // 2, .3) for i in range(30)]; note(z + 1.98, 'timp', 'F2', 90, 1.)
    tune(DOUBT, DOUBT_C, L('goodstein', 4) - .1, L('goodstein', 5) - .3, W * 1.2, 'still', (('clar', 0, 0),), 62, loop=24); tune(OFFICE, OFFICE_C, L('goodstein', 5) - .1, en('goodstein') - .1, O, 'office', (('clar', 0, 0),), 66, loop=24)
    # the end: the waltz once more, softly, to the chord before the last; and then the last
    a, d = st('end') + .3, L('end', 3); c = L('end', 2); tune(WALTZ, WALTZ_C, a, c - .3, W, 'waltz', (('clar', 0, 0),), 64); b = (d + 1.7 - c) / 24; melody('A4.2 C5|F5.2 A5|G5.2 F5|D5.3|Bb4 D5 G5|F5.2 D5|C5 D5 E5|G5.3', c, b, 'viol', 70); comp('F F Bb Gm Gm Bb C7 C7'.split(), c, d + 1.65, b, 'still', 62)
    f = d + 2.7; hold('F2 F3 C4 F4 A4', f, 2.6, 'piano', 82); hold('A3 C4 F4 A4', f, 2.4, 'strs', 66); note(f, 'viol', 'F5', 80, 2.4); note(f, 'bass', 'F1', 84, 2.); note(f + .5, 'cel', 'F6', 58, 1.5)
    a, z = st('credit') + .05, en('credit') - 1.8; b = fit(a, z, W * .86, 3); melody(WALTZ, a, b, 'viol', 82, 0, z); melody(WALTZ, a, b, 'acc', 74, 0, z); comp(WALTZ_C, a, z, b, 'waltz', 74); hold('F2 F3 A3 C4 F4', z, 1.5, 'piano', 88); hold('A4 F5', z, 1.4, 'viol', 84); [note(z, 'kit', k, 80, 1) for k in (36, 49)]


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
rng = np.random.default_rng(49); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def thunk(f=70): t = tt(.35); return np.sin(2 * np.pi * (f * t + 14 * (1 - np.exp(-t * 40)))) * np.exp(-t * 16) + .5 * hiss(.35, 300, 2600) * np.exp(-t * 60)
def pop(f=420): t = tt(.12); return np.sin(2 * np.pi * (f * t + f * 5.4 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 900)
def paper(d=.28): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2) * (.6 + .4 * np.sin(t * 190))
def whoosh(d=.5): t = tt(d); return hiss(d, 300, 2600) * np.sin(np.pi * t / d) ** 2
def drip(): t = tt(.2); return np.sin(2 * np.pi * (700 * t + 2600 * t * t)) * np.exp(-t * 24)
def ding(f=1760): t = tt(1.4); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((.6, 1, 4), (.3, 2.76, 8), (.15, 5.4, 14)))
def key_(): t = tt(.06); return hiss(.06, 1400, 6000) * np.exp(-t * 110)
def brush(d=.35): t = tt(d); return hiss(d, 700, 3800) * np.sin(np.pi * t / d) ** 1.3
def clack(): t = tt(.12); return hiss(.12, 1800, 7000) * np.exp(-t * 70) + .7 * np.sin(2 * np.pi * 620 * t) * np.exp(-t * 45) + .4 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 60)
def grind(d): t = tt(d); return hiss(d, 250, 1500) * (.5 + .5 * np.sin(2 * np.pi * 2.2 * t)) * np.minimum(1, np.minimum(t * 5, (d - t) * 5))
def bell(): t = tt(1.1); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for a, f, d in ((.6, 2350, 5), (.35, 4710, 8), (.2, 6900, 14)))
def stampit(): return np.pad(thunk(82), (0, 4000)) * 1.0 + .5 * np.pad(hiss(.12, 700, 5000) * np.exp(-tt(.12) * 60), (0, len(thunk()) + 4000 - int(.12 * SR)))
def crash(): t = tt(1.2); return hiss(1.2, 200, 5000) * np.exp(-t * 6) + .8 * np.sin(2 * np.pi * 52 * t) * np.exp(-t * 5)
def static(d): t = tt(d); return hiss(d, 1500, 5000) * (.5 + .5 * np.sin(2 * np.pi * .7 * t) ** 2) + (rng.random(len(t)) > .9996) * 3.
def gears(d): t = tt(d); return hiss(d, 500, 3500) * (np.sin(2 * np.pi * 5.5 * t) > .82) * .8
def foot(): t = tt(.12); return np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40) + .3 * hiss(.12, 800, 3000) * np.exp(-t * 80)




def effects(total):
    buf = np.zeros((int((total + 2) * SR), 2)); S = {s.id: s for s in M.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; K = lambda i, k, j: S[i].start + S[i].cap(k, j); st = lambda i: S[i].start; en = lambda i: S[i].end
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    def steps(t0, t1, gap=.17, g=.22, p0=.7, p1=0.): [put(t0 + gap * i, foot(), g, p0 + (p1 - p0) * i * gap / (t1 - t0)) for i in range(int((t1 - t0) / gap))]
    def types(t, n, gap=.05, g=.2, pan=0.): [put(t + gap * i, key_(), g, pan + rng.uniform(-.15, .15)) for i in range(n)]
    def pops(ts, g=.26, f=360): [put(t, pop(f + 50 * (i % 6)), g, -.4 + .8 * i / max(len(ts) - 1, 1)) for i, t in enumerate(ts)]
    put(.1, static(K('radio', 1, 2) - .3), .035); put(L('radio', 2) - .35, whoosh(.5), .4); put(L('radio', 2) + .1, thunk(48), .5); q = C('radio', 'before') - .1; put(q, paper(.5), .9); put(C('radio', 'mentioned') + .1, pop(500), .4, .6)
    t = st('title'); [put(t + .5 + .32 * i, stampit(), .55, -.4) for i in range(4)]; steps(t + 1.7, t + 3.3, g=.3, p1=.4); put(t + 3.95, pop(300), .4, .4); put(t + 4.6, pop(240), .4, .4)
    t = st('office'); put(t + .2, thunk(60), .4); pops([C('office', w) - .1 for w in ('list', 'book')], .35); [put(C('office', 'stamps') + .25 + .15 * i, thunk(110), .5, -.2 + .2 * i) for i in (0, 1)]; [put(C('office', w) - .05, stampit(), 1.3) for w in ('proved', 'disproved')]; m = L('office', 3); put(m + .1, gears(en('office') - m - .1), .35, -.3); put(C('office', 'no') - .1, thunk(90), .5, .4)
    P1, P2, M4, E = C('queue', 'proved'), C('queue', 'disproved'), L('queue', 4), L('queue', 5); a = L('queue', 0); steps(a - .2, a + 1.2); [put(k, stampit(), 1.) for k in (P1, P2)]; steps(P1 + .5, P1 + 1.9, p0=.1, p1=-.9); steps(P1 + .5, P1 + 1.5); steps(P2 + .5, P2 + 1.9, p0=.1, p1=-.9)
    [put(M4 + .5 + 1.05 * i, stampit(), .7) for i in range(6) if M4 + .5 + 1.05 * i < en('queue')]; steps(M4 - .8, E - .6, .15, .14); steps(E - .6, E + .9, .19, .3, .9, .5); put(C('queue', 'ticket') - .1, bell(), .12, .5); [put(C('queue', 'happy') + .3 + .97 * i, foot(), .3, .5) for i in range(4)]
    put(C('liar', 'fright'), crash(), .9); v = [C('liar', 'true') - .1, C('liar', 'false', 1) - .1, C('liar', 'true', 1) + .1]; v += [v[-1] + .55 * (i + 1) for i in range(9) if v[-1] + .55 * (i + 1) < L('liar', 2) - .3]; [put(k, clack(), .45, -.5 + (i + 1) % 2) for i, k in enumerate(v)]; b = L('liar', 2); put(b, whoosh(.6), .35, .4); [types(b + 1.3 + .5 * i, 7, .05, .14, .4) for i in range(4)]; put(K('liar', 2, 2) - .1, pop(300), .4, .4); put(L('liar', 3), brush(.25), .7, .4); put(K('liar', 3, 1) + .9, brush(.3), .6, .4); put(K('liar', 3, 2) + .2, whoosh(1.4), .5)
    t, v = C('rules', 'one') - 1.2, C('rules', 'page') + 1.2; [put(st('rules') + .3 + .143 * i, paper(.14), .28, .2) for i in range(int((v - st('rules')) / .143))]; put(v, thunk(100), .6, .3); [put(k, thunk(90), .4, .5) for k in (C('rules', 'no'), C('rules', 'no', 1), C('rules', 'discuss'))]; q = C('rules', 'sentences', 1) + .3; steps(q, q + 2.1, .2, .25, .3, .9); [put(C('rules', 'every') + .22 * i, brush(.14), .5, .5) for i in range(4)]
    t = st('number'); pops([t + .5 + .09 * i for i in range(14)], .22); Z, Q, O = C('number', 'zero'), C('number', 'equals'), K('number', 1, 2); pops([Z - .1, Z + .4, Q - .1, Q + .4, O - .1, O + .2], .3); c = L('number', 2); pops([C('number', 'zero', 1) + .25 * i - .1 for i in range(3)], .3); two, thr, fiv, nin = K('number', 3, 1) + .5, K('number', 3, 2), C('number', 'five'), C('number', 'ninety'); [put(k - .1, clack(), .4, p) for k, p in ((two, -.4), (thr, 0), (fiv, .4))]; put(nin - .1, thunk(80), .8); put(nin - .1, bell(), .10)
    pops([C('back', w) - .4 for w in ('two', 'threes', 'five')], .35); b = L('back', 1); pops([b + .3 + .35 * i for i in range(3)], .35); n = C('back', 'nineteen'); types(n - .8, 25, .056, .34)
    q = C('proofs', 'list'); [put(q - .4 + .35 * i, paper(.25), .5) for i in range(3)]; r = K('proofs', 0, 1) + 1.6; pops([r + .3 + .25 * i for i in range(3)], .3); b, c = L('proofs', 1), L('proofs', 2); [put(b + .09 * i, clack(), .10 + .08 * rng.random(), rng.uniform(-.5, 0)) for i in range(int((c - b - .4) / .09))]; [put(C('proofs', w) + .3, brush(.15), .5, .4) for w in ('list', 'rules')] ; D = C('proofs', 'office') - .4; steps(c - .2, c + 1.6, .19, .28, -.9, -.2); put(C('proofs', 'gossip') + .2, brush(.3), .6, -.5); put(D, grind(.5), .4, .4); steps(D + .4, D + 2.2, .19, .28, -.2, .4)
    put(C('mirror', 'say') + .1, pop(300), .4, -.5); w = K('mirror', 1, 1) - .2; types(w, 40, .063, .3); put(C('mirror', 'recipe') - .05, stampit(), .8, .4); a = L('mirror', 2) - .05; types(a, 48, .025, .22); types(K('mirror', 2, 1) + .05, 48, .025, .22); put(K('mirror', 3, 1), whoosh(.6), .4, .5); put(K('mirror', 3, 2) - .1, bell(), .16)
    put(L('counter', 0) - .15, bell(), .30, -.1); t = L('counter', 0); steps(t + .5, t + 2.2, .19, .32, .9, .3); [put(st('counter') + .5 * i, clack(), .07, .1) for i in range(int(S['counter'].dur / .5))]; put(K('counter', 1, 2) - .3, paper(.4), .8, .3); [put(L('counter', k) + .95, thunk(105), .7, -.1) for k in (3, 5)]; [put(k, pop(260), .35, .4) for k in (K('counter', 2, 3), K('counter', 4, 2) + 1.3)]
    t = st('true'); [put(t + k, stampit(), .5, p) for k, p in ((.9, -.6), (1.15, .6))]; [put(t + k, brush(.2), .6, p) for k, p in ((1.4, -.6), (1.65, .6))]; [put(st('theorem') + k, stampit(), .7) for k in (.3, .5, .8)]; pops([L('theorem', 1) + .6, K('theorem', 1, 1) - .1, K('theorem', 1, 2) - .1], .4); put(K('theorem', 2, 1) - .1, pop(260), .4)
    put(st('add') + .1, paper(.5), .7); p = C('add', 'put'); types(p + .2, 14, .05, .3); put(C('add', 'done'), brush(.3), .7, .5); n = K('add', 1, 1); put(n - .1, thunk(90), .6, .4); o = K('add', 1, 2); put(o - .1, bell(), .26); steps(o - .4, o + 1.3, .19, .28, .9, .3); [put(L('add', 2) - .1 + .22 * i, thunk(70 + 5 * i), .4, -.7 + .11 * i) for i in range(14)]
    t = st('second'); steps(t + .4, t + 1.9, .3, .5, .9, .4); put(K('second', 0, 1), paper(.4), .6, .4); put(C('second', 'own'), stampit(), 1.2, .3); put(C('second', 'certificate') - .9, whoosh(.6), .4); m = K('letter', 0, 1); put(m - .1, clack(), .7); [put(K('letter', 0, 2) + .12 * i, gears(1.4), .25, -.2 + .1 * i) for i in range(5)]; b = L('letter', 1); [put(b + .3 + .16 * i, brush(.12), .28, -.3) for i in range(12)]; put(C('letter', 'wrote') - .2, whoosh(1.1), .7, .3); q = L('letter', 2); [put(q - .2 + .15 * i, paper(.3), .5, -.4 + .8 * i) for i in (0, 1)]; put(C('letter', 'three') - .1, whoosh(.4), .4)
    pops([st('not') + .7 + .35 * i for i in range(4)], .3); put(C('not', 'nothing') + .4, brush(.35), .7); pops([L('not', 1) + .1 * i for i in range(5)], .28); put(C('not', 'goes') + .1, brush(.35), .7, -.4); put(C('not', 'moon') - .2, pop(300), .4, .2); nx = C('not', 'next') - .3; steps(nx, nx + 1.3, .17, .3, -.4, .4); put(nx + 1.75, stampit(), 1.2, .4); [put(L('not', 4) - .2 + .1 * i, thunk(75 + 4 * i), .3, -.8 + .2 * i) for i in range(9)]
    t = st('turing'); put(t + .1, gears(L('turing', 1) - t - .4), .4); steps(t + .2, L('turing', 1) - .3, .17, .16, -.8, -.3); b = L('turing', 1) - .3; [put(b + .625 * i, clack(), .22) for i in range(int((en('turing') - b) / .625))]; put(C('turing', 'no') - .1, thunk(60), .9, -.4)
    put(C('goodstein', 'cheating') - .1, pop(420), .4, .2); k = K('goodstein', 0, 2); steps(k - .2, k + 1.4, .19, .25, -.3, -.9); steps(k + .4, k + 2., .19, .25, .9, .2); [put(x - .1, clack(), .4) for x in (C('goodstein', 'twos'), C('goodstein', 'three'), C('goodstein', 'twentyseven'), K('goodstein', 1, 2))]; pops([C('goodstein', w) - .1 for w in ('fortyone', 'sixty', 'eightythree')], .4)
    a, g, h = L('goodstein', 3) - .3, K('goodstein', 3, 1) - .2, K('goodstein', 3, 2) - .1; [put(a + (g - a) * (i / 58) ** .77, pop(260 + 14 * i), .16, -.6 + 1.2 * i / 58) for i in range(58)]; types(g, int((h - g) / .045), .045, .12); put(h + .2, whoosh(1.4), .5, .3); put(h + 1.6, thunk(55), .8, .5); put(L('goodstein', 5) + .7, stampit(), 1., -.4); q = K('goodstein', 5, 1); steps(q - .3, q + 1.4, .1, .22, .9, .2)
    e = st('end'); c, d = L('end', 2), L('end', 3); [put(e + .35 + i / .9, stampit(), .55 * (1 if i / .9 < c - e - .8 else 0)) for i in range(16)]; steps(e + .2, c - .6, .17, .10, .8, 0.); steps(d - .2, d + 1., .26, .4, -.3, .3); put(d + 1.0, thunk(95), .5, .5); put(d + 1.45, foot(), .5, .5); put(d + 2.5, bell(), .07, .4); put(K('credit', 0, 1), stampit(), .9)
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

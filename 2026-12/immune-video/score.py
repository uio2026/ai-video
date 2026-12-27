"""The sound: an original march for a small brass band, the effects, and the mix. python score.py writes build/mix.wav.

The music is written here as notes and played by a sound font (tinysoundfont). One tune runs through the film: a
newsreel march when the army is winning, a typing-pool version while forms are filled in, waiting-room music at the
counter, a music box in the archive, and a hum at the end. In the autoimmune section the band is silent, apart from
a few quiet piano notes.
"""
import math, pathlib, re, subprocess
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
import poster as P
HERE = pathlib.Path(__file__).parent; SR = 48000
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), 'o': (0, 3, 6, 9)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(tpt=(0, 0, 56, 50), tbn=(1, 0, 57, 80), tuba=(2, 0, 58, 64), horn=(3, 0, 60, 40), clar=(4, 0, 71, 46), picc=(5, 0, 72, 56), bsn=(6, 0, 70, 74), glock=(7, 0, 9, 84), cel=(8, 0, 8, 70), kit=(9, 128, 48, 64), vibes=(10, 0, 11, 78), guit=(11, 0, 24, 88), strs=(12, 0, 48, 64), pizz=(13, 0, 45, 58), timp=(14, 0, 47, 60), piano=(15, 0, 0, 64))
EV = []                                                  # (time, instrument, key, velocity, length)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

# The number after the last dot is the length in beats: C5 is one beat, C5.5 a half, E5.1.5 one and a half.
MARCH = 'C5 C5.5 D5.5 E5 G5|E5.1.5 D5.5 C5 G4|A4 A4.5 B4.5 C5 F5|E5.2 D5.2|C5 C5.5 D5.5 E5 G5|A5.1.5 G5.5 E5 C5|D5.5 E5.5 F5 B4.5 C5.5 D5|C5.3 r'
MARCH_C = 'C C F C,G7 C F,C Dm,G7 C'.split()
TRIO = 'G4.2 C5.2|E5.3 D5|C5.2 A4.2|G4.4|A4.2 D5.2|F5.3 E5|D5.2 B4.2|C5.4'
TRIO_C = 'C C F C Dm Dm G7 C'.split()
OFFICE = 'C4.5 r.5 C4.5 D4.5 Eb4 G4|Eb4.5 r.5 D4 C4 r|F4.5 r.5 F4.5 G4.5 Ab4 F4|G4.2 r.2|C4.5 r.5 C4.5 D4.5 Eb4 G4|Ab4 G4.5 F#4.5 G4 C4|D4.5 Eb4.5 F4 B3 D4|C4 r.3'
OFFICE_C = 'Cm Cm Fm G7 Cm Ab,G7 Dm7,G7 Cm'.split()
MUZAK = 'E5.1.5 G5.1.5 E5|D5.1.5 B4.1.5 r|C5.1.5 E5.1.5 C5|A4.3 r|F5.1.5 A5.1.5 F5|E5.1.5 C5.1.5 r|D5.1.5 E5.5 F5 B4|C5.3 r'
MUZAK_C = 'CM7 Em7 Am7 Am7 Dm7 CM7 Dm7,G7 C6'.split()
BOX = 'C5 E5 G5|E5.2 C5|A4 C5 F5|E5.3|C5 E5 G5|A5.2 E5|D5 F5 B4|C5.3'
BOX_C = 'C C F C C F G7 C'.split()


def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.90):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); t = t0 + b * beat
        if m[1] != 'r' and t < t1 - .08: note(t, ins, midi(m[1]) + tr, v + 6 * (b % 2 == 0), min(d * beat * leg, max(.08, t1 - t)))
        b += d
    return b
def comp(cs, t0, t1, beat, kind, v, tr=0, ins='horn', bass='tuba', drums=1.):
    """Bass, offbeat chords and drums until t1."""
    per = 3 if kind == 'waltz' else 4; n = int((t1 - t0) / beat + .02)
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, per); q = cs[bar % len(cs)].split(','); root, ch = chord(q[b * len(q) // per]); lo = 36 + (root + tr) % 12; hi = sorted((lambda k: k + 12 * (k < 55))(48 + (root + tr + x) % 12) for x in ch)
        if kind == 'march':
            if b in (0, 2): note(t, bass, lo + (0 if b == 0 else 7 - 12 * (lo > 41)), v + 6, beat * .6)
            if ins and b in (1, 3): [note(t, ins, h, v - 14, beat * .35) for h in hi[:3]]
            if drums: b in (0, 2) and note(t, 'kit', 36, (v + 4) * drums, .2); [note(t + beat * x, 'kit', 38, (v - 20 + a) * drums, .05) for x, a in (((0, 0), (.5, 8), (.75, 4)) if b in (1, 3) else ((0, 14),))]; bar % 4 == 3 and b == 3 and [note(t + beat * x / 6, 'kit', 38, (v - 16 + 3 * x) * drums, .04) for x in range(6)]
        if kind == 'office':
            if b in (0, 2): note(t, bass, lo + (0 if b == 0 else 7 - 12 * (lo > 41)), v, beat * .4)
            if ins and b in (1, 3): [note(t, ins, h, v - 14, beat * .25) for h in hi[:3]]
        if kind == 'bossa':
            if b in (0, 2): note(t, bass, lo, v, beat * .9); note(t + beat * 1.5, bass, lo + 7 - 12 * (lo > 41), v - 8, beat * .4)
            if ins and b in (0, 1, 3): [note(t + beat * (.5 if b == 1 else 0), ins, h, v - 16, beat * .4) for h in hi]
            if drums: [note(t + beat * x, 'kit', 42, (v - 30) * drums, .04) for x in (0, .5)]
        if kind == 'waltz':
            if b == 0: note(t, bass, lo + 12, v, beat * .9)
            elif ins: [note(t, ins, h, v - 16, beat * .5) for h in hi[:3]]
def fit(t0, t1, beat, per=4):
    """A tempo near the one asked for that ends on a bar line."""
    return (t1 - t0) / max(per, per * round((t1 - t0) / beat / per))
def tune(s, cs, t0, t1, beat, kind, lead, v, tr=0, loop=32, low=-10, **k):
    b = fit(t0, t1, beat, 3 if kind == 'waltz' else 4); t = t0
    while t < t1 - .3:
        for ins, oc, dv in lead: melody(s, t, b, ins, v + dv, tr + 12 * oc, t1)
        t += loop * b
    comp(cs, t0, t1, b, kind, v + low, tr, **k); return b
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]
def crash(t, v=88): note(t, 'kit', 49, v, 1.2); note(t, 'kit', 36, v, .3)
def roll(t0, t1, v0, v1, ins='kit', k=38):
    n = int((t1 - t0) / .062); [note(t0 + i * .062, ins, k, v0 + (v1 - v0) * i / n, .05) for i in range(n)]


def compose():
    S = {s.id: s for s in P.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; st = lambda i: S[i].start; en = lambda i: S[i].end
    brass = (('tpt', 0, 0), ('picc', 1, -14)); BEAT = 60 / 116
    tune(BOX, BOX_C, .15, L('cut', 1) - .12, 60 / 126, 'waltz', (('clar', 0, 0),), 62, loop=24, ins='guit', bass='pizz')          # breakfast
    note(L('cut', 1), 'timp', 36, 100, 1); hold('F#4 C5 Eb5', L('cut', 1), .25, 'tpt', 92); hold('C3 F#3', C('cut', 'worst') - .1, 1.6, 'tbn', 64); roll(L('cut', 3, 1) - 1., st('title'), 20, 84)
    a, b = st('title'), en('title'); crash(a); q = tune(MARCH, MARCH_C, a, b, BEAT, 'march', brass + (('tbn', -1, -8),), 92); crash(b - q * 4, 60)
    tune(MARCH, MARCH_C, st('wall') + .1, L('wall', 1) - .1, BEAT, 'march', (('clar', 0, 0),), 62, ins='horn', drums=.7); hold('C3 G3 C4', L('wall', 1), 1.6, 'horn', 60); hold('B2 F3 B3', C('wall', 'paper') - .1, 1.8, 'tbn', 74)
    tune(OFFICE, OFFICE_C, st('germs') + .2, en('germs') - .1, 60 / 132, 'office', (('bsn', 0, 6), ('pizz', 1, -6)), 66, ins='pizz', bass='pizz')                                                 # the guests
    tune(MARCH, MARCH_C, st('platelets') + .1, en('platelets') - .1, 60 / 128, 'march', (('picc', 0, 0), ('glock', 0, -20)), 64, tr=5, ins='clar', bass='bsn', drums=.6)
    al = C('mast', 'hits') - .1; tune(OFFICE, OFFICE_C, st('mast') + .1, al - .3, 60 / 112, 'office', (('clar', 0, 0),), 64, ins='pizz', bass='bsn'); [hold('C4 F#4 B4', al + .3 * i, .2, 'tpt', 92 - 4 * i) for i in range(4)]; roll(al, al + 1.3, 90, 30)
    tune(TRIO, TRIO_C, L('mast', 3) - .1, en('mast') - .1, BEAT, 'march', (('tbn', -1, 6), ('horn', 0, -6)), 60, drums=.6)
    r0 = L('neutro', 3) - .15; crash(st('neutro') + .1, 72); tune(MARCH, MARCH_C, st('neutro') + .1, r0 - .2, BEAT, 'march', brass, 76)
    melody('G4.1.5 G4.5 C5.4|G4.1.5 C5.5 E5.4|C5.1.5 E5.5 G5.2 E5.2 C5.2|G4.1.5 G4.5 C5.5', r0, (en('neutro') - r0) / 28, 'tpt', 58); [hold('C3 G3 E4', r0 + i * 2.6, 2.7, 'horn', 40) for i in range(int((en('neutro') - r0) / 2.6))]     # a moment of respect
    e = L('macro', 3); tune(MARCH, MARCH_C, st('macro') + .1, e - .2, 60 / 104, 'march', (('tuba', -1, 24), ('bsn', -1, 6)), 66, ins='horn', drums=.7); g = (st('theend') - e) / 8; melody('D5.5 E5.5 F5 B4.5 C5.5 D5|G5 A5 B5 D5', e, g, 'tpt', 76); comp(['Dm,G7', 'G7'], e, st('theend'), g, 'march', 72); roll(st('theend') - 1, st('theend'), 30, 90)
    t = st('theend'); crash(t, 104); hold('C5 E5 G5 C6', t, 1.7, 'tpt', 96); hold('C3 G3 C4 E4', t, 1.7, 'tbn', 90); note(t, 'tuba', 'C2', 100, 1.7); note(t, 'timp', 'C3', 100, 1.5); [note(t + 1.9 + .13 * i, 'tpt', 72 - i, 80 - 3 * i, .15) for i in range(9)]; [note(t + 1.9 + .13 * i, 'tbn', 60 - i, 84 - 3 * i, .15) for i in range(9)]           # the band has been told to come back
    tune(OFFICE, OFFICE_C, L('theend', 0), en('theend') - .1, 60 / 112, 'office', (('bsn', 0, 0),), 62, ins='pizz', bass='pizz')
    tune(OFFICE, OFFICE_C, st('courier') + .1, L('courier', 3) - .1, 60 / 138, 'office', (('clar', 1, 0), ('pizz', 1, -6)), 64, ins='guit', bass='pizz'); hold('C3 G3 Eb4 Bb4', L('courier', 3) - .1, 1.5, 'vibes', 60)
    yes = L('counter', 9); tune(MUZAK, MUZAK_C, st('counter') + .1, yes - .75, 60 / 132, 'bossa', (('vibes', 0, 0),), 60, ins='guit', bass='pizz', drums=.8); [note(yes + .30 + .11 * i, 'glock', k, 84, .8) for i, k in enumerate(('G5', 'C6', 'E6', 'G6'))]; hold('C4 E4 G4 C5', yes + .7, 1.0, 'strs', 66)
    a, b = st('hiring') + .1, L('hiring', 1) - .1; q = fit(a, b, 60 / 126)          # it starts alone, and every four beats somebody joins
    k0 = len(EV); melody(MARCH, a, q, 'picc', 56, 0, b); solo = EV[k0:]
    for i, (ins, oc) in enumerate((('clar', 0), ('horn', 0), ('tpt', 0), ('tbn', -1)), 1): [note(t, ins, k + 12 * oc, v + 3 * i, d) for t, _, k, v, d in solo if t >= a + 4 * i * q - .01]
    comp(MARCH_C, a, b, q, 'march', 54); h = C('hiring', 'hiring') - .15; tune(OFFICE, OFFICE_C, L('hiring', 1), h - .2, 60 / 88, 'office', (('bsn', 0, 0),), 58, ins='pizz', bass='bsn'); crash(h, 80); hold('C4 E4 G4 C5', h, 1.2, 'tpt', 84); hold('C3 G3', h, 1.2, 'tbn', 80)
    a = C('fever', 'turns'); tune(OFFICE, OFFICE_C, st('fever') + .1, a - .1, 60 / 108, 'office', (('horn', 0, 4),), 60, ins='pizz', bass='bsn'); b = L('fever', 2); [hold(ch, a + i * (b - a) / 4, (b - a) / 4, 'strs', 50 + 7 * i) for i, ch in enumerate(('C4 Eb4 G4', 'Db4 E4 Ab4', 'D4 F4 A4', 'Eb4 Gb4 Bb4'))]; roll(a, b, 14, 58, 'timp', 38); hold('C3 G3 C4 Eb4', b, 1., 'tbn', 80); m = C('fever', 'management') - .1; [note(m + .16 * i, 'bsn', k, 80, .14) for i, k in enumerate(('G3', 'G3', 'C3'))]
    a = L('bcell', 3); tune(OFFICE, OFFICE_C, st('bcell') + .1, C('bcell', 'signature') + .4, 60 / 112, 'office', (('clar', 0, 0),), 62, ins='pizz', bass='bsn'); tune(OFFICE, OFFICE_C, C('bcell', 'helper'), a - .4, 60 / 112, 'office', (('horn', 0, 4),), 60, ins='pizz', bass='bsn'); hold('C4 E4 G4 C5', a + .35, 1.1, 'tpt', 80); note(a + .35, 'timp', 'C3', 86, 1)
    a, b = st('factory') + .1, L('factory', 3) - .3; q = tune(MARCH, MARCH_C, a, b, 60 / 132, 'march', (('horn', 0, 2), ('tbn', -1, 0)), 70); t = L('factory', 3) - .05; hold('G3 B3 F4', t, .3, 'tbn', 84); note(t, 'timp', 'G2', 90, .6); hold('C3 G3 C4 E4', t + 1.1, .8, 'tbn', 84); note(t + 1.1, 'tuba', 'C2', 100, .8)
    a, b, d = st('victory') + .05, L('victory', 1) - .1, L('victory', 2); crash(a, 100); q = tune(MARCH, MARCH_C, a, b, BEAT, 'march', brass + (('glock', 1, -18), ('tbn', -1, -6)), 92); melody(TRIO, b + .1, (d - b) / 16, 'clar', 60, 0, d); melody(TRIO, b + .1, (d - b) / 16, 'horn', 52, -12, C('victory', 'die')); [note(b + .1 + i * (d - b) / 8, 'kit', 36, 56 - 5 * i, .2) for i in range(8)]
    tune(BOX, BOX_C, d, en('victory') - .1, 60 / 100, 'waltz', (('cel', 0, 6),), 60, loop=24, ins='pizz', bass='pizz')
    a, b = st('archive') + .2, L('archive', 2); tune(BOX, BOX_C, a, b, 60 / 84, 'waltz', (('cel', 0, 10),), 60, loop=24, ins=None, bass='strs'); [hold(ch, b + i * 2., 2.1, 'strs', 52) for i, ch in enumerate(('F3 C4 F4 A4', 'G3 B3 F4 G4'))]; hold('C3 G3 C4 E4 C5', b + 4., max(1., en('archive') - b - 4), 'strs', 56)
    f1, f2, p = C('school', 'fail', 0), C('school', 'fail', 1), L('school', 3); tune(OFFICE, OFFICE_C, st('school') + .2, L('school', 2) - .1, 60 / 116, 'office', (('bsn', 0, 0), ('glock', 1, -22)), 62, ins='pizz', bass='pizz')
    for f in (f1, f2): [note(f + .1 + .07 * i, 'clar', 84 - 2 * i, 74, .08) for i in range(9)]; note(f + .85, 'timp', 36, 78, .5)
    [note(p + .16 * i, 'pizz', k, 66, .15) for i, k in enumerate(('C4', 'D4', 'E4', 'G4', 'C5'))]; hold('C5 E5 G5', C('school', 'few'), 1.4, 'glock', 66)
    a, b, f, w = L('pollen', 1) - .3, L('pollen', 2) - .1, C('pollen', 'full') - .05, C('pollen', 'emergency'); hold('G3 D4 F4', st('pollen') + .2, 1.6, 'horn', 48); tune(BOX, BOX_C, a, b, 60 / 118, 'waltz', (('picc', 0, 4),), 58, tr=5, loop=24, ins='guit', bass='pizz')
    tune(OFFICE, OFFICE_C, b + .1, f - .1, 60 / 120, 'office', (('tbn', 0, 4),), 66, ins='pizz', bass='bsn'); roll(C('pollen', 'arms'), f, 14, 72); [hold('C4 F#4 B4 F5', f + .28 * i, .2, 'tpt', 94 - 5 * i) for i in range(6)]; hold('A2 E3 C4', L('pollen', 3), 3.2, 'strs', 48)       # nothing under the emergency
    s = st('self'); [note(t, 'piano', k, 46, 4.) for t, k in ((s + 1.0 + 2.9, 'C5'), (s + 5.6, 'E4'), (s + 9.4, 'A3'), (s + 12.6, 'C4'), (s + 15.8, 'E4'), (L('self', 2) - .7, 'F3'), (L('self', 2) - .7, 'C4'), (L('self', 2, 1) + .2, 'G3'), (L('self', 2, 1) + .2, 'D4'))]
    a = st('drill') + .1; b = L('drill', 2) - .15; tune(OFFICE, OFFICE_C, a, L('drill', 1) - .1, 60 / 108, 'office', (('pizz', 1, 4),), 60, ins=None, bass='pizz'); tune(OFFICE, OFFICE_C, L('drill', 1), b, 60 / 116, 'office', (('clar', 0, 0), ('bsn', -1, -4)), 62, ins='pizz', bass='pizz')
    for i, w_ in enumerate(('run', 'ask', 'hire', 'file')): hold(('C4 E4 G4', 'D4 F4 B4', 'E4 G4 C5', 'G4 B4 F5')[i], C('drill', w_) - .1, .3, 'tpt', 80); note(C('drill', w_) - .1, 'kit', 36, 80, .2)
    v = L('drill', 3); hold('C4 E4 G4 C5', v, 1., 'tpt', 88); crash(v, 84); tune(MARCH, MARCH_C, C('drill', 'fire') - .1, en('drill') - .1, 60 / 150, 'march', brass, 78)
    a, ow = st('again') + .1, C('again', 'envelope') + .5; tune(BOX, BOX_C, a, ow - .1, 60 / 126, 'waltz', (('clar', 0, 0),), 60, loop=24, ins='guit', bass='pizz'); hold('F#4 C5 Eb5', ow, .25, 'tpt', 88); f = L('again', 2); tune(OFFICE, OFFICE_C, C('again', 'bacteria') + .5, f - .25, 60 / 126, 'office', (('bsn', 0, 6), ('pizz', 1, -6)), 64, ins='pizz', bass='pizz')
    z = f + 1.15; hold('C3 G3 C4', z, .4, 'tbn', 96); note(z, 'timp', 'C3', 104, .8); g = (en('again') - z - .7) / 6; [note(z + .7 + g * i, 'tuba', k, 96, g * .8) for i, k in enumerate(('C2', 'E2', 'G2', 'A2', 'G2', 'C2'))]
    a, n0 = st('finger') + .1, C('finger', 'nothing', 1) - .25; tune(MARCH, MARCH_C, a, L('finger', 1) - .1, 60 / 100, 'march', (('clar', 0, 0),), 56, ins='guit', bass='pizz', drums=0); [hold(ch, L('finger', 1) + i * (n0 - L('finger', 1)) / 3, (n0 - L('finger', 1)) / 3, 'strs', 46 + 6 * i) for i, ch in enumerate(('C3 G3 E4', 'F3 A3 F4', 'G3 D4 F4 B4'))]
    a = L('finger', 2); tune(OFFICE, OFFICE_C, a, C('finger', 'due') + .5, 60 / 108, 'office', (('pizz', 1, 4),), 58, ins=None, bass='pizz'); f = L('finger', 4, 1) + .12; [note(f + .17 * i, 'bsn', k, 84, .14) for i, k in enumerate(('G3', 'G3', 'Ab3', 'G3'))]; note(f + 1.02, 'bsn', 'B3', 84, .15); note(f + 1.19, 'bsn', 'C4', 88, .3); note(f + 1.19, 'timp', 'C3', 88, .6)
    a, b = st('credit') + .05, en('credit') - 1.9; crash(a, 92); q = tune(MARCH, MARCH_C, a, b, BEAT, 'march', brass + (('tbn', -1, -6), ('glock', 1, -20)), 88); crash(b, 96); hold('C5 E5 G5', b, 1.2, 'tpt', 92); hold('C3 G3 C4 E4', b, 1.2, 'tbn', 88); note(b, 'tuba', 'C2', 100, 1.2); note(b, 'timp', 'C3', 96, 1.2)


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
rng = np.random.default_rng(47); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def thunk(f=70): t = tt(.35); return np.sin(2 * np.pi * (f * t + 14 * (1 - np.exp(-t * 40)))) * np.exp(-t * 16) + .5 * hiss(.35, 300, 2600) * np.exp(-t * 60)
def stamp(): x = thunk(84); t = tt(.35); x += .9 * hiss(.35, 900, 4200) * np.exp(-t * 90); k = int(.075 * SR); y = np.zeros(len(x) + k); y[:len(x)] += x; y[k:] += .22 * hiss(.35, 1500, 5000) * np.exp(-t * 70); return y         # wood, rubber and paper
def pop(f=420): t = tt(.12); return np.sin(2 * np.pi * (f * t + f * 5.4 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 900)
def paper(d=.28): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2) * (.6 + .4 * np.sin(t * 190))
def rip(): t = tt(.55); return hiss(.55, 900, 7000) * (.4 + .6 * (np.sin(2 * np.pi * 46 * t) > 0)) * np.minimum(1, t * 30) * np.exp(-t * 3)
def slice_(): t = tt(.16); return hiss(.16, 3500, 11000) * np.exp(-((t - .05) / .035) ** 2)
def pen(d): t = tt(d); return hiss(d, 2200, 7000) * np.abs(np.sin(2 * np.pi * 3.4 * t)) ** 1.5 * np.minimum(1, np.minimum(t * 8, (d - t) * 8))
def alarm(d): t = tt(d); q = (t * 17) % 1; e = np.exp(-q * 3.2); return (np.sin(2 * np.pi * 1510 * t) + .6 * np.sin(2 * np.pi * 2390 * t) + .35 * np.sin(2 * np.pi * 3870 * t)) * e * np.minimum(1, (d - t) * 6)
def gulp(): t = tt(.32); f = 230 + 260 * np.sin(np.pi * t / .32) ** 2; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .32) ** .7
def chomp(): t = tt(.22); return hiss(.22, 250, 2200) * np.exp(-t * 28) + .8 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 22)
def whoosh(d=.5): t = tt(d); return hiss(d, 300, 2600) * np.sin(np.pi * t / d) ** 2
def splat(): t = tt(.2); return hiss(.2, 200, 1500) * np.exp(-t * 26)
def creak(): t = tt(.9); f = 260 + 90 * np.sin(2 * np.pi * 1.1 * t); return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .25 + .2 * hiss(.9, 400, 2500)) * (np.sin(2 * np.pi * 21 * t) > -.2) * np.sin(np.pi * t / .9)
def drip(): t = tt(.2); return np.sin(2 * np.pi * (700 * t + 2600 * t * t)) * np.exp(-t * 24)
def ding(f=1760): t = tt(1.4); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((.6, 1, 4), (.3, 2.76, 8), (.15, 5.4, 14)))
def key_(): t = tt(.06); return hiss(.06, 1400, 6000) * np.exp(-t * 110)
def reel(d): t = tt(d); return hiss(d, 900, 5000) * np.exp(-((t * 24) % 1) * 9) * np.minimum(1, np.minimum(t * 4, (d - t) * 4))
def steam(): t = tt(1.1); return hiss(1.1, 1800, 9000) * np.exp(-t * 3) * np.minimum(1, t * 20)
def crowd(d): t = tt(d); return sum(hiss(d, f, f * 1.7) * (.6 + .4 * np.sin(2 * np.pi * r * t + f)) for f, r in ((260, 2.3), (480, 3.1), (900, 1.7))) * np.minimum(1, np.minimum(t * 1.5, (d - t) * 4))
def heart(): t = tt(.5); return np.sin(2 * np.pi * 52 * t) * np.exp(-t * 14) * np.minimum(1, t * 200)


def effects(total):
    buf = np.zeros((int((total + 2) * SR), 2)); S = {s.id: s for s in P.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; st = lambda i: S[i].start
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    for s in P.shots():
        if s.id not in ('cut', 'self', 'credit'): put(s.start - .12, whoosh(.42), .22)
    ow = L('cut', 1) - .1; put(.5, rip(), .20, -.2); put(ow, slice_(), .75, .1); [put(C('cut', 'word') - .1 + .07 * i, pop(f), .15, .3) for i, f in enumerate((300, 520, 260, 610, 340, 480))]
    for i in ('title', 'theend'): put(st(i), reel(min(S[i].dur, 5.6)), .07)
    put(st('title') + 3.2, slice_(), .5); hole = C('wall', 'paper') - .1; put(hole, slice_(), .7); put(hole + .1, thunk(60), .5)
    [put(st('germs') + .3 + .45 * i, pop(300 + 40 * i), .22, -.3 + .3 * i) for i in range(3)]; [put(C('germs', w) - .1, stamp(), .20, -.6) for w in ('warm', 'wet', 'free')]; [put(C('germs', 'relatives') - .3 + .07 * i, pop(340 + 25 * (i % 7)), .13, rng.uniform(-.7, .7)) for i in range(15)]
    [put(C('platelets', 'jump') - .5 + .06 * i, splat(), .16, rng.uniform(-.3, .1)) for i in range(16)]; put(L('platelets', 2, 1) - .3, stamp(), .7, .4)
    put(C('mast', 'fills') - .1, pen(1.7), .20, .4); put(L('mast', 1, 1) + .02, stamp(), .75, .4); hit = C('mast', 'hits') - .05; put(hit, thunk(110), .4, -.5); put(hit + .1, alarm(1.7), .17, -.5); put(L('mast', 3), steam(), .14); [put(L('mast', 4) + .5 + .2 * i, thunk(150), .16, -.3 + .2 * i) for i in range(4)]
    a = st('neutro'); [put(a + .2 + .26 * i, thunk(95), .16, -.6 + .04 * i) for i in range(18)]; [put(C('neutro', 'week') - .5 + .11 * i, key_(), .4, .4) for i in range(7)]; put(C('neutro', 'swallow'), gulp(), .4, -.3); put(C('neutro', 'poison'), steam(), .18, .2); put(C('neutro', 'net') - .15, whoosh(.6), .55, .2)
    [put(C('macro', 'eats', i) + .25, chomp(), .5, -.1 + .1 * i) for i in range(3)]; put(st('macro') + .3, thunk(48), .6); [put(C('macro', 'builders') + .15 * i, thunk(190), .14, -.5 + .1 * i) for i in range(9)]; put(C('macro', 'files') - .1, pen(1.), .2, .5); put(L('macro', 3) + .35, stamp(), .75, .5)
    [put(C('theend', 'paperwork') - .5 + .17 * i, paper(), .55, -.5 + .25 * i) for i in range(5)]
    e = C('courier', 'eats'); put(e + .35, chomp(), .45, -.1); put(C('courier', 'tears'), rip(), .30, -.1); put(C('courier', 'pins') + .2, ding(2300), .10, -.1); put(C('courier', 'leaves') + .8, whoosh(.5), .5, .5); [put(L('courier', 2) + .3 + .55 * i, drip(), .10, -.7 + .16 * i) for i in range(9)]; put(L('courier', 3) + .1, creak(), .20)
    c0 = st('counter'); [put(c0 + .5 + 1.0 * i, key_(), .20, -.5) for i in range(int(L('counter', 3) - c0))]; put(c0 + .3, crowd(L('counter', 3) - c0 - .5), .028); [put(L('counter', k) + .05, stamp(), .34, -.3) for k in (4, 5, 6, 7)]; [put(L('counter', 8) + .2 + .09 * i, key_(), .22, -.5) for i in range(int((L('counter', 8, 1) - L('counter', 8)) / .09))]; put(L('counter', 9) + .28, ding(), .35); put(L('counter', 9) + .9, stamp(), .6)
    [put(C('hiring', w) - .1, pop(360 + 60 * i), .3) for i, w in enumerate(('two', 'four'))]; f, h = C('hiring', 'few'), C('hiring', 'thousands'); [put(f + .055 * i, pop(300 + 20 * (i % 11)), .09, rng.uniform(-.8, .8)) for i in range(int((h - f + .5) / .055))]; [put(L('hiring', 1) - .1 + .16 * i, paper(.2), .35, -.7 + .22 * i) for i in range(7)]; put(C('hiring', 'hiring') - .12, stamp(), .8)
    put(C('fever', 'writes'), paper(.5), .4, .3); [put(C('fever', 'turns') + .1 + .09 * i, key_(), .5, .3) for i in range(10)]; [put(C('fever', 'shiver') + .071 * i, key_(), .22, .7) for i in range(24)]; put(C('fever', 'management') - .1, stamp(), .5, -.4)
    put(C('bcell', 'fits') - .3, ding(1980), .12, -.5); put(C('bcell', 'signature') - .1, paper(.4), .4); [put(C('bcell', 'helper') + .24 * i, thunk(130), .10, .8 - .1 * i) for i in range(7)]; a = L('bcell', 3); put(a - 1.0, pen(.75), .30, .2); put(a + .08, stamp(), .95)
    a = L('factory', 1); put(C('factory', 'factory'), steam(), .22, -.4); [put(C('factory', 'antibodies') + .22 * i, thunk(170) if i % 2 else key_(), .16 if i % 2 else .3, -.3 + .6 * (i % 2)) for i in range(int((a - C('factory', 'antibodies')) / .22))]; [put(L('factory', 2) + .15 + .11 * i, splat(), .15, rng.uniform(-.6, .1)) for i in range(24)]; put(L('factory', 3) + 1.0, chomp(), .8, .3); put(L('factory', 3) + 1.35, gulp(), .4, .3)
    put(st('victory') + .1, crowd(L('victory', 1) - st('victory')), .10); [put(C('victory', 'die') - .4 + .12 * i, pop(420 - 26 * i), .12, -.6 + .13 * i) for i in range(9)]; put(C('victory', 'file') - .1, creak(), .12, .2); put(C('victory', 'file') + .5, thunk(120), .4, .2)
    put(C('archive', 'influenza') - .1, thunk(50), .5); [put(L('archive', 1) + .05 + .035 * i, pop(300 + 8 * i), .06, -.6 + .16 * (i % 8)) for i in range(32)]; put(L('archive', 2) - .05, creak(), .20, .1); put(C('archive', 'still') - .2, paper(.4), .4, .1)
    [put(C('school', 'fail', i) - .02, thunk(85), .55, -.6 + 1.1 * i) for i in (0, 1)]; [put(C('school', 'fail', i) + .05, whoosh(.6), .4, -.6 + 1.1 * i) for i in (0, 1)]; [put(L('school', 3) + .007 * i, key_(), .05, -.5 + .01 * i) for i in range(100)]
    put(L('pollen', 2), paper(.4), .4); put(C('pollen', 'file') + .5, stamp(), .7); [put(C('pollen', 'arms') + .1 * i, key_(), .5, -.6 + .2 * i) for i in range(7)]; f = C('pollen', 'full') - .05; put(f, alarm(L('pollen', 2, 1) + .55 - f), .22); [put(C('pollen', 'emergency') + 1.0 * i, heart(), .5) for i in range(3)]
    d = st('drill'); put(C('drill', 'fill'), pen(1.4), .24, -.3); put(C('drill', 'burglar') - .3, creak(), .16, .5); put(C('drill', 'arrives') + .1, stamp(), .7, -.2); [put(C('drill', 'piece') - .5 + .7 * i, paper(.3), .4, .3) for i in range(2)]; [put(C('drill', w) - .1, stamp(), .45, -.6 + .4 * i) for i, w in enumerate(('run', 'ask', 'hire', 'file'))]
    f = C('drill', 'fire') - .1; put(f, alarm(1.6), .15, .3); [put(f + .13 * i, thunk(120 + 20 * (i % 3)), .14, -.5 + .03 * i) for i in range(int((S['drill'].end - f - .3) / .13))]
    put(st('again') + .4, rip(), .16, -.2); ow = C('again', 'envelope') + .5; put(ow, slice_(), .75); f = L('again', 2); [put(C('again', 'get', 1) - .3 + .26 * i, thunk(140), .10, -.8 + .1 * i) for i in range(8)]; put(f - .3, creak(), .14, .7); z = f + 1.15; put(z, stamp(), 1.0, .1); put(S['again'].end - .25, chomp(), .8, -.3)
    put(L('finger', 2) + .2, paper(.5), .5); put(C('finger', 'due') + .05, stamp(), .8, .1); put(L('finger', 4) - .1, paper(.4), .5, .5); put(L('finger', 4, 1) + 1.31, stamp(), .6, .5); put(st('credit') + 1.0, crowd(S['credit'].dur - 2.), .10)
    return buf[:int(total * SR)]


def main():
    v, r = sf.read(HERE / 'build/voice.wav'); assert r == SR; total = round(P.timeline()['duration'] * 30) / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v)
    compose(); m = np.pad(play(total), ((0, 2), (0, 0)))[:n]; fx = effects(total)[:n]; fx = np.pad(fx, ((0, n - len(fx)), (0, 0)))
    t = tt(1.4); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 5.5)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; f = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(f(np.where(env, 1., 0.), .55) * 1.35, 0, 1)      # the band steps back while someone speaks
    lv = np.sqrt(np.maximum(f((m ** 2).mean(1), 1.6), 0)) + 1e-5; m *= np.clip((np.median(lv[lv > .001]) / lv) ** .62, .3, 5.)[:, None]      # a solo clarinet and a full band end up nearer each other
    m *= .050 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.25 - .85 * duck)[:, None]; x = room(fx, .07) * (.62 - .22 * duck)[:, None]
    y = v[:, None] + w + x; fade = np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.5 * SR)))[:, None]; y *= fade
    sf.write(HERE / 'build/premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    q = int(.004 * SR); gain = uniform_filter1d(np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]
    sf.write(HERE / 'build/mix.wav', y, SR, subtype='PCM_24'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}'); R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6) if len(z) else -99
    for s in P.shots(): i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; print(f'{s.id:10} voice {R(v[i:j][a]):6.1f}  music under it {R(w[i:j][a]):6.1f}  effects under it {R(x[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main()

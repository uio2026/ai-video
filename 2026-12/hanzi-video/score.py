"""The sound: original music for plucked strings and wood, the effects, and the mix. python score.py writes build/mix.wav.

The music is written here as notes and played by a sound font (tinysoundfont). A plodding five-note tune belongs to the
turtle, and it returns whenever the turtle does. The tools that shaped the characters are the percussion: scratching,
a crack, poured metal, a brush, type, keys. The last word is rain.
"""
import math, pathlib, re, subprocess
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt
import matter as M
HERE = pathlib.Path(__file__).parent; SR = 48000
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), 'o': (0, 3, 6, 9)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(koto=(0, 0, 107, 48), pipa=(1, 0, 106, 78), dulc=(2, 0, 15, 84), flute=(3, 0, 73, 58), shaku=(4, 0, 77, 44), harp=(5, 0, 46, 72), pizz=(6, 0, 45, 60), bass=(7, 0, 32, 64), strs=(8, 0, 48, 64), kit=(9, 128, 0, 64), taiko=(10, 0, 116, 64), wood=(11, 0, 115, 88), marim=(12, 0, 12, 52), bell=(13, 0, 14, 70), square=(14, 0, 80, 60), fiddle=(15, 0, 110, 50))
EV = []                                                  # (time, instrument, key, velocity, length)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

# The number after the last dot is the length in beats: C5 is one beat, C5.5 a half, E5.1.5 one and a half. Five notes: G A B D E.
TURTLE = 'G4 r.5 A4.5 B4 r|D5 r.5 B4.5 A4.2|G4 r.5 A4.5 B4.5 A4.5 G4|E4.2 r.2|G4 r.5 A4.5 B4 r|D5 r.5 E5.5 D5.2|B4.5 A4.5 G4 A4 E4|G4.3 r'
TURTLE_C = 'G D G Em G D Em,D G'.split()
BONE = 'E4.3 G4|A4.4|r D5.2 B4|A4.4|E5.3 D5|B4.2 A4.2|G4.3 A4|E4.4'
BONE_C = 'Em Em D D Em Em G Em'.split()
MACHINE = 'G5.5 G5.5 D5 E5.5 D5.5 B4|A4.5 B4.5 D5 B4.2|G5.5 G5.5 D5 E5.5 G5.5 A5|G5.5 E5.5 D5 r.2|E5.5 E5.5 D5 B4.5 A4.5 B4|D5.5 B4.5 A4 G4 A4|B4.5 D5.5 E5 D5.5 B4.5 A4|G4.2 r.2'
MACHINE_C = 'G D G D Em D Em,D G'.split()
RAIN = 'B4.3 D5|E5.4|D5.2 B4.2|A4.4|G4.3 A4|B4.2 D5.2|A4.3 G4|G4.4'
RAIN_C = 'G Em G D Em G D G'.split()


def melody(s, t0, beat, ins, v, tr=0, t1=1e9, leg=.90):
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); t = t0 + b * beat
        if m[1] != 'r' and t < t1 - .08: note(t, ins, midi(m[1]) + tr, v + 6 * (b % 2 == 0), min(d * beat * leg, max(.08, t1 - t)))
        b += d
    return b
def comp(cs, t0, t1, beat, kind, v, tr=0, ins='pizz', bass='bass', drums=1.):
    """Bass, plucked chords and wood until t1."""
    n = int((t1 - t0) / beat + .02)
    for i in range(n):
        t = t0 + i * beat; bar, b = divmod(i, 4); q = cs[bar % len(cs)].split(','); root, ch = chord(q[b * len(q) // 4]); lo = 28 + (root + tr - 4) % 12; hi = sorted((lambda k: k + 12 * (k < 55))(48 + (root + tr + x) % 12) for x in ch)
        if kind == 'walk':                                  # four short legs
            if b in (0, 2): note(t, bass, lo + (0 if b == 0 else 7), v + 4, beat * .5)
            if ins and b in (1, 3): [note(t, ins, h, v - 14, beat * .3) for h in hi[:3]]
            if drums: note(t, 'wood', 67 if b % 2 else 60, (v - 6) * drums, .1); b == 3 and note(t + beat * .5, 'wood', 67, (v - 16) * drums, .1)
        if kind == 'clock':
            if b in (0, 2): note(t, bass, lo + (0 if b == 0 else 7), v + 2, beat * .4)
            if ins: [note(t + beat * x, ins, hi[(i * 2 + int(x * 2)) % 3] + 12, v - 14, beat * .3) for x in (0, .5)]
            if drums: [note(t + beat * x, 'wood', 72 if x else 64, (v - 18) * drums, .05) for x in (0, .5)]
        if kind == 'still':
            if b == 0: note(t, 'harp', lo + 12, v, beat * 3.6)
            elif ins: note(t, ins, hi[(b - 1) % 3], v - 12, beat * 2.4); b == 3 and note(t + beat * .5, ins, hi[1] + 12, v - 18, beat * 2)
        if kind == 'drum':
            if b in (0, 2): note(t, 'taiko', 38, v + 14 * (b == 0), .8); note(t, bass, lo, v, beat * .8)
            if b == 3: note(t, 'taiko', 45, v - 14, .4); note(t + beat * .5, 'taiko', 45, v - 8, .4)
            if ins and b in (1, 3): [note(t, ins, h, v - 12, beat * .3) for h in hi[:3]]
def fit(t0, t1, beat, per=4):
    """A tempo near the one asked for that ends on a bar line."""
    return (t1 - t0) / max(per, per * round((t1 - t0) / beat / per))
def tune(s, cs, t0, t1, beat, kind, lead, v, tr=0, loop=32, low=-6, **k):
    b = fit(t0, t1, beat); t = t0
    while t < t1 - .3:
        for ins, oc, dv in lead: melody(s, t, b, ins, v + dv, tr + 12 * oc, t1)
        t += loop * b
    comp(cs, t0, t1, b, kind, v + low, tr, **k); return b
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]
def run(t, ks, ins, v, gap=.09): [note(t + gap * i, ins, k, v + 2 * i, .8) for i, k in enumerate(ks.split())]


def compose():
    S = {s.id: s for s in M.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; K = lambda i, k, j: S[i].start + S[i].cap(k, j); st = lambda i: S[i].start; en = lambda i: S[i].end
    WALK = 60 / 92
    a, wr = st('packet') + .2, L('packet', 3); tune(BONE, BONE_C, a, L('packet', 2) - .2, 60 / 84, 'still', (('koto', 0, 0),), 66, ins='dulc'); hold('E3 B3 E4', L('packet', 2) - .1, wr - L('packet', 2), 'strs', 46); note(wr + .1, 'taiko', 36, 96, 2); run(wr + .1, 'E4 G4 A4 B4 D5 E5 G5', 'koto', 66)
    a, b = st('title') + .1, en('title'); note(a, 'taiko', 36, 104, 2); tune(TURTLE, TURTLE_C, a + .3, b, 60 / 100, 'walk', (('koto', 0, 6), ('flute', 1, -10)), 76); hold('G2 D3 G3', a, b - a, 'strs', 50)
    tune(TURTLE, TURTLE_C, st('legend') + .1, L('legend', 2) - .3, WALK, 'walk', (('dulc', 0, 0),), 60, tr=-2, drums=.7); note(C('legend', 'ox') - .1, 'taiko', 38, 92, 1); note(C('legend', 'turtle') - .1, 'taiko', 38, 96, 1); note(C('legend', 'turtle') + .5, 'wood', 60, 80, .1); note(C('legend', 'turtle') + .75, 'wood', 67, 76, .1)
    tune(TURTLE, TURTLE_C, st('turtle') + .1, en('turtle') - .1, WALK, 'walk', (('koto', 0, 4), ('marim', 0, -8)), 70)
    a, cr = st('ask') + .2, L('ask', 3) - .55; tune(BONE, BONE_C, a, L('ask', 2) - .2, 60 / 80, 'still', (('shaku', 0, 0),), 60, ins='koto'); h = L('ask', 2); hold('E2 B2', h, cr - h, 'strs', 50); [note(h + i * (cr - h) / 40, 'taiko', 36, 18 + i, .3) for i in range(40)]                    # and then nothing, until it cracks
    hold('E4 G4 B4', L('ask', 4), 2.2, 'harp', 58); note(C('ask', 'pok') - .02, 'wood', 58, 108, .2)
    a, b = st('hao') + .2, L('hao', 3) - .2; tune(BONE, BONE_C, a, b, 60 / 76, 'still', (('koto', 0, 0),), 58, ins='harp', tr=2); tune('G4.5 G4.5 D5 E5.5 D5.5 G5|D5.3 r', ['G', 'D'], L('hao', 3), en('hao') - .1, 60 / 112, 'drum', (('pipa', 0, 0),), 74, loop=8)
    a, b = st('pictures') + .1, L('pictures', 5) - .1; tune(MACHINE, MACHINE_C, a, b, 60 / 108, 'walk', (('dulc', 0, 0), ('flute', 0, -8)), 64, ins='pizz', drums=.6); note(L('pictures', 5) + .05, 'bass', 'G1', 86, 1.5); note(L('pictures', 5) + .4, 'pizz', 'F#3', 78, .3)
    a, b = st('stuck') + .1, L('stuck', 1) - .1; [note(K('stuck', 0, j) + 1.2 + .2 * i, 'pizz', k, 72, .2) for j in range(3) for i, k in enumerate(('E4', 'F4'))]; tune(BONE, BONE_C, b, en('stuck') - .1, 60 / 88, 'still', (('shaku', 0, 0),), 56, ins='koto')
    a, p, w = st('wheat') + .1, L('wheat', 3) - .2, L('wheat', 4) - .2; tune(TURTLE, TURTLE_C, a, p, 60 / 92, 'still', (('flute', 0, 0),), 58, ins='harp', tr=5); note(p + .5, 'kit', 49, 74, 1); tune(MACHINE, MACHINE_C, p + .5, w - .1, 60 / 126, 'clock', (('pipa', 0, 6),), 76, ins='marim'); tune(MACHINE, MACHINE_C, w, L('wheat', 5) - .2, 60 / 104, 'drum', (('dulc', 0, 0),), 62, tr=-3); [note(K('wheat', 5, j) + .4 + .16 * i, 'pizz', k, 74, .15) for j in (1, 2) for i, k in enumerate(('B4', 'D5'))]
    tune(MACHINE, MACHINE_C, K('machine', 0, 1) - .2, L('machine', 3) - .1, 60 / 120, 'clock', (('marim', 0, 4), ('dulc', 0, -8)), 68, ins='pizz'); run(C('machine', 'mother') - .1, 'G4 B4 D5 G5', 'harp', 70); [note(L('machine', 3, 1) + .1 + .2 * i, 'pizz', k, 80, .2) for i, k in enumerate(('D4', 'C#4', 'C4'))]
    tune(MACHINE, MACHINE_C, st('voice') + .1, en('voice') - .1, 60 / 126, 'clock', (('pipa', 0, 0), ('marim', 0, -6)), 66, ins='pizz')
    a, w, o = st('whale') + .1, L('whale', 2) - .1, L('whale', 4) - .2; [note(a + .5 + 1.1 * i, 'wood', 64 - i % 3 * 3, 60, .1) for i in range(int((w - a - .6) / 1.1))]; hold('G2 D3', w, 5., 'strs', 60); [note(w + .1 + 1.1 * i, 'fiddle', k, 56, 1.3) for i, k in enumerate(('G3', 'D4', 'B3'))]; tune(MACHINE, MACHINE_C, o, en('whale') - .1, 60 / 126, 'clock', (('marim', 0, 4), ('flute', 0, -8)), 66, tr=5, ins='pizz')
    a, c = st('drift') + .1, L('drift', 2) - .2; tune(RAIN, RAIN_C, a, c, 60 / 80, 'still', (('shaku', 0, 2),), 58, ins='harp'); tune('G4 G4.5 A4.5 B4 G4|D5 B4 A4 D4|G4 G4.5 A4.5 B4 D5|E5.5 D5.5 A4 G4.2', ['G', 'D', 'Em', 'D,G'], c, L('drift', 3, 1), 60 / 116, 'drum', (('fiddle', 0, 0), ('harp', 0, 4)), 66, loop=16); tune(TURTLE, TURTLE_C, L('drift', 4) - .1, en('drift') - .1, 60 / 84, 'still', (('koto', 0, 0),), 56, ins='harp')
    a, b, c = st('bronze') + .1, L('bronze', 2) - .2, C('bronze', 'sun', 1) if [x[0] for x in S['bronze'].words].count('sun') > 1 else L('bronze', 2) + 3; tune(BONE, BONE_C, a, b, 60 / 92, 'walk', (('koto', 0, 0),), 60, ins='pizz', drums=.6); hold('E2 B2 E3', b, c - b, 'strs', 60); [note(b + .3 + .8 * i, 'bell', k, 46, 3.) for i, k in enumerate(('E4', 'B4', 'E5', 'G5', 'B5'))]; hold('G3 D4 B4', c, en('bronze') - c, 'strs', 56); note(c, 'bell', 'G4', 70, 3)
    a, w, z = st('qin') + .1, L('qin', 1) - .1, L('qin', 2) - .1; tune('E5.5 D5.5 E5 B4.5 D5.5 A4|E5.5 G5.5 A5 G5.5 E5.5 D5', ['Em', 'D'], a, w, 60 / 138, 'drum', (('pipa', 0, 0),), 72, loop=8); [(note(t - .05, 'taiko', 36, 112, 2), note(t - .05, 'bass', 'E1', 100, 1.4), hold('E3 B3 E4', t - .05, .9, 'strs', 76)) for t in (w + .1, C('qin', 'weights'), C('qin', 'axles'), K('qin', 1, 2))]; hold('E3 B3 G4', z, en('qin') - z, 'strs', 50); [note(z + .5 + 1.1 * i, 'koto', k, 58, 2.) for i, k in enumerate(('E4', 'G4', 'A4'))]
    a, m, d = st('clerk') + .1, L('clerk', 1) - .1, L('clerk', 4) - .3; tune(TURTLE, TURTLE_C, a, m - .1, 60 / 76, 'still', (('shaku', 0, 0),), 54, ins='koto'); tune(MACHINE, MACHINE_C, m, K('clerk', 3, 1) - .2, 60 / 144, 'clock', (('pipa', 0, 2), ('dulc', 0, -6)), 70, ins='pizz'); t = K('clerk', 3, 1); [note(t + .55 * i, 'koto', k, 62, .5) for i, k in enumerate(('G4', 'A4', 'B4'))]; [note(d + .7 + .8 * i, 'koto', k, 56, 1.2) for i, k in enumerate(('D5', 'B4', 'A4', 'G4', 'E4'))]
    a, f, z = st('book') + .1, L('book', 1) - .2, L('book', 2) - .2; tune(RAIN, RAIN_C, a, f, 60 / 88, 'still', (('koto', 0, 2),), 60, ins='dulc'); hold('E2 B2 E3', f, z - f, 'strs', 54); [note(f + 1.2 + 1.2 * i, 'harp', k, 48, 2.4) for i, k in enumerate(('E3', 'G3', 'A3', 'E3'))]; run(z + 1., 'G4 A4 B4 D5 E5 G5', 'koto', 66, .12); hold('G3 D4 B4', z + 1.6, 1.6, 'strs', 52)
    r, d = K('press', 1, 1) - .2, L('press', 3) - .2; tune(MACHINE, MACHINE_C, st('press') + .1, r - .2, 60 / 132, 'clock', (('dulc', 0, 0),), 66, ins='marim'); hold('G2 D3 G3 B3', r, 3., 'strs', 66); note(r, 'taiko', 36, 96, 2); tune(BONE, BONE_C, L('press', 2) - .1, d - .1, 60 / 120, 'clock', (('pipa', 0, 0),), 62, ins='marim'); hold('E3 B3', d, 2.5, 'strs', 44); tune(TURTLE, TURTLE_C, K('press', 3, 1) - .2, en('press') - .1, WALK, 'walk', (('koto', 0, 4),), 70)
    a, l, v = st('typewriter') + .1, L('typewriter', 1) - .2, K('typewriter', 1, 2) - .2; tune(MACHINE, MACHINE_C, a, l, 60 / 116, 'clock', (('marim', 0, 0),), 64, ins='pizz', tr=2); tune(RAIN, RAIN_C, l, v - .4, 60 / 96, 'still', (('flute', 0, 0),), 58, ins='harp', tr=2); hold('E3 A3', v, 2.6, 'strs', 42); run(C('typewriter', 'turned') - .1, 'A4 B4 D5 E5 A5', 'harp', 66)
    a, b, d = st('simple') + .1, L('simple', 1) - .2, L('simple', 2) - .2; tune(BONE, BONE_C, a, b - .1, 60 / 92, 'drum', (('dulc', 0, 0),), 58); tune(MACHINE, MACHINE_C, b, d, 60 / 104, 'walk', (('koto', 0, 0), ('flute', 0, -10)), 62, drums=.6); tune(RAIN, RAIN_C, d, en('simple') - .1, 60 / 80, 'still', (('shaku', 0, 0),), 54, ins='harp')
    q, z = C('break', 'seven'), L('break', 2); [note(st('break') + .6 + 1.1 * i, 'koto', k, 58, 1.4) for i, k in enumerate(('G4', 'A4', 'B4'))]; [note(q - 1.6 + .1 * i, 'taiko', 36, 30 + 4 * i, .2) for i in range(16)]; note(q, 'taiko', 36, 108, 2); hold('G3 D4 G4 B4', q, 1.6, 'strs', 74); tune(TURTLE, TURTLE_C, z - .1, en('break'), 60 / 126, 'walk', (('koto', 0, 8), ('flute', 1, -4), ('dulc', 1, -6)), 80, loop=16)
    tune(MACHINE, MACHINE_C, st('typing') + .1, en('typing') - .1, 60 / 128, 'clock', (('square', 0, -14), ('marim', 0, 0)), 66, ins='pizz'); a, b, c = st('emoji') + .1, L('emoji', 1) - .1, L('emoji', 3) - .1; tune(MACHINE, MACHINE_C, a, b, 60 / 138, 'clock', (('square', 0, -14),), 66, ins='marim', tr=3); [note(K('emoji', 1, 1) + .1 + .55 * i, 'square', k, 48, .12) for i, k in enumerate(('G4', 'A4', 'C5', 'E5', 'D5', 'A4'))]; [note(L('emoji', 2) + .2 * i, 'square', k, 46, .18) for i, k in enumerate(('E4', 'Eb4', 'D4', 'C#4'))]; tune(TURTLE, TURTLE_C, c, en('emoji') - .1, 60 / 100, 'walk', (('koto', 0, 2), ('square', 0, -18)), 66)
    a, b, r = st('rain') + .2, L('rain', 1) - .2, L('rain', 2); tune(BONE, BONE_C, a, b, 60 / 76, 'still', (('shaku', 0, 0),), 54, ins='koto'); tune(RAIN, RAIN_C, b, r - .35, 60 / 72, 'still', (('koto', 0, 0),), 56, ins='harp'); hold('G2 D3 B3 D4 G4', r + .3, en('rain') - r + .5, 'strs', 54); [note(r + .3 + .21 * i, 'harp', k, 44 + i % 3 * 6, 1.4) for i, k in enumerate(('G5', 'D5', 'E5', 'B4', 'D5', 'A4', 'B4', 'G4', 'D5', 'G5'))]
    tune(TURTLE, TURTLE_C, st('end') + .4, en('end') - .1, 60 / 84, 'walk', (('koto', 0, 0),), 62, loop=16); a, b = st('credit') + .05, en('credit') - 1.9; tune(TURTLE, TURTLE_C, a, b, 60 / 116, 'walk', (('koto', 0, 6), ('flute', 1, -6), ('dulc', 1, -4)), 80); hold('G3 D4 G4 B4', b, 1.5, 'strs', 72); note(b, 'taiko', 36, 104, 1.5); note(b, 'koto', 'G4', 92, 1.5); note(b + .9, 'wood', 58, 92, .2)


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
rng = np.random.default_rng(48); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def thunk(f=70): t = tt(.35); return np.sin(2 * np.pi * (f * t + 14 * (1 - np.exp(-t * 40)))) * np.exp(-t * 16) + .5 * hiss(.35, 300, 2600) * np.exp(-t * 60)
def pop(f=420): t = tt(.12); return np.sin(2 * np.pi * (f * t + f * 5.4 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 900)
def paper(d=.28): t = tt(d); return hiss(d, 1200, 8000) * np.exp(-((t - d * .3) / (d * .2)) ** 2) * (.6 + .4 * np.sin(t * 190))
def whoosh(d=.5): t = tt(d); return hiss(d, 300, 2600) * np.sin(np.pi * t / d) ** 2
def drip(): t = tt(.2); return np.sin(2 * np.pi * (700 * t + 2600 * t * t)) * np.exp(-t * 24)
def ding(f=1760): t = tt(1.4); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for a, m, d in ((.6, 1, 4), (.3, 2.76, 8), (.15, 5.4, 14)))
def key_(): t = tt(.06); return hiss(.06, 1400, 6000) * np.exp(-t * 110)
def scrape(d=.3): t = tt(d); return hiss(d, 1800, 6500) * (.35 + .65 * (np.sin(2 * np.pi * 31 * t + 3 * np.sin(17 * t)) > -.3)) * np.sin(np.pi * t / d) ** .6         # a point on bone
def crack(): t = tt(.5); return hiss(.5, 900, 9000) * np.exp(-t * 60) + .9 * np.sin(2 * np.pi * (900 * t - 900 * t * t)) * np.exp(-t * 55) + .35 * np.roll(hiss(.5, 1500, 8000) * np.exp(-t * 90), int(.055 * SR))
def pour(d): t = tt(d); return hiss(d, 150, 1400) * (.6 + .4 * np.sin(2 * np.pi * 7 * t)) * np.sin(np.pi * t / d)
def sizzle(d): t = tt(d); return hiss(d, 4000, 12000) * (rng.random(len(t)) > .3) * np.minimum(1, np.minimum(t * 3, (d - t) * 5))
def brush(d=.35): t = tt(d); return hiss(d, 700, 3800) * np.sin(np.pi * t / d) ** 1.3
def clack(): t = tt(.12); return hiss(.12, 1800, 7000) * np.exp(-t * 70) + .7 * np.sin(2 * np.pi * 620 * t) * np.exp(-t * 45) + .4 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t * 60)
def grind(d): t = tt(d); return hiss(d, 250, 1500) * (.5 + .5 * np.sin(2 * np.pi * 2.2 * t)) * np.minimum(1, np.minimum(t * 5, (d - t) * 5))
def morse(d): t = tt(d); return np.sin(2 * np.pi * 740 * t) * np.minimum(1, np.minimum(t * 300, (d - t) * 300))
def shower(d): t = tt(d); x = hiss(d, 900, 9000) * .5; k = rng.integers(0, len(t) - 900, int(d * 130)); q = np.exp(-np.arange(900) / 130) * np.sin(np.arange(900) * .33); [x.__setitem__(slice(i, i + 900), x[i:i + 900] + q * rng.random() * 1.6) for i in k]; return x * np.minimum(1, np.minimum(t * .8, (d - t) * 1.2))
def foot(): t = tt(.12); return np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40) + .3 * hiss(.12, 800, 3000) * np.exp(-t * 80)


def effects(total):
    buf = np.zeros((int((total + 2) * SR), 2)); S = {s.id: s for s in M.shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; K = lambda i, k, j: S[i].start + S[i].cap(k, j); st = lambda i: S[i].start; en = lambda i: S[i].end
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    def steps(t0, t1, gap=.58, g=.22): [put(t0 + gap * i, foot(), g, -.3 + .6 * (i % 2)) for i in range(int((t1 - t0) / gap))]
    def cuts(t0, n, gap, g=.16, pan=0.): [put(t0 + gap * i, scrape(.12 + .16 * rng.random()), g, pan + .3 * rng.uniform(-1, 1)) for i in range(n)]
    g0 = K('packet', 1, 1); put(K('packet', 0, 2) - .2, grind(.7), .35, .3); put(L('packet', 1) - .3, paper(.5), .5); put(g0 + .2, grind(1.5), .4); cuts(L('packet', 3) - .5, 8, .1, .2)
    cuts(st('title') + .5, 12, .17, .22, -.2); cuts(st('title') + 2.4, 9, .14, .2, .1); put(C('legend', 'ox') - .45, whoosh(.5), .3, -.4); put(C('legend', 'turtle') - .45, whoosh(.5), .3, .4)
    cuts(st('turtle') + .3, 9, .16, .22); steps(K('turtle', 2, 2) + .5, en('turtle') + .2); cuts(st('ask') + .8, 5, .18); cuts(L('ask', 1), 5, .13, .16, -.5); cuts(C('ask', 'win') - .3, 6, .13); cuts(K('ask', 1, 1), 8, .14, .16, .5)
    hot, cr = K('ask', 2, 1), L('ask', 3) - .55; put(hot, sizzle(cr - hot + 1.), .10); put(cr, crack(), 1.15); put(C('ask', 'pok') - .02, crack(), .5); cuts(st('hao') + .3, 30, .16, .15, -.3); put(L('hao', 3) - .1, whoosh(.5), .35)
    for a, n in ((st('pictures') + .3, 8), *((C('pictures', w) - .15, 4) for w in ('sun', 'moon', 'mountain', 'horse')), *((K('pictures', 2, j), 4) for j in range(3)), (L('pictures', 3) + .1, 5), (L('pictures', 4), 12)): cuts(a, n, .12, .15)
    [cuts(K('stuck', 0, j), 7, .2, .16, -.5 + .5 * j) for j in range(3)]; [put(L('stuck', 1) - .2 + .008 * i, key_(), .05, -.6 + .06 * (i % 20)) for i in range(0, 100, 2)]; cuts(L('wheat', 2) - .1, 7, .14, .16, .4); steps(L('wheat', 3), L('wheat', 4) - .3); [put(L('wheat', 4) + .2 * i, thunk(70), .4, -.5 + .5 * i) for i in range(3)]; steps(K('wheat', 5, 1), K('wheat', 5, 2))
    [put(t, clack(), .35, p) for t, p in ((st('machine') + S['machine'].cap(0, 0) + .3, -.4), (K('machine', 0, 1) - .1, .4))]; put(K('machine', 2, 2) + .35, clack(), .7); put(K('machine', 3, 1), brush(.3), .5, .4); put(K('machine', 3, 1) + .25, brush(.3), .5, .4)
    [put(K('voice', 0, j) + 1.05, clack(), .4, -.5 + .5 * j) for j in range(3)]; steps(K('voice', 1, 1), L('voice', 2) - .3, .6, .16); [put(L('voice', 2) - .2 + .012 * i, key_(), .10, -.4 + .05 * (i % 10)) for i in range(0, 100, 2)]
    w = L('whale', 2) - .1; put(w, whoosh(1.4), .5, .3); put(w + .5, pour(2.2), .22); [put(L('whale', 5) + .13 * i, drip(), .12, rng.uniform(-.7, .7)) for i in range(16)]; [put(L('drift', 2) + 1.9 + .22 * i, pop(300 + 40 * i), .2, -.4 + .16 * i) for i in range(6)]; [put(L('drift', 3) + .1 + .14 * i, foot(), .3, .05 * i) for i in range(14)]
    b = L('bronze', 2) - .3; cuts(L('bronze', 1), 6, .26, .2, -.3); put(b + .4, pour(2.), .8); put(b + 2.4, sizzle(1.6), .12); put(C('bronze', 'corners') - .5, ding(1400), .10); [put(K('qin', 0, 1) + .22 * i, clack(), .28, -.6 + .2 * i) for i in range(7)]; [put(t - .02, thunk(48), .9) for t in (C('qin', 'weights'), C('qin', 'axles'), K('qin', 1, 2))]; put(L('qin', 2), scrape(1.6), .16); put(L('qin', 2) + 1.8, scrape(1.6), .14)
    [put(st('clerk') + .6 + .31 * i, brush(.22), .30, rng.uniform(-.6, .6)) for i in range(12)]; [put(L('clerk', 1) + .16 * i, brush(.18), .34, rng.uniform(-.5, .5)) for i in range(26)]; [put(K('clerk', 2, 2) + .9 + .12 * i, pop(420), .28, .3 + .05 * i) for i in range(4)]; [put(L('clerk', 3) + .1 + .16 * i, brush(.2), .4, -.6 + .2 * i) for i in range(6)]
    [put(st('book') + .4 + .12 * i, brush(.12), .16, .6 - .1 * (i % 12)) for i in range(40)]; n = K('book', 0, 2); [put(n + .05 * i, key_(), .22) for i in range(40)]; put(L('book', 1) + .2, grind(1.6), .22); put(L('book', 2) + .9, brush(.7), .5)
    [put(st('press') + .3 + .25 * i, clack(), .5, -.4 + .4 * i) for i in range(3)]; r = K('press', 1, 1) - .2; [put(r + .045 * i, clack(), .12, rng.uniform(-.9, .9)) for i in range(45)]
    sv = C('press', 'seven'); step = (K('press', 3, 1) - .4 - sv) / 4
    for i, ch in enumerate('7898'):
        q = sv + i * step + .02
        for m in {'7': '--...', '8': '---..', '9': '----.'}[ch]: d = .075 if m == '-' else .03; put(q, morse(d), .13, .3); q += d + .022
    [put(st('typewriter') + .5 + .98 * i, clack(), .5, rng.uniform(-.5, .5)) for i in range(9)]; [put(L('typewriter', 1) + .4 + .13 * i, key_(), .5, rng.uniform(-.3, .3)) for i in range(18)]; put(K('typewriter', 1, 1) + .7, ding(1980), .16); put(K('typewriter', 1, 2) - .2, thunk(45), .5); put(C('typewriter', 'turned') - .3, grind(.6), .4)
    put(K('simple', 0, 2) + .9, paper(.7), .8); put(K('simple', 0, 2) + 1.4, whoosh(.9), .5); [put(L('simple', 1) + .3 + .35 * i, brush(.4), .45, -.5 + .33 * i) for i in range(4)]; put(L('simple', 2) - .1, clack(), .3); q = C('break', 'seven'); put(q - .5, whoosh(.7), .7); put(q, crack(), .6); [put(L('break', 2) + .4 + .05 * i, pop(380 + 50 * (i % 5)), .16, rng.uniform(-.8, .8)) for i in range(14)]
    [put(st('typing') + 1.3 + .09 * i, key_(), .3, rng.uniform(-.5, .5)) for i in range(40)]; k = K('typing', 1, 0); [put(k + d, clack(), .4, p) for d, p in ((1.0, -.1), (1.35, .1))]; [put(K('typing', 1, 1) + .06 * i, pop(420 + 30 * i), .16, -.6 + .17 * i) for i in range(8)]; put(K('typing', 1, 2) + .45, clack(), .5, -.5); [put(st('emoji') + .3 + .12 * i, pop(360 + 70 * i), .25, -.5 + .25 * i) for i in range(5)]; [put(K('emoji', 1, 1) + .1 + .55 * i, pop(500), .28, -.6 + .24 * i) for i in range(6)]; put(L('emoji', 2) - .1, whoosh(.5), .4)
    cuts(st('rain') + .3, 14, .1, .13); put(K('rain', 0, 2), ding(1320), .16); cuts(L('rain', 1) - .1, 8, .2, .2); r = L('rain', 2); put(r - .1, shower(en('rain') - r + 1.2), .20)
    steps(st('end') + .4, st('end') + 2.4, .5, .3); put(K('end', 0, 2) - .1, paper(.6), .6); steps(st('credit') + .3, en('credit') - 1.9, .5, .2)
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

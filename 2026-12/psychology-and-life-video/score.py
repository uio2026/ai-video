"""The sound: an original small-band score, the effects, and the mix. python score.py writes build/mix.wav.

The music is written here as notes and played by a sound font (tinysoundfont). While the twelve words are read, a
celesta plays Brahms's Lullaby (1868): the film never says the missing word, but the band knows it.
Nothing plays while the viewer has to answer, and the prison has no tune.
"""
import io, math, pathlib, re, sys, zipfile
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt, sosfiltfilt
from film import shot, shots
HERE = pathlib.Path(__file__).parent; SR = 48000
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))} | {'Db': 1, 'D#': 3, 'Gb': 6, 'G#': 8, 'A#': 10}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'6': (0, 4, 7, 9), 'M7': (0, 4, 7, 11), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'm': (0, 3, 7), 'm6': (0, 3, 7, 9), 'o': (0, 3, 6, 9), 's': (0, 5, 7, 10), '': (0, 4, 7)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
# instrument: channel, bank, program, pan
BAND = dict(vibes=(0, 0, 11, 74), bass=(1, 0, 32, 60), cel=(2, 0, 8, 84), clar=(3, 0, 71, 46), pizz=(4, 0, 45, 52), bsn=(5, 0, 70, 56), piano=(6, 0, 0, 66), flute=(7, 0, 73, 48), strs=(8, 0, 48, 64), drums=(9, 128, 40, 64), guit=(10, 0, 26, 86), mar=(11, 0, 12, 78), tpt=(12, 0, 59, 50), glock=(13, 0, 9, 80), kit=(14, 128, 48, 64), timp=(15, 0, 47, 64))
EV = []                                                  # (time, instrument, key, velocity, length)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), int(max(1, min(127, v))), d))

THEME = 'E5.5 D#5.5 E5 G4 r|A4.5 C#5.5 E5 G5.1.5 r.5|F5.5 E5.5 D5 A4 r|B4.5 D5.5 F5 E5.5 D5 r.5|E5.5 D#5.5 E5 G4 r|A4.5 C#5.5 E5 A5.1.5 r.5|G5.5 F5.5 D5 B4.5 C5.5 D5|C5.1.5 r.2.5'
THEME_C = 'C6 A7 Dm7 G7 C6 A7 Dm7,G7 C6'.split()
SNEAK = 'C4 Eb4.5 F4.5 F#4 r|G4.5 F#4.5 F4.5 Eb4.5 C4 r|Ab4 G4.5 F#4.5 Eb4 r|D4.5 F4.5 B3 G3 r|C4 Eb4.5 F4.5 F#4 r|G4.5 Bb4.5 C5 r Eb5.5 C5.5|Ab4 F#4.5 G4.5 D4 r|C4 r.3'
SNEAK_C = 'Cm Cm Ab7 G7 Cm Cm Ab7,G7 Cm6'.split()
WALTZ = 'E5.2 G5|D5.2 B4|A4 C5 E5|D5.3|C5.2 E5|F5 E5 D5|B4 A4 B4|C5.3'
WALTZ_C = 'CM7 Em7 FM7 Gs Am7 Dm7 G7 C6'.split()
LULLABY = 'E5.5 E5.5|G5.1.5 E5.5 E5|G5.2 E5.5 G5.5|C6 B5.1.5 A5.5|A5 G5 D5.5 E5.5|F5 D5 D5.5 E5.5|F5.2 D5.5 F5.5|B5.5 A5.5 G5 B5|C6.3'   # Brahms, opus 49 no. 4


def melody(s, t0, beat, ins, v, tr=0, swing=0., t1=1e9, leg=.92):
    """Notes like G5.1.5: name, then length in beats (1 when left out)."""
    b = 0.
    for tok in s.replace('|', ' ').split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = float(m[2] if m[2] and m[2][0] != '5' or not m[2] else '.' + m[2]) if m[2] else 1.
        a, e = [x + (swing if abs(x % 1 - .5) < .01 else 0) for x in (b, b + d)]; t = t0 + a * beat
        if m[1] != 'r' and t < t1 - .1: note(t, ins, midi(m[1]) + tr, v + 6 * (b % 2 == 0), (e - a) * beat * leg)
        b += d
    return b
def prog(cs, bars, per=4):
    """The chord on each beat."""
    out_ = []
    for i in range(bars): q = cs[i % len(cs)].split(','); out_ += [q[j * len(q) // per] for j in range(per)]
    return out_
def rhythm(cs, t0, t1, beat, tr=0, kind='swing', v=60, comp='vibes', drums=True):
    """Bass, chords and drums until t1."""
    per = 3 if kind == 'waltz' else 4; n = int((t1 - t0) / beat + .01); P = prog(cs, n // per + 2, per); r = np.random.default_rng(int(t0 * 7)); last = None
    for i in range(n):
        t = t0 + i * beat; root, ch = chord(P[i]); nx = chord(P[i + 1])[0]; b = i % per; base = 36 + (root + tr) % 12; base += 12 * (base < 38); hi = [48 + (root + tr + x) % 12 for x in ch]; hi = sorted(h + 12 * (h < 53) for h in hi)
        if kind == 'swing':                              # a walking bass
            k = base + (0 if b == 0 else ch[1] if b == 1 else ch[2] if b == 2 else 0); k = (36 + (nx + tr) % 12 + 12 * (36 + (nx + tr) % 12 < 38)) + (-1 if r.random() < .5 else 1) if b == 3 else k; note(t, 'bass', k, v + 12, beat * .9)
            if b in (1, 3) and r.random() < .75: [note(t + beat * (.66 if r.random() < .3 else 0), comp, h, v - 16, beat * .5) for h in hi[1:]]
            if drums:
                note(t, 'drums', 51, v - 22, .2)
                if b in (1, 3): note(t + beat * .66, 'drums', 51, v - 30, .2); note(t, 'drums', 44, v - 16, .1); note(t, 'drums', 38, v - 28, .1)
                if b == 0: note(t, 'drums', 36, v - 20, .1)
        if kind == 'two':                                # sneaking about
            if b in (0, 2): note(t, 'bass', base + (0 if b == 0 else ch[2] - 12 * (base + ch[2] > 50)), v + 14, beat * .7)
            if b in (1, 3): [note(t, comp, h, v - 14, beat * .25) for h in hi[:3]]
            if drums and b in (1, 3): note(t, 'drums', 38, v - 26, .1)
            if drums: note(t + beat * .5, 'drums', 42, v - 34, .05)
        if kind == 'waltz':
            if b == 0: note(t, 'bass', base, v + 4, beat * 2.6)
            else: [note(t, comp, h, v - 18, beat * .8) for h in hi]
        if kind == 'bossa':
            if b in (0, 2): note(t, 'bass', base + (0 if b == 0 else 7), v + 10, beat * 1.3); note(t + beat * 1.5, 'bass', base + (0 if b == 0 else 7), v, beat * .4)
            for s_ in (0, .5): (note(t + s_ * beat, 'drums', 42, v - 30, .05), None)
            if (i % 8) + 0 in (0, 1, 3, 5, 6): [note(t + beat * (.5 if i % 8 in (1, 5) else 0), comp, h, v - 14, beat * .4) for h in hi]
            if (i % 8) in (0, 3, 6): note(t, 'drums', 37, v - 26, .05)
def ending(t, tr=0, v=70, minor=False): [note(t, i, k + tr, v + a, d) for i, k, a, d in (('bass', 36, 12, .5), ('vibes', 60, 0, 1.6), ('vibes', 63 if minor else 64, 0, 1.6), ('vibes', 67, 0, 1.6), ('vibes', 69, 0, 1.6), ('drums', 36, 0, .2), ('drums', 49, -22, 1.5))]
def fit(t0, t1, per=4, bpm=120):
    """The beat length nearest to bpm that ends a whole number of bars at t1."""
    n = max(1, round((t1 - t0) * bpm / 60 / per)); return (t1 - t0) / n / per


def compose():
    S = {s.id: s for s in shots()}; at = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; cue = lambda i, w, n=0: S[i].start + S[i].cue(w, n); st = lambda i: S[i].start
    # 1 the words: a clock, and a lullaby nobody mentions
    b = .73; [note(1.0 + .73 * 2 * k, 'kit', 76 if k % 2 else 77, 26, .05) for k in range(int((at('words', 14) - 1.4) / 1.46))]; t0 = at('words', 1, 1) + .1 - b
    melody(LULLABY, t0, b, 'cel', 70, leg=1.6); [note(t0 + b * (1 + 3 * i), 'strs', k, 40, b * 3.1) for i, q in enumerate(((48, 55), (48, 55), (48, 57), (48, 55), (43, 53), (43, 53), (43, 53), (48, 55))) for k in q]
    note(at('words', 15) + .1, 'bass', 43, 66, .4); note(at('words', 15, 1) - .2, 'bass', 36, 74, .8)
    # 2 the title: here is the tune
    a, e = st('title') + .85, st('ruch') + .1; b = fit(a, e, 4, 126); rhythm(THEME_C, a, e, b, 0, 'swing', 58); melody(THEME, a, b, 'clar', 60, swing=.16, t1=e); melody(THEME, a, b, 'vibes', 54, 12, .16, t1=e)
    # 3 Ruch
    a, w = e, at('ruch', 1) - .2; b = fit(a, w, 4, 112); rhythm(THEME_C, a, w, b, 5, 'swing', 54); melody(THEME, a + 4 * b, b, 'vibes', 54, 5, .16, t1=w)
    m = at('ruch', 2) - .1; bb = fit(w, m, 4, 112)      # the war: a march
    for i in range(int((m - w) / bb + .1)):
        t = w + i * bb; note(t, 'bass', 41 if i % 2 == 0 else 36, 62, bb * .5); note(t, 'kit', 38, 34, .1); [note(t + bb * q, 'kit', 38, 24, .1) for q in ((.5, .75) if i % 2 else (.5,))]
    melody('C5.5 C5.5 F5 A5 F5|G5.5 F5.5 G5 C5 r|C5.5 C5.5 F5 A5 C6|Bb5.5 G5.5 F5 r.2', w, bb, 'tpt', 50, 0, t1=m); z = at('ruch', 4) - .1; b = fit(m, z, 4, 104)
    rhythm(SNEAK_C, m, z, b, 0, 'two', 52, 'pizz'); melody(SNEAK, m, b, 'bsn', 58, t1=z); e = st('zimbardo') + .1; b = fit(z, e, 4, 118); rhythm(THEME_C, z, e, b, 5, 'swing', 58); melody(THEME, z, b, 'clar', 60, 5, .16, t1=e); melody(THEME, z + 16 * b * 2, b, 'vibes', 58, 5, .16, t1=e)
    # 4 Zimbardo
    h = cue('zimbardo', 'five') - .3; b = fit(e, h, 3, 104); rhythm(WALTZ_C, e, h, b, 0, 'waltz', 50, 'guit'); melody(WALTZ, e, b, 'flute', 52, t1=h); hs = at('zimbardo', 1) - .2; [note(h + x, 'piano', k, 42, 2.6) for x, q in ((0, (45, 57, 60, 64)), (2.0, (41, 57, 60, 65))) for k in q if h + x < hs - .4]
    tv = at('zimbardo', 4) - .1; b = fit(hs, tv, 4, 116); rhythm(THEME_C, hs, tv, b, 5, 'swing', 54); melody(THEME, hs, b, 'clar', 54, 5, .16, t1=at('zimbardo', 2) - .1); q = at('zimbardo', 5) - .15; b = fit(tv, q, 4, 124); rhythm(THEME_C, tv, q, b, 7, 'bossa', 54, 'guit'); melody(THEME, tv, b, 'flute', 52, 7, t1=q)
    [note(q + x, 'piano', k, v, 3.2) for x, k, v in ((0, 43, 46), (0, 55, 42), (0, 59, 42), (0, 62, 44), (1.3, 67, 40), (1.9, 71, 40), (2.6, 74, 42))]
    # 5 Gerrig: a story, a plank, a drum roll
    a = st('gerrig') + .3; g = at('gerrig', 2) + .1; y = at('gerrig', 3); b = fit(a, g, 3, 108); rhythm(WALTZ_C, a, g, b, 7, 'waltz', 52, 'pizz'); melody(WALTZ, a, b, 'clar', 54, 7, t1=g)
    k = 0; t = g
    while t < y - .15: u = (t - g) / (y - g); note(t, 'kit', 38, 14 + 34 * u, .05); t += .066; k += 1
    for i in range(int((y - g) / .42)): note(g + .42 * i, 'pizz', 55 + i, 50 + i, .2); note(g + .42 * i + .21, 'pizz', 54 + i, 44 + i, .2)
    [note(y - .02, i, k, v, 1.8) for i, k, v in (('tpt', 72, 84), ('tpt', 76, 84), ('tpt', 79, 86), ('strs', 60, 70), ('strs', 64, 70), ('timp', 36, 84), ('kit', 49, 70), ('glock', 96, 60))]; [note(y + .18 + .11 * i, 'tpt', k, 74, .12) for i, k in enumerate((79, 79, 84))]
    a = at('gerrig', 4) - .2; e = st('house') + .1; b = fit(a, e, 4, 118); rhythm(THEME_C, a, e, b, 0, 'swing', 52); melody(THEME, a, b, 'vibes', 54, 0, .16, t1=e)
    # 6 the house: each lit window adds a note
    from scenes import LIGHTS
    go = at('house', 6) - .1; b = fit(e, go, 4, 108); rhythm('CM7 Am7 FM7 Gs'.split(), e, go, b, 0, 'two', 44, 'pizz', drums=False); sc = (60, 62, 64, 67, 69, 71, 72, 74, 76, 79, 81, 83, 84, 86, 88, 91)
    for (w, n_), k in zip(LIGHTS, sc): note(cue('house', w, n_) - .02, 'vibes', k, 66, 1.4); note(cue('house', w, n_) - .02, 'cel', k + 12, 46, .8)
    [note(go + .55 + .14 * i, 'vibes', k, 66, .6) for i, k in enumerate((72, 76, 79, 84))]
    # 7 the hat
    a = st('hat') + .2; q = at('hat', 1) - .1; m = at('hat', 2) - .1; b = fit(a, q, 4, 100); rhythm(SNEAK_C, a, q, b, 2, 'two', 52, 'pizz'); melody(SNEAK, a, b, 'clar', 58, 2, t1=q)
    note(at('hat', 1, 1) + .3, 'pizz', 62, 40, .2); note(at('hat', 1, 1) + .9, 'pizz', 65, 40, .2); z = at('hat', 3) - .15; b = fit(m, z, 4, 112); rhythm(SNEAK_C, m, z, b, 2, 'two', 52, 'pizz'); melody(SNEAK, m, b, 'bsn', 58, 2, t1=z)
    [note(z + .5, i, k, 62, 1.) for i, k in (('vibes', 62), ('vibes', 65), ('vibes', 69), ('bass', 38))]; z = at('hat', 5) - .1; e = st('raccoon') + .1; b = fit(z, e, 4, 100); rhythm(SNEAK_C, z, e, b, 2, 'two', 50, 'pizz'); melody(SNEAK, z, b, 'clar', 54, 2, t1=e)
    # 8 the raccoon: a tango for bassoon
    one, two = at('raccoon', 2), at('raccoon', 3); w = at('raccoon', 6) - .1; b = fit(e, one - .1, 4, 116); rhythm(SNEAK_C, e, one - .1, b, 5, 'two', 54, 'pizz'); melody(SNEAK, e + 4 * b, b, 'bsn', 62, 5, t1=one - .1)
    [note(one + .15 * i, 'mar', 65 + i, 40 + 2 * i, .12) for i in range(8)]; note(one + 1.55, 'glock', 89, 66, 1.); note(one + 1.7, 'glock', 94, 60, 1.); note(two + .1, 'bass', 41, 70, .3); note(two + .75, 'bass', 35, 78, .9)
    r = at('raccoon', 4) - .1; b = fit(r, w, 4, 122); rhythm(SNEAK_C, r, w, b, 5, 'two', 54, 'pizz'); melody(SNEAK, r, b, 'bsn', 62, 5, t1=w); melody(SNEAK, r + 16 * b, b, 'clar', 52, 17, t1=w); e = st('test') + .1; b = fit(w, e, 3, 96); rhythm(WALTZ_C, w, e, b, 5, 'waltz', 46, 'guit'); melody(WALTZ, w, b, 'clar', 48, 5, t1=e)
    # 9 the test: a quiz clock, and quiet while you think
    for i in range(3):
        q = at('test', 1 + 2 * i, 1); a_ = at('test', 2 + 2 * i); [note(x, 'kit', 76 if j % 2 else 77, 44, .05) for j, x in enumerate(np.arange(q + .15, a_ - .2, .42))]; [note(a_ + .08, x, k, 60, .8) for x, k in ((('vibes', 72), ('vibes', 76), ('vibes', 79)) if i < 2 else (('bsn', 45), ('bsn', 51), ('bass', 33)))]
    [note(e + .3 + .28 * i, 'mar', k, 50, .2) for i, k in enumerate((60, 67, 64, 67, 60, 67, 64, 67, 62, 67, 65, 67, 62, 67, 65))]
    a, e = at('test', 7) + .1, st('crash'); b = fit(a, e, 3, 92); rhythm(WALTZ_C, a, e, b, 0, 'waltz', 46, 'guit'); melody(WALTZ, a, b, 'vibes', 48, 0, t1=e); reb = cue('test', 'rebuilds') - .5
    [note(reb + .09 * i, 'mar', 60 + (0, 2, 4, 7, 9)[i % 5] + 12 * (i // 5), 54, .15) for i in range(12)]; note(cue('test', 'adds') + .85, 'glock', 88, 58, 1.); note(cue('test', 'adds') + .85, 'glock', 89, 50, 1.)
    # 10 the crash
    film = cue('crash', 'film') - .4; sm = cue('crash', 'smashed') - .1; b = fit(e, film, 4, 108); rhythm(SNEAK_C, e, film, b, -3, 'two', 46, 'pizz'); b = fit(film, sm, 4, 150); rhythm(['Am', 'Am', 'F7', 'E7'], film, sm - .1, b, 0, 'swing', 54, 'guit')
    w = at('crash', 3) - .1; e = st('asch') + .1; no = at('crash', 4) - .1; b = fit(w, no, 4, 100); rhythm(SNEAK_C, w, no, b, -3, 'two', 48, 'pizz'); melody(SNEAK, w, b, 'clar', 50, -3, t1=no); [note(no + .1, 'vibes', k, 48, 2.) for k in (57, 60, 63, 66)]; z = at('crash', 5) - .1; b = fit(z, e, 4, 104); rhythm(SNEAK_C, z, e, b, -3, 'two', 50, 'pizz'); melody(SNEAK, z, b, 'bsn', 54, -3, t1=e)
    # 11 everyone says A: the band agrees too, one instrument at a time
    q = at('asch', 3) - .15; b = fit(e, q, 4, 112); rhythm(THEME_C, e, q, b, 2, 'two', 52, 'pizz'); melody(THEME, e, b, 'clar', 54, 2, t1=q)
    for i, x in enumerate(('pizz', 'mar', 'vibes', 'clar', 'bsn')): note(at('asch', 3 + i), x, 57 if x == 'bsn' else 69, 62, .5); note(at('asch', 3 + i), 'bass', 45, 56, .3)
    y = at('asch', 8, 1); [note(x, 'kit', 76 if j % 2 else 77, 42, .05) for j, x in enumerate(np.arange(y + .2, at('asch', 9) - .2, .5))]; a = at('asch', 9) - .05; e = st('prison') - .4; b = fit(a, e, 4, 108); rhythm(THEME_C, a, e, b, 2, 'two', 50, 'pizz'); melody(THEME, a + 4 * b, b, 'bsn', 52, -10, t1=at('asch', 10)); melody(THEME, at('asch', 11), b, 'clar', 50, 2, t1=e); ending(e, 2, 50)
    # 12 the prison: no tune, only a low held sound and single notes
    a, e = st('prison') + .9, st('check') + .1
    for i, (k1, k2) in enumerate(((38, 45), (37, 44), (38, 46), (36, 43), (38, 45), (37, 46), (36, 45), (38, 45))): d = (e - a - 3) / 8; note(a + i * d, 'strs', k1, 54, d * 1.06); note(a + i * d, 'strs', k2, 48, d * 1.06)
    for i in range(12): t = a + 1.5 + i * 5.05; note(t, 'piano', (62, 65, 61, 57, 62, 68, 65, 61, 62, 57, 65, 62)[i], 54, 4.5); note(t + .9, 'piano', (57, 53, 56, 50, 57, 56, 53, 49, 57, 53, 57, 50)[i], 44, 4.)
    # 13 checking
    q = at('check', 4) - .1; b = fit(e, q, 4, 96); rhythm('Am7 Dm7 G7 CM7 FM7 Dm7 E7 Am7'.split(), e, q, b, 0, 'two', 46, 'pizz'); melody('E5.2 D5 C5|A4.3 r|D5.2 C5 B4|G4.3 r|A4 C5 E5 G5|F5.2 D5.2|B4 C5 D5 G#4|A4.3 r', e, b, 'clar', 48, 0, t1=q)
    e = st('reveal') + .1; b = fit(q, e, 4, 116); rhythm(THEME_C, q, e, b, 0, 'swing', 54); melody(THEME, q, b, 'vibes', 54, 0, .16, t1=e); melody(THEME, q + 32 * b, b, 'clar', 54, 0, .16, t1=e)
    # 14 then and now: the same tune, and then not quite the same
    R = S['reveal']; L = lambda i: R.start + R.line(i)[0]; a = L(1) - .15; b = fit(e, a, 4, 100); rhythm(SNEAK_C, e, a, b, 0, 'two', 48, 'pizz')
    sw = [L(1) - .15, L(2) - .1] + [x for i in (3, 4, 5, 6) for x in (L(i) - .15, R.start + R.line(i)[1] + .18)] + [L(7) - .15, R.start + R.cue('has') + .15]
    for i, t in enumerate(sw): [note(t, 'vibes' if i % 2 == 0 else 'mar', k + (0 if i % 2 == 0 else -1), 62, .9) for k in ((72, 76, 79) if i % 2 == 0 else (72, 75, 80))]; note(t, 'bass', 36 if i % 2 == 0 else 42, 66, .7)
    a = L(8) - .2; e = st('door') + .1; b = fit(a, e, 4, 112); rhythm(THEME_C, a, e, b, 0, 'swing', 52); melody(THEME, a, b, 'clar', 52, 0, .16, t1=e)
    # 15 the door, and two narrators: clarinet and bassoon trade places
    ei = at('door', 1) - .1; me = at('door', 2) - .1; b = fit(e, ei, 4, 120); rhythm(SNEAK_C, e, ei, b, 0, 'two', 52, 'pizz'); melody(SNEAK, e, b, 'bsn', 58, 0, t1=ei); [note(ei + .5 + .03 * i * 2, 'mar', 60 + i, 44, .1) for i in range(15)]; note(ei + .1, 'bass', 36, 60, .5)
    [note(me + .2, 'strs', k, 34, 4.4) for k in (48, 55, 59)]; hi = at('door', 3) - .1; e = st('close') + .1; b = fit(hi, e, 4, 116); rhythm(THEME_C, hi, e, b, 0, 'swing', 52); melody(THEME, hi, b, 'clar', 54, 0, .16, t1=at('door', 4)); melody(THEME, hi + 16 * b, b, 'bsn', 54, -12, .16, t1=e)
    # 16 the end
    p = at('close', 2) - .1; b = fit(e, p, 3, 90); rhythm(WALTZ_C, e, p, b, 0, 'waltz', 48, 'guit'); melody(WALTZ, e, b, 'flute', 50, 0, t1=p); q = at('close', 3); note(p + .2, 'pizz', 60, 50, .2); [note(q - .2 + .2 * i, 'bsn', 48 + (i % 2), 46, .15) for i in range(9)]
    a = st('credit') - .1; e = a + 6.6; b = fit(a, e, 4, 126); rhythm(THEME_C[4:], a, e, b, 0, 'swing', 57); melody(THEME.split('|', 4)[4], a, b, 'clar', 59, 0, .16, t1=e); melody(THEME.split('|', 4)[4], a, b, 'vibes', 53, 12, .16, t1=e); ending(e, 0, 58); mu = shots()[-1].end - 2.4; note(mu + .35, 'cel', 78, 56, 1.4); note(mu + .75, 'cel', 77, 50, 1.4)


def play(total):
    """Play all notes with the sound font."""
    import tinysoundfont as tsf
    y = tsf.Synth(samplerate=SR); f = y.sfload(str(HERE / 'build/sf/MuseScore_General.sf3'))
    for c, bank, p, pan in BAND.values(): y.program_select(c, f, bank, p, bank == 128); y.control_change(c, 10, pan)
    ev = [(t, 1, c, k, v) for t, i, k, v, d in EV for c in (BAND[i][0],)] + [(t + max(.04, d), 0, BAND[i][0], k, 0) for t, i, k, v, d in EV]; ev.sort(); out_, n = [], 0
    for t, on, c, k, v in ev + [(total, 0, 0, 0, 0)]:
        m = min(int(t * SR), int(total * SR))
        while m > n: q = min(m - n, 48000); out_.append(np.frombuffer(y.generate(q), 'f4').copy().reshape(-1, 2)); n += q
        (y.noteon if on else lambda *a: y.noteoff(a[0], a[1]))(c, k, v)
    return np.concatenate(out_)


# ---- effects
rng = np.random.default_rng(6); tt = lambda d: np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def thunk(): t = tt(.35); return np.sin(2 * np.pi * (70 * t + 14 * (1 - np.exp(-t * 40)))) * np.exp(-t * 16) + .5 * band(rng.normal(size=len(t)), 300, 2600) * np.exp(-t * 60)
def pop(f=420): t = tt(.12); return np.sin(2 * np.pi * (f * t + f * .9 * t * t * 6)) * np.exp(-t * 38) * np.minimum(1, t * 900)
def flap(): t = tt(.16); return band(rng.normal(size=len(t)), 700, 5200) * np.exp(-((t - .035) / .028) ** 2) * .5
def click(): t = tt(.05); return band(rng.normal(size=len(t)), 1800, 7000) * np.exp(-t * 160)
def squeak(): t = tt(.34); f = 900 + 500 * np.sin(np.pi * t / .34); x = np.sin(2 * np.pi * np.cumsum(f) / SR); return (x + .4 * x ** 3 + .2 * band(rng.normal(size=len(t)), 1500, 5000)) * np.sin(np.pi * t / .34) ** .5 * .5
def smash(): t = tt(1.3); return .9 * band(rng.normal(size=len(t)), 120, 1800) * np.exp(-t * 7) + thunk().max() * np.sin(2 * np.pi * 52 * t) * np.exp(-t * 9) + sum(.16 * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((311, 8), (467, 9), (823, 12), (1190, 15)))     # metal only: there was no broken glass
def clink(): t = tt(.6); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for a, f, d in ((.5, 2130, 14), (.3, 3480, 20), (.2, 5210, 30)))
def car(d): t = tt(d); return band(rng.normal(size=len(t)), 60, 420) * (.3 + .7 * (t / d) ** 2) * (.8 + .2 * np.sin(2 * np.pi * 31 * t))
def hiss(d): t = tt(d); return band(rng.normal(size=len(t)), 1800, 9000) * .12 * np.minimum(1, np.minimum(t * 2, (d - t) * 1.5))
def boing(): t = tt(.5); return np.sin(2 * np.pi * (150 * t + 5 * np.sin(2 * np.pi * 9 * t))) * np.exp(-t * 8)


def effects(total):
    z = zipfile.ZipFile(HERE / 'build/sfx/rpg.zip'); names = {n.split('/')[-1][:-4]: n for n in z.namelist() if n.endswith('.ogg')}; buf = np.zeros((int((total + 2) * SR), 2)); cache = {}
    def rpg(n):
        if n not in cache: x, r = sf.read(io.BytesIO(z.read(names[n]))); x = x.mean(1) if x.ndim > 1 else x; x = resample_poly(x, SR, r); cache[n] = x / np.abs(x).max()
        return cache[n]
    def put(t, x, g=.3, pan=0.):
        x = rpg(x) if isinstance(x, str) else x; i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    S = {s.id: s for s in shots()}; C = lambda i, w, n=0: S[i].start + S[i].cue(w, n); L = lambda i, k, e=0: S[i].start + S[i].line(k)[e]; st = lambda i: S[i].start
    for j, s in enumerate(shots()):                     # pages, and things standing up
        if s.id not in ('words', 'title', 'door', 'reveal', 'credit'): put(s.start + .25, f'bookFlip{j % 3 + 1}', .30)
        if s.id not in ('words', 'reveal', 'credit'): [put(s.start + .85 + .12 * k, flap(), .16, -.4 + .4 * k) for k in range(3)]
    put(.55, 'bookPlace1', .30); [put(L('words', 2 + i) - .2, flap(), .20) for i in range(12)]; [put(L('words', 2 + i) + .12, 'cloth1', .05) for i in range(12)]; put(st('title') + .1, 'bookOpen', .42); [put(st('title') + 1.15 + .14 * i, pop(330 + 60 * i), .16, -.5 + .5 * i) for i in range(3)]
    for t in [st('ruch') + .95 + .3, L('ruch', 0, 1) + .4, *[L('ruch', 1) + 3.7 + .35 * j + .3 for j in range(4)], L('ruch', 2) + .7, L('ruch', 4) + .6]: put(t, 'bookPlace2', .34)
    put(L('ruch', 1) + .6, 'metalPot1', .10); [put(L('ruch', 2) + .1 + .15 * j, pop(380 + 40 * j), .10, .2 + .15 * j) for j in range(5)]; [put(L('ruch', 5) + .6 + .28 * j, 'bookFlip2', .09, .3) for j in range(10)]; put(C('ruch', 'except'), pop(300), .14, -.4)
    [put(C('zimbardo', 'five') + .05 + .16 * i, 'metalClick', .07, -.6 + .2 * i) for i in range(5)]
    x = tt(.5); put(C('zimbardo', 'electric') - .1, np.sign(np.sin(2 * np.pi * 100 * x)) * (rng.random(len(x)) > .4) * np.exp(-x * 5), .05, .1); put(L('zimbardo', 4) + .1, click(), .3); [put(C('zimbardo', w), pop(360), .12, p) for w, p in (('shyness', -.5), ('television', .5), ('fifty', -.5))]; put(L('zimbardo', 5) + .1, click(), .25)
    g0, y = L('gerrig', 2), L('gerrig', 3); [put(g0 + .9 + 1.15 * i, f'creak{i % 3 + 1}', .12, -.2 + .15 * i) for i in range(int((y - g0 - .9) / 1.15))]; put(y + .3, 'bookPlace3', .3, .4)
    from scenes import LIGHTS
    [put(C('house', w, n) - .03, click(), .14) for w, n in LIGHTS]; m = L('hat', 2, 1) - .5; put(m, 'cloth2', .2, -.3); put(m + 1.1, 'cloth3', .2); put(m + 1.95, 'bookPlace3', .2); put(L('hat', 1), pop(350), .12, .4)
    one, two = L('raccoon', 2), L('raccoon', 3); put(one - .1, 'handleCoins2', .16); put(one + 1.45, 'metalClick', .30, .3); put(two, 'handleCoins', .18); [put(t, 'handleCoins' if i % 2 else 'handleCoins2', .16) for i, t in enumerate(np.arange(L('raccoon', 4), C('raccoon', 'dipped') - .2, .62))]; [put(C('raccoon', 'rubbed', 1) + .6 * i, 'handleCoins2' if i % 2 else 'handleCoins', .14) for i in range(7)]; put(C('raccoon', 'took'), boing(), .06, .2)
    [put(L('test', k) - .1, flap(), .2) for k in (1, 3, 5)]; reb = C('test', 'rebuilds') - .4; [put(reb + .09 * i, 'bookPlace3', .06) for i in range(12)]; put(C('test', 'adds') + .8, 'bookPlace2', .3); put(L('test', 9, 1) - .6, thunk(), .34, .3)
    film = C('crash', 'film') - .4; hit = C('crash', 'hit') - .1; sm = C('crash', 'smashed') - .1; put(film - .2, car(1.1), .16); put(film + .9, 'bookPlace1', .22); put(hit - 1.2, car(1.2), .16); put(hit, 'bookPlace1', .25); put(sm - 1.3, car(1.3), .30); put(sm, smash(), .42); put(sm + .02, 'metalPot3', .3); put(C('crash', 'working') + .1, thunk(), .42, -.3); put(C('crash', 'retest') - .1, thunk(), .42, .3)
    put(C('asch', 'B') - .1, pop(520), .2, .4); [put(L('asch', 3 + i) - .05, pop(400), .2, -.6 + .22 * i) for i in range(5)]; put(L('asch', 11, 1) + .1, thunk(), .42, .4); [put(L('asch', 10) + .1 + .05 * i, pop(330 + 12 * i), .05) for i in range(12)]
    aug = L('prison', 1); put(aug + .15, 'doorClose_4', .30, -.2); put(aug + .2, 'metalLatch', .22, -.2); de = L('prison', 6); put(L('prison', 4) - .05, 'metalClick', .22); put(L('prison', 4), hiss(de - L('prison', 4)), .20); put(de - .3, 'metalClick', .22); [put(C('prison', w) - .1, 'cloth4', .08, .3) for w in ('looking', 'ideas', 'powerless')]; put(L('prison', 7, 1) + .1, thunk(), .40)
    n97, n36 = C('check', 'Of'), L('check', 2); [put(L('check', 1) + .4 + .036 * i, flap(), .035, -.7 + 1.4 * (i % 20) / 20) for i in range(33)]; [put(n97 + .55 + .024 * i, click(), .06, rng.uniform(-.7, .7)) for i in range(33)]; [put(n36 + .3 + .02 * i, flap(), .05, rng.uniform(-.7, .7)) for i in range(28)]; put(n36 + .4, thunk(), .3); [put(C('check', w) - .1, pop(340 + 30 * i), .14, -.3 + .6 * (i % 2)) for i, w in enumerate(('Who', 'What', 'Compared', 'anyone'))]
    R = S['reveal']; put(st('reveal') + .85, 'bookClose', .42); sw = [L('reveal', 1) - .15, L('reveal', 2) - .1] + [x for i in (3, 4, 5, 6) for x in (L('reveal', i) - .15, L('reveal', i, 1) + .18)] + [L('reveal', 7) - .15, C('reveal', 'has') + .15] + [L('reveal', 8) + .62 * i for i in range(int((R.end - L('reveal', 8)) / .62) + 1)]
    [put(t, click(), .34) for t in sw]; put(L('reveal', 5, 1) + .28, squeak(), .13, .1); put(C('reveal', 'has') + .3, 'chop', .16)
    put(st('door') + .1, 'bookOpen', .36); bar = C('door', 'barged'); [put(bar - .2 + .3 * i, f'footstep0{i % 6}', .22, -.8 + .13 * i) for i in range(13)]; put(bar + .3, 'creak2', .14, -.3); put(C('door', 'swapped') + 1.0, 'creak1', .10, .5); [put(L('door', 1) + .03 * i, pop(420), .04, -.7 + .1 * i) for i in range(15)]; put(L('door', 2) - .02, click(), .2, .3); put(L('door', 3) - .25, pop(300), .2, -.3)
    put(L('close', 2) + .6, 'bookClose', .46); e = L('close', 3); [put(e - .1 + .34 * i, 'cloth3', .12, .4) for i in range(5)]; put(st('credit') + .5, flap(), .25); put(shots()[-1].end - 2.4, clink(), .10, -.6); put(shots()[-1].end - 2.4, pop(500), .16, -.6)
    return buf[:int(total * SR)]


def main():
    v, r = sf.read(HERE / 'build/voice.wav'); assert r == SR; total = round(shots()[-1].end * 30) / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 75, 'high', fs=SR, output='sos'), v)
    compose(); m = np.pad(play(total), ((0, 2), (0, 0)))[:n]; fx = effects(total); fx = np.pad(fx, ((0, max(0, n - len(fx))), (0, 0)))[:n]
    t = tt(1.5); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 5.2)[:, None]; ir = sosfilt(butter(1, (250, 5200), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)      # the same room for the band and the effects
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; g = np.where(env, 1., 0.); f = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(f(g, .55) * 1.35, 0, 1)       # the band steps back while someone speaks
    m *= .058 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.25 - .78 * duck)[:, None]; x = room(fx, .07) * (1 - .30 * duck)[:, None]; vv = np.stack([v, v], 1)
    y = vv + w + x; fade = np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.5 * SR)))[:, None]; y *= fade
    # bring it to about -16 LUFS and keep the peaks under -1.5 dB
    import subprocess
    sf.write(HERE / 'build/premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    pk = np.abs(y).max(1); q = int(.004 * SR); from scipy.ndimage import maximum_filter1d, uniform_filter1d; lim = .80; gain = uniform_filter1d(np.minimum(1, lim / np.maximum(maximum_filter1d(pk, 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]
    sf.write(HERE / 'build/mix.wav', y, SR, subtype='PCM_24'); sf.write(HERE / 'build/bed.wav', ((w + x) * fade).astype('f4'), SR, subtype='FLOAT'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}')
    for s in shots():                                    # how far the voice stands above the rest
        i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9); print(f'{s.id:10} voice {R(v[i:j][a]):6.1f}  bed under it {R((w + x)[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main()

"""The sound: original music for guitar, bass, whistle and toy piano, the hand tools, and the mix. python score.py writes build/mix.wav.

Everything is synthesized here from plucked delay lines, sines and noise. The tune has eight bars and lacks its last note. At the
end of every step the band stops one note early, and where the note should be, a screw drops on the floor. The note comes when the
screw goes in. One page has no tune and no tools.
"""
import math, pathlib, re, subprocess
from functools import lru_cache
import numpy as np, soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt, sosfiltfilt
import leaflet as M
HERE = pathlib.Path(__file__).parent; SR = 48000; rng = np.random.default_rng(54)
N = {k: i for i, k in enumerate(('C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'))}
def midi(s): m = re.match(r'([A-G][b#]?)(\d)', s); return N[m[1]] + 12 * int(m[2]) + 12
CH = {'': (0, 4, 7), '7': (0, 4, 7, 10), 'm': (0, 3, 7), 'm7': (0, 3, 7, 10)}
def chord(s): m = re.match(r'([A-G][b#]?)(.*)', s); return N[m[1]], CH[m[2]]
def tt(d): return np.arange(int(d * SR)) / SR
def band(x, a, b): return sosfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x)
def hiss(d, a, b): return band(rng.normal(size=int(d * SR)), a, b)
def sine(f, t): return np.sin(2 * np.pi * f * t)
def env(d, a=.3, b=.3): t = tt(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / b, 0, 1)
EV, DR = [], []                                          # notes (time, voice, key, loudness, length); drums (time, which, loudness)
def note(t, ins, k, v, d): EV.append((t, ins, midi(k) if isinstance(k, str) else int(k), v, d))


# ---- the voices
def ends(t, d, a=.004, r=.05): return np.minimum(1, t / a) * np.clip((d + r - t) / r, 0, 1)
def string(f, d, g, lo, hi, pick=.17):
    """A plucked string: a burst of noise that runs round a loop and loses its edge."""
    n = int(d * SR); P = SR / f - .5; k = int(P); fr = P - k; x = np.zeros(n); b = np.random.default_rng(int(f * 10)).uniform(-1, 1, k + 1); b = sosfilt(butter(1, (lo, hi), 'band', fs=SR, output='sos'), b); x[:k + 1] = b; q = int(k * pick) + 1; x[q:] -= .85 * x[:-q].copy()
    a = np.zeros(k + 3); a[0] = 1; a[k:k + 3] -= g * np.convolve((.5, .5), (1 - fr, fr)); y = lfilter([1.], a, x); return y / (np.abs(y).max() + 1e-9)
def v_guitar(f, d): t = tt(d + .35); y = string(f, d + .35, .996, 90, 5200); return .8 * (y + .5 * band(y, 90, 260)) * ends(t, d, .002, .3)
def v_bass(f, d): t = tt(d + .12); return (.8 * string(f, d + .12, .994, 40, 1100, .25) + .5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 3)) * ends(t, d, .004, .1)
def v_toy(f, d): t = tt(1.4); return (.7 * sine(f, t) * np.exp(-t * 4) + .32 * sine(f * 2.76, t) * np.exp(-t * 8) + .13 * sine(f * 5.4, t) * np.exp(-t * 16)) * np.minimum(1, t / .002)
def v_wood(f, d): t = tt(.5); return (.9 * sine(f, t) * np.exp(-t * 13) + .3 * sine(f * 3.93, t) * np.exp(-t * 34)) * np.minimum(1, t / .002)
def v_whistle(f, d): t = tt(d + .1); p = f * t + .0022 * f * np.sin(2 * np.pi * 5.4 * t) * np.clip(t / .22 - .6, 0, 1) / 5.4 - .02 * f * np.exp(-t * 40) / 40; return (.75 * np.sin(2 * np.pi * p) + .05 * np.sin(4 * np.pi * p) + .05 * hiss(d + .1, f * .8, min(f * 1.3, 20000))) * ends(t, d, .03, .08)
def v_pad(f, d): t = tt(d + .9); return sum(a * np.sin(2 * np.pi * f * w * k * t + p) for w, p in ((.9968, .1), (1., .37), (1.0035, .71)) for k, a in ((1, .24), (2, .09), (3, .05), (4, .02))) * ends(t, d, min(.7, d * .35), .85)
#           loudness, pan, echo
VOICE = dict(guitar=(.40, -.28, .22), bass=(.46, 0, 0), toy=(.26, .30, .25), wood=(.30, .38, .15), whistle=(.17, .10, .30), pad=(.24, -.05, 0))
@lru_cache(3000)
def sound(ins, k, d): return globals()['v_' + ins](440 * 2 ** ((k - 69) / 12), d).astype('f4')
def hammer(): t = tt(.25); return 1.0 * np.sin(2 * np.pi * (72 * t + 5 * (1 - np.exp(-t * 60)))) * np.exp(-t * 20) + .35 * hiss(.25, 300, 2600) * np.exp(-t * 70)
def block(): t = tt(.12); return .7 * sine(830, t) * np.exp(-t * 50) + .3 * sine(1290, t) * np.exp(-t * 60)
def sand(): d = .15; t = tt(d); return .55 * hiss(d, 2500, 11000) * np.sin(np.pi * t / d) ** 1.5
def rattle(): t = tt(.07); return .5 * hiss(.07, 5200, 13000) * np.exp(-t * 60) * (.6 + .4 * np.sign(sine(61, t)))

# The number after the dot is the length in beats: D5 is one beat, D5.5 a half. Four beats to a bar. The eighth bar only waits.
TUNE = 'A4.5 D5.5 F#5 E5.5 D5.5 B4|A4.5 D5.5 F#5 E5.2|A4.5 D5.5 F#5 A5.5 F#5.5 E5|D5.5 C#5.5 B4 A4.2|B4.5 D5.5 G5 F#5.5 E5.5 D5|A4.5 D5.5 F#5 E5.5 D5.5 B4|A4.5 B4.5 D5 F#5 E5|E5.2 r.2'.split('|')
CS = 'D A Bm F#m G Bm A7 A7'.split(); LAST = 'A4.5 B4.5 D5 F#5 E5'
SAD = [b.replace('F#5', 'F5').replace('B4', 'Bb4') for b in TUNE]; SAD_C = 'Dm A7 Bb F G Bb A7 A7'.split()
def melody(s, t0, beat, ins, v, tr=0, leg=.9):
    b = 0.
    for tok in s.split():
        m = re.match(r'(r|[A-G][b#]?\d)(?:\.(.+))?$', tok); d = 1. if not m[2] else .5 if m[2] == '5' else float(m[2]); t = t0 + b * beat
        if m[1] != 'r': note(t, ins, midi(m[1]) + tr, v * (1.12 if b % 4 == 0 else 1), d * beat * leg)
        b += d
def comp(c, t, beat, use, v, bar):
    """One bar of the band. use names who plays: pick, strum, bass, wood, pad, kit, half."""
    root, q_ = chord(c); lo = 28 + (root - 4) % 12; lo += 12 * (lo < 33); hi = sorted((lambda k: k + 12 * (k < 57))(48 + (root + x) % 12) for x in q_); g = lambda b, k, x, d=.9, i='guitar': note(t + b * beat, i, k, v * x, d * beat)
    if 'pick' in use: [g(.5 * i, k, .75 if i % 4 == 0 else .55, 1.4) for i, k in enumerate((lo + 12, hi[1], hi[2], hi[0], lo + 19, hi[2], hi[1], hi[0]))]
    if 'strum' in use: [g(b + .012 * j / beat, k, x) for b, x in ((1, .55), (2.5, .35), (3, .5)) for j, k in enumerate(hi)]
    if 'bass' in use: g(0, lo, .95, .9, 'bass'); g(2, lo + 7 if lo < 40 else lo - 5, .8, .9, 'bass'); (g(3.5, lo, .6, .4, 'bass') if bar % 2 else None)
    if 'wood' in use: [g(.5 * i, hi[(i * 2 + bar) % len(hi)] + 12, .5 if i % 2 else .3, .3, 'wood') for i in range(8) if i not in (0, 4)]
    if 'pad' in use: [g(0, k, .6, 3.9, 'pad') for k in [lo + 12] + hi]
    if 'kit' in use: DR.extend((t + b * beat, w, v * x) for b, w, x in ((0, 'hammer', .9), (2, 'hammer', .7), (1, 'block', .45), (3, 'block', .6), (3.5, 'block', .3))); DR.extend((t + .5 * i * beat, 'rattle' if i % 2 else 'sand', v * .4) for i in range(8))
    if 'half' in use: DR.extend((t + b * beat, w, v * x) for b, w, x in ((0, 'hammer', .5), (2, 'block', .4)))
def ride(t0, t1, Q, parts, sad=False):
    """The tune from t0 to t1 in whole bars, while the band changes. parts: (from when, who accompanies, [(who sings, octave, loudness)], loudness)."""
    n = max(1, round((t1 - t0) / (4 * Q))); b = (t1 - t0) / (4 * n)
    for i in range(n):
        t = t0 + 4 * b * i; _, use, lead, v = [p for p in parts if p[0] <= t + 2 * b or p is parts[0]][-1]; comp((SAD_C if sad else CS)[i % 8], t, b, use, v * .62, i); [melody((SAD if sad else TUNE)[i % 8], t, b, ins, v * g, 12 * oc) for ins, oc, g in lead]
def almost(x, Q, lead, v=.9, use=('pick', 'bass')): comp('A7', x - 4 * Q, Q, use, v * .6, 0); [melody(LAST, x - 4 * Q, Q, ins, v * g, 12 * oc) for ins, oc, g in lead]      # and then the screw
def hold(ks, t, d, ins, v): [note(t, ins, k, v, d) for k in ks.split()]
def run(ks, t, dt, ins, v, d=.3): [note(t + dt * i, ins, k, v, d) for i, k in enumerate(ks.split())]
@lru_cache(None)
def marks():
    """When the panels change and when the screws land, taken from the pictures themselves."""
    import scenes, scenes_b
    P, X = {}, {}; now = [None]; pan, spa = scenes.panels, scenes.spare
    def panels(u, *k): P[now[0]] = [now[1] + max(0, a) for a, _ in k]; return pan(u, *k)
    def spare(S, u, t0, *a, **k): X[now[0]] = now[1] + t0 + math.sqrt(2 * 3.2 / 15); return spa(S, u, t0, *a, **k)
    for m in (scenes, scenes_b): m.panels, m.spare = panels, spare
    for s in M.shots():
        if s.id not in ('page', 'credit'): now[:] = [s.id, s.start]; scenes.SCENES[s.id](s, s.dur - .1, s.end - .1)
    for m in (scenes, scenes_b): m.panels, m.spare = pan, spa
    return P, X
def clock(): S = {s.id: s for s in M.shots()}; return S, lambda i, w, n=0: S[i].start + S[i].cue(w, n), lambda i, k, e=0: S[i].start + S[i].line(k)[e], lambda i, k, j: S[i].start + S[i].cap(k, j), lambda i: S[i].start, lambda i: S[i].end


def compose():
    S, C, L, K, st, en = clock(); P, X = marks(); Q = .58; G, B, T, W = (('guitar', 0, .9),), (('guitar', 0, .7), ('toy', 1, .7)), (('toy', 0, 1.),), (('whistle', 1, 1.),)
    def step(i, *parts, lead=B, t0=None): t0 = st(i) + .25 if t0 is None else t0; x = X[i]; ride(t0, x - 4 * Q, Q, [(P[i][j], *q) for j, q in enumerate(parts)]); almost(x, Q, lead)
    ride(.2, L('hook', 1) - .5, .5, [(0, ('wood', 'half'), T, .9)]); hold('D3 A3 D4', L('hook', 1) - .2, 1.6, 'guitar', .6)
    for w, k in (('drawings', 'F#4 A4'), ('spare', 'E4 G4'), ('number', 'C#4 E4')): hold(k, C('hook', w), .9, 'guitar', .7)
    hold('A2 E3 G3 C#4', C('hook', 'one') + .95, 1.6, 'guitar', .8)
    x = X['title']; q = (x - st('title') - .2) / 8; melody(TUNE[0], x - 8 * q, q, 'guitar', 1.); melody(TUNE[0], x - 8 * q, q, 'whistle', .9, 12); comp('D', x - 8 * q, q, ('strum', 'bass', 'kit', 'wood'), .7, 0); almost(x, q, (('guitar', 0, 1.), ('whistle', 1, .9), ('toy', 1, .6)), 1., ('strum', 'bass', 'kit'))
    a = st('book') + .3; f = C('book', 'useful') - .1; ride(a, f - .1, Q, [(0, ('pick', 'bass'), G, .85), (P['book'][1], ('pick', 'bass', 'half'), (), .9), (P['book'][2], ('wood',), T, .8)]); ride(L('book', 3) - .3, en('book') - .1, Q, [(0, ('pick', 'bass', 'wood'), B, .9), (P['book'][4], ('pick', 'bass'), (), .85), (P['book'][5], ('pick', 'bass', 'half'), T, .8)])
    p = P['tools']; ride(st('tools') + .2, C('tools', 'fib') + .3, Q, [(0, ('pick',), W, .8), (p[1], ('pick', 'bass'), (), .85), (p[2], ('wood', 'bass'), (), .85)]); ride(p[3], K('tools', 4, 1) - .1, Q, [(0, ('wood', 'bass'), T, .8), (p[4], ('pick', 'bass', 'half', 'pad'), G, .9)]); hold('D4 A4', K('tools', 4, 1) + .9, 1.2, 'toy', .8)
    step('near', (('pick',), W, .8), (('pick', 'bass', 'half'), (), .85), (('pick', 'bass'), T, .9), (('strum', 'bass', 'kit'), (('whistle', 1, 1.),), .85), (('pick', 'bass', 'wood'), B, .85))
    step('look', (('pick',), T, .8), (('pick', 'bass'), (), .85), (('wood', 'bass'), T, .85))
    p = P['talk']; ride(st('talk') + .25, L('talk', 2) - .3, Q, [(0, ('wood',), G, .85), (p[1], ('pick', 'bass'), (), .85)]); x = X['talk']; ride(L('talk', 3) - .3, x - 4 * Q, Q, [(0, ('pick', 'bass'), B, .85), (p[3], ('wood', 'bass'), (), .85)]); almost(x, Q, B)
    step('scale', (('pick',), W, .8), (('pick', 'bass'), (), .85), (('strum', 'bass', 'half'), T, .8), (('pick', 'bass', 'wood'), G, .85))
    step('love', (('pick', 'pad'), W, .85), (('wood', 'bass'), T, .85), (('pick', 'bass', 'pad'), G, .85), (('strum', 'bass', 'kit'), (('whistle', 1, 1.), ('guitar', 0, .7)), .85))
    r = C('wobble', 'rolling') - .3; p = P['wobble']; ride(st('wobble') + .25, r, Q, [(0, ('wood', 'bass'), T, .85), (p[1], ('strum', 'bass', 'kit'), (), .85)]); x = X['wobble']; ride(p[2], x - 4 * Q, Q, [(0, ('pick', 'bass'), W, .8), (p[3], ('wood', 'bass'), (), .85), (p[4], ('pick',), T, .8)]); almost(x, Q, B)
    # the page without jokes: a few low notes and no tune
    a, h = st('page') + .6, L('page', 3) - .2; hold('D2 A2 D3', a, h - a, 'pad', .42); [note(t, 'guitar', k, .42, 3.) for t, k in ((a + .4, 'A3'), (L('page', 1), 'F4'), (K('page', 1, 1), 'E4'), (L('page', 2), 'D4'))]; hold('G2 D3 A3', h, 3.0, 'pad', .42); hold('D2 A2 F#3', h + 3.0, en('page') - h - 3.3, 'pad', .45); note(h + 1.7, 'guitar', 'F#4', .45, 3.)
    ride(st('apart') + .3, L('apart', 2) - .1, .72, [(0, ('pick',), (('guitar', 0, .7),), .75)], True); ride(L('apart', 2), en('apart') - .1, .72, [(0, ('pick', 'bass'), W, .8)])
    step('upkeep', (('pick',), (), .7), (('pick', 'bass'), G, .85), (('strum', 'bass', 'kit', 'wood'), (('whistle', 1, 1.), ('guitar', 0, .7)), .9), (('strum', 'bass', 'half'), B, .9))
    # the last one: the tune comes round once more, slower, and waits
    p = P['screw']; ride(p[1], p[2], .62, [(0, ('wood',), T, .75)]); ride(p[2] + .1, L('screw', 2) - .3, .62, [(0, ('pick',), W, .8)]); almost(L('screw', 3) - .15, .66, (('guitar', 0, .9), ('whistle', 1, .8)), .85, ('pick',))
    d = L('screw', 3, 1) + 1.72; compose.home = d; hold('D3 A3 D4 F#4 A4', d, 3., 'guitar', .95); hold('D2', d, 2.6, 'bass', .9); hold('D5', d, 2.6, 'whistle', 1.); hold('D5 D6', d, 1., 'toy', .9)
    a = st('credit') + .25; q = .5
    for i, b in enumerate((0, 1, 4, 6)): t = a + 4 * q * i; comp(CS[b], t, q, ('strum', 'bass', 'kit', 'wood', 'pick'), .62, i); [melody(TUNE[b], t, q, ins, g, 12 * oc) for ins, oc, g in (('guitar', 0, .9), ('whistle', 1, 1.), ('toy', 1, .5))]
    d = a + 16 * q; hold('D3 A3 D4 F#4 A4', d, 2.6, 'guitar', 1.); hold('D2', d, 2.4, 'bass', 1.); hold('D5 D6', d, 1., 'toy', 1.); hold('D5', d, 1.8, 'whistle', 1.); DR.append((d, 'hammer', 1.))


def play(total):
    n = int((total + 3) * SR); dry, wet = np.zeros((n, 2), 'f4'), np.zeros((n, 2), 'f4')
    for t, ins, k, v, d in EV:
        x = sound(ins, k, round(d, 2)); g, pan, e = VOICE[ins]; i = int((t + rng.normal() * .004) * SR); m = min(len(x), n - i); a = (pan + 1) * math.pi / 4
        if m > 0 and i >= 0: y = (g * v * x[:m, None]) * np.array([math.cos(a), math.sin(a)], 'f4'); dry[i:i + m] += y; wet[i:i + m] += e * y
    D = dict(hammer=(hammer(), .42, 0), block=(block(), .22, -.3), sand=(sand(), .16, .35), rattle=(rattle(), .20, .35))
    for t, w, v in DR: x, g, pan = D[w]; i = int(t * SR); a = (pan + 1) * math.pi / 4; dry[i:i + len(x)] += (g * v * x[:, None] * np.array([math.cos(a), math.sin(a)])).astype('f4')
    e, h = np.zeros_like(wet), int(.33 * SR); q = wet
    for _ in range(4): q = np.concatenate([np.zeros((h, 2), 'f4'), q[:-h, ::-1] * .42]); e += q
    return dry + e

# ---- effects, all made here
def paper(d=.45): t = tt(d); return (hiss(d, 900, 7500) * (.7 + .3 * hiss(d, 20, 90) * 2)) * np.sin(np.pi * t / d) ** 2
def tink(f=2900): t = tt(.6); return sum(a * sine(f * m, t) * np.exp(-t * q) for a, m, q in ((.55, 1, 11), (.35, 1.51, 15), (.2, 2.63, 22), (.12, 4.1, 34))) + .25 * hiss(.6, 3000, 12000) * np.exp(-t * 160)
def drop(): x = np.zeros(int(1.6 * SR)); [x.__setitem__(slice(int(d * SR), int(d * SR) + int(.6 * SR)), x[int(d * SR):int(d * SR) + int(.6 * SR)] + g * tink(f)) for d, g, f in ((0, 1, 2900), (.55, .45, 3150), (.78, .22, 3300), (.89, .12, 3420))]; r = tt(.5); i = int(.95 * SR); x[i:i + len(r)] += .12 * hiss(.5, 2500, 8000) * (sine(17, r) > 0) * np.exp(-r * 5); return x
def knock(f=190): t = tt(.2); return .9 * sine(f, t) * np.exp(-t * 34) + .5 * sine(f * 2.7, t) * np.exp(-t * 55) + .5 * hiss(.2, 500, 3500) * np.exp(-t * 110)
def thump(): t = tt(.7); return 1.3 * np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 40)))) * np.exp(-t * 8) + .6 * hiss(.7, 150, 1800) * np.exp(-t * 28)
def plop(f=520): t = tt(.16); return np.sin(2 * np.pi * (f * t + f * 2.2 * t * t)) * np.exp(-t * 26) * np.minimum(1, t * 400)
def tick(f=1900): t = tt(.05); return .7 * hiss(.05, 1500, 7000) * np.exp(-t * 130) + .4 * sine(f, t) * np.exp(-t * 120)
def ding(f=1900): t = tt(1.); return (sine(f, t) + .4 * sine(f * 2.76, t) * np.exp(-t * 6)) * np.exp(-t * 5)
def spring(d=.5): t = tt(d); return np.sin(2 * np.pi * (190 * t + 6 * np.sin(2 * np.pi * 19 * t) * np.exp(-t * 6))) * np.exp(-t * 7) + .3 * tick().max() * np.pad(tick(), (0, int(d * SR) - len(tick())))
def creak(d=.35, f=310): t = tt(d); p = np.cumsum(f * (1 + .25 * np.sin(np.pi * t / d)) + 26 * np.sin(2 * np.pi * 31 * t)) / SR; return band(np.sign(np.sin(2 * np.pi * p)) * (.5 + .5 * np.sign(sine(47, t))), 260, 2600) * np.sin(np.pi * t / d) ** 1.4
def scratch(d=.3): t = tt(d); return hiss(d, 1800, 6500) * np.sin(np.pi * t / d) * (.65 + .35 * sine(24, t))
def ratchet(d=1.): x = np.zeros(int((d + .1) * SR)); [x.__setitem__(slice(i, i + len(q)), x[i:i + len(q)] + q * (.6 + .4 * k * .055 / d)) for k in range(int(d / .055)) for i in (int(k * .055 * SR),) for q in (tick(1200 + 14 * k),)]; return x + .25 * np.pad(creak(d, 520), (0, len(x) - int(d * SR)))
def whoop(d=.7, a=420, b=1250): t = tt(d); f = a + (b - a) * np.sin(np.pi * t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR + .3 * sine(6, t)) * np.sin(np.pi * t / d) ** .6
def steps(d, r=3.2): x = np.zeros(int((d + .2) * SR)); [x.__setitem__(slice(i, i + len(q)), x[i:i + len(q)] + q) for j in range(int(d * r)) for i in (int(j / r * SR),) for q in (.8 * knock(120 + 20 * (j % 2)),)]; return x
def zap(d=.3): t = tt(d); return hiss(d, 900, 9000) * np.exp(-t * 14) * (.5 + .5 * np.sign(sine(70, t))) + .4 * np.sign(sine(95, t)) * np.exp(-t * 14)
def air(d, a=250, b=2200): t = tt(d); return hiss(d, a, b) * np.sin(np.pi * t / d) ** 2
def beep(f=880, d=.09): t = tt(d); return np.sin(2 * np.pi * f * t + .8 * sine(2 * f, t)) * ends(t, d - .02, .004, .02)
def water(d): t = tt(d); return hiss(d, 900, 5200) * env(d, .2, .3) * (.6 + .4 * np.abs(hiss(d, 6, 30)) * 4).clip(0, 1.4)
def coin(d=2.): t = tt(d); return (sine(3350, t) + .5 * sine(5120, t)) * (.5 + .5 * np.sin(2 * np.pi * 22 * t)) * np.exp(-t * 1.6)
def cloth(d=.25): return hiss(d, 400, 2600) * np.sin(np.pi * tt(d) / d) ** 2


def effects(total):
    buf = np.zeros((int((total + 4) * SR), 2)); S, C, L, K, st, en = clock(); P, X = marks()
    def put(t, x, g=.3, pan=0.):
        i = int(t * SR); a = (pan + 1) * math.pi / 4; n = min(len(x), len(buf) - i)
        if i >= 0 and n > 0: buf[i:i + n] += g * x[:n, None] * [math.cos(a), math.sin(a)]
    def many(ts, f, g, p=.6): [put(t, f(i), g, p * (2 * rng.random() - 1)) for i, t in enumerate(ts)]
    for i, p in P.items(): [put(t, paper(), .16, .3) for t in p[1:]]
    for s in M.shots()[1:]: put(s.start, paper(.6), .20 if s.id not in ('page', 'apart') else .08)
    for t in X.values(): put(t, drop(), .30, .25)
    pops = lambda ts, f=520, g=.22: [put(t, plop(f + 70 * i), g, .4 * math.sin(i * 2)) for i, t in enumerate(ts)]; cross = lambda t: (put(t, scratch(.16), .30), put(t + .19, scratch(.16), .30)); tock = lambda t, d, r=1., g=.12: many(np.arange(t, t + d, 1 / r), lambda i: tick(1500 + 500 * (i % 2)), g, .2)
    c = C('hook', 'manual') + .15; put(c, spring(), .28, -.4); put(c, ding(2100), .10, -.4); many([.75 + 2.1 * i / 20 for i in range(20)], lambda i: paper(.12), .18); one = C('hook', 'one') - .1; [cross(C('hook', w) + .30) for w in ('drawings', 'spare', 'number')]; pops([C('hook', w) - .1 for w in ('drawings', 'spare', 'number')]); put(L('hook', 1) + 1.4, creak(.8, 220), .16); put(one + .707, thump(), .75, .3); put(one + .95, tink(1500), .05, -.4)
    a = st('title'); [put(a + .45 + .22 * i + .42, knock(150 + 22 * i), .55, .3) for i in range(8)]; [put(a + .3 + .3 * i, thump(), .22) for i in range(3)]
    n9 = C('book', 'ninth') - 1.4; [put(t, knock(240 - 12 * i), .35, -.6 + .15 * i) for i, t in enumerate([L('book', 1) + .2, C('book', 'joined') - .5, C('book', 'joined') - .15] + [n9 + .2 * i for i in range(6)])]; f = C('book', 'useful') - .1; put(f + .42, thump(), .55); a = L('book', 3); many([a + .3 + .085 * i for i in range(14)], lambda i: paper(.12), .20); m = C('book', 'marry'); b = L('book', 4) - .3; many(np.arange(b, m, .25), lambda i: tick(1200), .22, .5); cross(m + .15)
    a, b, c, d = C('book', 'asked'), C('book', 'timed'), C('book', 'filmed'), C('book', 'asked', 1); pops([a - .1, b - .1, c - .1, d - .1]); [put(a + .4 + .4 * i, scratch(.12), .25, -.5) for i in range(4)]; tock(b, d - b, 4); many(np.arange(c, d, .06), lambda i: tick(900), .07, .3); many([d + .28 * i for i in range(5)], lambda i: paper(.14), .22, .5)
    a = st('tools'); put(a + .6, scratch(2.), .08); put(C('tools', 'measure'), whoop(.5, 500, 700), .05); pops([C('tools', w) - .1 for w in ('questionnaires', 'diaries', 'cameras')]); put(K('tools', 1, 1) + .5, creak(.6, 180), .22); put(K('tools', 1, 1) + .9, spring(.5), .10); put(L('tools', 2) + 1.35, plop(330), .28, .2); tock(K('tools', 2, 1) + 1.4, .9, 2.2, .14); t = C('tools', 'toss') - .1; put(t, ding(2600), .10); put(t, coin(2.), .05); put(t + 2.1, tink(2100), .16); cross(C('tools', 'married') + .1); put(K('tools', 3, 1) + .1, air(4., 200, 1500), .16); put(K('tools', 4, 1), air(1.4, 300, 2500), .20); put(K('tools', 4, 1) + 1., plop(700), .30)
    d = C('near', 'destiny') - .3; many([d + .1 * i for i in range(8)], lambda i: ding(1400 + 180 * i), .035); k = K('near', 1, 1); pops([k + .5 + .05 * i for i in range(10)], 600, .07); [put(k + .8 + .24 * i, scratch(.25), .16, .5 * math.sin(i)) for i in range(10)]; cross(C('near', 'charm') + .15); c = K('near', 2, 1); [put(c + .1 + .5 * i, whoop(.45, 180, 420 - 90 * i), .10) for i in range(3)]; [put(c + .55 + .5 * i, knock(150 + 40 * i), .45) for i in range(3)]
    t = L('near', 3) - .3; put(t + .5, creak(.5, 260), .14, .1); put(t + 1., steps(1., 3.), .25); pops([t + 2.6], 700); f = C('near', 'films'); many(np.arange(P['near'][3], P['near'][4], .055), lambda i: tick(1000), .10, .1); put(f + .2, water(1.3), .08); pops([K('near', 4, 2) + .25 * i for i in range(3)], 420)
    a = st('look'); put(a + .9, air(.8), .14); k = C('look', 'kindly') - .35; [put(k + .07 * i, ding(1500 + 260 * i), .05) for i in range(5)]; c1, c2 = C('look', 'described') + .1, K('look', 1, 1) + .7; [(put(c, whoop(.5, 180, z), .10, q), put(c + .6, knock(160), .45, q)) for c, z, q in ((c1, 460, -.3), (c2, 330, .3))]; put(L('look', 2) + .1, scratch(.3), .3); pops([C('look', 'seems') - .1], 640); a, me, yo = P['look'][2], K('look', 3, 1), K('look', 3, 2); tock(a + .4, en('look') - a - 1.6, 2.); put(me - .2, steps(.7, 6), .30, .4); put(yo - .1, steps(.7, 6), .30, .4); [put(me + .7 + .16 * i, beep(420, .11), .035, .5) for i in range(2)]; put(C('look', 'character') - .15, thump(), .55, .3)
    a = st('talk'); put(a + 1.55, knock(320), .5); many([a + 1.75 + .13 * i for i in range(6)], lambda i: knock(330), .30, .1); tock(L('talk', 2, 1) + .1, 1.0, 2.2, .16); put(L('talk', 2) + 1.45, plop(420), .28, .3); n0, no = L('talk', 3), K('talk', 3, 1); put(n0 + .6, whoop(1.5, 200, 560), .09, -.3); put(no + .1, whoop(.7, 520, 200), .11); put(no + .8, knock(140), .5); a, b = L('talk', 4), K('talk', 4, 1); pops([a + .3 + .3 * i for i in range(3)], 520, .16); put(b + .3, ding(2100), .06, .3)
    a = st('scale'); put(a + 1.5, knock(180), .45); g, i_, o = K('scale', 1, 0) + 1.9, K('scale', 1, 1) + .3, K('scale', 1, 2) + .3; [(put(t + .1, knock(z), .45, q), put(t + .3, creak(.6, 240), .12, q)) for t, z, q in ((g, 210, -.5), (i_, 130, -.5), (o, 160, .5))]; [put(K('scale', 2, i) + .4, creak(.9, 200), .15) for i in (0, 1)]; t = K('scale', 3, 1); many(np.arange(t, P['scale'][3], 1.35), lambda i: knock(420), .25, .5); [put(L('scale', 4) + .8 + .35 * i, scratch(.13), .16, -.5) for i in range(3)]; put(L('scale', 5) - .1, water(3.0), .07, -.2)
    a = st('love'); [put(a + .5 + x, thump(), .16) for x in np.arange(0, 2.6, .98)]; [put(C('love', w) + .2, knock(z), .5) for w, z in (('closeness', 220), ('desire', 180), ('decision', 150))]; put(C('love', 'decision') + 1.05, thump(), .35); o = C('love', 'out'); [put(o + .15 * i, scratch(.2), .12) for i in range(2)]; put(o + .7, thump(), .3); pops([K('love', 1, i) - .15 for i in (1, 2, 3)], 440); many([L('love', 2) + .4 + .14 * i for i in range(26)], lambda i: plop(420 + 12 * i), .05); t = K('love', 2, 1); pops([t + .10 * i for i in range(6)], 420, .16)
    a = st('wobble'); [put(a + .3 + .483 * i, creak(.28, 280 + 50 * (i % 2)), .13, .2 * (-1) ** i) for i in range(6)]; [put(a + .5 + .483 * i, knock(130), .30) for i in range(6)]; put(L('wobble', 1), zap(.25), .16, -.4); put(C('wobble', 'matters'), zap(.25), .16, .4); r = C('wobble', 'rolling'); put(r, creak(.5, 150), .12); put(r + .1, whoop(.95, 330, 900), .13); [put(r + .75 + .16 * i, spring(.3), .07) for i in range(9)]; [put(r + 1.75 + .16 * i + .1 * rng.random(), tink(2300 + 170 * i), .12, .8 * math.sin(i * 2)) for i in range(9)]
    c = C('wobble', 'five') - .1; pops([c + .22 * i for i in range(5)], 520); put(C('wobble', 'unfriendly') - .1, zap(), .22, .4); f = K('wobble', 3, 1); [put(f + .25 * i + .4, paper(.2), .22, .2) for i in range(12)]; many([f + .12 * i for i in range(30)], lambda i: beep(int(rng.choice((660, 880, 990, 1320))), .06), .025, .3); h, b = K('wobble', 4, 0), K('wobble', 4, 1); put(h + .6, ding(1500), .10, .3); [put(b + .5 + .5 * i, beep(300 - 30 * i, .2), .05, .3) for i in range(3)]
    a = st('apart'); [put(a + .5 + .28 * i, knock(190 - 10 * i), .20, .2) for i in range(8)]; put(a + 1.7, steps(1.6, 1.6), .14, .6); g = K('apart', 1, 0); put(g + 1., scratch(1.6), .07)
    a = st('upkeep'); t = C('upkeep', 'nothing') - .2; [put(t + .3 + .5 * i, creak(.3, 260 + 40 * (i % 2)), .11) for i in range(5)]; put(L('upkeep', 1) + .1, tink(1700), .06); g, l = K('upkeep', 2, 1) - .3, K('upkeep', 2, 2); put(C('upkeep', 'tied') - .1, creak(.25, 500), .14); put(g, steps(l - g, 6), .30); put(g + (l - g) * .5, whoop(.7, 300, 800), .08); put(l + .1, thump(), .3, .4); pops([l + .5], 700); t = L('upkeep', 3); put(t, steps(.9, 6), .30, -.4); put(C('upkeep', 'put') + .35, knock(260), .40, .3); pops([C('upkeep', 'ask') - .1], 560)
    a = st('screw'); put(a + math.sqrt(.4), tink(1150), .40); put(a + math.sqrt(.4), thump(), .5); pops([L('screw', 0) + 1.2], 520); d = K('screw', 1, 1); put(d - .05, air(.8, 200, 1400), .30, -.3); put(d + .55, knock(150), .4, -.3); put(d + .6, tink(2700), .10, -.2); y = C('screw', 'years') - .4; many([y + .09 * i for i in range(26)], lambda i: tick(1700), .13, .2); w, z = P['screw'][2], L('screw', 3, 1)
    [put(w + .7 + .604 * i, creak(.30, 270 + 60 * (i % 2)), .05 + .07 * min(1, i / 6), .2 * (-1) ** i) for i in range(int((z + .1 - w - .7) / .604))]; put(z + .15, cloth(), .3, .2); put(z + .25, ding(1250), .05, .2); put(z + .7, ratchet(1.0), .42, .3); put(z + 1.72, knock(210), .35, .3)
    b = st('credit'); put(b + .1, paper(1.4), .22); put(b + 1.9 + .2, thump(), .3, .5); return buf[:int(total * SR)]


def main():
    v, r = sf.read(HERE / 'build/voice.wav'); assert r == SR; total = round(M.timeline()['duration'] * 30) / 30; n = round(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]; v = sosfiltfilt(butter(2, 65, 'high', fs=SR, output='sos'), v)
    compose(); m = play(total)[:n]; fx = effects(total)[:n]; fx = np.pad(fx, ((0, n - len(fx)), (0, 0)))
    t = tt(1.4); ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 6.5)[:, None]; ir = sosfilt(butter(1, (250, 6000), 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); room = lambda x, g: x + g * np.stack([fftconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1)
    act = np.abs(v) > .012; k = int(.05 * SR); env = np.convolve(act.astype('f4'), np.ones(k) / k, 'same') > .02; f = lambda x, s: sosfiltfilt(butter(1, 1 / s, 'low', fs=SR, output='sos'), x); duck = np.clip(f(np.where(env, 1., 0.), .55) * 1.35, 0, 1)      # the band steps back while someone speaks
    lv = np.sqrt(np.maximum(f((m ** 2).mean(1), 1.6), 0)) + 1e-5; m *= np.clip((np.median(lv[lv > .001]) / lv) ** .5, .4, 3.)[:, None]      # one guitar and the full band end up nearer each other
    m *= .052 / np.sqrt((m[np.abs(m).max(1) > .002] ** 2).mean()); w = room(m, .16) * (1.25 - .85 * duck)[:, None]; x = room(fx, .07) * (.62 - .22 * duck)[:, None]
    q = M.shots(); q = next(s for s in q if s.id == 'page'); g = f(np.where((tt(n / SR)[:n] > q.start) & (tt(n / SR)[:n] < q.end), .55, 1.), .5); w *= g[:, None]                   # the page without jokes is quieter
    y = v[:, None] + w + x; fade = np.minimum(1, np.minimum(np.arange(n) / (.05 * SR), (n - np.arange(n)) / (.05 * SR)))[:, None]; y *= fade
    sf.write(HERE / 'build/premix.wav', y.astype('f4'), SR, subtype='FLOAT'); e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y *= 10 ** ((-16 - I) / 20)
    q = int(.004 * SR); gain = uniform_filter1d(np.minimum(1, .80 / np.maximum(maximum_filter1d(np.abs(y).max(1), 2 * q + 1), 1e-6)), 2 * q + 1); y *= gain[:, None]
    sf.write(HERE / 'build/mix.wav', y, SR, subtype='PCM_24'); print(f'{len(EV)} notes, {I:.1f} LUFS before gain, peak {np.abs(y).max():.2f}, least gain {gain.min():.2f}'); R = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-6) if len(z) else -99
    for s in M.shots(): i, j = int(s.start * SR), int(s.end * SR); a = act[i:j]; print(f'{s.id:10} voice {R(v[i:j][a]):6.1f}  music under it {R(w[i:j][a]):6.1f}  effects under it {R(x[i:j][a]):6.1f}  bed alone {R((w + x)[i:j][~a]):6.1f}')


if __name__ == '__main__': main()

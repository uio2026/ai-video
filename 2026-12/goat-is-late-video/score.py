"""The music, the gongs, the paper and the mix. python score.py -> build/mix.wav
The Goat eats the band as well: every picture it swallows takes one instrument with it, and in the light they come back."""
import subprocess as sp, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from timing import *
from pathlib import Path
B = Path(__file__).resolve().parent / 'build'; SR = 48000; N = int(END * SR); R = np.random.default_rng(6)
NAMES = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def midi(n): return n if isinstance(n, int) else NAMES[n[:-1]] + 12 * int(n[-1]) + 12
def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, 23000)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def st(x, pan=0.): a = (np.clip(pan, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)]) * 1.25 if x.ndim == 1 else x
class Bus:
    def __init__(s): s.x = np.zeros((2, N), 'f4')
    def put(s, x, t, g=1., pan=0.):
        x = st(np.asarray(x, 'f8') * g, pan); i = int(t * SR); m = min(x.shape[1], N - i)
        if m > 0 and i >= 0: s.x[:, i:i + m] += x[:, :m].astype('f4')

# ---------- the band ----------
GM = dict(flute=73, pipa=106, koto=107, strings=48, pizz=45, bass=32, suona=111, yangqin=15, tuba=58, bassoon=70, choir=52, glock=9, harp=46, trombone=57, fiddle=110)
TUNE = [[('A4', .5), ('B4', .5), ('D5', 1), ('E5', .5), ('D5', .5), ('B4', 1)], [('A4', .5), ('B4', .5), ('D5', .5), ('E5', .5), ('F#5', 2)], [('A5', .5), ('F#5', .5), ('E5', 1), ('F#5', .5), ('E5', .5), ('D5', 1)], [('B4', .5), ('D5', .5), ('E5', .5), ('D5', .5), ('A4', 2)],
        [('A4', .5), ('B4', .5), ('D5', 1), ('E5', .5), ('F#5', .5), ('A5', 1)], [('B5', .75), ('A5', .25), ('F#5', 1), ('A5', 2)], [('B5', .5), ('A5', .5), ('F#5', .5), ('E5', .5), ('D5', .5), ('E5', .5), ('F#5', .5), ('E5', .5)], [('D5', 3), (None, 1)]]
ROOT = ['D', 'D', 'G', 'A', 'D', 'G', 'A', 'D']; CHORD = dict(D=('D3', 'A3', 'D4', 'F#4'), G=('G2', 'B3', 'D4', 'G4'), A=('A2', 'A3', 'C#4', 'E4'))
E = {k: [] for k in GM}      # instrument -> notes (time, key, velocity, length)
def note(i, t, k, v=80, d=.4): E[i].append((t, midi(k), int(np.clip(v, 1, 127)), d))
def tune(i, bars, t, v=84, beat=BEAT, up=0, stop=1e9, legato=.96, grace=False):
    for b in bars:
        for k, d in TUNE[b]:
            if k and t < stop:
                note(i, t, midi(k) + up, v + R.integers(-5, 6), min(d * beat * legato, stop - t)); grace and d >= 1 and note(i, t - .05, midi(k) + up + 2, v - 22, .05)
            t += d * beat
def accompany(bars, t, bass=70, chords=0, pluck=0, stop=1e9, busy=False):
    for b in bars:
        r = ROOT[b]; c = CHORD[r]
        if bass: [note('bass', t + q * BEAT, midi(c[0]) - (12 if r == 'D' and q == 2 else 0) + (7 if q in (1, 3) and busy else 0), bass, .42) for q in ((0, 1, 2, 3) if busy else (0, 2)) if t + q * BEAT < stop]
        if chords: [note('strings', t, k, chords, min(4 * BEAT, stop - t)) for k in c[1:] if t < stop]
        if pluck: [note('pipa', t + q * BEAT / 2, c[1 + (q * 2 + q // 3) % 3], pluck - 10 * (q % 2), .3) for q in range(8) if t + q * BEAT / 2 < stop]
        t += 4 * BEAT
def write():
    S = ['D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6']
    for k, n in enumerate(RING[:7]): t = ROLL[n]; note('pipa', t, S[k], 104, .5); note('yangqin', t, midi(S[k]) - 12, 84, .7); note('pizz', t, 'D3' if k % 2 == 0 else 'A2', 84, .4); note('pizz', t + .5, 'A3', 52, .3)
    [note('yangqin', TITLE + a, k, 84, .8) for a, k in ((0, 'D4'), (.25, 'F#4'), (.5, 'A4'), (.75, 'D5'), (1., 'E5'), (1.125, 'F#5'), (1.25, 'A5'), (1.375, 'B5'))]; tune('flute', (0, 1, 2, 3), 16.5, 84, grace=True, stop=24.3); accompany((0, 1, 2, 3), 16.5, 66, 0, 62, 24.3)
    [note('strings', 24.5, k, 60, 1.45) for k in ('A3', 'A#3', 'E4')]
    [note('pizz', 28.25 + .25 * i, k, 66 + 4 * i, .2) for i, k in enumerate(('D3', 'F#3', 'E3', 'G3', 'F#3', 'A3'))]; note('bassoon', 31.7, 'D3', 70, .2); note('bassoon', 31.95, 'C#3', 70, .5)
    # everybody tries: a comic march
    for a, b_ in ((34.5, 36.0), (37.5, 41.0), (43.5, 46.0)):
        t = a
        while t < b_: note('pizz', t, 'D2', 84, .3); note('pizz', t + .25, 'A3', 58, .2); note('pizz', t + .5, 'A2', 80, .3); note('pizz', t + .75, 'D4', 56, .2); t += 1.
    [note('tuba', 34.5 + a, k, 92, d) for a, k, d in ((0, 'D2', .4), (.5, 'A2', .2), (.75, 'A2', .2), (1., 'F#2', .4))]; [note('tuba', 36. + a, k, 84, .4) for a, k in ((0, 'C#2'), (.45, 'C2'))]
    run = [('D3', 37.5), ('E3', 37.75), ('F#3', 38), ('A3', 38.25), ('B3', 38.5), ('D4', 38.75), ('E4', 39), ('F#4', 39.25), ('A4', 39.5), ('B4', 39.75), ('D5', 40), ('E5', 40.25), ('F#5', 40.5), ('A5', 40.75)]; [note('trombone', t, midi(k) - 12, 74 + 2 * i, .26) for i, (k, t) in enumerate(run)]; [note('strings', t, k, 58 + 3 * i, .26) for i, (k, t) in enumerate(run)]; [note('trombone', 41.35 + .3 * i, k, 80, .28) for i, k in enumerate(('A3', 'G#3', 'G3', 'F#3'))]
    for i in range(6): note('bassoon', 44.6 + .09 * i, 'A3' if i % 2 == 0 else 'G3', 88, .09)
    for i in range(9): note('bassoon', 45.2 + .085 * i, 'A3' if i % 2 == 0 else 'G3', 92, .085)
    [note('harp', 45.4 + .07 * i, k, 60 + 3 * i, .8) for i, k in enumerate(('D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'))]; [note('bassoon', 48.0 + .3 * i, k, 74, .28) for i, k in enumerate(('F#3', 'F3', 'E3'))]
    # the search: the whole band except the suona, whose tail feathers are gone
    tune('flute', (0, 1), 50., 100, grace=True); tune('flute', (2,), 54., 100, stop=55.5); tune('pipa', (0, 1), 50., 88, up=-12); tune('pipa', (2,), 54., 88, up=-12, stop=55.5); accompany((0, 1), 50., 92, 52, 0, busy=True); accompany((2,), 54., 92, 52, 0, 55.5, True); tune('flute', (4, 5), 58., 100, grace=True); tune('pipa', (4, 5), 58., 90, up=-12); accompany((4, 5), 58., 92, 54, 0, busy=True); note('flute', 62., 'D5', 80, .9); note('bass', 62., 'D2', 80, .8)
    # the meal
    x1, x2, x3, x4 = (EATEN[k] for k in ('butterfly', 'fish', 'firework', 'fu')); tune('flute', (0, 1), 64., 74, stop=x1); accompany((0, 1), 64., 58, 40, 54, x1); accompany((2, 3), 68., 58, 40, 0, x2); tune('pipa', (2, 3), 68., 86, stop=x2); tune('strings', (4, 5), 72., 66, stop=x3, up=-12); accompany((4, 5), 72., 58, 0, 0, x3); [note('strings', 78., k, 46, 3.1) for k in ('A3', 'D4')]; [note('strings', 82.45 + .055 * i, 62 + i, 52 + i, .09) for i in range(18)]
    # the light: one after another they come home
    [note('choir', 114.02, k, 92, 2.3) for k in ('D3', 'A3', 'D4', 'F#4', 'A4')]; [note('strings', 114.02, k, 104, 2.) for k in ('D2', 'A2', 'D3', 'A3', 'D4', 'F#4', 'A4', 'D5')]; [note('harp', 114.4 + .055 * i, 50 + [0, 2, 4, 7, 9][i % 5] + 12 * (i // 5), 86 - i, 1.4) for i in range(26)]; [note('choir', 116.5, k, 44, 5.) for k in ('D4', 'A4')]
    tune('flute', (0,), 118.5, 92, beat=.875, grace=True); tune('flute', (1,), 122., 96, beat=1., grace=True); [note('pipa', 119. + .25 * i, ('D4', 'A4', 'F#4', 'A4', 'D5', 'A4', 'F#4', 'A4', 'G4', 'B4', 'D5', 'B4')[i % 12 if i > 11 else i], 60 + i // 2, .5) for i in range(36)]
    for t, c in ((120., 'D'), (122., 'G'), (124., 'A'), (126., 'A')): [note('strings', t, k, 58 + 4 * int(t - 120), 2.05) for k in CHORD[c][1:]]; note('bass', t, CHORD[c][0], 78, 1.8); note('bass', t + 1, CHORD[c][0], 70, .9)
    for i in range(11): note('glock', 122.5 + .5 * i, midi(S[i]) + 12, 74, .9); note('yangqin', 122.5 + .5 * i, S[i], 88, .8); note('koto', 122.5 + .5 * i, midi(S[i]) - 12, 78, .8)
    [note('suona', 126.9 + .1 * i, k, 74 + 3 * i, .12) for i, k in enumerate(('A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6'))]
    tune('suona', (4, 5, 6), 128., 104, grace=True); tune('flute', (4, 5, 6), 128., 100, up=12); tune('pipa', (4, 5, 6), 128., 98); tune('strings', (4, 5, 6), 128., 84); accompany((4, 5, 6), 128., 100, 72, 0, busy=True); tune('suona', (0,), 134., 100, up=12, beat=.5); [note('trombone', 128 + 2 * i, k, 74, 1.9) for i, k in enumerate(('D3', 'G2', 'A2', 'D3'))]; accompany((0,), 134., 100, 72, 0, busy=True)
    for i in ('suona', 'flute', 'strings', 'choir'): [note(i, 136., k, 96 if i != 'suona' else 92, 1.7) for k in (('A5',) if i == 'suona' else ('D6',) if i == 'flute' else ('D3', 'A3', 'D4', 'F#4', 'A4', 'D5'))]
    note('bass', 136., 'D2', 104, 1.8); [note('harp', 136. + .05 * i, 50 + [0, 4, 7][i % 3] + 12 * (i // 3), 80, 1.6) for i in range(12)]
    # the morning after
    tune('pipa', (4, 5), 138.9, 64, up=-12); tune('flute', (4,), 138.9, 46); accompany((4, 5), 138.9, 42); [note('pizz', 144.6 + .35 * i, k, 60, .25) for i, k in enumerate(('F#3', 'E3', 'D3'))]; [note('pizz', 146 + .5 * i, 'D3' if i % 2 == 0 else 'A3', 54, .2) for i in range(8)]; tune('pipa', (6, 7), 150.5, 78, stop=153.75); tune('flute', (6, 7), 150.5, 66, stop=154.25); accompany((6,), 150.5, 60, 38, 0, 154.5); [note('strings', 152.5, k, 48, 1.98) for k in ('A3', 'D4', 'F#4')]; note('bass', 152.5, 'D2', 64, 2.45)
def play(i):
    import tinysoundfont as tsf
    y = tsf.Synth(samplerate=SR); f = y.sfload(str(B / 'sf/MuseScore_General.sf3')); y.program_select(0, f, 0, GM[i]); o = np.zeros((2, N), 'f4'); n = 0
    ev = sorted([(t, 1, k, v) for t, k, v, d in E[i]] + [(t + max(d, .04), 0, k, 0) for t, k, v, d in E[i]] + [(END, 0, 0, 0)])
    for t, on, k, v in ev:
        m = min(int(t * SR), N)
        while m > n: q = min(m - n, 48000); o[:, n:n + q] += np.frombuffer(y.generate(q), 'f4').reshape(-1, 2).T; n += q
        y.noteon(0, k, v) if on else y.noteoff(0, k)
    return i, o
LEVEL = dict(flute=2, pipa=9, koto=1, strings=0, pizz=4, bass=-3, suona=-8, yangqin=2, tuba=-1, bassoon=2, choir=-3, glock=-5, harp=1, trombone=-12, fiddle=0); PAN = dict(flute=-.25, pipa=.3, strings=0, suona=.35, yangqin=-.35, glock=.4, koto=-.2, tuba=.2, bassoon=-.2, trombone=.3)
EATS = dict(flute='butterfly', pipa='fish', strings='fu', bass='fu')      # and the cymbals go with the firework

# ---------- the gongs ----------
_s = {}
def smp(name, rate=1.):
    k = name, rate
    if k not in _s:
        f = next((B / 'gongs').glob(f'*__{name}.wav')); x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1); a = max(int(np.argmax(np.abs(x) > np.abs(x).max() * .08)) - 60, 0); x = resample_poly(x[a:], 160, 147); x = x / np.abs(x).max()
        if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        _s[k] = x * np.minimum(np.arange(len(x))[::-1] / 2400, 1)
    return _s[k]
def drum(f=78, d=.9, hard=1.): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * 38))) / SR) * np.exp(-t * 5.5) + .45 * np.sin(2 * np.pi * f * 1.59 * t) * np.exp(-t * 11) + hard * bp(R.normal(0, 1, len(t)), 300, 2600) * np.exp(-t * 70) * .5
def hour(k):
    """One stroke of midnight: a large gong, a slower copy of it below, and the drum of the tower."""
    a = smp('daluo-46', .56); b = smp('daluo-43', .82); n = int(5.6 * SR); x = np.zeros(n); x[:min(len(a), n)] += a[:n] * .9; x[:min(len(b), n)] += b[:n] * .45; t = tt(5.6); x += np.sin(2 * np.pi * 55 * t) * np.exp(-t * 1.1) * .30; d = drum(52, 1.6); x[:len(d)] += d * .75; return x * np.exp(-t * (.75 if k < 11 else .25)) * np.minimum((5.6 - t) / 1.2, 1)

# ---------- paper ----------
def crunch(g=1., n=20, d=.16, lo=900, hi=7500):
    """Teeth through paper: many small breaks close together."""
    x = np.zeros(int((d + .10) * SR)); r = np.random.default_rng(R.integers(1 << 30))
    for _ in range(n): i = int((r.beta(1.2, 2.2) * d) * SR); m = int(r.uniform(.003, .016) * SR); q = r.normal(0, 1, m) * np.exp(-np.arange(m) / (m * .28)); f = r.uniform(lo, hi); q = bp(np.r_[q, np.zeros(400)], f * .7, f * 1.5, 1); x[i:i + len(q)] += (q * r.uniform(.3, 1.))[:len(x) - i]
    t = np.arange(len(x)) / SR; x += lp(r.normal(0, 1, len(x)), 340) * np.exp(-t * 34) * .8; return x / np.abs(x).max() * g
def rustle(d=.4, g=1., lo=1800, hi=9000, rate=38):
    n = int(d * SR); r = np.random.default_rng(R.integers(1 << 30)); m = np.interp(np.arange(n), np.linspace(0, n, max(int(d * rate), 4)), r.random(max(int(d * rate), 4)) ** 2.2); x = bp(r.normal(0, 1, n), lo, hi) * m * np.sin(np.pi * np.arange(n) / n) ** .5; return x / np.abs(x).max() * g
def pop(f=190, g=1.): t = tt(.16); return (np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t * 55))) / SR) * np.exp(-t * 30) + bp(R.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 180) * .5) * g
def whoosh(d=.6, g=1., lo=250, hi=2600, peak=.5): n = int(d * SR); u = np.arange(n) / n; e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.4); x = R.normal(0, 1, n); return (bp(x, lo, lo * 3) * (1 - e) + bp(x, lo * 2, hi) * e) * e * g * 1.6
def clop(wood=0., g=1.): t = tt(.12); f = R.uniform(.93, 1.07); return (np.sin(2 * np.pi * (520 - 170 * wood) * f * t) * np.exp(-t * 58) + .6 * np.sin(2 * np.pi * (1210 - 300 * wood) * f * t) * np.exp(-t * 90) + bp(R.normal(0, 1, len(t)), 700, 5000) * np.exp(-t * 130) * .8) * g
def ting(f, d=1.2, g=1.): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 4.5), (2.76, .5, 8), (5.4, .25, 14))) * g * np.minimum(t / .001, 1)
def glide(f0, f1, d, g=1., wob=0.): t = tt(d); f = f0 * (f1 / f0) ** (t / d) * (1 + wob * np.sin(2 * np.pi * 7 * t)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.minimum(t / d, 1)) ** .5 * g
_h = None
def bleat(a, b, g=1.):
    global _h
    if _h is None: _h = sf.read(B / 'goat/herd.wav')[0] if (B / 'goat/herd.wav').exists() else _decode()
    x = hp(_h[int(a * SR):int(b * SR)], 180); n = len(x); return x / np.abs(x).max() * np.minimum(np.arange(n) / 700, 1) * np.minimum(np.arange(n)[::-1] / 2600, 1) * g
def _decode(): sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(B / 'goat/herd.ogg'), '-ac', '1', '-ar', str(SR), str(B / 'goat/herd.wav')], check=True); return sf.read(B / 'goat/herd.wav')[0]
def percussion(c, p):
    """c: cymbals and small gongs, which the firework takes along. p: drums, which nobody can eat."""
    xl = lambda t, g=.5, n='xiaoluo-56', r=1., pan=.2: c.put(smp(n, r), t, g, pan); nb = lambda t, g=.35, n='naobo-39', r=1.: c.put(smp(n, r), t, g, -.25); ban = lambda t, g=.3, n='bangu-20': p.put(smp(n), t, g, .1)
    for n in RING[:7]: ban(ROLL[n], .42); p.put(drum(92, .5, .6), ROLL[n], .34); p.put(drum(120, .3, .5), ROLL[n] + .5, .13)
    for k in range(6): c.put(smp('naobo-24'), 1.5 + k, .10, -.4)
    ban(10.5, .22); ban(16.5, .25); [ban(17 + .5 * k, .16 + .08 * (k % 2)) for k in range(14)]; [xl(TITLE + a, .20 + .1 * a, 'xiaoluo-18', 1 - .06 * a) for a in (0, .25, .5, .75)]; nb(TITLE + 1., .22); c.put(smp('naobo-13')[::-1][-int(1.6 * SR):] * np.linspace(0, 1, int(1.6 * SR)) ** 2, 24.4, .30, 0)
    for t, r in ((34.25, 1.), (38.3, .92), (43.4, 1.12)): xl(t, .55, 'xiaoluo-56', r); nb(t, .25)
    for t in (35.7, 41.3, 46.95): xl(t, .42, 'xiaoluo-01', .84); xl(t + .24, .42, 'xiaoluo-01', .72)
    c.put(smp('naobo-30')[:int(3.2 * SR)] * np.interp(np.arange(int(3.2 * SR)), (0, 2.4 * SR, 3.2 * SR), (.2, 1, 0)), 38.2, .28, 0); [ban(34.5 + .5 * k, .22) for k in range(4)]; [ban(43.5 + .5 * k, .2) for k in range(5)]
    def ride(a, b, g=1., pace=2., cym=True):
        t = a
        while t < b - .01:
            p.put(drum(84, .5), t, .55 * g); p.put(drum(112, .3, .8), t + .25, .22 * g); p.put(drum(112, .3, .8), t + .375, .26 * g)
            if cym and round((t - a) * 2) % 2 == 1: nb(t, .26 * g, 'naobo-40'); xl(t + .25, .14 * g, 'xiaoluo-18')
            t += .5
    ride(50, 55.5); [p.put(drum(100, .25, .9), 55.5 + .125 * k, .10 + .012 * k) for k in range(19)]; ride(58, 62)
    [c.put(smp('naobo-24', 1.1), 64.5 + k, .10, -.3) for k in range(11) if 64.5 + k < EATEN['firework']]; ride(88.6, 93, .8, cym=False); [p.put(drum(100, .25, .9), 93.2 + .125 * k, .10 + .014 * k) for k in range(10)]; ride(94.5, 97, .95, cym=False); [p.put(drum(100, .25, .9), 97.4 + .1 * k, .14 + .03 * k) for k in range(10)]
    for t, g in ((102.5, .30), (102.8, .16), (104.5, .28), (104.8, .15), (107., .24), (107.35, .13), (109.4, .20), (109.8, .11), (111.9, .14)): p.put(drum(58, .8, .15), t, g)
    c.put(smp('naobo-12'), 118.2, .16, .3); [c.put(smp('naobo-24', 1.2), 119 + .5 * k, .07 + .004 * k, .3) for k in range(17)]; [p.put(drum(70, .6, .5), 122 + k, .30 + .04 * k) for k in range(5)]; [p.put(drum(96, .25, .9), 126.8 + .1 * k, .12 + .035 * k) for k in range(12)]
    for k in range(16):
        t = 128 + .5 * k; p.put(drum(72, .7), t, .62); p.put(drum(104, .3, .9), t + .25, .28); p.put(drum(104, .3, .9), t + .375, .30); nb(t + (.0 if k % 2 else .25), .34, 'naobo-40' if k % 2 else 'naobo-39'); xl(t + .25, .24, 'xiaoluo-18' if k % 2 else 'xiaoluo-56'); k % 4 == 0 and c.put(smp('daluo-43'), t, .62, .15)
    c.put(smp('daluo-46'), 136., .75, .1); c.put(smp('naobo-13'), 136., .45, -.2); p.put(drum(60, 1.6), 136., .8); ban(139., .12)
    [ban(151 + .5 * k, .16) for k in range(5)]
def foley(f):
    """What is on our side of the glass."""
    for t, g in ((.25, .62), (.62, .52), (1.02, .60)): f.put(crunch(1., 24), t, g, .25 - t * .3)
    for i, n in enumerate(RING[:7]): f.put(rustle(.22, 1.), ROLL[n] + .02, .10, 0)
    f.put(glide(2300, 3300, .07), ROLL['rat'] + .25, .09); f.put(glide(3100, 2500, .06), ROLL['rat'] + .38, .08); f.put(glide(95, 78, .5, 1., .03), ROLL['ox'] + .2, .22); f.put(lp(R.normal(0, 1, int(.5 * SR)), 420) * np.sin(np.pi * np.linspace(0, 1, int(.5 * SR))) ** 2 * (1 + .8 * np.sin(2 * np.pi * 31 * tt(.5))), ROLL['tiger'] + .15, .5); [f.put(pop(300 + 60 * k), ROLL['rabbit'] + .22 + .12 * k, .18) for k in (0, 1)]; f.put(whoosh(.6, 1., 400, 5000), ROLL['dragon'] + .1, .20); f.put(hp(R.normal(0, 1, int(.4 * SR)), 5200) * np.sin(np.pi * np.linspace(0, 1, int(.4 * SR))) ** 2, ROLL['snake'] + .15, .045); [f.put(clop(1., 1.), ROLL['horse'] + a, .34) for a in (.12, .24, .5)]
    f.put(ting(2350, 1.4), 10., .05, -.2); f.put(crunch(1., 16), 12.6, .10, -.9); f.put(crunch(1., 14), 13.1, .08, -.95)
    for a in (0, .25, .5, .75, 1., 1.125, 1.25, 1.375): f.put(pop(260 + 90 * a), TITLE + a + .02, .20, -.4 + .6 * a); f.put(rustle(.16), TITLE + a, .10, -.4 + .6 * a)
    f.put(rustle(.7), 14.1, .12)
    for i, t in enumerate(TITLE_BITES): f.put(crunch(1., 24), t, .80, .1 + .05 * i)
    for t in np.arange(21.2, 21.9, .31): f.put(crunch(1., 10, .09), t, .22, .1)
    for t in np.arange(22.8, 24.2, .31): f.put(crunch(1., 9, .09), t, .20 * (1 - (t - 22.8) / 2), .1 - (t - 22.8) * .6)
    for a, b in ((19.05, 19.8), (23.05, 24.3)):
        for t in np.arange(a, b, .125): f.put(clop(0., 1.), t, .10, -.7 + .7 * abs((t - 19.05) if t < 21 else (24.3 - t)))
    for s in STROKES[:-1]: f.put(rustle(.7, 1., 1500, 8000, 60), s + .03, .30)
    for k in range(9): f.put(clop(.0, 1.), 26.5 + .09 * k + .02 * R.random(), .08, -.2)
    f.put(glide(880, 760, .2, 1., .05), 28.3, .05); f.put(glide(800, 900, .22, 1., .05), 28.85, .05)      # the lantern creaks
    f.put(glide(900, 1500, .12, 1., .12), 30.2, .10); f.put(glide(1500, 700, .5, 1., .14) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * tt(.5)))), 30.32, .09); f.put(rustle(.2), 31.75, .16); [f.put(glide(1100 + 300 * R.random(), 700, .07, 1., .1), 32.5 + .13 * k, .13, .1) for k in range(10)]; f.put(rustle(1.2, 1., 1500, 8000, 90), 32.5, .24)
    for t in (34.25, 43.4): f.put(pop(170), t, .5, -.2); f.put(rustle(.25), t, .28, -.2)
    f.put(rustle(.3), 36.7, .25, -.2); f.put(whoosh(1.5, 1., 300, 4500, .7), 37.5, .32, .3); f.put(rustle(4., 1., 1400, 7000, 26), 38.4, .20, .2); f.put(whoosh(.8, 1., 300, 5000, .4), 42.4, .32, .5)
    f.put(glide(900, 210, .62), 46.32, .16, -.3); f.put(pop(150), 46.95, .42, -.3); [f.put(clop(1., 1.), 47.62 + a, .22, -.3) for a in (0, .11, .19)]; f.put(rustle(.25), 49.2, .24, -.2); [f.put(rustle(.16, 1., 700, 4000), 48.82 + .21 * k, .34, .1) for k in range(3)]; f.put(whoosh(.7, 1., 250, 3500, .6), 49.4, .45, -.3)
    def hooves(a, b, pace, g=.30, pan=lambda t: -.05):
        for k in range(int(a * pace) - 1, int(b * pace) + 2):
            for q in (0., .12, .52, .64):
                t = (k + 1 - q) / pace
                if a <= t < b: f.put(clop(.2 + .7 * (int(t * 1.3) % 3 == 0), 1.), t, g * R.uniform(.8, 1.1), pan(t))
    hooves(50, 55.5, 2.35); hooves(57.5, 63.6, 2.35, .30, lambda t: -.05 - .9 * max(t - 61.2, 0) / 2.2); f.put(whoosh(1.2, 1., 200, 2600, .5), 61.4, .40, -.3); hooves(80.35, 81.1, 2.35, .34, lambda t: -.8 + (t - 80.35)); hooves(88.7, 93, 2.5); hooves(94.5, 97.6, 2.5)
    f.put(crunch(1., 12), 63.25, .55); [f.put(crunch(1., 10, .09), t, .24) for t in np.arange(63.6, 65.8, .31)]
    for k, bt in (('butterfly', (66., 66.7, 67.3)), ('fish', (70.2, 70.7, 71.2)), ('firework', (74., 74.5, 75.)), ('fu', (81.,))):
        for i, t in enumerate(bt): f.put(crunch(1., 24), t, .80, -.25 + .08 * i); [f.put(crunch(1., 9, .08), t + a, .20, -.2) for a in (.2, .36) if t + a < (bt + (EATEN[k],))[i + 1] - .1]
        t = EATEN[k]; f.put(glide(330, 150, .16), t - .16, .20); f.put(pop(230 if k != 'fu' else 160), t, .85, .05); f.put(rustle(.12, 1., 2500, 9000), t, .3); f.put(ting(1760 if k == 'butterfly' else 1320 if k == 'fish' else 2093 if k == 'firework' else 1175, .9), t + .05, .07)
    for t in np.arange(68.95, 70., .333): f.put(clop(0, 1.), t, .13, -.1)
    for t in np.arange(72.7, 73.8, .333): f.put(clop(0, 1.), t, .13, -.1)
    for t in np.arange(78.7, 80.4, .333): f.put(clop(0, 1.), t, .13, -.1)
    for t in (76., 76.45): f.put(bleat(28.2, 28.36, 1.), t - .05, .22); f.put(hp(R.normal(0, 1, int(.4 * SR)), 3000) * np.exp(-tt(.4) * 9) * (.4 + .6 * (R.random(int(.4 * SR)) > .985)), t, .20, -.3); [f.put(pop(700 + 500 * R.random()), t + .04 + .4 * R.random(), .10, -.4) for _ in range(9)]
    [f.put(crunch(1., 9, .08), t, .18) for t in np.arange(77.95, 80.6, .31)]
    f.put(glide(1500, 620, .30, 1., .02) * (1 + .5 * np.sin(2 * np.pi * 90 * tt(.30))), 81.12, .16, -.4); f.put(rustle(.4), 81.15, .3, -.4); [f.put(ting(3400, .12), t, .035) for t in (81.7, 82.05, 82.4)]
    n = int(.92 * SR); u = np.arange(n) / n; f.put(bp(R.normal(0, 1, n), 1200, 5200) * (.25 + .75 * np.abs(np.sin(2 * np.pi * (9 + 8 * u) * u))) * np.sin(np.pi * u) ** .6, 82.5, .26, -.1); f.put(glide(240, 760, .92, 1., .02), 82.5, .09, -.1)      # the long slurp
    for i, q in enumerate((1760, 2093, 1320, 1568, 2349, 1175)): f.put(ting(q, .8), 84.6 + .19 * i, .06, -.3 + .12 * i)
    f.put(whoosh(.9, 1., 250, 3800, .35), 87.25, .5); f.put(rustle(.9, 1., 1200, 7000, 50), 87.4, .3); f.put(pop(120), 88.44, .7); f.put(rustle(.2), 88.45, .3); f.put(bleat(20.66, 21.08), 88.55, .28); [f.put(crunch(1., 9, .08), t, .20) for t in np.arange(94.7, 97.2, .31)]
    f.put(whoosh(1.3, 1., 200, 3600, .7), 97.3, .55); f.put(pop(95), 98.5, 1.); f.put(rustle(.5), 98.5, .4); [f.put(clop(1., 1.), 98.52 + a, .4) for a in (0, .07, .13)]; [f.put(rustle(.13, 1., 900, 6000), 100.22 + .225 * k, .26, -.2) for k in range(4)]; f.put(clop(.3, 1.), 101.48, .42, -.2); f.put(ting(1175, .6), 101.5, .05)
    f.put(rustle(.5), 102.6, .10); [f.put(glide(1050, 640, .08, 1., .1), 105.8 + .15 * k, .13, -.5) for k in range(3)]; f.put(rustle(.3), 107.95, .2, -.2); [f.put(bp(R.normal(0, 1, int(.13 * SR)), 900, 4200) * np.sin(np.pi * np.linspace(0, 1, int(.13 * SR))), 109.12 + .2 * k, .13, -.1) for k in range(3)]; f.put(rustle(.8, 1., 1500, 9000, 70), 109.75, .26); f.put(clop(.1, 1.), 110.68, .20, -.1); f.put(glide(700, 780, .25, 1., .05), 110.8, .04); f.put(rustle(.3), 111.0, .16, -.2)
    n = int(.6 * SR); f.put(bp(R.normal(0, 1, n), 500, 3000) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2, 111.5, .07, .3); f.put(bp(R.normal(0, 1, int(.35 * SR)), 700, 5000) * np.exp(-tt(.35) * 13), 112.55, .13, -.4)
    f.put(rustle(1.6, 1., 1200, 9000, 50), 114.05, .35)
    # the morning: sparrows, a bite, a sigh, a hammer
    for t0 in np.r_[R.uniform(138.6, 150.5, 17), R.uniform(150.5, 153.4, 4)]:
        for k in range(R.integers(2, 6)): q = R.uniform(3300, 4700); f.put(glide(q * 1.25, q, R.uniform(.04, .08)), t0 + k * R.uniform(.10, .15), .030 * R.uniform(.5, 1.), R.uniform(-.9, .9))
    f.put(whoosh(.45, 1., 400, 3000), 142.45, .15, -.2); f.put(crunch(1., 30, .20), 143., .95, -.15); [f.put(crunch(1., 10, .09), t, .24, -.15) for t in np.arange(143.35, 145., .31)]; n = int(.9 * SR); f.put(bp(R.normal(0, 1, n), 300, 1900) * np.sin(np.pi * np.linspace(0, 1, n) ** .6) ** 1.5, 144.65, .22, .3)
    for i, t in enumerate((146.5, 147., 147.5, 148.5, 149., 149.5)): f.put(clop(1., 1.), t, .75, -.15); f.put(ting(1900 + 90 * (i % 3), .18), t, .12, -.15); f.put(drum(150, .12, .6), t, .25, -.15)
    for k in range(18): f.put(pop(300 + 14 * k), 151. + .055 * k, .06, -.6 + .066 * k)
    for t, g in ((153.75, 1.), (154.25, 1.), (154.5, .9), (155., 1.1)): f.put(crunch(1., 34, .22, 500, 7000), t, g, .4 - .5 * (t - 153.75)); f.put(pop(80), t, .4)
    f.put(bleat(16.62, 17.24), 155.28, .50)
def fireworks(o):
    for i, t in enumerate((128., 129., 130., 131., 132., 133., 133.5, 134., 134.5, 135.)):
        q = np.sin(i * 2.3) * .7; x = lp(R.normal(0, 1, int(1.8 * SR)), 190) * np.exp(-tt(1.8) * 3.4); o.put(x * 4.2, t + .22, .30, q); n = int(1.2 * SR); c = bp(R.normal(0, 1, n), 2500, 9000) * (R.random(n) > .9985); c = fftconvolve(c, np.exp(-np.arange(300) / 40.))[:n] * np.exp(-tt(1.2) * 1.8); o.put(c, t + .55, .55, q)
        o.put(glide(500, 1500, .9) * .5, t - 1.0, .035, q)
def air():
    """Wind outside, thin through the glass and wide open afterwards."""
    t = np.arange(N) / SR; r = np.random.default_rng(3); gust = np.interp(t, np.arange(0, END + 2, 1.7), .45 + .55 * r.random(len(np.arange(0, END + 2, 1.7)))); w = np.stack([bp(r.normal(0, 1, N), 180, 620, 1) + .35 * bp(r.normal(0, 1, N), 700, 2200, 1) for _ in '12']) * gust; g = np.interp(t, (0, .5, 9, 9.6, 14, 16, 100, 103, 113.9, 114.2, 116.6, 119, 126, 137, 139, 150, 155), (.0, .5, .5, 1.1, 1.0, .45, .45, .8, 1.3, .3, 1.5, 1.2, .7, .5, .25, .25, 0)); return w * g * .016

# ---------- the mix ----------
def room(x, d, wet, seed=1, lo=200, hi=6000):
    r = np.random.default_rng(seed); n = int(d * 1.3 * SR); t = np.arange(n) / SR; ir = np.stack([bp(r.normal(0, 1, n), lo, hi, 1) for _ in '12']) * np.exp(-t * 6.9 / d) * np.minimum(t / .012, 1); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); return x + np.stack([fftconvolve(a, b)[:N] for a, b in zip(x, ir)]) * wet
def through_glass(x, open_):
    """The street band as one hears it indoors: the top is gone and the two sides run together. open_ is 0 behind the pane and 1 in the open air."""
    m = np.stack([lp(c, 2100, 1) for c in x]); m = .60 * m + .40 * x; m = .65 * m + .35 * m[::-1]; return m * .92 * (1 - open_) + x * open_
def section(i):
    if i in GM: return play(i)
    b = Bus()
    if i == 'percussion': c = Bus(); percussion(c, b); return i, (c.x, b.x)
    if i == 'foley': foley(b)
    if i == 'hours': [b.put(hour(k), t, .62 if k < 11 else 1.25, -.05) for k, t in enumerate(STROKES)]
    if i == 'fireworks': fireworks(b)
    if i == 'air': b.x = air().astype('f4')
    return i, b.x
def job(i):
    global R
    R = np.random.default_rng(100 + sum(map(ord, i))); write(); R = np.random.default_rng(200 + sum(map(ord, i))); return section(i)
def main():
    write(); names = [k for k in GM if E[k]] + ['percussion', 'foley', 'hours', 'fireworks', 'air']
    with ProcessPoolExecutor(6) as ex: S = dict(ex.map(job, names))
    t = np.arange(N) / SR; cym, dr = S.pop('percussion'); gone = lambda k, back: 1 - np.clip((t - EATEN[k]) / .03, 0, 1) * (t < back)
    M = sum(st_pan(S[k], PAN.get(k, 0)) * db(LEVEL[k]) * (gone(EATS[k], 100.) if k in EATS else 1.) for k in GM if k in S) * 1.0 + cym * gone('firework', 117.) * .85 + dr * .55
    duck = np.ones(N)
    for b in (*TITLE_BITES, 143.): i = int(b * SR); duck[i:i + int(.20 * SR)] *= np.interp(np.arange(int(.20 * SR)), (0, .01 * SR, .12 * SR, .20 * SR), (1, .12, .12, 1))
    for b, g in ((153.75, .6), (154.25, .35), (154.5, .12), (155., 0.)): duck[int(b * SR):] = np.minimum(duck[int(b * SR):], g)
    op = np.interp(t, (0, 114., 116.5, 138., 138.5), (0, 0, 1, 1, .85)); op2 = np.interp(t, (0, 113.9, 114.), (.25, .25, 1.)); music = room(M * duck, 1.3, .22, 1); music = through_glass(music, op); hours = through_glass(room(S['hours'], 3.2, .5, 2, 60, 4000), op2); inside = room(S['foley'], .45, .16, 3, 300, 8000); outside = room(S['fireworks'], 3., .7, 4, 60, 5000)
    lift = np.interp(t, (0, 25, 26.5, 63, 65, 76, 80, 114, 118, 127, 128, 137, 139, 156), (1.35, 1.35, 1., 1., 1.35, 1.35, 1., 1., 1.25, 1.15, .92, .92, 1.35, 1.35)); music = music * lift
    x = music * .60 + hours * .80 + inside * .80 + outside * .55 + S['air']; x = np.stack([hp(c, 28) for c in x]); x *= np.minimum(np.minimum(t / .02, 1), (END - t) / .06)
    for k, v in dict(music=music * .6, hours=hours * .8, foley=inside * .8).items(): sf.write(B / f'stem-{k}.wav', v.T, SR, 'PCM_16')
    lufs = lambda y: (sf.write(B / 'premix.wav', y.T, SR, 'FLOAT'), float((e := sp.run(['ffmpeg', '-hide_banner', '-i', str(B / 'premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode())[e.rindex('Summary:'):].split('I:')[1].split()[0]))[1]
    y = x
    for _ in range(2): y = limit(y * db(-15.8 - lufs(y)), db(-2.9))
    sf.write(B / 'mix.wav', y.T, SR, 'PCM_24'); print('loudness', lufs(y), 'peak', round(20 * np.log10(np.abs(y).max()), 2))
    n = int(SR * 4); print(' '.join(f'{int(a / SR)}:{20 * np.log10(np.sqrt((y[:, a:a + n] ** 2).mean()) + 1e-9):.0f}' for a in range(0, N - n, n)))
def st_pan(x, p): return x * np.array([[min(1, 1 - p)], [min(1, 1 + p)]])
def limit(x, c):
    """Holds peaks down for a few milliseconds around them, so that nothing clips."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = np.abs(x).max(0); g = np.minimum(1, c / np.maximum(maximum_filter1d(p, 481), 1e-9)); return x * uniform_filter1d(g, 481)
if __name__ == '__main__': main()

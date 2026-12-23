"""A small waltz, a great deal of rain, and one cat. Everything is written as notes and made in code. python score.py -> build/mix.wav"""
import os
import soundfile as sf
from functools import lru_cache
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
from scenes import *
from scenes import HOPS, HOMEHOPS
os.chdir(HERE); SR = 48000; L = int((TOTAL + 1) * SR); B = .6; dry, wet = np.zeros((2, L)), np.zeros((2, L)); R = np.random.default_rng(8)
NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, lo, hi, o=2: sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x); lp = lambda x, f, o=2: sosfilt(butter(o, f, fs=SR, output='sos'), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x); N = lambda d: R.normal(0, 1, int(d * SR))
def put(x, t, g=1., pan=0., send=.3):
    i = int(t * SR); x = x[:max(L - i, 0)]; a = (pan + 1) * np.pi / 4
    for c, k in enumerate((np.cos(a), np.sin(a))): dry[c, i:i + len(x)] += x * g * k * 1.2; wet[c, i:i + len(x)] += x * g * k * send * 1.2
def put2(x, t, send=.2): i = int(t * SR); x = x[:, :max(L - i, 0)]; dry[:, i:i + x.shape[1]] += x; wet[:, i:i + x.shape[1]] += x * send
# ---- instruments
def musette(f, d, v=1.):
    """An accordion: three reeds that don't quite agree."""
    n = int((d + .10) * SR); t = np.arange(n) / SR; env = np.minimum(t / .05, 1) * np.minimum(np.maximum(d + .10 - t, 0) / .11, 1) * (.82 + .18 * np.sin(np.pi * np.minimum(t / d, 1))); x = 0
    for det, a in ((1, 1), (1.0062, .8), (.9942, .7)): ph = 2 * np.pi * f * det * t + R.random() * 6; x = x + a * sum(np.sin(k * ph) / k ** 1.05 * (1 + .6 * (k % 2)) for k in range(1, 16) if f * k < 9000)
    return lp(x, 3600) * env * v * .085
@lru_cache(None)
def pizz(f, d=.9, br=1700): t = tt(d); x = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 6e-5 * k * k) * t) / k ** 1.15 * np.exp(-t * (4.2 + 2.6 * k)) for k in range(1, 14) if f * k < br * 4); return x * np.minimum(t / .002, 1) * .55
@lru_cache(None)
def box_(f, d=2.6): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + .35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 7) + .15 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t * 18)) * np.minimum(t / .001, 1) * np.minimum((d - t) / .2, 1) * .4
def violin(f, d, v=1., slide=None):
    n = int((d + .14) * SR); t = np.arange(n) / SR; vib = .0052 * np.sin(2 * np.pi * 5.6 * t + R.random() * 6) * np.minimum(t / .35, 1); pf = f * (1 + vib) * ((slide / f - 1) * np.exp(-t / .05) + 1 if slide else 1); ph = 2 * np.pi * np.cumsum(pf) / SR; x = sum(np.sin(k * ph) / k * (.35 + np.exp(-((f * k - 500) / 260) ** 2) + .8 * np.exp(-((f * k - 1150) / 500) ** 2) + .6 * np.exp(-((f * k - 2700) / 700) ** 2)) for k in range(1, 20) if f * k < 9000)
    return (x + bp(N(d + .2)[:n], 1800, 6000) * .05) * np.minimum(t / .07, 1) ** 1.3 * np.minimum(np.maximum(d + .14 - t, 0) / .16, 1) * v * .30
def strings(fs, d, g=1., att=.5, rel=.9, bright=1900):
    n = int((d + rel) * SR); t = np.arange(n) / SR; o = np.zeros((2, n))
    for f in fs:
        for v in range(5): ph = 2 * np.pi * np.cumsum(f * (1 + R.normal(0, .0018)) * (1 + .0024 * np.sin(2 * np.pi * (4.8 + R.random()) * t + R.random() * 6))) / SR + R.random() * 6; o[v % 2] += sum(np.sin(k * ph) / k ** 1.25 for k in range(1, 10) if f * k < 7000)
    return np.stack([lp(c, bright) for c in o]) * np.minimum(t / att, 1) ** 1.3 * np.minimum(np.maximum(d + rel - t, 0) / rel, 1) ** 1.2 * g * .034
CH = dict(Am=('A2', 'E3', ('A3', 'C4', 'E4')), Dm=('D3', 'A2', ('A3', 'D4', 'F4')), E7=('E2', 'B2', ('G#3', 'D4', 'E4')), C=('C3', 'G2', ('G3', 'C4', 'E4')), G7=('G2', 'D3', ('G3', 'B3', 'F4')), F=('F2', 'C3', ('A3', 'C4', 'F4')), CG=('G2', 'C3', ('G3', 'C4', 'E4')))
A = [('Am', 'E5 2 C5 1'), ('Am', 'A4 2 C5 1'), ('Dm', 'F5 2 D5 1'), ('Dm', 'A4 3'), ('E7', 'G#4 1 B4 1 D5 1'), ('E7', 'F5 2 E5 1'), ('Am', 'C5 2 B4 1'), ('Am', 'A4 3')]
M = [('C', 'G5 2 E5 1'), ('G7', 'F5 1 E5 1 D5 1'), ('C', 'E5 2 C5 1'), ('Am', 'A4 3'), ('F', 'A4 1 C5 1 F5 1'), ('CG', 'E5 2 C5 1'), ('G7', 'D5 1 E5 1 B4 1'), ('C', 'C5 3')]
def waltz(t0, bars, who, g=1., slow=1.):
    """who: b bass, c chords, m musette tune, v violin tune, x music box tune, s strings. The tune can be an octave up for the box."""
    prev = None
    for i, (c, tune) in enumerate(bars):
        t = t0 + i * 3 * B * slow; lo, alt, ch = CH[c]; q = B * slow
        if 'b' in who: put(pizz(hz(lo if i % 2 == 0 else alt), 1.1, 700), t + R.normal(0, .005), .52 * g, 0, .15)
        if 'c' in who: [put(pizz(hz(n), .45), t + k * q + .008 * j + R.normal(0, .005), .17 * g, .3 - .12 * j, .25) for k in (1, 2) for j, n in enumerate(ch)]
        if 's' in who: put2(strings([hz(lo)] + [hz(n) for n in ch], 3 * q, .8 * g, .35), t, .45)
        p = 0.; w = tune.split()
        for n, d in zip(w[::2], map(float, w[1::2])):
            at = t + p * q
            if 'm' in who: put(musette(hz(n), d * q * .96), at, .62 * g, -.15, .35)
            if 'v' in who: put(violin(hz(n), d * q * .98, 1., prev), at, .50 * g, .15, .5); prev = hz(n)
            if 'x' in who: put(box_(hz(n) * 2), at, .30 * g, .1, .6)
            p += d
def music():
    waltz(1.2, A[:2], 'bcm', .42)                                                       # half heard, through the noise of the train
    [put(box_(hz(n)), 5.0 + .30 * k, .15, .3, .7) for k, n in enumerate(('E5', 'C5', 'G4'))]      # the doors
    [put(box_(hz(n)), 8.55 + .22 * k, .11, .3, .7) for k, n in enumerate(('G4', 'E5'))]
    put(violin(hz('E5'), 1.5, .8, hz('C5')), 7.9, .22, 0, .7)
    for k, n in enumerate(('A2', None, 'E3', 'A2', None, 'G#2')): n and put(pizz(hz(n)), 12.6 + k * B, .42, -.1, .3)
    for k, n in enumerate(('C5', 'B4', 'A#4', 'A4')): put(pizz(hz(n), .4), 13.1 + .3 * k, .22, -.35 - .1 * k, .3)      # they lean in, one after another
    put(violin(hz('E5'), .22), 15.26, .30, -.1, .3); [put(pizz(hz(n), .5), 15.6 + .07 * k, .26, -.4, .3) for k, n in enumerate(('D#5', 'E5', 'F5', 'F#5'))]
    [put(pizz(hz(n)), 16.2 + .6 * k, .32, 0, .3) for k, n in enumerate(('A2', 'E3', 'A3'))]
    for (a, _, _), n in zip(HOPS, ('A3', 'B3', 'C4', 'D4')): put(pizz(hz(n)), a + .38, .55, .25, .3); put(pizz(hz(n) * 2, .5), a + .02, .20, .25, .3)
    put2(strings([hz(n) for n in ('E3', 'G#3', 'D4')], 1.9, 1.2, 1.7, .25, 2600), 21.5, .4); [put(violin(hz(n), .16), 22.35 + .075 * k, .22 + .015 * k, .2, .5) for k, n in enumerate(('E4', 'F4', 'G#4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G#5', 'A5', 'B5', 'C6', 'D6'))]
    waltz(23.4, [('E7', 'E5 3')], 'bs', 1.)
    waltz(25.2, A + A[:1], 'bcmvs', .95)
    for k in range(9): put(pizz(hz(('A4', 'C5', 'D#5')[k % 3]), .4), 39.6 + k * .2 * (1 - k * .012), .26, .2 * math.sin(k), .3)      # dizzy
    put(violin(hz('E4'), .7, 1., hz('E6')), 41.45, .26, 0, .5); [put(pizz(hz(n), .5), 42.0 + .6 * k, .26, 0, .4) for k, n in enumerate(('E3', 'D#3'))]; [put(pizz(hz(n), .5), 43.35 + .06 * k, .28, 0, .4) for k, n in enumerate(('E4', 'G#4', 'B4', 'E5'))]
    waltz(45, [('Am', 'A4 3'), ('Dm', 'A4 2 G4 1'), ('E7', 'G#4 3')], 'x', .8)
    waltz(50.4, M[:4], 'bx', .85); waltz(50.4, M[:4], 's', .45); [put(violin(hz(n), .2), 57.0 + .10 * k, .16 + .02 * k, .1, .5) for k, n in enumerate(('G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5'))]; put2(strings([hz(n) for n in ('G3', 'B3', 'F4')], 1.8, .9, 1.5, .2), 57.6, .4)
    waltz(59.4, M[:6], 'bcvs', 1.05); waltz(59.4, M[:6], 'x', .55)
    waltz(70.2, A[:4], 'bm', .62); waltz(77.4, [M[6], M[7], ('G7', 'D5 1 E5 1 B4 1')], 'bcm', .60); waltz(70.2, A[:4] + [M[6], M[7]], 's', .28)
    for k, a in enumerate(HOMEHOPS[:8]): put(pizz(hz(('C4', 'E4', 'G4', 'C4', 'F4', 'A4', 'G4', 'B4')[k])), a + .45, .46, .2, .3); put(pizz(hz(('C3', 'G2', 'E3')[k % 3])), a + .45, .34, 0, .3)
    put(box_(hz('C6')), 88.2, .3, 0, .7); put(box_(hz('G5')), 88.8, .16, 0, .8)
    [put(pizz(hz(n), .8), t, .34, .2, .5) for t, n in ((92.45, 'G4'), (92.6, 'C5'), (93.3, 'E5'))]                # it stands up straight
    [put(pizz(hz(n), 1.), t, .30, .2, .6) for t, n in ((95.6, 'D#5'), (95.95, 'D5'), (96.35, 'C5'), (96.9, 'A4'))]      # and gives up
    put(box_(hz('E6')), 97.8, .20, -.3, .9); put(box_(hz('G6')), 98.55, .20, -.3, .9); put(box_(hz('C6')), 100.6, .22, .1, .9)
    put2(strings([hz(n) for n in ('G3', 'D4', 'F4')], 1.7, .8, 1.2, .4), 99.2, .5); waltz(100.8, [M[5], M[6]], 'bs', .7); waltz(100.8, [M[5], M[6]], 'v', .6)
    waltz(104.4, [M[0], M[1], M[2], M[6], M[7]], 'bcmvs', 1.0); waltz(104.4, [M[0], M[1], M[2], M[6], M[7]], 'x', .4)
    [put(box_(hz(n)), 113.7 + .30 * k, .13, .3, .7) for k, n in enumerate(('E5', 'C5', 'G4'))]; waltz(114.6, A[:2], 'bcm', .40); put(violin(hz('E5'), .9, .8, hz('C5')), 117.3, .20, 0, .7)
    put(pizz(hz('A3')), 119.0, .3, 0, .4); put(pizz(hz('G#3')), 120.9, .3, 0, .4)
    waltz(124.2, A[:2], 'bx', .7); waltz(127.8, [M[5], M[6], M[7]], 'bcmxs', .75)
def noises():
    def bed(a, b, lo, hi, g, fade=.12, gust=.3, seed=1, send=.1):
        n = int((b - a) * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR; kk = np.arange(0, b - a + 1.5, .7); k = np.interp(t, kk, 1 - gust + gust * r.random(len(kk))) * np.minimum(np.minimum(t / fade, 1), np.minimum((b - a - t) / fade, 1)); put2(np.stack([bp(r.normal(0, 1, n), lo, hi) for _ in '12']) * k * g, a, send)
    def drops(a, b, rate, lo, hi, g, seed=2, decay=.012, send=.15, pan=None):
        """Single drops, thousands of them, each a tiny ring at a pitch that belongs to what it falls on."""
        r = np.random.default_rng(seed); n = int((b - a) * SR); x = np.zeros((2, n + SR // 4)); m = int((b - a) * rate); T = np.sort(r.random(m)) * (b - a - .02); bank = []
        for _ in range(48): f = np.exp(r.uniform(np.log(lo), np.log(hi))); q = np.arange(int(decay * 6 * SR)) / SR; bank.append((np.sin(2 * np.pi * f * q * (1 + .5 * q / decay * .3)) + .5 * r.normal(0, 1, len(q))) * np.exp(-q / decay) * np.minimum(q / .0006, 1))
        for u in T: y = bank[r.integers(48)] * r.exponential(1.) * g; i = int(u * SR); p = r.uniform(.15, .85) if pan is None else pan; x[0, i:i + len(y)] += y * (1 - p); x[1, i:i + len(y)] += y * p
        put2(x[:, :n], a, send)
    # the train
    bed(0, 10.8, 40, 220, .10, 1.2, .3, 3); bed(0, 3.4, 300, 1400, .018, .8, .3, 4); bed(9.2, 10.8, 60, 400, .10, .8, .3, 5); bed(113.4, 124.2, 40, 200, .045, .3, .2, 6); bed(119.6, 124.2, 60, 420, .09, 1.6, .3, 7); drops(0, 10.8, 60, 2200, 5200, .010, 8)
    for t in [*np.arange(.4, 3.3, .72), *np.arange(9.7, 10.7, .5), *np.arange(120.4, 124, .6)]: [put(bp(N(.14), 90, 420) * np.exp(-tt(.14) * 40), t + d, .30, 0, .3) for d in (0, .13)]
    q = tt(1.7); put(sum(np.sin(2 * np.pi * np.cumsum(f * (1 - .35 * (q / 1.7) ** 2)) / SR) for f in (2210, 2890)) * np.sin(np.pi * q / 1.7) ** 2 * bp(N(1.7), 20, 60), 2.3, .05, .1, .4)      # brakes
    for t in (4.6, 8.6, 113.6, 118.1): x = bp(N(.55), 500, 3000) * np.sin(np.pi * tt(.55) / .55) ** .6; put(x, t, .07, .45, .3); put(lp(N(.12), 300) * np.exp(-tt(.12) * 45), t + .5, .8, .45, .3)
    def step(t, g=.10, pan=0., wet_=False): q = tt(.13); put(lp(N(.13), 420) * np.exp(-q * 48) * 2.2 + bp(N(.13), 900, 3200) * np.exp(-((q - .02) / .018) ** 2) * (.5 if not wet_ else 1.3), t, g, pan, .2)
    for a, b, r_, w in ((5.6, 8.2, 6.4, False), (115.4, 117.8, 7.6, False), (94., 96.2, 6.6, True), (99.7, 101., 6.6, True), (104.5, 113.2, 5.6, True)): [step(t, .16 if w else .12, .1, w) for t in np.arange(a, b, math.pi / r_)]
    def knock(t, f=240, g=.5, pan=0.): q = tt(.22); put((np.sin(2 * np.pi * f * q) + .6 * np.sin(2 * np.pi * f * 2.31 * q)) * np.exp(-q * 38) + bp(N(.22), 600, 3000) * np.exp(-q * 110) * .5, t, g, pan, .25)
    knock(9.97, 170, .7, .2); knock(10.09, 210, .25, .2); knock(120.07, 170, .6, .2); knock(11.12, 260, .5); knock(11.38, 300, .22); knock(124.25, 260, .3)
    for t in (11.85, 125.): q = tt(.1); put(bp(N(.1), 2000, 7000) * np.exp(-q * 50), t, .22, 0, .2)                                                                        # a paper tag
    for a, _, _ in HOPS: knock(a + .38, 280, .42, .2)
    for a in HOMEHOPS[:8]: knock(a + .45, 200, .22, .2)
    # weather, by what it falls on
    bed(10.8, 21.6, 250, 1100, .020, .3, .5, 9); drops(10.8, 21.6, 120, 1500, 3800, .010, 10); bed(18, 25.2, 200, 700, .045, 1.5, .7, 11); bed(21.6, 25.2, 500, 5200, .075, .06, .4, 12); [put(bp(N(.06), 1200, 4000) * np.exp(-tt(.06) * 70), t, .22, .5, .2) for t in np.arange(20.4, 21.5, .085)]; put(lp(N(.5), 500) * np.exp(-tt(.5) * 9) * 1.6 + bp(N(.5), 1500, 6000) * np.exp(-tt(.5) * 16) * .5, 21.6, .8, .4, .5)
    q = tt(.45); put((lp(N(.45), 700) * 1.6 + bp(N(.45), 800, 3000) * .4) * np.minimum(q / .03, 1) * np.exp(-q * 9), 23.5, 1.0, .3, .4)                                      # whoomp
    bed(25.2, 34.2, 700, 6500, .040, .2, .3, 13); bed(25.2, 34.2, 180, 620, .055, .4, .8, 14); bed(34.2, 45, 900, 7500, .050, .1, .15, 15); drops(34.2, 45, 420, 1400, 5200, .017, 16); bed(45, 59.4, 900, 7000, .038, .1, .15, 17); drops(45, 59.4, 340, 900, 3600, .016, 18); drops(50.3, 57.3, 150, 190, 420, .085, 19, .022, .1, .5); drops(49, 50.3, 60, 190, 420, .05, 20, .022, .1, .5)
    bed(56., 59.4, 180, 640, .07, 1.2, .8, 21); bed(59.4, 70.2, 180, 680, .055, .3, .8, 22); bed(59.4, 70.2, 800, 6500, .026, .3, .3, 23); bed(70.2, 77, 900, 6000, .024, .1, .15, 24); bed(76.5, 82.8, 900, 6000, .010, .4, .15, 25); drops(70.2, 77, 200, 700, 2400, .017, 26, .02, .35); drops(77, 82.8, 60, 700, 2400, .017, 27, .02, .35); bed(82.8, 89.2, 900, 7000, .030, .1, .15, 28); drops(82.8, 88.4, 260, 1200, 4600, .014, 29); drops(88.4, 89.6, 24, 1200, 3600, .02, 30); drops(83, 88.4, 90, 200, 420, .05, 31, .022)
    bed(89., 104.4, 120, 420, .010, 1., .4, 32); bed(101.8, 104.4, 900, 7000, .030, .9, .15, 33); drops(101.6, 104.4, 200, 1200, 4600, .014, 34); bed(104.4, 113.4, 900, 7000, .034, .1, .15, 35); drops(104.4, 113.4, 300, 1200, 4600, .014, 36); drops(102.4, 113.4, 110, 200, 420, .060, 37, .022); bed(124.2, 133.2, 250, 1000, .010, .3, .4, 38)
    for t, g in ((16.75, .4), (18.4, .6), (21.7, .9), (26.2, 1.), (31.9, .6), (35.3, .5), (61.9, .6)):
        n = int(3.2 * SR); q = np.arange(n) / SR; x = lp(N(3.2), 170, 3) * 3.6 * np.exp(-q * 1.3) * (1 + .7 * np.interp(q, np.arange(0, 3.4, .14), R.random(25))) + bp(N(3.2), 200, 1600) * np.exp(-q * 9) * .7; put(x * np.minimum(q / .02, 1), t, .5 * g, R.uniform(-.3, .3), .5)
    # bubble, pop, and what a cat has to say
    for k in range(15): t = 36.6 + 3.9 * (k / 15) ** 1.4; put(bp(N(.09), 300, 1500) * np.sin(np.pi * tt(.09) / .09), t, .16, .3 * math.sin(k), .2)
    q = tt(.3); pop = np.sin(2 * np.pi * np.cumsum(120 + 420 * np.exp(-q * 30)) / SR) * np.exp(-q * 16) + bp(N(.3), 700, 3500) * np.exp(-q * 60) * .8; put(pop, 41.42, 1.0, 0, .3); put(pop, 43.36, .8, 0, .3)
    def splash(t, g=.6): q = tt(1.1); put(bp(N(1.1), 350, 4200) * np.minimum(q / .02, 1) * np.exp(-q * 5) + lp(N(1.1), 240) * np.exp(-q * 14) * 2, t, g, 0, .5); [put(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * tt(.08) / .08)) / SR) * np.exp(-tt(.08) * 40), t + d, .16 * g, 0, .5) for f, d in ((420, .25), (560, .38), (380, .5), (700, .62))]
    splash(70.2, .8); splash(43.40, .22)
    def plip(t, g=.35, pan=0.): q = tt(.12); put(np.sin(2 * np.pi * np.cumsum(900 * (1 + 1.1 * np.minimum(q / .04, 1))) / SR) * np.exp(-q * 34), t, g, pan, .8)
    plip(97.8, .35, -.3); plip(98.55, .35, -.3); put(lp(N(.1), 500) * np.exp(-tt(.1) * 50) * 2, 100.6, .35, .1, .4); [plip(t, .06, p) for t, p in ((90.3, .4), (91.1, -.5), (94.9, .5), (96.6, .2))]
    def meow(t, d=.5, f0=560, g=.22, up=1.3, pan=0.):
        n = int(d * SR); q = np.arange(n) / SR; u = q / d; f = f0 * (1 + (up - 1) * np.sin(np.pi * u ** .7)) * (1 + .012 * np.sin(2 * np.pi * 24 * q)); ph = 2 * np.pi * np.cumsum(f) / SR; F1, F2 = 500 + 700 * np.sin(np.pi * u), 2300 - 900 * u; x = sum(np.sin(k * ph) / k ** .6 * (np.exp(-((f * k - F1) / 260) ** 2) + .7 * np.exp(-((f * k - F2) / 380) ** 2) + .05) for k in range(1, 12)); put(x * np.sin(np.pi * u ** .6) ** .8, t, g, pan, .4)
    meow(47.7, .42, 520, .20, 1.2); meow(58.15, .75, 700, .24, 1.7); meow(102.55, .5, 540, .22, 1.35, .1); meow(121.3, .34, 480, .18, 1.12)
    def purr(a, b, g=.12): n = int((b - a) * SR); q = np.arange(n) / SR; m = .5 + .5 * np.sin(2 * np.pi * 25 * q + 2 * np.sin(2 * np.pi * .8 * q)); put(bp(N(b - a)[:n], 60, 420) * m ** 3 * (.6 + .4 * np.sin(2 * np.pi * .75 * q)) * np.minimum(np.minimum(q / .8, 1), np.minimum((b - a - q) / .5, 1)), a, g, 0, .1)
    purr(51.6, 56.1, .60); purr(74, 82, .30); purr(105, 113, .26); purr(127, 132, .45)
    q = tt(.5); put(lp(N(.5), 900) * np.sin(np.pi * q / .5) ** 2, 50.1, .4, 0, .2); knock(90.75, 150, .3, .3)
if __name__ == '__main__':
    import subprocess as sp
    t = tt(2.4); ir = np.stack([lp(np.random.default_rng(i).normal(0, 1, len(t)), 5200) * np.exp(-t * 2.9) for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); stems = {}
    for name, fn in (('music', music), ('sounds', noises)): dry[:] = 0; wet[:] = 0; fn(); stems[name] = hp(dry + .5 * np.stack([fftconvolve(w, i)[:L] for w, i in zip(wet, ir)]), 28)
    rms = lambda x: np.sqrt((x ** 2).mean() + 1e-12); m, f = stems['music'], stems['sounds']; m *= .070 / rms(m); f *= .034 / rms(f)
    lm = np.sqrt(np.convolve((m ** 2).mean(0)[::480], np.hanning(300) / 150, 'same') + 1e-12); m = m * np.interp(np.arange(L), np.arange(len(lm)) * 480, np.clip((.075 / np.maximum(lm, .004)) ** .42, .7, 2.3))      # soft bars are played up a little, loud ones down
    lv = np.sqrt(np.convolve((f ** 2).mean(0)[::480], np.ones(60) / 60, 'same') + 1e-12); f = f * np.interp(np.arange(L), np.arange(len(lv)) * 480, np.minimum(1, (.05 / lv) ** .6))      # the storm never drowns the band
    for (n, a), (_, b) in zip(SHOTS, SHOTS[1:]): u = slice(int(a * SR), int(b * SR)); print(f'{n:8} music {20 * np.log10(rms(m[:, u])):6.1f}  sounds {20 * np.log10(rms(f[:, u])):6.1f} dB')
    q = np.arange(L) / SR; x = (m + f) * np.minimum(q / .8, 1) * np.clip((TOTAL - .05 - q) / 1.0, 0, 1); x = x[:, :round(TOTAL * FPS) * SR // FPS]; sf.write('build/premix.wav', x.T, SR, 'FLOAT')
    e = sp.run(['ffmpeg', '-hide_banner', '-i', 'build/premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); y = x * 10 ** ((-17 - I) / 20); y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .2 * np.tanh((np.abs(y) - .55) / .2)), y); sf.write('build/mix.wav', y.T, SR, 'PCM_24'); print('loudness before', I, 'peak', round(float(np.abs(y).max()), 3))

"""Opera gongs, a bamboo flute, a two-stringed fiddle and a walking tune that never quite arrives: python score.py -> build/mix.wav"""
import subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; R = np.random.default_rng(6)
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x); N = lambda d: R.normal(0, 1, int(d * SR))
class Bus:
    def __init__(s): s.dry, s.wet = np.zeros((2, L)), np.zeros((2, L))
    def put(s, x, t, g=1., pan=0., send=.25):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
M, F = Bus(), Bus()
@lru_cache(None)
def pipa(f, d=1.0, bright=4200, keep=.992):
    p = SR / f; n = int(p - .5); a = np.zeros(n + 2); a[0] = 1; a[n] = a[n + 1] = -keep / 2; m = int((d + .1) * SR * (n + .5) / p) + 9; x = np.zeros(m); x[:n] = np.random.default_rng(n).uniform(-1, 1, n); x = flt(x, bright, 'low'); x[:n] -= x[:n].mean(); y = lfilter([1], a, x); t = tt(d); y = np.interp(np.arange(len(t)) * (n + .5) / p, np.arange(m), y); y = y + .8 * flt(y, (300, 900), 'band', 1); return y / (np.abs(y).max() + 1e-9) * np.minimum((d - t) / .06, 1) * np.minimum(t / .0008, 1)
def dizi(f, d, v=1., slide=None):
    """A bamboo flute with its buzzing skin."""
    n = int((d + .08) * SR); t = np.arange(n) / SR; vib = np.minimum(np.maximum(t - .15, 0) / .3, 1) * .006 * np.sin(2 * np.pi * 5.6 * t); pf = f * (1 + vib) * (1 + ((slide or f) / f - 1) * np.exp(-t / .035)); ph = 2 * np.pi * np.cumsum(pf) / SR; env = np.minimum(t / .03, 1) * np.minimum(np.maximum(d + .08 - t, 0) / .09, 1)
    x = np.sin(ph) + .42 * np.sin(2 * ph) + .30 * np.sin(3 * ph) + .16 * np.sin(4 * ph) + .10 * np.sin(6 * ph); return (np.tanh(x * 1.3) + flt(R.normal(0, 1, n), (max(f, 400), min(f * 4, 11000)), 'band') * .10) * env * v * .20
def erhu(f, d, v=1., slide=None):
    n = int((d + .12) * SR); t = np.arange(n) / SR; vib = .009 * np.sin(2 * np.pi * 5.7 * t + R.random() * 6) * np.minimum(t / .3, 1); pf = f * (1 + vib) * (1 + ((slide or f * .97) / f - 1) * np.exp(-t / .06)); ph = 2 * np.pi * np.cumsum(pf) / SR; x = sum(np.sin(k * ph) / k ** .8 * (.12 + 1.2 * np.exp(-((f * k - 900) / 330) ** 2) + np.exp(-((f * k - 1500) / 380) ** 2) + .6 * np.exp(-((f * k - 2900) / 600) ** 2) + .5 * np.exp(-((f * k - 420) / 220) ** 2)) for k in range(1, 20) if f * k < 9000)
    return (x + flt(R.normal(0, 1, n), (1500, 6000), 'band') * .07) * np.minimum(t / .06, 1) ** 1.2 * np.minimum(np.maximum(d + .12 - t, 0) / .14, 1) * v * .24
def gong(big=False, d=None):
    d = d or (2.6 if big else .9); t = tt(d); f0, gl, k = (196, -.10, 1.5) if big else (560, .16, 5.); f = f0 * (1 + gl * (1 - np.exp(-t * (7 if not big else 3)))); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(a * np.sin(r * ph + p) * np.exp(-t * k * q) for r, a, q, p in ((1, 1, 1, 0), (1.48, .5, 1.3, 1), (2.09, .45, 1.6, 2), (2.72, .35, 2.2, 0), (3.61, .25, 2.8, 1), (5.2, .16, 4, 2))); return (x + flt(N(d)[:len(t)], (1200, 7000), 'band') * np.exp(-t * (6 if big else 18)) * .5) * np.minimum(t / .001, 1) * .42
def cymbal(): t = tt(.35); return flt(N(.35), (3000, 11000), 'band') * np.exp(-t * 13) * .7
def ban(f=1150): t = tt(.07); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 75) * .5
def drum(f=95): t = tt(.35); return np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * 40))) / SR) * np.exp(-t * 12) + flt(N(.35), 700, 'low') * np.exp(-t * 60) * .6
def bell(f, d=4.): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * k) for r, a, k, p in ((.5, .3, .6, 0), (1, 1, .9, 1), (1.19, .3, 1.5, 2), (1.5, .2, 2, 0), (2, .5, 2, 1), (2.74, .2, 4, 3))) * np.minimum(t / .002, 1) * np.minimum((d - t) / .3, 1) * .28
WALK = 'D5 1 E5 1 G5 1 E5 1 D5 1 B4 1 A4 2 B4 1 D5 1 E5 1 D5 1 B4 1 A4 1 G4 2 G4 1 A4 1 B4 1 D5 1 E5 1 G5 1 E5 2 D5 1 E5 1 D5 1 B4 1 A4 1 B4 1 G4 2'; BASS = 'G2 D3 C3 D3 G2 D3 D3 G2 G2 D3 C3 E3 G2 D3 D3 G2'.split()
def walk(a, b, q=.21, g=1., who='fpbk', tune=WALK, inst=dizi, up=1.):
    """The walking tune, cut to fit between a and b."""
    w = tune.split(); seq = list(zip(w[::2], map(int, w[1::2]))); t, i, prev = a, 0, None
    while t < b - .3 and 'f' in who:
        n, d = seq[i % len(seq)]; d_ = min(d * q, b - t); f = hz(n) * up; M.put(inst(f, d_ * .92, 1., prev), t, .38 * g, -.15, .3); prev = f; t += d * q; i += 1
    for k in range(int((b - a) / q)):
        t = a + k * q; bs = BASS[(k // 2) % 16]
        if 'b' in who and k % 2 == 0: M.put(pipa(hz(bs), .7, 1200), t, .42 * g, 0, .12)
        if 'p' in who and k % 2 == 1: [M.put(pipa(hz(bs) * m, .3), t + .006 * j, .16 * g, .3, .2) for j, m in enumerate((2, 3))]
        if 'k' in who: M.put(ban(1150 if k % 2 else 900), t, (.13 if k % 4 == 2 else .07) * g, .45, .15)
def slow(a, notes, q, inst=erhu, g=.42, pan=-.1, up=1.):
    p, prev = a, None
    w = notes.split()
    for n, d in zip(w[::2], map(float, w[1::2])):
        if n != '-': M.put(inst(hz(n) * up, d * q * .96, 1., prev), p, g, pan, .55); prev = hz(n) * up * 1.0
        p += d * q
    return p
def roll(a, b, g=.3):
    """Gongs in a hurry: the sound of somebody arriving on an opera stage."""
    t, k = a, 0
    while t < b: M.put(ban(1300), t, g * .5, .3); k % 2 == 0 and M.put(cymbal(), t, g * .5, -.2); k % 4 == 0 and M.put(gong(), t, g * .7, .1); k % 4 == 2 and M.put(drum(), t, g * .9); t += .11 + .05 * max(1 - (t - a) / .8, 0); k += 1
def hitgong(t, big=True, g=.6): M.put(gong(big), t, g, 0, .5); M.put(drum(70 if big else 110), t, g * .9, 0, .2); M.put(cymbal(), t, g * .5, -.2, .3)
def music():
    s = S['hook']; walk(s.start + .5, s.start + s.c(2) - .1, g=.8); hitgong(s.start + s.c(0, 1) + 1.5, False, .4); M.put(gong(), s.start + s.e(2) + .25, .45); s = S['title']; [(M.put(drum(80), s.start + .55 + .42 * k, .8), M.put(ban(), s.start + .55 + .42 * k, .3)) for k in range(5)]; roll(s.start + 2.7, s.start + 3.5, .34); hitgong(s.start + 3.55, True, .6)
    s = S['monkey']; q = s.start; slow(q + .2, 'D5 .5 E5 .5 G5 1', .42, dizi, .3); roll(q + s.c(0, 1) - .75, q + s.c(0, 1) + .1, .22); hitgong(q + s.c(0, 1) + .12, False, .6); [M.put(pipa(hz(n), .5), q + s.c(1) + .1 + .07 * k, .22, .2) for k, n in enumerate('G4 A4 B4 D5 E5 G5 A5 B5 D6 E6 G6'.split())]; M.put(gong(), q + s.c(1, 1), .4); walk(q + s.c(2), q + s.c(3) - .15, .24, .62, 'pbk'); M.put(gong(), q + s.c(3) + .45, .5); M.put(drum(), q + s.c(3) + .45, .5); roll(q + s.c(4), q + s.c(4, 1) - .1, .2); hitgong(q + s.c(4, 1) + .05, True, .6)
    s = S['palm']; q = s.start; [M.put(bell(hz(n)), q + t, .4, 0, .7) for n, t in (('G2', .3), ('D3', 2.4), ('G3', 4.6))]; roll(q + s.c(1), q + s.c(1) + 1.5, .2); hitgong(q + s.c(1) + 1.6, False, .4); walk(q + s.c(1) + 2.4, q + s.c(2) - .1, .2, .5, 'fbk'); slow(q + s.c(2) + .5, 'G5 .5 E5 .5 D5 .5 E5 .5 G5 1 A5 .5 G5 1.5', .26, dizi, .26, .3); M.put(bell(hz('G2')), q + s.c(3) - .1, .5, 0, .7); M.put(gong(), q + s.e(4) + .25, .4); hitgong(q + s.c(5) + .33, True, .8); slow(q + s.c(5) + 1.4, 'D5 1 B4 1 A4 1 G4 3', .5, erhu, .3)
    s = S['four']; q = s.start; walk(q + .2, q + s.c(1) - .2, .25, .7, 'fb'); slow(q + s.c(1), 'B4 1 D5 1 E5 2 D5 1 B4 1 A4 2', .42, erhu, .24); M.put(gong(), q + s.c(1, 1) + .7, .4); walk(q + s.c(2), q + s.c(3) - .1, .24, .7, 'bk'); slow(q + s.c(2) + .2, 'G3 1 G3 .5 A3 .5 G3 1 D3 1 E3 1 G3 2', .3, erhu, .34); hitgong(q + s.e(3) + .15, False, .5); M.put(pipa(hz('G2'), 1.4, 900), q + s.c(4), .5); M.put(pipa(hz('G2'), 1.4, 900), q + s.c(4) + 1.4, .5); M.put(gong(True), q + s.e(5) + .15, .4); [M.put(bell(hz(n)), q + s.c(6) + t, .28, 0, .7) for n, t in (('D4', .6), ('G4', 1.2), ('A4', 1.8))]
    s = S['why']; q = s.start; walk(q + .2, q + s.c(2) - .1, .22, .62, 'pbk'); [M.put(pipa(hz(n), .5), q + s.w(0, '一个') + .07 * k, .22, .2) for k, n in enumerate('G4 A4 B4 D5 E5 G5 A5 B5 D6 E6 G6'.split())]; M.put(gong(), q + s.e(1) + .1, .45); slow(q + s.c(3) - .1, 'D4 2 G4 1 A4 1 B4 3 A4 1 G4 2 E4 1 D4 5', .52, erhu, .36); walk(q + s.c(5) - .1, q + s.c(6), .21, .5, 'bk'); hitgong(q + s.e(6) + .1, False, .5)
    s = S['bones']; q = s.start; slow(q + .3, 'E4 2 F4 1 E4 3 B3 2', .42, erhu, .30)
    for i in (1, 2, 3): h = q + (s.c(i, 1) + .25 if i < 3 else s.c(4) - .55); slow(q + s.c(i), ('E5 1 G5 1 E5 2', 'E4 1 G4 1 E4 2', 'E3 1 G3 1 E3 2')[i - 1], .3, dizi if i == 1 else erhu, .26); [M.put(ban(900 + 90 * k), h - .8 + .8 * (k / 10) ** .7, .25, .2) for k in range(10)]; hitgong(h, True, .6)
    [M.put(pipa(hz(n), .8), q + s.c(4, 1) + .3 * k + .3, .4) for k, n in enumerate(('E4', 'E4', 'E4'))]; t = q + s.c(5); [M.put(ban(700 + 40 * (k % 3)), t + .12 * k, .22, .3) for k in range(int((s.w(5, '把') - s.c(5)) / .12))]; slow(q + s.w(5, '把') + .1, 'E5 1 D5 1 B4 1 A4 1 G4 1 E4 4', .3, erhu, .36); M.put(gong(True), q + s.e(6) + .1, .35); walk(q + s.c(7), q + s.dur - .3, .24, .6, 'fbk')
    s = S['fan']; q = s.start; [M.put(drum(80), q + .3 + .42 * k, .45) for k in range(int((s.c(1) - .6) / .42))]; slow(q + .3, 'E4 1 G4 1 A4 2 B4 1 A4 1 G4 2', .42, erhu, .30); walk(q + s.c(1), q + s.c(2) - .1, .2, .6, 'pbk'); hitgong(q + s.w(2, '扇了') + .02, True, .6); [M.put(pipa(hz(n), .4), q + s.c(2, 1) + .08 * k, .22, .2) for k, n in enumerate('G6 E6 D6 B5 A5 G5 E5 D5 B4 A4 G4 E4 D4'.split())]; hitgong(q + s.e(2) + .1, False, .5); walk(q + s.c(3), q + s.c(3, 1) - .1, .2, .7, 'fbk'); hitgong(q + s.w(3, '假'), True, .65); walk(q + s.c(4), q + s.c(5) - .15, .18, .8, 'fpbk'); roll(q + s.c(5), q + s.c(5, 1) - .5, .34); hitgong(q + s.c(5, 1) - .42, True, .8); slow(q + s.c(5, 1) + .2, 'G5 1 E5 1 D5 2', .3, dizi, .3)
    s = S['road']; q = s.start; walk(q + .1, q + s.c(1) - .1, .19, .9); walk(q + s.c(1), q + s.c(1, 1) - .1, .21, .6, 'bk'); [M.put(bell(hz(n)), q + s.c(1, 1) + .3 * k, .22, 0, .6) for k, n in enumerate(('D4', 'G4', 'B4', 'D5'))]; hitgong(q + s.w(2, '打'), False, .6); walk(q + s.c(3) - .5, q + s.dur - .9, .32, .5, 'fb', inst=erhu)
    s = S['temple']; q = s.start; [M.put(bell(hz(n), 5.), q + t, .42, 0, .8) for n, t in (('G2', .1), ('D3', .9), ('G3', 1.7), ('B3', 2.5), ('D4', 3.3))]; walk(q + s.c(1), q + s.c(1, 1) - .1, .24, .5, 'pb'); M.put(gong(), q + s.e(2) + .12, .4); walk(q + s.c(3), q + s.c(3, 1) - .5, .21, .7, 'fbk'); M.put(bell(hz('G2'), 5.), q + s.c(3, 1) + .1, .4, 0, .8); [M.put(bell(hz(n), 5.), q + s.c(4) + t, .28, 0, .8) for n, t in (('G3', .4), ('A3', 2.0), ('B3', 3.6), ('D4', 5.0))]; slow(q + s.c(5), 'D5 2 E5 1 G5 3 E5 1 D5 1 B4 3', .4, dizi, .22)
    s = S['count']; q = s.start; walk(q, q + s.c(0, 1) - .1, .19, .85); [M.put(bell(hz(n)), q + s.c(0, 1) + .5 * k, .22, 0, .6) for k, n in enumerate(('G4', 'B4', 'D5', 'E5'))]; [M.put(pipa(hz('D4'), .5), q + s.w(1, w), .4) for w in ('七十八', '七十九', '八十')]; M.put(gong(), q + s.e(2) + .1, .4); hitgong(q + s.e(4) + 1.0, False, .4); [M.put(dizi(hz('G6') * 2 ** (-k / 6), .07), q + s.e(4) + 1.05 + .055 * k, .28) for k in range(16)]
    s = S['turtle']; q = s.start; hitgong(q + .08, True, .6); slow(q + 1.2, 'G4 1 A4 1 B4 2 D5 1 B4 1 A4 2 G4 1 E4 1 D4 3 E4 1 G4 2 A4 1 B4 2 A4 1 G4 3', .52, erhu, .30); M.put(gong(True), q + s.e(3) + .2, .45); hitgong(q + s.c(4) + .05, True, .75); walk(q + s.c(5), q + s.dur - .3, .25, .55, 'fpb')
    s = S['band']; q = s.start; roll(q + .1, q + .9, .25); [M.put(bell(hz(n), 5.), q + s.w(0, w), .4, 0, .8) for n, w in (('G3', '唐'), ('D4', '猴'))]; walk(q + s.c(1), q + s.c(2) - .15, .22, .7, 'fpbk'); M.put(gong(), q + s.e(2) + .15, .45); slow(q + s.c(3), 'D4 1 G4 2 A4 1 B4 3 A4 1 G4 1 E4 1 D4 3', .52, erhu, .34); t = q + s.c(6); M.put(bell(hz('G3'), 5.), t, .3, 0, .9); slow(t + .5, 'D5 3 B4 1 A4 1 G4 2 A4 1 B4 4', .5, erhu, .34); slow(t + 2.0, 'G5 4 D5 4', .5, dizi, .10, .3)
    s = S['real']; q = s.start; slow(q + .4, 'G4 2 A4 1 D5 3 B4 1 A4 1 G4 1 E4 1 D4 5', .56, dizi, .26); s = S['end']; q = s.start; walk(q, q + s.c(1) - .1, .25, .5, 'bk'); M.put(bell(hz('G3'), 5.), q + s.c(1), .4, 0, .8); hitgong(q + s.e(2) + .25, True, .6); s = S['credit']; walk(s.start, s.end - 1.3, .21, .95); hitgong(s.end - 1.25, True, .6)
def sounds():
    def knock(t, f=240, g=.5, p=0.): q = tt(.2); F.put((np.sin(2 * np.pi * f * q) + .6 * np.sin(2 * np.pi * f * 2.31 * q)) * np.exp(-q * 40) + flt(N(.2), (600, 3000), 'band') * np.exp(-q * 110) * .5, t, g, p, .2)
    def whoosh(t, d=.3, g=.4, lo=300, hi=2600): q = tt(d); F.put(flt(N(d)[:len(q)], (lo, hi), 'band') * np.sin(np.pi * q / d) ** 2, t, g, 0, .3)
    def clop(a, b, r=6.): [knock(t, 420 if k % 2 else 340, .10, -.1) for k, t in enumerate(np.arange(a, b, 1 / r))]
    def splash(t, g=.8): q = tt(1.2); F.put(flt(N(1.2), (300, 3800), 'band') * np.minimum(q / .02, 1) * np.exp(-q * 4.5) + flt(N(1.2), 220, 'low') * np.exp(-q * 12) * 2.4, t, g, 0, .5)
    def bed(a, b, lo, hi, g, w=.0): n = int((b - a) * SR); q = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (lo, hi), 'band') * (1 - w + w * np.sin(2 * np.pi * .28 * q) ** 2) * np.minimum(np.minimum(q / .3, 1), np.minimum((b - a - q) / .3, 1)), a, g, 0, .1)
    at = lambda k, *c: S[k].start + S[k].c(*c)
    clop(.6, S['hook'].end); clop(at('why', 5), S['why'].end); clop(S['road'].start, at('road', 1), 9); clop(at('road', 3) - .5, S['road'].end, 4); clop(S['credit'].start, S['credit'].end - 1.5); None
    t = at('monkey', 0, 1); [knock(t - .7 + .1 * k, 180 + 20 * k, .3) for k in range(8)]; q = tt(.5); F.put(flt(N(.5), 1800, 'low') * np.exp(-q * 9) * 1.4, t + .12, .9, 0, .4); whoosh(at('monkey', 1), 1.6, .3); whoosh(at('monkey', 4), .5, .4); whoosh(at('palm', 1), 1.5, .35); [whoosh(at('palm', 1, 1) + .28 * k, .16, .16, 1500, 5000) for k in range(8)]; bed(at('palm', 2) + 1.0, at('palm', 2) + 2.6, 1800, 6000, .10); q = tt(1.6); F.put(flt(N(1.6), 260, 'low', 3) * 4 * np.exp(-q * 2.6), at('palm', 5) + .3, 1.0, 0, .4)
    whoosh(at('four', 4, 1) - .2, 1.2, .35); whoosh(S['why'].start + S['why'].w(0, '一个'), 1.0, .3); s = S['bones']
    for i in (1, 2, 3): h = s.start + (s.c(i, 1) + .25 if i < 3 else s.c(4) - .55); whoosh(h - .3, .32, .5); knock(h, 150, 1.0)
    whoosh(at('bones', 6), 1.2, .3); bed(S['fan'].start, at('fan', 1), 120, 900, .16, .6); f = S['fan']; whoosh(f.start + f.w(2, '扇了') - .1, .9, 1.0, 200, 3000); bed(at('fan', 2, 1), at('fan', 3), 250, 1800, .16, .5); [knock(at('fan', 3) + 1.8 + .13 * k, 500, .10, .1) for k in range(12)]; bed(at('fan', 3, 1), at('fan', 4), 120, 1200, .22, .7); r = S['road']; h = r.start + r.w(2, '打'); whoosh(h - .3, .3, .5); knock(h, 150, 1.0); whoosh(at('road', 1, 1) + .4, 1.6, .25)
    c = S['count']; bed(c.start, at('count', 0, 1), 250, 1200, .07, .5); [F.put(ban(1700 + 60 * (k % 5)), at('count', 0, 1) + .11 * k + R.uniform(0, .03), .14, .3) for k in range(int((c.c(2) - c.c(0, 1)) / .11))]; [F.put(ban(2100), at('count', 3) + .012 * 3 * k, .07, .3) for k in range(27)]; q = tt(.12); F.put(np.sin(2 * np.pi * np.cumsum(300 + 900 * q / .12) / SR) * np.exp(-q * 25), c.start + c.e(4) - .1, .5, 0, .3)
    u = S['turtle']; splash(u.start + .05, .5); bed(u.start, u.start + u.c(4), 200, 900, .055, .8); splash(u.start + u.e(3) + .6, 1.0); [knock(S['title'].start + .55 + .42 * k, 130, .5) for k in range(5)]; knock(at('turtle', 4), 110, .9); bed(S['real'].start, S['real'].end, 180, 700, .07, .8); [F.put(flt(N(.1), (500, 2500), 'band') * np.exp(-tt(.1) * 45), t, .06) for t in np.arange(S['real'].start + .4, S['real'].end - .4, math.pi / 4.6)]; [F.put(flt(N(.07), (400, 2000), 'band') * np.sin(np.pi * tt(.07) / .07), at('band', 1, 1) + 1.2 + .13 * k, .22) for k in range(14)]
if __name__ == '__main__':
    music(); sounds(); t = tt(1.5); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 4.4) * np.minimum(t / .006, 1), (220, 5600), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .7), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .5 * np.tanh(m / .5); fx *= .020 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

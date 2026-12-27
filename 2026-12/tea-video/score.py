"""Two musics for one leaf: plucked strings and a flute for the road, a harpsichord and a squeezebox for the sea, and porcelain that rings: python score.py -> build/mix.wav"""
import subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; R = np.random.default_rng(9)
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
def string(f, d=2.2, bright=3200, keep=.9965, body=(180, 700)):
    p = SR / f; n = int(p - .5); a = np.zeros(n + 2); a[0] = 1; a[n] = a[n + 1] = -keep / 2; m = int((d + .1) * SR * (n + .5) / p) + 9; x = np.zeros(m); x[:n] = np.random.default_rng(n).uniform(-1, 1, n); x = flt(x, bright, 'low'); x[:n] -= x[:n].mean(); y = lfilter([1], a, x); t = tt(d); y = np.interp(np.arange(len(t)) * (n + .5) / p, np.arange(m), y); y = y + .7 * flt(y, body, 'band', 1); return y / (np.abs(y).max() + 1e-9) * np.minimum((d - t) / .1, 1) * np.minimum(t / .001, 1)
zheng = lambda f, d=2.4: string(f, d, 3400, .9972); harpsi = lambda f, d=1.4: string(f, d, 9000, .9945, (900, 3200)) * .8 + np.r_[string(f * 2, d, 9000, .992, (900, 3200))] * .3
def flute(f, d, v=1., slide=None):
    n = int((d + .12) * SR); t = np.arange(n) / SR; vib = np.minimum(np.maximum(t - .25, 0) / .4, 1) * .007 * np.sin(2 * np.pi * 4.8 * t); ph = 2 * np.pi * np.cumsum(f * (1 + vib) * (1 + ((slide or f * .98) / f - 1) * np.exp(-t / .05))) / SR; env = np.minimum(t / .07, 1) * np.minimum(np.maximum(d + .12 - t, 0) / .16, 1); return (np.sin(ph) + .22 * np.sin(2 * ph) + .08 * np.sin(3 * ph) + flt(R.normal(0, 1, n), (max(f * .9, 300), min(f * 3, 9000)), 'band') * .16) * env * v * .26
def erhu(f, d, v=1., slide=None):
    n = int((d + .14) * SR); t = np.arange(n) / SR; vib = .008 * np.sin(2 * np.pi * 5.2 * t + R.random() * 6) * np.minimum(t / .4, 1); ph = 2 * np.pi * np.cumsum(f * (1 + vib) * (1 + ((slide or f * .97) / f - 1) * np.exp(-t / .07))) / SR; x = sum(np.sin(k * ph) / k ** .8 * (.12 + 1.2 * np.exp(-((f * k - 900) / 330) ** 2) + np.exp(-((f * k - 1500) / 380) ** 2) + .6 * np.exp(-((f * k - 420) / 220) ** 2)) for k in range(1, 18) if f * k < 9000); return (x + flt(R.normal(0, 1, n), (1500, 6000), 'band') * .06) * np.minimum(t / .10, 1) ** 1.2 * np.minimum(np.maximum(d + .14 - t, 0) / .18, 1) * v * .24
def squeeze(f, d, v=1., slide=None):
    n = int((d + .06) * SR); t = np.arange(n) / SR; x = sum(a * sum(np.sin(2 * np.pi * f * det * k * t + k) / k ** .9 * (1 + .5 * (k % 2)) for k in range(1, 14) if f * k < 8000) for det, a in ((1, 1), (1.006, .7))); return flt(x, 3200, 'low') * np.minimum(t / .035, 1) * np.minimum(np.maximum(d + .06 - t, 0) / .07, 1) * v * .075
@lru_cache(None)
def bowl(f, d=3.): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t * k) for r, a, k, p in ((1, 1, 2.2, 0), (2.32, .55, 3.6, 1), (4.25, .35, 6., 2), (6.63, .2, 10, 0), (9.38, .10, 16, 1))) * np.minimum(t / .0008, 1) * .4
def drone(fs, a, b, g=.2):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = sum(sum(np.sin(2 * np.pi * f * det * k * t + k * 1.7) / k ** 1.5 for k in range(1, 9)) for f in fs for det in (1, 1.003, .9975)); M.put(flt(x, 900, 'low') * np.minimum(t / 1.8, 1) * np.minimum((b - a - t) / 2.0, 1) * (.85 + .15 * np.sin(2 * np.pi * .13 * t)), a, g * .10, 0, .5)
def tune(a, notes, q, inst, g=.4, pan=0., send=.4, up=1.):
    p, prev, w = a, None, notes.split()
    for n, d in zip(w[::2], map(float, w[1::2])):
        if n != '-': f = hz(n) * up; M.put(inst(f, d * q * .95, 1., prev) if inst in (flute, erhu, squeeze) else inst(f), p, g, pan, send); prev = f
        p += d * q
    return p
LAND = 'D4 1 G4 1 A4 1 C5 1 D5 3 C5 1 A4 2 G4 1 A4 1 F4 3 D4 1 F4 1 G4 1 A4 2 C5 1 A4 1 G4 4'; ROAD = [('D3', 'A3', 'D4'), ('D3', 'A3', 'F4'), ('F3', 'C4', 'A4'), ('G3', 'D4', 'A4'), ('D3', 'A3', 'F4'), ('G3', 'D4', 'G4'), ('C3', 'G3', 'D4')]
def road(a, b, q=.36, g=1., lead=flute, tune_=LAND, pan=-.2):
    """The road: a plucked pattern that keeps walking, and a tune over it."""
    k = 0
    while a + k * 2 * q < b - .2: c = ROAD[k // 2 % 7]; [M.put(zheng(hz(n)), a + k * 2 * q + j * q * (2 / 3 if k % 2 else 1), .30 * g * (1.1 if j == 0 else .8), .25 - .15 * j, .3) for j, n in enumerate(c if k % 2 else c[:2])]; k += 1
    if lead:
        p, i, w, prev = a + 4 * q, 0, tune_.split(), None
        while p < b - .5: n, d = w[2 * i % len(w)], float(w[(2 * i + 1) % len(w)]); d_ = min(d * q, b - p); M.put(lead(hz(n), d_ * .95, 1., prev), p, .34 * g, pan, .5); prev = hz(n); p += d * q; i += 1
SEA = [('G', 'B4 1 D5 1 G5 1'), ('D', 'F#5 2 E5 1'), ('C', 'E5 1 D5 1 C5 1'), ('G', 'B4 3'), ('Em', 'G4 1 B4 1 E5 1'), ('A', 'C#5 2 D5 1'), ('D', 'D5 1 C5 1 A4 1'), ('G', 'G4 3')]; CH = dict(G=('G2', 'B3', 'D4'), D=('D3', 'A3', 'F#4'), C=('C3', 'G3', 'E4'), Em=('E3', 'G3', 'B3'), A=('A2', 'A3', 'E4'))
def sea(a, b, q=.25, g=1., lead=squeeze):
    """The sea: a jig for a harpsichord, with a squeezebox on deck."""
    k = 0
    while a + k * 3 * q < b - .3:
        c, tn = SEA[k % 8]; t = a + k * 3 * q; lo, x, y = CH[c]; M.put(harpsi(hz(lo)), t, .26 * g, -.1, .2); [M.put(harpsi(hz(n), .6), t + j * q, .13 * g, .2, .2) for j in (1, 2) for n in (x, y)]; p = t; w = tn.split()
        for n, d in zip(w[::2], map(float, w[1::2])):
            if p < b - .2: M.put(harpsi(hz(n)), p, .22 * g, .1, .25); lead and M.put(lead(hz(n), d * q * .9), p, .34 * g, -.25, .3)
            p += d * q
        k += 1
def music():
    c = lambda k, *a: S[k].start + S[k].c(*a); s = S['hook']; road(s.start + .4, c('hook', 1) - .1, .40, .8, None); tune(c('hook', 1), 'G4 1 D5 1', .3, harpsi, .4, -.4); tune(c('hook', 1, 1), 'D4 1 A4 1', .3, zheng, .45, .4); road(c('hook', 2), s.end - .2, .36, .7); s = S['title']; [M.put(zheng(hz(n)), s.start + .2 + .09 * i, .34, -.4 + .1 * i, .5) for i, n in enumerate('D3 A3 D4 F4 G4 A4 C5 D5'.split())]; [M.put(harpsi(hz(n)), s.start + 1.5 + .10 * i, .24, .3 - .1 * i, .4) for i, n in enumerate('G3 B3 D4 G4 B4 D5 G5'.split())]; tune(s.start + 2.6, 'D5 1 C5 1 A4 1 G4 3', .30, flute, .34)
    s = S['leaf']; road(s.start + .2, c('leaf', 1, 1) - .5, .42, .75); M.put(bowl(hz('D6')), c('leaf', 1, 1) + .75, .3, .1, .7); tune(c('leaf', 2), 'D4 1 F4 1 G4 1 A4 1 - 1 D5 .5 D5 1', .36, zheng, .34); s = S['luyu']; road(s.start + .2, s.start + s.w(0, 'ran') - .4, .40, .7); u = s.start + s.w(0, 'ran') - .3; [M.put(zheng(hz(n), .8), u + .16 * i, .34, -.3 + .04 * i, .25) for i, n in enumerate('D5 A4 D5 F5 G5 F5 D5 C5 D5 A4 C5 D5 G5 A5'.split())]; road(c('luyu', 1), c('luyu', 2) - .2, .40, .6, None); [M.put(zheng(hz(n), .7), s.start + s.w(2, w) + .45, .4, 0, .3) for w, n in (('onion', 'A4'), ('ginger', 'G4'), ('dates', 'F4'), ('orange', 'D4'))]; tune(s.start + s.w(2, 'ditchwater') + .1, 'G#3 1 G3 3', .3, zheng, .5); tune(c('luyu', 3) + .2, 'D5 .5 D5 .5 C5 .5 A4 .5 G4 1 D4 1 - 1 D4 1', .30, zheng, .36)
    s = S['horses']; road(s.start + .2, s.end - .3, .26, .9); s = S['words']; road(s.start + .2, c('words', 1) - .3, .32, .8); a = c('words', 1, 1); tune(c('words', 1), 'G4 1 B4 1 D5 2', .26, harpsi, .3); sea(a, c('words', 2) - .2, .24, .8); tune(c('words', 2), 'D4 1 A4 1', .3, zheng, .5, .3); tune(s.start + s.w(2, 'Te'), 'G4 1 D5 1', .3, harpsi, .45, -.3); sea(c('words', 3), c('words', 4) - .2, .27, .6); tune(c('words', 4) + .1, 'D4 1 A4 1 G4 .5 D5 .5 G5 1', .32, zheng, .34)
    s = S['london']; sea(s.start + .2, c('london', 2) - .15, .25, .85); [M.put(harpsi(hz(n)), s.start + s.w(2, 'hundred') - .5 + .06 * i, .26, 0, .3) for i, n in enumerate('G3 A3 B3 C4 D4 E4 F#4 G4 A4 B4 C5 D5 E5 F#5 G5'.split())]; [M.put(harpsi(hz(n), .5), c('london', 3) + .33 * i, .24, .2, .2) for i, n in enumerate('E3 - B3 - G3 - B3 E3 - B3 - F#3 - B3 E3 - B3 - G3'.split()) if n != '-']; sea(c('london', 4), s.end - .3, .22, .9)
    s = S['opium']; drone((hz('D2'), hz('A2')), s.start, s.end - .3, 1.); tune(s.start + 3.0, 'D4 4 F4 2 E4 2 D4 5 - 2 A3 3 C4 2 D4 6 - 2 F4 3 G4 2 A4 5 G4 2 F4 2 D4 6', .52, erhu, .30, -.1, .6); M.put(bowl(hz('D5'), 4.), c('opium', 5) + .2, .34, 0, .8)
    s = S['fortune']; road(s.start + .5, c('fortune', 1) - .2, .38, .5, None); [M.put(zheng(hz(n), .7), c('fortune', 1) + .24 * i, .34, .2 - .1 * (i % 3), .25) for i, n in enumerate('D4 - F4 - G4 G#4 A4 - D4 - C4 - D4 - - - D4 - F4 - G4 G#4 A4 - C5 A4 G4 F4 D4'.split()) if n != '-']; tune(c('fortune', 2), 'A4 2 G4 1 F4 2 D4 1 C4 2 D4 4', .42, flute, .32); s = S['assam']; road(s.start + .2, c('assam', 1) - .1, .34, .85); tune(c('assam', 1) + 1.9, 'D5 1 A4 1 D4 2', .3, zheng, .4)
    s = S['bag']; sea(s.start + .2, c('bag', 0, 1) - .1, .23, .7, None); [M.put(harpsi(hz(n), .5), c('bag', 0, 1) + .36 * i, .24, .2, .2) for i, n in enumerate('G3 B3 D4 B3 A3 C4 D4 F#4 G3 B3 D4 G4'.split()) if c('bag', 0, 1) + .36 * i < c('bag', 1) - .5]; M.put(bowl(hz('G5')), c('bag', 1) - .35, .3, 0, .6); tune(c('bag', 1), 'D4 1 A4 1', .3, zheng, .4, -.4); tune(s.start + s.w(1, 'second'), 'G4 1 D5 1', .3, harpsi, .4, .4)
    s = S['end']; road(s.start + .2, c('end', 0, 1) - .1, .36, .85); a = c('end', 0, 1); [M.put(harpsi(hz(n)), a + .24 * i, .22, .1, .3) for i, n in enumerate('G3 D4 B4 G3 D4 D5 C3 G4 E5 D3 A3 F#4'.split()) if a + .24 * i < c('end', 1) - .2]; a = c('end', 1); road(a, c('end', 2) + .4, .42, .7); [M.put(harpsi(hz(n)), a + .84 * i + .42, .13, .3, .4) for i, n in enumerate('A4 D5 C5 A4 G4 F4 A4 D5'.split()) if a + .84 * i < c('end', 2)]; M.put(harpsi(hz('G4')), c('end', 2) + 1.7, .3, -.4, .6); M.put(zheng(hz('D4')), c('end', 2) + 2.3, .36, .4, .6); s = S['credit']; road(s.start + .1, s.end - 1.6, .32, .8); [M.put(zheng(hz(n), 3.), s.end - 1.6 + .05 * i, .3, 0, .5) for i, n in enumerate(('D3', 'A3', 'D4', 'G4', 'A4'))]
def sounds():
    for a, fn, s in beats()[1:]:      # the vase turns on its stand, and settles
        q = tt(TURN + .1); quiet = .5 if s.id == 'opium' else 1.; F.put(flt(N(TURN + .1)[:len(q)], (140, 900), 'band') * np.sin(np.pi * q / (TURN + .1)) ** 1.5 * (.8 + .2 * np.sin(2 * np.pi * 17 * q)), a, .20 * quiet, 0, .15); F.put(bowl(1250 + 170 * (int(a * 10) % 4), 1.2), a + TURN - .02, .075 * quiet, .2, .4)
    def bed(a, b, lo, hi, g, w=.8): n = int((b - a) * SR); q = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (lo, hi), 'band') * (1 - w + w * np.sin(2 * np.pi * .19 * q + 1) ** 2) * np.minimum(np.minimum(q / .6, 1), np.minimum((b - a - q) / .6, 1)), a, g, 0, .1)
    def bubble_(a, b, g=.10): [F.put(np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * tt(.05) / .05)) / SR) * np.exp(-tt(.05) * 60), t, g, R.uniform(-.3, .3), .2) for t in np.arange(a, b, .07) for f in (R.uniform(260, 620),) if R.random() < .7]
    def knock(t, f=240, g=.4, p=0.): q = tt(.2); F.put((np.sin(2 * np.pi * f * q) + .6 * np.sin(2 * np.pi * f * 2.31 * q)) * np.exp(-q * 40) + flt(N(.2), (600, 3000), 'band') * np.exp(-q * 110) * .5, t, g, p, .2)
    c = lambda k, *a: S[k].start + S[k].c(*a); bubble_(c('leaf', 1), S['leaf'].end - .3); bubble_(c('luyu', 2) + .5, c('luyu', 3) - .3, .12); bed(S['words'].start + S['words'].c(1, 1), S['words'].end, 200, 900, .07); bed(c('london', 1), c('london', 2), 200, 900, .10); bed(c('london', 4), S['london'].end, 200, 1100, .13); [F.put(flt(N(.6), (300, 3500), 'band') * np.exp(-tt(.6) * 7) + flt(N(.6), 200, 'low') * np.exp(-tt(.6) * 12) * 2, c('london', 4) + 1.0 + .62 * i, .28, .3, .3) for i in range(5)]; bed(c('opium', 3, 1), c('opium', 4), 150, 700, .14); bed(c('end', 0, 1), c('end', 1), 200, 900, .10); bed(c('fortune', 2), S['fortune'].end, 200, 900, .07)
    s = S['horses']; [knock(c('horses', 1) + .3 + .92 * i, 130, .5) for i in range(int((s.c(1, 1) - s.c(1)) / .92))]; h = s.start + s.w(1, 'exchanged'); [knock(t, 420 if k % 3 else 340, .13, .3 * math.sin(k)) for k, t in enumerate(np.arange(h, s.end - .2, .11))]; s = S['luyu']; [bubble_(s.start + s.w(2, w) + .75, s.start + s.w(2, w) + .95, .3) for w in ('onion', 'ginger', 'dates', 'orange')]; q = tt(2.6); a = c('end', 1) + .3; F.put((np.sin(2 * np.pi * np.cumsum(1500 + 900 * np.minimum(q / 1.6, 1)) / SR) * .5 + flt(N(2.6), (1800, 5200), 'band')) * np.minimum(q / 1.4, 1) ** 2 * np.minimum((2.6 - q) / .5, 1), a, .06, -.2, .3); bed(a, S['end'].end - 1, 2500, 7000, .02, .2)
if __name__ == '__main__':
    music(); sounds(); t = tt(1.8); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.8) * np.minimum(t / .008, 1), (200, 5400), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .8), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.4); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .016 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

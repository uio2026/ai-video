"""Music that sinks: python score.py -> build/mix.wav

The whole tuning drops by a semitone for every kilometre, eleven in all, and climbs back in eight seconds. The duck has a tune of his own.
Whoever makes light down there also makes a sound."""
import subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
from dive import *
from dive import _y
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}; R = np.random.default_rng(5)
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x); N = lambda d: R.normal(0, 1, int(d * SR))
class Bus:
    def __init__(s): s.dry, s.wet = np.zeros((2, L)), np.zeros((2, L))
    def put(s, x, t, g=1., pan=0., send=.25):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
M, F = Bus(), Bus()

sink = lambda t: 2 ** (-depth(t) / 12000)
@lru_cache(None)
def _toy(f, d=1.6): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 4) + .5 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) + .25 * np.sin(2 * np.pi * f * 6.2 * t) * np.exp(-t * 18)) * np.minimum(t / .001, 1) * .4
@lru_cache(None)
def _harp(f, d=3.): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 * np.exp(-t * (1.1 + .8 * k)) for k in range(1, 9)) * np.minimum(t / .003, 1) * np.minimum((d - t) / .2, 1) * .42
@lru_cache(None)
def _bell(f, d=4.5): t = tt(d); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in ((1, 1, .9), (1.003, .6, 1.), (2.01, .4, 1.8), (3.02, .18, 3.), (4.9, .1, 6))) * np.minimum(t / .004, 1) * np.minimum((d - t) / .3, 1) * .30
q_ = lambda f: round(f, 1)
def pad(f, d, v=1., bright=1.): t = tt(d); return sum(np.sin(2 * np.pi * f * k * det * t + k * 2 + 5 * det) / k ** (1.6 / bright) for k in range(1, 7) for det in (.997, 1., 1.0035)) * np.minimum(t / min(1.6, d / 3), 1) * np.minimum((d - t) / min(2.0, d / 3), 1) * v * .12
def flute(f, d, v=1.): n = int((d + .12) * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 4.8 * t) * np.minimum(t / .3, 1))) / SR; return (np.sin(ph) + .22 * np.sin(2 * ph) + .06 * np.sin(3 * ph) + flt(R.normal(0, 1, n), (max(f, 300), f * 3 + 900), 'band') * .05) * np.minimum(t / .07, 1) * np.minimum(np.maximum(d + .12 - t, 0) / .12, 1) * v * .34
def play(s_, a, q, inst, g=.3, pan=0., until=1e9, long=.95, send=.4):
    t = a
    for n, d in zip(s_.split()[::2], map(float, s_.split()[1::2])):
        if n != '-' and t < until - .1: f = q_(hz(n) * sink(t)); M.put(inst(f, d * q * long) if inst in (flute, pad) else inst(f), t, g, pan, send)
        t += d * q
    return t
DUCK = 'G4 1 C5 1 E5 1 D5 1 C5 2 G4 2 A4 1 C5 1 A4 1 F4 1 G4 4 G4 1 C5 1 E5 1 G5 1 F5 2 E5 2 D5 1 E5 1 D5 1 B4 1 C5 4'; OOM = 'C3 1 G3 1 E3 1 G3 1 C3 1 G3 1 E3 1 G3 1 F3 1 A3 1 C3 1 A3 1 C3 1 G3 1 E3 1 G3 1 C3 1 G3 1 E3 1 G3 1 A3 1 C4 1 A3 1 C4 1 G3 1 B3 1 D4 1 B3 1 C3 1 G3 1 C3 2'
def chords(L, a, b, g=.2, inst=pad, bright=1.):
    d = (b - a) / len(L)
    for i, ch in enumerate(L): t = a + d * i; [M.put(pad(q_(hz(n) * sink(t + d / 2)), d + 1.4, 1., bright), t, g / len(ch.split()) ** .5, -.5 + j / max(len(ch.split()) - 1, 1), .5) for j, n in enumerate(ch.split())]
def music():
    s = b0('duck'); play(DUCK, s + .5, .30, _toy, .34, .15, e('duck', 2)); play(OOM, s + .5, .30, _harp, .20, -.2, e('duck', 2), send=.2); k = e('duck', 2) + .2
    chords(['C3 G3 E4 B4', 'A2 E3 C4 G4'], k, b0('sun') + .5, .34); [M.put(_harp(q_(hz(n) * sink(k + .12 * i))), k + .5 + .12 * i, .22, -.6 + .08 * i, .6) for i, n in enumerate('C6 B5 G5 E5 D5 B4 G4 E4 D4 B3 G3 E3 C3'.split())]; play('G4 2 C5 2 E5 2 D5 6', k + 2.0, .32, flute, .26, .1)
    a, b = b0('sun') + .4, b0('dusk'); chords(['F3 C4 E4 A4', 'C3 G3 E4 B4', 'A2 E3 C4 G4', 'F3 C4 E4 G4', 'D3 A3 F4 C5'], a, b, .28); [M.put(_harp(q_(hz(n) * sink(a + .29 * i))), a + .29 * i, .13 + .05 * (i % 4 == 0), .7 * sin(i * .9), .5) for i, n in enumerate(('F4 C5 A4 E5 C5 A5 E5 C5 G4 C5 B4 E5 C5 G5 E5 B4 A4 E5 C5 G5 E5 A5 G5 E5 ' * 3).split()) if a + .29 * i < b - .2]
    a, b = b0('dusk'), b0('dark'); chords(['A2 E3 C4 B4', 'F2 C3 A3 E4', 'D3 A3 E4 F4', 'E3 B3 D4 G4', 'A2 E3 C4 G4', 'F2 C3 A3 B3'], a, b, .28); play('E5 3 C5 2 D5 1 B4 6 A4 2 C5 2 E5 2 D5 6 F5 3 E5 2 C5 1 A4 6 B4 6', a + .8, .42, flute, .17, -.2, c('dusk', 2)); T0 = c('dusk', 2) - .2      # the migration: everybody goes up
    for i in range(110): t = T0 + .155 * i; n = 'A3 C4 E4 G4 A4 C5 E5 G5 A5 C6 E6'.split()[(i * 3 + i // 5) % 11]; t < b - 1.2 and M.put(_harp(q_(hz(n) * sink(t) * 2 ** ((t - T0) / 40.))), t, .11 * min(1, i / 12) * min(1, (b - 1.2 - t) / 3), .8 * sin(i * 1.3), .7)
    k = c('dark', 1); chords(['C#4 G#4 D#5', 'A3 E4 B4 C#5'], k - .1, c('dark', 3) - 1.5, .22, bright=.8); g = r_(12); [M.put(_bell(q_(hz(n) * sink(k))), k + .05 + .36 * i + g.uniform(0, .12), .22 * g.uniform(.6, 1), g.uniform(-.8, .8), .9) for i, n in enumerate('C#6 G#5 D#6 B5 E6 G#6 C#6 F#5 D#6 B6 G#5 E6 C#6 A5 E6 B5 G#6 C#7 D#6 E6'.split()) if k + .36 * i < c('dark', 3) - 1.6]
    f0 = w('dark', 2, 'friend') - .2; [M.put(flute(q_(hz(n) * sink(f0)), .16), f0 + .3 + .604 * i, .24, -.5 if i % 2 == 0 else .5, .7) for i, n in enumerate(('E5', 'G#5') * 3)]; a = c('dark', 3) - 1.4; sn = c('dark', 4) - .55; [M.put(_toy(q_(hz(n) * sink(a))), a + .30 * i, .24, .25, .7) for i, n in enumerate('E5 G#5 B5 G#5 E5 G#5 B5 C#6 B5 G#5 E5 F#5 G#5 F#5'.split()) if a + .30 * i < sn - .5]; M.put(pad(q_(hz('E2') * sink(sn)), sn - a - .9, 1., .8), a + .9, .22, 0, .4); o = w('dark', 4, 'once'); [M.put(_toy(q_(hz(n) * sink(o))), o + .25 + .2 * i, .24, .25, .7) for i, n in enumerate(('E5', 'G#5', 'B5'))]
    k = c('dark', 5) - .6; chords(['A1 E2 A2 C#3', 'F#1 C#2 F#2 A2 E3'], k, b0('snow') + .6, .50, bright=1.2); a, b = b0('snow'), b0('floor') + .5; chords(['D3 A3 E4 F#4', 'B2 F#3 D4 A4'], a, b, .20, bright=.7); g = r_(5); t = a + .3
    while t < b0('floor') + 3: M.put(_bell(q_(hz(('D6', 'E6', 'F#6', 'A6', 'B6', 'D7', 'A5')[g.integers(0, 7)]) * sink(t)), 3.), t, .085 * g.uniform(.5, 1), g.uniform(-.9, .9), 1.); t += g.uniform(.16, .5)
    a = c('floor', 0) + .4; play('D3 3 A3 1 F3 2 E3 3 D3 1 C3 2 D3 6', a, .36, flute, .28, .1, c('floor', 1) - .1); a, b = c('floor', 1), b0('trench') + 1.5; chords(['G2 D3 B3 F#4', 'E2 B2 G3 D4', 'C3 G3 E4 B4', 'A2 E3 C4 G4', 'D2 A2 F#3 C4'], a, b, .30, bright=.8); play('B4 4 A4 1 G4 1 D5 6 C5 3 B4 1 A4 2 E4 6 F#4 3 G4 3 A4 6', a + .9, .36, flute, .20, -.1, b - .5)
    k = e('trench', 0) - .6; n = int(4.4 * SR); t = np.arange(n) / SR; f = np.interp(t, (0, .8, 4.4), (96, 92, 38)); M.put(sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) / m for m in (1, 2, 3, 1.007)) * np.minimum(t / .5, 1) * np.minimum((4.4 - t) / 1.2, 1) * .4, k, .34, 0, .5); a, b = c('trench', 1), b0('bottom') + .8; chords(['C2 G2 E3 B3', 'A1 E2 C3 G3', 'F2 C3 A3 E4', 'G2 D3 B3 F4'], a, b, .26, bright=.7); play(DUCK, c('trench', 2) - .3, .46, flute, .22, .15, e('trench', 3) + 1.0)
    a = b0('bottom') + 1; [M.put(_bell(q_(hz(n) * sink(t)), 4.5), t, .20, p, .9) for n, t, p in (('C3', a, 0), ('G2', c('bottom', 1), -.3), ('E3', c('bottom', 1) + 2.4, .3), ('B2', c('bottom', 1, 1) + .2, -.2), ('C3', c('bottom', 2), .1), ('G3', c('bottom', 2) + 2.2, .3), ('E3', c('bottom', 2, 1) + .6, -.1))]; M.put(pad(q_(hz('C1') * 2 * sink(a)), e('bottom', 2) - a, 1., .8), a, .18, 0, .4)      # and when the bag comes, no music
    t = UP; i = 0
    while t < TOP + .1: u = (t - UP) / (TOP - UP); M.put(_harp(q_(hz('C2 G2 C3 E3 G3 B3 C4 D4 E4 G4'.split()[i % 10]) * sink(t) * 2 ** int(u * 2.99)), 1.4), t, .20 + .10 * u, .7 * sin(i * .8), .5); t += lerp(.15, .085, u); i += 1
    chords(['C2 G2 C3 E3', 'F2 C3 A3 C4', 'G2 D3 B3 F4', 'G2 D3 B3 G4 D5'], UP + .3, TOP + .3, .34, bright=1.4); k = c('up', 1) - .1; play(DUCK, k, .30, _toy, .34, .15, k + 9.4); play(OOM, k, .30, _harp, .20, -.2, k + 9.4, send=.2); z = S_['credit'].end - 1.5; [M.put(_harp(hz(n)), z + .05 * i, .26, -.3 + .1 * i, .5) for i, n in enumerate(('C3', 'G3', 'E4', 'G4', 'C5', 'E5'))]; M.put(_toy(hz('C6')), z + .35, .30, .2, .6)
def noise(a, b, band, g, env=None, pan=0., send=.2):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = flt(R.normal(0, 1, n), band, 'band') * np.minimum(t / .4, 1) * np.minimum((b - a - t) / .4, 1); F.put(x * (env(t) if env else 1.), a, g, pan, send)
def bubbles(a, b, n, g=.08, f=(500, 1500)):
    r = r_(int(a * 10)); [F.put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.6 * q / d)) / SR) * np.sin(np.pi * q / d) ** 1.2, t, g * r.uniform(.3, 1), r.uniform(-.7, .7), .4) for t, f0, d in zip(a + (b - a) * r.random(n) ** 1.6, r.uniform(*f, n), r.uniform(.03, .09, n)) for q in (tt(d),)]
def squeak(t, g=.22): q = tt(.24); f = 900 + 700 * np.sin(np.pi * q / .24); F.put(np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 + .5 * np.sin(2 * np.pi * 70 * q)) * np.sin(np.pi * q / .24) ** .7, t, g * .5, .15, .3)
def ping(t, f=1450, g=.12, d=1.6): q = tt(d); F.put(np.sin(2 * np.pi * f * q) * np.exp(-q * 3.) * np.minimum(q / .01, 1), t, g, 0, 1.)
def sounds():
    end = timeline()['duration']; wave = lambda t: .45 + .55 * np.sin(np.pi * t / 3.7) ** 2; noise(0, e('duck', 2) + .5, (300, 2600), .06, wave); noise(TOP - .1, end, (300, 2600), .06, wave); squeak(1.55); k = e('duck', 2) + .15; noise(k, k + 1.6, (200, 3500), .30, lambda t: np.exp(-t * 3.2)); bubbles(k, k + 4.5, 90, .11); noise(k + .3, b0('dark'), (60, 420), .10, lambda t: 1 - .4 * t / (b0('dark') - k)); bubbles(b0('sun'), b0('dusk'), 24, .03)
    noise(b0('dark') - .5, UP, (35, 170), .13); [ping(w('dusk', 3, 'sonar') - .3 + 1.25 * i, 1450, .13 * (1 - .12 * i)) for i in range(5)]; g = r_(3); k = c('dark', 1); [F.put(np.sin(2 * np.pi * f0 * tt(.12)) * np.exp(-tt(.12) * 40), t, .035, g.uniform(-.9, .9), 1.) for t, f0 in zip(k + g.random(40) * (c('dark', 3) - k), g.uniform(1800, 5200, 40))]; l = w('dark', 2, 'leave') - .1; noise(l, l + .9, (900, 6000), .16, lambda t: np.exp(-t * 6), -.3, .6)
    s = c('dark', 4) - .55; q = tt(.25); F.put(flt(N(.25), (200, 3000), 'band') * np.exp(-q * 34) * 1.2 + np.sin(2 * np.pi * 70 * q) * np.exp(-q * 16), s, .34, -.1, .4); bubbles(s + .5, s + 1.1, 5, .10, (160, 320)); k = c('dark', 5) - .4
    for i in range(34): t = k + .19 * i + .10 * sin(i * 2.); q = tt(.012); t < b0('snow') + .5 and F.put(flt(N(.012), (2500, 9000), 'band') * np.exp(-q * 500), t, .22 * hop((i + 2) / 37), .8 - 1.5 * i / 34, 1.1)      # a sperm whale's clicks
    n = int(4. * SR); t = np.arange(n) / SR; F.put(sum(np.sin(2 * np.pi * np.cumsum((58 + 16 * np.sin(np.pi * t / 4.)) * m) / SR) / m ** 1.3 for m in range(1, 6)) * np.sin(np.pi * t / 4.) ** 2, k + 1.4, .12, 0, .8)
    noise(e('trench', 0) - .4, c('trench', 1) + 1.5, (70, 500), .16, lambda t: np.sin(np.pi * np.clip(t / 4.5, 0, 1)) ** .7); [F.put(np.sin(2 * np.pi * np.cumsum(f0 * (1 - .25 * q / .7)) / SR) * np.sin(np.pi * q / .7) ** 2 * (1 + .5 * np.sin(2 * np.pi * 31 * q)), t, .07, p, .9) for t, f0, p in ((c('trench', 2) + 1, 95, .5), (c('trench', 3) + 2.4, 120, -.3), (b0('bottom') + 1.4, 80, .2)) for q in (tt(.7),)]
    k = w('bottom', 1, 'window') - .05; q = tt(.4); F.put(flt(N(.4), (1800, 9000), 'band') * np.exp(-q * 45) + .5 * np.sin(2 * np.pi * 2900 * q) * np.exp(-q * 30) + .5 * flt(N(.4), (3000, 9000), 'band') * np.exp(-np.maximum(q - .09, 0) * 80) * (q > .09), k + .25, .26, .2, .9); noise(c('bottom', 3) - 1., UP, (1800, 7000), .022, lambda t: .4 + .6 * np.sin(np.pi * t * .9) ** 2, .2, .5)
    d = TOP - UP; noise(UP, TOP, (90, 1500), .30, lambda t: (t / d) ** 1.6 * .9 + .1); bubbles(UP + 2, TOP, 120, .06); noise(TOP - .25, TOP + 1.4, (300, 6000), .34, lambda t: np.exp(-np.maximum(t - .2, 0) * 3.4)); squeak(e('up', 1) + .75, .24); squeak(end - 1.15, .12)
    for t0 in (e('duck', 0) + .5, TOP + 1.6, c('credit', 0) + 2.): [F.put(sum(np.sin(2 * np.pi * np.cumsum((1250 - 420 * q / .28 + 120 * np.sin(np.pi * q / .28)) * k_) / SR) / k_ for k_ in (1, 2, 3)) * np.sin(np.pi * q / .28), t0 + .36 * i, .035, -.6, .7) for i in range(3) for q in (tt(.28),)]
if __name__ == '__main__':
    music(); sounds(); t = tt(3.6); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 1.7) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

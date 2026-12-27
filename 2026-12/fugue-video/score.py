"""Bach's notes on a small old piano, and the ticks of the marbles that play them: python score.py -> build/mix.wav"""
import subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); R = np.random.default_rng(3); mhz = lambda p: 440 * 2 ** ((p - 69) / 12)
tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x); N = lambda d: R.normal(0, 1, int(d * SR))
class Bus:
    def __init__(s): s.dry, s.wet = np.zeros((2, L)), np.zeros((2, L))
    def put(s, x, t, g=1., pan=0., send=.25):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
M, F = Bus(), Bus()
@lru_cache(None)
def piano_(p, d, soft=0.):
    """A leather hammer on two thin strings: a quick bright start, a thin singing tail, and a damper."""
    f = mhz(p); n = int((d + .35) * SR); t = np.arange(n) / SR; x = np.zeros(n); B = 2.2e-4 * (f / 260) ** .8; dec = .55 * (f / 260) ** .55
    for k in range(1, 22):
        fk = f * k * math.sqrt(1 + B * k * k)
        if fk > 9500: break
        a = abs(math.sin(math.pi * k * .118)) / k ** (.92 + .5 * soft) * math.exp(-(fk / 5200) ** 2 * (1 + soft)); ph = k * 1.3
        for det, w in ((1., .55), (1.0009, .45)): x += a * w * np.sin(2 * np.pi * fk * det * t + ph) * (.72 * np.exp(-t * dec * (2.6 + 1.05 * k)) + .28 * np.exp(-t * dec * (.55 + .28 * k)))
    knock = flt(np.random.default_rng(p).normal(0, 1, n), (180, 1500), 'band') * np.exp(-t * 70) * .10; x = (x + knock) * np.minimum(t / .0025, 1); return x * np.where(t < d, 1., np.exp(-(t - d) * 16)) * .55
@lru_cache(None)
def tick(p): t = tt(.10); f = mhz(p + 24 if p < 66 else p + 12); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 55) * .3 + flt(np.random.default_rng(p).normal(0, 1, len(t)), (1500, 7000), 'band') * np.exp(-t * 160) * .25
def play(notes, t0, q, g=1., pan=0., soft=0., tk=.16, a=0., b=1e9, until=1e9):
    for s_, d, p in notes:
        if a <= s_ < b and t0 + (s_ - a) * q < until:
            t = t0 + (s_ - a) * q + R.normal(0, .004); M.put(piano_(p, round(d * q * .97, 2), soft), t, g * .5 * (1 + .10 * math.sin(p * .5)) * R.uniform(.92, 1.05), pan, .32); tk and F.put(tick(p), t, tk * g, pan * 1.2, .2)
def hum(notes, t0, q, g=.5):
    """An old king, singing to himself."""
    for (s_, d, p), nx in zip(notes, notes[1:] + [None]):
        n = int((d * q + .06) * SR); t = np.arange(n) / SR; f = mhz(p - 12) * (1 + .010 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t / .25, 1) - .03 * np.exp(-t / .05)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k * ph) / k * (np.exp(-((mhz(p - 12) * k - 460) / 170) ** 2) + .55 * np.exp(-((mhz(p - 12) * k - 900) / 220) ** 2) + .18 * np.exp(-((mhz(p - 12) * k - 2500) / 500) ** 2) + .05) for k in range(1, 26)); x = x + flt(R.normal(0, 1, n), (300, 1800), 'band') * .02; M.put(x * np.minimum(t / .05, 1) * np.minimum((n / SR - t) / .07, 1), t0 + s_ * q, g, -.25, .4)
def music():
    s = S['hook']; q = s.start; play(THEME, q + START['hook'], Q['hook'], 1.15); u = lambda k: q + k; [M.put(piano_(p, .5), u(s.c(1) + .55 * i), .34, 0, .3) for i, p in enumerate((60, 63, 67, 68))]; M.put(piano_(47, 1.6), u(s.w(1, 'hole') + .1), .55, 0, .4); [M.put(piano_(p, .32), u(s.c(1, 1) + .1 + .33 * i), .32, 0, .3) for i, p in enumerate((67, 66, 65, 64, 63, 62, 61, 60))]; M.put(piano_(48, 2.), u(s.e(2) + .2), .4, 0, .5); M.put(piano_(54, 2.), u(s.e(2) + .2), .3, 0, .5)
    s = S['title']; F3 = fugue3(); [play([n for n in v if n[0] >= 88], s.start + .15, .36, .95, pn, a=88, b=100.5, tk=.08) for v, pn in zip(F3, (-.3, .0, .3))]
    s = S['visit']; q = s.start; W = [(0, 4, 48), (4, 4, 55), (0, 2, 67), (2, 1, 72), (3, 1, 70), (4, 2, 69), (6, 2, 65), (8, 4, 46), (12, 4, 53), (8, 2, 65), (10, 1, 70), (11, 1, 69), (12, 2, 67), (14, 2, 63), (16, 4, 44), (20, 4, 51), (16, 2, 63), (18, 1, 68), (19, 1, 67), (20, 2, 65), (22, 2, 62), (24, 4, 43), (24, 2, 59), (26, 2, 62), (28, 4, 43), (28, 4, 59)]; play(W, q + .5, .42, .5, soft=.6, tk=0); g = s.w(1, 'pianos'); [M.put(piano_(p, .14), q + g + .16 * i, .30, -.4 + .8 * (i / 40), .3) for i, p in enumerate([72, 75, 79, 84, 79, 75, 71, 74, 79, 83, 79, 74, 70, 74, 79, 82, 79, 74, 69, 72, 77, 81, 77, 72, 68, 72, 75, 80, 75, 72, 67, 72, 75, 79]) if g + .16 * i < s.c(2) - .2]; play(THEME, q + s.e(3) + .15, .30, .75, b=8, tk=.1)
    s = S['rules']; [play(v, s.start + START['rules'], Q['rules'], 1.05, pn, b=124) for v, pn in zip(F3, (-.35, .05, .35))]; s = S['follow']; A = follow_starts(s)
    for k, st in enumerate(A): [play(v, s.start + st, Q['follow'], (1.35 if i == 2 * k else .34), pn, soft=0. if i == 2 * k else .8, a=88, b=120, tk=.2 if i == 2 * k else .05) for i, (v, pn) in enumerate(zip(F3, (-.35, .05, .35)))]
    s = S['ask']; q = s.start; [M.put(piano_(p, .5), q + s.c(0, 1) - .1 + .12 * i, .40, -.4 + .16 * i, .3) for i, p in enumerate((48, 55, 60, 63, 67, 72))]; M.put(piano_(47, 1.4, .5), q + s.c(1) + .3, .4); G = [(0, .5, 67), (.5, .5, 72), (1, .5, 74), (1.5, .5, 76), (2, 1, 77), (3, 1, 76), (4, .5, 74), (4.5, .5, 72), (5, 1, 71), (6, 2, 72)]; o = q + s.w(2, 'played') - .1; [play(up(G, k), o + dl * .30, .30, .5, pn, soft=.3, tk=.05) for k, dl, pn in ((0, 0, -.4), (-5, 2, 0), (-12, 4, .4), (-17, 6, -.2), (-24, 8, .3))]; play(THEME, q + s.c(3, 1) + .1, .42, .7, b=9, soft=.4)
    s = S['parcel']; q = s.start; [M.put(piano_(p, 1.2, .4), q + s.c(0, 1) + .14 * i, .34, -.4 + .16 * i, .4) for i, p in enumerate((48, 55, 60, 63, 67, 72, 75))]; [M.put(piano_(p, .4, .3), q + s.c(1) + .5 * i, .3, 0, .4) for i, p in enumerate((66, 65, 64, 63, 62))]
    s = S['crab']; play(CRAB, s.start + START['crab'], Q['crab'], 1.1, -.55); play(up(back(CRAB, 72), 0), s.start + START['crab'], Q['crab'], 1.1, .55, soft=.35)
    s = S['stairs']; per = 32 * Q['stairs']; o = s.start + START['stairs']; T3 = rise(7); [play(v, o, Q['stairs'], 1. if i else 1.15, pn, until=o + per + 3.6) for i, (v, pn) in enumerate(zip(T3, (0, -.4, .4)))]
    ev = sorted((tt_, i, p) for i, v in enumerate(T3) for a, d, p in v for tt_ in (a * Q['stairs'],) if per + 3.6 <= tt_ < per * 6.9); last = {}
    for tau, i, p in ev:      # the marbles run away with the piece, and only some of the notes can still be heard
        u = tau - per - 3.6; w = (-1 + math.sqrt(1 + 4 * 1.05 * u)) / (2 * 1.05); t = o + per + 3.6 + w
        if t - last.get(i, -1) > .085 and t < s.end - .6: last[i] = t; M.put(piano_(p + (12 if w > 6 else 0), .12), t, .30 * (1 - .45 * w / 10), (0, -.4, .4)[i], .4)
    M.put(piano_(96, 1.), s.end - .75, .25, 0, .6); s = S['six']; [play(v, s.start + START['six'], Q['six'], .95, pn, b=238) for v, pn in zip(fugue6(), (-.1, -.35, .15, .4, -.5, .5))]
    s = S['answer']; q = s.start; hum([n for n in THEME if n[0] < 16], q + s.c(2) + 1.75, .34); [M.put(piano_(p, .5), q + t_, .30, 0, .4) for t_, p in ((s.c(3, 1), 60), (s.w(3, 'five') - .2, 67), (s.w(3, 'eight') - .2, 75))]; M.put(piano_(48, 1.4), q + s.c(4) + .2, .36); play(THEME, q + s.c(5) - .1, .40, .8, b=8)
    s2 = S['credit']; [play([n for n in v if n[0] >= 88], q + s.c(5, 1) + .1, .33, .95, pn, a=88, b=119, until=s2.end - 2.0, tk=.08) for v, pn in zip(F3, (-.35, .05, .35))]; [M.put(piano_(p, 2.2), s2.end - 1.95, .32, 0, .5) for p in (36, 48, 55, 64, 72)]
def sounds():
    def knock(t, f=240, g=.5, p=0.): q = tt(.2); F.put((np.sin(2 * np.pi * f * q) + .6 * np.sin(2 * np.pi * f * 2.31 * q)) * np.exp(-q * 42) + flt(N(.2), (600, 3000), 'band') * np.exp(-q * 110) * .5, t, g, p, .25)
    def roll(a, b, g=.12, p=0.): n = int((b - a) * SR); q = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (120, 900), 'band') * (1 + .4 * np.sin(2 * np.pi * 9 * q)) * np.minimum(np.minimum(q / .15, 1), np.minimum((b - a - q) / .2, 1)), a, g, p, .2)
    def feet(a, b, p=0.): [knock(t, 210 if k % 2 else 250, .30, p) for k, t in enumerate(np.arange(a, b, pi / 7))]
    at = lambda k, *c: S[k].start + S[k].c(*c); s = S['hook']; roll(3.4, 5.2, .22); knock(s.start + s.w(2, 'trap') - .1, 700, .5); q = tt(.7); F.put(np.sin(2 * np.pi * 1900 * q) * np.exp(-q * 9) * .4, s.start + s.w(2, 'trap') - .1, .4); s = S['title']; roll(s.start + .1, s.start + 4.4, .20); [knock(s.start + 3.4 + .22 * i, 900, .12, .5 - .2 * i) for i in range(5)]
    s = S['visit']; feet(s.start + .2, s.start + 4.2); g = s.start + s.w(1, 'pianos'); feet(g, at('visit', 2) - .3, .1); roll(s.start + s.w(3, 'gave') - .1, s.start + s.w(3, 'gave') + 1.1, .25); knock(s.start + s.w(3, 'gave') + 1.1, 800, .22, .3); s = S['ask']; [[knock(s.start + s.c(0, 1) - .1 + .12 * i + w, 850 + 60 * i, v, -.4 + .16 * i) for w, v in ((.26, .35), (.78, .16), (1.05, .07))] for i in range(6)]; feet(at('ask', 3, 1), at('ask', 3, 1) + 3.2, .2); roll(at('ask', 3, 1), S['ask'].end, .16, .1); s = S['parcel']; q = tt(.5); F.put(flt(N(.5), (800, 5000), 'band') * np.sin(np.pi * q / .5) ** 2, at('parcel', 0, 1) - .35, .4); [knock(at('parcel', 0, 1) + .75 + .14 * i, 850 + 40 * i, .22, -.4 + .16 * i) for i in range(6)]; [knock(at('parcel', 1) + .02 + .25 * i, 520, .2) for i in range(3)]
    s = S['answer']; feet(at('answer', 1) - .1, at('answer', 1) + 2.0, .3); RR = np.random.default_rng(3); RR.uniform(-2.6, 2.6, 150); RR.uniform(-1.6, 1.2, 150); T0 = RR.uniform(0, 1, 150) ** 1.3 * 3.2; [knock(at('answer', 5, 1) - .2 + t0 + .98 + w, RR.uniform(700, 1500), v * RR.uniform(.5, 1), RR.uniform(-.7, .7)) for t0 in T0 for w, v in ((0, .16), (.7, .06))]
if __name__ == '__main__':
    music(); sounds(); t = tt(1.7); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 4.) * np.minimum(t / .008, 1), (200, 5200), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .8), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 1.6, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.1); m *= .085 / rms(m); m = .5 * np.tanh(m / .5); fx *= .014 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

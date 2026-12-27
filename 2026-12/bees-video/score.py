"""Early music for a hurdy-gurdy, a recorder, a lute and ten thousand bees: python score.py -> build/mix.wav

In the debate every house has a tune of its own, and each tune is as loud as that house has supporters. In the end only one is left."""
import subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
from scenes import *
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
@lru_cache(None)
def lute(f, d=1.6, bright=3600, keep=.995):
    p = SR / f; n = int(p - .5); a = np.zeros(n + 2); a[0] = 1; a[n] = a[n + 1] = -keep / 2; m = int((d + .1) * SR * (n + .5) / p) + 9; x = np.zeros(m); x[:n] = np.random.default_rng(n).uniform(-1, 1, n); x = flt(x, bright, 'low'); x[:n] -= x[:n].mean(); y = lfilter([1], a, x); t = tt(d); y = np.interp(np.arange(len(t)) * (n + .5) / p, np.arange(m), y); y = y + .8 * flt(y, (200, 800), 'band', 1); return y / (np.abs(y).max() + 1e-9) * np.minimum((d - t) / .1, 1) * np.minimum(t / .001, 1)
def recorder(f, d, v=1.):
    n = int((d + .07) * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 - .02 * np.exp(-t / .02)) * (1 + .003 * np.sin(2 * np.pi * 5 * t))) / SR; env = np.minimum(t / .03, 1) * np.minimum(np.maximum(d + .07 - t, 0) / .06, 1); return (np.sin(ph) + .10 * np.sin(2 * ph) + .16 * np.sin(3 * ph) + flt(R.normal(0, 1, n), (max(f, 500), min(f * 4, 9000)), 'band') * .10) * env * v * .30
def reed(f, d, v=1.):
    n = int((d + .05) * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * k * t + k) / k ** .7 * (.2 + np.exp(-((f * k - 1100) / 450) ** 2) + .6 * np.exp(-((f * k - 480) / 200) ** 2)) for k in range(1, 20) if f * k < 7000); return x * np.minimum(t / .025, 1) * np.minimum(np.maximum(d + .05 - t, 0) / .05, 1) * v * .13
@lru_cache(None)
def glock(f, d=1.6): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)) * np.minimum(t / .001, 1) * .4
def fiddle(f, d, v=1.):
    n = int((d + .08) * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .005 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(t / .2, 1))) / SR; x = sum(np.sin(k * ph) / k * (.3 + np.exp(-((f * k - 500) / 260) ** 2) + .8 * np.exp(-((f * k - 1200) / 500) ** 2)) for k in range(1, 18) if f * k < 8000); return (x + flt(R.normal(0, 1, n), (1500, 6000), 'band') * .06) * np.minimum(t / .05, 1) * np.minimum(np.maximum(d + .08 - t, 0) / .08, 1) * v * .24
def tabor(f=120): t = tt(.25); return np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.exp(-t * 45))) / SR) * np.exp(-t * 16) + flt(N(.25), (300, 2400), 'band') * np.exp(-t * 50) * .35
def gurdy(a, b, g=.2, fs=('D3', 'A3', 'D4'), beat=.30):
    """A wheel on three strings, with a buzzing bridge that marks the beat."""
    n = int((b - a) * SR); t = np.arange(n) / SR; x = sum(sum(np.sin(2 * np.pi * hz(f) * det * k * t + k * 2.1) / k ** .85 for k in range(1, 16) if hz(f) * k < 6000) for f in fs for det in (1, 1.002)); w = .72 + .28 * np.maximum(np.cos(2 * np.pi * t / beat), 0) ** 6 + .05 * np.sin(2 * np.pi * 1.7 * t); M.put(flt(x, 2600, 'low') * w * np.minimum(t / .4, 1) * np.minimum((b - a - t) / .5, 1), a, g * .045, .15, .25)
def line(a, s_, q, inst, g=.35, pan=0., until=1e9, env=None):
    w, p = s_.split(), a
    for n, d in zip(w[::2], map(float, w[1::2])):
        if n != '-' and p < until - .1: v = g * (env(p) if env else 1.); v > .004 and M.put(inst(hz(n), d * q * .9) if inst in (recorder, reed, fiddle) else inst(hz(n)), p, v, pan, .35)
        p += d * q
    return p
JIG = 'D5 2 E5 1 F#5 2 D5 1 G5 2 F#5 1 E5 3 F#5 2 G5 1 A5 2 F#5 1 E5 2 C#5 1 D5 3 A5 2 G5 1 F#5 2 E5 1 D5 1 E5 1 F#5 1 E5 2 A4 1 B4 2 C#5 1 D5 2 E5 1 F#5 2 E5 1 D5 3'; LUTE = [('D3', 'F#4', 'A4'), ('D3', 'F#4', 'A4'), ('G3', 'D4', 'B4'), ('A3', 'E4', 'C#5'), ('D3', 'F#4', 'A4'), ('D3', 'A4', 'F#4'), ('A2', 'E4', 'C#5'), ('D3', 'F#4', 'A4')]
def dance_(a, b, q=.20, g=1., who='rlgt', up=1):
    """The dance of the film: recorder, lute, hurdy-gurdy, tabor."""
    'g' in who and gurdy(a, b, .85 * g, beat=q * 3); t = a
    while 'r' in who and t < b - .4: t = line(t, JIG, q, recorder, .33 * g, -.2, b)
    k = 0
    while a + 3 * q * k < b - .2:
        u = a + 3 * q * k; c = LUTE[k % 8]; 'l' in who and [M.put(lute(hz(n)), u + j * q, .24 * g * (1.2 if j == 0 else .8), .3, .25) for j, n in enumerate(c)]; 't' in who and (M.put(tabor(), u, .22 * g, 0, .2), M.put(tabor(170), u + 2 * q, .10 * g, 0, .2)); k += 1
def buzz(a, b, g=.1, f=235., spread=.05, n=14, sweep=None, pan=0.):
    """Wings. Many of them, none quite together."""
    m = int((b - a) * SR); t = np.arange(m) / SR; x = 0
    for i in range(n): det = f * (1 + R.normal(0, spread)); w = 1 + .02 * np.sin(2 * np.pi * R.uniform(.3, 2) * t + R.random() * 6); fr = det * w * (np.interp(t, *sweep) if sweep else 1.); ph = 2 * np.pi * np.cumsum(fr) / SR; x = x + sum(np.sin(k * ph + i) / k ** 1.1 for k in range(1, 8)) * (.6 + .4 * np.sin(2 * np.pi * R.uniform(.2, 1.2) * t + i))
    F.put(flt(x, (150, 4200), 'band') / math.sqrt(n) * np.minimum(t / .25, 1) * np.minimum((b - a - t) / .3, 1), a, g, pan, .15)
HOUSE = [('A4 1 D5 1 F#5 1 A5 1 F#5 1 D5 1 E5 1 F#5 1', recorder, -.1), ('F#4 1 F#4 1 G4 1 F#4 1 D4 2 - 2', reed, -.6), ('D4 1 - 1 A4 1 - 1 G4 1 - 1 A4 1 - 1', lute, .5), ('A5 1 - 1 - 1 A5 1 - 1 - 1 B5 1 - 1', glock, .7), ('D3 2 C#3 2 D3 2 - 2', fiddle, -.35)]
def music():
    c = lambda k, *a: S[k].start + S[k].c(*a); s = S['hook']; gurdy(s.start + .3, c('hook', 2) - .1, .7, ('D3', 'A3')); line(s.start + 1.0, 'D5 2 E5 1 F#5 3 E5 2 D5 1 A4 3 - 3 D5 2 E5 1 F#5 2 G5 1 A5 6', .30, recorder, .28, -.2, c('hook', 1)); dance_(c('hook', 1), c('hook', 2) - .15, .20, .6, 'lt'); line(c('hook', 2) + .3, 'D3 2 C#3 2 C3 2 B2 4', .34, reed, .4); dance_(S['title'].start + .1, S['title'].end - .1, .185, 1.25); dance_(S['leave'].start + .2, c('leave', 2) - .1, .21, .62); line(c('leave', 2) + 1.7, 'D5 1 - 1 A4 1 - 1 D4 2', .24, lute, .36)
    s = S['scout']; dance_(s.start + .2, c('scout', 1) - .1, .21, .55, 'lt'); line(c('scout', 1), 'D3 1 F3 1 A3 1 G3 1 E3 1 C#3 1 D3 1 - 1 D3 1 F3 1 A3 1 A#3 1 A3 1 G3 1 F3 1 E3 1 D3 1 - 1 A2 1 D3 2', .30, lute, .42, 0, s.end); s = S['dance']; dance_(s.start + .2, c('dance', 1) - .1, .20, .7); k = c('dance', 1); line(k, 'D4 1 A4 1 D5 2 - 2 D4 1 A4 1 E5 2 - 2 F#5 1 E5 1 D5 1 A4 1', .34, lute, .36, .2, c('dance', 2)); [M.put(glock(hz(n)), c('dance', 2) + .3 + .5 * i, .20, .3, .4) for i, n in enumerate(('D5', 'E5', 'F#5', 'G5', 'A5')) if c('dance', 2) + .3 + .5 * i < c('dance', 3)]; [M.put(lute(hz('A3'), .8), c('dance', 3) + 1.6 + .55 * i, .32, -.2 + .1 * i, .2) for i in range(int((c('dance', 4) - c('dance', 3) - 1.7) / .55))]; line(c('dance', 4) - .1, 'D5 1 F#5 1 A5 1 D6 3', .13, recorder, .36); [M.put(lute(hz(n)), c('dance', 4) + .05 * i, .30, 0, .3) for i, n in enumerate(('D3', 'A3', 'D4', 'F#4'))]
    s = S['dirty']; line(s.start + .2, 'D4 2 F4 1 E4 2 D4 1 A4 2 G4 1 F4 3', .26, fiddle, .30, -.1, c('dirty', 0, 1)); line(c('dirty', 1), 'D3 1 - 1 D3 1 - 1 C#3 1 - 1 C#3 1 - 1', .24, lute, .4, 0, c('dirty', 1, 1)); gurdy(c('dirty', 1, 1), s.end - .1, .5, ('D3', 'A3')); line(c('dirty', 1, 1) + .3, 'F4 3 E4 2 D4 1 A3 6 A#3 3 A3 3', .32, fiddle, .30, -.1, s.end); s = S['rules']; dance_(s.start + .2, c('rules', 1) - .1, .20, .6); [line(c('rules', 1) + 1.15 * i, 'D5 1 E5 1 F#5 1 A5 1 F#5 1 E5 1'.rsplit(' ', 2 * i)[0], .15, recorder, .34 - .04 * i) for i in range(5)]; dance_(c('rules', 2), c('rules', 3) - .1, .20, .6, 'rlt')
    s = S['debate']; H_, _ = hist(); sup = (H_[:, :5] + H_[:, 5:]).astype(float); q = .17
    def env(h): return lambda T: (min(sup[int(min(clock(s, T - s.start), len(H_) - 1)), h] / 30, 1.15)) ** .8
    a, b = s.start + 2.6, c('debate', 2) - .3; gurdy(s.start + .2, b, .45, ('D3', 'A3'), q * 4)
    for h, (tn, inst, pan) in enumerate(HOUSE):
        t = a
        while t < b - .3: t = line(t, tn, q, inst, (.42, .62, .55, .32, .55)[h], pan, b, env(h))
    k = c('debate', 2); [M.put(glock(hz('D5 E5 F#5 A5 B5 D6'.split()[i % 6])), k + .085 * i, .08, -.5 + (i % 12) / 12, .4) for i in range(int((s.w(2, 'won') - s.c(2)) / .085))]; [M.put(lute(hz(n), 2.4), s.start + s.w(2, 'won') + .06 * i, .32, 0, .4) for i, n in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4', 'D5'))]; line(s.start + s.w(2, 'won') + .1, 'A5 2 F#5 1 D6 3', .2, recorder, .30)
    s = S['quorum']; line(s.start + .2, ' '.join(['D3 1 A3 1'] * 40), .26, lute, .3, 0, c('quorum', 1) - .2); n = s.start + s.w(0, 'thirty') + .2; [M.put(glock(hz(x)), n + .07 * i, .2, .2, .4) for i, x in enumerate(('D5', 'F#5', 'A5', 'D6'))]; g = s.start + s.w(2, 'apart') - .3; k = c('quorum', 2); [M.put(tabor(110 + 40 * (i / 40)), t, .10 + .16 * i / 40, 0, .2) for i, t in enumerate(k + (g - k) * (1 - (1 - np.linspace(0, 1, 40)) ** 1.6)) if t < g]; dance_(g, s.end + .1, .165, 1.1); dance_(S['fly'].start + .1, c('fly', 1) + .2, .165, 1.05); line(c('fly', 1) + .3, 'D5 2 E5 1 F#5 2 G5 1 A5 6', .24, recorder, .34, -.1); [M.put(lute(hz(n), 2.6), c('fly', 1) + .3 + .07 * i, .3, 0, .4) for i, n in enumerate(('D3', 'A3', 'D4', 'F#4'))]
    s = S['lesson']; dance_(s.start + .2, c('lesson', 2) - .2, .215, .55, 'lg'); k = c('lesson', 2); gurdy(k, s.end - 1.6, .5, ('D3', 'A3')); line(k + .1, 'D5 3 E5 2 F#5 1 A5 4 G5 2 F#5 3 E5 2 D5 1 A4 6', .32, recorder, .26, -.15, c('lesson', 3) - .1); line(c('lesson', 3) + 1.9, 'D4 1 - 1 D5 2', .28, lute, .4); dance_(S['credit'].start + .1, S['credit'].end - 1.2, .19, 1.0); [M.put(lute(hz(n), 2.6), S['credit'].end - 1.2 + .05 * i, .32, 0, .4) for i, n in enumerate(('D3', 'A3', 'D4', 'F#4', 'D5'))]
def sounds():
    c = lambda k, *a: S[k].start + S[k].c(*a); buzz(S['hook'].start, c('hook', 1), .09); buzz(c('hook', 1), c('hook', 2) - .2, .03, 250, .04, 4); [F.put(flt(N(1.1), (150, 700), 'band') * np.sin(np.pi * tt(1.1) / 1.1) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 26 * tt(1.1))), c('hook', 2) + .5 + 1.3 * i, .16, -.4 + .5 * i, .3) for i in range(2)]; buzz(S['leave'].start, c('leave', 0, 1), .05); buzz(c('leave', 0, 1), c('leave', 1) + 2, .12, 240, .06, 18); buzz(c('leave', 1) + 1.6, S['leave'].end, .06)
    [F.put(flt(N(.03), (1500, 6000), 'band') * np.exp(-tt(.03) * 160), t, .10, math.sin(t), .5) for t in np.arange(c('scout', 1), S['scout'].end - .3, .085)]
    def waggle(a, sec, g=.14): t = tt(sec); F.put(sum(np.sin(2 * np.pi * 265 * k * t) / k for k in range(1, 7)) * (np.sin(2 * np.pi * 15 * t) > -.2) * np.minimum(t / .02, 1) * np.minimum((sec - t) / .02, 1), a, g, -.2, .2)
    def dances(a, b, sec): [waggle(t, sec) for t in np.arange(a, b - sec, sec + 1.3)]
    d = S['dance']; dances(d.start, d.start + d.c(1) - .1, 1.); dances(d.start + d.c(1) - .1 - ((d.c(1) - .1) % 2.3) + 2.3, d.start + d.c(2), 1.); dances(d.start + d.c(2), d.start + d.c(3) - .1, 2.); dances(d.start + d.c(3), d.end, 2.)
    r = S['rules']; h = r.start + r.w(3, 'butt') + .17; t = tt(.18); F.put(sum(np.sin(2 * np.pi * 380 * k * t) / k ** 1.2 for k in range(1, 6)) * np.minimum(t / .03, 1) * np.minimum((.18 - t) / .04, 1), h + .03, .20, 0, .3); q = tt(.15); F.put(np.sin(2 * np.pi * 130 * q) * np.exp(-q * 40) * np.minimum(q / .006, 1), h, .30, 0, .2); buzz(c('rules', 2) + .1, c('rules', 3) - .3, .07, 240, .02, 3)
    buzz(S['debate'].start, c('debate', 2), .035); e = S['quorum']; k = c('quorum', 1)
    for i in range(4):      # the piping that means: warm up
        t = tt(1.0); f = 190 * (1 + 1.25 * (t / 1.) ** 2); ph = 2 * np.pi * np.cumsum(f) / SR; F.put(np.tanh(sum(np.sin(j * ph) / j ** .8 for j in range(1, 12)) * 1.2) * np.minimum(t / .06, 1) * np.minimum((1. - t) / .05, 1), k + .3 + 1.25 * i, .24, .7 - .45 * i, .25)
    g = e.start + e.w(2, 'apart') - .3; buzz(e.start, k, .04); buzz(k, c('quorum', 2), .06); T = g - c('quorum', 2); buzz(c('quorum', 2), g + .3, .16, 200, .04, 18, ((0, T), (.8, 1.35))); buzz(g, c('fly', 1) + 2.2, .20, 245, .05, 22); buzz(c('lesson', 2), S['lesson'].end - .3, .035, 220, .03, 8); buzz(S['lesson'].start, c('lesson', 1), .03)
if __name__ == '__main__':
    music(); sounds(); t = tt(2.0); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.2) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

"""Variations on La Folia, the old Iberian tune whose name means madness: python score.py -> build/mix.wav

Don Quixote rides to it. The false Don Quixote has it too, but he has only heard it once: his instrument is out of tune, and he gets the ends wrong.
When Don Quixote comes to his senses, the tune is played once more, slowly, and stops one bar early."""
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

CH = 'Dm A Dm C F C Dm A Dm A Dm C F C DmA D5'.split(); NOTES = dict(Dm='D3 A3 D4 F4 A4', A='A2 E3 A3 C#4 E4', C='C3 G3 C4 E4 G4', F='F2 C3 A3 C4 F4', D5='D3 A3 D4 A4 D5')
TUNE = ['D5 1 D5 1.5 E5 .5', 'C#5 1 C#5 2', 'D5 1 D5 1.5 E5 .5', 'E5 1 C5 2', 'F5 1 F5 1.5 G5 .5', 'E5 1 E5 2', 'D5 1.5 E5 .5 D5 1', 'C#5 3', 'D5 1 D5 1.5 E5 .5', 'C#5 1 C#5 2', 'D5 1 D5 1.5 E5 .5', 'E5 1 C5 2', 'F5 1 F5 1.5 G5 .5', 'E5 1 G5 1 E5 1', 'D5 1 C#5 1.5 D5 .5', 'D5 3']
def chord(b, i): return NOTES['Dm' if b < 1.5 else 'A'].split() if CH[i % 16] == 'DmA' else NOTES[CH[i % 16]].split()
def castanet(): t = tt(.05); return (np.sin(2 * np.pi * 1900 * t) + .6 * np.sin(2 * np.pi * 2750 * t)) * np.exp(-t * 130) + flt(N(.05), (1500, 7000), 'band') * np.exp(-t * 200) * .4
def strum(t, ns, g=.2, up=False, pan=-.2): [M.put(lute(hz(n), 1.1, 4600), t + .014 * k, g * (.7 + .1 * k), pan, .25) for k, n in enumerate(ns[::-1] if up else ns)]
def folia(a, b, q=.34, g=1., who='tscb', bar=0, oct=1.):
    """q is a beat. t tune on the lute, v tune on the viol, r tune on the recorder, s strummed chords, p broken chords, c castanets, b bass and drum."""
    i = bar; t = a
    while t < b - .12:
        ch = lambda k: chord(k, i); ok = lambda x: x < b - .06
        if 's' in who: [strum(t + q * k, ch(k), .17 * g * (1.25 if k == 1 else .85), u_) for k, u_ in ((0, False), (1, False), (1.5, True), (2, False), (2.5, True)) if ok(t + q * k)]
        if 'p' in who: [M.put(lute(hz(ch(k / 2)[(0, 2, 3, 4, 3, 2)[k]]), 1.8), t + q * k / 2, .24 * g, -.25, .35) for k in range(6) if ok(t + q * k / 2)]
        if 'c' in who: [M.put(castanet(), t + q * k, .16 * g, .45, .3) for k in (0, 1, 1.25, 1.5, 2, 2.5) if ok(t + q * k)]
        if 'b' in who: M.put(lute(hz(ch(0)[0]) / 2, 1.6, 1500), t, .34 * g, 0, .1); ok(t + q) and M.put(tabor(96), t + q, .20 * g, .1, .2); M.put(tabor(80), t, .16 * g, .1, .2)
        p = t
        for n, d in zip(TUNE[i % 16].split()[::2], map(float, TUNE[i % 16].split()[1::2])):
            f = hz(n) * oct
            if ok(p):
                't' in who and M.put(lute(f, 1.8, 5200), p, .40 * g, .1, .3); 'v' in who and M.put(fiddle(f / 2, min(d * q * .96, b - p)), p, .34 * g, .25, .4); 'r' in who and M.put(recorder(f, min(d * q * .9, b - p)), p, .32 * g, .25, .35)
            p += d * q
        t += q * 3; i += 1
    return i
def wrong(a, b, q=.34, g=1., bar=0):
    """The same tune, from memory, by somebody who wasn't really listening."""
    r = r_(int(a * 10), 4); i = bar; t = a
    while t < b - .2:
        p = t
        for n, d in zip(TUNE[i % 16].split()[::2], map(float, TUNE[i % 16].split()[1::2])): f = hz(n) / 2 * 2 ** ((r.normal(0, .35) + (r.choice((-1, 1, 6)) if r.random() < .22 else 0)) / 12); p < b - .15 and M.put(reed(f, max(min(d * q * r.uniform(.6, 1.15), b - p), .06)) * 1.2, p, .42 * g, .3, .15); p += d * q * r.uniform(.9, 1.12)
        for k in (0, 1, 2): x = t + q * k + r.normal(0, .02); x < b - .1 and F.put(flt(N(.12), (120, 500), 'band') * np.exp(-tt(.12) * 26), max(x, 0), .16 * g, .3, .1)
        t += q * 3 * r.uniform(.96, 1.05); i += 1
c = lambda k, *a: S[k].start + S[k].c(*a); e = lambda k, l: S[k].start + S[k].e(l); w = lambda k, l, x, alt=None: S[k].start + S[k].w(l, x) if S[k].has(l, x) else alt
def music():
    s = S['hook']; folia(s.start + .3, c('hook', 0, 1) + .2, .42, .62, 'p'); wrong(c('hook', 0, 1) + .5, s.end - .1, .30, .72); s = S['title']; folia(s.start, s.end + .1, .285, 1.35, 'tsvcb'); s = S['mill']; folia(s.start + .2, c('mill', 1) - .2, .40, .62, 'pt'); b = folia(c('mill', 1) - .1, e('mill', 2) + .15, .27, .74, 'tscb', 0); folia(c('mill', 3) - .1, s.end, .30, .74, 'rscb', 8)
    s = S['wait']; folia(s.start + .1, c('wait', 0, 1), .40, .60, 'p', 4); T = c('wait', 0, 1) + .2; [M.put(lute(hz(n), 2.2), T + .62 * i, .30, -.2, .5) for i, n in enumerate('D4 A3 F3 A3 D4 A3 E4 A3'.split()) if T + .62 * i < c('wait', 1) - .2]; M.put(tabor(70), c('wait', 1) + .22, .7, .3, .4); s = S['false']; wrong(s.start + .3, c('false', 1) - .2, .44, .52, 4); wrong(c('false', 1), s.end - .1, .30, .55, 0)
    s = S['hand']; [M.put(fiddle(hz(n), 2.3), s.start + .2 + .1 * i, .26, -.4 + .4 * i, .7) for i, n in enumerate(('D3', 'A3', 'F4'))]; [M.put(fiddle(hz(n), 2.4), s.start + 2.7 + .1 * i, .26, -.4 + .4 * i, .7) for i, n in enumerate(('A2', 'E3', 'C#4'))]; [M.put(tabor(60), s.start + .6 + 1.15 * i, .34, .3 * (-1) ** i, .8) for i in range(5)]; folia(c('hand', 1), c('hand', 2) - .1, .46, .60, 'pv', 0); folia(c('hand', 2), c('hand', 2, 1) - .1, .40, .55, 'p', 6); folia(c('hand', 2, 1), s.end, .29, .85, 'tscb', 8)
    s = S['inn']; folia(s.start + .1, c('inn', 1) - .3, .38, .56, 'pr', 0); wrong(c('inn', 1), c('inn', 2) - .1, .30, .5); folia(c('inn', 2), c('inn', 3) - .1, .33, .58, 'pcb', 2); folia(c('inn', 3), c('inn', 4) - .1, .36, .60, 'pv', 8); folia(c('inn', 4), c('inn', 4, 1) - .1, .40, .55, 'p', 12); M.put(lute(hz('D3'), 2.4), c('inn', 4, 1) + .15, .45, 0, .4)
    s = S['road']; wrong(s.start + .2, c('road', 0, 1) - .2, .29, .62); folia(c('road', 0, 1), c('road', 1) + .3, .30, .66, 'tcb', 0); tn = e('road', 1) + .1; folia(tn + .75, s.end, .27, .90, 'tscb', 8); s = S['devils']; folia(s.start + .1, c('devils', 1) + .8, .25, .72, 'vscb', 0, .5); folia(c('devils', 1, 1), s.end, .34, .52, 'pb', 6, .5)
    s = S['tarfe']; x0 = w('tarfe', 0, 'walks', c('tarfe', 0, 1) + 3) - .2; wrong(s.start + .2, x0 + .3, .34, .5); folia(x0 + .5, c('tarfe', 1) - .1, .34, .66, 'tpb', 8); folia(c('tarfe', 1), c('tarfe', 2) - .1, .36, .60, 'pr', 0); folia(c('tarfe', 2), c('tarfe', 3) - .1, .34, .62, 'pcb', 14); folia(c('tarfe', 3), s.end, .33, .78, 'tvpb', 0)
    s = S['death']; folia(s.start + .3, c('death', 1) - .4, .62, .62, 'pv', 0); a = c('death', 1) - .1; q = .66      # once more, slowly, and one bar short
    folia(a, a + q * 3 * 7 - .05, q, .62, 'pt', 8); k = S['pen'].start + .4; [M.put(lute(hz(n), 3.4), k + 1.25 * i, .32, -.2 + .1 * (i % 4), .6) for i, n in enumerate('D3 A3 D4 F4 E4 C#4 A3 E3 D3 F3 A3 D4'.split()) if k + 1.25 * i < S['pen'].end - .8]
    s = S['end']; folia(s.start + .1, c('end', 0, 1) - .1, .30, .62, 'tpc', 0); folia(c('end', 0, 1), c('end', 1) - .15, .27, .78, 'tscb', 4); g2 = e('end', 1) + 2.4; folia(g2, s.end + .05, .27, 1.05, 'tscb', 8); s = S['credit']; folia(s.start + .05, s.end - 1.2, .27, 1.05, 'tsvcb', 10); [strum(s.end - 1.15, NOTES['D5'].split(), .42)]
def hoof(t, g=.10, pan=0., f=620): z = tt(.07); F.put((np.sin(2 * np.pi * f * z) + .5 * np.sin(2 * np.pi * f * 1.62 * z)) * np.exp(-z * 70) + flt(N(.07), (200, 1200), 'band') * np.exp(-z * 60) * .4, t, g, pan, .25)
def trot(a, b, per=.507, g=.09, pan=(-.4, .4), f=620): [hoof(x, g * (1 if j % 2 == 0 else .7), pan[0] + (pan[1] - pan[0]) * (x - a) / max(b - a, .1), f * (1 if j % 2 == 0 else 1.12)) for j, x in enumerate(np.sort(np.concatenate([np.arange(a, b, per), np.arange(a + per * .36, b, per)])))]
def scratch(a, b, g=.05, pan=0.):
    t = a
    while t < b - .05: d = R.uniform(.05, .16); z = tt(d); F.put(flt(N(d), (2400, 8000), 'band') * np.sin(np.pi * z / d), t, g, pan, .15); t += d + R.uniform(.02, .10)
def rustle(t, d=.5, g=.12, pan=0.): z = tt(d); F.put(flt(N(d), (1200, 9000), 'band') * np.abs(flt(N(d), 28, 'low')) * 9 * np.sin(np.pi * z / d) ** .7, t, g, pan, .2)
def thump(t, g=.4, pan=0., f=90): z = tt(.3); F.put(np.sin(2 * np.pi * np.cumsum(f * (1 + np.exp(-z * 40))) / SR) * np.exp(-z * 14) + flt(N(.3), (200, 2500), 'band') * np.exp(-z * 40) * .5, t, g, pan, .35)
def creak(t, d=.7, g=.07, pan=.4): z = tt(d); f = 210 + 60 * np.sin(2 * np.pi * 1.3 * z); F.put(flt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (np.sin(2 * np.pi * 23 * z) > .2), (400, 2600), 'band') * np.sin(np.pi * z / d), t, g, pan, .4)
def sounds():
    s = S['hook']; rustle(c('hook', 0) + 1.2, 1.0, .16, .3); thump(c('hook', 0, 1) + .5, .2, .3, 160); s = S['title']; trot(s.start + .4, s.end - .3, .46, .10, (-.9, .2)); s = S['mill']; [thump(s.start + .4 + .16 * i, .08, -.7 if i < 13 else .7, 130) for i in range(26)]; rustle(c('mill', 0) + 1, .5, .10); hit = e('mill', 2) + .15; trot(c('mill', 1), c('mill', 2) + .3, .34, .10, (-.8, .0)); trot(c('mill', 2) + .3, hit, .30, .12, (-.2, .4)); [creak(t, .8) for t in np.arange(c('mill', 1), c('mill', 3) - .4, 1.25)]; thump(hit, .55, .4, 120); [F.put(flt(N(.05), (900, 5000), 'band') * np.exp(-tt(.05) * 60), hit + .1 + .09 * i, .14 / (1 + .2 * i), .2, .4) for i in range(9)]; thump(hit + 1.05, .4, 0, 80); [(thump(c('mill', 3, 1) + .2 + 1.047 * i, .16, .5, 110), creak(c('mill', 3, 1) + .5 + 1.047 * i, .35, .05)) for i in range(4)]
    s = S['wait']; [scratch(t, t + 1.0, .05, -.1) for t in np.arange(s.start, c('wait', 1), 2.)]; [scratch(c('wait', 0, 1) + .42 * i, c('wait', 0, 1) + .42 * i + .12, .10, -.6) for i in range(9)]; thump(c('wait', 1) + .22, .5, .4, 90); s = S['false']; scratch(s.start + .2, c('false', 1) - .3, .06, .2); [scratch(t, t + .45, .12, .1) for t in (c('false', 1, 1) + .1, w('false', 1, 'one', c('false', 1, 1) + 1.6) - .1)]
    s = S['hand']; n = int((c('hand', 1) - s.start) * SR); t = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (120, 1300), 'band') * (.4 + .6 * np.sin(np.pi * t / 2.9) ** 2) * np.minimum(t / .5, 1) * np.minimum((n / SR - t) / .5, 1), s.start, .13, 0, .3); [F.put(flt(N(1.1), (40, 700), 'band') * np.exp(-tt(1.1) * 4.2) * np.minimum(tt(1.1) / .005, 1), s.start + x, .30, p, .9) for x, p in ((.9, -.6), (2.1, .5), (2.7, -.3), (4.0, .6), (4.6, -.5))]; [F.put(np.sin(2 * np.pi * 1700 * tt(.02)) * np.exp(-tt(.02) * 260), t_, .06, .5, .3) for t_ in np.arange(c('hand', 1), c('hand', 2), .5)]; trot(c('hand', 2, 1), c('hand', 2, 1) + 1., .40, .09, (0, .5))
    s = S['inn']; [F.put(np.sin(2 * np.pi * 3100 * tt(.05)) * np.exp(-tt(.05) * 90), s.start + x, .03, -.5, .3) for x in (.8, 1.7, 2.9, 4.1)]; rustle(c('inn', 0, 1) + 1.2, .5, .08, .5); w2 = w('inn', 2, 'teresa', c('inn', 2) + 6.5) - .2; scratch(w2, w2 + .35, .16); scratch(w2 + .35, w2 + 1.1, .10); [thump(w2 + .24 * i, .12, .6, 150) for i in range(12)]; q = c('inn', 4, 1); z = tt(.35); F.put(np.sin(2 * np.pi * np.cumsum(700 * np.exp(-z * 7) + 120) / SR) * np.exp(-z * 12), q + .12, .25, .3, .3)
    s = S['road']; trot(s.start, c('road', 0, 1) - .2, .30, .08, (-.6, .6), 380); trot(c('road', 0, 1), c('road', 1) + .2, .507, .10, (-.8, -.1)); tn = e('road', 1) + .1; creak(tn, .5, .05, 0); trot(tn + 1.2, s.end, .507, .10, (-.1, -.9)); s = S['devils']; per = 1.05; burst = c('devils', 1) + .9; t0 = s.start; k = 0
    while t0 + k * per < burst - .2: thump(t0 + k * per, .30, -.7 if k % 2 == 0 else .7, 170); k += 1
    n = int((s.end - s.start) * SR); t = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (60, 900), 'band') * (.7 + .3 * np.sin(2 * np.pi * .7 * t)) * np.minimum(t / .4, 1) * np.minimum((n / SR - t) / .4, 1), s.start, .09, 0, .3); [F.put(flt(N(.012), (1500, 8000), 'band') * np.exp(-tt(.012) * 400), x, .14, y, .3) for x, y in zip(R.uniform(s.start, s.end, 70), R.uniform(-.8, .8, 70))]; thump(burst, .6, 0, 130); rustle(burst + .1, 1.6, .22); thump(burst + 1.05, .4, 0, 80)
    s = S['tarfe']; x0 = w('tarfe', 0, 'walks', c('tarfe', 0, 1) + 3) - .2; [thump(x0 + .3 * i, .09, -.5 + .14 * i, 170) for i in range(8)]; q = c('tarfe', 2); scratch(q + .1, q + 1.3, .12, .3); thump(q + 1.25, .35, .3, 140); s = S['death']; trot(s.start + .2, c('death', 1) - .5, .92, .06, (.5, -.3), 520); F.put(flt(N(.5), (500, 3500), 'band') * np.sin(np.pi * tt(.5) / .5) ** 2, e('death', 2) + 1.05, .05, .6, .5); s = S['pen']; [creak(s.start + .5 + 1.65 * i, .5, .03, 0) for i in range(4)]; scratch(c('pen', 0, 1), c('pen', 0, 1) + 2.8, .09); s = S['end']; [thump(s.start + .5 + i / 9, .06, -.8 + 1.6 * (i % 12) / 12, 140) for i in range(34)]; f = w('end', 0, 'filmed', c('end', 0, 1) + 2) - .2; [F.put(flt(N(.012), (1500, 7000), 'band') * np.exp(-tt(.012) * 300), t, .10, .6, .2) for t in np.arange(f, c('end', 1), .055)]; tn = e('end', 1) + 1.6; creak(tn, .5, .05, -.2); trot(e('end', 1) + 2.4, s.end + 1.2, .43, .11, (-.3, -.95)); s = S['credit']; trot(s.start + .6, s.start + 3., .45, .08, (-.9, -.3), 760); q = c('credit', 0, 1) + .6; trot(q, s.end - .8, .32, .09, (-.3, -.95), 760)
if __name__ == '__main__':
    music(); sounds(); t = tt(2.0); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.2) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

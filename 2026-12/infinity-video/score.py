"""A trio that plays in a motel bar after midnight, and neon: python score.py -> build/mix.wav

Whenever the row of rooms is on the move, the vibraphone climbs a scale that rises for ever and never gets higher. Each lamp has a note."""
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
def vibe(f, d=2.6):
    t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.7) * (1 + .22 * np.sin(2 * np.pi * 4.6 * t)) + .22 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 7) + .06 * np.sin(2 * np.pi * f * 9.6 * t) * np.exp(-t * 20)) * np.minimum(t / .003, 1) * np.minimum((d - t) / .15, 1) * .36
@lru_cache(None)
def bass(f, d=.9):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * t * (1 + .004 * np.exp(-t * 18))) / k ** 1.25 * np.exp(-t * (2.2 + k * .9)) for k in range(1, 9)); return (x + flt(np.random.default_rng(3).normal(0, 1, len(t)), (300, 1400), 'band') * np.exp(-t * 60) * .25) * np.minimum(t / .006, 1) * np.minimum((d - t) / .08, 1) * .5
def organ(f, d, v=1.): t = np.arange(int((d + .1) * SR)) / SR; ph = 2 * np.pi * f * t + .9 * np.sin(2 * np.pi * 5.8 * t) * f / 400; return (np.sin(ph) + .6 * np.sin(2 * ph) + .25 * np.sin(3 * ph) + .12 * np.sin(4 * ph)) * np.minimum(t / .03, 1) * np.minimum(np.maximum(d + .1 - t, 0) / .1, 1) * v * .16
def brush(d=.22, k=14): t = tt(d); return flt(N(d), (1800, 9000), 'band') * np.minimum(t / .03, 1) * np.exp(-t * k) * .5
def hat(): t = tt(.05); return flt(N(.05), 7000, 'high') * np.exp(-t * 90) * .5
def kick(): t = tt(.3); return np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 40))) / SR) * np.exp(-t * 14) * np.minimum(t / .003, 1)
BARS = [('A2', 'E3', 'C4 E4 G4 B4'), ('D2', 'A2', 'C4 E4 F#4 A4'), ('G2', 'D3', 'B3 D4 F#4 A4'), ('C3', 'G2', 'B3 D4 E4 G4'), ('F#2', 'C3', 'A3 C4 E4 G4'), ('B2', 'F#2', 'A3 D#4 F#4 G4'), ('E2', 'B2', 'G3 B3 D4 F#4'), ('E2', 'G#2', 'G#3 D4 F4 A4')]
TUNE = 'E5 3 G5 1 B5 2 A5 2 F#5 5 E5 1 C5 2 D5 3 F#5 1 A5 2 G5 2 E5 6 - 2 C5 3 E5 1 G5 2 F#5 2 D#5 5 F#5 1 A5 2 G5 3 F#5 1 E5 2 B4 2 G#4 6 - 2'
def line(a, s_, q, inst, g=.35, pan=0., until=1e9, sw=.33):
    """Eighth notes, and every second one comes late: that is the swing."""
    w, k = s_.split(), 0.
    for n, d in zip(w[::2], map(float, w[1::2])):
        at = a + q * (k + (sw if k % 2 == 1 else 0)); n != '-' and at < until - .1 and M.put(inst(hz(n), d * q * .9) if inst is organ else inst(hz(n)), at, g, pan, .4); k += d
    return a + k * q
def trio(a, b, q=.30, g=1., who='vbdo', bar=0):
    """v the tune, c chords on the vibraphone, b bass, d drums, o organ; q is an eighth note."""
    t, i = a, bar
    if 'v' in who: 
        while t < b - q * 4: t = line(t, TUNE, q, vibe, .30 * g, -.15, b)
    t = a
    while t < b - .3:
        r, f, ch = BARS[i % 8]; ch = ch.split(); nx = BARS[(i + 1) % 8][0]; on = lambda k: t + q * (k + (.33 if k % 2 else 0)); ok = lambda k: on(k) < b - .15
        if 'b' in who: [M.put(bass(hz(n)), on(k), .42 * g, .1, .08) for k, n in ((0, r), (2, f), (4, r), (6, f)) if ok(k)]; ok(7) and M.put(bass(hz(nx) * 2 ** (1 / 12), .3), on(7), .24 * g, .1, .08)
        if 'd' in who: [M.put(brush(.30, 9 if k % 4 == 2 else 15), on(k), (.10 if k % 4 == 2 else .05) * g, .35, .2) for k in (0, 2, 3, 4, 6, 7) if ok(k)]; [M.put(hat(), on(k), .05 * g, .4, .15) for k in (2, 6) if ok(k)]; M.put(kick(), t, .16 * g, 0, .05)
        if 'c' in who: [M.put(vibe(hz(n)), on(k), .13 * g, -.3 + .15 * j, .4) for k in (0, 3) if ok(k) for j, n in enumerate(ch)]
        if 'o' in who: d = min(q * 7.6, b - t); [M.put(organ(hz(n), d, .5), t, .12 * g, .3, .4) for n in ch]
        t += q * 8; i += 1
SC = [0, 2, 4, 7, 9]
def rising(a, b, step=.12, g=.12, speed=None):
    """The scale that rises for ever: every note sounds in six octaves, loud in the middle and silent at the ends."""
    t, k = a, 0
    while t < b - .1:
        p = (SC[k % 5] + 0) / 12
        for o in range(6): h = (o + p) / 6; v = math.sin(math.pi * h) ** 2.4; M.put(vibe(65.41 * 2 ** (o + p), 1.2), t, g * v * min(1, (b - t) / .8, (t - a) / .4 + .3), -.6 + 1.2 * ((k % 15) / 14), .5)
        k += 1; t += speed((t - a) / (b - a)) if speed else step
def chime(t, down=False): [F.put(vibe(hz(n), 2.) * 1., t + .28 * i, .26, 0, .7) for i, n in enumerate(('E5', 'C5', 'G4')[::1 if not down else -1])]
def hum(a, b, g=.05, sd=0):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * 120 * k * t + k * k + sd) / k ** .8 * (1 if k < 9 else .6) for k in range(1, 26)); F.put(flt(x, (110, 4200), 'band') * (1 + .15 * np.sin(2 * np.pi * .7 * t + sd)) * np.minimum(t / .1, 1) * np.minimum((b - a - t) / .2, 1), a, g * .16, 0, .1)
def zap(t, g=.10, sd=0, pan=0.):
    """A tube that starts: it crackles as often as the picture stutters."""
    for i in range(10):
        if r_(sd + 5, i).random() > .5 - i / 24: q = tt(.04); F.put(flt(N(.04), (900, 7000), 'band') * np.exp(-q * 110) + np.sin(2 * np.pi * 120 * q) * np.exp(-q * 60), t + i / 24, g, pan, .3)
def click(t, g=.18, pan=0.): q = tt(.03); F.put((flt(N(.03), (1500, 7000), 'band') + .8 * np.sin(2 * np.pi * 1900 * q)) * np.exp(-q * 220) * np.minimum(q / .001, 1), t, g, pan, .35)
def steps(a, b, g=.10, f=9., pan=0., many=1):
    for j in range(many): [F.put((np.sin(2 * np.pi * (90 + 14 * j) * tt(.09)) + flt(N(.09), (300, 2200), 'band') * .6) * np.exp(-tt(.09) * 50) * np.minimum(tt(.09) / .002, 1), t + .03 * j, g / math.sqrt(many), pan + (.8 * (t - a) / max(b - a, .1) if many > 1 else 0), .3) for t in np.arange(a, b, math.pi / f)]
def engine(a, b, g=.2, f=46., pan=0., stop=True):
    n = int((b - a) * SR); t = np.arange(n) / SR; u = np.clip(t / (b - a), 0, 1); fr = f * (1.25 - .35 * u) * (1 + .02 * np.sin(2 * np.pi * 5 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR; x = np.tanh(sum(np.sin(k * ph + k) / k ** .7 for k in range(1, 14))) + flt(N((b - a) + .001)[:n], (80, 600), 'band') * .8; F.put(flt(x, 900, 'low') * np.minimum(t / 1.2, 1) * np.minimum((b - a - t) / .5, 1), a, g, pan, .15)
    if stop: q = tt(.9); F.put(flt(N(.9), (1200, 8000), 'band') * np.minimum(q / .02, 1) * np.exp(-q * 4), b - .3, g * .45, pan, .4)
def horn(t, f=310, g=.12, pan=0., d=.35): q = tt(d); F.put(sum(np.sin(2 * np.pi * f * m * k * q) / k for m in (1, 1.26) for k in range(1, 8)) * np.minimum(q / .02, 1) * np.minimum((d - q) / .05, 1) * .35, t, g, pan, .5)
def ding(t, g=.34): q = tt(2.4); F.put(sum(a * np.sin(2 * np.pi * 2093 * m * q) * np.exp(-q * k) for m, a, k in ((1, 1, 2.2), (2.76, .5, 4), (5.4, .25, 9), (1.004, .6, 2.4))) * np.minimum(q / .001, 1), t, g * .5, .3, .5)
at = lambda k, *a: S[k].start + S[k].c(*a); wd = lambda k, l, w, n=0: S[k].start + S[k].w(l, w, n)
def music():
    s = S['hook']; trio(s.start + .5, at('hook', 1) - .5, .31, .75, 'cb'); s = S['title']; trio(s.start + .3, s.end + .1, .27, 1.3, 'vbdo'); s = S['one']; trio(s.start + .2, at('one', 1) - .1, .30, .75, 'cbd'); g = at('one', 1, 1); rising(s.lines[1]['caps'][1]['end'] - 1.0, at('one', 2, 1), .15, .15); rising(at('one', 2, 1), at('one', 3), .1, .17, lambda u: .15 - .09 * u); trio(at('one', 3) + .1, s.end, .29, .85, 'vbd')
    s = S['bus']; trio(s.start + 1.6, at('bus', 1) - .1, .30, .7, 'cbd', 2); t = at('bus', 2); [M.put(vibe(hz(n)), wd('bus', 2, w, k) + .05 * j, .22, -.3 + .2 * j, .4) for w, k, c in (('one', 0, 'C5 C6'), ('two', 1, 'D5 D6'), ('three', 0, 'E5 E6')) for j, n in enumerate(c.split())]; rising(wd('bus', 2, 'three') + .6, at('bus', 3), .13, .15); trio(at('bus', 3) + .1, s.end, .29, .85, 'vbd', 4)
    s = S['buses']; trio(s.start + 1.0, at('buses', 1) - .2, .27, .75, 'cbdo', 1); [M.put(vibe(hz(n), 3.), at('buses', 1) + 1.0 + .5 * i, .22, .2, .5) for i, n in enumerate(('B4', 'G4', 'E4'))]; k0, k3, k4 = at('buses', 2, 1), at('buses', 3), at('buses', 4)
    for i, p in enumerate(PATH[:60]):       # every seat has the note of its number
        t = k0 + i / 2.4 if i / 2.4 < k3 - k0 else k3 + (i - (k3 - k0) * 2.4) / 14
        if t < k4 - .1: M.put(vibe(hz(('A3 C4 D4 E4 G4 A4 C5 D5 E5 G5 A5 C6 D6 E6 G6 A6 C7').split()[min(sum(p) + 2, 16)]) , 1.6), t, .17, -.7 + 1.4 * p[1] / 11, .4)
    trio(k4 + .1, s.end, .28, .8, 'vbd'); s = S['lamps']; trio(s.start + .2, at('lamps', 0, 1) - .1, .30, .75, 'vbd'); k = at('lamps', 0, 1); [M.put(organ(hz(n), at('lamps', 1, 1) - k - .3, .6), k + .3 * j, .16, -.3 + .2 * j, .6) for j, n in enumerate(('A2', 'E3', 'B3', 'C4'))]; [M.put(vibe(hz(n), 3.), k + .5 + .62 * i, .15, math.sin(i * 1.7) * .7, .7) for i, n in enumerate('E5 B5 A5 F5 E5 C6 B5 A5 F5 G#5 B5 E5'.split())]
    [M.put(vibe(hz('E5' if v else 'A3')), wd('lamps', 1, w, n), .30, -.6 + .3 * i, .5) for i, (w, n, v) in enumerate((('on', 0, 1), ('off', 0, 0), ('on', 1, 1), ('on', 2, 1), ('off', 1, 0)))]; [M.put(vibe(hz('E5' if r_(3, i).random() > .5 else 'A3'), 1.2), wd('lamps', 1, 'off', 1) + .3 + i * .05, .12, i / 17, .5) for i in range(5, 17)]; trio(at('lamps', 2) + .1, s.end, .32, .55, 'cb')
    s = S['diagonal']; c = [s.start + s.c(i) for i in range(6)]; [[M.put(vibe(hz('A4 C5 D5 E5 G5 A5 C6 D6 E6 G6 A6'.split()[j] if bit(i, j) else 'A3'), 1.2), s.start + .3 + i * .45 + j * .05 + .1, .09, -.7 + j * .13, .4) for j in range(NC)] for i in range(NR)]; sw = [s.w(1, 'switch'), s.w(1, 'switch', 1), s.w(1, 'third')] + [s.e(1) + .15 + .22 * i for i in range(NC)]; NEW = 'A4 C5 D5 E5 G5 A5 C6 D6 E6 G6 A6'.split()
    [M.put(vibe(hz(NEW[j]) if not bit(j, j) else hz(NEW[j]) / 2, 2.), s.start + sw[j] + .05, .26, -.7 + j * .13, .5) for j in range(NC)]; gr = lambda a, b, g=.4: [M.put(bass(hz(n)), t, g, 0, .1) for i, t in enumerate(np.arange(a, b - .2, .62)) for n in (('A2', 'A2', 'C3', 'A2', 'D3', 'A2', 'C3', 'E2')[i % 8],)]; gr(c[1], c[4] - .2); [M.put(hat(), t, .06, .3, .2) for t in np.arange(c[1] + .31, c[4] - .2, .62)]; [M.put(organ(hz(n), 1.1, .7), t, .16, .2, .4) for t in (c[3] + .1, s.start + s.w(3, 'two'), s.start + s.c(3, 1)) for n in ('A3', 'D#4')]
    k = c[4]; [M.put(organ(hz(n), c[5] - k - .4, .6), k + .2 * j, .15, -.3 + .2 * j, .6) for j, n in enumerate(('E2', 'B2', 'F3', 'G#3'))]; trio(c[5], s.end - .1, .30, .7, 'cbd', 6)
    s = S['cantor']; k = s.start; q = .52         # slowly, and without the band
    for i, (r, ch) in enumerate((('A2', 'E4 C5'), ('F2', 'C4 A4'), ('D2', 'F4 A4'), ('E2', 'D4 G#4'), ('A2', 'C4 E4'), ('F2', 'A3 C4'), ('C3', 'G3 E4'))):
        t = k + .4 + i * q * 5; t < at('cantor', 2) - .8 and [M.put(vibe(hz(n) , 4.), t + .5 * q * j, .20, -.2 + .2 * j, .6) for j, n in enumerate([r.replace('2', '3')] + ch.split())]
    k = at('cantor', 2); trio(k + .2, wd('cantor', 2, 'paradise') - .3, .34, .6, 'cb', 3); trio(wd('cantor', 2, 'paradise') - .25, s.end - .1, .30, 1.15, 'vbdo', 2); s = S['between']; trio(s.start + .2, at('between', 1) - .1, .31, .6, 'cb', 4); k = at('between', 1); gr(k, at('between', 1, 1) - .1, .3); [M.put(vibe(hz(('C5 E5', 'C5 D#5')[i % 2].split()[j])), at('between', 1, 1) + .85 * i + .02 * j, .26, -.4 + .8 * (i % 2), .4) for i in range(int((at('between', 2) - at('between', 1, 1)) / .85) + 1) for j in range(2) if at('between', 1, 1) + .85 * i < at('between', 2) - .2]; trio(at('between', 2) + .1, s.end, .31, .7, 'vbd', 6)
    s = S['end']; trio(s.start + .2, at('end', 1) - .3, .30, .8, 'vbdo'); [M.put(vibe(hz(n), 3.), s.start + s.e(1) + .35 + .3 * i, .24, .2, .5) for i, n in enumerate(('A4', 'G#4', 'A3'))]; s = S['credit']; trio(s.start + .3, s.end - 1.4, .27, 1.15, 'vbdo'); [M.put(vibe(hz(n), 3.), s.end - 1.4 + .06 * i, .24, -.3 + .15 * i, .5) for i, n in enumerate(('A3', 'E4', 'B4', 'C5', 'G5'))]
def sounds():
    s = S['hook']; hum(s.start, s.end, .5); [click(s.start + .5 + i / 9, .16 / (1 + .1 * i), -.7 + min(i, 20) * .07) for i in range(26)]; [zap(at('hook', 0, 1) + .1 + i * .13, .07, i + 1, -.7 + i * .1) for i in range(10)]; ding(at('hook', 1) + .75); steps(at('hook', 1) - .3, at('hook', 1) + .6, .12, 9., .6)
    s = S['title']; hum(s.start + .3, s.end, 1.); [zap(s.start + x, .16, k) for x, k in ((.3, 1), (.7, 3), (1.1, 5), (1.6, 9), (3.55, 2))]
    s = S['one']; hum(s.start, s.end, .35); chime(at('one', 1) + .75); steps(s.lines[1]['caps'][1]['end'] - 1.0, at('one', 2, 1) - .4, .16, 9., -.5, 4); steps(at('one', 3) + .5, at('one', 3) + 2., .14, 9., -.7); s = S['bus']; hum(s.start, s.end, .3); engine(s.start, s.start + 2.0, .22); engine(s.start + 1.9, at('bus', 1) - .3, .07, 38, 0, False); chime(at('bus', 1) + .1); steps(wd('bus', 2, 'one'), at('bus', 2, 1), .14, 9., -.6, 4); steps(at('bus', 3) + .3, at('bus', 3) + 2.8, .15, 9., -.6, 4)
    s = S['buses']; hum(s.start, s.end, .3); [engine(s.start + .1 + i * .22, s.start + 1.3 + i * .22, .16 / (1 + .3 * i), 46 + 5 * i, .2 * i - .5) for i in range(6)]; [horn(s.start + 1.6 + .37 * i, 250 + 45 * i, .09 / (1 + .2 * i), -.6 + .25 * i) for i in range(5)]; k = at('buses', 1) + 1.4; q = tt(.5); F.put(flt(N(.5), (900, 5000), 'band') * np.sin(np.pi * q / .5) ** 2 * (1 + .6 * np.sin(2 * np.pi * 31 * q)), k, .10, .2, .2); steps(at('buses', 4), s.end, .10, 7., -.6, 4)
    s = S['lamps']; hum(s.start, s.end, .4); zap(s.start + 1., .12, 2, .5); zap(s.start + 1.4, .12, 5, .5); [click(wd('lamps', 1, w, n), .3, -.6 + .3 * i) for i, (w, n) in enumerate((('on', 0), ('off', 0), ('on', 1), ('on', 2), ('off', 1)))]; [F.put(vibe(hz(('E7', 'B6', 'A6', 'G6')[i % 4]), .8), t, .035, math.sin(i * 2.1), .8) for i, t in enumerate(np.arange(at('lamps', 0, 1) + .2, at('lamps', 1), .17))]
    s = S['diagonal']; hum(s.start, s.end, .3); sw = [s.w(1, 'switch'), s.w(1, 'switch', 1), s.w(1, 'third')] + [s.e(1) + .15 + .22 * i for i in range(NC)]; [click(s.start + x, .34, -.7 + .13 * j) for j, x in enumerate(sw[:NC])]; [zap(at('diagonal', 5) + .9 * i + .05, .09, i, -.3) for i in range(int((s.end - at('diagonal', 5)) / .9))]
    s = S['cantor']; hum(s.start, at('cantor', 1, 1), .3); hum(at('cantor', 1, 1), at('cantor', 2) - .5, .10); [zap(at('cantor', 1) + .1 + i * .4, .09, i, -.8 + .5 * i) for i in range(4)]; zap(wd('cantor', 2, 'paradise') - .3, .15, 7, .3); hum(at('cantor', 2), s.end, .5); s = S['between']; hum(s.start, s.end, .3); [click(at('between', 1, 1) + .85 * i, .34) for i in range(int((at('between', 2) - at('between', 1, 1)) / .85) + 1)]
    s = S['end']; hum(s.start, s.end, .5); steps(s.start + .2, s.start + 2.4, .12, 9., .2); steps(at('end', 1) - .9, at('end', 1) + .3, .10, 5., -.4); r = np.random.default_rng(8)
    for t in np.sort(r.uniform(s.start, S['credit'].end - 1.5, 15)): d = r.uniform(.08, .16); q = tt(d); f0 = r.uniform(2600, 4200); F.put(np.sin(2 * np.pi * np.cumsum(f0 * (1 + r.uniform(-.25, .25) * q / d + .05 * np.sin(2 * np.pi * 30 * q))) / SR) * np.sin(np.pi * q / d) ** 2, t, .045, r.uniform(-.9, .9), .6)
    s = S['credit']; hum(s.start, s.end - .3, .5); zap(s.start + .3, .12, 2, -.4); zap(s.start + .8, .12, 4, .4); k = s.start + s.e(0) - .2; [click(k + .05 * i, .16, -.3) for i in range(10) if r_(4, int((s.e(0) - .2 + .05 * i) * 20)).random() > .5]
if __name__ == '__main__':
    music(); sounds(); t = tt(2.0); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.2) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

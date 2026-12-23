"""The studio band, 1974: python score.py -> build/mix.wav

Drums, electric bass, clavinet through a wah, an analogue lead, three horns, and an audience that does what the sign says."""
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

def kick(): t = tt(.28); return np.sin(2 * np.pi * np.cumsum(56 * (1 + 2.2 * np.exp(-t * 55))) / SR) * np.exp(-t * 13) * np.minimum(t / .001, 1)
def snare(): t = tt(.22); return (np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .6 + flt(N(.22), (900, 8000), 'band') * np.exp(-t * 20)) * .8
def hat(o=False): d = .22 if o else .05; t = tt(d); return flt(N(d), 6500, 'high') * np.exp(-t * (14 if o else 80)) * .5
def bongo(f): t = tt(.16); return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.exp(-t * 50))) / SR) * np.exp(-t * 24)
def clap(): t = tt(.16); return flt(N(.16), (900, 3600), 'band') * (np.exp(-t * 34) + sum(np.exp(-np.abs(t - x) * 420) for x in (.0, .011, .021))) * .5
@lru_cache(None)
def bass(f, d=.3): t = tt(d + .05); x = sum(np.sin(2 * np.pi * f * k * t) / k ** .9 * np.exp(-t * (2 + k * 2.4)) for k in range(1, 12)); return x * np.minimum(t / .004, 1) * np.minimum((d + .05 - t) / .05, 1) * .55
@lru_cache(None)
def clav(f, d=.13, w=0):
    """A clavinet, and a foot on the wah."""
    t = tt(d + .03); x = sum(np.sin(2 * np.pi * f * k * t + k) / k ** .55 for k in range(1, 18) if f * k < 9000); c = 500 + 1500 * (w % 4) / 3; return flt(x, (c * .7, c * 1.6), 'band', 1) * np.exp(-t * 9) * np.minimum(t / .002, 1) * np.minimum((d + .03 - t) / .03, 1) * .30
def horn(f, d, v=1.): n = int((d + .06) * SR); t = np.arange(n) / SR; a = np.minimum(t / .035, 1) * np.minimum(np.maximum(d + .06 - t, 0) / .06, 1); return sum(np.sin(2 * np.pi * f * k * t * (1 + .002 * np.sin(2 * np.pi * 5.2 * t)) + k * .7) / k ** (.75 + .55 * np.exp(-t * 14)) for k in range(1, 14) if f * k < 9000) * a * v * .15
def moog(f, d, v=1., f0=None): n = int((d + .08) * SR); t = np.arange(n) / SR; fr = f + ((f0 or f) - f) * np.exp(-t * 30); ph = np.cumsum(fr * (1 + .006 * np.sin(2 * np.pi * 5.6 * t) * np.minimum(t / .25, 1))) / SR; x = 2 * (ph % 1) - 1 + .6 * (2 * ((ph * 1.006) % 1) - 1); return flt(x, 2300, 'low') * np.minimum(t / .012, 1) * np.minimum(np.maximum(d + .08 - t, 0) / .08, 1) * v * .20
HOOK = 'E5 1 G5 1 A5 2 - 1 A5 1 G5 1 E5 1 D5 1 E5 1 G5 2 E5 2 - 2 E5 1 G5 1 A5 2 - 1 C6 1 A5 1 G5 1 E5 1 D5 1 C5 2 D5 2 - 2'; CH = [('A2', 'G4 C5 E5'), ('D3', 'F#4 A4 C5'), ('F2', 'A4 C5 E5'), ('G2', 'F4 B4 D5')]
def line(a, s_, q, inst, g=.3, pan=0., until=1e9):
    t = a
    for n, d in zip(s_.split()[::2], map(float, s_.split()[1::2])): n != '-' and t < until - .1 and M.put(inst(hz(n), min(d * q * .85, until - t)), t, g, pan, .25); t += d * q
    return t
def band(a, b, q=.118, g=1., who='dbchm', bar=0, fill=False):
    """d drums, b bass, c clavinet, h horns, m the tune. q is a sixteenth."""
    i = bar; t = a; k0 = 0
    while t < b - .1:
        r, ch = CH[i % 4]; on = lambda k: t + q * (k + (.10 if k % 2 else 0)); ok = lambda k: on(k) < b - .08
        if 'd' in who: [M.put(kick(), on(k), .46 * g, 0, .05) for k in (0, 3, 8, 10) if ok(k)]; [(M.put(snare(), on(k), .30 * g, .08, .2), M.put(clap(), on(k), .18 * g, -.2, .3)) for k in (4, 12) if ok(k)]; [M.put(hat(k == 14), on(k), .13 * g * (1 if k % 4 else .7), .35, .1) for k in range(0, 16, 2) if ok(k)]; [M.put(bongo((330, 250, 420)[k % 3]), on(k), .10 * g, -.5, .2) for k in (1, 3, 6, 7, 11, 13, 15) if ok(k)]
        if 'b' in who: [M.put(bass(hz(r) * m, q * L_), on(k), .46 * g, 0, .05) for k, m, L_ in ((0, 1, 2.4), (3, 1, .9), (6, 2, .8), (7, 1.782, .8), (8, 1, 1.8), (11, 1.498, .9), (13, 1.782, .8), (14, 2, 1.4)) if ok(k)]
        if 'c' in who: [M.put(clav(hz(n), .11, k), on(k), .19 * g, -.45, .15) for k in (0, 2, 3, 6, 7, 9, 10, 12, 14, 15) if ok(k) for n in ch.split()[:2]]
        if 'h' in who: [M.put(horn(hz(n), q * L_), on(k), .22 * g, .3 - .3 * j, .3) for k, L_ in ((0, 1.2), (6, .9), (14, 1.6)) if ok(k) and (i % 2 or k == 0) for j, n in enumerate(ch.split())]
        t += q * 16; i += 1
    if 'm' in who:
        t = a
        while t < b - .3: t = line(t, HOOK, q, lambda f, d: moog(f, d, 1.), .34 * g, .1, b)
def sting(t, up=True, g=.4): [M.put(horn(hz(n), .16 if i < 2 else .7), t + .12 * i, g, -.3 + .3 * j, .4) for i, c_ in enumerate((('C5 E5 G5', 'D5 F#5 A5', 'E5 G#5 B5') if up else ('E5 G5 B5', 'D#5 F#5 A#5', 'D5 F5 A5'))) for j, n in enumerate(c_.split())]; M.put(kick(), t + .24, .5, 0, .1); M.put(snare(), t + .24, .3, 0, .3)
def ding(t, g=.3, f=1568): z = tt(1.4); F.put((np.sin(2 * np.pi * f * z) * np.exp(-z * 3.4) + .5 * np.sin(2 * np.pi * f * 2.76 * z) * np.exp(-z * 7)) * np.minimum(z / .001, 1), t, g * .5, 0, .4)
def buzzer(t, d=.6, g=.3): z = tt(d); F.put(flt(np.sign(np.sin(2 * np.pi * 118 * z)) + np.sign(np.sin(2 * np.pi * 125 * z)), 2600, 'low') * np.minimum(z / .01, 1) * np.minimum((d - z) / .03, 1), t, g * .35, 0, .25)
def claps(a, b, g=.16, n=46):
    r = r_(int(a * 100), 5); T = r.uniform(a, b, int(n * (b - a) * 4)); z = tt(.05); [F.put(flt(r.normal(0, 1, len(z)), (r.uniform(700, 1500), r.uniform(2200, 5200)), 'band') * np.exp(-z * r.uniform(70, 140)), t, g * r.uniform(.25, 1) * min(1, (t - a) / .4 + .1, (b - t) / .8), r.uniform(-.9, .9), .7) for t in T]
def voices(t, d, f0, f1, g=.1, n=9, form=(700, 1200), seed=0):
    """An audience says one vowel."""
    r = r_(int(t * 100), seed)
    for i in range(n): dd = d * r.uniform(.8, 1.1); z = tt(dd); f = np.interp(z, (0, dd * .35, dd), (f0, f1, f1 * .92)) * r.choice((.5, 1., 1.26)) * r.uniform(.95, 1.05); ph = 2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * r.uniform(4, 6.5) * z + i))) / SR; x = sum(np.sin(k * ph) / k ** .6 * sum(np.exp(-((f.mean() * k - q) / 190) ** 2) for q in form) for k in range(1, 22)); F.put(x * np.sin(np.pi * z / dd) ** .7, t + r.uniform(0, .12), g / math.sqrt(n), r.uniform(-.8, .8), .5)
def laugh(t, g=.10, n=7, d=1.3):
    r = r_(int(t * 100), 9)
    for i in range(n):
        f = r.uniform(150, 330); u = t + r.uniform(0, .25)
        for j in range(int(d / .17)): z = tt(.10); F.put(sum(np.sin(2 * np.pi * f * (1 - .02 * j) * k * z) / k ** .7 * (np.exp(-((f * k - 750) / 260) ** 2) + .5 * np.exp(-((f * k - 1250) / 260) ** 2)) for k in range(1, 14)) * np.sin(np.pi * z / .10) ** .8, u + j * r.uniform(.155, .185), g * (1 - j / 9) * r.uniform(.6, 1), r.uniform(-.8, .8), .5)
def baa(t, d=.7, g=.3, f=330): z = tt(d); w = 1 + .05 * np.sign(np.sin(2 * np.pi * 9.5 * z)) * 0 + .045 * np.sin(2 * np.pi * 10.5 * z); ph = 2 * np.pi * np.cumsum(f * w * np.interp(z, (0, .1, d), (.9, 1.05, .92))) / SR; F.put(sum(np.sin(k * ph) / k ** .5 * (np.exp(-((f * k - 850) / 300) ** 2) + .8 * np.exp(-((f * k - 1900) / 400) ** 2)) for k in range(1, 20)) * (.65 + .35 * np.sin(2 * np.pi * 10.5 * z)) * np.minimum(z / .04, 1) * np.minimum((d - z) / .12, 1), t, g * .5, .15, .3)
def drumroll(a, b, g=.13): [F.put(snare(), t, g * (.35 + .65 * (t - a) / (b - a)), .1 * (-1) ** i, .25) for i, t in enumerate(np.arange(a, b, .043))]
def zip_(t, d=.6, up=True, g=.10): z = tt(d); f = np.interp(z, (0, d), (260, 1100) if up else (1100, 240)); F.put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(z / .02, 1) * np.minimum((d - z) / .05, 1), t, g, 0, .3)
def snow(t, d, g=.10): F.put(flt(N(d), (400, 9000), 'band'), t, g, 0, .05)
c = lambda k, *a: S[k].start + S[k].c(*a); e = lambda k, l: S[k].start + S[k].e(l); has = lambda k, l, x: any(q[0].lower().strip('.,?!') == x for q in S[k].lines[l]['words']); w = lambda k, l, x, n=0, alt=None: S[k].start + S[k].w(l, x, n) if has(k, l, x) else alt
def music():
    on = c('hook', 0) - .5; band(on, S['hook'].end, .118, .72, 'dbch'); s = S['title']; band(s.start, s.end + .05, .115, 1.3, 'dbchm'); s = S['doors']; band(s.start + .1, c('doors', 2) - .2, .122, .55, 'dbc'); o3 = w('doors', 1, 'open') - .1
    [M.put(bass(hz(n), .28), t, .42, 0, .1) for i, t in enumerate(np.arange(c('doors', 2), c('doors', 3) - .3, .44)) for n in (('A2', 'C3', 'D3', 'D#3', 'D3', 'C3')[i % 6],)]; band(c('doors', 3), c('doors', 4) - .3, .122, .5, 'dbc', 1); sting(c('doors', 4) - .05, True, .42)
    s = S['letters']; band(s.start + .1, c('letters', 0, 1) - .1, .125, .5, 'bc', 2); band(c('letters', 0, 1), c('letters', 1, 1) - .3, .108, .62, 'dbch'); sting(c('letters', 1, 1) + .1, True, .36); s = S['thousand']; band(s.start + .1, c('thousand', 1) - .3, .104, .72, 'dbch', 1); band(c('thousand', 1), c('thousand', 3) - .3, .125, .48, 'dbc'); q = w('thousand', 3, 'won', alt=c('thousand', 3) + 1) - .6; sting(q + .75, False, .30)
    s = S['party']; band(s.start + .1, c('party', 1) - .1, .112, .75, 'dbchm', 0); band(c('party', 1), c('party', 2) - .1, .125, .42, 'bc', 2); band(c('party', 2), c('party', 3) - .1, .115, .60, 'dbch'); band(c('party', 3), s.end - .2, .104, .70, 'dbch', 1)
    s = S['test']; k = s.start + .3          # a round without the band: a vibraphone-like clock and one held horn
    while k < s.end - .6: i = int((k - s.start) / .62); z = tt(1.5); f = hz(('A4', 'E5', 'C5', 'E5', 'G4', 'D5', 'B4', 'D5')[i % 8]); M.put(np.sin(2 * np.pi * f * z) * np.exp(-z * 3) * np.minimum(z / .003, 1) * .4, k, .26, .3 * (-1) ** i, .5); i % 4 == 0 and M.put(bass(hz(('A2', 'F2', 'G2', 'E2')[(i // 4) % 4]), 1.6), k, .34, 0, .2); k += .62
    s = S['wheel']; band(s.start + .1, c('wheel', 1) - .15, .118, .60, 'dbc', 1); a = c('wheel', 1); b_ = c('wheel', 2) - .3; [M.put(horn(hz(n), .30, .6), t, .18, 0, .5) for i, t in enumerate(np.arange(a, b_, .5)) for n in (('A3 C4 E4', 'E3 C4 E4', 'G#3 B3 E4', 'E3 B3 D4')[(i // 2) % 4].split()[(i % 2) * 1:(i % 2) * 1 + 2])]; [M.put(bass(hz(n), 1.9), t, .4, 0, .3) for n, t in (('A2', c('wheel', 2)), ('E2', c('wheel', 2) + 2.2))]
    s = S['end']; band(s.start + .1, c('end', 1) - .2, .120, .60, 'dbch'); band(c('end', 1), c('end', 2) - .7, .125, .40, 'bc', 2); g_ = c('end', 2) + .55; band(g_, s.end + .05, .112, 1.2, 'dbchm'); s = S['credit']; band(s.start + .05, s.end - 1.25, .115, 1.05, 'dbchm')
def sounds():
    on = c('hook', 0) - .5; z = tt(on - .75); F.put(np.sin(2 * np.pi * 1000 * z) * np.minimum(z / .02, 1), .50, .035, 0, 0); F.put(flt(N(.08), (300, 5000), 'band') * np.exp(-tt(.08) * 70), .02, .5, 0, .1); snow(.05, .5, .06); snow(on - .25, .5, .13); baa(1.15, .5, .16); claps(on + .1, on + 3.4, .15); claps(S['title'].start, S['title'].end, .10); [zip_(S['title'].start + x, .3, True, .05) for x in (.1, .5, 1.)]; baa(S['title'].start + 2.7, .6, .20)
    [ding(t, .22, f) for t, f in ((w('doors', 0, 'car', alt=c('doors', 0) + 2) - .2, 1318), (w('doors', 0, 'goats', alt=c('doors', 0, 1) + 1) - .2, 880), (w('doors', 0, 'goats', alt=c('doors', 0, 1) + 1), 784))]; o3 = w('doors', 1, 'open') - .1; drumroll(o3 - 1.0, o3 + .05); zip_(o3, .6, True, .08); baa(o3 + .75, .8, .32); laugh(o3 + 1.3, .09); [ding(c('doors', 2) + 2.2 + .42 * i, .08, 2093 if i % 2 else 1760) for i in range(5)]; [ding(t, .14, 1046) for t in (c('doors', 3, 1) + 1., c('doors', 3, 1) + 1.2)]; buzzer(e('doors', 3) + .12, .35, .22); claps(c('doors', 4) + .1, S['letters'].start + .6, .10)
    a, p, r = c('letters', 0, 1), c('letters', 1), c('letters', 1, 1); g = r_(6); [F.put(flt(N(.07), (900, 5200), 'band') * np.exp(-tt(.07) * 60), t, .05, g.uniform(-.9, .9), .15) for t in g.uniform(a + .6, r, 90)]; [voices(p + .15 + .45 * i, .4, 260, 190, .10, 6, (450, 900), i) for i in range(int((r - p) / .45))]; ding(r + .1, .3); voices(r + .5, .9, 300, 210, .08, 8, (600, 1000)); s0 = S['thousand'].start; a = s0 + .3 + .6; b_ = w('thousand', 0, 'nineteen', alt=c('thousand', 1) - 3); [F.put(np.sin(2 * np.pi * (1500 if STAY[int(i * 11) % 1000] else 2100) * tt(.025)) * np.exp(-tt(.025) * 160), a + (b_ - a) * (i / 90) ** (1 / 1.3), .07, .5 * (-1) ** i, .2) for i in range(90)]; ding(b_, .28)
    mv = w('thousand', 2, 'moved') - .1; q = w('thousand', 2, 'opened') - .2; zip_(q, .6, True, .08); baa(q + .8, .5, .20); zip_(mv, .7, False, .08); ding(mv + .85, .3, 1760); o1 = w('thousand', 3, 'won', alt=c('thousand', 3) + 1) - .6; drumroll(o1 - .7, o1); zip_(o1, .6, True, .08); baa(o1 + .8, 1.0, .40); laugh(o1 + 1.5, .12, 9, 1.6)
    s = S['party']; [F.put(np.sin(2 * np.pi * np.cumsum(500 * (1 + 1.4 * tt(.06) / .06)) / SR) * np.sin(np.pi * tt(.06) / .06), s.start + .3 + i / 9, .06, -.8 + 1.6 * ((i % 8) / 8), .2) for i in range(23)]; z = tt(.8); F.put(flt(np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(z, (0, .15, .8), (380, 620, 560)) * (1 + .03 * np.sin(2 * np.pi * 26 * z))) / SR)), 2600, 'low') * np.sin(np.pi * z / .8) ** .5, s.start + 2.4, .05, .4, .3); k = w('party', 2, 'pairs', alt=c('party', 2) + 1) - .2; [F.put(np.sin(2 * np.pi * (500 + 9 * i) * tt(.03)) * np.exp(-tt(.03) * 110), k + 2.4 * i / 100, .05, .6 * sin(i), .2) for i in range(100)]; ding(k + 2.45, .28, 1760); a = c('party', 3) + .3; b_ = c('party', 3, 1) + .5; [F.put(np.sin(2 * np.pi * (1900 if SAME[int(i * 11) % 1000] else 1300) * tt(.025)) * np.exp(-tt(.025) * 160), a + (b_ - a) * i / 80, .06, .5 * (-1) ** i, .2) for i in range(80)]; ding(b_, .26); baa(b_ + .9, .6, .24); laugh(b_ + 1.6, .08); claps(b_ + .6, s.end, .08)
    b_ = S['wheel'].start; n = int((S['wheel'].end - b_) * SR); t = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (300, 1500), 'band') * (.6 + .4 * np.sin(2 * np.pi * 1.1 * t)) * np.minimum(t / .5, 1) * np.minimum((n / SR - t) / .5, 1), b_, .04, -.2, .2); [F.put(np.sin(2 * np.pi * 2600 * tt(.02)) * np.exp(-tt(.02) * 260), b_ + .3 + .29 * i + .002 * i * i, .05, -.2, .3) for i in range(18)]; [ding(c('wheel', 0) + i / 3.4 + .1, .12, 988) for i in range(10)]; voices(c('wheel', 1) + 6.2, 1.2, 280, 170, .10, 9, (600, 1000)); [F.put(np.sin(2 * np.pi * 3300 * tt(.03)) * np.exp(-tt(.03) * 190), t, .05, .2, .3) for t in np.arange(c('wheel', 1), c('wheel', 2) - .8, .16)]
    s = S['end']; [ding(t, .18, f) for t, f in zip([w('end', 0, 'host', alt=c('end', 0)) - .4, w('end', 0, 'pairs', alt=c('end', 0) + 2) - .4, w('end', 0, 'people', alt=c('end', 0) + 3) - .4, c('end', 0, 1)], (1046, 1174, 1318, 1568))]; voices(e('end', 1) - .1, 1.0, 300, 190, .12, 10, (650, 1050)); g0 = c('end', 2) - .3; drumroll(g0 - 1.1, g0 + .05); zip_(g0 - .5, .6, True, .08); d = 3.6; z = tt(d); f = 58 + 60 * np.minimum(z / 2.4, 1) + 8 * np.sin(2 * np.pi * .7 * z); F.put(flt(np.tanh(2.4 * sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k ** .8 for k in range(1, 14))), (60, 1500), 'band') * np.minimum(z / .2, 1) * np.minimum((d - z) / 1.2, 1), g0 + .3, .20, .2, .2); [F.put(flt(np.sign(np.sin(2 * np.pi * 415 * tt(x))) + np.sign(np.sin(2 * np.pi * 523 * tt(x))), 2400, 'low') * np.minimum((x - tt(x)) / .02, 1), g0 + t0, .06, .2, .4) for t0, x in ((1.25, .16), (1.5, .4))]; baa(g0 + .65, .9, .40); claps(g0 + .3, s.end + 1.5, .20); claps(S['credit'].start, S['credit'].end - 1.4, .09); q = S['credit'].end - 1.15; F.put(flt(N(.08), (300, 5000), 'band') * np.exp(-tt(.08) * 70), q, .5, 0, .1); z = tt(.7); F.put(np.sin(2 * np.pi * np.cumsum(np.interp(z, (0, .7), (2400, 90))) / SR) * np.exp(-z * 4), q + .02, .06, 0, .1)
if __name__ == '__main__':
    music(); sounds(); t = tt(2.0); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.2) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / .3, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

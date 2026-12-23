"""A hornpipe that is treated as every map treats the world: python score.py -> build/mix.wav

On Mercator's map the notes grow longer the higher they are. On the map of equal areas every note is the same length. Where the world is
cut open, so is the tune, and with the south on top it is played upside down."""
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

def box(f, d, v=1.): return (reed(f, d, v) + reed(f * 1.006, d, v) * .8) * .62
def whistle(f, d, v=1.): return recorder(f * 2, d, v * .55)
INST = dict(box=(box, .34, .35), fiddle=(fiddle, .36, -.35), rec=(recorder, .30, -.2), whistle=(whistle, .30, .15), lute=(lute, .34, .4))
G0 = 'G4 B4 D5 G5 F#5 A5 G5 D5 E5 C5 E5 G5 F#5 D5 C5 A4 B4 G4 B4 D5 G5 B5 A5 F#5 G5 E5 D5 C5 B4 A4 G4 G4'.split(); GB = 'G2 D3 C3 D3 G2 E3 D3 G2'.split(); GC = 'B3-D4 A3-D4 C4-E4 C4-F#4 B3-D4 B3-E4 C4-F#4 B3-D4'.split()
def tune(a, b, how='plain', q=.17, g=1., who=('fiddle', 'box'), band=True):
    """Play the hornpipe from a until b, the way this map would."""
    t, i = a, 0
    while t < b - .15:
        n = G0[i % 32]; f = hz(n); h = 12 * math.log2(f / hz('G4')); d = q * (1.32 if i % 2 == 0 else .68)
        if how == 'merc': d = q * .62 * 2 ** (h / 9.)
        if how == 'equal': d = q
        if how == 'flip': f = hz('D5') * hz('G4') / f
        if how == 'cut' and i % 8 == 7: t += q * 2.4; i += 1; continue
        if how == 'heart': d = q * 1.9; f = f / 2 if i % 4 == 3 else f
        for w in who: x, v, p = INST[w]; M.put(x(f, d * .92) if w != 'lute' else x(f), t, v * g * (1.1 if i % 4 == 0 else .85), p, .3)
        if band and i % 4 == 0:
            k = (i // 4) % 8; M.put(lute(hz(GB[k])), t, .34 * g, .1, .15); [M.put(lute(hz(c)), t + d * 2, .13 * g, .4, .2) for c in GC[k].split('-')]; M.put(tabor(105), t, .20 * g, 0, .2); M.put(tabor(180), t + d * 2, .08 * g, 0, .2)
        t += d; i += 1
    return t
def bed(a, b, g=1., q=.42, bar=0):
    """Something to talk over: a cittern and a held note."""
    t, i = a, bar
    while t < b - .4: k = i % 8; M.put(lute(hz(GB[k]), 2.2), t, .28 * g, .1, .2); [M.put(lute(hz(c)), t + q * (1 + j), .15 * g, .35 - .3 * j, .25) for j, c in enumerate((GC[k] + '-' + GC[k].split('-')[0]).split('-'))]; t += q * 4; i += 1
    x = box(hz('G3'), max(b - a - .1, .2), .5); M.put(x * np.minimum(np.arange(len(x)) / SR / 1.2, 1), a, .16 * g, -.3, .3)
def rustle(t, d=.5, g=.12, pan=0.): q = tt(d); F.put(flt(N(d), (1200, 9000), 'band') * np.abs(flt(N(d), 28, 'low')) * 9 * np.sin(np.pi * q / d) ** .7, t, g, pan, .2)
def scratch(a, b, g=.05, pan=0.):
    t = a
    while t < b - .05: d = R.uniform(.05, .15); q = tt(d); F.put(flt(N(d), (2400, 8000), 'band') * np.sin(np.pi * q / d), t, g, pan, .15); t += d + R.uniform(.01, .07)
def surf(a, b, g=.05): n = int((b - a) * SR); t = np.arange(n) / SR; F.put(flt(R.normal(0, 1, n), (180, 1500), 'band') * (.35 + .65 * np.sin(np.pi * t / 4.3) ** 2) * np.minimum(t / .5, 1) * np.minimum((b - a - t) / .5, 1), a, g, 0, .2)
def gull(t, g=.05, pan=0.): [F.put(sum(np.sin(2 * np.pi * np.cumsum((1250 - 420 * q / .28 + 120 * np.sin(np.pi * q / .28)) * k) / SR) / k for k in (1, 2, 3)) * np.sin(np.pi * q / .28), t + .36 * i, g, pan, .7) for i in range(3) for q in (tt(.28),)]
def growl(t, d=.6, up=False, g=.16, pan=.2): q = tt(d); f = (90 + (70 * q / d if up else -25 * q / d)) * (1 + .12 * np.sin(2 * np.pi * 19 * q)); ph = 2 * np.pi * np.cumsum(f) / SR; F.put(flt(np.tanh(2 * sum(np.sin(k * ph) / k for k in range(1, 14))), (100, 1500), 'band') * np.sin(np.pi * q / d) ** .6, t, g, pan, .3)
def pop(t, g=.18, f=420, pan=0.): q = tt(.09); F.put(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * q / .09)) / SR) * np.sin(np.pi * q / .09), t, g, pan, .2)
def snap(t, g=.4): q = tt(.35); F.put(flt(N(.35), (700, 7000), 'band') * np.exp(-q * 60) + .5 * np.sin(2 * np.pi * 1450 * q) * np.exp(-q * 18) + .3 * np.sin(2 * np.pi * 2330 * q) * np.exp(-q * 22), t, g * .6, 0, .3)
def slide(t, d, f0, f1, g=.12, pan=0.): q = tt(d); F.put(np.sin(2 * np.pi * np.cumsum(np.interp(q, (0, d), (f0, f1))) / SR) * np.minimum(q / .04, 1) * np.minimum((d - q) / .06, 1), t, g, pan, .3)
c = lambda k, *a: S[k].start + S[k].c(*a); w = lambda k, l, x, n=0: S[k].start + S[k].w(l, x, n); e = lambda k, l: S[k].start + S[k].e(l)
def music():
    s = S['hook']; tune(s.start + .3, c('hook', 1) - .1, 'merc', .19, .62, ('box',)); tune(c('hook', 1) - .05, w('hook', 1, 'and') - .1, 'equal', .13, .75, ('fiddle',)); tune(w('hook', 1, 'and') - .05, c('hook', 2) - .1, 'plain', .15, .75, ('rec',)); bed(c('hook', 2), s.end, .9); s = S['title']; tune(s.start + .1, s.end - .1, 'plain', .155, 1.25, ('fiddle', 'box', 'whistle'))
    s = S['orange']; bed(s.start + .1, c('orange', 0, 1) - .1, .8); tune(c('orange', 0, 1), c('orange', 1) - .2, 'cut', .15, .6, ('rec',)); bed(c('orange', 1), c('orange', 1, 1) - .1, .8, bar=2); tune(c('orange', 1, 1) + .2, c('orange', 2) - .2, 'plain', .22, .5, ('lute',), False); bed(c('orange', 2), c('orange', 2, 1) - .1, .85, bar=4); z = w('orange', 2, 'sizes') - .5; tune(c('orange', 2, 1), z - .05, 'merc', .19, .6, ('box',)); tune(z, w('orange', 2, 'both') - .5, 'equal', .14, .65, ('fiddle',)); tune(c('orange', 3) + .1, s.end, 'cut', .16, .55, ('rec', 'lute'))
    s = S['mercator']; tune(s.start + .2, c('mercator', 1) - .2, 'merc', .20, .7, ('box', 'lute')); bed(c('mercator', 1), w('mercator', 1, 'compass') - .4, .8); tune(w('mercator', 1, 'compass') - .3, e('mercator', 1) + .3, 'plain', .15, .7, ('whistle', 'box')); [M.put(fiddle(hz(n), d_), c('mercator', 2) + t0, .34, -.2, .5) for n, t0, d_ in (('D4', 0, 1.1), ('F4', 1.1, .5), ('E4', 1.6, .5), ('D4', 2.1, .9))]; tune(c('mercator', 3) + .1, s.end - .1, 'merc', .20, .72, ('box', 'fiddle'))
    s = S['greenland']; bed(s.start + .1, c('greenland', 0, 1) + .2, .8); g0 = c('greenland', 0, 1) + .3; [M.put(lute(hz(n), .7), g0 + .24 * i, .34, -.4 + .07 * i, .2) for i, n in enumerate('G4 D4 G4 D4 E4 B3 E4 B3 C4 G3 C4 G3 A3 D3 F#3 D3'.split()) if g0 + .24 * i < c('greenland', 1) - .1]; [M.put(box(hz(n), .5), c('greenland', 1) + .7 + .5 * i, .26, .2, .3) for i, n in enumerate(('E4', 'D#4'))]; bed(c('greenland', 2), s.end, .85, bar=4); [M.put(lute(hz(G0[i % 16]), .9), c('greenland', 2) + .3 + .17 * i, .24, .5, .25) for i in range(14)]
    s = S['equal']; tune(s.start + .2, c('equal', 1) - .1, 'equal', .15, .72, ('fiddle', 'lute')); tune(c('equal', 1) + .1, c('equal', 2) - .2, 'heart', .15, .55, ('box',)); tune(c('equal', 2), w('equal', 2, 'fold') - .1, 'plain', .17, .65, ('rec',)); tune(w('equal', 2, 'fold'), c('equal', 2, 1) - .1, 'heart', .11, .8, ('fiddle', 'rec')); tune(c('equal', 2, 1), c('equal', 3) - .4, 'cut', .15, .75, ('box', 'fiddle')); bed(c('equal', 3), s.end, .7, bar=4)
    s = S['flight']; tune(s.start + .2, c('flight', 1) - .1, 'merc', .19, .62, ('whistle',)); tune(c('flight', 1), s.end - .1, 'plain', .16, .75, ('whistle', 'fiddle')); s = S['up']; x = w('up', 0, 'east') - .4; tune(s.start + .2, x, 'plain', .17, .65, ('box',)); [M.put(lute(hz(n), 1.6), x + .3 * i, .28, .2, .4) for i, n in enumerate('D3 A3 D4 E4 F4 E4 D4 A3 G3 A3 D4 F4 E4 C4 D4 A3 D3 A3 D4'.split()) if x + .3 * i < c('up', 1) - .1]; tune(c('up', 1) + .2, c('up', 2, 1) - .1, 'flip', .17, .72, ('box', 'rec')); bed(c('up', 2, 1), s.end, .8)
    s = S['agloe']; bed(s.start + .1, c('agloe', 1) - .1, .8); [M.put(lute(hz(n), .8), c('agloe', 1) + .42 * i, .32, 0, .2) for i, n in enumerate('E3 F#3 G3 F#3 E3 D#3 E3 B2'.split() * 2) if c('agloe', 1) + .42 * i < c('agloe', 2) - .3]; [M.put(fiddle(hz(n), .16), c('agloe', 2) + .2 * i, .16 + .012 * i, -.3, .3) for i, n in enumerate('E4 F4 E4 F4 F#4 G4 F#4 G4 G#4 A4'.split()) if c('agloe', 2) + .2 * i < w('agloe', 2, 'got') - .15]; [M.put(box(hz(n), .5), w('agloe', 2, 'got') - .1, .24, .2 * i - .2, .3) for i, n in enumerate(('G4', 'B4', 'D5'))]; bed(c('agloe', 3), c('agloe', 3, 1) - .1, .75, bar=3); tune(c('agloe', 3, 1) + .1, c('agloe', 4) - .2, 'plain', .17, .6, ('lute', 'box')); tune(e('agloe', 4) + .2, s.end, 'plain', .15, .9, ('fiddle', 'box'))
    s = S['mile']; bed(s.start + .1, c('mile', 0, 1) - .1, .75); tune(c('mile', 0, 1), c('mile', 1) - .2, 'heart', .10, .55, ('rec', 'lute')); [M.put(box(hz(n), .3), c('mile', 1) + 1.4 + .42 * i, .26, .2, .2) for i, n in enumerate('G3 G3 A#3 G3 C4 A#3 G3 F3'.split()) if c('mile', 1) + 1.4 + .42 * i < c('mile', 1, 1) + 2]; bed(c('mile', 1, 1) + 1.8, c('mile', 2) - .2, .7, bar=5); tune(c('mile', 2), s.end - .1, 'plain', .17, .7, ('whistle', 'box'))
    s = S['end']; [M.put(lute(hz(n), 2.6), s.start + .3 + .55 * i, .27, -.2 + .1 * (i % 5), .4) for i, n in enumerate('G3 D4 B4 D5 E3 B3 G4 B4 C3 G3 E4 G4 D3 A3 F#4 A4'.split()) if s.start + .3 + .55 * i < c('end', 1) - .2]; tune(c('end', 1) - .05, w('end', 1, 'this', 1) - .15, 'merc', .19, .6, ('box',)); tune(w('end', 1, 'this', 1) - .1, c('end', 1, 1) - .2, 'equal', .14, .6, ('fiddle',)); tune(c('end', 1, 1) - .1, c('end', 2) - .2, 'heart', .12, .7, ('rec',)); bed(c('end', 2), e('end', 2) + .1, .8); [M.put(whistle(hz(n), .22), c('end', 3) + 1.0 + .2 * i, .34, .5, .4) for i, n in enumerate('G4 B4 D5 G5'.split())]
    s = S['credit']; tune(s.start + .2, s.end - 1.3, 'plain', .155, 1.1, ('fiddle', 'box', 'whistle')); [M.put(lute(hz(n), 2.6), s.end - 1.3 + .04 * i, .34, 0, .4) for i, n in enumerate(('G2', 'D3', 'G3', 'B3', 'D4', 'G4'))]; [M.put(box(hz(n), .7), s.end - 1.3, .22, .2, .4) for n in ('G4', 'B4', 'D5')]
def sounds():
    surf(0, S['title'].end, .05); gull(S['hook'].start + .5, .04, -.5); gull(S['title'].start + 2.4, .05, .5); rustle(c('hook', 1) - .1, .7); rustle(w('hook', 1, 'and') - .1, .7); growl(c('hook', 2) + 1.0, .6, True); growl(c('hook', 2, 1) + .9, .4, True, .12)
    x = w('orange', 0, 'draw'); scratch(x, x + 1.0, .06); k = c('orange', 0, 1); [rustle(k + .3 * i, .45, .16, -.6 + .3 * i) for i in range(6)]; q = tt(1.7); k = w('orange', 1, 'stretch') - .1; F.put(np.sign(np.sin(2 * np.pi * np.cumsum(40 + 90 * (q / 1.7) ** 2) / SR)) * flt(N(1.7), (500, 2600), 'band') * np.minimum(q / .1, 1) * np.minimum((1.7 - q) / .1, 1), k, .07, .2, .15); pop(c('orange', 1, 1), .22, 300); growl(w('orange', 1, 'dislikes'), .4, False, .05); rustle(c('orange', 2, 1) - .1, .4); rustle(w('orange', 2, 'sizes') - .6, .4)
    s = S['mercator']; [rustle(s.start + .3 + .17 * i, .16, .10, -.1 + .5 * ((i % 6) / 6)) for i in range(18)]; surf(c('mercator', 0, 1), c('mercator', 3), .06); gull(c('mercator', 1) + 3., .04, .4); x = w('mercator', 1, 'line'); scratch(x - .3, x + 1.0, .07); q = tt(.16); F.put(np.sin(2 * np.pi * np.cumsum(1500 - 3500 * q) / SR) * np.exp(-q * 22), e('mercator', 2) + .2, .10, .1, .8); slide(c('mercator', 3) + .3, max(e('mercator', 3) - c('mercator', 3) - .5, .5), 300, 900, .035)
    s = S['greenland']; g0 = c('greenland', 0, 1) + .3; g1 = c('greenland', 1) - .1; pop(s.start + .9, .16); slide(g0, g1 - g0, 760, 240, .05, .1); [pop(t, .10, 200 + 30 * (i % 2), -.2 + .04 * i) for i, t in enumerate(np.arange(g0, g1, .449 / 2))]; growl(g0 + 1.4, .4, True, .10, -.5); [pop(c('greenland', 2) + .3 + .17 * (i + 1), .16, 240 + 22 * i, .5) for i in range(14)]; q = tt(1.6); F.put(np.sin(2 * np.pi * np.cumsum(420 + 60 * np.sin(2 * np.pi * 2.2 * q)) / SR) * flt(N(1.6), 60, 'low') * 6 * np.sin(np.pi * q / 1.6), c('greenland', 2) + .4, .05, 0, .3)
    k = c('equal', 1); [F.put(np.sin(2 * np.pi * np.cumsum(900 + 1400 * q_ / .06) / SR) * np.exp(-q_ * 50), t, .07, R.uniform(-.6, .6), .7) for q_ in (tt(.08),) for t in np.arange(k + 1.2, c('equal', 2) - .2, .33)]; rustle(c('equal', 2) - .1, .8); rustle(w('equal', 2, 'fold') - .1, 1.); k = c('equal', 2, 1) + 1.; [F.put(flt(N(.12), (2500, 9000), 'band') * np.sin(np.pi * tt(.12) / .12), k - .5 + .2 * i, .10, .1 * i, .2) for i in range(3)]; growl(k + .4, .8, True, .22); growl(e('equal', 3) + .1, .5, False, .16)
    s = S['flight']; n = int((s.dur - .4) * SR); t = np.arange(n) / SR; F.put(flt(np.tanh(sum(np.sin(2 * np.pi * 88 * k * t * (1 + .002 * np.sin(2 * np.pi * .8 * t)) + k) / k ** .8 for k in range(1, 9))), 700, 'low') * (.7 + .3 * np.sin(2 * np.pi * 11 * t)) * np.minimum(t / .8, 1) * np.minimum((n / SR - t) / .8, 1), s.start + .2, .05, .2, .2); rustle(c('flight', 1), 1.6, .10); x = w('up', 0, 'east') - .4; rustle(x, 1.4, .14); rustle(c('up', 1) + .2, 1.5, .14); growl(c('up', 1) + 1.7, .7, True, .16)
    s = S['agloe']; x = w('agloe', 0, 'invented'); scratch(x, x + 1.6, .09); snap(c('agloe', 1) + .9, .42); [F.put(flt(N(.05), (2000, 6000), 'band') * np.exp(-tt(.05) * 90), c('agloe', 1) + 1.1 + .07 * i, .08, .3, .3) for i in range(7)]; snap(w('agloe', 2, 'got') - .15, .32); rustle(c('agloe', 2) - .1, .5); bell = lambda t: [F.put(np.sin(2 * np.pi * f * tt(1.)) * np.exp(-tt(1.) * 5), t + .13 * i, .10, .3, .5) for i, f in enumerate((2350, 1980, 2350))]; bell(c('agloe', 3, 1) + 2.3); [pop(t, .06, 130, -.4) for t in np.arange(c('agloe', 3, 1), c('agloe', 3, 1) + 2.2, .35)]; [F.put(flt(N(.07), (2300, 5200), 'band') * np.sin(np.pi * tt(.07) / .07), t, .02, .6, .4) for t in np.arange(c('agloe', 3, 1), s.end, .31)]
    k = c('mile', 0, 1); rustle(k + 1.2, 2.2, .14); x = w('mile', 1, 'objected') - .2
    for i in range(9): d = .4; q = tt(d); f = R.uniform(110, 190); F.put(flt(np.tanh(2 * sum(np.sin(2 * np.pi * f * k_ * (q + .004 * np.sin(2 * np.pi * 7 * q))) / k_ for k_ in range(1, 12))), (260 + 60 * i, 1000 + 90 * i), 'band') * np.sin(np.pi * q / d), x + .17 * i, .11, R.uniform(-.6, .6), .3)
    rustle(c('mile', 1, 1), 2.0, .16); [F.put(np.sin(2 * np.pi * np.cumsum(R.uniform(2600, 4000) * (1 + .15 * np.sin(2 * np.pi * 22 * q_))) / SR) * np.sin(np.pi * q_ / .14) ** 2, t, .03, R.uniform(-.8, .8), .6) for q_ in (tt(.14),) for t in np.arange(c('mile', 2) + .3, S['mile'].end, .55)]
    s = S['end']; [rustle(t, .35, .12, p) for t, p in ((c('end', 1) - .1, -.6), (w('end', 1, 'this', 1) - .1, 0), (c('end', 1, 1) - .1, .6))]; [pop(t, .10, 520, .7) for t in np.arange(e('end', 2) + .1, e('end', 2) + .9, .17)]; slide(e('end', 2) + 1.0, .28, 900, 1500, .08, .7); x = c('end', 3) + .5; scratch(x, x + .7, .10, .6); surf(s.start, S['credit'].end - .4, .035); slide(c('credit', 0, 1) + .4, .22, 1000, 1600, .06, -.5); growl(c('credit', 0, 1) + .9, .5, True, .10, .5)
if __name__ == '__main__':
    music(); sounds(); t = tt(2.0); ir = np.stack([flt(np.random.default_rng(i).normal(0, 1, len(t)) * np.exp(-t * 3.2) * np.minimum(t / .01, 1), (180, 4800), 'band') for i in (1, 2)]); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); full = lambda b, k: b.dry + np.stack([fftconvolve(w, i)[:L] for w, i in zip(b.wet, ir)]) * k
    m, fx = full(M, .9), full(F, .6); v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean()); e = np.sqrt(np.maximum(sosfilt(butter(1, 2.0, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); m *= .062 / rms(m); m = .45 * np.tanh(m / .45); fx *= .024 / rms(fx); fx = .30 * np.tanh(fx / .30)
    x = m * duck + fx * (.4 + .6 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.0, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .44, np.sign(y) * (.44 + .13 * np.tanh((np.abs(y) - .44) / .13)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((m * duck)[:, say_] * g), '| music between lines', db((m * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

"""Spy jazz on a night train, every sound in the carriage, and the mix: python score.py -> build/mix.wav"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); BPM = 116; B = 60 / BPM; NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
class Bus:
    def __init__(s, seed): s.dry, s.wet, s.R = np.zeros((2, L)), np.zeros((2, L)), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.3):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
def bass(f, d=.62): t = tt(d); return (sum(np.sin(2 * np.pi * f * k * t + .3 * k) / k ** 1.15 * np.exp(-t * (1.8 + 1.7 * k)) for k in range(1, 12)) + .10 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 60)) * np.minimum(t / .005, 1) * np.minimum((d - t) / .05, 1) * .6
def vibes(f, d=2.4): t = tt(d); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 7) + .08 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t * 30)) * np.exp(-t * 1.5) * (1 + .22 * np.sin(2 * np.pi * 5.4 * t)) * np.minimum(t / .003, 1) * np.minimum((d - t) / .2, 1) * .4
def twang(f, d=1.5): t = tt(d); x = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 2e-4 * k * k) * t * (1 + .004 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(t * 3, 1))) * abs(np.sin(np.pi * k * .13)) / k ** .8 * np.exp(-t * (1.3 + .35 * k)) for k in range(1, 22) if f * k < 9000); return np.tanh(x * 1.1) * np.minimum(t / .002, 1) * np.minimum((d - t) / .1, 1) * .4
def mute(R, f, d, v=1., slide=None):
    """A trumpet with a harmon mute: little body, a lot of buzz near two and three kilohertz."""
    n = int((d + .08) * SR); t = np.arange(n) / SR; g = f * (1 + .006 * np.sin(2 * np.pi * 5.3 * t) * np.minimum(np.maximum(t - .18, 0) / .3, 1)) * (1 - .02 * np.exp(-t / .025))
    if slide: g = g * (1 + (slide / f - 1) * np.exp(-t / .05))
    w = 2 * np.pi * np.cumsum(g) / SR; x = sum(np.sin(k * w) * (.35 + 1.5 * np.exp(-((f * k - 2100) / 700) ** 2) + .8 * np.exp(-((f * k - 3300) / 600) ** 2)) / k ** .55 for k in range(1, 26) if f * k < 9000); return x * np.minimum(t / .03, 1) * np.minimum(np.maximum(d + .08 - t, 0) / .08, 1) * v * .11
CH = [('E2', 'G2', 'B2', 'C#3', ('G3', 'B3', 'C#4', 'F#4')), ('E2', 'B2', 'D#3', 'B2', ('G3', 'B3', 'D#4', 'F#4')), ('C2', 'E2', 'G2', 'A#2', ('E3', 'A#3', 'D4', 'G4')), ('B1', 'D#2', 'F#2', 'A2', ('D#3', 'A3', 'C4', 'F#4')), ('E2', 'D2', 'C#2', 'C2', ('G3', 'B3', 'D4', 'E4')), ('A2', 'C3', 'E3', 'F#3', ('C4', 'E4', 'F#4', 'A4')), ('F#2', 'A2', 'B2', 'D#3', ('A3', 'C4', 'E4', 'D#4')), ('E2', 'B1', 'E2', 'D#2', ('G3', 'B3', 'E4', 'F#4'))]
# two tunes that start apart and always meet on the last note
ONE = [[('B4', .5), ('E5', 1), ('D#5', .5), ('E5', 2)], [('G5', .5), ('F#5', 1), ('D#5', .5), ('B4', 2)], [('C5', .5), ('D5', 1), ('E5', .5), ('A#4', 2)], [('A4', 1), ('B4', 1), ('D#5', 2)], [('E5', .5), ('G5', 1), ('F#5', .5), ('E5', 2)], [('C5', .5), ('E5', 1), ('F#5', .5), ('A5', 2)], [('G5', 1), ('F#5', .5), ('E5', .5), ('D#5', 1), ('F#5', 1)], [('E5', 3), (None, 1)]]
TWO = [[(None, 2), ('G3', 1), ('F#3', 1)], [(None, 2), ('D#3', 1), ('F#3', 1)], [(None, 2), ('E3', 1), ('G3', 1)], [(None, 2), ('A3', 1), ('F#3', 1)], [(None, 2), ('G3', 1), ('B3', 1)], [(None, 2), ('C4', 1), ('A3', 1)], [('B3', 1), ('A3', 1), ('F#3', 1), ('D#3', 1)], [('E3', 3), (None, 1)]]
#       shot, level, what plays: b bass, h brushes, v vibes, o tune one (t trumpet, g guitar, k vibes), w tune two on the guitar; first bar
PLAN = [('hook', .75, 'bh', 0), ('title', 1.7, 'bhvotw', 0), ('eve', .85, 'bhog', 0), ('caesar', .8, 'bhv', 0), ('count', .75, 'bhok', 0), ('pad', .75, 'bv', 4), ('problem', .75, 'bhw', 0), ('paint', .9, 'bhvokw', 0), ('clock', .6, 'bh', 0), ('history', .8, 'bhot', 0), ('locks', .8, 'bhvw', 0), ('who', .8, 'bog', 4), ('quantum', .8, 'bvok', 0), ('end', .8, 'bvot', 4), ('credit', 1.6, 'bhvotw', 4)]
def band(which):
    b = Bus(3 + ord(which[0])); R = b.R; sw = lambda q: math.floor(q) + (.64 if q % 1 >= .5 else 0) if abs(q % 1 - .5) < .01 else q
    for id_, g, w, i0 in PLAN:
        t0, t1 = S[id_].start + (.1 if id_ != 'hook' else 1.5), S[id_].end; n = max(round((t1 - t0) / (4 * B)), 1); st = (t1 - t0) / n; q_ = st / 4; hush = S['locks'].start + S['locks'].c(2) + 1.4, S['locks'].start + S['locks'].c(3) - .1
        for i in range(n):
            t = t0 + i * st; c = CH[(i0 + i) % 8]; h = lambda: R.normal(0, .006); last = i == n - 1
            if hush[0] - .8 < t < hush[1] - .3: continue
            if 'b' in w and 'b' in which:
                for k in range(4): b.put(bass(hz(c[k]) * (2 if hz(c[k]) < 50 else 1), .9 if last and k == 0 and id_ in ('title', 'end', 'credit') else .60), t + k * q_ + h(), g * R.uniform(.52, .60), -.08, .10)
            if 'h' in w and 'h' in which:
                for k in range(4): x = tt(.24); b.put(flt(R.normal(0, 1, len(x)), (2600, 9000), 'band') * np.sin(np.pi * x / .24) ** 1.5, t + k * q_ - .03, g * (.055 if k % 2 == 0 else .10), .25, .15)
                for k in (1, 1.64, 3, 3.64): x = tt(.06); b.put(flt(R.normal(0, 1, len(x)), 7000, 'high') * np.exp(-x * 70), t + k * q_, g * (.10 if k % 1 == 0 else .05), .35, .1)
            if 'v' in w and 'v' in which:
                for k, d in ((.64, 1.), (2.64, .8)) if i % 2 == 0 else ((1.64, 1.),): [b.put(vibes(hz(m), 1.8), t + k * q_ + h(), g * .11 * d, -.35 + .12 * j, .45) for j, m in enumerate(c[4])]
            for tag, T_ in (('o', ONE), ('w', TWO)):
                if tag not in w or 'm' not in which: continue
                q, pv = 0., None; k_ = 'w' if tag == 'w' else next(z for z in 'tgk' if z in w[w.index('o') + 1:w.index('o') + 2])
                for m, d in T_[(i0 + i) % 8]:
                    if m:
                        f = hz(m); at = t + sw(q) * q_ + h(); dd = d * q_
                        if k_ == 't': b.put(mute(R, f, dd * .92, 1., pv), at, g * .50, .15, .55); pv = f
                        elif k_ == 'g': b.put(twang(f / 2, dd + .7), at, g * .36, .2, .5)
                        elif k_ == 'k': b.put(vibes(f, dd + 1.2), at, g * .34, .1, .5)
                        else: b.put(twang(f, dd + .6), at, g * .34, -.3, .45)
                    q += d
    return b.dry, b.wet
hour = lambda n: 220 * 2 ** ((n - 1) / 19)      # nineteen hours, nineteen equal steps to the octave
def when(W_, a, b): n = len(W_) - 1; return [(a, W_[0])] + [(a + (k + 1) * (b - a) / n, W_[k + 1]) for k in range(n)]
def effects(_):
    b = Bus(9); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def knock(t, g=.4, f=620, p=0.): x = tt(.12); b.put((np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 2.41 * x)) * np.exp(-x * 52) + flt(N(.12), 2500, 'low') * np.exp(-x * 90) * .5, t, g, p, .25)
    def click(t, g=.3, f=3100, p=0.): x = tt(.09); b.put(sum(np.sin(2 * np.pi * f * r * x) * a for r, a in ((1, 1), (1.47, .6), (2.3, .4))) * np.exp(-x * 70), t, g, p, .25)
    def swish(t, d=.4, g=.1, lo=600, hi=5000, p=0.): x = tt(d); b.put(flt(N(d), (lo, hi), 'band') * np.sin(np.pi * x / d) ** 2, t, g, p, .2)
    def ding(t, f, g=.4, p=0., d=2.2): x = tt(d); b.put(sum(np.sin(2 * np.pi * f * r * x) * a * np.exp(-x * k) for r, a, k in ((1, 1, 2), (2.76, .35, 5), (5.4, .14, 11))) * np.minimum(x / .002, 1), t, g * .5, p, .5)
    def glug(t, d, g, p):
        for q in np.arange(0, d, .085): x = tt(.09); b.put(np.sin(2 * np.pi * np.cumsum(R.uniform(260, 520) * (1 + 5 * x)) / SR) * np.sin(np.pi * x / .09) ** 2, t + q + R.normal(0, .01), g * R.uniform(.5, 1), p, .2)
    def scrib(t, d, g=.05, p=0.): [swish(q, .08, g * R.uniform(.5, 1), 2200, 7000, p) for q in np.arange(t, t + d, .12)]
    # the rails: two pairs of wheels, in time with the band, slowing down at the end
    stop = S['end'].start + 3.2; t = .1; n = 0
    while t < stop:
        v = 1 if t < S['end'].start else max(1 - (t - S['end'].start) / 3.4, .12)
        for d, g in ((0, 1.), (.115, .8), (.42, .55), (.535, .45)): x = tt(.16); b.put(flt(N(.16), 420, 'low') * np.exp(-x * 34) * 2.2 + flt(N(.16), (900, 2600), 'band') * np.exp(-x * 80) * .35, t + d / v ** .8, .105 * g * min(t, 1) * (.4 + .6 * v), -.2, .2)
        t += 4 * B / v ** .8
    x = tt(DUR); rum = flt(N(DUR), (38, 170), 'band', 1) * np.interp(x, (0, 1.5, S['end'].start, stop, stop + .4), (0, 1, 1, .15, 0)); b.put(rum, 0, .16, 0, .05); q = tt(1.5); b.put(np.sin(2 * np.pi * np.cumsum(2300 - 500 * q) / SR) * np.sin(np.pi * q / 1.5) ** 2 * (1 + .4 * np.sin(2 * np.pi * 37 * q)), S['end'].start + 1.6, .030, .2, .7); swish(stop, 1.6, .13, 1500, 9000)
    [knock(1.0 + .36 * k, .16, 240, -.4) for k in range(3)]; [knock(1.3 + .36 * k, .14, 330, .4) for k in range(3)]; [knock(at('hook', 1) + .22 * i + .1, .13, 200 + 40 * i, (-.7, -.4, -.2, .2, .4, .7)[i]) for i in range(6)]; ding(at('hook', 3, 1), 1250, .25); ding(at('hook', 3, 1) + .16, 1670, .22)
    T = S['title'].start; swish(T + .1, .6, .16); knock(T + .7, .3, 300); click(T + 2.2, .7, 1900, .3); knock(T + 2.22, .5, 900, .3)
    E = S['eve']; scrib(E.start + .4, E.c(1) - .6); [ding(E.start + E.c(1) + .1 + .22 * i, 880 * 2 ** (i / 6), .22, (-.6, -.3, .3, .5, .7)[i], 1.4) for i in range(5)]
    c = lambda *a: at('caesar', *a); [knock(c(0) + 1.35 + .11 * i, .26, 700 + 15 * i, -.5 + .09 * i) for i in range(12)]; [knock(c(1) + .3 + .09 * i, .13, 760, 0) for i in range(26)]; ding(c(1) + 2.7, 1320, .3); swish(c(1) + 3.4, .7, .10, 500, 3000, .5); [knock(c(2) + .4 + 2.2 * u, .13, R.uniform(500, 900), R.uniform(-.7, .7)) for u in np.sort(R.random(46))]; swish(c(2, 1), .5, .12)
    c = lambda *a: at('count', *a); scrib(S['count'].start + .3, c(1) - S['count'].start - .8, .04, .5); [knock(c(1) - .1 + .03 * k, .07, 900 + 20 * k, -.6 + .05 * k) for k in range(26)]; swish(c(1, 2) - .2, .6, .12); knock(c(1, 2) + 1.5, .4, 420); ding(c(1, 2) + 1.7, 660, .2); [knock(c(2) + 1.4 + 1.8 * u, .10, R.uniform(600, 1000), R.uniform(-.7, .7)) for u in np.sort(R.random(26))]; [knock(c(2, 1) + .4 + .04 * k, .12, 700 + 14 * k, -.6 + .05 * k) for k in range(25)]
    c = lambda *a: at('pad', *a); [ding(c(0) + q, 500, .16, 0, .8) for q in (.2, .87, 1.54)]; [knock(c(1) + .25 + .1 * i, .2, 1100, -.5 + .1 * i) for i in range(11)]; [knock(c(1) + 1.85 + .08 * i, .24, 640, -.5 + .1 * i) for i in range(11)]; [swish(c(1, 1) + .6 + .25 * i, .4, .12, 800, 6000, .7) for i in range(4)]; swish(c(2) + .7, 1.7, .08, 300, 2000); swish(c(2) + 1.4, 1.7, .08, 300, 2000)
    c = lambda *a: at('problem', *a); [click(c(0) + q, .10, 2400, (-.3, .3)[int(q * 1.1) % 2]) for q in np.arange(0, 8, .41)]; knock(c(1) + .3, .4, 260, -.3); knock(at('problem', 1) + S['problem'].w(1, 'Banks') - S['problem'].c(1) + .2, .4, 220, .3); swish(c(1, 1) - .1, .5, .12)
    c = lambda *a: at('paint', *a); [ding(c(0, 1) + 1.25 + d, f, .16, p, .7) for d, f, p in ((0, 2100, -.3), (.07, 1900, .3))]; scrib(c(0, 2), 1.6, .06); [knock(c(1) + .65, .25, 500, p) for p in (-.5, .5)]
    for t0, d in ((c(2) - .1, 2.0), (c(3) + .1, 2.4)): glug(t0 + .36 * d, .36 * d, .16, -.3); glug(t0 + .38 * d, .36 * d, .16, .3); [ding(t0 + d * (.72 + .5 * u), R.uniform(2300, 2700), .035, R.choice((-.3, .3)), .3) for u in np.sort(R.random(9))]
    swish(c(2, 1) - .1, 1.2, .14, 300, 2500); [ding(c(4) + .5, 1500, .22, p, 1.) for p in (-.1, .1)]; [ding(c(4) + .9 + k * .0, hour(13) * 2 * m, .16, 0, 2.6) for k, m in enumerate((1, 1.5, 2))]; [swish(c(5, 1) + .45 * i, .35, .07, 700, 3000, -.3) for i in range(5)]
    c = lambda *a: at('clock', *a); C0 = S['clock'].start; T2, T3, T4, T5, T6 = c(2) - .2, c(3) - .2, c(4) - .1, c(5) - .1, c(6) - .2
    for W_, a, z, p, g in ((Q.OUT_A[:7], c(1, 1) + .2, T2 - .3, 0, .5), (Q.OUT_A, T2 + .3, c(2, 1) - .3, -.35, .5), (Q.OUT_B, c(2, 1), c(2, 2) - .1, .35, .5), (Q.END_A, T3 + 1.6, T4 - .2, -.35, .5), (Q.END_B, T4 + .5, T5 - .1, .35, .5)):
        for q, k in when(W_, a, z): ding(q, hour(k) * 2, g * .55, p, 1.3); click(q, .12, 2600, p)
    ding(c(5), hour(13) * 2, .5, -.4, 3); ding(c(5, 1), hour(13) * 2, .5, .4, 3); [click(q, .10, 2600, .1) for q in np.arange(T6, c(6, 2) - .3, 1 / 9)]; swish(c(6, 2) - .3, .8, .16)
    c = lambda *a: at('history', *a); swish(S['history'].start, .9, .18, 500, 4000); knock(S['history'].start + .95, .35, 260); [click(c(2, 1) + (S['history'].e(2) - S['history'].c(2, 1) - .3) * u, .10, 1800, .5) for u in np.linspace(0, 1, 25)]; click(S['history'].start + S['history'].e(2) - .1, .4, 1500); swish(S['history'].start + S['history'].e(2), .5, .12, 200, 1500)
    c = lambda *a: at('locks', *a); [click(c(0, 1) + .35 + .12 * i, .16, 2200 + 60 * i, -.7 + .17 * i) for i in range(9)]; [click(c(0, 2) + .3 * k, .45, 1500, p) for k, p in ((0, .3), (1, -.2), (2, .1))]; ding(c(0, 2) + 1.4, 2100, .2, -.3); [click(q, .15, 2000, .2) for q in np.arange(c(1, 1) + 1.7, c(2) - .5, .23)]; h0, h1 = c(2) + 1.4, c(3) - .1; [knock(q, .22, 1500 if k % 2 else 1200, 0) for k, q in enumerate(np.arange(h0, h1, .5))]; click(c(3) + .3, .6, 1400); ding(c(3), 1320, .3); knock(c(3) + .45, .35, 500, -.3); knock(c(3) + .5, .35, 560, .3)
    c = lambda *a: at('who', *a); swish(c(1) - .1, .45, .22, 700, 6000, .4); [ding(c(1) + .25, f, .16, .3, 1.8) for f in (311, 440, 622)]; v = c(2, 1); knock(v + .35, .9, 170); knock(v + .36, .5, 95); swish(c(2, 2) - .1, .5, .12); ding(c(2, 2) + 1.6, 1760, .22)
    c = lambda *a: at('quantum', *a); [ding(S['quantum'].start + .3 + .16 * i, 520 * 2 ** (R.integers(0, 19) / 19), .10, R.uniform(-.4, .4), 1.6) for i in range(12)]; [knock(c(1) + .1 + .10 * i, .24, 210 + 12 * i, .4) for i in range(11)]; [(click(c(2) + .55 + .32 * i, .35, 1300 + 130 * i, -.6 + .3 * i)) for i in range(5)]; swish(c(2, 1), .4, .1); [knock(c(3) + .85, .12, 900, p) for p in (-.4, .4)]
    c = lambda *a: at('end', *a); [knock(c(0, 1) + .9 + .2 * k, .14, 260 + 30 * (k % 2), .2 - .09 * k) for k in range(9)]; knock(c(1) - .6, .3, 180, .3); swish(c(2) + .8, 1.4, .05, 200, 1200, .3); scrib(S['credit'].start + .6, 3.8, .05); knock(S['credit'].start + 4.4, .25, 500, .3); return b.dry, b.wet
def job(k): return effects(0) if k == 'fx' else band(k)
if __name__ == '__main__':
    P = {}
    with ProcessPoolExecutor(4) as ex: P = dict(zip(('b', 'hv', 'm', 'fx'), ex.map(job, ('b', 'hv', 'm', 'fx'))))
    R = np.random.default_rng(1); t = np.arange(int(1.5 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 4.6) * np.minimum(t / .008, 1), (200, 5200), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); verb = lambda w: np.stack([fftconvolve(a, b)[:L] for a, b in zip(w, ir)]) * .8; mus = [k for k in P if k != 'fx']
    with ThreadPoolExecutor(2) as ex: vm, vf = ex.map(verb, (sum(P[k][1] for k in mus), P['fx'][1]))
    music = sum(P[k][0] for k in mus) + vm; fx = P['fx'][0] + vf; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say = np.abs(v) > .01; v = v / np.sqrt((v[say] ** 2).mean()) * .115
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); rms = lambda x: np.sqrt((x ** 2).mean()); music *= .062 / rms(music); fx *= .42 / np.abs(fx).max(); x = music * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .3, 1) * np.clip((DUR - k) / 1.2, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say] * g), '| music under the voice', db((music * duck)[:, say] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

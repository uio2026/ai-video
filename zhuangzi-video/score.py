"""Qin, xiao, water and a good deal of silence: python score.py -> build/mix.wav. Everything but the voice is made here."""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
class Bus:
    def __init__(s, seed): s.dry, s.wet, s.R = np.zeros((2, L)), np.zeros((2, L)), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.4):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
def qin(R, f, d=4.5, to=None, vib=0., bright=.5):
    """A silk string over a long board: soft pluck, long ring, and the finger that slides after the note."""
    t = tt(d); p = np.ones(len(t))
    if to: u = np.clip((t - .35) / .30, 0, 1); p *= (to / f) ** (u * u * (3 - 2 * u))
    if vib: p *= 1 + .011 * vib * np.sin(2 * np.pi * 4.3 * t) * np.exp(-((t - .9) / .55) ** 2)
    w = 2 * np.pi * np.cumsum(f * p) / SR; x = sum(np.sin(w * k * math.sqrt(1 + 1.4e-4 * k * k)) * abs(math.sin(math.pi * k * .17)) / k ** (1.35 - .3 * bright) * np.exp(-t * (.55 + .30 * k) * (f / 200) ** .3) for k in range(1, 18) if f * k < 7000); n = flt(R.normal(0, 1, len(t)), (500, 2600), 'band') * np.exp(-t * 80) * .25
    if to: n = n + flt(R.normal(0, 1, len(t)), (900, 3000), 'band') * np.exp(-((t - .5) / .10) ** 2) * .012
    return (x + n) * np.minimum(t / .002, 1) * np.minimum((d - t) / .4, 1) * .55
def se(R, f, d=2.2): t = tt(d); x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0002 * k * k)) / k ** .9 * np.exp(-t * (1.6 + .75 * k)) for k in range(1, 16) if f * k < 6000); return x * np.minimum(t / .0015, 1) * np.minimum((d - t) / .2, 1) * .42      # Hui Shi's zither: darker, shorter, always on the beat
def xiao(R, f, d, v=1., slide=None):
    n = int((d + .25) * SR); t = np.arange(n) / SR; vb = np.clip((t - .45) / .6, 0, 1) * .006 * np.sin(2 * np.pi * 4.6 * t + R.random() * 6); g = f * (1 + vb) * (1 - .022 * np.exp(-t / .06))
    if slide: g = g * (1 + (slide / f - 1) * np.exp(-t / .09))
    w = 2 * np.pi * np.cumsum(g) / SR; e = np.minimum(t / .12, 1) ** 1.2 * np.minimum(np.maximum(d + .25 - t, 0) / .28, 1) * (1 + 16 * vb); br = flt(R.normal(0, 1, n), (max(f, 300), min(f * 4, 8000)), 'band') * (.11 + .16 * np.exp(-t / .07)); return (np.sin(w) + .20 * np.sin(2 * w + .3) * e + .10 * np.sin(3 * w) * e + br) * e * v * .30
def bowl(R, f=310, d=.9): t = tt(d); return (sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * k) for r, a, k in ((1, 1, 9), (1.72, .5, 14), (2.51, .35, 22), (3.9, .15, 40))) + flt(R.normal(0, 1, len(t)), 1800, 'low') * np.exp(-t * 90) * .5) * .5
HOME = ('D3', 'E3', 'G3', 'A3', 'B3', 'D4', 'E4', 'G4', 'A4', 'B4', 'D5', 'E5', 'G5', 'A5')
CALL = [('A3', 0, None), ('D4', .8, None), ('E4', 1.4, None), ('G4', 2.2, 'A4')]; ANSWER = [('D3', 0), ('A2', .45), ('D3', .9), ('E3', 1.35), ('D3', 1.8)]      # one asks, the other proves
FLY = [('D5', .22), ('E5', .22), ('G5', .22), ('E5', .22), ('A5', .75)]
def play(b, notes, t, g=.5, k=1., pan=-.15, vib=.6): [b.put(qin(b.R, hz(n), 4.8, to and hz(to), vib * (i == len(notes) - 1)), t + dt * k, g, pan, .45) for i, (n, dt, to) in enumerate(notes)]
def answer(b, t, g=.42): [b.put(se(b.R, hz(n)), t + dt, g, .3, .3) for n, dt in ANSWER]
def fly(b, t, g=.20, up=1.):
    pv = None
    for n, d in FLY: b.put(xiao(b.R, hz(n) * up, d * 1.0, 1., pv), t, g, .25, .8); pv = hz(n) * up; t += d
def song(b, notes, t, k=1., g=.34, oct=1.):
    pv = None
    for n, d in notes:
        if n: b.put(xiao(b.R, hz(n) * oct, d * k * .96, 1., pv), t, g, .1, .7); pv = hz(n) * oct
        t += d * k
def gaps(s):      # the pauses between lines, where the qin may speak
    L_ = s.lines; return [(a['end'], b['start']) for a, b in zip(L_, L_[1:])] + [(L_[-1]['end'], s.end)]
def music(_):
    b = Bus(5); R = b.R; P = lambda n, t, g=.4, to=None, vib=0, pan=-.15: b.put(qin(R, hz(n), 5, to and hz(to), vib), t, g, pan, .5); at = lambda k, *c: S[k].start + S[k].c(*c)
    # dream
    fly(b, .6); P('D3', 1.4, .5); P('A3', 2.0, .4, None, 1); fly(b, at('hook', 1) - .9, .16); P('G3', at('hook', 1) + .1, .35, 'A3'); P('D4', at('hook', 1, 1) + .2, .32); P('E3', at('hook', 2) - .7, .4, 'D3'); P('D3', at('hook', 3) + 1.3, .5, None, 1)
    T = S['title'].start; [P(n, T + .35 + .55 * i, .55, None, .6 * (i == 3)) for i, n in enumerate(('D3', 'G3', 'A3', 'D4'))]; song(b, [('A4', 1), ('G4', .5), ('E4', .5), ('D4', 1.6)], T + 2.7, .8, .30); fly(b, T + 4.3, .16)
    # who they are: a question and its proof
    W = S['who']; play(b, CALL, W.start + .3, .36); [P(n, at('who', 1) + d, .26, None, 0) for n, d in (('D3', .2), ('B3', 1.7), ('A3', 3.0))]; P('G3', at('who', 2) + .3, .28, 'A3'); [b.put(qin(R, hz(n) * 1.0, 2.5), at('who', 2) + 1.4 + .3 * i, .18, .1 + .2 * i, .5) for i, n in enumerate(('D4', 'E4', 'D4'))]; answer(b, at('who', 3) + .1, .40); play(b, CALL, at('who', 3, 1) + .1, .32, .8); answer(b, at('who', 4) + .7, .46); P('A3', at('who', 4, 1) + .3, .4, 'G3', .6); fly(b, at('who', 4, 1) + 1.2, .14)
    # the fish and the bird
    k = S['kun']; f = at('kun', 1); [b.put(xiao(R, hz(n), 5.2, 1.), k.start + .4 + d, .20, p, .9) for n, d, p in (('D3', 0, -.4), ('A3', 1.2, .4))]; [P(n, f + d, g) for n, d, g in (('D2', -.3, .8), ('A2', 1.4, .6), ('D2', 3.6, .8), ('G2', 5.2, .55), ('D2', 7.3, .7))]; bt = at('kun', 2); [P(n, bt + .3 + .28 * i, .30 + .03 * i, pan=-.5 + .1 * i) for i, n in enumerate(('D3', 'G3', 'A3', 'D4', 'E4', 'G4', 'A4', 'D5'))]; w = at('kun', 3); song(b, [('D4', 1.5), ('A4', 2.2), ('G4', .6), ('A4', .6), ('D5', 2.6)], w - .4, 1., .42); [P(n, w + d, .5) for n, d in (('D3', 0), ('A3', 1.), ('D3', 2.6), ('G3', 3.7), ('D3', 5.0))]
    c = at('kun', 4); [b.put(se(R, hz(n) * 2, .5), c + .25 + .21 * i, .16, .4 * (-1) ** i, .3) for i, n in enumerate(('A3', 'B3', 'A3', 'E3', 'A3', 'B3', 'D4', 'A3'))]; [b.put(se(R, hz(n) * 2, .5), at('kun', 4, 2) + .2 * i, .15, .3 * (-1) ** i, .3) for i, n in enumerate(('B3', 'A3', 'G3', 'E3'))]; [P(n, at('kun', 5, 1) + d, .5) for n, d in (('D2', .0), ('A2', 1.2))]
    # the tree
    answer(b, S['tree'].start + .2, .40); answer(b, at('tree', 0, 1) + .2, .36); play(b, CALL, at('tree', 1) - .1, .36, .8); [P(n, at('tree', 2) + d, .34, to, v) for n, d, to, v in (('D4', .2, None, 0), ('B3', 1.1, 'A3', 0), ('G3', 2.2, None, 0), ('D3', 3.2, None, 1))]; b.put(se(R, hz('D3')), at('tree', 3) + .2, .4, .3); b.put(se(R, hz('A2')), at('tree', 3) + 1.0, .4, .3); fly(b, at('tree', 3) + 2.3, .13)
    # the cook, in time: one beat a second
    d = S['ding']; OST = ('D3', 'A3', 'G3', 'A3', 'D3', 'A3', 'E3', 'G3'); [b.put(qin(R, hz(OST[i % 8]), 1.8, bright=.9), d.start + .5 * i, .30 * (1.25 if i % 2 == 0 else .8), -.2, .3) for i in range(1, int((at('ding', 2) - .3 - d.start) / .5))]; song(b, [('A4', 1), ('B4', .5), ('A4', .5), ('G4', 1), ('E4', 1), ('G4', 1), ('A4', 1), ('D5', 2)], d.start + 1., 1., .22); [P(n, at('ding', 2) + q, .42, to, v) for n, q, to, v in (('D3', 0, None, 0), ('G3', 2.2, 'A3', 0), ('D4', 4.4, None, 1))]; [P(n, at('ding', 4) + q, .30, to) for n, q, to in (('D3', .3, None), ('A3', 2.2, None), ('E4', 4.4, 'G4'), ('D4', 6.6, None))]; h = at('ding', 5); P('A3', h + .4, .30, 'G3', 1); P('A3', h + 3.5, .22, None, 1); P('D4', h + 5.2, .34); song(b, [('D4', 1.4), ('E4', .6), ('A3', 2)], at('ding', 6) + .2, 1., .20)
    # on the bridge the two of them play against each other
    B_ = lambda *a: at('bridge', *a); [P(n, S['bridge'].start + .3 + .5 * i, .32) for i, n in enumerate(('D4', 'E4', 'G4', 'A4', 'G4', 'E4'))]; song(b, [('D5', .7), ('B4', .35), ('A4', .35), ('G4', .7), ('A4', 1.4)], B_(1) + .2, 1., .18); answer(b, B_(2) + .1, .46); play(b, CALL, B_(3) + .1, .44, .7, vib=1); [answer(b, B_(4, i) + .1, .42 + .03 * i) for i in range(3)]; [b.put(se(R, hz(n)), B_(4, 2) + 1.3 + .12 * i, .4, .3, .4) for i, n in enumerate(('D3', 'A3', 'D4'))]; play(b, CALL, B_(5) - .2, .30); [P(n, B_(6) + q, .40, to, v) for n, q, to, v in (('D3', 0, None, 0), ('A3', 1., None, 0), ('D4', 2.1, 'E4', 1))]; P('D3', B_(7) + .4, .3); P('D4', B_(7) + 2.0, .16, 'C#4')
    # the turtle
    t0 = S['turtle'].start; Z = lambda *a: at('turtle', *a); [P(n, t0 + .4 + q, .34, to) for n, q, to in (('G3', 0, 'A3'), ('D3', 2., None), ('E3', 4.2, None), ('A3', 6.4, None))]; [b.put(bowl(R, 196 + 0 * i, 2.6), Z(1) + .2 + 2.4 * i, .22, 0, .9) for i in range(4)]; song(b, [('D4', 2.5), ('E4', 2.5), ('D4', 3)], Z(1) + .4, 1., .15); P('D2', Z(2, 1), .5); [P(n, Z(2, 2) + .33 * i, .34) for i, n in enumerate(('D3', 'E3', 'G3', 'E3', 'D3', 'E3', 'A3', 'G3'))]; m = Z(4, 1); [P(n, m - .3 + .42 * i, .40, 'A3' if n == 'G3' and i == 6 else None) for i, n in enumerate(('D3', 'E3', 'G3', 'E3', 'D3', 'A2', 'G3', 'D3'))]
    # his wife: he drums on a bowl and sings, then remembers, then stops
    V_ = lambda *a: at('wife', *a); w0 = S['wife'].start; P('D3', w0 + .5, .5, None, 1); a = V_(1) - .3; e = V_(2) - .2; n = 0
    while a + n / 1.35 < e: b.put(bowl(R, 300 + 8 * (n % 2)), a + n / 1.35 + .08, .34, .05, .5); n += 1
    song(b, [('A3', 1), ('D4', 1), ('E4', .75), ('D4', .25), ('B3', 1), ('A3', 2), ('D4', 1), ('E4', .5), ('G4', .5), ('E4', 1), ('D4', 1.5)], a + .1, 1 / 1.35, .30); m = V_(4) - .2; [P(n_, m + q, g, to, 1) for n_, q, g, to in (('D3', .3, .3, None), ('A3', 3.2, .22, None), ('D4', 6.4, .24, 'E4'), ('G4', 9.0, .24, None), ('E4', 11.4, .22, 'D4'), ('A3', 13.2, .20, None), ('D3', 15.2, .3, None))]; [b.put(xiao(R, hz(n_), 4.4, 1.), m + q, .13, p, 1.) for n_, q, p in (('D4', 4.2, -.4), ('A4', 7.6, .4), ('E4', 11.0, -.4), ('D4', 14.6, .2))]
    q0 = V_(5) - .4; q1 = V_(6) - .3; [P(n_, q0 + .25 + (q1 - q0) * u, .40, to, v) for n_, u, to, v in (('D4', 0, 'E4', 0), ('G4', .13, None, 0), ('A4', .25, None, 0), ('B4', .37, 'A4', 0), ('E4', .50, None, 0), ('G3', .62, None, 1), ('D3', .76, None, 1))]; y = V_(6); song(b, [('D4', 2), ('E4', 1), ('G4', 1), ('A4', 3), ('G4', 1), ('E4', 1), ('D4', 2.5)], y, .82, .24); P('D3', S['wife'].start + S['wife'].e(6) + .7, .4, None, 1)
    # the grave: the question again, and room for an answer
    G = lambda *a: at('grave', *a); g0 = S['grave'].start; P('D3', g0 + .4, .5); P('A2', g0 + 2.2, .5); play(b, CALL, G(1) + .2, .28); [P(n_, G(2) + q, .20) for n_, q in (('D4', .5), ('E4', 2.4), ('D4', 4.0))]; P('A3', G(4) + .4, .26); P('D3', G(5, 2) + .5, .42, None, 1); play(b, CALL, G(6) - .5, .34); play(b, CALL, S['grave'].start + S['grave'].e(7) + .35, .30, .75); 
    # the dream again
    D_ = lambda *a: at('dream', *a); fly(b, S['dream'].start + .3, .20); [P(n_, D_(0) + q, .34, to, v) for n_, q, to, v in (('D3', 0, None, 0), ('A3', 1.2, None, 0), ('D4', 2.6, 'E4', 1))]; P('G3', D_(1) + .1, .4); P('D3', D_(1, 1) + .2, .42, None, 1); M = D_(2); [P(n_, M + q, .28, None, 1) for n_, q in (('D4', 0), ('D3', 2.09), ('E4', 4.18), ('E3', 6.28), ('D4', 8.4))]; song(b, [('A4', 2), ('G4', 1), ('E4', 1), ('D4', 3)], D_(3) + .2, 1., .20); play(b, CALL, D_(4) - .3, .30, 1.2); fly(b, D_(4) + 2.2, .18); fly(b, S['dream'].end - 2.2, .10, 2.)
    C_ = S['credit'].start; [P(n_, C_ + .6 + q, .42, to, v) for n_, q, to, v in (('D3', 0, None, 0), ('A3', .9, None, 0), ('D4', 1.8, None, 0), ('G4', 2.7, 'A4', 1))]; song(b, [('A4', 1), ('G4', .5), ('E4', .5), ('D4', 2.4)], C_ + 4.2, 1., .30); answer(b, C_ + 8.4, .26); fly(b, C_ + 10.6, .16); P('D3', C_ + 11.4, .4, None, 1); return b.dry, b.wet
def sounds(_):
    b = Bus(8); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def bed(a, z, lo, hi, g, slow=1.2):
        d = z - a; t = tt(d); k = np.interp(t, np.arange(0, d + slow, slow), .35 + .65 * R.random(len(np.arange(0, d + slow, slow)))) * np.minimum(np.minimum(t / 1.5, 1), np.maximum(d - t, 0) / 1.5).clip(0, 1); b.put(flt(N(d)[:len(t)], (lo, hi), 'band') * k, a, g, -.3, .2); b.put(flt(N(d)[:len(t)], (lo, hi), 'band') * k, a, g, .3, .2)
    def swish(t, d, g, lo, hi, p=0.): x = tt(d); b.put(flt(N(d)[:len(x)], (lo, hi), 'band') * np.sin(np.pi * x / d) ** 2, t, g, p, .3)
    def drip(t, g=.1, f=900, p=0.): x = tt(.16); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + 2.6 * x)) / SR) * np.exp(-x * 30) * np.minimum(x / .003, 1), t, g, p, .8)
    def brush(t, d, g=.05): swish(t, d, g, 1200, 5200)
    def step(t, g=.10, p=0.): x = tt(.12); b.put(flt(N(.12)[:len(x)], 700, 'low') * np.exp(-x * 45), t, g, p, .2)
    bed(0, 60, 220, 900, .020); T = S['title'].start; [brush(T + .35 + .55 * i, .55, .09) for i in range(4)]; k = S['kun'].start; bed(k, at('kun', 2) + 1, 90, 420, .16, 2.); bed(k, at('kun', 2) + 1, 500, 1800, .03, 1.5); b.put(flt(N(5)[:len(tt(5))], (30, 110), 'band') * np.sin(np.pi * tt(5) / 5) ** 2, at('kun', 1), .8, 0, .5)
    w = at('kun', 2) + .3
    while w < at('kun', 4) - .8: swish(w, 1.7, .26, 90, 700); w += 2 * math.pi / 1.7
    [b.put(flt(N(1.4)[:len(tt(1.4))], (4200, 7000), 'band') * (.5 + .5 * np.sign(np.sin(2 * np.pi * 62 * tt(1.4)))) * np.sin(np.pi * tt(1.4) / 1.4), at('kun', 4) + q, .05, -.4, .3) for q in (.2, 1.9)]; swish(at('kun', 5) - .2, 4.2, .20, 70, 500); bed(S['tree'].start, S['tree'].end, 900, 3800, .016, .8); [step(at('tree', 0, 1) - .1 + .45 * i, .10, .7 - .16 * i) for i in range(9)]
    d = S['ding'].start; [swish(d + i - .05, .28, .13 if i % 2 else .20, 1800, 7000, .3) for i in range(1, int(at('ding', 2) - .5 - d))]; swish(at('ding', 4) + .8, 3.4, .03, 2500, 8000); swish(at('ding', 5) + 2.6, 1.6, .03, 2500, 8000); [step(at('ding', 3) + .3 + .5 * i, .22, .1) for i in range(3)]
    bed(S['bridge'].start, S['turtle'].end - 2, 500, 2400, .030, .7); [drip(S['bridge'].start + q, .07 * R.uniform(.5, 1.2), R.uniform(600, 1500), R.uniform(-.7, .7)) for q in np.sort(R.random(46)) * 83]; [drip(at('bridge', 7) + 1.3 + .35 * i, .16, 700 + 160 * i, .3) for i in range(3)]; [step(S['turtle'].start + .5 + .42 * i, .08, -.6) for i in range(5)]; m = at('turtle', 4, 1) - .3; [swish(m + .75 * i, .55, .10, 160, 900, -.4 + .1 * i) for i in range(int((S['turtle'].end - m) / .75))]
    se_ = at('wife', 5); bed(se_ + 2.4, at('wife', 6) + 6, 300, 1100, .045, 1.); bed(at('wife', 6), S['wife'].end, 180, 700, .035, 1.6); bed(S['grave'].start, at('grave', 2) - .3, 200, 900, .055, 1.); q = at('grave', 3, 1) + .2; swish(q - .02, .55, .85, 260, 4200, .2); swish(q + .1, 1.6, .22, 200, 1500, -.5); tick = tt(.05); b.put(np.sin(2 * np.pi * 2900 * tick) * np.exp(-tick * 140), q + .13, .28, 0, .5); bed(at('grave', 6) - .5, S['grave'].end, 200, 900, .055, 1.2); bed(S['dream'].start, S['credit'].end - .5, 220, 900, .018, 1.4); [brush(S['credit'].start + .8 + .5 * i, .45, .04) for i in range(9)]; return b.dry, b.wet
def job(k): return (music if k else sounds)(0)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: (fd, fw), (md, mw) = ex.map(job, (0, 1))
    R = np.random.default_rng(1); t = np.arange(int(2.8 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 2.5) * np.minimum(t / .02, 1), (160, 4200), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    with ThreadPoolExecutor(4) as ex: V_ = list(ex.map(lambda q: fftconvolve(*q)[:L], [(w, i) for W_ in (mw, fw) for w, i in zip(W_, ir)]))
    music_, fx = md + np.stack(V_[:2]) * .85, fd + np.stack(V_[2:]) * .7; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 80, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean())
    e = np.sqrt(np.maximum(sosfilt(butter(1, 1.8, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * .85); music_ *= .044 / rms(music_); fx *= .013 / rms(fx); fx = .30 * np.tanh(fx / .30); x = music_ * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .5, 1) * np.clip((DUR - k) / 1.6, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16.5 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((music_ * duck)[:, say_] * g), '| music between the lines', db((music_ * duck)[:, ~say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

"""A travelling band whose bars arrive out of order and are sorted by the end: python score.py -> build/mix.wav"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
class Bus:
    def __init__(s, seed): s.dry, s.wet, s.R = np.zeros((2, L)), np.zeros((2, L)), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.25):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
def accordion(R, f, d, v=1.):
    n = int((d + .06) * SR); t = np.arange(n) / SR; e = np.minimum(t / .03, 1) * np.minimum(np.maximum(d + .06 - t, 0) / .06, 1); x = 0
    for m, a in ((1, 1.), (1.0045, .8), (2, .35)): w = 2 * np.pi * f * m * t + R.random() * 6; x = x + a * sum(np.sin(k * w) / k ** .9 * np.exp(-((f * m * k - 1200) / 2400) ** 2 * .4) for k in range(1, 14) if f * m * k < 9000)
    return x * e * v * .10
def uke(f, d=.7): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) * abs(math.sin(math.pi * k * .28)) / k ** 1.1 * np.exp(-t * (3.5 + 1.6 * k)) for k in range(1, 12) if f * k < 9000) * np.minimum(t / .002, 1) * .5
def tuba(f, d=.42): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 for k in range(1, 9)) * np.minimum(t / .025, 1) * np.exp(-t * 2.6) * np.minimum((d - t) / .08, 1) * .55
def glock(f, d=1.4): t = tt(d); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9) + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20)) * np.exp(-t * 3.4) * np.minimum(t / .002, 1) * .4
BARS = [('C3', 'G2', ('E4', 'G4', 'C5'), [('E5', .5), ('G5', .5), ('E5', .5), ('C5', .5), ('D5', 1), ('E5', 1)]), ('A2', 'E2', ('E4', 'A4', 'C5'), [('C5', .5), ('E5', .5), ('A5', 1), ('G5', 1), ('E5', 1)]), ('F2', 'C3', ('F4', 'A4', 'C5'), [('F5', .5), ('A5', .5), ('G5', .5), ('F5', .5), ('E5', 1), ('D5', 1)]), ('G2', 'D3', ('F4', 'G4', 'B4'), [('D5', .5), ('E5', .5), ('F5', .5), ('D5', .5), ('G5', 2)]), ('C3', 'G2', ('E4', 'G4', 'C5'), [('E5', .5), ('G5', .5), ('C6', 1), ('B5', .5), ('G5', .5), ('E5', 1)]), ('A2', 'E2', ('E4', 'A4', 'C5'), [('A5', 1), ('G5', .5), ('E5', .5), ('C5', 1), ('E5', 1)]), ('D3', 'G2', ('F4', 'A4', 'B4'), [('F5', .5), ('E5', .5), ('D5', .5), ('E5', .5), ('F5', 1), ('B4', 1)]), ('C3', 'C3', ('E4', 'G4', 'C5'), [('C5', 3), (None, 1)])]
#       shot, level, players (t tuba, u ukulele, a accordion tune, g glockenspiel tune), the order of the bars
PLAN = [('hook', .8, 'tua', [7, 3, 0]), ('title', 1.6, 'tuag', [6, 1, 7]), ('send', .75, 'tug', [2, 0, 5, 3, 7, 1]), ('name', .7, 'tu', [4, 6, 1, 3, 0, 7]), ('street', .8, 'tua', [1, 0, 3, 2, 5, 4]), ('forms', .75, 'tug', [0, 2, 1, 3, 4, 6, 5, 7]), ('sea', .62, 'ua', [0, 1, 2, 3, 4, 6, 5, 7]), ('hall', .7, 'tu', [0, 1, 3, 2, 4, 5, 6, 7]), ('lost', .75, 'tua', [0, 1, None, 3, 2, 4, 5, 6]), ('lo', .6, 'tg', [0, 1, 2, 3, 4, 5, 6, 7]), ('back', .85, 'tuag', [0, 1, 2, 3, 4, 5, 6, 7]), ('joke', .55, 'ug', [0, 1, 2, 3, 4, 5]), ('credit', 1.5, 'tuag', [4, 5, 6, 7])]
def band(which):
    b = Bus(ord(which) + 3); R = b.R
    for id_, g, w, order in PLAN:
        if which not in w: continue
        t0, t1 = S[id_].start + .1, S[id_].end - (0 if id_ != 'joke' else 6.); n = max(round((t1 - t0) / 2.0), 1)
        if id_ == 'credit': n = max(n // 4 * 4, 4)
        q = (t1 - t0) / n / 4; seq = [order[i % len(order)] for i in range(n)]
        if id_ in ('credit', 'back'): seq[-1] = 7
        if id_ == 'joke' and n: seq = seq[:n]
        for i, k in enumerate(seq):
            if k is None: continue
            lo, hi, ch, tn = BARS[k]; t = t0 + i * 4 * q; h = lambda: R.normal(0, .005)
            if which == 't': [b.put(tuba(hz(m)), t + j * q + h(), g * .50, -.1, .12) for j, m in ((0, lo), (2, hi))]
            if which == 'u': [b.put(uke(hz(c)), t + j * q + .012 * z + h(), g * (.20 if j % 1 == 0 else .13), -.35, .25) for j in (1, 1.5, 3, 3.5) for z, c in enumerate(ch)]
            if which in 'ag':
                p = 0.
                for m, d in tn:
                    if m: at = t + p * q + h(); (b.put(accordion(R, hz(m), d * q * .92), at, g * .62, .25, .3) if which == 'a' else b.put(glock(hz(m)), at, g * .34, .4, .5))
                    p += d
    return b.dry, b.wet
def sounds(_):
    b = Bus(8); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def pop(t, g=.25, f=500, p=0.): x = tt(.13); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + 3.4 * x)) / SR) * np.exp(-x * 26) * np.minimum(x / .002, 1), t, g, p, .2)
    def patter(a, z, k=3, g=.05, p=0.): [b.put(flt(N(.05), (500, 2600), 'band') * np.exp(-tt(.05) * 110), q + R.normal(0, .012), g * R.uniform(.5, 1), p + R.uniform(-.3, .3), .1) for q in np.arange(a, z, .24 / k * 1.6)]
    def swish(t, d, g, lo, hi, p=0.): x = tt(d); b.put(flt(N(d)[:len(x)], (lo, hi), 'band') * np.sin(np.pi * x / d) ** 2, t, g, p, .2)
    def beep(t, f=900, d=.09, g=.12, p=0.): x = tt(d); b.put(np.sign(np.sin(2 * np.pi * f * x)) * np.minimum(x / .004, 1) * np.minimum((d - x) / .01, 1) * .5, t, g, p, .15)
    def voice(t, f, p=0., n=3): [beep(t + .11 * i, f * R.choice((1, 1.12, .89, 1.26)), .085, .07, p) for i in range(n)]
    pop(.4, .4, 700); pop(at('hook', 0) - .1, .2, 400); pop(at('hook', 2) - .1, .2, 400); T = S['title'].start; [pop(T + .2 + .07 * j, .12, 380 + 40 * j, -.5 + .07 * j) for j in range(14)]; swish(T + 1.3, 1.6, .10, 500, 3000); E = lambda *c: at('send', *c); pop(E(0, 1) - .2, .25, 600); [swish(E(1) - .1 + .13 * i, .10, .18, 2500, 9000, .2) for i in range(4)]; [pop(E(1, 1) + .12 * i, .2, 450 + 60 * i, -.3 + .2 * i) for i in range(4)]; [pop(E(2, 1) + .28 * i, .25, 900 - 90 * i, 0) for i in range(4)]
    patter(S['name'].start + .2, S['name'].start + 1.8, 2, .06, -.4); voice(at('name', 0, 1), 640, -.4, 4); voice(at('name', 1, 1) + .3, 880, .2, 6); s = S['street']; patter(s.start, s.end, 4, .05); [voice(s.start + q, 760 + 60 * i, .2, 4) for i, q in enumerate((s.c(1) + .2, s.c(2), s.c(2) + 1.6))]; f = S['forms']; patter(f.start, f.start + f.c(0, 1), 4, .05)
    g0, g1 = f.c(0, 1) + .2, f.c(0, 2) - .1; x = tt(2.4); b.put(np.sin(2 * np.pi * (520 * x + 40 * np.sin(2 * np.pi * 3 * x) / 6)) * np.sin(np.pi * x / 2.4), f.start + g0, .06, -.2, .5); b.put(flt(np.sign(np.sin(2 * np.pi * 100 * x)) * (R.random(len(x)) > .6), (400, 6000), 'band') * np.sin(np.pi * x / 2.4), f.start + g1, .07, 0, .1); [b.put(glock(1600 * 2 ** (i / 6), 1.2), f.start + g1 + 1.9 + .09 * i, .10, .3, .7) for i in range(9)]
    a, z = S['sea'].start, S['sea'].end; x = tt(z - a); w = flt(N(z - a)[:len(x)], (120, 700), 'band') * (.5 + .5 * np.sin(2 * np.pi * x / 5.2)) * np.minimum(np.minimum(x / 2, 1), (z - a - x) / 1.5); b.put(w, a, .09, -.2, .3); b.put(np.roll(w, 9000), a, .09, .2, .3); [pop(q, .05, R.uniform(300, 900), R.uniform(-.6, .6)) for q in a + 6 + np.sort(R.random(26)) * (z - a - 8)]; [swish(at('sea', 1) + .6 + .25 * i, .16, .14, 900, 5000) for i in range(2)]; [pop(at('sea', 3) + 1.5 + .4 * i, .2, 260 - 30 * i) for i in range(2)]
    h = S['hall']; x = tt(h.dur); b.put((np.sin(2 * np.pi * 120 * x) + .5 * np.sin(2 * np.pi * 240 * x) + flt(N(h.dur)[:len(x)], (300, 1800), 'band') * .8) * np.minimum(np.minimum(x / 1.5, 1), (h.dur - x) / 1), h.start, .05, 0, .3); [beep(h.start + q, R.uniform(900, 2200), .04, .03, R.uniform(-.7, .7)) for q in np.sort(R.random(40)) * h.dur]; voice(at('hall', 2) + 1.1, 700, .2, 6); l = S['lost']; fl = l.c(0) + .8; patter(l.start, l.end, 3, .05); x = tt(1.2); b.put(np.sin(2 * np.pi * np.cumsum(900 - 620 * x / 1.2) / SR) * np.sin(np.pi * x / 1.2), l.start + fl, .16, 0, .5); pop(l.start + fl + 1.35, .3, 160); voice(at('lost', 0, 1), 420, .2, 5); swish(at('lost', 1) - .2, 2.6, .07, 700, 3000); pop(at('lost', 1, 2) - .2, .3, 600)
    o = S['lo']; bang = o.c(1, 1) - .1 + 1.6; [(beep(o.start + q, 700, .06, .16, -.5), beep(o.start + q + 1.4, 980, .14, .18, .5)) for q in (o.c(1) + .5, o.c(1) + 2.2)]; beep(o.start + o.c(1, 1) + .2, 700, .06, .16, -.5); x = tt(1.6); b.put(flt(N(1.6), (60, 1600), 'band') * np.exp(-x * 4) * 1.4 + np.sign(np.sin(2 * np.pi * np.cumsum(420 * np.exp(-x * 2.4)) / SR)) * np.exp(-x * 3) * .3, o.start + bang, .35, .5, .4); [b.put(glock(hz(n), 2.), at('lo', 2) + .16 * i, .3, 0, .6) for i, n in enumerate(('C5', 'G5'))]
    # the jam: horns, then manners
    j = S['jam']; full = j.c(2); [(lambda f_, d: b.put(accordion(R, f_, d) + accordion(R, f_ * 1.26, d), j.start + q, .55 * (.4 + .6 * q / full), R.uniform(-.7, .7), .3))(R.choice((330, 392, 440, 349)), R.uniform(.12, .4)) for q in np.sort(R.random(34) ** .8) * full]; seq = [0, 1, 2, 3, 4, 5, 6, 7]; t = j.start + full + .8; q = .5; m = 0
    while t < j.end - 1.6:
        lo, hi, ch, tn = BARS[seq[m % 8]]; k = lerp(1.7, 1., min(m / 3, 1)); [b.put(tuba(hz(n_)), t + u * q * k, .36, -.1, .1) for u, n_ in ((0, lo), (2, hi))]; [b.put(uke(hz(c)), t + u * q * k + .012 * v, .15, -.3, .2) for u in (1, 3) for v, c in enumerate(ch)]; m += 1; t += 4 * q * k
    k = S['back']; patter(k.start, k.start + k.c(2) - .3, 4, .05); voice(at('back', 0, 1) + .9, 760, 0, 3); [pop(at('back', 2) + .42 * i, .3, (500, 700, 420, 600)[i], -.3 + .2 * i) for i in range(4)]; [pop(at('back', 2, 1) + .5 + .12 * i, .25, 420 + 110 * i, -.3 + .2 * i) for i in range(4)]; J = S['joke']; [pop(J.start + J.c(i) - .1, .22, 520) for i in (0, 1)]; pop(J.end - 3.4, .3, 640, .4); c = S['credit'].start; [pop(c + 1.0 + .1 * i, .15, 400 + 60 * i, -.5 + .14 * i) for i in range(8)]; return b.dry, b.wet
def job(k): return sounds(0) if k == 'fx' else band(k)
if __name__ == '__main__':
    with ProcessPoolExecutor(5) as ex: P_ = dict(zip(('t', 'u', 'a', 'g', 'fx'), ex.map(job, ('t', 'u', 'a', 'g', 'fx'))))
    R = np.random.default_rng(1); t = np.arange(int(1.2 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 5.5) * np.minimum(t / .006, 1), (220, 5600), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); mus = [k for k in P_ if k != 'fx']; mw = sum(P_[k][1] for k in mus)
    with ThreadPoolExecutor(4) as ex: V_ = list(ex.map(lambda q: fftconvolve(*q)[:L], [(w, i) for W_ in (mw, P_['fx'][1]) for w, i in zip(W_, ir)]))
    music_, fx = sum(P_[k][0] for k in mus) + np.stack(V_[:2]) * .7, P_['fx'][0] + np.stack(V_[2:]) * .6; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean())
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); music_ *= .058 / rms(music_); fx *= .017 / rms(fx); fx = .30 * np.tanh(fx / .30); x = music_ * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.2, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((music_ * duck)[:, say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

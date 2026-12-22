"""The tango, the clay and the mix: python score.py -> build/mix.wav. Everything but the voice is made here."""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); B = 60 / 58; NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz = lambda n: 440 * 2 ** ((NOTE[n[:-1]] + 12 * int(n[-1]) - 57) / 12); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
class Bus:
    def __init__(s, seed): s.dry, s.wet, s.R = np.zeros((2, L)), np.zeros((2, L)), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.3):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
def reed(R, f, d, v=1., att=.05):
    """A bandoneon: two reeds an octave apart, rich in harmonics, pushed by bellows."""
    n = int((d + .10) * SR); t = np.arange(n) / SR; e = np.minimum(t / att, 1) * np.minimum(np.maximum(d + .10 - t, 0) / .10, 1) * (.8 + .2 * np.sin(np.pi * np.minimum(t / d, 1))); x = 0
    for m, a in ((1, 1.), (2, .55)):
        p = R.random() * 6; g = f * m * (1 + R.normal(0, .0008)); w = 2 * np.pi * g * t + .10 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t, 1); x = x + a * sum(np.sin(k * w + p * k) * (1 if k % 2 else .62) / k ** .95 * np.exp(-((g * k - 1500) / 2600) ** 2 * .35) for k in range(1, 16) if g * k < 9000)
    return x * e * v * .13
def bass(f, d=1.1): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 * np.exp(-t * (2.2 + 1.5 * k)) for k in range(1, 12)) * np.minimum(t / .004, 1) * np.minimum((d - t) / .06, 1) * .6
def piano(f, d=1.6, v=1.): t = tt(d); return sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 4e-4 * k * k) * t + k) / k ** (1.5 - .3 * v) * np.exp(-t * (1.6 + .7 * k) * (f / 260) ** .4) for k in range(1, 14) if f * k < 12000) * np.minimum(t / .003, 1) * np.minimum((d - t) / .08, 1) * .32 * v
def violin(R, f, d, v=1., slide=None):
    n = int((d + .15) * SR); t = np.arange(n) / SR; g = f * (1 + .0055 * np.sin(2 * np.pi * 5.6 * t + R.random() * 6) * np.minimum(np.maximum(t - .15, 0) / .35, 1))
    if slide: g = g * (1 + (slide / f - 1) * np.exp(-t / .07))
    w = 2 * np.pi * np.cumsum(g) / SR; x = sum(np.sin(k * w) / k * (1.25 if 400 < f * k < 700 or 2300 < f * k < 3400 else .8) for k in range(1, 18) if f * k < 11000); return flt(x, 7000, 'low') * np.minimum(t / .07, 1) ** 1.2 * np.minimum(np.maximum(d + .15 - t, 0) / .16, 1) * v * .15
# ---- eight bars of a slow tango in D minor, and what each stretch of the film does with them
BARS = [('Dm', 'D2', 'A2', ('D4', 'F4', 'A4')), ('Gm', 'G2', 'D2', ('D4', 'G4', 'A#4')), ('A7', 'A2', 'E2', ('C#4', 'G4', 'A4')), ('Dm', 'D2', 'A2', ('D4', 'F4', 'A4')), ('Bb', 'A#2', 'F2', ('D4', 'F4', 'A#4')), ('Gm', 'G2', 'D2', ('D4', 'G4', 'A#4')), ('A7', 'E2', 'A2', ('C#4', 'E4', 'G4')), ('Dm', 'D2', 'D2', ('D4', 'F4', 'A4'))]
TUNE = [[('A4', 1.5), ('A#4', .25), ('A4', .25), ('F4', 1), ('D4', 1)], [('A#4', 1.5), ('C5', .25), ('A#4', .25), ('G4', 2)], [('A4', .75), ('G4', .25), ('E4', 1), ('C#4', 1), ('E4', 1)], [('F4', 3), (None, 1)], [('D5', 1.5), ('C5', .25), ('D5', .25), ('A#4', 1), ('F4', 1)], [('G4', .5), ('A4', .5), ('A#4', 1), ('D5', 1.5), ('A#4', .5)], [('A4', 1), ('G4', .5), ('F4', .5), ('E4', 1), ('C#4', 1)], [('D4', 3), (None, 1)]]
#         start of, end of, level, what plays: b bass, c chords on the bandoneon, p piano, m tune (r reed, v violin, k piano)
PLAN = [('title', 'title', 1.9, 'bcpmv', 0), ('claim', 'claim', .8, 'bk', 0), ('fit', 'fit', .8, 'bcmv', 4), ('wegener', 'wegener', .72, 'bcmr', 0), ('tharp', 'tharp', .72, 'bpmk', 0), ('stripes', 'stripes', .78, 'bcp', 4), ('sink', 'sink', .78, 'bcmr', 0), ('india', 'india', .9, 'bcpmv', 0), ('still', 'still', .7, 'bk', 2), ('edges', 'edges', .8, 'bcpmr', 0), ('future', 'future', .72, 'bcmk', 4), ('fault', 'fault', .75, 'bk', 0), ('credit', 'credit', 1.6, 'bcpmvr', 4)]
def band(which):
    b = Bus(len(which) + ord(which[0])); R = b.R
    def bar(t, i, g, w):
        nm, lo, hi, ch = BARS[i % 8]; h = lambda: R.normal(0, .008)
        if 'b' in w and 'b' in which: b.put(bass(hz(lo)), t + h(), g * .60, -.05, .15); b.put(bass(hz(lo) * 1.0, .5), t + 1.5 * B + h(), g * .32, -.05, .15); b.put(bass(hz(hi)), t + 2 * B + h(), g * .50, -.05, .15); b.put(bass(hz(lo) * 2 ** (-1 / 12) if i % 2 else hz(hi), .5), t + 3.5 * B + h(), g * .30, -.05, .15)
        if 'c' in w and 'c' in which:
            for q, d, v in ((0, .28, 1.), (1, .22, .55), (2, .28, .9), (3, .22, .55), (3.5, .35, .7)): [b.put(reed(R, hz(n), d * B, v), t + q * B + h(), g * .34, .30, .3) for n in ch]
        if 'p' in w and 'p' in which:
            for q, n in enumerate((ch[2], ch[1], ch[0], ch[1])): b.put(piano(hz(n) * 2, 1.2, .6), t + (q + .5) * B + h(), g * .20, -.35, .4)
        if 'k' in w and 'k' in which and 'm' not in w: [b.put(piano(hz(n), .7, .7), t + q * B + h(), g * .26, -.25, .3) for q in (0, 1.5, 2) for n in ch[:2]]
        if 'm' in w and 'm' in which:
            q, pv = 0., None
            for n, d in TUNE[i % 8]:
                if n:
                    if 'v' in w: b.put(violin(R, hz(n) * 2, d * B * .98, 1., pv), t + q * B, g * .46, .1, .55); pv = hz(n) * 2
                    if 'r' in w: b.put(reed(R, hz(n) * 1., d * B * .95, 1.1), t + q * B, g * .62, .15, .4)
                    if 'k' in w: b.put(piano(hz(n) * 2, d * B + .8, 1.), t + q * B, g * .42, -.2, .5)
                q += d
    for a, z, g, w, i0 in PLAN:
        t0, t1 = S[a].start + (.15 if a != 'title' else 0), S[z].end; n = max(round((t1 - t0) / (4 * B)), 1); st = (t1 - t0) / n
        for i in range(n): bar(t0 + i * st, i0 + i, g, w)
    if 'c' in which:      # under the opening, one held breath; before the summit, a long climb; the last chord
        for n in ('D3', 'A3'): b.put(reed(R, hz(n), 11, .8, 2.5), 1.0, .26, .1, .6)
        for k, n in enumerate(('D4', 'E4', 'F4', 'G4', 'A4', 'A#4', 'C#5', 'D5')): b.put(violin(R, hz(n), .62, 1.), S['india'].start + S['india'].e(5) + .1 + k * .29, .34 + .03 * k, .1, .6)
        for n in ('D3', 'A3', 'D4', 'F#4', 'A4', 'D5'): b.put(reed(R, hz(n), 3.6, .9, .15), DUR - 4.6, .34, .1, .6)
    return b.dry, b.wet
def effects(_):
    b = Bus(9); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def thud(t, g=.6, f=78, p=0.): x = tt(.4); b.put(np.sin(2 * np.pi * f * x * (1 + .5 * np.exp(-x * 40))) * np.exp(-x * 17) + flt(N(.4), 500, 'low') * np.exp(-x * 30) * 1.2, t, g, p, .25)
    def pat(t, g=.3, p=0.): x = tt(.10); b.put(flt(N(.10), (300, 2200), 'band') * np.exp(-x * 60), t, g, p, .15)
    def tick(t, g=.2, f=2300, p=0.): x = tt(.07); b.put(np.sin(2 * np.pi * f * x) * np.exp(-x * 90) + flt(N(.07), 3000, 'high') * np.exp(-x * 160) * .4, t, g, p, .2)
    def swish(t, d=.5, g=.1, lo=500, hi=4000, p=0.): x = tt(d); b.put(flt(N(d), (lo, hi), 'band') * np.sin(np.pi * x / d) ** 2, t, g, p, .2)
    def rumble(t, d, g): x = tt(d); b.put(flt(flt(N(d), 95, 'low'), 28, 'high') * np.minimum(x / .25, 1) * np.exp(-np.maximum(x - d * .35, 0) * 2.2) * 5, t, g, 0, .3)
    def creak(t, d, g): x = tt(d); r = np.cumsum(R.uniform(.02, .09, 80)); r = r[r < d - .06]; y = np.zeros(len(x)); [y.__setitem__(slice(int(q * SR), int(q * SR) + 1400), y[int(q * SR):int(q * SR) + 1400] + flt(R.normal(0, 1, 1400), (180, 900), 'band') * np.exp(-np.arange(1400) / 240) * R.uniform(.4, 1)) for q in r if int(q * SR) + 1400 < len(y)]; b.put(y, t, g, 0, .3)
    def scrawl(t, d, g=.09): [swish(q, .09, g, 1800, 6500, .1) for q in np.arange(t, t + d, .115)]
    swish(0, 9, .05, 200, 900); swish(8.5, 7, .04, 200, 900); swish(at('hook', 2) - .2, .8, .14, 900, 6000, .4)
    T = S['title'].start; creak(T + .3, 1.6, .5); thud(T + 1.9, 1.3, 55); creak(T + 2.0, 2.2, .7); pat(T + 2.2, .5)
    scrawl(at('claim', 1, 1), 1.25); tick(at('claim', 2, 1), .35, 900); swish(at('claim', 2, 1) + .05, .22, .2, 1500, 6000); thud(at('claim', 3) + .35, .9, 95)
    creak(at('fit', 0, 1), 3, .3)
    W = lambda *c: at('wegener', *c); pat(W(1) - .1, .5, -.5); pat(W(1) + .1, .5, .5); [pat(W(2, k) + i * .2, .4, (-.6, .6)[k]) for k in (0, 1) for i in range(7)]; creak(W(3), 3.4, .35); [swish(W(4, 1) + i * 1.256, .4, .2, 120, 700, -.4) for i in range(4)]; thud(W(5, 1) + .9, .8, 120, 0); thud(W(5, 1) + 1.15, .6, 160, .1); swish(W(6) - .3, 9.5, .10, 250, 1300)
    H = lambda *c: at('tharp', *c)
    for j in np.arange(S['tharp'].start + .4, H(2, 1), 1.9): x = tt(1.4); b.put(np.sin(2 * np.pi * 1180 * x) * np.exp(-x * 4.5), j, .045, .2, .9)      # the ships' echoes
    creak(H(2, 1), 1.5, .5); pat(H(3, 1), .4, .3); [tick(H(4, 1) - .1 + j * .22, .30, 1500 + 60 * j) for j in range(11)]
    Q = lambda *c: at('stripes', *c); rumble(S['stripes'].start, 5, .16); [tick(q, .16, 700, .6) for q in np.linspace(Q(2), S['stripes'].start + S['stripes'].e(2) - .7, 14)]; tick(Q(3) + .1, .4, 500); swish(Q(4) - .1, .4, .12, 900, 6000, -.3); thud(S['stripes'].start + S['stripes'].w(4, 'turned') + .15, .8, 95, -.3); swish(Q(4, 1) - .1, .4, .12, 900, 6000, .3); thud(Q(4, 2) + .35, .8, 95, .3)
    K = lambda *c: at('sink', *c); rumble(K(1, 1), 4.5, .2); creak(K(2, 1), 2.4, .4); G = K(3, 2) + .9; [tick(G + d, .3, f, .4) for d, f in ((1.35, 2700), (1.6, 3300), (1.95, 2200))]; swish(K(3, 2), 2.6, .08, 400, 2500); pat(K(4) + .3, .4, -.4); pat(K(4, 2) + .1, .4); creak(K(5, 1) + .4, 2.6, .25)
    I = lambda *c: at('india', *c); swish(I(1, 1), 3.6, .10, 200, 1100); swish(I(2), 1.6, .15, 400, 2600); [pat(I(3) + .5 + .22 * i, .22, -.4 + .1 * i) for i in range(7)]; thud(I(4) + 1.2, 1.4, 46); rumble(I(4) + 1.2, 3, .32); creak(I(5), S['india'].e(5) - S['india'].c(5) + 2.4, .75); rumble(I(5), 5.2, .2); swish(I(6) - .4, 4, .06, 250, 1200)
    creak(at('still', 0, 1) + .3, 2.8, .25); swish(at('still', 1, 1), 4.2, .07, 700, 5000)
    hit = at('quake', 0, 1) + 2.35; rumble(hit, 6.5, .85); thud(hit, 1.2, 40); creak(hit, 1.8, .9); [pat(hit + .25 + .17 * i * R.uniform(.8, 1.2), .3 * .85 ** i, R.uniform(-.6, .6)) for i in range(14)]
    [tick(q, .05 + .10 * R.random(), R.uniform(1300, 2600), R.uniform(-.7, .7)) for q in S['edges'].start + .3 + np.sort(R.random(110)) * (S['edges'].c(1) + .2)]; creak(at('edges', 3), 3.6, .35); thud(at('edges', 3, 2), .7, 130, -.2)
    creak(at('future', 1), 3, .28); creak(at('future', 1, 1), 3, .28); scrawl(at('fault', 1), S['fault'].c(1, 1) - S['fault'].c(1) + .9); swish(at('fault', 2) - .3, 8, .05, 250, 1200); return b.dry, b.wet
def job(k): return effects(0) if k == 'fx' else band(k)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: P = dict(zip(('b', 'c', 'pk', 'm', 'fx'), ex.map(job, ('b', 'c', 'pk', 'm', 'fx'))))
    R = np.random.default_rng(1); t = np.arange(int(1.9 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 3.6) * np.minimum(t / .012, 1), (170, 5000), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); verb = lambda w: np.stack([fftconvolve(a, b)[:L] for a, b in zip(w, ir)]) * .8
    from concurrent.futures import ThreadPoolExecutor
    mw = sum(P[k][1] for k in P if k != 'fx'); 
    with ThreadPoolExecutor(2) as ex: vm, vf = ex.map(verb, (mw, P['fx'][1]))
    music = sum(P[k][0] for k in P if k != 'fx') + vm; fx = P['fx'][0] + vf; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say = np.abs(v) > .01; vr = np.sqrt((v[say] ** 2).mean()); v = v / vr * .115
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); rms = lambda x: np.sqrt((x ** 2).mean()); music *= .062 / rms(music); fx *= .30 / np.abs(fx).max(); x = music * duck + fx * (.55 + .45 * duck) + v * .98
    k = np.arange(L) / SR; q0, q1 = S['quake'].start, S['quake'].end; x = x * np.minimum(k / .3, 1) * np.clip((DUR - k) / 1.2, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); y = x * 10 ** ((-16 - I) / 20); y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    g = 10 ** ((-16 - I) / 20); db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); w = slice(int(60 * SR), int(330 * SR)); print('loudness before', I, '| voice', db(v[say] * g), '| music under the voice', db((music * duck)[:, say] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

"""A small string band with knitting needles for a drummer: python score.py -> build/mix.wav

The tune spells G-A-T-T-A-C-A, with T as the note "ti". A misprint sharpens its C, and later that is the note that opens a new key."""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfilt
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
@lru_cache(None)
def pluck(f, d=1.6, bright=3200, keep=.996, seed=0):
    """A plucked string: a burst of noise going round a loop that dulls it a little each time."""
    p = SR / f; n = int(p - .5); a = np.zeros(n + 2); a[0] = 1; a[n] = a[n + 1] = -keep / 2; m = int((d + .1) * SR * (n + .5) / p) + 9; x = np.zeros(m); x[:n] = np.random.default_rng([seed, n]).uniform(-1, 1, n); x = flt(x, bright, 'low'); x[:n] -= x[:n].mean(); y = lfilter([1], a, x)
    t = tt(d); y = np.interp(np.arange(len(t)) * (n + .5) / p, np.arange(m), y); y = y + .5 * flt(y, (170, 420), 'band', 1); return y / (np.abs(y).max() + 1e-9) * np.minimum((d - t) / .08, 1) * np.minimum(t / .001, 1)
def fiddle(R, f, d, v=1.):
    n = int((d + .10) * SR); t = np.arange(n) / SR; vib = .005 * np.sin(2 * np.pi * 5.4 * t + R.random() * 6) * np.minimum(t / .35, 1); ph = 2 * np.pi * np.cumsum(f * (1 + vib + .008 * np.exp(-t * 26))) / SR; x = sum(np.sin(k * ph) / k * (1 + .5 * math.sin(k * 1.7)) * (.35 + np.exp(-((f * k - 480) / 260) ** 2) + .8 * np.exp(-((f * k - 1150) / 500) ** 2) + .6 * np.exp(-((f * k - 2700) / 700) ** 2)) for k in range(1, 22) if f * k < 9000); x = x + flt(R.normal(0, 1, n), (1800, 6000), 'band') * .06
    return x * np.minimum(t / .055, 1) ** 1.3 * np.minimum((d + .10 - t) / .12, 1) * (1 + .12 * np.sin(2 * np.pi * 5.4 * t)) * v * .30
def needle(R, f=2300): t = tt(.07); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.52 * t) + .3 * np.sin(2 * np.pi * f * 2.71 * t)) * np.exp(-t * 120) + flt(R.normal(0, 1, len(t)), (2500, 9000), 'band') * np.exp(-t * 300) * .5
G, D, C_, Am, Em = ('G2', 'D3', ('G3', 'B3', 'D4')), ('D2', 'A2', ('F#3', 'A3', 'D4')), ('C2', 'G2', ('G3', 'C4', 'E4')), ('A2', 'E2', ('A3', 'C4', 'E4')), ('E2', 'B2', ('G3', 'B3', 'E4')); A7 = ('A2', 'E2', ('G3', 'C#4', 'E4'))
BARS = [(G, [('G4', 1), ('A4', 1), ('B4', 1), ('B4', 1)]), (Am, [('A4', 1), ('C5', 1), ('A4', 2)]), (Em, [('D5', 1), ('B4', 1), ('G4', 1), ('B4', 1)]), (D, [('A4', 1), ('G4', 1), ('A4', 2)]), (G, [('G4', 1), ('A4', 1), ('B4', 1), ('B4', 1)]), (C_, [('A4', 1), ('C5', 1), ('E5', 2)]), (D, [('D5', 1), ('C5', 1), ('A4', 1), ('F#4', 1)]), (G, [('G4', 3), (None, 1)])]
SLIP = {1: (Am, [('A4', 1), ('C#5', 1), ('A4', 2)])}; USE = {1: (A7, [('A4', 1), ('C#5', 1), ('E5', 2)]), 2: (D, [('F#5', 1), ('D5', 1), ('A4', 1), ('D5', 1)]), 3: (D, [('A4', 1), ('C5', 1), ('A4', 2)])}
#       shot, level, players (b bass, g guitar, m mandolin tune, f fiddle tune, n needles), seconds a bar, changed bars, canon
PLAN = [('hook', .62, 'gn', 2.4, {}, 0), ('title', 1.6, 'bgmfn', 1.7, {}, 0), ('stitches', .72, 'bgmn', 2.1, {}, 0), ('copy', .72, 'bgmfn', 2.1, {}, 1), ('read', .75, 'bgmn', 1.9, {}, 0), ('same', .66, 'bgn', 2.1, {}, 0), ('photo', .60, 'gf', 3.5, {}, 0), ('misprint', .68, 'bgmn', 2.1, SLIP, 0), ('milk', .82, 'bgmfn', 2.0, USE, 0), ('banana', .74, 'bgmn', 2.1, {}, 0), ('rest', .62, 'bgn', 2.2, {}, 0), ('scissors', .58, 'gf', 3.0, {}, 0), ('you', .66, 'bgmn', 2.2, USE, 0), ('end', .72, 'bgmf', 2.3, USE, 0), ('credit', 1.5, 'bgmfn', 1.8, USE, 0)]
def band(w):
    b = Bus(ord(w) + 3); R = b.R
    for id_, g, who, bar, new, canon in PLAN:
        if w not in who: continue
        t0, t1 = S[id_].start + .1, S[id_].end - (2.4 if id_ == 'photo' else 0); n = max(round((t1 - t0) / bar), 1); n = max(n // 2 * 2, 2) if id_ in ('title', 'credit') else n; q = (t1 - t0) / n / 4; h = lambda s_=.006: R.normal(0, s_)
        for i in range(n):
            k = i % 8; k = 7 if i == n - 1 and id_ in ('title', 'credit', 'end', 'milk', 'photo') else k; (lo, hi, ch), tn = new.get(k, BARS[k]); t = t0 + i * 4 * q
            if w == 'b': [b.put(pluck(hz(m), 1.3, 900, .992), t + j * q + h(), g * .75, 0, .1) for j, m in ((0, lo), (2, hi))]
            if w == 'g':
                if 'f' in who and 'b' not in who: [b.put(pluck(hz(m), 2.2, 2200), t + j * q / 2 + h(), g * .30, -.3, .3) for j, m in enumerate((lo[:-1] + str(int(lo[-1])), ch[0], ch[1], ch[2], ch[1], ch[0], ch[1], ch[2]))]
                else: [b.put(pluck(hz(c), .55 if j % 2 else 1.1, 2600), t + j * q + .011 * z + h(.004), g * (.24 if j % 2 else .13), -.35, .2) for j in range(4) for z, c in enumerate(ch)]
            if w == 'n': [b.put(needle(R, 2200 if j % 2 else 2750), t + j * q / 2 + (.018 if j % 2 else 0) + h(.005), g * (.16 if j % 4 == 2 else .09) * R.uniform(.7, 1.1), .3 if j % 2 else -.15, .15) for j in range(8)]
            if w in 'mf':
                p = 2. if canon and w == 'f' else 0.
                for m, d in tn:
                    at = t + p * q + h()
                    if m and w == 'm':
                        b.put(pluck(hz(m) * 2, 1.0, 5200, .994, 1), at, g * .30, .3, .3); b.put(pluck(hz(m) * 2 * 1.002, 1.0, 5200, .994, 2), at + .008, g * .25, .36, .3)
                        if d >= 2: [b.put(pluck(hz(m) * 2, .3, 5200, .99, 3 + u % 2), at + (1 + u * .25) * q, g * .12, .33, .3) for u in range(int(d * 4) - 4)]
                    if m and w == 'f' and at < t1: b.put(fiddle(R, hz(m), d * q * .96), at, g * .42, .1 if canon else -.1, .4)
                    p += d
    return b.dry, b.wet
def sounds(_):
    b = Bus(8); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def tick(t, g=.25, f=2300, p=0.): b.put(needle(R, f), t, g, p, .3)
    def pat(t, g=.3, f=190, p=0.): x = tt(.16); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-x * 50))) / SR) * np.exp(-x * 30) + flt(N(.16), (200, 1400), 'band') * np.exp(-x * 45) * .5, t, g, p, .15)      # something soft lands on wool
    def pull(t, d, g=.12, p=0.): x = tt(d); b.put(flt(N(d)[:len(x)], (700, 3800), 'band') * np.sin(np.pi * x / d) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 31 * x)), t, g, p, .15)      # yarn running
    def knit(a, z, r=9., g=.10, p=0.): [tick(q + R.normal(0, .008), g * R.uniform(.6, 1), 2100 + 700 * (i % 2), p) for i, q in enumerate(np.arange(a, z, 1 / r))]
    def snip(t, g=.3): x = tt(.12); [b.put(flt(N(.12), (3000, 11000), 'band') * np.exp(-x * 70), t + q, g * k, 0, .3) for q, k in ((0, .6), (.085, 1.))]; b.put(np.sin(2 * np.pi * 4100 * x) * np.exp(-x * 40), t + .09, g * .25, 0, .4)
    def boing(t, g=.25, f=170): x = tt(.7); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * x + .22 * np.sin(2 * np.pi * 11 * x) * np.exp(-x * 4))) / SR) * np.exp(-x * 6) * np.minimum(x / .004, 1), t, g, .2, .25)
    pull(at('hook', 1) - .2, 1.6, .12); pull(at('hook', 1, 1) - .1, 2.3, .16); pat(at('hook', 1, 1) + 2.2, .35, 130); [pat(at('hook', 2, 1) - .1 + .02 * i, .16, 200 + 30 * i, -.5 + .3 * i) for i in range(4)]; T = S['title'].start; knit(T + .05, T + 2.2, 9, .16); pat(T + 2.4, .4, 140)
    e = S['stitches'].start; [pat(e + .8 + .28 * i, .3, 170 + 30 * i, -.5 + .33 * i) for i in range(4)]; knit(at('stitches', 0, 1), at('stitches', 1) - .4, 14, .06); [pat(at('stitches', 1, 1) + u, .25, 180 + 60 * v) for u, v in ((-.1, 0), (0, 1))]; pull(at('stitches', 2) + .2, 3.4, .16)
    k = S['copy']; pat(k.start + 2.2, .3, 120); knit(at('copy', 1) - .2, k.end - .3, 8, .09, -.1); [pull(q, .35, .22, .3) for q in np.arange(at('copy', 1, 1), at('copy', 2) - .5, 1.5)]; r = S['read']; a = r.start + r.c(1) - .2; [(pat(q, .16, 300 + 40 * (i % 5), .1), tick(q - .06, .14)) for i, q in enumerate(np.arange(a, r.end - .3, .62))]; pull(at('read', 2) - .2, 2.4, .14, .3)
    m = S['same']; [pat(at('same', 1) - .1 + .06 * i, .2, 240 + 30 * i, -.5 + .25 * i) for i in range(5)]; pat(at('same', 1, 1) - .1, .25, 200, .4)
    f = S['photo']; x = tt(2.2); b.put((np.sin(2 * np.pi * 100 * x) + .4 * np.sin(2 * np.pi * 300 * x) + flt(N(2.2), (2000, 6000), 'band') * .3) * np.sin(np.pi * x / 2.2), f.start + .5, .07, 0, .3); [pat(f.start + f.c(1) + 1.2 + .4 * i, .12, 150) for i in range(3)]; [tick(at('photo', 1, 1) + .13 * i, .12, 1500 + 60 * i) for i in range(12)]
    p = S['misprint']; knit(p.start + .2, at('misprint', 1, 1) - .4, 7, .06); boing(at('misprint', 2, 1) - .15, .35); boing(at('milk', 0, 2) - .3, .22, 200); q0 = at('milk', 0, 2) + .6; [b.put(np.sin(2 * np.pi * (330 + 90 * j) * tt(.09)) * np.exp(-tt(.09) * 40), q0 + .24 * j, .14, .3, .2) for j in range(4)]
    j = S['banana']; [pat(at('banana', 0, 1) - .1 + .2 * i, .2, 220 + 25 * i, -.2 + .08 * i) for i in range(6)]; [pat(at('banana', 1, 1) - .2 + z, .28, 170 + 40 * i) for i, z in enumerate((0, .9, 1.7))]; z = S['rest']; [tick(q, .07, R.uniform(1500, 3200), R.uniform(-.6, .6)) for q in np.sort(R.uniform(z.c(1), z.c(1) + 5, 60)) + z.start]
    [pat(at('rest', *c) + d, .35, 130) for c, d in (((2, 0), -.2), ((2, 2), -.1))]; c = S['scissors']; [snip(c.start + math.pi * (i + 1) / 2.4 - .08, .22) for i in range(int(c.c(0, 1) / 1.31))]; [snip(q, .3) for q in np.arange(at('scissors', 1, 1) + .4, c.end - .4, math.pi / 2.4)]
    y = S['you']; o0 = y.c(0, 2) - .2; [pat(y.start + i / 1.4, .3, 110, 0) for i in range(int(o0 * 1.4) + 1, int((y.c(1) - .2) * 1.4) + 1)]; w0, w1 = at('you', 1, 1) - .1, at('you', 1, 2) - .1; x = tt(w1 - w0); b.put(flt(N(w1 - w0)[:len(x)], (900, 7000), 'band') * np.minimum(np.minimum(x / .15, 1), (w1 - w0 - x) / .2), w0, .07, 0, .2); n = S['end']; [pull(at('end', 0, 1) - .4 + 3.6 / 13 * i, .25, .16, -.5 + i % 2) for i in range(13)]; pat(at('end', 1) - .2, .35, 130); pat(at('end', 1, 1) + .3, .3, 190); c = S['credit'].start; knit(c + .1, c + 4.2, 10, .07); return b.dry, b.wet
def job(k): return sounds(0) if k == 'fx' else band(k)
if __name__ == '__main__':
    K = ('b', 'g', 'm', 'f', 'n', 'fx')
    with ProcessPoolExecutor(6) as ex: P_ = dict(zip(K, ex.map(job, K)))
    R = np.random.default_rng(1); t = np.arange(int(1.2 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 5.5) * np.minimum(t / .006, 1), (220, 5600), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); mus = [k for k in P_ if k != 'fx']; mw = sum(P_[k][1] for k in mus)
    with ThreadPoolExecutor(4) as ex: V_ = list(ex.map(lambda q: fftconvolve(*q)[:L], [(w, i) for W_ in (mw, P_['fx'][1]) for w, i in zip(W_, ir)]))
    music_, fx = sum(P_[k][0] for k in mus) + np.stack(V_[:2]) * .7, P_['fx'][0] + np.stack(V_[2:]) * .6; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean())
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); music_ *= .058 / rms(music_); fx *= .017 / rms(fx); fx = .30 * np.tanh(fx / .30); x = music_ * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.2, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((music_ * duck)[:, say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

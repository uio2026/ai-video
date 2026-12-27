"""Bowed glass and strings whose notes stay blurred until somebody listens: python score.py -> build/mix.wav

A blurred note is a cloud of the same note many times over, each a little off in pitch and time. When the film looks, the cloud
closes on one clear tone. The cat has its own four notes, on a bassoon, and they never get to the fifth until the last scene."""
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
env = lambda t, d, a, r: np.minimum(t / a, 1) ** 1.4 * np.minimum(np.maximum(d - t, 0) / r, 1)
def glass(R, f, d, blur=0., n=7):
    """Several bowed glasses on one note. blur spreads them, in semitones; it may be a curve over the note."""
    t = tt(d); b = blur(t / d) if callable(blur) else blur; x = 0
    for i in range(n if callable(blur) or blur > 0 else 2): o = R.normal(0, 1); w = 2 * np.pi * np.cumsum(f * 2 ** (np.broadcast_to(b, t.shape) * o / 12) * (1 + .0012 * np.sin(2 * np.pi * R.uniform(3.6, 5) * t + R.random() * 6))) / SR + R.random() * 6; x = x + (np.sin(w) + .16 * np.sin(2.0 * w) + .10 * np.sin(2.76 * w) + .05 * np.sin(5.1 * w)) * (1 + .22 * np.sin(2 * np.pi * R.uniform(.7, 2.4) * t + R.random() * 6))
    return x / math.sqrt(n) * env(t, d, min(.7, d / 3), min(1.1, d / 2.5)) * .33
def strings(R, f, d, soft=1700, n=5):
    t = tt(d); x = 0
    for i in range(n): w = 2 * np.pi * np.cumsum(f * (1 + R.normal(0, .0016) + .0030 * np.sin(2 * np.pi * R.uniform(4.6, 5.8) * t + R.random() * 6))) / SR + R.random() * 6; x = x + sum(np.sin(k * w) / k for k in range(1, 15) if f * k < 7500)
    return flt(x, soft, 'low', 1) / n * env(t, d, min(.5, d / 3), min(.8, d / 2.5)) * .5
def pizz(f, d=.7): t = tt(d); return sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 * np.exp(-t * (5 + 2.2 * k)) for k in range(1, 12) if f * k < 8000) * np.minimum(t / .003, 1) * .7
def bassoon(R, f, d):
    t = tt(d); w = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5 * t) * np.minimum(t / .3, 1) - .02 * np.exp(-t * 40))) / SR; return sum(np.sin(k * w) * (.4 + 1.5 * math.exp(-((f * k - 480) / 190) ** 2) + .6 * math.exp(-((f * k - 1150) / 260) ** 2)) / k ** .55 for k in range(1, 18) if f * k < 5500) * env(t, d, .03, .07) * .22
CH = [('D2', ('A3', 'D4', 'F4')), ('A#1', ('A#3', 'D4', 'F4')), ('G1', ('A#3', 'D4', 'G4')), ('A1', ('A3', 'C#4', 'E4')), ('F1', ('A3', 'C4', 'F4')), ('C2', ('G3', 'C4', 'E4')), ('G1', ('G3', 'A#3', 'D4')), ('A1', ('A3', 'D4', 'E4'))]; BR = [('D2', ('A3', 'D4', 'F#4')), ('B1', ('B3', 'D4', 'F#4')), ('G1', ('B3', 'D4', 'G4')), ('A1', ('A3', 'C#4', 'E4'))]
TUNE = ['A5', 'F5', 'D5', 'E5', 'F5', 'G5', 'A5', 'E5']; TB = ['A5', 'F#5', 'D5', 'E5']
#       shot, level, blur in semitones, seconds a chord, plucked strings, bright chords
PLAN = [('hook', .8, .55, 4.2, 0, 0), ('title', 1.5, .1, 2.6, 1, 1), ('lumps', .7, .05, 3.2, 1, 1), ('wave', .9, .6, 4.0, 0, 0), ('dots', .75, .3, 3.5, 1, 0), ('squeeze', .7, .5, 3.6, 0, 0), ('box', .65, .12, 3.4, 1, 0), ('warm', .65, .1, 3.3, 1, 1), ('pocket', .7, .08, 3.5, 1, 1), ('game', .62, 0., 2.9, 2, 1), ('pair', .85, .35, 2.8, 2, 0), ('bell', .7, .1, 3.6, 1, 0), ('means', .7, .4, 3.7, 0, 0), ('works', .8, .15, 3.1, 1, 1), ('ask', .55, .2, 4.0, 0, 0), ('credit', 1.4, 0., 2.8, 1, 1)]
def band(w):
    b = Bus(ord(w) + 5); R = b.R
    for id_, g, bl, bar, pl, br in PLAN:
        s = S[id_]; t0, t1 = s.start + (.9 if id_ == 'hook' else .05), s.end + (.4 if id_ != 'credit' else -.2)
        if id_ == 'ask': t1 = s.start + s.c(1) + 1.2
        q = BR if br else CH; n = max(round((t1 - t0) / bar), 1); d = (t1 - t0) / n
        for i in range(n):
            lo, ch = q[(i if not (id_ == 'credit' and i == n - 1) else 0) % len(q)]; t = t0 + i * d
            if w == 'g':
                m = (TB if br else TUNE)[i % len(TB if br else TUNE)]; [b.put(glass(R, hz(c) * 2, d + 1.2, bl, 6 if bl > .2 else 3), t, g * .22, (-.5, .1, .5)[j], .7) for j, c in enumerate(ch)]; b.put(glass(R, hz(m), d + .9, (lambda u: bl * np.clip(1 - u * 2.4, 0, 1)) if bl else 0., 6), t + d * .25, g * .40, .15, .7)
            if w == 's': b.put(strings(R, hz(lo) * 2, d + .7, 700), t, g * .42, -.1, .35); [b.put(strings(R, hz(c), d + .7, 1500), t, g * .15, (-.4, .3, .5)[j], .5) for j, c in enumerate(ch)]
            if w == 'p' and pl:
                k = 4 * pl if d < 3.4 else 6 * pl
                for j in range(k): m = (lo[:-1] + str(int(lo[-1]) + 1), ch[1], ch[2], ch[0])[j % 4]; b.put(pizz(hz(m) * (2 if j % 4 else 1)), t + j * d / k + R.normal(0, .006), g * (.36 if j % 4 == 0 else .20), -.3 + .2 * (j % 4), .35)
    return b.dry, b.wet
def sounds(_):
    b = Bus(8); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def drip(t, g=.3, f=700, p=0.): x = tt(.16); b.put(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * x / .16)) / SR) * np.exp(-x * 30) * np.minimum(x / .003, 1), t, g, p, .5)
    def brush(t, d, g=.10, p=0.): x = tt(d); b.put(flt(N(d)[:len(x)], (900, 5200), 'band') * np.sin(np.pi * x / d) ** .8 * (.6 + .4 * n1(len(x))), t, g, p, .2)
    def n1(n): return np.abs(flt(R.normal(0, 1, n), 14, 'low')) * 18
    def tap(t, g=.25, f=260, p=0.): x = tt(.12); b.put(np.sin(2 * np.pi * f * x) * np.exp(-x * 50) + flt(N(.12), (400, 3000), 'band') * np.exp(-x * 90) * .5, t, g, p, .25)
    def look(t, f=1174, g=.22): x = tt(2.2); b.put((np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 7)) * np.exp(-x * 2.6) * np.minimum(x / .002, 1), t, g, 0, .6)      # the cloud closes on one point
    def says(t, n=4, g=.55, p=0., end=False):
        for i, (m, d) in enumerate((('D3', .22), ('F3', .22), ('E3', .2), ('A3', .42), ('D3', .7))[:5 if end else n]): b.put(bassoon(R, hz(m), d), t, g, p, .3); t += d + .05
    def coin(t, p=0.): x = tt(.5); [b.put(np.sin(2 * np.pi * f * x) * np.exp(-x * 14), t, .07, p, .4) for f in (3100, 4870)]
    for s in PLAN[1:]: s[0] not in ('wave', 'dots', 'pair') and brush(S[s[0]].start + .05, 1.1, .09, -.2)
    h = S['hook']; drip(h.start + .84, .55, 380); look(h.start + h.w(1, 'dot') - .15); says(h.start + h.c(2, 1) + 1.55, 4, .5, -.4); T = S['title'].start; brush(T + .2, 1.5, .12); says(T + 1.7, 4, .4, .4)
    l = S['lumps']; [drip(l.start + l.c(0, 1) + .1 * i, .10, R.uniform(500, 1100), R.uniform(-.6, .6)) for i in range(26)]; [drip(l.start + l.c(1) - .3 + .25 * i, .25, 500 + 60 * i, -.2 + .15 * i) for i in range(5)]; [drip(at('lumps', 1, 1) + math.pi / 1.7 * i, .22, 420) for i in range(1, 4)]
    d = S['dots']; look(d.start + d.w(0, 'dot') - .1, 1046); look(d.start + d.w(0, 'somewhere') + .1, 1318); m0 = at('dots', 1) - .1; q = np.log(np.arange(1, 1400, 1.0) / 4 + 1) / 1.55; [b.put(np.sin(2 * np.pi * R.choice((1046, 1174, 1396, 1568, 1760, 2093)) * tt(.05)) * np.exp(-tt(.05) * 70), m0 + z, .075 * (1 - .75 * i / 1400), R.uniform(-.2, .9), .4) for i, z in enumerate(q)]; look(at('dots', 2, 1), 880, .16)
    z = S['squeeze']; [tap(z.start + v, .3, 200) for v in (z.c(0, 1) - .2, z.c(1, 1) + .2)]; x = S['box']; [tap(x.start + x.c(1) - .1 + .5 * i, .2, 150) for i in range(2)]; [b.put(np.sin(2 * np.pi * 2100 * tt(.02)) * np.exp(-tt(.02) * 160), x.start + v, .12, .3, .3) for v in np.sort(R.uniform(x.c(1, 1), x.c(1, 2) - .3, 14))]; tap(at('box', 1, 2) - .2, .5, 110); [brush(at('box', 2) + .4 + .7 * i, .5, .07, .4) for i in range(5)]; tap(at('box', 2, 1) + 1., .5, 140, .4); [tap(at('box', 3) - .2 + .22 * i, .2, 300 + 20 * i, -.6 + .16 * i) for i in range(8)]; says(at('box', 3, 1) + 1.0, 4, .6)
    w = S['warm']; [drip(q, .045, R.uniform(1200, 2400), R.uniform(-.7, .7)) for q in np.sort(R.uniform(w.start + .4, w.end, 60))]; [tap(at('warm', 1) - .2 + .25 * i, .2, 500 + 120 * i, (-.7, .6, -.3, .3)[i]) for i in range(4)]; g = S['game']; a = g.start + g.c(0, 1) - .1; [coin(a, k) or coin(a + 1.1, k) for k in (-.5, .5)]; [tap(a + 1.12, .25, 200, k) for k in (-.5, .5)]; [tap(at('game', 1) + .1 * i, .2, 260 + 30 * i) for i in range(3)]; tap(at('game', 1, 1) - .15, .35, 160); [look(at('game', 2, 1) - .1 + .3 * i, 1174, .07) for i in range(3)]; tap(at('game', 2, 1) + .8, .4, 120)
    p = S['pair']; o = p.start + p.c(0, 1) + .4; [(coin(o + i / 3 + .04, .5 * (-1) ** i), tap(o + i / 3 + .12, .10, 330)) for i in range(int((p.end - o) * 3))]; look(at('pair', 1) + .6, 1396, .2); e = S['bell']; brush(at('bell', 0, 1) - .3, .8, .16); u = at('bell', 1, 2) - .1; x = tt(3.2); b.put(np.sin(2 * np.pi * np.cumsum(600 + 120 * x) / SR) * np.sin(np.pi * x / 3.2) ** .5, u, .05, 0, .5); [look(u + .6, f, .10) for f in (1174, 1480)]; [coin(at('bell', 2) + .25 * i, .5 * (-1) ** i) for i in range(20)]
    m = S['means']; [tap(at('means', 1) - .1 + .25 * i, .25, 220 - 25 * i, -.5 + .3 * i) for i in range(4)]; brush(at('means', 1, 1) + .6, .8, .10, .1); says(at('means', 2, 1) + .2, 2, .3, -.5); [tap(at('means', 2, 1) + v, .25, 200) for v in (1., S['means'].c(2, 2) - S['means'].c(2, 1) - .3)]; k = S['ask']; [tap(k.start + i / 7, .10, 420 + 15 * i) for i in range(20)]
    up = k.start + k.c(1) + 1.9; x = tt(.6); b.put(np.sin(2 * np.pi * np.cumsum(230 + 190 * x + 30 * np.sin(2 * np.pi * 17 * x)) / SR) * np.sin(np.pi * x / .6) * .6 + flt(N(.6)[:len(x)], (500, 2500), 'band') * np.sin(np.pi * x / .6) * .3, up, .20, 0, .3); tap(up + .55, .3, 130, -.3); tap(k.start + k.c(2) + .4, .2, 700, .4); says(k.start + k.e(2) + 1.9, 5, .75, -.1, True); return b.dry, b.wet
def job(k): return sounds(0) if k == 'fx' else band(k)
if __name__ == '__main__':
    K = ('g', 's', 'p', 'fx')
    with ProcessPoolExecutor(4) as ex: P_ = dict(zip(K, ex.map(job, K)))
    R = np.random.default_rng(1); t = np.arange(int(2.4 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 2.6) * np.minimum(t / .006, 1), (220, 5600), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); mus = [k for k in P_ if k != 'fx']; mw = sum(P_[k][1] for k in mus)
    with ThreadPoolExecutor(4) as ex: V_ = list(ex.map(lambda q: fftconvolve(*q)[:L], [(w, i) for W_ in (mw, P_['fx'][1]) for w, i in zip(W_, ir)]))
    music_, fx = sum(P_[k][0] for k in mus) + np.stack(V_[:2]) * .7, P_['fx'][0] + np.stack(V_[2:]) * .6; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean())
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); music_ *= .058 / rms(music_); fx *= .017 / rms(fx); fx = .30 * np.tanh(fx / .30); x = music_ * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .1, 1) * np.clip((DUR - k) / 1.2, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((music_ * duck)[:, say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

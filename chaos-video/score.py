"""Two pianos that begin alike: python score.py -> build/mix.wav

Both read their notes from the same three equations. The right-hand piano starts .000127 lower, and nothing else is different.
"""
import subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from scenes import *
SR = 48000; S = {s.id: s for s in timeline()['S']}; DUR = timeline()['duration']; L = int((DUR + 1) * SR); tt = lambda d: np.arange(int(d * SR)) / SR; flt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
class Bus:
    def __init__(s, seed): s.dry, s.wet, s.R = np.zeros((2, L)), np.zeros((2, L)), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.35):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; a = (pan + 1) * np.pi / 4
        for c, k in enumerate((np.cos(a), np.sin(a))): s.dry[c, i:i + len(x)] += x * g * k * 1.3; s.wet[c, i:i + len(x)] += x * g * k * send * 1.3
_n = {}
def piano(m, d=2.6, v=.6):
    k_ = m, d, round(v, 1)
    if k_ not in _n: f = hz(m); t = tt(d); _n[k_] = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 3.5e-4 * k * k) * t * (1 + e) + k) / k ** (1.8 - .6 * v) * (.75 * np.exp(-t * (1.3 + .6 * k) * (f / 220) ** .45) + .25 * np.exp(-t * (.4 + .25 * k))) for k in range(1, 15) for e in (0, 5e-4) if f * k < 10000) * np.minimum(t / .003, 1) * np.minimum((d - t) / .2, 1) * .22 * v
    return _n[k_]
BASS = [(38,), (35,), (43,), (45,)]      # D, b, G, A
def note(x, bar):      # where a trajectory stands becomes a step of the scale
    k = int(np.clip(round((x + 19) / 38 * 12), 0, 12)); return 62 + 12 * (k // 5) + [0, 2, 4, 7, 9][k % 5]
Q = .19      # the length of a note
#      shot, level, first moment on the curve, how much of the curve passes with each note, bass
PLAN = [('title', 1.5, 0., .10, 1), ('clock', .7, 0., .10, 1), ('machine', .62, 2., .10, 0), ('double', .8, 5., .20, 1), ('pendulum', .8, 1., .115, 1), ('butterfly', .75, 12., .10, 1), ('rabbits', .7, 0., .10, 0), ('forecast', .75, 4., .115, 1), ('end', .8, 0., .10, 0), ('credit', 1.4, 0., .10, 1)]
def music(_):
    b = Bus(3); R = b.R; W_ = M.twins()[..., 0]; at = lambda T, k: W_[min(int(T / .005), len(W_) - 1), k]
    def pair(t, T, bar, g, i): a = 1.15 if i % 4 == 0 else .8; [b.put(piano(note(at(T, k), bar), 2.2, .6), t + R.normal(0, .003), g * .40 * a, (-.55, .55)[k], .35) for k in (0, 1)]
    for id_, g, T0_, st, bs in PLAN:
        t0, t1 = S[id_].start + .1, S[id_].end - (.6 if id_ not in ('end', 'credit') else 1.6); n = int((t1 - t0) / Q / 16) * 16; q = (t1 - t0) / max(n, 1)
        for i in range(n):
            bar = i // 16; t = t0 + i * q; (i % 8 not in (3, 7) or id_ in ('double', 'pendulum')) and pair(t, T0_ + i * st, bar, g * (.75 if id_ == 'machine' and i % 2 else 1), i)
            if i % 16 == 0: lo = BASS[bar % 4][0]; [b.put(piano(lo + d, 4.5, .5), t + .02 * j, g * .46, 0, .3) for j, d in enumerate((0, 12, 19) if bs else (0, 12))]
            if bs and i % 16 == 10: b.put(piano(BASS[bar % 4][0] + 7, 2.6, .4), t, g * .34, 0, .3)
        if id_ in ('title', 'credit', 'end'): [b.put(piano(m, 5, .5), t1 + .03 * j, g * .46, -.3 + .1 * j, .6) for j, m in enumerate((38, 50, 57, 62, 66, 69, 74))]
    # the coffee: the pianos follow the pen, so they part where the lines do
    s = S['coffee']; c = s.c; end = c(2, 1) + 1.6; i = 0; t = .15
    while t < s.dur - .8: T = float(keys(t, (.1, 0), (c(1), 7.6), (c(2), 9.8), (end, 19.5))) if t < end else 19.5 + (t - end) * .5; pair(s.start + t, T, i // 16, .95, i); i % 16 == 0 and [b.put(piano(BASS[i // 16 % 4][0] + d, 4, .5), s.start + t, .40, 0, .3) for d in (0, 12)]; i += 1; t += Q
    h = S['hook']; [b.put(piano(m, 5, .5), h.start + q, .42, p, .6) for m, q, p in ((50, .5, 0), (57, .9, 0), (66, h.c(0, 1), -.3), (69, h.c(0, 1) + .5, .3), (74, h.c(1), 0), (62, h.c(1) + 1.2, -.5), (62, h.c(1) + 1.2, .5), (45, h.c(2), 0), (57, h.c(2) + .6, -.5), (58, h.c(2) + .6, .5), (64, h.c(2) + 1.4, -.5), (68, h.c(2) + 1.4, .5))]; return b.dry, b.wet
def sounds(_):
    b = Bus(8); R = b.R; N = lambda d: R.normal(0, 1, int(d * SR)); at = lambda k, *c: S[k].start + S[k].c(*c)
    def key_(t, g=.3): x = tt(.07); b.put(flt(N(.07)[:len(x)], (900, 5200), 'band') * np.exp(-x * 95) + np.sin(2 * np.pi * 300 * x) * np.exp(-x * 90) * .8, t, g, 0, .2)
    def clink(t, g=.3, p=.4): x = tt(.35); b.put(sum(np.sin(2 * np.pi * f * x) * a * np.exp(-x * k) for f, a, k in ((1850, .5, 26), (2900, .35, 34), (4400, .2, 50))) + flt(N(.35)[:len(x)], 420, 'low') * np.exp(-x * 45) * 1.6, t, g, p, .3)
    def click(t, g=.2): x = tt(.04); b.put(flt(N(.04)[:len(x)], (1500, 7000), 'band') * np.exp(-x * 160), t, g, 0, .2)
    # the motors sing as fast as the pen has to run
    names = ('title', 'clock', 'coffee', 'double', 'pendulum', 'butterfly', 'rabbits', 'forecast', 'credit'); import scenes as Z; keep = Z.plotter
    for id_ in names:
        s = S[id_]; P = []; Z.plotter = lambda st, x, y, down=True, color='', show=1.: P.append((x if down else np.nan, y))
        old = Z.Sheet; Z.Sheet = Quiet; T = np.arange(0, s.dur, 1 / 20)
        for t in T:
            n = len(P); Z.SCENES[id_](s, float(t)); 
            if len(P) == n: P.append((np.nan, 0))
        Z.Sheet = old; P = np.array(P[:len(T)]); v = np.nan_to_num(np.hypot(*np.diff(P, axis=0).T) * 20); v = np.minimum(v, 9000); x = tt(s.dur); vv = np.interp(x, T[1:], v); f = 130 + 900 * (vv / 6000) ** .6; w = 2 * np.pi * np.cumsum(f) / SR; a = np.clip(vv / 1800, 0, 1) ** .7; b.put((np.sin(w) + .5 * np.sin(2 * w) + .3 * np.sin(3 * w + 1)) * a * .030 + flt(N(s.dur)[:len(x)], (2500, 8000), 'band') * a * .020, s.start, 1., .1, .15)
    Z.plotter = keep; h = S['hook']; [key_(h.start + h.c(0) + 1.75 + .16 * i) for i in range(4)]; [click(h.start + h.c(1) + 1.3 + .42 * i, .25) for i in range(3)]; clink(h.start + h.c(2) + .9); m = S['machine']; [key_(m.start + m.c(2, 1) + .4 + .14 * i) for i in range(4)]; [(click(m.start + q, .14), click(m.start + q + .1, .10)) for q in np.arange(.1, min(m.c(1) - .3, 11), 1 / 2.4)]
    clink(at('coffee', 2) + .3); [click(at('coffee', 2, 1) + .1 * i, .12) for i in range(3)]; clink(S['pendulum'].start + 1., .18, -.5); clink(at('butterfly', 4) + 1.4, .3, .5); clink(at('forecast', 3) + .7, .2, -.5); clink(at('end', 2) + .6, .45, .2); d = S['double']; [key_(d.start + d.c(0) + (d.e(1) + .8 - d.c(0)) * i / 14, .16 + .02 * i) for i in range(14)]; [key_(S['end'].start + q, .10) for q in np.cumsum(R.uniform(.05, .11, 130)) if q < S['end'].c(1) - .3]; room = tt(DUR); b.put(flt(N(DUR)[:len(room)], (60, 260), 'band', 1), 0, .010, 0, 0); return b.dry, b.wet
class Quiet:
    """A sheet that draws nothing, for listening to the pen only."""
    a = None
    def __init__(s): s.a = np.zeros((1728, 3072, 4), 'u1') if Quiet.a is None else Quiet.a; Quiet.a = s.a
    def line(s, *a, **k): return s
    def text(s, *a, **k): return s
    def ring(s, *a, **k): return s
def job(k): return (music if k else sounds)(0)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: (fd, fw), (md, mw) = ex.map(job, (0, 1))
    R = np.random.default_rng(1); t = np.arange(int(1.8 * SR)) / SR; ir = np.stack([flt(R.normal(0, 1, len(t)) * np.exp(-t * 3.8) * np.minimum(t / .010, 1), (180, 5200), 'band') for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    with ThreadPoolExecutor(4) as ex: V_ = list(ex.map(lambda q: fftconvolve(*q)[:L], [(w, i) for W_ in (mw, fw) for w, i in zip(W_, ir)]))
    music_, fx = md + np.stack(V_[:2]) * .8, fd + np.stack(V_[2:]) * .6; v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 85, 'high'); say_ = np.abs(v) > .01; v = v / np.sqrt((v[say_] ** 2).mean()) * .115; rms = lambda x: np.sqrt((x ** 2).mean())
    e = np.sqrt(np.maximum(sosfilt(butter(1, 2.2, fs=SR, output='sos'), v ** 2), 0)); duck = 1 / (1 + (e / .05) * 1.5); music_ *= .058 / rms(music_); fx *= .012 / rms(fx); fx = .30 * np.tanh(fx / .30); x = music_ * duck + fx * (.5 + .5 * duck) + v * .98; k = np.arange(L) / SR; x = x * np.minimum(k / .2, 1) * np.clip((DUR - k) / 1.2, 0, 1); x = x[:, :round(DUR * FPS) * SR // FPS]; sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT')
    s = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(s[s.rindex('Summary:'):].split('I:')[1].split()[0]); g = 10 ** ((-16 - I) / 20); y = x * g; y = np.where(np.abs(y) > .55, np.sign(y) * (.55 + .17 * np.tanh((np.abs(y) - .55) / .17)), y); sf.write(HERE / 'build/mix.wav', y.T, SR, 'PCM_24')
    db = lambda x: round(20 * np.log10(rms(x) + 1e-9), 1); print('loudness before', I, '| voice', db(v[say_] * g), '| music under the voice', db((music_ * duck)[:, say_] * g), '| effects', db(fx * g), '| peak', round(np.abs(y).max(), 3))

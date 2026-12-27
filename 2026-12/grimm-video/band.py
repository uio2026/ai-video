"""Tools for the sound: a sound-font player, filters, a room, small synthesized noises, and the final mix."""
import hashlib, math, subprocess as sp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
from cues import HERE, FPS, timeline
SR = 48000; DUR = timeline()['duration']; L = int(round(DUR * FPS)) * SR // FPS; NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def midi(n): return n if isinstance(n, (int, np.integer)) else NOTE[n[:-1]] + 12 * int(n[-1]) + 12
def hz(n): return 440 * 2 ** ((midi(n) - 69) / 12)
def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(int(d * SR)) / SR
def flt(x, f, k='low', o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return flt(x, (lo, min(hi, 23000)), 'band', o)
def env(t, d, a=.01, r=.1): return np.minimum(t / a, 1) * np.clip((d - t) / r, 0, 1)
class Bus:
    """A stereo track as long as the film, with a second one that goes to the room."""
    def __init__(s, seed=1): s.dry, s.wet, s.R = np.zeros((2, L), 'f4'), np.zeros((2, L), 'f4'), np.random.default_rng(seed)
    def put(s, x, t, g=1., pan=0., send=.2):
        i = int(t * SR); x = np.asarray(x, 'f8')
        if i < 0: x = x[..., -i:]; i = 0
        if i >= L: return
        x = x[..., :L - i]
        if x.ndim == 1: a = (np.clip(pan, -1, 1) + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)]) * 1.3
        s.dry[:, i:i + x.shape[1]] += (x * g).astype('f4'); s.wet[:, i:i + x.shape[1]] += (x * g * send).astype('f4')
    def noise(s, d): return s.R.normal(0, 1, int(d * SR))
def play(job):
    """Notes (time, key, velocity, length) on one instrument of the sound font; program 128 is the drum kit."""
    import tinysoundfont as tsf
    prog, notes = job; y = tsf.Synth(samplerate=SR); f = y.sfload(str(HERE / 'build/sf/MuseScore_General.sf3')); y.program_select(9 if prog == 128 else 0, f, 128 if prog == 128 else 0, 0 if prog == 128 else prog); ch = 9 if prog == 128 else 0
    o = np.zeros((2, L), 'f4'); n = 0; ev = sorted([(t, 1, midi(k), int(np.clip(v, 1, 127))) for t, k, v, d in notes] + [(t + max(d, .04), 0, midi(k), 0) for t, k, v, d in notes] + [(DUR + 1, 0, 0, 0)])
    for t, on, k, v in ev:
        m = min(max(int(t * SR), 0), L)
        while m > n: q = min(m - n, 48000); o[:, n:n + q] += np.frombuffer(y.generate(q), 'f4').reshape(-1, 2).T; n += q
        y.noteon(ch, k, v) if on else y.noteoff(ch, k)
    return o
def played(job):
    """An instrument whose notes have not changed is read from build/notes instead of being played again."""
    f = HERE / 'build/notes' / (hashlib.sha1(repr((L, job[0], sorted((round(t, 4), midi(k), int(v), round(d, 4)) for t, k, v, d in job[1]))).encode()).hexdigest()[:16] + '.npy')
    if f.exists(): return np.load(f)
    f.parent.mkdir(parents=True, exist_ok=True); x = play(job); np.save(f, x); return x
def band(parts, workers=4):
    """{name: (program, notes)} -> {name: stereo}; the instruments are played side by side."""
    K = [k for k in parts if parts[k][1]]
    with ProcessPoolExecutor(workers) as ex: return dict(zip(K, ex.map(played, [parts[k] for k in K])))
def room(x, secs=2.2, lo=200, hi=6000, seed=1, pre=.012):
    R = np.random.default_rng(seed); t = tt(secs); ir = np.stack([bp(R.normal(0, 1, len(t)) * np.exp(-t * 6.2 / secs) * (t > pre), lo, hi) for _ in '12']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
    with ThreadPoolExecutor(2) as ex: return np.stack(list(ex.map(lambda i: fftconvolve(x[i], ir[i])[:x.shape[1]], (0, 1))))
def rms(x): return float(np.sqrt((np.asarray(x, 'f8') ** 2).mean()) + 1e-12)
def voice(level=.115):
    v, _ = sf.read(HERE / 'build/voice.wav'); v = np.pad(v, (0, max(L - len(v), 0)))[:L]; v = flt(v, 80, 'high'); return v / rms(v[np.abs(v) > .01]) * level
def duck(v, depth=1.5): e = np.sqrt(np.maximum(flt(v ** 2, 2.2, 'low', 1), 0)); return 1 / (1 + e / .05 * depth)
def limit(x, top=.70):
    """Turns the loudest moments down, a few milliseconds ahead of time."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    p = maximum_filter1d(np.abs(x).max(0), 481); return x * uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-9)), 481)
def master(x, out='mix', lufs=-16., fade=(.05, 1.0)):
    """Fades the ends, sets the loudness, keeps the peaks down, writes build/mix.wav."""
    k = np.arange(L) / SR; x = x[:, :L] * np.minimum(k / fade[0], 1) * np.clip((DUR - k) / fade[1], 0, 1)
    for _ in range(3):
        sf.write(HERE / 'build/premix.wav', x.T, SR, 'FLOAT'); e = sp.run(['ffmpeg', '-hide_banner', '-i', str(HERE / 'build/premix.wav'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True).stderr.decode(); I = float(e[e.rindex('Summary:'):].split('I:')[1].split()[0]); x = limit(x * db(lufs - I))
        if abs(lufs - I) < .15: break
    sf.write(HERE / f'build/{out}.wav', x.T, SR, 'PCM_24'); print(f'mix: {DUR:.1f} s, last correction {lufs - I:+.1f} dB, peak {np.abs(x).max():.2f}'); return x
# ---------- small noises ----------
def add(*xs):
    """Sounds of different lengths, started together."""
    o = np.zeros(max(len(x) for x in xs))
    for x in xs: o[:len(x)] += x
    return o
def tick(R, f=2400, d=.03, g=1.): t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 180) + bp(R.normal(0, 1, len(t)), f * .6, f * 2.4) * np.exp(-t * 260) * .8) * g
def thump(f=70, d=.35, g=1.): t = tt(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * np.exp(-t * 40))) / SR) * np.exp(-t * 9) * np.minimum(t / .002, 1) * g
def whoosh(R, d=.8, lo=250, hi=2600, peak=.5, g=1.): n = int(d * SR); u = np.arange(n) / n; e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5); x = R.normal(0, 1, n); return (bp(x, lo, lo * 3) * (1 - e) + bp(x, lo * 2, hi) * e) * e * g * 1.5
def bell(f, d=2.4, g=1.): t = tt(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 2.2), (2.0, .35, 3.4), (2.76, .4, 5), (5.4, .2, 10))) * np.minimum(t / .001, 1) * g
def paper(R, d=.4, g=1., lo=1500, hi=8000): n = int(d * SR); m = np.interp(np.arange(n), np.linspace(0, n, max(int(d * 40), 4)), R.random(max(int(d * 40), 4)) ** 2); return bp(R.normal(0, 1, n), lo, hi) * m * np.sin(np.pi * np.arange(n) / n) ** .5 * g

"""Tools for the sound: filters, a sound-font player, a room, a head with two ears, and what old machines do to a signal."""
import hashlib, math, subprocess as sp
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt, sosfiltfilt
HERE = Path(__file__).resolve().parent; SR = 48000
NOTE = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())} | dict(Db=1, Eb=3, Gb=6, Ab=8, Bb=10)

def midi(n): return int(n) if isinstance(n, (int, np.integer)) else NOTE[n[:-1]] + 12 * int(n[-1]) + 12
def hz(n): return 440 * 2 ** ((midi(n) - 69) / 12)
def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(int(round(d * SR))) / SR
def rms(x): return float(np.sqrt((np.asarray(x, 'f8') ** 2).mean()) + 1e-12)
def level(x, dbfs): return x * db(dbfs) / rms(x)
def flt(x, f, k='low', o=2): return sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return flt(x, (lo, min(hi, 23000)), 'band', o)
def fade(x, a=.01, b=.02):
    x = np.array(x, 'f8'); n = x.shape[-1]; k = np.arange(n) / SR
    return x * np.clip(k / max(a, 1e-4), 0, 1) * np.clip((n / SR - k) / max(b, 1e-4), 0, 1)
def add(*xs):
    """Sounds of different lengths, started together."""
    o = np.zeros(max(len(x) for x in xs))
    for x in xs: o[:len(x)] += x
    return o
def load(path, mono=True):
    """Any sound file at 48 kHz, through ffmpeg."""
    r = sp.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ar', str(SR), '-ac', '1' if mono else '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, 'f4').astype('f8')
    return x if mono else x.reshape(-1, 2).T

# ---------------------------------------------------------------- instruments
_y = []
def play(job):
    """Notes (time, key, velocity, length) on one instrument of the sound font for d seconds; program 128 is the drum kit.
    The sound font takes a while to load, so each process keeps it, and layers that were played before are read from build/notes."""
    import tinysoundfont as tsf
    prog, notes, d = job; n_ = int(round(d * SR)); key = hashlib.sha1(repr((prog, n_, sorted((round(t, 4), midi(k), int(v), round(l, 4)) for t, k, v, l in notes))).encode()).hexdigest()[:16]; f = HERE / f'build/notes/{key}.npy'
    if f.exists(): return np.load(f)
    if not _y: y = tsf.Synth(samplerate=SR); _y.extend([y, y.sfload(str(HERE / 'build/sf/MuseScore_General.sf3'))])
    y, s = _y; drum = prog == 128; ch = 9 if drum else 0; [y.sounds_off(c) for c in (0, 9)]; y.generate(4800); y.program_select(ch, s, 128 if drum else 0, 0 if drum else prog)
    o = np.zeros((2, n_), 'f4'); n = 0; ev = sorted([(t, 1, midi(k), int(np.clip(v, 1, 127))) for t, k, v, l in notes if t < d] + [(t + max(l, .04), 0, midi(k), 0) for t, k, v, l in notes if t < d] + [(d + 1, 0, 0, 0)])
    for t, on, k, v in ev:
        m = min(max(int(t * SR), 0), n_)
        while m > n: q = min(m - n, 48000); o[:, n:n + q] += np.frombuffer(y.generate(q), 'f4').reshape(-1, 2).T; n += q
        y.noteon(ch, k, v) if on else y.noteoff(ch, k)
    f.parent.mkdir(parents=True, exist_ok=True); np.save(f, o); return o
def pan(x, p):
    """A mono sound placed between the loudspeakers, -1 left to 1 right."""
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)]) * 1.3
def room(x, secs=1.8, lo=200, hi=6000, seed=1, pre=.012):
    """The echoes of a hall: noise that dies away, different in each ear."""
    R = np.random.default_rng(seed); t = tt(secs); x = np.atleast_2d(x); out = []
    for c in range(len(x)):
        h = bp(R.normal(0, 1, len(t)) * np.exp(-t * 6.2 / secs) * (t > pre), lo, hi); out.append(fftconvolve(x[c], h / np.sqrt((h ** 2).sum()))[:x.shape[1]])
    return np.stack(out)
def fm(f, d, ratio=1., index=2., decay=3., idecay=4.):
    """John Chowning's recipe: one sine wobbles another."""
    t = tt(d); return np.sin(2 * np.pi * f * t + index * np.exp(-t * idecay) * np.sin(2 * np.pi * f * ratio * t)) * np.exp(-t * decay) * np.minimum(t / .002, 1)
def saw(f, d, cut=2500.):
    t = tt(d); return flt(2 * ((f * t) % 1) - 1, cut)

# ---------------------------------------------------------------- old machines
def warp(x, depth, rate, seed=0, flutter=0.):
    """Speed that isn't steady: wow (slow) and flutter (fast), depth as a fraction."""
    R = np.random.default_rng(seed); n = len(x); t = np.arange(n) / SR; v = depth * np.sin(2 * np.pi * rate * t + R.uniform(0, 6)) + .4 * depth * np.sin(2 * np.pi * rate * 2.3 * t + R.uniform(0, 6)) + flutter * np.sin(2 * np.pi * 9.7 * t)
    return np.interp(np.arange(n) + np.cumsum(v), np.arange(n), x)
def crackle(d, rate=14, g=1., seed=0, turn=0.):
    """Dust in the groove; turn = seconds for one turn of the record, for a click that comes back."""
    R = np.random.default_rng(seed); n = int(round(d * SR)); o = np.zeros(n + 400)
    for i in R.integers(0, n, int(rate * d)): m = R.integers(12, 90); o[i:i + m] += R.normal(0, 1, m) * np.exp(-np.arange(m) / (m / 4)) * R.exponential(.35)
    for i in (np.arange(.3, d, turn) if turn else []): j = int(i * SR); o[j:j + 90] += R.normal(0, 1, 90) * np.exp(-np.arange(90) / 18) * .9
    return bp(o[:n], 500, 9000) * g + bp(R.normal(0, 1, n), 300, 6000) * .018 * g
def tinfoil(x, seed=3):
    """1877: a few hundred to two thousand hertz, turned by hand, on foil."""
    y = warp(x, .012, .9, seed); y = np.tanh(bp(y, 420, 1900, 3) / rms(y) * .9) * .16; R = np.random.default_rng(seed); t = np.arange(len(y)) / SR; turn = .5 + .5 * np.sin(2 * np.pi * .9 * t)
    return y * (.75 + .25 * turn) + bp(R.normal(0, 1, len(y)), 500, 3200) * (.022 + .028 * turn ** 2) + crackle(len(y) / SR, 60, .10, seed)
def acoustic(x, seed=4):
    """Before 1925: a horn with its resonances, a needle, shellac."""
    y = bp(x, 260, 2300, 3); y = y + 1.1 * bp(y, 620, 820) + .9 * bp(y, 1250, 1600); y = np.tanh(warp(y, .0022, 1.3, seed) / rms(y) * .55) * .2; return y + crackle(len(y) / SR, 45, .14, seed, 60 / 78)
def electric(x, seed=5):
    """1925: the microphone and the valve bring an octave of bass and more than one of treble."""
    y = bp(x, 70, 6200, 2); y = np.tanh(warp(y, .0010, 1.3, seed) / rms(y) * .35) * .3; return y + crackle(len(y) / SR, 22, .07, seed, 60 / 78)
def tape(x, times=1, seed=6):
    """One tape copied to the next, again and again: each copy adds its hiss, its wobble and its narrower band."""
    y = x / rms(x) * .1
    for i in range(times):
        R = np.random.default_rng(seed + i); y = warp(y, .00055, .7 + .3 * R.random(), seed + i, .0006); y = np.tanh(y * 2.2) / 2.2; y = flt(flt(y, 11500, 'low', 1), 45, 'high', 1); y += flt(R.normal(0, 1, len(y)), 900, 'high', 1) * .0030; y = y / rms(y) * .1
    return y
def telephone(x): return bp(x, 300, 3400, 4)

# ---------------------------------------------------------------- numbers
def sampled(x, rate):
    """x taken rate times a second with nothing done about what is too fast, and joined again by the one smooth line that fits."""
    n = SR // rate; assert SR % rate == 0; y = np.zeros(len(x)); y[::n] = x[::n]; return sosfiltfilt(butter(12, rate / 2 * .97, fs=SR, output='sos'), y) * n
def steps(x, bits):
    """Rounded to 2**bits levels between -1 and 1."""
    if bits == 1: return np.where(x >= 0, .5, -.5)
    q = 2. ** (1 - bits); return np.clip(np.floor(x / q) + .5, -2 ** (bits - 1), 2 ** (bits - 1) - .5) * q

# ---------------------------------------------------------------- two ears
def ears(x, az, dist, block=480):
    """A sound that moves round a head: az in radians (0 in front, pi/2 at the right ear) and dist in metres, one value for each sample.
    The far ear hears it later and in the shadow of the head, and behind the head it is duller."""
    x = np.asarray(x, 'f8'); n = len(x); t = np.arange(n); a = .0875; c = 343.; out = []
    low = flt(x, 1100, 'low', 1); high = x - low; dull = flt(high, 3800, 'low', 1); near = 1 / np.maximum(dist, .28)
    for side in (-1, 1):
        s = np.sin(az) * side; th = np.arccos(np.clip(s, -1, 1)); late = a / c * np.where(th < np.pi / 2, 1 - np.cos(th), 1 + th - np.pi / 2) + dist / c; i = t - late * SR
        shade = .16 + .84 * (.5 + .5 * s) ** .8; back = np.clip(-np.cos(az), 0, 1); lift = 1 + .35 * np.clip(.34 - dist, 0, .1) / .1 * np.maximum(s, 0)
        g = near * lift; f = lambda y: np.interp(i, t, y, left=0, right=0); out.append(g * (f(low) * (.80 + .20 * s) + shade * (f(high) * (1 - .55 * back) + f(dull) * .55 * back)))
    return np.stack(out)

"""The soundtrack. One question set to music, a rising five-note motif that stops short of home, is played in the voice
of each age of science fiction: a lyre under the Moon, a harpsichord and recorder, a music box in a storm, a waltz on the
piano, a silent-film pianist, a theremin over vibraphone and bass, analogue synthesizers, eighties polysynths and drum
machines, and at last a piano with strings, where the motif comes home. The sounds of the stories run beneath: wind,
fireworks, a clock, thunder, a cannon, the sea, a projector, a typewriter, Sputnik's beeps, Apollo's radio tones and a
television tuned to a dead channel. Everything but the piano is synthesized; the piano is Salamander Grand Piano V3.
Writes out/mix.wav at -16 LUFS."""

import json
import math
import os
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit
from scipy import signal
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
import cues
from script import CHAPTERS, LINES
from timeline import CUES, STARTS, TOTAL, when
from voice import load, spoken

SR = 48000
N = round(TOTAL * SR)
rng = np.random.default_rng(1818)
PIANO = Path("../euphoria-video/assets/piano")


def filt(x, f, kind="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def freq(key):
    return 440 * 2 ** ((key - 69) / 12)


def put(bus, at, x, gain, pan=0.0):
    i = round(at * SR)
    if i < 0:
        x, i = x[-i:], 0
    if i >= N or not len(x):
        return
    x = x[: N - i]
    if x.ndim == 1:
        x = x[:, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])
    bus[i : i + len(x)] += (x * gain).astype("f4")


def envelope(n, attack, release):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip((n / SR - t) / max(release, 1e-4), 0, 1)
    return (np.sin(a * math.pi / 2) ** 2) * (np.sin(r * math.pi / 2) ** 2)


def secs(n):
    return np.arange(n) / SR


# ---------------------------------------------------------------- the music: keys, chords and the motif

# D minor: i, VI, III, VII. Each chord: a bass note and the notes above it.
MINOR = [(38, (50, 57, 62, 65, 69)), (34, (46, 53, 58, 62, 65)), (41, (53, 57, 60, 65, 69)), (36, (48, 55, 60, 64, 67))]
# F major: I, V, vi, IV
MAJOR = [(41, (53, 57, 60, 65, 69)), (36, (48, 55, 60, 64, 67)), (38, (50, 57, 62, 65, 69)), (34, (46, 53, 58, 62, 65))]
# the question: D, A, G-A, C, held; in beats from its start
MOTIF = [(0.0, 62, 1.0), (1.0, 69, 1.0), (2.0, 67, 0.5), (2.5, 69, 0.5), (3.0, 72, 3.0)]
ANSWER = [(0.0, 62, 1.0), (1.0, 69, 1.0), (2.0, 67, 0.5), (2.5, 69, 0.5), (3.0, 74, 4.0)]


def motif(play, at, beat, shift=0, notes=MOTIF, gain=1.0, pan=0.0):
    for b, k, d in notes:
        play(at + b * beat, k + shift, d * beat, gain, pan)


# ---------------------------------------------------------------- instruments


@njit(cache=False)
def _string(n, period, decay, bright, seed):
    """Karplus-Strong: a burst of noise circulating in a delay line with a damping filter."""
    np.random.seed(seed)
    p = max(2, int(period))
    frac = period - int(period)
    line = np.random.uniform(-1.0, 1.0, p + 2)
    for i in range(1, p + 2):  # soften the burst for a duller pluck
        line[i] = bright * line[i] + (1.0 - bright) * line[i - 1]
    out = np.zeros(n)
    buf = np.zeros(n + p + 2)
    buf[: p + 2] = line
    for i in range(n):
        j = i + p
        a = buf[i] * (1.0 - frac) + buf[i + 1] * frac
        b = buf[i + 1] * (1.0 - frac) + buf[i + 2] * frac
        v = decay * 0.5 * (a + b)
        if j + 2 < len(buf):
            buf[j + 2] = v
        out[i] = buf[i]
    return out


@njit(cache=False)
def _saw(freqs):
    """A band-limited sawtooth (polyBLEP) following a frequency curve."""
    n = len(freqs)
    out = np.empty(n)
    ph = 0.0
    for i in range(n):
        dt = freqs[i] / 48000.0
        ph += dt
        if ph >= 1.0:
            ph -= 1.0
        v = 2.0 * ph - 1.0
        if ph < dt:
            t = ph / dt
            v -= t + t - t * t - 1.0
        elif ph > 1.0 - dt:
            t = (ph - 1.0) / dt
            v -= t * t + t + t + 1.0
        out[i] = v
    return out


@njit(cache=False)
def _ladder(x, cutoff, res):
    """A four-pole transistor-ladder low-pass with resonance, its cutoff moving sample by sample."""
    n = len(x)
    y = np.empty(n)
    s1 = s2 = s3 = s4 = 0.0
    for i in range(n):
        g = 1.0 - math.exp(-2.0 * math.pi * cutoff[i] / 48000.0)
        u = math.tanh(x[i] - res * 4.0 * s4)
        s1 += g * (u - s1)
        s2 += g * (s1 - s2)
        s3 += g * (s2 - s3)
        s4 += g * (s3 - s4)
        y[i] = s4
    return y


@lru_cache(None)
def pluck(key, ring=2.0, bright=0.8, decay=0.996, seed=0):
    n = int(ring * SR)
    x = _string(n, SR / freq(key), decay, bright, 7 + key + seed)
    return (x * envelope(n, 0.001, 0.3)).astype("f4")


@lru_cache(None)
def lyre(key):
    """Gut strings over a wooden box: a soft pluck with a little body resonance."""
    x = pluck(key, 4.0, 0.45, 0.9985)
    body = filt(x, [180, 900], "bandpass", 2) * 0.6
    return (filt(x, 3200) + body).astype("f4") * 0.8


@lru_cache(None)
def harpsichord(key):
    """A quilled string: bright, quick, with the rattle of the jack in its first instant."""
    x = pluck(key, 2.6, 0.97, 0.9975).copy()
    up = pluck(key + 12, 1.6, 0.99, 0.996, 1)
    x[: len(up)] += 0.45 * up
    t = secs(len(x))
    x += 0.15 * rng.normal(size=len(x)) * np.exp(-t * 400)
    return (filt(x, 120, "highpass") * 0.6).astype("f4")


@lru_cache(None)
def recorder(key, length):
    n = int(length * SR)
    t = secs(n)
    f = freq(key)
    vib = 1 + 0.004 * np.sin(2 * math.pi * 5.2 * t) * np.clip((t - 0.25) / 0.4, 0, 1)
    ph = 2 * math.pi * np.cumsum(np.full(n, f) * vib) / SR
    x = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    x += 0.05 * filt(rng.normal(size=n), [f * 1.5, f * 4], "bandpass")
    return (x * envelope(n, 0.06, 0.12) * 0.5).astype("f4")


@lru_cache(None)
def musicbox(key):
    """A steel tine plucked by a pin: a clear tone and two bright partials that die fast."""
    n = int(3.0 * SR)
    t = secs(n)
    f = freq(key)
    x = np.sin(2 * math.pi * f * t) * np.exp(-t * 1.4) + 0.3 * np.sin(2 * math.pi * f * 3.9 * t) * np.exp(-t * 6)
    x += 0.12 * np.sin(2 * math.pi * f * 9.8 * t) * np.exp(-t * 18)
    return (x * np.clip(t / 0.002, 0, 1) * 0.6).astype("f4")


@lru_cache(None)
def glass(key, ring=4.5):
    n = int(ring * SR)
    t = secs(n)
    f = freq(key)
    x = np.sin(2 * math.pi * f * t) * np.exp(-t / ring * 2.2)
    x += 0.35 * np.sin(2 * math.pi * f * 2.76 * t) * np.exp(-t * 2.2)
    x += 0.15 * np.sin(2 * math.pi * f * 5.40 * t) * np.exp(-t * 5.0)
    return (x * np.clip(t / 0.004, 0, 1)).astype("f4")


@lru_cache(None)
def pad(key, length, bright=1500):
    """Strings and voices: three detuned voices with gently falling harmonics."""
    n = int(length * SR)
    t = secs(n)
    out = np.zeros(n)
    for cents in (-7, 0, 7):
        f = freq(key) * 2 ** (cents / 1200)
        ph = rng.uniform(0, 6.28)
        for h in range(1, 8):
            if f * h > 6000:
                break
            out += np.sin(2 * math.pi * f * h * t + ph * h) / h ** 1.6
    out *= 1 + 0.15 * np.sin(2 * math.pi * rng.uniform(0.07, 0.13) * t + rng.uniform(0, 6))
    out = filt(out, bright if key > 55 else bright * 0.6)
    return (out * envelope(n, 2.0, 2.5) / 6).astype("f4")


@lru_cache(None)
def drone(key, length):
    n = int(length * SR)
    t = secs(n)
    f = freq(key)
    x = np.sin(2 * math.pi * f * t) + 0.3 * np.sin(2 * math.pi * 2 * f * t + 1) + 0.12 * np.sin(2 * math.pi * 3.01 * f * t)
    x *= 0.8 + 0.2 * np.sin(2 * math.pi * 0.05 * t)
    return (x * envelope(n, 3.0, 3.0)).astype("f4")


@lru_cache(None)
def _sample(name):
    rate, a = wavfile.read(PIANO / f"{name}.wav")
    return a.astype("f4") / 32768.0, rate


NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


@lru_cache(None)
def piano(key, vel=9, length=3.0):
    """A note of the sampled Yamaha C5, repitched from the nearest of the notes sampled a minor third apart."""
    near = min((k for k in range(21, 109) if k % 3 == 0), key=lambda k: abs(k - key))
    a, rate = _sample(f"{NAMES[near % 12]}{near // 12 - 1}v{int(np.clip(vel, 1, 16))}")
    ratio = 2 ** ((key - near) / 12) * rate / SR
    n = min(int((length + 0.6) * SR), int(len(a) / ratio * 0.98))
    pos = np.arange(n) * ratio
    out = np.stack([np.interp(pos, np.arange(len(a)), a[:, c]) for c in range(2)], 1)
    out *= envelope(n, 0.0005, 0.45)[:, None]
    return out.astype("f4")


@lru_cache(None)
def vibes(key, ring=3.5):
    """A vibraphone bar with its motor turning: two partials and a slow tremolo."""
    n = int(ring * SR)
    t = secs(n)
    f = freq(key)
    x = np.sin(2 * math.pi * f * t) * np.exp(-t * 1.1) + 0.2 * np.sin(2 * math.pi * f * 4.0 * t) * np.exp(-t * 6)
    x *= 1 - 0.35 * (0.5 + 0.5 * np.sin(2 * math.pi * 5.5 * t))
    return (x * np.clip(t / 0.003, 0, 1) * 0.5).astype("f4")


@lru_cache(None)
def bass(key, ring=1.4):
    """An upright bass, plucked."""
    x = pluck(key, ring, 0.35, 0.9965, 3)
    return (filt(x, 900) * 1.4).astype("f4")


def theremin(bus, at, line, beat, gain, pan=0.0):
    """The singing aerial: one continuous tone gliding between notes, with a slow, wide vibrato."""
    end = max(b + d for b, _, d in line) * beat + 0.6
    n = int(end * SR)
    t = secs(n)
    target = np.full(n, freq(line[0][1]))
    level = np.zeros(n)
    for b, k, d in line:
        i0, i1 = int(b * beat * SR), int(min(n, (b + d) * beat * SR))
        target[i0:] = freq(k)
        level[i0:i1] = 1.0
    glide = signal.lfilter([1 - math.exp(-1 / (0.07 * SR))], [1, -math.exp(-1 / (0.07 * SR))], np.log(target), zi=[np.log(target[0]) * math.exp(-1 / (0.07 * SR))])[0]
    f = np.exp(glide) * (1 + 0.012 * np.sin(2 * math.pi * 5.8 * t) * np.clip(t / 0.8, 0, 1))
    ph = 2 * math.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.04 * np.sin(3 * ph)
    lev = signal.lfilter([0.0008], [1, -0.9992], level)
    put(bus, at, x * lev * 0.55, gain, pan)


@lru_cache(None)
def synth(key, length, start=300.0, peak=3200.0, res=0.45, attack=0.01, sweep=0.15, detune=6, voices=2, release=0.2):
    """An analogue voice: detuned sawtooths through a resonant ladder filter whose cutoff sweeps open and closes."""
    n = int((length + release) * SR)
    t = secs(n)
    x = np.zeros(n)
    for v in range(voices):
        cents = (v - (voices - 1) / 2) * detune
        x += _saw(np.full(n, freq(key) * 2 ** (cents / 1200)))
    rise = 1 - np.exp(-t / max(sweep, 1e-3))
    fall = np.exp(-np.maximum(t - length, 0) / 0.15)
    cut = start + (peak - start) * rise * fall
    y = _ladder(x / voices * 0.8, cut, res)
    return (y * envelope(n, attack, release) * 0.7).astype("f4")


@lru_cache(None)
def kick(heavy=1.0):
    n = int(0.45 * SR)
    t = secs(n)
    f = 45 + 80 * np.exp(-t * 28)
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * heavy
    x += 0.15 * filt(rng.normal(size=n), 3000, "highpass") * np.exp(-t * 300)
    return x.astype("f4")


@lru_cache(None)
def snare(gated=True):
    n = int(0.5 * SR)
    t = secs(n)
    x = filt(rng.normal(size=n), [1200, 7000], "bandpass") * np.exp(-t * 16) + 0.4 * np.sin(2 * math.pi * 185 * t) * np.exp(-t * 25)
    if gated:  # the eighties' gated room: a dense burst of reverb cut off sharply
        tail = filt(rng.normal(size=n), [500, 6000], "bandpass") * 0.35
        x = x + tail * np.where(t < 0.22, 1.0, np.exp(-(t - 0.22) * 120))
    return x.astype("f4")


@lru_cache(None)
def brush():
    n = int(0.35 * SR)
    t = secs(n)
    return (filt(rng.normal(size=n), [2000, 9000], "bandpass") * np.exp(-t * 9) * np.clip(t / 0.03, 0, 1) * 0.4).astype("f4")


@lru_cache(None)
def hat():
    n = int(0.08 * SR)
    t = secs(n)
    return (filt(rng.normal(size=n), 7000, "highpass") * np.exp(-t * 60) * 0.5).astype("f4")


# ---------------------------------------------------------------- sounds of the stories


def noise_bed(bus, a, b, lo, hi, gain, wobble=0.1, seed=0, pan=0.0):
    n = int((b - a) * SR)
    if n <= 0:
        return
    g = np.random.default_rng(seed)
    t = secs(n)
    x = filt(g.normal(size=n), [lo, hi], "bandpass", 2)
    x *= 1 + wobble * np.sin(2 * math.pi * 0.11 * t + g.uniform(0, 6)) * np.sin(2 * math.pi * 0.037 * t)
    put(bus, a, x * envelope(n, 2.0, 2.0), gain, pan)


def surf(bus, a, b, gain):
    """Waves breaking slowly on a shore at night."""
    n = int((b - a) * SR)
    t = secs(n)
    x = filt(rng.normal(size=(n, 2)), [80, 2500], "bandpass", 2)
    swell = 0.35 + 0.65 * np.clip(np.sin(2 * math.pi * t / 7.5) ** 3, 0, 1)
    put(bus, a, x * (swell * envelope(n, 3.0, 3.0))[:, None], gain)


def whoosh(bus, at, length, gain, lo=200, hi=3000, pan=0.0):
    n = int(length * SR)
    t = secs(n)
    x = rng.normal(size=n)
    out = np.zeros(n)
    k = 8
    for i in range(k):  # a band sweeping upward
        a, b = int(i * n / k), int((i + 1) * n / k)
        f = lo * (hi / lo) ** (i / (k - 1))
        out[a:b] = filt(x, [f * 0.7, f * 1.4], "bandpass")[a:b]
    out *= np.sin(np.pi * t / length) ** 2
    put(bus, at, out, gain, pan)


def crackle(bus, at, length, gain, density=60, pan=0.0):
    n = int(length * SR)
    x = np.zeros(n)
    for _ in range(int(density * length)):
        i = rng.integers(0, n - 400)
        x[i : i + 400] += rng.normal(size=400) * np.exp(-np.arange(400) / 40) * rng.uniform(0.3, 1)
    put(bus, at, filt(x, 1500, "highpass") * envelope(n, 0.05, length * 0.6), gain, pan)


def boom(bus, at, gain, f=40.0, fall=2.2):
    n = int(6 * SR)
    t = secs(n)
    x = np.sin(2 * math.pi * (f * t + 8 * (1 - np.exp(-t * 3)) / 3)) * np.exp(-t / fall)
    x += 0.5 * filt(rng.normal(size=n), 260) * np.exp(-t * 2.2)
    put(bus, at, x * np.clip(t / 0.004, 0, 1), gain)


def thunder(bus, at, gain):
    n = int(7 * SR)
    t = secs(n)
    crack = filt(rng.normal(size=n), [300, 6000], "bandpass") * np.exp(-t * 9)
    roll = filt(rng.normal(size=n), 220) * np.exp(-t / 2.2) * (0.6 + 0.4 * np.sin(2 * math.pi * 1.3 * t) ** 2) * np.clip(t / 0.15, 0, 1)
    put(bus, at, crack * 0.5 + roll * 2.2, gain, rng.uniform(-0.4, 0.4))


def tick(bus, at, gain, key=96, pan=0.0):
    n = int(0.06 * SR)
    t = secs(n)
    x = np.sin(2 * math.pi * freq(key) * t) * np.exp(-t * 120) + filt(rng.normal(size=n), 3000, "highpass") * np.exp(-t * 300) * 0.5
    put(bus, at, x, gain, pan)


def ticking(bus, a, b, gain, start=2.0, stop=24.0):
    """A clock that runs faster and faster: the years going by."""
    t = a
    while t < b:
        k = (t - a) / (b - a)
        tick(bus, t, gain * (0.6 + 0.4 * k), 96 if int((t - a) * 50) % 2 else 91)
        t += 1 / (start * (stop / start) ** k)


def splash(bus, at, gain):
    n = int(3 * SR)
    t = secs(n)
    x = filt(rng.normal(size=n), 1800) * np.exp(-t * 3.0) * np.clip(t / 0.01, 0, 1)
    for _ in range(14):  # bubbles
        s = rng.uniform(0.15, 1.8)
        f = rng.uniform(500, 1400)
        m = int(0.08 * SR)
        tt = secs(m)
        b = np.sin(2 * math.pi * np.cumsum(f * (1 + 2.5 * tt)) / SR) * np.exp(-tt * 40)
        i = int(s * SR)
        x[i : i + m] += b[: n - i] * 0.2
    put(bus, at, x, gain)


def projector(bus, a, b, gain):
    """A film projector: the shutter's flutter at 24 a second over the hum of its motor."""
    n = int((b - a) * SR)
    t = secs(n)
    flutter = (np.sin(2 * math.pi * 24 * t) > 0.6).astype("f4")
    clack = filt(flutter * rng.normal(size=n), [900, 5000], "bandpass") * 0.5
    hum = 0.05 * np.sin(2 * math.pi * 100 * t) + 0.02 * np.sin(2 * math.pi * 200 * t)
    put(bus, a, (clack + hum) * envelope(n, 1.5, 2.0), gain, 0.35)


def typewriter(bus, a, b, gain):
    t = a
    while t < b - 0.3:
        n = int(0.05 * SR)
        tt = secs(n)
        x = filt(rng.normal(size=n), [1500, 8000], "bandpass") * np.exp(-tt * 140) + 0.4 * np.sin(2 * math.pi * 180 * tt) * np.exp(-tt * 90)
        put(bus, t, x, gain * rng.uniform(0.6, 1.0), rng.uniform(-0.2, 0.2))
        t += rng.uniform(0.07, 0.16) + (0.25 if rng.random() < 0.12 else 0)
    put(bus, b - 0.25, glass(100, 1.2), gain * 0.25, 0.3)  # the bell at the end of the line


def beeps(bus, a, b, gain):
    """Sputnik: a radio tone keyed on and off, heard through hiss."""
    t = a
    while t < b:
        n = int(0.3 * SR)
        tt = secs(n)
        x = np.sin(2 * math.pi * 1040 * tt * (1 + 0.002 * np.sin(2 * math.pi * 3 * tt))) * envelope(n, 0.01, 0.02)
        put(bus, t, x, gain, -0.2)
        t += 0.62
    noise_bed(bus, a - 0.5, b + 0.5, 1500, 6000, gain * 0.7, 0.3, 11)


def quindar(bus, at, gain):
    """The tones that keyed Apollo's radio: 2525 hertz to open a transmission."""
    n = int(0.25 * SR)
    put(bus, at, np.sin(2 * math.pi * 2525 * secs(n)) * envelope(n, 0.005, 0.005), gain, 0.2)


def tv_static(bus, a, b, gain):
    n = int((b - a) * SR)
    t = secs(n)
    x = rng.normal(size=n) * 0.8 + 0.05 * np.sin(2 * math.pi * 15734 * t)
    put(bus, a, filt(x, 9000) * envelope(n, 0.05, 0.4), gain)


def modem(bus, at, gain):
    """A dial-up handshake, sketched: an answer tone, a rising warble, then a rush of data."""
    parts = [(0.0, 0.55, lambda t: np.sin(2 * math.pi * 2100 * t)),
             (0.6, 0.5, lambda t: np.sin(2 * math.pi * (980 + 700 * (t / 0.5)) * t)),
             (1.15, 0.45, lambda t: np.sign(np.sin(2 * math.pi * 1200 * t)) * 0.3 + np.sin(2 * math.pi * 2400 * t) * 0.4),
             (1.65, 0.9, lambda t: filt(rng.normal(size=len(t)), [800, 3200], "bandpass") * 1.4)]
    for s, d, f in parts:
        n = int(d * SR)
        put(bus, at + s, f(secs(n)) * envelope(n, 0.01, 0.03), gain, -0.1)


def rumble(bus, at, length, gain):
    n = int(length * SR)
    t = secs(n)
    x = filt(rng.normal(size=(n, 2)), 160, order=3) * 2.5 + filt(rng.normal(size=(n, 2)), [300, 2000], "bandpass") * 0.4
    put(bus, at, x * envelope(n, 0.8, length * 0.5)[:, None], gain)


# ---------------------------------------------------------------- each age in its own voice


def bars(a, b, beat, per):
    """Start times of the bars between two times."""
    t = a
    while t < b - 0.5:
        yield t
        t += beat * per


def section_open(mus, lead, fx, a, b):
    beat = 60 / 64
    put(mus, a + 0.5, drone(38, round(b - a + 3, 1)), 0.25)
    for i, t in enumerate(bars(a + 0.5, b + 2, beat, 8)):
        root, chord = MINOR[i % 4]
        for j, k in enumerate(chord[:4]):
            put(mus, t, pad(k, round(beat * 8 + 3, 1), 1200), 0.30, j / 3 - 0.5)
    play = lambda at, k, d, g, p: put(lead, at, lyre(k), g * 0.5, p)
    motif(play, a + 1.2, beat, -12, gain=1.0, pan=-0.2)
    for s in np.arange(a + 6, b, 3.1):
        put(lead, s, glass(int(rng.choice([74, 76, 77, 81, 84]))), 0.05, rng.uniform(-0.8, 0.8))
    surf(fx, a, b + 1, 0.06)
    whoosh(fx, cues.WHIRL - 0.5, 3.5, 0.35, 200, 2000)


def section_title(mus, lead, fx, a, b):
    beat = 60 / 64
    for j, k in enumerate((38, 50, 57, 62, 65, 69)):
        put(mus, a, pad(k, round(b - a + 4, 1), 2000), 0.36, j / 5 - 0.5)
    play = lambda at, k, d, g, p: put(lead, at, glass(k, 5.0), g * 0.4, p)
    motif(play, a + 0.4, beat, 12, gain=1.0)
    motif(lambda at, k, d, g, p: put(lead, at, lyre(k), g * 0.35, p), a + 0.4, beat, 0, gain=1.0, pan=0.3)
    whoosh(fx, a - 2.2, 3.0, 0.4, 150, 4000)


def section_worlds(mus, lead, fx, a, b):
    """Baroque: a harpsichord broken into eighths, a viol-like pad, a recorder with the motif."""
    beat = 60 / 76
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MINOR[i % 4]
        figure = [chord[0], chord[2], chord[3], chord[2], chord[4], chord[2], chord[3], chord[2]]
        for j, k in enumerate(figure):
            put(mus, t + j * beat / 2, harpsichord(k), 0.24 * (1.0 if j % 4 == 0 else 0.75), -0.3 + 0.08 * (j % 4))
        put(mus, t, harpsichord(root + 12), 0.28, 0.25)
        put(mus, t, pad(root + 12, round(beat * 4 + 2, 1), 900), 0.22, 0.4)
    play = lambda at, k, d, g, p: put(lead, at, recorder(k + 12, round(d + 0.05, 2)), g * 0.5, p)
    motif(play, a + 0.4, beat, 0)
    motif(play, when("w_future>", 0.3), beat, 0, ANSWER[:4], 0.7)
    whoosh(fx, cues.FIREWORKS - 0.3, 1.6, 0.35, 300, 6000, 0.2)
    crackle(fx, cues.FIREWORKS + 1.0, 2.5, 0.25, 80, 0.3)
    ticking(fx, *cues.SLEEP, 0.18)


def section_prometheus(mus, lead, fx, a, b):
    """Gothic: a low string drone, a slow heartbeat, rain, and a music box playing the motif in the dark."""
    beat = 60 / 54
    put(mus, a, drone(38, round(b - a + 3, 1)), 0.12)
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MINOR[(0, 0, 1, 3)[i % 4]]
        for j, k in enumerate(chord[:3]):
            put(mus, t, pad(k, round(beat * 4 + 2.5, 1), 900), 0.32, j / 2 - 0.5)
        for s in (0, 1):
            put(mus, t + s * beat * 0.4, kick(0.8), 0.18 * (1 if s == 0 else 0.6))
    play = lambda at, k, d, g, p: put(lead, at, musicbox(k + 12), g * 0.5, p)
    motif(play, a + 0.5, beat * 0.9, 0)
    motif(play, when("s_first>", 0.2), beat * 0.9, 0, MOTIF, 0.6, 0.3)
    noise_bed(fx, a - 1, b + 1, 2500, 9000, 0.05, 0.25, 4)
    for t in cues.LIGHTNING:
        thunder(fx, t + 0.15, 0.6)
    crackle(fx, cues.SPARK - 0.1, 1.2, 0.55, 220)


def section_voyages(mus, lead, fx, a, b):
    """A waltz on the piano: the age of steam and wonders, darkening when Wells arrives."""
    beat = 60 / 138
    dark = when("v_wells", -1.0)
    for i, t in enumerate(bars(a, b + 1, beat, 3)):
        root, chord = (MAJOR if t < dark else MINOR)[(i // 2) % 4]
        put(mus, t, piano(root + 12, 8, beat * 1.2), 0.5)
        for s in (1, 2):
            for k in chord[1:4]:
                put(mus, t + s * beat, piano(k, 6, beat * 0.8), 0.22)
        put(mus, t, bass(root, 1.0), 0.25, -0.2)
    play = lambda at, k, d, g, p: put(lead, at, piano(k + 12, 11, d), g * 0.6, p)
    motif(play, a + 0.4, beat * 1.5, -2)
    motif(play, when("v_paths>", 0.2), beat * 1.5, 0, MOTIF, 0.7)
    boom(fx, cues.CANNON, 0.9, 36, 2.6)
    splash(fx, cues.SPLASH, 0.45)
    ticking(fx, *cues.DIAL, 0.16, 6.0, 60.0)


def section_machines(mus, lead, fx, a, b):
    """The silent-film pianist: a quick two-step in the left hand, the motif in the right, the projector running."""
    beat = 60 / 112
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MINOR[(i // 2) % 4]
        for s in range(4):
            if s % 2 == 0:
                put(mus, t + s * beat, piano(root + (12 if s == 0 else 19), 9, beat), 0.4)
            else:
                for k in chord[1:4]:
                    put(mus, t + s * beat, piano(k, 7, beat * 0.6), 0.2)
    play = lambda at, k, d, g, p: put(lead, at, piano(k + 12, 12, d), g * 0.6, p)
    motif(play, a + 0.3, beat * 1.2, 0)
    motif(play, when("m_rockets>", 0.2), beat * 1.2, 2, MOTIF, 0.7)
    projector(fx, *cues.PROJECTOR, 0.06)
    whoosh(fx, cues.GODDARD - 0.2, 2.5, 0.35, 150, 2500)
    rumble(fx, cues.GODDARD, 2.5, 0.25)


def section_golden(mus, lead, fx, a, b):
    """Fifties science fiction: a theremin over vibraphone, an upright bass walking, brushes on a snare."""
    beat = 60 / 92
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MINOR[i % 4]
        for k in chord[1:5]:
            put(mus, t, vibes(k, 3.0), 0.12)
            put(mus, t + 2.5 * beat, vibes(k, 2.0), 0.06)
        walk = [root, root + 7, root + 12, root + 10]
        for s, k in enumerate(walk):
            put(mus, t + s * beat, bass(k + 12), 0.28, -0.15)
            put(fx, t + s * beat + (beat * 0.66 if s % 2 else 0), brush(), 0.08, 0.3)
    theremin(lead, a + 0.4, MOTIF, beat * 1.1, 0.55, 0.1)
    theremin(lead, when("g_atom>", 0.4), [(0, 62, 2.0), (2, 61, 2.0)], beat, 0.35)
    theremin(lead, when("g_fears>", 0.2), MOTIF[:4], beat, 0.4)
    typewriter(fx, *cues.TYPING, 0.25)
    beeps(fx, *cues.SPUTNIK, 0.16)


def section_inner(mus, lead, fx, a, b):
    """Analogue synthesizers: a sequenced bass through a sweeping filter, a string machine, a sine lead."""
    beat = 60 / 108
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MINOR[i % 4]
        for j, k in enumerate(chord[1:4]):
            put(mus, t, synth(k, round(beat * 4, 2), 800, 1800, 0.1, 0.6, 1.2, 14, 3, 1.0), 0.10, j - 1)
        seq = [root + 12, root + 24, root + 19, root + 24]
        open_ = 0.5 + 0.5 * math.sin(i * 0.7)
        for s in range(16):
            k = seq[s % 4]
            put(mus, t + s * beat / 4, synth(k, round(beat / 4 * 0.8, 3), 180, round(600 + 2400 * open_, -2), 0.55, 0.002, 0.04, 5, 2, 0.05),
                0.12 * (1.0 if s % 4 == 0 else 0.7), 0.2 * math.sin(s))
    play = lambda at, k, d, g, p: put(lead, at, synth(k + 12, round(d, 2), 1200, 2400, 0.25, 0.02, 0.1, 3, 1, 0.4), g * 0.35, p)
    motif(play, a + 0.4, beat * 1.3, 0)
    motif(play, when("i_moon>", 0.3), beat * 1.3, 0, ANSWER[:4] + [(3.0, 72, 3.0)], 0.8)
    for t in cues.QUINDAR:
        quindar(fx, t, 0.08)
    rumble(fx, cues.LAUNCH, 7.0, 0.35)


def section_cyber(mus, lead, fx, a, b):
    """The eighties: brassy polysynth chords, a synth bass in eighths, a drum machine in a gated room."""
    beat = 60 / 96
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MINOR[i % 4]
        for j, k in enumerate(chord[:4]):
            put(mus, t, synth(k, round(beat * 4, 2), 400, 2600, 0.15, 0.25, 0.8, 9, 3, 0.8), 0.09, (j - 1.5) * 0.4)
        for s in range(8):
            put(mus, t + s * beat / 2, synth(root + 12 + (12 if s % 4 == 3 else 0), round(beat * 0.4, 3), 150, 1400, 0.4, 0.002, 0.03, 4, 2, 0.04), 0.16)
        if t > a + 4:
            for s in range(4):
                put(fx, t + s * beat, kick(1.0) if s % 2 == 0 else snare(), 0.16 if s % 2 == 0 else 0.10)
                put(fx, t + s * beat + beat / 2, hat(), 0.03, 0.4)
    play = lambda at, k, d, g, p: put(lead, at, synth(k + 12, round(d, 2), 2000, 5000, 0.2, 0.005, 0.05, 12, 2, 0.6), g * 0.28, p)
    motif(play, a + 0.4, beat * 1.2, 0)
    tv_static(fx, *cues.STATIC, 0.10)
    modem(fx, cues.MODEM, 0.10)


def section_many(mus, lead, fx, a, b):
    """Now: a piano and strings, hopeful, with a soft pulse beneath."""
    beat = 60 / 84
    for i, t in enumerate(bars(a, b + 1, beat, 4)):
        root, chord = MAJOR[i % 4]
        for j, k in enumerate(chord[:4]):
            put(mus, t, pad(k, round(beat * 4 + 2.5, 1), 1800), 0.26, j / 3 - 0.5)
        for s, k in enumerate([chord[0], chord[2], chord[3], chord[4], chord[3], chord[2], chord[3], chord[4]]):
            put(mus, t + s * beat / 2, piano(k + 12, 6, beat), 0.16, 0.25 * math.sin(s))
        put(mus, t, piano(root + 12, 8, beat * 4), 0.3)
    play = lambda at, k, d, g, p: put(lead, at, piano(k + 12, 11, d), g * 0.55, p)
    motif(play, a + 0.4, beat * 1.2, -2)


def section_close(mus, lead, fx, a, b):
    """The motif once more, passed from age to age, and then it comes home."""
    beat = 60 / 72
    voices = [lambda k, d: lyre(k), lambda k, d: harpsichord(k), lambda k, d: musicbox(k + 12), lambda k, d: piano(k, 10, d),
              lambda k, d: vibes(k + 12), lambda k, d: synth(k + 12, round(d, 2), 1200, 2400, 0.25, 0.02, 0.1, 3, 1, 0.4)]
    home = when("x_moon|4", 0.0)
    for j, k in enumerate((38, 50, 57, 62, 65, 69)):
        put(mus, a, pad(k, round(home - a + 2, 1), 1500), 0.30, j / 5 - 0.5)
    t = when("x_moon", 0.0)
    for i, (b_, k, d) in enumerate(MOTIF):
        put(lead, t + i * beat * 1.6, voices[i % len(voices)](k, d * beat), 0.16, (i - 2) * 0.3)
    for j, k in enumerate((38, 50, 57, 62, 66, 69, 74)):  # D major at last
        put(mus, home, pad(k, round(b - home + 2, 1), 2200), 0.34, j / 6 - 0.5)
    motif(lambda at, k, d, g, p: put(lead, at, piano(k + 12, 10, d * 1.5), g * 0.6, p), home + 0.3, beat, -12, ANSWER)
    for s in (0.0, 0.5, 1.0):
        put(lead, home + 4 * beat + s, glass(86 - int(s * 10), 7.0), 0.08, s - 0.5)


# Each age's music and motif are first brought to the same level, then trimmed by these few decibels.
MUSIC_TRIM = {"open": -3, "title": 0, "worlds": 0, "prometheus": -2, "voyages": 0, "machines": -1, "golden": 0, "inner": 0, "cyber": -1, "many": 0, "close": 0}
LEAD_TRIM = {"open": 0, "title": -2, "worlds": 0, "prometheus": 0, "voyages": 0, "machines": 0, "golden": -1, "inner": 0, "cyber": -2, "many": 0, "close": 0}


def active_rms(x):
    """The level of a part while it is sounding, ignoring its silences."""
    m = np.abs(x).mean(1)
    env = signal.fftconvolve(m, np.ones(4800) / 4800, mode="same")
    on = env > env.max() * 0.05
    return float(np.sqrt(np.mean(x[on] ** 2))) if on.any() else 1.0


SECTIONS = {"open": section_open, "title": section_title, "worlds": section_worlds, "prometheus": section_prometheus,
            "voyages": section_voyages, "machines": section_machines, "golden": section_golden, "inner": section_inner,
            "cyber": section_cyber, "many": section_many, "close": section_close}


def room(x, wet, length=5.0, fall=1.2):
    t = secs(int(SR * length))
    y = x.copy()
    for ch in range(2):
        tail = filt(np.random.default_rng(ch + 5).normal(size=len(t)), [150, 7000], "bandpass") * np.exp(-t * fall) * np.minimum(1, t / 0.03)
        tail /= np.linalg.norm(tail)
        y[:, ch] += wet * signal.fftconvolve(x[:, ch], tail)[:N].astype("f4")
    return y


def main():
    keys = [key for _, key, *_ in CHAPTERS]
    edges = [STARTS[k] for k in keys] + [TOTAL]
    # each age's music fades into the next across the chapter cards
    music, lead, fx, voice = [np.zeros((N, 2), "f4") for _ in range(4)]
    for key, a, b in zip(keys, edges, edges[1:]):
        mus, ld = np.zeros((N, 2), "f4"), np.zeros((N, 2), "f4")
        SECTIONS[key](mus, ld, fx, a, b)
        i0, i1 = round(a * SR), min(N, round((b + 1.8) * SR))
        gate = np.zeros(i1 - i0, "f4") + 1.0
        ramp = int(1.8 * SR)
        gate[-ramp:] *= np.linspace(1, 0, ramp)
        if i0 > 0:
            gate[: int(0.6 * SR)] *= np.linspace(0, 1, int(0.6 * SR))
        part = mus[i0:i1] * gate[:, None]
        music[i0:i1] += part / active_rms(part) * 10 ** (MUSIC_TRIM[key] / 20)
        j0, j1 = max(0, i0 - SR), min(N, i1 + 6 * SR)
        if np.abs(ld[j0:j1]).max() > 0:
            lead[j0:j1] += ld[j0:j1] / active_rms(ld[j0:j1]) * 10 ** (LEAD_TRIM[key] / 20)
        print("composed", key, flush=True)
    music = filt(room(music, 0.45), 35, "highpass")
    lead = room(lead, 0.7, 6.0, 0.9)
    fx = room(fx, 0.25, 3.0, 2.0)
    for t, x in zip(CUES, LINES):
        a = filt(load(spoken(x))[0], 75, "highpass")
        a = a / np.sqrt(np.mean(a[abs(a) > 0.01] ** 2)) * 0.125
        put(voice, t, np.tanh(a * 1.5) / 1.5, 1.414)
    wavfile.write("build/voice_raw.wav", SR, voice.astype("f4"))
    level = signal.fftconvolve(abs(voice[:, 0]), np.ones(SR // 20) / (SR // 20), mode="same")
    talk = (signal.fftconvolve((level > 0.006).astype("f4"), np.ones(int(SR * 0.5)), mode="same") > 0.5).astype("f4")
    ramp = np.hanning(int(SR * 1.0))
    talk = np.clip(signal.fftconvolve(talk, ramp / ramp.sum(), mode="same"), 0, 1)[:, None]
    music *= 0.055 / np.sqrt(np.mean(music ** 2))
    music = 0.5 * np.tanh(music / 0.5) * (1 - 0.55 * talk)
    lead *= 0.030 / np.sqrt(np.mean(lead ** 2)) * (1 - 0.6 * talk)
    fx *= 0.016 / np.sqrt(np.mean(fx ** 2) + 1e-12) * (1 - 0.25 * talk)
    if os.environ.get("STEMS"):  # for checking the balance of each part
        for name, x in (("music", music), ("lead", lead), ("fx", fx)):
            wavfile.write(f"build/stem_{name}.wav", SR, x.astype("f4"))
    total = music + lead + fx + voice
    total *= (np.clip((TOTAL - np.arange(N) / SR) / 3.0, 0, 1) ** 0.8)[:, None]
    total *= np.clip(np.arange(N) / SR / 1.0, 0, 1)[:, None]
    Path("out").mkdir(exist_ok=True)
    wavfile.write("build/mix_raw.wav", SR, total.astype("f4"))
    aim = "alimiter=limit=0.70:attack=4:release=60:level=false,loudnorm=I=-16:TP=-1.5:LRA=11"
    log = sp.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", aim + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    aim += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    aim += f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/mix_raw.wav", "-af", aim, "-ar", str(SR), "-c:a", "pcm_s24le", "out/mix.wav"], check=True)
    rms = lambda x: round(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9), 1)
    print("before", m["input_i"], "LUFS; music", rms(music), "lead", rms(lead), "fx", rms(fx), "voice", rms(voice), "dB")


if __name__ == "__main__":
    main()

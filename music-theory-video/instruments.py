"""Instruments: a sampled grand piano (Salamander Grand Piano V3) and synthesized voices.

Every voice is driven by an exact frequency, so microtonal notes are as easy as equal-tempered ones.
All functions return float32 stereo arrays at SR.
"""
import json
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SAL = os.path.join(HERE, "build", "piano")
LAYERS = [6, 10, 14]            # Salamander velocity layers kept (of 16): soft, medium, loud
ROOTS = []                       # sampled MIDI notes: A0, C1, D#1, F#1, ... C8 (minor thirds)
_NAMES = {0: "C", 3: "D#", 6: "F#", 9: "A"}
for m in range(21, 109):
    if m % 12 in _NAMES:
        ROOTS.append(m)


def midi_to_hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def sample_name(m, layer):
    return f"{_NAMES[m % 12]}{m // 12 - 1}v{layer}.wav"


# ---------------------------------------------------------------- piano
class Piano:
    """Pitch-shifts the nearest sample (at most 1.5 semitones) and blends neighbouring velocity layers."""

    def __init__(self):
        self.cache = {}
        tf = os.path.join(SAL, "tuning.json")
        self.tune = json.load(open(tf)) if os.path.exists(tf) else {}

    def load(self, m, layer):
        key = (m, layer)
        if key not in self.cache:
            sr, x = wavfile.read(os.path.join(SAL, sample_name(m, layer)))
            x = x.astype(np.float32) / 32768.0
            if x.ndim == 1:
                x = np.stack([x, x], 1)
            x = x[: int(sr * 14)]
            # Salamander files start a few ms before the hammer: trim leading silence to 1 ms before the onset
            env = np.abs(x).max(1)
            on = int(np.argmax(env > 0.004))
            x = x[max(0, on - sr // 1000):]
            self.cache[key] = (sr, x)
        return self.cache[key]

    def note(self, m, dur, vel=0.7, release=0.9):
        """m: MIDI number (may be fractional). dur: seconds held (key down, no pedal). vel 0..1."""
        r = min(ROOTS, key=lambda q: (abs(q - m), q))
        # velocity -> layer blend
        pos = np.clip(vel, 0, 1) * (len(LAYERS) - 1)
        i0 = int(min(np.floor(pos), len(LAYERS) - 2))
        w1 = pos - i0
        total = dur + release
        n_out = int(total * SR)
        out = np.zeros((n_out, 2), np.float32)
        for li, w in ((i0, 1 - w1), (i0 + 1, w1)):
            if w <= 1e-4:
                continue
            sr, x = self.load(r, LAYERS[li])
            cents = self.tune.get(sample_name(r, LAYERS[li]), 0.0)   # correction that brings the sample to A440 equal temperament
            semis = (m - r) + cents / 100.0
            ratio = 2.0 ** (semis / 12.0) * sr / SR
            idx = np.arange(n_out) * ratio
            ok = idx < len(x) - 2
            i = idx[ok].astype(np.int64)
            f = (idx[ok] - i)[:, None].astype(np.float32)
            seg = x[i] * (1 - f) + x[i + 1] * f
            out[: len(seg)] += w * seg
        # dampers: after the key is released the string dies quickly
        t = np.arange(n_out) / SR
        env = np.ones(n_out, np.float32)
        rel = t > dur
        tau = 0.09 + 0.25 * np.clip((60 - m) / 40, 0, 1)    # bass strings ring a little longer
        env[rel] = np.exp(-(t[rel] - dur) / tau)
        env *= end_fade(n_out, 0.12)
        out *= env[:, None]
        gain = 0.35 + 0.65 * vel        # layers already differ in loudness; keep a gentle extra slope
        return out * gain


def end_fade(n, seconds):
    """A raised-cosine fade over the last `seconds` of a buffer, so no note is ever cut off with a click."""
    env = np.ones(n, np.float32)
    k = min(n, int(seconds * SR))
    if k > 1:
        env[-k:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))
    return env


# ---------------------------------------------------------------- synthesized voices
def _adsr(n, a=0.01, r=0.08, d=None):
    t = np.arange(n) / SR
    total = n / SR
    env = np.minimum(1.0, t / max(a, 1e-4))
    env *= np.clip((total - t) / max(r, 1e-4), 0, 1)
    return env.astype(np.float32)


def stereo(x, pan=0.0):
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1).astype(np.float32) * 1.4142


def sine(f, dur, vel=0.7, a=0.04, r=0.15):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return stereo(np.sin(2 * np.pi * f * t) * _adsr(n, a, r) * vel * 0.5)


def organ(f, dur, vel=0.7, a=0.05, r=0.2, parts=(1, .55, .35, .22, .14, .08)):
    """A steady tone with harmonics: used for tuning comparisons, where beats come from the upper partials."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, amp in enumerate(parts, 1):
        if f * k < SR / 2 - 1000:
            x += amp * np.sin(2 * np.pi * f * k * t + 0.3 * k)
    x /= sum(parts)
    return stereo(x * _adsr(n, a, r) * vel * 0.7)


def soft_partial(f, dur, vel=0.7, a=0.06, r=0.4):
    """A rounded tone for one rung of the harmonic series (mostly fundamental, a touch of 2nd and 3rd)."""
    return organ(f, dur, vel, a, r, parts=(1, 0.18, 0.06))


def pluck(f, dur, vel=0.7, bright=0.5, body=0.6, ring=None):
    """Additive plucked string (oud/guitar-like): partials 1/k shaped by the pluck point, upper ones decaying faster."""
    ring = ring if ring is not None else max(dur, 1.2)
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    p = 0.18 + 0.1 * (1 - bright)    # pluck position along the string
    for k in range(1, 28):
        fk = f * k
        if fk > SR / 2 - 2000:
            break
        amp = abs(np.sin(np.pi * k * p)) / k ** (1.1 - 0.4 * bright)
        decay = (0.9 + 2.2 * k ** 0.9) / ring * 1.6
        x += amp * np.exp(-decay * t) * np.sin(2 * np.pi * fk * t + k)
    att = np.minimum(1, t / 0.002)
    stop = np.where(t > dur, np.exp(-(t - dur) / 0.08), 1.0)
    x = x * att * stop
    # small body resonance
    sos = butter(2, [180, 3200], btype="band", fs=SR, output="sos")
    x = (1 - body * 0.5) * x + body * 0.5 * sosfilt(sos, x) * 2.0
    return stereo(x / 2.2 * vel)


def metallophone(f, dur, vel=0.7, pan=0.0):
    """Gamelan-style bronze bar: inharmonic bar modes, long ring, and a slightly detuned twin that beats (ombak)."""
    ring = max(dur, 2.5)
    n = int((ring + 2.0) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    modes = [(1.0, 1.0, 0.7), (2.76, 0.35, 2.0), (5.40, 0.16, 4.0), (8.93, 0.07, 7.0)]
    for twin, det in ((0.9, -2.25), (0.9, 2.25)):     # the pair beats about 4.5 times a second around the true pitch
        for ratio, amp, dec in modes:
            fk = f * ratio + det * ratio ** 0.5
            if fk < SR / 2 - 1000:
                x += twin * amp * np.exp(-dec * t / ring * 2.2) * np.sin(2 * np.pi * fk * t)
    x *= np.minimum(1, t / 0.003) * end_fade(n, 0.6)
    return stereo(x / 2.4 * vel, pan)


def gong(f, dur, vel=0.7):
    n = int((dur + 4.0) * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for ratio, amp, dec in [(1, 1, .35), (1.48, .5, .6), (2.0, .45, .5), (2.9, .25, .9), (4.1, .12, 1.4)]:
        x += amp * np.exp(-dec * t) * np.sin(2 * np.pi * f * ratio * t + 0.8 * np.sin(2 * np.pi * 0.6 * t))
    x *= np.minimum(1, t / 0.02) * end_fade(n, 1.5)
    return stereo(x / 2.3 * vel)


def flute(f, dur, vel=0.7, glide_from=None, glide=0.0, vib=0.0):
    """Breathy flute (bansuri-like): near-sine tone with breath noise, optional glide (meend) and vibrato."""
    n = int((dur + 0.25) * SR)
    t = np.arange(n) / SR
    freq = np.full(n, f, float)
    if glide_from is not None and glide > 0:
        g = np.clip(t / glide, 0, 1)
        g = 0.5 - 0.5 * np.cos(np.pi * g)
        freq = glide_from * (f / glide_from) ** g
    if vib:
        depth = vib * np.clip((t - 0.35) / 0.4, 0, 1)
        freq = freq * 2 ** (depth * np.sin(2 * np.pi * 5.2 * t) / 1200)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    x = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    rng = np.random.default_rng(int(f * 100) % 2 ** 31)
    noise = rng.standard_normal(n)
    sos = butter(2, [f * 0.8, f * 3.5], btype="band", fs=SR, output="sos")
    x = x + 0.12 * sosfilt(sos, noise)
    env = _adsr(n, 0.06, 0.25)
    return stereo(x * env * vel * 0.42)


def tanpura(f, dur, vel=0.6, pan=0.0):
    """Tanpura string: rich, buzzing (jawari) tone whose upper partials swell and drift after the pluck."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    rng = np.random.default_rng(int(f))
    for k in range(1, 22):
        fk = f * k
        if fk > 9000:
            break
        swell = np.clip(t / (0.15 + 0.06 * k), 0, 1) * np.exp(-t * (0.25 + 0.05 * k))
        wob = 1 + 0.35 * np.sin(2 * np.pi * (0.25 + 0.07 * k) * t + rng.uniform(0, 6))
        x += (0.9 / k ** 0.7) * swell * wob * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6))
    x *= np.minimum(1, t / 0.005) * _adsr(n, 0.005, 0.5)
    return stereo(x / 6.0 * vel, pan)


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n)


def kick(vel=0.8):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t / 0.035)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    x += 0.25 * _noise(n, 1) * np.exp(-t / 0.004)
    return stereo(x * vel * 0.9)


def snare(vel=0.7):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    sos = butter(2, [1500, 9000], btype="band", fs=SR, output="sos")
    x = sosfilt(sos, _noise(n, 2)) * np.exp(-t / 0.07) * 1.6
    x += 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
    return stereo(x * vel * 0.7, 0.05)


def hat(vel=0.5, open_=False):
    n = int((0.35 if open_ else 0.08) * SR)
    t = np.arange(n) / SR
    sos = butter(4, 7000, btype="high", fs=SR, output="sos")
    x = sosfilt(sos, _noise(n, 3)) * np.exp(-t / (0.12 if open_ else 0.018))
    return stereo(x * vel * 0.55, 0.25)


def click(vel=0.7, accent=False):
    """Woodblock click for the tempo examples."""
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 1900 if accent else 1400
    x = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.52 * t)) * np.exp(-t / 0.018)
    return stereo(x * vel * 0.6)


def frame_drum(vel=0.6):
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (95 + 40 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.12)
    x += 0.3 * _noise(n, 4) * np.exp(-t / 0.01)
    return stereo(x * vel * 0.6)


# ---------------------------------------------------------------- room
def make_ir(seconds=2.0, seed=7):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    ir = np.zeros((n, 2))
    for c in range(2):
        noise = rng.standard_normal(n)
        sos = butter(1, 5500, btype="low", fs=SR, output="sos")
        noise = sosfilt(sos, noise)
        ir[:, c] = noise * np.exp(-t / 0.42) * np.clip(t / 0.012, 0, 1)
    # a few early reflections
    for d, g in [(0.011, .5), (0.017, .35), (0.023, .3), (0.031, .2)]:
        ir[int(d * SR), 0] += g
        ir[int((d + 0.003) * SR), 1] += g
    ir /= np.sqrt((ir ** 2).sum(0).mean())
    return ir.astype(np.float32)


_IR = None


def reverb(x, wet=0.16):
    global _IR
    if _IR is None:
        _IR = make_ir()
    pad = np.zeros((len(_IR), 2), np.float32)
    xp = np.concatenate([x, pad])
    y = np.stack([fftconvolve(xp[:, c], _IR[:, c])[: len(xp)] for c in range(2)], 1)
    return ((1 - wet) * xp + wet * y * 0.5).astype(np.float32)

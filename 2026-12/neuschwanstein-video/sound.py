"""Ridge. Piano, sustained tones, tools and narration."""

import math
import os
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

from timing import DURATION, cues

os.chdir(Path(__file__).resolve().parent)
sr = 48000
length = DURATION * sr
rng = np.random.default_rng(814)
music, foley, voice = [np.zeros((length, 2), "f") for i in range(3)]


def filt(x, f, kind="lowpass"):
    return signal.sosfilt(signal.butter(2, f, kind, fs=sr, output="sos"), x, axis=0)


def noise(n, low, high):
    y = filt(rng.normal(size=n), [low, high], "bandpass")
    return y / np.std(y)


def put(dest, at, x, gain, pan=0):
    i = round(sr * at)
    n = min(length - i, len(x))
    x = x[:n, None] if x.ndim == 1 else x[:n]
    dest[i : i + n] += x * gain * np.sqrt([1 - pan, 1 + pan])


def piano(at, key, gain, dur):
    ref = round(key / 3) * 3
    name = ["C", "D#", "F#", "A"][ref % 12 // 3] + str(ref // 12 - 1)
    rate, s = wavfile.read("../euphoria-video/assets/piano/" + name + "v6.wav")
    s = s[: int(rate * 9)].astype("f") / 32768
    s = s[max(0, np.argmax(abs(s).max(1) > 0.001) - 160) :]
    t = np.arange(round(sr * (dur + 2.5))) / sr
    pos = t * rate * 2 ** ((key - ref) / 12)
    x = np.stack([np.interp(pos, np.arange(len(s)), y, right=0) for y in s.T], axis=1)
    x = filt(x, 3000)
    x = x / max(0.001, x[:15500].std())
    x *= np.exp(-np.maximum(0, t - dur) * 2.54)[:, None]
    put(music, at, x, gain)


# Four-bar phrases. The hoist and brickwork double the pulse.
patterns = [
    [38, 45, 53, 57, 64, 69, 74],
    [34, 41, 50, 57, 62, 65, 72],
    [41, 48, 53, 57, 60, 69, 72],
    [36, 43, 52, 55, 62, 67, 72],
    [31, 38, 50, 53, 58, 65, 70],
    [33, 40, 49, 55, 57, 64, 73],
    [29, 36, 48, 53, 57, 65, 72],
    [38, 45, 50, 57, 62, 66, 74],
]
order = [0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 0, 4, 1, 5, 0, 3, 1, 4, 0, 5, 2, 3, 1, 0, 4, 5, 0, 1, 2, 3, 7]
for i, k in enumerate(order):
    notes = patterns[k]
    a = 0.35 + 5.62 * i
    seq = (
        [0, 1, 2, 4, 3, 5, 4, 3]
        if 11 <= i <= 17
        else [0, 1, 3, 4, 6, 5]
        if i % 2 == 0
        else [0, 1, 2, 5, 4]
    )
    for h, j in enumerate(seq):
        piano(
            a + h * (0.70 if len(seq) == 8 else 0.81) + rng.uniform(-0.018, 0.018),
            notes[j],
            0.013 if j < 4 else 0.016,
            3.2 if h < 2 else 1.9,
        )
    for j in (0, 2, 3):
        t = np.arange(sr * 7) / sr
        phase = np.pi * 2 * t * 440 * 2 ** ((notes[j] - 69) / 12)
        tone = (np.sin(phase) + 0.36 * np.sin(phase * 2.002) + 0.2 * np.sin(phase * 3.001)) * np.sin(
            np.pi * t / 7
        ) ** 1.4
        put(music, a, tone, 0.009, (j - 1) * 0.35)
for ch in range(2):
    t = np.arange(sr * 2) / sr
    impulse = noise(len(t), 220, 4600) * np.exp(-t * 3.2)
    impulse[:1350] = 0
    impulse *= 0.268 / np.linalg.norm(impulse)
    music[:, ch] += signal.fftconvolve(music[:, ch], impulse)[:length]


def knock(at, pitch, level, pan):
    t = np.arange(sr // 2) / sr
    snap = noise(len(t), 500, 4400) * np.exp(-t * 67)
    ring = sum(
        np.sin(t * math.tau * pitch * k) * np.exp(-t * rate)
        for k, rate in [(1, 16), (2.41, 26), (3.7, 33)]
    )
    put(foley, at, level * (snap + ring * 0.44), 1, pan)


for a in np.arange(14, 21, 0.73):
    knock(a, 153 + rng.uniform(-22, 22), 0.028, -0.35)
for a in [37.3, 37.54, 37.9]:
    knock(a, 1260, 0.021, 0.35)
knock(40.86, 81, 0.072, 0.1)
for a in np.arange(46, 60, 1.25):
    knock(a, 213, 0.019, 0.4)
for a in np.arange(73, 80, 0.58):
    t = np.arange(sr // 2) / sr
    put(foley, a, noise(len(t), 240, 1560) * np.sin(np.pi * t * 2) ** 3, 0.009, 0.36)
    knock(a, 93, 0.024, 0.35)
for a in np.arange(83, 89, 0.39):
    knock(a, 274, 0.023, rng.uniform(-0.5, 0.5))
for a in [120, 121.6, 123.5]:
    knock(a, 662, 0.018, -0.2)
for i, a in enumerate(cues):
    x = filt(wavfile.read(f"build/{i}.wav")[1], 90, "highpass")
    put(voice, a, np.tanh(x * 0.154 / x.std()), 0.85)
env = signal.fftconvolve(abs(voice[:, 0]), np.ones(23000) / 23000, mode="same")
music *= np.interp(env, [0, 0.07, 0.12], [1.34, 0.80, 0.7])[:, None]
mix = music + foley + voice
mix[:sr] *= np.linspace(0, 1, sr)[:, None]
mix[-sr * 4 :] *= np.linspace(1, 0, sr * 4)[:, None]
mix = 0.89 * np.tanh(mix * 1.62)
print(20 * np.log10(abs(mix).max()), 10 * np.log10((mix**2).mean()))
wavfile.write("out/Ridge.wav", sr, (mix * 32767).astype("int16"))

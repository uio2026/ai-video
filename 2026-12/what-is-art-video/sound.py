"""Night sounds, a piano miniature, and the spoken essay."""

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
music, rain, voice = [np.zeros((length, 2), "f") for i in range(3)]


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


def chord(t, notes, g, d):
    for j, n in enumerate(notes):
        piano(t + 0.043 * j, n, g * (0.74 + 0.13 * j), d)


for t, notes in [
    (0.34, [38, 45, 53, 64]),
    (7.76, [34, 41, 53, 57]),
    (15.08, [41, 48, 57, 60]),
    (21, [36, 43, 52, 62]),
    (27.08, [38, 45, 53, 57]),
    (33.66, [34, 41, 50, 60]),
    (39.47, [36, 43, 52, 62]),
    (56.74, [38, 45, 53, 64]),
    (62.18, [34, 41, 50, 57]),
    (66.77, [31, 38, 46, 57]),
    (71.46, [36, 43, 52, 60]),
    (78.23, [41, 48, 57, 64]),
    (84.1, [34, 41, 53, 60]),
    (92.3, [36, 43, 52, 62]),
    (97.8, [38, 45, 53, 64]),
    (103.8, [41, 48, 57, 60]),
]:
    chord(t, notes, 0.014 if t < 100 else 0.022, 4.32)
for at, keys in [
    (1, [69, 76, 74]),
    (10.6, [65, 72, 69]),
    (15.35, [69, 76, 74, 72]),
    (25.9, [67, 64, 62]),
    (32.7, [65, 69, 72]),
    (38.24, [74, 72, 67]),
    (54.4, [69, 76]),
    (60.86, [74]),
    (67.12, [62, 65, 69]),
    (74.12, [67, 64, 60]),
    (80.7, [65, 72, 69]),
    (89.45, [69, 76, 74]),
    (94.18, [67, 64, 62]),
    (101.01, [69, 76, 74, 72]),
]:
    for j, k in enumerate(keys):
        piano(at + [0, 0.47, 1.24, 2.73][j], k, 0.023 if at < 100 else 0.031, 1.87)
for channel in range(2):
    ir = noise(3 * sr, 165, 4600) * np.exp(-np.arange(3 * sr) / sr * 1.88)
    ir[:1200] = 0
    music[:, channel] += signal.oaconvolve(music[:, channel], ir / np.linalg.norm(ir))[:length] * 0.41
    t = np.arange(length) / sr
    rain[:, channel] = (0.0042 * noise(length, 1010, 10900) + 0.003 * noise(length, 185, 1100)) * (
        0.91 + 0.18 * np.cos(0.6 * t + channel) + 0.28 * np.sin(t * 0.179)
    )
    for i in range(538):
        a = rng.uniform(0.24, 109.55)
        z = np.arange(6800) / sr
        f = rng.uniform(360, 2400)
        drip = np.sin(6.283 * f * (z + 0.78 * z * z)) * np.exp(-z * 75) * np.minimum(1, z * 900)
        put(rain, a, drip, rng.uniform(0.0015, 0.009), 2 * channel - 1)
    # Passing electric train. A low motor tone shifts pitch at the center of the bridge.
    t = np.arange(sr * 21) / sr
    env = np.interp(t, [0, 4, 7, 10, 13, 16, 21], [0, 0.14, 0.78, 1.0, 0.76, 0.23, 0]) ** 1.46
    pan = np.interp(t, [0, 6, 14, 21], [0.17, 0.32, 1.0, 0.92])
    env *= pan if channel else 1.13 - pan
    travel = t - np.log(np.cosh(t - 10)) * 0.057
    motor = sum(np.sin(2 * np.pi * travel * hz) for hz in (78, 117, 234, 466))
    rumble = (
        0.031 * noise(len(t), 38, 172)
        + 0.016 * noise(len(t), 250, 1850)
        + 0.006 * noise(len(t), 2500, 7300)
    )
    rain[37 * sr : 58 * sr, channel] += env * (0.011 * motor + rumble)
    for i in range(17):
        for delta in [0, 0.129]:
            a = 42.16 + 0.61 * i + delta
            z = np.arange(12500) / sr
            click = (
                (noise(len(z), 95, 1240) * 0.6 + np.sin(z * 794))
                * np.exp(-z * 24)
                * np.minimum(1, z * 560)
            )
            put(rain, a, click, 0.063 * env[round((a - 37) * sr)], 2 * channel - 1)
for at in (15.03, 103.63):
    for shift in [0, 0.058]:
        t = np.arange(4400) / sr
        put(rain, at + shift, noise(len(t), 860, 4300) * np.exp(-t * 119), 0.059, 0.26)
for i, t in enumerate(cues):
    if i in [6, 19]:
        continue
    _, x = wavfile.read("build/" + str({5: 25, 18: 24}.get(i, i)) + ".wav")
    x = filt(x, 92, "highpass")
    x *= 0.116 / x.std()
    put(voice, t, np.tanh(x * 1.36), 0.85)
envelope = signal.fftconvolve(abs(voice[:, 0]), np.ones(24000) / 24000, mode="same")
music *= np.interp(envelope, [0, 0.06, 0.12], [1.18, 0.78, 0.64])[:, None]
mix = voice + music + rain
mix[:sr] *= np.linspace(0, 1, sr)[:, None]
mix[-sr * 3 :] *= np.linspace(1, 0, sr * 3)[:, None]
mix = 0.89 * np.tanh(mix * 1.64)
print(20 * np.log10(abs(mix).max()), 10 * np.log10((mix**2).mean()))
wavfile.write("out/Window.wav", sr, (mix * 32767).astype("int16"))

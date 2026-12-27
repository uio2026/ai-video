"""Glasswing, in G minor. 96 bars in 4/4. Times everywhere in quarter notes."""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d

os.chdir(Path(__file__).resolve().parent)
Path("out").mkdir(exist_ok=True)
Path("build").mkdir(exist_ok=True)
rng = np.random.default_rng(270)
SR = 48000
B = 60 / 144
N = SR * 160
tau = np.pi * 2


def bus():
    return np.zeros((N, 2), "f")


keys, synth, bass, drums, fx, room = [bus() for _ in range(6)]
pumps = np.ones(N, "f")


def sec(d):
    return np.arange(round(d * SR)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def fil(x, b, mode="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, b, mode, fs=SR, output="sos"), x, axis=0)


def noise(t, a, b):
    y = fil(rng.normal(size=len(t)), [a, b], "bandpass")
    return y / y.std()


def env(t, a, d, r):
    return np.minimum(t / a, 1) * np.clip((d + r - t) / r, 0, 1) ** 2


def add(dest, b, y, g, pan=0, send=0.0):
    i = round(b * B * SR)
    n = min(len(y), N - i)
    if n <= 0:
        return
    x = y[:n]
    z = (x[:, None] if x.ndim == 1 else x) * g * np.sqrt([1 - pan, 1 + pan])
    dest[i : i + n] += z
    if send:
        room[i : i + n] += z * send


@lru_cache(144)
def sample(n, layer):
    base = round(n / 3) * 3
    name = ["C", "D#", "F#", "A"][(base % 12) // 3] + str(base // 12 - 1)
    path = Path("../euphoria-video/assets/piano") / f"{name}v{layer}.wav"
    sr, y = wavfile.read(path)
    y = y[: sr * 5].astype("f") / 32768
    y = y[max(0, (np.max(abs(y), axis=1) > 0.003).argmax() - 130) :]
    u = np.arange(0, len(y) - 1, sr / SR * 2 ** ((n - base) / 12))
    j = u.astype(int)
    x = y[j] + (y[j + 1] - y[j]) * (u - j)[:, None]
    return x / max(0.009, np.sqrt(np.mean(x[:8900] ** 2)))


def piano(b, n, g, d=1):
    y = sample(n, 10 if g > 0.075 else 8 if g > 0.041 else 6)
    t = sec(d * B + 1.04)
    e = np.exp(-np.maximum(0, t - d * B) * 5) * env(t, 0.001, d * B + 0.81, 0.23)
    add(keys, b, y[: len(t)] * e[: len(y), None], g, 0, 0.4)


def synthnote(b, n, d, g, kind="lead", pan=0):
    dur = d * B
    f = hz(n)
    if kind == "pluck":
        t = sec(dur + 0.39)
        x = tau * t * f
        value = (
            np.sin(x + 1.72 * np.sin(2 * x) * np.exp(-t * 13))
            + 0.34 * np.sin(2.004 * x)
            + 0.14 * np.sin(4.01 * x)
        )
        add(synth, b, value * env(t, 0.002, dur, 0.39) * np.exp(-t * 6.6), g, pan, 0.51)
        return
    pad = kind == "pad"
    string = kind == "string"
    r = 0.47 if pad or string else 0.16
    t = sec(dur + r)
    attack = 0.15 if pad else 0.061 if string else 0.009
    shape = env(t, min(attack, 0.44 * dur), dur, r)
    for s in [-1, 1]:
        val = np.zeros_like(t)
        for j in range(3):
            detune = (j - 1) * 0.0061 + s * 0.0019
            phase = (
                t * f * (1 + detune)
                + rng.random()
                + 0.026 * np.sin(36 * t + s) * np.minimum(t * 3, 1)
            )
            if not pad:
                phase += 0.074 * np.exp(-t * 55)
            val += 2 * (phase - np.floor(phase)) - 1
        cutoff = min(12800, (1250 if pad else 2580 if string else 4300) + f * 1.2)
        val = fil(val, cutoff, order=3)
        if not pad:
            val += 1.32 * np.sin(tau * f * t + 0.21 * np.sin(35 * t))
        if string:
            val = fil(val, 210, "highpass")
        add(synth, b, np.tanh(val * 0.84) * shape, g, 0.73 * s, (0.41 if pad else 0.32))


def low(b, n, d, g, rough=False):
    t = sec(d * B + 0.056)
    phase = t * hz(n) * tau
    x = 0.85 * np.sin(phase) + 0.19 * np.sin(phase * 2) + 0.16 * np.sin(phase * 3.007)
    if rough:
        mod = (0.54 + 0.46 * np.cos(t * tau * (2 if n % 2 else 1) / B)) ** 2
        metal = np.sin(
            phase * 2 + np.sin(phase * (3 if n % 2 else 4.5) + np.sin(phase) * 1.6) * (1 + mod * 9)
        )
        mid = fil(np.tanh(metal * 3.1), [180, 4200], "bandpass")
        x += 1.13 * mid * (0.4 + 0.6 * mod)
    else:
        x += 0.23 * np.tanh(np.sin(phase * 2 + 1.1 * np.sin(phase * 3)) * 3) * np.exp(-t * 6)
    add(bass, b, x * env(t, 0.005, d * B, 0.056), g)


def kick(b, g=1):
    t = sec(0.45)
    x = np.sin(tau * (47 * t + 2.74 * (1 - np.exp(-36 * t)) + 1.27 * (1 - np.exp(-194 * t))))
    x = x * np.exp(-t * 7.92) + noise(t, 1400, 6800) * 0.19 * np.exp(-t * 220)
    add(drums, b, np.tanh(x * 1.63) * env(t, 0.001, 0.27, 0.18), g * 0.72)
    i = round(b * B * SR)
    p = 1 - 0.88 * np.exp(-np.maximum(0, t - 0.045) * 10.3)
    p[:180] = np.linspace(1, 0.12, 180)
    pumps[i : i + len(t)] = np.minimum(pumps[i : i + len(t)], p)


def snare(b, g=1):
    t = sec(0.36)
    shell = np.sin(tau * (183 * t + 1.45 * (1 - np.exp(-64 * t)))) * np.exp(-t * 17)
    hiss = noise(t, 1120, 13700) * np.exp(-t * 14)
    for s in [-1, 1]:
        clap = noise(t, 700, 5100) * np.maximum.reduce(
            [np.exp(-abs(t - a) * 215) for a in [0.004, 0.013, 0.027]]
        )
        add(
            drums,
            b,
            (shell * 0.39 + hiss * 0.177 + clap * 0.146) * env(t, 0.001, 0.26, 0.1),
            g * 0.72,
            s * 0.65,
            0.18,
        )


def hat(b, g, opening=False):
    t = sec(0.41 if opening else 0.139)
    x = noise(t, 6700, 16700) + 0.16 * sum(np.sin(t * f * tau) for f in [7291, 9031, 9971])
    add(
        drums,
        b,
        x * env(t, 0.001, t[-1] - 0.035, 0.035) * np.exp(-t * (11 if opening else 46)),
        g,
        rng.uniform(-0.43, 0.43),
        0.13,
    )


def crest(b, bars=2, level=1):
    duration = bars * 4 * B
    t = sec(duration)
    q = t / duration
    for s in [-1, 1]:
        riser = (
            noise(t, 580, 15500) * 0.069 + np.sin(tau * (137 * t + 185 * t * q + s * 0.7 * t)) * 0.045
        )
        add(
            fx,
            b - 4 * bars,
            riser * q**3 * level * env(t, 0.15, duration - 0.14, 0.14),
            1,
            s * 0.82,
            0.38,
        )
        y = sec(3.6)
        fall = noise(y, 3150, 15800) * 0.077 + noise(y, 36, 89) * 0.12
        add(fx, b, fall * np.exp(-y * 1.68) * env(y, 0.008, 3.0, 0.6), level, s * 0.76, 0.37)


# Chord voices leave space above middle C for the quick answering figure.
harmony = {
    "g": (31, 50, 55, 58, 65),
    "e": (27, 51, 55, 58, 62),
    "B": (34, 50, 53, 58, 62),
    "F": (29, 48, 53, 57, 60),
    "c": (36, 51, 55, 58, 63),
    "D": (26, 50, 54, 57, 60),
    "a": (33, 48, 53, 57, 65),
    "d": (26, 50, 53, 57, 60),
}
# Sixteenth counts. The hook begins on a high D and leaps back up from G.
theme = [
    [(86, 3), (82, 1), (79, 3), (81, 1), (82, 2), (86, 2), (89, 2), (86, 2)],
    [(84, 4), (81, 2), (77, 2), (79, 2), (81, 1), (82, 1), (84, 2), (81, 2)],
    [(82, 3), (79, 1), (74, 4), (77, 2), (79, 2), (82, 2), (86, 2)],
    [(89, 6), (86, 2), (84, 3), (82, 1), (81, 2), (77, 2)],
    [(79, 2), (82, 1), (86, 1), (91, 4), (89, 3), (86, 1), (82, 2), (79, 2)],
    [(81, 3), (84, 1), (89, 4), (86, 2), (84, 2), (81, 2), (77, 2)],
    [(75, 3), (79, 1), (82, 2), (84, 2), (87, 3), (86, 1), (84, 2), (82, 2)],
    [(81, 3), (78, 1), (74, 4), (78, 2), (81, 2), (84, 2), (86, 2)],
]
answer = [
    [(79, 6), (86, 2), (89, 4), (87, 2), (86, 2)],
    [(84, 4), (81, 3), (82, 1), (84, 4), (77, 4)],
    [(79, 4), (82, 3), (86, 1), (91, 4), (89, 2), (86, 2)],
    [(89, 8), (86, 3), (84, 1), (82, 4)],
    [(87, 3), (86, 1), (82, 4), (79, 4), (75, 2), (79, 2)],
    [(81, 4), (84, 2), (89, 2), (93, 4), (89, 4)],
    [(91, 3), (89, 1), (87, 2), (86, 2), (84, 4), (82, 4)],
    [(81, 4), (78, 4), (79, 8)],
]
for bar in range(96):
    b = 4 * bar
    idx = bar % 8
    transpose = 2 if bar >= 72 else 0
    group = bar // 8
    sequence = {8: "gggeggcD", 11: "eFgBeFgg"}.get(group, "eFgBeFcD")
    root, *ch = [x + transpose for x in harmony[sequence[idx]]]
    drop = group in [2, 3, 7, 9, 10]
    start = group == 0
    calm = group in [4, 11]
    glitch = group == 8
    end = bar >= 94
    if idx == 0:
        print("Bar", bar, flush=True)
    if not glitch:
        for j, n in enumerate(ch):
            if not start or bar >= 4:
                synthnote(b + 0.014 * j, n, 3.93, 0.024 if calm or start else 0.038, "pad")
        if not end:
            roll = [0, 1, 2, 3, 2, 1, 3, 2, 0, 2, 1, 3, 2, 1, 0, 1]
            for j, k in enumerate(roll):
                at = b + j * 0.25
                n = ch[k] + (24 if j in (3, 6, 11) and start else 12)
                if start or calm or group in [1, 5]:
                    piano(at, n, (0.063 if start else 0.037) * (1.28 if j % 4 == 0 else 0.82), 0.61)
                elif not (bar in [55, 63] and j > 10):
                    synthnote(
                        at, n, 0.2, 0.060 if j % 4 == 0 else 0.039, "pluck", 0.52 * np.sin(j * 1.7)
                    )
        if start or calm or group == 5 or idx in (0, 4):
            for j, n in enumerate([root + 12, root + 19, ch[1], ch[3]]):
                piano(b + 0.011 * j, n, 0.064 if calm or start else 0.041, 2.9)
        if not start or bar >= 4:
            notes = answer[idx] if group in [4, 5, 6, 10, 11] else theme[idx]
            if bar == 94:
                notes = [(81, 6), (88, 2), (84, 4), (81, 4)]
            if bar == 95:
                notes = [(81, 10)]
            offset = 0
            for n, l in notes:
                pitch = n + transpose
                a = b + 0.25 * offset
                if bar in (55, 63) and offset >= 12:
                    break
                if calm or start or group == 5:
                    piano(a, pitch, 0.092, 0.26 * l + 0.21)
                    if not start:
                        synthnote(a, pitch - 12, 0.247 * l, 0.049, "string")
                else:
                    synthnote(a, pitch, 0.236 * l, 0.102 if drop else 0.072)
                    synthnote(a, pitch - 12, 0.23 * l, 0.064, "string")
                    if group in (9, 10):
                        piano(a, pitch, 0.061, 0.29 * l)
                offset += l
        if drop or group in (1, 5, 6):
            for j in range(8):
                if bar in (55, 63) and j == 7:
                    break
                low(
                    b + 0.5 * j,
                    root + (12 if j == 6 or (idx % 2 and j == 3) else 0),
                    0.389,
                    0.335 if drop else 0.263,
                )
        elif bar >= 4:
            low(b, root, 3.7, 0.142)
    else:
        for j, l, dn in [(0, 3, 0), (3, 1, 12), (6, 2, 0), (9, 3, 7), (12, 1, 12), (14, 2, 0)]:
            if idx % 2 and j in (6, 12):
                continue
            low(b + 0.25 * j, root + dn, 0.222 * l, 0.342, True)
            if j in (3, 12, 14):
                synthnote(b + 0.25 * j, ch[1] + 24, 0.097, 0.133, "pluck", 0.41 if j == 3 else -0.41)
        for j in range(idx % 3 + 2):
            t = sec(0.061)
            add(
                fx,
                b + 1.18 + j * 0.125,
                noise(t, 820, 6600) * np.exp(-t * 66),
                0.088,
                (-1) ** j * 0.61,
            )
    if drop or group in [1, 5, 6, 8]:
        for j in range(16):
            if bar in [55, 63, 71, 87] and j >= 13:
                break
            at = b + j / 4
            if glitch:
                if j in (0, 6, 11, 14):
                    kick(at)
                if j == 8:
                    snare(at, 1.22)
            else:
                if j % 4 == 0 and (drop or bar >= 12):
                    kick(at, 1 if drop else 0.79)
                if j in (4, 12):
                    snare(at, 0.94 if drop else 0.68)
                if idx in (3, 7) and j in (10, 13, 15):
                    snare(at, 0.31)
            if j % 4 == 2:
                hat(at, 0.067, True)
            elif j % 2 or drop:
                hat(at, 0.027 if j % 2 else 0.035)
        if idx == 7 and not glitch:
            for j in range(7):
                snare(b + 2.5 + j * 0.19, 0.18 + j * 0.055)
    if bar in [15, 31, 55, 63, 71, 87]:
        for j in range(12):
            snare(b + 0.25 * j, 0.1 + 0.029 * j)
for bar in [8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88]:
    crest(4 * bar, 2, 1 if bar in (16, 56, 64, 72) else 0.59)
for j in [0, 1, 2, 3]:
    piano(380 + 0.032 * j, [33, 52, 57, 64][j], 0.085, 3)
# Stereo delay on the treble, diffuse reverb and kick-controlled gain.
mix = keys * 0.92 + synth * (0.33 + 0.67 * pumps[:, None]) + bass * pumps[:, None] + drums + fx
for ch in [0, 1]:
    for j in [1, 2, 3]:
        delay = int(0.75 * j * B * SR)
        mix[delay:, ch] += synth[:-delay, 1 - ch] * 0.135**j
    t = sec(3.23)
    ir = noise(t, 190, 8000) * np.exp(-t * 1.83) * np.minimum(1, t * 14)
    ir[:1025] = 0
    ir = ir / np.linalg.norm(ir)
    mix[:, ch] += signal.oaconvolve(room[:, ch], ir)[:N] * 0.79
mix = fil(mix, 27, "highpass")
mix = 1.21 * np.tanh(mix * 1.22)
peak = maximum_filter1d(np.max(abs(mix), axis=1), size=2600)
gain = uniform_filter1d(1 / np.maximum(peak, 0.93), size=1799)
mix *= 0.635 * gain[:, None]
mix[-SR * 2 :] *= np.linspace(1, 0, SR * 2)[:, None] ** 1.21
wavfile.write("out/Glasswing.wav", SR, (mix * 32767).round().astype("int16"))
# Per-frame spectral envelopes, measured on the finished recording.
a = mix.mean(axis=1).reshape(-1, 1600)
spectrum = abs(np.fft.rfft(a * np.hanning(1600))) ** 2
bands = np.array([np.sqrt(spectrum[:, l:h].sum(axis=1)) for l, h in [(1, 5), (6, 52), (58, 435)]]).T
np.save("build/bands.npy", np.minimum(bands / np.quantile(bands, 0.97, axis=0), 1.25))

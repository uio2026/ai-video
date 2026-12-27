"""Original score, room, river, rocket and underwater Foley. All times in seconds."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal as sig
from scipy.io import wavfile

R, voice = wavfile.read("build/voice.wav")
N = len(voice)
cues = json.loads(Path("build/timing.json").read_text(encoding="utf8"))
rng = np.random.default_rng(1004)
start = {c["shot"]: c["start"] for c in reversed(cues)}
launch, dive = start["launch"], start["fish"] - 1.25
piano = np.zeros((N, 2), "f")
fx = np.zeros_like(piano)


def rms(x):
    return np.sqrt(np.mean(x * x) + 1e-12)


def filter_audio(y, band, mode="bandpass"):
    return sig.sosfilt(sig.butter(2, band, btype=mode, fs=R, output="sos"), y, axis=0).astype("f")


def add(track, t, y):
    a = int(R * t)
    n = min(N - a, len(y))
    if n > 0:
        track[a : a + n] += y[:n]


@lru_cache(None)
def key(note, velocity):
    base = 3 * round(note / 3)
    name = ["C", "D#", "F#", "A"][base // 3 % 4] + str(base // 12 - 1)
    rate, raw = wavfile.read(f"../euphoria-video/assets/piano/{name}v{velocity}.wav")
    ix = np.flatnonzero(np.max(abs(raw[:rate].astype(float)), axis=1) > 22)[0]
    raw = raw[max(0, ix - 460) : ix + rate * 6].astype("f") / 32768
    x = np.arange(0, len(raw), rate / R * 2 ** ((note - base) / 12))
    y = np.stack([np.interp(x, np.arange(len(raw)), ch) for ch in raw.T], 1).astype("f")
    return y / rms(y[:R])


def play(t, pitch, duration, level):
    y = key(pitch, 4 if level < 0.9 else 6)
    n = min(len(y), int(R * (duration + 0.65)))
    u = np.arange(n) / R
    env = np.minimum(1, u * 250) * np.exp(-7 * np.maximum(0, u - duration))
    add(piano, t, y[:n] * env[:, None] * (level * 0.022))


# Theme in D. A rising sixth, then the two descending steps of the answer.
bars = [
    (38, 45, 54, 61, [66, 0, 0, 0]),
    (35, 42, 54, 57, [74, 73, 69, 0]),
    (31, 43, 50, 59, [66, 69, 0, 0]),
    (33, 45, 52, 59, [64, 0, 62, 61]),
    (38, 45, 54, 61, [62, 0, 66, 69]),
    (42, 49, 57, 64, [74, 0, 0, 73]),
    (43, 50, 59, 62, [71, 69, 0, 66]),
    (40, 47, 55, 62, [64, 0, 66, 67]),
    (35, 42, 54, 57, [69, 0, 66, 0]),
    (33, 40, 52, 57, [64, 62, 61, 0]),
    (31, 43, 50, 57, [59, 0, 62, 64]),
    (38, 45, 54, 61, [66, 69, 74, 0]),
    (40, 47, 55, 59, [71, 0, 0, 67]),
    (42, 49, 54, 61, [66, 0, 64, 61]),
    (43, 50, 57, 62, [59, 62, 66, 69]),
    (33, 45, 52, 59, [71, 69, 64, 0]),
    (31, 43, 50, 59, [66, 0, 69, 71]),
    (33, 40, 52, 61, [73, 0, 0, 76]),
    (38, 45, 54, 61, [78, 0, 76, 74]),
    (35, 42, 54, 57, [73, 69, 66, 0]),
    (31, 43, 50, 59, [64, 0, 0, 0]),
    (38, 45, 54, 61, [66, 0, 69, 0]),
    (31, 43, 50, 57, [74, 73, 69, 0]),
    (33, 45, 52, 59, [66, 0, 64, 61]),
    (38, 45, 54, 64, [62, 0, 0, 0]),
]
points = np.interp(
    np.arange(26),
    [0, 5, 9, 13, 16, 18, 20, 21, 24, 25],
    [
        0.35,
        19.45,
        34,
        48,
        start["marsh"] - 0.55,
        launch + 2.1,
        dive - 0.45,
        start["fish"] + 1.25,
        cues[-1]["start"] + 0.05,
        N / R - 0.35,
    ],
)
for i, (bass, fifth, third, top, theme) in enumerate(bars):
    t = points[i]
    beat = (points[i + 1] - t) / 4
    dyn = (
        [0.82, 0.76, 0.85, 0.7][i % 4]
        if i < 16
        else [1, 1.1, 1.25, 1, 0.38, 0.6, 0.73, 0.81, 0.78][i - 16]
    )
    if i != 20:
        for k, (p, v) in enumerate(zip([bass, fifth, third, top], [0.7, 0.45, 0.52, 0.39])):
            play(
                t + (0.04 * k if i in [0, 5, 12, 18, 24] else beat * k * 0.51),
                p,
                beat * (3.9 - k * 0.28),
                dyn * v,
            )
        for k, p in enumerate(theme):
            if p:
                play(
                    t + beat * k + 0.10 + rng.uniform(-0.03, 0.03),
                    p,
                    beat * (2.25 if k < 2 else 1.55),
                    dyn * (1.16 - 0.09 * k),
                )
    if i in (0, 1, 4, 5, 8, 10, 11, 12, 14, 15, 16, 17, 18, 19, 22, 23, 24):
        for pitch in [fifth, third, top]:
            u = np.arange(int(R * (4 * beat + 1.85))) / R
            freq = 440 * 2 ** ((pitch - 69) / 12)
            env = np.minimum(1, u / 1.55) * np.minimum(1, (u[-1] - u) / 1.9)
            pad = sum(
                np.sin(
                    2
                    * np.pi
                    * (u[:, None] * freq * h * [0.9988, 1.0012] + 0.022 * np.sin(u[:, None] * 26 + h))
                )
                / h**1.6
                for h in range(1, 5)
            )
            add(piano, t, pad * env[:, None] * dyn * 0.008)

# Short diffuse reflections and long hall tail.
for ch in range(2):
    u = np.arange(int(2.8 * R)) / R
    ir = rng.normal(size=len(u)) * np.exp(-2.65 * u) * (u > 0.034)
    ir = filter_audio(ir, 4100, "lowpass")
    piano[:, ch] += 0.37 * sig.oaconvolve(piano[:, ch], ir / np.linalg.norm(ir))[:N]
piano = filter_audio(piano, [42, 8200])
piano *= 0.032 / rms(piano)
wavfile.write(
    "out/An-Hour-Back.wav", R, np.int16(np.clip(piano * 0.79 / np.max(abs(piano)), -1, 1) * 32767)
)


def air(t, d, band, level, attack=0.2, release=0.6):
    u = np.arange(int(R * d)) / R
    env = np.minimum(1, u / attack) * np.minimum(1, (d - u) / release)
    noise = filter_audio(rng.standard_normal((len(u), 2), dtype="f"), band)
    y = noise * 0.6 + noise.mean(axis=1, keepdims=True)
    add(fx, t, y * env[:, None] * (level / rms(y)))


def ping(t, f, end, d, amp, pan):
    u = np.arange(int(R * d)) / R
    y = sig.chirp(u, f, d, end) * np.minimum(1, u * 310) * np.exp(-5 * u / d)
    add(fx, t, amp * y[:, None] * [1 - pan, pan])


air(0.1, 6, [46, 105], 0.012, 1.7, 2)
air(10, 6, [1300, 5300], 0.004, 1.1, 1)
for i in range(93):
    pitch = rng.uniform(450, 1600)
    ping(10 + rng.random() * 5, pitch, pitch * 1.8, 0.048, 0.007, rng.uniform(0.35, 0.65))
air(19, 8, [260, 2500], 0.006, 1.2, 1.7)
air(33.6, 8, [85, 340], 0.008, 0.9, 1.8)
for f in [163, 245, 326]:
    ping(34.1, f, f - 5, 4, 0.012, 0.35)
for t in [22, 23.3, start["marsh"] + 0.8, start["marsh"] + 3.6, N / R - 5]:
    for k in range(3):
        ping(t + 0.16 * k, 2580 - 170 * k, 3100 - 170 * k, 0.22, 0.014, 0.72)
air(start["marsh"] - 0.6, 7, [310, 3700], 0.008, 1.2, 1.5)
air(launch - 0.95, dive - launch + 1.2, [35, 108], 0.041, 4.5, 3.2)
air(launch + 1, dive - launch - 0.9, [120, 1250], 0.013, 3.2, 2.5)
air(dive - 0.55, 1.12, [190, 2600], 0.015, 0.15, 0.93)
air(dive - 0.28, 8, [95, 410], 0.016, 0.8, 1.8)
for k in range(95):
    f = rng.uniform(350, 1550)
    ping(dive + rng.random() ** 2 * 5, f, 1.26 * f, 0.039, rng.uniform(0.004, 0.021), rng.random())
air(start["smile"] - 0.4, N / R - start["smile"], [210, 1600], 0.004, 1.1, 4)
for i in range(7):
    air(start["smile"] + 0.8 + i * 1.57, 1.45, [340, 2800], 0.003, 0.42, 0.91)
voice = filter_audio(voice, [80, 11200])
for c in cues:
    v = voice[round(c["start"] * R) : round(c["end"] * R)]
    v *= 0.112 / rms(v)
voice = np.tanh(voice * 1.18) * 0.91
t = np.arange(N) / R
duck = np.interp(
    t,
    [x for c in cues for x in [c["start"] - 0.16, c["start"] + 0.05, c["end"] - 0.05, c["end"] + 0.17]],
    [1, 0.69, 0.69, 1] * len(cues),
)
duck = sig.oaconvolve(duck, np.ones(R // 2) / (R // 2), mode="same")
mix = (piano + fx) * duck[:, None] + voice[:, None]
mix *= np.minimum(1, (t[-1] - t[:, None]) / 1.65)
mix = 0.89 * np.tanh(mix * 1.45)
print("mix RMS, peak", rms(mix), np.max(abs(mix)))
wavfile.write("build/mix.wav", R, np.int16(mix * 32767))

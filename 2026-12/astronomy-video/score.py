"""The soundtrack, all synthesized: a slow ambient score in D (pads, glass bells, a low drone), swells and deep
blooms at the chapter turns, the supernova and the Big Bang, and the voice. Writes out/mix.wav at -16 LUFS."""

import json
import math
import os
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, LINES
from timeline import CUES, STARTS, TOTAL, when
from voice import load, spoken

SR = 48000
N = round(TOTAL * SR)
rng = np.random.default_rng(1543)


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
    a = np.clip(t / attack, 0, 1)
    r = np.clip((n / SR - t) / release, 0, 1)
    return (np.sin(a * math.pi / 2) ** 2) * (np.sin(r * math.pi / 2) ** 2)


# ---------------------------------------------------------------- instruments


@lru_cache(None)
def pad(key, length):
    """A soft string-and-choir pad: three detuned voices with gently falling harmonics."""
    n = int(length * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for cents in (-7, 0, 7):
        f = freq(key) * 2 ** (cents / 1200)
        ph = rng.uniform(0, 6.28)
        for h in range(1, 8):
            if f * h > 6000:
                break
            out += np.sin(2 * math.pi * f * h * t + ph * h) / h ** 1.6
    out *= 1 + 0.15 * np.sin(2 * math.pi * rng.uniform(0.07, 0.13) * t + rng.uniform(0, 6))
    out = filt(out, 1500 if key > 55 else 900)
    return (out * envelope(n, 2.8, 3.2) / 6).astype("f4")


@lru_cache(None)
def glass(key, ring=4.5):
    """A struck glass bell: a clean partial and two inharmonic ones that fade faster."""
    n = int(ring * SR)
    t = np.arange(n) / SR
    f = freq(key)
    x = np.sin(2 * math.pi * f * t) * np.exp(-t / ring * 2.2)
    x += 0.35 * np.sin(2 * math.pi * f * 2.76 * t) * np.exp(-t * 2.2)
    x += 0.15 * np.sin(2 * math.pi * f * 5.40 * t) * np.exp(-t * 5.0)
    x *= np.clip(t / 0.004, 0, 1)
    return x.astype("f4")


@lru_cache(None)
def drone(key, length):
    n = int(length * SR)
    t = np.arange(n) / SR
    f = freq(key)
    x = np.sin(2 * math.pi * f * t) + 0.3 * np.sin(2 * math.pi * 2 * f * t + 1) + 0.12 * np.sin(2 * math.pi * 3.01 * f * t)
    x *= 0.8 + 0.2 * np.sin(2 * math.pi * 0.05 * t)
    return (x * envelope(n, 4.0, 4.0)).astype("f4")


def boom(bus, at, gain, f=38.0, fall=2.4):
    """A deep bloom: a falling sine with a soft noise body."""
    n = int(6 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * math.pi * (f * t + 8 * (1 - np.exp(-t * 3)) / 3)) * np.exp(-t / fall)
    x += 0.3 * filt(rng.normal(size=n), 200) * np.exp(-t * 2.5)
    put(bus, at, x * np.clip(t / 0.01, 0, 1), gain)


def swell(bus, at, length, gain):
    """Filtered noise and a high shimmer rising into a moment."""
    n = int(length * SR)
    t = np.arange(n) / SR
    rise = (t / length) ** 2.5
    for ch, pan in ((0, -0.6), (1, 0.6)):
        x = filt(rng.normal(size=n), [250, 3500], "bandpass", 4) * rise * 0.18
        put(bus, at - length, x, gain, pan)


# ---------------------------------------------------------------- the score

PROGRESSIONS = {
    "calm": [(50, 57, 62, 64, 69), (47, 54, 59, 62, 66), (43, 50, 55, 59, 62, 66), (45, 52, 57, 59, 64)],
    "turn": [(43, 50, 57, 59, 62), (45, 52, 57, 61, 64), (47, 54, 59, 62, 66), (42, 49, 57, 61, 64)],
    "vast": [(38, 45, 52, 57, 62, 66), (46, 53, 58, 62, 65), (41, 48, 55, 60, 64, 67), (45, 52, 57, 61, 64)],
}
MOODS = {"open": "calm", "title": "vast", "sky": "calm", "place": "turn", "light": "calm", "family": "turn",
         "stars": "vast", "galaxies": "calm", "universe": "vast", "tonight": "calm"}
CHORD = 7.6
PENTA = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86]


def compose(bus, bells):
    keys = [key for _, key, *_ in CHAPTERS]
    edges = [STARTS[k] for k in keys] + [TOTAL]
    for key, a, b in zip(keys, edges, edges[1:]):
        prog = PROGRESSIONS[MOODS[key]]
        t, i = a, 0
        while t < b - 1.0:
            chord = prog[i % len(prog)]
            length = min(CHORD + 3.0, b - t + 3.0)
            for j, k in enumerate(chord):
                put(bus, t, pad(k, round(length, 1)), 0.55 if k < 48 else 0.32, (j / max(1, len(chord) - 1) - 0.5) * 0.9)
            put(bus, t, drone(chord[0] - 12, round(length, 1)), 0.35)
            # a few glass notes from the chord's own tones
            tones = [p for p in PENTA if p % 12 in {c % 12 for c in chord}] or PENTA
            s = t + rng.uniform(0.5, 1.5)
            while s < t + CHORD:
                put(bells, s, glass(int(rng.choice(tones))), 0.10 * rng.uniform(0.5, 1.0), rng.uniform(-0.8, 0.8))
                s += rng.uniform(1.4, 3.2)
            t += CHORD
            i += 1


def moments(bus, bells):
    for _, key, *_ in CHAPTERS:
        if key == "open":
            continue
        at = STARTS[key]
        swell(bus, at, 2.6, 0.5)
        boom(bus, at, 0.9)
        for j, k in enumerate((74, 81, 86)):
            put(bells, at + 0.08 * j, glass(k, 6.0), 0.12, (-0.5, 0.0, 0.5)[j])
    # the title
    for j, k in enumerate((62, 69, 74, 78)):
        put(bells, STARTS["title"] + 0.6 + 0.25 * j, glass(k, 6.0), 0.10, (j - 1.5) * 0.4)
    # the supernova and the Big Bang
    swell(bus, when("st_boom|2", -0.2), 1.6, 0.9)
    boom(bus, when("st_boom|2", -0.2), 1.6, 30.0, 3.5)
    swell(bus, when("u_bang|1", -0.5), 2.4, 0.8)
    boom(bus, when("u_bang|1", -0.5), 1.5, 28.0, 4.0)
    # the pale blue dot: a single high note
    put(bells, when("f_dot|1", 0.6), glass(86, 7.0), 0.16, 0.2)
    # the binocular views, one note each
    for k, spot in zip((78, 81, 86), ("y_bino", "y_bino|1", "y_bino|2")):
        put(bells, when(spot, 0.2), glass(k, 5.0), 0.12, 0.0)


def room(x, wet, length=6.0, fall=1.1):
    t = np.arange(int(SR * length)) / SR
    y = x.copy()
    for ch in range(2):
        tail = filt(np.random.default_rng(ch + 5).normal(size=len(t)), [150, 7000], "bandpass") * np.exp(-t * fall) * np.minimum(1, t / 0.03)
        tail /= np.linalg.norm(tail)
        y[:, ch] += wet * signal.fftconvolve(x[:, ch], tail)[:N].astype("f4")
    return y


def main():
    music, bells, voice = [np.zeros((N, 2), "f4") for _ in range(3)]
    compose(music, bells)
    moments(music, bells)
    music = filt(room(music, 0.55), 30, "highpass")
    bells = room(bells, 0.9, 7.0, 0.8)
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
    bells *= 0.022 / np.sqrt(np.mean(bells ** 2)) * (1 - 0.45 * talk)
    total = music + bells + voice
    total *= (np.clip((TOTAL - np.arange(N) / SR) / 2.5, 0, 1) ** 0.8)[:, None]
    total *= np.clip(np.arange(N) / SR / 1.0, 0, 1)[:, None]
    Path("out").mkdir(exist_ok=True)
    wavfile.write("build/mix_raw.wav", SR, total.astype("f4"))
    # Two-pass loudness to -16 LUFS with a -1.5 dB true-peak ceiling.
    aim = "alimiter=limit=0.70:attack=4:release=60:level=false,loudnorm=I=-16:TP=-1.5:LRA=11"
    log = sp.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", aim + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    aim += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    aim += f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/mix_raw.wav", "-af", aim, "-ar", str(SR), "-c:a", "pcm_s24le", "out/mix.wav"], check=True)
    rms = lambda x: round(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9), 1)
    print("before", m["input_i"], "LUFS; music", rms(music), "bells", rms(bells), "voice", rms(voice), "dB")


if __name__ == "__main__":
    main()

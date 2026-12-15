"""The soundtrack, all synthesized: a slow score in D, the sounds of the scenes (the hum of a current, sparks, the
rising tone of a shaken charge), and the voice."""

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
from film import HEADS
from script import LINES
from timeline import CUES, STARTS as CHAPTERS, TOTAL, when
from voice import load, spoken

SR = 48000
N = round(TOTAL * SR)
rng = np.random.default_rng(1831)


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


# ---------------------------------------------------------------- instruments


@lru_cache(None)
def glass(key, ring=5.0):
    """Struck glass, with enough overtones for the lowest notes to be heard on small speakers."""
    f = freq(key)
    t = np.arange(int(SR * ring)) / SR
    low = np.clip((60 - key) / 34, 0, 1)
    parts = [(1, 1.0, 1.0), (2.0, 0.55 + 0.5 * low, 1.3), (3.0, 0.25 + 0.6 * low, 1.7), (4.03, 0.16 + 0.35 * low, 2.4), (5.42, 0.10 + 0.12 * low, 3.5),
             (8.2, 0.05, 6.0)]
    x = np.zeros(len(t))
    for k, (m, a, d) in enumerate(parts):
        if f * m < 15000:
            x += a * np.sin(2 * np.pi * f * m * t + k) * np.exp(-t * d * (0.55 + f / 2600)) * (1 + 0.10 * np.sin(2 * np.pi * (3.1 + 0.7 * k) * t))
    x *= np.minimum(1, t / 0.006) * np.clip((ring - t) / 0.5, 0, 1)
    return (x / np.abs(x).max()).astype("f4")


@lru_cache(None)
def felt(key, hard):
    """A soft upright piano: stretched partials, a felt knock, two strings a little apart."""
    f = freq(key)
    ring = float(np.clip(7.5 - (key - 30) * 0.075, 1.6, 7))
    t = np.arange(int(SR * ring)) / SR
    x = np.zeros((len(t), 2))
    bright = 0.55 + 0.55 * hard
    for n in range(1, 15):
        fn = n * f * math.sqrt(1 + 0.00035 * n * n)
        if fn > 9000:
            break
        a = math.exp(-(n - 1) * 0.62 / bright) * (1 if n % 7 else 0.3)
        env = np.exp(-t * (0.55 + 0.32 * n) * (f / 220) ** 0.45) * 0.8 + 0.2 * np.exp(-t * 0.5 * (f / 220) ** 0.4)
        for ch, cents in enumerate((-1.1, 1.2)):
            x[:, ch] += a * env * np.sin(2 * np.pi * fn * 2 ** (cents / 1200) * t + n * 0.7 + ch)
    r = np.random.default_rng(key)
    knock = filt(r.normal(size=(len(t), 1)), [90, 900], "bandpass") * np.exp(-t * 60)[:, None]
    x = x / np.abs(x).max() + knock * 0.25
    return (x * (np.minimum(1, t / 0.004) * np.clip((ring - t) / 0.3, 0, 1))[:, None]).astype("f4")


def choir(bus, at, keys, length, gain, bright=1400, swell=1.4):
    """Slow strings: many detuned saws behind a moving filter."""
    n = int(SR * (length + 2.0))
    t = np.arange(n) / SR
    x = np.zeros((n, 2))
    for key in keys:
        for k in range(5):
            f = freq(key) * 2 ** (rng.normal(0, 6.5) / 1200)
            ph = 2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * rng.uniform(0.1, 0.3) * t + rng.uniform(0, 6)) + rng.uniform(0, 6)
            saw = sum(np.sin(m * ph) / m for m in range(1, min(12, int(5200 / f)) + 1))
            pan = rng.uniform(-0.8, 0.8)
            x += saw[:, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])
    x = filt(x, bright)
    env = np.clip(t / swell, 0, 1) ** 1.3 * np.clip((length + 2.0 - t) / 2.0, 0, 1) ** 1.3
    put(bus, at, x * env[:, None] / len(keys) ** 0.6, gain * 0.020)


def deep(bus, at, key, length, gain):
    t = np.arange(int(SR * (length + 0.6))) / SR
    f = freq(key)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t + 0.4) + 0.12 * np.sin(6 * np.pi * f * t)
    put(bus, at, x * np.minimum(1, t / 0.05) * np.clip((length + 0.6 - t) / 0.6, 0, 1) * np.exp(-t * 0.25), gain * 0.10)


def piano(bus, at, key, gain, pan=0.0, hard=0.4):
    x = felt(int(key), round(hard, 1))
    put(bus, at + rng.normal(0, 0.005), x * np.sqrt([(1 - pan), (1 + pan)]), gain * 0.11)


def boom(bus, at, gain, f=41.0, fall=2.1):
    """A soft, deep hit."""
    t = np.arange(int(SR * 3.5)) / SR
    x = np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 22)) / 22)) * np.exp(-t * fall)
    x += filt(rng.normal(size=len(t)), [60, 420], "bandpass") * np.exp(-t * 9) * 0.5
    put(bus, at, np.tanh(x * 1.3), gain * 0.30)


def rush(bus, at, length, gain, band=(400, 5200), back=False):
    """Air: a swell of noise leading to a moment, or falling away from one."""
    n = int(SR * length)
    t = np.linspace(0, 1, n)
    env = (1 - t) ** 2.2 * np.minimum(1, t * 60) if back else t**2.6 * np.clip((1 - t) * 40, 0, 1)
    put(bus, at - (0 if back else length), filt(rng.normal(size=(n, 2)), band, "bandpass") * env[:, None], gain * 0.16)


def tick(bus, at, f, gain, pan=0.0, fall=70):
    t = np.arange(int(SR * 0.16)) / SR
    put(bus, at, np.sin(2 * np.pi * f * t) * np.exp(-t * fall) * np.minimum(1, t / 0.001), gain * 0.05, pan)


# ---------------------------------------------------------------- the score

D, E, FS, G, A, B, CS = 50, 52, 54, 55, 57, 59, 61
CHORDS = {
    "D": (38, (D, FS, A, 64)), "G/D": (38, (D, G, B, 62)), "Bm": (35, (D, FS, B, CS)), "A": (33, (CS, E, A, B)), "F#m": (30, (CS, FS, A, 64)),
    "Em": (40, (E, G, B, FS)), "G": (31, (D, G, B, FS)), "Asus": (33, (D, E, A, B)),
}
# chapter: beats a minute, chords of two bars each, and how strong the pulse, the piano, the strings and the bass are
PLAN = {
    "open": (64, ("D", "G/D", "Bm", "Asus"), 0.0, 0.40, 0.70, 0.6),
    "title": (64, ("D", "G", "Bm", "A"), 0.35, 0.80, 1.00, 0.9),
    "fields": (72, ("D", "G/D", "Em", "A"), 0.30, 0.60, 0.55, 0.6),
    "gauss": (72, ("Bm", "G", "D", "A"), 0.40, 0.55, 0.60, 0.7),
    "monopole": (66, ("F#m", "Bm", "G", "Asus"), 0.20, 0.45, 0.80, 0.7),
    "faraday": (80, ("Em", "G", "D", "A"), 0.60, 0.55, 0.55, 0.7),
    "ampere": (76, ("Bm", "G", "Em", "Asus"), 0.45, 0.55, 0.65, 0.7),
    "light": (72, ("D", "G", "Bm", "A"), 0.55, 0.75, 0.95, 0.9),
    "four": (64, ("D", "G/D", "Bm", "A"), 0.25, 0.65, 0.90, 0.8),
}
TUNE = [74, 73, 69, 66, 71, 69, 64, 66, 67, 69, 62]


def tune(bus, at, beat, gain, notes=11, hard=0.5):
    t = at
    for i, key in enumerate(TUNE[:notes]):
        piano(bus, t, key, gain, 0.15, hard)
        piano(bus, t + 0.01, key - 12, gain * 0.45, -0.1, hard)
        t += beat * (1.5 if i % 3 == 0 else 0.5 if i % 3 == 1 else 1.0)
    return t


def compose(bus):
    names = list(CHAPTERS)
    for name, stop in zip(names, [CHAPTERS[n] for n in names[1:]] + [TOTAL]):
        bpm, chords, pulse, keys, strings, bass = PLAN[name]
        start = CHAPTERS[name]
        span = stop - start
        bars = max(1, round(span / (240 / bpm)))
        bar = span / bars
        beat = bar / 4
        for b in range(0, bars, 2):
            at, (low, notes) = start + b * bar, CHORDS[chords[(b // 2) % len(chords)]]
            long = min(2, bars - b) * bar
            grow = 0.55 + 0.45 * math.sin(math.pi * min(1, (b + 1) / bars)) if bars > 4 else 1
            choir(bus, at - 0.3, notes[:4], long, strings * grow, 900 + 900 * strings * grow)
            deep(bus, at, low, long * 0.96, bass * grow)
            for k in range(2 if long > bar * 1.5 else 1):
                for j in range(8):
                    t = at + (k * 4 + j * 0.5) * beat
                    if rng.random() < keys * grow * (0.62 if j % 2 else 0.85):
                        key = notes[(j * 3 + k) % len(notes)] + (12 if j in (2, 3, 6) else 0)
                        piano(bus, t, key, 0.50 * keys * (1.0 if j % 4 == 0 else 0.72), 0.35 * math.sin(j * 1.7 + b), 0.3)
                    if pulse:
                        key = notes[j % len(notes)] + 24
                        x = glass(key, 5.0)[: int(SR * 0.5)] * np.linspace(1, 0, int(SR * 0.5)) ** 2
                        put(bus, t, x, 0.012 * pulse * grow, 0.5 * math.sin(j * 2.1))
    tune(bus, CHAPTERS["title"] + 0.6, 0.62, 1.0)
    for name in HEADS:
        if HEADS[name][0]:
            boom(bus, CHAPTERS[name] + 0.15, 0.5)
            rush(bus, CHAPTERS[name] + 0.15, 1.6, 0.25)
            tune(bus, CHAPTERS[name] + 0.5, 0.46, 0.7, 6)
    tune(bus, when("l_light|2", 0.3), 0.60, 0.6, 11, 0.6)
    tune(bus, when("e_credit", -0.3), 0.50, 0.75, 11, 0.5)
    for i, key in enumerate((26, 38, 45, 54, 62, 69, 74)):
        piano(bus, TOTAL - 4.6 + 0.07 * i, key, 0.75, 0.1 * i - 0.3, 0.4)


# ---------------------------------------------------------------- the scenes


def hum(bus, a, b, gain, f=100.0):
    """The low hum of a current."""
    n = int(SR * max(0.1, b - a))
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    env = np.clip(t / 0.4, 0, 1) * np.clip((t[-1] - t) / 0.6, 0, 1)
    put(bus, a, filt(x, 900) * env, gain * 0.02)


def crackle(bus, at, gain, pan=0.0):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    x = filt(rng.normal(size=n), [1500, 9000], "bandpass") * np.exp(-t * 60)
    put(bus, at, x, gain * 0.12, pan)


def places(bus):
    hum(bus, when("o_three", 1.6), when("o_three|1", -0.3), 0.8)
    hum(bus, when("a_oersted|1", 0.6), when("a_ampere|2", 3.0), 0.6)
    on, off = when("d_twitch", 1.2), when("d_twitch|2", 0.4)
    hum(bus, on, off, 0.7, 60)
    for at in (on, off):
        tick(bus, at, 900, 0.8, -0.6, 40)
        put(bus, at + 0.12, glass(81, 2.0), 0.05, 0.6)
    # the magnet pushed in: a rising whoosh
    rush(bus, when("d_change|3", -0.3), 3.5, 0.35, (200, 2400))
    # the generator: a steady 50 Hz rotation
    hum(bus, when("d_power"), when("d_more"), 0.5, 50)
    # the shaken charge: a tone that grows as the wave leaves it
    a, b = when("l_shake|1", 0.3), when("l_free", -0.4)
    t = np.arange(int(SR * (b - a))) / SR
    put(bus, a, np.sin(2 * np.pi * 220 * t + 2 * np.sin(2 * np.pi * 0.55 * t)) * np.clip(t / 3, 0, 1) * np.clip((t[-1] - t) / 1.0, 0, 1), 0.012)
    # sparks: each time the transmitter fires, and the receiver answers
    t0 = round(when("l_proof", -0.4) * 30) / 30  # the shot starts on a frame
    k = 0
    while True:
        at = t0 + (0.25 + k) / 0.6
        if at > when("l_radio", -0.4):
            break
        crackle(bus, at, 0.9, -0.5)
        if (at - t0) * 330 * 0.6 > 1460 - 520:
            crackle(bus, at + (1460 - 520) / (330 * 0.6) % (1 / 0.6), 0.5, 0.6)
        k += 1
    for at in (when("l_hertz|1", 0.6), when("l_hertz|3", 0.2)):
        crackle(bus, at, 1.0, -0.3)
        crackle(bus, at + 0.05, 0.6, 0.3)
    # the four lines settle into place
    for i in range(4):
        put(bus, when("e_close|3", -0.3 + 0.3 * i), glass((74, 78, 81, 86)[i], 4.0), 0.06, 0.4 * (-1) ** i)


def room(x, wet, length=3.2, fall=2.0):
    t = np.arange(int(SR * length)) / SR
    y = x.copy()
    for ch in range(2):
        tail = filt(np.random.default_rng(ch + 5).normal(size=len(t)), [180, 5200], "bandpass") * np.exp(-t * fall) * np.minimum(1, t / 0.025)
        tail /= np.linalg.norm(tail)
        y[:, ch] += wet * signal.fftconvolve(x[:, ch], tail)[:N].astype("f4")
    return y


def main():
    music, scene, voice = [np.zeros((N, 2), "f4") for _ in range(3)]
    compose(music)
    places(scene)
    notes = np.zeros((N, 2), "f4")
    music = filt(room(music, 0.45), 32, "highpass")
    scene = filt(room(scene, 0.30), 28, "highpass")
    notes = room(notes, 0.50)
    for t, x in zip(CUES, LINES):
        a = filt(load(spoken(x))[0], 75, "highpass")
        a = a / np.sqrt(np.mean(a[abs(a) > 0.01] ** 2)) * 0.125
        put(voice, t, np.tanh(a * 1.5) / 1.5, 1.414)
    level = signal.fftconvolve(abs(voice[:, 0]), np.ones(SR // 20) / (SR // 20), mode="same")
    talk = (signal.fftconvolve((level > 0.006).astype("f4"), np.ones(int(SR * 0.5)), mode="same") > 0.5).astype("f4")
    ramp = np.hanning(int(SR * 0.8))
    talk = np.clip(signal.fftconvolve(talk, ramp / ramp.sum(), mode="same"), 0, 1)[:, None]
    music *= 0.060 / np.sqrt(np.mean(music**2))
    music = 0.5 * np.tanh(music / 0.5) * (1 - 0.62 * talk)
    scene *= 1.25 * (1 - 0.40 * talk)
    notes *= 1 - 0.25 * talk
    total = music + scene + notes + voice
    total *= (np.clip((TOTAL - np.arange(N) / SR) / 1.6, 0, 1) ** 0.8)[:, None]
    for name, x in (("mix", total), ("music", music), ("scene", scene), ("notes", notes), ("voice", voice)):
        wavfile.write(f"build/{name}_raw.wav", SR, x.astype("f4"))
    # Two-pass loudness to -16 LUFS with a -1.5 dB true-peak ceiling.
    aim = "alimiter=limit=0.70:attack=4:release=60:level=false,loudnorm=I=-16:TP=-1.5:LRA=11"
    log = sp.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", aim + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    aim += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    aim += f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/mix_raw.wav", "-af", aim, "-ar", str(SR), "-c:a", "pcm_s24le", "out/mix.wav"], check=True)
    rms = lambda x: round(20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9), 1)
    print("before", m["input_i"], "LUFS; music", rms(music), "scene", rms(scene), "notes", rms(notes), "voice", rms(voice), "dB")


if __name__ == "__main__":
    main()

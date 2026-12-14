"""The soundtrack, all synthesized: a score in D Lydian built on the particles' own notes, the sounds of
the scenes, some of them played straight from the collision data, and the voice."""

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
from film import HEADS, SHOTS, STARTS
from physics import LIT, NOTE_STEP, SINGING, dimuons, four_leptons, key_of
from script import LINES
from timeline import CUES, STARTS as CHAPTERS, TOTAL, when
from voice import load, spoken

SR = 48000
N = round(TOTAL * SR)
rng = np.random.default_rng(125)
STEPS = (0, 2, 4, 6, 7, 9, 11)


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
    """The particles' voice: struck glass, with enough overtones for the lowest notes to be heard on small speakers."""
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

D, E, FS, GS, A, B, CS = 50, 52, 54, 56, 57, 59, 61
CHORDS = {
    "D": (38, (D, FS, A, 64)), "E/D": (38, (E, GS, B, 66)), "Bm": (35, (D, FS, B, CS)), "A": (33, (CS, E, A, B)), "F#m": (30, (CS, FS, A, GS)),
    "C#m": (37, (CS, E, GS, B)), "E": (40, (E, GS, B, FS)), "D2": (26, (D, A, E, FS)),
}
# chapter: beats a minute, chords of two bars each, and how strong the pulse, the piano, the strings and the bass are
PLAN = {
    "open": (66, ("D", "E/D", "D", "Bm"), 0.0, 0.35, 0.75, 0.7),
    "title": (66, ("D", "E/D", "Bm", "A"), 0.35, 0.8, 1.0, 0.9),
    "matter": (76, ("D", "E/D", "Bm", "A"), 0.45, 0.60, 0.55, 0.6),
    "fields": (66, ("F#m", "A", "D", "E"), 0.25, 0.45, 0.95, 0.7),
    "forces": (80, ("Bm", "D", "A", "E"), 0.65, 0.55, 0.55, 0.7),
    "three": (88, ("C#m", "Bm", "D", "E"), 0.80, 0.50, 0.50, 0.8),
    "higgs": (72, ("Bm", "F#m", "D", "E"), 0.45, 0.60, 0.85, 0.8),
    "page": (66, ("D", "E/D", "A", "Bm"), 0.0, 0.50, 0.60, 0.5),
    "missing": (60, ("F#m", "C#m", "Bm", "E"), 0.15, 0.40, 0.80, 0.6),
    "again": (66, ("D", "E/D", "Bm", "A"), 0.30, 0.65, 1.0, 0.9),
}
# The particles' notes folded into one octave and a bit make the tune of the film.
TUNE = [62 + (key_of(n) - 26) % 12 + (12 if n in ("b", "W", "Z", "H", "t") else 0) for n in SINGING]


def tune(bus, at, beat, gain, notes=12, hard=0.5):
    """The tune, in an uneven gait of long and short."""
    t = at
    for i, key in enumerate(TUNE[:notes]):
        piano(bus, t, key, gain, 0.15, hard)
        piano(bus, t + 0.01, key - 12, gain * 0.45, -0.1, hard)
        t += beat * (1.5 if i % 3 == 0 else 0.5 if i % 3 == 1 else 1.0)
    return t


def compose(bus):
    names = list(CHAPTERS)
    sing = when("p_notes|2") - 0.2, when("p_notes>") + 0.25 + NOTE_STEP * (len(SINGING) + 3)
    for name, stop in zip(names, [CHAPTERS[n] for n in names[1:]] + [TOTAL]):
        bpm, chords, pulse, keys, strings, bass = PLAN[name]
        start = CHAPTERS[name]
        span = stop - start
        bars = max(1, round(span / (240 / bpm)))
        bar = span / bars  # stretched a little so that the last bar ends with the chapter
        beat = bar / 4
        for b in range(0, bars, 2):
            at, root_notes = start + b * bar, CHORDS[chords[(b // 2) % len(chords)]]
            low, notes = root_notes
            long = min(2, bars - b) * bar
            grow = 0.55 + 0.45 * math.sin(math.pi * min(1, (b + 1) / bars)) if bars > 4 else 1
            if sing[0] - 1 < at + long and at < sing[1]:
                continue  # leave the air to the particles
            choir(bus, at - 0.3, notes[:4], long, strings * grow, 900 + 900 * strings * grow)
            deep(bus, at, low, long * 0.96, bass * grow)
            for k in range(2 if long > bar * 1.5 else 1):
                for j in range(8):
                    t = at + (k * 4 + j * 0.5) * beat
                    if rng.random() < keys * grow * (0.62 if j % 2 else 0.85):
                        key = notes[(j * 3 + k) % len(notes)] + (12 if j in (2, 3, 6) else 0) + (12 if j == 6 and k else 0)
                        piano(bus, t, key, 0.50 * keys * (1.0 if j % 4 == 0 else 0.72), 0.35 * math.sin(j * 1.7 + b), 0.3)
                    if pulse:
                        for s in (0, 0.25):
                            key = notes[(j + (2 if s else 0)) % len(notes)] + 24
                            x = glass(key, 5.0)[: int(SR * 0.5)] * np.linspace(1, 0, int(SR * 0.5)) ** 2
                            put(bus, t + s * beat, x, 0.012 * pulse * grow * (1.0 if not s else 0.6), 0.5 * math.sin(j * 2.1 + s))
        if pulse >= 0.6:  # a quiet heartbeat under the busier chapters
            t = np.arange(int(SR * 0.22)) / SR
            thump = np.sin(2 * np.pi * 55 * t + 3 * np.exp(-t * 40)) * np.exp(-t * 18)
            for k in range(int(span / (beat * 2))):
                put(bus, start + k * beat * 2, thump, 0.05 * pulse)
    tune(bus, CHAPTERS["title"] + 0.6, 0.62, 1.0)
    for name in HEADS:
        if HEADS[name][0]:
            boom(bus, CHAPTERS[name] + 0.15, 0.55)
            rush(bus, CHAPTERS[name] + 0.15, 1.6, 0.28)
            tune(bus, CHAPTERS[name] + 0.5, 0.46, 0.75, 6)
    tune(bus, when("h_higgs", 0.3), 0.60, 0.55, 12, 0.6)
    tune(bus, when("e_may|2", 0.6), 0.74, 0.55, 12, 0.5)
    tune(bus, when("e_credit", -0.3), 0.50, 0.75, 12, 0.5)
    for i, key in enumerate((26, 38, 45, 54, 62, 69, 74)):
        piano(bus, TOTAL - 4.6 + 0.07 * i, key, 0.75, 0.1 * i - 0.3, 0.4)


# ---------------------------------------------------------------- particles and scenes


def particles(bus):
    for name, spot in LIT.items():
        key, at = key_of(name), when(*spot)
        if key:
            put(bus, at, glass(key, 5.0), 0.15 if key > 45 else 0.22, 0.25)
        else:  # no mass, or none known: breath without pitch
            n = int(SR * 2.4)
            t = np.linspace(0, 1, n)
            air = filt(rng.normal(size=(n, 2)), (500, 7000) if name in ("y", "g") else (200, 1500), "bandpass")
            put(bus, at, air * (np.sin(np.pi * t**0.45) ** 2)[:, None], 0.035)
    first = when("p_notes>", 0.25)
    for i, name in enumerate(SINGING):
        put(bus, first + i * NOTE_STEP, glass(key_of(name), 7.0), 0.26 if key_of(name) > 45 else 0.34, 0.5 * math.sin(i))
    for i, name in enumerate(SINGING):  # and once more together
        put(bus, first + (len(SINGING) + 1.0) * NOTE_STEP, glass(key_of(name), 7.0), 0.085, 0.6 * math.sin(i * 1.3))


def places(bus):
    # the collision
    hit = when("o_when|2", 1.0)
    rush(bus, hit, 3.8, 0.75, (120, 3000))
    boom(bus, hit, 1.25, 36, 1.5)
    rush(bus, hit, 2.8, 0.60, (900, 9000), back=True)
    for i in range(168):
        tick(bus, hit + 0.05 + rng.exponential(0.5), rng.uniform(1400, 7000), 0.45, rng.uniform(-0.9, 0.9))
    for i in range(4):
        put(bus, when("o_four", 0.2 + 0.16 * i), glass((74, 78, 81, 86)[i], 4.0), 0.05, 0.4 * (-1) ** i)
    # cathode ray, scattering, the cloud chamber
    t = np.arange(int(SR * (when("m_electron") - when("m_thomson", 1.4)))) / SR
    put(bus, when("m_thomson", 1.4), (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t)) * np.clip(t / 0.6, 0, 1) * np.clip((t[-1] - t) / 0.6, 0, 1), 0.006)
    for _ in range(60):
        tick(bus, when("m_slac|1") + rng.uniform(0, 6.5), rng.uniform(900, 2600), 0.5, rng.uniform(-0.8, 0.8), 45)
    rush(bus, when("m_nucleus|1", 6.6), 5.6, 0.22, (90, 900))
    boom(bus, when("m_nucleus|1", 6.7), 0.4)
    for k in range(40):
        tick(bus, when("f_positron|1") + 2.4 * (k / 40) ** 1.4, 2000 + 30 * k, 0.45, -0.2)
    # the field: a slow swell of water without water
    for a, b in ((when("f_marry"), when("f_dirac")), (when("e_credit"), TOTAL)):
        n = int(SR * (b - a))
        t = np.arange(n) / SR
        put(bus, a, filt(rng.normal(size=(n, 2)), (110, 700), "bandpass") * (0.5 + 0.5 * np.sin(2 * np.pi * t / 5.2))[:, None] * np.clip(np.minimum(t, b - a - t) / 1.5, 0, 1)[:, None], 0.030)
    for spot in ("f_ripple|1", "f_same", "f_same|1"):
        put(bus, when(spot, 0.3), glass(key_of("e") + 24, 4.0), 0.08)
    # dials turning
    for k in range(34):
        tick(bus, when("s_clock|2", 0.2) + 2.0 * k / 34, 1250, 0.35 * math.sin(math.pi * k / 34), 0.0, 120)
    for k in range(150):
        tick(bus, when("s_local", 0.6) + rng.uniform(0, 2.4), rng.choice((1000, 1180, 1330, 1580)), 0.22, rng.uniform(-0.9, 0.9), 120)
    # the tube stretches, then snaps
    a, b = when("g_snap", 0.1), when("g_snap|1", 0.55)
    t = np.arange(int(SR * (b - a))) / SR
    u = t / t[-1]
    put(bus, a, np.sin(2 * np.pi * np.cumsum(70 + 170 * u**2) / SR) * (0.25 + 0.75 * u) * np.minimum(1, t / 0.5) * (1 + 0.5 * np.sin(2 * np.pi * 23 * t)), 0.035)
    boom(bus, b, 0.6, 60, 4)
    rush(bus, b, 0.9, 0.5, (1500, 9000), back=True)
    boom(bus, when("w_beta", 0.3), 0.35, 55, 4)
    for i in range(26):
        tick(bus, when("c_muon", 0.0) + rng.exponential(0.9), rng.uniform(700, 4200), 0.6, rng.uniform(-0.8, 0.2), 50)
    boom(bus, when("c_top|2", 0.4), 0.4, 60, 4)
    boom(bus, when("h_fill", 1.0), 0.9, 36, 1.4)
    rush(bus, when("h_fill", 1.0), 1.4, 0.35)
    boom(bus, when("h_left|1", 0.4), 0.6, 40, 1.6)
    # a thousand of the muon pairs, each a drop whose pitch is its mass
    r = np.random.default_rng(8)
    m = r.permutation(dimuons())[:1500]
    start = when("c_data|1", -0.2)
    for v in m:
        tick(bus, start + r.uniform(0, 6.0) + 1.1, 320 * (v / 2) ** 0.62, 0.60, float(np.clip(np.log(v / 2) / 2.0 - 1, -0.9, 0.9)), 60)
    # the four-lepton collisions, in the order in which they fall on screen
    m = four_leptons()
    m = m[(m > 70) & (m < 181)]
    order = np.random.default_rng(5).permutation(len(m))
    born = next(STARTS[i] for i, s in enumerate(SHOTS) if s[0] == "h_data")
    for rank, i in enumerate(order):
        k = STEPS[int((m[i] - 70) / 111 * 21) % 7] + 12 * (int((m[i] - 70) / 111 * 21) // 7)
        x = glass(62 + k, 5.0)[: int(SR * 0.9)] * np.linspace(1, 0, int(SR * 0.9)) ** 2
        put(bus, born + 0.8 + rank * 0.047 + 0.75, x, 0.048, (m[i] - 125) / 60)
    put(bus, when("h_data|2", 0.2), glass(key_of("H"), 5.0), 0.12)
    put(bus, when("h_data|2", 0.2), glass(key_of("H") - 24, 5.0), 0.14)
    # matter and antimatter
    for k in range(260):
        tick(bus, when("x_anti|1", 0.0) + r.uniform(0.2, 3.6), r.uniform(1500, 6000), 0.25, r.uniform(-0.9, 0.9), 40)
    for i in range(19):
        tick(bus, when("x_numbers", -0.2) + 0.11 * i + 0.2, 900 + 40 * i, 0.5, (i % 7 - 3) / 4, 90)
    # the return, and the field ringing once
    for i in range(4):
        put(bus, when("e_four", 0.18 * i), glass((74, 78, 81, 86)[i], 4.0), 0.06, 0.4 * (-1) ** i)
    at = when("e_may|2", 0.8)
    boom(bus, at, 0.9, 36, 1.2)
    for k, g in ((0, 0.20), (-12, 0.14), (-24, 0.16), (-36, 0.16)):
        put(bus, at, glass(key_of("H") + k, 9.0), g)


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
    particles(notes)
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

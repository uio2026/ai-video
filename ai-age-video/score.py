"""The score and the mix, synthesized with NumPy and SciPy.

Three movements follow the film: warm pads and bell-like plucks for the history, a soft pulse and quicker
arpeggios for the boom, open fifths for the future, resolving at the close. Each chapter card gets a swell,
every change of picture a breath of air. The music ducks under the narration.
"""

import os
import subprocess as sp
from pathlib import Path

import numpy as np
from scipy.signal import butter, oaconvolve, sosfilt

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, LINES
from timeline import CUES, STARTS, TOTAL

SR = 48000
N_ = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lowpass(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def highpass(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


# ---------------------------------------------------------------- the plan: (start, chords, pluck step, pulse)
T = {k: v for k, v in STARTS.items()}
HIST = [[50, 57, 62, 65, 69], [46, 53, 58, 62, 65], [43, 50, 55, 58, 62], [45, 52, 57, 61, 64]]   # Dm  Bb  Gm  A
BOOM = [[41, 48, 53, 57, 60, 64], [50, 57, 62, 65, 69], [46, 53, 58, 62, 65], [48, 55, 60, 64, 67]]  # Fmaj7 Dm Bb C
NEXT = [[43, 50, 57, 62, 66], [40, 47, 55, 59, 62], [48, 55, 60, 64, 71], [50, 57, 62, 66, 69]]   # G(add9) Em C(maj7) D
COLD = [[50, 57, 62, 64, 69], [43, 50, 57, 62, 64]]
END = [[43, 50, 55, 59, 62, 67]]
SECTIONS = [
    (0.0, COLD, 1.5, 0), (T["title"], HIST, 1.2, 0), (T["rules"], HIST, 1.0, 0), (T["learning"], HIST, 0.75, 0),
    (T["talk"], BOOM, 0.6, 1), (T["scale"], BOOM, 0.3, 1), (T["media"], BOOM, 0.45, 1), (T["agents"], BOOM, 0.3, 1),
    (T["money"], BOOM, 0.3, 1), (T["everyday"], BOOM, 0.6, 0),
    (T["next"], NEXT, 1.2, 0), (T["science"], NEXT, 0.9, 0), (T["school"], NEXT, 0.9, 0), (T["risk"], NEXT, 1.5, 0),
    (T["rulesai"], NEXT, 1.0, 0), (T["futures"], NEXT, 0.8, 0), (T["close"], END, 2.0, 0),
]
WINTERS = []  # spans with sparse, glassy music
for spot in ("r_winter", "r_break|2"):
    from timeline import when

    WINTERS.append((when(spot) - 0.5, when(spot) + (12 if spot == "r_winter" else 5)))
CHORD_LEN = 7.5


def chord_track():
    """(start, end, notes, section) for every chord."""
    out = []
    for i, (a, chords, step, pulse) in enumerate(SECTIONS):
        b = SECTIONS[i + 1][0] if i + 1 < len(SECTIONS) else TOTAL + 1
        t, j = a, 0
        while t < b - 0.5:
            e = min(b, t + CHORD_LEN)
            if b - e < 3.0:
                e = b
            out.append((t, e, chords[j % len(chords)], i))
            t, j = e, j + 1
    return out


def in_winter(t):
    return any(a <= t <= b for a, b in WINTERS)


# ---------------------------------------------------------------- instruments


def pad(n_len, notes, bright):
    t = np.arange(n_len) / SR
    y = np.zeros(n_len)
    for m in notes:
        f = hz(m)
        for d in (-0.07, 0.0, 0.07):
            ph = rng.random() * 6.28
            vib = 0.0015 * np.sin(2 * np.pi * (0.15 + rng.random() * 0.2) * t + ph)
            for k in range(1, 7):
                if f * k > 6000:
                    break
                y += np.sin(2 * np.pi * f * k * (1 + d / 100) * t * (1 + vib) + ph * k) * (1 / k ** (1.6 - 0.4 * bright))
    return y / (len(notes) * 3)


def bell(f, dur=2.4, index=1.6, ratio=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.exp(-t * 2.4) * np.minimum(1, t / 0.004)
    mod = np.sin(2 * np.pi * f * ratio * t) * index * np.exp(-t * 3.5)
    tone = np.sin(2 * np.pi * f * t + mod) + 0.25 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 4)
    return tone * env


def thump(dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 46 + 60 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * np.minimum(1, t / 0.003)


def air(dur, up=True):
    n = int(dur * SR)
    noise = highpass(lowpass(rng.normal(0, 1, n), 7000), 900)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    if up:
        env *= np.linspace(0.4, 1, n)
    return noise * env


def place(track, x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    if i >= track.shape[1] or len(x) == 0:
        return
    j = min(track.shape[1], i + len(x))
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    track[0, i:j] += x[: j - i] * gain * l
    track[1, i:j] += x[: j - i] * gain * r


# ---------------------------------------------------------------- compose


def compose():
    music = np.zeros((2, N_))
    chords = chord_track()
    # pads, with long crossfades
    for a, b, notes, si in chords:
        fade = 2.5
        n = int((b - a + 2 * fade) * SR)
        bright = 0.9 if SECTIONS[si][3] else 0.4
        y = pad(n, notes, bright)
        env = np.ones(n)
        k = int(fade * SR)
        env[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        env[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
        y = lowpass(y * env, 1800 + 1600 * bright)
        g = 0.20 * (0.45 if in_winter((a + b) / 2) else 1.0)
        place(music, y, a - fade, g, -0.25)
        place(music, np.roll(y, 900), a - fade, g, 0.25)
        # a bass note under each chord
        tb = np.arange(n) / SR
        bass = np.sin(2 * np.pi * hz(notes[0] - 12) * tb) * env * 0.6 + np.sin(2 * np.pi * hz(notes[0]) * tb) * env * 0.15
        place(music, bass, a - fade, 0.10)
    # plucks: a slowly wandering arpeggio over the chord
    for a, b, notes, si in chords:
        step = SECTIONS[si][2]
        t = a + 0.2
        seq = notes[1:] + [notes[2] + 12, notes[3] + 12]
        j = 0
        while t < b - 0.1:
            winter = in_winter(t)
            if winter and rng.random() < 0.55:
                t += step * 2
                continue
            m = seq[(j * 3 + (j // 4)) % len(seq)] + (12 if winter else 0)
            vel = 0.55 + 0.45 * rng.random()
            place(music, bell(hz(m), 2.6 if step > 0.5 else 1.6, 1.2 if not winter else 0.5, 2.0 if not winter else 3.5),
                  t + rng.normal(0, 0.008), 0.055 * vel, rng.uniform(-0.6, 0.6))
            t += step
            j += 1
    # a soft pulse in the boom
    for i, (a, _, step, pulse) in enumerate(SECTIONS):
        if not pulse:
            continue
        b = SECTIONS[i + 1][0]
        beat = 0.6
        t = a + 0.05
        k = 0
        while t < b - 0.3:
            place(music, thump(), t, 0.16 if k % 4 == 0 else 0.09)
            if k % 2 == 1:
                tick = highpass(rng.normal(0, 1, int(0.05 * SR)), 6000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80)
                place(music, tick, t, 0.018, 0.3)
            t += beat
            k += 1
    # a swell into every chapter card, and a low bell on it
    for line, key, num, *_ in CHAPTERS:
        if key in ("open",):
            continue
        t = STARTS[key]
        place(music, air(2.6), t - 2.2, 0.05)
        place(music, bell(hz(38), 5.0, 0.8, 1.5), t, 0.16)
        place(music, bell(hz(62), 4.0, 0.6, 2.0), t + 0.05, 0.05, 0.3)
    # a breath of air for every change of picture
    from film import STARTS as SHOT_STARTS

    for t in SHOT_STARTS[1:]:
        place(music, air(1.4, False), t - 0.2, 0.018, rng.uniform(-0.5, 0.5))
    # the last chord rings out
    place(music, bell(hz(55), 8.0, 0.7, 2.0), TOTAL - 9, 0.08)
    place(music, bell(hz(67), 8.0, 0.5, 2.0), TOTAL - 8.6, 0.05, 0.3)
    return music


def reverb(x, seconds=3.2, wet=0.28):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(x)
    for c in range(2):
        ir = rng.normal(0, 1, n) * np.exp(-t * 6.9 / seconds)
        ir = lowpass(ir, 5000)
        ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        ir /= np.sqrt((ir ** 2).sum())
        out[c] = oaconvolve(x[c], ir)[: x.shape[1]]
    return x * (1 - wet) + out * wet * 1.6


def voice():
    from voice import samples

    v = np.zeros(N_)
    for line, t in zip(LINES, CUES):
        a, _ = samples(line)
        i = int(round(t * SR))
        v[i:i + len(a)] += a
    peak = np.percentile(np.abs(v[v != 0]), 99.9)
    return v / peak * 0.62


def duck(v):
    env = np.abs(v)
    env = lowpass(env, 3.0, 1)
    env = np.clip(env / (env.max() * 0.18), 0, 1)
    # hold the dip through short pauses between phrases
    k = int(0.35 * SR)
    pad_ = np.pad(env, (k, k), mode="edge")
    from scipy.ndimage import maximum_filter1d

    env = maximum_filter1d(pad_, 2 * k + 1)[k:-k]
    env = lowpass(env, 1.2, 1)
    return 1 - 0.62 * np.clip(env, 0, 1)


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    data = (x.T * 32767).astype("<i2").tobytes()
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", str(x.shape[0]), "-i", "-", path], input=data, check=True)


def main():
    Path("out").mkdir(exist_ok=True)
    music = reverb(compose())
    v = voice()
    write_wav("build/voice_raw.wav", v[None, :])
    music *= duck(v)[None, :]
    vs = np.stack([v, v])
    mix = music * 0.9 + vs
    # fade in and out with the picture
    n = mix.shape[1]
    t = np.arange(n) / SR
    mix *= np.clip(t / 1.5, 0, 1) * np.clip((TOTAL - t) / 3.0, 0, 1)
    mix = mix[:, : int(round(TOTAL * SR))]
    # loudness to about -16 LUFS, peaks kept under -1 dBFS by a gentle soft clip
    write_wav("build/mix_raw.wav", mix * 0.5)
    log = sp.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(log[log.rindex("Integrated loudness:"):].split("I:")[1].split("LUFS")[0])
    gain = 10 ** ((-16.0 - lufs) / 20) * 0.5
    mix = mix * gain
    mix = np.tanh(mix / 0.89) * 0.89
    write_wav("out/mix.wav", mix)
    print(f"mix: {mix.shape[1] / SR:.1f} s, measured {lufs:.1f} LUFS before gain, peak {np.abs(mix).max():.3f}")


if __name__ == "__main__":
    main()

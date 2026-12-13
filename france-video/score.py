"""The soundtrack: an original waltz for accordion, guitar, piano and bass, plus place sounds and voice."""

import json
import os
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
from plan import LINES
from timeline import BAR, BEAT, CHAPTER_LIST, CUES, SHOT_LIST, SIGN_LIST, TOTAL
from voice import load

SR = 48000
N = round(TOTAL * SR)
rng = np.random.default_rng(1871)
PIANO = Path("../euphoria-video/assets/piano")


def filt(x, f, kind="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def freq(key):
    return 440 * 2 ** ((key - 69) / 12)


def put(bus, at, x, gain, pan=0.0):
    i = round(at * SR)
    if i < 0 or i >= N:
        return
    x = x[: N - i]
    if x.ndim == 1:
        x = x[:, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])
    bus[i : i + len(x)] += (x * gain).astype("f4")


# ---------------------------------------------------------------- instruments


@lru_cache(None)
def piano_note(key, soft):
    ref = round(key / 3) * 3
    name = ["C", "D#", "F#", "A"][ref % 12 // 3] + str(ref // 12 - 1)
    rate, s = wavfile.read(PIANO / f"{name}v{6 if soft else 10}.wav")
    s = s[: rate * 7].astype("f4") / 32768
    s = s[max(0, np.argmax(abs(s).max(1) > 0.001) - 120) :]
    t = np.arange(int(SR * 5)) / SR * rate * 2 ** ((key - ref) / 12)
    x = np.stack([np.interp(t, np.arange(len(s)), c, right=0) for c in s.T], 1)
    return x / x[: SR // 2].std()


def piano(bus, at, key, beats, gain, soft=True):
    x = piano_note(key, soft).copy()
    t = np.arange(len(x)) / SR
    x *= np.exp(-np.maximum(0, t - beats * BEAT) * 5)[:, None]
    put(bus, at + rng.normal(0, 0.006), x, gain * 0.030)


@lru_cache(None)
def string(key, bright, ring):
    """A plucked string: noise circulating in a tuned, gently damped delay line."""
    over = 2
    period = SR * over / freq(key)
    n = int(period - 0.5)
    part = period - 0.5 - n
    burst = np.random.default_rng(key).uniform(-1, 1, n)
    burst = signal.lfilter([bright], [1, bright - 1], burst)
    pick = max(1, int(n * 0.18))
    burst = burst - np.roll(burst, pick)
    x = np.zeros(int(SR * over * ring))
    x[:n] = burst
    loss = 0.001 ** (1 / (freq(key) * ring * 1.15))
    a = np.zeros(n + 3)
    a[0] = 1
    a[n] -= loss * 0.5 * (1 - part)
    a[n + 1] -= loss * (0.5 * (1 - part) + 0.5 * part)
    a[n + 2] -= loss * 0.5 * part
    y = signal.resample_poly(signal.lfilter([1], a, x), 1, over)
    body = signal.sosfilt(signal.butter(2, [95, 230], "bandpass", fs=SR, output="sos"), y)
    y = y + body * 0.9
    return (y / np.abs(y).max()).astype("f4")


def guitar(bus, at, key, beats, gain, pan=0.28, bright=0.55):
    x = string(key, bright, 2.6).copy()
    t = np.arange(len(x)) / SR
    x *= np.exp(-np.maximum(0, t - beats * BEAT) * 26)
    put(bus, at + rng.normal(0, 0.005), x, gain * 0.16, pan)


def bass(bus, at, key, beats, gain):
    x = filt(string(key, 0.22, 2.0), 900)
    t = np.arange(len(x)) / SR
    tone = np.sin(2 * np.pi * freq(key) * t) * np.exp(-t * 2.6) * 0.55
    x = (x / np.abs(x).max() + tone) * np.exp(-np.maximum(0, t - beats * BEAT) * 18)
    put(bus, at, x, gain * 0.24, -0.06)


REED = np.array([1, 0.72, 0.62, 0.40, 0.34, 0.20, 0.17, 0.11, 0.09, 0.06, 0.05, 0.035, 0.03, 0.02])


def accordion(bus, at, key, beats, gain, pan=-0.22):
    """Three reeds, two of them slightly off pitch, under a breathing bellows."""
    n = int(SR * (beats * BEAT + 0.10))
    t = np.arange(n) / SR
    x = np.zeros((n, 2))
    for cents, level, side in ((0, 1.0, 0.0), (13, 0.62, 0.5), (-11, 0.58, -0.5), (-1200, 0.22, 0)):
        f = freq(key) * 2 ** (cents / 1200)
        k = np.arange(1, len(REED) + 1)
        k = k[k * f < 9000]
        phase = 2 * np.pi * f * t + 0.012 * np.sin(2 * np.pi * 4.6 * t) * f / 100
        y = sum(REED[j - 1] * np.sin(j * phase + j * 1.7 + cents) for j in k)
        x += (y * level)[:, None] * np.array([1 - side * 0.5, 1 + side * 0.5])
    swell = np.minimum(1, t / 0.045) * np.clip((n / SR - t) / 0.075, 0, 1)
    swell *= 0.86 + 0.14 * np.sin(np.pi * np.minimum(1, t / (beats * BEAT)))
    x = filt(x * swell[:, None], 4200, order=1)
    put(bus, at + rng.normal(0, 0.005), x * np.array([1 - pan, 1 + pan]), gain * 0.018)


def brush(bus, at, gain, long=False):
    t = np.arange(int(SR * (0.34 if long else 0.13))) / SR
    x = filt(rng.normal(size=len(t)), [2600, 9500], "bandpass")
    x *= np.minimum(1, t / 0.012) * np.exp(-t * (11 if long else 34))
    put(bus, at, x, gain * 0.05, 0.12)


def bell(bus, at, key, gain, pan=0.0, length=3.2):
    t = np.arange(int(SR * length)) / SR
    x = sum(
        a * np.sin(2 * np.pi * freq(key) * r * t) * np.exp(-t * d)
        for r, a, d in ((1, 1, 1.7), (2.005, 0.5, 2.6), (2.99, 0.28, 4.0), (4.2, 0.16, 6.5), (5.4, 0.08, 9))
    )
    put(bus, at, x * np.minimum(1, t / 0.002), gain * 0.05, pan)


# ---------------------------------------------------------------- the tune
# Each bar: chord name, then melody as (beats, key). Verse in A minor, refrain in C.

CHORDS = {
    "Am": (45, 57, 60, 64), "Dm": (38, 57, 62, 65), "E7": (40, 56, 59, 62), "F": (41, 57, 60, 65),
    "C": (48, 55, 60, 64), "G7": (43, 55, 59, 65), "Em": (40, 55, 59, 64), "C6": (48, 57, 60, 64),
}
VERSE = [
    ("Am", [(1, 76), (1, 81), (1, 83)]), ("Am", [(2, 84), (1, 83)]),
    ("Dm", [(1, 81), (1, 77), (1, 74)]), ("Dm", [(2, 81), (1, 79)]),
    ("E7", [(1, 80), (1, 83), (1, 86)]), ("E7", [(2, 88), (1, 86)]),
    ("Am", [(1, 84), (0.5, 83), (0.5, 81), (1, 76)]), ("Am", [(3, 81)]),
    ("F", [(1, 81), (1, 84), (1, 89)]), ("F", [(2, 88), (1, 86)]),
    ("C", [(1, 88), (1, 79), (1, 84)]), ("C", [(2, 84), (1, 83)]),
    ("Dm", [(1, 81), (1, 86), (1, 89)]), ("E7", [(1.5, 88), (0.5, 86), (1, 83)]),
    ("Am", [(1, 84), (1, 81), (1, 76)]), ("Am", [(3, 81)]),
]
REFRAIN = [
    ("C", [(1, 79), (0.5, 76), (0.5, 77), (1, 79)]), ("C", [(2, 84), (1, 81)]),
    ("Am", [(1, 84), (0.5, 83), (0.5, 81), (1, 76)]), ("Am", [(3, 81)]),
    ("Dm", [(1, 77), (1, 81), (1, 86)]), ("G7", [(1, 89), (1, 86), (1, 83)]),
    ("C", [(2, 88), (1, 84)]), ("C", [(3, 79)]),
    ("F", [(1, 81), (1, 84), (1, 81)]), ("G7", [(1, 83), (1, 86), (1, 83)]),
    ("Em", [(1, 79), (1, 83), (1, 88)]), ("Am", [(3, 84)]),
    ("Dm", [(1, 86), (0.5, 84), (0.5, 81), (1, 77)]), ("G7", [(1, 83), (0.5, 81), (0.5, 79), (1, 77)]),
    ("C", [(1, 76), (1, 79), (1, 84)]), ("C6", [(3, 84)]),
]

# chapter: tune, melody instrument, octave, accompaniment, level
STYLE = {
    "open": (VERSE, "piano", 0, "bare", 0.9),
    "route": (REFRAIN, "accordion", 0, "full", 1.0),
    "prepare": (VERSE, "guitar", -12, "light", 1.25),
    "paris": (VERSE + REFRAIN, "accordion", -12, "full", 1.0),
    "leg1": (REFRAIN[8:], "accordion", 0, "full", 1.0),
    "strasbourg": (VERSE, "piano", 0, "light", 0.95),
    "leg2": (REFRAIN[4:], "accordion", 0, "full", 1.0),
    "lyon": (REFRAIN + VERSE, "guitar", -12, "full", 1.0),
    "leg3": (REFRAIN[8:], "accordion", 0, "full", 1.0),
    "avignon": (VERSE, "piano", -12, "bare", 1.0),
    "leg4": (REFRAIN[12:], "accordion", 0, "full", 1.0),
    "nice": (REFRAIN, "accordion", 0, "full", 1.05),
    "more": (VERSE[8:], "piano", 0, "light", 0.95),
    "close": (REFRAIN, "accordion", 0, "full", 1.0),
}


def compose(bus):
    starts = [t for _, t in CHAPTER_LIST] + [TOTAL]
    title = next(s["t0"] for s in SIGN_LIST if s.get("title"))
    for (name, t0), t1 in zip(CHAPTER_LIST, starts[1:]):
        tune, lead, octave, style, level = STYLE[name]
        bars = round((t1 - t0) / BAR)
        for b in range(bars):
            at = t0 + b * BAR
            last = name == "close" and b >= bars - 2
            chord, melody = ("C6", [(3, 84)]) if last else tune[b % len(tune)]
            play, hand = style, lead
            if name == "open" and at > title - BAR * 0.6:  # the band enters under the title
                play, hand = "full", "accordion"
                chord, melody = REFRAIN[b % 4 + 12]
            if last and b == bars - 1:
                continue
            root, *upper = CHORDS[chord]
            if last:
                for k, key in enumerate((36, 48, 55, 60, 64, 69, 72, 76)):
                    piano(bus, at + k * 0.045, key, 6, 0.75)
                    guitar(bus, at + k * 0.05, key, 6, 0.4)
                for key in (60, 64, 67, 72):
                    accordion(bus, at, key, 4.6, 0.5)
                bass(bus, at, 36, 6, 1.0)
                continue
            if b == bars - 1 and name not in ("open", "close"):  # breathe before the next place
                melody = [(2.6, melody[0][1])]
            x = at
            for beats, key in melody:
                key += octave
                if hand == "accordion":
                    accordion(bus, x, key, beats * 0.95, 0.92 * level)
                    if style == "full" and beats >= 2:
                        accordion(bus, x, key - (4 if key % 12 in (4, 9, 11) else 5), beats * 0.95, 0.42 * level)
                elif hand == "piano":
                    piano(bus, x, key, beats + 0.6, 0.95 * level)
                    if beats >= 2:
                        piano(bus, x, key - 12, beats + 0.6, 0.45 * level)
                else:
                    guitar(bus, x, key + 12, beats + 0.5, 0.82 * level, 0.10, 0.72)
                x += beats * BEAT
            if play == "bare":
                for k, key in enumerate((root, upper[0], upper[2])):
                    piano(bus, at + k * BEAT, key, 3.4 - k, 0.62 if k else 0.78)
            else:
                low = root if b % 2 == 0 else root + (7 if root < 43 else -5)
                bass(bus, at, low, 1.5, 0.95 if play == "full" else 0.7)
                for k in (1, 2):
                    for j, key in enumerate(upper):
                        beats = 0.34 if play == "full" else 0.95
                        guitar(bus, at + k * BEAT + j * 0.009, key, beats, 0.46 if play == "full" else 0.38)
                if play == "full":
                    brush(bus, at, 0.7, True), brush(bus, at + BEAT, 0.9), brush(bus, at + 2 * BEAT, 0.8)
                elif b % 2 == 0:
                    for j, key in enumerate(upper):
                        piano(bus, at + j * 0.012, key, 2.5, 0.26)


def places(bus):
    """Quiet location sound: shore, cicadas, bells, a passing train and the click of each sign."""

    def span(src):
        return [(s["t0"], s["t1"]) for s in SHOT_LIST if s["src"] in src]

    def bed(a, b, x, gain):
        n = len(x)
        x *= np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (SR * 0.7))[:, None]
        put(bus, a, x, gain)

    def stretch(names):
        got = span(names)
        return min(a for a, _ in got) - 0.2, max(b for _, b in got) + 0.2

    def sea(a, b, gain):
        n = int((b - a) * SR)
        t = np.arange(n) / SR
        x = np.stack([filt(rng.normal(size=n), [180, 2600], "bandpass") for _ in range(2)], 1)
        wave = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 5.3 - 1.2)) ** 2
        bed(a, b, x * wave[:, None], gain)

    a, b = stretch(("antheor", "esterel", "nice"))
    sea(a, b, 0.045)
    a, b = stretch(("villefranche", "v_monaco", "menton"))
    sea(a, b, 0.045)
    a, b = stretch(("gordes", "gordes_lane", "lavender"))
    n = int((b - a) * SR)
    t = np.arange(n) / SR
    rattle = (0.5 + 0.5 * signal.sawtooth(2 * np.pi * 16.5 * t, 0.25)) ** 2
    rise = 0.55 + 0.45 * np.sin(2 * np.pi * t / 3.7) ** 2
    cicada = np.stack(
        [filt(rng.normal(size=n), [4300 + 500 * k, 6700 + 500 * k], "bandpass") for k in (0, 1)], 1
    )
    bed(a, b, cicada * (rattle * rise)[:, None], 0.020)
    a, _ = span(("v_strasbourg",))[0]
    for k in range(3):
        bell(bus, a + 0.3 + k * BAR, 57, 0.55, -0.3, 5)
        bell(bus, a + 0.3 + k * BAR, 45, 0.40, -0.3, 5)
    s = next(s for s in SHOT_LIST if s["src"] == "v_tgv")
    raw = sp.check_output(
        ["ffmpeg", "-v", "error", "-ss", str(s["at"]), "-t", str(s["t1"] - s["t0"]), "-i",
         "build/clips/v_tgv.mkv", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    )
    x = np.frombuffer(raw, "f4").reshape(-1, 2).copy()
    x = filt(x, 90, "highpass")
    bed(s["t0"], s["t1"], x / (np.abs(x).max() + 1e-9), 0.17)
    for q in SIGN_LIST:
        t = np.arange(int(SR * 0.25)) / SR
        tick = np.sin(2 * np.pi * 1860 * t) * np.exp(-t * 60) + 0.5 * np.sin(2 * np.pi * 3390 * t) * np.exp(-t * 95)
        put(bus, q["t0"] + 0.10, tick, 0.030, 0.4 if q.get("side") == "right" else -0.4)


def room(x, wet):
    t = np.arange(int(SR * 1.9)) / SR
    y = x.copy()
    for ch in range(2):
        tail = filt(np.random.default_rng(ch + 5).normal(size=len(t)), [260, 5200], "bandpass")
        tail *= np.exp(-t * 3.6) * np.minimum(1, t / 0.018)
        tail /= np.linalg.norm(tail)
        y[:, ch] += wet * signal.fftconvolve(x[:, ch], tail)[:N].astype("f4")
    return y


def main():
    music, scene, voice = [np.zeros((N, 2), "f4") for _ in range(3)]
    compose(music)
    places(scene)
    music = filt(room(music, 0.30), 45, "highpass")
    for t, (en, *_) in zip(CUES, LINES):
        x = filt(load(en), 85, "highpass")
        x = x / np.sqrt(np.mean(x[abs(x) > 0.01] ** 2)) * 0.125
        put(voice, t, np.tanh(x * 1.5) / 1.5, 1.414)
    # Bring the band down under the voice and let it back up in the gaps.
    level = signal.fftconvolve(abs(voice[:, 0]), np.ones(SR // 20) / (SR // 20), mode="same")
    talk = (level > 0.006).astype("f4")
    hold = np.ones(int(SR * 0.35))
    talk = (signal.fftconvolve(talk, hold, mode="same") > 0.5).astype("f4")
    ramp = np.hanning(int(SR * 0.45))
    talk = signal.fftconvolve(talk, ramp / ramp.sum(), mode="same")
    music *= (1.0 - 0.84 * np.clip(talk, 0, 1))[:, None]
    body = music[round(CHAPTER_LIST[1][1] * SR) :]
    music *= 0.115 / np.sqrt(np.mean(body**2)) * 0.58
    music = 0.5 * np.tanh(music / 0.5)  # round off plucked peaks
    total = music + scene + voice
    fade = np.clip((TOTAL - np.arange(N) / SR) / 1.8, 0, 1) ** 0.8
    total *= fade[:, None]
    for name, x in (("mix", total), ("music", music + scene), ("voice", voice)):
        wavfile.write(f"build/{name}_raw.wav", SR, x.astype("f4"))
    # Two-pass loudness to -16 LUFS with a -1.5 dB true-peak ceiling.
    aim = "loudnorm=I=-16:TP=-1.5:LRA=11"
    limit = "alimiter=limit=0.70:attack=4:release=60:level=false,"
    aim = limit + aim
    log = sp.run(
        ["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", aim + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    m = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    aim += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    aim += f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/mix_raw.wav", "-af", aim, "-ar", str(SR),
            "-c:a", "pcm_s24le", "out/waltz_mix.wav"], check=True)
    print("loudness before", m["input_i"], "LUFS")


if __name__ == "__main__":
    main()

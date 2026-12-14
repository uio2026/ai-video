"""The soundtrack: an original score for koto, shakuhachi, biwa, drums and strings, all synthesized,
with the sounds of the scenes, the cuckoo and the voice."""

import json
import os
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
from film import SONG
from script import LINES
from timeline import CHAPTER_LIST, CUES, MARK_LIST, SHOT_LIST, TOTAL, when
from voice import load, spoken

SR = 48000
N = round(TOTAL * SR)
rng = np.random.default_rng(1582)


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
def string(key, bright, ring, pick=0.11, buzz=0.0):
    """A plucked string: noise circulating in a tuned, gently damped delay line."""
    over = 2
    period = SR * over / freq(key)
    n = int(period - 0.5)
    part = period - 0.5 - n
    burst = np.random.default_rng(key).uniform(-1, 1, n)
    burst = signal.lfilter([bright], [1, bright - 1], burst)
    burst = burst - np.roll(burst, max(1, int(n * pick)))
    x = np.zeros(int(SR * over * ring))
    x[:n] = burst
    loss = 0.001 ** (1 / (freq(key) * ring * 1.1))
    a = np.zeros(n + 3)
    a[0] = 1
    a[n] -= loss * 0.5 * (1 - part)
    a[n + 1] -= loss * 0.5
    a[n + 2] -= loss * 0.5 * part
    y = signal.resample_poly(signal.lfilter([1], a, x), 1, over)
    y /= np.abs(y).max()
    if buzz:  # the rattle of a string against the biwa's broad frets
        y = y + buzz * filt(np.tanh(y * 7) - y, 1400, "highpass")
    box = filt(y, [160, 420], "bandpass") * 0.7
    return ((y + box) / np.abs(y + box).max()).astype("f4")


def koto(bus, at, key, gain, pan=-0.2, bend=0.0):
    x = string(key, 0.62, 3.4, 0.07).copy()
    if bend:  # press the string behind the bridge: the note rises after it is plucked
        t = np.arange(len(x)) / SR
        up = 2 ** (bend / 12 * np.clip((t - 0.16) / 0.22, 0, 1))
        x = np.interp(np.cumsum(up), np.arange(len(x)), x, right=0)
    put(bus, at + rng.normal(0, 0.004), x, gain * 0.17, pan)


def biwa(bus, at, key, gain, pan=0.15):
    x = string(key, 0.85, 1.9, 0.05, 0.5)
    t = np.arange(int(SR * 0.05)) / SR
    slap = filt(rng.normal(size=len(t)), [500, 3800], "bandpass") * np.exp(-t * 120)
    put(bus, at, slap, gain * 0.10, pan)
    put(bus, at, x, gain * 0.15, pan)


def flute(bus, at, key, length, gain, slide=0.0, pan=0.18):
    """Shakuhachi: a breathy tone that scoops up to pitch, then opens into a slow shake."""
    n = int(SR * (length + 0.35))
    t = np.arange(n) / SR
    shake = np.clip((t - length * 0.35) / (length * 0.5), 0, 1)
    cents = -70 * np.exp(-t * 9) + slide * 100 * np.clip((t - length * 0.6) / (length * 0.3), 0, 1)
    cents = cents + 26 * shake * np.sin(2 * np.pi * (4.2 + 0.8 * shake) * t)
    phase = 2 * np.pi * np.cumsum(freq(key) * 2 ** (cents / 1200)) / SR
    push = np.minimum(1, t / 0.13) * np.clip((length + 0.35 - t) / 0.42, 0, 1) * (0.72 + 0.28 * np.sin(np.pi * np.minimum(1, t / length)))
    push *= 1 + 0.16 * shake * np.sin(2 * np.pi * 4.6 * t)
    x = np.sin(phase) + 0.34 * push * np.sin(2 * phase + 0.4) + 0.20 * push**2 * np.sin(3 * phase + 1) + 0.05 * np.sin(4 * phase)
    f = freq(key)
    air = filt(rng.normal(size=n), [f * 0.92, min(f * 1.1, 9000)], "bandpass") * 1.3 + filt(rng.normal(size=n), [1800, 6200], "bandpass") * 0.10
    puff = filt(rng.normal(size=n), [500, 2800], "bandpass") * np.exp(-t * 26) * 0.5
    put(bus, at, filt((x * 0.8 + air) * push + puff, 5200), gain * 0.060, pan)


def drum(bus, at, gain, size=1.0, pan=0.0):
    """Taiko: a falling low tone, the skin's overtones and the stick."""
    t = np.arange(int(SR * 1.9)) / SR
    f = 54 / size
    phase = 2 * np.pi * (f * t + 26 / size * (1 - np.exp(-t * 26)) / 26)
    x = np.sin(phase) * np.exp(-t * 3.0 * size) + 0.45 * np.sin(phase * 1.59) * np.exp(-t * 7.5) + 0.22 * np.sin(phase * 2.14) * np.exp(-t * 11)
    stick = filt(rng.normal(size=len(t)), [140, 1700], "bandpass") * np.exp(-t * 58) * 0.9
    put(bus, at, np.tanh((x + stick) * 1.2), gain * 0.19, pan)


def wood(bus, at, gain, f=1150, pan=0.1):
    """Hyoshigi: two blocks of hard wood."""
    t = np.arange(int(SR * 0.30)) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 34) + 0.6 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t * 60)
    x += filt(rng.normal(size=len(t)), 2500, "highpass") * np.exp(-t * 300)
    put(bus, at, x, gain * 0.10, pan)


def bell(bus, at, gain, f=98.0, pan=0.0, length=9.0):
    """A temple bell with its slow beat."""
    t = np.arange(int(SR * length)) / SR
    x = 0
    for r, a, d in ((0.5, 0.8, 0.30), (1, 1, 0.42), (1.006, 0.8, 0.42), (1.71, 0.55, 0.9), (2.36, 0.5, 1.2), (2.38, 0.3, 1.2), (3.7, 0.3, 2.4), (5.1, 0.2, 4)):
        x = x + a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * d)
    strike = filt(rng.normal(size=len(t)), [90, 900], "bandpass") * np.exp(-t * 30) * 1.4
    put(bus, at, (x + strike) * np.minimum(1, t / 0.004), gain * 0.10, pan)


def strings(bus, at, keys, length, gain, dark=1300):
    """A soft bed of bowed strings."""
    n = int(SR * (length + 1.6))
    t = np.arange(n) / SR
    x = np.zeros((n, 2))
    for key in keys:
        for side in (-1, 0, 1):
            f = freq(key) * 2 ** (side * 5 / 1200)
            drift = 0.0022 * np.sin(2 * np.pi * (0.21 + 0.07 * side) * t + key)
            saw = signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + drift)) / SR + key + side)
            x += saw[:, None] * np.array([1 - side * 0.45, 1 + side * 0.45])
    x = filt(filt(x, dark), dark * 1.6, order=1)
    swell = np.minimum(1, t / 1.5) * np.clip((length + 1.6 - t) / 1.6, 0, 1)
    put(bus, at, x * (np.sin(swell * np.pi / 2) ** 2)[:, None], gain * 0.012 / len(keys) ** 0.5)


def cuckoo(bus, at, gain, pan=0.0, far=False):
    """The hototogisu: short notes climbing and falling, in the rhythm the old verses heard as words."""
    tones = (2350, 2750, 3150, 2780, 2560, 2300) * 2
    for (a, d), f in zip(SONG, tones):
        t = np.arange(int(SR * (d + 0.03))) / SR
        u = np.clip(t / d, 0, 1)
        sweep = f * (0.86 + 0.16 * np.sin(np.pi * np.minimum(1, u * 1.25)) - 0.05 * u)
        phase = 2 * np.pi * np.cumsum(sweep) / SR
        x = np.sin(phase) + 0.30 * np.sin(2 * phase) + 0.12 * np.sin(3 * phase) + 0.30 * np.sin(0.5 * phase)
        x *= np.sin(np.pi * np.clip(t / (d + 0.02), 0, 1)) ** 0.7 * (1 + 0.25 * np.sin(2 * np.pi * 92 * t))
        put(bus, at + a, filt(x, 2600 if far else 7500), gain * 0.045, pan)


# ---------------------------------------------------------------- the music
# Each ruler has a scale, a tempo and a tune. All three grow from the same three notes,
# heard first under the three verses.

IN = [0, 1, 5, 7, 8]  # miyako-bushi: dark, for Nobunaga
YO = [0, 2, 5, 7, 9]  # yo: open, for Hideyoshi
RITSU = [0, 2, 5, 7, 10]  # ritsu: grave, for Ieyasu


def tone(root, scale, step):
    return root + 12 * (step // 5) + scale[step % 5]


TUNES = {
    "age": dict(root=50, scale=IN, beat=0.86, chords=[(0, 7), (1, 8), (0, 7), (5, 8)],
                tune=[[5, None, 7, 8], [7, None, 6, None], [5, 4, 3, None], [5, None, None, None]], lead="flute"),
    "nobunaga": dict(root=50, scale=IN, beat=0.66, chords=[(0, 7), (0, 7), (1, 8), (5, 8), (0, 5), (7, 12), (1, 8), (0, 7)],
                     tune=[[5, 6, 8, None], [7, 8, 6, 5], [6, None, 8, 9], [10, None, 8, None],
                           [7, 6, 5, 3], [4, None, 5, 6], [8, 6, 5, None], [5, None, None, None]], lead="biwa"),
    "hideyoshi": dict(root=53, scale=YO, beat=0.62, chords=[(0, 7), (5, 9), (2, 9), (0, 7), (5, 12), (7, 14), (2, 9), (0, 7)],
                      tune=[[5, 7, 8, None], [9, 8, 7, 5], [7, 8, 10, 9], [8, None, 7, None],
                            [10, 9, 8, 7], [9, 7, 6, 5], [7, None, 6, 5], [5, None, None, None]], lead="koto"),
    "ieyasu": dict(root=48, scale=RITSU, beat=0.80, chords=[(0, 7), (5, 10), (2, 7), (0, 7), (5, 10), (7, 12), (2, 10), (0, 7)],
                   tune=[[5, None, 6, 7], [8, None, 7, None], [6, 7, 5, None], [4, None, 5, None],
                         [7, None, 8, 9], [10, None, 8, None], [7, 6, 4, None], [5, None, None, None]], lead="flute"),
    "after": dict(root=50, scale=YO, beat=0.78, chords=[(0, 7), (5, 9), (2, 9), (0, 7), (5, 12), (7, 14), (2, 9), (0, 7)],
                  tune=[[5, None, 7, 8], [9, None, 8, None], [7, 8, 6, 5], [5, None, None, None],
                        [8, None, 9, 10], [9, 8, 7, None], [7, 6, 5, None], [5, None, None, None]], lead="koto"),
}

# Stretches with their own weather: key the spoken lines they cover.
# The lament under the darkest passages, one long note to each second bar.
LAMENT = [5, 6, 5, 3, 4, 3, 1, 0, 3, 4, 6, 5, 8, 6, 5, 5]
QUIET = [("n_honnoji", "n_death>"), ("h_korea", "h_hidetsugu>"), ("h_fushimi", "h_poem>"), ("i_osaka", "i_flee>"), ("a_people", "a_you>")]
BATTLE = [("n_imagawa|1", "n_okehazama>"), ("n_nagashino", "n_nagashino>"), ("h_return", "h_yamazaki>"), ("i_seki", "i_kobayakawa>")]


def inside(t, spans):
    return any(when(a, -0.6) <= t < when(b, 0.5) for a, b in spans)


def compose(bus):
    # The verses: one note for each, struck into silence.
    strings(bus, 0.3, (38, 45), when("p3") - 0.3, 0.7, 700)
    for key, notes in (("p1", (62, 63, 57)), ("p2", (62, 64, 69)), ("p3", (62, 60, 57))):
        end = when(key + ">")
        for k, n in enumerate(notes):
            koto(bus, end + 0.10 + k * 0.42, n, 0.9 - 0.1 * k, bend=1.0 if k == 1 else 0)
            if k == 0:
                koto(bus, end + 0.10, n - 12, 0.8)
    strings(bus, when("three"), (38, 45, 50), when("ask>") - when("three"), 0.9, 900)
    for k, (n, d) in enumerate(((69, 1.6), (74, 2.2), (72, 1.2), (69, 2.4))):
        flute(bus, when("temper") + (0, 1.9, 4.4, 5.8)[k], n, d, 0.42)
    t = when("ask>", 0.55)  # the title
    for k, g in ((0, 1.0), (0.9, 0.55), (1.35, 0.7), (1.7, 0.85)):
        drum(bus, t + k, g, 1.15)
    wood(bus, t, 1.1)
    strings(bus, t, (38, 45, 50, 57, 62), 3.6, 1.5, 1700)
    for k, n in enumerate((50, 57, 62, 63, 67, 69, 74, 75, 79, 81)):
        koto(bus, t + 0.12 + k * 0.075, n, 0.75, -0.4 + k * 0.08)
    flute(bus, t + 1.3, 81, 2.6, 1.0)

    ends = [a for _, a in CHAPTER_LIST[1:]] + [when("a_you", -0.5)]
    for (name, t0), t1 in zip(CHAPTER_LIST[1:], ends[1:]):
        m = TUNES[name]
        beat, bar = m["beat"], m["beat"] * 4
        count = int((t1 - t0 - 1.2) / bar)
        bar = (t1 - t0 - 0.4) / count
        beat = bar / 4
        drum(bus, t0 + 0.05, 0.75, 1.2)
        grief = 0
        wood(bus, t0 + 0.05, 0.6)
        for b in range(count):
            at = t0 + 0.05 + b * bar
            low, high = m["chords"][b % len(m["chords"])]
            tune = m["tune"][b % len(m["tune"])]
            root = m["root"]
            quiet, battle = inside(at + bar / 2, QUIET), inside(at + bar / 2, BATTLE)
            phrase = b // len(m["tune"])
            strings(bus, at, (root - 12 + low, root - 12 + high, root + high if not quiet else root - 24 + low), bar * 0.98,
                    1.0 if not quiet else 1.2, 1100 if not quiet else 620)
            if b == count - 1:
                koto(bus, at, root, 0.8), koto(bus, at + 0.06, root + 7, 0.6), koto(bus, at + 0.12, root + 12, 0.6)
                continue
            if quiet:  # a drum like a slow heart, and one voice
                drum(bus, at, 0.34, 1.35)
                drum(bus, at + beat * 0.55, 0.18, 1.35)
                n = tone(root + 12, IN, LAMENT[grief % len(LAMENT)])
                flute(bus, at + beat * 0.5, n, beat * 2.9, 0.70, slide=-0.5 if grief % 4 == 3 else 0.0)
                if grief % 2:
                    biwa(bus, at + beat * 3.4, root - 12 + low, 0.50)
                    koto(bus, at + beat * 3.4, root + low, 0.30)
                grief += 1
                continue
            grief = 0
            if battle:
                for k, g in ((0, 1.0), (0.75, 0.5), (1, 0.62), (2, 0.9), (2.5, 0.5), (3, 0.66), (3.5, 0.6), (3.75, 0.5)):
                    drum(bus, at + k * beat, g * 0.62, 1.0 if k % 1 == 0 else 0.72, 0.25 * (-1) ** int(k * 4))
                for k in (0, 1.5, 3):
                    biwa(bus, at + k * beat, root - 12 + (low if k < 3 else high), 0.8)
                    biwa(bus, at + k * beat + 0.035, root + high - 12, 0.6)
            elif name in ("nobunaga", "hideyoshi"):
                for k, g in ((0, 0.40), (2.5, 0.20), (3, 0.24)) if phrase % 2 else ((0, 0.40),):
                    drum(bus, at + k * beat, g, 1.1)
            elif b % 2 == 0:
                drum(bus, at, 0.30, 1.3)
            # a figure of open notes on the koto
            fig = (low, high, 12 + low, high) if name != "hideyoshi" else (low, 12 + low, high, 12 + high)
            for k, n in enumerate(fig):
                koto(bus, at + k * beat, root - (0 if k else 12) + n, 0.36 if k else 0.52, -0.35 + 0.1 * k)
                if name in ("hideyoshi", "nobunaga") and k in (1, 3):
                    koto(bus, at + (k + 0.5) * beat, root + fig[(k + 1) % 4], 0.24, 0.2)
            if phrase % 3 == 2 and not battle:
                continue  # leave room now and then
            for k, step in enumerate(tune):
                if step is None:
                    continue
                n = tone(root, m["scale"], step)
                up = 12 if n + 12 <= 84 else 0
                hold = 1 + next((i for i, q in enumerate(tune[k + 1 :]) if q is not None), 3 - k)
                lead = m["lead"] if phrase % 2 == 0 else "koto" if m["lead"] != "koto" else "flute"
                if lead == "flute":
                    if hold > 1 or k % 2 == 0:
                        flute(bus, at + k * beat, n + up, max(hold, 1.2) * beat, 0.66)
                elif lead == "biwa":
                    biwa(bus, at + k * beat, n, 0.75)
                    if hold > 1:
                        for r in range(1, 5):
                            biwa(bus, at + (k + 1) * beat + r * 0.13, n, 0.16 + 0.07 * r)
                else:
                    koto(bus, at + k * beat, n + up, 0.75, 0.05, bend=0.0 if hold < 2 else m["scale"][1] * 0.5)
                    koto(bus, at + k * beat + 0.02, n + up - 12, 0.34, 0.05)

    # The question, then the bird, then the three tunes' last word together.
    t = when("a_you>", 0.2)
    strings(bus, when("a_you", -0.4), (38, 45, 50), t - when("a_you") + 1.0, 0.8, 700)
    s = next(x for x in SHOT_LIST if x.get("song") is not None)
    fly = s["t0"] + s["leave"]
    strings(bus, fly, (38, 45, 54, 57, 62), TOTAL - fly - 1.0, 1.5, 1700)
    for k, n in enumerate((50, 57, 62, 64, 66, 69, 74, 76, 78, 81, 86)):
        koto(bus, fly + 0.1 + k * 0.085, n, 0.75, -0.45 + k * 0.09)
    for k, (n, d) in enumerate(((81, 1.5), (83, 0.9), (86, 2.6), (83, 1.0), (81, 1.2), (78, 1.2), (74, 3.4))):
        flute(bus, fly + 0.9 + (0, 1.5, 2.4, 5.0, 6.0, 7.2, 8.4)[k], n, d, 0.85)
    for k, n in enumerate((62, 69, 74, 78)):
        koto(bus, fly + 9.4 + k * 0.10, n, 0.7)
    drum(bus, fly, 0.5, 1.3)
    bell(bus, fly + 9.4, 0.6, 146.8)


# ---------------------------------------------------------------- the scenes


def bed(bus, a, b, x, gain, soft=1.0):
    n = min(len(x), int((b - a) * SR))
    x = x[:n]
    edge = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / (SR * soft))
    put(bus, a, x * (edge if x.ndim == 1 else edge[:, None]), gain)


def hiss(seconds, band):
    n = int(seconds * SR)
    return np.stack([filt(rng.normal(size=n), band, "bandpass") for _ in range(2)], 1)


def slow(seconds, speed, low=0.4):
    """A wandering level between low and 1."""
    k = max(4, int(seconds * speed) + 3)
    return low + (1 - low) * np.interp(np.linspace(0, k - 1, int(seconds * SR)), np.arange(k), rng.random(k))


def places(bus):
    def span(test):
        hit = [s for s in SHOT_LIST if test(s)]
        runs = []
        for s in hit:
            if runs and abs(runs[-1][1] - s["t0"]) < 0.05:
                runs[-1][1] = s["t1"]
            else:
                runs.append([s["t0"], s["t1"]])
        return runs

    for a, b in span(lambda s: s["kind"] == "night"):  # wind and night insects
        n = b - a
        bed(bus, a, b, hiss(n, [180, 900]) * slow(n, 0.5)[:, None], 0.050, 1.5)
        t = np.arange(int(n * SR)) / SR
        chirp = np.sin(2 * np.pi * 4150 * t) * np.maximum(0, np.sin(2 * np.pi * 21 * t)) ** 2 * (np.sin(2 * np.pi * 0.43 * t) > 0.1)
        bed(bus, a, b, filt(chirp, 5200), 0.0035, 1.5)
    for s in SHOT_LIST:
        rain, fire, smoke = s.get("weather", (0, 0, 0))
        a, b, n = s["t0"] - 0.2, s["t1"] + 0.3, s["t1"] - s["t0"] + 0.5
        if rain:
            x = hiss(n, [900, 8500]) + 0.8 * hiss(n, [250, 700])
            if "storm" in s:
                t = np.arange(len(x)) / SR - 0.2
                x *= (1 - 0.94 * np.clip((t - s["storm"][0]) / s["storm"][1], 0, 1))[:, None]
            bed(bus, a, b, x, 0.085 * rain, 0.5)
            t = np.arange(int(SR * 4)) / SR
            boom = filt(rng.normal(size=len(t)), [30, 170], "bandpass") * np.exp(-t * 1.0) * np.minimum(1, t / 0.12)
            put(bus, a + 0.9, boom, 0.9 * rain, 0.3)
        if fire:
            x = hiss(n, [60, 520]) * slow(n, 7, 0.35)[:, None] * 1.5
            snap = np.zeros(len(x))
            for at in rng.uniform(0, n - 0.1, int(n * 15)):
                i, k = int(at * SR), np.arange(int(SR * 0.02)) / SR
                snap[i : i + len(k)] += rng.normal(size=len(k))[: len(snap) - i] * np.exp(-k * 320) * rng.uniform(0.2, 1) ** 2
            x += filt(snap, 900, "highpass")[:, None] * rng.uniform(0.7, 1.0, 2)
            bed(bus, a, b, x, 0.085 * fire, 0.7)
        if smoke:  # volleys of matchlocks, some way off
            for at in np.arange(0.4, n - 1.0, 1.9):
                for k in range(9):
                    q = np.arange(int(SR * 0.7)) / SR
                    shot = filt(rng.normal(size=len(q)), [110, 1500], "bandpass") * np.exp(-q * rng.uniform(13, 24))
                    put(bus, a + at + rng.uniform(0, 0.30), shot, 0.11 * smoke, rng.uniform(-0.7, 0.7))
        if s.get("water"):
            bed(bus, a, b, hiss(n, [220, 1500]) * slow(n, 2.2, 0.45)[:, None], 0.060, 0.9)
    for key, f, gain in (("i_bell", 87.0, 0.9), ("n_death>", 98.0, 0.5), ("h_mimizuka|1", 82.0, 0.45), ("a_names", 98.0, 0.5)):
        bell(bus, when(key, 0.1), gain, f)
    for m in MARK_LIST:
        if m["kind"] == "seal":  # the seal comes down
            t = np.arange(int(SR * 0.2)) / SR
            x = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 34) + filt(rng.normal(size=len(t)), [300, 2200], "bandpass") * np.exp(-t * 80)
            put(bus, m["t0"] + 0.05, x, 0.085, 0.4)
    for c in (s["t0"] for s in SHOT_LIST if s.get("clouds")):  # gold leaf stirring
        x = hiss(2.4, [2400, 9000]) * (np.hanning(int(2.4 * SR)) ** 2)[:, None]
        put(bus, c - 1.2, x, 0.020)
    s = next(x for x in SHOT_LIST if x.get("song") is not None)
    cuckoo(bus, s["t0"] + s["song"], 1.5, 0.12)
    cuckoo(bus, s["t0"] + s["leave"] + 6.2, 0.34, -0.6, far=True)


def room(x, wet, length=2.4, fall=2.8):
    t = np.arange(int(SR * length)) / SR
    y = x.copy()
    for ch in range(2):
        tail = filt(np.random.default_rng(ch + 5).normal(size=len(t)), [220, 4600], "bandpass")
        tail *= np.exp(-t * fall) * np.minimum(1, t / 0.022)
        tail /= np.linalg.norm(tail)
        y[:, ch] += wet * signal.fftconvolve(x[:, ch], tail)[:N].astype("f4")
    return y


def main():
    music, scene, voice = [np.zeros((N, 2), "f4") for _ in range(3)]
    compose(music)
    places(scene)
    music = filt(room(music, 0.42), 38, "highpass")
    scene = room(scene, 0.22) * 1.9
    for t, x in zip(CUES, LINES):
        a = filt(load(spoken(x))[0], 80, "highpass")
        a = a / np.sqrt(np.mean(a[abs(a) > 0.01] ** 2)) * 0.125
        put(voice, t, np.tanh(a * 1.5) / 1.5, 1.414)
    level = signal.fftconvolve(abs(voice[:, 0]), np.ones(SR // 20) / (SR // 20), mode="same")
    talk = (level > 0.006).astype("f4")
    talk = (signal.fftconvolve(talk, np.ones(int(SR * 0.5)), mode="same") > 0.5).astype("f4")
    ramp = np.hanning(int(SR * 0.7))
    talk = np.clip(signal.fftconvolve(talk, ramp / ramp.sum(), mode="same"), 0, 1)[:, None]
    body = music[round(CHAPTER_LIST[1][1] * SR) :]
    music *= 0.056 / np.sqrt(np.mean(body**2))
    music = 0.5 * np.tanh(music / 0.5) * (1 - 0.66 * talk)
    scene *= 1 - 0.45 * talk
    total = music + scene + voice
    total *= (np.clip((TOTAL - np.arange(N) / SR) / 2.0, 0, 1) ** 0.8)[:, None]
    for name, x in (("mix", total), ("music", music), ("scene", scene), ("voice", voice)):
        wavfile.write(f"build/{name}_raw.wav", SR, x.astype("f4"))
    # Two-pass loudness to -16 LUFS with a -1.5 dB true-peak ceiling.
    aim = "alimiter=limit=0.70:attack=4:release=60:level=false,loudnorm=I=-16:TP=-1.5:LRA=11"
    log = sp.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", aim + ":print_format=json", "-f", "null", "-"],
                 capture_output=True, text=True).stderr
    m = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    aim += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    aim += f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/mix_raw.wav", "-af", aim, "-ar", str(SR),
            "-c:a", "pcm_s24le", "out/mix.wav"], check=True)
    rms = lambda x: round(20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9), 1)
    print("before", m["input_i"], "LUFS; music", rms(music), "scene", rms(scene), "voice", rms(voice), "dB")


if __name__ == "__main__":
    main()

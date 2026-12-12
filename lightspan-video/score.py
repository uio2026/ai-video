"""Two Shores. Original 90 bpm score, synthesis, sound design and stereo mix."""

import os
import sys
from math import cos, sin
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io.wavfile import write

from cut import DURATION
from frontier import TIMES

extended = "extended" in sys.argv
if extended:
    DURATION = TIMES[-1]

os.chdir(Path(__file__).resolve().parent)
Path("out").mkdir(exist_ok=True)
sr = 48000
beat = 2 / 3
length = round(DURATION * sr)
dry = np.zeros((2, length))
send = dry.copy()
rng = np.random.default_rng(2884)
pi = np.pi


def times(d):
    return np.arange(round(sr * d)) / sr


def hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


def gate(t, a, d, r):
    return np.minimum(1, t / a) ** 1.3 * np.clip((d + r - t) / r, 0, 1) ** 1.7


def filt(x, cut, mode="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, cut, btype=mode, fs=sr, output="sos"), x)


def wind(t, low, high):
    y = filt(rng.normal(size=len(t)), (low, high), "bandpass")
    return y / (1.0e-6 + y.std())


def put(start, y, volume, pan=0.0, wet=0.28):
    k = round(start * sr)
    n = min(length - k, len(y))
    if n <= 0:
        return
    for ch, s in enumerate((-1, 1)):
        z = y * volume * np.sqrt(0.5 + s * 0.47 * pan)
        dry[ch, max(k, 0) : k + n] += z[max(-k, 0) : n]
        send[ch, max(k, 0) : k + n] += wet * z[max(-k, 0) : n]


def arc(b, n, d, vol, kind):
    start = b * beat
    duration = d * beat
    t = times(duration + 1.34)
    freq = hz(n)
    if kind == "string":
        a, r, harm = 0.83, 1.3, 11
    elif kind == "brass":
        a, r, harm = 0.26, 0.85, 9
    else:
        a, r, harm = 0.09, 0.57, 4
    e = gate(t, min(a, duration * 0.47), duration, r)
    for s in [-1, 1]:
        value = np.zeros_like(t)
        for voice in range(2):
            phase = 2 * pi * freq * (1 + s * 0.00125 + voice * 0.00065) * t + rng.uniform(0, 6.28)
            phase += (
                0.105
                * np.sin(2 * pi * rng.uniform(4.18, 5.25) * t + s + voice)
                * np.minimum(1, t * 2)
            )
            phase += 0.42 * np.sin(t * rng.uniform(1.0, 2.6) + voice)
            if kind == "brass":
                phase -= 1.42 * np.exp(-t * 16.0)
            for j in range(1, harm + 1):
                gain = j ** (-1.17) * np.exp(-freq * j / 3300)
                if kind == "brass":
                    gain *= 1 + 1.5 * np.exp(-((j - 3) ** 2) * 0.55)
                value += np.sin(j * phase + voice * j * 0.12) * gain
        swell = 0.7 + 0.3 * np.sin(pi * np.minimum(t / duration, 1.0)) ** 2
        if kind == "brass":
            swell *= 0.68 + 0.32 * np.exp(-t * 1.8)
        put(
            start,
            value * e * swell,
            vol * 0.48,
            s * 0.8 if kind != "bass" else s * 0.08,
            0.45 if kind != "bass" else 0.08,
        )


def bell(b, n, vol, pan=0, short=False):
    t = times(0.74 if short else 4.2)
    tau = 0.125 if short else 1.19
    x = 2 * pi * hz(n) * t
    body = np.sin(x + np.sin(2.001 * x) * 1.1 * np.exp(-t * 13)) * np.exp(-t / tau)
    for m, a in [(2.003, 0.33), (3.006, 0.14), (4.17, 0.064), (6.74, 0.061)]:
        body += np.sin(m * x) * a * np.exp(-t / tau * m * 0.83)
    put(b * beat, body * gate(t, 0.007, t[-1] - 0.18, 0.18), vol, pan, 0.32 if short else 0.63)


def boom(sec, amp, tone=48):
    t = times(2.55)
    body = np.sin(2 * pi * (tone * t + 2.85 * (1 - np.exp(-t * 23)) + 4.9 * (1 - np.exp(-t * 3))))
    y = (body + 0.25 * np.sin(2 * pi * tone * 1.5 * t)) * np.exp(-t * 3.6)
    y += wind(t, 44, 152) * np.exp(-t * 2.8) * 0.44 + wind(t, 280, 2600) * np.exp(-t * 45) * 0.16
    put(sec, y * gate(t, 0.004, 2.15, 0.4), amp, wet=0.32)


def sweep(sec, d, amp, bright=1, pan=1):
    t = times(d)
    u = t / d
    env = np.sin(pi * u) ** 3
    y = (
        wind(t, 60, 430) * 0.64
        + wind(t, 600, 3000) * env * 0.23 * bright
        + wind(t, 5400, 11000) * env * 0.09 * bright
    )
    phase = 2 * pi * (220 * t - 130 * t * t / d)
    y += 0.33 * np.sin(phase) + 0.21 * np.sin(phase * 2.005)
    put(sec, y * env, amp, pan * np.tanh((u - 0.5) * 5), 0.47)


def weld(sec, amp, side):
    t = times(0.95)
    crack = wind(t, 2700, 11500) * (0.16 + 0.7 * np.abs(wind(t, 27, 112)))
    detune = 0.75 + 0.22 * np.sin(sec * 4.72)
    ring = sum(np.sin(2 * pi * freq * detune * t) * 0.31 for freq in [301, 481, 777, 1308, 2756])
    put(sec, (crack * 0.32 + ring) * np.exp(-t * 6.2) * gate(t, 0.002, 0.74, 0.21), amp, side, 0.55)
    boom(sec, 0.94 * amp, 59)


# Root and upper voices. Two octaves between the pulse and the glass motif.
chords = [
    (0, 8, 26, [50, 57, 60, 64]),
    (8, 4, 22, [50, 53, 57, 60]),
    (12, 4, 29, [48, 53, 57, 64]),
    (16, 6, 24, [48, 55, 58, 62]),
    (22, 6, 26, [50, 53, 57, 64]),
    (28, 4, 22, [46, 53, 57, 62]),
    (32, 4, 19, [46, 50, 55, 57]),
    (36, 4, 22, [48, 50, 53, 57]),
    (40, 4, 24, [48, 52, 55, 62]),
    (44, 4, 26, [50, 53, 57, 64]),
    (48, 8, 22, [50, 53, 57, 65]),
    (56, 4, 29, [48, 53, 57, 64]),
    (60, 4, 24, [48, 52, 55, 62]),
    (64, 4, 26, [50, 53, 57, 64]),
    (68, 4, 29, [48, 53, 57, 60]),
    (72, 4, 22, [50, 53, 57, 62]),
    (76, 3, 24, [48, 55, 60, 62]),
    (80, 4, 29, [48, 53, 57, 64]),
    (84, 4, 24, [48, 52, 55, 62]),
    (88, 4, 26, [50, 53, 57, 60]),
    (92, 3, 22, [46, 53, 57, 60]),
    (96, 4, 29, [48, 53, 57, 64]),
    (100, 4, 24, [48, 52, 55, 62]),
    (104, 8, 26, [50, 57, 62, 64]),
]
for b, d, root, notes in chords:
    force = np.interp(
        b,
        [0, 12, 22, 32, 44, 48, 56, 76, 80, 88, 96, 104],
        [0.48, 0.67, 0.85, 0.69, 0.87, 0.52, 0.9, 1.0, 1.28, 1.0, 1.13, 0.57],
    )
    arc(b, root, d - 0.16, 0.155 * force, "bass")
    for j, n in enumerate(notes):
        arc(b + j * 0.026, n, d - 0.05, 0.067 * force, "string")
    if 8 <= b < 48 or 56 <= b < 104:
        for j in range(int(d * 2)):
            hit = j % 8 in [0, 3, 6]
            bell(
                b + j * 0.5,
                notes[[0, 2, 1, 3, 1, 2, 3, 2][j % 8]] + 12,
                0.063 * force * (1.3 if hit else 0.7),
                -0.49 + 0.14 * (j % 8),
                True,
            )
            if hit:
                bell(b + j * 0.5, root + 12, 0.203 * force, 0, True)
            if j % 4 == 0:
                boom((b + j * 0.5) * beat, 0.153 * force, 45)
    if b >= 64 and b < 96:
        for j in range(d):
            for k in [0, 0.25, 0.5, 0.75]:
                t = times(0.13)
                put(
                    (b + j + k) * beat,
                    wind(t, 5100, 11000) * np.exp(-t * 52) * gate(t, 0.002, 0.1, 0.03),
                    0.011 if k else 0.027,
                    (-1) ** j * 0.48,
                    0.22,
                )
    print("beat", b, flush=True)
for b, shift, vol in [
    (1, 0, 0.1),
    (9, -2, 0.075),
    (23, 0, 0.127),
    (49, 0, 0.132),
    (73, 0, 0.093),
    (97, 0, 0.1),
    (104, 0, 0.083),
]:
    for offset, n in [(0, 69), (1.5, 76), (2, 74), (3.5, 65)]:
        bell(b + offset, n + shift, vol, -0.39 + offset * 0.23)
for b, n, d in [
    (22, 57, 2.8),
    (25, 64, 1),
    (26, 62, 2),
    (28, 60, 3.4),
    (48, 53, 4),
    (52, 57, 3.7),
    (56, 60, 3.7),
    (60, 62, 3.5),
    (64, 57, 3),
    (67, 64, 1),
    (68, 65, 3.9),
    (72, 69, 3.7),
    (76, 67, 2.7),
    (80, 69, 2.8),
    (83, 76, 1),
    (84, 74, 3.5),
    (88, 72, 2.5),
    (91, 69, 1),
    (92, 65, 2.6),
    (96, 72, 3.6),
    (100, 67, 3.7),
    (104, 62, 5.5),
]:
    arc(b, n - 12, d, 0.097 if b < 64 else 0.14, "brass")
    arc(b, n, d, 0.067 if b < 64 else 0.09, "string")
# Assembly transients coincide with individual seams.
for j in range(1, 8):
    weld(8 + (j + 1) * beat * 10 / 9, 0.124, 0.36)
for sec in [23.04, 24.05, 25.06, 29.92]:
    weld(sec, 0.22, -0.58)
    weld(sec + 0.063, 0.16, 0.58)
for sec, d, amp, side in [
    (0, 3.8, 0.09, -1),
    (7.6, 3.2, 0.12, 1),
    (11.4, 3.4, 0.08, -1),
    (15, 6, 0.082, 1),
    (25.1, 4.9, 0.083, 1),
    (31.1, 4.7, 0.087, 1),
    (38.2, 4.3, 0.128, -1),
    (42.34, 3.4, 0.119, -1),
    (46.1, 3.6, 0.108, 1),
    (53.2, 3.2, 0.133, 1),
    (54.5, 3.7, 0.099, -1),
    (58.2, 3.2, 0.12, 1),
    (60.9, 3.9, 0.14, -1),
    (64.7, 4.9, 0.091, -1),
]:
    sweep(sec, d, amp, 1.0, side)
for start, stop, gain in [(34, 40, 0.058), (47, 52.83, 0.084), (59, 63.55, 0.071)]:
    t = times(stop - start)
    u = t / (stop - start)
    e = u**2 * gate(t, 0.34, t[-1] - 0.21, 0.21)
    for j in [1, 2, 4, 8]:
        y = np.sin(2 * pi * (60 * j * t + 113 * j * t * u))
        put(start, y * e, gain * j ** (-0.5), 0.42 * np.sin(9 * u + j), 0.46)
    put(start, wind(t, 210, 7200) * e, gain * 0.62, wet=0.38)
for sec, amp in [
    (1, 0.21),
    (14.66, 0.31),
    (21.34, 0.21),
    (29.94, 0.43),
    (32, 0.28),
    (40, 0.31),
    (42.66, 0.34),
    (48, 0.36),
    (53.333, 0.64),
    (58.67, 0.27),
    (64, 0.51),
    (69.33, 0.29),
]:
    boom(sec, amp, 37)
if extended:
    # Keep the hall impulse from the original recording unchanged.
    room_state = rng.bit_generator.state
    changes = [
        (112, 5, 22, [50, 53, 57, 65]),
        (117, 5, 24, [48, 52, 55, 62]),
        (122, 4, 26, [50, 53, 57, 64]),
        (126, 5, 29, [48, 53, 57, 64]),
        (131, 4, 24, [48, 52, 55, 62]),
        (135, 5, 22, [46, 53, 57, 62]),
        (140, 4, 24, [48, 52, 55, 60]),
        (144, 5, 26, [50, 53, 57, 64]),
        (149, 4, 19, [46, 50, 55, 62]),
        (153, 5, 22, [50, 53, 57, 60]),
        (158, 4, 24, [48, 52, 55, 62]),
        (162, 5, 26, [50, 53, 57, 64]),
        (167, 3, 21, [49, 52, 57, 64]),
        (170, 5, 26, [50, 54, 57, 64]),
        (175, 5, 26, [50, 54, 57, 62]),
    ]
    for b, d, root, notes in changes:
        f = np.interp(
            b,
            [112, 122, 126, 135, 144, 162, 170, 175],
            [0.76, 0.94, 0.57, 0.85, 1.15, 0.95, 1.24, 0.55],
        )
        arc(b, root, d - 0.14, 0.154 * f, "bass")
        for j, n in enumerate(notes):
            arc(b + 0.046 * j, n, d - 0.14, 0.071 * f, "string")
        for j in range(d * 2):
            n = notes[[0, 1, 3, 2, 1, 2][j % 6]]
            bell(b + j * 0.5, n + 12, 0.049 * f, cos(j * 1.72) * 0.57, True)
            if j % 3 == 0 and (b < 126 or 140 <= b < 170):
                bell(b + 0.5 * j, root + 12, 0.18 * f, 0, True)
                boom((b + 0.5 * j) * beat, 0.129 * f, 46)
    for b, n, d in [
        (112, 62, 2.42),
        (115, 65, 1.7),
        (117, 67, 4.2),
        (122, 69, 3.6),
        (126, 69, 2),
        (128, 76, 1),
        (129, 74, 2),
        (131, 72, 3.7),
        (135, 69, 4.3),
        (140, 67, 3.4),
        (144, 62, 4.7),
        (149, 67, 3.7),
        (153, 69, 2.75),
        (156, 76, 2),
        (158, 74, 3.9),
        (162, 77, 4.4),
        (167, 76, 2.4),
        (170, 78, 3.5),
        (174, 76, 1),
        (175, 74, 4),
    ]:
        arc(b, n, d, 0.073, "string")
        if b < 126 or b >= 140:
            arc(b, n - 12, d, 0.102 if b < 140 else 0.143, "brass")
    for b, pitches in [
        (108, [69, 76, 74, 65]),
        (126, [69, 76, 74, 65]),
        (135, [65, 72, 69, 62]),
        (162, [69, 76, 74, 65]),
        (171, [69, 76, 74, 66]),
        (175, [62, 69, 74, 78]),
    ]:
        for j, (off, n) in enumerate(zip([0, 1.5, 2, 3.5], pitches)):
            bell(b + off, n, 0.093, 0.22 * j - 0.34)
    for s in [72, 78, 81.56, 84, 90, 96, 102, 108, 113.5]:
        boom(s, 0.36 if s in (81.56, 96, 113.5) else 0.2, 37)
    for j, s in enumerate([73.33, 74.66, 76.0, 77.33, 81.56, 81.63, 104.9, 106.58, 107.23]):
        weld(s, 0.185 if 81 < s < 82 else 0.097, (-1) ** j * 0.56)
    for s, d, gain in [
        (70, 3.9, 0.06),
        (73, 4, 0.071),
        (77.7, 3.9, 0.076),
        (81.7, 3.64, 0.094),
        (85.3, 3.7, 0.062),
        (88.4, 3.59, 0.06),
        (93, 5.8, 0.146),
        (98, 6.2, 0.088),
        (102.5, 4.1, 0.104),
        (106.8, 3.3, 0.063),
        (110.5, 6.0, 0.138),
    ]:
        sweep(s, d, gain, 0.78, sin(s))
    # Slow arcs of noise and subharmonics under the stellar close-up.
    t = times(19)
    env = gate(t, 2, 15, 4)
    for pan in (-0.77, 0.77):
        fire = wind(t, 36, 130) + 0.22 * wind(t, 360, 1860)
        put(94, fire * env * (0.67 + 0.29 * np.cos(t * 1.5 + pan)), 0.052, pan, 0.29)
    rng.bit_generator.state = room_state

# Long diffuse tails and short asymmetrical early reflections.
mix = dry.copy()
for ch in range(2):
    t = times(4.8)
    ir = wind(t, 140, 6700) * np.exp(-t * 1.52) * np.minimum(t * 11, 1)
    ir = ir / np.linalg.norm(ir)
    ir[:1200] = 0
    for s, amp in [(0.074, 0.25), (0.19, 0.22), (0.333, 0.17), (0.675, 0.14)]:
        ir[int(sr * (s + 0.014 * ch))] += amp
    mix[ch] += signal.oaconvolve(send[ch] * 0.75 + send[1 - ch] * 0.25, ir)[:length]
    mix[ch] = filt(mix[ch], 27, "highpass")
t = times(DURATION)
envelope = gate(t, 1.28, DURATION - 3.87, 3.87)
for sec in [53.333, 64, 96, 113.5] if extended else [53.333, 64]:
    envelope *= np.interp(
        t, [0, sec - 0.8, sec - 0.35, sec - 0.04, sec + 0.044, DURATION], [1, 1, 0.18, 0.13, 1, 1]
    )
mix *= envelope
mix = np.tanh(mix * 1.59) * 0.804
print("peak / rms dB", 20 * np.log10(abs(mix).max()), 10 * np.log10((mix**2).mean()))
write(
    "out/Two Shores - Extended.wav" if extended else "out/Two Shores.wav",
    sr,
    np.round(mix.T * 32767).astype("int16"),
)

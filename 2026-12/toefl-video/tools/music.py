"""Compose an original, light and forward-moving score on the narration timeline.

F major, 104 BPM, like a city train running on time: a warm pad, a syncopated marimba
figure, a plucked bass, soft ticking hats, and a two-note station chime on every chapter
card. Each chapter has its own progression and energy. A short FFT reverb gives it air.
Output: build/music.wav (48 kHz stereo).
"""
import json, math, os, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build")
SR = 48000
BPM = 104
rng = np.random.default_rng(11)

with open(os.path.join(BUILD, "timeline.json"), encoding="utf-8") as f:
    timeline = json.load(f)
duration = timeline["duration"] + 1.0
N = int(math.ceil(duration * SR))
L = np.zeros(N, dtype=np.float32)
R = np.zeros(N, dtype=np.float32)
beat = 60 / BPM
bar = beat * 4


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# chords as MIDI notes: root, third, fifth, colour
CH = {
    'F': [41, 57, 60, 64], 'C': [36, 55, 60, 62], 'Dm': [38, 57, 60, 65], 'Bb': [34, 53, 58, 62],
    'Gm': [43, 55, 58, 62], 'Am': [45, 57, 60, 64], 'Bbmaj7': [34, 53, 57, 62], 'Csus': [36, 55, 60, 65],
}
PROGS = [['F', 'C', 'Dm', 'Bb'], ['F', 'Am', 'Bb', 'Csus'], ['Bbmaj7', 'F', 'Gm', 'C'], ['Dm', 'Bb', 'F', 'C']]
FEEL = {'intro': (0, .85), 'what': (1, .7), 'shape': (3, .7), 'reading': (2, .66), 'listening': (1, .7), 'writing': (3, .68),
        'speaking': (2, .72), 'scores': (0, .7), 'prepare': (1, .82), 'booking': (3, .72), 'outro': (0, .95)}


def scene_at(t):
    for sc in timeline["scenes"]:
        if sc["start"] <= t < sc["end"]:
            return sc
    return timeline["scenes"][-1]


def add(start, length, freq, amp, kind, pan=0.0):
    a = max(0, int(start * SR)); b = min(N, a + int(length * SR))
    if b <= a:
        return
    t = np.arange(b - a, dtype=np.float32) / SR
    if kind == "pad":
        env = np.minimum(1, t / 1.0) * np.minimum(1, (length - t) / 1.2)
        w = (np.sin(2 * np.pi * freq * t) + .45 * np.sin(2 * np.pi * freq * 1.003 * t + 1.3) + .2 * np.sin(2 * np.pi * freq * 2.002 * t)) / 1.65
        w *= .82 + .18 * np.sin(2 * np.pi * .19 * t)
    elif kind == "marimba":  # wooden bar: fundamental + 4th partial, fast decay
        env = np.minimum(1, t / .002) * np.exp(-t * 7.5)
        w = np.sin(2 * np.pi * freq * t) + .35 * np.exp(-t * 18) * np.sin(2 * np.pi * freq * 3.98 * t) + .12 * np.exp(-t * 30) * np.sin(2 * np.pi * freq * 9.9 * t)
    elif kind == "bass":  # plucked, rounded
        env = np.minimum(1, t / .008) * np.exp(-t * 2.4)
        w = np.sin(2 * np.pi * freq * t) + .25 * np.exp(-t * 6) * np.sin(4 * np.pi * freq * t)
    elif kind == "bell":
        env = np.minimum(1, t / .003) * np.exp(-t * 1.4)
        w = np.sin(2 * np.pi * freq * t) + .4 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.2) + .18 * np.sin(2 * np.pi * freq * 3.01 * t) * np.exp(-t * 3.5)
    s = (amp * env * w).astype(np.float32)
    L[a:b] += s * math.sqrt((1 - pan) / 2); R[a:b] += s * math.sqrt((1 + pan) / 2)


def hat(start, amp, pan=.25):
    a = int(start * SR); n = int(.045 * SR)
    if a + n >= N:
        return
    noise = rng.standard_normal(n).astype(np.float32)
    noise = np.diff(np.concatenate([[0], np.diff(np.concatenate([[0], noise]))])).astype(np.float32)  # brighter
    env = np.exp(-np.arange(n) / SR * 90).astype(np.float32)
    L[a:a + n] += noise * env * amp * math.sqrt((1 - pan) / 2); R[a:a + n] += noise * env * amp * math.sqrt((1 + pan) / 2)


# syncopated marimba pattern in eighths: (step, chord index, octave shift, velocity)
PAT = [(0, 1, 12, 1.0), (3, 2, 12, .7), (4, 3, 12, .8), (6, 2, 12, .65), (7, 1, 24, .55)]
t0 = 0.0
bn = 0
while t0 < duration:
    sc = scene_at(t0 + .01)
    prog, energy = FEEL.get(sc["id"], (0, .7))
    name = PROGS[prog][bn % 4]
    notes = CH[name]
    in_card = sc.get("chapter") and sc["lines"] and t0 < sc["lines"][0]["start"] - .2
    fade_in = min(1.0, t0 / 3.0 + .3)
    e = energy * fade_in
    for m in notes[1:4]:
        add(t0, bar * 1.1, hz(m), .016 * e, "pad", pan=(m % 3 - 1) * .35)
    add(t0, bar * .9, hz(notes[0] + 12 if notes[0] < 40 else notes[0]), .055 * e, "bass")
    if not in_card:
        add(t0 + beat * 2.5, beat, hz((notes[0] + 12 if notes[0] < 40 else notes[0]) + 7), .03 * e, "bass")
        for step, idx, octv, vel in PAT:
            add(t0 + step * beat / 2, beat * 1.2, hz(notes[idx] + octv), .02 * e * vel, "marimba", pan=-.4 + .8 * (step / 7))
        if e > .62:
            for i in range(8):
                hat(t0 + i * beat / 2, (.0028 if i % 2 else .0016) * e)
    # a short rising figure every fourth bar in brighter chapters
    if bn % 4 == 3 and energy >= .8 and not in_card:
        for j, d in enumerate([0, 2, 4]):
            add(t0 + beat * (2 + j * .5), beat * 1.4, hz(notes[1] + 24 + [0, 2, 5][j]), .012 * e, "marimba", pan=.3)
    t0 += bar
    bn += 1

# station chime on each chapter card: up a major third, then back
for sc in timeline["scenes"]:
    if "chapter" in sc:
        for j, m in enumerate([77, 81, 77]):
            add(sc["start"] + .1 + j * .32, 3.0, hz(m), .034 if j < 2 else .022, "bell", pan=-.15 + .15 * j)

# reverb: overlap-add FFT convolution with a decaying stereo noise tail
IRN = int(2.0 * SR)
tt = np.arange(IRN) / SR
irL = (rng.standard_normal(IRN) * np.exp(-tt * 3.0)).astype(np.float32); irR = (rng.standard_normal(IRN) * np.exp(-tt * 3.0)).astype(np.float32)
irL[: int(.011 * SR)] = 0; irR[: int(.016 * SR)] = 0
irL /= np.sqrt(np.sum(irL ** 2)); irR /= np.sqrt(np.sum(irR ** 2))


def convolve(x, ir):
    B = 1 << 18; F = 1 << int(math.ceil(math.log2(B + len(ir))))
    H = np.fft.rfft(ir, F); y = np.zeros(len(x) + len(ir), dtype=np.float32)
    for s in range(0, len(x), B):
        seg = x[s:s + B]
        y[s:s + F] += np.fft.irfft(np.fft.rfft(seg, F) * H, F)[: min(F, len(y) - s)].astype(np.float32)
    return y[: len(x)]


wetL, wetR = convolve(L, irL), convolve(R, irR)
L = L + .2 * wetL; R = R + .2 * wetR

# duck 5 dB under the voice, with gentle 0.35 s ramps
duck = np.ones(N, dtype=np.float32)
for sc in timeline["scenes"]:
    for ln in sc["lines"]:
        a, b = int((ln["start"] - .15) * SR), int((ln["end"] + .1) * SR)
        duck[max(0, a):min(N, b)] = 10 ** (-5 / 20)
k = int(.35 * SR)
duck = np.convolve(duck, np.ones(k, dtype=np.float32) / k, mode="same").astype(np.float32)
L *= duck; R *= duck

fade = int(3.5 * SR)
L[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32); R[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
peak = max(float(np.max(np.abs(L))), float(np.max(np.abs(R))), 1e-6)
g = .85 / peak
pcm = np.clip(np.column_stack((L * g, R * g)) * 32767, -32768, 32767).astype("<i2")
os.makedirs(BUILD, exist_ok=True)
with wave.open(os.path.join(BUILD, "music.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(f"original TOEFL score -> build/music.wav ({duration:.1f}s)")

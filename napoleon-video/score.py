"""Place the Eroica under the film, lay the sounds of each scene, mix with the voices.

python score.py            writes build/mix_raw.wav and out/mix.wav
"""

import os
import subprocess as sp
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal

os.chdir(Path(__file__).resolve().parent)
from shots import MARK_LIST, SHOT_LIST
from timeline import CUES, LENGTH, TOTAL, when
from script import LINES
from voice import SR, load

N = int(TOTAL * SR) + SR
rng = np.random.default_rng(3)
db = lambda x: 10 ** (x / 20)


def at(spot):
    """Film time of "key", "key|1", "key>", "#chapter", each with an optional "+1.5" or "-0.5"."""
    for sign in "+-":
        if sign in spot[1:]:
            i = spot.index(sign, 1)
            return when(spot[:i], float(spot[i:]))
    return when(spot)


def decode(path, channels=2):
    raw = sp.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", str(channels), "-f", "f32le", "-"])
    return np.frombuffer(raw, "f4").reshape(-1, channels).astype("f4")


@lru_cache(None)
def sound(name):
    a = decode(f"build/sounds/{name}.mp3")
    return a / (np.sqrt((a**2).mean()) + 1e-6) * 0.08


# ---------------------------------------------------------------- music

MIN = lambda m, s: m * 60 + s
CUTS = [  # movement, second of the recording, film time it falls on, start, end, level, fade in, fade out
    (2, 0.0, "p1-5.0", "p1-5.0", "p9>+0.7", -1, 1.5, 1.4),
    (1, 0.0, "p9>+1.25", "p9>+1.0", "#bonaparte-0.6", 0, 0.02, 4.0),
    (3, 0.0, "#bonaparte", "#bonaparte", "i7-0.4", 0, 0.3, 0.5),
    (3, MIN(1, 50), "i8", "i8-0.2", "i11-0.6", 0, 1.2, 3.0),
    (2, MIN(2, 0), "i11", "i11-0.5", "e1-0.3", 0, 1.5, 1.5),
    (1, MIN(3, 50), "e1", "e1-0.4", "r1-0.5", -1, 1.5, 2.5),
    (1, MIN(5, 20), "r1", "r1-0.4", "#consul-0.4", -1, 1.2, 3.0),
    (4, 0.0, "#consul+0.2", "#consul+0.1", "s1-0.3", 0, 0.05, 2.5),
    (2, MIN(8, 35), "s6", "s2-0.3", "s7-0.1", -1, 2.5, 1.2),
    (2, MIN(9, 24), "s7", "s7-0.1", "d1-1.5", 0, 1.0, 5.0),
    (2, MIN(10, 26), "d1", "d1-0.4", "x1-0.4", 0, 2.0, 2.0),
    (1, MIN(8, 35), "#napoleon-1.9", "x1-0.3", "a1-1.2", 0, 1.5, 3.5),
    (2, MIN(4, 57), "a5|1+0.4", "a3-1.0", "k1-0.6", 1, 2.0, 3.5),
    (1, MIN(2, 8), "k1", "k1-0.3", "k5-0.5", -1, 0.8, 2.5),
    (2, MIN(8, 20), "k5", "k5-0.4", "k8-0.3", 0, 1.0, 2.0),
    (1, 908.5, "#napol-0.9", "k8-0.3", "#napol+1.2", 1, 1.5, 0.3),
    (3, MIN(4, 10), "#napol+0.6", "#napol+0.8", "sp1-0.3", 0, 0.8, 2.0),
    (2, MIN(1, 20), "sp1", "sp1-0.4", "w1-0.3", 0, 1.5, 2.0),
    (1, MIN(10, 0), "w1", "w1-0.4", "m4-0.2", -1, 1.0, 3.0),
    (2, MIN(2, 30), "m4", "m4-0.2", "ru1+4", -1, 2.0, 4.0),
    (3, 45.0, "ru6-0.2", "ru1+10", "ru7-0.6", 1, 3.0, 2.0),
    (2, MIN(14, 16), "ru7", "ru7-0.3", "#n-0.3", 1, 2.0, 0.6),
    (1, MIN(7, 0), "#n+0.3", "#n+0.1", "l6-0.2", 0, 0.5, 2.5),
    (3, MIN(2, 58), "l7-0.4", "l7-1.0", "l12-0.6", 1, 1.2, 2.5),
    (4, MIN(3, 20), "wa3", "wa2-0.3", "wa5>+0.1", 0, 5.0, 0.25),
    (2, MIN(12, 52), "wa6+0.8", "wa6+0.4", "#general-0.6", 2, 2.0, 3.0),
    (4, MIN(6, 20), "#general", "#general+0.2", "h10-0.9", 0, 1.5, 2.2),
    (4, MIN(8, 13), "#nom+1.0", "#nom+0.6", "g6-0.4", -1, 1.0, 3.0),
    (4, MIN(1, 20), "g6", "g6-0.6", "g9-0.3", 0, 1.5, 2.2),
    (2, 0.0, "g11", "g11-0.3", "#fin-0.2", 3, 2.0, 2.5),
    (2, MIN(4, 26), "z1", "#fin+0.2", "z4|3", 0, 1.5, 4.0),
    (4, MIN(9, 8), "z5-2.0", "z4|3", "end-0.5", 0, 3.0, 2.0),
    (1, 0.0, "end>+0.7", "end>+0.5", "end>+30", 1, 0.02, 0.1),
]


def ride(a, target=-25.0, share=0.50):
    """A hand on the fader: the quietest pages come up, the loudest down, over a few seconds."""
    m = (a**2).mean(1)
    hop = SR // 10
    e = m[: len(m) // hop * hop].reshape(-1, hop).mean(1)
    e = signal.filtfilt(*signal.butter(2, 0.10 / 5), np.r_[e, e[-1:]] + 1e-9)
    level = 10 * np.log10(np.maximum(e, 1e-8))
    gain = np.clip((target - level) * share, -9, 13)
    return a * db(np.interp(np.arange(len(a)), np.arange(len(gain)) * hop, gain))[:, None].astype("f4")


def music():
    out = np.zeros((N, 2), "f4")
    part = {}
    for n, sec, spot, start, end, level, rise, fall in CUTS:
        if n not in part:
            part[n] = ride(decode(f"build/music/e{n}.flac"))
        a, b = max(0.0, at(start)), min(TOTAL, at(end))
        src = sec + a - at(spot)
        if src < 0:
            a, src = a - src, 0.0
        i, j, k = int(a * SR), int(b * SR), int(src * SR)
        piece = part[n][k : k + j - i].copy()
        env = np.ones(len(piece), "f4")
        r, f = max(1, int(rise * SR)), max(1, int(fall * SR))
        env[:r] = np.sin(np.linspace(0, np.pi / 2, r))[: len(env)]
        env[-f:] *= np.cos(np.linspace(0, np.pi / 2, f))[-len(env) :]
        out[i : i + len(piece)] += piece * env[:, None] * db(level)
    return out


# ---------------------------------------------------------------- sounds

class Bed:
    def __init__(self):
        self.a = np.zeros((N, 2), "f4")

    def put(self, a, t, level=0.0, pan=0.0, rise=0.02, fall=0.05):
        a = np.asarray(a, "f4")
        a = np.column_stack([a, a]) if a.ndim == 1 else a.copy()
        i = int(t * SR)
        if i < 0:
            a, i = a[-i:], 0
        a = a[: max(0, N - i)]
        if len(a) < 10:
            return
        r, f = min(len(a), max(1, int(rise * SR))), min(len(a), max(1, int(fall * SR)))
        a[:r] *= np.linspace(0, 1, r, dtype="f4")[:, None]
        a[-f:] *= np.linspace(1, 0, f, dtype="f4")[:, None]
        side = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414
        self.a[i : i + len(a)] += a * side.astype("f4") * db(level)

    def air(self, name, a, b, level, skip=0.0, rise=1.5, fall=2.0):
        """A background running from a to b."""
        a, b = at(a) if isinstance(a, str) else a, at(b) if isinstance(b, str) else b
        s = sound(name)[int(skip * SR) :]
        need = int((b - a) * SR)
        while len(s) < need:  # loop with a crossfade
            x = min(SR, len(s) // 4)
            join = s[-x:] * np.linspace(1, 0, x)[:, None] + s[:x] * np.linspace(0, 1, x)[:, None]
            s = np.vstack([s[:-x], join, s[x:]])
        self.put(s[:need], a, level, 0, rise, fall)

    def hit(self, name, t, level, pan=0.0, skip=0.0, long=4.0, fall=0.6):
        self.put(sound(name)[int(skip * SR) : int((skip + long) * SR)], at(t) if isinstance(t, str) else t, level, pan, 0.004, fall)


def low(f, seconds, beat=0.1):
    """A dark held note."""
    t = np.arange(int(seconds * SR)) / SR
    out = []
    for side in (0, 1):
        a = sum(np.sin(2 * np.pi * f * k * (1 + (side - 0.5) * 0.0012 * k) * t + k) / k**1.7 * (1 + 0.25 * np.sin(2 * np.pi * beat * t + k * 2)) for k in (1, 2, 3, 4, 5))
        out.append(a)
    a = np.array(out).T
    n = signal.lfilter(*signal.butter(2, [60 / SR * 2, 300 / SR * 2], "band"), rng.standard_normal((len(t), 2)), axis=0)
    return (a * 0.035 + n * 0.030).astype("f4")


def boom(t, f=46.0):
    """A great gun far off: air before sound."""
    n = int(3.2 * SR)
    x = np.arange(n) / SR
    body = np.sin(2 * np.pi * (f * x + 9 * (1 - np.exp(-x * 16)) / 16)) * np.exp(-x * 2.6)
    dust = signal.lfilter(*signal.butter(2, 420 / SR * 2), rng.standard_normal(n)) * np.exp(-x * 3.4) * 2.2
    return ((body * 0.8 + dust) * np.minimum(1, x * 260) * 0.35).astype("f4")


def pens(bed):
    """The pen for every line written, the knife for every line scraped, the sheet giving way."""
    pen, knife, tear = sound("plume"), sound("couteau"), sound("dechire")
    rows = [(s["t0"] + e["at"], e, s["t1"]) for s in SHOT_LIST for e in s.get("ink", ())]
    rows += [(m["t0"], m, m["t1"]) for m in MARK_LIST if m["kind"] == "ink"]
    for t, e, end in rows:
        d = e.get("dur", 1.5)
        if e.get("at", 0) != -9 and d > 0.3 and t < end and e.get("text", "").strip() and not e.get("soft"):
            a = int(rng.uniform(2, 80) * SR)
            bed.put(pen[a : a + int(d * SR)], t, -9 if e.get("font", "hand") == "hand" else -13, rng.uniform(-0.2, 0.2), 0.03, 0.12)
        if "scrape" in e:
            s = (t - e.get("at", 0) if e.get("kind") != "ink" else t) + e["scrape"]
            if s < end:
                a = int(rng.uniform(1, 35) * SR)
                bed.put(knife[a : a + int(e.get("scrape_dur", 1.6) * SR)], s, -3, 0.05, 0.03, 0.15)
        if "hole" in e:
            s = t - e["at"] + e["hole"]
            if s < end:
                bed.put(tear[int(0.8 * SR) : int(2.0 * SR)], s, -2, 0.1, 0.01, 0.25)


def guns(bed, a, b, n, level, spread=0.8):
    a, b = at(a), at(b)
    for t in np.sort(rng.uniform(a, b, n)):
        bed.put(boom(0, rng.uniform(38, 62)), t, level + rng.uniform(-6, 2), rng.uniform(-spread, spread), 0.002, 0.4)


def steps(bed, a, b, level):
    bed.air("marche", a, b, level, skip=3.0, rise=1.0, fall=1.2)


def pieces(bed, a, b, rate, level):
    """Lead feet on wood."""
    s = sound("pions")
    a, b = at(a), at(b)
    for t in np.arange(a, b, 1 / rate):
        k = int(rng.uniform(1, 46) * SR)
        bed.put(s[k : k + int(0.30 * SR)], t + rng.uniform(-0.05, 0.05), level + rng.uniform(-5, 2), rng.uniform(-0.6, 0.6), 0.005, 0.15)


def scenes():
    bed = Bed()
    pens(bed)
    bed.air("feu", 0.0, "p9", -19, rise=3)
    bed.put(low(41.2, 9), at("p3") - 0.5, -2, 0, 2, 3)
    bed.air("mer", "b3|2", "b5", -14)
    bed.air("feu", "b9", "b11-0.3", -17)
    bed.air("foule", "b11|1", "b12-0.2", -15, skip=20)
    bed.air("gros_feu", "b12|3", "b13-0.1", -10)
    bed.air("mer2", "b13", "b14-0.2", -9)
    guns(bed, "b15", "b17", 11, -7)
    bed.air("pluie", "b16", "b17", -16)
    bed.hit("canon", "b20", 2, 0.1)
    bed.hit("salve", "b20+0.9", -4, -0.3)
    bed.air("foule", "b19|1", "b20|1", -15, skip=60)
    bed.air("galop", "b22", "b22|2", -10)
    # Italy
    pieces(bed, "i1|1", "i1|2+1", 3, -9)
    pieces(bed, "i2|2", "i4>+0.5", 9, -11)
    steps(bed, "i2|2", "i4>", -20)
    guns(bed, "i2|2+1.2", "i3|1", 9, -9)
    guns(bed, "i4|2", "i4>+0.5", 8, -8)
    bed.hit("salve", "i4|3", -8, 0.3)
    guns(bed, "i5", "i7-0.6", 9, -11)
    bed.put(low(36.7, 5.5), at("i7") - 0.4, -1, 0, 1.2, 2.5)
    bed.hit("tonnerre", "i9+0.9", -4, 0, skip=6, long=6, fall=3)
    bed.air("mer", "i11", "e1-0.2", -17)
    guns(bed, "e3", "e4", 5, -12)
    bed.air("blizzard", "e4", "e5>", -20)
    bed.put(boom(0, 34) * 2.2, at("e6") - 0.1, 3, 0, 0.002, 0.8)
    bed.air("gros_feu", "e6", "e7", -14)
    bed.air("foule", "e7|1", "e8-0.2", -13, skip=40)
    guns(bed, "e7|2", "e8-0.2", 4, -6)
    bed.put(low(32.7, 24), at("e8") - 0.5, 0, 0, 3, 4)
    bed.air("mer", "e8|1", "e9-0.1", -10)
    bed.air("mer2", "e10", "e11", -13)
    bed.air("foule", "r2|1-0.2", "r3-0.2", -8, skip=75, rise=0.4)
    bed.air("tambour", "r3|3", "r4", -10, skip=36, rise=0.3)
    # Consulate
    bed.air("blizzard", "c1|2", "c4-0.4", -17)
    guns(bed, "c4", "m1-0.5", 12, -9)
    bed.put(low(36.7, 6), at("s1") - 0.5, -1, 0, 1.5, 2.5)
    bed.air("gros_feu", "s5|2", "s7-0.2", -11)
    bed.put(boom(0, 33) * 2.4, at("s5|2") + 3.1, 4, 0, 0.002, 0.8)
    bed.air("blizzard", "s7", "s8-0.2", -13)
    bed.put(boom(0, 40) * 1.6, at("d1|1") + 1.1, 1, -0.2, 0.002, 0.6)
    bed.air("tambour", "d2|1", "d2|1+1.9", -14, skip=64, rise=0.2, fall=0.1)
    bed.hit("salve", "d2|1+2.1", -2, 0.1)
    # Empire
    bed.air("cloches", "x3", "x4", -15, skip=4)
    bed.air("mer2", "n1", "n2-0.2", -15)
    guns(bed, "n1|2", "n2-0.2", 12, -7)
    bed.air("blizzard", "a1-0.6", "a5|1+1", -18, rise=3)
    bed.put(low(38.9, 24), at("a1") - 0.5, -5, 0, 3, 4)
    pieces(bed, "a3", "a3+5", 8, -13)
    pieces(bed, "a4+1", "a4|2", 10, -14)
    steps(bed, "a4", "a6+2", -19)
    bed.air("tambour", "a5|1-0.4", "a6|1", -15, skip=36, rise=1.2)
    guns(bed, "a4|2", "a5|1", 4, -14)
    guns(bed, "a5|1+1", "a7|1", 24, -7)
    bed.air("bataille", "a5|1+2", "a7|2", -17, rise=2, fall=3)
    bed.hit("salve", "a6", -8, -0.4)
    bed.hit("salve", "a6|2", -9, 0.4)
    bed.air("blizzard", "a7", "a9", -21)
    guns(bed, "k1|1", "k1|3", 8, -9)
    bed.air("blizzard", "k5-0.3", "k8-0.3", -9)
    guns(bed, "k5|1", "k6", 12, -6)
    bed.air("galop", "k5|2", "k6", -10)
    bed.air("mer", "k8", "k9-0.2", -19)
    # Wear
    bed.air("gros_feu", "o3|4", "o4>+0.5", -10)
    bed.air("foule", "sp2", "sp2|1", -12, skip=100)
    bed.hit("salve", "sp2|1+1.2", -3, 0.2)
    bed.hit("salve", "sp2|3+1.1", -7, 0.3)
    guns(bed, "sp3", "sp4-0.3", 7, -9)
    bed.put(low(34.6, 18), at("sp4") - 0.4, -2, 0, 2, 4)
    guns(bed, "w1", "w2-0.3", 12, -8)
    steps(bed, "m4", "ru2-0.3", -17)
    pieces(bed, "ru3", "ru5", 12, -12)
    steps(bed, "ru3", "ru5>", -16)
    guns(bed, "ru6", "ru7-0.4", 30, -5)
    bed.air("bataille", "ru6", "ru7-0.4", -15)
    bed.air("gros_feu", "ru7|1+0.3", "ru8-0.2", -10)
    bed.air("blizzard", "ru8|1-1", "#n-0.3", -7, rise=4, fall=4)
    pieces(bed, "ru8", "ru8>", 5, -14)
    pieces(bed, "ru9|2", "ru10", 3, -15)
    # Fall
    steps(bed, "l1", "l2-0.3", -18)
    guns(bed, "l2", "l3-0.3", 22, -6)
    bed.air("bataille", "l2", "l3-0.3", -16)
    bed.air("galop", "l3", "l3|2", -13)
    bed.air("mer", "l6", "l8-0.3", -14)
    bed.hit("pions", "l7|1", -4, 0, skip=5, long=0.5)
    steps(bed, "l10", "l11", -17)
    pieces(bed, "l10+0.4", "l10|2", 7, -11)
    bed.air("foule", "l10|1", "l11", -17, skip=10)
    bed.air("foule", "l12|1-0.2", "wa1-0.4", -13, skip=75, rise=0.5)
    bed.air("pluie", "wa1-0.5", "wa2|1+1", -11, rise=2.5, fall=4)
    steps(bed, "wa1|3", "wa2", -15)
    bed.hit("canon", "wa2|1+0.5", -1, -0.2)
    guns(bed, "wa2|1+1", "wa5>+0.2", 62, -7)
    bed.air("bataille", "wa3", "wa5>+0.1", -15, fall=0.4)
    bed.air("tambour", "wa3|2", "wa3|3+0.5", -13, skip=36)
    bed.air("galop", "wa3|3+0.3", "wa4+0.2", -9)
    bed.air("galop", "wa4|1", "wa5-0.2", -8)
    for k in range(5):
        bed.hit("salve", f"wa4|2+{0.4 + k * 1.3:.1f}", -7, rng.uniform(-0.6, 0.6))
    bed.air("tambour", "wa5|1", "wa5|2-0.2", -10, skip=36, rise=0.8, fall=0.1)
    bed.air("blizzard", "wa7", "wa9", -17)
    bed.put(low(36.7, 17), at("wa9") - 0.4, -4, 0, 2, 4)
    # The island
    bed.air("mer2", "#general", "h5-0.3", -12)
    bed.air("pluie", "h5", "h5|2", -15)
    bed.air("feu", "h5|2", "h7", -19)
    bed.air("mer", "h7", "#nom-0.2", -15, rise=3)
    bed.air("blizzard", "h9", "#nom-0.2", -15, rise=3, fall=3)
    bed.air("cloches", "g3", "g4-0.3", -16, skip=4)
    bed.air("foule", "g3|1", "g4-0.3", -22, skip=15)
    bed.put(low(32.7, 40), at("g9") - 0.5, -1, 0, 3, 8)
    bed.hit("pions", "g9+0.6", -9, 0, skip=5, long=0.5)
    bed.air("feu", "#fin", "z6", -20)
    bed.put(low(41.2, 12), at("z6") - 0.3, -6, 0, 3, 5)
    return bed.a


# ---------------------------------------------------------------- mix

def voices():
    out = np.zeros(N, "f4")
    warm = signal.butter(2, 95 / SR * 2, "high", output="sos")
    body = signal.iirpeak(190 / SR * 2, 0.9)
    air = signal.butter(1, 6500 / SR * 2, "high", output="sos")
    tails = np.zeros(N, "f4")
    for x, t in zip(LINES, CUES):
        a = load(x)[0].astype("f4")
        a = signal.sosfilt(warm, a)
        a = a + 0.16 * signal.lfilter(*body, a) + 0.10 * signal.sosfilt(air, a)
        a *= 0.105 / (np.sqrt((a[np.abs(a) > 0.01] ** 2).mean()) + 1e-6)
        i = int(t * SR)
        out[i : i + len(a)] += a.astype("f4")
        if x["voice"] != "n":  # documents are read in a larger room
            tails[i : i + len(a)] += a.astype("f4")
    n = int(1.5 * SR)
    k = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 4.6)[:, None]
    k = signal.sosfilt(signal.butter(2, [220 / SR * 2, 4200 / SR * 2], "band", output="sos"), k, axis=0)
    k /= np.sqrt((k**2).sum(0))
    room = np.column_stack([signal.oaconvolve(tails * 0.30 + out * 0.030, k[:, c])[:N] for c in (0, 1)])
    return out, room.astype("f4")


def smooth_env(v, up=0.12, down=0.55):
    hop = SR // 50
    e = np.sqrt((v[: len(v) // hop * hop].reshape(-1, hop) ** 2).mean(1))
    on = (signal.convolve(e > 0.008, np.ones(21), "same") > 0).astype("f8")  # bridge the gaps between words
    out = np.zeros_like(on)
    y = 0.0
    for i, x in enumerate(on):
        y += (x - y) * (1 - np.exp(-1 / 50 / (up if x > y else down)))
        out[i] = y
    return np.interp(np.arange(len(v)), np.arange(len(out)) * hop, out).astype("f4")


def write(path, a):
    cmd = f"ffmpeg -v error -y -f f32le -ar {SR} -ac {a.shape[1] if a.ndim > 1 else 1} -i - -c:a pcm_s24le {path}"
    sp.run(cmd.split(), input=a.astype("<f4").tobytes(), check=True)


def main():
    Path("out").mkdir(exist_ok=True)
    v, room = voices()
    duck = smooth_env(v)[:, None]
    m, s = music(), scenes()
    print("music", round(20 * np.log10(np.sqrt((m**2).mean())), 1), "scenes", round(20 * np.log10(np.sqrt((s**2).mean())), 1), flush=True)
    # under speech the orchestra also leaves room around the consonants
    dip = signal.sosfilt(signal.butter(2, [900 / SR * 2, 3600 / SR * 2], "band", output="sos"), m, axis=0)
    m = (m - dip * 0.38 * duck) * (db(3) + (db(-12.5) - db(3)) * duck)
    s = s * (db(0) + (db(-11) - db(0)) * duck)
    bed = m * 1.15 + s
    hop = SR // 20  # whatever happens on the field, the voice stays well above it
    e = np.sqrt(signal.convolve((bed[: len(bed) // hop * hop].reshape(-1, hop * 2) ** 2).mean(1), np.ones(7) / 7, "same") + 1e-12)
    over = np.minimum(1.0, 0.105 * db(-12) / e)
    over = np.interp(np.arange(len(bed)), np.arange(len(over)) * hop, over).astype("f4")[:, None]
    bed *= 1 - duck * (1 - over)
    mix = v[:, None] * 1.0 + room + bed
    mix = mix[: int(TOTAL * SR)]
    t = np.arange(len(mix)) / SR
    mix *= np.clip((TOTAL - t) / 2.6, 0, 1)[:, None]
    write("build/voice_raw.wav", v[: len(mix)])
    write("build/mix_raw.wav", mix * 0.8)
    # one gain for the whole film, so that quiet stays quiet; only the peaks are held
    squeeze = "acompressor=threshold=-14dB:ratio=1.8:attack=15:release=250"
    heard = sp.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af", squeeze + ",ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    level = float(heard[heard.rindex("I:") :].split()[1])
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/mix_raw.wav", "-af",
            f"{squeeze},volume={-16.0 - level:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=80:level=false,aresample=48000", "-c:a", "pcm_s24le", "out/mix.wav"], check=True)
    print("MIX DONE", round(len(mix) / SR, 2))


if __name__ == "__main__":
    main()

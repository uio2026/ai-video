"""Every music example in the film, as note data.

An example is a list of events plus marks for the picture. Each event:
  t, d   start and length in seconds (from the start of the example)
  f      frequency in Hz (exact; the source of truth for sound, picture and verification)
  m      MIDI number (fractional for microtones), or None for unpitched sounds
  v      velocity 0..1
  ins    instrument: piano, sine, organ, partial, pluck, metal, gong, flute, tanpura, kick, snare, hat, click
  role   what the picture does with it: mel (melody), acc (accompaniment), bass, drone, perc, ...
Marks are (time, kind, value) tuples the picture reads: chord symbols, sections, beats, labels.
"""
import re
import numpy as np

A4 = 440.0
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    """'C4' -> 60, 'F#3' -> 54, 'Bb2' -> 46, 'Ed4' (half-flat, 'd') -> 63.5."""
    m = re.fullmatch(r"([A-G])(#|b|d)?(-?\d)", name)
    if not m:
        raise ValueError(name)
    acc = {"#": 1, "b": -1, "d": -0.5, None: 0}[m.group(2)]
    return 12 * (int(m.group(3)) + 1) + PC[m.group(1)] + acc


def hz(m):
    return A4 * 2 ** ((m - 69) / 12)


class Ex:
    def __init__(self, name, bpm=None, beats_per_bar=4):
        self.name, self.bpm, self.bpb = name, bpm, beats_per_bar
        self.events, self.marks = [], []
        self.length = 0.0

    @property
    def beat(self):
        return 60.0 / self.bpm

    def add(self, t, d, pitch=None, v=0.7, ins="piano", role="mel", f=None, **kw):
        if isinstance(pitch, str):
            pitch = midi(pitch)
        if f is None and pitch is not None:
            f = hz(pitch)
        e = dict(t=float(t), d=float(d), m=None if pitch is None else float(pitch), f=f, v=v, ins=ins, role=role)
        e.update(kw)
        self.events.append(e)
        self.length = max(self.length, t + d)
        return e

    def b(self, beats):
        return beats * self.beat

    def nb(self, beat, dur, pitch, **kw):
        """Add by beats."""
        return self.add(self.b(beat), self.b(dur), pitch, **kw)

    def chord(self, t, d, pitches, v=0.6, roll=0.0, role="acc", **kw):
        for i, p in enumerate(pitches):
            self.add(t + i * roll, d - i * roll, p, v=v, role=role, **kw)

    def line(self, start_beat, items, role="mel", v=0.7, legato=0.95, **kw):
        """items: list of (pitch or None for rest, beats)."""
        b = start_beat
        for p, n in items:
            if p is not None:
                for q in (p if isinstance(p, (list, tuple)) else [p]):
                    self.add(self.b(b), self.b(n) * legato, q, v=v, role=role, **kw)
            b += n
        return b

    def mark(self, t, kind, value):
        self.marks.append((float(t), kind, value))

    def end(self, length):
        self.length = max(self.length, length)
        return self


def P(s):
    """'E4 E4 F4 G4' -> list of names."""
    return s.split()


EX = {}


def ex(fn):
    e = fn()
    EX[e.name] = e
    return fn


# ------------------------------------------------------------------------------------------- opening
def _motif(name, full=False):
    e = Ex(name, bpm=84)
    chords = [("C", ["C3", "G3", "E4", "G3", "C4", "G3", "E4", "G3"]),
              ("G/B", ["B2", "G3", "D4", "G3", "B3", "G3", "D4", "G3"]),
              ("Am", ["A2", "E3", "C4", "E3", "A3", "E3", "C4", "E3"]),
              ("F", ["F2", "C3", "A3", "C3", "F3", "C3", "A3", "C3"])]
    for bar, (sym, arp) in enumerate(chords):
        e.mark(e.b(bar * 4), "chord", sym)
        for i, p in enumerate(arp):
            e.nb(bar * 4 + i * 0.5, 4 - i * 0.5 if i == 0 else 0.6, p, v=0.42 if i else 0.5, role="acc")
    mel = [("E5", 2), ("D5", 1), ("C5", 1), ("D5", 3), ("G4", 1), ("C5", 2), ("B4", 1), ("A4", 1), ("A4", 2), ("G4", 2)]
    e.line(0, mel, v=0.62)
    if full:
        e.mark(e.b(16), "chord", "C")
        e.chord(e.b(16), 4.5, ["C2", "G2", "C3", "E3", "G3", "C4", "E4", "G4", "C5"], v=0.5, roll=0.05)
        e.nb(16, 4.5 / e.beat, "E5", v=0.6)
        return e.end(e.b(16) + 4.5)
    return e.end(e.b(16) + 0.4)


ex(lambda: _motif("open_motif"))
ex(lambda: _motif("finale", full=True))


@ex
def title_chord():
    e = Ex("title_chord", bpm=60)
    e.chord(0.0, 4.6, ["C2", "G2", "E3", "G3", "D4", "E4", "G4", "C5"], v=0.48, roll=0.07)
    e.mark(0, "chord", "Cadd9")
    return e.end(4.8)


CIRCLE = ["C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"]


def _chime(n):
    """Chapter chimes climb the circle of fifths: chapter n sounds a rolled major triad on the n-th key."""
    e = Ex(f"chime_{n}", bpm=60)
    root = CIRCLE[n % 12]
    r = midi(root + "4")
    if r > 66:
        r -= 12
    pitches = [r - 12, r, r + 4, r + 7, r + 12]
    e.chord(0.0, 2.6, pitches, v=0.36, roll=0.06)
    e.mark(0, "key", root)
    return e.end(2.7)


for _n in range(1, 15):
    EX[f"chime_{_n}"] = _chime(_n)


# ------------------------------------------------------------------------------------------- sound
@ex
def sine_220():
    e = Ex("sine_220", bpm=60)
    e.add(0, 1.8, f=220.0, pitch=midi("A3"), ins="sine", v=0.75)
    return e.end(1.8)


@ex
def sine_440():
    e = Ex("sine_440", bpm=60)
    e.add(0, 1.8, f=440.0, pitch=midi("A4"), ins="sine", v=0.75)
    return e.end(1.8)


@ex
def sine_loud():
    e = Ex("sine_loud", bpm=60)
    e.add(0, 1.3, f=440.0, pitch=midi("A4"), ins="sine", v=0.22, label="soft")
    e.add(1.55, 1.3, f=440.0, pitch=midi("A4"), ins="sine", v=0.85, label="loud")
    return e.end(2.85)


@ex
def timbre_three():
    e = Ex("timbre_three", bpm=60)
    e.add(0.0, 1.7, "A4", ins="sine", v=0.7, label="pure tone")
    e.add(2.1, 1.7, "A4", ins="piano", v=0.62, label="piano")
    e.add(4.2, 1.7, "A4", ins="pluck", v=0.8, label="plucked string")
    return e.end(5.9)


@ex
def octave_pair():
    e = Ex("octave_pair", bpm=60)
    e.add(0.0, 1.1, "A3", v=0.6)
    e.add(1.3, 1.1, "A4", v=0.6)
    e.add(2.7, 2.2, "A3", v=0.58)
    e.add(2.7, 2.2, "A4", v=0.58)
    return e.end(4.9)


@ex
def harmonic_series():
    """Rungs 1-8 above C2, each entering 0.8 s after the last and held, so the ladder builds into one tone."""
    e = Ex("harmonic_series", bpm=60)
    f1 = hz(midi("C2"))
    names = ["C2", "C3", "G3", "C4", "E4", "G4", "B♭4", "C5"]
    for n in range(1, 9):
        t = (n - 1) * 0.85
        m = 69 + 12 * np.log2(f1 * n / 440.0)
        e.add(t, 7.6 - t, f=f1 * n, pitch=m, ins="partial", v=0.8 / n ** 0.45, role="partial", n=n, label=names[n - 1])
    return e.end(7.6)


def _ratio(name, num, den, label):
    e = Ex(name, bpm=60)
    f0 = hz(midi("C4"))
    f1 = f0 * num / den
    m1 = 69 + 12 * np.log2(f1 / 440)
    e.add(0.0, 0.75, f=f0, pitch=60, ins="organ", v=0.6)
    e.add(0.85, 0.75, f=f1, pitch=m1, ins="organ", v=0.6)
    e.add(1.75, 1.7, f=f0, pitch=60, ins="organ", v=0.55)
    e.add(1.75, 1.7, f=f1, pitch=m1, ins="organ", v=0.55)
    e.mark(0, "ratio", label)
    return e.end(3.45)


EX["ratio_fifth"] = _ratio("ratio_fifth", 3, 2, "3:2")
EX["ratio_fourth"] = _ratio("ratio_fourth", 4, 3, "4:3")
EX["ratio_third"] = _ratio("ratio_third", 5, 4, "5:4")


# ------------------------------------------------------------------------------------------- keyboard and staff
@ex
def chromatic():
    e = Ex("chromatic", bpm=60)
    for i in range(13):
        e.add(i * 0.32, 0.36 if i < 12 else 1.0, 60 + i, v=0.55)
    return e.end(12 * 0.32 + 1.0)


@ex
def ode_to_joy():
    e = Ex("ode_to_joy", bpm=126)
    q = 1
    mel = [("E4", q), ("E4", q), ("F4", q), ("G4", q), ("G4", q), ("F4", q), ("E4", q), ("D4", q),
           ("C4", q), ("C4", q), ("D4", q), ("E4", q), ("E4", 1.5), ("D4", 0.5), ("D4", 2),
           ("E4", q), ("E4", q), ("F4", q), ("G4", q), ("G4", q), ("F4", q), ("E4", q), ("D4", q),
           ("C4", q), ("C4", q), ("D4", q), ("E4", q), ("D4", 1.5), ("C4", 0.5), ("C4", 2)]
    b = 0
    for i, (p, n) in enumerate(mel):
        e.nb(b, n * (0.92 if n < 2 else 1.2), p, v=0.6, idx=i, at=b, beats=n)
        b += n
    return e.end(e.b(32) + 0.5)


# ------------------------------------------------------------------------------------------- intervals
INTERVALS = [(1, "minor 2nd", "小二度"), (2, "major 2nd", "大二度"), (3, "minor 3rd", "小三度"), (4, "major 3rd", "大三度"),
             (5, "perfect 4th", "纯四度"), (6, "tritone", "三全音"), (7, "perfect 5th", "纯五度"),
             (9, "major 6th", "大六度"), (10, "minor 7th", "小七度"), (12, "octave", "八度")]


@ex
def intervals():
    e = Ex("intervals", bpm=60)
    t = 0.0
    for k, (s, en, zh) in enumerate(INTERVALS):
        e.mark(t, "interval", k)
        e.add(t, 0.36, 60, v=0.56)
        e.add(t + 0.38, 0.36, 60 + s, v=0.56)
        e.add(t + 0.80, 0.95, 60, v=0.52)
        e.add(t + 0.80, 0.95, 60 + s, v=0.52)
        t += 1.95
    return e.end(t)


# ------------------------------------------------------------------------------------------- scales
def _scale(name, start, steps, updown=False, dt=0.3, last=1.1, v=0.56):
    e = Ex(name, bpm=60)
    ms = [midi(start)]
    for s in steps:
        ms.append(ms[-1] + s)
    seq = ms + (ms[-2::-1] if updown else [])
    for i, m in enumerate(seq):
        e.add(i * dt, last if i == len(seq) - 1 else dt * 1.05, m, v=v, deg=(i if i < len(ms) else len(seq) - 1 - i))
    return e.end((len(seq) - 1) * dt + last)


MAJOR = [2, 2, 1, 2, 2, 2, 1]
MINOR = [2, 1, 2, 2, 1, 2, 2]
EX["c_major_scale"] = _scale("c_major_scale", "C4", MAJOR, updown=True, dt=0.27)
EX["g_major_scale"] = _scale("g_major_scale", "G3", MAJOR, dt=0.32)
EX["a_minor_scale"] = _scale("a_minor_scale", "A3", MINOR, updown=True, dt=0.27)


@ex
def scale_to_seven():
    e = Ex("scale_to_seven", bpm=60)
    for i, p in enumerate(P("C4 D4 E4 F4 G4 A4 B4")):
        e.add(i * 0.34, 1.7 if i == 6 else 0.36, p, v=0.56, deg=i)
    return e.end(6 * 0.34 + 1.7)


@ex
def scale_home():
    e = Ex("scale_home", bpm=60)
    e.add(0, 1.6, "C5", v=0.6, deg=7)
    e.add(0, 1.6, "C3", v=0.4, role="bass")
    e.add(0, 1.6, "G3", v=0.32, role="acc")
    e.add(0, 1.6, "E4", v=0.32, role="acc")
    return e.end(1.7)


def _twinkle(name, minor):
    e = Ex(name, bpm=120)
    third, sixth = ("Eb4", "Ab4") if minor else ("E4", "A4")
    mel = [("C4", 1), ("C4", 1), ("G4", 1), ("G4", 1), (sixth, 1), (sixth, 1), ("G4", 2),
           ("F4", 1), ("F4", 1), (third, 1), (third, 1), ("D4", 1), ("D4", 1), ("C4", 2)]
    e.line(0, mel, v=0.64, legato=0.9)
    if minor:
        ch = [("Cm", ["C3", "G3", "Eb3"]), ("Fm", ["F2", "C3", "Ab3"]), ("Cm", ["C3", "G3", "Eb3"]),
              ("Fm", ["F2", "C3", "Ab3"]), ("Cm", ["C3", "G3", "Eb3"]), ("G", ["G2", "D3", "B3"]), ("Cm", ["C3", "G3", "Eb3"])]
    else:
        ch = [("C", ["C3", "G3", "E3"]), ("F", ["F2", "C3", "A3"]), ("C", ["C3", "G3", "E3"]),
              ("F", ["F2", "C3", "A3"]), ("C", ["C3", "G3", "E3"]), ("G", ["G2", "D3", "B3"]), ("C", ["C3", "G3", "E3"])]
    slots = [(0, 4), (4, 2), (6, 2), (8, 2), (10, 2), (12, 2), (14, 2)]
    for (b, n), (sym, ps) in zip(slots, ch):
        e.mark(e.b(b), "chord", sym)
        e.chord(e.b(b), e.b(n) * 0.95, ps, v=0.36)
    return e.end(e.b(16) + 0.5)


EX["twinkle_major"] = _twinkle("twinkle_major", False)
EX["twinkle_minor"] = _twinkle("twinkle_minor", True)


@ex
def pentatonic_tune():
    """An original tune on the black keys alone (G-flat major pentatonic: gong shang jue zhi yu = Gb Ab Bb Db Eb)."""
    e = Ex("pentatonic_tune", bpm=96)
    mel = [("Db5", 1), ("Bb4", 0.5), ("Db5", 0.5), ("Eb5", 1), ("Db5", 1),
           ("Bb4", 1), ("Ab4", 0.5), ("Gb4", 0.5), ("Ab4", 2),
           ("Bb4", 1), ("Db5", 0.5), ("Bb4", 0.5), ("Ab4", 1), ("Gb4", 1),
           ("Eb4", 1), ("Gb4", 1), ("Gb4", 2)]
    e.line(0, mel, v=0.62, legato=0.92)
    for bar in range(4):
        e.chord(e.b(bar * 4), e.b(4) * 0.98, ["Gb2", "Db3"], v=0.33, role="drone")
    return e.end(e.b(16) + 0.6)


@ex
def fifths_climb():
    e = Ex("fifths_climb", bpm=60)
    m = 60
    for i in range(13):
        pc = (7 * i) % 12
        mm = 60 + pc if i < 12 else 72
        e.add(i * 0.42, 1.2 if i == 12 else 0.46, mm, v=0.55, step=i)
    return e.end(12 * 0.42 + 1.2)


# ------------------------------------------------------------------------------------------- chords
@ex
def triad_c():
    e = Ex("triad_c", bpm=60)
    for i, p in enumerate(P("C4 E4 G4")):
        e.add(i * 0.45, 0.5, p, v=0.55)
    e.chord(1.45, 1.7, P("C4 E4 G4"), v=0.55, role="mel")
    return e.end(3.15)


def _block(name, ps, sym):
    e = Ex(name, bpm=60)
    e.chord(0.0, 1.8, ps, v=0.56, roll=0.04, role="mel")
    e.mark(0, "chord", sym)
    return e.end(1.85)


EX["chord_major"] = _block("chord_major", P("C4 E4 G4"), "C")
EX["chord_minor"] = _block("chord_minor", P("C4 Eb4 G4"), "Cm")
EX["chord_dim"] = _block("chord_dim", P("C4 Eb4 Gb4"), "C°")
EX["chord_aug"] = _block("chord_aug", P("C4 E4 G#4"), "C+")

DIATONIC = [("I", "C", P("C4 E4 G4")), ("ii", "Dm", P("D4 F4 A4")), ("iii", "Em", P("E4 G4 B4")),
            ("IV", "F", P("F4 A4 C5")), ("V", "G", P("G4 B4 D5")), ("vi", "Am", P("A4 C5 E5")),
            ("vii°", "B°", P("B4 D5 F5")), ("I", "C", P("C5 E5 G5"))]


@ex
def diatonic_chords():
    e = Ex("diatonic_chords", bpm=60)
    for i, (rn, sym, ps) in enumerate(DIATONIC):
        e.mark(i * 0.78, "chord", i)
        e.chord(i * 0.78, 1.6 if i == 7 else 0.74, ps, v=0.52, role="mel")
    return e.end(7 * 0.78 + 1.6)


# ------------------------------------------------------------------------------------------- harmony
def _prog(name, chords, dur=1.05, last=2.0, bass_v=0.48, v=0.5):
    e = Ex(name, bpm=60)
    t = 0.0
    for i, (rn, ps) in enumerate(chords):
        d = last if i == len(chords) - 1 else dur
        e.mark(t, "chord", rn)
        e.add(t, d * 0.98, ps[0], v=bass_v, role="bass")
        for p in ps[1:]:
            e.add(t, d * 0.98, p, v=v, role="acc")
        t += d
    return e.end(t + 0.1)


C_ = ("I", P("C3 E4 G4 C5"))
F_ = ("IV", P("F2 F4 A4 C5"))
G_ = ("V", P("G2 D4 G4 B4"))
G7_ = ("V7", P("G2 F4 B4 D5"))
Am_ = ("vi", P("A2 E4 A4 C5"))
EX["i_iv_v_i"] = _prog("i_iv_v_i", [C_, F_, G_, C_], dur=1.25, last=2.2)
EX["cad_authentic"] = _prog("cad_authentic", [C_, F_, G7_, C_])
EX["cad_plagal"] = _prog("cad_plagal", [C_, F_, C_], dur=1.25)
EX["cad_half"] = _prog("cad_half", [C_, Am_, F_, G_])
EX["cad_deceptive"] = _prog("cad_deceptive", [C_, F_, G7_, Am_])


@ex
def v7_i():
    e = Ex("v7_i", bpm=60)
    e.mark(0, "chord", "V7")
    for p in P("G2 B3 F4 D5"):
        e.add(0, 1.9, p, v=0.52, role="acc" if p != "G2" else "bass")
    e.mark(2.0, "chord", "I")
    for p in P("C3 C4 E4 C5"):
        e.add(2.0, 2.4, p, v=0.52, role="acc" if p != "C3" else "bass")
    return e.end(4.5)


@ex
def pop_progression():
    e = Ex("pop_progression", bpm=104)
    prog = [("I", "C", "C2", P("E4 G4 C5")), ("V", "G", "G1", P("D4 G4 B4")),
            ("vi", "Am", "A1", P("E4 A4 C5")), ("IV", "F", "F1", P("F4 A4 C5"))]
    for bar, (rn, sym, bass, ps) in enumerate(prog):
        b0 = bar * 4
        e.mark(e.b(b0), "chord", rn)
        bm = midi(bass) + 12
        for bb, dd in ((0, 1.5), (1.5, 0.5), (2, 1.5), (3.5, 0.5)):
            e.nb(b0 + bb, dd * 0.9, bm if bb in (0, 2) else bm + 12, v=0.5, role="bass")
        for bb, dd in ((0, 1.4), (1.5, 0.9), (2.5, 0.4), (3, 0.9)):
            e.chord(e.b(b0 + bb), e.b(dd), ps, v=0.42 if bb else 0.5)
        for k in range(8):
            e.add(e.b(b0 + k * 0.5), 0.08, None, ins="hat", v=0.32 if k % 2 else 0.42, role="perc")
        for bb in (0, 2.5):
            e.add(e.b(b0 + bb), 0.3, None, ins="kick", v=0.6, role="perc")
        for bb in (1, 3):
            e.add(e.b(b0 + bb), 0.3, None, ins="snare", v=0.42, role="perc")
    e.mark(e.b(16), "chord", "I")
    e.add(e.b(16), 1.8, "C3", v=0.5, role="bass")
    e.chord(e.b(16), 1.8, P("E4 G4 C5"), v=0.48)
    e.add(e.b(16), 0.3, None, ins="kick", v=0.6, role="perc")
    return e.end(e.b(16) + 1.9)


@ex
def ii_v_i_jazz():
    e = Ex("ii_v_i_jazz", bpm=60)
    chords = [("ii7", "Dm9", "D3", P("F4 A4 C5 E5"), 0.0, 1.9),
              ("V7", "G13", "G2", P("F4 B4 E5"), 2.0, 1.9),
              ("Imaj7", "Cmaj9", "C3", P("E4 G4 B4 D5"), 4.0, 3.2)]
    for rn, sym, bass, ps, t, d in chords:
        e.mark(t, "chord", rn)
        e.add(t, d, bass, v=0.5, role="bass")
        e.chord(t + 0.03, d, ps, v=0.44, roll=0.035)
    return e.end(7.3)


# ------------------------------------------------------------------------------------------- rhythm
def _tempo(name, bpm, n):
    e = Ex(name, bpm=bpm)
    for i in range(n):
        e.add(e.b(i), 0.1, None, ins="click", v=0.8, role="perc", beat=i)
        e.mark(e.b(i), "beat", i)
    return e.end(e.b(n))


EX["tempo_60"] = _tempo("tempo_60", 60, 4)
EX["tempo_120"] = _tempo("tempo_120", 120, 8)


@ex
def beat_44():
    e = Ex("beat_44", bpm=100)
    for bar in range(2):
        b0 = bar * 4
        e.chord(e.b(b0), e.b(4) * 0.95, P("C3 G3 C4 E4"), v=0.45)
        for k in range(8):
            e.add(e.b(b0 + k * 0.5), 0.08, None, ins="hat", v=0.4 if k % 2 == 0 else 0.28, role="perc")
        for bb in range(4):
            e.mark(e.b(b0 + bb), "beat", bb)
        for bb in (0, 2):
            e.add(e.b(b0 + bb), 0.3, None, ins="kick", v=0.78 if bb == 0 else 0.6, role="perc")
        for bb in (1, 3):
            e.add(e.b(b0 + bb), 0.3, None, ins="snare", v=0.5, role="perc")
    return e.end(e.b(8) + 0.4)


@ex
def waltz_34():
    e = Ex("waltz_34", bpm=168, beats_per_bar=3)
    bars = [("C2", P("E4 G4 C5"), "E5", None), ("G2", P("E4 G4 C5"), "D5", ["D5", "E5", "F5"]),
            ("G2", P("F4 G4 B4"), "D5", None), ("C2", P("E4 G4 C5"), "C5", None)]
    for bar, (bass, ps, mel, run) in enumerate(bars):
        b0 = bar * 3
        e.nb(b0, 0.95, bass, v=0.55, role="bass")
        for bb in (1, 2):
            e.chord(e.b(b0 + bb), e.b(0.7), ps, v=0.36)
        for bb in range(3):
            e.mark(e.b(b0 + bb), "beat", bb)
        if run:
            for i, p in enumerate(run):
                e.nb(b0 + i, 0.95, p, v=0.58)
        else:
            e.nb(b0, 2.85, mel, v=0.58)
    return e.end(e.b(12) + 0.6)


@ex
def note_values():
    e = Ex("note_values", bpm=100)
    rows = [(4, "whole"), (2, "half"), (1, "quarter"), (0.5, "eighth")]
    b = 0
    for r, (val, name) in enumerate(rows):
        e.mark(e.b(b), "row", r)
        n = int(4 / val)
        for k in range(n):
            e.nb(b + k * val, val * 0.9, "G4", v=0.5, row=r)
        for k in range(4):
            e.add(e.b(b + k), 0.08, None, ins="click", v=0.38, role="perc")
        b += 4
    return e.end(e.b(16) + 0.3)


def _groove(name, hits):
    e = Ex(name, bpm=100)
    for bar in range(2):
        b0 = bar * 4
        for k in range(4):
            e.add(e.b(b0 + k), 0.08, None, ins="hat", v=0.32, role="perc")
            e.mark(e.b(b0 + k), "beat", k)
        for h in hits:
            e.nb(b0 + h, 0.42, "C3", v=0.6, role="bass", step=int(round(h * 2)) + bar * 8)
            e.chord(e.b(b0 + h), e.b(0.42), P("E4 G4 C5"), v=0.46, step=int(round(h * 2)) + bar * 8)
            e.add(e.b(b0 + h), 0.3, None, ins="kick", v=0.55, role="perc")
    return e.end(e.b(8) + 0.5)


EX["rhythm_straight"] = _groove("rhythm_straight", [0, 1, 2, 3])
EX["rhythm_syncopated"] = _groove("rhythm_syncopated", [0, 1.5, 3])


# ------------------------------------------------------------------------------------------- melody and form
@ex
def beethoven5():
    e = Ex("beethoven5", bpm=108 * 2)    # Allegro con brio, half note = 108: here counted in eighths
    for b0, (a, z) in ((0, ("G4", "Eb4")), (6.5, ("F4", "D4"))):
        for k in range(3):
            for o in (0, -12, -24):
                e.nb(b0 + 0.5 + k * 0.5, 0.42, midi(a) + o, v=0.78, role="mel" if o == 0 else "acc")
        for o in (0, -12, -24):
            e.nb(b0 + 2, 3.6, midi(z) + o, v=0.82, role="mel" if o == 0 else "acc")
    return e.end(e.b(12.5) + 0.3)


def _phrase(name, answer):
    e = Ex(name, bpm=96)
    if answer:
        mel = [("E4", 1), ("F4", 1), ("G4", 1), ("C5", 1), ("B4", 1), ("D5", 1), ("C5", 2)]
        lh = [(0, 4, P("C3 G3"), "I"), (4, 2, P("G2 F3"), "V7"), (6, 2, P("C3 G3"), "I")]
    else:
        mel = [("E4", 1), ("F4", 1), ("G4", 1), ("C5", 1), ("B4", 1), ("A4", 1), ("G4", 2)]
        lh = [(0, 4, P("C3 G3"), "I"), (4, 4, P("G2 D3"), "V")]
    e.line(0, mel, v=0.64, legato=0.92)
    for b, n, ps, rn in lh:
        e.mark(e.b(b), "chord", rn)
        e.chord(e.b(b), e.b(n) * 0.97, ps, v=0.38)
    return e.end(e.b(8) + 0.3)


EX["phrase_question"] = _phrase("phrase_question", False)
EX["phrase_answer"] = _phrase("phrase_answer", True)


# ------------------------------------------------------------------------------------------- modes
def _mode(name, start, steps):
    e = _scale(name, start, steps, updown=True, dt=0.24, last=1.2, v=0.55)
    root = midi(start)
    e.add(0, e.length, root - 24, v=0.32, role="drone")
    e.add(0, e.length, root - 17, v=0.26, role="drone")
    return e


def _rot(k):
    return MAJOR[k:] + MAJOR[:k]


EX["mode_dorian"] = _mode("mode_dorian", "D4", _rot(1))
EX["mode_phrygian"] = _mode("mode_phrygian", "E4", _rot(2))
EX["mode_lydian"] = _mode("mode_lydian", "F4", _rot(3))
EX["mode_mixolydian"] = _mode("mode_mixolydian", "G4", _rot(4))


# ------------------------------------------------------------------------------------------- tension
@ex
def sus4():
    e = Ex("sus4", bpm=60)
    e.mark(0, "chord", "Csus4")
    for p in P("C3 C4 F4 G4"):
        e.add(0, 1.6, p, v=0.52, role="bass" if p == "C3" else "acc")
    e.mark(1.7, "chord", "C")
    for p in P("C3 C4 E4 G4"):
        e.add(1.7, 2.1, p, v=0.52, role="bass" if p == "C3" else "acc")
    return e.end(3.9)


# (section, chord per half bar or bar, melody) for the closing piece, in C major at 96 bpm
PIECE_FORM = [("A", 0, 4, "ends open, on V", "开放结尾，停在 V"), ("B", 4, 8, "relative minor", "关系小调"),
              ("A′", 8, 12, "comes home: V7 → I", "回家：V7 → I")]
PIECE_CHORDS = [(0, 4, "I", "C"), (4, 4, "vi", "Am"), (8, 4, "IV", "F"), (12, 4, "V", "G"),
                (16, 4, "i", "Am"), (20, 4, "iv", "Dm"), (24, 4, "V", "E7"), (28, 4, "i", "Am"),
                (32, 4, "I", "C"), (36, 4, "vi", "Am"), (40, 2, "IV", "F"), (42, 2, "V7", "G7"),
                (44, 2, "sus4", "Csus4"), (46, 2, "I", "C")]
PIECE_TENSION = {"I": 0.05, "vi": 0.25, "IV": 0.4, "V": 0.72, "i": 0.3, "iv": 0.45, "V7": 0.9, "sus4": 0.65}


@ex
def piece():
    e = Ex("piece", bpm=96)
    mel = [("E5", 1), ("D5", 1), ("C5", 1), ("G4", 1), ("A4", 1), ("C5", 1), ("E5", 2),
           ("F5", 1), ("E5", 1), ("D5", 1), ("C5", 1), ("B4", 1), ("C5", 1), ("D5", 2),
           ("E5", 1.5), ("C5", 0.5), ("A4", 1), ("C5", 1), ("F5", 2), ("E5", 1), ("D5", 1),
           ("B4", 1), ("D5", 1), ("G#4", 2), ("A4", 4),
           ("E5", 1), ("D5", 1), ("C5", 1), ("G4", 1), ("A4", 1), ("C5", 1), ("E5", 2),
           ("F5", 1), ("A5", 1), ("G5", 1), ("F5", 1), ("D5", 2), ("C5", 2)]
    e.line(0, mel, v=0.64, legato=0.93)
    voicing = {"C": P("C3 G3 C4 E4"), "Am": P("A2 E3 A3 C4"), "F": P("F2 C3 F3 A3"), "G": P("G2 D3 G3 B3"),
               "Dm": P("D3 A3 D4 F4"), "E7": P("E2 B2 D3 G#3"), "G7": P("G2 D3 F3 B3"), "Csus4": P("C3 G3 C4 F4")}
    for b, n, rn, sym in PIECE_CHORDS:
        e.mark(e.b(b), "chord", (rn, sym))
        ps = voicing[sym]
        # broken-chord accompaniment in eighths: bass, then the upper notes
        pat = [ps[0], ps[2], ps[3], ps[2], ps[1], ps[2], ps[3], ps[2]]
        steps = int(n * 2)
        for k in range(steps):
            e.nb(b + k * 0.5, (n - k * 0.5) * 0.98 if k == 0 else 0.55, pat[k % 8], v=0.44 if k == 0 else 0.34,
                 role="bass" if k == 0 else "acc")
    for sec, b0, b1, en, zh in PIECE_FORM:
        e.mark(e.b(b0 * 4), "section", sec)
    e.add(e.b(48), 2.4, "C2", v=0.45, role="bass")
    e.chord(e.b(48), 2.4, P("G3 C4 E4 G4 C5"), v=0.42, roll=0.04)
    return e.end(e.b(48) + 2.5)


# ------------------------------------------------------------------------------------------- tuning and other systems
def _third(name, ratio_f):
    e = Ex(name, bpm=60)
    f0 = hz(60)
    f1 = ratio_f(f0)
    e.add(0, 3.0, f=f0, pitch=60, ins="organ", v=0.6, a=0.15)
    e.add(0, 3.0, f=f1, pitch=69 + 12 * np.log2(f1 / 440), ins="organ", v=0.6, a=0.15)
    return e.end(3.0)


EX["third_pure"] = _third("third_pure", lambda f: f * 5 / 4)
EX["third_et"] = _third("third_et", lambda f: f * 2 ** (4 / 12))

RAST = [(0, "C"), (200, "D"), (350, "E half-flat"), (500, "F"), (700, "G"), (900, "A"), (1050, "B half-flat"), (1200, "C")]


@ex
def maqam_rast():
    """Maqam Rast on C, ascending, then a short descent back to the tonic. Cents from C as commonly taught
    (the neutral third and seventh sit about halfway between the piano's keys; real intonation varies by region)."""
    e = Ex("maqam_rast", bpm=60)
    base = hz(60)
    seq = [0, 200, 350, 500, 700, 900, 1050, 1200, 1050, 900, 700, 500, 350, 200, 0]
    durs = [0.36] * 7 + [0.7] + [0.3] * 6 + [1.4]
    t = 0.0
    for c, d in zip(seq, durs):
        f = base * 2 ** (c / 1200)
        e.add(t, d * 0.98, f=f, pitch=60 + c / 100, ins="pluck", v=0.75, role="mel", cents=c)
        t += d
    for k in range(int(t / 0.72)):
        e.add(k * 0.72, 0.2, None, ins="framedrum", v=0.35 if k % 2 else 0.5, role="perc")
    return e.end(t + 0.2)


SLENDRO = [0, 240, 480, 720, 960, 1200]   # idealised: five roughly equal steps; real gamelans differ


@ex
def slendro():
    e = Ex("slendro", bpm=60)
    base = 290.0  # an arbitrary pitch for degree 1: gamelans are not tuned to A440
    # degrees 1 2 3 5 6 (Javanese numbering) = steps 0..4
    tune = [("3", 2), ("5", 3), ("6", 4), ("1'", 5), ("6", 4), ("5", 3), ("3", 2), ("2", 1),
            ("1", 0), ("2", 1), ("3", 2), ("5", 3), ("3", 2), ("2", 1), ("1", 0)]
    t = 0.0
    for i, (lab, s) in enumerate(tune):
        c = SLENDRO[s]
        f = base * 2 ** (c / 1200)
        d = 1.6 if i == len(tune) - 1 else 0.42
        e.add(t, d, f=f, pitch=69 + 12 * np.log2(f / 440), ins="metal", v=0.7, role="mel", cents=c, deg=lab, step=s)
        t += 0.42 if i < len(tune) - 1 else 0
    e.add(t, 3.5, f=base / 4, pitch=69 + 12 * np.log2(base / 4 / 440), ins="gong", v=0.75, role="gong")
    return e.end(t + 3.2)


YAMAN = {"N.": 15 / 16, "S": 1, "R": 9 / 8, "G": 5 / 4, "M": 45 / 32, "P": 3 / 2, "D": 5 / 3, "N": 15 / 8, "S'": 2}


@ex
def raga():
    """Raga Yaman phrases on a bansuri-like flute over a tanpura drone (Pa Sa Sa Sa), Sa = C, notes tuned to
    just ratios against the drone. Phrase: N. R G R S, N. R G M P, M G R S."""
    e = Ex("raga", bpm=60)
    sa = hz(60)
    total = 12.5
    # tanpura cycle: Pa (G3), Sa, Sa (C4), Sa (C3)
    t = 0.0
    k = 0
    while t < total:
        for f, pan in ((sa * 3 / 4, -0.4), (sa, -0.1), (sa, 0.1), (sa / 2, 0.4)):
            if t < total:
                e.add(t, min(3.2, total - t + 0.3), f=f, pitch=69 + 12 * np.log2(f / 440), ins="tanpura", v=0.55,
                      role="drone", pan=pan)
            t += 0.8
            k += 1
    phrase = [("N.", 0.6), ("R", 0.6), ("G", 1.1), ("R", 0.5), ("S", 1.3),
              ("N.", 0.5), ("R", 0.5), ("G", 0.6), ("M", 0.6), ("P", 1.6),
              ("M", 0.5), ("G", 0.6), ("R", 0.6), ("S", 2.0)]
    t = 0.9
    prev = None
    for sw, d in phrase:
        f = sa * YAMAN[sw]
        glide = 0.12 if prev is not None else 0
        e.add(t, d * 0.97, f=f, pitch=69 + 12 * np.log2(f / 440), ins="flute", v=0.72, role="mel", swara=sw,
              glide_from=prev, glide=glide, vib=10 if d >= 1.0 else 0)
        prev = f
        t += d
    return e.end(total)


if __name__ == "__main__":
    tot = 0
    for k, v in EX.items():
        tot += v.length
        print(f"{k:20s} {v.length:6.2f}s  {len(v.events):4d} events")
    print("total", round(tot, 1))

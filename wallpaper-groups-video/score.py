"""The score and mix of The Seventeen: an original piece synthesized in numpy, no samples, nothing to credit.

The music is in D major at 72 beats a minute, four beats to a bar, one chord every two bars. A two-bar theme is
moved the way the film moves a pattern:
    translation  -> transposition (the same tune, a few steps higher in the scale)
    rotation     -> cyclic rotation (the same notes, starting further along)
    reflection   -> inversion (each step up becomes a step down, mirrored about F sharp)
    glide        -> retrograde (the tune walked backwards)
Each chapter has its own progression and its own set of these forms; a soft riser and a bloom mark every chapter
start. Instruments: a detuned additive pad, a sine bass, a soft FM electric piano for the theme, a quiet FM
pluck arpeggio where the film talks of lattices and repetition, all in one synthetic concert-hall reverb.
Cues: in chapter I each move has its own small sound (a whoosh that slides, one that circles, a chime and its
mirror image, a chime that steps and slides); in chapter IV each group's reveal has a chime whose pitch follows
the group's highest rotation order, echoed across the stereo field if the group has mirrors or glides, and a
soft shimmer when its real example appears. In the quiz pauses a short rising question figure plays.

The music ducks -18 dB under speech (150 ms attack, 600 ms release, short gaps bridged so it never pumps),
rises to -9 dB in the quiz pauses, and into the chapter cards swells up slowly (3.5 s) to CARD_DB (-3 dB),
which keeps the cards near the narration's loudness; under the closing credit it steps back to -24 dB, and the
closing three-note figure plays after the line. The voice is gently compressed (2.5:1 on peaks 12 dB above
its RMS) so the final limiter hardly works. Two-pass FFmpeg loudnorm (linear) to -16 LUFS / -1.5 dBTP.
Writes out/mix.wav (48 kHz stereo).
`python score.py` builds it; `python score.py --check` re-measures an existing out/mix.wav."""

import json
import math
import os
import re
import subprocess as sp
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
import timeline  # noqa: E402
from script import CHAPTERS, LINES  # noqa: E402

SR = 48000
BPM = 72
BEAT = 60 / BPM
PHRASE = 8 * BEAT  # two bars: one chord, one statement of the theme
TONIC = 62  # D4
SCALE = (0, 2, 4, 5, 7, 9, 11)  # D major
LEAD_BASE = 74  # the theme sits an octave up, D5, clear of the voice

DUCK_DB, ATTACK, RELEASE = -18.0, 0.15, 0.6
PAUSE_DB = -9.0     # in a pause of a few seconds (the quiz) the music comes up only this far
CREDIT_DB = -24.0   # under the closing credit
BRIDGE = 1.8        # gaps between sentences shorter than this stay ducked: no pumping
PAUSE = 4.0         # gaps shorter than this rise only to PAUSE_DB
SWELL_RELEASE = 3.5  # before a long hush (a chapter card) the music swells up slowly instead
CARD_DB = -3.0      # the music's level where nobody speaks: the chapter cards sit near the narration's loudness
LEAD_SCALE = 4 / 3  # the melody steps further back than the bed (-24 dB under speech)
MUSIC_UNDER_VOICE_DB = -18.0  # music RMS under narration, relative to the voice
CUE_DB = -17.0      # each cue, while sounding, relative to the voice
VOICE_COMP = dict(above_rms_db=12.0, ratio=2.5, attack=0.007, release=0.08)  # tames Kokoro's vowel peaks
TP_MARGIN = 0.25    # dB kept between the limiter's sample ceiling and the true-peak target
HEADROOM_DB = -3.0  # the raw mix peaks no higher than this before loudnorm
TARGET_I, TARGET_TP, TARGET_LRA = -16.0, -1.5, 11.0


def samples(seconds):
    return round(seconds * SR)


def secs(n):
    return np.arange(n) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def midi(deg, base=TONIC):
    o, s = divmod(deg, 7)
    return base + 12 * o + SCALE[s]


def filt(x, f, kind="lowpass", order=2):
    return signal.sosfilt(signal.butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def pan_gains(pan):
    a = (pan + 1) * math.pi / 4
    return np.array([math.cos(a), math.sin(a)])


def put(bus, at, x, gain=1.0, pan=0.0):
    """Add x (mono, panned with equal power, or stereo) into bus at `at` seconds."""
    n = len(bus)
    i = samples(at)
    if i < 0:
        x, i = x[-i:], 0
    if i >= n or not len(x):
        return
    x = x[: n - i]
    if x.ndim == 1:
        x = x[:, None] * pan_gains(pan)
    bus[i: i + len(x)] += (x * gain).astype("f4")


def smooth_env(n, attack, release):
    """Raised-cosine attack and release over n samples: no clicks."""
    t = secs(n)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip((n / SR - t) / max(release, 1e-4), 0, 1)
    return np.sin(a * math.pi / 2) ** 2 * np.sin(r * math.pi / 2) ** 2


# ------------------------------------------------------------------ the theme and its symmetries
# (scale degree from D, beats): D A G F# G B A F#, two bars
THEME = ((0, 1.0), (4, 1.0), (3, 0.5), (2, 0.5), (3, 1.0), (5, 1.5), (4, 0.5), (2, 2.0))


def transpose(theme, k):
    """Translation: every note k scale steps higher."""
    return tuple((d + k, b) for d, b in theme)


def invert(theme, axis):
    """Mirror: every note reflected about scale degree `axis`."""
    return tuple((2 * axis - d, b) for d, b in theme)


def retrograde(theme):
    """Glide-like: the tune walked backwards."""
    return tuple(reversed(theme))


def rotate(theme, k):
    """Rotation: the same pitches, begun k notes further along, on the same rhythm."""
    p = [d for d, _ in theme]
    return tuple(zip(p[k:] + p[:k], [b for _, b in theme]))


FORMS = {
    "theme": lambda t: t,
    "translate": lambda t: transpose(t, 2),
    "translate2": lambda t: transpose(t, 1),
    "translate3": lambda t: transpose(t, 3),
    "rotate": lambda t: rotate(t, 3),
    "mirror": lambda t: invert(t, 2),
    "glide": lambda t: transpose(retrograde(t), -1),
}
# where the theme sits in the stereo field, note by note: a mirror image is mirrored, a glide alternates feet
PANS = {
    "theme": lambda i: -0.2, "translate": lambda i: 0.3, "translate2": lambda i: 0.1, "translate3": lambda i: 0.35,
    "rotate": lambda i: 0.4 * math.sin(2 * math.pi * i / 8), "mirror": lambda i: 0.2,
    "glide": lambda i: 0.3 if i % 2 else -0.3,
}

# chords: bass note and pad voicing (all diatonic in D major)
CHORDS = {
    "D": (38, (50, 57, 62, 64, 66)),     # D add9
    "Bm": (35, (50, 54, 57, 59, 62)),    # Bm7
    "G": (43, (50, 55, 59, 62, 66)),     # Gmaj7
    "A": (45, (52, 57, 61, 64, 66)),     # A6
    "Em": (40, (50, 55, 59, 62, 64)),    # Em7
    "F#m": (42, (49, 54, 57, 61, 64)),   # F#m7
}
# per chapter: progression, theme forms by phrase (None: no theme), arpeggio on
PLAN = {
    "open": (("D", "Bm", "G", "A"), ("theme", None, "translate", None), False),
    "moves": (("D", "G", "Bm", "A"), ("theme", "translate", "rotate", "mirror", "glide", None), False),
    "lattice": (("G", "D", "Em", "A"), ("theme", "translate2", "translate", "translate3"), True),
    "five": (("Bm", "G", "Em", "F#m"), ("mirror", None, "glide", None), False),
    "seventeen": (("D", "Bm", "G", "A"), ("theme", "translate", "rotate", "mirror", "glide", None), True),
    "why17": (("Em", "G", "D", "A"), ("glide", "mirror", "theme", None), False),
    "spot": (("D", "G", "Em", "A"), ("theme", "rotate", None, "mirror"), True),
    "close": (("G", "A", "Bm", "A"), ("theme", "mirror", None, "glide"), False),
}
ARP = (0, 2, 3, 4, 2, 3, 1, 3)  # chord-tone indexes, eighth notes: a pattern that repeats like a lattice


# ------------------------------------------------------------------ instruments
TABLE = 4096


@lru_cache(None)
def _table(f, bright):
    """One band-limited cycle: harmonics falling as 1/k^p, none above 4.5 kHz."""
    ph = np.arange(TABLE) / TABLE * 2 * np.pi
    w = np.zeros(TABLE)
    for k in range(1, 40):
        if f * k > 4500:
            break
        w += np.sin(k * ph + 0.7 * k) * k ** -(2.2 - bright)
    return w / np.abs(w).max()


def _osc(f, t, bright, phase0=0.0):
    tab = _table(round(f, 3), bright)
    pos = ((f * t + phase0) % 1.0) * TABLE
    return np.interp(pos, np.arange(TABLE + 1), np.append(tab, tab[0]))


@lru_cache(None)
def pad_note(m, dur):
    """A soft, slowly breathing pad note: two detuned voices a side, dark and bright tables crossfaded."""
    n = samples(dur + 2.5)
    t = secs(n)
    rng = np.random.default_rng(m)
    out = np.zeros((n, 2))
    for ch, cents in ((0, (-7.0, 2.0)), (1, (-2.0, 7.0))):
        for c in cents:
            f = hz(m) * 2 ** (c / 1200)
            ph = rng.uniform()
            lfo = 0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(0.07, 0.17) * t + rng.uniform(0, 6.3))
            out[:, ch] += _osc(f, t, 0.4, ph) * (1 - 0.6 * lfo) + _osc(f, t, 0.9, ph) * 0.6 * lfo
    out *= smooth_env(n, 1.4, 2.5)[:, None] / 4
    return out.astype("f4")


@lru_cache(None)
def bass_note(m, dur):
    n = samples(dur + 1.5)
    t = secs(n)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(4 * np.pi * f * t) + 0.06 * np.sin(6 * np.pi * f * t)
    return (x * smooth_env(n, 0.12, 1.5)).astype("f4")


@lru_cache(None)
def epiano(m, ring=2.6, index=1.6, decay=0.9):
    """A soft FM electric piano (carrier:modulator 1:1, the index falling quickly) with a faint tine."""
    n = samples(ring)
    t = secs(n)
    f = hz(m)
    idx = index * np.exp(-t / 0.25) + 0.2
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.12 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.1)
    amp = (1 - np.exp(-t / 0.004)) * np.exp(-t / decay) * smooth_env(n, 0.002, 0.3)
    return (x * amp).astype("f4")


@lru_cache(None)
def chime(m, ring=3.0):
    """A small bell: inharmonic partials, the higher ones fading first, none above 12 kHz."""
    n = samples(ring)
    t = secs(n)
    f = hz(m)
    x = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 1.4), (2.0, 0.3, 0.9), (2.76, 0.42, 0.7), (5.4, 0.16, 0.3), (8.93, 0.06, 0.15)):
        if f * r < 12000:
            x += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
    x *= smooth_env(n, 0.003, 0.4)
    return (x / np.abs(x).max()).astype("f4")


def whoosh(length, pan_from, pan_to, seed=0, circle=False):
    """Airy filtered noise whose colour rises and falls, moving across the stereo field."""
    n = samples(length)
    rng = np.random.default_rng(seed)
    noise = rng.normal(size=n)
    low, high = filt(noise, [250, 1100], "bandpass"), filt(noise, [1400, 5500], "bandpass")
    u = np.linspace(0, 1, n)
    bump = np.sin(np.pi * u) ** 2
    x = low * (1 - 0.7 * bump) + high * 0.7 * bump
    x *= bump * smooth_env(n, 0.05, 0.1)
    pan = (pan_from + (pan_to - pan_from) * u) if not circle else 0.8 * np.sin(2 * np.pi * u)
    a = (pan + 1) * np.pi / 4
    x = x / (np.abs(x).max() + 1e-12)
    return np.stack([x * np.cos(a), x * np.sin(a)], 1).astype("f4")


def riser(length, seed=0):
    """A swell into a chapter: noise brightening, plus a reversed chime, ending softly on the downbeat."""
    n = samples(length)
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    u = np.linspace(0, 1, n)
    for ch in range(2):
        noise = rng.normal(size=n)
        x = filt(noise, [300, 1500], "bandpass") * (1 - u) + filt(noise, [1500, 6000], "bandpass") * u
        out[:, ch] = x * u ** 3.0
    out /= np.abs(out).max() + 1e-12
    rev = chime(LEAD_BASE + 12, 3.0)[::-1][-n:]
    out[-len(rev):] += 0.6 * rev[:, None]
    out *= smooth_env(n, 1.2, 0.25)[:, None]
    return out.astype("f4")


# ------------------------------------------------------------------ composition
def phrases(a, b):
    """Phrase start times in a chapter [a, b)."""
    k, out = 0, []
    while a + k * PHRASE < b - 1.0:
        out.append(a + k * PHRASE)
        k += 1
    return out


def play_theme(lead, at, form, gain=1.0):
    notes = FORMS[form](THEME)
    t = at
    for i, (d, beats) in enumerate(notes):
        put(lead, t, epiano(midi(d, LEAD_BASE)), gain * (0.9 if i else 1.0), PANS[form](i))
        t += beats * BEAT


def play_chord(bed, lead, at, name, dur, arp):
    root, notes = CHORDS[name]
    d = round(dur, 3)
    for k, m in enumerate(notes):
        put(bed, at, pad_note(m, d), 0.5)
    put(bed, at, bass_note(root, d), 0.35)
    if arp:
        steps = int(dur / (BEAT / 2))
        for s in range(steps):
            m = notes[ARP[s % len(ARP)]] + 12
            put(lead, at + s * BEAT / 2, epiano(m, 1.2, 0.8, 0.35), 0.22 * (1.0 if s % 2 == 0 else 0.75),
                0.35 if s % 2 else -0.35)


RISER = 3.5  # seconds of swell into each chapter


def compose(n, chapters, final_at=None, swells=True, figure_at=None):
    """Bed (pad, bass, swells) and lead (theme, arpeggio) for chapters [(key, start, end)]; n samples long.
    From final_at the closing D chord is held to the end; the closing three-note figure plays at figure_at
    (after the credit line), or with the chord if figure_at is None."""
    bed, lead = np.zeros((n, 2), "f4"), np.zeros((n, 2), "f4")
    end = n / SR
    for ci, (key, a, b) in enumerate(chapters):
        prog, forms, arp = PLAN[key]
        stop = min(b, final_at) if final_at is not None and a < final_at else b
        starts = phrases(a, stop)
        for k, t in enumerate(starts):
            dur = min(PHRASE, stop - t) + 0.6
            play_chord(bed, lead, t, prog[k % len(prog)], dur, arp)
            form = forms[k % len(forms)]
            if form and t + PHRASE <= stop + 0.5:
                play_theme(lead, t, form)
        if swells:
            if a > 0:
                put(bed, a - RISER, riser(RISER, seed=ci), 0.18)
            root = CHORDS[prog[0]][0]
            put(bed, a, bass_note(root, 2.5), 0.21)
            put(lead, a, chime(midi(0, LEAD_BASE)), 0.25, -0.15)
            put(lead, a + 0.02, chime(midi(4, LEAD_BASE)), 0.14, 0.25)
    if final_at is not None and final_at < end:
        dur = max(1.0, end - final_at - 2.4)
        play_chord(bed, lead, final_at, "D", dur, False)
        f = final_at + 0.3 if figure_at is None else figure_at
        put(lead, f, epiano(midi(0, LEAD_BASE)), 0.9, -0.1)
        put(lead, f + BEAT / 2, epiano(midi(2, LEAD_BASE)), 0.7, 0.1)
        put(lead, f + BEAT, epiano(midi(4, LEAD_BASE), 3.0, 1.2, 1.4), 0.8, 0.0)
    return bed, lead


# ------------------------------------------------------------------ cues
MOVE_KEYS = {"translation": "m_translation", "rotation": "m_rotation", "reflection": "m_reflection", "glide": "m_glide"}
# seconds after the line starts at which the move itself is animated (manim_scenes/moves.py: fade-in, then move)
MOVE_AT = {"translation": 0.6, "rotation": 0.6, "reflection": 0.8, "glide": 0.8}
MOVE_LEN = {"translation": 1.4, "rotation": 1.6, "reflection": 1.6, "glide": 2.0}


def rotation_order(g):
    m = re.search(r"\d", g)
    return int(m.group()) if m else 1


def cue_list():
    """Every cue: {t, kind, key, ...}, all read from the timeline and the shot list."""
    from shots import EXAMPLE_AT, GROUP_ORDER

    when = timeline.when
    out = []
    for kind, key in MOVE_KEYS.items():
        out.append(dict(t=when(key) + MOVE_AT[kind], kind=kind, key=key, length=MOVE_LEN[kind]))
    for g in GROUP_ORDER:
        key = "g_" + g
        out.append(dict(t=when(key) + 0.3, kind="reveal", key=key, group=g))
        out.append(dict(t=when(EXAMPLE_AT[g]), kind="example", key=key, group=g))
    for q in range(1, 5):
        key = f"q{q}_ask"
        out.append(dict(t=when(key + ">") + 0.4, kind="quiz", key=key))
    return sorted(out, key=lambda c: c["t"])


REVEAL_PITCH = {1: 81, 2: 83, 3: 86, 4: 88, 6: 90}  # A5 B5 D6 E6 F#6: higher as the turns get finer


def render_cues(n, cues):
    fx = np.zeros((n, 2), "f4")
    for i, c in enumerate(cues):
        t, k = c["t"], c["kind"]
        if k == "translation":   # a slide from left to right, then a chime where it lands
            put(fx, t, whoosh(1.4, -0.7, 0.7, seed=i), 0.8)
            put(fx, t + 1.3, chime(81), 0.35, 0.6)
        elif k == "rotation":    # a whoosh that circles, a chime on the quarter turn
            put(fx, t, whoosh(1.6, 0, 0, seed=i, circle=True), 0.8)
            put(fx, t + 1.5, chime(86), 0.35, 0.0)
        elif k == "reflection":  # a chime on the left, then its mirror image on the right
            put(fx, t, chime(83), 0.4, -0.6)
            put(fx, t + 1.4, chime(83), 0.4, 0.6)
        elif k == "glide":       # reflect (left, then right), then slide along
            put(fx, t, chime(81), 0.38, -0.5)
            put(fx, t + 0.9, chime(78), 0.38, 0.5)
            put(fx, t + 1.0, whoosh(1.0, -0.3, 0.7, seed=i), 0.6)
        elif k == "reveal":
            g = c["group"]
            m = REVEAL_PITCH[rotation_order(g)]
            put(fx, t, chime(m), 0.4, -0.25)
            if "m" in g[1:]:   # mirrors: the same chime reflected to the other side
                put(fx, t + 0.18, chime(m), 0.25, 0.25)
            elif "g" in g[1:]:  # glides only: reflected, and one step on
                put(fx, t + 0.36, chime(m - 2), 0.25, 0.25)
        elif k == "example":   # a soft shimmer as the real example comes in
            put(fx, t - 0.3, whoosh(1.2, 0.3, -0.3, seed=i), 0.35)
        elif k == "quiz":      # a rising question, left open
            for j, d in enumerate((0, 2, 4)):
                put(fx, t + j * BEAT * 0.75, epiano(midi(d, LEAD_BASE), 2.2), 0.5 - 0.08 * j, -0.2 + 0.2 * j)
    return fx


# ------------------------------------------------------------------ reverb
def impulse(length=3.0, seed=7):
    """A synthetic hall: early taps, then decorrelated noise decaying faster in the highs."""
    n = samples(length)
    t = secs(n)
    rng = np.random.default_rng(seed)
    ir = np.zeros((n, 2))
    pre = samples(0.018)
    for ch in range(2):
        noise = rng.normal(size=n)
        low = filt(noise, 700, "lowpass")
        mid = filt(noise, [700, 4000], "bandpass")
        high = filt(noise, 4000, "highpass")
        dec = lambda t60: 10 ** (-3 * t / t60)
        tail = low * dec(2.6) + mid * dec(2.0) + 0.4 * high * dec(0.8)
        tail *= np.clip(t / 0.03, 0, 1)
        ir[pre:, ch] = tail[: n - pre]
        for d, a in ((0.007, 0.5), (0.013, 0.35), (0.021, 0.3), (0.034, 0.22)):
            j = samples(d + 0.003 * ch * rng.uniform())
            ir[j, ch] += a * rng.choice((-1, 1)) * 8
    ir *= smooth_env(n, 0.0, 0.3)[:, None]
    ir /= np.sqrt((ir ** 2).sum(0))
    return ir.astype("f4")


def reverb(x, wet, length=3.0):
    """Add the hall to x in place (true stereo pairs L->L, R->R through decorrelated impulses)."""
    ir = impulse(length)
    n = len(x)
    for ch in range(2):
        y = signal.oaconvolve(x[:, ch], ir[:, ch])[:n]
        x[:, ch] += wet * y.astype("f4")
        del y
    return x


# ------------------------------------------------------------------ ducking
def _merge(spans, gap):
    out = []
    for s, e in sorted(spans):
        if out and s - out[-1][1] < gap:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


def _mask(spans, total, rate, attack, release):
    """0..1 per control step: 1 inside the spans, raised-cosine ramps before (attack) and after (release)."""
    m = np.zeros(round(total * rate) + 1)
    x = np.arange(len(m)) / rate
    for s, e in spans:
        i0, i1 = max(0, int((s - attack) * rate)), min(len(m), int((e + release) * rate) + 2)
        u = x[i0:i1]
        up = np.clip((u - (s - attack)) / attack, 0, 1)
        down = np.clip(((e + release) - u) / release, 0, 1)
        shape = np.minimum(np.sin(up * np.pi / 2) ** 2, np.sin(down * np.pi / 2) ** 2)
        m[i0:i1] = np.maximum(m[i0:i1], shape)
    return m


def duck_db(spans, total, rate=1000, deep=(), ceiling=0.0):
    """Music gain in dB at `rate` steps a second: DUCK_DB under speech (gaps under BRIDGE bridged), PAUSE_DB in
    pauses under PAUSE seconds, CREDIT_DB under the `deep` spans, `ceiling` elsewhere. Into a long hush the
    music swells up over SWELL_RELEASE instead of RELEASE."""
    near_spans = _merge(spans, PAUSE)
    speech = _mask(_merge(spans, BRIDGE), total, rate, ATTACK, RELEASE)
    near = _mask(near_spans, total, rate, ATTACK, RELEASE)
    swell = _mask([(e, e) for _, e in near_spans], total, rate, 1e-3, SWELL_RELEASE)
    g = np.minimum(np.minimum(DUCK_DB * speech, PAUSE_DB * near), DUCK_DB * swell)
    g = np.minimum(g, ceiling)
    if deep:
        g = np.minimum(g, CREDIT_DB * _mask(list(deep), total, rate, ATTACK, RELEASE))
    return g


def apply_db(x, g, rate, scale=1.0, chunk=4_000_000):
    """Multiply x (samples, channels) in place by the dB curve g sampled at `rate`."""
    xc = np.arange(len(g)) / rate
    for i in range(0, len(x), chunk):
        t = np.arange(i, min(len(x), i + chunk)) / SR
        x[i: i + len(t)] *= (10 ** (np.interp(t, xc, g) * scale / 20)).astype("f4")[:, None]
    return x


# ------------------------------------------------------------------ voice and mix
def speech_spans():
    return [(timeline.CUES[i], timeline.CUES[i] + timeline.LENGTH[i]) for i in range(len(LINES))]


def compress(x, threshold_db, ratio=2.5, attack=0.007, release=0.08):
    """A gentle peak compressor: (gain reduction in dB, compressed x). The level is the peak over a window
    looking `attack` ahead; reduction above threshold at `ratio`, falling back at ~8.7 dB per `release`,
    smoothed over `attack` so it never clicks."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d

    na = max(1, samples(attack))
    peak = maximum_filter1d(np.abs(x).astype("f8"), size=2 * na + 1)
    need = np.maximum(0.0, 20 * np.log10(peak + 1e-12) - threshold_db) * (1 - 1 / ratio)
    fall = 20 / math.log(10) / (release * SR)  # dB per sample
    idx = np.arange(len(x)) * fall
    held = np.maximum.accumulate(need + idx) - idx  # peak hold with a linear-in-dB release
    gr = uniform_filter1d(held, na)
    return gr, (x * 10 ** (-gr / 20)).astype("f4")


def voice_track(n, comp=VOICE_COMP):
    """Every line at its cue, high-passed and gently compressed. Returns (voice, max gain reduction dB)."""
    from voice import load

    parts = [filt(load(x)[0], 70, "highpass").astype("f4") for x in LINES]
    rms = math.sqrt(sum(float((a.astype("f8") ** 2).sum()) for a in parts) / sum(len(a) for a in parts))
    v, most = np.zeros(n, "f4"), 0.0
    for t, a in zip(timeline.CUES, parts):
        if comp:
            gr, a = compress(a, db(rms) + comp["above_rms_db"], comp["ratio"], comp["attack"], comp["release"])
            most = max(most, float(gr.max()))
        i = samples(t)
        a = a[: n - i]
        v[i: i + len(a)] += a
    return v, most


def span_rms(x, spans):
    s, c = 0.0, 0
    for a, b in spans:
        seg = x[samples(a): samples(b)]
        s += float((seg.astype("f8") ** 2).sum())
        c += seg.size
    return math.sqrt(s / max(c, 1))


def active_rms(x, win=4800):
    """The level of a part while it sounds, ignoring its silences."""
    m = np.abs(x).mean(1) if x.ndim == 2 else np.abs(x)
    env = signal.oaconvolve(m, np.ones(win) / win, mode="same")
    on = env > env.max() * 0.05
    return float(np.sqrt(np.mean(x[on].astype("f8") ** 2))) if on.any() else 1.0


def mixdown(voice, music, fx):
    """Voice (mono, centre) + music + cues; scaled down only if needed so the peak stays at HEADROOM_DB."""
    total = music.astype("f4") + fx.astype("f4")
    total += voice.astype("f4")[:, None]  # the voice in the centre, as recorded, in both channels
    peak = float(np.abs(total).max())
    limit = 10 ** (HEADROOM_DB / 20)
    if peak > limit:
        total *= np.float32(limit / peak)
    return total


def db(x):
    return 20 * math.log10(max(x, 1e-12))


# ------------------------------------------------------------------ loudness
def _loudnorm_json(path, chain):
    log = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", chain + ":print_format=json",
                  "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(log[log.rindex("{"): log.rindex("}") + 1])


def normalise(raw_path, out_path, n):
    """Two-pass loudnorm (linear), behind a lookahead limiter set so the linear gain fits the true-peak ceiling."""
    base = f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}"
    m0 = _loudnorm_json(raw_path, base)
    gain = TARGET_I - float(m0["input_i"])
    ceiling = min(1.0, 10 ** ((TARGET_TP - TP_MARGIN - gain) / 20))
    lim = f"alimiter=limit={max(ceiling, 0.0625):.4f}:attack=5:release=80:level=false:latency=true,"
    m1 = _loudnorm_json(raw_path, lim + base)
    second = (lim + base + f":measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:measured_LRA={m1['input_lra']}"
              f":measured_thresh={m1['input_thresh']}:offset={m1['target_offset']}:linear=true")
    tail = f",aresample={SR},apad=whole_len={n},atrim=end_sample={n}"
    m2 = _loudnorm_json(raw_path, second)
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw_path), "-af", second + tail, "-ar", str(SR), "-ac", "2",
            "-c:a", "pcm_s24le", str(out_path)], check=True)
    return dict(first=m0, limited=m1, applied=m2, limiter=round(ceiling, 4))


def ebur128(path):
    log = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                 capture_output=True, text=True).stderr
    summary = log[log.rindex("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summary).group(1))
    tp = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1))
    return dict(I=i, LRA=lra, TP=tp, text=summary.strip())


# ------------------------------------------------------------------ checks
def check(stems=None):
    """Measure out/mix.wav: loudness, duration, clipping, sync against the voice, pause levels, spectrogram."""
    rate, mix = wavfile.read("out/mix.wav")
    mix = mix.astype("f8") / (2 ** 31 if mix.dtype == np.int32 else 1.0)
    out = dict(rate=rate, channels=mix.shape[1], samples=len(mix), seconds=len(mix) / rate,
               total=timeline.TOTAL, frames_off=(len(mix) / rate - timeline.TOTAL) * timeline.FPS,
               peak_dbfs=db(float(np.abs(mix).max())))
    out["ebur128"] = ebur128("out/mix.wav")
    spans = speech_spans()
    out["speech_rms_dbfs"] = db(span_rms(mix, spans))
    pauses = [(timeline.when(f"q{q}_ask>") + 0.8, timeline.when(f"q{q}_ans") - 0.2) for q in range(1, 5)]
    out["quiz_pause_rms_dbfs"] = [round(db(span_rms(mix, [p])), 1) for p in pauses]
    hush = [(timeline.STARTS[k] + 0.5, timeline.STARTS[k] + 3.5) for k in ("lattice", "five", "seventeen", "why17")]
    out["chapter_hush_rms_dbfs"] = [round(db(span_rms(mix, [h])), 1) for h in hush]
    if Path("build/voice_raw.wav").exists():   # sync: the voice inside the final mix is not delayed
        _, v = wavfile.read("build/voice_raw.wav")
        lags = []
        for key in ("o_old", "m_glide", "g_p4", "q3_ans", "c_credit"):
            a = samples(timeline.when(key))
            seg_v = v[a: a + SR * 2].astype("f8")
            seg_m = mix[a - 2400: a + SR * 2 + 2400].mean(1)
            c = signal.correlate(seg_m, seg_v, mode="valid")
            lag = int(np.argmax(c)) - 2400
            onset = int(np.argmax(np.abs(seg_v) > 0.02))
            lags.append(dict(key=key, caption_start=round(timeline.when(key), 3), lag_ms=round(lag / SR * 1000, 2),
                             voice_onset_after_caption_ms=round(onset / SR * 1000, 1)))
        out["sync"] = lags
    if stems:
        out.update(stems)
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "out/mix.wav", "-lavfi",
            "showspectrumpic=s=1600x600:legend=1:scale=log:fscale=lin:color=intensity", "build/mix_spectrum.png"],
           check=True)
    Path("build/score_check.json").write_text(json.dumps(out, indent=1), encoding="utf8")
    return out


# ------------------------------------------------------------------ main
def chapter_edges():
    keys = [key for _, key, *_ in CHAPTERS]
    edges = [timeline.STARTS[k] for k in keys] + [timeline.TOTAL]
    return list(zip(keys, edges, edges[1:]))


def main():
    timeline.require_real()
    total = timeline.TOTAL
    n = samples(total)
    spans = speech_spans()
    print("voice", flush=True)
    voice, comp_most = voice_track(n)
    Path("build").mkdir(exist_ok=True)
    wavfile.write("build/voice_raw.wav", SR, voice)
    v_rms = span_rms(voice, spans)
    print("composing", flush=True)
    bed, lead = compose(n, chapter_edges(), final_at=timeline.when("c_credit") - 0.4,
                        figure_at=timeline.when("c_credit>") + 0.1)
    print("cues", flush=True)
    fx = render_cues(n, cue_list())
    print("reverb", flush=True)
    reverb(bed, 0.35)
    reverb(lead, 0.55)
    reverb(fx, 0.4, 2.2)
    for x in (bed, lead, fx):
        for ch in range(2):
            x[:, ch] = filt(filt(x[:, ch], 30, "highpass"), 11000, "lowpass").astype("f4")
    print("ducking", flush=True)
    credit = [(timeline.when("c_credit"), timeline.when("c_credit>"))]
    g = duck_db(spans, total, deep=credit, ceiling=CARD_DB)
    apply_db(bed, g, 1000)
    apply_db(lead, g, 1000, LEAD_SCALE)
    music = bed
    music += lead
    del lead
    m_rms = span_rms(music, spans)
    music *= np.float32(v_rms * 10 ** (MUSIC_UNDER_VOICE_DB / 20) / m_rms)
    fx *= np.float32(v_rms * 10 ** (CUE_DB / 20) / active_rms(fx))
    stems = dict(
        voice_rms_under_speech_dbfs=round(db(v_rms), 2),
        music_minus_voice_under_speech_db=round(db(span_rms(music, spans)) - db(v_rms), 2),
        music_minus_voice_under_credit_db=round(db(span_rms(music, credit)) - db(span_rms(voice, credit)), 2),
        music_hush_minus_voice_db=round(db(span_rms(music, [(timeline.STARTS[k] + 0.5, timeline.STARTS[k] + 3.5)
                                                            for k in ("lattice", "five", "seventeen", "why17")]))
                                        - db(v_rms), 2),
        music_quiz_pause_minus_voice_db=round(db(span_rms(music, [(timeline.when(f"q{q}_ask>") + 0.8,
                                                                   timeline.when(f"q{q}_ans") - 0.2)
                                                                  for q in range(1, 5)])) - db(v_rms), 2),
        cue_active_minus_voice_db=round(db(active_rms(fx)) - db(v_rms), 2),
        voice_compressor_max_gr_db=round(comp_most, 2),
    )
    print(stems, flush=True)
    raw = mixdown(voice, music, fx)
    del music, fx
    fade = np.clip((total - secs(n)) / 2.5, 0, 1) ** 0.8 * np.clip(secs(n) / 0.5, 0, 1)
    raw *= fade.astype("f4")[:, None]
    stems["raw_peak_dbfs"] = round(db(float(np.abs(raw).max())), 2)
    wavfile.write("build/mix_raw.wav", SR, raw)
    del raw
    print("loudnorm", flush=True)
    Path("out").mkdir(exist_ok=True)
    stems["loudnorm"] = normalise("build/mix_raw.wav", "out/mix.wav", n)
    out = check(stems)
    print(json.dumps({k: v for k, v in out.items() if k != "loudnorm"}, indent=1))


if __name__ == "__main__":
    if "--check" in sys.argv:
        print(json.dumps(check(), indent=1))
    else:
        main()

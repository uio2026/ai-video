"""Render every music example from its note data, place examples and narration on the clock, and master the mix.

Writes build/examples/<name>.wav (dry renders, cached), out/mix.wav, and build/notes.json: every sounding note
with its absolute time and exact frequency, which the picture and verify.py both read.
"""
import hashlib
import json
import os
import sys

import numpy as np
import pyloudnorm as pyln
from scipy.io import wavfile

import instruments as I
from music import EX

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "out")
SR = I.SR
EXAMPLE_LUFS = -16.5     # each example's own loudness before mixing (about 2.5 dB under the speech)
VOICE_LUFS = -17.0
MASTER_LUFS = -16.0
CHIME_DB = -7.0          # chapter chimes and the title chord sit lower

_piano = None


def voice_for(e):
    y = _voice_for(e)
    return y * I.end_fade(len(y), 0.03)[:, None]


def _voice_for(e):
    global _piano
    ins, f, d, v = e["ins"], e["f"], e["d"], e["v"]
    if ins == "piano":
        if _piano is None:
            _piano = I.Piano()
        return _piano.note(e["m"], d, v)
    if ins == "sine":
        return I.sine(f, d, v)
    if ins == "organ":
        return I.organ(f, d, v, a=e.get("a", 0.05))
    if ins == "partial":
        return I.soft_partial(f, d, v)
    if ins == "pluck":
        return I.pluck(f, d, v)
    if ins == "metal":
        return I.metallophone(f, d, v)
    if ins == "gong":
        return I.gong(f, d, v)
    if ins == "flute":
        return I.flute(f, d, v, glide_from=e.get("glide_from"), glide=e.get("glide", 0), vib=e.get("vib", 0))
    if ins == "tanpura":
        return I.tanpura(f, d, v, e.get("pan", 0))
    if ins == "kick":
        return I.kick(v)
    if ins == "snare":
        return I.snare(v)
    if ins == "hat":
        return I.hat(v)
    if ins == "click":
        return I.click(v)
    if ins == "framedrum":
        return I.frame_drum(v)
    raise ValueError(ins)


def ex_hash(ex):
    blob = json.dumps([ex.events, ex.length], sort_keys=True, default=float)
    src = open(os.path.join(HERE, "instruments.py"), "rb").read()
    return hashlib.sha1(blob.encode() + src).hexdigest()[:12]


def render_example(name):
    ex = EX[name]
    d = os.path.join(B, "examples")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"{name}.{ex_hash(ex)}.wav")
    if os.path.exists(path):
        sr, x = wavfile.read(path)
        return x
    n = int((ex.length + 3.0) * SR)
    buf = np.zeros((n, 2), np.float32)
    for e in ex.events:
        y = voice_for(e)
        i0 = int(round(e["t"] * SR))
        m = min(len(y), n - i0)
        buf[i0:i0 + m] += y[:m]
    wet = 0.0 if name.startswith(("sine_", "ratio_", "third_", "harmonic", "tempo_")) else 0.17
    if wet:
        buf = I.reverb(buf, wet)[:n]
    # trim to the example plus its natural ring
    env = np.abs(buf).max(1)
    last = len(env) - int(np.argmax(env[::-1] > 1e-4))
    buf = buf[:max(last, int(ex.length * SR))]
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(buf.astype(np.float64)) if len(buf) > SR // 2 else -30
    target = EXAMPLE_LUFS + (CHIME_DB if name.startswith(("chime_", "title_")) else 0.0)
    if name in ("sine_loud",):
        target -= 2.0          # keep its soft half genuinely soft
    if np.isfinite(lufs):
        buf *= 10 ** ((target - lufs) / 20)
    for old in os.listdir(d):
        if old.startswith(name + ".") and old != os.path.basename(path):
            os.remove(os.path.join(d, old))
    wavfile.write(path, SR, buf.astype(np.float32))
    return buf


def true_peak_env(x, os_=4, chunk=48000 * 20, pad=256):
    """Per-sample peak including the peaks between samples (4x oversampled), computed in chunks."""
    from scipy.signal import resample_poly
    n = len(x)
    out = np.zeros(n, np.float32)
    for i0 in range(0, n, chunk):
        a, b = max(0, i0 - pad), min(n, i0 + chunk + pad)
        up = resample_poly(x[a:b].astype(np.float32), os_, 1, axis=0)
        env = np.abs(up).max(1)
        env = env[: (len(env) // os_) * os_].reshape(-1, os_).max(1)
        out[i0:min(n, i0 + chunk)] = env[i0 - a: i0 - a + min(chunk, n - i0)]
    return out


def limiter(x, ceiling=0.84, release=0.08):
    """Look-ahead true-peak limiter (fast enough for a 20-minute mix)."""
    peak = np.maximum(np.abs(x).max(1), true_peak_env(x))
    la = int(0.005 * SR)
    from scipy.ndimage import maximum_filter1d
    pk = maximum_filter1d(peak, size=2 * la + 1)
    g = np.minimum(1.0, ceiling / np.maximum(pk, 1e-9))
    # smooth gain: instant attack (already look-ahead), exponential release
    from scipy.signal import lfilter
    a = np.exp(-1.0 / (release * SR))
    inv = 1 - g
    sm = lfilter([1 - a], [1, -a], inv)
    sm = np.maximum(sm, inv)
    return x * (1 - sm)[:, None]


def main():
    tl = json.load(open(os.path.join(B, "timeline.json"), encoding="utf-8"))
    total = tl["total"]
    n = int(total * SR) + SR
    music = np.zeros((n, 2), np.float32)
    notes = []
    names = sorted({m["name"] for m in tl["music"]})
    for i, name in enumerate(names):
        render_example(name)
        print(f"\r  examples {i + 1}/{len(names)}", end="", flush=True)
    print()
    for cue in tl["music"]:
        x = render_example(cue["name"])
        i0 = int(round(cue["t"] * SR))
        m = min(len(x), n - i0)
        music[i0:i0 + m] += x[:m]
        for e in EX[cue["name"]].events:
            q = {k: v for k, v in e.items() if k not in ("glide_from",)}
            q["t"] = round(cue["t"] + e["t"], 4)
            q["ex"] = cue["name"]
            notes.append(q)
    voice = np.zeros(n, np.float32)
    meter = pyln.Meter(SR)
    for ln in tl["lines"]:
        sr, x = wavfile.read(os.path.join(B, "voice", ln["wav"]))
        x = x.astype(np.float32) / 32768.0
        i0 = int(round(ln["t"] * SR))
        voice[i0:i0 + len(x)] += x[: n - i0]
    vl = meter.integrated_loudness(voice.astype(np.float64))
    voice *= 10 ** ((VOICE_LUFS - vl) / 20)
    mix = music + np.stack([voice, voice], 1)
    ml = meter.integrated_loudness(mix.astype(np.float64))
    mix *= 10 ** ((MASTER_LUFS - ml) / 20)
    mix = limiter(mix)
    mix = mix[: int(total * SR)]
    os.makedirs(OUT, exist_ok=True)
    wavfile.write(os.path.join(OUT, "mix.wav"), SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    notes.sort(key=lambda e: e["t"])
    json.dump(notes, open(os.path.join(B, "notes.json"), "w"), indent=0)
    print(f"mix: {total:.1f}s, {meter.integrated_loudness(mix.astype(np.float64)):.1f} LUFS, peak {np.abs(mix).max():.3f}, {len(notes)} notes")


if __name__ == "__main__":
    main()

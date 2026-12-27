"""Compose and mix the soundtrack: narration over an original score for lyre, drones, frame drum and sea.

Everything is synthesized here. The lyre is a plucked-string model (Karplus-Strong) with a small wooden body;
the modes are the old Greek-sounding ones: Dorian on D for the telling, Phrygian for war and dread,
a lament over a falling tetrachord for Hector, and the light Lydian/Ionian colour for the homecoming.
Writes build/mix.wav (48 kHz stereo, about -16 LUFS) and out/Iliad-Odyssey-score.wav.
"""

import json
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter, oaconvolve, sosfilt

SR = 48000
TL = json.loads(Path("build/timeline.json").read_text(encoding="utf-8"))
DUR = TL["duration"]
N = int(DUR * SR) + SR
rng = np.random.default_rng(1)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ----------------------------------------------------------------------------- instruments
def pluck(freq, dur=3.2, bright=0.55, amp=1.0):
    """Karplus-Strong string with a soft attack and a gentle body."""
    n = int(dur * SR)
    period = SR / freq
    d = int(period)
    frac = period - d
    burst = rng.uniform(-1, 1, d + 2)
    burst = lfilter([bright], [1, -(1 - bright)], burst)  # darker or brighter pluck
    x = np.zeros(n)
    x[: d + 2] = burst
    g = 0.996 ** (220 / freq)  # higher strings die sooner
    a = np.zeros(d + 2)
    a[0] = 1
    a[d] = -g * (1 - frac) * 0.5
    a[d + 1] = -g * (0.5 + frac * 0.5)
    y = lfilter([1.0], a, x)
    y *= np.exp(-np.arange(n) / (SR * dur * 0.45))
    body = sosfilt(butter(2, [180, 3800], "bandpass", fs=SR, output="sos"), y)
    y = 0.6 * y + 0.7 * body
    y[: 48] *= np.linspace(0, 1, 48)
    return amp * y / (np.max(np.abs(y)) + 1e-9)


def drone(notes, dur, amp=1.0, cutoff=900, wobble=0.25):
    """Detuned saw voices through a low-pass: a breathy reed-and-string bed."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros((len(t), 2))
    for m in notes:
        f = midi(m)
        for k, (det, pan) in enumerate([(-0.11, 0.25), (0.0, 0.5), (0.13, 0.75)]):
            ph = np.cumsum(np.full(len(t), f * 2 ** (det / 12)) * (1 + 0.0025 * np.sin(2 * np.pi * (0.13 + 0.07 * k) * t))) / SR
            saw = 2 * (ph % 1) - 1
            out[:, 0] += saw * (1 - pan)
            out[:, 1] += saw * pan
    sos = butter(2, cutoff, "lowpass", fs=SR, output="sos")
    out = sosfilt(sos, out, axis=0)
    swell = 0.75 + wobble * np.sin(2 * np.pi * 0.05 * t + 1.0)
    fade = np.minimum(1, np.minimum(t / 3.0, (dur - t) / 3.0)).clip(0, 1)
    return amp * out * (swell * fade)[:, None] / (len(notes) * 3)


def drum(amp=1.0, low=True):
    """A frame drum: a falling membrane tone with a short skin noise."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    f0 = 82 if low else 150
    ph = np.cumsum(f0 * (0.55 + 0.45 * np.exp(-t * 18))) / SR
    tone = np.sin(2 * np.pi * ph) * np.exp(-t * (6 if low else 12))
    skin = sosfilt(butter(2, [300, 2500], "bandpass", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * 40)
    return amp * (tone + 0.35 * skin)


def bell(freq, dur=6.0, amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for ratio, a, dec in [(1, 1, 1.0), (2.76, 0.45, 1.8), (5.4, 0.25, 3.0), (8.93, 0.12, 4.5), (0.5, 0.3, 0.8)]:
        y += a * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-t * dec * 0.9)
    y[:96] *= np.linspace(0, 1, 96)
    return amp * y / 2


def sea(dur, amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros((len(t), 2))
    for ch in range(2):
        nse = rng.normal(0, 1, len(t))
        nse = sosfilt(butter(2, [120, 1400], "bandpass", fs=SR, output="sos"), nse)
        swell = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * np.pi * t / (7.5 + ch * 1.7) + ch * 2.1)) ** 2
        out[:, ch] = nse * swell
    fade = np.minimum(1, np.minimum(t / 4.0, (dur - t) / 4.0)).clip(0, 1)
    return amp * 0.12 * out * fade[:, None]


# ----------------------------------------------------------------------------- moods
D = 50  # D3
DORIAN = [0, 2, 3, 5, 7, 9, 10]
PHRYG = [0, 1, 3, 5, 7, 8, 10]
IONIAN = [0, 2, 4, 5, 7, 9, 11]


def scale_note(scale, root, degree):
    o, d = divmod(degree, len(scale))
    return root + 12 * o + scale[d]


def put(buf, sig, t, pan=0.5, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    if sig.ndim == 1:
        buf[i:i + len(sig), 0] += sig * gain * np.sqrt(1 - pan)
        buf[i:i + len(sig), 1] += sig * gain * np.sqrt(pan)
    else:
        buf[i:i + len(sig)] += sig * gain


def lyre_phrase(buf, t0, t1, scale, root, step, pattern, amp, bright=0.5, rest_every=8):
    """Walk a pattern of scale degrees as plucks from t0 to t1."""
    t, k = t0, 0
    while t < t1 - 0.5:
        if rest_every and k % rest_every == rest_every - 1:
            t += step
            k += 1
            continue
        deg = pattern[k % len(pattern)]
        m = scale_note(scale, root, deg)
        jitter = rng.normal(0, 0.012)
        put(buf, pluck(midi(m), dur=3.0, bright=bright, amp=amp * rng.uniform(0.75, 1.0)), t + jitter,
            pan=0.35 + 0.3 * rng.random())
        t += step * (1.5 if k % len(pattern) == len(pattern) - 1 else 1.0)
        k += 1


def mood(buf, name, t0, t1):
    dur = t1 - t0 + 3
    if name == "lyre":
        put(buf, drone([D, D + 7], dur, 0.5, 700), t0)
        lyre_phrase(buf, t0 + 0.5, t1, DORIAN, D + 12, 0.62, [0, 2, 4, 7, 6, 4, 3, 1, 2, 0], 0.30)
    elif name == "title":
        put(buf, drone([D - 12, D, D + 7], dur, 0.65, 900), t0)
        put(buf, bell(midi(D + 24), 8, 0.22), t0 + 0.3)
        put(buf, bell(midi(D + 31), 8, 0.14), t0 + 1.1, pan=0.7)
        lyre_phrase(buf, t0 + 1.6, t1, DORIAN, D + 12, 0.24, [0, 2, 4, 7, 9, 11, 7, 4], 0.26, 0.65, rest_every=0)
    elif name == "part":
        put(buf, drum(1.0), t0 + 0.1)
        put(buf, drum(0.7), t0 + 1.6)
        put(buf, drone([D - 12, D, D + 7, D + 12], dur, 0.75, 1100), t0)
        put(buf, bell(midi(D + 19), 9, 0.2), t0 + 0.2, pan=0.3)
        put(buf, bell(midi(D + 24), 9, 0.15), t0 + 0.9, pan=0.7)
        lyre_phrase(buf, t0 + 3.0, t1, DORIAN, D, 0.7, [0, 4, 7, 4, 3, 2, 0], 0.26)
    elif name == "tense":
        put(buf, drone([D - 12, D, D + 1], dur, 0.5, 600, 0.35), t0)
        t = t0 + 1
        while t < t1:  # heartbeat
            put(buf, drum(0.45), t)
            put(buf, drum(0.3), t + 0.32)
            t += 1.6
        lyre_phrase(buf, t0 + 2, t1, PHRYG, D, 1.3, [0, 1, 0, -2, 0, 3, 1, 0], 0.22, 0.4)
    elif name == "war":
        put(buf, drone([D - 12, D, D + 7], dur, 0.6, 750, 0.3), t0)
        beat = 60 / 84
        t, k = t0 + 0.3, 0
        pat = [1.0, 0, 0.45, 0.6, 1.0, 0, 0.5, 0]
        while t < t1:
            a = pat[k % 8]
            if a:
                put(buf, drum(0.75 * a, low=(k % 4 == 0)), t, pan=0.45 + 0.1 * (k % 2))
            t += beat / 2
            k += 1
        lyre_phrase(buf, t0 + 0.6, t1, PHRYG, D, beat, [0, 0, 1, 0, 3, 1, 0, -2], 0.24, 0.35, rest_every=0)
    elif name == "tender":
        put(buf, drone([D, D + 9, D + 14], dur, 0.42, 650), t0)
        lyre_phrase(buf, t0 + 0.8, t1, DORIAN, D + 12, 0.95, [4, 2, 0, 2, 3, 4, 2, 1, 0], 0.24, 0.45)
    elif name == "sea":
        put(buf, sea(dur, 1.0), t0)
        put(buf, drone([D - 5, D + 2, D + 7], dur, 0.42, 800, 0.4), t0)
        lyre_phrase(buf, t0 + 1.2, t1, DORIAN, D + 7, 1.1, [0, 4, 2, 7, 4, 2], 0.2, 0.5)
    elif name == "dark":
        put(buf, drone([D - 12, D - 11, D - 5], dur, 0.65, 420, 0.45), t0)
        t = t0 + 1
        while t < t1:
            put(buf, bell(midi(D - 2), 7, 0.11), t, pan=0.3 + 0.4 * rng.random())
            t += 5.5
    elif name == "end_iliad":
        # lament over the falling tetrachord A G F E
        put(buf, drone([D - 12, D], dur, 0.5, 650), t0)
        t = t0 + 0.5
        for k, m in enumerate([D + 7, D + 5, D + 3, D + 2] * 8):
            if t > t1:
                break
            put(buf, pluck(midi(m), 3.6, 0.45, 0.32), t, pan=0.4)
            put(buf, pluck(midi(m + 12), 3.0, 0.5, 0.18), t + 0.42, pan=0.6)
            t += 1.6
    elif name == "home":
        put(buf, drone([D, D + 7, D + 16], dur, 0.5, 900), t0)
        lyre_phrase(buf, t0 + 0.6, t1, IONIAN, D + 12, 0.55, [0, 2, 4, 7, 4, 5, 4, 2, 0, 4], 0.27, 0.6)


def regions():
    shots = TL["shots"]
    cur, start, out = "lyre", 0.0, []
    for s in shots:
        m = s.get("music")
        if m and m != cur:
            out.append((cur, start, s["start"]))
            cur, start = m, s["start"]
    out.append((cur, start, DUR))
    return out


def reverb_ir(seconds=3.2, seed=5):
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    for ch in range(2):
        ir[:, ch] = r.normal(0, 1, n) * np.exp(-t * 6.9 / seconds)
        ir[:, ch] = sosfilt(butter(1, 5000, "lowpass", fs=SR, output="sos"), ir[:, ch])
    ir[: int(0.012 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0))


def decode(mp3):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR),
                                   "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").astype(np.float64)


def main():
    music = np.zeros((N, 2))
    for name, t0, t1 in regions():
        part = np.zeros((N, 2))
        mood(part, name, max(t0 - 1.0, 0), t1 + 1.0)
        # crossfade region edges
        env = np.zeros(N)
        a, b = int(max(t0 - 1.5, 0) * SR), int(min(t1 + 2.5, DUR) * SR)
        env[a:b] = 1
        ramp = int(2.0 * SR)
        env[a:a + ramp] = np.linspace(0, 1, min(ramp, b - a))[: len(env[a:a + ramp])] if t0 > 0 else 1
        env[max(b - ramp, a):b] *= np.linspace(1, 0, b - max(b - ramp, a))
        music += part * env[:, None]
        print("music", name, round(t0, 1), round(t1, 1), flush=True)
    ir = reverb_ir()
    wet = np.stack([oaconvolve(music[:, c], ir[:, c])[:N] for c in range(2)], 1)
    music = 0.72 * music + 0.55 * wet
    music /= np.max(np.abs(music)) + 1e-9

    voice = np.zeros(N)
    from voice import CACHE
    for t, k in TL["voice"]:
        v = decode(CACHE / f"{k}.mp3")
        i = int(t * SR)
        voice[i:i + len(v)] += v[: N - i]
    voice /= np.max(np.abs(voice)) + 1e-9
    room = reverb_ir(1.1, 9)
    vwet = np.stack([oaconvolve(voice, room[:, c])[:N] for c in range(2)], 1)
    voice2 = voice[:, None] * np.array([0.98, 0.98]) + 0.07 * vwet

    # duck the score under the voice
    env = np.abs(voice)
    env = lfilter([1 - np.exp(-1 / (0.02 * SR))], [1, -np.exp(-1 / (0.02 * SR))], env)
    active = (env > 0.02).astype(float)
    active = lfilter([1 - np.exp(-1 / (0.45 * SR))], [1, -np.exp(-1 / (0.45 * SR))], active)
    duck = 1 - 0.55 * np.clip(active * 1.4, 0, 1)

    mix = voice2 * 0.80 + music * 0.40 * duck[:, None]
    fade = np.ones(N)
    fade[-int(4 * SR):] = np.linspace(1, 0, int(4 * SR))
    mix *= fade[:, None]
    mix /= np.max(np.abs(mix)) / 0.89
    Path("build").mkdir(exist_ok=True)
    Path("out").mkdir(exist_ok=True)
    write_wav("build/mix_raw.wav", mix)
    write_wav("out/Iliad-Odyssey-score.wav", music * 0.89 * fade[:, None])
    # loudness: two-pass EBU R128 to -16 LUFS, true peak -1.5 dBTP
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", "build/mix_raw.wav", "-af",
                           "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "build/mix_raw.wav", "-af", af, "-ar", str(SR),
                    "-c:a", "pcm_s24le", "build/mix.wav"], check=True)
    print("wrote build/mix.wav", f"{DUR / 60:.1f} min")


def write_wav(path, x):
    import wave
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


if __name__ == "__main__":
    main()

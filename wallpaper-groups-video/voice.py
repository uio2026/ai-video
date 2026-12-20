"""Speak each line once with Kokoro (CPU); keep the sound and word times in build/voice."""

import hashlib
import json
import os
import subprocess as sp
from pathlib import Path

import numpy as np

os.chdir(Path(__file__).resolve().parent)
from script import LINES

VOICE, SPEED, SR, KSR = "am_michael", 0.95, 48000, 24000  # American male; fixed, keep it on rebuilds
_pipe = None


def spoken(line):
    return (line.get("read") or line["en"]).replace("|", "")


def source(line):
    text = spoken(line) if isinstance(line, dict) else line
    return Path("build/voice", hashlib.sha1((VOICE + str(SPEED) + text).encode()).hexdigest()[:14] + ".wav")


def pipeline():
    global _pipe
    if _pipe is None:
        from kokoro import KPipeline

        _pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    return _pipe


def align(path, text):
    """Fallback word times from stable-ts when Kokoro gave none."""
    import stable_whisper

    model = stable_whisper.load_model("base", device="cpu")
    out = model.align(str(path), text, language="en")
    return [(w.start, w.end, w.word) for s in out.segments for w in s.words]


def speak(line):
    """Synthesize one line unless cached. Words are (start, end, text, char_offset) in seconds."""
    path = source(line)
    meta = path.with_suffix(".json")
    if path.exists() and meta.exists():
        return
    import soundfile as sf

    text = spoken(line)
    audio, words, done, at = [], [], 0, 0
    for r in pipeline()(text, voice=VOICE, speed=SPEED):
        a = r.audio.numpy().astype("f4")
        # a chunk's tokens start where the previous chunks ended
        for tok in r.tokens or []:
            if getattr(tok, "start_ts", None) is None:
                continue
            at = text.find(tok.text, at) if tok.text.strip() else at
            if tok.text.strip() and at >= 0:
                words.append((done / KSR + tok.start_ts, done / KSR + (tok.end_ts or tok.start_ts), tok.text, at))
                at += len(tok.text)
            else:
                at = max(at, 0)
        audio.append(a)
        done += len(a)
    sound = np.concatenate(audio)
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, sound, KSR)
    if not words:
        found, at = [], 0
        for start, end, w in align(path, text):
            at = text.find(w.strip(), at)
            found.append((start, end, w.strip(), at))
            at += len(w.strip())
        words = found
    meta.write_text(json.dumps(words, ensure_ascii=False), encoding="utf8")


def load(line):
    """Trimmed 48 kHz samples, and the length cut from the front."""
    raw = sp.check_output(["ffmpeg", "-v", "error", "-i", str(source(line)), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"])
    a = np.frombuffer(raw, "f4")
    loud = np.where(abs(a) > 0.004)[0]
    first = max(0, loud[0] - 1400)
    a = a[first : loud[-1] + 5200].copy()
    a[-1200:] *= np.linspace(1, 0, 1200)
    return a, first / SR


def breaks(line):
    """Seconds from the start of the trimmed sound at which each later caption of the line begins."""
    cut = load(line)[1]
    words = json.loads(source(line).with_suffix(".json").read_text(encoding="utf8"))
    found, seen = [], 0
    for part in (line.get("read") or line["en"]).split("|")[:-1]:
        seen += len(part)
        found.append(next((w[0] for w in words if w[3] >= seen), words[-1][1]) - cut)
    return found


if __name__ == "__main__":
    import sys

    for i, line in enumerate(LINES):
        if not (source(line).exists() and source(line).with_suffix(".json").exists()):
            print(i, line["key"], flush=True)
        speak(line)
    total = sum(len(load(x)[0]) for x in LINES) / SR
    print(len(LINES), "lines,", round(total, 1), "s of speech,", round(total + sum(x["gap"] for x in LINES), 1), "with gaps")

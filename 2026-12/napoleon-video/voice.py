"""Speak each line once with free neural voices; keep the sound and word timings in build/voice."""

import asyncio
import hashlib
import json
import os
import re
import subprocess as sp
from pathlib import Path

import edge_tts
import numpy as np

os.chdir(Path(__file__).resolve().parent)
from script import LINES, SPOKEN

SR = 48000
VOICES = {  # voice, rate, pitch
    "n": ("fr-FR-YvesNeural", "-5%", "-4Hz"),
    "q": ("fr-BE-GerardNeural", "-9%", "-6Hz"),
    "de": ("de-DE-ConradNeural", "-12%", "-4Hz"),
    "it": ("it-IT-DiegoNeural", "-10%", "-4Hz"),
    "es": ("es-ES-AlvaroNeural", "-14%", "-6Hz"),
}


def said(part):
    for a, b in SPOKEN.items():
        part = part.replace(a, b)
    return re.sub(r"\s*[«»]\s*", " ", part).strip()


def spoken(line):
    return " ".join(said(p) for p in line["fr"])


def source(line):
    key = "|".join(VOICES[line["voice"]]) + spoken(line)
    return Path("build/voice", hashlib.sha1(key.encode()).hexdigest()[:14] + ".mp3")


async def speak(line, gate):
    path, text = source(line), spoken(line)
    if path.exists() and path.with_suffix(".json").exists():
        return
    voice, rate, pitch = VOICES[line["voice"]]
    async with gate:
        for trial in range(6):
            try:
                sound, words = b"", []
                talk = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
                async for part in talk.stream():
                    if part["type"] == "audio":
                        sound += part["data"]
                    else:
                        words.append((part["offset"] / 1e7, part["duration"] / 1e7, part["text"]))
                if len(sound) > 2000 and words:
                    path.write_bytes(sound)
                    path.with_suffix(".json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf8")
                    return
            except Exception as ex:
                print("retry", type(ex).__name__, flush=True)
            await asyncio.sleep(3 + 3 * trial)
    raise SystemExit("no speech for: " + text)


def load(line):
    """Trimmed samples, and the length cut from the front."""
    raw = sp.check_output(["ffmpeg", "-v", "error", "-i", source(line), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"])
    a = np.frombuffer(raw, "f4")
    loud = np.where(abs(a) > 0.004)[0]
    first = max(0, loud[0] - 1400)
    a = a[first : loud[-1] + 5200].copy()
    a[-1200:] *= np.linspace(1, 0, 1200)
    return a, first / SR


def breaks(line):
    """Seconds from the start of the sound at which each later caption of the line begins."""
    text, cut = spoken(line).lower(), load(line)[1]
    words = json.loads(source(line).with_suffix(".json").read_text(encoding="utf8"))
    places, at = [], 0
    for start, _, word in words:
        hit = text.find(word.lower(), at)
        if 0 <= hit < at + 40:
            places.append((hit, start))
            at = hit + len(word)
    found, seen = [], 0
    for part in line["fr"][:-1]:
        seen += len(said(part)) + 1
        found.append(next(s for p, s in places if p >= seen - 1) - cut)
    return found


async def main():
    Path("build/voice").mkdir(parents=True, exist_ok=True)
    gate = asyncio.Semaphore(3)
    await asyncio.gather(*(speak(line, gate) for line in LINES))


if __name__ == "__main__":
    asyncio.run(main())
    total = sum(len(load(x)[0]) for x in LINES) / SR
    for x in LINES:
        b = breaks(x)
        assert b == sorted(b), x["key"]
    print(len(LINES), "lines,", round(total, 1), "s of speech,", round(total + sum(x["gap"] for x in LINES), 1), "with gaps")

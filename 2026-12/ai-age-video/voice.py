"""Narration: every line is spoken once by a neural voice through edge-tts.

The sound and the word timings are cached in build/voice; later runs reuse them.
"""

import asyncio
import hashlib
import html
import json
import os
import subprocess as sp
from pathlib import Path

import numpy as np

os.chdir(Path(__file__).resolve().parent)
from script import LINES

VOICE, RATE, PITCH = "en-US-EmmaMultilingualNeural", "-4%", "+0Hz"
SR = 48000
CACHE = Path("build/voice")


def spoken(line):
    return line["read"].replace("|", "")


def stem(text):
    return CACHE / hashlib.sha1(f"{VOICE}{RATE}{PITCH}{text}".encode()).hexdigest()[:16]


async def speak(text, gate):
    import edge_tts

    base = stem(text)
    if base.with_suffix(".mp3").exists() and base.with_suffix(".json").exists():
        return
    async with gate:
        for trial in range(8):
            try:
                audio, words = bytearray(), []
                talk = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
                async for part in talk.stream():
                    if part["type"] == "audio":
                        audio += part["data"]
                    elif part["type"] == "WordBoundary":
                        words.append([part["offset"] / 1e7, part["duration"] / 1e7, part["text"]])
                if len(audio) > 4000 and words:
                    base.with_suffix(".mp3").write_bytes(bytes(audio))
                    base.with_suffix(".json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf8")
                    return
            except Exception as ex:  # the service drops connections now and then
                print("retry", type(ex).__name__, ex, flush=True)
            await asyncio.sleep(2 + 3 * trial)
    raise SystemExit("no speech for: " + text)


def samples(line):
    """The line's speech at 48 kHz mono, trimmed of leading and trailing silence, and the seconds cut from the front."""
    raw = sp.check_output(["ffmpeg", "-v", "error", "-i", str(stem(spoken(line)).with_suffix(".mp3")),
                           "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"])
    a = np.frombuffer(raw, "f4")
    loud = np.flatnonzero(np.abs(a) > 0.006)
    first = max(0, loud[0] - int(0.03 * SR))
    last = min(len(a), loud[-1] + int(0.12 * SR))
    a = a[first:last].copy()
    a[-2400:] *= np.linspace(1, 0, 2400)
    return a, first / SR


def breaks(line):
    """Seconds after the trimmed start at which each later caption of the line begins."""
    text = spoken(line)
    _, cut = samples(line)
    words = json.loads(stem(text).with_suffix(".json").read_text(encoding="utf8"))
    places, at = [], 0
    for start, _, w in words:
        w = html.unescape(w)
        k = text.find(w, at)
        if k < 0:
            continue
        places.append((k, start))
        at = k + len(w)
    found, seen = [], 0
    for part in line["read"].split("|")[:-1]:
        seen += len(part)
        nxt = [s for p, s in places if p >= seen]
        found.append(max(0.0, nxt[0] - cut - 0.08))
    return found


def words(line):
    """(seconds after the trimmed start, word) for every spoken word of the line."""
    _, cut = samples(line)
    data = json.loads(stem(spoken(line)).with_suffix(".json").read_text(encoding="utf8"))
    return [[round(start - cut, 3), html.unescape(w)] for start, _, w in data]


async def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    gate = asyncio.Semaphore(4)
    await asyncio.gather(*(speak(spoken(x), gate) for x in LINES))


if __name__ == "__main__":
    asyncio.run(main())
    total = sum(len(samples(x)[0]) for x in LINES) / SR
    print(len(LINES), "lines,", round(total, 1), "s of speech")

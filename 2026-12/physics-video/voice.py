"""Speak each line once with a free neural voice; keep the sound and word timings in build/voice."""

import asyncio
import hashlib
import html
import json
import os
import subprocess as sp
from pathlib import Path

import edge_tts
import numpy as np

os.chdir(Path(__file__).resolve().parent)
from script import LINES

VOICE, RATE, PITCH, SR = "en-US-AndrewMultilingualNeural", "-4%", "+0Hz", 48000  # male, chosen by coin flip; keep it on rebuilds


def spoken(line):
    return line["read"].replace("|", "")


def source(text):
    return Path("build/voice", hashlib.sha1((VOICE + RATE + PITCH + text).encode()).hexdigest()[:14] + ".mp3")


async def speak(text, gate):
    path = source(text)
    if path.exists() and path.with_suffix(".json").exists():
        return
    async with gate:
        for trial in range(6):
            try:
                sound, words = b"", []
                talk = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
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


def load(text):
    """Trimmed samples, and the length cut from the front."""
    raw = sp.check_output(
        ["ffmpeg", "-v", "error", "-i", source(text), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"]
    )
    a = np.frombuffer(raw, "f4")
    loud = np.where(abs(a) > 0.004)[0]
    first = max(0, loud[0] - 1400)
    a = a[first : loud[-1] + 5200].copy()
    a[-1200:] *= np.linspace(1, 0, 1200)
    return a, first / SR


def breaks(line):
    """Seconds from the start of the sound at which each later caption of the line begins."""
    text, cut = spoken(line), load(spoken(line))[1]
    words = json.loads(source(text).with_suffix(".json").read_text(encoding="utf8"))
    places, at = [], 0
    for start, _, word in words:
        at = text.index(html.unescape(word), at)
        places.append((at, start))
        at += len(word)
    found, seen = [], 0
    for part in line["read"].split("|")[:-1]:
        seen += len(part)
        found.append(next(s for p, s in places if p >= seen) - cut)
    return found


async def main():
    Path("build/voice").mkdir(parents=True, exist_ok=True)
    gate = asyncio.Semaphore(3)
    await asyncio.gather(*(speak(spoken(line), gate) for line in LINES))


if __name__ == "__main__":
    asyncio.run(main())
    total = sum(len(load(spoken(x))[0]) for x in LINES) / SR
    print(len(LINES), "lines,", round(total, 1), "s of speech,", round(total + sum(x["gap"] for x in LINES), 1), "with gaps")

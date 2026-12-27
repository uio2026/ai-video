"""Speak each line once and keep it in build/voice, named by its text."""

import asyncio
import hashlib
import os
import subprocess as sp
from pathlib import Path

import edge_tts
import numpy as np

os.chdir(Path(__file__).resolve().parent)
from plan import LINES

VOICE, RATE, SR = "en-US-AvaMultilingualNeural", "-6%", 48000


def source(text):
    return Path("build/voice", hashlib.sha1((VOICE + RATE + text).encode()).hexdigest()[:14] + ".mp3")


async def speak(text, gate):
    path = source(text)
    if path.exists() and path.stat().st_size > 500:
        return
    async with gate:
        for trial in range(5):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(path))
                if path.stat().st_size > 500:
                    return
            except Exception as ex:
                print("retry", type(ex).__name__)
            await asyncio.sleep(2 + 2 * trial)
    raise SystemExit("no speech for: " + text)


def load(text):
    raw = sp.check_output(
        ["ffmpeg", "-v", "error", "-i", source(text), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"]
    )
    a = np.frombuffer(raw, "f4")
    loud = np.where(abs(a) > 0.004)[0]
    a = a[max(0, loud[0] - 1400) : loud[-1] + 5200].copy()
    a[-1200:] *= np.linspace(1, 0, 1200)
    return a


async def main():
    Path("build/voice").mkdir(parents=True, exist_ok=True)
    gate = asyncio.Semaphore(3)
    await asyncio.gather(*(speak(en, gate) for en, *_ in LINES))


if __name__ == "__main__":
    asyncio.run(main())
    print(len(LINES), "lines,", round(sum(len(load(x[0])) for x in LINES) / SR, 1), "s of speech")

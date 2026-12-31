"""Generate an editable, sample-timed reading and two caption tracks."""

import asyncio
import hashlib
import json
import subprocess
from pathlib import Path

import edge_tts
import numpy as np
from scipy.io import wavfile

RATE = 48000
VOICE = "en-GB-RyanNeural"
PACE = "-9%"


async def voice(text):
    digest = hashlib.sha256((VOICE + PACE + text).encode()).hexdigest()[:16]
    target = Path(f"assets/{digest}.mp3")
    for attempt in range(5):
        try:
            if not target.exists():
                temp = Path(f"build/{digest}.mp3")
                await edge_tts.Communicate(text, VOICE, rate=PACE).save(str(temp))
                temp.replace(target)
            source = await asyncio.to_thread(
                subprocess.check_output,
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-i",
                    str(target),
                    "-ac",
                    "1",
                    "-ar",
                    str(RATE),
                    "-f",
                    "f32le",
                    "-",
                ],
            )
            y = np.frombuffer(source, dtype="<f4")
            active = np.flatnonzero(abs(y) > 0.003)
            return y[max(0, active[0] - 2400) : active[-1] + 4800]
        except Exception:
            if attempt == 4:
                raise
            await asyncio.sleep(2 + attempt)


def stamp(seconds):
    m, ms = divmod(round(seconds * 1000), 60000)
    return f"00:{m:02}:{ms // 1000:02},{ms % 1000:03}"


async def main():
    Path("build").mkdir(exist_ok=True)
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    parts, cues = [], []
    t = 0
    for row in Path("story.txt").read_text(encoding="utf-8-sig").splitlines():
        shot, rest, en, zh = row.split("|")
        y = await voice(en)
        start = t + float(rest)
        parts += [np.zeros(round(float(rest) * RATE), np.float32), y]
        t = start + len(y) / RATE
        cues.append({"shot": shot, "start": start, "end": t, "en": en, "zh": zh})
        print(f"{shot:8} {start:.2f} - {t:.2f}", flush=True)
    parts.append(np.zeros(round((np.ceil(t + 6) - t) * RATE), np.float32))
    wavfile.write("build/voice.wav", RATE, np.concatenate(parts))
    Path("build/timing.json").write_text(json.dumps(cues, ensure_ascii=False, indent=2), encoding="utf8")
    for lang in ["en", "zh"]:
        blocks = [
            f"{i + 1}\n{stamp(c['start'] - 0.1)} --> {stamp(c['end'] + 0.17)}\n{c[lang]}\n"
            for i, c in enumerate(cues)
        ]
        Path(f"out/subtitles/The-Day-We-Leave.{lang}.srt").write_text("\n".join(blocks), encoding="utf8")


if __name__ == "__main__":
    asyncio.run(main())

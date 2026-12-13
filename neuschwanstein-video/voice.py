import asyncio
import hashlib
import os
import subprocess
from pathlib import Path

import edge_tts
import numpy as np
from scipy.io import wavfile

os.chdir(Path(__file__).resolve().parent)
for name in ["out", "build"]:
    Path(name).mkdir(exist_ok=True)
lines = [s.split("|") for s in Path("story.txt").read_text(encoding="utf-8-sig").splitlines()]
voice = "en-US-JennyNeural"


async def speak(i, txt):
    path = Path("build", hashlib.sha1((voice + txt).encode()).hexdigest()[:14] + ".mp3")
    if not path.exists() or path.stat().st_size <= 500:
        for trial in range(4):
            try:
                await edge_tts.Communicate(txt, voice, rate="-4%").save(str(path))
                if path.stat().st_size > 500:
                    break
            except Exception as ex:
                print(type(ex).__name__)
            await asyncio.sleep(1 + trial)
    raw = subprocess.check_output(
        ["ffmpeg", "-loglevel", "error", "-i", path, "-ar", "48000", "-ac", "1", "-f", "f32le", "-"]
    )
    a = np.frombuffer(raw, "f")
    ids = np.where(abs(a) > 0.003)[0]
    a = a[max(0, ids[0] - 2304) : ids[-1] + 8100].copy()
    a[-900:] *= np.linspace(1, 0, 900)
    wavfile.write(f"build/{i}.wav", 48000, a)
    print(i, round(len(a) / 48000, 2), txt, flush=True)


async def main():
    for i in range(0, len(lines), 3):
        await asyncio.gather(
            *(
                speak(j, lines[j][0].replace("Neuschwanstein", "Noyshvahnstein"))
                for j in range(i, min(len(lines), i + 3))
            )
        )


if __name__ == "__main__":
    asyncio.run(main())

"""Read every narration line with Microsoft Edge's online Mandarin voice; cache MP3s and word timings."""

import asyncio
import hashlib
import json
import sys
from pathlib import Path

import edge_tts

from story import SAY, SHOTS

VOICE = "zh-CN-XiaoxiaoNeural"  # female, chosen by coin flip for this film
RATE = "-4%"
CACHE = Path("assets/voice")


def spoken(line):
    """The text a line shows and the text the narrator reads."""
    text = line[1].replace("\n", "") if isinstance(line, tuple) else line
    say = SAY.get(text, text)
    # In Greek names 忒 is read tè; the voice sometimes reads it tuī.
    return text, say.replace("忒", "特")


def all_lines():
    for shot in SHOTS:
        for line in shot.get("lines", []):
            yield spoken(line)


def key(say):
    return hashlib.sha1(f"{VOICE}|{RATE}|{say}".encode("utf-8")).hexdigest()[:16]


async def synth(say, mp3, js):
    words = []
    with open(mp3, "wb") as f:
        async for chunk in edge_tts.Communicate(say, VOICE, rate=RATE, boundary="WordBoundary").stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append([chunk["offset"] / 1e7, chunk["duration"] / 1e7, chunk["text"]])
    js.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")


async def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = []
    for _, say in all_lines():
        k = key(say)
        mp3, js = CACHE / f"{k}.mp3", CACHE / f"{k}.json"
        if not (mp3.exists() and js.exists() and mp3.stat().st_size > 1000):
            todo.append((say, mp3, js))
    print(f"{len(todo)} lines to read", flush=True)
    for say, mp3, js in todo:
        for attempt in range(5):
            try:
                await synth(say, mp3, js)
                break
            except Exception as e:  # the service sometimes drops a connection
                print("retry", attempt, e, file=sys.stderr, flush=True)
                await asyncio.sleep(3 + 3 * attempt)
        else:
            raise SystemExit(f"could not read: {say}")
        print("ok", say[:24], flush=True)


if __name__ == "__main__":
    asyncio.run(main())

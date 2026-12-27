"""Narration: every line spoken by edge-tts with word timings, cached in build/voice by a hash of its text."""
import asyncio
import hashlib
import json
import os
import subprocess
import sys

import edge_tts

from script import SCENES, VOICE

HERE = os.path.dirname(os.path.abspath(__file__))
VDIR = os.path.join(HERE, "build", "voice")
RATE = "-3%"


def spoken(st):
    if st["say"]:
        return " ".join(st["say"])
    return " ".join(p.strip() for p in st["en"].split("|"))


def key(st):
    return hashlib.sha1(f"{VOICE}|{RATE}|{spoken(st)}".encode()).hexdigest()[:16]


async def speak(text, mp3, js):
    for attempt in range(5):
        try:
            com = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
            words, audio = [], bytearray()
            async for ch in com.stream():
                if ch["type"] == "audio":
                    audio += ch["data"]
                elif ch["type"] == "WordBoundary":
                    words.append(dict(t=ch["offset"] / 1e7, d=ch["duration"] / 1e7, w=ch["text"]))
            if not audio or not words:
                raise RuntimeError("empty response")
            open(mp3, "wb").write(audio)
            json.dump(words, open(js, "w"), indent=0)
            return
        except Exception as e:  # network hiccups
            print("  retry", attempt + 1, e)
            await asyncio.sleep(2 + 3 * attempt)
    raise RuntimeError("edge-tts failed for: " + text)


def main():
    os.makedirs(VDIR, exist_ok=True)
    todo = []
    for sc in SCENES:
        for st in sc["steps"]:
            if st["type"] == "line":
                k = key(st)
                wav = os.path.join(VDIR, k + ".wav")
                if not os.path.exists(wav):
                    todo.append((st, k))
    print(f"voice: {len(todo)} lines to speak")
    for st, k in todo:
        mp3, js, wav = (os.path.join(VDIR, k + x) for x in (".mp3", ".json", ".wav"))
        asyncio.run(speak(spoken(st), mp3, js))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "48000", "-ac", "1", wav], check=True)
        print("  ", spoken(st)[:70])


if __name__ == "__main__":
    main()

"""Timings shared by picture and sound. Chapters start on bars of the waltz, cuts on its beats."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from plan import CHAPTERS, LINES, SHOTS, SIGNS

FPS = 30
BEAT = 60 / 126
BAR = 3 * BEAT
START = BAR * 1.5
LEAD = 0.30


def build():
    cache = Path("build/durations.json")
    texts = [x[0] for x in LINES]
    known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    if any(t not in known for t in texts):
        from voice import SR, load

        known = {t: len(load(t)) / SR for t in texts}
        cache.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    length = [known[t] for t in texts]
    heads = {line: LEAD + BAR * hush for line, _, hush in CHAPTERS}
    cues, t = [], START
    for i, d in enumerate(length):
        if i in heads and i:
            # The picture changes on a bar line, shortly before the first word.
            t = -(-(t - LEAD) // BAR) * BAR + heads[i]
        cues.append(t)
        t += d + LINES[i][2]
    end = -(-t // BAR) * BAR
    total = round(end * FPS) / FPS
    shots = []
    for s in SHOTS:
        at = cues[s["line"]] + s["shift"]
        at = cues[s["line"]] - heads[s["line"]] if s["line"] in heads and s["line"] else at
        at = round(at / BEAT) * BEAT if s["line"] else 0
        shots.append({**s, "t0": round(at * FPS) / FPS})
    for s, after in zip(shots, shots[1:] + [{"t0": total}]):
        s["t1"] = after["t0"]
        assert s["t1"] - s["t0"] > 0.9, s
    signs = []
    for s in SIGNS:
        at = cues[s["line"]] + s["shift"]
        # A plaque leaves with its picture, so it never labels the next place.
        leave = next(x["t1"] for x in shots if x["t1"] > at + 0.3) - at
        hold = s["hold"] if s.get("carry") else min(s["hold"], leave)
        assert hold > 1.5, s
        signs.append({**s, "t0": at, "hold": hold})
    chapters = [(name, cues[line] - heads[line] if line else 0) for line, name, _ in CHAPTERS]
    return cues, length, shots, signs, chapters, total


CUES, LENGTH, SHOT_LIST, SIGN_LIST, CHAPTER_LIST, TOTAL = build()


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    for k, lang in enumerate(("en", "zh")):
        text = ""
        for i, t in enumerate(CUES):
            text += f"{i + 1}\n{stamp(t)} --> {stamp(t + LENGTH[i] + 0.2)}\n{LINES[i][k]}\n\n"
        Path(f"out/subtitles/france.{lang}.srt").write_text(text, encoding="utf8", newline="\n")


if __name__ == "__main__":
    subtitles()
    print(f"{TOTAL:.2f} s, {TOTAL / BAR:.1f} bars")
    for name, t in CHAPTER_LIST:
        print(f"{t:7.2f}  bar {t / BAR:6.1f}  {name}")
    for s in SHOT_LIST:
        print(f"{s['t0']:7.2f} {s['t1'] - s['t0']:5.2f}  {s['kind']} {s['src']}")

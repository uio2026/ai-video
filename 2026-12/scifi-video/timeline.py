"""Times shared by picture and sound, worked out from the recorded speech."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, KEYS, LINES

FPS = 30
START = 3.5
# Seconds of picture and music between the turn to a chapter and its first word.
HUSH = {"title": 6.0, "worlds": 5.0, "prometheus": 5.0, "voyages": 5.0, "machines": 5.0, "golden": 5.0, "inner": 5.0,
        "cyber": 5.0, "many": 5.0, "close": 2.0}


def measure():
    cache = Path("build/durations.json")
    known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    if any(x["read"] not in known for x in LINES):
        from voice import SR, breaks, load, spoken

        for x in LINES:
            if x["read"] not in known:
                known[x["read"]] = [len(load(spoken(x))[0]) / SR, [float(b) for b in breaks(x)]]
        cache.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    return [known[x["read"]] for x in LINES]


def build():
    size = measure()
    heads = {line: HUSH.get(key, 0) for line, key, *_ in CHAPTERS}
    cues, t = [], START
    for i, (d, _) in enumerate(size):
        t += heads.get(i, 0)
        cues.append(t)
        t += d + LINES[i]["gap"]
    chapters = {key: cues[line] - heads[line] for line, key, *_ in CHAPTERS}
    chapters["open"] = 0.0
    return cues, [d for d, _ in size], [b for _, b in size], chapters, round(t * FPS) / FPS


CUES, LENGTH, BREAKS, STARTS, TOTAL = build()


def when(spot, shift=0.0):
    """Time of "key", of "key|1" (its second caption), of "key>" (its end) or of "#chapter"."""
    if spot[0] == "#":
        return STARTS[spot[1:]] + shift
    if spot.endswith(">"):
        i = KEYS[spot[:-1]]
        return CUES[i] + LENGTH[i] + shift
    key, _, part = spot.partition("|")
    i = KEYS[key]
    return CUES[i] + (BREAKS[i][int(part) - 1] if part and part != "0" else 0) + shift


def captions(lang):
    rows = []
    for i, x in enumerate(LINES):
        edge = [0, *BREAKS[i], LENGTH[i] + min(0.6, x["gap"] - 0.1)]  # the last words linger a little
        rows += [(CUES[i] + a, CUES[i] + b, z.strip()) for a, b, z in zip(edge, edge[1:], x[lang].split("|"))]
    return rows


CAPTIONS = [(a, b, en, zh) for (a, b, en), (_, _, zh) in zip(captions("en"), captions("zh"))]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    rows = {"en": [(a, b, en) for a, b, en, _ in CAPTIONS], "zh": [(a, b, zh) for a, b, _, zh in CAPTIONS]}
    rows["en-zh"] = [(a, b, f"{en}\n{zh}") for a, b, en, zh in CAPTIONS]
    for lang, part in rows.items():
        text = "".join(f"{n}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for n, (a, b, s) in enumerate(part, 1))
        Path(f"out/subtitles/scifi.{lang}.srt").write_text(text, encoding="utf8", newline="\n")


if __name__ == "__main__":
    subtitles()
    print(f"{TOTAL:.2f} s")
    for x, t, d in zip(LINES, CUES, LENGTH):
        print(f"{t:7.2f} {d:5.2f}  {x['key']}")

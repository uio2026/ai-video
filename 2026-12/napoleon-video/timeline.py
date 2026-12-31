"""Times shared by picture, 3D scenes and sound, worked out from the recorded speech."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, KEYS, LINES

FPS = 30
START = 5.2
# Seconds between the turn of the picture and the first word of a chapter: the name is being signed.
HUSH = {"page": 0, "buonaparte": 6.4, "bonaparte": 6.4, "consul": 6.8, "napoleon": 6.4, "napol": 6.6, "n": 6.4,
        "general": 6.8, "nom": 7.0, "fin": 3.0}
TAIL = 7.0


def measure():
    cache = Path("build/durations.json")
    known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    from voice import source

    fresh = {}
    for x in LINES:
        name = source(x).stem
        if name not in known:
            from voice import SR, breaks, load

            known[name] = [len(load(x)[0]) / SR, [float(b) for b in breaks(x)]]
        fresh[name] = known[name]
    cache.write_text(json.dumps(fresh, indent=0), encoding="utf8")
    return [fresh[source(x).stem] for x in LINES]


def build():
    size = measure()
    heads = {line: HUSH[key] for line, key in CHAPTERS}
    cues, t = [], START
    for i, (d, _) in enumerate(size):
        t += heads.get(i, 0)
        cues.append(t)
        t += d + LINES[i]["gap"]
    total = round((t + TAIL) * FPS) / FPS
    return cues, [d for d, _ in size], [b for _, b in size], [(k, cues[n] - heads[n]) for n, k in CHAPTERS], total


CUES, LENGTH, BREAKS, CHAPTER_LIST, TOTAL = build()


def when(spot, shift=0.0):
    """Time of "key", of "key|1" (its second caption), of "key>" (its end) or of "#chapter"."""
    if spot[0] == "#":
        return dict(CHAPTER_LIST)[spot[1:]] + shift
    if spot.endswith(">"):
        i = KEYS[spot[:-1]]
        return CUES[i] + LENGTH[i] + shift
    key, _, part = spot.partition("|")
    i = KEYS[key]
    return CUES[i] + (BREAKS[i][int(part) - 1] if part else 0) + shift


def captions():
    rows = []
    for i, x in enumerate(LINES):
        edge = [0, *BREAKS[i], LENGTH[i] + min(0.22, x["gap"] - 0.04)]
        rows += [(CUES[i] + a, CUES[i] + b, f, z) for a, b, f, z in zip(edge, edge[1:], x["fr"], x["zh"])]
    return rows


CAPTIONS = captions()


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    for lang, pick in (("fr", lambda f, z: f), ("zh", lambda f, z: z), ("fr-zh", lambda f, z: f"{f}\n{z}")):
        text = "".join(f"{n}\n{stamp(a)} --> {stamp(b)}\n{pick(f, z)}\n\n" for n, (a, b, f, z) in enumerate(CAPTIONS, 1))
        Path(f"out/subtitles/napoleon.{lang}.srt").write_text(text, encoding="utf8", newline="\n")


if __name__ == "__main__":
    subtitles()
    times = {x["key"]: [CUES[i], LENGTH[i], BREAKS[i]] for i, x in enumerate(LINES)}
    Path("build/times.json").write_text(json.dumps({"lines": times, "chapters": CHAPTER_LIST, "total": TOTAL}), encoding="utf8")
    print(f"{TOTAL:.2f} s = {TOTAL // 60:.0f}:{TOTAL % 60:04.1f}, {len(CAPTIONS)} captions")
    for name, t in CHAPTER_LIST:
        print(f"{t:8.2f}  {name}")
    for i, x in enumerate(LINES):
        print(f"{x['key']}:{CUES[i]:.1f}+{LENGTH[i]:.1f}", end="  ")

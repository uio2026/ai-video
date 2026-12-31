"""Times shared by picture and sound, worked out from the recorded speech."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
import shots as plan
from script import CHAPTERS, KEYS, LINES

FPS = 30
START = 4.6
# Seconds of music between the turn of the picture and the first word of a chapter.
HUSH = {"age": 2.4, "nobunaga": 3.6, "hideyoshi": 2.6, "ieyasu": 3.0, "after": 2.6}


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
    heads = {line: HUSH.get(key, 0) for line, key in CHAPTERS}
    cues, t = [], START
    for i, (d, _) in enumerate(size):
        t += heads.get(i, 0)
        cues.append(t)
        t += d + LINES[i]["gap"]
    total = round(t * FPS) / FPS
    chapters = [(key, cues[line] - heads[line]) for line, key in CHAPTERS]
    return cues, [d for d, _ in size], [b for _, b in size], chapters, total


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


def captions(lang):
    rows = []
    for i, x in enumerate(LINES):
        edge = [0, *BREAKS[i], LENGTH[i] + 0.22]
        rows += [(CUES[i] + a, CUES[i] + b, z) for a, b, z in zip(edge, edge[1:], x[lang].split("|"))]
    return rows


def arrange():
    shots = []
    for s in plan.SHOTS:
        shots.append({**s, "t0": round(max(0, when(s["at"], s["shift"])) * FPS) / FPS})
    shots[0]["t0"] = 0.0
    for s, after in zip(shots, shots[1:] + [{"t0": TOTAL}]):
        s["t1"] = after["t0"]
        assert s["t1"] - s["t0"] > 1.2, (s, s["t1"] - s["t0"])
    marks = []
    for m in plan.MARKS:
        a = when(m["at"], m["shift"])
        b = when(m["until"]) if m.get("until") else a + m["hold"]
        if not m.get("carry"):
            b = min(b, next(s["t1"] for s in shots if s["t1"] > a + 0.4))
        assert b - a > 1.2, (m, b - a)
        marks.append({**m, "t0": a, "t1": b})
    return shots, marks, [{**k, "t0": when(k["at"], k["shift"])} for k in plan.INKS]


SHOT_LIST, MARK_LIST, INK_LIST = arrange()
CAPTIONS = [(a, b, ja, zh) for (a, b, ja), (_, _, zh) in zip(captions("ja"), captions("zh"))]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    rows = {"ja": [(a, b, ja) for a, b, ja, _ in CAPTIONS], "zh": [(a, b, zh) for a, b, _, zh in CAPTIONS]}
    rows["ja-zh"] = [(a, b, f"{ja}\n{zh}") for a, b, ja, zh in CAPTIONS]
    for lang, part in rows.items():
        text = "".join(f"{n}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for n, (a, b, s) in enumerate(part, 1))
        Path(f"out/subtitles/tenkabito.{lang}.srt").write_text(text, encoding="utf8", newline="\n")


if __name__ == "__main__":
    subtitles()
    print(f"{TOTAL:.2f} s")
    for name, t in CHAPTER_LIST:
        print(f"{t:7.2f}  {name}")
    for n, s in enumerate(SHOT_LIST):
        print(f"{n:3} {s['t0']:7.2f} {s['t1'] - s['t0']:5.2f}  {s['kind']:6} {s.get('src', '')}")

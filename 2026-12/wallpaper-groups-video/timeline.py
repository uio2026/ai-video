"""Times shared by picture and sound, worked out from the recorded speech."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, KEYS, LINES

FPS = 30
START = 3.5
TAIL = 3.0  # seconds of picture and music after the closing line
# Seconds of picture and music between the turn to a chapter and its first word.
HUSH = {"open": 6.0, "close": 2.0}
HUSH_DEFAULT = 4.5


TRIM = 1  # bump when the trim thresholds in voice.load() change, so cached durations are re-measured


def key_of(x):
    from voice import SPEED, VOICE

    return f"{TRIM}|" + VOICE + str(SPEED) + (x.get("read") or x["en"])


def measure(synthesize=False):
    """[(seconds, [break times])] per line from build/durations.json; synthesize only when asked."""
    cache = Path("build/durations.json")
    known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    if all(key_of(x) in known for x in LINES):
        return [known[key_of(x)] for x in LINES], False
    if not synthesize:  # no real speech yet: estimate so that the module still imports
        out = []
        for x in LINES:
            parts = [len(p.split()) for p in x["en"].split("|")]
            d = max(1.5, sum(parts) * 0.42)
            at, b = 0, []
            for p in parts[:-1]:
                at += p
                b.append(at / sum(parts) * d)
            out.append([d, b])
        return out, True
    from voice import SR, breaks, load, speak

    for x in LINES:
        if key_of(x) not in known:
            speak(x)
            known[key_of(x)] = [len(load(x)[0]) / SR, [float(b) for b in breaks(x)]]
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    return [known[key_of(x)] for x in LINES], False


def build(sizes, breaks):
    """sizes: seconds per line; breaks: per line, start of each later caption.
    Returns (cues, length, breaks, starts, total)."""
    heads = {line: HUSH.get(key, HUSH_DEFAULT) for line, key, *_ in CHAPTERS}
    cues, t = [], START
    for i, d in enumerate(sizes):
        t += heads.get(i, 0)
        cues.append(t)
        t += d + LINES[i]["gap"]
    starts = {key: cues[line] - heads[line] for line, key, *_ in CHAPTERS}
    starts["open"] = 0.0
    total = round((cues[-1] + sizes[-1] + TAIL) * FPS) / FPS
    fixed = []
    for b, d in zip(breaks, sizes):  # never before the start, never going back, never past the end
        last, row = 0.0, []
        for v in b:
            last = min(max(float(v), last), d)
            row.append(last)
        fixed.append(row)
    return cues, list(sizes), fixed, starts, total


_known, ESTIMATED = measure()
CUES, LENGTH, BREAKS, STARTS, TOTAL = build([d for d, _ in _known], [b for _, b in _known])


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


def captions(lang, cues=None, length=None, breaks=None):
    cues, length, breaks = cues or CUES, length or LENGTH, breaks or BREAKS
    rows = []
    for i, x in enumerate(LINES):
        edge = [0, *breaks[i], length[i] + min(0.6, x["gap"] - 0.1)]  # the last words linger a little
        rows += [(cues[i] + a, cues[i] + b, z.strip()) for a, b, z in zip(edge, edge[1:], x[lang].split("|"))]
    for n, (a, b, z) in enumerate(rows):  # a caption stays up at least a second, if the next one allows
        room = rows[n + 1][0] - 0.05 if n + 1 < len(rows) else a + 1.0
        rows[n] = (a, max(b, min(a + 1.0, room)), z)
    return rows


CAPTIONS = [(a, b, en, zh) for (a, b, en), (_, _, zh) in zip(captions("en"), captions("zh"))]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def shots():
    """Every line as a shot [key, start, end]; chapters and covers are read from `starts`."""
    return [[x["key"], CUES[i], CUES[i] + LENGTH[i]] for i, x in enumerate(LINES)]


def require_real():
    """Refuse to go on with estimated durations: run `python timeline.py` to speak and measure every line."""
    if ESTIMATED:
        raise RuntimeError("timeline uses ESTIMATED durations (build/durations.json lacks a line); run `python timeline.py` first")


def write():
    require_real()
    Path("build").mkdir(exist_ok=True)
    data = {"cues": CUES, "length": LENGTH, "breaks": BREAKS, "starts": STARTS, "total": TOTAL, "shots": shots()}
    Path("build/timeline.json").write_text(json.dumps(data, indent=1), encoding="utf8")


if __name__ == "__main__":
    if ESTIMATED:
        _known, ESTIMATED = measure(synthesize=True)
        CUES, LENGTH, BREAKS, STARTS, TOTAL = build([d for d, _ in _known], [b for _, b in _known])
        CAPTIONS = [(a, b, en, zh) for (a, b, en), (_, _, zh) in zip(captions("en"), captions("zh"))]
    require_real()
    write()
    print(len(LINES), "lines,", f"{TOTAL:.2f} s total", "(estimated)" if ESTIMATED else "")

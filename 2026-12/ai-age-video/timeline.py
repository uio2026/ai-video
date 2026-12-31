"""One clock for picture, sound and captions, worked out from the recorded speech."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import CHAPTERS, KEYS, LINES

FPS = 30
LEAD = 2.5  # seconds of picture before the first word
TAIL = 5.0  # seconds after the last word
# seconds of picture and music between the turn to a chapter and its first word
HUSH = {"open": 0.0, "title": 2.6, "close": 2.0}
CARD = 4.4  # numbered chapters


def measure():
    cache = Path("build/durations.json")
    known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    if any(len(known.get(x["read"], ())) < 3 for x in LINES):
        from voice import SR, breaks, samples, words

        for x in LINES:
            if len(known.get(x["read"], ())) < 3:
                known[x["read"]] = [len(samples(x)[0]) / SR, breaks(x), words(x)]
        cache.parent.mkdir(exist_ok=True)
        cache.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
    return [known[x["read"]] for x in LINES]


def build():
    sizes = measure()
    heads = {line: HUSH.get(key, CARD) for line, key, *_ in CHAPTERS}
    cues, t = [], LEAD
    for i, (d, *_) in enumerate(sizes):
        t += heads.get(i, 0.0)
        cues.append(t)
        t += d + LINES[i]["gap"]
    starts = {key: cues[line] - heads[line] for line, key, *_ in CHAPTERS}
    starts["open"] = 0.0
    total = round((cues[-1] + sizes[-1][0] + TAIL) * FPS) / FPS
    return cues, [d for d, *_ in sizes], [b for _, b, _ in sizes], [w for *_, w in sizes], starts, total


CUES, LENGTH, BREAKS, WORDS, STARTS, TOTAL = build()


def word(key, text, nth=0, shift=0.0):
    """Time at which the nth spoken word starting with text is said in line key."""
    i = KEYS[key]
    hits = [t for t, w in WORDS[i] if w.lower().startswith(text.lower())]
    assert len(hits) > nth, (key, text, [w for _, w in WORDS[i]])
    return CUES[i] + hits[nth] + shift


def when(spot, shift=0.0):
    """Time of "key", "key|2" (its third caption), "key>" (its end) or "#chapter"."""
    if spot[0] == "#":
        return STARTS[spot[1:]] + shift
    if spot.endswith(">"):
        i = KEYS[spot[:-1]]
        return CUES[i] + LENGTH[i] + shift
    key, _, part = spot.partition("|")
    i = KEYS[key]
    return CUES[i] + (BREAKS[i][int(part) - 1] if part and part != "0" else 0.0) + shift


def _rows(lang):
    rows = []
    for i, x in enumerate(LINES):
        edge = [0.0, *BREAKS[i], LENGTH[i] + 0.25]
        rows += [(CUES[i] + a, CUES[i] + b, s.strip(), i) for a, b, s in zip(edge, edge[1:], x[lang].split("|"))]
    return rows


CAPTIONS = [(a, b, en, zh, i) for (a, b, en, i), (_, _, zh, _) in zip(_rows("en"), _rows("zh"))]
SPEC = [(CUES[i] - 0.4, CUES[i] + LENGTH[i] + 0.3) for i, x in enumerate(LINES) if x["spec"]]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    sets = {"en": [(a, b, en) for a, b, en, _, _ in CAPTIONS], "zh": [(a, b, zh) for a, b, _, zh, _ in CAPTIONS],
            "en-zh": [(a, b, f"{en}\n{zh}") for a, b, en, zh, _ in CAPTIONS]}
    for lang, rows in sets.items():
        text = "".join(f"{n}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for n, (a, b, s) in enumerate(rows, 1))
        Path(f"out/subtitles/the-age-of-ai.{lang}.srt").write_text(text, encoding="utf8", newline="\n")


if __name__ == "__main__":
    subtitles()
    for x, t, d in zip(LINES, CUES, LENGTH):
        print(f"{t:7.2f} {d:5.2f}  {x['key']}")
    print(f"total {TOTAL:.2f} s = {int(TOTAL // 60)}:{TOTAL % 60:05.2f}")

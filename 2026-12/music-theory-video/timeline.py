"""The film's clock: when each line, example and card happens, shared by picture, sound, captions and checks.

Writes build/timeline.json and the three SRT files in out/.
"""
import json
import os
import re

from scipy.io import wavfile

from music import EX
from script import SCENES
from voice import VDIR, key, spoken

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "out")
CARD = 3.4          # chapter card length
LEAD_IN = 0.5
TAIL = 2.0


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def phrase_times(st, words, dur):
    """Map the caption phrases onto edge-tts word timings by matching letters."""
    src = st["say"] if st["say"] else [p.strip() for p in st["en"].split("|")]
    bounds, pos = [], 0
    for p in src:
        bounds.append(pos)
        pos += len(norm(p))
    wpos, acc = [], 0
    for w in words:
        wpos.append(acc)
        acc += len(norm(w["w"]))
    out = []
    for i, b in enumerate(bounds):
        j = next((k for k, wp in enumerate(wpos) if wp >= b), len(words) - 1)
        start = words[j]["t"] if i else 0.0
        out.append(start)
    ends = out[1:] + [dur]
    return list(zip(out, ends))


def main():
    t = LEAD_IN
    scenes, cues, music, lines = [], [], [], []
    for sc in SCENES:
        s0 = t
        steps = []
        for i, st in enumerate(sc["steps"]):
            nxt = sc["steps"][i + 1] if i + 1 < len(sc["steps"]) else None
            if st["type"] == "line":
                k = key(st)
                sr, x = wavfile.read(os.path.join(VDIR, k + ".wav"))
                dur = len(x) / sr
                words = json.load(open(os.path.join(VDIR, k + ".json")))
                ph = phrase_times(st, words, dur)
                en = [p.strip() for p in st["en"].split("|")]
                zh = [p.strip() for p in st["zh"].split("|")]
                for (a, b), e_, z_ in zip(ph, en, zh):
                    cues.append(dict(t0=round(t + a, 3), t1=round(t + b, 3), en=e_, zh=z_))
                lines.append(dict(t=round(t, 3), dur=round(dur, 3), wav=k + ".wav", text=spoken(st),
                                  words=[dict(t=round(t + w["t"], 3), d=w["d"], w=w["w"]) for w in words]))
                if st["music"]:
                    music.append(dict(name=st["music"], t=round(t, 3)))
                gap = st["gap"] if st["gap"] is not None else (0.35 if nxt and nxt["type"] == "play" else 0.6)
                steps.append(dict(type="line", k=st["k"], t0=round(t, 3), t1=round(t + dur, 3)))
                t += dur + gap
            elif st["type"] == "play":
                t += st["pre"]
                L = EX[st["name"]].length
                music.append(dict(name=st["name"], t=round(t, 3)))
                steps.append(dict(type="play", k=st["k"], name=st["name"], t0=round(t, 3), t1=round(t + L, 3)))
                t += L + st["post"]
            elif st["type"] == "card":
                music.append(dict(name=st["name"], t=round(t + 0.15, 3)))
                steps.append(dict(type="card", k=None, en=st["en"], zh=st["zh"], num=st["num"], t0=round(t, 3),
                                  t1=round(t + CARD, 3)))
                t += CARD
            elif st["type"] == "title":
                music.append(dict(name=st["name"], t=round(t, 3)))
                steps.append(dict(type="title", k="title", t0=round(t, 3), t1=round(t + st["dur"], 3)))
                t += st["dur"]
        t += 0.4
        scenes.append(dict(id=sc["id"], t0=round(s0, 3), t1=round(t, 3), steps=steps))
    total = t + TAIL
    scenes[-1]["t1"] = round(total, 3)
    tl = dict(total=round(total, 3), scenes=scenes, cues=cues, music=music, lines=lines)
    os.makedirs(B, exist_ok=True)
    json.dump(tl, open(os.path.join(B, "timeline.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    write_srt(cues)
    m, s = divmod(total, 60)
    print(f"timeline: {int(m)}:{s:04.1f}, {len(cues)} caption cues, {len(music)} music cues")


def stamp(x):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"


def write_srt(cues):
    os.makedirs(os.path.join(OUT, "subtitles"), exist_ok=True)
    for suffix, fn in (("en", lambda c: c["en"]), ("zh", lambda c: c["zh"]), ("en-zh", lambda c: c["en"] + "\n" + c["zh"])):
        with open(os.path.join(OUT, "subtitles", f"music-theory-heard.{suffix}.srt"), "w", encoding="utf-8", newline="") as f:
            for i, c in enumerate(cues, 1):
                f.write(f"{i}\n{stamp(c['t0'])} --> {stamp(c['t1'])}\n{fn(c)}\n\n")


if __name__ == "__main__":
    main()

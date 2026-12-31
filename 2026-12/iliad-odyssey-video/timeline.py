"""Lay the shots, lines and captions on one clock from the recorded narration.

Writes build/timeline.json, read by render.py and sound.py, and the Chinese SRT in out/.
"""

import json
import re
import subprocess
from pathlib import Path

from story import SHOTS
from voice import CACHE, key, spoken

GAP = 0.36          # pause after a line
GAP_STOP = 0.52     # after a line that ends a sentence
LEAD = 1.3          # picture before the first line of a shot
LEAD_CHAPTER = 2.4  # a little longer when a chapter opens
TAIL = 0.7          # picture after the last line
QUOTE_PAD = 0.9     # stillness around a quotation
MAX_CAP = 18        # characters per caption line


def duration(mp3):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", str(mp3)])
    return float(out)


def chunks(text):
    """Split a line into caption phrases at punctuation, each short enough for one line."""
    parts = re.findall(r"[^，。；：！？、]+[，。；：！？、]?", text)
    out, cur = [], ""
    for p in parts:
        if cur and (cur[-1] in "。！？" or len(cur) + len(p.rstrip("，。；：、")) > MAX_CAP):
            out.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        out.append(cur)
    final = []
    for c in out:
        while len(c.rstrip("，。；：、")) > MAX_CAP + 4:  # an unbroken run: cut it at a fair point
            cut = len(c) // 2
            final.append(c[:cut])
            c = c[cut:]
        final.append(c)
    return final


def caption_text(c):
    c = c.strip()
    return re.sub(r"[，。；：、]$", "", c)


def time_chunks(text, say, start, dur, words):
    """Time each phrase by the voice's word boundaries when the text was read as written."""
    pieces = chunks(text)
    if say == text.replace("忒", "特") and words:
        # character index -> time, from word boundaries over the text without punctuation
        plain = re.sub(r"[^\w]", "", say)
        times, pos = [], 0
        for off, d, w in words:
            w = re.sub(r"[^\w]", "", w)
            i = plain.find(w, pos)
            if i < 0:
                continue
            times.append((i, off))
            pos = i + len(w)
        out, consumed = [], 0
        for k, p in enumerate(pieces):
            n = len(re.sub(r"[^\w]", "", p))
            t0 = next((t for i, t in times if i >= consumed), None)
            out.append([start + (t0 if t0 is not None else consumed / max(len(plain), 1) * dur), p])
            consumed += n
        res = []
        for k, (t, p) in enumerate(out):
            end = out[k + 1][0] if k + 1 < len(out) else start + dur
            res.append([round(t, 3), round(end, 3), caption_text(p)])
        return res
    total = sum(len(p) for p in pieces)
    t, res = start, []
    for p in pieces:
        d = dur * len(p) / total
        res.append([round(t, 3), round(t + d, 3), caption_text(p)])
        t += d
    return res


def build():
    t = 0.0
    shots, caps, voice = [], [], []
    prev_plate = None
    for i, s in enumerate(SHOTS):
        sh = {k: v for k, v in s.items() if k != "lines"}
        sh["index"] = i
        same = s.get("plate") and s.get("plate") == prev_plate
        lead = 0.5 if same else (LEAD_CHAPTER if s.get("chapter") else LEAD)
        if s["kind"] == "title":
            lead = 1.6 if s.get("lines") else 0.0
        sh["start"] = round(t, 3)
        cur = t + lead
        sh["lines"] = []
        for j, line in enumerate(s.get("lines", [])):
            text, say = spoken(line)
            k = key(say)
            d = duration(CACHE / f"{k}.mp3")
            words = json.loads((CACHE / f"{k}.json").read_text(encoding="utf-8"))
            quote = isinstance(line, tuple)
            if quote:
                cur += QUOTE_PAD
            entry = {"t": round(cur, 3), "dur": round(d, 3), "text": text, "quote": quote}
            if quote:
                entry["quote_text"] = line[1]
                entry["by"] = line[2]
            sh["lines"].append(entry)
            voice.append([round(cur, 3), k])
            if not quote:
                caps += time_chunks(text, say, cur, d, words)
            cur += d + (QUOTE_PAD if quote else 0)
            cur += GAP_STOP if text[-1] in "。！？”" else GAP
        if s["kind"] == "title":
            cur = max(cur, t + s.get("hold", 4.0))
        end = cur + s.get("tail", TAIL)
        sh["end"] = round(end, 3)
        shots.append(sh)
        t = end
        prev_plate = s.get("plate")
    total = round(t + 1.0, 3)
    Path("build").mkdir(exist_ok=True)
    Path("build/timeline.json").write_text(json.dumps({"duration": total, "shots": shots, "captions": caps,
                                                       "voice": voice}, ensure_ascii=False, indent=1),
                                           encoding="utf-8")
    Path("out/subtitles").mkdir(parents=True, exist_ok=True)
    srt = []
    for n, (a, b, c) in enumerate(caps, 1):
        f = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"
        srt.append(f"{n}\n{f(a)} --> {f(b)}\n{c}\n")
    Path("out/subtitles/Iliad-Odyssey.zh.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"{len(shots)} shots, {len(caps)} captions, {total / 60:.1f} min")
    return total


if __name__ == "__main__":
    build()

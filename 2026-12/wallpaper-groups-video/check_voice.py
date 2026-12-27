"""ASR round trip: transcribe each spoken line and report where it strays from the English text."""

import json
import os
import re
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from script import LINES
from voice import source

HARD = ["Haüy", "Schoenflies", "Schattschneider", "Fedorov", "Pólya", "Niggli", "Bravais", "Escher", "Thurston",
        "Shechtman", "Darb-i Imam", "Isfahan", "Alhambra", "Grünbaum", "orbifold"]


def norm(t):
    return re.findall(r"[a-z0-9']+", t.lower().replace("-", " "))


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = list(range(len(h) + 1))
    for i, a in enumerate(r, 1):
        prev, d[0] = d[0], i
        for j, b in enumerate(h, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (a != b))
    return d[-1] / max(1, len(r))


def main():
    import stable_whisper

    model = stable_whisper.load_model("base", device="cpu")
    cache = Path("build/asr.json")
    known = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    only = set(sys.argv[1:])
    rows = []
    for x in LINES:
        wav = source(x)
        key = wav.stem
        if key not in known:
            known[key] = model.transcribe(str(wav), language="en", verbose=None, fp16=False).text.strip()
            cache.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding="utf8")
        rows.append((x, known[key]))
    bad = [(wer(x["en"].replace("|", ""), t), x, t) for x, t in rows]
    print("== lines with WER > 0.25")
    for w, x, t in sorted(bad, key=lambda r: -r[0]):
        if w > 0.25:
            print(f"{w:.2f} {x['key']}\n   en : {x['en'].replace('|', '')}\n   asr: {t}")
    print("== hard names (asr text around each)")
    for name in HARD:
        stem = name.lower()[:4]
        for x, t in rows:
            if name.lower() in x["en"].lower():
                m = re.search(r"\S*\s*\S*\s*\S*" + re.escape(stem[:3]) + r"\S*\s*\S*", t, re.I)
                print(f"{name:16} {x['key']:14} -> {m.group(0) if m else '(not matched) ' + t[:60]}")
    print("== group names")
    for x, t in rows:
        if x["key"].startswith("g_"):
            print(f"{x['key']:10} read: {(x.get('read') or x['en']).replace('|','')[:70]}\n           asr : {t[:70]}")


if __name__ == "__main__":
    main()

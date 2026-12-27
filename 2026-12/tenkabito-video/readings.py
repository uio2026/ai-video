"""Check the pronunciation: write down in kana what the voice says. python readings.py [key ...]

Optional. Needs faster-whisper, which fetches its model (1.6 GB) on first use. Kanji, letters and
digits are barred from the output, so a misread name shows up as the wrong kana. Read the list
in build/readings.txt against the script.
"""

import os
import re
import sys
from pathlib import Path

from faster_whisper import WhisperModel

os.chdir(Path(__file__).resolve().parent)
from script import LINES
from voice import source, spoken

model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=max(2, os.cpu_count() // 2))
plain = [*range(33, 127), *range(161, 173), *range(174, 256)]
table = {chr(b): b for b in plain}
table.update({chr(256 + i): b for i, b in enumerate(b for b in range(256) if b not in plain)})
barred = [-1]
for word, n in model.hf_tokenizer.get_vocab().items():
    if n < 50257 and all(c in table for c in word):
        raw = bytes(table[c] for c in word)
        if any(0xE4 <= b <= 0xEF for b in raw) or re.search(rb"[A-Za-z0-9]", raw):
            barred.append(n)
with open("build/readings.txt", "a" if sys.argv[1:] else "w", encoding="utf8") as log:
    for x in LINES:
        if sys.argv[1:] and x["key"] not in sys.argv[1:]:
            continue
        parts, _ = model.transcribe(
            str(source(spoken(x))), language="ja", beam_size=5, suppress_tokens=barred, without_timestamps=True,
            condition_on_previous_text=False, initial_prompt="これは、ひらがなだけで かいた ぶんしょうです。",
        )
        log.write(f"{x['key']}\n  {spoken(x)}\n  {''.join(p.text for p in parts)}\n")
        log.flush()

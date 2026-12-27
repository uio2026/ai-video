"""Optional check: a speech recogniser writes down what the voices say, beside the script."""

import difflib
import os
import re
import sys
import unicodedata
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from faster_whisper import WhisperModel

from script import LINES
from voice import source

model = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=10)
plain = lambda s: re.findall(r"\w+", unicodedata.normalize("NFC", s.lower().replace("’", "'")))
for x in LINES:
    if len(sys.argv) > 1 and x["key"] not in sys.argv[1:]:
        continue
    lang = {"de": "de", "it": "it", "es": "es"}.get(x["voice"], "fr")
    heard = " ".join(s.text.strip() for s in model.transcribe(str(source(x)), language=lang, beam_size=1)[0])
    want = " ".join(x["fr"])
    a, b = plain(want), plain(heard)
    odd = [(" ".join(a[i:j]), " ".join(b[k:l])) for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b).get_opcodes() if tag != "equal"]
    if odd:
        print(x["key"], odd, flush=True)
print("done")

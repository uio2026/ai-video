"""Optional check: a speech recogniser writes down what the voice says, beside what it should say.
Needs faster-whisper, which is not among the requirements."""

import os
import re
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from faster_whisper import WhisperModel

from script import LINES
from voice import source, spoken

model = WhisperModel("small.en", device="cpu", compute_type="int8")
bare = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
for x in LINES:
    heard = " ".join(s.text for s in model.transcribe(str(source(spoken(x))), language="en", beam_size=5)[0])
    want = bare(x["en"].replace("|", " "))
    odd = [w for w in bare(heard) if w not in want], [w for w in want if w not in bare(heard)]
    if any(odd):
        print(x["key"], "heard", odd[0], "for", odd[1], flush=True)

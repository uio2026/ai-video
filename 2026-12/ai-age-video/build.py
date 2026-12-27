"""Build the film: python build.py [step ...]. Steps: assets voice sound picture covers export verify.

Downloads, speech and the drawn picture are kept in build/ and reused; run clean.py to redraw.
"""

import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/the-age-of-ai"
STEPS = {
    "assets": [["assets.py"]],
    "voice": [["voice.py"], ["timeline.py"]],
    "sound": [["score.py"]],
    "picture": [["film.py"]],
    "covers": [["film.py", "covers"]],
    "export": [],
    "verify": [["verify.py"]],
}


def export():
    meta = ["-metadata", "title=The Age of AI · 智能时代", "-metadata", "artist=Uio and Claude Code", "-metadata:s:a:0", "language=eng"]
    for tag, video in (("", ["-c:v", "copy"]), ("-compact", ["-c:v", "libx264", "-preset", "slow", "-crf", "26", "-pix_fmt", "yuv420p"])):
        sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/mix.wav", *video, "-c:a", "aac", "-b:a", "256k",
                *meta, "-movflags", "+faststart", "-shortest", f"{NAME}{tag}.mp4"], check=True)


for step in sys.argv[1:] or STEPS:
    if step not in STEPS:
        raise SystemExit(f"unknown step {step}; steps are {' '.join(STEPS)}")
    print("==", step, flush=True)
    for script in STEPS[step]:
        sp.run([sys.executable, *script], check=True)
    if step == "export":
        export()

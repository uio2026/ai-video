"""Build everything: python build.py [step ...]. Finished downloads and speech are reused."""

import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/Looking-Up"
STEPS = {
    "assets": [["assets.py"], ["credits.py"]],
    "voice": [["voice.py"], ["timeline.py"]],
    "sound": [["score.py"]],
    "picture": [["film.py"]],
    "covers": [["film.py", "covers"]],
    "export": [],
    "verify": [["verify.py"]],
}


def export():
    for tag, video in (("", ["-c:v", "copy"]), ("-compact", ["-c:v", "libx264", "-preset", "slow", "-crf", "22"])):
        sp.run(
            ["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/mix.wav", *video, "-c:a", "aac",
             "-b:a", "256k", "-metadata", "title=Looking Up: An Introduction to Astronomy", "-metadata", "artist=Uio and Claude",
             "-metadata:s:a:0", "language=eng", "-movflags", "+faststart", f"{NAME}{tag}.mp4"],
            check=True,
        )


for step in sys.argv[1:] or STEPS:
    print("==", step, flush=True)
    for script in STEPS[step]:
        sp.run([sys.executable, *script], check=True)
    if step == "export":
        export()

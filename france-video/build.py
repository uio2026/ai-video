"""Build everything: python build.py [step ...]. Finished downloads and speech are reused."""

import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/Twelve-Days-in-France"
STEPS = {
    "assets": [["../euphoria-video/assets.py"], ["assets.py"], ["credits.py"]],
    "prepare": [["voice.py"], ["terrain.py"], ["depth.py"]],
    "sound": [["timeline.py"], ["score.py"]],
    "picture": [["film.py"]],
    "covers": [["film.py", "covers"]],
    "export": [],
    "verify": [["verify.py"]],
}


def export():
    for tag, video in (("", ["-c:v", "copy"]), ("-compact", ["-c:v", "libx264", "-preset", "slow", "-crf", "23"])):
        sp.run(
            ["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/waltz_mix.wav", *video,
             "-c:a", "aac", "-b:a", "256k", "-metadata", "title=Twelve Days in France",
             "-metadata", "artist=Uio and Claude", "-movflags", "+faststart", f"{NAME}{tag}.mp4"],
            check=True,
        )


wanted = sys.argv[1:] or list(STEPS)
for step in wanted:
    print("==", step, flush=True)
    for script in STEPS[step]:
        sp.run([sys.executable, *script], check=True)
    if step == "export":
        export()

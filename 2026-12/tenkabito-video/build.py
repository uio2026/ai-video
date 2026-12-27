"""Build everything: python build.py [step ...]. Finished downloads and speech are reused."""

import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/Tenkabito"
STEPS = {
    "assets": [["assets.py"], ["terrain.py"], ["credits.py"]],
    "prepare": [["voice.py"], ["depth.py"], ["translation.py"]],
    "sound": [["timeline.py"], ["score.py"]],
    "picture": [["film.py"]],
    "covers": [["film.py", "covers"]],
    "export": [],
    "verify": [["verify.py"]],
}


def export():
    for tag, video in (("", ["-c:v", "copy"]), ("-compact", ["-c:v", "libx264", "-preset", "slow", "-crf", "24"])):
        sp.run(
            ["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/mix.wav", *video, "-c:a", "aac",
             "-b:a", "256k", "-metadata", "title=鳴かぬなら 信長・秀吉・家康", "-metadata", "artist=Uio and Claude",
             "-metadata:s:a:0", "language=jpn", "-movflags", "+faststart", f"{NAME}{tag}.mp4"],
            check=True,
        )


for step in sys.argv[1:] or STEPS:
    print("==", step, flush=True)
    for script in STEPS[step]:
        sp.run([sys.executable, *script], check=True)
    if step == "export":
        export()

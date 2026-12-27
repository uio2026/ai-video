"""Build everything: python build.py [step ...]. Finished downloads and speech are reused."""

import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/How-the-World-Works"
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
    """The master keeps the rendered picture as it is; the compressed copy is encoded from the master."""
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "320k", "-metadata", "title=How the World Works: An Introduction to Physics", "-metadata", "artist=Uio and Claude",
            "-metadata:s:a:0", "language=eng", "-movflags", "+faststart", f"{NAME}.mp4"], check=True)
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", f"{NAME}.mp4", "-map", "0:v", "-map", "0:a", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
            "-tune", "film", "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-x264-params", "keyint=300", "-c:a", "copy", "-movflags", "+faststart", f"{NAME}_compressed.mp4"], check=True)


for step in sys.argv[1:] or STEPS:
    print("==", step, flush=True)
    for script in STEPS[step]:
        sp.run([sys.executable, *script], check=True)
    if step == "export":
        export()

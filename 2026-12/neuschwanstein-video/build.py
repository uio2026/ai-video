import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def run(*args):
    sp.run(args, check=True)


if "finish" not in sys.argv:
    for script in ("../euphoria-video/assets.py", "voice.py", "assets.py", "film.py"):
        run(sys.executable, script)
run(sys.executable, "sound.py")
for compact in (False, True):
    name = "Neuschwanstein" + ("-compact" if compact else "")
    opts = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22"] if compact else ["-c:v", "copy"]
    run(
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        "build/film.mp4",
        "-i",
        "out/Ridge.wav",
        *opts,
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-metadata",
        "title=Building Neuschwanstein",
        "-metadata",
        "artist=Uio and Codex",
        "-movflags",
        "+faststart",
        "out/" + name + ".mp4",
    )
run(sys.executable, "verify.py")

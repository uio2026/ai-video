import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)


def run(*args):
    sp.run(args, check=True)


def python(*args):
    run(sys.executable, *args)


if __name__ == "__main__":
    if "finish" not in sys.argv:
        python("../euphoria-video/assets.py")
        python("music.py")
        run(
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            "out/Glasswing.wav",
            "-b:a",
            "320k",
            "out/Glasswing.mp3",
        )
        python("record.py", "covers")
        python("record.py")
    run(
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-i",
        "out/Glasswing.mp4",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "23",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        "out/Glasswing-compact.mp4",
    )
    python("verify.py")

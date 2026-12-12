"""Encode both local viewing copies from the rendered picture and WAV."""

import os
import subprocess
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
extended = "extended" in sys.argv
base = "Lightspan-Extended" if extended else "Lightspan"
for small in (False, True):
    name = base + "-compact" if small else base
    video = ["-c:v", "libx264", "-preset", "medium", "-crf", "22"] if small else ["-c:v", "copy"]
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            "build/extended.mp4" if extended else "build/picture.mp4",
            "-i",
            "out/Two Shores - Extended.wav" if extended else "out/Two Shores.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            *video,
            "-c:a",
            "aac",
            "-b:a",
            "192k" if small else "320k",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Lightspan (Extended Cut)" if extended else "title=Lightspan",
            "-metadata",
            "artist=Uio and Codex",
            f"out/{name}.mp4",
        ],
        check=True,
    )

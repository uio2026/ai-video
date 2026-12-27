"""Make the smaller viewing copy with the original AAC track."""

import subprocess
import sys

subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        "out/The-Day-We-Leave.mp4",
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-crf",
        "23",
        "-preset",
        "medium",
        "-movflags",
        "+faststart",
        "out/The-Day-We-Leave-compact.mp4",
    ],
    check=True,
)
subprocess.run([sys.executable, "verify.py", "--compact"], check=True)

"""Build everything: python build.py [step ...]. Finished downloads and speech are reused."""

import os
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/Tomorrow-Imagined"
PIANO = Path("../euphoria-video/assets/piano")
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
            "-c:a", "aac", "-b:a", "320k", "-metadata", "title=Tomorrow, Imagined: A History of Science Fiction", "-metadata", "artist=Uio and Claude",
            "-metadata:s:a:0", "language=eng", "-movflags", "+faststart", f"{NAME}.mp4"], check=True)
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", f"{NAME}.mp4", "-map", "0:v", "-map", "0:a", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
            "-tune", "film", "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            # keep the faint, slow motion of stars and dark seas: no fast skipping of still-looking blocks, more bits for dark areas
            "-x264-params", "keyint=300:no-fast-pskip=1:aq-mode=3", "-c:a", "copy", "-movflags", "+faststart", f"{NAME}_compressed.mp4"], check=True)


for step in sys.argv[1:] or STEPS:
    print("==", step, flush=True)
    if step == "sound" and not any(PIANO.glob("*.wav")):  # the piano samples are shared with Euphoria
        sp.run([sys.executable, "../euphoria-video/assets.py"], check=True)
    for script in STEPS[step]:
        sp.run([sys.executable, *script], check=True)
    if step == "export":
        export()

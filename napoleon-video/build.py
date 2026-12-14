"""Build everything: python build.py [step ...]. Finished downloads, speech and frames are reused."""

import os
import shutil
import subprocess as sp
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
os.environ["PYTHONUTF8"] = "1"
NAME = "out/Le-Nom-efface"
SCENES = ("austerlitz", "italie", "empire", "russie", "retour", "waterloo", "trois_mille")
STEPS = {
    "assets": [["assets.py"], ["credits.py"]],
    "prepare": [["depth.py"], ["voice.py"], ["timeline.py"], ["translation.py"]],
    "table": [["table/ground.py"]],
    "sound": [["score.py"]],
    "picture": [["film.py"]],
    "covers": [["cover.py"]],
    "export": [],
    "verify": [["verify.py"]],
}


def blender():
    found = os.environ.get("BLENDER") or shutil.which("blender")
    if not found:
        raise SystemExit("Blender 5 is needed: put it on PATH or set BLENDER to its program file")
    return found


def table():
    """Model the figures, then film each scene on the table. Frames already on disk are kept."""
    if not Path("build/table/figures.blend").exists():
        sp.run([blender(), "-b", "--factory-startup", "--python", "table/figures.py"], check=True)
    for scene in SCENES:
        if not Path(f"build/table/{scene}.json").exists():
            shutil.copy("build/times.json", f"build/table/{scene}_times.json")
            sp.run([blender(), "-b", "--factory-startup", "--python", "table/play.py", "--", scene], check=True)


def export():
    for tag, video in (("", ["-c:v", "copy"]), ("-compact", ["-c:v", "libx264", "-preset", "slow", "-crf", "24"])):
        sp.run(
            ["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-i", "out/mix.wav", *video, "-c:a", "aac",
             "-b:a", "256k", "-metadata", "title=Le Nom effacé. Napoléon, une vie et ses traces", "-metadata", "artist=Uio and Claude",
             "-metadata:s:a:0", "language=fra", "-movflags", "+faststart", f"{NAME}{tag}.mp4"],
            check=True,
        )


if __name__ == "__main__":
    for step in sys.argv[1:] or STEPS:
        print("==", step, flush=True)
        for script in STEPS[step]:
            sp.run([sys.executable, *script], check=True)
        if step in ("table", "export"):
            globals()[step]()

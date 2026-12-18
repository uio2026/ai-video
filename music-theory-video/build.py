"""Build Music Theory, Heard from nothing but this folder and an internet connection.

  python build.py            every step in order
  python build.py STEP ...   only the named steps: assets voice sound picture covers export verify
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
STEPS = ["assets", "voice", "sound", "picture", "covers", "export", "verify"]


def run(*args):
    print("$", " ".join(args), flush=True)
    subprocess.run(list(args), cwd=HERE, check=True)


def step(name):
    t0 = time.time()
    print(f"== {name}", flush=True)
    if name == "assets":
        run(PY, "assets.py")
    elif name == "voice":
        run(PY, "voice.py")
        run(PY, "timeline.py")
    elif name == "sound":
        run(PY, "sound.py")
    elif name == "picture":
        run(PY, "film.py", "framing")
        run(PY, "film.py")
    elif name == "covers":
        run(PY, "film.py", "covers")
    elif name == "export":
        out = os.path.join("out", "music-theory-heard.mp4")
        run("ffmpeg", "-v", "error", "-y", "-i", os.path.join("build", "picture.mp4"), "-i", os.path.join("out", "mix.wav"),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
            "-movflags", "+faststart", "-metadata", "title=Music Theory, Heard · 听见乐理", out)
    elif name == "verify":
        run(PY, "verify.py")
    else:
        raise SystemExit(f"unknown step {name}; steps are: {' '.join(STEPS)}")
    print(f"   {name} took {time.time() - t0:.0f} s", flush=True)


def main():
    for name in sys.argv[1:] or STEPS:
        step(name)


if __name__ == "__main__":
    main()

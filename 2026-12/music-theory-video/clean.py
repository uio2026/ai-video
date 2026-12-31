"""Remove what a build produces, keeping the downloads and the narration so a rebuild needs no network.

  python clean.py         remove the film, the mix, the covers, the drawn picture, the music renders and the checks
  python clean.py --all   also remove build/ entirely (fonts, piano samples, the speech)

Only generated files are removed. The scripts, README, credits and the caption files in out/subtitles/ (which are kept
in Git) are never touched.
"""
import glob
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")


def rm(path):
    p = os.path.join(HERE, path)
    if os.path.isdir(p):
        shutil.rmtree(p)
        print("removed", path + "/")
    elif os.path.exists(p):
        os.remove(p)
        print("removed", path)


def main():
    for f in glob.glob(os.path.join(HERE, "out", "*")):
        if os.path.basename(f) != "subtitles":
            rm(os.path.relpath(f, HERE))
    rm("out/cover.jpg")
    rm("out/cover-vertical.jpg")
    if "--all" in sys.argv:
        rm("build")
        return
    for p in ("picture.mp4", "segments", "examples", "check", "timeline.json", "notes.json", "film.log",
              "verify.log", "verify_run.log", "export.log"):
        rm(os.path.join("build", p))
    rm("__pycache__")


if __name__ == "__main__":
    main()

"""Remove what the build renders: python clean.py [--dry-run]

Removes out/, the rendered shots and picture in build/, Manim's media/ and the
covers. Keeps build/assets (archive pictures), build/voice (speech) and
build/fonts, which are slow or rate-limited downloads, and build/durations.json
and build/asr.json, which are measured from the speech. Touches nothing
outside this folder.
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEEP = {"assets", "voice", "fonts", "durations.json", "asr.json"}
DRY = "--dry-run" in sys.argv or "-n" in sys.argv


def doomed():
    out = [HERE / "out", HERE / "media", HERE / "cover.jpg", HERE / "cover-vertical.jpg"]
    build = HERE / "build"
    if build.is_dir():
        out += [p for p in sorted(build.iterdir()) if p.name not in KEEP]
    return [p for p in out if p.exists() or p.is_symlink()]


def remove(p):
    p = Path(p)
    if HERE not in p.resolve().parents and not p.is_symlink():  # never outside the film folder
        raise RuntimeError(f"refusing to remove {p}")
    if p.is_symlink() or p.is_file():
        p.unlink()
    else:
        shutil.rmtree(p)


def main():
    for p in doomed():
        print("would remove" if DRY else "remove", p.relative_to(HERE).as_posix())
        if not DRY:
            remove(p)
    print("kept:", ", ".join(f"build/{k}" for k in sorted(KEEP) if (HERE / "build" / k).exists()))


if __name__ == "__main__":
    main()

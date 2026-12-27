#!/usr/bin/env sh
# Builds "Why Is the Sky Blue?" from source (Git Bash on Windows, macOS or Linux).
#   ./build.sh            narration, film and covers -> out/why-the-sky-is-blue.mp4
#   ./build.sh tts        one step only (tts, render, covers)
# render.py uses Segoe UI, Segoe UI Semibold, Microsoft YaHei Bold and Constantia. Outside Windows,
# set FONT_DIR to a folder holding segoeui.ttf, seguisb.ttf, msyhbd.ttc and constan.ttf.
set -e
cd "$(dirname "$0")"
# Use the first Python that really runs: macOS and Linux have python3, Windows has python
# (where python3 may be only the Microsoft Store placeholder).
PY=""
for c in python3 python; do "$c" -c "import sys" >/dev/null 2>&1 && { PY="$c"; break; }; done
[ -n "$PY" ] || { echo "python3 is not on the PATH (see README.md)"; exit 1; }
command -v ffmpeg >/dev/null 2>&1 || { echo "ffmpeg is not on the PATH (see README.md)"; exit 1; }

run_step() {
  echo "== $1"
  case "$1" in
    tts)    "$PY" tools/tts.py ;;
    render) "$PY" render.py ;;
    covers) "$PY" render.py covers ;;
    *) echo "unknown step: $1 (use one of: tts render covers)"; exit 1 ;;
  esac
}

if [ -n "$1" ]; then
  run_step "$1"
else
  for s in tts render covers; do run_step "$s"; done
fi
[ -f out/why-the-sky-is-blue.mp4 ] && echo "-> out/why-the-sky-is-blue.mp4"

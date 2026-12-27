#!/usr/bin/env sh
# Builds "The Other Sky" from source (Git Bash on Windows, macOS or Linux).
#   ./build.sh              Full HD edition          -> out/The Other Sky.mp4
#   ./build.sh --uhd        native 3840x2160 edition -> out/The Other Sky - 4K.mp4
#   ./build.sh --mux-only   reuse the rendered picture and effects, only package the film
# The fonts default to C:/Windows/Fonts. Outside Windows, set FONT_DIR to a folder holding
# constan.ttf (Constantia) and segoeuisl.ttf (Segoe UI Semilight).
set -e
cd "$(dirname "$0")"
PY=""
for c in python3 python; do "$c" -c "import sys" >/dev/null 2>&1 && { PY="$c"; break; }; done
[ -n "$PY" ] || { echo "python3 is not on the PATH (see README.md)"; exit 1; }
command -v ffmpeg >/dev/null 2>&1 || { echo "ffmpeg is not on the PATH (see README.md)"; exit 1; }
"$PY" make.py "$@"

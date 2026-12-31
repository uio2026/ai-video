#!/usr/bin/env sh
# Removes cached speech, intermediate files, the export and the covers, like clean.ps1.
# The script, the code and the committed subtitles in out/subtitles/ are kept.
set -e
cd "$(dirname "$0")"
for p in build out/why-the-sky-is-blue.mp4 out/cover.jpg out/cover-vertical.jpg; do
  if [ -L "$p" ]; then echo "unexpected link at $p"; exit 1; fi
  if [ -e "$p" ]; then rm -rf "$p" && echo "removed $p"; fi
done
echo "clean."

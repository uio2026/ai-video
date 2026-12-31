#!/usr/bin/env sh
# Removes what the build produced: build/, both editions of the film and the two covers.
# Only these named files are touched; anything else in out/ is left alone.
set -e
cd "$(dirname "$0")"
for p in build "out/The Other Sky.mp4" "out/The Other Sky - 4K.mp4" out/cover.jpg out/cover-vertical.jpg; do
  if [ -L "$p" ]; then echo "unexpected link at $p"; exit 1; fi
  if [ -e "$p" ]; then rm -rf "$p" && echo "removed $p"; fi
done
echo "clean."

#!/bin/sh
set -eu
cd "$(dirname "$0")"
for step in fetch.py plates.py maps.py voice.py timeline.py sound.py render.py cover.py script_md.py verify.py
do
    echo "== $step"
    python3 "$step"
done

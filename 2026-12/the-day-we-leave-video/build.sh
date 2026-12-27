#!/bin/sh
set -eu
cd "$(dirname "$0")"
for step in voice.py sound.py render.py verify.py compact.py
do
    python3 "$step"
done

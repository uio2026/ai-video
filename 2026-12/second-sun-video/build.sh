#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 sound.py
python3 render.py
python3 finish.py

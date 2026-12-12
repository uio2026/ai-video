#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 score.py
python3 record.py covers
python3 record.py
python3 publish.py
python3 verify.py

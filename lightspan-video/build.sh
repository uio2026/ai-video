#!/bin/sh
set -eu
cd "$(dirname "$0")"
edition=${1:-extended}
case "$edition" in original|extended) ;; *) exit 2 ;; esac
python3 score.py "$edition"
python3 record.py covers "$edition"
python3 record.py "$edition"
python3 publish.py "$edition"
python3 verify.py "$edition"

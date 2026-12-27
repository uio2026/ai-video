#!/bin/sh
set -eu
cd "$(dirname "$0")"
edition=${1:-extended}
case "$edition" in original|extended) ;; *) exit 2 ;; esac
python3 clean.py "$edition"

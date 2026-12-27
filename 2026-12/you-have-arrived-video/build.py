"""Builds the film, or one step of it: python build.py [assets voice sound picture export covers verify]"""
import subprocess, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; PY = sys.executable
STEPS = dict(assets=[['assets.py']], voice=[['voice.py', 'all']], sound=[['score.py']], picture=[['film.py', 'render']], export=[['film.py', 'join']], covers=[['covers.py']], verify=[['verify.py']])
for s in sys.argv[1:] or STEPS:
    for c in STEPS[s]: print('==', s, flush=True); subprocess.run([PY, *c], cwd=HERE, check=True)

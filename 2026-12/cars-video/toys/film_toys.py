"""Render all toy scenes: python toys/film_toys.py [workers] [first chapter ...]. Frames that exist are kept, so it can be stopped and started again.

A few Blender processes share the work, six scenes to a process, in the order of the film. Progress goes to build/toys.log.
"""
import json, math, os, subprocess as sp, sys, threading, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; os.chdir(ROOT); BL = os.environ.get('BLENDER', 'blender')
J = json.loads(Path('build/jobs.json').read_text('utf8')); n = int(sys.argv[1]) if sys.argv[1:] else 3; only = sys.argv[2:]
def left_of(k):
    """How many of the frames that the film uses are not there. Frames of an older cut do not count."""
    d = Path('build/toys', k); have = {int(p.stem) for p in d.glob('*.jpg')} if d.is_dir() else set(); return sum(f not in have and any(a <= f / 30 <= b + .04 for a, b in J[k]['use']) for f in range(math.ceil(J[k]['dur'] * 30) + 1))
todo = [k for k in J if left_of(k) and (not only or k[:2] in only)]; batches = [todo[i:i + 6] for i in range(0, len(todo), 6)]; lock = threading.Lock(); log = open('build/toys.log', 'a', encoding='utf8'); t0 = time.time()
def work():
    while True:
        with lock:
            if not batches: return
            b = batches.pop(0)
        r = sp.run([BL, '-b', '--factory-startup', '-P', 'toys/run.py', '--', 'film', *b], capture_output=True, text=True, encoding='utf8', errors='replace', env=dict(os.environ, PART='0/1'))
        with lock: log.write(''.join(l + '\n' for l in r.stdout.splitlines() if l.startswith(('OK', 'BAD', '  File')))); log.write(f'-- {time.time() - t0:.0f} s, {len(batches)} batches left\n'); log.flush()
T = [threading.Thread(target=work) for _ in range(n)]; [t.start() for t in T]; [t.join() for t in T]
left = [k for k in J if left_of(k) and (not only or k[:2] in only)]; print('missing:', left); sys.exit(bool(left))

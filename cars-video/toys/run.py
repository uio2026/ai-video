"""Render toy scenes. blender -b -P toys/run.py -- still|film scene[@seconds,seconds] ...
film: every frame of the scene, with the length and caption times that shots.py wrote to build/jobs.json. PART=i/n renders a share of the frames."""
import json, os, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from scene import *; import scenes_a
SC = dict(scenes_a.SC)
import scenes_b, scenes_c; SC.update(scenes_b.SC); SC.update(scenes_c.SC)
jobs = json.loads((ROOT / 'build/jobs.json').read_text('utf8')) if (ROOT / 'build/jobs.json').exists() else {}
mode, *names = sys.argv[sys.argv.index('--') + 1:]
for n in names:
    n, _, at = n.partition('@'); j = jobs.get(n) or dict(dur=12., cue=[0., 3., 6., 9.]); f = SC[j.get('scene', n)]; t = time.time()
    try:
        if mode == 'still': render(f, n, j['dur'], j['cue'], still=[float(x) for x in at.split(',')] if at else [j['dur'] * .55], scale=50, samples=12)
        else: a, b = map(int, os.environ.get('PART', '0/1').split('/')); render(f, n, j['dur'], j['cue'], use=j.get('use'), part=(a, b))
        print('OK', n, round(time.time() - t, 1), flush=True)
    except Exception: print('BAD', n, traceback.format_exc()[-700:], flush=True)

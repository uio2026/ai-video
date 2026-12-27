import sys, time, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from stage import *; from build_cars import make
clear(); s = settings(int(sys.argv[-1]) if sys.argv[-1].isdigit() else 24)
world(strength=.55, turn=1.2, back='#c9b48a'); area((-3, -7, 6), (0, 0, .5), (5, 3), 420, (1, .93, .82)); area((6, 4, 5), (0, 0, .5), (3, 3), 260, (.8, .9, 1))
box('line', (40, 3.2, .3), (0, 0, -.15), paint('line', '#b23a2a', worn=.6), r=.03); box('wall', (40, .1, 9), (0, 5, 4), paint('wall', '#d8c79d', metal=.1, worn=.3), r=0); box('floor', (40, 20, .1), (0, 0, -.6), paint('floor', '#5b6b63', metal=.1), r=0)
for i, n in enumerate(('electric', 'beetle', 'fin59')):
    c = make(n); c['root'].location = ((-4.2, -.6, 0), (-.4, 0, 0), (4.8, -.2, 0))[i]; c['root'].rotation_euler = (0, 0, (-.25, -.35, -.5)[i])
camera((.6, -12.5, 3.6), (.4, 0, .85), 50, stop=5.6)
s.render.filepath = str(ROOT / 'build/look/look1.jpg'); t = time.time(); bpy.ops.render.render(write_still=True); a = time.time() - t
for i in (2, 3, 4): s.frame_set(i); t = time.time(); bpy.ops.render.render(); print('FRAME', round(time.time() - t, 2), flush=True)
print('FIRST', round(a, 2))

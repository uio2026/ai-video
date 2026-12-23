"""python toys/lineup.py: cars [i, j) side by side, to check them. blender -b -P toys/lineup.py -- 0 15"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from stage import *; from build_cars import make; from cars import CARS
a, b = map(int, sys.argv[-2:]); clear(); s = settings(16); world(strength=.6, turn=1.2, back='#c9b48a'); area((-6, -14, 12), (0, 0, .5), (9, 5), 2600, (1, .93, .82)); area((12, 6, 9), (0, 0, .5), (6, 6), 900, (.8, .9, 1))
box('floor', (60, 60, .1), (0, 0, -.05), paint('floor', '#b9a47e', metal=.1), r=0); names = list(CARS)[a:b]
for i, n in enumerate(names): c = make(n); c['root'].location = (-9.6 + (i % 4) * 6.4, 8.4 - (i // 4) * 5.6, 0); c['root'].rotation_euler = (0, 0, -.55)
camera((0, -26, 17), (0, .4, .4), 50, stop=0); s.render.filepath = str(ROOT / f'build/look/lineup_{a}.jpg'); bpy.ops.render.render(write_still=True); print('DONE', names)

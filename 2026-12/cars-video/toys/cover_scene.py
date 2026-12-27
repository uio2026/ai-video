"""The picture for the covers: blender -b -P toys/cover_scene.py -- wide|tall"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from scene import *
tall = sys.argv[-1] == 'tall'; clear(); st = settings(64); st.eevee.use_fast_gi = True; S = Scene('cover', 5., [0.]); S.set('crystal', 0, light=1.05)
x = 9.2 if tall else 10.4
for i, n in enumerate(('model_t', 'sedan20', 'beetle', 'fin59', 'civic', 'suv', 'robotaxi')): S.car(n, (-2.9 if tall else -3.3) + i * 4.6 + .35 * (i > 2), .05)
S.electric(*((-1.75, -2.55, -.62) if tall else (-4.75, -2.95, -.52)), on=lambda t: 1.); r = rope((.35, -1.15, 6.6) if tall else (-2.35, -1.3, 7.2), 4.25 if tall else 4.55); box('upper wall', (96, .1, 8), (0, 5.42, 11.2), paint('upper wall', '#dcd2b4', metal=.05), r=0); r.rotation_euler[2] = .3; [S.worker(q, 2.0, i=i, act='turn') for i, q in enumerate((-.7, 4.0, 8.6))]
L = bpy.data.lights.new('rope light', 'SPOT'); L.energy = 520; L.spot_size = .5; o = bpy.data.objects.new('rope light', L); bpy.context.collection.objects.link(o); o.location = (-1.5, -5.5, 4.6); o.rotation_euler = (Vector((.4, -1., 2.)) - o.location).to_track_quat('-Z', 'Y').to_euler()
if tall: st.render.resolution_x, st.render.resolution_y = 1080, 1920; S.cam((-4.9, -9.6, 1.9), look=(.55, .2, 1.95), lens=52, stop=6)
else: S.cam((-7.6, -10.6, 2.35), look=(.15, .2, 2.15), lens=51, stop=9)
[f(1.) for f in S.fns]; bpy.context.view_layer.update(); st.render.image_settings.file_format = 'PNG'; st.render.filepath = str(ROOT / f'build/cover_{"tall" if tall else "wide"}.png'); bpy.ops.render.render(write_still=True)

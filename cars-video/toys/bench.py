import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from scene import *; import scenes_a, scenes_b
J = json.loads((ROOT / 'build/jobs.json').read_text('utf8')); clear(); st = settings(20); j = J['11.habit.andon']; S = Scene('b', j['dur'], j['cue']); scenes_b.SC['andon'](S); e = st.eevee; N = [0]
def go(tag, n=4):
    ts = []
    for i in range(n):
        N[0] += 1; t = time.time(); [f(6 + N[0] / 30) for f in S.fns]; bpy.context.view_layer.update(); a = time.time(); st.render.filepath = str(ROOT / f'build/look/bench_{tag}.jpg'); bpy.ops.render.render(write_still=True); ts.append((a - t, time.time() - a))
    print('B', tag, round(sum(x for x, _ in ts[1:]) / (n - 1), 3), round(sum(y for _, y in ts[1:]) / (n - 1), 3), flush=True)
go('warm', 2); go('s20'); e.use_fast_gi = False; go('nogi'); e.taa_render_samples = 12; go('s12'); e.ray_tracing_options.resolution_scale = '4'; go('s12_rt4'); e.use_raytracing = False; go('s12_nort'); e.use_raytracing = True; e.taa_render_samples = 8; go('s8_rt4'); st.camera.data.dof.use_dof = False; go('s8_nodof')

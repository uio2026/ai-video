"""Runs inside Blender: writes the head and the hand of the Human Base Meshes into build/raw.npz."""
import bpy,sys,glob,numpy as np
f=glob.glob('build/models/human/**/*.blend',recursive=True)[0]; bpy.ops.wm.open_mainfile(filepath=f,use_scripts=False)
D=bpy.data
def get(n,lv=1):
    o=D.objects[n]
    for m in o.modifiers:
        if m.type=='MULTIRES': m.levels=lv; m.render_levels=lv
        if m.type=='SUBSURF': m.levels=lv
    sc=bpy.context.scene
    if o.name not in bpy.context.view_layer.objects:
        sc.collection.objects.link(o)
    o.hide_viewport=False; o.hide_set(False); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]; print('GOT',n,v.shape,v.min(0),v.max(0)); return v,t.reshape(-1,3)
h=get('GEO-head_sculpting_realistic'); e1=get('GEO-head_sculpting_realistic.sclera.L'); e2=get('GEO-head_sculpting_realistic.sclera.R'); a=get('Hand  - Realistic')
np.savez('build/raw.npz',head=h[0],headt=h[1],el=e1[0],elt=e1[1],er=e2[0],ert=e2[1],hand=a[0],handt=a[1])

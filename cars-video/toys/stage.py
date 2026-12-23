"""Light, camera and render settings shared by every toy scene."""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).parent))
from tin import *
ROOT = Path(__file__).resolve().parents[1]


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def world(hdr='studio_small_09', strength=.8, turn=0., back='#1c2024'):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
    e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(str(ROOT / f'build/light/{hdr}.hdr'), check_existing=True); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = turn; c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Generated'], m.inputs[0]); l.new(m.outputs[0], e.inputs[0])
    b = n['Background']; l.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength
    p = n.new('ShaderNodeLightPath'); d = n.new('ShaderNodeBackground'); d.inputs[0].default_value = (*lin(back), 1); x = n.new('ShaderNodeMixShader'); l.new(p.outputs['Is Camera Ray'], x.inputs[0]); l.new(b.outputs[0], x.inputs[1]); l.new(d.outputs[0], x.inputs[2]); l.new(x.outputs[0], n['World Output'].inputs[0])
    return b


def area(at, to, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new('area', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size if isinstance(size, tuple) else (size, size); d.energy = power; d.color = color
    o = bpy.data.objects.new('area', d); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o


def camera(at, to, lens=60, focus=None, stop=4.0):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = 36; o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    o.location = at; t = bpy.data.objects.new('look', None); bpy.context.collection.objects.link(t); t.location = to; k = o.constraints.new('TRACK_TO'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    if stop: c.dof.use_dof = True; c.dof.aperture_fstop = stop / 10; c.dof.focus_object = focus or t      # toy scale: a small lens close to small things
    return o, t


def settings(samples=24, scale=100, fps=30):
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in s.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.render.fps = 1920, 1080, scale, fps
    e = s.eevee; e.taa_render_samples = samples; e.use_raytracing = True; e.ray_tracing_options.resolution_scale = '2'; e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 4; e.use_fast_gi = False
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 95; s.render.use_persistent_data = True
    return s

"""Blender helpers"""
import bpy, math, numpy as np, time, os
from mathutils import Vector, Matrix
def reset(w=960, h=540, spp=16, engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='cycles')
    sc = bpy.context.scene; sc.render.engine = engine; c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = False
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = True; sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
    return sc
def mesh(name, v, F, mat=None, smooth=True, sub=0, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in np.asarray(v, float)], [], [tuple(int(i) for i in f) for f in F]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat is not None:
        for m in (mat if isinstance(mat, (list, tuple)) else [mat]): me.materials.append(m)
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); li = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', li); l.data.foreach_set('uv', np.asarray(uv, 'f')[li].ravel())
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = 0; m.render_levels = sub; m.boundary_smooth = 'PRESERVE_CORNERS'
    return o
def setv(o, v): o.data.vertices.foreach_set('co', np.asarray(v, 'f').ravel()); o.data.update()
def mat(name, col=(.8, .8, .8), rough=.6, metal=0., emit=None, es=1., coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit is not None: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    if coat: b.inputs['Coat Weight'].default_value = coat
    return m
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def camera(loc, tgt, lens=50, roll=0):
    sc = bpy.context.scene; c = sc.camera
    if c is None: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 5000; c.data.clip_start = .01
    c.location = loc; c.rotation_euler = ((Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y') @ __import__('mathutils').Quaternion((0, 0, 1), math.radians(roll))).to_euler(); c.data.lens = lens; return c
def sun(rot, e=3, col=(1, 1, 1), ang=.05, name='sun'):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN')); l.data.energy = e; l.data.color = col; l.data.angle = ang; l.rotation_euler = rot; bpy.context.scene.collection.objects.link(l); return l
def sundir(d, **k):
    """light travelling along d"""
    l = sun((0, 0, 0), **k); l.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); return l
def render(path): t = time.time(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); return time.time() - t

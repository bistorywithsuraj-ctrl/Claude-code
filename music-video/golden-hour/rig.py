"""Base mesh -> youthful proportions -> skeleton + heat weights -> hero_base.npz"""
import bpy, numpy as np, collections
from mathutils import Vector
import os; SRC = os.environ.get('BASE_MESH', 'human_base_meshes_bundle.blend')   # Blender 'Human Base Meshes' bundle (CC0)
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(SRC) as (a, b): b.objects = [n for n in a.objects if n.startswith('GEO-body_male_stylized')]
sc = bpy.context.scene
ob = bpy.data.objects['GEO-body_male_stylized']; sc.collection.objects.link(ob); ob.location = (0, 0, 0); me = ob.data
def cos(m):
    c = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', c); return c.reshape(-1, 3).astype('f8')
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def warp(p):
    p = p.copy(); x, y, z = p.T
    head = ss(z, 1.43, 1.53) * (np.abs(x) < .16)
    lx = 1 - .01 * (1 - head)                                   # slimmer frame, head untouched
    x = x * lx
    leg = np.minimum(z, .82) * .075; z = z + leg                 # longer legs
    c = np.array([0, -.01, 1.50 + .0615])                        # bigger head
    s = 1 + .025 * head
    x = c[0] + (x - c[0]) * s; y = c[1] + (y - c[1]) * s; z = c[2] + (z - c[2]) * s
    return np.stack([x, y, z], 1)
co0 = cos(me); co = warp(co0); me.vertices.foreach_set('co', co.astype('f').ravel()); me.update()
fs = np.empty(len(me.polygons), 'i'); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs)
F = [tuple(p.vertices) for p in me.polygons]
eyes = {}
for s in 'LR':
    e = bpy.data.objects[f'GEO-body_male_stylized.eye.{s}']; mw = 0
    M = np.eye(4); M[:3, 3] = (.0410 * (1 if s == 'L' else -1), -.084, 1.630)
    v = cos(e.data) @ M[:3, :3].T + M[:3, 3]; eyes[s] = (warp(v), [tuple(p.vertices) for p in e.data.polygons]); print('eye', s, eyes[s][0].mean(0))
vs = collections.defaultdict(set)
for f, p in zip(fs, F):
    for v in p: vs[v].add(int(f))
def bnd(a, b, side=0):
    k = [v for v, s in vs.items() if a in s and b in s and (side == 0 or co[v, 0] * side > 0)]; return co[k].mean(0)
def tip(a, side):
    k = sorted({v for f, p in zip(fs, F) if f == a for v in p if co[v, 0] * side > 0}); c = co[k]; return c
J = {}                                                            # bone: (head, tail, parent)
z = lambda v: np.array(v, float)
pel = bnd(258, 259); neck0 = bnd(6, 259); hd = bnd(6, 44)
hipz = .885
J['hips'] = (z([0, .0, hipz + .02]), z([0, .0, 1.02]), None)
J['spine'] = (z([0, .0, 1.02]), z([0, .005, 1.22]), 'hips')
J['chest'] = (z([0, .005, 1.22]), z([0, .02, neck0[2] - .015]), 'spine')
J['neck'] = (z([0, .02, neck0[2] - .015]), z([0, -.002, 1.565]), 'chest')
J['head'] = (z([0, -.002, 1.565]), z([0, -.002, 1.86]), 'neck')
for s, n in ((1, 'L'), (-1, 'R')):
    sh = bnd(260, 263, s); el = bnd(262, 263, s); wr = bnd(262, 273, s)
    a = sh + np.array([-.035 * s, .0, .018])
    J['clav.' + n] = (z([.03 * s, .0, neck0[2] - .03]), a, 'chest')
    J['uparm.' + n] = (a, el, 'clav.' + n); J['forearm.' + n] = (el, wr, 'uparm.' + n)
    knuck = (bnd(273, 277, s) + bnd(273, 280, s)) / 2; J['hand.' + n] = (wr, wr + (knuck - wr) * .92, 'forearm.' + n)
    for nm, seq in dict(index=(273, 278, 283, 282), mid=(273, 277, 279, 272), ring=(273, 280, 274, 275), pinky=(273, 281, 286, 276), thumb=(273, 359, 285, 284)).items():
        p0 = bnd(seq[0], seq[1], s) if nm != 'thumb' else tip(359, s).mean(0) + (tip(359, s).mean(0) - bnd(285, 359, s)) * .75
        p1 = bnd(seq[1], seq[2], s); p2 = bnd(seq[2], seq[3], s); c = tip(seq[3], s); d = p2 - p1; d /= np.linalg.norm(d); p3 = p2 + d * ((c - p2) @ d).max() * .95
        if nm != 'thumb': p0 = p0 + (wr - p0) / np.linalg.norm(wr - p0) * .010                     # knuckle sits inside the palm
        for i, (h, t) in enumerate(((p0, p1), (p1, p2), (p2, p3))): J[f'{nm}{i+1}.{n}'] = (h, t, f'hand.{n}' if i == 0 else f'{nm}{i}.{n}')
    hip = z([.085 * s, .0, hipz]); kn = bnd(256, 257, s); an = bnd(257, 288, s); ball = bnd(316, 317, s); toe = tip(319, s).mean(0)
    J['thigh.' + n] = (hip, kn, 'hips'); J['shin.' + n] = (kn, an, 'thigh.' + n); J['foot.' + n] = (an, ball, 'shin.' + n); J['toe.' + n] = (ball, np.array([toe[0], toe[1] - .02, ball[2]]), 'foot.' + n)
arm = bpy.data.objects.new('arm', bpy.data.armatures.new('arm')); sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for n, (h, t, p) in J.items():
    b = arm.data.edit_bones.new(n); b.head = Vector(h); b.tail = Vector(t)
for n, (h, t, p) in J.items():
    if p: arm.data.edit_bones[n].parent = arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.data.objects: o.select_set(False)
ob.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
names = list(J); idx = {g.index: names.index(g.name) for g in ob.vertex_groups if g.name in names}
W = np.zeros((len(co), len(names)), 'f')
for v in me.vertices:
    for g in v.groups:
        if g.group in idx: W[v.index, idx[g.group]] = g.weight
s = W.sum(1); print('unweighted verts', int((s < 1e-4).sum())); W[s < 1e-4, names.index('head')] = 1; W /= W.sum(1, keepdims=True)
np.savez('hero_base.npz', co=co, F=np.array(F, dtype=object), fs=fs, W=W, names=np.array(names), heads=np.array([J[n][0] for n in names]), tails=np.array([J[n][1] for n in names]), parents=np.array([names.index(J[n][2]) if J[n][2] else -1 for n in names]),
         eyeLv=eyes['L'][0], eyeRv=eyes['R'][0], eyeF=np.array(eyes['L'][1], dtype=object), eyeFR=np.array(eyes['R'][1], dtype=object), allow_pickle=True)
print('height', co[:, 2].max(), 'bones', len(names)); print({n: np.round(J[n][0], 3).tolist() for n in ('hips', 'neck', 'head', 'uparm.L', 'forearm.L', 'hand.L', 'thigh.L', 'shin.L', 'foot.L', 'toe.L')})

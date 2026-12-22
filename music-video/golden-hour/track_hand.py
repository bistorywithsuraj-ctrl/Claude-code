"""screen positions of the finger joints in the hand shot -> hand_track.json (no rendering)"""
import json, sys; from shots import *
from bpy_extras.object_utils import world_to_camera_view
fr = s4b(1280, 720, 1); sc = bpy.context.scene; import gc
S = [o for o in gc.get_objects() if type(o).__name__ == 'Set'][0]; H = S.H; names = [n for n in H.rig.i if n.endswith('.L') and any(k in n.lower() for k in ('thumb', 'index', 'mid', 'ring', 'pinky', 'little', 'hand'))]; print(names)
def px(v): q = world_to_camera_view(sc, sc.camera, Vector([float(x) for x in np.ravel(v)])); return [round(q.x * 1920, 2), round((1 - q.y) * 1080, 2), round(q.z, 4)]
T = {}
for f in (int(q) for q in (sys.argv[1:] or range(120, 144))): fr(f); bpy.context.view_layer.update(); Rc = np.array(sc.camera.matrix_world.to_3x3()); fpx = sc.camera.data.lens / 36 * 1920; T[f] = {n: [px(H.joint(n)), px(H.joint(n, True)), *(lambda v: (round(float(np.hypot(v[0], v[1]) / np.linalg.norm(v)), 3), round(float(v[2] / np.linalg.norm(v)), 3)))(Rc.T @ (np.ravel(H.joint(n, True)) - np.ravel(H.joint(n)))), round(float(fpx), 1)] for n in names}
json.dump(T, open('hand_track.json', 'w')); print(len(T), {k: v for k, v in T[min(T)].items() if 'mid' in k})

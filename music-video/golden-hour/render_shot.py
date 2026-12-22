"""Final render of one shot (resumable): python render_shot.py <shot> [f,f,f | a:b:step]"""
import sys, json, zlib; from shots import *; import passes, OpenEXR
from bpy_extras.object_utils import world_to_camera_view
RW, RH, SPP, DW, DH = *[int(q) for q in os.environ.get('RES', '1440,810,12').split(',')], 2880, 1620
def pack(src, dst):
    ch = {}
    for p in OpenEXR.File(src).parts: ch.update({k.split('ViewLayer.')[-1]: v.pixels for k, v in p.channels.items()})
    z = ch['Depth.Z']; n = np.stack([ch['Normal.' + c] for c in 'XYZ'], -1); i = ch['Object Index.X']; z = np.where(z > 1e6, 1e6, z); iz = (1 / np.maximum(z, 1e-3)).astype('f4'); n8 = np.clip(np.round(n * 127), -127, 127).astype('i1'); i16 = np.round(i).astype('u2')
    with open(dst, 'wb') as f:
        for a in (iz, n8, i16): b = zlib.compress(a.tobytes(), 1); f.write(len(b).to_bytes(8, 'little')); f.write(b)
def main(name, sel=None):
    fn, a, b, st = SHOTS[name]; fs = list(range(a, b, st))
    if sel: fs = list(range(*map(int, sel.split(':')))) if ':' in sel else [int(q) for q in sel.split(',')]
    fr = fn(RW, RH, SPP); d = os.environ.get('OUT', 'out') + f'/{name}'; os.makedirs(d, exist_ok=True); sc = bpy.context.scene
    for f in fs:
        if os.path.exists(f'{d}/{f:04d}.json'): continue
        t = time.time(); META.clear(); fr(f); t1 = time.time(); passes.beauty(f'{d}/{f:04d}_b.exr', RW, RH, SPP); t2 = time.time(); passes.data(f'{d}/tmp_{f:04d}.exr', DW, DH); pack(f'{d}/tmp_{f:04d}.exr', f'{d}/{f:04d}_d.bin'); os.remove(f'{d}/tmp_{f:04d}.exr'); bpy.context.view_layer.update(); m = {}
        for k, v in META.items():
            if len(v) == 3: q = world_to_camera_view(sc, sc.camera, Vector(v)); m[k] = [q.x * 1920, (1 - q.y) * 1080, q.z]
            else: m[k] = list(v)
        if 'sun' in META and 'sunR' in META:
            c = np.array(META['sun']); up = sc.camera.matrix_world.to_3x3() @ Vector((0, 1, 0)); q = world_to_camera_view(sc, sc.camera, Vector(c + np.array(up) * META['sunR'][0])); m['sunRpx'] = float(math.hypot(q.x * 1920 - m['sun'][0], (1 - q.y) * 1080 - m['sun'][1]))
        json.dump(m, open(f'{d}/{f:04d}.json', 'w')); print(name, f, round(time.time() - t, 1), 'pose', round(t1 - t, 1), 'beauty', round(t2 - t1, 1), 'rest', round(time.time() - t2, 1), flush=True)
if __name__ == '__main__': main(*[q for q in sys.argv[1:] if not q.startswith('-')])

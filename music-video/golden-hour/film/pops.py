"""houses (or anything big behind him) that jump away and come back within 2 - 4 pictures: python3 pops.py [shot ...]   (reads plates/, his own outline is left out)
   prints per shot: share of the picture that does it, mean over all steps, worst step, and where"""
import sys, os, glob, json, numpy as np, subprocess as sp
from concurrent.futures import ProcessPoolExecutor
D = os.environ.get('PD', 'plates')
def rd(p, fmt='gray'): r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-vf', f'scale=640:360:flags=area,format={fmt}', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; return np.frombuffer(r, 'u1').reshape(-1, 360, 640)
def one(n):
    x, m, F = [], [], []
    for p in sorted(glob.glob(f'{D}/{n}_[0-9]*.json')): b = p[:-5]; f0 = json.load(open(p))['f0']; a = rd(b + '.mkv'); x.append(a); m.append(rd(b + '_m.mkv')); F += range(f0, f0 + len(a))
    if not x: return n, None
    x = np.concatenate(x)[:, 46:314].astype('i2'); m = np.concatenate(m)[:, 46:314] > 20; F = np.array(F); o = []
    for i in range(len(x) - 4):
        if F[i + 4] - F[i] != 4: continue
        a = x[i]; q = np.zeros(a.shape, 'i2')
        for k in (2, 3, 4): e = np.minimum(abs(x[i + 1] - a), abs(x[i + 1] - x[i + k])) - 2 * abs(x[i + k] - a); q = np.maximum(q, e)
        q[m[i:i + 5].any(0)] = 0; h = q > 18; o.append((F[i], h.mean() * 100, *(np.array(np.unravel_index(np.argmax(h[:252, :].reshape(12, 21, 32, 20).mean((1, 3))), (12, 32)))[::-1] * (60, 63) + (30, 138 + 31))))
    return n, o
if __name__ == '__main__':
    N = sys.argv[1:] or sorted({os.path.basename(p)[:-11] for p in glob.glob(f'{D}/*_[0-9]*.json')})
    with ProcessPoolExecutor(int(os.environ.get('PROCS', 2))) as ex:
        R = [(n, o) for n, o in ex.map(one, N) if o]
    for n, o in sorted(R, key=lambda r: -max(q[1] for q in r[1])):
        a = np.array([q[1] for q in o]); ph = np.array([q[0] % 12 for q in o]); i = int(a.argmax()); print(f'{n:12s} mean {a.mean():5.2f} %  worst {a.max():5.2f} % at frame {o[i][0]}+1 near x {o[i][2]} y {o[i][3]}   on the beat (0-3) {a[(ph < 4) | (ph == 11)].mean():5.2f}  else {a[(ph >= 4) & (ph < 11)].mean():5.2f}')

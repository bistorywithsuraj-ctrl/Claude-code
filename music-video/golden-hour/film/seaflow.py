"""how much the water itself changes from picture to picture, with the movement of the camera taken out: every picture is laid over the next one along the water surface
   LIB=film4 python3 seaflow.py shot:f0:f1 ...  [PD=plates]     prints: raw difference, what is left after the camera is taken out, share of the water that changes by more than 40"""
import sys, os, json, glob, importlib, numpy as np, cv2, subprocess as sp
os.environ.setdefault('THREADS', '1')
def plates(n, a, b, d):
    o = {}
    for p in sorted(glob.glob(f'{d}/{n}_[0-9]*.json')):
        if '.t' in p: continue
        f0, f1 = (lambda j: (j['f0'], j['f1']))(json.load(open(p))); x, y = max(a, f0), min(b, f1)
        if y <= x: continue
        for q, k, pf in ((p[:-5] + '.mkv', 3, 'bgr24'), (p[:-5] + '_m.mkv', 1, 'gray')):
            w, h = map(int, sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', q], stdout=sp.PIPE).stdout.decode().strip().split(','))
            r = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % max(0, (x - f0 - .3) / 24), '-i', q, '-frames:v', str(y - x), '-vf', 'scale=960:540:flags=area', '-f', 'rawvideo', '-pix_fmt', pf, '-'], stdout=sp.PIPE).stdout; z = np.frombuffer(r, 'u1').reshape(-1, 540, 960, k)
            for i in range(len(z)): o.setdefault(x + i, [None, None])[0 if k == 3 else 1] = z[i]
    return o
if __name__ == '__main__':
    import shaders as SH; [setattr(SH, a, getattr(SH, a).replace('@WS@', '1.')) for a in dir(SH) if isinstance(getattr(SH, a), str) and '@WS@' in getattr(SH, a)]
    import scene as G; lib = importlib.import_module(os.environ.get('LIB', 'film4')); E = G.Eng(480, 270); A = G.Audio('aud.npz'); D = os.environ.get('PD', 'plates')
    for s in sys.argv[1:]:
        n, a, b = s.split(':'); a, b = int(a), int(b); X = plates(n, a, b, D); S, fr = lib.SHOTS[n][0](E, A); S.rec = {}; V = {}; W_ = {}
        for f in sorted(X): S.rec = {}; S.frame(fr, float(f), 1, .01, fin='plate'); W_[f] = cv2.resize((np.floor(np.frombuffer(E.g[1].read(), 'f4').reshape(270, 480, 4)[::-1, :, 3] / 1024) == G.MI['sea']).astype('u1'), (960, 540), interpolation=cv2.INTER_NEAREST); fr(float(f)); c = S.cam.setup(960, 540); M = c.VP[[0, 1, 3]][:, [0, 1, 3]]; V[f] = np.array([[480, 0, 480], [0, -270, 270], [0, 0, 1.]]) @ M; hz = c
        R, C, K, Ns = [], [], [], []
        for f in sorted(X):
            if f + 1 not in X: continue
            H = V[f + 1] @ np.linalg.inv(V[f]); q, p = X[f + 1][0].astype('f4'), X[f][0]; w = cv2.warpPerspective(p, H, (960, 540), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0)).astype('f4'); u = cv2.warpPerspective(np.full((540, 960), 255, 'u1'), H, (960, 540)) > 250
            iH = np.linalg.inv(V[f + 1]); yy, xx = np.mgrid[0:540, 0:960] + .5; g = iH @ np.stack([xx.ravel(), yy.ravel(), np.ones(xx.size)]); front = (V[f + 1][2] @ (g / g[2])).reshape(540, 960) * 1. ; P = (g[:2] / g[2]).reshape(2, 540, 960); sea = u & (P[1] < G.coast(P[0]) - 1.) & (P[1] > -600) & (front > 0) & (X[f + 1][1][..., 0] < 20) & (cv2.warpPerspective(X[f][1], H, (960, 540)) < 20) & (yy > 69) & (yy < 471)
            sea &= (W_[f + 1] > 0) & (cv2.warpPerspective(W_[f], H, (960, 540)) > 0)
            sea = cv2.erode(sea.astype('u1'), np.ones((9, 9))) > 0; d0, d1 = np.abs(q - p.astype('f4')).max(2)[sea], np.abs(q - w).max(2)[sea]; Ns.append(sea.mean()); R.append(d0.mean() if len(d0) else 0); C.append(d1.mean() if len(d1) else 0); K.append((d1 > 40).mean() if len(d1) else 0)
        print(f'{n:10s} {a}-{b}  water {np.mean(Ns) * 100:4.1f} % of the picture   raw {np.mean(R):5.1f}   camera taken out {np.mean(C):5.1f}   changes a lot: {np.mean(K) * 100:4.1f} %', flush=True)

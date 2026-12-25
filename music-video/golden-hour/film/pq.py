"""looks for things that pop or jump inside finished shots: python3 pq.py [shot ...]   (reads plates/ small, 3 readers)"""
import sys, glob, json, os, subprocess as sp, numpy as np
from concurrent.futures import ThreadPoolExecutor
W, H = 384, 216; want = sys.argv[1:]; P = {}
for p in sorted(glob.glob('plates/*.json')):
    if '.t' in p: continue
    n = os.path.basename(p)[:-11]
    if want and n not in want: continue
    j = json.load(open(p)); P.setdefault(n, []).append((j['f0'], j['f1'], p[:-5] + '.mkv'))
def rd(a):
    f0, f1, v = a; r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', v, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; return np.frombuffer(r, 'u1').reshape(-1, H, W)[:f1 - f0]
def shot(n):
    Q = sorted(P[n]); F = {}
    for q in Q:
        for i, im in enumerate(rd(q)): F.setdefault(q[0] + i, im)
    k = sorted(F); o = []; runs = []; s = k[0]
    for a, b in zip(k, k[1:] + [None]):
        if b != a + 1: runs.append((s, a + 1)); s = b
    for a, b in runs:
        if b - a < 8: continue
        Y = np.array([F[i] for i in range(a, b)]).astype('f4'); d = np.abs(np.diff(Y, axis=0)); g = d.mean((1, 2))
        for i in range(len(g)):
            w = np.r_[g[max(0, i - 4):i], g[i + 1:i + 5]]; m = np.median(w)
            if g[i] > 1.9 * m + .8: o.append('%d>%d whole picture jumps %.1f, normal %.1f' % (a + i, a + i + 1, g[i], m))
        B = d[:, :, :].reshape(len(d), 12, 18, 16, 24).mean((2, 4))                  # 12 x 16 blocks
        for i in range(len(d)):
            w = np.concatenate([B[max(0, i - 4):i], B[i + 1:i + 5]]); m = np.median(w, 0); r = B[i] - 3.2 * m - 14
            if r.max() > 0: y, x = np.unravel_index(r.argmax(), r.shape); o.append('%d>%d at x=%d y=%d: %.0f, normal %.0f' % (a + i, a + i + 1, x * 120 + 60, y * 90 + 45, B[i, y, x], m[y, x]))
        L = Y.mean((1, 2)); j = np.abs(np.diff(L)); 
        for i in range(1, len(L) - 1):
            if (L[i] - L[i - 1]) * (L[i] - L[i + 1]) > 0 and min(abs(L[i] - L[i - 1]), abs(L[i] - L[i + 1])) > 2.5: o.append('%d brightness blink %.1f' % (a + i, L[i] - L[i - 1]))
    return n, runs, o
with ThreadPoolExecutor(3) as ex:
    for n, r, o in ex.map(shot, P): print(n, ' '.join('%d-%d' % q for q in r), 'ok' if not o else '%d notes: ' % len(o) + ' | '.join(o[:9]), flush=True)

"""things that are on screen for one picture only (a piece of paper right in front of the lens, a leg that the camera passes through ...): colour, small areas, both neighbours
   python3 visit.py film.mp4 out/visit.json [first last]      film frame = file frame - 2 (OFF=-2)      list: film frame, x, y, w, h (1080p), area in 1080p pixels, strength"""
import sys, os, json, numpy as np, cv2, subprocess as sp
from concurrent.futures import ProcessPoolExecutor
W, H = 960, 540; OFF = int(os.environ.get('OFF', -2)); TH = float(os.environ.get('TH', 22)); AR = int(os.environ.get('AR', 220)); OP = int(os.environ.get('OP', 7))
def rd(p, a, n): r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', '%.4f' % max(0, (a - .3) / 24), '-i', p, '-frames:v', str(n), '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout; return np.frombuffer(r, 'u1').reshape(-1, H, W, 3)
def one(q):
    p, a, b = q; cv2.setNumThreads(1); X = rd(p, max(a - 1, 0), b - max(a - 1, 0) + 1); X = [cv2.blur(x, (3, 3)).astype('i2') for x in X]; o = []; f0 = max(a - 1, 0); d = lambda x, y: np.abs(x - y).max(2); D1 = [d(X[i], X[i + 1]) for i in range(len(X) - 1)]
    for i in range(1, len(X) - 1):
        e = np.minimum(D1[i - 1], D1[i]) - d(X[i - 1], X[i + 1]); m = (e > TH).astype('u1'); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((OP, OP), 'u1')); n, lab, st, ce = cv2.connectedComponentsWithStats(m)
        for k in range(1, n):
            x, y, w, h, ar = st[k]
            if ar >= AR: q_ = lab[y:y + h, x:x + w] == k; s_ = (slice(y, y + h), slice(x, x + w)); c_ = X[i][s_][q_].mean(0); b_ = ((X[i - 1][s_][q_].astype('f4') + X[i + 1][s_][q_]) / 2).mean(0); o.append((f0 + i + OFF, int(x * 2), int(y * 2), int(w * 2), int(h * 2), int(ar * 4), round(float(e[s_][q_].mean()), 1), *[round(float(z), 1) for z in c_], *[round(float(z), 1) for z in c_ - b_]))
    return o
def singles(R, reach=900., like=.80, size=5.):
    """a thing that only moves fast has a twin (same colour change, about the same size) in the picture before or after; a visitor has none"""
    T = {}; [T.setdefault(r[0], []).append(r) for r in R]; o = []
    for r in R:
        c = np.array(r[7:10]); d = np.array(r[10:13]); p = np.array([r[1] + r[3] / 2, r[2] + r[4] / 2]); tw = 0
        for t in (r[0] - 1, r[0] + 1):
            for q in T.get(t, []):
                if not (1 / size < q[5] / r[5] < size): continue
                if np.hypot(*(p - (q[1] + q[3] / 2, q[2] + q[4] / 2))) > reach: continue
                e = np.array(q[10:13])
                if d @ e / (np.linalg.norm(d) * np.linalg.norm(e) + 1e-6) > like and np.abs(c - q[7:10]).max() < 45: tw += 1; break
        o.append((tw, r))
    return o
if __name__ == '__main__':
    p, out = sys.argv[1:3]; n = int(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], stdout=sp.PIPE).stdout.split()[0]); a, b = (int(sys.argv[3]) - OFF, int(sys.argv[4]) - OFF) if len(sys.argv) > 4 else (0, n); J = [(p, i, min(i + 48, b)) for i in range(a, b, 48)]
    with ProcessPoolExecutor(int(os.environ.get('PROCS', 4))) as ex: R = [r for o in ex.map(one, J) for r in o]
    json.dump(R, open(out, 'w')); S = sorted([r for t, r in singles(R) if t == 0], key=lambda r: -r[5] * r[6]); json.dump(S, open(out.replace('.json', '_single.json'), 'w')); print(len(R), 'places in', len({r[0] for r in R}), 'pictures; without a twin next to them:', len(S))

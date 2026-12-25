"""how nervous the lower part of the picture is, in colour: every picture against the middle of its two neighbours (a steady movement gives little, a pattern that is new in every picture gives a lot)
   python3 boil.py film.mp4 name:first:last[:x0:y0:x1:y1] ...   film frames, box in 1080p pixels (default: 0 640 1920 940)   -> mean, worst tenth of the 48 px tiles, share of the area above 24"""
import sys, os, numpy as np, subprocess as sp, cv2
from concurrent.futures import ProcessPoolExecutor as PX
W, H = 960, 540; OFF = int(os.environ.get('OFF', -2))
def one(q):
    p, s = q; a = s.split(':'); n, f0, f1 = a[0], int(a[1]), int(a[2]); x0, y0, x1, y1 = [int(v) // 2 for v in (a[3:7] if len(a) > 6 else (0, 640, 1920, 940))]
    r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', '%.4f' % max(0, (f0 - OFF - .3) / 24), '-i', p, '-frames:v', str(f1 - f0), '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout; X = np.frombuffer(r, 'u1').reshape(-1, H, W, 3)[:, y0:y1, x0:x1].astype('f4'); S = []; k = 0
    for i in range(1, len(X) - 1):
        e = np.abs(X[i] - (X[i - 1] + X[i + 1]) / 2).max(2); h, w = e.shape; t = e[:h // 24 * 24, :w // 24 * 24].reshape(h // 24, 24, w // 24, 24).mean((1, 3)); S.append(t); k += (e > 24).mean()
    S = np.array(S); m = S.mean(0); i = np.unravel_index(m.argmax(), m.shape); return f'{n:12s} {f0}-{f1}  mean {S.mean():5.2f}   worst tenth {np.sort(m.ravel())[-m.size // 10:].mean():5.2f}   worst tile {m.max():5.1f} at x {(x0 + i[1] * 24 + 12) * 2} y {(y0 + i[0] * 24 + 12) * 2}   above 24: {k / len(S) * 100:4.1f} %'
if __name__ == '__main__':
    with PX(int(os.environ.get('PROCS', 4))) as ex: [print(l, flush=True) for l in ex.map(one, [(sys.argv[1], s) for s in sys.argv[2:]])]

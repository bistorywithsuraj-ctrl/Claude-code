"""every scene change picture by picture: python3 trs.py film.mp4 out_prefix first:count ...   (film frame = file frame - 2); 10 pictures a row, 3 changes or more a sheet"""
import sys, subprocess as sp, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor as TX
p, o = sys.argv[1:3]; w, h = 384, 216; J = [tuple(map(int, q.split(':'))) for q in sys.argv[3:]]
def one(j):
    a, n = j; r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', '%.4f' % ((a + 2 - .3) / 24), '-i', p, '-frames:v', str(n), '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout; F = [f.copy() for f in np.frombuffer(r, 'u1').reshape(-1, h, w, 3)]
    for i, f in enumerate(F): cv2.putText(f, str(a + i), (5, 16), 0, .5, (255, 255, 255), 1, cv2.LINE_AA)
    while len(F) % 10: F.append(np.zeros_like(F[0]))
    return np.vstack([np.hstack(F[i:i + 10]) for i in range(0, len(F), 10)])
with TX(2) as ex: R = list(ex.map(one, J))
cv2.imwrite(o, np.vstack(R), [1, 85]); print(o, np.vstack(R).shape)

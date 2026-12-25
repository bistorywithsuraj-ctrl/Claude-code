"""consecutive pictures of a finished film in a sheet: python3 seq.py film.mp4 first count cols width out.jpg [x y w h]   (film frame = file frame - 2)"""
import sys, subprocess as sp, numpy as np, cv2
p, a, n, c, w, o = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]; q = list(map(int, sys.argv[7:11])) or [0, 0, 1920, 1080]; h = round(w * q[3] / q[2] / 2) * 2; off = 2
r = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % ((a + off - .3) / 24), '-i', p, '-frames:v', str(n), '-vf', f'crop={q[2]}:{q[3]}:{q[0]}:{q[1]},scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout; F = [f.copy() for f in np.frombuffer(r, 'u1').reshape(-1, h, w, 3)]
for i, f in enumerate(F): cv2.putText(f, str(a + i), (4, 14), 0, .45, (255, 255, 255), 1, cv2.LINE_AA)
while len(F) % c: F.append(np.zeros_like(F[0]))
cv2.imwrite(o, np.vstack([np.hstack(F[i:i + c]) for i in range(0, len(F), c)]), [1, 88])

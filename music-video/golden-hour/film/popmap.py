"""python3 popmap.py plate.mkv out.jpg step ...   three pictures in a row; what jumps away and back is painted green in the middle one"""
import sys, numpy as np, cv2, subprocess as sp
def rd(p, fmt, n): r = sp.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale=640:360:flags=area,format={fmt}', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; return np.frombuffer(r, 'u1').reshape((-1, 360, 640) + ((3,) if n == 3 else ()))
x = rd(sys.argv[1], 'gray', 1).astype('i2'); c = rd(sys.argv[1], 'bgr24', 3); o = []
for i in map(int, sys.argv[3:]):
    a = x[i]; q = np.zeros(a.shape, 'i2')
    for k in (2, 3, 4):
        if i + k < len(x): q = np.maximum(q, np.minimum(abs(x[i + 1] - a), abs(x[i + 1] - x[i + k])) - 2 * abs(x[i + k] - a))
    m = c[i + 1].copy(); m[q > 18] = (0, 255, 0); o.append(np.hstack([c[i][46:314], m[46:314], c[i + 2][46:314]]))
cv2.imwrite(sys.argv[2], np.vstack(o), [1, 88])

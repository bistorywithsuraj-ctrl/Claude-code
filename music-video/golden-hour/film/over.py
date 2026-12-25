"""overview: python3 over.py out.jpg first last step cols  -> pictures of the exported parts in one sheet"""
import sys, subprocess as sp, numpy as np, cv2, exp, os
o, a, b, st, c = sys.argv[1], *map(int, sys.argv[2:6]); L = []; W, H = (int(os.environ.get('CW', 320)), int(os.environ.get('CW', 320)) * 9 // 16)
for k, (x, y) in exp.PART.items():
    F = [f for f in range(a, b, st) if x <= f < y]
    if not F: continue
    r = sp.run(['ffmpeg', '-v', 'error', '-i', exp.O % k, '-vf', "select='" + '+'.join(f'eq(n,{f - x})' for f in F) + f"',scale={W}:{H}:flags=area", '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout
    for f, p in zip(F, np.frombuffer(r, 'u1').reshape(-1, H, W, 3)): p = p.copy(); cv2.putText(p, str(f), (4, 14), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); L.append(p)
while len(L) % c: L.append(np.zeros((H, W, 3), 'u1'))
cv2.imwrite(o, np.vstack([np.hstack(L[i:i + c]) for i in range(0, len(L), c)]), [1, 88]); print(o, len(L))

"""every place of a visit list with the picture before and after: python3 vsheet.py film.mp4 list.json out.jpg first count   (3 crops a place, 4 places a row)"""
import sys, json, numpy as np, cv2, subprocess as sp
p, l, out = sys.argv[1:4]; a, n = int(sys.argv[4]), int(sys.argv[5]); R = json.load(open(l))[a:a + n]; W, H = 1920, 1080
def rd(f, k): r = sp.run(['ffmpeg', '-v', 'error', '-threads', '4', '-ss', '%.4f' % max(0, (f + 2 - .3) / 24), '-i', p, '-frames:v', str(k), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE).stdout; return np.frombuffer(r, 'u1').reshape(-1, H, W, 3)
C = []
for r in R:
    f, x, y, w, h = r[:5]; X = rd(f - 1, 3); q = max(1.6 * w, 1.6 * h * 16 / 9, 480); q = min(q, W); u = q * 9 / 16; x0 = int(np.clip(x + w / 2 - q / 2, 0, W - q)); y0 = int(np.clip(y + h / 2 - u / 2, 0, H - u)); o = []
    for i, z in enumerate(X):
        z = z.copy(); cv2.rectangle(z, (x - 4, y - 4), (x + w + 4, y + h + 4), (255, 255, 255), max(1, int(q / 300))) if i == 1 else None; c = cv2.resize(z[y0:y0 + int(u), x0:x0 + int(q)], (316, 178), interpolation=cv2.INTER_AREA); cv2.putText(c, str(f - 1 + i), (4, 16), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); o.append(c)
    while len(o) < 3: o.append(np.zeros((178, 316, 3), 'u1'))
    C.append(np.pad(np.hstack(o), ((3, 3), (3, 9), (0, 0)), constant_values=255))
while len(C) % 2: C.append(np.full_like(C[0], 0))
cv2.imwrite(out, np.vstack([np.hstack(C[i:i + 2]) for i in range(0, len(C), 2)]), [1, 88])

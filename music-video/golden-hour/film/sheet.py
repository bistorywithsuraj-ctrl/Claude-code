"""contact sheet of tt/ previews: python3 sheet.py out.jpg cols name name ...   (old:FRAME takes the first demo's frame)"""
import sys, cv2, numpy as np
o, c = sys.argv[1], int(sys.argv[2]); T = []; w = int(1920 // c)
for a in sys.argv[3:]: p = f'mv/frames/{int(a[4:]):04d}.png' if a.startswith('old:') else (a if '/' in a else f'tt/{a}.png'); i = cv2.imread(p); T.append(cv2.resize(i, (w, w * 9 // 16), interpolation=cv2.INTER_AREA) if i is not None else np.zeros((w * 9 // 16, w, 3), 'u1'))
while len(T) % c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o, np.vstack([np.hstack(T[k:k + c]) for k in range(0, len(T), c)]), [1, 90])

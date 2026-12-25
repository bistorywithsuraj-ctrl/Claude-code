"""pictures in a row out of the edit with their brightness: python3 strip.py out.jpg first last [first last ...]"""
import sys, cv2, numpy as np, importlib
C = importlib.import_module('cutfull').CUT; R = []; A = list(map(int, sys.argv[2:]))
for a, b in zip(A[::2], A[1::2]):
    v, L = [], []
    for f in range(a, b): q = C.frame(f); v.append(float(q[138:942].mean()) / 2.55); L.append(cv2.resize(q[..., ::-1], (384, 216), interpolation=cv2.INTER_AREA))
    print(a, b, np.round(v, 1)); L += [np.zeros((216, 384, 3), 'u1')] * (-len(L) % 5); R += [np.hstack(L[i:i + 5]) for i in range(0, len(L), 5)]
cv2.imwrite(sys.argv[1], np.vstack(R), [1, 88])

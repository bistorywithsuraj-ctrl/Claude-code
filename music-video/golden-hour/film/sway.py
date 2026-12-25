"""how far do the houses move on the screen on every beat? python3 sway.py shot...   (pixels at 1080p; 90 % of the visible houses move less than p90)"""
import sys, os, numpy as np, importlib
os.environ.setdefault('THREADS', '1')
import scene as G; lib = importlib.import_module('film4'); E = G.Eng(480, 270); aud = G.Audio('aud.npz')
for name in sys.argv[1:]:
    S, fr = lib.SHOTS[name][0](E, aud); n = lib.SHOTS[name][2]; o = []; eqs = []
    for f in np.linspace(0, n - 1, 7):
        S.rec = {}; fr(float(f)); eq = S.bt['eq'] if hasattr(S, 'bt') else 0.; eqs.append(eq); cam = S.cam.setup(1920, 1080)
        if not eq or S.houses is None: continue
        for m in S.houses:
            I = m.base; M = I[:, :12].reshape(-1, 3, 4); lo, hi = m.lo, m.hi
            for R in M:
                for zz in np.linspace(max(lo[2], 0.), hi[2], 6)[1:]:                     # points up the front of the house, as far as they are in the picture
                    p = R[:, :3] @ np.array([m.ctr[0], m.ctr[1], zz]) + R[:, 3]; d_ = np.array([0, 0, R[2, 2] * zz * .5 * eq]); a = cam.proj(p); q = cam.proj(p + d_)
                    if a[2] > 1 and q[2] > 1 and -50 < a[0] < 1970 and 138 < a[1] < 942: o.append((abs(q[1] - a[1]), a[2]))
    if o: d = np.array(o); near = d[np.argsort(d[:, 0])[-3:]]; print(f'{name:12s} eq {max(eqs):4.2f}  p50 {np.percentile(d[:, 0], 50):5.0f} px  p90 {np.percentile(d[:, 0], 90):5.0f} px  max {d[:, 0].max():5.0f} px (at {near[-1][1]:.0f} m)', flush=True)
    else: print(name, 'no swinging houses')

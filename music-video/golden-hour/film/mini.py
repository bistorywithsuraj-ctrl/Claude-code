"""where the little sun floats on screen, picture by picture: python3 mini.py dream_orbit:0:126:.13  ->  cams/<shot>_mini.npz (x, y, radius of the disc, d: how much nearer to us than he is)"""
import sys, os
os.environ.setdefault('THREADS', '1'); [os.environ.setdefault(k, '1') for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import numpy as np, scene as G, film4 as lib
E = G.Eng(320, 180); A = G.Audio('aud.npz'); P0 = G.Scene.pose
G.Scene.pose = lambda s, P, hero=None, **k: P0(s, P, hero=hero, **k) if hero is None or hero is s.H else None
for a in sys.argv[1:]:
    n, f0, f1, R = a.split(':'); f0, f1, R = int(f0), int(f1), float(R); S, fr = lib.SHOTS[n][0](E, A); o = []
    for f in range(f0, f1):
        S.rec = {}; fr(float(f)); c = S.cam.setup(1920, 1080); m = np.array(S.glows[0]['pos'], float); q, e, h = (c.proj(p) for p in (m, m + np.array(c.r, float) * R, np.array(S.marks['chest'], float))); o.append((q[0], q[1], np.hypot(e[0] - q[0], e[1] - q[1]), h[2] - q[2]))
    o = np.array(o, float); np.savez(f'cams/{n}_mini.npz', f0=f0, x=o[:, 0], y=o[:, 1], r=o[:, 2], d=o[:, 3]); print(n, np.round(o[::10], 2).tolist())

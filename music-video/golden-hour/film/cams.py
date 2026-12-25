"""camera of every shot, frame by frame, without rendering: LIB=film4 python3 cams.py shot:f0:f1 ...  ->  cams/shot.npz (so lettering can stand in the 3D world)"""
import sys, os, importlib, time
os.environ.setdefault('THREADS', '1'); [os.environ.setdefault(k, '1') for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import numpy as np, scene as G
lib = importlib.import_module(os.environ.get('LIB', 'film4')); E = G.Eng(320, 180); A = G.Audio('aud.npz'); P0 = G.Scene.pose
def pose(s, P, hero=None, **k):
    if hero is None or hero is s.H: return P0(s, P, hero=hero, **k)
G.Scene.pose = pose
for a in sys.argv[1:]:
    n, f0, f1 = a.split(':'); f0, f1 = int(f0), int(f1); t = time.time(); S, fr = lib.SHOTS[n][0](E, A); o = {k: [] for k in ('loc', 'r', 'u', 'f', 'tx', 'ty', 'off')}; mk = {}
    for f in range(f0, f1):
        S.rec = {}
        fr(f - .21); a_ = S.cam; fr(f + .21); c = a_.lerp(S.cam, .5).setup(1920, 1080); [o[k].append(np.array(getattr(c, k), float)) for k in o]
        for k in ('head', 'chest', 'hips', 'handL', 'handR', 'footL', 'footR'):
            if k in S.marks: mk.setdefault('w_' + k, []).append(np.array(S.marks[k], float))
        mk.setdefault('w_sun', []).append(np.r_[np.array(S.sun.C, float), float(S.sun.R)])
    np.savez(f'cams/{n}.npz', f0=f0, **{k: np.array(v) for k, v in o.items()}, **{k: np.array(v) for k, v in mk.items() if len(v) == f1 - f0}); print(n, round(time.time() - t, 1), flush=True)

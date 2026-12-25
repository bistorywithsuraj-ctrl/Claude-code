"""quick look at the engine as it is now, half size: python3 calmtest.py outdir shot:f0:f1 ..."""
import sys, os
os.environ.setdefault('THREADS', '1'); d = sys.argv[1]
import scene as G, render, importlib; os.makedirs(d, exist_ok=True); lib = importlib.import_module('film4'); E = G.Eng(960, 540); A = G.Audio('aud.npz')
for s in sys.argv[2:]: n, a, b = s.split(':'); print(s, round(render.job(E, G, n, int(a), int(b), 4, lib, A, d), 1), flush=True)

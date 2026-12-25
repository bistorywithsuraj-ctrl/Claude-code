"""paper pieces that flash past the lens: worked out from the scenes themselves, no rendering.  LIB=film4 python3 nearbits.py [shot:f0:f1 ...]   (default: everything in plan.py)"""
import sys, os, importlib, numpy as np
from concurrent.futures import ProcessPoolExecutor as PX
os.environ.setdefault('THREADS', '1')
def one(q):
    n, a, b = q; import shaders as SH; [setattr(SH, k, getattr(SH, k).replace('@WS@', '1.')) for k in dir(SH) if isinstance(getattr(SH, k), str) and '@WS@' in getattr(SH, k)]; import scene as G; lib = importlib.import_module(os.environ.get('LIB', 'film4')); global E, A
    if 'E' not in globals(): E = G.Eng(480, 270); A = G.Audio('aud.npz')
    S, fr = lib.SHOTS[n][0](E, A); P = [p for p in S.props if type(p.g).__name__ == 'ShardGeo']
    if not P: return n, a, b, []
    T = {}
    for f in range(a, b):
        S.rec = {}; fr(f - .21); ea = S.cam.loc.copy(); fr(f + .21); c = S.cam; eb = c.loc.copy(); S.cam = c; c.setup(1920, 1080)
        for k, p in enumerate(P):
            if getattr(p, 'hide', False) or getattr(p.g, 'hide', False): continue
            p.g.eye = (ea, eb, 960. * c.lens / 18., .42) if os.environ.get('EYE') else None; V = p.g.mesh()[:, :3].reshape(-1, 3, 3).astype(float); d = V - c.loc; z = d @ c.f; x = (d @ c.r / c.tx / np.maximum(z, 1e-6) + c.off[0] + 1) * 960; y = (1 - (d @ c.u / c.ty / np.maximum(z, 1e-6) + c.off[1])) * 540; ok = (z > c.near).all(1) & (x.max(1) > 0) & (x.min(1) < 1920) & (y.max(1) > 138) & (y.min(1) < 942); ar = np.abs((x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])) / 2; half = (z > c.near).any(1) & ~(z > c.near).all(1)
            for i in np.nonzero(ok | half)[0]: T.setdefault((k, int(i)), []).append((f, float(ar[i]) if ok[i] else -1., float(np.linalg.norm(d[i].mean(0))), float(x[i].mean()), float(y[i].mean())))
    o = []
    for k, L in T.items():
        r = [[L[0]]]
        for q in L[1:]: r[-1].append(q) if q[0] == r[-1][-1][0] + 1 else r.append([q])
        for q in r:
            m = max(q, key=lambda v: v[1]); mv = max([abs(u[3] - v[3]) + abs(u[4] - v[4]) for u, v in zip(q, q[1:])] or [9999.])
            if m[1] > 350 and (len(q) <= 3 or mv > 160 and m[1] > 900) and not (q[0][0] == a and len(q) <= 3) and not (q[-1][0] == b - 1 and len(q) <= 3): o.append((round(m[1]), q[0][0], q[-1][0], round(min(v[2] for v in q), 2), round(m[3]), round(m[4]), round(mv)))
    return n, a, b, sorted(o, reverse=True)
if __name__ == '__main__':
    d = {}; exec(open('plan.py').read(), d); J = [(s.split(':')[0], int(s.split(':')[1]), int(s.split(':')[2])) for s in sys.argv[1:]] or sorted(set(d['LIST']), key=lambda q: q[0])
    with PX(int(os.environ.get('PROCS', 4))) as ex:
        for n, a, b, o in ex.map(one, J):
            if o: print(f'{n:11s} {a}-{b}: {len(o)} pieces;  area, first, last picture, distance, x, y, step:', o[:6], flush=True)
    print('looked at', len(J), 'stretches')

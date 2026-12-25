"""holes in the ground: places at the bottom of the picture where no surface is, so the empty sky behind the world shows   LIB=film4 python3 holes.py | xargs -P 4 -n 1 env LIB=film4 python3 holes.py     (without a name it only lists the scenes)"""
import sys, os, importlib, numpy as np, runpy
os.environ.setdefault('THREADS', '1')
def one(n, F, step=int(os.environ.get('STEP', 3))):
    import shaders as SH; [setattr(SH, a, getattr(SH, a).replace('@WS@', '1.')) for a in dir(SH) if isinstance(getattr(SH, a), str) and '@WS@' in getattr(SH, a)]
    import scene as G; lib = importlib.import_module(os.environ.get('LIB', 'film4')); E = G.Eng(480, 270); A = G.Audio('aud.npz'); S, fr = lib.SHOTS[n][0](E, A); o = []; G_ = []; SEA = G.MI['sea']
    for f in F[::step]:
        S.rec = {}; S.frame(fr, float(f), 1, .01, fin='plate'); m = np.floor(np.frombuffer(E.g[1].read(), 'f4').reshape(270, 480, 4)[::-1, :, 3] / 1024 + 1e-4); z = m[205:235] == 0        # the lowest eighth of the picture window (film rows 820 to 940)
        c = S.cam; c.setup(480, 270); x, y = (np.arange(480) + .5) / 240 - 1 - c.off[0], 1 - (np.arange(270) + .5) / 135 - c.off[1]; d = c.f[None, None] + c.r * (x[None, :, None] * c.tx) + c.u * (y[:, None, None] * c.ty); d = d[..., 2] / np.linalg.norm(d, axis=2)
        g = []        # where sky stands right above water: how far below the end of the sea (900 away) is that line, in points of the 1920 picture?
        for X in range(4, 476):
            j = np.flatnonzero((m[35:234, X] == 0) & (m[36:235, X] == SEA))
            if len(j):
                Y = 35 + j[0]; q = c.f + c.r * (x[X] * c.tx) + c.u * ((y[Y] + y[Y + 1]) / 2 * c.ty); q = q / np.linalg.norm(q); e = S.cam.loc; v = (np.arcsin(-q[2]) - np.arctan(e[2] / 900)) * 960 / c.tx; g.append((float(v), X * 4, Y * 4))
        g.sort(); G_.append((f, len(g), *(g[len(g) * 9 // 10] if g else (0., 0, 0))))
        w = (m == 0) & (d < -.08); w[:35] = w[235:] = False; k = np.argwhere(w); o.append((f, float(z.mean()), float(w.sum() / (200 * 480)), tuple(int(v) * 4 for v in k.mean(0)[::-1]) if len(k) else None))        # empty although the line of sight goes down: a hole anywhere
    b = [k for k in G_ if k[1] >= 12 and k[2] > 9]; print(f'{n:12s} sea line: ' + (f'too low by {max(k[2] for k in b):.0f} points at {max(b, key=lambda k: k[2])[3:]}, pictures {b[0][0]}-{b[-1][0]}' if b else f'fine ({max([k[1] for k in G_] or [0])} columns)'), flush=True)
    return n, o
if __name__ == '__main__':
    P = runpy.run_path('out/plan_used.py' if os.path.exists('out/plan_used.py') else 'plan.py'); U = {}
    for e in P['LIST']: U.setdefault(e[0], set()).update(range(int(e[1]), int(e[2])))
    if len(sys.argv) < 2: print(*U, sep='\n'); sys.exit()
    for n in sys.argv[1:]:
        n, o = one(n, sorted(U[n])); q = [x for x in o if x[1] > .002]; w = [x for x in o if x[2] > .0003]
        print(f'{n:12s} ' + (f'lowest eighth: {len(q)} of {len(o)} pictures, {q[0][0]}-{q[-1][0]}, up to {max(x[1] for x in q) * 100:.1f} %   ' if q else '') + ('below the horizon: ' + ', '.join(f'{x[0]}: {x[2] * 100:.2f} % at {x[3]}' for x in sorted(w, key=lambda x: -x[2])[:3]) + f' ({len(w)} pictures, {w[0][0]}-{w[-1][0]})' if w else 'ok'), flush=True)

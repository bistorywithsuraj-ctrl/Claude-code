"""geometry helpers: noise, loops, subdivision, SDF meshing, clump hair"""
import numpy as np, scipy.sparse as sp
from scipy.spatial import cKDTree
from poser import nrm
def vnoise(p, seed=0):
    """smooth value noise in [-1,1], p: (n,3)"""
    r = np.random.default_rng(seed).uniform(-1, 1, (64, 64, 64)); i = np.floor(p).astype(int); f = p - i; f = f * f * f * (f * (f * 6 - 15) + 10); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + r[(i[:, 0] + a) % 64, (i[:, 1] + b) % 64, (i[:, 2] + c) % 64] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return o
def sub(v, F, keep):
    F = [f for f, k in zip(F, keep) if k]; u = sorted({i for f in F for i in f}); m = {i: k for k, i in enumerate(u)}; return v[u], [tuple(m[i] for i in f) for f in F], np.array(u)
def loops(F):
    """ordered boundary loops"""
    from collections import Counter
    c = Counter(); d = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): c[(min(a, b), max(a, b))] += 1; d[(a, b)] = 1
    nx = {}
    for (a, b) in d:
        if c[(min(a, b), max(a, b))] == 1: nx[b] = a
    out = []
    while nx:
        s = next(iter(nx)); L = [s]; n = nx.pop(s)
        while n != s and n in nx: L.append(n); n = nx.pop(n)
        out.append(L)
    return out
def adj(n, F, pin_b=True):
    E = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): k = (min(a, b), max(a, b)); E[k] = E.get(k, 0) + 1
    e = np.array(list(E)); bd = np.array([x == 1 for x in E.values()]); isb = np.zeros(n, bool); isb[e[bd].ravel()] = True
    i = np.r_[e[:, 0], e[:, 1]]; j = np.r_[e[:, 1], e[:, 0]]; b2 = np.r_[bd, bd]; w = np.where(isb[i] & ~b2, 0., 1.); A = sp.csr_matrix((w, (i, j)), (n, n)); return sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9)) @ A, isb
def smooth(v, F, it, lam=.5, mu=0.):
    A, _ = adj(len(v), F)
    for _ in range(it):
        v = v + lam * (A @ v - v)
        if mu: v = v - mu * (A @ v - v)
    return v
def tris(F): return np.array([(f[0], f[k], f[k + 1]) for f in F for k in range(1, len(f) - 1)])
def normals(v, F):
    t = tris(F); a, b, c = (v[t[:, k]] for k in range(3)); fn = np.cross(b - a, c - a); N = np.zeros_like(v)
    for k in range(3): np.add.at(N, t[:, k], fn)
    return nrm(N)
def subdiv(v, F, tag=None):
    """one Catmull-Clark-ish level (linear split + smoothing), carries per-face tags"""
    E = {}; nv = [tuple(x) for x in v]; n0 = len(v); mid = []; G = []; T = []
    def e(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: E[k] = n0 + len(mid); mid.append((v[a] + v[b]) / 2)
        return E[k]
    fc = []
    for f in F: [e(a, b) for a, b in zip(f, f[1:] + f[:1])]
    base = n0 + len(mid)
    for q, f in enumerate(F):
        c = base + q; fc.append(v[list(f)].mean(0)); m = len(f)
        for k in range(m): G.append((f[k], e(f[k], f[(k + 1) % m]), c, e(f[k - 1], f[k]))); T.append(None if tag is None else tag[q])
    V = np.vstack([v, np.array(mid), np.array(fc)]); return V, G, T
def resample(P, n, closed=True):
    P = np.asarray(P); Q = np.vstack([P, P[:1]]) if closed else P; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, s[-1], n + (1 if closed else 0))[:n]; return np.stack([np.interp(t, s, Q[:, k]) for k in range(3)], 1)
def ring(P, ax, prof, n=96, ribs=0, amp=0., sm=3):
    """loft a ribbed band from an ordered loop: prof = [(out, along)]"""
    P = resample(P, n)
    for _ in range(sm): P = (P + np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 3
    c = P.mean(0); ax = nrm(np.array(ax, float)); r = P - c; r = nrm(r - ax * (r @ ax)[:, None]); rb = 1 + 0 * r[:, :1]; ph = np.cos(np.arange(n) * 2 * np.pi * ribs / n)[:, None] if ribs else 0; V = []; F = []
    for k, (o, a) in enumerate(prof): V.append(P + r * (o + amp * ph * (0 < k < len(prof) - 1)) + ax * a)
    for k in range(len(prof) - 1):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    v = np.vstack(V); a = v[F[0][0]]; N = np.cross(v[F[0][1]] - a, v[F[0][3]] - a)
    if N @ r[0] < 0: F = [f[::-1] for f in F]
    return v, F
def tube(P, rad, n=10, flat=1., up=None, cap=True):
    P = np.asarray(P, float); m = len(P); T = nrm(np.gradient(P, axis=0)); rad = np.broadcast_to(np.asarray(rad, float), (m,)); u = np.array(up if up is not None else (0, 0, 1.), float); V = []; F = []
    for k in range(m):
        s = np.cross(T[k], u); s = nrm(s) if np.linalg.norm(s) > 1e-6 else np.array([1., 0, 0]); w = nrm(np.cross(s, T[k])); u = w
        for i in range(n): a = 2 * np.pi * i / n; V.append(P[k] + rad[k] * (s * np.cos(a) + w * np.sin(a) * flat))
    for k in range(m - 1):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if cap: F += [tuple(range(n))[::-1], tuple((m - 1) * n + i for i in range(n))]
    return np.array(V), F
def torus(c, ax, R, r, n=48, m=12, flat=1.):
    ax = nrm(np.array(ax, float)); s = nrm(np.cross(ax, (0.3, .2, 1))); w = np.cross(ax, s); V = []; F = []
    for i in range(n):
        a = 2 * np.pi * i / n; d = s * np.cos(a) + w * np.sin(a)
        for j in range(m): b = 2 * np.pi * j / m; V.append(np.array(c) + d * (R + r * np.cos(b)) + ax * r * flat * np.sin(b))
    for i in range(n):
        for j in range(m): F.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m))
    return np.array(V), F
def lathe(c, ax, prof, n=64):
    """prof: [(radius, along)] revolve around ax"""
    ax = nrm(np.array(ax, float)); s = nrm(np.cross(ax, (0.3, .2, 1))); w = np.cross(ax, s); V = []; F = []; m = len(prof)
    for i in range(n):
        a = 2 * np.pi * i / n; d = s * np.cos(a) + w * np.sin(a); V += [np.array(c) + d * r + ax * h for r, h in prof]
    for i in range(n):
        for j in range(m - 1): F.append((i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1))
    return np.array(V), F
def merge(*parts):
    V = []; F = []; k = 0
    for v, f in parts: V.append(v); F += [tuple(i + k for i in g) for g in f]; k += len(v)
    return np.vstack(V), F
smin = lambda a, b, k: (lambda h: np.minimum(a, b) - h * h * k / 4)(np.maximum(k - np.abs(a - b), 0) / k)
def capsule(p, a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)
def ellip(p, c, r): c, r = np.array(c, float), np.array(r, float); k0 = np.linalg.norm((p - c) / r, axis=-1); k1 = np.linalg.norm((p - c) / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def mc(fn, lo, hi, h):
    from skimage.measure import marching_cubes
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = fn(g); v, f, _, _ = marching_cubes(d, 0, spacing=(h,) * 3); v = v + np.array(lo); F = [tuple(map(int, t)) for t in f]
    n = normals(v, F); e = fn((v + n * h * .3)[None])[0]
    return v, (F if np.median(e) > 0 else [t[::-1] for t in F])

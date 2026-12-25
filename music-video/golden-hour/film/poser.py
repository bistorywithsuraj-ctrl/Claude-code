"""Tiny character rig in numpy: FK spine, IK limbs, finger curls, linear skinning + delta-mush."""
import numpy as np, scipy.sparse as sp
nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def rot(axis, a):
    x, y, z = nrm(np.asarray(axis, float)); c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def eul(p=0, r=0, y=0):
    """degrees: pitch (+ = bend forward), roll (+ = lean to character's left), yaw (+ = turn to character's left)"""
    p, r, y = np.radians([p, r, y]); return rot((0, 0, 1), y) @ rot((1, 0, 0), p) @ rot((0, 1, 0), r)
class Rig:
    def __init__(s, f):
        d = np.load(f, allow_pickle=True); s.names = [str(n) for n in d['names']]; s.i = {n: k for k, n in enumerate(s.names)}
        s.h, s.t, s.par = d['heads'], d['tails'], d['parents']; s.co, s.W, s.fs = d['co'], d['W'].astype('f8'), d['fs']; s.F = [tuple(map(int, f)) for f in d['F']]
        s.eye = {'L': (d['eyeLv'], [tuple(map(int, f)) for f in d['eyeF']]), 'R': (d['eyeRv'], [tuple(map(int, f)) for f in d['eyeFR']])}
        s.palm, s.L = {}, {n: np.linalg.norm(s.t[k] - s.h[k]) for n, k in s.i.items()}
        for sd in 'LR':
            w = s.h[s.i['hand.' + sd]]; a = s.h[s.i['index1.' + sd]] - w; b = s.h[s.i['pinky1.' + sd]] - w; m = nrm(np.cross(a, b)); m = m * (1 if m[0] * (1 if sd == 'L' else -1) < 0 else -1); s.palm[sd] = m
    def solve(s, P):
        """P: pose dict -> (R, p) per bone in root space"""
        n = len(s.names); R = [None] * n; p = [None] * n; I = s.i
        def fk(name, L=np.eye(3)):
            k = I[name]; q = s.par[k]; R[k] = R[q] @ L; p[k] = p[q] + R[q] @ (s.h[k] - s.h[q])
        k = I['hips']; R[k] = eul(*P.get('hips', (0, 0, 0))); p[k] = s.h[k] + np.array(P.get('hips_loc', (0, 0, 0)), float)
        chest = eul(*P.get('chest', P.get('hips', (0, 0, 0)))); head = eul(*P.get('head', P.get('chest', (0, 0, 0))))   # absolute orientations
        def slerp(A, B, t):
            D = A.T @ B; a = np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))
            if a < 1e-5: return B
            return A @ rot(np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]), a * t)
        def ab(name, Rw): fk(name); R[I[name]] = Rw
        ab('spine', slerp(R[k], chest, .5)); ab('chest', chest); ab('neck', slerp(chest, head, .5)); ab('head', head)
        for sd, sg in (('L', 1), ('R', -1)):
            c = P.get('clav.' + sd, (0, 0)); fk('clav.' + sd, rot((0, 1, 0), np.radians(-c[0] * sg)) @ rot((0, 0, 1), np.radians(-c[1] * sg)))      # (raise, forward)
            Rc, wt, ep = R[I['chest']], P.get('wrist.' + sd), P.get('elbow.' + sd, (.5 * sg, 1, -.4)); iu = I['uparm.' + sd]
            if 'wl.' + sd in P: L_ = np.array(P['wl.' + sd], float) * [sg, 1, 1]; wt = p[I['clav.' + sd]] + Rc @ (s.h[iu] - s.h[I['clav.' + sd]] + L_); ep = Rc @ (np.array(P.get('el.' + sd, (.5, 1, -.4)), float) * [sg, 1, 1])   # chest-local wrist (out, back, up)
            s.limb(R, p, P, 'uparm.' + sd, 'forearm.' + sd, 'hand.' + sd, wt, ep, np.array([.15 * sg, 1, 0.]), fk)
            d = nrm(s.t[I['forearm.' + sd]] - s.h[I['forearm.' + sd]]); m = s.palm[sd]; m = nrm(m - d * (m @ d)); ax = np.cross(d, m); fl, dv, tw = np.radians(P.get('hand.' + sd, (0, 0, 0)))
            fk('hand.' + sd, rot(d, tw * sg) @ rot(m, dv * sg) @ rot(ax, fl))
            if 'handabs.' + sd in P:                                                                                  # absolute: (finger direction, palm direction)
                fd, pn = (np.array(v, float) for v in P['handabs.' + sd]); fd = nrm(fd); pn = nrm(pn - fd * (pn @ fd)); dr = nrm(s.t[I['hand.' + sd]] - s.h[I['hand.' + sd]]); mr = nrm(m - dr * (m @ dr))
                R[I['hand.' + sd]] = np.stack([fd, pn, np.cross(fd, pn)], 1) @ np.stack([dr, mr, np.cross(dr, mr)], 1).T
            C = P.get('curl.' + sd, .25); C = C if isinstance(C, (tuple, list)) else (C * .6, C, C, C, C); sp_ = P.get('spread.' + sd, 0.)
            for nm, cv, so in zip(('thumb', 'index', 'mid', 'ring', 'pinky'), C, (0, 1, .15, -.6, -1.3)):
                for j, amt in ((1, 75), (2, 100), (3, 70)):
                    b = f'{nm}{j}.{sd}'; d = nrm(s.t[I[b]] - s.h[I[b]])
                    if nm == 'thumb':
                        tgt = nrm(s.h[I['pinky1.' + sd]] - s.h[I['thumb1.' + sd]] + m * .03); ax = nrm(np.cross(d, tgt)); L = rot(ax, np.radians(cv * (38, 45, 60)[j - 1]))
                    else: ax = nrm(np.cross(d, m)); L = rot(ax, np.radians(cv * amt)) @ (rot(m, np.radians(sg * so * sp_)) if j == 1 else np.eye(3))
                    fk(b, L)
            s.limb(R, p, P, 'thigh.' + sd, 'shin.' + sd, 'foot.' + sd, P.get('ankle.' + sd), P.get('knee.' + sd, (.12 * sg, -1, 0)), np.array([0, -1., 0]), fk)
            fk('foot.' + sd); R[I['foot.' + sd]] = eul(*P['foot.' + sd]) if 'foot.' + sd in P else R[I['shin.' + sd]]
            fk('toe.' + sd, rot((1, 0, 0), np.radians(-P.get('toe.' + sd, 0))))
        return np.array(R), np.array(p)
    def limb(s, R, p, P, a, b, c, T, pole, pole_r, fk):
        I = s.i; fk(a); ia, ib, ic = I[a], I[b], I[c]; l1 = np.linalg.norm(s.h[ib] - s.h[ia]); l2 = np.linalg.norm(s.h[ic] - s.h[ib])
        d1r, d2r = nrm(s.h[ib] - s.h[ia]), nrm(s.h[ic] - s.h[ib]); nr = nrm(np.cross(d1r, pole_r)); nr2 = nrm(nr - d2r * (nr @ d2r))
        if T is None: fk(b); return
        S = p[ia]; T = np.array(T, float); v = T - S; D = np.linalg.norm(v); u = v / D; D = min(max(D, abs(l1 - l2) * 1.02 + .01), (l1 + l2) * .998)
        q = np.array(pole, float); q = nrm(q - u * (q @ u)); ca = np.clip((l1 * l1 + D * D - l2 * l2) / (2 * l1 * D), -1, 1); sa = np.sqrt(1 - ca * ca)
        K = S + (u * ca + q * sa) * l1; E = S + u * D; d1, d2 = nrm(K - S), nrm(E - K); n = nrm(np.cross(u, q))
        fr = lambda d, n: np.stack([d, n, np.cross(d, n)], 1)
        R[ia] = fr(d1, nrm(n - d1 * (n @ d1))) @ fr(d1r, nr).T; fk(b); R[ib] = fr(d2, nrm(n - d2 * (n @ d2))) @ fr(d2r, nr2).T
    def skin(s, v, W, Rp):
        R, p = Rp; t = p - np.einsum('bij,bj->bi', R, s.h); return np.einsum('vb,bij,vj->vi', W, R, v, optimize=True) + W @ t
class Mush:
    """delta mush: keeps volume and removes skinning creases"""
    def __init__(s, v, F, it=12, lam=.6):
        n = len(v); E = np.array([(a, b) for f in F for a, b in zip(f, f[1:] + f[:1])]); cnt = {}
        for a, b in E: k = (min(a, b), max(a, b)); cnt[k] = cnt.get(k, 0) + 1
        e = np.array(list(cnt)); bd = np.array([c == 1 for c in cnt.values()]); isb = np.zeros(n, bool); isb[e[bd].ravel()] = True
        keep = ~(isb[e[:, 0]] ^ isb[e[:, 1]]) | True; i, j = e[keep].T; w = np.ones(len(i)); bb = isb[i] | isb[j]; w[bb & ~bd[keep]] = 0
        ii = np.r_[i, j]; jj = np.r_[j, i]; ww = np.r_[w, w]; w2 = np.r_[np.where(isb[i] & ~bd[keep], 0, 1), np.where(isb[j] & ~bd[keep], 0, 1)]; A = sp.csr_matrix((w2.astype(float), (ii, jj)), (n, n)); dg = np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9)
        s.S = sp.identity(n) * (1 - lam) + sp.diags(lam / dg) @ A; s.it = it; tri = np.array([(f[0], f[k], f[k + 1]) for f in F for k in range(1, len(f) - 1)]); s.tri = tri
        nb = np.zeros(n, int); nb[ii] = jj; s.nb = nb; b = s.sm(v); s.d = np.einsum('vji,vj->vi', s.fr(b), v - b)
    def sm(s, v):
        for _ in range(s.it): v = s.S @ v
        return v
    def nor(s, v):
        a, b, c = (v[s.tri[:, k]] for k in range(3)); fn = np.cross(b - a, c - a); N = np.zeros_like(v)
        for k in range(3): np.add.at(N, s.tri[:, k], fn)
        return nrm(N)
    def fr(s, b):
        N = s.nor(b); T = b[s.nb] - b; T = nrm(T - N * (T * N).sum(1, keepdims=True)); return np.stack([T, N, np.cross(T, N)], 2)
    def __call__(s, v): b = s.sm(v); return b + np.einsum('vij,vj->vi', s.fr(b), s.d)

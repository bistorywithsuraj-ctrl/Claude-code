"""Golden Hour renderer: deterministic software-GL frames (soft shadows, motion blur, ink, half-tone). See NOTES.md"""
import os, sys, math, time, pickle
os.environ.setdefault('LP_NUM_THREADS', os.environ.get('THREADS', '4'))
import moderngl as mgl, numpy as np, cv2, scipy.sparse as sp
import shaders as SH, post as PO; from geo import *; from poser import *; import moves as MV
HERE = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(1); MID = np.eye(4, dtype='f4')
def lin(h): return np.array(hexc(h), 'f4')
def halton(i, b):
    f, r = 1., 0.
    while i > 0: f /= b; r += f * (i % b); i //= b
    return r
def mat34(loc=(0, 0, 0), rz=0., s=1.): c, q = math.cos(rz), math.sin(rz); s = (s,) * 3 if np.isscalar(s) else s; return np.array([[c * s[0], -q * s[1], 0, loc[0]], [q * s[0], c * s[1], 0, loc[1]], [0, 0, s[2], loc[2]]], 'f4')
def look(loc, tgt, roll=0.):
    f = nrm(np.array(tgt, float) - np.array(loc, float)); r = nrm(np.cross(f, [0, 0, 1.])); u = np.cross(r, f); a = math.radians(roll); return f, r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
class Cam:
    """loc, target, lens in mm on a 36 mm wide sensor, roll in degrees, near plane, focus distance (None: on the hero), off = picture shift"""
    def __init__(s, loc, tgt, lens=35., roll=0., near=.12, off=(0., 0.)): s.loc, s.tgt, s.lens, s.roll, s.near, s.off = np.array(loc, float), np.array(tgt, float), lens, roll, near, np.array(off, float)
    def lerp(s, o, t): m = lambda a, b: a + (b - a) * t; return Cam(m(s.loc, o.loc), m(s.tgt, o.tgt), m(s.lens, o.lens), m(s.roll, o.roll), s.near, m(s.off, o.off))
    def setup(s, W, H, jit=(0, 0)):
        s.f, s.r, s.u = look(s.loc, s.tgt, s.roll); s.tx = 18. / s.lens; s.ty = s.tx * H / W; n = s.near; a = 1 / s.tx, 1 / s.ty; jx, jy = 2 * jit[0] / W + s.off[0], 2 * jit[1] / H + s.off[1]
        Vw = np.eye(4); Vw[0, :3], Vw[1, :3], Vw[2, :3] = s.r, s.u, -s.f; Vw[:3, 3] = -Vw[:3, :3] @ s.loc; P = np.zeros((4, 4)); P[0, 0], P[1, 1] = a; P[0, 2], P[1, 2] = -jx, -jy; far = 6000.; P[2, 2] = -(far + n) / (far - n); P[2, 3] = -2 * far * n / (far - n); P[3, 2] = -1; s.VP = P @ Vw; return s
    def proj(s, p, W=1920, H=1080): d = np.asarray(p, float) - s.loc; z = d @ s.f; return np.array([(d @ s.r / s.tx / z + s.off[0] + 1) * W / 2, (1 - (d @ s.u / s.ty / z + s.off[1])) * H / 2, z])
def ortho(c, d, r, depth):
    """light matrix looking along d at c, half size r"""
    f = nrm(np.array(d, float)); x = nrm(np.cross(f, [0, 0, 1.])); y = np.cross(x, f); M = np.eye(4); M[0, :3], M[1, :3], M[2, :3] = x / r, y / r, f / depth; M[:3, 3] = -M[:3, :3] @ np.array(c, float); return M
def catmull(F, n):
    """Catmull-Clark as one sparse matrix: fine verts = S @ coarse verts; returns S, quads"""
    F = [list(f) for f in F]; E = {}; ef = []
    for k, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]):
            q = (a, b) if a < b else (b, a)
            if q not in E: E[q] = len(E); ef.append([])
            ef[E[q]].append(k)
    nf, ne = len(F), len(E); R, C, Vv = [], [], []; add = lambda r, c, v: (R.append(r), C.append(c), Vv.append(v)); fc = [1. / len(f) for f in F]; bd = np.zeros(n, bool); val = np.zeros(n); be = {}
    for (a, b), k in E.items():
        val[a] += 1; val[b] += 1
        if len(ef[k]) < 2: bd[a] = bd[b] = True; be.setdefault(a, []).append(b); be.setdefault(b, []).append(a)
    vf = [[] for _ in range(n)]
    for k, f in enumerate(F):
        for a in f: vf[a].append(k); add(n + ne + k, a, fc[k])
    for (a, b), k in E.items():
        if len(ef[k]) == 2: add(n + k, a, .25); add(n + k, b, .25); [add(n + k, v, .25 * fc[q]) for q in ef[k] for v in F[q]]
        else: add(n + k, a, .5); add(n + k, b, .5)
    ve = [[] for _ in range(n)]
    for a, b in E: ve[a].append(b); ve[b].append(a)
    for v in range(n):
        m = val[v]
        if bd[v]:
            q = be[v]
            if len(q) == 2: add(v, v, .75); add(v, q[0], .125); add(v, q[1], .125)
            else: add(v, v, 1.)
        elif m == 0: add(v, v, 1.)
        else:
            add(v, v, (m - 3) / m + 1. / m); [add(v, u, 1. / (m * m)) for u in ve[v]]; k = len(vf[v]); [add(v, u, fc[q] / (m * k)) for q in vf[v] for u in F[q]]
    S = sp.csr_matrix((Vv, (R, C)), (n + ne + nf, n)); Q = []
    for k, f in enumerate(F):
        m = len(f)
        for i in range(m): a, b, p = f[i], f[(i + 1) % m], f[i - 1]; e = lambda x, y: n + E[(x, y) if x < y else (y, x)]; Q.append((a, e(a, b), n + ne + k, e(p, a)))
    return S, np.array(Q)
def cluster(q, cell):
    """fewer triangles for far away figures: all points in one small cell become one point"""
    v = q['v']; k = np.floor(v / cell).astype(int); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1; c = np.bincount(inv, minlength=n).astype(float); av = lambda a: np.stack([np.bincount(inv, a[:, i], n) for i in range(a.shape[1])], 1) / c[:, None]; T, tf = fan(q['F']); T = inv[T]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); _, u = np.unique(np.sort(T[ok], 1), axis=0, return_index=True); T, tf = T[ok][u], tf[ok][u]; o = dict(v=av(v), w=av(np.asarray(q['w'].todense() if hasattr(q['w'], 'todense') else q['w'])), F=[tuple(map(int, t)) for t in T], sub=0)
    if q.get('mi') is not None: o['mi'] = np.asarray(q['mi'])[tf]
    if q.get('uv') is not None: o['uv'] = av(np.asarray(q['uv']))
    for a in ('attr', 'attr2'):
        if q.get(a) is not None: o[a] = av(np.asarray(q[a], float)[:, None])[:, 0]
    return o
class HeroCPU:
    """rig + skinning + subdivision; pose() returns float32 (n, 6): position and normal of every drawn vertex"""
    def __init__(s, path=None, only=None, cache='hero_gl.pkl', extra=False, low=False):
        c = os.path.join(HERE, cache)
        if not os.path.exists(c): s.bake(c, extra, low)
        q = pickle.load(open(c, 'rb')); s.__dict__.update(q); s.rig = Rig(os.path.join(HERE, '../hero_base.npz')); s.scale = 1.
    LOWSKIP = ('zip', 'welt', 'laces.L', 'laces.R', 'tongue.L', 'tongue.R', 'flash.L', 'flash.R', 'strap.L', 'strap.R')
    def bake(s, c, extra=False, low=False):
        P = pickle.load(open(os.path.join(HERE, '../hero.pkl'), 'rb')); hp = P.pop('_hair'); out = dict(hp=hp, parts=[]); off = 0; A, Rr, I = [], [], []; s.hp = hp; s.names = []
        def part(n, idx, v0, nb, F, mats, mi, x, y, z, w=None, mush=0, sub=0):
            nonlocal off
            if sub: S, Q = catmull(F, len(v0)); Q = Q.tolist() if False else Q; fi = np.repeat(np.arange(len(F)), [len(f) for f in F]); fine = S @ v0; T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); tf = np.r_[fi, fi]; f_ = lambda a: S @ a
            else: T, tf = fan(F); S = None; fine = v0; f_ = lambda a: np.asarray(a, float)
            nT = len(T); nv = len(fine); NM = sp.csr_matrix((np.ones(nT * 3), (T.ravel(), np.repeat(np.arange(nT), 3))), (nv, nT)); m = np.asarray(mi)[tf] if mi is not None else np.zeros(nT, int); key = T + m[:, None] * nv; u, inv = np.unique(key, return_inverse=True); vid = u % nv; gm = u // nv; tri = inv.reshape(-1, 3); a = np.zeros((len(u), 4), 'f4'); a[:, 0] = np.array([MI[q] for q in mats])[gm]
            for k, val in ((1, x), (2, y), (3, z)):
                if val is not None: a[:, k] = f_(val)[vid]
            r = np.zeros((len(u), 4), 'f4'); r[:, :3] = fine[vid]; r[:, 3] = idx; out['parts'].append(dict(n=n, v=v0, w=None if w is None else sp.csr_matrix(np.where(w > 1e-4, w, 0)), S=S, T=T, NM=NM, vid=vid, off=off, cnt=len(u), mush=mush, F=F)); A.append(a); Rr.append(r); I.append(tri + off); off += len(u)
        for i, (n, q) in enumerate(P.items()):
            if low and n in s.LOWSKIP: continue
            if low and n.split('.')[0] in ('upper', 'sole', 'heelcap', 'toecap', 'cap', 'frame'): q = {**q, **cluster(q, .0065 if n == 'frame' else .013)}
            ms = q['mat'] if isinstance(q['mat'], list) else [q['mat']]; uv = q.get('uv'); at, a2 = q.get('attr'), q.get('attr2'); x = y = z = None
            if n == 'jacket': x = uv[:, 0]; y = uv[:, 1]; z = at; q['_t'] = a2
            elif n == 'skin': z = at
            elif n == 'pants': x = uv[:, 0]
            elif uv is not None: y = uv[:, 1]; x = uv[:, 0]
            part(n, 10 + i, q['v'], 0, q['F'], ms, q.get('mi'), x, y, z, q['w'], 0 if low else q.get('mush', 0), 0 if low and n not in ('eye.L', 'eye.R') else q.get('sub', 0))
            if n == 'jacket':                                                              # sleeves use the along-the-arm parameter instead of the chest uv
                p = out['parts'][-1]; a = A[-1]; t = (a2 if p['S'] is None else p['S'] @ a2)[p['vid']]; k = a[:, 0] == MI['sleeve']; a[k, 1] = t[k]
        s.hn = out['hn'] = (4, 5) if low else (8, 9); v, F, t = s.hair(np.zeros(3), 0); part('hair', 60, v, 0, F, ['hair'], None, t, None, None, None, 0, 0 if low else 1)
        if extra:
            import geo2, poser; rg = poser.Rig(os.path.join(HERE, '../hero_base.npz'))
            for k, (n, (v, F, mt, x)) in enumerate(geo2.headwear().items()): w = np.zeros((len(v), len(rg.names))); w[:, rg.i['head']] = 1.; part(n, 61 + k, np.asarray(v, float), 0, [list(map(int, f)) for f in F], [mt], None, np.broadcast_to(np.asarray(x, float), (len(v),)).copy() if mt == 'hair' else None, np.broadcast_to(np.asarray(x, float), (len(v),)).copy() if mt == 'rib' else None, None, w, 0, 0 if low else 1)
        out.update(A=np.concatenate(A), R=np.concatenate(Rr), I=np.concatenate(I).astype('i4'), nv=off); pickle.dump(out, open(c, 'wb'))
    def hair(s, wind, time):
        n, m = getattr(s, 'hn', (8, 9)); h = s.hp; k = len(h['L']); t = np.linspace(0, 1, m)[None, :, None]; ph = h['ph'][:, None, None]; w = np.asarray(wind, float); sp_ = np.linalg.norm(w)
        c = h['dir'][:, None] * t + h['bend'][:, None] * (.62 * t ** 2) + w * t ** 1.8 * .75; flut = np.sin(time * 9 + ph - 3.2 * t) * t ** 1.5; sd = nrm(np.cross(h['dir'], h['bend']))[:, None]
        c = c + sd * flut * (.05 + .13 * sp_) * h['wob'][:, None, None] + h['nrm'][:, None] * np.sin(time * 12 + ph * 1.7 - 4 * t) * t ** 1.5 * .09 * sp_ + sd * np.sin(ph + t * 4.) * t * .10
        L = h['L'][:, None, None]; c = c * L; seg_ = np.linalg.norm(np.diff(c, axis=1), axis=2).sum(1)[:, None, None]; c = c * (L / seg_ * 1.12) + h['root'][:, None]
        T = nrm(np.gradient(c, axis=1)); up = h['nrm'][:, None]; S_ = nrm(np.cross(T, up)); U = np.cross(S_, T); tt = np.linspace(0, 1, m); r = h['wd'][:, None] * (.72 + .55 * np.sin(np.pi * np.clip(tt * 1.15, 0, 1)) ** .9) * np.clip((1 - tt) / .55, 0, 1) ** .75 + .0004
        a = np.arange(n) * 2 * np.pi / n; prof = np.stack([np.cos(a), np.sin(a) * .42 + .16 * np.cos(2 * a)], 1); v = c[:, :, None] + r[:, :, None, None] * (S_[:, :, None] * prof[None, None, :, :1] + U[:, :, None] * prof[None, None, :, 1:])
        if not hasattr(s, 'hF'): s.hF = [(q * m * n + i * n + j, q * m * n + (i + 1) * n + j, q * m * n + (i + 1) * n + (j + 1) % n, q * m * n + i * n + (j + 1) % n) for q in range(k) for i in range(m - 1) for j in range(n)]
        return v.reshape(-1, 3), s.hF, np.tile(np.repeat(tt, n), k)
    def pose(s, P, loc=(0, 0, 0), R=np.eye(3), wind=(0, 0, 0), time=0., scale=1., **k):
        rg = s.rig; Rp = rg.solve(P); s.Rp = Rp; R = np.asarray(R, float); loc = np.array(loc, float); hi = rg.i['head']; B, p = Rp; t = p - np.einsum('bij,bj->bi', B, rg.h); M = np.concatenate([B.reshape(-1, 9), t], 1); out = np.empty((s.nv, 6), 'f4'); fin = lambda v: (v * scale) @ R.T + loc; s.fin = fin
        if not hasattr(s, 'mu'): s.mu = {q['n']: Mush(q['v'], q['F'], q['mush']) for q in s.parts if q['mush']}
        for q in s.parts:
            if q['n'] == 'hair': lw = B[hi].T @ (R.T @ np.asarray(wind, float)); v = s.hair(lw, time)[0]; v = (v - rg.h[hi]) @ B[hi].T + p[hi]
            else:
                m = q['w'] @ M; v0 = q['v']; v = np.einsum('vij,vj->vi', m[:, :9].reshape(-1, 3, 3), v0) + m[:, 9:]
                if q['mush']: v = s.mu[q['n']](v)
            if q['S'] is not None: v = q['S'] @ v
            v = fin(v); T = q['T']; a = v[T[:, 0]]; fn = np.cross(v[T[:, 1]] - a, v[T[:, 2]] - a); N = q['NM'] @ fn; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; o, c = q['off'], q['cnt']; out[o:o + c, :3] = v[q['vid']]; out[o:o + c, 3:] = N[q['vid']]
        return out
    def joint(s, b, tail=False): k = s.rig.i[b]; R, p = s.Rp; return s.fin((p[k] + (R[k] @ (s.rig.t[k] - s.rig.h[k]) if tail else 0))[None])[0]
class Eng:
    def __init__(s, W=1920, H=1080, edit=False):
        s.W, s.H = W, H; s.c = c = mgl.create_context(standalone=True, backend='egl', require=430); s.PXS = H / 1080.; P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f)
        if edit:                                                                       # only what the edit needs: transitions, lettering, mat, grade
            s.p = {k: P(SH.VQ, getattr(PO, k)) for k in ('TRANS', 'FINAL')}; q = c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4')); s.fq = {id(p): c.vertex_array(p, [(q, '2f', 'q')]) for p in s.p.values()}; s.last(W, H); return
        s.pw, s.ph, s.pwd, s.phd = P(SH.VW, SH.FGW), P(SH.VH, SH.FGH), P(SH.VW, SH.FD), P(SH.VH, SH.FD); s.sh = P(SH.VQ, SH.SHADE)
        s.p = {k: P(SH.VQ, getattr(PO, k)) for k in ('TRANS', 'GAP', 'PLATE', 'FILL', 'SRC', 'ZOOM', 'GAUS', 'COMB', 'FINAL')}; q = c.buffer(np.array([-1, -1, 3, -1, -1, 3], 'f4')); s.fq = {id(p): c.vertex_array(p, [(q, '2f', 'q')]) for p in [s.sh] + list(s.p.values())}
        T = lambda w, h, n, d: s._t(w, h, n, d); s.g = [T(W, H, 4, 'f1'), T(W, H, 4, 'f4'), T(W, H, 4, 'f4')]; s.gf = c.framebuffer(s.g, c.depth_renderbuffer((W, H))); s.raw = [T(W, H, 4, 'f4') for _ in range(4)]; s.af = c.framebuffer(s.raw); s.a = [T(W, H, 4, 'f2') for _ in range(3)]; s.gapf = c.framebuffer(s.a)
        s.sm = []; 
        for n in (2048, 4096): d = c.depth_texture((n, n)); d.compare_func = '<='; d.filter = (mgl.LINEAR, mgl.LINEAR); d.repeat_x = d.repeat_y = False; s.sm.append((d, c.framebuffer(depth_attachment=d)))
        q = int(os.environ.get('MIR', 3)); rw, rh = (W // 2, H // 2) if q < 2 else (W, H); s.rt, s.stx = T(rw, rh, 4, 'f2'), T(768, 768, 4, 'f2'); s.rfb = c.framebuffer([s.rt], c.depth_renderbuffer((rw, rh)))
        # the mirror picture for the water is smoothed (4 samples a pixel): without it the edges of mirrored clouds and houses walk in steps, which shimmers
        s.rmip = q >= 2; s.rms = c.framebuffer([c.renderbuffer((rw, rh), 4, samples=4, dtype='f2')], c.depth_renderbuffer((rw, rh), samples=4)) if q in (1, 3) else None; s.sfb = c.framebuffer([s.stx], c.depth_renderbuffer((768, 768))); s.rpw, s.rph = P(SH.VW, SH.FR(False)), P(SH.VH, SH.FR(True)); s.spr = P(SH.VW, SH.FS)
        L = lattice(); s.nz = c.texture3d((64, 64, 64), 1, L.tobytes()); s.nz.build_mipmaps(); s.nz.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR); K = skymap(); s.sky = c.texture((K.shape[1], K.shape[0]), 2, K.tobytes(), dtype='f4'); s.sky.repeat_y = False
        E = cv2.cvtColor(cv2.imread(os.path.join(HERE, 'emblem.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA); e = E.astype('f4') / 255; e[..., :3] = np.where(e[..., :3] <= .04045, e[..., :3] / 12.92, ((e[..., :3] + .055) / 1.055) ** 2.4); s.emb = c.texture((E.shape[1], E.shape[0]), 4, e.astype('f2').tobytes(), dtype='f2'); s.emb.build_mipmaps(); s.emb.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR); s.emb.repeat_x = s.emb.repeat_y = False
        s.b = [T(W, H, 4, 'f2') for _ in range(4)]; s.bf = [c.framebuffer(s.b[:2]), c.framebuffer([s.b[2]]), c.framebuffer([s.b[3]])]; w, h = W // 4, H // 4; s.q = [T(w, h, 4, 'f2') for _ in range(8)]; s.qf0 = c.framebuffer(s.q[:2]); s.qf = [c.framebuffer([t]) for t in s.q]; w2, h2 = W // 16, H // 16; s.e = [T(w2, h2, 4, 'f2') for _ in range(4)]; s.ef = [c.framebuffer([t]) for t in s.e]
        s.last(W, H)
    def last(s, W, H):
        c, T = s.c, s._t; s.pic = T(W, H, 4, 'f2'); s.pf = c.framebuffer([s.pic]); s.out = T(W, H, 4, 'f1'); s.of = c.framebuffer([s.out]); s.lay = [s._t(1920, 1080, 4, 'f1') for _ in range(2)]; s.zero = np.zeros((1080, 1920, 4), 'u1').tobytes(); s.dirty = [True, True]; s.pap = None
    def _t(s, w, h, n, d): t = s.c.texture((w, h), n, dtype=d); t.filter = (mgl.LINEAR, mgl.LINEAR) if d != 'f4' or True else (mgl.NEAREST, mgl.NEAREST); t.repeat_x = t.repeat_y = False; return t
    def U(s, p, **k):
        for n, v in k.items():
            if n in p:
                q = p[n]
                if isinstance(v, np.ndarray): v = np.asarray(v, 'f4'); q.write(v.T.copy().tobytes() if v.shape in ((4, 4),) else v.tobytes())
                else: q.value = v
    def full(s, p, fb, tex=None, **k):
        fb.use()
        for i, (n, t) in enumerate((tex or {}).items()):
            if n in p: t.use(i); p[n].value = i
        s.U(p, **k); s.fq[id(p)].render(mgl.TRIANGLES)
class Mesh:
    """static triangles with instances"""
    def __init__(s, E, v, dyn=False):
        s.E = E; v = np.ascontiguousarray(v, 'f4'); s.n = len(v); s.vb = E.c.buffer(v.tobytes(), dynamic=dyn); s.ib = E.c.buffer(reserve=64 * 64, dynamic=True); s.cap = 64; s.va = {}; s.k = 0; c = v[:, :3]; s.lo, s.hi = c.min(0), c.max(0); s.ctr = (s.lo + s.hi) / 2; s.rad = float(np.linalg.norm(c - s.ctr, axis=1).max())
    def twin(s):
        """same triangles, own instance list"""
        o = object.__new__(Mesh); o.__dict__.update(s.__dict__); o.ib = s.E.c.buffer(reserve=64 * 64, dynamic=True); o.cap = 64; o.va = {}; o.k = 0; return o
    def update(s, v): v = np.ascontiguousarray(v, 'f4'); s.vb.write(v.tobytes()); s.n = len(v)
    def inst(s, I):
        """I: (k, 16): 3x4 matrix rows, then rnd, id, texture scale, 0"""
        s.k = len(I)
        if s.k > s.cap: s.cap = s.k * 2; s.ib.orphan(s.cap * 64)
        if s.k: s.ib.write(np.ascontiguousarray(I, 'f4').tobytes())
    def draw(s, p):
        if s.k == 0: return
        if id(p) not in s.va: s.va[id(p)] = s.E.c.vertex_array(p, [(s.vb, '3f 3f 4f', 'p', 'n', 'a') if 'a' in p else (s.vb, '3f 3x4 4x4', 'p') if 'n' not in p else (s.vb, '3f 3f 4x4', 'p', 'n'), (s.ib, '4f 4f 4f 4f/i', 'i0', 'i1', 'i2', 'ia') if 'ia' in p else (s.ib, '4f 4f 4f 4x4/i', 'i0', 'i1', 'i2')])
        s.va[id(p)].render(mgl.TRIANGLES, vertices=s.n, instances=s.k)
I1 = lambda rnd=.5, id_=300, M=None: np.r_[(mat34() if M is None else M).ravel(), rnd, id_, 1., 0.].astype('f4')[None]
class HeroGL:
    def __init__(s, E, cpu, pal=None, idb=0):
        s.E, s.cpu, s.idb = E, cpu, idb; c = E.c; s.st = c.buffer(np.concatenate([cpu.A, cpu.R], 1).astype('f4').tobytes()); s.d0, s.d1 = c.buffer(reserve=cpu.nv * 24, dynamic=True), c.buffer(reserve=cpu.nv * 24, dynamic=True); s.ix = c.buffer(cpu.I.tobytes()); s.va = {}; s.pal = np.array([hexc({**SH.HPAL, **(pal or {})}[k]) for k in SH.HP], 'f4'); s.hide = False; s.rng = None
    def data(s, a, b): s.d0.write(a.tobytes()); s.d1.write(b.tobytes())
    def show(s, names=None):
        s.rng = None
        if names is None: return
        o = []
        for q in s.parts():
            if q['n'] in names:
                if o and o[-1][1] == q['i0']: o[-1] = (o[-1][0], q['i1'])
                else: o.append((q['i0'], q['i1']))
        s.rng = o
    def parts(s):
        o = []; lo = 0
        for q in s.cpu.parts: k = len(q['T']) * 3; o.append(dict(n=q['n'], i0=lo, i1=lo + k)); lo += k
        return o
    def draw(s, p, mix, **k):
        if s.hide: return
        if id(p) not in s.va: s.va[id(p)] = s.E.c.vertex_array(p, [(s.d0, '3f 3f', 'p', 'n') if 'n' in p else (s.d0, '3f 3x4', 'p'), (s.d1, '3f 3f', 'p1', 'n1') if 'n1' in p else (s.d1, '3f 3x4', 'p1')] + ([(s.st, '4f 4f', 'a', 'r')] if 'a' in p and 'r' in p else []), s.ix)
        s.E.U(p, MIX=float(mix), PAL=s.pal, IDB=float(s.idb), **k)
        if s.rng is None: s.va[id(p)].render(mgl.TRIANGLES)
        else: [s.va[id(p)].render(mgl.TRIANGLES, vertices=b - a, first=a) for a, b in s.rng]

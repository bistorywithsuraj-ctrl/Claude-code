"""World geometry as plain numpy triangle soups (no Blender): meshes, sun, sea, land, plants, shards, birds.
A mesh is a float32 array (n*3, 10): position 3, normal 3, material id, rnd, u, v."""
from geo_base import *
MATS = ['sky'] + KEYS + ['land', 'green', 'sea', 'sun', 'lead', 'shard', 'bird', 'core', 'glass', 'paint'] + ['x%d' % i for i in range(26, 30)] + ['skin', 'eyeW', 'iris', 'pupil', 'hair_dark', 'cap', 'hair', 'jbody', 'sleeve', 'rib', 'pants', 'rib2', 'pcuff', 'sock', 'zip', 'sh_sole', 'sh_upper', 'sh_toecap', 'sh_heelcap', 'sh_flash', 'sh_strap', 'sh_laces', 'sh_tongue', 'hp_shell', 'hp_pad', 'hp_dark', 'hp_ring', 'frame', 'lens']
MI = {n: i for i, n in enumerate(MATS)}
def hexc(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def fan(F):
    """polygons -> (triangle vertex indices, polygon index per triangle)"""
    n = np.array([len(f) for f in F]); fl = np.concatenate([np.asarray(f, 'i8') for f in F]); st = np.r_[0, np.cumsum(n)[:-1]]; k = np.repeat(np.arange(len(F)), n - 2); j = np.arange(len(k)) - np.repeat(np.r_[0, np.cumsum(n - 2)[:-1]], n - 2); return np.stack([fl[st[k]], fl[st[k] + j + 1], fl[st[k] + j + 2]], 1), k
def soup(v, F, mat, rnd=.5, uv=None):
    """flat shaded triangle soup"""
    v = np.asarray(v, float); T, k = fan(F); P = v[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; o = np.zeros((len(T), 3, 10), 'f4'); o[..., :3] = P; o[..., 3:6] = n[:, None]; m = np.asarray(mat); r = np.asarray(rnd); o[..., 6] = (m[k] if m.ndim else m)[..., None] if m.ndim else float(m); o[..., 7] = r[k][:, None] if r.ndim else float(r)
    if uv is not None: o[..., 8:10] = np.asarray(uv, float)[T]
    return o.reshape(-1, 10)
def bmesh(b): return soup(b.v, b.f, np.array([MI[KEYS[m]] for m in b.m]), np.array(b.r, float))
def ico(n=2):
    t = (1 + 5 ** .5) / 2; v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]; f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; v = [np.array(p) / np.linalg.norm(p) for p in v]
    for _ in range(n):
        c = {}; g = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in c: m = v[a] + v[b]; v.append(m / np.linalg.norm(m)); c[k] = len(v) - 1
            return c[k]
        for a, b, d in f: x, y, z = mid(a, b), mid(b, d), mid(d, a); g += [(a, x, z), (b, y, x), (d, z, y), (x, y, z)]
        f = g
    return np.array(v), f
def blob(rng, R, n=1): v, f = ico(n); return v * R * (1 + rng.uniform(-.14, .14, (len(v), 1)) * 1.0), f
def greens(rng):
    """bushes and cypress trees"""
    o = []
    for i in range(5): v, f = blob(rng, 1.5); o.append(soup(v * [1, 1, .85] + [0, 0, 1.1], f, MI['green'], rng.uniform(0, 1, len(f))))
    for i in range(4): v, f = blob(rng, 1., 2); z = v[:, 2]; o.append(soup(np.stack([v[:, 0] * (1.0 - .35 * z), v[:, 1] * (1.0 - .35 * z), z * 3.4 + 3.2], 1), f, MI['green'], rng.uniform(0, 1, len(f))))
    return o
def land():
    xs = np.linspace(-240, 240, 161); ys = np.linspace(-60, 190, 126); X, Y = np.meshgrid(xs, ys); C = coast(X); Z = ground(X, Y); d = Y - C; Z = np.where(d < 5, -.9 + .20 * np.clip(d + 4.5, -2, 9.5), Z + 1.0); v = np.stack([X, Y, Z], -1).reshape(-1, 3); n = len(xs); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)]; q = d.ravel()
    o = soup(v, F, MI['land'], .5, np.stack([q, q], 1)); T, _ = fan(F); fn = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); N = np.zeros_like(v); [np.add.at(N, T[:, k], fn) for k in range(3)]; o[:, 3:6] = nrm(N)[T].reshape(-1, 3); return o
CALM = [.15, 2.4, .6, .5, 1.]          # height, width, speed of the rings on the water, speed of the waves, height of the waves: a facet may tilt only a little from picture to picture, or its mirror picture is a new one every time (that flickers)
class SeaGeo:
    """stained-glass water: jittered triangles that ride slow waves. It ends at the coast; near: goes on up to this y instead (a scene without land, camera close to the shore); wide: goes on to the horizon at both sides too (a camera that looks along the shore)"""
    def __init__(s, seed=2, y0=14., far=-900, fine=1.7, cst=None, near=None, wide=False):
        from scipy.spatial import Delaunay
        rng = np.random.default_rng(seed); P = []; y = y0; cst = cst or coast
        while y > far: st = fine + max(0, -y - 20) * .042; hw = 70 + (-y + 20) * 1.1; nx = int(2 * hw / st / 1.5); x = np.linspace(-hw, hw, nx) + rng.uniform(-.42, .42, nx) * st * 1.5; P.append(np.stack([x, y + rng.uniform(-.40, .40, nx) * st], 1)); y -= st
        r = 100.
        while wide and r < -far:
            st = fine + (r - 20) * .042; g = np.arange(-np.pi, 0, 1.5 * st / r); g = g + rng.uniform(-.4, .4, len(g)) * 1.5 * st / r; q = r + rng.uniform(-.4, .4, len(g)) * st; p = np.stack([q * np.cos(g), q * np.sin(g)], 1); P.append(p[(np.abs(p[:, 0]) > 70 + (20 - p[:, 1]) * 1.1 + .8 * st) & (p[:, 1] < 0)]); r += st
        P = np.vstack(P); T = Delaunay(P).simplices; c = P[T].mean(1); ok = c[:, 1] < cst(c[:, 0]) + 1.5; T = T[ok] if near is None else np.vstack([T[ok], T[~ok & (c[:, 1] < near)]]); a = P[T]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); T[cr < 0] = T[cr < 0][:, ::-1]; s.P, s.T, s.ph = P, T, rng.uniform(0, 6.28, len(P)); s.o = np.zeros((len(T) * 3, 10), 'f4'); s.o[:, 6] = MI['sea']; s.o[:, 7] = np.repeat(rng.uniform(0, .999, len(T)), 3)
    def at(s, t, ripples=(), amp=1., wave=None):
        t_ = t; t = t * CALM[3]; amp = amp * CALM[4]
        x, y = s.P.T; far = np.clip((-y - 10) / 200, 0, 1); a = (.16 + .55 * far) * amp; z = a * (np.sin(x * .33 + t * .9 + s.ph * .35) * .5 + np.sin(y * .41 - t * 1.1 + s.ph * .5) * .5 + .45 * np.sin(s.ph + t * 1.25)); z -= .12
        for (cx, cy, r, w, h) in ripples: r, w, h = r * CALM[2], w * CALM[1], h * CALM[0]; d = np.hypot(x - cx, y - cy); z = z * (1 - .85 * np.exp(-(d / 9.) ** 2)) + h * np.exp(-((d - r) / w) ** 2) * np.cos((d - r) / w * 1.5)
        if wave is not None: z = z + wave(x, y, t_)
        V = np.stack([x, y, z], 1).astype('f4')[s.T]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); s.o[:, :3] = V.reshape(-1, 3); s.o[:, 3:6] = np.repeat(n, 3, 0); return s.o
SUN_C = np.array([0, -430., 86.]); SUN_R = 60.
class SunGeo:
    """shattered sun: glowing shards with dark leading, 20 rays driven by the song's spectrum. rnd = palette index/8 (lead = its own material)"""
    def __init__(s, C=SUN_C, R=SUN_R, face=None): s.C, s.R, s.face, s.n, s.hide = np.array(C, float), R, face, 20, False; s.T = None
    def frame(s): f = nrm(-s.C) if s.face is None else nrm(np.array(s.face, float)); sx = nrm(np.cross([0, 0, 1.], f)); return sx, np.cross(f, sx), f
    def build(s, band, spin, burst=0.):
        R = s.R; sx, sy, f = s.frame(); V, F, Mi = [], [], []
        def add(P, m, d=0.): k = len(V); V.extend([(p[0], p[1], (p[2] if len(p) > 2 else 0) + d) for p in P]); F.append(tuple(range(k, k + len(P)))); Mi.append(m)
        def lead(a, b, w=.011, d=.09): nx, ny = b[0] - a[0], b[1] - a[1]; q = w / (math.hypot(nx, ny) + 1e-9); nx, ny = -ny * q, nx * q; add([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)], 8, d)
        rot2 = lambda p, a: (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a))
        for k in range(s.n):
            a = 2 * math.pi * k / s.n + spin * .5; bi = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0][k % 20]; L = (1.80 if k % 2 == 0 else 1.44) + (.42 if k % 2 == 0 else .55) * float(band[bi]) + burst * .7; w = math.pi / s.n * .90; r0 = 1.07 + burst * .1; pt = lambda r, q: (r * math.cos(q), r * math.sin(q)); t, l, r, m = pt(L, a), pt(r0, a - w), pt(r0, a + w), pt(r0, a); add([l, t, m], 0 if k % 2 == 0 else 2); add([m, t, r], 1 if k % 2 == 0 else 4); lead(l, t); lead(r, t); lead(m, t, .007); lead(l, r, .009)
        Pp = [(-.50, -.05), (-.20, -.22), (-.32, -.52), (.02, -.50), (.08, -.16), (.34, -.40), (.52, -.10), (.22, .02), (.50, .22), (.18, .24), (.26, .52), (-.04, .50), (-.08, .16), (-.30, .40), (-.52, .22), (-.24, .08)]; Pp = [rot2((x, -y), spin) for x, y in Pp]; c0 = rot2((0, -.02), spin); nP = len(Pp); rim = lambda q: (math.cos(q), math.sin(q))
        for i in range(nP):
            a, b = Pp[i], Pp[(i + 1) % nP]; ra, rb = math.atan2(a[1] - c0[1], a[0] - c0[0]), math.atan2(b[1] - c0[1], b[0] - c0[0]); rb = rb if rb < ra else rb - 2 * math.pi
            if ra - rb > math.pi: rb += 2 * math.pi
            add([c0, b, a], (i * 5 + 1) % 8, .02); arc = [rim(ra + (rb - ra) * t) for t in np.linspace(0, 1, 6)]; add([a, b] + arc[::-1], (i * 3 + 2) % 8, 0); lead(c0, a); lead(a, b); lead(a, arc[0])
        for i in range(72): lead(rim(2 * math.pi * i / 72), rim(2 * math.pi * (i + 1.04) / 72), .016)
        cc = [(c0[0] + .085 * math.cos(q), c0[1] + .085 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)[:-1]]; add(cc, 7, .10); [lead(cc[i], cc[(i + 1) % 24], .009, .11) for i in range(24)]
        if s.T is None: s.T, k = fan(F); s.m = np.array(Mi)[k]; s.o = np.zeros((len(s.T) * 3, 10), 'f4'); s.o[:, 6] = np.repeat(np.where(s.m == 8, MI['lead'], MI['sun']), 3); s.o[:, 7] = np.repeat(np.where(s.m == 8, 0, (s.m + .5) / 8), 3)
        q = np.array(V)[s.T].reshape(-1, 3); s.o[:, 8:10] = q[:, :2]; s.o[:, :3] = s.C + (sx * q[:, :1] + sy * q[:, 1:2] + f * q[:, 2:]) * R; s.o[:, 3:6] = f; return s.o
class ShardGeo:
    """drifting triangles of coloured glass"""
    def __init__(s, n, lo, hi, vel=(0, 0, 0), size=(.02, .07), seed=5):
        s.r = r = np.random.default_rng(seed); s.lo, s.hi = np.array(lo, float), np.array(hi, float); s.p = r.uniform(s.lo, s.hi, (n, 3)); s.v = np.array(vel, float) * r.uniform(.5, 1.5, (n, 1)); s.ph = r.uniform(0, 6.28, (n, 4)); s.sz = r.uniform(*size, n); s.ax = nrm(r.normal(size=(n, 3))); s.sp = r.uniform(.03, .11, n) * r.choice([-1, 1], n); s.sh = r.uniform(.45, 1.0, (n, 3)); s.n = n; s.o = np.zeros((n * 3, 10), 'f4'); s.o[:, 6] = MI['shard']; s.o[:, 7] = np.repeat(r.uniform(0, .999, n), 3); s.out = None; s.grow = 1.; s.f = 0.; s.d0 = None; s.eye = None
    def explode(s, seed=2): r = np.random.default_rng(seed); s.d0 = nrm(r.normal(size=(s.n, 3)) + [0, .35, 0]); s.k0 = r.uniform(.35, 1.25, s.n); return s
    def set(s, f, out_=None, grow=1.): s.f, s.out, s.grow = f, out_, grow
    def mesh(s):
        f = s.f; sp_ = s.hi - s.lo; p = s.p + s.v * f + .05 * np.sin(f * .11 + s.ph[:, :3]) * [1, 1, 1.4]; q = np.mod(p - s.lo, sp_) / sp_; p = s.lo + q * sp_; ed = np.clip(np.minimum(q, 1 - q).min(1) / .06, 0, 1)          # shrink to nothing at the edge of the box: no popping
        if s.eye is not None:                                                         # a piece that would shoot past the lens (seen in one picture only: a flash) shrinks away before it gets there
            a_, b_, fp, sh = s.eye; d_ = np.linalg.norm(p - (a_ + b_) / 2, axis=1) + 1e-6; k_ = np.clip((np.linalg.norm(b_ - a_) / sh / d_ * fp - 160.) / 220., 0, 1); ed = ed * (1 - k_ * k_ * (3 - 2 * k_)) * np.minimum(1., 90. / (s.sz * fp / d_ + 1e-6))
        if s.out is not None: c, d, k = s.out; p = np.array(c) + s.d0 * (.10 + d * s.k0[:, None] * k); ed = 1.
        a = s.ph[:, 3] + s.sp * f; u = nrm(np.cross(s.ax, [.3, .5, .81])); w = np.cross(s.ax, u); V = []
        for i in range(3): t = 2 * np.pi * i / 3; d = u * math.cos(t) + w * math.sin(t); d = d * np.cos(a)[:, None] + np.cross(s.ax, d) * np.sin(a)[:, None]; V.append(p + d[:, [1, 2, 0]] * (s.sz * s.sh[:, i] * s.grow * ed)[:, None])
        V = np.stack(V, 1); n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; s.o[:, :3] = V.reshape(-1, 3); s.o[:, 3:6] = np.repeat(n, 3, 0); return s.o
class BirdGeo:
    def __init__(s, n, c, spread, seed=1): s.a = (n, c, spread, seed); s.f = 0.
    def set(s, f): s.f = f
    def mesh(s):
        n, c, spread, seed = s.a; f = s.f; rng = np.random.default_rng(seed); V, F = [], []
        for i in range(n):
            p = np.array(c) + rng.uniform(-1, 1, 3) * spread + np.array([-.09, -.02, .01]) * f * rng.uniform(.7, 1.3); z = rng.uniform(1.0, 1.7); a = math.sin(f * .45 + i * 1.7) * .6; k = len(V)
            for sg in (-1, 1): V += [p, p + z * np.array([sg * .55, .12, .30 * a + .12]), p + z * np.array([sg * 1.15, .30, .42 * a - .1 * abs(a)]), p + z * np.array([sg * .45, .34, .16 * a])]; F += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3)]; k += 4
        return soup(np.array(V), F, MI['bird'])
def lattice(seed=1, n=64):
    """tiling 3D value noise for the paint texture"""
    r = np.random.default_rng(seed); o = np.zeros((n, n, n), 'f4'); a = 1.
    for c in (8, 16, 32):
        g = r.random((c, c, c)).astype('f4'); t = np.arange(n) * c / n; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % c
        g = g[i] * (1 - f[:, None, None]) + g[j] * f[:, None, None]; g = g[:, i] * (1 - f[None, :, None]) + g[:, j] * f[None, :, None]; g = g[:, :, i] * (1 - f) + g[:, :, j] * f; o += a * g; a *= .5
    o = (o - o.min()) / (o.max() - o.min()); return (o * 255).astype('u1')
def skymap(w=1024, h=512, seed=7):
    """cut-paper cells + streaks over the whole sky, indexed by direction (equirectangular)"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); az = (np.arange(w) + .5) / w * 2 * np.pi; el = ((np.arange(h) + .5) / h - .5) * np.pi; A, E = np.meshgrid(az, el); D = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1); q = nrm(r.normal(size=(620, 3))); _, k = cKDTree(q).query(D.reshape(-1, 3)); c = r.uniform(0, 1, 620)[k].reshape(h, w); Z = lattice(9, 64).astype('f4') / 255; P = (D * [1.1, 1.1, 5.5]) * 9.
    from scipy.ndimage import map_coordinates; n = map_coordinates(Z, [np.mod(P[..., i], 64) for i in range(3)], order=1, mode='grid-wrap'); return np.stack([c, n], -1).astype('f4')
class CoreGeo:
    """small glowing pebble"""
    def __init__(s): v, f = blob(np.random.default_rng(1), 1., 1); s.v = soup(v, f, MI['core']); s.c, s.r = np.zeros(3), .001
    def set(s, c, r): s.c, s.r = np.array(c, float), r
    def mesh(s): o = s.v.copy(); o[:, :3] = o[:, :3] * s.r + s.c; return o
class MiniSun:
    """the little sun that floats over his hand"""
    def __init__(s, R, face, A): s.g, s.A, s.a = SunGeo((0, 0, 0), R, face), A, (0., 0.)
    def set(s, c, f, burst=0.): s.g.C = np.array(c, float); s.a = (f, burst)
    def mesh(s): return s.g.build(s.A.bands(s.a[0]), s.a[0] * .03, s.a[1])

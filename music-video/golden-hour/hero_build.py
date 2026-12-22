"""Build every hero part in rest pose -> hero.pkl"""
import sys; sys.path.insert(0, '.')
import bpy, numpy as np, pickle, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from poser import *; from garment import *
r = Rig('hero_base.npz'); co, F, fs, W, I = r.co, r.F, r.fs, r.W, r.i; NB = len(r.names); parts = {}
cen = np.array([co[list(f)].mean(0) for f in F]); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
def add(n, v, F, w, mat, **k): parts[n] = dict(v=np.asarray(v, float), F=F, w=w, mat=mat, **k); print(f'{n:12s} v{len(v):6d} f{len(F):6d}')
def one(n, b): w = np.zeros((n, NB), 'f'); w[:, I[b]] = 1; return w
bvh = BVHTree.FromPolygons([tuple(p) for p in co], F)
def ray(o, d): h = bvh.ray_cast(Vector(o), Vector(d)); return None if h[0] is None else np.array(h[0])
# ---------------------------------------------------------------- skin (only what clothes leave visible) + eyes
vis = ((fs == 6) & (cen[:, 2] > 1.492)) | np.isin(fs, [27, 28, 37, 44, 45, 46, 47, 48, 49, 273, 359] + list(range(272, 287))) | ((fs == 262) & (cen[:, 2] < 1.03))
mc_ = co[[i for i in range(len(co)) if (co[i, 0] > 0)]]; lip = np.array(sorted({i for q, s in zip(F, fs) if s in (47, 48) for i in q})); lc = co[lip][np.argmax(co[lip][:, 0])]
def face(p):
    q = p.copy(); ax = np.abs(q[:, 0]); d = np.stack([ax - lc[0], q[:, 1] - lc[1], q[:, 2] - lc[2]], 1); k = np.exp(-(np.linalg.norm(d * [1, .7, 1.15], axis=1) / .021) ** 2); left = np.where(q[:, 0] > 0, 1.0, .62); q[:, 2] += .0085 * k * left; q[:, 0] += np.sign(q[:, 0]) * .0050 * k; q[:, 1] += .0030 * k
    j = np.exp(-((q[:, 2] - 1.555) / .040) ** 2) * ss(-q[:, 1], -.04, .06); q[:, 0] *= 1 - .055 * j; nz = np.exp(-((q[:, 2] - 1.648) / .020) ** 2) * ss(-q[:, 1], .135, .160) * (ax < .05); q[:, 0] *= 1 - .13 * nz; n6 = np.exp(-((q[:, 2] - 1.50) / .045) ** 2); q[:, 0] *= 1 - .05 * n6; return q
co = face(co)
v, f, u = sub(co, F, vis); v[:, 1] += 0; add('skin', v, f, W[u], 'skin', mush=8, sub=1, attr=np.isin(np.arange(len(co)), sorted({i for q, s in zip(F, fs) if s in (47, 48) for i in q}))[u].astype('f'))
for s in 'LR':
    v, f = r.eye[s]; c = v.mean(0); rel = np.array([v[list(q)].mean(0) - c for q in f]); a = np.degrees(np.arccos(np.clip(-rel[:, 1] / np.linalg.norm(rel, axis=1), -1, 1))); add('eye.' + s, v, f, one(len(v), 'head'), ['eyeW', 'iris', 'pupil'], mi=np.where(a < 11, 2, np.where(a < 25, 1, 0)))
# ---------------------------------------------------------------- jacket
def garment(sel, it, amount, levels=1, post=None, flat=None):
    v, f, u = sub(np.hstack([co, W]), F, sel); tag = [int(t) for t, k in zip(fs, sel) if k]; w = v[:, 3:]; v = v[:, :3]
    for lp in loops(f):
        if flat and flat(v[lp].mean(0)): v[lp, 2] = v[lp, 2].mean()
    v = smooth(v, f, it); N = normals(v, f); v = v + N * amount(v)[:, None]; v = smooth(v, f, 6)
    for _ in range(levels): q, f, tag = subdiv(np.hstack([v, w]), f, tag); v, w = q[:, :3], q[:, 3:]; v = smooth(v, f, 3)
    if post is not None: v = v + normals(v, f) * post(v)[:, None]; v = smooth(v, f, 1)
    return v, f, w / w.sum(1, keepdims=True), np.array(tag)
HEM = .965; el = r.h[I['forearm.L']]; sh = r.h[I['uparm.L']]; wr = r.h[I['hand.L']]
def armt(v):
    """param along the arm (0 shoulder, 1 elbow, 2 wrist) and mask"""
    p = v * np.array([1, 1, 1.]); p = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); a = np.clip(((p - sh) @ (el - sh)) / ((el - sh) @ (el - sh)), 0, 1); b = np.clip(((p - el) @ (wr - el)) / ((wr - el) @ (wr - el)), 0, 1.1); return a + b, p
def jam(v): t, p = armt(v); arm = ss(np.abs(v[:, 0]), .165, .215); return (1 - arm) * (.028 + .024 * g(v[:, 2], HEM + .055, .055) + .020 * g(v[:, 2], 1.13, .09) + .004 * ss(v[:, 2], 1.2, 1.35)) + arm * (.024 + .013 * g(t, 1.78, .16) + .004 * g(t, 1.0, .2))
def jfold(v):
    t, p = armt(v); arm = ss(np.abs(v[:, 0]), .165, .215); sd = np.sign(v[:, 0]) * 7.3
    ax = sh + (el - sh) * np.clip(t, 0, 1)[:, None] + (wr - el) * np.clip(t - 1, 0, 1.1)[:, None]; q = nrm(p - ax); n = vnoise(np.stack([t * 9.5 + q[:, 1] * 1.3 + sd, q[:, 0] * .8 + 9, q[:, 1] * .8 + 4], 1) + 20, 3); m = vnoise(np.stack([t * 21 + q[:, 1] * 2 + sd, q[:, 0] * 1.3 + 9, q[:, 1] * 1.3 + 4], 1) + 30, 5)
    slv = (1 - 2 * np.abs(n)) * (.0088 * (.35 + g(t, 1.02, .28) + g(t, 1.8, .22))) + (1 - 2 * np.abs(m)) * .0022
    x, y, z = v.T; th = np.arctan2(x, -y); pl = vnoise(np.stack([th * 5.5 + 9, z * 5 + 9, 0 * z + 2], 1), 8); dg = vnoise(np.stack([x * 13 + z * 9 + 20, y * 9 + 20, z * 15 - np.abs(x) * 9 + 20], 1), 9)
    bod = (1 - 2 * np.abs(pl)) * .0110 * ss(z, HEM + .30, HEM + .02) + (1 - 2 * np.abs(dg)) * .0080 * ss(z, HEM, HEM + .15); return arm * slv + (1 - arm) * bod
sel = np.isin(fs, [259, 260, 263, 262]) | ((fs == 258) & (cen[:, 2] > HEM)); v, f, w, tag = garment(sel, 34, jam, 1, jfold, flat=lambda c: abs(c[0]) < .05 and c[2] < 1.1)
def pull(v, f, key, amt, reach):                                                                 # tuck an open edge inwards so the ribbing grips it
    for lp in loops(f):
        c = v[lp].mean(0)
        if key(c): d = np.min(np.linalg.norm(v[:, None] - v[lp][None, ::3], axis=2), 1); k = np.clip(1 - d / reach, 0, 1) ** 2; ax = nrm(np.linalg.svd(v[lp] - c)[2][2]); q = v - c; rad = q - ax * (q @ ax)[:, None]; v = v - rad * (k * amt)[:, None]
    return v
v = pull(v, f, lambda c: abs(c[0]) < .05 and c[2] < 1.1, .07, .04); v = pull(v, f, lambda c: abs(c[0]) > .2, .30, .035)
slv = np.isin(tag, [260, 263, 262]); t, _ = armt(v); uv = np.stack([v[:, 0], v[:, 2]], 1); back = ss(normals(v, f)[:, 1], .05, .3)
J = (v, f, w); add('jacket', v, f, w, ['jbody', 'sleeve'], mi=slv.astype(int), mush=10, sub=1, uv=uv, attr=back, attr2=t)
jt = cKDTree(v); jw = lambda q: (lambda d, k: (lambda a: np.einsum('nk,nkb->nb', a / a.sum(1, keepdims=True), w[k]))(1 / (d + 1e-4)))(*jt.query(q, 6)); jb = BVHTree.FromPolygons([tuple(p) for p in v], f)
L = {}
for lp in loops(f): c = v[lp].mean(0); L['neck' if c[2] > 1.4 else 'hem' if abs(c[0]) < .05 else ('cuffL' if c[0] > 0 else 'cuffR')] = v[lp]
P = L['hem']; a, b = ring(P, (0, 0, -1), [(-.012, -.014), (.004, -.004), (.008, .012), (.0075, .032), (.005, .050), (-.002, .058), (-.016, .054)], 180, 60, .0018); add('hem', a, b, jw(a), 'rib', mush=6, uv=np.stack([np.zeros(len(a)), np.repeat(np.linspace(0, 1, 7), 180)], 1))
for s in 'LR':
    k = 'cuff' + s; ax = r.t[I['forearm.' + s]] - r.h[I['forearm.' + s]]; a, b = ring(L[k], ax, [(-.006, -.010), (.003, -.002), (.0055, .010), (.0045, .026), (.002, .040), (-.004, .046), (-.012, .042)], 96, 32, .0013); add(k, a, b, jw(a), 'rib', mush=4, uv=np.stack([np.zeros(len(a)), np.repeat(np.linspace(0, 1, 7), 96)], 1))
P = resample(L['neck'], 120); c = P.mean(0); a, b = ring(P, (0, -.22, 1), [(.004, -.014), (.004, .0), (-.004, .016), (-.010, .034), (-.012, .048), (-.018, .052), (-.024, .046)], 120, 40, .0014, sm=6); a = a + nrm(np.stack([a[:, 0], a[:, 1] - a[:, 1].mean(), 0 * a[:, 0]], 1)) * .0045; a[:, 1] += .004 * ss(a[:, 1], .0, .06); fr = ss(-a[:, 1], .02, .10); lvl = np.repeat(np.arange(7), 120) / 6; a[:, 2] -= fr * .020 * lvl; a[:, 1] -= fr * .006 * lvl; add('collar', a, b, jw(a), 'rib', mush=4, uv=np.stack([np.zeros(len(a)), np.repeat(np.linspace(0, 1, 7), 120)], 1))
jr = lambda x, z, y=-1: (lambda h: None if h[0] is None else np.array(h[0]))(jb.ray_cast(Vector((x, y, z)), Vector((0, -y, 0))))
def strip(pts, wd, th, up): return tube(np.array(pts), wd, 8, th / wd, up)
Z = [q for q in (jr(0, z) for z in np.linspace(HEM + .005, 1.432, 40)) if q is not None]; Z = smooth(np.array(Z), [(i, i + 1, i) for i in range(len(Z) - 1)], 2) if False else np.array(Z); a, b = strip(Z + [0, -.0015, 0], .0065, .0032, (1, 0, 0)); add('zip', a, b, jw(a), 'zip')
wl = []
for s in (1, -1): q = np.array([jr(s * (.080 + .034 * t), 1.055 + .10 * t) for t in np.linspace(0, 1, 12)]); wl.append(strip(q + [0, -.001, 0], .0075, .0035, (s * -.9, 0, .3)))
a, b = merge(*wl); add('welt', a, b, jw(a), 'rib2')
# ---------------------------------------------------------------- joggers
KN = r.h[I['shin.L']][2]
def pam(v): z = v[:, 2]; return .006 + .022 * ss(z, .93, .80) + .007 * g(z, KN, .10) + .012 * g(z, .27, .07) - .004 * ss(z, .95, 1.03)
def pfold(v):
    x, y, z = v.T; sd = np.sign(x); lx = np.abs(x) - .085; th = np.arctan2(lx, -y); n = vnoise(np.stack([z * 17 + np.sin(th) * .9 + sd * 5 + 20, np.cos(th) * .9 + 9, np.sin(th) * .9 + 9], 1), 13); m = vnoise(np.stack([z * 34 + np.sin(th + 1) * 1.4 + sd * 5 + 20, np.cos(th) * 1.2 + 9, np.sin(th) * 1.2 + 9], 1), 15)
    return (1 - 2 * np.abs(n)) * .0068 * (.35 + g(z, KN, .13) + 1.1 * g(z, .26, .10) + .5 * g(z, .82, .08)) + (1 - 2 * np.abs(m)) * .0018
sel = ((fs == 258) & (cen[:, 2] < 1.03)) | (fs == 256) | ((fs == 257) & (cen[:, 2] > .195)); v, f, w, tag = garment(sel, 14, pam, 1, pfold, flat=lambda c: True); v = pull(v, f, lambda c: c[2] < .4, .22, .04)
th = np.arctan2(np.abs(v[:, 0]) - .085, -v[:, 1]); add('pants', v, f, w, 'pants', mush=10, sub=1, uv=np.stack([np.abs((th - 1.62 + np.pi) % (2 * np.pi) - np.pi), v[:, 2]], 1)); pt = cKDTree(v); pw = lambda q: w[pt.query(q)[1]]
for lp in loops(f):
    c = v[lp].mean(0)
    if c[2] < .4: a, b = ring(v[lp], (0, 0, -1), [(-.008, -.01), (.002, -.002), (.004, .010), (.003, .024), (-.003, .036), (-.012, .034)], 96, 32, .0012); add('pcuff.' + ('L' if c[0] > 0 else 'R'), a, b, pw(a), 'pcuff', mush=3)
# ---------------------------------------------------------------- high-top sneakers (SDF)
an, ball = r.h[I['foot.L']], r.h[I['toe.L']]; yaw = math.atan2(ball[0] - an[0], -(ball[1] - an[1])) * .85; O = np.array([an[0], an[1], 0]); cy, sy = math.cos(yaw), math.sin(yaw); T = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
spring = lambda y: .022 * np.clip((-y - .125) / .075, 0, 2) ** 2
def warpz(p): q = p.copy(); q[..., 2] = q[..., 2] - spring(p[..., 1]); return q
def upper(p, e=0.):
    p = warpz(p); d = ellip(p, (.002, -.130, .040), (.051, .072, .043)); d = smin(d, ellip(p, (0, -.055, .052), (.044, .085, .054)), .04); d = smin(d, capsule(p, (0, .034, .045), (0, .030, .090), .043, .041), .04); d = smin(d, capsule(p, (0, .018, .090), (0, .006, .168), .043, .047), .05); return d - e
def shoe_upper(p): d = upper(p); q = warpz(p); hole = capsule(q, (0, .010, .115), (0, .0, .30), .035, .040); top = q[..., 2] - (.166 + .10 * (p[..., 1] - .01)); return np.maximum(np.maximum(np.maximum(d, -hole), top), .012 - q[..., 2])
def outline(p, e): x, y = p[..., 0], p[..., 1]; c = lambda cx, c_y, R: np.hypot(x - cx, y - c_y) - R; d = smin(c(0, .036, .043), c(.002, -.05, .038), .06); d = smin(d, c(.006, -.118, .050), .06); d = smin(d, c(0, -.150, .046), .04); return d - e
def sole(p): q = warpz(p); d2 = outline(p, .0075 + .004 * np.clip((.036 - q[..., 2]) / .036, 0, 1)); h = np.abs(q[..., 2] - .018) - .018; w = np.stack([d2 + .007, h + .007], -1); return np.minimum(np.max(w, -1), 0) + np.linalg.norm(np.maximum(w, 0), axis=-1) - .007
def panel(e, reg): return lambda p: np.maximum(np.maximum(upper(p, e), -upper(p, e - .006)), reg(warpz(p)))
toe = panel(.0028, lambda q: np.maximum(np.maximum(q[..., 1] + .148 - .25 * (q[..., 2] - .03), .02 - q[..., 2]), q[..., 2] - .2)); heel = panel(.003, lambda q: np.maximum(np.maximum(.040 - q[..., 1] + .20 * (q[..., 2] - .05), .02 - q[..., 2]), q[..., 2] - .150))
ray3 = lambda q, a: np.abs((q[..., 1] + .052) * math.cos(a) + (q[..., 2] - .052) * math.sin(a))                                   # side flash: sun-ray wedges
flash = panel(.0026, lambda q: np.maximum(np.minimum.reduce([np.maximum(ray3(q, a) - .0065 * np.clip(1 - np.hypot(q[..., 1] + .052, q[..., 2] - .052) / .055, 0, 1), -((q[..., 2] - .046) * math.cos(a) - (q[..., 1] + .052) * math.sin(a))) for a in (-.9, -.45, 0, .45, .9)]), .034 - np.abs(q[..., 0])))
tongue = lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[..., 0]) - .019, np.abs(upper(p, .0055)) - .0050), np.maximum(np.maximum(.108 - q[..., 2], q[..., 2] - .172 + 9 * q[..., 0] ** 2), q[..., 1] + .020)))(warpz(p))
strap = panel(.004, lambda q: np.maximum(np.abs(q[..., 2] - .128 - .18 * (q[..., 1])) - .011, -.2 - q[..., 1])); lo, hi = (-.075, -.215, -.006), (.075, .10, .195)
lac = lambda p: np.minimum.reduce([capsule(warpz(p), (-.026, y + .004, 0), (.026, y - .004, 0), .0048) * 0 + np.maximum(np.maximum(np.abs(upper(p, .0045)) - .0040, np.abs(warpz(p)[..., 1] - y - .10 * warpz(p)[..., 0]) - .0052), np.maximum(np.maximum(np.abs(p[..., 0]) - .025, .045 - warpz(p)[..., 2]), warpz(p)[..., 2] - .118)) for y in (-.094, -.077, -.060, -.043)])
for nm, fn, h in (('sole', sole, .0036), ('upper', shoe_upper, .0036), ('toecap', toe, .0028), ('heelcap', heel, .0028), ('flash', flash, .0024), ('strap', strap, .0028), ('tongue', tongue, .0028), ('laces', lac, .0024)):
    v, f = mc(fn, lo, hi, h); v = smooth(v, f, 3 if nm in ('sole', 'upper') else 1, .5, .4); q = v @ T.T + O
    for s, m in (('L', 1), ('R', -1)):
        a = q * np.array([m, 1, 1]); w = np.zeros((len(a), NB), 'f'); tb = ss(-v[:, 1], .085, .125); sk = ss(v[:, 2], .125, .17) * .35; w[:, I['toe.' + s]] = tb; w[:, I['shin.' + s]] = sk * (1 - tb); w[:, I['foot.' + s]] = 1 - tb - sk * (1 - tb)
        add(f'{nm}.{s}', a, f if m == 1 else [t[::-1] for t in f], w, 'sh_' + nm, uv=np.stack([v[:, 1], v[:, 2]], 1))
for s in 'LR': sg = 1 if s == 'L' else -1; a, b = tube(np.array([[sg * (an[0]), an[1] + .004, z] for z in np.linspace(.12, .21, 6)]), .036, 24); add('sock.' + s, a, b, one(len(a), 'shin.' + s), 'sock')
# ---------------------------------------------------------------- headphones, shades, brows  (rigid on head)
e = np.array(sorted({i for q, s in zip(F, fs) if s == 29 for i in q})); e = co[e]; e = e[e[:, 0] > 0]; ec = e.mean(0); ztop = co[:, 2].max(); X0 = .100; yc, zc = ec[1] - .002, ec[2] + .004; print('ear', ec, 'top', ztop)
sh_, pad, rg, dk = [], [], [], []
for s in (1, -1):
    ax = nrm(np.array([s, -.10, .05])); c = np.array([s * X0, yc, zc]); pad.append(torus(c + ax * .012, ax, .040, .0165, 56, 14, .95)); sh_.append(lathe(c, ax, [(.030, .016), (.052, .018), (.0575, .026), (.0585, .036), (.0555, .046), (.050, .0515), (.0455, .0525), (.0440, .0500)], 72))
    rg.append(lathe(c, ax, [(.0440, .0500), (.0432, .0535), (.0385, .0535), (.0375, .0500)], 72)); dk.append(lathe(c, ax, [(.0375, .0500), (.0365, .0530), (.0300, .0545), (.0150, .0555), (.0, .0558)], 72))
    y1 = c + ax * .034; sh_.append(tube(np.array([y1 + [0, 0, .030], y1 + [0, 0, .060], y1 + [-s * .003, 0, .080]]), [.012, .0095, .0085], 16, .55, (s, 0, 0)))
bz = zc + .055; Hh = ztop + .036 - bz; th = np.linspace(-.06, np.pi + .06, 48); xb = X0 + .033
band = np.stack([xb * np.cos(th) * (1 + .03 * np.sin(th)), np.full(48, yc) + .004 * np.sin(th), bz + Hh * np.sin(th) ** .92 if False else bz + Hh * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .9], 1); a = tube(band, .0165, 16, .30, (1, 0, 0)); pb = band[6:-6].copy(); pb[:, 2] -= .0075; pb[:, 0] *= .965; dk.append(tube(pb, .0150, 16, .42, (1, 0, 0))); sh_.append(a)
for n, p, m in (('hp_shell', sh_, 'hp_shell'), ('hp_pad', pad, 'hp_pad'), ('hp_ring', rg, 'hp_ring'), ('hp_dark', dk, 'hp_dark')): a, b = merge(*p); add(n, a, b, one(len(a), 'head'), m)
ex, ey, ez = r.eye['L'][0].mean(0); br = ray((0, -1, ez + .004), (0, 1, 0)); print('eye', ex, ey, ez, 'bridge', br); yl = br[1] - .0035; fr, ln = [], []
def lens_outline(s, k=1.):
    P = np.array([(-.030, .013), (-.020, .0235), (.018, .0245), (.034, .012), (.030, -.012), (.013, -.026), (-.013, -.026), (-.028, -.011)]); Q = np.vstack([P, P[:1]]); D = []
    for i in range(8):
        for t in np.linspace(0, 1, 12, endpoint=False): D.append(Q[i] * (1 - t) + Q[i + 1] * t)
    D = np.array(D)
    for _ in range(9): D = (D + np.roll(D, 1, 0) + np.roll(D, -1, 0)) / 3
    D = D * k; x = s * (ex + .0005 + D[:, 0]); y = yl + .55 * np.clip(np.abs(x) - .012, 0, 1) ** 1.35 * 1.7 - .0; return np.stack([x, y, ez - .001 + D[:, 1]], 1)
for s in (1, -1):
    o = lens_outline(s); fr.append(tube(np.vstack([o, o[:2]]), .0030, 10, 1., (0, -1, 0), cap=False)); V = []; G = []; m = len(o); c = o.mean(0)
    for k, t in enumerate((1, .8, .6, .4, .2)): q = c + (o - c) * t; q[:, 1] -= .0045 * (1 - t * t); V.append(q)
    V = np.vstack(V + [c[None] - [0, .0045, 0]])
    for k in range(4):
        for i in range(m): j = (i + 1) % m; G.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i))
    for i in range(m): G.append((4 * m + i, 4 * m + (i + 1) % m, 5 * m))
    if normals(V, G)[5 * m, 1] > 0: G = [q[::-1] for q in G]
    ln.append((V, G)); out = o[np.argmax(np.abs(o[:, 0]))]; fr.append(tube(np.array([out + [0, 0, .006], out + [s * .004, .012, .006], [s * (X0 + .000), -.045, ez + .006], [s * (X0 + .002), -.01, ez + .004]]), .0030, 8, 1.6, (1, 0, 0)))
xi = lens_outline(1)[:, 0].min(); fr.append(tube(np.array([[-xi, yl, ez + .006], [-xi * .5, yl - .003, ez + .0095], [0, yl - .004, ez + .0105], [xi * .5, yl - .003, ez + .0095], [xi, yl, ez + .006]]), .0028, 10, 1., (0, -1, 0)))
a, b = merge(*fr); add('frame', a, b, one(len(a), 'head'), 'frame'); a, b = merge(*ln); add('lens', a, b, one(len(a), 'head'), 'lens', uv=np.stack([a[:, 0], a[:, 2]], 1))
bw = []
for s in (1, -1):
    q = []
    for t in np.linspace(0, 1, 14): p = ray((s * (.017 + .056 * t), -1, ez + (.0385 if s > 0 else .0350) + .0095 * math.sin(t * 2.5) - .0055 * t), (0, 1, 0)); q.append(p + [0, -.001, 0])
    bw.append(tube(np.array(q), .0062 * np.sin(np.linspace(.55, 2.95, 14)) ** .7 + .0008, 10, .45, (0, -1, 0)))
a, b = merge(*bw); add('brows', a, b, one(len(a), 'head'), 'hair_dark')
# ---------------------------------------------------------------- hair: faded cap + swept clumps (clumps are re-evaluated per frame for wind)
hv = np.array(sorted({i for q, s in zip(F, fs) if s == 44 for i in q})); N = normals(co, F)
def hairline(p):
    x, y, z = p.T; ax = np.abs(x); front = z - (ztop - .072 + .10 * np.clip(ax - .045, 0, 1)); side = z - (zc + .040); back = z - (zc - .030); w = ss(y, -.055, -.02); w2 = ss(y, .03, .055); return (front * (1 - w) + side * w) * (1 - w2) + back * w2
hl = hairline(co); v, f, u = sub(co, F, fs == 44)
for _ in range(2): v, f, _t = subdiv(v, f)
v = smooth(v, f, 2); n_ = normals(v, f); hq = hairline(v); fc = np.array([hq[list(q)].mean() for q in f]); v = v + n_ * (.0014 + .0060 * ss(hq, 0, .03))[:, None]; v, f, u = sub(v, f, fc > 0)
for _ in range(6):
    for lp in loops(f): v[lp] = (v[lp] + np.roll(v[lp], 1, 0) + np.roll(v[lp], -1, 0)) / 3
add('cap', v, f, one(len(v), 'head'), 'cap')
rng = np.random.default_rng(5); cand = [i for i in hv if hl[i] > .008 and N[i, 2] > .30 and co[i, 2] > ztop - .070]; rng.shuffle(cand); root = []
for i in cand:
    if all(np.linalg.norm(co[i] - co[j]) > .0180 for j in root) and abs(co[i, 1] - yc) > .006: root.append(i)
root = np.array(root); p = co[root]; n = N[root]; k = len(root); fr_ = ss(-p[:, 1], -.02, .075)[:, None]; print('clumps', k)
flow = fr_ * np.array([.42, -.10, .95]) + (1 - fr_) * np.array([.18, .85, .35]); loose = (fr_[:, 0] > .72) & (rng.uniform(0, 1, k) < .30); d = nrm(.60 * n + .85 * flow + rng.normal(0, .15, (k, 3))); d[loose] = nrm(d[loose] * .8 + np.array([.35, -.75, .15])); Ln = (.086 + .074 * fr_[:, 0] + .016 * (1 - fr_[:, 0])) * rng.uniform(.62, 1.22, k); bend = nrm(fr_ * np.array([.75, .75, -.35]) + (1 - fr_) * np.array([.25, .75, -.75]) + rng.normal(0, .20, (k, 3))); bend[loose] = nrm(np.array([.55, -.25, -.95]) + rng.normal(0, .15, (int(loose.sum()), 3)))
wd = rng.uniform(.0160, .0265, k) * (1 + .15 * fr_[:, 0]); parts['_hair'] = dict(root=p - n * .004, dir=d, L=Ln, bend=bend, wd=wd, ph=rng.uniform(0, 6.28, k), nrm=n, wob=rng.uniform(.4, 1.1, k))
pickle.dump(parts, open('hero.pkl', 'wb')); print('total verts', sum(len(q['v']) for q in parts.values() if 'v' in q))

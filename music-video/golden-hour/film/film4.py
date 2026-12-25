"""Fourth part, the big tricks: the sun breaks, the town folds over, time stops, the shadow crew, close-ups of the dance"""
from film3 import *; import film3 as F3
# ---------------------------------------------------------------- the glass sun comes apart
class SunBreak(SunGeo):
    """same sun; e = how far the panes have flown (0 = whole)"""
    def __init__(s, *a, seed=9, **k): super().__init__(*a, **k); s.e = 0.; s.g = None; s.seed = seed
    def build(s, band, spin, burst=0.):
        o = super().build(band, spin, burst)
        if s.e <= 1e-4: return o
        o = o.copy(); q = o[:, 8:10].reshape(-1, 3, 2); m = o[:, 6].reshape(-1, 3)[:, 0]; new = np.r_[True, (np.abs(q[1:, 0] - q[:-1, 0]).sum(1) > 1e-7) | (m[1:] != m[:-1])]; pid = np.cumsum(new) - 1; n = pid[-1] + 1; c = np.stack([np.bincount(pid, q[..., i].mean(1), n) for i in (0, 1)], 1) / np.bincount(pid)[:, None]; ld = m[np.flatnonzero(new)] == MI['lead']
        if s.g is None:
            i = np.flatnonzero(~ld); d = ((c[:, None] - c[None, i]) ** 2).sum(-1); s.own = np.where(ld, i[d.argmin(1)], np.arange(n)); r = np.random.default_rng(s.seed); s.g = dict(v=r.normal(0, 1, (n, 2)), z=r.uniform(0, 1, n) ** 1.4, ax=nrm(r.normal(size=(n, 3))), w=r.uniform(.5, 2.2, n) * r.choice([-1, 1], n), k=r.uniform(.55, 1.35, n))
        g, ow = s.g, s.own; e = s.e; cc = c[ow]; k = g['k'][ow][:, None]; rad = np.hypot(*cc.T)[:, None]; mv = cc * e * .85 * k + g['v'][ow] * .10 * e; dz = g['z'][ow] * 2.1 * e; an = g['w'][ow] * e * .9; ax = g['ax'][ow]; P = np.concatenate([o[:, 8:10], ((o[:, :3] - s.C) @ s.frame()[2] / s.R)[:, None]], 1).reshape(-1, 3, 3); C3 = np.concatenate([cc, np.zeros((n, 1))], 1)[pid][:, None]; d = P - C3; A = ax[pid][:, None]; ca, sa = np.cos(an)[pid][:, None, None], np.sin(an)[pid][:, None, None]; d = d * ca + np.cross(np.broadcast_to(A, d.shape), d) * sa + A * (d * A).sum(-1, keepdims=True) * (1 - ca); P = C3 + d; P[..., :2] += mv[pid][:, None]; P[..., 2] += dz[pid][:, None]; sx, sy, f = s.frame(); P = P.reshape(-1, 3); o[:, :3] = s.C + (sx * P[:, :1] + sy * P[:, 1:2] + f * P[:, 2:]) * s.R; return o
BRK = dict(p=(0, .06, .16, .30, .48, .70, 1.), c=('#ffc27a', '#f47a56', '#c8446a', '#86308a', '#4e2c8c', '#2c2272', '#17174e'), g=1., a0='#a0547a', a1='#5a5ad0', fw='#f0705a', fc='#5a2f8a', rayc='#ffa040', blo='#ff9a3e')
def daybreak(E, A):
    """in the boat: the sun breaks into its panes and they hang in the air"""
    S = Scene(E, A, **{**SEAK, **dict(sunC=(0, -430, 66), sunR=96, key=5.0, amb=1.05, rays=.8, flare=.6, hx=1.12, shn=3.2)}); S.sun = SunBreak(S.sunC, 96.); S.fill((-.3, -1, -.3), 2.3, '#a490ff'); S.fill((.6, -.7, -.2), 1.3, '#ff9a5a'); S.add(clouds(12, (-300, -640, 40), (300, -500, 130), 9, ('#ff9a62', '#f0785a', '#d8586a', '#ffb878'), 1.4), idx=300, cast=False); Bo = S.prop(RigidGeo(boat()), 300); Y0 = -120.; Sh = S.prop(ShardGeo(150, (-9, Y0 - 14, .4), (9, Y0 + 3, 8), (0, 0, .004), size=(.02, .13)), 242)
    def fr(t):
        k = A.kick(t); b = t / 12.; y = Y0 - .02 * t; z = .10 + .05 * math.sin(t * .075); ro = rot((0, 1, 0), math.radians(3.2 * math.sin(t * .06))) @ rot((1, 0, 0), math.radians(2.4 * math.sin(t * .047 + 1.))); Bo.set((0, y, z), ro, 1.12); e = max(0., t - 23.); q = 1 - math.exp(-e / 7.); S.sun.e = .62 * q + .0045 * e; S.sky = mixs(SKYD, BRK, .92 * ease((t - 22) / 9.)); a = ease((t - 21) / 7.); P = blend(listen(b, .5), {**base(0, .05 * (1 - a), -10), **WD, 'wl.L': (.50, -.10, .16 + .10 * a), 'wl.R': (.50, -.10, .16 + .10 * a), 'head': (-18, 0, 0)}, a); S.pose(P, loc=ro @ v3(.0, -.35, -.10) * 1.12 + v3(0, y, z), R=ro, wind=(-.1, .5 + 1.1 * math.exp(-max(t - 24, 0) / 9.) * a, .1), time=t / 24, pulse=.6 + k, ring=4 + 5 * k)
        rp = [(0., y, (t - b0) * .30 + .8, 1.1, .16 * math.exp(-(t - b0) / 30.) * min((t - b0) / 4., 1.)) for b0 in range(-36, 97, 24) if t >= b0] + ([(0., y - 12, e * 1.9, 3.2, .55 * math.exp(-e / 26.) * min(e / 4., 1.))] if e > 0 else []); S.beat(t, burst=.05 * k, ripples=rp, amp=.6); Sh.set(t, grow=.25 + .75 * a); u = t / 48.; S.camera((.95 - .7 * u, y + 5.3 - .5 * u, 1.0 + .25 * u), (.05, y - 20, 4.3 + .5 * u), 23, 3 - 4 * u)
    return S, fr
# ---------------------------------------------------------------- the town rolls up like a sheet of paper
def curl(x, y, h, kap, x0):
    """bend flat ground round an axis that points to the sun: returns place, and the angle of the ground there"""
    ax = np.abs(x); a = np.maximum(ax - x0, 0.); sg = np.sign(x); ph = a * kap; K = np.maximum(kap, 1e-7); bx = np.minimum(ax, x0) + np.sin(ph) / K; bz = (1 - np.cos(ph)) / K; return np.stack([sg * (bx - np.sin(ph) * h), y, bz + np.cos(ph) * h], -1), sg * ph
class LandFold:
    def __init__(s, xm, ylo, x0): v = land().reshape(-1, 3, 10); k = (np.abs(v[..., 0]).max(1) < xm) & (v[..., 1].min(1) > ylo) & (v[..., 1].max(1) < 96); s.v = v[k].reshape(-1, 10).copy(); s.x0 = x0; s.kap = lambda y: np.zeros_like(y); s.o = s.v.copy()
    def mesh(s): v = s.v.astype(float); p, a = curl(v[:, 0], v[:, 1], v[:, 2], s.kap(v[:, 1]), s.x0); n = v[:, 3:6]; c, q = np.cos(a), np.sin(a); s.o[:, :3] = p; s.o[:, 3] = n[:, 0] * c - n[:, 2] * q; s.o[:, 4] = n[:, 1]; s.o[:, 5] = n[:, 0] * q + n[:, 2] * c; return s.o
class Fold:
    """houses, plants and ground of a scene that can be bent; call set(kappa(y), kick(y)) every frame"""
    def __init__(s, S, xm=103., x0=3.5, ylo=-34.):
        s.S, s.x0 = S, x0; S.static.pop(); s.L = S.prop(LandFold(xm, ylo, x0), 290); s.M = []
        for m in S.houses + [q for q in S.static if hasattr(q, 'base')]: b = m.base[np.abs(m.base[:, 3]) < xm - 1.5]; s.M.append((m, b.copy(), m in S.houses))
    def set(s, kap, bounce=None):
        s.L.kap = kap
        for m, b, hs in s.M:
            I = b.copy(); x, y, z = b[:, 3].astype(float), b[:, 7].astype(float), b[:, 11].astype(float); p, a = curl(x, y, z, kap(y), s.x0); R = b[:, :12].reshape(-1, 3, 4)[:, :, :3].astype(float).copy()
            if bounce is not None and hs: k = bounce(x, y, a); R[:, :, 2] *= (1 + .55 * k)[:, None]; R[:, :, :2] *= (1 - .13 * k)[:, None, None]
            c, q = np.cos(a), np.sin(a); O = np.zeros((len(b), 3, 3)); O[:, 0, 0] = c; O[:, 0, 2] = -q; O[:, 1, 1] = 1; O[:, 2, 0] = q; O[:, 2, 2] = c; M = O @ R; J = I[:, :12].reshape(-1, 3, 4); J[:, :, :3] = M; J[:, :, 3] = p; I[:, :12] = J.reshape(-1, 12); m.base = I
        s.S.dirty = True
K1 = math.pi / 100.                                                                  # radius 31.8: the sheet closes over his head
def fold(cam):
    """up: he lifts his arms and the town rolls up over him; fly: through the rolled-up town, every beat a ring of houses jumps"""
    def make(E, A):
        up = cam == 'up'; S = Scene(E, A, sunC=(0, -430, 33 if up else 34), sunR=88 if up else 84, key=5.6, amb=1.25, hill=.13, keep=(lambda x, y: abs(x) > 7 or y < 34 or y > 62) if up else None, sp=5.6, xr=(-102, 102), yr=(-32, 84), rays=.75, haze=.30, fogd=200., hx=1.12, mis=2.1, flare=.30, green=280, shn=3.0); F_ = Fold(S); S.shc = (0, 26, 31); S.shr = 78.; S.panel = .55; S.fill((-.1, -1, -.12), 3.6 if up else 4.2, '#c79aff'); S.fill((.35, -.9, .25), 1.6, '#ff8a5e'); Sh = S.prop(ShardGeo(190, (-10, -4, 14), (10, 64, 42), (0, .05 if up else .22, .01), size=(.04, .16)), 242); Bd = S.prop(BirdGeo(16, (0, 6, 31), (11, 24, 7), 9), 241); z = 17.
        if up: b = B(); r = np.random.default_rng(8); terrace(b, -2.7, 2.7, 43.6, 49.4, z, r, .85); [planter(b, (sx * 2.2, 44.2, z), r, .9) for sx in (-1, 1)]; S.put(b); pos = v3(0, 45.6, z + .02)
        gl = S.glow('#ffb24a')
        def fr(t):
            k = A.kick(t); b_ = t / 12.; S.beat(t, burst=.06 * k); Sh.set(t); Bd.set(t)
            if up:
                u = t / 62.; g = lambda y: ease((t - 2 - np.clip((y + 26) / 100., 0, 1) * 12) / 42.) if np.isscalar(y) else (lambda q: q * q * (3 - 2 * q))(np.clip((t - 2 - np.clip((y + 26) / 100., 0, 1) * 12) / 42., 0, 1)); F_.set(lambda y: K1 * g(np.asarray(y, float)) + 1e-6); a = ease((t - 2) / 38.); UP2 = {**base(0, -.01, -12), **UPR, **UPL, 'wl.R': (.16, -.12, .52), 'wl.L': (.16, -.12, .52), 'head': (-24, 0, 0)}; LO = {**base(0, .05, 6), 'wl.L': (.40, -.16, -.22), 'wl.R': (.40, -.16, -.22), 'el.L': (.5, 1, -.2), 'el.R': (.5, 1, -.2), 'curl.L': .1, 'curl.R': .1, 'handabs.L': ((.5, -.6, .3), (0, -.2, -1)), 'handabs.R': ((-.5, -.6, .3), (0, -.2, -1)), 'head': (6, 0, 0)}; P = keys([(0, LO), (2, LO), (22, {**base(0, .0, -4), **WD}), (42, UP2)], t); S.pose(P, loc=pos, wind=(-.1, .6 + .5 * a, .15), time=t / 24, pulse=.7 + k, ring=4 + 6 * k); S.camera(pos + v3(.9 - .8 * u, 6.6 + 1.2 * u, 3.1 - 1.5 * u), pos + v3(0, -9, .2 + 4.6 * a), 17.5, 4 - 4 * u)
            else:
                u = t / 96.; s3 = lambda q: q * q * (3 - 2 * q); bn = lambda x, y, a: (lambda q: np.where(q < 5., s3(np.clip(q / 5., 0, 1)), 1 - s3(np.clip((q - 5.) / 7., 0, 1))))((t + 6. - (62 - y) * .10) % 12.) * .95; F_.set(lambda y: np.full(np.shape(y), K1), bn); y = 58. - 34. * u; sw = math.sin(t * .055); p = v3(1.5 * math.sin(t * .065), y, 30.2 + 1.2 * math.sin(t * .048 + .6)); P = {**GLIDE, 'hips': (22, 8 * sw, 0), 'chest': (8, 4 * sw, 0), 'head': (-26, 0, -8 * sw), 'wl.L': (.46, .16 + .08 * sw, .12), 'wl.R': (.46, .16 - .08 * sw, .12)}; ro = rot((0, 1, 0), math.radians(-30 * math.cos(t * .065))) @ rot((1, 0, 0), math.radians(26)); S.pose(P, loc=p + v3(0, .4, -.6), R=ro, wind=(-.1 * sw, 1.35, .1), time=t / 24, pulse=.8 + 1.2 * k, ring=6); gl.update(pos=p + v3(0, 1.5, 2.2), e=30.); S.camera((p[0] * .55 + .4 - .8 * u, y + 5.2, 31.2 + .5 * u), (p[0] * .3, y - 30, 30.9), 17.5, -14 + 74 * ease(u))
        return S, fr
    return make
# ---------------------------------------------------------------- time stops in the middle of the jump
def bullet(E, A):
    """the whole party hangs in the air while the camera walks through it"""
    S = Scene(E, A, **{**LIT['night'], **dict(keep=lambda x, y: y < 0 or y > 21., sp=5.6, mis=2.1, hx=1.12, shn=6., ao=.8)}); plaza(S, dj=True); nightlight(S, 1.7, .95); S.panel = .75; S.sun.hide = S.sun.off = True; gl = [S.glow('#ffae4a') for _ in range(4)]; S.fill((.3, 1, -.35), 1.7, '#8a6cff'); S.fill((-.7, .5, -.25), 2.2, '#ff9a5a'); S.nearc = (0, 8.6, TOP + 1); T0 = 6.6
    D = [dict(p=(x, y, TOP + .02), rz=rz, look=k, kind=kd_, off=o, sc=1.) for k, (x, y, rz, kd_, o) in enumerate(((-1.75, 8.9, 6, 2, .03), (1.8, 9.2, -8, 2, -.06), (-3.3, 10.0, 10, 2, .10), (3.5, 10.6, -10, 2, .02), (-.6, 10.9, 0, 2, -.10), (.95, 11.6, -4, 2, .06), (-2.3, 12.0, 6, 3, .0), (-4.6, 8.0, 18, 2, -.03), (4.7, 8.6, -20, 2, .12), (2.6, 12.6, -4, 2, -.05)))]; C = Crowd(S, D); lead = v3(0, 7.3, TOP + .02); Sh = S.prop(ShardGeo(420, (-6, 3, TOP + .3), (6, 14, TOP + 4.6), (.004, .006, .004), size=(.02, .075)), 242); mini = S.prop(MiniSun(.15, (0, -1, 0), A), 243); JP = {**base(0, 0, -10), **UPR, 'wl.R': (.10, -.14, .52), 'wl.L': (.42, .10, .02), 'el.L': (.4, 1, -.3), 'curl.L': .1, 'spread.L': 14, 'head': (-24, 0, 8), 'ankle.L': (.15, .36, .42), 'ankle.R': (-.14, -.10, .40), 'foot.L': (62, 0, 6), 'foot.R': (34, 0, -8), 'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0), 'handabs.R': ((.05, -.2, .98), (0, -.95, -.2)), 'curl.R': .22}
    def fr(t):
        s_ = T0 + .012 * t; S.beat(6.); S.pose(JP, loc=lead + v3(0, 0, .62 + .0006 * t), R=RZ(8), wind=(-.35, .3, .5), time=s_ / 24 + 2., pulse=1.4, ring=8); q = S.joint('mid1.R') + v3(.0, -.04, .20); C.pose(s_, wind=(-.2, .3, .55)); Sh.set(40 + .25 * t); u = ease(t / 52.); a = math.radians(62 - 158 * u); r_ = 3.1 + .5 * math.sin(math.pi * u); c = lead + v3(r_ * math.cos(a), r_ * math.sin(a) + .15, .42 + .55 * u); mini.g.face = c - q; mini.set(q, 6., .5); gl[0].update(pos=q + v3(0, -.1, .1), e=34.); [g.update(pos=v3(x, y, TOP + 3.6), e=e_) for g, (x, y, e_) in zip(gl[1:], ((-4.5, 7, 150), (4.5, 8, 150), (0, 12.5, 200)))]; S.camera(c, lead + v3(0, .05, 1.55 + .12 * u), 20.5, -9 + 13 * u, near=.08)
    return S, fr
# ---------------------------------------------------------------- one man, seven shadows
def crew(E, A):
    """his shadow splits into a whole crew; they all dance the move with him"""
    S = Scene(E, A, town=False, sea=False, sunC=(-150, -430, 190), key=5.6, amb=.92, keyC=(-.26, -1, .34), rays=0., haze=0., shn=6.4, mis=2.2, dot=11., hat=1.1, sky=SKYD); S.sun.hide = True; r = np.random.default_rng(6); b = B(); b.box((0, 2.35, TOP + 3.2), (80, .7, 8.4), 'wallA'); b.box((0, 1.90, TOP + .16), (80, .22, .36), 'trim')
    for i in (-3, -2, 2, 3): x = i * 4.15; z = TOP + 4.0; b.box((x, 1.97, z), (1.15, .12, 1.65), 'cream'); b.box((x, 1.93, z), (.92, .10, 1.42), 'pane' if i % 3 else 'lit'); b.box((x, 1.90, z), (.06, .06, 1.42), 'trim'); [b.box((x + sg * .72, 1.93, z), (.38, .08, 1.5), 'shut') for sg in (-1, 1)]; b.box((x, 1.85, z - .92), (1.3, .34, .10), 'cream')
    [planter(b, (x, 1.5, TOP), r, .9) for x in (-6.4, 6.6)]; terrace(b, -40, 40, -7, 2.0, TOP, r, 1.1, lip=0, win=False); S.put(b); S.fill((.2, 1, -.4), 1.2, '#8f86ff'); S.H.nocast = False; CP = []
    for i in range(6): h = HeroGL(E, E.cpu, None, 0); h.shadow_only = True; S.heroes.append(h); CP.append(h)
    S.nearc = (0, .6, TOP + 1.2)
    def fr(t):
        k = A.kick(t); b_ = t / 12.; u = t / 96.; pos = v3(0, -1.25, TOP + .02); P = catch(b_); S.pose(P, loc=pos, wind=(-.35, .4, .08), time=t / 24, pulse=.7 + 1.4 * k, ring=4 + 6 * k)
        for i, h in enumerate(CP): j = i // 2 + 1; sg = 1 if i % 2 else -1; g = ease((t - 12 * j + 5) / 12.); S.pose(P, hero=h, loc=pos + v3(sg * 1.95 * (j - 1 + g) if g > 0 else 0., .95 + .10 * j, -.10 * g), wind=(-.35, .4, .08), time=t / 24, scale=1. + (.42 + .15 * j) * g)
        S.beat(t); S.camera((.9 - 1.5 * u, -6.6 - 1.5 * ease(t / 40.), TOP + .85 + .3 * u), (.16, 1., TOP + 1.66 + .12 * ease(t / 40.)), 27, -2 + 3 * u)
    return S, fr
def nwall(E, A):
    """night: the crew in front of the wall, a warm light throws their shadows up"""
    S = Scene(E, A, town=False, sea=False, sunC=(-150, -430, 190), key=4.6, amb=.80, keyC=(.16, -1, .10), rays=0., haze=0., shn=7., mis=2.2, dot=11., hat=1.1, sky=NIGHT); S.kcol = lin('#ff9a4a') * 4.4 / math.pi; S.sun.hide = True; r = np.random.default_rng(6); b = B(); b.box((0, 2.35, TOP + 3.2), (80, .7, 8.4), 'wallA'); b.box((0, 1.90, TOP + .16), (80, .22, .36), 'trim'); [planter(b, (x, 1.5, TOP), r, .9) for x in (-6.4, 6.6)]; terrace(b, -40, 40, -9, 2.0, TOP, r, 1.1, lip=0, win=False); lights(b, (-12, 1.2, TOP + 4.6), (0, 1.0, TOP + 4.9), 16, .7, .07); lights(b, (0, 1.0, TOP + 4.9), (12, 1.2, TOP + 4.6), 16, .7, .07); S.put(b); S.fill((.2, 1, -.4), 1.5, '#7a5cff'); S.fill((-1, .3, -.2), .8, '#4a5cff'); S.nearc = (0, .4, TOP + 1.6); D = [dict(p=(x, y, TOP + .02), rz=0., look=k, kind=5, off=0., sc=1.) for k, (x, y) in enumerate(((-1.55, -.9), (1.6, -.95), (-3.1, -.4), (3.15, -.45)))]; C = Crowd(S, D); CP = [HeroGL(E, E.cpu, None, 0) for _ in range(5)]
    for h in CP: h.shadow_only = True; S.heroes.append(h)
    def fr(t):
        k = A.kick(t); b_ = t / 12. + 4.; u = t / 48.; P = catch(b_); S.pose(P, loc=(0, -1.5, TOP + .02), wind=(-.35, .4, .08), time=t / 24, pulse=.7 + 1.4 * k, ring=4 + 6 * k); C.pose(t, 4.); [S.pose(P, hero=h, loc=(x, 1.1, TOP - .1), wind=(-.35, .4, .08), time=t / 24, scale=sc) for h, x, sc in zip(CP, (0., -2.7, 2.8, -5.6, 5.7), (2.25, 1.9, 1.9, 1.65, 1.65))]; S.beat(t); S.camera((-.9 + 1.5 * u, -7.0 - .5 * u, TOP + .75 + .3 * u), (.05, 1., TOP + 1.95), 25, 2 - 3 * u)
    return S, fr
# ---------------------------------------------------------------- close-ups
def step2(b, off=0.):
    """two-step seen at the feet: out - together, heel, toe; drops on every beat"""
    b = b + off; n = int(math.floor(b)); u = b - n; k = n % 4; h = hit(b); e = ease(min(u / .45, 1.)); X = [(0, 0), (.30, .0), (.30, .30), (.0, .30)]; L, R = [(.17, .30), (.17, .17), (.30, .17), (.17, .17)], [(-.17, -.17), (-.17, -.30), (-.17, -.17), (-.30, -.17)]
    f = lambda T: T[(k - 1) % 4][1] + (T[k][1] - T[(k - 1) % 4][1]) * e; l, r = f(L), f(R); ml, mr = abs(L[k][1] - L[(k - 1) % 4][1]) > .01, abs(R[k][1] - R[(k - 1) % 4][1]) > .01; up = math.sin(math.pi * e) * .09; P = dance(b * 1.); P.update({'ankle.L': (l, -.05, .111 + up * ml), 'ankle.R': (r, .03, .111 + up * mr), 'foot.L': (30 * math.sin(math.pi * e) * ml, 0, 14 + 14 * h * ml), 'foot.R': (30 * math.sin(math.pi * e) * mr, 0, -14 - 14 * h * mr), 'hips_loc': ((l + r) / 2, .03, -.05 - .07 * h)}); return P
def shoes(E, A):
    """his sneakers on the warm tiles"""
    S = Scene(E, A, sunC=(-190, -430, 74), sunR=96, key=5.2, amb=1.05, keep=lambda x, y: y < 2 or y > 13.5, sp=5.5, rays=0., hx=1.15, mis=2.2, haze=.2, blur=2.4, zf=1.25, ao=.45, shn=1.7, dot=9.); roofset(S); S.fill((.4, 1, -.3), 2.2, '#b09aff'); S.fill((-.7, .4, -.2), 1.4, '#ff9a5a'); pos = v3(-1.2, 7.6, TOP + .02); Sh = S.prop(ShardGeo(120, (-2.6, 6.4, TOP + .02), (.4, 9.4, TOP + 1.1), (.004, .01, .012), size=(.008, .03)), 242)
    def fr(t): b = t / 12.; k = A.kick(t); u = t / 48.; S.pose(step2(b), loc=pos, wind=(-.35, .5, .08), time=t / 24, pulse=.8 + 1.6 * k, ring=6); S.beat(t, eq=.5); Sh.set(t); S.camera(pos + v3(-.95 + .5 * u, -1.18, .17 + .05 * u), pos + v3(.02, 0, .30), 34, -6 + 7 * u, near=.05)
    return S, fr
def rowfeet(lit):
    """a whole row of sneakers, one step"""
    def make(E, A):
        nt = lit == 'night'; S = Scene(E, A, **{**LIT[lit], **dict(keep=lambda x, y: y < 0 or y > 21., sp=5.6, mis=2.1, hx=1.12, shn=5., ao=.6, zf=2.6, blur=1.6)}); plaza(S, dj=False); S.nearc = (0, 8.4, TOP + .8)
        if nt: nightlight(S, 1.7, .95); S.panel = .75; S.sun.hide = S.sun.off = True; gl = [S.glow('#ffae4a') for _ in range(3)]
        S.fill((.3, 1, -.35), 2.0, '#8a6cff' if nt else '#b09aff'); S.fill((-.7, .5, -.25), 2.0, '#ff9a5a'); D = [dict(p=(-3.3 + 1.1 * i, 8.4 + .28 * abs(i - 3), TOP + .02), rz=0., look=i, kind=(lambda b: (step2(b), 0.)), off=0., sc=1.) for i in (0, 1, 2, 4, 5, 6)]; C = Crowd(S, D); Sh = S.prop(ShardGeo(110, (-5, 6, TOP + .02), (5, 10, TOP + 1.6), (.006, .01, .010), size=(.012, .04)), 242)
        def fr(t):
            b = t / 12.; k = A.kick(t); u = t / 48.; S.pose(step2(b), loc=(0, 8.05, TOP + .02), wind=(-.3, .4, .08), time=t / 24, pulse=.8 + 1.6 * k, ring=6); C.pose(t); S.beat(t, eq=.42); Sh.set(t)
            if nt: [g.update(pos=v3(x, y, TOP + 3.2), e=e_ * (1 + .25 * k)) for g, (x, y, e_) in zip(gl, ((-3.5, 6.2, 110), (3.5, 6.4, 110), (0, 11.5, 160)))]
            S.camera((-2.6 + 1.9 * u, 5.35, TOP + .24 + .05 * u), (-.55 + .8 * u, 8.5, TOP + .52), 25, -4 + 5 * u, near=.06)
        return S, fr
    return make
def cone(E, A):
    """the speaker pushes the air: close-up, coloured glass jumps on every kick"""
    S = Scene(E, A, hero=False, **{**LIT['night'], **dict(keep=lambda x, y: y > 21., sp=5.6, mis=2.2, hx=1.15, shn=3., ao=.5, zf=2.0, blur=1.8)}); plaza(S, dj=False); nightlight(S, 1.6, .95); S.panel = .8; S.sun.hide = S.sun.off = True; S.nearc = (0, 10., TOP + 1.2); gl = S.glow('#ffae4a'); g2 = S.glow('#ff5a7a'); S.fill((.3, 1, -.35), 1.8, '#8a6cff'); S.fill((-.7, .5, -.25), 2.4, '#ff9a5a'); b = B(); o = v3(0, 10.4, TOP); [b.box(o + [x, 1.15, 1.3], (1.9, 1.5, 2.6), 'trim') for x in (-2.0, 0, 2.0)]
    def ring_(bb, c, r0, r1, y0, y1, m, n=40, r=.4):
        a = np.linspace(0, 2 * math.pi, n + 1); [bb.face([c + [r1 * math.cos(p), y1, r1 * math.sin(p)], c + [r1 * math.cos(q), y1, r1 * math.sin(q)], c + [r0 * math.cos(q), y0, r0 * math.sin(q)], c + [r0 * math.cos(p), y0, r0 * math.sin(p)]], m, r) for p, q in zip(a, a[1:])]
    for x in (-2.0, 0, 2.0): c = o + [x, .03, 1.05]; ring_(b, c, .80, .66, -.02, -.05, 'cream'); ring_(b, c, .66, .60, -.05, .02, 'trim'); c2 = o + [x, .03, 2.18]; ring_(b, c2, .30, .24, -.02, -.05, 'cream'); ring_(b, c2, .24, .04, -.03, .06, 'roofA')
    def plate(c, r, x0, x1, z0_, z1, n=48):
        a = np.linspace(0, 2 * math.pi, n + 1); sq = lambda p: (lambda dx, dz: c + [dx * min((x1 if dx > 0 else -x0) / max(abs(dx), 1e-6), (z1 if dz > 0 else -z0_) / max(abs(dz), 1e-6)), 0, dz * min((x1 if dx > 0 else -x0) / max(abs(dx), 1e-6), (z1 if dz > 0 else -z0_) / max(abs(dz), 1e-6))])(math.cos(p), math.sin(p)); [b.face([c + [r * math.cos(p), 0, r * math.sin(p)], c + [r * math.cos(q), 0, r * math.sin(q)], sq(q), sq(p)], 'trim') for p, q in zip(a, a[1:])]
    for x in (-2.0, 0, 2.0): plate(o + [x, .05, 1.05], .66, -.95, .95, -1.05, .82); plate(o + [x, .05, 2.18], .24, -.95, .95, -.31, .42); [b.box(o + [x + sg * .93, .22, 1.3], (.04, .36, 2.6), 'trim') for sg in (-1, 1)]; b.box(o + [x, .22, 2.58], (1.9, .36, .04), 'trim'); ring_(b, o + [x, .05, 1.05], .66, .66, 0., .36, 'trim')
    S.put(b); cb = B(); z0 = np.zeros(3); ring_(cb, z0, .60, .42, 0, .13, 'roofA', r=.7); ring_(cb, z0, .42, .22, .13, .26, 'roofA', r=.3); ring_(cb, z0, .60, .57, -.012, -.012, 'pane'); ring_(cb, z0, .44, .42, .098, .098, 'pane'); a_ = np.linspace(0, 2 * math.pi, 25); [cb.face([[.23 * math.cos(p), .25, .23 * math.sin(p)], [.23 * math.cos(q), .25, .23 * math.sin(q)], [.12 * math.cos(q), .16, .12 * math.sin(q)], [.12 * math.cos(p), .16, .12 * math.sin(p)]], 'lit') or cb.face([[.12 * math.cos(p), .16, .12 * math.sin(p)], [.12 * math.cos(q), .16, .12 * math.sin(q)], [0, .13, 0]], 'lit') for p, q in zip(a_, a_[1:])]; vv = bmesh(cb); G = [S.prop(RigidGeo(vv), 301 + i) for i in range(3)]; Sh = S.prop(ShardGeo(150, (-2.4, 7.6, TOP + .05), (2.4, 10.2, TOP + 2.6), (.004, -.03, .006), size=(.012, .05)), 242)
    def fr(t): k = A.kick(t); u = t / 48.; [g.set(o + [x, .08 - .12 * k, 1.05], None, 1. + .03 * k) for g, x in zip(G, (-2.0, 0, 2.0))]; Sh.set(t); S.beat(t); gl.update(pos=o + [-.9, -2.2, 2.2], e=190 * (1 + .4 * k)); g2.update(pos=o + [2.0, -1.6, .6], e=95 * (1 + .5 * k)); S.camera(o + [-1.7 + 1.3 * u, -2.35 - .1 * u, .80 + .25 * u], o + [.05, .1, 1.12 + .02 * k], 27, 7 - 9 * u, near=.05)
    return S, fr
SHOTS = dict(F3.SHOTS); SHOTS.update(daybreak=(daybreak, 0, 48), fold_up=(fold('up'), 0, 72), fold_fly=(fold('fly'), 0, 96), bullet=(bullet, 0, 52), crew=(crew, 0, 96), nwall=(nwall, 0, 48), shoes=(shoes, 0, 48), pn_feet=(rowfeet('night'), 0, 48), pd_feet=(rowfeet('dawn'), 0, 48), cone=(cone, 0, 48))

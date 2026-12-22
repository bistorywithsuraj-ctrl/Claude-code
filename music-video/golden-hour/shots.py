"""All shots. Each: setup() once, then frame(f) for global frame f (24 fps, 12 frames = 1 beat)."""
import sys; sys.path.insert(0, '.')
from dress import *; from moves import *
A = np.load('aud.npz'); RZ = lambda d: rot((0, 0, 1), math.radians(d)); META = {}
def bay(x, y):
    """amphitheatre round the bay: steep town on the left, lower shoulder on the right"""
    f = np.clip((y + 26) / 22., 0, 1); return f * (1.05 * np.maximum(0, -x - 8.5) / (1 + np.maximum(0, -x - 8.5) * .012) + .42 * np.maximum(0, x - 11.5))
class Set:
    """shared set: builds only what a shot needs"""
    def __init__(s, w, h, spp, hero=True, town=True, sea=True, sunC=SUN_C, sunR=SUN_R, amb=1.0, key=5.0, keyC=None, keep=None, hill=1., side=None, sp=6.4, seed=3, xr=(-105, 105), yr=(-34, 74)):
        TERRAIN.update(hill=hill, side=side); s.sc = reset(w, h, spp); s.sunC = np.array(sunC, float); sky(s.sc, s.sunC, amb); s.key = keylight(key, C=keyC if keyC is not None else s.sunC); s.M = town_mats(); k = keep or (lambda x, y: True)
        s.houses = build_town(s.M, keep=k, sp=sp, seed=seed, xr=xr, yr=yr) if town else []; s.base = [(tuple(o.location), tuple(o.scale)) for o in s.houses]
        if town: build_green(keep=k); s.land = build_land()
        s.sea = Sea() if sea else None; s.sun = Sun(s.sunC, sunR); s.H = Hero() if hero else None; s.fx = {}
    def beat(s, f, eq=0., spin=None, burst=0., seat=None, amp=1., ripples=()):
        i = min(max(int(f), 0), 239); s.sun.build(A['bands'][i], (f / 240 * 1.2 if spin is None else spin), burst)
        if s.sea: s.sea.set((seat if seat is not None else f / 24.), ripples, amp)
        if eq:
            for o, (l, sc_) in zip(s.houses, s.base): d = math.hypot(l[0], l[1] + 10); ph = max(0., f - d * .055); k = math.exp(-(ph % 12) / 4.) * eq * (.55 + .9 * A['bands'][i][int(abs(l[0] * 7 + l[1] * 3)) % 10]); o.scale = (sc_[0] * (1 - .16 * k), sc_[1] * (1 - .16 * k), sc_[2] * (1 + .55 * k))
def fill(d, e, col, ang=.8): return sundir(d, e=e, col=hexc(col), ang=ang, name='fill')
def glow(e=0., col='#ffb040', r=.05): o = bpy.data.objects.new('gl', bpy.data.lights.new('gl', 'POINT')); bpy.context.scene.collection.objects.link(o); o.data.color = hexc(col); o.data.shadow_soft_size = r; o.data.energy = e; return o
TOP = 25.
def birds(n, c, spread, f, seed=1):
    rng = np.random.default_rng(seed); V, F = [], []
    for i in range(n):
        p = np.array(c) + rng.uniform(-1, 1, 3) * spread + np.array([-.09, -.02, .01]) * f * rng.uniform(.7, 1.3); s = rng.uniform(1.0, 1.7); a = math.sin(f * .9 + i * 1.7) * .6; k = len(V)
        for sg in (-1, 1): V += [p, p + s * np.array([sg * .55, .12, .30 * a + .12]), p + s * np.array([sg * 1.15, .30, .42 * a - .1 * abs(a)]), p + s * np.array([sg * .45, .34, .16 * a])]; F += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3)] if sg > 0 else [(k + 3, k + 1, k), (k + 3, k + 2, k + 1)]; k += 4
    return np.array(V), F
class Birds:
    def __init__(s, *a): s.a = a; v, F = birds(*a[:3], 0, *a[3:]); s.o = mesh('birds', v, F, mat('bird', hexc('#1c1026'), .9), smooth=False); s.o.pass_index = 241
    def set(s, f): setv(s.o, birds(*s.a[:3], f, *s.a[3:])[0])
class Shards:
    """drifting triangles of coloured glass that catch the light"""
    def __init__(s, n, lo, hi, vel=(0, 0, 0), size=(.02, .07), seed=5, e=2.2):
        s.r = r = np.random.default_rng(seed); s.lo, s.hi = np.array(lo, float), np.array(hi, float); s.p = r.uniform(s.lo, s.hi, (n, 3)); s.v = np.array(vel, float) * r.uniform(.5, 1.5, (n, 1)); s.ph = r.uniform(0, 6.28, (n, 4)); s.sz = r.uniform(*size, n) ** 1.0; s.ax = nrm(r.normal(size=(n, 3))); s.sp = r.uniform(.05, .22, n) * r.choice([-1, 1], n); s.sh = r.uniform(.45, 1.0, (n, 3)); s.n = n
        k = NT('shard'); at = k.n('Attribute', attribute_name='rc'); q = k.n('ValToRGB'); q.color_ramp.interpolation = 'CONSTANT'; cs = ['#ffd23f', '#ff9a2e', '#ff5a2a', '#fff0b8', '#ffb83a', '#c05ae0']; el = q.color_ramp.elements
        while len(el) < len(cs): el.new(.5)
        for i in range(len(cs)): el[i].position = i / len(cs)
        for i, c in enumerate(cs): el[i].color = (*hexc(c), 1)
        k.l(at.outputs['Fac'], q.inputs[0]); k.col(q.outputs[0]); k.l(q.outputs[0], k.b.inputs['Emission Color']); k.b.inputs['Emission Strength'].default_value = e; k.b.inputs['Roughness'].default_value = .2; s.o = mesh('shards', s.at(0), [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)], k.m, smooth=False); s.o.pass_index = 242; s.o.data.attributes.new('rc', 'FLOAT', 'FACE').data.foreach_set('value', r.uniform(0, .999, n).astype('f')); s.o.visible_shadow = False; s.o.visible_diffuse = False
    def at(s, f, out_=None, grow=1.):
        p = s.p + s.v * f + .05 * np.sin(f * .11 + s.ph[:, :3]) * [1, 1, 1.4]; sp_ = s.hi - s.lo; p = s.lo + np.mod(p - s.lo, sp_)
        if out_ is not None: c, d, k = out_; p = np.array(c) + s.d0 * (.10 + d * s.k0[:, None] * k)
        a = s.ph[:, 3] + s.sp * f; u = nrm(np.cross(s.ax, [.3, .5, .81])); w = np.cross(s.ax, u); V = []
        for i in range(3): t = 2 * np.pi * i / 3; d = u * math.cos(t) + w * math.sin(t); d = d * np.cos(a)[:, None] + np.cross(s.ax, d) * np.sin(a)[:, None]; e2 = d[:, [1, 2, 0]]; V.append(p + d * (s.sz * s.sh[:, i] * grow)[:, None])
        return np.stack(V, 1).reshape(-1, 3)
    def explode(s, seed=2): r = np.random.default_rng(seed); s.d0 = nrm(r.normal(size=(s.n, 3)) + [0, .35, 0]); s.k0 = r.uniform(.35, 1.25, s.n); return s
    def set(s, f, **k): setv(s.o, s.at(f, **k))
def mark(**k): META.update({a: (tuple(float(q) for q in np.ravel(b))) for a, b in k.items()})
def body(S):
    H = S.H; mark(sun=S.sunC, sunR=[S.sun.R], head=H.joint('head', True), headb=H.joint('head'), chest=H.joint('chest'), hips=H.joint('hips'), footL=H.joint('foot.L'), footR=H.joint('foot.R'), handL=H.joint('mid1.L'), handR=H.joint('mid1.R')); r = np.empty(len(H.o['hp_ring'].data.vertices) * 3, 'f'); H.o['hp_ring'].data.vertices.foreach_get('co', r); r = r.reshape(-1, 3); l = H.P['hp_ring']['v'][:, 0] > 0; mark(cupL=r[l].mean(0), cupR=r[~l].mean(0))
# ------------------------------------------------------------------ S1  close-up in the shades (0-23)
def s1(w, h, spp):
    S = Set(w, h, spp, sea=False, keyC=(-300, -330, 150), key=5.2, amb=.95); S.sun.o.hide_render = True; fill((.6, .9, -.2), 1.1, '#8f7bff'); fill((-.75, -.9, -.25), 3.2, '#ff7a3a', .25); S.pos = np.array([2., 14., TOP + 6]); im = {}; rng = np.random.default_rng(4); b = B(); q = S.pos
    lights(b, q + [-7, 5.5, 3.4], q + [5.5, 4.2, 3.0], 16, .9, .06); lights(b, q + [-6, 9, 5.0], q + [8, 8, 4.2], 18, 1.1, .07); put(mk('s1p', b, S.M), (0, 0, 0), 0, 1., 320)
    m = S.H.M['lens'].node_tree; b = m.nodes['Principled BSDF']; t = m.nodes.new('ShaderNodeTexImage'); t.extension = 'EXTEND'; uv = m.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; sp_ = m.nodes.new('ShaderNodeVectorMath'); sp_.operation = 'ABSOLUTE'; mp = m.nodes.new('ShaderNodeMapping'); L = m.links.new
    ex, ez = .0429, 1.6948; mp.inputs['Scale'].default_value = (1 / .076, 1 / .058, 1); mp.inputs['Location'].default_value = (.5 - (ex + .002) / .076, .5 - (ez - .001) / .058, 0); L(uv.outputs[0], sp_.inputs[0]); L(sp_.outputs[0], mp.inputs[0]); L(mp.outputs[0], t.inputs[0]); L(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0; b.inputs['Base Color'].default_value = (.25, .10, .03, 1); b.inputs['Roughness'].default_value = .03
    def fr(f):
        u = f / 24.; g = f - f % 2; k = A['kick'][g]; P = {**STAND, 'head': (2 + 7 * k, 3, 10), 'chest': (2 * k, 0, 4)}; S.H.pose(P, loc=S.pos, wind=(.55, .45, .10), time=g / 24, ring=3 + 9 * k); p = f'refl/{g:04d}.exr'
        if os.path.exists(p): im[g] = im.get(g) or bpy.data.images.load(os.path.abspath(p)); t.image = im[g]
        S.beat(g, spin=0); q = ease(u); c = S.pos + np.array([.50 - .12 * q, -1.16 + .30 * q, 1.70 + .01 * q]); camera(c, S.pos + np.array([-.005 + .02 * q, -.03, 1.705]), 62, roll=-7 + 5 * q); body(S)
    return fr
# reflection plates for the lenses: the sun over the sea, seen from where he stands
def refl(w, h, spp):
    S = Set(w, h, spp, hero=False, town=False, sunC=(0, -430, 70), sunR=74); fr = lambda f: (S.beat(f, spin=.2 + f * .012, burst=.12 * A['kick'][min(f, 239)]), camera((0, -30, 16), (0, -430, 78), 30)); return fr
# ------------------------------------------------------------------ S2  reveal from behind (24-47)
def s2(w, h, spp):
    z = 23.5; S = Set(w, h, spp, sunC=(10, -430, 84), sunR=96, key=5.2, amb=1.05, hill=.45, side=bay, keep=lambda x, y: not (abs(x) < 9.5 and y > 30) and not (abs(x) < 5.5 and y > -40) and y < 52, sp=5.6); rng = np.random.default_rng(8); b = B()
    terrace(b, -5.2, 4.8, 39.5, 52., z, rng); lights(b, (-8.8, 45, z + 4.6), (6.9, 41.0, z + 3.9), 20, 1.0, .07); lights(b, (-7.6, 38, z + 3.6), (8.2, 36.2, z + 3.2), 20, 1.1, .07)
    b.box((-5.35, 41., z + 2.0), (.09, .09, 4.2), 'trim'); chimney(b, (-4.3, 40.4, z), 1.25); planter(b, (-3.35, 40.1, z), rng, .95); planter(b, (4.1, 40.2, z), rng, 1.1); planter(b, (4.35, 41.6, z), rng, .8); b.box((3.2, 40.05, z + .22), (.7, .5, .44), 'roofB'); antenna(b, (4.55, 44.2, z), 2.5)
    terrace(b, 6.6, 12.5, 33.5, 43.5, z + 1.1, rng); chimney(b, (7.5, 36.0, z + 1.1), 1.5); planter(b, (7.2, 41.6, z + 1.1), rng, 1.1); terrace(b, -14.5, -7.2, 34, 45.5, z + 2.2, rng); planter(b, (-7.9, 42.6, z + 2.2), rng, 1.15); planter(b, (-7.8, 40.6, z + 2.2), rng, .9); laundry(b, (-8.0, 39.6, z + 4.1), (-12.6, 36.4, z + 4.2), rng, 5); put(mk('s2p', b, S.M), (0, 0, 0), 0, 1., 320)
    S.pos = np.array([.35, 40.55, z + .02]); fill((-.25, -1, -.45), 1.9, '#9a86ff'); Bd = Birds(18, (-20, -40, 44), (22, 12, 9), 3); Sh = Shards(90, (-6, 33, z + .2), (6, 46.5, z + 5.2), (.012, .035, .006))
    def fr(f):
        g = f - f % 2; u = (f - 24) / 24.; k = A['kick'][g]; P = keys([(0, STAND), (.66, STAND), (.98, CROUCH, inn)], (g - 24) / 24.); P = {**P, 'head': (P['head'][0] + 6 * k, P['head'][1], P['head'][2])}
        S.H.pose(P, loc=S.pos, wind=(-.25, .75, .12), time=g / 24, pulse=.5 + 2.4 * k, ring=3 + 9 * k); S.beat(g, eq=.9, burst=.10 * k); Bd.set(g); Sh.set(g); q = out(u, 2.); c = S.pos + np.array([1.5 - .75 * q, 6.9 - 2.9 * q, 1.75 - .45 * q]); camera(c, S.pos + np.array([.15, -8, 1.95 + .25 * q]), 23, roll=3.5 - 2.5 * u); body(S)
    return fr
# ------------------------------------------------------------------ S3a run (48-71)
def s3a(w, h, spp):
    S = Set(w, h, spp, sunC=(-52, -430, 62), sunR=92, key=5.0, amb=1.05, keep=lambda x, y: y < 0); fill((-.35, -1, -.30), 2.4, '#a08cff'); x0, y0 = 5., 8.4; b = B(); rng = np.random.default_rng(12); X = 10.
    for i in range(6): wd = (8.3, 7.4, 8.9, 7.8, 8.2, 8.5)[i]; dz = (0, .0, .0, .0, .0, 0)[i]; terrace(b, X - wd, X, 5.6, 10.9, TOP + dz, rng, .9); [planter(b, (X - wd * t, 6.05, TOP), rng, rng.uniform(.6, .9)) for t in (rng.uniform(.1, .4), rng.uniform(.6, .9))]; antenna(b, (X - wd * .5, 5.9, TOP), rng.uniform(1.8, 2.6)); X -= wd + 1.5
    for i, (dx, hh) in enumerate(((-4, 1.6), (-9.8, 1.1), (-15.4, 1.9), (-20.2, 1.3), (-26, 1.7))): chimney(b, (dx, 10.75, TOP), hh * .62)
    for i, dx in enumerate(np.arange(2, -40, -5.6)): b.box((dx, 11.0, TOP + 1.4), (.07, .07, 3.), 'trim'); lights(b, (dx, 11.0, TOP + 2.86), (dx - 5.6, 11.0, TOP + 2.86), 9, .62, .06); lights(b, (dx, 5.7, TOP + 3.3), (dx - 5.6, 5.7, TOP + 3.3), 9, .5, .055); b.box((dx, 5.7, TOP + 1.65), (.06, .06, 3.3), 'trim')
    laundry(b, (-1.2, 5.75, TOP + 2.35), (-3.6, 5.75, TOP + 2.35), rng, 4); laundry(b, (-14., 5.75, TOP + 2.35), (-16.8, 5.75, TOP + 2.35), rng, 4); put(mk('s3p', b, S.M), (0, 0, 0), 0, 1., 320); hs = [mk(f'mid{i}', house(300 + i, i % 3 == 0), S.M) for i in range(6)]
    for i in range(15): put(hs[i % 6], (8 - i * 6.1 + rng.uniform(-1.4, 1.4), rng.uniform(-17, -7), TOP - rng.uniform(5.2, 9.5)), rng.uniform(-.4, .4), 1.05, 340 + i)
    Bd = Birds(14, (-60, -90, 40), (26, 10, 8), 6); Sh = Shards(120, (-14, 2, TOP + .2), (8, 11.4, TOP + 4.4), (.07, .012, .004))
    def fr(f):
        t = f - 48; ph = t / 12.; x = x0 - STRIDE * ph; k = A['kick'][f]; P = run(ph); S.H.pose(P, loc=(x, y0, TOP + .02 + .055 * max(0, math.sin(4 * math.pi * (ph - .30)))), R=RZ(-90), wind=(1.25, .2, .12), time=f / 24, pulse=.5 + 2 * k, ring=3 + 9 * k); S.beat(f, eq=.7, burst=.06 * k); Bd.set(f); Sh.set(f)
        u = t / 24.; c = np.array([x + .75 - 1.5 * u, y0 + 3.75 - .25 * u, TOP + .62 + .10 * u]); camera(c, (x - .42 - .25 * u, y0 - 1.2, TOP + 1.10), 29, roll=-4.5 + 1.5 * u); body(S)
    return fr
# ------------------------------------------------------------------ S3b the push-off (72-83): sneaker slams on the edge
def s3b(w, h, spp):
    S = Set(w, h, spp, sunC=(30, -430, 80), sunR=84, key=5.2, amb=1.05, keep=lambda x, y: y > 14.5 or y < 0, sp=5.4, yr=(-34, 60)); b = B(); rng = np.random.default_rng(21); terrace(b, -4.6, 4.4, 6., 12.6, TOP, rng, .85, lip=0); chimney(b, (3.4, 11.8, TOP), 1.5); planter(b, (-2.6, 11.9, TOP), rng, 1.1); planter(b, (1.4, 12.1, TOP), rng, 1.); antenna(b, (-3.9, 12.0, TOP), 2.7); lights(b, (-4.4, 12.4, TOP + 3.3), (4.4, 12.2, TOP + 3.0), 16, .7, .06); put(mk('s3bp', b, S.M), (0, 0, 0), 0, 1., 320); fill((.5, 1, -.35), 2.3, '#a08cff'); fill((-.6, .8, -.2), 1.0, '#ff8a4a')
    LAND = blend(run(.06), CROUCH, .35); LAND = {**LAND, 'ankle.L': (.07, -.20, .111), 'foot.L': (0, 0, 0), 'toe.L': 0, 'ankle.R': (-.09, .55, .62), 'foot.R': (80, 0, 0), 'hips_loc': (0, .06, -.20)}; UPB = {**LAUNCH, 'ankle.L': (.08, .42, .10), 'knee.L': (.05, -1, 0), 'foot.L': (70, 0, 0), 'toe.L': 30, 'ankle.R': (-.08, -.36, .72), 'knee.R': (-.12, -1, .3), 'foot.R': (20, 0, 0), 'wl.R': (.20, -.30, .38), 'wl.L': (.26, .34, -.20), 'hips': (10, 0, 6), 'chest': (4, 0, -10)}
    def fr(f):
        g = f - f % 2; t = g - 72; q = keys([(0, LAND), (4, {**LAND, 'hips_loc': (0, -.02, -.27)}), (10, UPB, inn)], t); S.H.pose(q, loc=(.05, 6.62 - .030 * t, TOP + .02), wind=(-.2, .9, .1), time=g / 24, ring=6); S.beat(g, eq=.7); u = f - 72; e = out((u - 3) / 6., 3) if u > 3 else 0.; c0, c1 = np.array([-.50 - .012 * u, 5.93, TOP + .15]), np.array([-1.30, 4.55, TOP + .34 - .012 * u]); t0_, t1_ = np.array([.10, 6.42, TOP + .16]), np.array([.10, 6.50, TOP + .93 + .02 * u]); camera(c0 + (c1 - c0) * e, t0_ + (t1_ - t0_) * e, 21 - 1.5 * e, roll=13 - 7 * e - .3 * u); body(S)
    return fr
# ------------------------------------------------------------------ S3c launch (84-95) seen from below
def s3c(w, h, spp):
    S = Set(w, h, spp, sunC=(90, -430, 120), sunR=100, key=5.4, amb=1.05, keep=lambda x, y: y > 14.5, sp=5.4, yr=(-34, 66)); S.sun.o.hide_render = True; b = B(); rng = np.random.default_rng(23); terrace(b, -4.6, 4.4, 6., 12.6, TOP, rng, .85, lip=0); planter(b, (-3.2, 6.6, TOP), rng, 1.); planter(b, (2.9, 6.5, TOP), rng, .9); chimney(b, (3.4, 11.8, TOP), 1.5); antenna(b, (-3.9, 12.0, TOP), 2.7); lights(b, (-4.4, 6.2, TOP + 2.6), (-9., -1.2, TOP + 4.2), 12, .7, .07); lights(b, (4.2, 6.2, TOP + 2.4), (8.5, -1.2, TOP + 4.0), 12, .7, .07); b.box((-4.4, 6.2, TOP + 1.3), (.08, .08, 2.7), 'trim'); b.box((4.2, 6.2, TOP + 1.2), (.08, .08, 2.5), 'trim'); put(mk('s3cp', b, S.M), (0, 0, 0), 0, 1., 320)
    fill((.5, 1, .55), 2.2, '#a88cff'); fill((-.6, .5, .5), 1.4, '#ff9a5a'); Sh = Shards(110, (-4, .2, TOP - 1), (4, 9, TOP + 5), (0, .06, .02))
    A0 = {**LAUNCH, 'wl.L': (.26, -.36, .34), 'wl.R': (.34, .30, -.10), 'head': (4, 0, 0)}; A1 = {**GLIDE, 'hips': (4, 0, 0), 'chest': (-8, 0, 0), 'head': (22, 0, 0), 'wl.L': (.52, -.16, .30), 'wl.R': (.52, -.10, .36), 'ankle.L': (.13, -.16, .50), 'foot.L': (30, 0, 0), 'ankle.R': (-.12, .50, .40)}
    def fr(f):
        g = f - f % 2; pt = lambda q: np.array([.02 + .12 * q, 5.3 - 4.1 * q, TOP + .22 + 1.25 * out(q, 2.)]); t = (g - 84) / 12.; P = blend(A0, A1, ease(t * 1.5)); p = pt(t); S.H.pose(P, loc=p, R=rot((1, 0, 0), math.radians(-6 + 10 * t)), wind=(-.05, .95, .15), time=g / 24, pulse=1., ring=6); S.beat(g, eq=.6); Sh.set(g); u = (f - 84) / 12.; q = pt(u); camera((-.58 + .36 * u, 3.05 - 2.42 * u, TOP - .30 + .86 * u * u), (q[0] - .02, q[1], q[2] + .74 + .10 * u), 18.5, roll=9 - 14 * u); body(S)
    return fr
# ------------------------------------------------------------------ S4a the leap over town (96-119)
def s4a(w, h, spp):
    S = Set(w, h, spp, sunC=(4, -430, 48), sunR=104, key=5.2, amb=1.1, hill=.45, sp=5.7, yr=(-34, 62), side=lambda x, y: .5 * bay(x * .8, y)); fill((-.3, -1, -.55), 2.1, '#9a86ff'); Bd = Birds(24, (-8, 0, 34), (30, 22, 7), 12); Sh = Shards(150, (-7, 38, 24), (7, 62, 34), (0, .05, .015))
    def fr(f):
        g = f - f % 2; t = (g - 96) / 24.; path = lambda q: np.array([.3, 58. - 11. * q, 30.1 + 1.9 * math.sin(math.pi * (.30 + .55 * q)) - 2.2 * q]); P = keys([(0, {**GLIDE, 'wl.L': (.42, .20, .34), 'wl.R': (.42, .16, .38)}), (.55, GLIDE), (1, blend(GLIDE, REACH, .85))], t); b_ = .02 * math.sin(g * .5); S.H.pose({**P, 'ankle.L': (P['ankle.L'][0], P['ankle.L'][1] + b_, P['ankle.L'][2])}, loc=path(t), R=RZ(4) @ rot((0, 1, 0), math.radians(-9 + 14 * t)), wind=(-.1, 1.05, .25), time=g / 24, pulse=.6 + 2.4 * A['kick'][g], ring=6)
        S.beat(g, eq=1.0, burst=.10 * A['kick'][g]); Bd.set(g); Sh.set(g); u = (f - 96) / 24.; p2 = path(u); camera(p2 + np.array([-.95 + .9 * u, 3.55 - .55 * u, 2.05 - .35 * u]), p2 + np.array([.15, -7., .10 + .30 * u]), 20, roll=8 - 13 * u); body(S)
    return fr
# ------------------------------------------------------------------ S4b the catch (120-143) POV hand
def s4b(w, h, spp):
    S = Set(w, h, spp, sunC=(0, -430, 118), sunR=70, key=5.2, amb=1.1); fill((-.25, -1, -.5), .62, '#a690ff'); fill((.5, -1, -.25), 1.35, '#ffa468'); fill((-1, .42, -.22), 6.4, '#ffba55', .25); fill((1, .42, -.10), 5.0, '#ffa04a', .25); S.glow = glow(0, r=.02); pos = np.array([0, 10., 44.]); Sh = Shards(130, (-3, 3, 43), (3, 9.6, 48), (0, 0, .004), size=(.006, .030)).explode()
    for n, o in S.H.o.items():
        if n not in ('skin', 'jacket', 'cuffL', 'cuffR', 'cuff.L', 'cuff.R'): o.hide_render = True
    core = mesh('core', *blob(np.random.default_rng(1), .021), emat('core', '#ffd05a', 14.)); core.pass_index = 243
    def fr(f):
        g = f - f % 2; t = g - 120; cl = keys([(0, {'c': 0.}), (8, {'c': .06}), (12, {'c': 1.}, inn), (24, {'c': 1.})], t)['c']; rise = out((t + 1.5) / 7.5, 3); sq = 0 if t < 12 else .5 * math.exp(-(t - 12) / 4.); c = (.10 + .85 * cl, .04 + .96 * cl, .0 + 1.0 * cl, .03 + .97 * cl, .08 + .92 * cl); e = 1.735; rng = np.random.default_rng(g); jit = rng.normal(0, .0022, 3) * (t >= 12) * math.exp(-(t - 12) / 7.)
        P = {'chest': (0, 0, 16), 'head': (0, 0, 0), 'hips': (0, 0, 6), 'clav.L': (14, 16), 'wrist.L': np.array([.072 - .010 * cl, -.47, 1.40 + .262 * rise + .030 * cl]) + jit, 'elbow.L': (.8, .1, -1), 'handabs.L': ((-.05 - .10 * cl, -.12, 1), (-math.sin(math.radians(132 * cl ** 1.6)), -math.cos(math.radians(132 * cl ** 1.6)), -.12)), 'curl.L': (c[0], c[1] * .93, c[2] * .96, c[3], c[4]), 'spread.L': 21 * (1 - cl), 'wl.R': (.2, .2, -.45)}
        S.H.pose(P, loc=pos + np.array([-.075, -.055, .075]), wind=(0, .3, 0), time=g / 24); S.beat(g, burst=(.50 * (.55 + .45 * A['kick'][g]) if t >= 12 else 0.)); q = S.H.joint('mid1.L'); hd = S.H.joint('hand.L'); pc = (S.H.joint('mid1.L') * .5 + S.H.joint('mid3.L', True) * .5); core.location = tuple(pc); core.scale = (max(.001, cl),) * 3; S.glow.location = tuple(pc); S.glow.data.energy = 2.2 * max(0, cl - .35) * (.7 + .8 * A['kick'][g]); u = (f - 120) / 24.
        c0 = pos + np.array([.01, -.13, e]); cam = camera(c0, c0 + np.array([.0, -10, 1.78]), 26.5 + 3.0 * u - 1.6 * sq, roll=-3 + 5 * u); cam.data.clip_start = .10; ex = max(0., g - 131); Sh.set(g, out_=(q + np.array([0, -.10, 0]), 1.9 * (1 - math.exp(-ex / 5.)), 1.), grow=0. if g < 131 else 1.); body(S); mark(close=[cl])
    return fr
# ------------------------------------------------------------------ S5 panels (144-191)
def p1(w, h, spp):
    S = Set(w, h, spp, sunC=(-330, -300, 80), sunR=95, key=4.6, amb=1.0, sea=True, town=False); fill((-.35, -1, -.25), 1.9, '#9a86ff'); fill((-1, .5, -.2), 1.3, '#ffb27a'); pos = np.array([0, 0, 30.])
    def fr(f):
        g = f - f % 2; k = A['kick'][g]; b = (g - 144) / 12.; S.H.pose({**STAND, 'head': (-2 + 13 * k, 4 * math.sin(math.pi * b), 2), 'chest': (4 * k, 0, 0)}, loc=pos, wind=(.3, .7, .1), time=g / 24, ring=2 + 26 * k); S.beat(g, burst=.1 * k); camera(pos + np.array([1.62, -.02, 1.75]), pos + np.array([.02, -.075, 1.70]), 60, roll=-5 + 3 * math.sin(b)); body(S)
    return fr
def p2(w, h, spp):
    S = Set(w, h, spp, hero=False, key=5., amb=1.0); fill((-.3, .9, -.4), .8, '#9a86ff')
    def fr(f): g = f - f % 2; S.beat(g, eq=2.9); u = (f - 144) / 48.; camera((1 - 3 * u, -70 + 5 * u, 14 + 1.5 * u), (0, 20, 20), 40, roll=4); mark(sun=S.sunC)
    return fr
def p3(w, h, spp):
    S = Set(w, h, spp, sunC=(-138, -430, 66), sunR=112, key=5., amb=1.1, keep=lambda x, y: y < 2); b = B(); rng = np.random.default_rng(31); terrace(b, -9.4, 4.6, 5., 11.4, TOP, rng, .85); planter(b, (-5.9, 5.6, TOP), rng, 1.1); planter(b, (3.9, 5.5, TOP), rng, 1.); lights(b, (-8.8, 5.1, TOP + 3.0), (4.4, 5.1, TOP + 3.2), 24, .9, .06); b.box((-8.8, 5.1, TOP + 1.5), (.07, .07, 3.1), 'trim'); b.box((4.4, 5.1, TOP + 1.6), (.07, .07, 3.2), 'trim'); put(mk('p3p', b, S.M), (0, 0, 0), 0, 1., 320); fill((-.3, -1, -.3), 3.0, '#b49cff'); fill((.5, -.8, -.25), 1.8, '#ff9a5a')
    def fr(f): g = f - f % 2; b = (g - 144) / 12.; S.H.pose(dance(b), loc=(0, 7.4, TOP + .02), R=RZ(158), wind=(-.5, -.2, .1), time=g / 24, ring=3 + 12 * A['kick'][g]); S.beat(g, eq=1.1, burst=.12 * A['kick'][g]); camera((.35, 11.2, TOP + .42), (-1.62, 6, TOP + 1.10), 30, roll=3); body(S)
    return fr
def p4(w, h, spp):
    S = Set(w, h, spp, hero=False, town=False, sunC=(0, -430, 116), sunR=100, key=5.)
    def fr(f): g = f - f % 2; S.beat(g, burst=.40 * A['kick'][g], spin=g * .02); camera((0, -10, 7), (0, -430, 128), 30, roll=-6); mark(sun=S.sunC, sunR=[S.sun.R])
    return fr
# ------------------------------------------------------------------ S6 quiet power (192-239): on the water, resolves into the cover
def s6(w, h, spp):
    """town turned round to stand on the left shore, like the cover"""
    S = Set(w, h, spp, sunC=(2, -430, 95), sunR=72, key=5.2, amb=1.05, hill=.95, sp=5.6, yr=(-34, 62), xr=(-104, 96)); piv = bpy.data.objects.new('piv', None); S.sc.collection.objects.link(piv)
    for o in S.houses + [q for q in S.sc.objects if q.name.startswith('gr')] + [S.land]:
        if not o.hide_render: o.parent = piv
    piv.rotation_euler = (0, 0, math.radians(-84)); piv.location = (53, -122, 0); fill((-.2, -1, -.4), 2.2, '#9a86ff'); pos = np.array([.2, -46., .05]); Bd = Birds(16, (-40, -150, 64), (24, 20, 14), 5); S.glow = glow(0); Sh = Shards(120, (-6, -56, .3), (6, -33, 7), (0, .004, .022)); S.mini = Sun((0, 0, 0), .085, face=(0, 1, .1)); S.mini.o.pass_index = 243
    def fr(f):
        g = f - f % 2; t = (g - 192) / 48.; k = A['kick'][g]; q_ = ease((g - 214) / 14.); P = blend({**HOVER, 'wl.R': (.30, -.26, -.12), 'el.R': (.9, .6, -.4)}, {**HOVER, 'chest': (-10, 0, -2), 'head': (-14, 0, 0), 'wl.R': (.42, -.10, .22), 'wl.L': (.42, .02, .10), 'el.R': (.4, 1, -.5), 'el.L': (.4, 1, -.5)}, q_); S.H.pose(P, loc=pos, wind=(-.2, .45 + .5 * q_, .1), time=g / 24, pulse=.6 + 1.5 * k, ring=4 + 8 * k)
        q = S.H.joint('mid1.R') + np.array([0, .02, .13 + .012 * math.sin(g * .4)]); S.mini.C = q; S.mini.build(A['bands'][g], g * .03, .2 * k); S.glow.location = tuple(q + np.array([0, .02, 0])); S.glow.data.energy = 10 * (.7 + .5 * k); rp = [(pos[0], pos[1], (g - b0) * .42, .9, .34 * math.exp(-(g - b0) / 22.)) for b0 in range(180, 240, 12) if g >= b0]
        S.beat(g, eq=.8 * (1 - t * .5), burst=.10 * k + .30 * ease((g - 226) / 6.), ripples=rp, amp=.55); Bd.set(g); Sh.set(g); u = ease((f - 192) / 44.); camera((pos[0] - 1.25 * (1 - u) + .1, pos[1] + 4.4 + 6.4 * u, 1.05 + 1.75 * u), (pos[0] - .3 + .4 * u, pos[1] - 30, 4.4 + 1.25 * u), 24 - 3 * u, roll=3 * (1 - u)); body(S); mark(mini=q)
    return fr
SHOTS = dict(refl=(refl, 0, 24, 2), s1=(s1, 0, 24, 1), s2=(s2, 24, 48, 1), s3a=(s3a, 48, 72, 1), s3b=(s3b, 72, 84, 1), s3c=(s3c, 84, 96, 1), s4a=(s4a, 96, 120, 1), s4b=(s4b, 120, 144, 1), p1=(p1, 144, 192, 2), p2=(p2, 156, 192, 2), p3=(p3, 168, 192, 2), p4=(p4, 180, 192, 2), s6=(s6, 192, 240, 1))

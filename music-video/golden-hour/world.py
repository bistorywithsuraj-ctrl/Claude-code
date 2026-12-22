"""The cover, built in 3D: cubist hillside town, crescent beach, stained-glass sea, shattered sun."""
from hero_rt import *
import mathutils
SUN_C = np.array([0, -430., 86.]); SUN_R = 60.
coast = lambda x: -34 + 27 * np.exp(-((x + 12) / 27.) ** 2) - 5 * np.sin(x * .07 + 1)
TERRAIN = dict(hill=1., side=None)
def ground(x, y):
    z = _ground(x, y) * TERRAIN['hill']; return z + TERRAIN['side'](x, y) if TERRAIN['side'] else z
def _ground(x, y):
    d = np.maximum(0, y - coast(x) - 5); return .62 * d * (1 + .25 * np.sin(x * .05 + .6)) / (1 + d * .0055) + 7 * np.clip((x - 8) / 45, 0, 1) ** 1.3 * np.clip(d / 14, 0, 1) + 4 * np.clip((-x - 35) / 40, 0, 1) * np.clip(d / 14, 0, 1)
def rampmat(name, cols, tone=1., tint=None, rough=.85, em=0.):
    k = NT(name); oi = k.n('ObjectInfo'); r = k.n('ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, c in enumerate(cols): e[i].position = i / len(cols)
    for i, c in enumerate(cols): q = np.array(hexc(c)) * tone; q = q if tint is None else q * .55 + np.array(hexc(tint)) * .45; e[i].color = (*q, 1)
    k.l(oi.outputs['Random'], r.inputs[0]); tc = k.n('TexCoord'); mp = k.n('Mapping'); mp.inputs['Scale'].default_value = (.9, .9, 3.2); mp.inputs['Rotation'].default_value = (.3, .5, .2); k.l(tc.outputs['Object'], mp.inputs[0]); nz = k.n('TexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3; k.l(mp.outputs[0], nz.inputs['Vector'])
    mr = k.n('MapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .80; mr.inputs['To Max'].default_value = 1.18; k.l(nz.outputs[0], mr.inputs['Value']); vm = k.n('VectorMath', operation='SCALE'); k.l(r.outputs[0], vm.inputs[0]); k.l(mr.outputs[0], vm.inputs['Scale']); k.col(vm.outputs[0]); k.b.inputs['Roughness'].default_value = rough; return k.m
def facemat(name, cols, rough=.85):
    k = NT(name); at = k.n('Attribute', attribute_name='rc'); r = k.n('ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, c in enumerate(cols): e[i].position = i / len(cols)
    for i, c in enumerate(cols): e[i].color = (*hexc(c), 1)
    k.l(at.outputs['Fac'], r.inputs[0]); k.col(r.outputs[0]); k.b.inputs['Roughness'].default_value = rough; return k.m
def town_mats():
    W = ['#e8c98d', '#c77f45', '#f2dfb4', '#a65a35', '#d9a45a', '#8c5a6e', '#efd09a', '#b9683c', '#e3b877', '#6d4a78', '#f0d7a4', '#cf8a4e']; Rf = ['#b4472a', '#8a3226', '#d06a33', '#5a2f4d', '#a63d2a', '#c9582c', '#3d2a55', '#97402b']
    M = dict(wallA=rampmat('wallA', W), wallB=rampmat('wallB', W, .70, '#5a3a7a'), wallC=rampmat('wallC', W, 1.12), roofA=rampmat('roofA', Rf), roofB=rampmat('roofB', Rf, .74, '#4a2a68'), trim=mat('trim', hexc('#2a1c30'), .8), pane=mat('pane', hexc('#241a3a'), .15), cream=mat('cream', hexc('#f3e2bb'), .8), shut=rampmat('shut', ['#2f5d6e', '#7a2f3a', '#3b3a7a', '#c9762f', '#56703f']))
    k = NT('lit'); k.b.inputs['Base Color'].default_value = (*hexc('#ffb84a'), 1); k.b.inputs['Emission Color'].default_value = (*hexc('#ffb040'), 1); k.b.inputs['Emission Strength'].default_value = 2.2; M['lit'] = k.m
    M['tile'] = facemat('tile', ['#d9b98a', '#c89f78', '#e6cfa2', '#b98a72', '#cdaa90', '#a87c7a', '#dcc096', '#8f6a80']); M['cloth'] = facemat('cloth', ['#e8b33a', '#d8432a', '#f3e2bb', '#3f3aa0', '#ee7d2c', '#7a4aa8', '#2f7f8a']); M['leaf'] = facemat('leaf', ['#5f7a34', '#7d9440', '#3c5a3a', '#94a048', '#4a4a6a']); M['pot'] = mat('pot', hexc('#b8522e'), .8)
    M['bulb'] = mat('bulb', hexc('#ffd27a'), .4, emit=hexc('#ffb23e'), es=7.); return M
KEYS = ['wallA', 'wallB', 'wallC', 'roofA', 'roofB', 'trim', 'pane', 'lit', 'cream', 'shut', 'tile', 'cloth', 'bulb', 'leaf', 'pot']
class B:
    def __init__(s): s.v, s.f, s.m, s.r = [], [], [], []
    def face(s, P, m, r=.5): k = len(s.v); s.v += [tuple(p) for p in P]; s.f.append(tuple(range(k, k + len(P)))); s.m.append(KEYS.index(m)); s.r.append(r)
    def box(s, c, d, m, top=None, ax=np.eye(3), r=.5):
        c, d = np.array(c, float), np.array(d, float) / 2; P = [c + ax @ (d * np.array(q)) for q in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
        for q, u in (((0, 1, 5, 4), m), ((1, 2, 6, 5), m), ((2, 3, 7, 6), m), ((3, 0, 4, 7), m), ((4, 5, 6, 7), top or m)): s.face([P[i] for i in q], u, r)
def volume(b, rng, x0, y0, w, d, h, roof, z0=-9.):
    ln = rng.uniform(-.045, .045, 2) * h; fl = rng.uniform(.98, 1.06); c = lambda sx, sy, z: np.array([x0 + sx * w / 2 * (1 + (fl - 1) * max(z, 0) / h) + ln[0] * max(z, 0) / h, y0 + sy * d / 2 * (1 + (fl - 1) * max(z, 0) / h) + ln[1] * max(z, 0) / h, z]); Cn = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        a, e = Cn[i], Cn[(i + 1) % 4]; A, Bq, C, D = c(*a, z0), c(*e, z0), c(*e, h), c(*a, h); g0, g1 = c(*a, 0), c(*e, 0); t = rng.uniform(.25, .75); up = D + (C - D) * t; dn = g0 + (g1 - g0) * rng.uniform(.2, .8); m1, m2 = (('wallA', 'wallB'), ('wallC', 'wallA'), ('wallB', 'wallA'))[rng.integers(3)]
        b.face([A, Bq, g1, dn, g0], 'wallB'); b.face([g0, dn, up, D], m1); b.face([dn, g1, C, up], m2)
        n = np.cross(Bq - A, D - A); n /= np.linalg.norm(n); u = (g1 - g0); L = np.linalg.norm(u); u /= L; nc = max(1, int(L / 1.9)); nr = max(1, int(h / 2.7)); vz = nrm(D - g0)
        for r_ in range(nr):
            for q in range(nc):
                if rng.uniform() < .20: continue
                s_ = (q + .5) / nc * L; zz = (r_ + .58) / nr * h; ww, wh = rng.uniform(.62, .92), rng.uniform(.95, 1.35); door = r_ == 0 and rng.uniform() < .22; ctr = g0 + u * s_ + vz * (1.05 if door else zz); wh = 2.1 if door else wh; ax = np.stack([u, n, vz], 1)
                b.box(ctr + n * .03, (ww + .22, .10, wh + .22), 'cream' if rng.uniform() < .55 else 'trim', ax=ax); b.box(ctr + n * .07, (ww, .08, wh), 'trim' if door else ('lit' if rng.uniform() < .34 else 'pane'), ax=ax)
                if not door:
                    b.box(ctr + n * .10, (.06, .06, wh), 'trim', ax=ax); b.box(ctr + n * .10, (ww, .06, .06), 'trim', ax=ax)
                    if rng.uniform() < .45:
                        for sg in (-1, 1): b.box(ctr + n * .08 + u * sg * (ww * .5 + .30), (.36, .08, wh + .1), 'shut', ax=ax)
                    if r_ > 0 and rng.uniform() < .16: b.box(ctr + n * .5 - vz * (wh / 2 + .15), (ww + 1.0, 1.0, .14), 'cream', ax=ax); [b.box(ctr + n * .95 - vz * (wh / 2 - .35 ) + u * (k_ - 2) * (ww + .9) / 4, (.06, .06, .85), 'trim', ax=ax) for k_ in range(5)]
    P = [c(sx * 1.10, sy * 1.10, h) for sx, sy in Cn]; U = lambda p, z: p + np.array([0, 0, z]); th = .16
    for i in range(4): b.face([P[i] - [0, 0, .05], P[(i + 1) % 4] - [0, 0, .05], U(P[(i + 1) % 4], th), U(P[i], th)], 'trim')
    b.face([P[i] - [0, 0, .05] for i in (3, 2, 1, 0)], 'trim'); T = [U(p, th) for p in P]; rh = rng.uniform(.32, .62) * min(w, d) * .9
    if roof == 'gable':
        o = rng.uniform(-.18, .18) * d; r0, r1 = (T[0] + T[3]) / 2 + [0, o, rh], (T[1] + T[2]) / 2 + [0, o, rh]; b.face([T[0], T[1], r1, r0], 'roofA'); b.face([T[2], T[3], r0, r1], 'roofB'); b.face([T[3], T[0], r0], 'wallB'); b.face([T[1], T[2], r1], 'wallC')
    elif roof == 'hip':
        c0 = sum(T) / 4 + np.array([rng.uniform(-.15, .15) * w, rng.uniform(-.15, .15) * d, rh * 1.25])
        for i in range(4): b.face([T[i], T[(i + 1) % 4], c0], 'roofA' if i % 2 else 'roofB')
    elif roof == 'shed':
        z1 = rh * .9; q2, q3 = U(T[2], z1), U(T[3], z1); b.face([T[0], T[1], q2, q3], 'roofA'); b.face([T[1], T[2], q2], 'wallA'); b.face([T[3], T[0], q3], 'wallB'); b.face([T[2], T[3], q3, q2], 'wallC')
    elif roof == 'dome':
        cc = sum(T) / 4; R_ = min(w, d) * .48; b.face(T, 'cream'); n = 10; rr = [(R_ * math.cos(a), R_ * 1.02 * math.sin(a)) for a in np.linspace(0, math.pi / 2 * .97, 6)]
        for i in range(5):
            for j in range(n): a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; q = lambda r_, a: cc + [r_[0] * math.cos(a), r_[0] * math.sin(a), r_[1]]; b.face([q(rr[i], a0), q(rr[i], a1), q(rr[i + 1], a1), q(rr[i + 1], a0)], 'roofA' if (j + i) % 2 else 'roofB')
        b.box(cc + [0, 0, R_ * 1.1], (.16, .16, .9), 'trim')
    else:
        b.face(T, 'cream')
        for i in range(4): m = (T[i] + T[(i + 1) % 4]) / 2; e = T[(i + 1) % 4] - T[i]; L = np.linalg.norm(e); e /= L; b.box(m + [0, 0, .25], (L, .2, .55), 'wallC', ax=np.stack([e, np.cross([0, 0, 1], e), [0, 0, 1]], 1))
        if rng.uniform() < .5: b.box(sum(T) / 4 + [w * .22, d * .2, .8], (1.3, 1.3, 1.5), 'wallB', 'roofA')
    if roof in ('gable', 'hip', 'shed') and rng.uniform() < .75: q = sum(T) / 4 + np.array([w * rng.uniform(.18, .3) * rng.choice([-1, 1]), d * .16, rh * .75]); b.box(q, (.55, .55, 1.5), 'wallB'); b.box(q + [0, 0, .8], (.75, .75, .14), 'trim')
def house(seed, tall=False):
    rng = np.random.default_rng(seed); b = B(); w, d = rng.uniform(4.6, 7.2), rng.uniform(4.4, 6.4); h = rng.uniform(5.5, 8.5) if tall else rng.uniform(3.4, 6.2); volume(b, rng, 0, 0, w, d, h, rng.choice(['gable', 'gable', 'hip', 'shed', 'flat', 'gable', 'dome'] if not tall else ['hip', 'gable', 'flat']))
    if rng.uniform() < .6: s = rng.choice([-1, 1]); w2, d2 = w * rng.uniform(.45, .65), d * rng.uniform(.6, .85); volume(b, rng, s * (w / 2 + w2 / 2 - .3), rng.uniform(-.6, .6), w2, d2, h * rng.uniform(.45, .72), rng.choice(['shed', 'flat', 'gable']))
    return b
def mk(name, b, M):
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); [me.materials.append(M[k]) for k in KEYS]; me.polygons.foreach_set('material_index', b.m); me.attributes.new('rc', 'FLOAT', 'FACE').data.foreach_set('value', np.array(b.r, 'f')); me.update(); return me
def put(me, loc, rz=0, s=1., idx=100):
    o = bpy.data.objects.new(me.name, me); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3 if np.isscalar(s) else s; bpy.context.scene.collection.objects.link(o); o.pass_index = idx; return o
def build_town(M, seed=3, xr=(-105, 105), yr=(-34, 74), sp=6.4, keep=lambda x, y: True):
    rng = np.random.default_rng(seed); prot = [mk(f'hs{i}', house(100 + i, i >= 13), M) for i in range(18)]; pts = []; out = []; cell = {}
    for _ in range(9000):
        x, y = rng.uniform(*xr), rng.uniform(*yr)
        if y < coast(x) + 7.5 or not keep(x, y): continue
        c = (int(x // sp), int(y // sp))
        if any((x - a) ** 2 + (y - b) ** 2 < sp * sp for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cell.get((c[0] + i, c[1] + j), ())): continue
        cell.setdefault(c, []).append((x, y)); z = float(ground(x, y)); o = put(prot[rng.integers(18)], (x, y, z), rng.normal(0, .22) + (0 if rng.uniform() < .7 else math.pi / 2) + x * .006, rng.uniform(.86, 1.12), 100 + len(out) % 120); out.append(o)
    print('houses', len(out)); return out
def blob(rng, R, n=1):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=R); [setattr(v, 'co', v.co * (1 + rng.uniform(-.14, .14))) for v in bm.verts]; v = [tuple(p.co) for p in bm.verts]; f = [tuple(q.index for q in p.verts) for p in bm.faces]; bm.free(); return np.array(v), f
def build_green(seed=4, n=210, keep=lambda x, y: True):
    rng = np.random.default_rng(seed); G = [rampmat('green', ['#4a5a2f', '#5f6b34', '#2f3f3a', '#6d5a34', '#3c2f55', '#74803c'])]; pr = []
    for i in range(5): v, f = blob(rng, 1.5); pr.append((v * [1, 1, .85] + [0, 0, 1.1], f))
    for i in range(4): v, f = blob(rng, 1.); z = v[:, 2]; pr.append((np.stack([v[:, 0] * (1.0 - .35 * z), v[:, 1] * (1.0 - .35 * z), z * 3.4 + 3.2], 1), f))
    ms = [mesh(f'gr{i}', v, f, G, smooth=False) for i, (v, f) in enumerate(pr)]
    for o in ms: o.hide_render = True
    for _ in range(n):
        x, y = rng.uniform(-100, 100), rng.uniform(-32, 70)
        if y > coast(x) + 5 and keep(x, y): put(ms[rng.integers(9)].data, (x, y, float(ground(x, y)) - .3), rng.uniform(0, 6), rng.uniform(.7, 1.3), 230)
def build_land():
    xs = np.linspace(-240, 240, 161); ys = np.linspace(-60, 190, 126); X, Y = np.meshgrid(xs, ys); C = coast(X); Z = ground(X, Y); d = Y - C; Z = np.where(d < 5, -.9 + .20 * np.clip(d + 4.5, -2, 9.5), Z + 1.0); v = np.stack([X, Y, Z], -1).reshape(-1, 3); n = len(xs); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ys) - 1) for i in range(n - 1)]
    k = NT('land'); at = k.attr('d'); c = k.mix(k.math('LESS_THAN', at, 5.6), '#5b4630', '#f0d9a2'); c = k.mix(k.math('LESS_THAN', at, .6), c, '#c9a878'); k.col(c); k.b.inputs['Roughness'].default_value = .95; o = mesh('land', v, F, k.m); o.data.attributes.new('d', 'FLOAT', 'POINT').data.foreach_set('value', d.ravel().astype('f')); o.pass_index = 231; return o
class Sea:
    def __init__(s, seed=2):
        from scipy.spatial import Delaunay
        rng = np.random.default_rng(seed); P = []; y = 14.; 
        while y > -900:
            st = 1.7 + max(0, -y - 20) * .042; hw = 70 + (-y + 20) * 1.1; nx = int(2 * hw / st / 1.5); x = np.linspace(-hw, hw, nx) + rng.uniform(-.42, .42, nx) * st * 1.5; P.append(np.stack([x, y + rng.uniform(-.40, .40, nx) * st], 1)); y -= st
        P = np.vstack(P); T = Delaunay(P).simplices; c = P[T].mean(1); ok = c[:, 1] < coast(c[:, 0]) + 1.5; T = T[ok]; a = P[T]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); T[cr < 0] = T[cr < 0][:, ::-1]; s.P = P
        k = NT('sea'); at = k.n('Attribute', attribute_name='rc'); r = k.n('ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; cs = ['#1d2270', '#2a2f94', '#3b2a86', '#171a55', '#2b4aa8', '#4a3596', '#101240', '#233a8c', '#5b45a8']; e = r.color_ramp.elements
        while len(e) < len(cs): e.new(.5)
        for i, q in enumerate(cs): e[i].position = i / len(cs)
        for i, q in enumerate(cs): e[i].color = (*hexc(q), 1)
        k.l(at.outputs['Fac'], r.inputs[0]); k.col(r.outputs[0]); k.b.inputs['Roughness'].default_value = .16; k.b.inputs['IOR'].default_value = 1.5; k.b.inputs['Specular IOR Level'].default_value = .8
        z = np.zeros(len(P)); s.o = mesh('sea', np.stack([P[:, 0], P[:, 1], z], 1), T, k.m, smooth=False); s.o.pass_index = 232; s.o.data.attributes.new('rc', 'FLOAT', 'FACE').data.foreach_set('value', rng.uniform(0, .999, len(T)).astype('f')); s.ph = rng.uniform(0, 6.28, len(P)); print('sea tris', len(T))
    def set(s, t, ripples=(), amp=1.):
        x, y = s.P.T; far = np.clip((-y - 10) / 200, 0, 1); a = (.16 + .55 * far) * amp; z = a * (np.sin(x * .33 + t * 1.6 + s.ph * .35) * .5 + np.sin(y * .41 - t * 2.1 + s.ph * .5) * .5 + .45 * np.sin(s.ph + t * 2.4)); z -= .12
        for (cx, cy, r, w, h) in ripples: d = np.hypot(x - cx, y - cy); z = z * (1 - .85 * np.exp(-(d / 9.) ** 2)) + h * np.exp(-((d - r) / w) ** 2) * np.cos((d - r) / w * 1.5)
        setv(s.o, np.stack([x, y, z], 1))
def emat(name, col, e):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*hexc(col), 1); em.inputs[1].default_value = e; o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(em.outputs[0], o.inputs[0]); return m
class Sun:
    """shattered sun: glowing shards with dark leading, 20 rays driven by the song's spectrum"""
    def __init__(s, C=SUN_C, R=SUN_R, face=None):
        s.C, s.R = np.array(C, float), R; s.face = face; pal = ['#ffd23f', '#ffab2e', '#ff7a1f', '#ffe48a', '#f2531f', '#ffc24a', '#ff9430', '#fff0b0']; s.m = [emat(f'sun{i}', c, e) for i, (c, e) in enumerate(zip(pal, (2.4, 1.9, 1.6, 2.9, 1.35, 2.2, 1.8, 3.2)))] + [emat('lead', '#1a0a12', 1.)]
        s.n = 20; s.o = None; s.build(np.zeros(10), 0)
    def build(s, band, spin, burst=0.):
        R = s.R; f = nrm(-s.C) if s.face is None else nrm(np.array(s.face, float)); up = np.array([0, 0, 1.]); sx = nrm(np.cross(up, f)); sy = np.cross(f, sx); V, F, Mi = [], [], []
        def add(P, m, d=0.):
            k = len(V)
            for x, y, *z in P: V.append(s.C + sx * x * R + sy * y * R + f * (((z[0] if z else 0) + d) * R))
            F.append(tuple(range(k, k + len(P)))); Mi.append(m)
        def lead(a, b, w=.011, d=.09): a, b = np.array(a[:2]), np.array(b[:2]); n = b - a; n = np.array([-n[1], n[0]]) / (np.linalg.norm(n) + 1e-9) * w; add([a - n, b - n, b + n, a + n], 8, d)
        rot2 = lambda p, a: (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a)) + tuple(p[2:])
        for k in range(s.n):
            a = 2 * math.pi * k / s.n + spin * .5; bi = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0][k % 20]; L = (1.80 if k % 2 == 0 else 1.44) + (.42 if k % 2 == 0 else .55) * float(band[bi]) + burst * .7; w = math.pi / s.n * .90; r0 = 1.07 + burst * .1; pt = lambda r, q: (r * math.cos(q), r * math.sin(q)); t, l, r, m = pt(L, a), pt(r0, a - w), pt(r0, a + w), pt(r0, a); add([l, t, m], 0 if k % 2 == 0 else 2); add([m, t, r], 1 if k % 2 == 0 else 4); lead(l, t); lead(r, t); lead(m, t, .007); lead(l, r, .009)
        Pp = [(-.50, -.05), (-.20, -.22), (-.32, -.52), (.02, -.50), (.08, -.16), (.34, -.40), (.52, -.10), (.22, .02), (.50, .22), (.18, .24), (.26, .52), (-.04, .50), (-.08, .16), (-.30, .40), (-.52, .22), (-.24, .08)]; Pp = [rot2((x * 1.0, -y * 1.0), spin) for x, y in Pp]; c0 = rot2((0, -.02), spin); nP = len(Pp)
        rim = lambda q: (lambda a: (math.cos(a), math.sin(a)))(q)
        for i in range(nP):
            a, b = Pp[i], Pp[(i + 1) % nP]; ra, rb = math.atan2(a[1] - c0[1], a[0] - c0[0]), math.atan2(b[1] - c0[1], b[0] - c0[0]); rb = rb if rb < ra else rb - 2 * math.pi
            if ra - rb > math.pi: rb += 2 * math.pi
            add([c0, b, a], (i * 5 + 1) % 8, .02); arc = [rim(ra + (rb - ra) * t) for t in np.linspace(0, 1, 6)]; add([a, b] + arc[::-1], (i * 3 + 2) % 8, 0); lead(c0, a); lead(a, b); lead(a, arc[0])
        for i in range(72): lead(rim(2 * math.pi * i / 72), rim(2 * math.pi * (i + 1.04) / 72), .016)
        cc = [(c0[0] + .085 * math.cos(q), c0[1] + .085 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 25)[:-1]]; add(cc, 7, .10); [lead(cc[i], cc[(i + 1) % 24], .009, .11) for i in range(24)]
        if s.o is None: s.o = mesh('sun', V, F, s.m, smooth=False); s.o.pass_index = 240; s.o.data.polygons.foreach_set('material_index', Mi); s.o.visible_diffuse = False; s.o.visible_shadow = False
        else: setv(s.o, V)
def sky(sc, sunC=SUN_C, strength=1.0):
    w = sc.world; t = w.node_tree; t.nodes.clear(); N = lambda ty, **k: (lambda q: [setattr(q, a, v) for a, v in k.items()] and q or q)(t.nodes.new('ShaderNode' + ty)); L = t.links.new; tc = N('TexCoord'); sd = nrm(np.array(sunC, float))
    dot = N('VectorMath', operation='DOT_PRODUCT'); L(tc.outputs['Generated'], dot.inputs[0]); dot.inputs[1].default_value = tuple(sd); ac = N('Math', operation='ARCCOSINE'); L(dot.outputs['Value'], ac.inputs[0]); dv = N('Math', operation='DIVIDE'); L(ac.outputs[0], dv.inputs[0]); dv.inputs[1].default_value = 1.75
    vo = N('TexVoronoi', feature='F1'); vo.inputs['Scale'].default_value = 5.; L(tc.outputs['Generated'], vo.inputs['Vector']); sp_ = N('SeparateColor'); L(vo.outputs['Color'], sp_.inputs[0]); jit = N('MapRange'); jit.inputs['To Min'].default_value = -.045; jit.inputs['To Max'].default_value = .045; L(sp_.outputs[0], jit.inputs['Value']); ad = N('Math', operation='ADD'); L(dv.outputs[0], ad.inputs[0]); L(jit.outputs[0], ad.inputs[1])
    r = N('ValToRGB'); e = r.color_ramp.elements; st = [(0, '#ffe9a0'), (.07, '#ffc653'), (.17, '#ff9331'), (.32, '#f2602a'), (.50, '#c43a4a'), (.70, '#7a2f78'), (1., '#33246e')]
    while len(e) < len(st): e.new(.5)
    for i, (p, c) in enumerate(st): e[i].position = p
    for i, (p, c) in enumerate(st): e[i].color = (*hexc(c), 1)
    L(ad.outputs[0], r.inputs[0]); nz = N('TexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 4; mp = N('Mapping'); mp.inputs['Scale'].default_value = (1, 1, 5); L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); mr = N('MapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .86; mr.inputs['To Max'].default_value = 1.12; L(nz.outputs[0], mr.inputs['Value'])
    sc_ = N('VectorMath', operation='SCALE'); L(r.outputs[0], sc_.inputs[0]); L(mr.outputs[0], sc_.inputs['Scale']); cam_bg = N('Background'); L(sc_.outputs[0], cam_bg.inputs[0]); cam_bg.inputs[1].default_value = 1.
    amb = N('Background'); amb.inputs[1].default_value = strength; sx = N('SeparateXYZ'); L(tc.outputs['Generated'], sx.inputs[0]); r2 = N('ValToRGB'); mr2 = N('MapRange'); mr2.inputs['From Min'].default_value = -.3; mr2.inputs['From Max'].default_value = 1; L(sx.outputs[2], mr2.inputs['Value']); L(mr2.outputs[0], r2.inputs[0]); e2 = r2.color_ramp.elements; e2[0].color = (*hexc('#a05a72'), 1); e2[1].color = (*hexc('#5a63d8'), 1); L(r2.outputs[0], amb.inputs[0])
    lp = N('LightPath'); mx = N('MixShader'); g = N('Math', operation='MAXIMUM'); L(lp.outputs['Is Camera Ray'], g.inputs[0]); L(lp.outputs['Is Glossy Ray'], g.inputs[1]); L(g.outputs[0], mx.inputs[0]); L(amb.outputs[0], mx.inputs[1]); L(cam_bg.outputs[0], mx.inputs[2]); o = N('OutputWorld'); L(mx.outputs[0], o.inputs[0])
def keylight(e=5.5, col='#ffb768', C=SUN_C): return sundir(tuple(-np.array(C)), e=e, col=hexc(col), ang=.035, name='key')

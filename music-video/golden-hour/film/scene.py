"""Scenes and the frame loop on top of engine.py. A shot is a function setup(S) -> fr(t): fr poses the hero, sets the camera and the beat at any (fractional) frame t."""
from engine import *
from scipy.ndimage import gaussian_filter1d
RZ = lambda d: rot((0, 0, 1), math.radians(d)); TOP = 25.
class Audio:
    """beat pulse, spectrum bands and voice level at a fractional frame"""
    def __init__(s, path): d = np.load(path); s.b = gaussian_filter1d(d['bands'].astype('f8'), 1.3, axis=0); s.v = gaussian_filter1d(d['vox'].astype('f8'), 1.5) if 'vox' in d else np.zeros(len(s.b)); s.per = float(d['per']) if 'per' in d else 12.; s.off = float(d['off']) if 'off' in d else 0.; s.lv = d['lv'].astype('f8') if 'lv' in d else None
    def _i(s, a, t): t = min(max(t, 0.), len(a) - 1.001); i = int(t); f = t - i; return a[i] * (1 - f) + a[i + 1] * f
    def bands(s, t): return np.asarray(s._i(s.b, t))
    def vox(s, t): return float(s._i(s.v, t))
    def level(s, t): return 1. if s.lv is None else float(s._i(s.lv, t))
    def kick(s, t):
        """soft pulse: rises over ~2 frames, falls over ~half a beat; never a one-frame flash"""
        u = (t - s.off + 1.2) % s.per; return min(u / 2.2, 1.) ** 1.5 * math.exp(-max(u - 2.2, 0) / 4.6) * s.level(t)
    def swing(s, t):
        """for big things like houses: up in 4 frames, down in 8, highest just after the beat, so that they swing and never jump"""
        u = (t - s.off + 2.6) % s.per * 12. / s.per; e = lambda q: q * q * (3 - 2 * q); return (e(u / 4.5) if u < 4.5 else 1 - e((u - 4.5) / 7.5)) * s.level(t)
SKYD = dict(p=(0, .07, .17, .32, .50, .70, 1.), c=('#ffe9a0', '#ffc653', '#ff9331', '#f2602a', '#c43a4a', '#7a2f78', '#33246e'), g=1., a0='#a05a72', a1='#5a63d8', fw='#ff9a3c', fc='#6a3f9e', rayc='#ff9c38', blo='#ff8a35')
CFGD = dict(mis=2.4, blur=0., wrap=2.2, envl=1., rays=.45, haze=.16, hx=1., bloom=1., fogd=190., ao=1.1, dot=10.5, dotk=1., hat=1., ink=1., bounce=.10, lens=0., lcr=9., ray=1., zf=None, star=0.)
class Prop:
    """anything with geometry rebuilt every frame"""
    def __init__(s, S, geo, idx): s.g = geo; s.S = S; s.m = None; s.idx = idx; s.hide = False
    def up(s):
        v = s.g.mesh()
        if s.m is None: s.m = Mesh(s.S.E, v, True); s.m.inst(I1(.5, s.idx))
        else: s.m.update(v)
class Scene:
    def __init__(s, E, A, hero=True, town=True, sea=True, sunC=SUN_C, sunR=SUN_R, amb=1., key=5., keyC=None, keycol='#ffb768', keep=None, hill=1., side=None, sp=6.4, seed=3, xr=(-105, 105), yr=(-34, 74), sky=None, green=210, extra=(), landz=0., **cfg):
        TERRAIN.update(hill=hill, side=side); s.E, s.A = E, A; s.sunC = np.array(sunC, float); s.kd = nrm(np.array(s.sunC if keyC is None else keyC, float)); s.kcol = lin(keycol) * key / math.pi; s.amb = amb; s.sky = {**SKYD, **(sky or {})}; s.cfg = {**CFGD, **cfg}; s.fills = []; s.glows = []; s.static = []; s.props = []; s.houses = None; s.marks = {}; s.pivot = None; s.bt = dict(f=0., eq=0., burst=0., spin=None, seat=None, amp=1., ripples=(), wave=None); k = keep or (lambda x, y: True); s.shc, s.shr = None, 75.; s.lit = 1.; s.pulse, s.ring = .6, 6.; s.ncast = []; s.heroes = []; s.exp = 1.; s.dirty = True; s.panel, s.bulb, s.glass, s.lwave, s.extra = 0., 1., 1., (0., 0., -1., 1.), extra; s.clip = (98., 982.)
        if town: s.build_town(k, seed, xr, yr, sp); s.build_green(k, green); s.add(land(), M=mat34((0, 0, landz)), idx=290)
        s.sea = SeaGeo() if sea else None; s.seam = None; s.sun = SunGeo(s.sunC, sunR); s.sunm = None; s.H = None
        if hero:
            if not hasattr(E, 'cpu'): E.cpu = HeroCPU()
            s.H = HeroGL(E, E.cpu); s.heroes = [s.H]
    # ---- building
    def add(s, v, M=None, rnd=.29, idx=320, cast=True): m = Mesh(s.E, v); m.inst(I1(rnd, idx, M)); m.cast = cast; s.static.append(m); return m
    def put(s, b, loc=(0, 0, 0), rz=0., sc=1., idx=320, rnd=.29): return s.add(bmesh(b), mat34(loc, rz, sc), rnd, idx)
    def build_town(s, keep, seed, xr, yr, sp):
        rng = np.random.default_rng(seed); pr = [bmesh(house(100 + i, i >= 13)) for i in range(18)]; cell = {}; I = [[] for _ in pr]; n = 0; s.hb = []
        for _ in range(9000):
            x, y = rng.uniform(*xr), rng.uniform(*yr)
            if y < coast(x) + 7.5 or not keep(x, y): continue
            c = (int(x // sp), int(y // sp))
            if any((x - a) ** 2 + (y - b) ** 2 < sp * sp for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cell.get((c[0] + i, c[1] + j), ())): continue
            cell.setdefault(c, []).append((x, y)); z = float(ground(x, y)); q = rng.integers(18); rz = rng.normal(0, .22) + (0 if rng.uniform() < .7 else math.pi / 2) + x * .006; sc = rng.uniform(.86, 1.12); I[q].append(np.r_[mat34((x, y, z), rz, sc).ravel(), (n * .61803) % 1., 400 + n % 620, 1., 0.]); n += 1
        for k, (x, y, z, rz, sc) in enumerate(s.extra): I[(k * 7 + 3) % 18].append(np.r_[mat34((x, y, z), rz, sc).ravel(), (k * .61803 + .2) % 1., 400 + n % 620, 1., 0.]); n += 1
        s.houses = []
        for v, i in zip(pr, I):
            if i: m = Mesh(s.E, v); m.base = np.array(i, 'f4'); m.inst(m.base); m.cast = True; s.houses.append(m)
        s.nh = n
    def build_green(s, keep, n):
        rng = np.random.default_rng(4); G = greens(rng); I = [[] for _ in G]
        for k in range(n):
            x, y = rng.uniform(-100, 100), rng.uniform(-32, 70)
            if y > coast(x) + 5 and keep(x, y): I[rng.integers(9)].append(np.r_[mat34((x, y, float(ground(x, y)) - .3), rng.uniform(0, 6), rng.uniform(.7, 1.3)).ravel(), rng.uniform(), 230 + k % 50, 1., 0.])
        for v, i in zip(G, I):
            if i: m = Mesh(s.E, v); m.base = np.array(i, 'f4'); m.inst(m.base); m.cast = True; s.static.append(m)
    def turn(s, rz, loc):
        """rotate the whole town about the origin, then move it"""
        A = np.eye(4); A[:3] = mat34(loc, rz)
        for m in s.houses + s.static:
            b = getattr(m, 'base', None); b = np.frombuffer(m.ib.read(64 * m.k), 'f4').reshape(-1, 16).copy() if b is None else b; M = np.tile(np.eye(4), (len(b), 1, 1)); M[:, :3] = b[:, :12].reshape(-1, 3, 4); M = A @ M; b[:, :12] = M[:, :3].reshape(-1, 12); m.base = b; m.inst(b)
    def fill(s, d, e, col): s.fills.append((nrm(-np.array(d, float)).astype('f4'), lin(col) * e / math.pi))
    def glow(s, col='#ffb040'): g = dict(pos=np.zeros(3), e=0., col=lin(col)); s.glows.append(g); return g
    def prop(s, geo, idx): p = Prop(s, geo, idx); s.props.append(p); return p.g
    # ---- per time sample
    def camera(s, loc, tgt, lens=35., roll=0., near=.12, off=(0., 0.)): s.cam = Cam(loc, tgt, lens, roll, near, off); return s.cam
    def pose(s, P, hero=None, **k):
        h = hero or s.H; s.pulse, s.ring = k.pop('pulse', s.pulse), k.pop('ring', s.ring); o = h.cpu.pose(P, **k); s.rec.setdefault(id(h), []).append(o); h.k = k; h.J = lambda n, tail=False, c=h.cpu: c.joint(n, tail)
        if h is s.H: j = h.cpu.joint; s.marks.update(head=j('head', True), headb=j('head'), chest=j('chest'), hips=j('hips'), footL=j('foot.L'), footR=j('foot.R'), handL=j('mid1.L'), handR=j('mid1.R')); q = [p for p in h.cpu.parts if p['n'] == 'hp_ring'][0]; r = o[q['off']:q['off'] + q['cnt'], :3]; l = h.cpu.R[q['off']:q['off'] + q['cnt'], 0] > 0; s.marks.update(cupL=r[l].mean(0), cupR=r[~l].mean(0)); q = [p for p in h.cpu.parts if p['n'] == 'lens'][0]; r = o[q['off']:q['off'] + q['cnt'], :3]; l = h.cpu.R[q['off']:q['off'] + q['cnt'], 0] > 0; s.marks.update(lensL=r[l].mean(0), lensR=r[~l].mean(0)); s.hR = np.asarray(k.get('R', np.eye(3))) @ h.cpu.Rp[0][h.cpu.rig.i['head']]
    def joint(s, n, tail=False): return s.H.cpu.joint(n, tail)
    HB = [f'{n}{i}.L' for n in ('index', 'mid', 'ring', 'pinky', 'thumb') for i in (1, 2, 3)] + ['hand.L']
    def hand(s):
        """remember the finger bones of this pose, for the drawn knuckles and nails"""
        c = s.H.cpu; s._hb = [(c.joint(n), c.joint(n, True), c.Rp[0][c.rig.i[n]] @ np.array(c.rig.t[c.rig.i[n]] - c.rig.h[c.rig.i[n]])) for n in s.HB]
    def handmarks(s, cm):
        o = []
        for a, b, _ in s._hb: p, q = cm.proj(a), cm.proj(b); d = nrm(b - a); v = nrm((a + b) / 2 - cm.loc); k = float(d @ v); o.append([*p, *q, math.sqrt(max(0., 1 - k * k)), k])
        return np.array(o)
    def beat(s, f, **k): s.bt.update(f=f, **k)
    def mark(s, **k): s.marks.update(k)
    def flush(s):
        """build this frame's moving world geometry"""
        b = s.bt; f = b['f']; E = s.E; bands = s.A.bands(f); v = s.sun.build(bands, f / 240 * 1.2 if b['spin'] is None else b['spin'], b['burst'])
        if s.sunm is None: s.sunm = Mesh(E, v, True); s.sunm.inst(I1(.5, 240))
        else: s.sunm.update(v)
        if s.sea:
            v = s.sea.at(b['seat'] if b['seat'] is not None else f / 24., b['ripples'], b['amp'], b['wave'])
            if s.seam is None: s.seam = Mesh(E, v, True); s.seam.inst(I1(.5, 232))
            else: s.seam.update(v)
        if s.houses is not None:
            for m in s.houses:
                I = m.base
                if b['eq']:
                    I = I.copy(); l = I[:, [3, 7]]; d = np.hypot(l[:, 0], l[:, 1] + 10); ph = f - d * .055; a = b['eq'] * (.55 + .9 * bands[np.abs(l[:, 0] * 7 + l[:, 1] * 3).astype(int) % 10])
                    lim = s.cfg.get('sway', 30.) * np.linalg.norm(I[:, [3, 7, 11]] - s.cam.loc, axis=1) * 36. / s.cam.lens / (960. * np.abs(I[:, 10]) * m.hi[2]); a = a / np.sqrt(1 + (a / lim) ** 2)      # never more than about 30 px on the screen, however near a house is
                    k = np.array([s.A.swing(max(q, 0.)) for q in ph]) * a; q = 1 - .14 * k; I[:, [0, 1, 4, 5]] *= q[:, None]; I[:, 10] *= 1 + .50 * k
                m.cur = I
        for p in s.props:
            if hasattr(p.g, 'eye'): p.g.eye = getattr(s, 'eyes', None)
            p.up()
    def frame(s, fr, f, N=8, shutter=.5, layers=(None, None), fin=None, raw=False, info=None):
        """one finished 8-bit frame (H, W, 3) at time f"""
        E = s.E; W, H = E.W, E.H; c = E.c; t0, t1 = f - shutter / 2, f + shutter / 2; s.rec = {}; fr(t0); camA = s.cam; s.t = t0; mA = dict(s.marks); fr(t1); camB = s.cam; s.eyes = (camA.loc, camB.loc, 960. * (camA.lens + camB.lens) / 36., max(shutter, 1e-3)); s.flush(); C = {**s.cfg}; K = s.sky; s.C = C
        for h in s.heroes:
            r = s.rec.get(id(h))
            if r: h.data(r[0], r[-1])
        cm = camA.lerp(camB, .5).setup(W, H); s.camM = cm; s.m2 = {k: cm.proj((np.asarray(mA.get(k, v)) + np.asarray(v)) / 2) for k, v in s.marks.items() if np.shape(v) == (3,)}; s.w2 = {k: np.asarray(v, float) for k, v in s.marks.items() if np.shape(v) == (3,)}; s.m2['sun'] = cm.proj(s.sun.C); s.m2.update(hb=s.handmarks(cm).ravel(), fp=1920 / 2 / cm.tx) if getattr(s, '_hb', None) else None; q = cm.proj(s.sun.C + cm.u * s.sun.R); s.m2['sunR'] = float(np.hypot(*(q[:2] - s.m2['sun'][:2]))); s.marks = {}
        # ---- shadows
        hc = np.array(s.rec[id(s.H)][-1][:, :3].mean(0)) if s.H is not None and id(s.H) in s.rec else cm.loc + cm.f * 8; hc = hc if getattr(s, 'nearc', None) is None else np.array(s.nearc, float); ctr = hc if s.shc is None else np.array(s.shc, float); L1 = ortho(ctr, -s.kd, s.shr, 420.); nr = C.get('shn', 2.4); L0 = ortho(hc, -s.kd, nr, 60.); r1, r0 = 2 * s.shr / 4096, 2 * nr / 2048
        c.enable(mgl.DEPTH_TEST); c.depth_func = '<='; c.disable(mgl.CULL_FACE); bounce = s.houses is not None and s.bt['eq'] != 0
        if s.dirty or bounce or s.shc is None:
            fb = E.sm[1][1]; fb.use(); fb.clear(depth=1.); E.U(E.pwd, VP=L1)
            for m in s.static:
                if m.cast: m.inst(m.base) if hasattr(m, 'base') else None; m.draw(E.pwd)
            for m in s.houses or []: m.inst(m.cur); m.draw(E.pwd)
            s.dirty = False
        fb = E.sm[0][1]; fb.use(); fb.clear(depth=1.); E.U(E.pwd, VP=L0); E.U(E.phd, VP=L0); [h.draw(E.phd, .5) for h in s.heroes if not getattr(h, 'nocast', False)]; [m.draw(E.pwd) for m in s.static if m.cast and not hasattr(m, 'base')]
        # ---- light rig
        nf = min(len(s.fills), 4); FD_, FC_ = np.zeros((4, 3), 'f4'), np.zeros((4, 3), 'f4')
        for i, (d, q) in enumerate(s.fills[:4]): FD_[i], FC_[i] = d, q
        PP_, PC_ = np.zeros((4, 3), 'f4'), np.zeros((4, 3), 'f4')
        for i, g in enumerate(s.glows[:4]): PP_[i], PC_[i] = g['pos'], g['col'] * g['e'] / (4 * math.pi ** 2)
        a0, a1 = lin(K['a0']) * s.amb, lin(K['a1']) * s.amb; sx, sy, sf = s.sun.frame(); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], 'f4'); G = dict(KDIR=s.kd.astype('f4'), KCOL=s.kcol, AMB0=a0, AMB1=a1, FDIR=FD_, FCOL=FC_, NF=nf, PPOS=PP_, PCOL=PC_, NP=min(len(s.glows), 4), SUND=nrm(s.sun.C).astype('f4'), SKYC=np.array([lin(q) for q in K['c']]), SKYP=np.array(K['p'], 'f4'), SKYG=float(K['g']), SUNO=s.sun.C.astype('f4'), SUNX=sx.astype('f4'), SUNY=sy.astype('f4'), SUNF=sf.astype('f4'), SUNR=float(s.sun.R), SUNON=0. if getattr(s.sun, 'off', False) else 1., PULSE=float(s.pulse), RING=float(s.ring), LITK=float(s.lit), PANEL=float(s.panel), BULBK=float(s.bulb), GLASSK=float(s.glass), LW=tuple(map(float, s.lwave)), STARK=float(C['star']), STARP=float(cm.tx * 2 / W * 1.25), TIME=float(f / 24.), FOGD=float(C['fogd']), HAZE=float(C['haze']))
        E.nz.use(8); E.sky.use(9); E.emb.use(10); E.stx.use(11)
        for p in (E.pw, E.ph, E.rpw, E.rph, E.spr, E.sh): E.U(p, NZ=8, SKY=9, EMB=10, SUNT=11, **G)
        c.disable(mgl.BLEND)
        # ---- flat sun picture + water mirror
        E.sfb.use(); E.sfb.clear(0, 0, 0, 0, depth=1.); M = np.eye(4); q = s.sun.R * 2.6; M[0, :3], M[1, :3], M[2, :3] = sx / q, sy / q, -sf / (q * 4); M[:3, 3] = -M[:3, :3] @ s.sun.C; E.U(E.spr, VP=M); s.sunm.draw(E.spr); E.stx.build_mipmaps(); E.stx.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR); E.stx.repeat_x = E.stx.repeat_y = False
        vis = s.cull(cm)
        mir = E.rms or E.rfb; mir.use(); mir.clear(0, 0, 0, 0, depth=1.)
        if s.sea:
            R = np.diag([1., 1., -1., 1.]); w0 = getattr(s, 'w0', -.12); R[2, 3] = 2 * w0; VP = cm.VP @ R; eye = cm.loc * [1, 1, -1] + [0, 0, 2 * w0]; fl = np.array([.62, .20, .10], 'f4')
            for p in (E.rpw, E.rph): E.U(p, VP=VP, EYE=eye.astype('f4'), ZCLIP=w0 + .02, FOGL=fl)
            for m, I in s.cull(None): m.inst(I); m.draw(E.rpw)
            for p in s.props:
                if not p.hide and p.m: p.m.draw(E.rpw)
            for h in s.heroes:
                if not getattr(h, 'shadow_only', False): h.draw(E.rph, .5)
            if E.rms: c.copy_framebuffer(E.rfb, E.rms)
            if E.rmip: E.rt.build_mipmaps(); E.rt.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
        # ---- sub-frames: every one has its own time and its own sub-pixel offset
        vis = s.order(vis, cm); E.af.use(); E.af.clear(0, 0, 0, 0); ha = s.m2.get('chest'); zf = C['zf'] or (ha[2] if ha is not None and ha[2] > 0 else 60.); su = s.m2['sun']; px = H / 1080.; hs = s.H; hR = getattr(s, 'hR', np.eye(3)); lcx, lcz = hR[:, 0].astype('f4'), hR[:, 2].astype('f4')
        S1 = dict(RES=(float(W), float(H)), WGT=1. / N, PXS=px, AOR=float(C['ao']), BOUNCE=float(C['bounce']), S0R=(float(r0), float(r1)), HX=float(C['hx']), ZF=float(zf), RAYK=1., FOGW=hx(K['fw']), FOGC=hx(K['fc']), DOTP=float(C['dot']), DOTK=float(C['dotk']), HATK=float(C['hat']), INKK=float(C['ink']), LENSM=float(C['lens']), LCR=float(C['lcr']), LCX=lcx, LCZ=lcz, TEX=float(f), L0=L0, L1=L1, G0=0, G1=1, G2=2, REFL=3, S0=4, S1=5)
        lc = np.array([s.w2['lensL'], s.w2['lensR']], 'f4') if 'lensL' in s.w2 else np.zeros((2, 3), 'f4')
        VA, VB = camA.setup(W, H).VP, camB.setup(W, H).VP; cl = s.clip; S1.update(VPA=VA, VPB=VB, CLIPY=(0., float(H)) if cl is None else (H - cl[1] * px, H - cl[0] * px))
        for k in range(N):
            u = (k + .5) / N; jit = (halton(k + 1, 2) - .5, halton(k + 1, 3) - .5); cam = camA.lerp(camB, u).setup(W, H, jit); eye = cam.loc.astype('f4'); fw = cam.f.astype('f4'); E.gf.use(); E.gf.clear(0, 0, 0, 0, depth=1.); c.enable(mgl.DEPTH_TEST); c.disable(mgl.BLEND)
            for p in (E.pw, E.ph): E.U(p, VP=cam.VP, EYE=eye, FWD=fw, VPA=VA, VPB=VB, RES=(float(W), float(H)))
            for h in s.heroes:
                if not getattr(h, 'shadow_only', False): h.draw(E.ph, u)
            for p in s.props:
                if not p.hide: p.m.draw(E.pw)
            for m in vis: m.draw(E.pw)
            if s.sea: s.seam.draw(E.pw)
            if not s.sun.hide: s.sunm.draw(E.pw)
            c.disable(mgl.DEPTH_TEST); c.enable(mgl.BLEND); c.blend_func = mgl.ONE, mgl.ONE; E.g[0].use(0); E.g[1].use(1); E.g[2].use(2); E.rt.use(3); E.sm[0][0].use(4); E.sm[1][0].use(5); sp2 = cam.proj(s.sun.C, W, H); suns = (float(sp2[0]), float(H - sp2[1])) if sp2[2] > 0 else (W * .5, 2. * H); E.U(E.sh, EYE=eye, FWD=fw, RGT=cam.r.astype('f4'), UPV=cam.u.astype('f4'), JIT=(jit[0] + cam.off[0] * W / 2, jit[1] + cam.off[1] * H / 2), TT=(float(cam.tx), float(cam.ty)), SUB=k, SUNS=suns, LCU=lc, **S1); E.af.use(); E.fq[id(E.sh)].render(mgl.TRIANGLES)
        c.disable(mgl.BLEND); E.full(E.p['GAP'], E.gapf, dict(A0=E.raw[0], A1=E.raw[1], A2=E.raw[2], A3=E.raw[3]), RES=(float(W), float(H)), PXS=px, NS=float(N)); return s.finish(C, K, layers, fin or {}, f)
    def order(s, vis, cam):
        """near things first, so hidden surfaces are never shaded: single pieces, houses in three distance rings, plants, ground"""
        a, b, z = [], [[], [], []], []
        for m, I in vis:
            if m.k is not None and hasattr(m, 'cur'):
                d = np.linalg.norm(I[:, [3, 7, 11]] - cam.loc, axis=1); h = m.__dict__.setdefault('ring', [m.twin() for _ in range(3)])
                for q, (t, sel) in enumerate(zip(h, (d < 28, (d >= 28) & (d < 75), d >= 75))):
                    if sel.any(): J = I[sel]; t.inst(J[np.argsort(d[sel])]); b[q].append(t)
            else: m.inst(I); (z if m.n > 60000 or len(I) > 1 else a).append(m)
        return a + b[0] + b[1] + b[2] + sorted(z, key=lambda m: m.n)
    def cull(s, cam):
        o = []
        for m in (s.houses or []) + s.static:
            I = m.cur if hasattr(m, 'cur') else getattr(m, 'base', None)
            if I is None: o.append((m, m.one if hasattr(m, 'one') else m.__dict__.setdefault('one', np.frombuffer(m.ib.read(64 * m.k), 'f4').reshape(-1, 16).copy()))); continue
            if cam is not None:
                M = I[:, :12].reshape(-1, 3, 4); p = M[:, :, :3] @ m.ctr + M[:, :, 3]; r = m.rad * np.linalg.norm(M[:, :, 2], axis=1) * 1.35; d = p - cam.loc; z = d @ cam.f; x, y = np.abs(d @ cam.r) - z * cam.tx * (1 + abs(cam.off[0])), np.abs(d @ cam.u) - z * cam.ty * (1 + abs(cam.off[1])); I = I[(z > -r) & (x < r * math.hypot(1, cam.tx) * 1.05) & (y < r * math.hypot(1, cam.ty) * 1.05)]
            o.append((m, I))
        return o
    def flare(s, C, W, H):
        """screen spot where the sun's azimuth meets the water line: x, y (GL pixels), strength, streak length"""
        a = C.get('flare', 0.); d = nrm(s.sun.C * [1, 1, 0]); q = s.camM.proj(s.camM.loc * [1, 1, 0] + d * 0 + s.sun.C * [1, 1, 0] - s.camM.loc * [1, 1, 0] + [0, 0, -.1])
        return (float(q[0] * W / 1920), float(H - q[1] * H / 1080), float(a if q[2] > 0 else 0.), float(C.get('flareL', 560.)))
    def finish(s, C, K, layers, fin, f):
        E = s.E; W, H = E.W, E.H; P = E.p; q, e = E.q, E.e; R = dict(RES=(float(W), float(H)), PXS=H / 1080.); A = dict(A0=E.a[0], A1=E.a[1], A2=E.a[2]); hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], 'f4'); su = s.m2['sun']; sc = (su[0] * W / 1920, H - su[1] * H / 1080) if su[2] > 0 else (W * .5, 2. * H)
        E.full(P['PLATE'], E.bf[0], A, BLUR=float(C['blur']) * 1.9, **R); E.full(P['FILL'], E.bf[1], dict(B1=E.b[1]), **R); w, h = W // 4, H // 4; Rq = dict(RES=(float(w), float(h)), PXS=1.); E.full(P['SRC'], E.qf0, A, **Rq); a = 0
        for k in range(6): b = 2 if a != 2 else 3; E.full(P['ZOOM'], E.qf[b], dict(T=q[a]), C=(sc[0] / W, sc[1] / H), Z=1 + .035 * 1.7 ** k, **Rq); a = b
        ry = q[a]; g = lambda t, o, tmp, fo, ft, sg, Rr: (E.full(P['GAUS'], ft, dict(T=t), DIR=(1., 0.), SG=float(sg), **Rr), E.full(P['GAUS'], fo, dict(T=tmp), DIR=(0., 1.), SG=float(sg), **Rr)); g(q[0], q[5], q[4], E.qf[5], E.qf[4], 5., Rq); g(q[1], q[7], q[6], E.qf[7], E.qf[6], C['wrap'], Rq); Re = dict(RES=(float(W // 16), float(H // 16)), PXS=1.); g(q[5], e[1], e[0], E.ef[1], E.ef[0], 3.8, Re); g(e[1], e[3], e[2], E.ef[3], E.ef[2], 10.2, Re)
        E.full(P['COMB'], E.pf, dict(B2=E.b[2], A0=E.a[0], A1=E.a[1], A2=E.a[2], RY=ry, G1T=q[5], G2T=e[1], G3T=e[3], WR=q[7]), DM=float(C['mis']), RAYS=float(C['rays']), BLOOM=float(C['bloom']), SUNS=sc, RAYC=hx(K['rayc']), BLOC=hx(K['blo']), FLH=hx(C.get('flh', '#ff8a3c')), FLC=hx('#fff0c8'), FLR=s.flare(C, W, H), POPK=float(getattr(s, 'popk', 1.)), **R); return None if fin == 'plate' else compose(E, layers, fin)
def compose(E, layers=(None, None), fin=None, pic=None):
    """picture + layers + mat + grade -> uint8 (H, W, 3) RGB"""
    if E.pap is None:
        import fx; b = fx.paper(); E.pap = E.c.texture((1920, 1080), 3, (b * 255 + .5).astype('u1').tobytes()); E.pap.filter = (mgl.LINEAR, mgl.LINEAR); r = np.random.default_rng(1); n1 = cv2.resize(r.random((120, 200)).astype('f4'), (1920, 1080), interpolation=cv2.INTER_CUBIC); n2 = cv2.GaussianBlur(r.random((1080, 1920)).astype('f4'), (0, 0), 1.1); n2 = np.clip((n2 - n2.mean()) / n2.std() * .16 + .5, 0, 1); E.txr = E.c.texture((1920, 1080), 2, (np.clip(np.stack([n1, n2], -1), 0, 1) * 255).astype('u1').tobytes()); E.txr.filter = (mgl.LINEAR, mgl.LINEAR)
    for i, L in enumerate(layers):
        if L is None:
            if E.dirty[i]: E.lay[i].write(E.zero); E.dirty[i] = False
        else: L.s.flushAndSubmit(); E.lay[i].write(np.ascontiguousarray(L.a).tobytes()); E.dirty[i] = True
    F = dict(SC=1., ROT=0., OFS=(0., 0.), LIFT0=0., GRAIN=.045, VIG=.32, CON=.055, SAT=1.10, FADE=0., FADEC=np.zeros(3, 'f4'), WIN=(0., 138., 1920., 942.), WAMT=1., WIPE=0., WIPC=np.array([1, .776, .298], 'f4'), WIPG=(.5, 1., 46., 1.)); F.update(fin or {}); s = E.H / 1080.; F['OFS'] = (F['OFS'][0] * s, -F['OFS'][1] * s); F = {k: tuple(map(float, v)) if isinstance(v, tuple) else (float(v) if np.isscalar(v) else v) for k, v in F.items()}
    E.full(E.p['FINAL'], E.of, dict(PIC=pic or E.pic, U0=E.lay[0], U1=E.lay[1], PAPER=E.pap, TEXR=E.txr), RES=(float(E.W), float(E.H)), PXS=s, **F); return np.frombuffer(E.of.read(components=3), 'u1').reshape(E.H, E.W, 3)[::-1]
def show(p, im): cv2.imwrite(p, im[..., ::-1])

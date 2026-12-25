"""Third part: grey world, roof run, boat, equaliser town, tunnel of suns, record, dream and whale, new sun, water dance, ending"""
from film2 import *; import film2 as F2
SEAK = dict(town=False, mis=1.8, haze=.12)
def greywave(E, A):
    """the sun is gone: colour leaves the town"""
    S = Scene(E, A, hero=False, sunC=(26, -430, 20), sunR=70, key=3.6, amb=.9, hill=.45, sp=5.7, yr=(-34, 62), side=lambda x, y: .5 * bay(x * .8, y), rays=.5, flare=.5, mis=1.8, sky=SKYD, panel=.0); S.fill((-.3, -1, -.55), 1.6, '#9a86ff'); S.add(clouds(8, (-260, -620, 70), (320, -500, 150), 12, ('#d99a86', '#b98a94', '#9a86a8', '#c8a8a0'), 1.2), idx=300, cast=False); S.shc = (0, 5, 12); S.shr = 92.
    def fr(t): u = t / 72.; q = ease(u * 1.15); light(S, C=(26, -430, 22 - 132 * q), key=3.6 * (1 - .75 * q), col=mixh('#ff8f4c', '#a9b8e6', q), amb=.9 + .12 * q, keyC=(26, -430, 40 + 160 * q)); S.sky = mixs(SKYD, GREY, q); S.panel = .75 * (1 - .8 * ease((u - .3) / .6)); S.beat(t, eq=.25 * (1 - q)); S.cfg['flare'] = .5 * (1 - ease(u * 2.4)); S.camera((3 - 5 * u, 56 - 3 * u, 32.6 - 1.0 * u), (4, -60, 12.5 - 1.5 * u), 27, -2 + 3 * u)
    return S, fr
def runfront(E, A):
    """over the roofs towards the camera; the last glow behind him"""
    S = Scene(E, A, sunC=(-120, -430, 60), sunR=92, key=4.2, amb=1.05, keep=lambda x, y: y < 0 or y > 17, hx=1.2, rays=0., mis=2.2, haze=.24); S.fill((-1, .25, -.28), 2.2, '#a08cff'); S.fill((-.4, 1, -.2), 1.2, '#ff9a5a'); y0 = 8.4; b = B(); rng = np.random.default_rng(15); X = 16.
    for i in range(9): wd = (8.3, 7.4, 8.9, 7.8, 8.2, 8.5)[i % 6]; terrace(b, X - wd, X, 5.6, 11.4, TOP, rng, .9); [planter(b, (X - wd * q, yy, TOP), rng, rng.uniform(.6, .9)) for q, yy in ((rng.uniform(.1, .4), 6.05), (rng.uniform(.6, .9), 10.9))]; antenna(b, (X - wd * .5, 11.0, TOP), rng.uniform(1.8, 2.6)); X -= wd + 1.5
    for i, dx in enumerate(np.arange(12, -50, -5.6)): [b.box((dx, yy, TOP + 1.65), (.07, .07, 3.3), 'trim') for yy in (5.7, 11.3)]; lights(b, (dx, 5.7, TOP + 3.25), (dx, 11.3, TOP + 3.25), 9, .5, .06)
    S.put(b); Sh = S.prop(ShardGeo(120, (-44, 3, TOP + .2), (14, 13, TOP + 4.4), (.05, .012, .004)), 242)
    def fr(t):
        ph = t / 12.; x = 5. - STRIDE * ph; k = A.kick(t); u = t / 72.; S.pose(run(ph), loc=(x, y0, TOP + .02 + .055 * max(0, math.sin(4 * math.pi * (ph - .30)))), R=RZ(-90), wind=(1.25, .2, .12), time=t / 24, pulse=.6 + 1.4 * k, ring=4 + 5 * k); S.beat(t, eq=.6); Sh.set(t); S.camera((x - 3.9 + .5 * u, y0 - .95 + .9 * u, TOP + .55 + .45 * u), (x + .2, y0 + .05, TOP + 1.12), 29, 4 - 6 * u)
    return S, fr
def drift(cam):
    """alone in the little boat, out where the ocean ends"""
    def make(E, A):
        sg = -1. if cam == 'front' else 1.; S = Scene(E, A, **{**SEAK, **dict(sunC=dict(back=(0, -430, 62), side=(-425, -205, 58), front=(60, 430, 90))[cam], sunR=dict(back=104, side=92, front=80)[cam], key=4.9, amb=1.05, rays=.6 if cam != 'front' else 0., flare=.6 if cam == 'back' else 0., hx=1.12, shn=3.2, sky=None if cam != 'front' else DAWN)}); S.fill((-.3, -1, -.3) if cam != 'side' else (-1, .2, -.3), 2.3, '#a490ff'); S.fill((.6, -.7, -.2) if cam != 'side' else (-.7, -.7, -.2), 1.3, '#ff9a5a'); F_ = RZ(180) if sg < 0 else np.eye(3)
        if cam != 'side': S.add(clouds(12, (-300, -640, 40), (300, -500, 130), 9, ('#ffcfa0', '#f7a48a', '#e58a9a', '#ffe2bd') if sg < 0 else ('#ff9a62', '#f0785a', '#d8586a', '#ffb878'), 1.4), idx=300, cast=False)
        Bo = S.prop(RigidGeo(boat()), 300); Bd = S.prop(BirdGeo(12, (20, -300, 40), (60, 20, 12), 11), 241); Y0 = -120.
        def fr(t):
            k = A.kick(t); b = t / 12.; u = t / 96.; y = Y0 - .020 * t * sg; z = .10 + .05 * math.sin(t * .075); ro = F_ @ rot((0, 1, 0), math.radians(3.2 * math.sin(t * .060))) @ rot((1, 0, 0), math.radians(2.4 * math.sin(t * .047 + 1.))); Bo.set((0, y, z), ro, 1.12); w = (-.1, .5 * sg, .1)
            if cam == 'back': P = blend(listen(b, .45), {**base(0, .03, -5), **WD, 'wl.L': (.50, -.06, .10), 'wl.R': (.50, -.06, .10), 'head': (-12, 0, 0)}, ease((t - 30) / 26.)); q = ro @ v3(.0, -.35, -.10) * 1.12 + v3(0, y, z); S.pose(P, loc=q, R=ro, wind=w, time=t / 24, pulse=.6 + k, ring=4 + 5 * k)
            else: P = {**sit(b, .25), 'wl.L': (.26, .10, -.42), 'wl.R': (.26, .10, -.42), 'head': (-4 + 6 * hit(b), 2, 4)}; q = ro @ v3(.0, .75, .29 + .16 - .93 * .985) + v3(0, y, z); S.pose(P, loc=q, R=ro, wind=w, time=t / 24, pulse=.6 + k, ring=4 + 5 * k)
            rp = [(0., y, (t - b0) * .30 + .8, 1.1, .16 * math.exp(-(t - b0) / 30.) * min((t - b0) / 4., 1.)) for b0 in range(-36, 97, 24) if t >= b0]; S.beat(t, burst=.05 * k, ripples=rp, amp=.6); Bd.set(t)
            if cam == 'back': S.camera((1.5 - 1.1 * u, y + 5.6 + 2.6 * u, 1.30 + .5 * u), (.1, y - 20, 3.1 + .3 * u), 25, 2.5 - 2.5 * u)
            elif cam == 'side': S.camera((5.2 - .6 * u, y + 1.9 - 1.0 * u, 1.0), (-1.2, y - .75 - .1 * u, 1.18), 29, -2 + 2 * u)
            else: S.camera((1.6 - 1.2 * u, y + 4.6, 1.25 + .2 * u), (-.05, y - .3, 1.08), 31, 3 - 3 * u)
        return S, fr
    return make
def eqtown(E, A):
    """the whole front row jumps like the bars of an equaliser"""
    S = Scene(E, A, hero=False, sunC=(-120, -430, 130), key=5.2, amb=1.05, rays=0., haze=.26, mis=1.8, fogd=230., sway=85.); S.fill((-.3, .9, -.4), .8, '#9a86ff'); S.shc = (0, 5, 8); S.shr = 80.; Bd = S.prop(BirdGeo(14, (0, -40, 24), (26, 10, 6), 14), 241);
    def fr(t): u = t / 96.; S.beat(t, eq=1.8); Bd.set(t); S.camera((-30 + 34 * u, -50 + 3 * u, 4.2 + 1.6 * u), (-17 + 34 * u, 2, 8.6), 33, -5 + 3 * u)
    return S, fr
class TunG(TunnelGeo):
    def __init__(s, *a, face=(0, 1, 0), **k): super().__init__(*a, **k)
def tunnel(E, A):
    """through rings of broken suns"""
    S = Scene(E, A, town=False, sea=False, sunC=(0, -430, 40), sunR=30, key=3.2, amb=1.0, rays=.9, haze=0., mis=2.4, blur=1.1, sky=dict(p=(0, .08, .20, .36, .54, .74, 1.), c=('#ff9a4a', '#e2566a', '#a03c8c', '#5b34a0', '#352a8c', '#221f6a', '#15144a'), g=1., a0='#8a4a8c', a1='#5a58c8', fw='#ff9050', fc='#5b34a0', rayc='#ffb04a', blo='#ff9a3e'), star=.8, shn=2.0, zf=3.4); Z = 60.; Tn = S.prop(TunnelGeo(A, 11, 9., 4.6), 243); Sh = S.prop(ShardGeo(640, (-7, -168, Z - 6), (7, 12, Z + 7), (0, .05, 0), size=(.03, .12)), 242); gl = S.glow('#ffb24a'); g2 = S.glow('#ff7a4a'); S.fill((0, -1, -.1), 2.6, '#a47aff'); S.fill((0, .6, -1), 1.0, '#ffb070'); S.popk = 0.
    def fr(t):
        k = A.kick(t); b = t / 12.; u = t / 96.; sw = math.sin(t * .055); hv = math.sin(t * .041 + .8); off = .75 * t + 1.75 + .35 * math.sin(math.pi * 2 * b); p = v3(.55 * sw, -off, Z + .25 * hv); P = {**GLIDE, 'hips': (30, 6 * sw, 0), 'chest': (10, 4 * sw, 0), 'head': (-34, 0, -8 * sw), 'wl.L': (.44, .22 + .05 * sw, .10), 'wl.R': (.44, .22 - .05 * sw, .10)}; S.pose(P, loc=p + v3(0, .5, -.55), R=RZ(0) @ rot((0, 1, 0), math.radians(-14 * math.cos(t * .055))) @ rot((1, 0, 0), math.radians(38)), wind=(-.1 * sw, 1.35, .1), time=t / 24, pulse=.8 + 1.2 * k, ring=6); Tn.set(t, off, (0, 9. - off, Z + .35)); Sh.set(t); S.beat(t, burst=.10 * k); gl.update(pos=(0, -3.5 - off, Z + 2.4), e=60 * (.85 + .3 * k)); g2.update(pos=(0, 3.5 - off, Z - 2.2), e=30.); S.camera((-.9 + 1.5 * u, 4.4 - .5 * u - off, Z + .95 - .5 * u), (p[0] * .55, -9. - off, Z + .28), 21, -8 + 16 * u)
    return S, fr
def disc(b, c, r0, r1, m, n=48, z=0., r=.5):
    c = np.array(c, float); a = np.linspace(0, 2 * math.pi, n + 1); pt = lambda q, t: c + [q * math.cos(t), q * math.sin(t), z]
    for i in range(n): b.face([pt(r0, a[i]), pt(r1, a[i]), pt(r1, a[i + 1]), pt(r0, a[i + 1])] if r0 > 0 else [pt(0, 0), pt(r1, a[i]), pt(r1, a[i + 1])], m, r)
def ringwall(b, c, r, z0, z1, m, n=48):
    c = np.array(c, float); a = np.linspace(0, 2 * math.pi, n + 1); [b.face([c + [r * math.cos(a[i]), r * math.sin(a[i]), z0], c + [r * math.cos(a[i + 1]), r * math.sin(a[i + 1]), z0], c + [r * math.cos(a[i + 1]), r * math.sin(a[i + 1]), z1], c + [r * math.cos(a[i]), r * math.sin(a[i]), z1]], m) for i in range(n)]
def vinyl(E, A):
    """the sun is the record"""
    S = Scene(E, A, hero=False, town=False, sea=False, keyC=(-300, -200, 190), sunC=(-120, -430, 90), sunR=60, key=4.6, amb=.95, mis=2.0, blur=2.2, rays=0., haze=0., zf=1.25, ao=.35, shn=1.6, dot=10., hx=1.1); Z = 30.; b = B(); o = v3(0, 0, Z); b.box(o + [.16, 0, -.13], (2.36, 1.86, .20), 'roofA', 'pane'); b.box(o + [.16, 0, -.25], (2.42, 1.92, .06), 'cream'); ringwall(b, o, .845, -.03, .035, 'cream'); disc(b, o, 0, .845, 'cream', z=.035); ringwall(b, o, .80, .035, .055, 'trim'); disc(b, o, .0, .80, 'trim', z=.055)
    for q in np.arange(.47, .79, .035): disc(b, o, q, q + .006, 'pane', 72, z=.0565)
    b.box(o + [1.08, .62, .02], (.30, .30, .12), 'cream'); b.box(o + [1.08, .62, .12], (.16, .16, .14), 'trim')
    for i in range(3): b.box(o + [1.12, -.30 - .20 * i, -.005], (.18, .10, .05), ('shut', 'roofA', 'cream')[i])
    for q in range(4): lights(b, o + [-6, 5 + q * 1.4, .55 + .5 * q], o + [6, 4.6 + q * 1.5, .35 + .6 * q], 20, .5, .075)
    S.put(b); arm = B(); L = 1.14; seg(arm, (0, 0, 0), (0, -L, 0), .035, 'cream'); arm.box((0, .16, 0), (.10, .16, .10), 'trim'); arm.box((0, -L - .05, -.02), (.10, .17, .05), 'roofA'); arm.box((0, -L - .10, -.06), (.02, .02, .06), 'cream'); Ar = S.prop(RigidGeo(bmesh(arm)), 301); Rc = SunGeo(o + [0, 0, .075], .43, (0, -.004, 1.)); gl = S.glow('#ffae42'); S.fill((.5, 1, -.4), 1.0, '#8f7bff'); S.fill((-.6, -.8, -.2), .9, '#ff9a5a')
    class Rec:
        def __init__(s): s.a = (0., 0.)
        def mesh(s): return Rc.build(A.bands(s.a[0]) * .30, s.a[1], .0)
    R_ = S.prop(Rec(), 243); Sh = S.prop(ShardGeo(70, (-1.2, -1, Z + .1), (1.2, 1, Z + 1.0), (.002, .002, .004), size=(.006, .02)), 242)
    def fr(t):
        k = A.kick(t); u = t / 96.; R_.a = (t, -t * .075); an = math.radians(-29. - 5. * u); Ar.set(o + [1.08, .62, .20 + .004 * k], rot((0, 0, 1), an)); gl.update(pos=o + [0, 0, .55], e=5.2 * (.85 + .3 * k)); Sh.set(t); S.beat(t); a = math.radians(-118 + 50 * u); S.camera(o + [1.75 * math.cos(a), 1.75 * math.sin(a), .92 - .20 * u], o + [.10, .04, .06], 30, -7 + 9 * u, near=.05)
    return S, fr
def nledge(cam):
    """night on the edge of his roof, the last piece of light in his hands"""
    def make(E, A):
        S = Scene(E, A, sunC=(0, -430, -60), sunR=60, key=1.1, amb=.88, hill=.62, side=lambda x, y: .6 * bay(x, y), keep=lambda x, y: y < 0 or y > 14, sp=5.6, rays=0., haze=.2, mis=2., sky=NIGHT, star=1.); nightlight(S, 1.4, .88); S.sun.hide = S.sun.off = True; S.panel = .30; z = TOP + 2; roofset(S, z, (-7, 6), (4.2, 11.), 33); S.fill((-.3, -1, -.3) if cam == 'back' else (.3, 1, -.4), 1.1, '#7a6cff'); pos = v3(.3, 4.18, z + .16 - .93); gl = S.glow('#ffb24a'); g2 = S.glow('#ff9a3a'); mini = S.prop(MiniSun(.10, (0, -1, .15) if cam != 'back' else (0, 1, .2), A), 243); Sh = S.prop(ShardGeo(50, (-3, 1, z), (3, 6, z + 3), (.003, .003, .008), size=(.01, .03)), 242)
        def fr(t):
            b = t / 12.; k = A.kick(t); C_ = carry(b); P = sit(b); P.update({q: C_[q] for q in C_ if q[:2] in ('wl', 'el', 'cu', 'ha', 'sp')}); P['chest'] = (10 + 2 * hit(b), 0, 0); P['head'] = (20 - 14 * ease((t - 50) / 24.), 0, 0); S.pose(P, loc=pos, wind=(-.25, .5, .1), time=t / 24, pulse=.5 + .7 * k, ring=3 + 3 * k); S.beat(t); Sh.set(t); u = ease(t / 96.); q = pos + v3(0, 0, .93); m = pos + v3(0, -.44, 1.385 + .012 * math.sin(t * .17)); mini.set(m, t, .10 * k); gl.update(pos=m + v3(0, -.04, .06), e=6.0 * (.92 + .16 * k)); g2.update(pos=q + v3(0, -1.2, 1.8), e=38. * (.92 + .16 * k))
            if cam == 'front': S.camera(q + v3(1.25 - .6 * u, -2.7 + .3 * u, .55 + .1 * u), q + v3(.02, 0, .40), 31, 4 - 4 * u)
            else: S.camera(q + v3(-1.5 + 1.0 * u, 3.0 + 1.2 * u, .75 + .3 * u), q + v3(-.15, -9, .55 + 1.1 * u), 25, 2 - 2 * u)
        return S, fr
    return make
SPACE = dict(p=(0, .07, .16, .28, .44, .66, 1.), c=('#ff9e7c', '#dd6a90', '#9a4cab', '#623cab', '#3f3199', '#282676', '#161650'), g=1., a0='#7c4f92', a1='#5f66d0', fw='#e07a8c', fc='#623cab', rayc='#ffb861', blo='#ff9a4a')
CLN = ('#8a5ab8', '#b8649c', '#6a50b0', '#d8788c')
def dream(cam):
    """floating among stars and coloured glass"""
    def make(E, A):
        Z = 90.; S = Scene(E, A, town=False, sea=False, sunC=(0, 430, -30), sunR=60, key=1.1, amb=1.0, rays=0., haze=0., mis=2.2, blur=1.2, sky=SPACE, star=1., hx=1.1, shn=1.8); nightlight(S, 1.7, 1.0); S.sun.hide = S.sun.off = True; S.fill((-.2, -1, .5), 2.0, '#b070ff'); S.fill((.8, .3, .4), 1.6, '#ff8a5a'); S.fill((.4, 1, -.4), .9, '#6f7bff'); S.add(clouds(40, (-170, -210, Z - 30), (170, 130, Z - 13), 21, CLN, 1.5), idx=300, cast=False); Sh = S.prop(ShardGeo(300, (-7, -7, Z - 3), (7, 7, Z + 5), (.004, .002, .010), size=(.04, .20)), 242); gl = S.glow('#ffb24a'); mini = S.prop(MiniSun(.13, (0, -1, 0), A), 243); S.popk = 1.
        def fr(t):
            u = t / 96.; k = A.kick(t); T_ = t / 24. * 1.5; P = floating(T_); a = math.radians(-24 + 52 * u); p = v3(.12 * math.sin(T_ * .5), 0, Z + .9 * u + .10 * math.sin(T_ * .7)); S.pose(P, loc=p, R=rot((0, 1, 0), math.radians(-7 + 6 * math.sin(T_ * .4))) @ rot((1, 0, 0), math.radians(-14 + 8 * u)), wind=(.12 * math.sin(T_), .15, .75), time=T_ * .6, pulse=.6 + .6 * k, ring=3 + 3 * k); h = S.joint('mid1.R'); an = T_ * .9; m = p + v3(.95 * math.cos(an), .95 * math.sin(an) - .1, 1.10 + .44 * math.sin(an)) if cam != 'orbit' else p + v3(1.02 * math.cos(an), 1.0 * math.sin(an) - .1, 1.42 + .50 * math.sin(an)); c_ = p + v3(3.6 * math.sin(a), -3.6 * math.cos(a), .75 - .5 * u); mini.g.face = c_ - m; mini.set(m, t, .10 * k); gl.update(pos=m, e=26. * (.9 + .2 * k)); Sh.set(t); S.beat(t)
            if cam == 'orbit': S.camera(c_, p + v3(0, 0, .98), 27, 8 - 16 * u)
            else: S.camera(p + v3(.8 - .5 * u, -1.55, 1.95 - .3 * u), p + v3(.0, .05, 1.52), 33, -10 + 12 * u, near=.05)
        return S, fr
    return make
SURF = lambda b: {**base(.35 * math.sin(math.pi * b / 4), .13 + .03 * hit(b), 10), **WD, 'wl.L': (.50, -.05, .10 + .10 * math.sin(math.pi * b / 4)), 'wl.R': (.50, .02, .10 - .10 * math.sin(math.pi * b / 4)), 'ankle.L': (.14, -.34, .111), 'ankle.R': (-.12, .36, .111), 'foot.L': (0, 0, 24), 'foot.R': (0, 0, -52), 'head': (-14, 0, 0)}
def whale(cam):
    """the glass whale: over the sleeping town / with him on its back / at sunrise"""
    def make(E, A):
        day = cam in ('fly', 'flyside'); far = cam == 'town'; Z = 58. if not far else 47.; S = Scene(E, A, hero=not far, town=cam in ('town', 'fly', 'flyside'), sea=cam in ('town', 'fly', 'flyside'), **{**dict(sunC=(0, -430, -60), sunR=60, key=1.1, amb=1.0, rays=0., haze=.22 if cam != 'ride' else 0., mis=2.0, star=1., sky=SPACE if cam == 'ride' else NIGHT, fogd=210., shn=6.5), **(dict(sunC=(10, -430, 92), sunR=96, key=5.2, amb=1.1, sky=DAWN, star=0., rays=.55, flare=.45) if day else {})}); W_ = S.prop(WhaleGeo(16.), 244)
        if not day: nightlight(S, 1.7 if cam == 'ride' else 1.5, 1.0); S.sun.hide = S.sun.off = True; S.panel = .85
        if cam == 'ride': S.sunC = v3(260, 380, -40); S.sun.C = S.sunC
        S.glass = 1.15 if not day else .55; S.fill((-.2, -1, -.35), 1.8, '#a07aff'); S.fill((.7, .4, .3) if not day else (.5, -.8, -.25), 1.2, '#ff9a5a'); Sh = S.prop(ShardGeo(160, (-14, -16, Z - 6), (14, 14, Z + 9), (0, .10, .0), size=(.05, .20)), 242); gl = S.glow('#ffb24a'); S.popk = 0. if far else 1.
        if cam == 'ride': S.add(clouds(44, (-180, -230, Z - 32), (180, 130, Z - 13), 22, CLN, 1.6), idx=300, cast=False)
        def fr(t):
            u = t / 96.; k = A.kick(t); b = t / 12.; T_ = t / 24.
            if far: p = v3(-17 + 31 * u, 16 - 9 * u, 33.0 + 2.6 * math.sin(u * 3.0)); R = RZ(68 - 6 * u) @ rot((0, 1, 0), math.radians(16 - 8 * u)) @ rot((1, 0, 0), math.radians(-8 + 15 * u)); W_.set(T_ * 1.1, p, R, 1.35, 1.0, .10); gl.update(pos=p + v3(0, -2, -6), e=700.); S.camera((3.0 - 2 * u, -24 - 2 * u, 17.0), (-9 + 17 * u, 16, 27.0 + .8 * u), 23, -4 + 5 * u); S.beat(t, eq=.0); Sh.set(t); return
            p = v3(1.2 * math.sin(T_ * .6), 0, Z + .9 * math.sin(T_ * .8)); y0 = 26 - 30 * u if day else 0.; p[1] += y0; R = RZ(5 * math.sin(T_ * .5)) @ rot((0, 1, 0), math.radians(6 * math.sin(T_ * .6 + 1))) @ rot((1, 0, 0), math.radians(-4 * math.cos(T_ * .8))); W_.set(T_ * 1.1, p, R, 1., .9, .03 * math.sin(T_ * .5)); bp, fw = W_.back(.30); up_ = nrm(np.cross(np.cross(fw, [0, 0, 1.]), fw)); Rh = np.stack([nrm(np.cross(-fw, up_)), -fw, up_], 1); Rh[:, 0] = np.cross(Rh[:, 1], Rh[:, 2])
            if cam == 'ride': P = {**ride(b), 'head': (-12, 4 * math.sin(b * .8), -10 * math.sin(b * .5))}; S.pose(P, loc=bp - up_ * .72, R=Rh, wind=(0, .9, .15), time=T_, pulse=.6 + .8 * k, ring=4 + 4 * k)
            else: S.pose(SURF(b), loc=bp + up_ * .0, R=Rh, wind=(0, 1.1, .15), time=T_, pulse=.6 + 1.0 * k, ring=4 + 5 * k)
            gl.update(pos=bp + v3(0, -1.0, 2.2), e=26. if not day else 0.); Sh.set(t); S.beat(t, burst=.05 * k, eq=.6 if day else 0.)
            if cam == 'ride': a = math.radians(-64 + 46 * u); d_ = 12.5 - 7.0 * ease(u); S.camera(bp + v3(d_ * math.sin(a), -d_ * math.cos(a), 2.3 - 1.3 * u), bp + v3(.0, 1.6 - 1.5 * u, -.5 + .85 * u), 27, -4 + 6 * u)
            elif cam == 'fly': S.camera(bp + v3(1.6 - 1.6 * u, 6.4, 3.1 - .4 * u), bp + v3(-.1, -14, -1.6), 22, -5 + 6 * u)
            else: S.camera(bp + v3(8.8, -3.4 + 2.5 * u, 1.4), bp + v3(-.4, .9, .10), 27, 3 - 4 * u)
        return S, fr
    return make
MORN = dict(p=(0, .08, .20, .35, .53, .74, 1.), c=('#ffd092', '#ffa076', '#f27088', '#bf4f9c', '#8544ae', '#503ca8', '#2f2f8c'), g=1., a0='#8a567e', a1='#5e64d2', fw='#f08a62', fc='#6a3fa4', rayc='#ffa24a', blo='#ff9a44')
def sunup(g):
    """night -> violet and pink -> morning"""
    return mixs(NIGHT, MORN, g / .55) if g < .55 else mixs(MORN, DAWN, (g - .55) / .45)
def throw(E, A):
    """he throws the little sun over the sea; it grows and becomes the new day"""
    S = Scene(E, A, sunC=(0, -430, 96), sunR=92, key=1.2, amb=.9, keep=lambda x, y: y < 2 or y > 13.5, sp=5.5, rays=.5, flare=.0, hx=1.15, mis=2.2, haze=.2, sky=NIGHT, star=1.); S.sun.off = False; roofset(S, poles=False); nightlight(S, 1.4, .9); f1 = S.fill((-.3, -1, -.3), 1.6, '#8a7aff'); S.fill((.5, -.8, -.25), 1.0, '#ff9a5a'); gl = S.glow('#ffb24a'); pos = v3(-1.2, 7.2, TOP + .02); Sh = S.prop(ShardGeo(80, (-7, 3, TOP), (5, 12, TOP + 5), (.004, .006, .012)), 242); C1 = v3(0, -430, 98.); r1 = 94.; kn = S.kd.copy(); kc = S.kcol.copy(); S.panel = .7
    def fr(t):
        k = A.kick(t); u = t / 96.; K_ = [(0, {**carry(0), 'head': (10, 0, 0)}), (12, {**carry(1), 'head': (12, 0, 0)}), (22, TH0), (30, TH1, inn), (60, TH1), (84, {**STAND, 'chest': (-8, 0, 0), 'head': (-12, 0, 0), 'wl.L': (.40, .06, -.20), 'wl.R': (.40, .06, -.20), 'el.L': (.5, 1, 0), 'el.R': (.5, 1, 0), 'curl.L': .15, 'curl.R': .15})]; P = keys(K_, t); J_ = lambda: (S.joint('mid1.L') + S.joint('mid1.R')) / 2 + v3(0, -.05, .17)
        if fr.h0 is None: S.H.cpu.pose(keys(K_, 29.), loc=pos); fr.h0 = J_()
        S.pose(P, loc=pos, wind=(-.25, .55 + .3 * ease((t - 28) / 20.), .1), time=t / 24, pulse=.7 + k, ring=4 + 5 * k); h = J_()
        cam = pos + v3(.95 - .6 * u, 3.7 + .7 * u, .62 + .35 * u); q = ease((t - 29) / 46.); p0 = h if t < 29 else fr.h0; d0, d1 = np.linalg.norm(p0 - cam), np.linalg.norm(C1 - cam); D0, D1 = (p0 - cam) / d0, (C1 - cam) / d1; d = d0 * (d1 / d0) ** q; dr = nrm(D0 * (1 - q) + D1 * q + v3(0, 0, .30) * math.sin(math.pi * q)); C = cam + dr * d; ang = (.115 / d0) * (1 - q) + (r1 / d1) * q - .010 * math.sin(math.pi * q); S.sun.C = C; S.sun.R = max(.05, ang * d); S.sun.face = cam - C; S.sunC = C1
        g = ease((t - 46) / 44.); w = max(0., 1 - 2.2 * g); w2 = max(0., (g - .30) / .70); S.kd = kn if w > 0 else nrm(C1); S.kcol = kc * w if w > 0 else lin('#ffb768') * 5.1 * w2 / math.pi; S.dirty = True; S.amb = .9 + .2 * g; S.sky = sunup(g); S.cfg['star'] = max(.001, 1 - 1.6 * g); S.panel = .7 * (1 - g); gl.update(pos=C if q < .35 else cam + dr * 14., e=(5.5 + 900 * q ** 2) * (1 - ease((t - 60) / 24.)) if t > 28 else 5.5 * (.9 + .2 * k)); Sh.set(t); S.beat(t, eq=.6 * g, burst=.05 * k); S.camera(cam, pos + v3(-.12 - .3 * u, -4., 1.55 + .75 * u), 25, -3 + 3 * u)
    fr.h0 = None
    return S, fr
def raise_(E, A):
    """night on the roof: on every beat one more hand holds a light up"""
    S = Scene(E, A, sunC=(0, -430, -60), sunR=60, key=1.1, amb=.92, keep=lambda x, y: y < 0 or y > 21., sp=5.6, rays=0., haze=.18, mis=2.1, sky=NIGHT, star=1., shn=6., ao=.7); plaza(S, dj=False); nightlight(S, 1.45, .92); S.sun.hide = S.sun.off = True; S.fill((.3, 1, -.35), 1.2, '#7a6cff'); S.fill((-.7, .5, -.25), 1.0, '#c06aff'); D = [dict(p=(x, y, TOP + .02), look=k, rz=-x * 5., sc=s_) for k, (x, y, s_) in enumerate(((-1.45, 8.3, 1.0), (1.5, 8.2, .97), (-2.9, 9.4, 1.03), (2.95, 9.3, 1.0), (-.65, 9.5, .98), (.85, 9.7, 1.04), (-4.3, 10.6, .97), (4.4, 10.5, 1.02), (-2.0, 10.8, 1.0), (2.1, 10.9, .96), (0., 11.1, 1.03)))]; C = Crowd(S, D); lead = v3(0, 7.3, TOP + .02); mi = [S.prop(MiniSun(.115, (0, -1, .05), A), 243) for _ in range(12)]; gl = [S.glow('#ffae48') for _ in range(4)]; S.nearc = (0, 9., TOP + 1); order = [-1, 1, 0, 5, 4, 2, 3, 8, 9, 6, 7, 10]; UPH = {**UPR, 'handabs.R': ((.05, -.25, .96), (0, -.9, -.2)), 'curl.R': .4}
    def fr(t):
        b = t / 12.; k = A.kick(t); u = t / 96.; S.beat(t); S.panel = .25 + .70 * ease(u * 1.1); T0 = lambda j: 8 * order.index(j) - 4; mids = []
        def one(j, h, p, rz, sc):
            e = ease((t - T0(j)) / 11.); P = blend(listen(b, .7), {**listen(b, .7), **UPH, 'head': (-12 + 5 * hit(b), 0, 4)}, e); S.pose(P, hero=h, loc=p, R=RZ(rz), wind=(-.3, .4, .06), time=t / 24. + j * .37, scale=sc); c = S.H.cpu if h is None else h.cpu; q = c.joint('mid1.R') + v3(0, -.05, .15); mi[j + 1].g.R = max(1e-3, .125 * (1 - math.exp(-max(0., t - T0(j) - 3) / 4.))); mi[j + 1].set(q, t + 9 * j, .12 * k); mids.append((q, e))
        one(-1, None, lead, 0., 1.); [one(j, h, d['p'], d['rz'], d['sc']) for j, (h, d) in enumerate(C.D)]
        for g, J in zip(gl, ((-1, 4, 5), (0, 2, 6), (1, 3, 7), (8, 9, 10))): w = np.array([mids[j + 1][1] + 1e-3 for j in J]); q = sum(mids[j + 1][0] * w_ for j, w_ in zip(J, w)) / w.sum(); g.update(pos=q + v3(0, -.35, .25), e=30. * float(w.sum()) * (.92 + .16 * k))
        S.camera((-1.9 + 2.1 * u, 2.1 + .7 * u, TOP + 1.35 + .15 * u), (.05, 9.0, TOP + 1.62 + .08 * u), 27, -2 + 3 * u)
    return S, fr
def dawnwave(E, A):
    """the first light runs down over the town"""
    S = Scene(E, A, hero=False, sunC=(-60, -430, 110), key=5.2, amb=1.0, rays=0., haze=.30, mis=1.8, sky=DAWN, fogd=230., star=.5); S.fill((.4, .7, -.4), .8, '#9a86ff'); S.add(clouds(12, (-220, 150, 62), (220, 260, 120), 5, ('#ffd9a8', '#ffb98a', '#f79a86', '#e8809a'), 1.1), idx=300, cast=False); Bd = S.prop(BirdGeo(18, (-6, -46, 20), (26, 12, 7), 4), 241); S.shc = (0, 15, 14); S.shr = 118.; b = B(); b.box((0, 0, 0), (420, 1., 200), 'trim'); blk = S.put(b, loc=(0, -100, -40)); S.panel = .9
    def fr(t):
        u = t / 96.; k = A.kick(t); q = ease(u * 1.08); g = ease((t - 4) / 70.); h = 66 - 52 * q; blk.base = np.array([np.r_[mat34((-14, -104, h - 100.)).ravel(), .3, 320, 1., 0.]], 'f4'); S.dirty = True; S.sky = sunup(g); S.cfg['star'] = max(.001, .9 * (1 - 1.5 * g)); S.kcol = lin('#ffb060') * 5.4 * ease((t + 6) / 40.) / math.pi; S.amb = .92 + .14 * g; S.panel = .9 * (1 - ease((u - .25) / .6)); S.beat(t, eq=.7 * g); Bd.set(t); S.camera((-10 + 16 * u, -72 + 6 * u, 5.0 + 6 * u), (2, 20, 13.5 + 2.5 * u), 29, 3 - 3 * u)
    return S, fr
def water(cam):
    """dancing on the sea in front of the sun; every beat a ring runs over the water"""
    def make(E, A):
        S = Scene(E, A, **{**dict(sunC=dict(back=(0, -430, 104), front=(40, 430, 130), side=(-425, -70, 92))[cam], sunR=104 if cam != 'side' else 92, key=5.2, amb=1.05, hill=.95, sp=5.6, yr=(-34, 62), xr=(-104, 96), rays=.55, mis=1.8, flare=.5 if cam == 'back' else 0., hx=1.15, shn=3., sky=DAWN if cam == 'front' else None)}); S.turn(math.radians(-84), (53, -122, 0)); S.shc = (-60, -130, 10); S.shr = 100.; S.fill((-.2, -1, -.4) if cam != 'side' else (-1, .3, -.35), 2.4, '#a48cff'); S.fill((.6, -.7, -.2) if cam != 'side' else (-.7, -.7, -.2), 1.3, '#ff9a5a'); pos = v3(.2, -46., .05); S.w0 = .045; Sh = S.prop(ShardGeo(110, (-6, -54, .2), (6, -38, 6), (0, .004, .020)), 242)
        F_ = RZ(180) if cam == 'front' else np.eye(3); sg = -1. if cam == 'front' else 1.
        if cam == 'front': S.add(clouds(14, (-300, -640, 40), (300, -500, 140), 19, ('#ffcfa0', '#f7a48a', '#e58a9a', '#ffe2bd'), 1.7), idx=300, cast=False)
        def fr(t):
            b = t / 12.; k = A.kick(t); u = t / 96.; S.pose(catch(b), loc=pos, R=F_, wind=(-.3, .5 * sg, .1), time=t / 24, pulse=.7 + 1.2 * k, ring=4 + 6 * k); rp = [(pos[0], pos[1], (t - b0) * .30, .85, .26 * math.exp(-(t - b0) / 20.) * min((t - b0) / 3., 1.)) for b0 in range(-24, 97, 12) if t >= b0]; S.beat(t, eq=.7, burst=.07 * k, ripples=rp, amp=.5); Sh.set(t)
            if cam == 'back': S.camera(pos + v3(-1.0 + .8 * u, 4.9 + 1.4 * u, .85 + .35 * u), pos + v3(-.1, -30, 5.8), 24, 3 - 3 * u)
            elif cam == 'front': S.camera(pos + v3(1.2 - 1.6 * u, 4.6, .70 + .35 * u), pos + v3(-.25, 0, 1.0), 27, -3 + 4 * u)
            else: S.camera(pos + v3(5.0, .6 + 1.4 * u, .80), pos + v3(-.6, -.6 - .4 * u, 1.05), 29, 2 - 3 * u)
        return S, fr
    return make
def outro(E, A):
    """the end: the picture of the cover"""
    S = Scene(E, A, sunC=(2, -430, 95), sunR=72, key=5.2, amb=1.05, hill=.95, sp=5.6, yr=(-34, 62), xr=(-104, 96), rays=.6, mis=1.8, flare=.62); S.turn(math.radians(-84), (53, -122, 0)); S.shc = (-60, -130, 10); S.shr = 100.; S.fill((-.2, -1, -.4), 2.2, '#9a86ff'); pos = np.array([.2, -46., .05]); S.w0 = .045; Bd = S.prop(BirdGeo(16, (-20, -150, 58), (30, 20, 14), 5), 241); gl = S.glow(); Sh = S.prop(ShardGeo(120, (-6, -56, .3), (6, -33, 7), (0, .004, .020)), 242); mini = S.prop(MiniSun(.085, (0, 1, .1), A), 243)
    def fr(f):
        t = f / 240.; k = A.kick(f); H0 = {**HOVER, 'wl.R': (.30, -.26, -.12), 'el.R': (.9, .6, -.4)}; H0['head'] = (-8 + 5 * hit(f / 12.), 0, 0); P = blend(H0, {**HOVER, 'chest': (-10, 0, -2), 'head': (-14 + 3 * hit(f / 12.), 0, 0), 'wl.R': (.42, -.10, .22), 'wl.L': (.42, .02, .10), 'el.R': (.4, 1, -.5), 'el.L': (.4, 1, -.5)}, ease((f - 96) / 44.)); S.pose(P, loc=pos, wind=(-.2, .45 + .3 * ease((f - 96) / 44.), .1), time=f / 24, pulse=.7 + 1.0 * k, ring=4 + 5 * k)
        q = S.joint('mid1.R') + np.array([0, .02, .13 + .012 * math.sin(f * .12)]); mini.set(q, f, .12 * k); gl['pos'] = q + np.array([0, .02, 0]); gl['e'] = 10 * (.8 + .3 * k); rp = [(pos[0], pos[1], (f - b0) * .26, .9, .22 * math.exp(-(f - b0) / 26.) * min((f - b0) / 4., 1.)) for b0 in range(-48, 289, 24) if f >= b0]; S.beat(f, eq=.5 * (1 - ease((f - 140) / 80.)), burst=.05 * k, ripples=rp, amp=.55); Bd.set(f); Sh.set(f); u = ease(f / 170.); S.camera((pos[0] - 1.45 * (1 - u) + .1, pos[1] + 3.4 + 7.4 * u, .95 + 1.85 * u), (pos[0] - .3 + .4 * u, pos[1] - 30, 4.0 + 1.65 * u), 25 - 4 * u, 3 * (1 - u)); S.mark(mini=q)
    return S, fr
SHOTS = dict(F2.SHOTS); SHOTS.update(greywave=(greywave, 0, 72), runfront=(runfront, 0, 72), eqtown=(eqtown, 0, 96), tunnel=(tunnel, 0, 96), vinyl=(vinyl, 0, 96), raise_=(raise_, 0, 96), throw=(throw, 0, 96), dawnwave=(dawnwave, 0, 96), outro=(outro, 0, 240)); SHOTS.update({'dr_' + c: (drift(c), 0, 96) for c in ('back', 'side', 'front')}); SHOTS.update({'nl_' + c: (nledge(c), 0, 96) for c in ('back', 'front')}); SHOTS.update({'dream_' + c: (dream(c), 0, 96) for c in ('orbit', 'close')}); SHOTS.update({'wh_' + c: (whale(c), 0, 96) for c in ('town', 'ride', 'fly', 'flyside')}); SHOTS.update({'wa_' + c: (water(c), 0, 96) for c in ('back', 'front', 'side')}); [SHOTS.setdefault(k, v) for k, v in OLD.SHOTS.items()]

"""Second half of the new scenes: night, the crowd, the whale, the new sun"""
from film import *; import film as F1
# ---------------------------------------------------------------- the others
BODY = ('skin', 'eye.L', 'eye.R', 'jacket', 'hem', 'cuffL', 'cuffR', 'collar', 'zip', 'welt', 'pants', 'pcuff.L', 'pcuff.R', 'sole.L', 'sole.R', 'upper.L', 'upper.R', 'toecap.L', 'toecap.R', 'heelcap.L', 'heelcap.R', 'flash.L', 'flash.R', 'strap.L', 'strap.R', 'tongue.L', 'tongue.R', 'laces.L', 'laces.R', 'sock.L', 'sock.R', 'brows', 'cap'); HP_ = ('hp_shell', 'hp_pad', 'hp_ring', 'hp_dark'); GL_ = ('frame', 'lens')
def lk(hair, skin, jac, slv, trim, pants, shoe, h, x=(), **k): return dict(parts=BODY + (hair,) + tuple(x), pal=dict(skin=skin, lips=k.pop('lips', '#7c3b2c'), indigo=jac, cream=slv, gold=trim, orange=k.pop('stripe', trim), char=pants, red=shoe, hair0=h[0], hair1=h[1], hair2=h[2], hair3=h[3], cap=h[0], **k))
DK = ('#120c18', '#24162c', '#3a2438', '#5d3850')
LOOKS = [lk('afro', '#7a4428', '#d23f2a', '#f7e6c4', '#f6b22e', '#2b2458', '#f3b32c', DK, lips='#8c3a34'), lk('bob', '#c98a5c', '#1f7f88', '#f4e2bd', '#f28a2c', '#2a1b38', '#f4e2bd', ('#2a1030', '#5a1c4e', '#a02f62', '#e0567a'), GL_), lk('beanie', '#5a3220', '#eda322', '#33307f', '#d5402a', '#241c30', '#3a37a0', DK), lk('bun', '#a96a42', '#7b3fb0', '#ffdcae', '#ffb02e', '#1f1a34', '#e2562c', ('#1a1018', '#2e1a24', '#5a3030', '#8c5038')),
         lk('hair', '#8a4e30', '#e8682a', '#fbe8c6', '#33307f', '#2a2148', '#f3b32c', ('#101a30', '#173a5a', '#1f8a94', '#7fe0c8'), HP_), lk('afro', '#c48a60', '#3c49b8', '#ffd9a0', '#ff7a3a', '#33203c', '#d5402a', ('#3a1a14', '#6b2f1c', '#a8501f', '#e08a34'), GL_), lk('bob', '#6b3a24', '#c42f55', '#f6e2c0', '#ffc23a', '#1d1a2e', '#7b3fb0', ('#14101c', '#1f1a30', '#33307f', '#5a62d8')), lk('beanie', '#dba679', '#3a8a5c', '#f7e6c4', '#f3b32c', '#29203a', '#d5402a', DK, GL_),
         lk('bun', '#7f4a2c', '#f0c040', '#6a2fa0', '#e2562c', '#241a3a', '#f4e2bd', ('#120c18', '#24162c', '#7a2a5a', '#d0508a'), HP_), lk('hair', '#b87848', '#2a8fa0', '#ffe2b0', '#d5402a', '#2b2050', '#f0c040', ('#201018', '#5a2018', '#c8401f', '#ff9a4a'))]
class Crowd:
    """dancers: list of dict(p=(x, y, z), rz=facing, look=n, kind=move or function(b), off=beats late, sc=size)"""
    def __init__(s, S, D, full=False):
        E = S.E; at = 'full2' if full else 'lo'
        if not hasattr(E, at): setattr(E, at, HeroCPU(cache='hero_gl2.pkl' if full else 'hero_lo.pkl', extra=True, low=not full))
        s.S, s.D = S, []
        for k, d in enumerate(D): L = LOOKS[d.get('look', k) % len(LOOKS)]; h = HeroGL(E, getattr(E, at), L['pal'], (64 * (k + 1)) % 960); h.show(L['parts']); S.heroes.append(h); s.D.append((h, d))
    def pose(s, t, b0=0., wind=(-.3, .4, .06), move=None):
        for k, (h, d) in enumerate(s.D):
            b = b0 + t / 12.; m = d.get('kind', 5) if move is None else move; o = d.get('off', 0.); P, z = (m(b + o) if callable(m) else groove(b, m, o)); q = P if isinstance(P, dict) else P[0]; p = d['p'](t) if callable(d['p']) else d['p']; s.S.pose(q, hero=h, loc=(p[0], p[1], p[2] + z * .9), R=RZ(d['rz'](t) if callable(d.get('rz')) else d.get('rz', 0.)), wind=wind, time=t / 24. + k * .37, scale=d.get('sc', .93 + .11 * ((k * .61803) % 1.)))
def nightlight(S, key=1.5, amb=.92): S.kcol = lin('#8c9cff') * key / math.pi; S.kd = nrm(v3(.42, -.55, .72)); S.dirty = True; S.amb = amb
def booth(b, x, y, z, rz=0):
    """decks and two speaker towers"""
    b.box((x, y, z + .46), (2.7, .8, .92), 'trim', 'cream'); b.box((x, y - .41, z + .46), (2.5, .04, .74), 'roofB'); [b.box((x + sg * .72, y, z + .96), (.86, .72, .09), 'trim') for sg in (-1, 1)]; b.box((x, y, z + .97), (.42, .66, .12), 'pane')
    for sg in (-1, 1):
        X = x + sg * 2.75
        for k in range(3):
            b.box((X, y + .1, z + .62 + k * 1.22), (1.35, 1.1, 1.18), 'trim')
            for q, R in ((-.26, .40), (.33, .19)):
                n = 12; c = np.array([X, y - .46, z + .62 + k * 1.22 + q]); an = np.linspace(0, 2 * math.pi, n + 1)
                for i in range(n): a0, a1 = an[i], an[i + 1]; P = lambda r, a, d: c + [r * math.cos(a), d, r * math.sin(a)]; b.face([P(R, a0, -.03), P(R, a1, -.03), P(R * .72, a1, -.03), P(R * .72, a0, -.03)], 'cream'); b.face([P(R * .72, a0, -.03), P(R * .72, a1, -.03), P(R * .26, a1, .16), P(R * .26, a0, .16)], 'roofB', .3); b.face([P(R * .26, a0, .10), P(R * .26, a1, .10), P(0, a0, .04)], 'roofA')
def plaza(S, seed=41, w=9.5, y0=3.5, y1=17.5, dj=True, strings=True):
    b = B(); r = np.random.default_rng(seed); z = TOP; terrace(b, -w, w, y0, y1, z, r, 1.05)
    for x in np.arange(-w + .8, w, 2.7): planter(b, (x + r.uniform(-.3, .3), y1 - .5, z), r, r.uniform(.8, 1.2))
    for sg in (-1, 1): planter(b, (sg * (w - .6), y0 + .7, z), r, 1.2); planter(b, (sg * (w - .5), (y0 + y1) / 2, z), r, 1.)
    if strings:
        P = [(sg * (w - .15), y) for y in (y0 + .2, (y0 + y1) / 2, y1 - .2) for sg in (-1, 1)]; [b.box((x, y, z + 2.2), (.08, .08, 4.4), 'trim') for x, y in P]
        for i, j in ((0, 3), (1, 2), (2, 5), (3, 4), (0, 1), (4, 5), (2, 3)): lights(b, (*P[i], z + 4.3), (*P[j], z + 4.3), 18, .85, .065)
    if dj: booth(b, 0, y1 - 2.4, z)
    S.put(b); return b
def suntile(S, c, R=5.4, n=16, seed=3):
    """a sun of coloured glass set into the floor"""
    c = np.array(c, float); r = np.random.default_rng(seed); P, F, C_, L = [], [], [], []; pt = lambda q, a, z=0.: c + [q * R * math.cos(a), q * R * math.sin(a), z]; w = math.pi / n
    def cell(p, col, e): k = len(P); P.extend(p); F.append(tuple(range(k, k + len(p)))); C_.append((col, e))
    def lead(a, b, q=.022): d = nrm(b - a); m = np.array([-d[1], d[0], 0.]) * q; L.append([a - m + [0, 0, .012], b - m + [0, 0, .012], b + m + [0, 0, .012], a + m + [0, 0, .012]])
    for k in range(n):
        a = 2 * math.pi * k / n; long = k % 2 == 0; T_ = pt(1. if long else .84, a); l, r_, m = pt(.60, a - w), pt(.60, a + w), pt(.60, a); cell([l, T_, m], 0 if long else 2, 1.1); cell([m, T_, r_], 1 if long else 3, .9); lead(l, T_); lead(T_, r_); lead(m, T_, .014); lead(l, m); lead(m, r_)
        a0, a1 = a - w, a + w; am = a; cell([pt(.33, a0), pt(.58, a0), pt(.58, am)], int((k * 3 + 2) % 5), .9); cell([pt(.33, a0), pt(.58, am), pt(.33, a1)], 5 if k % 4 == 1 else int((k * 2 + 1) % 4), .75); cell([pt(.33, a1), pt(.58, am), pt(.58, a1)], int((k * 3 + 1) % 5), .95); lead(pt(.33, a0), pt(.58, a0)); lead(pt(.33, a0), pt(.58, am), .014); lead(pt(.33, a1), pt(.58, am), .014); lead(pt(.33, a0), pt(.33, a1)); lead(pt(.59, a0), pt(.59, am), .03); lead(pt(.59, am), pt(.59, a1), .03)
        if k % 2 == 0: b0, b1 = a - w, a + 3 * w; cell([pt(0, 0), pt(.31, b0), pt(.31, (b0 + b1) / 2), pt(.31, b1)], (0, 2, 1, 3)[(k // 2) % 4], 1.1); lead(pt(0, 0), pt(.33, b0))
    o = soup(np.array(P), F, MI['glass'], np.array([(q[0] + .5) / 8 for q in C_])); T, kf = fan(F); o[:, 8] = np.repeat(np.array([q[1] for q in C_])[kf], 3); o2 = soup(np.array([p for q in L for p in q]), [tuple(range(i * 4, i * 4 + 4)) for i in range(len(L))], MI['trim']); return S.add(np.concatenate([o, o2]), cast=False, idx=321)
def vee(n=3, gap=1.45, y=8.2, dy=1.35, z=TOP + .02, lead=False):
    """dancers behind the leader, row by row"""
    o = []
    for r_ in range(1, n + 1):
        m = r_ + 1
        for i in range(m): o.append(dict(p=((i - (m - 1) / 2) * gap * (1.12 if r_ > 1 else 1.25), y + r_ * dy, z), rz=0., kind=5, off=-.02 * r_ + .015 * ((i * 7) % 3)))
    return o
LIT = {'gold': dict(sunC=(-120, -430, 84), sunR=100, key=5.0, amb=1.08, rays=.45, haze=.2), 'dawn': dict(sunC=(60, -430, 110), sunR=118, key=5.3, amb=1.12, rays=.5, haze=.22, sky=DAWN), 'night': dict(sunC=(0, -430, -40), sunR=60, key=1.2, amb=.95, rays=0., haze=.18, sky=NIGHT, star=1.)}
def disc(b, c, r0, r1, m, n=48, z=0., r=.5):
    c = np.array(c, float); a = np.linspace(0, 2 * math.pi, n + 1); pt = lambda q, t: c + [q * math.cos(t), q * math.sin(t), z]
    for i in range(n): b.face([pt(r0, a[i]), pt(r1, a[i]), pt(r1, a[i + 1]), pt(r0, a[i + 1])] if r0 > 0 else [pt(0, 0), pt(r1, a[i]), pt(r1, a[i + 1])], m, r)
def ringwall(b, c, r, z0, z1, m, n=48):
    c = np.array(c, float); a = np.linspace(0, 2 * math.pi, n + 1); [b.face([c + [r * math.cos(a[i]), r * math.sin(a[i]), z0], c + [r * math.cos(a[i + 1]), r * math.sin(a[i + 1]), z0], c + [r * math.cos(a[i + 1]), r * math.sin(a[i + 1]), z1], c + [r * math.cos(a[i]), r * math.sin(a[i]), z1]], m) for i in range(n)]
def mixer(S, y):
    """knobs and faders for the close shot"""
    b = B(); z = TOP + 1.03
    for i in range(3): b.box((-.135 + .135 * i, y - .23, z + .006), (.018, .15, .010), 'trim'); b.box((-.135 + .135 * i, y - .23 + (.03, -.035, .01)[i], z + .018), (.062, .028, .030), ('roofA', 'cream', 'shut')[i])
    for i in range(3):
        for j in range(2): q = v3(-.135 + .135 * i, y - .02 + .17 * j, z); disc(b, q, 0, .027, 'trim', 10, z=.022); ringwall(b, q, .027, 0., .022, 'trim', 10); b.box(q + [0, .010, .024], (.008, .024, .004), 'cream')
    S.put(b)
class Record:
    """a small sun turning on the decks"""
    def __init__(s, A, c, R, way=1): s.g = SunGeo(c, R, (0, -.004, 1.)); s.A, s.w, s.a = A, way, (0., 0.)
    def set(s, t): s.a = (t, -t * .11 * s.w)
    def mesh(s): return s.g.build(s.A.bands(s.a[0]) * .35, s.a[1], .0)
def party(cam, lit='gold', b0=0.):
    def make(E, A):
        top = cam == 'top'; dj = cam in ('front', 'dj', 'djc', 'low', 'crane'); S = Scene(E, A, **{**LIT[lit], **dict(keep=lambda x, y: y < 0 or y > 21., sp=5.6, mis=2.1, hx=1.12, shn=7.5 if top else 6., ao=.8, flare=.4 if cam == 'back' and lit != 'night' else 0.), **(dict(yr=(-34, 40)) if top else {})}); plaza(S, dj=dj, strings=not top); nt = lit == 'night'; lead = v3(0, 7.6, TOP + .02); gl = []
        if nt: nightlight(S, 1.7, .95); S.panel = .75; S.sun.hide = S.sun.off = True; gl = [S.glow('#ffae4a') for _ in range(3)]; S.popk = 1. if not top else 0.
        S.fill((.3, 1, -.35) if cam != 'back' else (-.3, -1, -.3), 2.3 if not nt else 1.7, '#b09aff' if not nt else '#8a6cff'); S.fill((-.7, .5, -.25) if cam != 'back' else (.5, -.8, -.25), 1.4 if not nt else 2.2, '#ff9a5a'); S.nearc = (0, 9.5, TOP + 1)
        if top: D = [dict(p=(lambda t, a=a: v3(1.95 * math.cos(a - t * .0055), 10. + 1.95 * math.sin(a - t * .0055), TOP + .04)), rz=(lambda t, a=a: math.degrees(a - t * .0055) + 90), look=k, off=0., sc=1.) for k, a in enumerate(np.arange(6) * math.pi / 3)] + [dict(p=(lambda t, a=a: v3(3.95 * math.cos(a + t * .0055), 10. + 3.95 * math.sin(a + t * .0055), TOP + .04)), rz=(lambda t, a=a: math.degrees(a + t * .0055) + 90), look=k + 3, off=4., sc=1.) for k, a in enumerate((np.arange(12) + .5) * math.pi / 6)]; lead = v3(0, 10., TOP + .02)
        elif cam == 'duo': D = [dict(p=(1.05, 7.75, TOP + .02), rz=-24., look=0, off=0.), dict(p=(-2.6, 10.6, TOP + .02), rz=8, look=2, kind=3), dict(p=(2.9, 11.2, TOP + .02), rz=-6, look=4, kind=2), dict(p=(.2, 12.0, TOP + .02), look=3, kind=1), dict(p=(-4.4, 12.4, TOP + .02), look=6, kind=2), dict(p=(4.9, 9.9, TOP + .02), look=7, kind=0)]; lead = v3(-.85, 7.5, TOP + .02)
        elif cam == 'dj': D = [dict(p=(x, y, TOP + .02), rz=180 + r_, look=k, kind=kd_, off=o) for k, (x, y, r_, kd_, o) in enumerate(((-2.2, 11.4, 6, 2, 0), (1.9, 11.7, -8, 2, .04), (-.4, 10.4, 0, 1, 0), (-3.6, 9.8, 8, 3, 0), (3.5, 9.9, -10, 1, 0), (.9, 9.2, -4, 2, .02), (-1.9, 8.6, 5, 1, .1)))]; lead = v3(0, 16.0, TOP + .02)
        elif cam == 'djc': D = [dict(p=(x, y, TOP + .02), rz=180 + r_, look=k, kind=kd_, off=o) for k, x, y, r_, kd_, o in ((2, -.98, 14.40, 14, 2, 0), (4, 1.02, 14.45, -14, 2, .04))]; lead = v3(0, 15.84, TOP + .02); recs = [S.prop(Record(A, v3(q * .74, 15.10, TOP + 1.012), .225, q), 243) for q in (-1, 1)]; S.nearc = (0, 15.2, TOP + 1); rg = [S.glow('#ffb24a') for _ in range(2)]; mixer(S, 15.1)
        elif cam == 'back': D = [dict(p=(x, y, TOP + .02), look=k, kind=kd_, off=o) for k, (x, y, kd_, o) in enumerate(((-1.75, 8.3, 1, 0), (1.55, 8.1, 1, 0), (-3.3, 7.1, 2, 0), (3.2, 7.2, 1, .0), (-.2, 6.5, 2, .03), (-2.2, 5.5, 1, 0), (2.0, 5.4, 2, 0), (4.6, 5.9, 3, 0), (-4.8, 5.8, 1, 0)))]; lead = v3(.0, 9.4, TOP + .02)
        else: D = vee(3)
        if top: S.popk = 0.; suntile(S, (0, 10., TOP + .035), 5.0); S.fill((0, 0, -1), .5, '#ffb070')
        C = Crowd(S, D, full=cam == 'duo'); Sh = S.prop(ShardGeo(90, (-8, 3, TOP), (8, 16, TOP + 6), (.01, .02, .012)), 242)
        def fr(t):
            b = b0 + t / 12.; k = A.kick(t); u = t / 96.; S.beat(t, eq=.45, burst=.07 * k); Sh.set(t); S.glass = .55 + .45 * k if top else 1.
            if cam == 'djc': [r_.set(t) for r_ in recs]; [g.update(pos=v3(q * .60, 15.18, TOP + 1.24), e=8. * (.8 + .5 * k)) for g, q in zip(rg, (-1, 1))]
            if cam in ('dj', 'djc'): P = {**STAND, 'chest': (16 + 4 * hit(b), 0, 6 * math.sin(math.pi * b / 2)), 'head': (12 + 13 * hit(b), 0, 8 * math.sin(math.pi * b / 2)), 'wl.L': (.12, -.36, -.27 + .02 * hit(b)), 'wl.R': (.10 + .06 * math.sin(math.pi * b), -.38, -.27), 'el.L': (1, .5, -.4), 'el.R': (1, .5, -.4), 'curl.L': .3, 'curl.R': .3}; P = blend(P, {**P, **UPR, 'head': (-6, 0, 0)}, ease((t % 96 - 52) / 8.) * (1 - ease((t % 96 - 90) / 6.))); S.pose(P, loc=lead, wind=(-.3, .4, .1), time=t / 24, ring=4 + 6 * k)
            elif cam == 'back': P, z = jump(b); S.pose(blend(wave(b), P, .0), loc=lead, wind=(-.3, .4, .1), time=t / 24, ring=4 + 6 * k)
            else: S.pose(catch(b), loc=lead, R=RZ(16 if cam == 'duo' else 0), wind=(-.3, .4, .08), time=t / 24, pulse=.7 + 1.4 * k, ring=4 + 6 * k)
            C.pose(t, b0); [g.update(pos=v3(x, y, TOP + 3.6), e=e_ * (1 + .25 * k)) for g, (x, y, e_) in zip(gl, ((-4.5, 7, 170), (4.5, 8, 170), (0, 12.5, 230 if cam != 'djc' else 105)) if not top else ((-5, 10, 120), (5, 10, 120), (0, 10, 60)))]
            if cam == 'front': S.camera((-1.3 + 1.6 * u, 3.1 - .35 * u, TOP + 1.0 + .35 * u), (.10, 8.6, TOP + 1.16), 26, -2 + 3 * u)
            elif cam == 'low': S.camera((1.25 - .7 * u, 5.1, TOP + .22), (-.05, 8.6, TOP + 1.42), 21, 7 - 6 * u, near=.06)
            elif cam == 'crane': S.camera((4.6 - 4.6 * ease(u), 1.0 + .2 * u, TOP + 5.4 - 3.3 * ease(u)), (.2, 9.3, TOP + .95), 27, 5 - 5 * u)
            elif cam == 'side': S.camera((5.9, 4.9 + 2.6 * u, TOP + 1.0), (-1.2, 8.7 + 1.0 * u, TOP + 1.14), 30, 1 - 2 * u)
            elif top: S.camera((.0, 9.98, TOP + 13.2 - 1.6 * u), (0, 10., TOP), 27, 10 + 34 * u)
            elif cam == 'duo': S.camera((.45 - .5 * u, 3.7 + .25 * u, TOP + 1.18), (.08, 7.7, TOP + 1.20), 31, 2 - 4 * u)
            elif cam == 'dj': S.camera((-1.7 + 1.6 * u, 7.6 + .6 * u, TOP + 1.75), (.1, 16.2, TOP + 1.48), 29, -2 + 3 * u)
            elif cam == 'djc': S.camera((-1.15 + 1.35 * u, 12.70 + .5 * u, TOP + 1.84), (.0, 15.75, TOP + 1.355), 27, -3.5 + 6 * u, near=.06)
            else: S.camera((-1.1 + 1.3 * u, 12.9 - .5 * u, TOP + 1.05 + .35 * u), (.0, 0., TOP + 2.7), 23, 2 - 3 * u)
        return S, fr
    return make
# ---------------------------------------------------------------- night: he carries the light
def nstreet(cam):
    """the same street at night; windows and lamps wake up where he passes"""
    def make(E, A):
        W_ = Street(E, A, sunC=(0, -430, -60), sunR=60, key=1.1, amb=.80, sky=NIGHT, star=1., rays=0., haze=.16, shn=2.2); S = W_.S; nightlight(S, 1.25, .80); S.sun.hide = S.sun.off = True; S.panel = .85; S.fill((-.3, -1, -.3) if cam == 'back' else (.5, 1, -.35), 1.1, '#6a62ff'); gl = S.glow('#ffb24a'); g2 = S.glow('#ff9a3a'); mini = S.prop(MiniSun(.10, (0, -1, .1) if cam != 'back' else (0, 1, .1), A), 243); ys = W_.start(33.)
        def fr(t):
            ph = t / 24.; k = A.kick(t); u = t / 96.; P, p, R = W_.go(ph, ys, swing=.0, groove=.5); C_ = carry(t / 12.); P.update({q: C_[q] for q in C_ if q[:2] in ('wl', 'el', 'cu', 'ha', 'sp') or q in ('head',)}); P['chest'] = (7, 0, 2 * math.cos(2 * math.pi * ph)); S.pose(P, loc=p, R=R, wind=(.1, .35, .06), time=t / 24, pulse=.7 + .8 * k, ring=3 + 4 * k); y, z = p[1], p[2]; m = p + v3(.0, -.42, 1.375 + .012 * math.sin(t * .2)); mini.set(m, t, .10 * k); gl.update(pos=m + v3(0, -.05, .06), e=7.5 * (.92 + .16 * k)); g2.update(pos=p + (v3(0, -1.9, 2.9) if cam != 'back' else v3(0, -2.2, 1.9)), e=(150. if cam != 'back' else 210.) * (.92 + .16 * k)); S.beat(t); S.lwave = (0., y + 80., 80. + (1.2 if cam != 'back' else 5.5) + .02 * t, 3.2)
            if cam == 'front': S.camera((-.75 + .6 * u, y - 3.2 - .2 * u, z + 1.72 + .1 * u), (.0, y + .3, z + 1.10), 29, -3 + 3 * u)
            elif cam == 'back': S.camera((.7 - .6 * u, y + 4.3, W_.hs(y + 4.3) + .75), (.05, y - 20, z - 2.4), 24, 2 - 2 * u)
            else: S.camera((1.05 - .3 * u, y - 1.75, z + 1.50), (-.02, y - .12, z + 1.40), 38, 2 - 3 * u, near=.06)
        return S, fr
    return make
def nightwave(E, A):
    """the dark town from the water: with every beat a ring of windows wakes up around his light"""
    S = Scene(E, A, hero=False, sunC=(-60, -430, -60), sunR=60, key=1.1, amb=.84, rays=0., haze=.26, mis=1.8, sky=NIGHT, star=1., fogd=230.); nightlight(S, 1.8, .98); S.sun.hide = S.sun.off = True; S.fill((.4, .7, -.4), 1.0, '#6a5cff'); S.shc = (0, 15, 14); S.shr = 105.; gl = [S.glow('#ffae42'), S.glow('#ffae42')]; mini = S.prop(MiniSun(.95, (0, -1, -.15), A), 243); S.panel = .92; S.bulb = 1.; C = v3(1.5, 10., float(ground(1.5, 10.)) + 8.6)
    def fr(t):
        k = A.kick(t); u = t / 96.; q = sum(ease((t - 12 * i + 1.) / 11.) for i in range(9)); mini.set(C + v3(0, 0, .25 * math.sin(t * .06)), t, .15 * k); gl[0].update(pos=C + v3(0, -1.5, .5), e=900. * (.92 + .16 * k)); gl[1].update(pos=C + v3(0, -9., 5.), e=(700 + 420 * q) * (.92 + .16 * k)); S.lwave = (C[0], C[1], 1. + 7.6 * q, 6.); S.beat(t, eq=.45); S.camera((-20 + 22 * u, -80 + 14 * u, 3.4 + 3.2 * u), (1.5, 20, 11.0 + 2.5 * u), 29 + 2 * u, -3 + 3 * u)
    return S, fr
def roofs(E, A):
    """people on the roofs; one more light on every beat"""
    TERRAIN.update(hill=.62, side=None); r = np.random.default_rng(5); Q = [(-7.4, -2.6, 6.0, 5.0), (3.6, -1.2, 6.2, 5.0), (-12.8, 5.2, 6.2, 5.0), (-1.6, 6.2, 6.0, 5.0), (9.8, 5.4, 6.4, 5.0), (-7.0, 13.4, 6.2, 5.0), (4.6, 14.0, 6.2, 5.0), (14.6, 13.2, 5.8, 5.0)]; R_ = [(x, y, max(float(ground(x + dx, y + dy)) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2)) + (3.0, 3.4, 3.6, 3.0, 3.2, 3.8, 3.2, 3.0)[i], w, d) for i, (x, y, w, d) in enumerate(Q)]
    S = Scene(E, A, hero=False, sunC=(0, -430, -60), sunR=60, key=1.1, amb=.90, hill=.62, keep=lambda x, y: all(abs(x - q[0]) > q[3] / 2 + 3.5 or y > q[1] + q[4] / 2 + 3.3 or y < q[1] - q[4] / 2 - 3.6 for q in R_), sp=5.2, rays=0., haze=.24, mis=1.8, sky=NIGHT, star=1., fogd=170., shn=9.); nightlight(S, 1.5, .90); S.sun.hide = S.sun.off = True; S.panel = .78; S.fill((.4, 1, -.4), 1.0, '#6a5cff'); S.fill((-.6, .7, -.3), .9, '#b060ff'); b = B(); D = []; mi = []; UPB_ = lambda b_: {**listen(b_, .6), **UPR, 'handabs.R': ((.1, -.2, .97), (0, -.9, -.2)), 'curl.R': .35, 'head': (-10 + 4 * hit(b_), 0, 0)}
    for i, (x, y, z, w, d) in enumerate(R_):
        terrace(b, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, r, .95, H=22.); planter(b, (x + (w / 2 - .5) * (1 if i % 2 else -1), y - d / 2 + .5, z), r, r.uniform(.8, 1.)); (chimney(b, (x + w / 2 - .7, y + d / 2 - .7, z), 1.3) if i % 2 else antenna(b, (x - w / 2 + .8, y + d / 2 - .8, z), 2.2)); lights(b, (x - w / 2, y + d / 2 - .2, z + 2.5), (x + w / 2, y + d / 2 - .2, z + 2.5), 9, .4, .07); [b.box((x + sg * w / 2, y + d / 2 - .2, z + 1.3), (.07, .07, 2.5), 'trim') for sg in (-1, 1)]; D.append(dict(p=(x + r.uniform(-1.2, .8), y - 1.7, z + .02), rz=r.uniform(-16, 16), look=i * 3 + 1, sc=1.15, kind=lambda b_: (UPB_(b_), 0.))); mi.append(S.prop(MiniSun(.17, (0, -1, .1), A), 243))
    S.put(b); C = Crowd(S, D); gl = [S.glow('#ffae48') for _ in range(4)]; S.nearc = (0, 5, 11); S.popk = .0; O_ = (3, 1, 4, 0, 5, 2, 6, 7)
    def fr(t):
        k = A.kick(t); u = t / 96.; C.pose(t); S.beat(t); P_ = []
        for i, ((h, d), m) in enumerate(zip(C.D, mi)): t0 = 12 * O_.index(i) - 2; e = 1 - math.exp(-max(0, t - t0) / 3.2); rz = math.radians(d['rz']); p = v3(*d['p']) + v3(-.31 * math.cos(rz), -.31 * math.sin(rz) - .12, 2.78); m.g.R = max(1e-3, .22 * e); m.set(p, t, .15 * k); P_.append((p, e))
        for i, g in enumerate(gl): p, e = P_[O_[i]]; g.update(pos=p + v3(0, -.8, .3), e=70. * e * (.92 + .16 * k))
        S.camera((-4.0 + 5.5 * u, -20.5 + 1.0 * u, 8.6 + 2.4 * u), (.8 - .3 * u, 6., 10.6 + 1.0 * u), 29, -2 + 3 * u)
    return S, fr
def gift(E, A):
    """he gives half of the light away"""
    S = Scene(E, A, sunC=(0, -430, -60), sunR=60, key=1.1, amb=.82, keep=lambda x, y: y > 15., sp=5.4, rays=0., haze=.2, mis=2.2, sky=NIGHT, star=1., zf=3.0, blur=1.2, ao=.5, shn=1.8); nightlight(S, 1.1, .82); S.sun.hide = S.sun.off = True; S.panel = .6; roofset(S, seed=37); S.fill((.1, 1, -.3), .7, '#6a5cff'); S.fill((-1, -.4, -.2), .9, '#8a70ff'); S.fill((1, -.3, -.2), .9, '#c06aff'); C0 = v3(-1.2, 7.4, TOP + .02); C = Crowd(S, [dict(p=C0 + v3(.62, 0, 0), rz=-74., look=0, sc=.97)], full=True); gl = [S.glow('#ffb24a'), S.glow('#ffb24a')]; A1, A2 = S.prop(MiniSun(.085, (0, -1, .1), A), 243), S.prop(MiniSun(.085, (0, -1, .1), A), 243); Sh = S.prop(ShardGeo(60, (-3, 5.5, TOP + .5), (1, 9, TOP + 3.5), (.004, .004, .01), size=(.01, .03)), 242)
    def fr(t):
        k = A.kick(t); b = t / 12.; u = t / 96.; e = ease((t - 24) / 26.); sp_ = ease((t - 44) / 18.); P = {**carry(b), 'head': (14 - 16 * ease((t - 58) / 12.), 0, 4)}; S.pose(P, loc=C0 + v3(-.62, 0, 0), R=RZ(74), wind=(.15, .3, .05), time=t / 24, pulse=.6 + .5 * k, ring=3 + 3 * k); g = ease((t - 6) / 26.); Q = blend({**listen(b, .5), 'head': (10, 0, 0)}, {**carry(b), 'head': (16 - 20 * ease((t - 62) / 12.), 0, -4)}, g); C.pose(t, move=lambda b_: (Q, 0.)); S.beat(t); Sh.set(t)
        h0, h1 = C0 + v3(-.215, -.06, 1.335), C0 + v3(.235, -.06, 1.30); mid = (h0 + h1) / 2 + v3(0, 0, .19); arc = lambda q: h0 * (1 - q) ** 2 + 2 * q * (1 - q) * mid + h1 * q * q; f_ = .012 * math.sin(t * .17); A1.g.R = .085 * (1 - .12 * sp_); a = h0 * 1. + v3(0, 0, f_); c = arc(e) + v3(0, 0, -f_ * .5); A2.g.R = max(1e-3, .076 * ease((t - 18) / 14.)); A1.set(a, t, .10 * k); A2.set(c, t + 40, .10 * k); gl[0].update(pos=a + v3(0, -.03, .05), e=3.4 * (.9 + .2 * k)); gl[1].update(pos=c + v3(0, -.03, .05), e=3.4 * ease((t - 18) / 14.) * (.9 + .2 * k)); q = ease(u); S.camera(C0 + v3(.35 - .35 * q, -3.35 + .75 * q, 1.42 + .02 * q), C0 + v3(.0, 0, 1.36 + .04 * q), 38 + 3 * q, 2 - 2 * q, near=.06)
    return S, fr
def climb(E, A):
    """more and more people follow him up the steps, every one with a light"""
    W_ = Street(E, A, sunC=(0, -430, -60), sunR=60, key=1.1, amb=.86, sky=NIGHT, star=1., rays=0., haze=.18, shn=6.5); S = W_.S; nightlight(S, 1.5, .86); S.sun.hide = S.sun.off = True; S.panel = .95; S.fill((.2, -1, -.4), 1.3, '#8a70ff'); D = [(-.95, 1.9), (.95, 2.2), (0., 3.5), (-1.35, 4.6), (1.3, 4.9), (.1, 6.1), (-1.05, 7.4), (1.1, 7.6)]; mi = [S.prop(MiniSun(.105, (0, 1, .15), A), 243) for _ in range(9)]; gl = [S.glow('#ffae48') for _ in range(4)]; C = Crowd(S, [dict(p=(0, 0, 0), rz=180., look=k) for k in range(8)]); ys = 9.
    def fr(t):
        ph = t / 24.; k = A.kick(t); u = t / 96.
        def one(h, x, back, q, i):
            P, p, R = W_.go(ph + q, ys - back - ST * 1.5 * q, True, ST * 1.5, swing=.9, lean=8.); P.update({**{a: v for a, v in UPR.items()}, 'curl.R': .4, 'handabs.R': ((.05, -.25, .96), (0, -.9, -.2)), 'head': (0, 0, 0)}); p = p + v3(x, 0, 0); S.pose(P, hero=h, loc=p, R=R, wind=(0, -.6, .1), time=t / 24 + i * .3, scale=1. if i == 0 else .95 + .02 * (i % 4)); m = p + v3(-.30, .30, 2.38); mi[i].set(m, t + 9 * i, .12 * k); return m, p
        m0, p0 = one(None, 0., 0., 0., 0); gl[0].update(pos=m0, e=34.); S.nearc = p0 + v3(0, -3, 0)
        for i, ((h, d), (x, back)) in enumerate(zip(C.D, D)):
            m, _ = one(h, x, back, (i * .5) % 1., i + 1)
            if i < 3: gl[i + 1].update(pos=m + v3(0, .4, .2), e=34.)
        y, z = p0[1], p0[2]; S.beat(t); S.lwave = (0., y - 80., 80. + 6., 6.); S.camera((.8 - 1.0 * u, y + 4.3, z + 2.9), (0, y - 1.9, z + 1.15), 28, -2 + 3 * u)
    return S, fr
SHOTS = dict(F1.SHOTS); SHOTS.update({'pg_' + c: (party(c, 'gold'), 0, 96) for c in ('front', 'low', 'crane', 'side', 'top', 'duo', 'dj', 'back')}); SHOTS.update({'pn_' + c: (party(c, 'night'), 0, 96) for c in ('front', 'low', 'crane', 'side', 'top', 'duo', 'dj', 'back')}); SHOTS.update({'pd_' + c: (party(c, 'dawn'), 0, 96) for c in ('front', 'low', 'crane', 'side', 'top', 'duo', 'dj', 'back')}); SHOTS['pn_djc'] = (party('djc', 'night'), 0, 96); SHOTS.update({'ns_' + c: (nstreet(c), 0, 96) for c in ('front', 'back', 'close')}); SHOTS.update(nightwave=(nightwave, 0, 96), roofs=(roofs, 0, 96), gift=(gift, 0, 96), climb=(climb, 0, 96))

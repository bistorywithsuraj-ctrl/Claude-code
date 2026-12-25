"""All new scenes of the full video. Every shot counts its own frames from 0; 12 frames = 1 beat, 48 = 1 bar."""
from shots import *; from moves2 import *; from geo2 import *
import shots as OLD
AF = dict(p=(0, .05, .14, .30, .48, .70, 1.), c=('#fff4c8', '#ffe395', '#ffcd70', '#f9ad6c', '#dd93a4', '#8f8ccb', '#4d63b8'), g=1., a0='#a87c86', a1='#7689de', fw='#ffc070', fc='#8f74b0', rayc='#ffb861', blo='#ffa14a')
GREY = dict(p=(0, .07, .18, .34, .52, .72, 1.), c=('#dcdce2', '#bcc3d3', '#98a3be', '#7683a7', '#5b688f', '#46517a', '#303a60'), g=1., a0='#666f95', a1='#7384bd', fw='#aeb7cc', fc='#59648d', rayc='#c4cde6', blo='#9fb0da')
NIGHT = dict(p=(0, .10, .24, .40, .58, .78, 1.), c=('#5a4a9c', '#443c8e', '#33327b', '#262967', '#1c2055', '#141844', '#0c1033'), g=1., a0='#403c78', a1='#4b58ba', fw='#46408c', fc='#1e2358', rayc='#8f9cff', blo='#ff9a4a')
DAWN = dict(p=(0, .06, .16, .30, .48, .70, 1.), c=('#fff8dc', '#ffe9a6', '#ffc86c', '#ff9e60', '#f27a86', '#a066be', '#4d56bd'), g=1., a0='#b06a74', a1='#6a70e4', fw='#ffb04c', fc='#7e4fae', rayc='#ffb04a', blo='#ff9a3e')
def mixh(a, b, t): f = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); c = f(a) + (f(b) - f(a)) * t; return '#%02x%02x%02x' % tuple(int(round(x)) for x in c)
def mixs(A_, B_, t):
    A_, B_ = {**SKYD, **A_}, {**SKYD, **B_}; o = {}
    for k in A_: a, b = A_[k], B_[k]; o[k] = tuple(mixh(x, y, t) for x, y in zip(a, b)) if k == 'c' else (tuple(x + (y - x) * t for x, y in zip(a, b)) if k == 'p' else (mixh(a, b, t) if isinstance(a, str) else a + (b - a) * t))
    return o
def light(S, C=None, key=None, col=None, amb=None, keyC=None):
    """change the light during a shot"""
    if C is not None: S.sunC = np.array(C, float); S.sun.C = S.sunC
    if C is not None or keyC is not None: S.kd = nrm(np.array(S.sunC if keyC is None else keyC, float)); S.dirty = True
    if key is not None: S.kcol = lin(col or '#ffb768') * key / math.pi
    if amb is not None: S.amb = amb
Zt = np.array([0, 0, TOP]); v3 = lambda *a: np.array(a, float)
# ---------------------------------------------------------------- the street of steps
TR = ST / 4.
class Street:
    def __init__(s, E, A, y0=-9., y1=44., **k):
        s.y0, s.y1 = y0, y1; TERRAIN.update(hill=.8, side=None); s.hs = lambda y: float(_g(0., y)) + .35; _g = lambda x, y: ground(x, y); r = np.random.default_rng(17); ex = []
        for i, y in enumerate(np.arange(y0 + 2.5, y1 + 6, 6.1)):
            for sg in (-1, 1): yy = y + (2.6 if sg > 0 else 0) + r.uniform(-.5, .5); ex.append((sg * (2.45 + 3.2 + r.uniform(0, .35)), yy, float(ground(0, yy)) + r.uniform(-.2, .5), sg * math.pi / 2 + r.uniform(-.05, .05), r.uniform(.98, 1.10)))
        s.S = S = Scene(E, A, **{**dict(sunC=(0, -430, 66), sunR=74, key=5.2, amb=1.05, hill=.8, keep=lambda x, y: abs(x) > 10.5, sp=5.8, yr=(-34, 74), extra=ex, landz=-1.25, rays=.55, haze=.2, mis=2.2), **k}); b = B(); stairs(b, r, y0, y1, s.hs, 2.1, TR); s.bulbs = []
        for i, y in enumerate(np.arange(y0 + 3, y1, 5.2)): z = s.hs(y); lights(b, (-3.7, y, z + 4.5), (3.7, y - 1.4, z + 4.3), 11, .55, .065)
        for i, y in enumerate(np.arange(y0 + 6.2, y1, 10.4)): z = s.hs(y); laundry(b, (-3.6, y, z + 4.0), (3.6, y + .5, z + 4.1), r, 7)
        for i, y in enumerate(np.arange(y0 + 1.4, y1, 3.1)): sg = -1 if i % 2 else 1; planter(b, (sg * 1.78, y, s.hs(y) + .02), r, r.uniform(.62, .92))
        S.put(b)
    def start(s, y): m = round((y - s.y0 - .36) / TR - .5); return s.y0 + (m + .5) * TR + .36
    def go(s, ph, ys, up=False, st=ST, **k):
        """walk down (or up) the steps; returns pose, place, facing"""
        sg = 1 if up else -1; yo = ys if not up else s.y0 + (round((ys - s.y0 + .36) / TR - .5) + .5) * TR - .36; hf = lambda D: s.hs(s.y0 + (math.floor((yo + sg * D - s.y0) / TR + 1e-6) + .5) * TR); zb = lambda q: s.hs(yo + sg * q) - (.05 if not up else -.02); P, d, z = walk(ph, hf, zb, st, **k); return P, v3(0, yo + sg * d, z), RZ(180) if up else np.eye(3)
def street(cam):
    def make(E, A):
        W_ = Street(E, A, **{'back': dict(flare=.5, haze=.26), 'front': dict(haze=.12, rays=0.), 'feet': dict(rays=0., shn=1.6), 'over': dict(rays=0., shn=6., hat=.8), 'up': dict(rays=0., haze=.14), 'upb': dict(rays=0., haze=.2)}[cam]); S = W_.S; S.fill((-.3, -1, -.35) if cam in ('back', 'upb') else (.5, 1, -.3), 2.1, '#a08cff'); ys = W_.start(26. if cam != 'over' else 37.); up = cam in ('up', 'upb')
        if cam in ('up', 'upb'): S.sky = mixs(AF, GREY, .0) if cam == 'x' else S.sky
        Bd = S.prop(BirdGeo(12, (0, -60, 40), (30, 16, 8), 6), 241)
        y0_ = lambda u: ST * 4 * u
        def fr(t):
            k = A.kick(t); ph = t / 24.; P, p, R = W_.go(ph, ys if not up else 6., up, ST if not up else ST * 1.5, swing=1. if not up else 1.7, lean=2. if not up else 13.); S.pose(P, loc=p, R=R, wind=(.1, .35, .06) if not up else (0, -.8, .1), time=t / 24, pulse=.6 + 1.2 * k, ring=4 + 5 * k); S.beat(t, eq=.0, burst=.05 * k); Bd.set(t); u = t / 96.; y, z = p[1], p[2]
            if cam == 'back': yc = y + 4.7 - .6 * u; S.camera((.75 - .65 * u, yc, W_.hs(26. - y0_(u) + 4.7 - .6 * u) + .95 + .25 * u), (.05, y - 20, z - 1.7 + .3 * u), 24, 2.5 - 2.5 * u)
            elif cam == 'front': S.camera((-.75 + .5 * u, y - 3.9 - .2 * u, z - .35 + .25 * u), (.05, y + .2, z + 1.18), 33, -3 + 3 * u)
            elif cam == 'feet': S.camera((1.25, y - .55, z + .30), (-.25, y + .02, z + .18), 34, 4 - 6 * u, near=.06)
            elif cam == 'over': S.camera((.4 - .8 * u, y - .6, z + 6.6), (.1 - .2 * u, y + .1, z), 44, 18 - 30 * u)
            elif cam == 'up': S.camera((.7 - .8 * u, y + 4.6, z + 3.2), (0, y - .3, z + .95), 30, -3 + 5 * u)
            else: S.camera((-.5 + .7 * u, y - 3.4, z - .55), (.02, y + 1.2, z + 1.25), 25, 4 - 7 * u)
        return S, fr
    return make
# ---------------------------------------------------------------- his roof
def roofset(S, z=TOP, w=(-9.4, 4.6), d=(5., 11.4), seed=31, poles=True):
    b = B(); r = np.random.default_rng(seed); terrace(b, *w, *d, z, r, .85); planter(b, (w[0] + 3.5, d[0] + .6, z), r, 1.1); planter(b, (w[1] - .7, d[0] + .5, z), r, 1.); planter(b, (w[1] - .8, d[1] - .6, z), r, 1.15); planter(b, (w[0] + 1., d[1] - .7, z), r, .95); chimney(b, (w[0] + 1.9, d[1] - .9, z), 1.5); antenna(b, (w[1] - 1.9, d[1] - .5, z), 2.6)
    if poles:
        P = [(x, y) for x in (w[0] + .6, w[1] - .2) for y in (d[0] + .15, d[1] - .15)]; [b.box((x, y, z + 1.55), (.07, .07, 3.2), 'trim') for x, y in P]; lights(b, (*P[0], z + 3.05), (*P[2], z + 3.15), 22, .8, .06); lights(b, (*P[1], z + 3.05), (*P[3], z + 3.15), 22, .8, .06); lights(b, (*P[0], z + 3.05), (*P[1], z + 3.05), 9, .4, .06); lights(b, (*P[2], z + 3.15), (*P[3], z + 3.15), 9, .4, .06)
    S.put(b); return b
def solo(cam, sky=None, move=catch, b0=0.):
    """the signature move on his own roof, several cameras"""
    def make(E, A):
        S = Scene(E, A, sunC=dict(back=(26, -430, 92)).get(cam, (-40, -430, 80)), sunR=96, key=5.1, amb=1.08, keep=lambda x, y: y < 2 or y > 13.5, sp=5.5, rays=.5, flare=.35 if cam == 'back' else 0., hx=1.15, mis=2.2, haze=.2, sky=sky); roofset(S); S.fill((-.3, -1, -.3) if cam == 'back' else (.4, 1, -.3), 2.4, '#b09aff'); S.fill((.5, -.8, -.25) if cam == 'back' else (-.7, .4, -.2), 1.4, '#ff9a5a'); Sh = S.prop(ShardGeo(70, (-7, 3, TOP), (5, 12, TOP + 5), (.01, .02, .008)), 242); pos = v3(-1.2, 7.6, TOP + .02)
        if cam == 'side': S.sea = SeaGeo(wide=True)          # looks along the shore: without this the water ends in a slanted line
        def fr(t):
            b = b0 + t / 12.; k = A.kick(t); S.pose(move(b), loc=pos, R=RZ(0), wind=(-.35, .5, .08), time=t / 24, pulse=.7 + 1.5 * k, ring=4 + 6 * k); S.beat(t, eq=.5, burst=.07 * k); Sh.set(t); u = t / 96.
            if cam == 'front': S.camera(pos + v3(.7 - 1.3 * u, -4.3 + .3 * u, 1.05 + .25 * u), pos + v3(0, 0, 1.12), 29, 3 - 5 * u)
            elif cam == 'low': S.camera(pos + v3(-1.35 + .6 * u, -2.2, .28), pos + v3(.03, .1, 1.30), 24, -7 + 6 * u, near=.06)
            elif cam == 'side': S.camera(pos + v3(4.4, -1.2 + 1.8 * u, 1.15), pos + v3(0, -.25, 1.15), 34, 2 - 3 * u)
            else: S.camera(pos + v3(.62 - .25 * u, 3.3 - .3 * u, .55 + .1 * u), pos + v3(-.10, -4., 2.15), 24, -3 + 3 * u)
        return S, fr
    return make
CRN = [(0, (-.15, -1.6, -.3)), (.5, (-.22, -4.2, -1.25)), (1, (-.3, -12, -.35))]
def ledge(cam):
    """sitting on the edge of his roof above the bay"""
    def make(E, A):
        S = Scene(E, A, sunC=(-6, -430, 80), sunR=84, key=5.0, amb=1.08, hill=.62, side=lambda x, y: .6 * bay(x, y), keep=lambda x, y: y < 0 or y > 14, sp=5.6, rays=.5, flare=.5 if cam in ('crane', 'back') else 0., mis=2., sky=mixs(AF, SKYD, .35)); z = TOP + 2; roofset(S, z, (-7, 6), (4.2, 11.), 33); S.fill((-.3, -1, -.3) if cam != 'front' else (.3, 1, -.4), 2.2, '#a490ff'); pos = v3(.3, 4.18, z + .16 - .93); Bd = S.prop(BirdGeo(14, (10, -70, 48), (30, 14, 9), 5), 241)
        def fr(t):
            b = t / 12.; k = A.kick(t); S.pose(sit(b), loc=pos, wind=(-.25, .5, .1), time=t / 24, pulse=.6 + k, ring=4 + 5 * k); S.beat(t, eq=.0, burst=.05 * k); Bd.set(t); u = ease(t / 96.); q = pos + v3(0, 0, .93)
            if cam == 'crane': S.camera(q + v3(1.5 - .7 * u, 5.6 - 1.7 * u, 5.4 - 4.2 * u), q + smooth(CRN, u), 25, -5 + 5 * u)
            elif cam == 'front': S.camera(q + v3(1.5 - .7 * u, -2.8, -.75 + .3 * u), q + v3(.02, 0, .28), 27, 5 - 5 * u)
            elif cam == 'side': S.camera(q + v3(-3.6 + .5 * u, -.9, .55), q + v3(.1, -.35, .22), 36, -2 + 2 * u)
            else: S.camera(q + v3(-1.0 + .7 * u, 3.1, .95), q + v3(-.2, -9, -1.0), 30, 2 - 2 * u)
        return S, fr
    return make
def seaopen(E, A):
    """first picture: water, and the sun waiting on the line"""
    S = Scene(E, A, hero=False, town=False, sunC=(0, -430, 20), sunR=62, key=4.6, amb=1., rays=.7, flare=.75, flareL=760., mis=1.6, haze=.1); S.add(clouds(9, (-330, -640, 52), (330, -520, 118), 8, ('#ff9a62', '#f0785a', '#d8586a', '#ffb878'), 1.3), idx=300, cast=False); Bd = S.prop(BirdGeo(9, (30, -150, 26), (40, 16, 7), 8), 241); S.sea = SeaGeo(near=14.)          # no land here: the water has to reach in front of the camera
    def fr(t): u = t / 96.; k = A.kick(t); S.beat(t, burst=.04 * k, spin=t * .004, amp=.8); light(S, C=(0, -430, 14 + 12 * u)); Bd.set(t); S.camera((0, -6 - 16 * u, 1.05 + .9 * u), (0, -430, 16 + 10 * u), 34, 0)
    return S, fr
def arrive(E, A):
    """flying in from the sea: the town in the evening sun"""
    S = Scene(E, A, hero=False, sunC=(-60, -430, 150), key=5.0, amb=1.1, rays=0., haze=.34, mis=1.8, sky=AF, fogd=230.); S.fill((.4, .7, -.4), .7, '#9a86ff'); S.add(clouds(12, (-220, 150, 62), (220, 260, 120), 5, ('#ffe2bd', '#ffc7a0', '#f7a894', '#fbe9cf'), 1.1), idx=300, cast=False); Bd = S.prop(BirdGeo(18, (-6, -46, 20), (26, 12, 7), 4), 241); S.shc = (0, 15, 14); S.shr = 105.
    def fr(t): u = ease(t / 104.); k = A.kick(t); S.beat(t, eq=.55 * ease((t - 40) / 30.)); Bd.set(t * 1.2); S.camera((-34 + 26 * u, -96 + 36 * u, 2.6 + 13 * u), (2 - 3 * u, 22, 17 + 3.5 * u), 27 + 2 * u, -4 + 4 * u)
    return S, fr
def cup(E, A):
    """a hand on the headphones: the beat begins"""
    S = Scene(E, A, sunC=(-330, -300, 80), sunR=95, key=4.6, amb=1.0, town=False, mis=2.4, blur=1.4, rays=0., hx=1.12, zf=1.3, ao=.3, shn=1., dot=9.); S.fill((-.35, -1, -.25), 1.9, '#9a86ff'); S.fill((-1, .5, -.2), 1.3, '#ffb27a'); pos = v3(0, 0, 30.); EAR = {'wl.L': (.034, -.055, .150), 'el.L': (1, -.30, -.60), 'handabs.L': ((-.10, .22, 1), (-1, -.05, -.10)), 'curl.L': (.05, .10, .10, .14, .20), 'spread.L': 9}
    def fr(t): k = A.kick(t); b = t / 12.; a = ease((t - 2) / 16.); P = blend({**STAND, 'wl.L': (.10, -.20, -.30), 'curl.L': .3, 'handabs.L': ((-.2, -.5, .7), (-1, 0, 0))}, {**STAND, **EAR}, a); P['head'] = (2 + 9 * k * a, 3, 4 - 6 * a); S.pose(P, loc=pos, wind=(.3, .7, .1), time=t / 24, ring=1.2 + 11 * k * a); S.beat(t); S.camera(pos + v3(1.55 - .1 * b / 4, -.42 + .1 * b / 4, 1.74), pos + v3(.04, -.05, 1.70), 52 + 1.5 * b, -4 + 1.5 * b, near=.05)
    return S, fr
def face(mode):
    """close-up in the sunglasses; mode: gold = push into the sun in the lens, grey = the sun goes down in the lens, night = lit by the little sun"""
    def make(E, A):
        S = Scene(E, A, sea=False, keyC=(-300, -330, 150), key=5.2, amb=.95, mis=2.6, blur=2.6, wrap=4., envl=.55, rays=0., haze=.10, zf=.95, lens=1., lcr=11., ao=.25, shn=.8, dot=9., sky={'gold': None, 'grey': SKYD, 'night': NIGHT}[mode]); S.sun.hide = True; f1 = S.fill((.6, .9, -.2), 1.1, '#8f7bff'); S.fill((-.75, -.9, -.25), 2.3 if mode != 'night' else .5, '#ff9152'); pos = v3(2., 14., TOP + 6); b = B(); lights(b, pos + [-7, 5.5, 3.4], pos + [5.5, 4.2, 3.0], 16, .9, .06); lights(b, pos + [-6, 9, 5.0], pos + [8, 8, 4.2], 18, 1.1, .07); S.put(b); gl = S.glow('#ffb24a'); mini = S.prop(MiniSun(.055, (0, -1, .1), A), 243) if mode == 'night' else None
        def fr(t):
            u = t / 48.; k = A.kick(t); q = ease(u); g = ease((t - 4) / 30.) if mode == 'grey' else 0.
            if mode == 'grey': light(S, C=(0, -430, 86 - 150 * g), key=5.2 - 3.4 * g, col=mixh('#ffb768', '#a9b8e6', g), keyC=(-300, -330, 150)); S.sky = mixs(SKYD, GREY, g)
            if mode == 'night': light(S, key=.9, col='#8fa0ff', keyC=(200, 200, 260)); S.cfg['lens'] = .0
            P = {**STAND, 'head': (2 + 6 * k, 3, 10), 'chest': (2 * k, 0, 4)}
            if mode == 'grey': P['head'] = (8 - 12 * ease((t - 24) / 16.), 2, 12 - 26 * ease((t - 26) / 16.))
            if mode == 'night': P['head'] = (16 - 6 * q, 2, 6)
            S.pose(P, loc=pos, wind=(.45, .35, .08), time=t / 24, ring=4 + 5 * k); S.beat(t, spin=t * .010)
            if mode == 'gold': a = ease((t - 6) / 42.) ** 1.5; c0, c1 = v3(.42, -1.10, 1.70), v3(.085, -.262, 1.705); t0, t1 = v3(.0, -.03, 1.705), v3(.046, -.12, 1.690); S.camera(pos + c0 + (c1 - c0) * a, pos + t0 + (t1 - t0) * a, 58, -6 + 6 * a, near=.03)
            elif mode == 'grey': S.camera(pos + v3(.36 - .10 * q, -1.02 + .06 * q, 1.71), pos + v3(0, -.03, 1.705), 60, -4 + 3 * q, near=.05)
            else: m = pos + v3(.115 + .012 * math.sin(t * .1), -.40, 1.545 + .012 * math.sin(t * .16)); mini.set(m, t, .10 * k); gl['pos'] = m; gl['e'] = 4.4 * (.85 + .25 * k); S.camera(pos + v3(-.42 + .16 * q, -1.12, 1.62), pos + v3(.02, -.08, 1.640), 47, 3 - 4 * q, near=.05)
        return S, fr
    return make
def shadowwall(kind):
    """he walks, or stands still - and his shadow does what it wants"""
    def make(E, A):
        K = -1. if kind == 'walk' else 0.; S = Scene(E, A, town=False, sea=False, sunC=(-150, -430, 190), key=5.6, amb=.92, keyC=(-.34, -1, .40), rays=0., haze=0., shn=5.2, mis=2.2, dot=11., hat=1.1, sky=SKYD); S.sun.hide = True; r = np.random.default_rng(6); b = B(); b.box((0, 2.35, TOP + 3.2), (80, .7, 8.4), 'wallA'); b.box((0, 1.90, TOP + .16), (80, .22, .36), 'trim')
        for i in range(-9, 10):
            x = i * 4.6 + r.uniform(-.7, .7); z = TOP + r.uniform(3.7, 4.2)
            if kind == 'walk' or abs(x) > 3.2: b.box((x, 1.97, z), (1.15, .12, 1.65), 'cream'); b.box((x, 1.93, z), (.92, .10, 1.42), 'pane' if i % 3 else 'lit'); b.box((x, 1.90, z), (.06, .06, 1.42), 'trim'); [b.box((x + sg * .72, 1.93, z), (.38, .08, 1.5), 'shut') for sg in (-1, 1)]; b.box((x, 1.85, z - .92), (1.3, .34, .10), 'cream')
            if i % 2: planter(b, (x + 1.9, 1.55, TOP), r, r.uniform(.7, 1.05))
        lights(b, (-30, 1.7, TOP + 5.5), (30, 1.7, TOP + 5.5), 70, .1, .07); terrace(b, -40, 40, -7, 2.0, TOP, r, 1.1, lip=0, win=False); S.put(b); S.fill((.2, 1, -.4), 1.2, '#8f86ff'); X0 = 3.4; cp = HeroGL(E, E.cpu, None, 0); cp.shadow_only = True; S.heroes.append(cp); S.H.nocast = True; sc = 1.0 if kind == 'walk' else 2.5
        def fr(t):
            k = A.kick(t); b_ = t / 12.; ph = t / 24.; u = t / 96.
            if kind == 'walk':
                P, d, _ = walk(ph); x = X0 - d; S.pose(P, loc=(x, 0, TOP + .02), R=RZ(-90), wind=(.45, .1, .05), time=t / 24, ring=4 + 5 * k); g = ease((t - 40) / 14.); S.pose(blend(P, catch(b_), g), hero=cp, loc=(x - 1.75 - .35 * g, .55, TOP + .02), R=RZ(-90 + 90 * g), wind=(.45, .1, .05), time=t / 24, scale=1.12 + .30 * g); S.camera((x - .7 + .1 * u, -6.0, TOP + 1.30), (x - .75 - .1 * u, 1., TOP + 1.50), 30, 0)
            else:
                S.pose({**listen(b_, .25), 'head': (4, 0, 24)}, loc=(-1.75, -.9, TOP + .02), R=RZ(150), wind=(.2, .3, .05), time=t / 24, ring=4 + 5 * k); g = ease((t - 4) / 18.); S.pose(blend(listen(b_, .3), catch(b_), g), hero=cp, loc=(-.45, .62, TOP - .75 * g), R=RZ(180 - 24 + 24 * g), wind=(.2, .3, .05), time=t / 24, scale=1 + (sc - 1) * g); S.camera((.6 - .8 * u, -6.6 - .4 * u, TOP + 1.0), (.35 - .1 * u, 1., TOP + 1.80 + .25 * g), 25, -1.5 + 2.5 * u)
            S.beat(t)
        return S, fr
    return make
DUSK = dict(p=(0, .07, .16, .28, .44, .66, 1.), c=('#ffb27a', '#f07a86', '#b8509c', '#7a40a8', '#4b349c', '#2f2a80', '#1b1a5c'), g=1., a0='#8a5088', a1='#5a60d0', fw='#f08a80', fc='#6a40a8', rayc='#ff9c60', blo='#ff8a4a')
def lapse(E, A):
    """the day leaves: the sun sinks into the sea, the blue hour comes and the windows wake up"""
    S = Scene(E, A, hero=False, sunC=(-150, -430, 150), sunR=70, key=5., amb=1.1, hill=.45, sp=5.7, yr=(-34, 62), side=lambda x, y: .5 * bay(x * .8, y), rays=.5, flare=.5, star=0., mis=1.8, sky=AF, panel=.0); S.fill((-.3, -1, -.55), 1.8, '#9a86ff'); S.add(clouds(8, (-260, -620, 70), (320, -500, 150), 12, ('#ffc08a', '#f58f6a', '#e06a78', '#ffd2a0'), 1.2), idx=300, cast=False); Bd = S.prop(BirdGeo(16, (-10, -20, 40), (34, 22, 8), 12), 241); S.shc = (0, 5, 12); S.shr = 92.
    def fr(t):
        u = t / 96.; q = ease(u / .76); z = 168 - 345 * q; d = ease((62 - z) / 130.); n1, n = ease((u - .36) / .26), ease((u - .62) / .34); C = (-150 + 176 * q, -430, z)
        light(S, C=C, key=(5.2 - 1.6 * q) * (1 - .78 * d), col=mixh(mixh('#ffd59a', '#ff8f4c', min(1., 1.5 * q)), '#8f9cff', d), amb=1.1 - .24 * q + .10 * n, keyC=(C[0] + 160 * d, -430 + 500 * d, max(z, 34.) + 260 * d)); S.sky = mixs(mixs(mixs(AF, SKYD, ease(u * 1.7)), DUSK, n1), NIGHT, n); S.cfg.update(rays=.5 * (1 - d), flare=.5 * (1 - d), star=.9 * ease((u - .62) / .34))
        S.panel = .85 * ease((u - .40) / .45); S.lwave = (0., 40., 120 * ease((u - .32) / .58), 26.); S.beat(t, eq=.45 * (1 - n), burst=.04 * A.kick(t)); Bd.set(t); S.camera((-9 + 10 * u, 60 - 5 * u, 34.5 - 2.5 * u), (2, -60, 14 - 1.5 * u), 25, 2.5 - 2.5 * u)
    return S, fr
SHOTS = dict(sea=(seaopen, 0, 96), arrive=(arrive, 0, 96), cup=(cup, 0, 48), face_gold=(face('gold'), 0, 48), face_grey=(face('grey'), 0, 72), face_night=(face('night'), 0, 72), lapse=(lapse, 0, 96), wall_walk=(shadowwall('walk'), 0, 96), wall_big=(shadowwall('big'), 0, 96))
SHOTS.update({'st_' + c: (street(c), 0, 96) for c in ('back', 'front', 'feet', 'over', 'up', 'upb')}); SHOTS.update({'solo_' + c: (solo(c), 0, 96) for c in ('front', 'low', 'side', 'back')}); SHOTS.update({'ledge_' + c: (ledge(c), 0, 96) for c in ('crane', 'front', 'side', 'back')})

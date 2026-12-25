"""Demo shots, ported to the new renderer. t = frame number (fractional), 12 frames = 1 beat."""
from scene import *; from moves import *
def bay(x, y): f = np.clip((y + 26) / 22., 0, 1); return f * (1.05 * np.maximum(0, -x - 8.5) / (1 + np.maximum(0, -x - 8.5) * .012) + .42 * np.maximum(0, x - 11.5))
def s2(E, A):
    z = 23.5; S = Scene(E, A, sunC=(10, -430, 84), sunR=96, key=5.2, amb=1.05, hill=.45, side=bay, keep=lambda x, y: not (abs(x) < 9.5 and y > 30) and not (abs(x) < 5.5 and y > -40) and y < 52, sp=5.6, rays=.55, flare=.55); rng = np.random.default_rng(8); b = B()
    terrace(b, -5.2, 4.8, 39.5, 52., z, rng); lights(b, (-8.8, 45, z + 4.6), (6.9, 41.0, z + 3.9), 20, 1.0, .07); lights(b, (-7.6, 38, z + 3.6), (8.2, 36.2, z + 3.2), 20, 1.1, .07)
    b.box((-5.35, 41., z + 2.0), (.09, .09, 4.2), 'trim'); chimney(b, (-4.3, 40.4, z), 1.25); planter(b, (-3.35, 40.1, z), rng, .95); planter(b, (4.1, 40.2, z), rng, 1.1); planter(b, (4.35, 41.6, z), rng, .8); b.box((3.2, 40.05, z + .22), (.7, .5, .44), 'roofB'); antenna(b, (4.55, 44.2, z), 2.5)
    terrace(b, 6.6, 12.5, 33.5, 43.5, z + 1.1, rng); chimney(b, (7.5, 36.0, z + 1.1), 1.5); planter(b, (7.2, 41.6, z + 1.1), rng, 1.1); terrace(b, -14.5, -7.2, 34, 45.5, z + 2.2, rng); planter(b, (-7.9, 42.6, z + 2.2), rng, 1.15); planter(b, (-7.8, 40.6, z + 2.2), rng, .9); laundry(b, (-8.0, 39.6, z + 4.1), (-12.6, 36.4, z + 4.2), rng, 5); S.put(b)
    pos = np.array([.35, 40.55, z + .02]); S.fill((-.25, -1, -.45), 1.9, '#9a86ff'); Bd = S.prop(BirdGeo(18, (-20, -40, 44), (22, 12, 9), 3), 241); Sh = S.prop(ShardGeo(90, (-6, 33, z + .2), (6, 46.5, z + 5.2), (.012, .035, .006)), 242)
    def fr(t):
        u = (t - 24) / 24.; k = A.kick(t); P = keys([(0, STAND), (.66, STAND), (.98, CROUCH, inn)], u); P = {**P, 'head': (P['head'][0] + 6 * k, P['head'][1], P['head'][2])}
        S.pose(P, loc=pos, wind=(-.25, .75, .12), time=t / 24, pulse=.6 + 1.4 * k, ring=4 + 5 * k); S.beat(t, eq=.6, burst=.06 * k); Bd.set(t); Sh.set(t); q = out(u, 2.); c = pos + np.array([1.5 - .75 * q, 6.9 - 2.9 * q, 1.75 - .45 * q]); S.camera(c, pos + np.array([.15, -8, 1.95 + .25 * q]), 23, 3.5 - 2.5 * u)
    return S, fr
def s1(E, A):
    S = Scene(E, A, sea=False, keyC=(-300, -330, 150), key=5.2, amb=.95, mis=3.2, blur=2.6, wrap=4., envl=.55, rays=0., haze=.10, zf=.95, lens=1., lcr=11., ao=.25, shn=.8, dot=9.); S.sun.hide = True; S.fill((.6, .9, -.2), 1.1, '#8f7bff'); S.fill((-.75, -.9, -.25), 2.3, '#ff9152'); pos = np.array([2., 14., TOP + 6]); b = B(); q = pos
    lights(b, q + [-7, 5.5, 3.4], q + [5.5, 4.2, 3.0], 16, .9, .06); lights(b, q + [-6, 9, 5.0], q + [8, 8, 4.2], 18, 1.1, .07); S.put(b)
    def fr(t):
        u = t / 24.; k = A.kick(t); S.pose({**STAND, 'head': (2 + 7 * k, 3, 10), 'chest': (2 * k, 0, 4)}, loc=pos, wind=(.55, .45, .10), time=t / 24, ring=4 + 5 * k); S.beat(t, spin=t * .010); q = ease(u); c = pos + np.array([.50 - .12 * q, -1.16 + .30 * q, 1.70 + .01 * q]); S.camera(c, pos + np.array([-.005 + .02 * q, -.03, 1.705]), 62, -7 + 5 * q, near=.05)
    return S, fr
def s3a(E, A):
    S = Scene(E, A, sunC=(-52, -430, 62), sunR=92, key=5.0, amb=1.05, keep=lambda x, y: y < 0, hx=1.25, rays=.5, flare=.30, mis=2.2); S.fill((-.35, -1, -.30), 2.4, '#a08cff'); x0, y0 = 5., 8.4; b = B(); rng = np.random.default_rng(12); X = 10.
    for i in range(6): wd = (8.3, 7.4, 8.9, 7.8, 8.2, 8.5)[i]; terrace(b, X - wd, X, 5.6, 10.9, TOP, rng, .9); [planter(b, (X - wd * q, 6.05, TOP), rng, rng.uniform(.6, .9)) for q in (rng.uniform(.1, .4), rng.uniform(.6, .9))]; antenna(b, (X - wd * .5, 5.9, TOP), rng.uniform(1.8, 2.6)); X -= wd + 1.5
    for i, (dx, hh) in enumerate(((-4, 1.6), (-9.8, 1.1), (-15.4, 1.9), (-20.2, 1.3), (-26, 1.7))): chimney(b, (dx, 10.75, TOP), hh * .62)
    for i, dx in enumerate(np.arange(2, -40, -5.6)): b.box((dx, 11.0, TOP + 1.4), (.07, .07, 3.), 'trim'); lights(b, (dx, 11.0, TOP + 2.86), (dx - 5.6, 11.0, TOP + 2.86), 9, .62, .06); lights(b, (dx, 5.7, TOP + 3.3), (dx - 5.6, 5.7, TOP + 3.3), 9, .5, .055); b.box((dx, 5.7, TOP + 1.65), (.06, .06, 3.3), 'trim')
    laundry(b, (-1.2, 5.75, TOP + 2.35), (-3.6, 5.75, TOP + 2.35), rng, 4); laundry(b, (-14., 5.75, TOP + 2.35), (-16.8, 5.75, TOP + 2.35), rng, 4); S.put(b); hs = [house(300 + i, i % 3 == 0) for i in range(6)]
    for i in range(15): S.put(hs[i % 6], (8 - i * 6.1 + rng.uniform(-1.4, 1.4), rng.uniform(-17, -7), TOP - rng.uniform(5.2, 9.5)), rng.uniform(-.4, .4), 1.05, 340 + i, (i * .37) % 1)
    Bd = S.prop(BirdGeo(14, (-60, -90, 40), (26, 10, 8), 6), 241); Sh = S.prop(ShardGeo(120, (-14, 2, TOP + .2), (8, 11.4, TOP + 4.4), (.07, .012, .004)), 242)
    def fr(f):
        t = f - 48; ph = t / 12.; x = x0 - STRIDE * ph; k = A.kick(f); S.pose(run(ph), loc=(x, y0, TOP + .02 + .055 * max(0, math.sin(4 * math.pi * (ph - .30)))), R=RZ(-90), wind=(1.25, .2, .12), time=f / 24, pulse=.6 + 1.4 * k, ring=4 + 5 * k); S.beat(f, eq=.6, burst=.04 * k); Bd.set(f); Sh.set(f)
        u = t / 24.; c = np.array([x + .75 - 1.5 * u, y0 + 3.75 - .25 * u, TOP + .62 + .10 * u]); S.camera(c, (x - .42 - .25 * u, y0 - 1.2, TOP + 1.10), 29, -4.5 + 1.5 * u)
    return S, fr
def s3b(E, A):
    S = Scene(E, A, sunC=(30, -430, 80), sunR=84, key=5.2, amb=1.05, keep=lambda x, y: y > 14.5 or y < 0, sp=5.4, yr=(-34, 60), rays=0., haze=.30, mis=2.6); b = B(); rng = np.random.default_rng(21); terrace(b, -4.6, 4.4, 6., 12.6, TOP, rng, .85, lip=0); chimney(b, (3.4, 11.8, TOP), 1.5); planter(b, (-2.6, 11.9, TOP), rng, 1.1); planter(b, (1.4, 12.1, TOP), rng, 1.); antenna(b, (-3.9, 12.0, TOP), 2.7); lights(b, (-4.4, 12.4, TOP + 3.3), (4.4, 12.2, TOP + 3.0), 16, .7, .06); S.put(b); S.fill((.5, 1, -.35), 2.3, '#a08cff'); S.fill((-.6, .8, -.2), 1.0, '#ff8a4a')
    LAND = blend(run(.06), CROUCH, .35); LAND = {**LAND, 'ankle.L': (.07, -.20, .111), 'foot.L': (0, 0, 0), 'toe.L': 0, 'ankle.R': (-.09, .55, .62), 'foot.R': (80, 0, 0), 'hips_loc': (0, .06, -.20)}; UPB = {**LAUNCH, 'ankle.L': (.08, .42, .10), 'knee.L': (.05, -1, 0), 'foot.L': (70, 0, 0), 'toe.L': 30, 'ankle.R': (-.08, -.36, .72), 'knee.R': (-.12, -1, .3), 'foot.R': (20, 0, 0), 'wl.R': (.20, -.30, .38), 'wl.L': (.26, .34, -.20), 'hips': (10, 0, 6), 'chest': (4, 0, -10)}
    def fr(f):
        t = max(f - 72, 0.); q = keys([(0, LAND), (4, {**LAND, 'hips_loc': (0, -.02, -.27)}), (11, UPB, inn)], t); S.pose(q, loc=(.05, 6.62 - .030 * t, TOP + .02), wind=(-.2, .9, .1), time=f / 24, ring=6); S.beat(f, eq=.6); e = ease((t - 2.5) / 6.5); c0, c1 = np.array([-.50 - .012 * t, 5.93, TOP + .15]), np.array([-1.30, 4.55, TOP + .34 - .012 * t]); a, d = np.array([.10, 6.42, TOP + .16]), np.array([.10, 6.50, TOP + .93 + .02 * t]); S.camera(c0 + (c1 - c0) * e, a + (d - a) * e, 21 - 1.5 * e, 13 - 7 * e - .3 * t, near=.06)
    return S, fr
def s3c(E, A):
    S = Scene(E, A, sunC=(90, -430, 120), sunR=100, key=5.4, amb=1.05, keep=lambda x, y: y > 14.5, sp=5.4, yr=(-34, 66), rays=0., haze=.25, hx=1.5, mis=2.4); S.sun.hide = True; b = B(); rng = np.random.default_rng(23); terrace(b, -4.6, 4.4, 6., 12.6, TOP, rng, .85, lip=0); planter(b, (-3.2, 6.6, TOP), rng, 1.); planter(b, (2.9, 6.5, TOP), rng, .9); chimney(b, (3.4, 11.8, TOP), 1.5); antenna(b, (-3.9, 12.0, TOP), 2.7); lights(b, (-4.4, 6.2, TOP + 2.6), (-9., -1.2, TOP + 4.2), 12, .7, .07); lights(b, (4.2, 6.2, TOP + 2.4), (8.5, -1.2, TOP + 4.0), 12, .7, .07); b.box((-4.4, 6.2, TOP + 1.3), (.08, .08, 2.7), 'trim'); b.box((4.2, 6.2, TOP + 1.2), (.08, .08, 2.5), 'trim'); S.put(b)
    S.fill((.5, 1, .55), 2.2, '#a88cff'); S.fill((-.6, .5, .5), 1.4, '#ff9a5a'); Sh = S.prop(ShardGeo(110, (-4, .2, TOP - 1), (4, 9, TOP + 5), (0, .06, .02)), 242); A0 = {**LAUNCH, 'wl.L': (.26, -.36, .34), 'wl.R': (.34, .30, -.10), 'head': (4, 0, 0)}; A1 = {**GLIDE, 'hips': (4, 0, 0), 'chest': (-8, 0, 0), 'head': (22, 0, 0), 'wl.L': (.52, -.16, .30), 'wl.R': (.52, -.10, .36), 'ankle.L': (.13, -.16, .50), 'foot.L': (30, 0, 0), 'ankle.R': (-.12, .50, .40)}
    def fr(f): pt = lambda q: np.array([.02 + .12 * q, 5.3 - 4.1 * q, TOP + .22 + 1.25 * out(q, 2.)]); t = (f - 84) / 12.; p = pt(t); S.pose(blend(A0, A1, ease(t * 1.5)), loc=p, R=rot((1, 0, 0), math.radians(-6 + 10 * t)), wind=(-.05, .95, .15), time=f / 24, pulse=1., ring=6); S.beat(f, eq=.5); Sh.set(f); S.camera((-.58 + .36 * t, 3.05 - 2.42 * t, TOP - .30 + .86 * t * t), (p[0] - .02, p[1], p[2] + .74 + .10 * t), 18.5, 9 - 14 * t, near=.06)
    return S, fr
def s4a(E, A):
    S = Scene(E, A, sunC=(4, -430, 48), sunR=104, key=5.2, amb=1.1, hill=.45, sp=5.7, yr=(-34, 62), side=lambda x, y: .5 * bay(x * .8, y), rays=.6, flare=.62, flareL=460., mis=2.2); S.fill((-.3, -1, -.55), 2.1, '#9a86ff'); Bd = S.prop(BirdGeo(24, (-8, 0, 34), (30, 22, 7), 12), 241); Sh = S.prop(ShardGeo(150, (-7, 38, 24), (7, 62, 34), (0, .05, .015)), 242)
    def fr(f):
        t = (f - 96) / 24.; path = lambda q: np.array([.3, 58. - 11. * q, 30.1 + 1.9 * math.sin(math.pi * (.30 + .55 * q)) - 2.2 * q]); P = keys([(0, {**GLIDE, 'wl.L': (.42, .20, .34), 'wl.R': (.42, .16, .38)}), (.55, GLIDE), (1, blend(GLIDE, REACH, .85))], t); b_ = .02 * math.sin(f * .5); k = A.kick(f); p = path(t); S.pose({**P, 'ankle.L': (P['ankle.L'][0], P['ankle.L'][1] + b_, P['ankle.L'][2])}, loc=p, R=RZ(4) @ rot((0, 1, 0), math.radians(-9 + 14 * t)), wind=(-.1, 1.05, .25), time=f / 24, pulse=.7 + 1.5 * k, ring=6)
        S.beat(f, eq=.6, burst=.06 * k); Bd.set(f); Sh.set(f); S.camera(p + np.array([-.95 + .9 * t, 3.55 - .55 * t, 2.05 - .35 * t]), p + np.array([.15, -7., .10 + .30 * t]), 20, 8 - 13 * t)
    return S, fr
def s4b(E, A):
    S = Scene(E, A, sunC=(0, -430, 118), sunR=70, key=5.2, amb=1.1, mis=2.8, rays=.75, blur=1.2, wrap=6., zf=.34, ao=.12, shn=1.2, dot=9.); S.fill((-.25, -1, -.5), .62, '#a690ff'); S.fill((.5, -1, -.25), 1.35, '#ffa468'); S.fill((-1, .42, -.22), 6.4, '#ffba55'); S.fill((1, .42, -.10), 5.0, '#ffa04a'); gl = S.glow(); pos = np.array([0, 10., 44.]); Sh = S.prop(ShardGeo(130, (-3, 3, 43), (3, 9.6, 48), (0, 0, .004), size=(.006, .030)).explode(), 242); S.H.show(('skin', 'jacket', 'cuffL')); core = S.prop(CoreGeo(), 243)
    def fr(f):
        t = f - 120; cl = keys([(0, {'c': 0.}), (8, {'c': .06}), (12, {'c': 1.}, inn), (24, {'c': 1.})], t)['c']; rise = out((t + 1.5) / 7.5, 3); sq = 0 if t < 11.4 else .5 * math.exp(-(t - 12) / 4.) * min((t - 11.4) / 1.5, 1); c = (.10 + .85 * cl, .04 + .96 * cl, .0 + 1.0 * cl, .03 + .97 * cl, .08 + .92 * cl); e = 1.735
        P = {'chest': (0, 0, 16), 'head': (0, 0, 0), 'hips': (0, 0, 6), 'clav.L': (14, 16), 'wrist.L': np.array([.072 - .010 * cl, -.47, 1.40 + .262 * rise + .030 * cl]), 'elbow.L': (.8, .1, -1), 'handabs.L': ((-.05 - .10 * cl, -.12, 1), (-math.sin(math.radians(132 * cl ** 1.6)), -math.cos(math.radians(132 * cl ** 1.6)), -.12)), 'curl.L': (c[0], c[1] * .93, c[2] * .96, c[3], c[4]), 'spread.L': 21 * (1 - cl), 'wl.R': (.2, .2, -.45)}; k = A.kick(f); g = ease((t - 11.) / 2.5)
        S.pose(P, loc=pos + np.array([-.075, -.055, .075]), wind=(0, .3, 0), time=f / 24); S.hand(); S.beat(f, burst=.42 * g); q = S.joint('mid1.L'); pc = q * .5 + S.joint('mid3.L', True) * .5; core.set(pc, max(.001, cl) * .021); gl['pos'] = pc; gl['e'] = 2.2 * max(0, cl - .35) * (.8 + .4 * k); u = t / 24.; c0 = pos + np.array([.01, -.13, e]); S.camera(c0, c0 + np.array([.0, -10, 1.78]), 26.5 + 3.0 * u - 1.6 * sq, -3 + 5 * u, near=.10); ex = max(0., t - 11); Sh.set(f, (q + np.array([0, -.10, 0]), 1.9 * (1 - math.exp(-ex / 5.)), 1.), min(ex / 1.5, 1.))
    return S, fr
def p1(E, A):
    S = Scene(E, A, sunC=(-330, -300, 80), sunR=95, key=4.6, amb=1.0, town=False, mis=2.6, blur=1.6, rays=0., hx=1.12, zf=1.6, ao=.3, shn=1., dot=9.); S.fill((-.35, -1, -.25), 1.9, '#9a86ff'); S.fill((-1, .5, -.2), 1.3, '#ffb27a'); pos = np.array([0, 0, 30.])
    def fr(f): k = A.kick(f); b = (f - 144) / 12.; S.pose({**STAND, 'head': (-2 + 13 * k, 4 * math.sin(math.pi * b), 2), 'chest': (4 * k, 0, 0)}, loc=pos, wind=(.3, .7, .1), time=f / 24, ring=3 + 9 * k); S.beat(f, burst=.06 * k); S.camera(pos + np.array([1.62, -.02, 1.75]), pos + np.array([.02, -.075, 1.70]), 60, -5 + 3 * math.sin(b), near=.05)
    return S, fr
def p2(E, A):
    S = Scene(E, A, hero=False, key=5., amb=1.0, rays=0., haze=.25, mis=1.8, sway=85.); S.fill((-.3, .9, -.4), .8, '#9a86ff'); S.shc = (0, 10, 10); S.shr = 95.
    def fr(f): S.beat(f, eq=1.5); u = (f - 144) / 48.; S.camera((1 - 3 * u, -70 + 5 * u, 14 + 1.5 * u), (0, 20, 20), 40, 4)
    return S, fr
def p3(E, A):
    S = Scene(E, A, sunC=(-138, -430, 66), sunR=112, key=5., amb=1.1, keep=lambda x, y: y < 2, rays=.45, hx=1.4, mis=2.2, flare=.3); b = B(); rng = np.random.default_rng(31); terrace(b, -9.4, 4.6, 5., 11.4, TOP, rng, .85); planter(b, (-5.9, 5.6, TOP), rng, 1.1); planter(b, (3.9, 5.5, TOP), rng, 1.); lights(b, (-8.8, 5.1, TOP + 3.0), (4.4, 5.1, TOP + 3.2), 24, .9, .06); b.box((-8.8, 5.1, TOP + 1.5), (.07, .07, 3.1), 'trim'); b.box((4.4, 5.1, TOP + 1.6), (.07, .07, 3.2), 'trim'); S.put(b); S.fill((-.3, -1, -.3), 3.0, '#b49cff'); S.fill((.5, -.8, -.25), 1.8, '#ff9a5a')
    def fr(f): b = (f - 144) / 12.; k = A.kick(f); S.pose(dance(b), loc=(0, 7.4, TOP + .02), R=RZ(158), wind=(-.5, -.2, .1), time=f / 24, ring=4 + 6 * k); S.beat(f, eq=.9, burst=.07 * k); S.camera((.35, 11.2, TOP + .42), (-1.62, 6, TOP + 1.10), 30, 3)
    return S, fr
def p4(E, A):
    S = Scene(E, A, hero=False, town=False, sunC=(0, -430, 116), sunR=100, key=5., rays=.5, mis=1.8)
    def fr(f): S.beat(f, burst=.25 * A.kick(f), spin=f * .02); S.camera((0, -10, 7), (0, -430, 128), 30, -6)
    return S, fr
def s6(E, A):
    S = Scene(E, A, sunC=(2, -430, 95), sunR=72, key=5.2, amb=1.05, hill=.95, sp=5.6, yr=(-34, 62), xr=(-104, 96), rays=.6, mis=1.8, flare=.62); S.turn(math.radians(-84), (53, -122, 0)); S.shc = (-60, -130, 10); S.shr = 100.; S.fill((-.2, -1, -.4), 2.2, '#9a86ff'); pos = np.array([.2, -46., .05]); Bd = S.prop(BirdGeo(16, (-40, -150, 64), (24, 20, 14), 5), 241); gl = S.glow(); Sh = S.prop(ShardGeo(120, (-6, -56, .3), (6, -33, 7), (0, .004, .022)), 242); mini = S.prop(MiniSun(.085, (0, 1, .1), A), 243)
    def fr(f):
        t = (f - 192) / 48.; k = A.kick(f); q_ = ease((f - 214) / 14.); P = blend({**HOVER, 'wl.R': (.30, -.26, -.12), 'el.R': (.9, .6, -.4)}, {**HOVER, 'chest': (-10, 0, -2), 'head': (-14, 0, 0), 'wl.R': (.42, -.10, .22), 'wl.L': (.42, .02, .10), 'el.R': (.4, 1, -.5), 'el.L': (.4, 1, -.5)}, q_); S.pose(P, loc=pos, wind=(-.2, .45 + .5 * q_, .1), time=f / 24, pulse=.7 + 1.0 * k, ring=4 + 5 * k)
        q = S.joint('mid1.R') + np.array([0, .02, .13 + .012 * math.sin(f * .4)]); mini.set(q, f, .12 * k); gl['pos'] = q + np.array([0, .02, 0]); gl['e'] = 10 * (.8 + .3 * k); rp = [(pos[0], pos[1], (f - b0) * .42, .9, .30 * math.exp(-(f - b0) / 22.) * min((f - b0) / 3., 1.)) for b0 in range(180, 240, 12) if f >= b0]
        S.beat(f, eq=.7 * (1 - t * .5), burst=.06 * k + .30 * ease((f - 226) / 6.), ripples=rp, amp=.55); Bd.set(f); Sh.set(f); u = ease((f - 192) / 44.); S.camera((pos[0] - 1.25 * (1 - u) + .1, pos[1] + 4.4 + 6.4 * u, 1.05 + 1.75 * u), (pos[0] - .3 + .4 * u, pos[1] - 30, 4.4 + 1.25 * u), 24 - 3 * u, 3 * (1 - u)); S.mark(mini=q)
    return S, fr
def smooth(K, t):
    """K: [(time, value)] with values numbers or vectors -> smooth curve through them (no corners in the motion)"""
    from scipy.interpolate import PchipInterpolator; k = id(K); T = np.array([a for a, _ in K], float); V = np.array([np.atleast_1d(np.asarray(b, float)) for _, b in K]); v = PchipInterpolator(T, V, axis=0)(min(max(t, T[0]), T[-1])); return v if len(v) > 1 else float(v[0])
def leap(E, A):
    """landing, push-off and jump over the camera in one move"""
    S = Scene(E, A, sunC=(60, -430, 100), sunR=92, key=5.3, amb=1.05, keep=lambda x, y: y > 14.5, sp=5.4, yr=(-34, 66), rays=0., haze=.28, hx=1.2, mis=2.2); S.sun.hide = True; b = B(); rng = np.random.default_rng(21); terrace(b, -4.6, 4.4, 6., 12.6, TOP, rng, .85, lip=0); chimney(b, (3.4, 11.8, TOP), 1.5); planter(b, (-3.0, 6.7, TOP), rng, 1.05); planter(b, (2.6, 6.6, TOP), rng, .95); planter(b, (1.6, 12.1, TOP), rng, 1.); antenna(b, (-3.9, 12.0, TOP), 2.7); lights(b, (-4.4, 12.4, TOP + 3.3), (4.4, 12.2, TOP + 3.0), 16, .7, .06); lights(b, (-4.4, 6.2, TOP + 2.6), (-9., -1.2, TOP + 4.2), 12, .7, .07); lights(b, (4.2, 6.2, TOP + 2.4), (8.5, -1.2, TOP + 4.0), 12, .7, .07); b.box((-4.4, 6.2, TOP + 1.3), (.08, .08, 2.7), 'trim'); b.box((4.2, 6.2, TOP + 1.2), (.08, .08, 2.5), 'trim'); S.put(b)
    S.fill((.5, 1, -.10), 2.3, '#a08cff'); S.fill((-.6, .7, .10), 1.3, '#ff9a5a'); Sh = S.prop(ShardGeo(110, (-4, .2, TOP - 1), (4, 9, TOP + 5), (0, .05, .02)), 242)
    L0 = blend(run(.02), CROUCH, .25); L0 = {**L0, 'ankle.L': (.07, -.24, .111), 'foot.L': (0, 0, 0), 'toe.L': 0, 'ankle.R': (-.09, .50, .60), 'foot.R': (80, 0, 0)}; L1 = {**L0, 'hips_loc': (0, .02, -.24), 'ankle.L': (.07, -.04, .111), 'ankle.R': (-.10, .10, .42), 'chest': (30, 0, 0), 'head': (-6, 0, 0)}
    UP = {**LAUNCH, 'ankle.L': (.08, .46, .10), 'knee.L': (.05, -1, 0), 'foot.L': (72, 0, 0), 'toe.L': 30, 'ankle.R': (-.09, -.36, .72), 'knee.R': (-.12, -1, .3), 'foot.R': (20, 0, 0), 'wl.R': (.20, -.30, .38), 'wl.L': (.26, .34, -.20), 'hips': (10, 0, 6), 'chest': (4, 0, -10)}; A1 = {**GLIDE, 'hips': (4, 0, 0), 'chest': (-8, 0, 0), 'head': (20, 0, 0), 'wl.L': (.52, -.16, .30), 'wl.R': (.52, -.10, .36), 'ankle.R': (-.13, -.16, .50), 'foot.R': (30, 0, 0), 'ankle.L': (.12, .50, .40), 'foot.L': (60, 0, 0)}
    PY = [(0, (.05, 7.35, .02)), (4, (.05, 6.82, .02)), (8, (.05, 6.46, .03)), (10.5, (.05, 5.95, .16)), (13, (.05, 5.15, .46)), (18, (.09, 3.35, 1.08)), (25, (.14, 1.05, 1.62))]; CP = [(0, (-.95, 4.75, .30)), (7, (-.88, 4.15, .22)), (13, (-.66, 2.95, .06)), (19, (-.40, 1.70, .20)), (25, (-.20, .55, .62))]; TP = [(0, (.05, 6.9, .62)), (7, (.05, 6.4, .74)), (13, (.05, 5.0, 1.30)), (19, (.08, 3.0, 1.86)), (25, (.12, .95, 2.42))]
    def fr(f):
        t = f - 72; k = A.kick(f); P = keys([(0, L0), (4.5, L1), (10.5, UP, lambda u: u * u * (3 - 2 * u)), (19, A1)], t); a = ease((t - 10) / 12.); S.pose(P, loc=smooth(PY, t) + np.array([0, 0, TOP]), R=rot((1, 0, 0), math.radians(4 * a)), wind=(-.1, .95, .12), time=f / 24, pulse=.8 + k, ring=6); S.beat(f, eq=.6); Sh.set(f); S.camera(smooth(CP, t) + np.array([0, 0, TOP]), smooth(TP, t) + np.array([0, 0, TOP]), 22.5, 8 - .55 * t, near=.06)
    return S, fr
SHOTS = dict(leap=(leap, 72, 96), s1=(s1, 0, 24), s2=(s2, 24, 48), s3a=(s3a, 48, 72), s3b=(s3b, 72, 84), s3c=(s3c, 84, 96), s4a=(s4a, 96, 120), s4b=(s4b, 120, 144), p1=(p1, 144, 192), p2=(p2, 156, 192), p3=(p3, 168, 192), p4=(p4, 180, 192), s6=(s6, 192, 240))
if __name__ == '__main__':
    W = int(os.environ.get('RW', 1920)); N = int(os.environ.get('N', 8)); E = Eng(W, W * 9 // 16); A = Audio('aud.npz'); nm = sys.argv[1]; S, fr = SHOTS[nm][0](E, A)
    for f in [float(q) for q in sys.argv[2].split(',')]: t = time.time(); im = S.frame(fr, f, N); show(f'tt/{nm}_{int(f):04d}.png', im); print(nm, f, round(time.time() - t, 2), {k: np.round(v, 1).tolist() for k, v in S.m2.items() if k in ('sun', 'chest', 'sunR')}, flush=True)

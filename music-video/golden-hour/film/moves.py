"""Performance: run cycle, stand, crouch, leap, reach, dance, hover"""
import numpy as np, math
def lerp(a, b, t):
    if isinstance(a, (int, float)): return a + (b - a) * t
    if isinstance(a[0], (tuple, list)): return tuple(lerp(x, y, t) for x, y in zip(a, b))
    return tuple(x + (y - x) * t for x, y in zip(a, b))
def blend(A, B, t):
    o = {}
    for k in set(A) | set(B):
        if k in A and k in B: a, b = A[k], B[k]; a, b = ((a,) * 5 if isinstance(a, (int, float)) and isinstance(b, (tuple, list)) else a), ((b,) * 5 if isinstance(b, (int, float)) and isinstance(a, (tuple, list)) else b); o[k] = lerp(a, b, t)
        else: o[k] = A.get(k, B.get(k))
    return o
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0), 1)); out = lambda t, p=3: 1 - (1 - min(max(t, 0), 1)) ** p; inn = lambda t, p=3: min(max(t, 0), 1) ** p
def keys(K, t):
    """K: [(time, pose, easing)] -> blended pose"""
    if t <= K[0][0]: return K[0][1]
    for (a, A, *_), (b, B_, *e) in zip(K, K[1:]):
        if t <= b: return blend(A, B_, (e[0] if e else ease)((t - a) / (b - a)))
    return K[-1][1]
LEG = [(0, -.42, .130, -14), (.10, -.18, .111, 0), (.20, .07, .120, 6), (.32, .40, .205, 42), (.42, .58, .40, 72), (.55, .50, .74, 98), (.68, .08, .70, 62), (.80, -.38, .60, 18), (.90, -.56, .36, -10), (1., -.42, .130, -14)]
def leg(ph):
    ph %= 1.; T = np.array(LEG); return [np.interp(ph, T[:, 0], T[:, k]) for k in (1, 2, 3)]
STRIDE = 2.56
def run(ph):
    """ph: cycles; left foot lands at 0, right at .5"""
    P = {}; w = 2 * math.pi * ph
    for sd, sg, q in (('L', 1, ph), ('R', -1, ph + .5)):
        y, z, pt = leg(q); P['ankle.' + sd] = (.075 * sg, y, z); P['foot.' + sd] = (pt, 0, 0); P['knee.' + sd] = (.10 * sg, -1, .25); P['toe.' + sd] = 34 * max(0, 1 - abs((q % 1.) - .33) / .1); a = -math.cos(2 * math.pi * q)      # a=+1 -> arm forward
        P['wl.' + sd] = (.06 - .10 * a, -.06 - .30 * a, -.33 + .17 * max(a, 0) + .05 * max(-a, 0)); P['el.' + sd] = (.55, 1, -.25 + .5 * max(-a, 0)); P['curl.' + sd] = .92; P['hand.' + sd] = (8, 0, 0)
    P['hips_loc'] = (0, 0, -.045 + .045 * math.cos(2 * w - 2 * math.pi * .84)); P['hips'] = (13, 3 * math.sin(w), -9 * math.cos(w)); P['chest'] = (21, -3 * math.sin(w), 15 * math.cos(w)); P['head'] = (6 + 2 * math.cos(2 * w), 0, 4); return P
STAND = {'hips': (0, 2, 3), 'hips_loc': (.018, 0, -.010), 'chest': (-3, -2, -5), 'head': (2, 0, -3), 'wl.L': (.13, .02, -.50), 'el.L': (.8, 1, 0), 'wl.R': (.12, .03, -.50), 'el.R': (.8, 1, 0), 'curl.L': .38, 'curl.R': .42, 'hand.L': (5, 0, 0), 'hand.R': (5, 0, 0), 'ankle.L': (.135, -.03, .111), 'foot.L': (0, 0, 10), 'ankle.R': (-.125, .06, .111), 'foot.R': (0, 0, -12), 'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0)}
CROUCH = {**STAND, 'hips': (32, 0, 0), 'hips_loc': (0, .14, -.30), 'chest': (44, 0, 0), 'head': (4, 0, 0), 'wl.L': (.22, .40, -.16), 'el.L': (.8, .6, .8), 'wl.R': (.22, .40, -.16), 'el.R': (.8, .6, .8), 'curl.L': .3, 'curl.R': .3, 'ankle.L': (.12, -.10, .111), 'ankle.R': (-.12, .16, .15), 'foot.L': (0, 0, 6), 'foot.R': (18, 0, -6), 'toe.R': 18}
LAUNCH = {'hips': (10, 0, -6), 'hips_loc': (0, -.05, .10), 'chest': (2, 0, 10), 'head': (-12, 0, 2), 'wl.L': (.18, -.30, .40), 'el.L': (.9, .2, -.4), 'wl.R': (.26, .34, -.20), 'el.R': (.6, .4, .6), 'curl.L': .2, 'curl.R': .5, 'spread.L': 8, 'ankle.L': (.08, -.34, .66), 'knee.L': (.12, -1, .3), 'foot.L': (28, 0, 0), 'ankle.R': (-.09, .50, .12), 'knee.R': (-.05, -1, 0), 'foot.R': (74, 0, 0), 'toe.R': 26}
GLIDE = {'hips': (26, 0, 0), 'hips_loc': (0, 0, 0), 'chest': (14, 0, 3), 'head': (-8, 0, 0), 'wl.L': (.50, .10, .20), 'el.L': (.2, 1, -.5), 'wl.R': (.50, .06, .24), 'el.R': (.2, 1, -.5), 'curl.L': (.1, .10, .14, .2, .26), 'curl.R': (.1, .10, .14, .2, .26), 'spread.L': 12, 'spread.R': 12, 'hand.L': (-14, 0, 0), 'hand.R': (-14, 0, 0), 'ankle.L': (.11, .05, .47), 'knee.L': (.30, -1, .1), 'foot.L': (52, 0, 0), 'ankle.R': (-.10, .52, .30), 'knee.R': (-.12, -1, -.1), 'foot.R': (72, 0, 0)}
REACH = {**GLIDE, 'hips': (30, 0, 10), 'chest': (18, 0, -18), 'wl.R': (.02, -.46, .30), 'el.R': (.8, .2, -.8), 'wl.L': (.40, .26, -.08), 'curl.R': .05, 'spread.R': 14}
HOVER = {**STAND, 'chest': (-6, 0, -4), 'head': (-8, 0, 0), 'wl.R': (.26, -.12, -.36), 'el.R': (.9, .8, 0), 'wl.L': (.24, .02, -.44), 'el.L': (.9, .9, 0), 'curl.R': (.3, .2, .24, .3, .36), 'curl.L': (.3, .24, .28, .34, .4), 'hand.R': (0, 0, -60), 'ankle.L': (.12, .0, .111), 'ankle.R': (-.12, .02, .111)}
def dance(b):
    """b: beats. Two-step groove: drop on every beat, arms pump alternately, shoulders roll, head nods"""
    s = 1 if int(math.floor(b)) % 2 == 0 else -1; u = b % 1.; hit = math.exp(-u * 4.2) * (1 - math.exp(-u * 26)) * 1.45; m = ease(min(u / .42, 1)); x = -s + 2 * s * m; P = dict(STAND)                                     # x: weight side
    P['hips'] = (6 + 6 * hit, 8 * x, 10 * x); P['hips_loc'] = (.085 * x, .03, -.055 - .085 * hit); P['chest'] = (4 + 9 * hit, -9 * x, -15 * x); P['head'] = (2 + 15 * hit, 7 * x, -7 * x)
    P['ankle.L'] = (.20, -.05, .111 + .10 * max(0, -x) * (1 - hit)); P['ankle.R'] = (-.20, .03, .111 + .10 * max(0, x) * (1 - hit)); P['foot.L'] = (28 * max(0, -x), 0, 16); P['foot.R'] = (28 * max(0, x), 0, -16); P['knee.L'] = (.42, -1, 0); P['knee.R'] = (-.42, -1, 0)
    up = lambda k: (.17 + .07 * k, -.30 - .05 * k, -.12 + .34 * k - .10 * hit); P['wl.L'] = up(.5 + .5 * x); P['wl.R'] = up(.5 - .5 * x); P['el.L'] = P['el.R'] = (1, .35, -.5); P['curl.L'] = P['curl.R'] = .85; return P

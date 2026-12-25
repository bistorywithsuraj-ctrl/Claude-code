"""More performance: walk, stairs, sit, lean, the "catch the sun" dance, party moves, float, ride. b = beats (12 frames each)"""
from moves import *
S1 = lambda a, b, t: ease((t - a) / (b - a)); pi2 = 2 * math.pi
def hit(b, k=4.2): u = b % 1.; return math.exp(-u * k) * (1 - math.exp(-u * 26)) * 1.45
ST = 1.42
def foot(q, D0, hf, lift=.10, lead=.36, st=ST):
    """one walking foot at cycle position q: forward distance and height of the ankle, toe angle. hf(distance) = height of the ground there"""
    n = math.floor(q); u = q - n; a = D0 + st * n + lead; b = a + st; w = .58
    if u < w: k = u / w; pt = -16 * (1 - ease(u / .10)) + 42 * max(0, (k - .62) / .38) ** 1.6; z = .111 + .115 * max(0, (k - .66) / .34) ** 1.5 + .012 * (1 - ease(u / .08)); return a, hf(a) + z, pt
    k = (u - w) / (1 - w); e = ease(k); za, zb = hf(a) + .226, hf(b) + .123; return a + (b - a) * e, za + (zb - za) * ease(min(1., k * 1.5)) + lift * math.sin(math.pi * k) ** 1.2 + (abs(zb - za) > .2) * .10 * math.sin(math.pi * k), 42 * (1 - k) ** 1.3 - 16 * k ** 2 + 0.
def walk(ph, hf=lambda d: 0., zb=None, st=ST, swing=1., groove=1., lean=2.):
    """ph: cycles (2 beats each). Returns pose and (distance, height) of the body; place the hero there"""
    s = st * ph; w = pi2 * ph; z0 = (hf(s + .30) + hf(s - .30)) / 2 if zb is None else zb(s); P = {}; h_ = hit(2 * ph)
    for sd, sg, q in (('L', 1, ph), ('R', -1, ph + .5)):
        D, z, pt = foot(q, -st * (.5 if sg < 0 else 0), hf, st=st); y = -(D - s); y = min(y, .50); P['ankle.' + sd] = (.085 * sg, y, z - z0); P['foot.' + sd] = (pt, 0, 7 * sg); P['knee.' + sd] = (.12 * sg, -1, .1); P['toe.' + sd] = max(0, min(28, pt * .7)); a = -math.cos(pi2 * (q - .02)) * swing
        P['wl.' + sd] = (.115 - .03 * a, .03 - .20 * a, -.50 + .07 * max(a, 0) + .02 * max(-a, 0)); P['el.' + sd] = (.7, 1, 0); P['curl.' + sd] = .42; P['hand.' + sd] = (6, 0, 0)
    P['hips_loc'] = (.018 * math.sin(w), 0, -.035 - .020 * math.cos(2 * w - .5)); P['hips'] = (4 + lean, 3 * math.sin(w) * groove, -6 * math.cos(w)); P['chest'] = (3 + lean + 3 * h_ * groove, -4 * math.sin(w) * groove, 9 * math.cos(w)); P['head'] = (0 + 7 * h_ * groove, 0, -3 * math.cos(w)); return P, s, z0
def listen(b, amt=1.):
    """standing, feeling the beat: knees and head on every beat, slow weight shift"""
    x = math.sin(math.pi * b / 2); h_ = hit(b); return {**STAND, 'hips_loc': (.018 + .035 * x, 0, -.012 - .03 * h_ * amt), 'hips': (1 + 2 * h_, 4 * x * amt, 3 + 3 * x), 'chest': (-2 + 4 * h_ * amt, -5 * x * amt, -4 - 3 * x), 'head': (3 + 13 * h_ * amt, 3 * x, -3 + 4 * x), 'wl.L': (.13 + .02 * x, .02, -.50 + .012 * h_), 'wl.R': (.12 - .02 * x, .03, -.50 + .012 * h_)}
UPR = {'wl.R': (.07, -.10, .53), 'el.R': (1, .2, -.2), 'curl.R': .06, 'spread.R': 14, 'hand.R': (-16, 0, 0), 'clav.R': (16, 0)}; UPL = {'wl.L': (.07, -.10, .53), 'el.L': (1, .2, -.2), 'curl.L': .06, 'spread.L': 14, 'hand.L': (-16, 0, 0), 'clav.L': (16, 0)}
INR = {'wl.R': (-.10, -.24, -.10), 'el.R': (1, .1, -.5), 'curl.R': 1., 'spread.R': 0, 'hand.R': (0, 0, 0), 'clav.R': (0, 0)}; INL = {'wl.L': (-.10, -.24, -.10), 'el.L': (1, .1, -.5), 'curl.L': 1., 'spread.L': 0, 'hand.L': (0, 0, 0), 'clav.L': (0, 0)}
DNR = {'wl.R': (.18, -.06, -.46), 'el.R': (1, .8, 0), 'curl.R': .5, 'spread.R': 0, 'hand.R': (0, 0, 0), 'clav.R': (0, 0)}; DNL = {'wl.L': (.18, -.06, -.46), 'el.L': (1, .8, 0), 'curl.L': .5, 'spread.L': 0, 'hand.L': (0, 0, 0), 'clav.L': (0, 0)}
WD = {'wl.L': (.50, -.10, .16), 'wl.R': (.50, -.10, .16), 'el.L': (.2, 1, -.5), 'el.R': (.2, 1, -.5), 'curl.L': .08, 'curl.R': .08, 'spread.L': 14, 'spread.R': 14, 'hand.L': (-10, 0, 0), 'hand.R': (-10, 0, 0), 'clav.L': (6, 0), 'clav.R': (6, 0)}
base = lambda x, dip, pit=4., tw=0.: {**STAND, 'hips': (pit * .5, 7 * x, 6 * x), 'hips_loc': (.085 * x, .02, -.05 - dip), 'chest': (pit, -8 * x, -9 * x + tw), 'head': (0, 5 * x, 0), 'ankle.L': (.19, -.04, .111 + .05 * max(0, -x)), 'ankle.R': (-.19, .02, .111 + .05 * max(0, x)), 'foot.L': (18 * max(0, -x), 0, 14), 'foot.R': (18 * max(0, x), 0, -14), 'knee.L': (.4, -1, 0), 'knee.R': (-.4, -1, 0), 'curl.L': .4, 'curl.R': .4}
CK = [(0, {**base(.9, .02, -7, -14), **UPR, **DNL, 'head': (-26, 0, 16)}), (1, {**base(.2, .13, 15, 10), **INR, **DNL, 'head': (14, 0, 0)}), (2, {**base(-.9, .02, -7, 14), **DNR, **UPL, 'head': (-26, 0, -16)}), (3, {**base(-.2, .13, 15, -10), **DNR, **INL, 'head': (14, 0, 0)}), (4, {**base(0, .12, 18), **INR, **INL, 'head': (18, 0, 0)}), (5, {**base(0, -.02, -14), **WD, 'head': (-20, 0, 0)}), (6, {**base(.9, .06, 4, -20), **WD, 'wl.L': (.40, -.20, .34), 'wl.R': (.44, .10, -.16), 'head': (0, 6, 10)}), (7, {**base(-.9, .06, 4, 20), **WD, 'wl.R': (.40, -.20, .34), 'wl.L': (.44, .10, -.16), 'head': (0, -6, -10)})]
def catch(b):
    """the signature move, 8 beats: reach right - grab - reach left - grab - gather - let the light go - wave - wave"""
    u = b % 8.; k = int(u); t = u - k; A, C = CK[k][1], CK[(k + 1) % 8][1]; q = ease(max(0., (t - .38) / .62)); P = blend(A, C, q); h_ = hit(b + .06, 5.) * .035; x, y, z = P['hips_loc']; P['hips_loc'] = (x, y, z - h_); return P
def wave(b, off=0.):
    """arms in the air, swaying together"""
    s = math.sin(math.pi * (b + off) / 1.); h_ = hit(b); return {**base(.8 * s, .02 + .05 * h_, 0), 'chest': (-4, -14 * s, 6 * s), 'head': (-10, -8 * s, 0), 'wl.L': (.10 + .24 * s, -.06, .52 - .05 * abs(s)), 'wl.R': (.10 - .24 * s, -.06, .52 - .05 * abs(s)), 'el.L': (1, .2, -.2), 'el.R': (1, .2, -.2), 'curl.L': .1, 'curl.R': .1, 'spread.L': 10, 'spread.R': 10, 'clav.L': (14, 0), 'clav.R': (14, 0)}
def jump(b, off=0.):
    """jumping on every beat, one arm pumping; returns pose and height"""
    u = (b + off) % 1.; a = max(0., math.sin(math.pi * min(1., max(0., (u - .16) / .84)))); z = .30 * a; dip = .13 * (1 - min(1., a * 2.2)); p = .5 + .5 * math.cos(pi2 * u); P = {**base(0, dip, 6 - 10 * a), 'head': (-8 + 16 * (1 - a), 0, 0), 'wl.L': (.16, -.16, .40 + .10 * a), 'wl.R': (.14, -.20, .20 + .30 * a), 'el.L': (1, .2, -.4), 'el.R': (1, .2, -.4), 'curl.L': .1, 'curl.R': .95, 'spread.L': 12, 'clav.L': (12, 0), 'clav.R': (10, 0), 'ankle.L': (.16, .06 * a, .111 + .05 * a), 'ankle.R': (-.16, .10 * a, .111 + .06 * a), 'foot.L': (34 * a, 0, 10), 'foot.R': (34 * a, 0, -10)}; return P, z
def clap(b, off=0.):
    u = (b + off) % 1.; c = math.exp(-min(u, 1 - u) * 7); x = math.sin(math.pi * (b + off) / 2); return {**base(.7 * x, .02 + .07 * hit(b + off), 2), 'head': (-6 + 8 * c, 0, 0), 'wl.L': (.16 - .32 * c, -.16, .46), 'wl.R': (.16 - .32 * c, -.16, .46), 'el.L': (1, .1, -.3), 'el.R': (1, .1, -.3), 'curl.L': .06, 'curl.R': .06, 'clav.L': (12, 0), 'clav.R': (12, 0)}
def sit(b, sw=1.):
    """on a ledge, legs hanging; the ledge is at the height the caller uses for the hips"""
    s, c = math.sin(math.pi * b / 2), math.sin(math.pi * b / 2 + 1.7); h_ = hit(b); return {**STAND, 'hips': (-6, 0, 0), 'hips_loc': (0, 0, 0), 'chest': (8 + 3 * h_, 3 * s, 0), 'head': (0 + 9 * h_, 2 * s, 3 * s), 'ankle.L': (.12, -.50 + .07 * s * sw, .53 + .02 * s * sw), 'ankle.R': (-.13, -.47 - .08 * c * sw, .52 + .02 * c * sw), 'foot.L': (24 + 8 * s, 0, 6), 'foot.R': (26 + 8 * c, 0, -6), 'knee.L': (.15, -1, .9), 'knee.R': (-.15, -1, .9), 'wl.L': (.17, .10, -.47), 'wl.R': (.17, .10, -.47), 'el.L': (.6, 1, 0), 'el.R': (.6, 1, 0), 'curl.L': .25, 'curl.R': .25, 'hand.L': (-40, 0, 0), 'hand.R': (-40, 0, 0)}
def carry(b, h=0.):
    """both hands cupped around something small and bright"""
    h_ = hit(b); return {**STAND, 'chest': (8 + 2 * h_, 0, 0), 'head': (22 + 3 * h_, 0, 0), 'hips_loc': (.01, 0, -.012 - .012 * h_), 'wl.L': (-.085, -.36, -.13 + h), 'wl.R': (-.085, -.36, -.13 + h), 'el.L': (.9, .25, -.9), 'el.R': (.9, .25, -.9), 'curl.L': (.05, .30, .34, .38, .42), 'curl.R': (.05, .30, .34, .38, .42), 'handabs.L': ((-.62, -.70, .18), (-.35, .12, .93)), 'handabs.R': ((.62, -.70, .18), (.35, .12, .93)), 'spread.L': 4, 'spread.R': 4}
def hold1(b, arm=(.20, -.34, .02)):
    """right hand held out, palm up"""
    h_ = hit(b); return {**listen(b, .4), 'wl.R': arm, 'el.R': (.9, .4, -.8), 'curl.R': (.10, .20, .22, .26, .30), 'handabs.R': ((.15, -.98, .10), (.10, .12, .98)), 'spread.R': 8}
TH0 = {**CROUCH, 'chest': (30, 0, 0), 'head': (4, 0, 0), 'wl.L': (-.04, -.34, -.34), 'wl.R': (-.04, -.34, -.34), 'el.L': (.9, .3, -.5), 'el.R': (.9, .3, -.5), 'curl.L': .35, 'curl.R': .35}; TH1 = {**STAND, 'hips_loc': (0, -.03, .05), 'chest': (-14, 0, 0), 'head': (-30, 0, 0), 'wl.L': (.05, -.12, .53), 'wl.R': (.05, -.12, .53), 'el.L': (1, .2, -.2), 'el.R': (1, .2, -.2), 'curl.L': .05, 'curl.R': .05, 'spread.L': 14, 'spread.R': 14, 'hand.L': (-24, 0, 0), 'hand.R': (-24, 0, 0), 'clav.L': (20, 0), 'clav.R': (20, 0), 'foot.L': (30, 0, 8), 'foot.R': (34, 0, -8), 'ankle.L': (.12, .0, .19), 'ankle.R': (-.12, .06, .20), 'toe.L': 20, 'toe.R': 20}
def floating(t, k=1.):
    """weightless: every limb drifts on its own slow wave"""
    s = lambda a, p: math.sin(t * a + p) * k; return {**STAND, 'hips': (8 + 5 * s(.7, 0), 5 * s(.5, 1), 5 * s(.4, 2)), 'chest': (-6 + 5 * s(.6, 1.2), 4 * s(.5, 2.2), 6 * s(.45, .4)), 'head': (-14 + 6 * s(.55, .8), 4 * s(.4, 2), 6 * s(.5, 0)), 'wl.L': (.42 + .05 * s(.8, 0), -.06 + .10 * s(.6, 1), .16 + .12 * s(.7, 2)), 'wl.R': (.42 + .05 * s(.7, 1), -.02 + .10 * s(.65, 0), .20 + .12 * s(.75, .6)), 'el.L': (.3, 1, -.4), 'el.R': (.3, 1, -.4), 'curl.L': .22, 'curl.R': .22, 'spread.L': 8, 'spread.R': 8, 'hand.L': (-12 + 10 * s(.9, 1), 0, 0), 'hand.R': (-12 + 10 * s(.9, 2), 0, 0), 'ankle.L': (.13, .16 + .10 * s(.6, 2), .30 + .06 * s(.8, 0)), 'ankle.R': (-.12, .34 + .10 * s(.6, .3), .24 + .06 * s(.7, 1)), 'foot.L': (50, 0, 4), 'foot.R': (58, 0, -4), 'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0)}
def ride(b, lean=0.):
    """sitting astride something wide, arms free"""
    s = math.sin(math.pi * b / 4); return {**STAND, 'hips': (4 + lean, 3 * s, 0), 'hips_loc': (0, 0, 0), 'chest': (-4, -5 * s, 4 * s), 'head': (-10, 4 * s, -4 * s), 'ankle.L': (.40, -.16, .52), 'ankle.R': (-.40, -.16, .52), 'foot.L': (18, 0, 20), 'foot.R': (18, 0, -20), 'knee.L': (.75, -1, .55), 'knee.R': (-.75, -1, .55), 'wl.L': (.46, -.04 + .06 * s, .18 + .10 * s), 'wl.R': (.46, -.04 - .06 * s, .18 - .10 * s), 'el.L': (.2, 1, -.5), 'el.R': (.2, 1, -.5), 'curl.L': .1, 'curl.R': .1, 'spread.L': 12, 'spread.R': 12, 'hand.L': (-12, 0, 0), 'hand.R': (-12, 0, 0)}
LEAN = {**STAND, 'hips': (18, 0, 0), 'hips_loc': (0, .16, -.03), 'chest': (20, 0, 0), 'head': (-16, 0, 0), 'wl.L': (-.06, -.36, -.20), 'wl.R': (-.04, -.38, -.20), 'el.L': (.9, .1, -.7), 'el.R': (.9, .1, -.7), 'curl.L': .3, 'curl.R': .35, 'ankle.L': (.12, .02, .111), 'ankle.R': (-.13, .30, .16), 'foot.R': (26, 0, -8), 'toe.R': 20}
def groove(b, kind=0, off=0.):
    """one of several party moves -> pose, height above the floor"""
    k = kind % 6; b = b + off
    if k == 0: return dance(b), 0.
    if k == 1: return wave(b), 0.
    if k == 2: return jump(b)
    if k == 3: return clap(b), 0.
    if k == 4: P = dance(b * .5 + .25); P['wl.L'] = (.16, -.18, .42 + .08 * math.sin(math.pi * b)); P['el.L'] = (1, .2, -.4); P['clav.L'] = (10, 0); return P, 0.
    return catch(b), 0.

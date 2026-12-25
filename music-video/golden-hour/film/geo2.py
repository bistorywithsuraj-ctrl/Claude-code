"""More world: glass whale, boat, clouds, stair street, tunnel of suns, headwear for the dancers"""
from geo import *
def pcol(o, h): c = hexc(h); o[:, 6] = MI['paint']; o[:, 8], o[:, 9], o[:, 7] = c; return o
def flat(V):
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; return np.repeat(n, 3, 0)
class RigidGeo:
    """a solid thing that is moved around"""
    def __init__(s, v): s.v = np.asarray(v, 'f4'); s.R, s.p, s.k = np.eye(3), np.zeros(3), 1.
    def set(s, p, R=None, k=1.): s.p, s.k = np.array(p, float), k; s.R = np.eye(3) if R is None else np.asarray(R, float); return s
    def mesh(s): o = s.v.copy(); o[:, :3] = (o[:, :3] * s.k) @ s.R.T + s.p; o[:, 3:6] = o[:, 3:6] @ s.R.T; return o
class WhaleGeo:
    """whale made of coloured glass; swims towards -y. Colours: warm belly, cool back; uv.x = how strongly a pane glows"""
    def __init__(s, L=16., seed=4, nr=18, ns=24):
        r = np.random.default_rng(seed); s.L = L; q = np.linspace(0, 1, ns) ** 1.05; k = L / 12.; X = [0, .03, .10, .22, .38, .54, .70, .83, .93, 1.]; w = np.interp(q, X, [.06, .50, .92, 1.16, 1.18, .98, .64, .34, .16, .09]) * k; tp = np.interp(q, X, [.05, .34, .62, .84, .92, .80, .56, .34, .19, .10]) * k; bt = np.interp(q, X, [.05, .62, 1.06, 1.26, 1.12, .84, .54, .30, .17, .10]) * k; V, S_, F, C = [], [], [], []
        for i in range(ns):
            for j in range(nr): a = 2 * math.pi * (j + (.5 if i % 2 else 0) + r.uniform(-.22, .22)) / nr; c, z = math.cos(a), math.sin(a); V.append((w[i] * c, (q[i] - .42) * L + r.uniform(-.22, .22) * L / ns * (0 < i < ns - 1), (tp[i] if z > 0 else bt[i]) * z)); S_.append(q[i])
        hgt = lambda f: np.mean([V[a][2] for a in f]) / (1.0 * k)
        def add(f, base=None): F.append(f); h = hgt(f) if base is None else base; x = np.clip(3.1 + 3.6 * h + r.normal(0, 1.0), 0, 7); C.append((int(x), 1.75 - .30 * x * .5 + r.uniform(-.15, .15)))
        for i in range(ns - 1):
            for j in range(nr):
                a, b, c, d = i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j
                if i % 2: add((a, d, b)); add((b, d, c))
                else: add((a, c, b)); add((a, d, c))
        n0 = len(F); s.par = [k_ % 2 for k_ in range(n0)]; s.flap = []
        def blade(root, tips, sq, w_, col):
            """fan of panes: root edge points, outer points"""
            nonlocal V, S_
            m = len(V); P = root + tips; n = len(root); V += [tuple(p) for p in P]; S_ += [sq] * len(P); s.flap += [(m + n + i, w_) for i in range(len(tips))] + [(m + i, w_ * .02) for i in range(n)]
            for i in range(n - 1): add((m + i, m + n + i, m + i + 1), col); s.par.append(0); add((m + i + 1, m + n + i, m + n + i + 1), col); s.par.append(1)
        for sg in (-1, 1):
            blade([(sg * .92 * k, (-.17 + .035 * i) * L, -.62 * k) for i in range(4)], [(sg * (3.2 - .25 * i) * k, (-.02 + .05 * i) * L, -1.15 * k) for i in range(4)], .24, sg * .55, .55); blade([(0, (.555 - .0 * i) * L + (.02 + .012 * i) * L * 0 + i * .018 * L, 0) for i in range(4)], [(sg * (2.6 - .62 * i) * k, (.66 + (.0 - .006 * i)) * L, .10 * k) for i in range(4)], 1.0, 0., .75)
        F2, m2 = [], []; surf = lambda f_, a, e=1.02: ((np.interp(f_, X, [.06, .50, .92, 1.16, 1.18, .98, .64, .34, .16, .09]) * k * math.cos(a)) * e, (f_ - .42) * L, (np.interp(f_, X, [.05, .34, .62, .84, .92, .80, .56, .34, .19, .10] if math.sin(a) > 0 else [.05, .62, 1.06, 1.26, 1.12, .84, .54, .30, .17, .10]) * k * math.sin(a)) * e)
        for sg in (0, 1):
            an = lambda a: a if sg == 0 else math.pi - a
            for rr, off, mm in ((.0125, 1.035, 'lead'), (.0045, 1.050, 'paint')):
                k0_ = len(V); c0 = (.170 - (.004 if mm == 'paint' else 0), -.10 + (.035 if mm == 'paint' else 0)); ring_ = [surf(c0[0] + rr * math.cos(q_), an(c0[1] + rr * 9.0 * math.sin(q_)), off) for q_ in np.linspace(0, 2 * math.pi, 13)[:-1]]; V += ring_; S_ += [c0[0]] * 12; F2.append(tuple(range(k0_, k0_ + 12))); m2.append(MI[mm])
            q_ = np.linspace(.004, .215, 9); aa = -.50 + .22 * ((q_ - .004) / .211) ** 2.2
            for i in range(8): k0_ = len(V); V += [surf(q_[i], an(aa[i] - .022), 1.025), surf(q_[i + 1], an(aa[i + 1] - .022), 1.025), surf(q_[i + 1], an(aa[i + 1] + .022), 1.025), surf(q_[i], an(aa[i] + .022), 1.025)]; S_ += [q_[i], q_[i + 1], q_[i + 1], q_[i]]; F2.append(tuple(range(k0_, k0_ + 4))); m2.append(MI['lead'])
        s.V, s.S = np.array(V, float), np.array(S_); T, kf = fan(F); T2, kf2 = fan(F2); nT = len(T); s.T = np.concatenate([T, T2]); C = np.array(C, float); par = np.array(s.par)[kf]; s.o = np.zeros((len(s.T) * 3, 10), 'f4'); n3 = nT * 3; s.o[:n3, 6] = np.repeat(np.where(par == 0, MI['glass'], MI['x26']), 3); s.o[:n3, 7] = np.repeat((C[kf, 0] + .5) / 8, 3); s.o[:n3, 8] = np.repeat(np.clip(C[kf, 1], .25, 2.2), 3); q2 = np.repeat(np.array(m2)[kf2], 3); s.o[n3:, 6] = q2; s.o[n3:, 7] = np.where(q2 == MI['paint'], .75, 0); s.o[n3:, 8] = np.where(q2 == MI['paint'], .90, 0); s.o[n3:, 9] = np.where(q2 == MI['paint'], .80, 0); s.fl = np.array([a for a, _ in s.flap]); s.fw = np.array([b for _, b in s.flap]); s.set(0.)
    def set(s, t, p=(0, 0, 0), R=None, k=1., amp=1., bend=0.): s.a = (t, np.array(p, float), np.eye(3) if R is None else np.asarray(R, float), k, amp, bend)
    def swim(s, V, S_, t, amp, bend): L = s.L; w = L * (.006 + .062 * S_ ** 2) * amp; V = V.copy(); V[:, 2] += w * np.sin(t * 1.9 - 2.6 * S_); V[:, 0] += bend * L * (S_ - .3) ** 2; return V
    def back(s, sq=.33, x=0.):
        """point on the back (for a rider): position and frame"""
        t, p, R, k, amp, bend = s.a; k0 = s.L / 12.; y = (sq - .42) * s.L; h = np.interp(sq, [.22, .38, .54], [.84, .92, .80]) * k0; q = s.swim(np.array([[x, y, h], [x, y - .5, h], [x, y + .5, h]]), np.array([sq, sq - .5 / s.L, sq + .5 / s.L]), t, amp, bend); return (q[0] * k) @ R.T + p, nrm((q[1] - q[2]) @ R.T)
    def mesh(s):
        t, p, R, k, amp, bend = s.a; V = s.V.copy(); f = np.sin(t * 1.25); V[s.fl, 2] += s.fw * (np.abs(V[s.fl, 0]) - .9 * s.L / 12.).clip(0) * .55 * f * np.sign(s.fw); V = s.swim(V, s.S, t, amp, bend); V = ((V * k) @ R.T + p)[s.T]; s.o[:, :3] = V.reshape(-1, 3); s.o[:, 3:6] = flat(V); return s.o
def boat():
    """little wooden boat, bow towards -y, waterline at z=0"""
    q = np.linspace(0, 1, 9); hw = np.interp(q, [0, .12, .35, .65, 1.], [.03, .36, .66, .70, .50]); ke = np.interp(q, [0, .1, .4, 1.], [.10, -.20, -.30, -.22]); sh = np.interp(q, [0, .3, .7, 1.], [.62, .44, .40, .48]); y = (q - .5) * 3.8; o = []; rows = []
    for i in range(9): rows.append([(-hw[i], y[i], sh[i]), (-hw[i] * .86, y[i], sh[i] * .35 + ke[i] * .3), (-hw[i] * .45, y[i], ke[i] * .9), (0, y[i], ke[i]), (hw[i] * .45, y[i], ke[i] * .9), (hw[i] * .86, y[i], sh[i] * .35 + ke[i] * .3), (hw[i], y[i], sh[i])])
    P = [p for r_ in rows for p in r_]; 
    for c, sel in (('#c7402c', (0, 5)), ('#e9b13a', (1, 4)), ('#2c2a78', (2, 3))): o.append(pcol(soup(P, [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(8) for j in sel], 0), c))
    o.append(pcol(soup(P[-7:], [tuple(range(7))], 0), '#c7402c')); b = B()
    for sg in (0, 6): [seg(b, P[i * 7 + sg], P[(i + 1) * 7 + sg], .07, 'cream') for i in range(8)]
    for yy in (-.55, .75): b.box((0, yy, .26), (1.16, .30, .06), 'tile', r=.3)
    b.box((0, .1, -.12), (.9, 2.6, .05), 'tile', r=.6); return np.concatenate(o + [bmesh(b)])
def clouds(n, lo, hi, seed=3, cols=('#ffd9a8', '#ffb98a', '#f79a86', '#e8809a'), k=1.):
    """cut-paper clouds"""
    r = np.random.default_rng(seed); o = []
    for _ in range(n):
        c = r.uniform(lo, hi); w = r.uniform(14, 34) * k; m = r.integers(6, 11); col = cols[r.integers(len(cols))]
        for i in range(m): u = (i + .5) / m * 2 - 1; R = w * .30 * (1 - .62 * abs(u) ** 1.6) * r.uniform(.75, 1.15); v, f = blob(r, R, 1); v = v * [1.25, .8, .62]; v[:, 2] = np.maximum(v[:, 2], -.22 * R); o.append(pcol(soup(v + c + [u * w, r.uniform(-2, 2), .20 * R], f, 0), col))
    return np.concatenate(o)
def stairs(b, rng, y0, y1, hs, w=2.1, tr=.34, dirt=True):
    """street of steps along y; hs(y) = height of the tread at y"""
    n = int(round((y1 - y0) / tr))
    for i in range(n):
        y = y0 + (i + .5) * tr; h = hs(y); b.box((0, y, h - .45), (2 * w, tr, .90), 'tile', r=rng.uniform(0, .999)); b.box((0, y - tr / 2 + .02, h - .03), (2 * w + .01, .05, .07), 'cream'); [b.box((sg * (w + .95), y, h - .62 + .06 * (i % 3 == 0)), (1.3, tr, .9), 'tile', r=rng.uniform(0, .999)) for sg in (-1, 1)]
    for sg in (-1, 1): [b.box((sg * (w + .16), y0 + (i + .5) * tr * 4, hs(y0 + (i + 1.) * tr * 4) - .28), (.32, tr * 4 + .01, 1.3), 'wallA', 'cream') for i in range(n // 4)]
class TunnelGeo:
    """rings of shattered suns along a line"""
    def __init__(s, A, n=9, gap=7., R=4.2): s.A, s.n, s.gap, s.R = A, n, gap, R; s.g = [SunGeo((0, 0, 0), R, (0, 1, 0)) for _ in range(n)]; s.off = 0.
    def set(s, f, off, o=(0, 0, 0), hole=0.): s.f, s.off, s.o0 = f, off, np.array(o, float)
    def mesh(s):
        o = []
        for i, g in enumerate(s.g):
            k = math.floor(s.off / s.gap); z = (i + 1) * s.gap - (s.off - k * s.gap); j = i + k; g.C = s.o0 + np.array([math.sin(j * 1.9) * .5, -z, math.cos(j * 2.3) * .4]); v = g.build(s.A.bands(s.f), s.f * .012 * (1 if j % 2 else -1) + j * .7, .10 * s.A.kick(s.f)).copy(); q = v[:, :3] - g.C; rr = np.hypot(q[:, 0], q[:, 2]); keep = rr.reshape(-1, 3).min(1) > s.R * .45; v[np.repeat(~keep, 3), :3] = g.C; w = s.off / s.gap - k; w = w * w * (3 - 2 * w) if i == s.n - 1 else 1.; v[:, :3] = g.C + (v[:, :3] - g.C) * w; o.append(v)
        return np.concatenate(o)
def headwear():
    """hair and hats for the dancers, in the hero's rest pose: name -> (verts, faces, material, 0..1 value)"""
    r = np.random.default_rng(3); o = {}; v, f = ico(3); n = 1 + .07 * np.sin(v[:, :1] * 23) * np.sin(v[:, 1:2] * 21) * np.sin(v[:, 2:] * 25); a = v * n * [.182, .186, .168] + [0, .028, 1.838]; k = (a[:, 1] < -.095) & (a[:, 2] < 1.80); a[k, 1] = -.095 + (a[k, 1] + .095) * .15; o['afro'] = (a, f, 'hair', .20 + .75 * np.clip((v[:, 2] + v[:, 1] * .3 + .2), 0, 1) ** 2)
    a = v * [.124, .137, .128] + [0, -.008, 1.772]; a[:, 2] = np.maximum(a[:, 2], 1.748); a[:, 2] += .05 * np.clip((a[:, 2] - 1.83) / .07, 0, 1); o['beanie'] = (a, f, 'rib', np.where(a[:, 2] < 1.785, .34, .0))
    w, g = ico(2); a = w * n[:len(w)] * [.066, .066, .062] + [0, .075, 1.925]; o['bun'] = (a, g, 'hair', np.clip(.3 + .6 * w[:, 2], 0, 1))
    P, F, T = [], [], []; m = 25                                                  # long hair: a round crown, then the lengths
    R0, Z0, H = .121, 1.815, .086; row = lambda R, half, z, val, c=0.: [(P.append(((R + .006 * math.sin(j * 2.4) * c) * math.cos(math.pi / 2 + (-1 + 2 * j / (m - 1)) * math.radians(half)), -.006 * (1 - c) + 1.10 * (R + .006 * math.sin(j * 2.4) * c) * math.sin(math.pi / 2 + (-1 + 2 * j / (m - 1)) * math.radians(half)), z - .035 * math.cos(j * 1.7) * c)), T.append(val)) for j in range(m)]
    sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(max(x, 0.), 1.))
    for ph in (4, 17, 31, 45, 59, 72, 82): a = math.radians(ph); row(R0 * math.sin(a), 128 + 52 * sm((66 - ph) / 40), Z0 + H * math.cos(a), .02 + .13 * ph / 90)
    for i in range(11): t = i / 10; row(R0 + .020 * math.sin(math.pi * min(t * 1.1, 1)) + .022 * t, 128 - 10 * t, Z0 - .37 * t, .15 + .8 * t, t)
    h = len(P) // m; F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(h - 1) for j in range(m - 1)]
    o['bob'] = (np.array(P), F, 'hair', np.array(T)); return o

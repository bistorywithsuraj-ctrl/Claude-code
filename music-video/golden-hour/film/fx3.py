"""lettering that lives in the 3D world, broken / bent letters, neon, lamps, captions, echoes, comic pages under a moving camera"""
import math, os, glob, json, subprocess as sp, functools
import numpy as np, skia, fx
from fx import P, poly, textpath, grad, dotfill, INK
W, H = 1920, 1080; SM = skia.SamplingOptions(skia.CubicResampler.Mitchell()); LIN = skia.SamplingOptions(skia.FilterMode.kLinear)
ez = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.), 1.)); eo = lambda t, p=3: 1 - (1 - min(max(t, 0.), 1.)) ** p; v3 = lambda *a: np.array(a, float); mix = lambda a, b, t: a + (b - a) * t
def mixc(a, b, t): f = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); return '#%02x%02x%02x' % tuple(int(round(x)) for x in mix(f(a), f(b), min(max(t, 0.), 1.)))
def F2(fin):
    """what the last pass does to the picture (scale, turn, shift), as a matrix on screen points"""
    fin = fin or {}; sc, ro, of = fin.get('SC', 1.), fin.get('ROT', 0.), fin.get('OFS', (0., 0.)); c, q = math.cos(ro) * sc, math.sin(ro) * sc; return np.array([[c, -q, W / 2 + of[0] - c * W / 2 + q * H / 2], [q, c, H / 2 + of[1] - q * W / 2 - c * H / 2], [0, 0, 1.]])
class Track:
    """the 3D camera of one shot (from cams.py)"""
    def __init__(s, n): z = np.load(f'cams/{n}.npz'); s.z = {k: z[k] for k in z.files}; s.f0 = int(z['f0']); s.n = len(z['loc'])
    def val(s, k, f): i = min(max(f - s.f0, 0.), s.n - 1.001); j = int(i); return mix(s.z[k][j], s.z[k][j + 1], i - j)
    def A(s, f, fin=None):
        """3 x 4 matrix, world -> screen px"""
        r, u, d, tx, ty, off, loc = (s.val(k, f) for k in ('r', 'u', 'f', 'tx', 'ty', 'off', 'loc')); M = np.array([[W / 2, 0, (off[0] + 1) * W / 2], [0, H / 2, (1 - off[1]) * H / 2], [0, 0, 1.]]) @ np.stack([r / tx, -u / ty, d]); return F2(fin) @ np.concatenate([M, (-M @ loc)[:, None]], 1)
@functools.lru_cache(None)
def track(n): return Track(n)
def pr(A, p): q = A[:, :3] @ np.asarray(p, float) + A[:, 3]; return np.array([q[0] / q[2], q[1] / q[2], q[2]])
def sk(M): m = M / M[2, 2]; return skia.Matrix.MakeAll(*[float(x) for x in m.ravel()])
def plane(A, o, ex, ey): """text plane: x along ex, y (down) against ey"""; return A[:, :3] @ np.stack([ex, -np.asarray(ey, float), o], 1) + np.outer(A[:, 3], [0, 0, 1.])
STY = dict(gold=dict(cs=('#fff6cf', '#ffc93f', '#f1821f'), side=('#5a1230', '#c8441e'), dot='#e0481c', ink=INK, hl='#fffbe6'), ink=dict(cs=('#5a2a78', '#33175a', '#1c0b36'), side=('#ffd35e', '#ff9326'), dot='#8a3f9a', ink='#150926', hl='#ffc45a'), white=dict(cs=('#ffffff', '#fff0d2', '#ffd49a'), side=('#3a1a5a', '#8a3a7a'), dot='#f0a468', ink=INK, hl='#ffffff'), grey=dict(cs=('#d9dde6', '#a9aebd', '#777d92'), side=('#23263a', '#4b5068'), dot='#5d6378', ink='#14121c', hl='#ffffff'), blue=dict(cs=('#bfe6ff', '#3f8dff', '#2442c8'), side=('#0d1140', '#2338a8'), dot='#1a2a9a', ink='#0b0a26', hl='#f0fbff'), red=dict(cs=('#ffb070', '#f2503a', '#b3223c'), side=('#2a0a30', '#6a1440'), dot='#8a1636', ink=INK, hl='#ffe0c0'))
def mst(a, b, t):
    """between two letter styles"""
    a, b = STY[a], STY[b]; return dict(cs=tuple(mixc(x, y, t) for x, y in zip(a['cs'], b['cs'])), side=tuple(mixc(x, y, t) for x, y in zip(a['side'], b['side'])), dot=mixc(a['dot'], b['dot'], t), ink=mixc(a['ink'], b['ink'], t), hl=mixc(a['hl'], b['hl'], t))
@functools.lru_cache(None)
def tp(txt, font, track_): p, w, h = textpath(txt, font, 200, 200 * track_); return p, w, h
@functools.lru_cache(None)
def letters(txt, font, track_):
    """every letter alone: path centred on its own middle, x of that middle, all in one 200 px line"""
    f = skia.Font(fx.face(font), 200); g = f.textToGlyphs(txt); w = f.getWidths(g); x = 0.; o = []
    for gi, wi in zip(g, w):
        q = f.getPath(gi); b = q.computeTightBounds() if q is not None else None
        if b is not None and b.width() > 0: p = skia.Simplify(q); p.offset(-b.centerX(), 0); o.append((p, x + b.centerX()))
        x += wi + 200 * track_
    pall, W_, H_ = tp(txt, font, track_); x0, x1 = o[0][1] - o[0][0].computeTightBounds().width() / 2, o[-1][1] + o[-1][0].computeTightBounds().width() / 2; m = (x0 + x1) / 2; return [(p, q - m) for p, q in o], x1 - x0, H_
def slab(c, Mf, p, bb, st, depth, n, e=15., dots=True, hl=True):
    """one solid letter form: Mf(d) = matrix of the plane d behind the face"""
    q = lambda M, *D: (c.save(), c.concat(sk(M)), [c.drawPath(p, x) for x in D], c.restore()); q(Mf(1.), P(st['ink'], 1, e, 'round'))
    for i in range(n, 0, -1): u = i / n; q(Mf(u), P(mixc(st['side'][1], st['side'][0], u)))
    c.save(); c.concat(sk(Mf(0.))); c.drawPath(p, P(st['ink'], 1, e, 'round')); c.drawPath(p, grad((0, bb[1]), (0, bb[3]), st['cs'], [0, .52, 1.]))
    if dots: dotfill(c, p, bb, st['dot'], 13, 22, (-.05, .48), .75)
    if hl: c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); c.translate(-2.6, -3.6); c.drawPath(p, P(st['hl'], .8, 3.6)); c.restore()
    c.restore()
def word(c, A, txt, o, ex, ey, h, st='gold', depth=.22, font='jost-900', tr=.03, al=1., each=None, n=9, e=15., dots=True, order=1):
    """solid letters standing in the world; o = middle of the foot line, h = height in metres; each(i, n) -> dict(dx, dz, turn, sc, tip, al) moves single letters"""
    if al <= 0: return
    st = STY[st] if isinstance(st, str) else st; L, w, hp = letters(txt, font, tr); s = h / hp; ex, ey = np.asarray(ex, float), np.asarray(ey, float); N = np.cross(ex, ey); o = np.asarray(o, float); eye = -np.linalg.solve(A[:, :3], A[:, 3]); N = N if (eye - o) @ N > 0 else -N; J = sorted(range(len(L)), key=lambda i: -np.linalg.norm(o + ex * L[i][1] * s - eye)); lay = al < 1
    if lay: c.saveLayerAlpha(None, int(255 * al))
    for i in J:
        p, x = L[i]; k = each(i, len(L)) if each else {}; a = k.get('al', 1.)
        if a <= 0 or k.get('sc', 1.) < .02: continue
        t, tp_ = math.radians(k.get('turn', 0.)), math.radians(k.get('tip', 0.)); X = ex * math.cos(t) + N * math.sin(t); Y0 = ey * math.cos(tp_) + N * math.sin(tp_); r = math.radians(k.get('roll', 0.)); X, Y = X * math.cos(r) + Y0 * math.sin(r), Y0 * math.cos(r) - X * math.sin(r); n_ = np.cross(X, Y); n_ = n_ if n_ @ N > 0 else -n_; q = s * k.get('sc', 1.); b = p.computeTightBounds(); c0 = o + ex * (x * s + k.get('dx', 0.)) + ey * k.get('dz', 0.) + N * k.get('dy', 0.) + (ey * hp * s / 2 - Y * hp * q / 2)
        if a < 1: c.saveLayerAlpha(None, int(255 * a))
        slab(c, lambda d: plane(A, c0 - n_ * depth * h * d, X * q, Y * q), p, (b.left(), -hp, b.right(), 0.), st, depth, n, e, dots); c.restore() if a < 1 else None
    if lay: c.restore()
def above(c, A, o, ex):
    """keep only what is above the line through o along ex (a water line)"""
    a, b = pr(A, np.asarray(o, float) - np.asarray(ex, float) * 3), pr(A, np.asarray(o, float) + np.asarray(ex, float) * 3); d = (b - a)[:2]; d = d / max(1e-6, np.hypot(*d)); m = (a + b)[:2] / 2; n = np.array([d[1], -d[0]]); n = n if n[1] < 0 else -n; c.clipPath(poly([m - d * 4000, m + d * 4000, m + d * 4000 + n * 4000, m - d * 4000 + n * 4000]), skia.ClipOp.kIntersect, True)
def mirror(c, A, txt, o, ex, ey, h, rise, t, col, al=.5, amp=9., font='jost-900', tr=.03, each=None, water=0., grow=1.):
    """broken reflection on the water below standing letters; rise = height of their feet over the water"""
    if al <= 0: return
    L, w, hp = letters(txt, font, tr); s = h / hp; o = np.asarray(o, float); ex, ey = np.asarray(ex, float), np.asarray(ey, float); base = o - ey * rise; q0, q1 = pr(A, base - ex * w * s / 2), pr(A, base + ex * w * s / 2); lo = pr(A, base - ey * h * grow * 1.02); y0, y1 = min(q0[1], q1[1]) - 2, lo[1]; x0, x1 = min(q0[0], q1[0]) - 60, max(q0[0], q1[0]) + 60
    if y1 - y0 < 3: return
    Q = [(p, plane(A, base - ey * (rise + (each(i, len(L)) if each else {}).get('dz', 0.)) + ex * (x * s + (each(i, len(L)) if each else {}).get('dx', 0.)), ex * s, -ey * s * grow)) for i, (p, x) in enumerate(L)]; y = y0; c.save(); above_ = skia.Rect.MakeLTRB(x0 - 100, y0, x1 + 100, H); c.clipRect(above_, skia.ClipOp.kIntersect, True)
    while y < y1:
        u = (y - y0) / (y1 - y0); b = 3.2 + 7 * u; g = al * (1 - u) ** 1.1 * (.72 + .28 * math.sin(y * .11 + t * .10)); dx = amp * (.25 + 1.3 * u) * (math.sin(y * .23 - t * .21) + .6 * math.sin(y * .071 + t * .13)); c.save(); c.clipRect(skia.Rect.MakeLTRB(x0 - 100, y, x1 + 100, y + b + .25), skia.ClipOp.kIntersect, True); c.translate(dx, 0)
        for p, M in Q: c.save(); c.concat(sk(M)); c.drawPath(p, P(col, g)); c.restore()
        c.restore(); y += b
    c.restore()
# ---------------------------------------------------------------- outlines that can be bent, letters that can break
def contours(p, step=6.):
    o = []; cur = None
    for v, q in p:
        v = str(v)
        if 'Move' in v: cur = [(q[0].x(), q[0].y())]; o.append(cur); continue
        if 'Close' in v or 'Done' in v or cur is None: continue
        z = np.array([(a.x(), a.y()) for a in q]); d = np.hypot(*np.diff(z, axis=0).T).sum(); n = max(1, int(math.ceil(d / step))); t = np.linspace(0, 1, n + 1)[1:, None]
        if len(z) == 2: r = z[0] + (z[1] - z[0]) * t
        elif len(z) == 3: r = (1 - t) ** 2 * z[0] + 2 * t * (1 - t) * z[1] + t ** 2 * z[2]
        else: r = (1 - t) ** 3 * z[0] + 3 * t * (1 - t) ** 2 * z[1] + 3 * t ** 2 * (1 - t) * z[2] + t ** 3 * z[3]
        cur.extend(map(tuple, r))
    return [np.array(x) for x in o if len(x) > 2]
def frompts(C):
    p = skia.Path(); [p.addPoly([skia.Point(float(x), float(y)) for x, y in q], True) for q in C]; return p
@functools.lru_cache(None)
def cont(txt, font, tr): p, w, h = tp(txt, font, tr); return contours(p), w, h
def bend(txt, k, size, font='jost-900', tr=.02):
    """the line curls up at both ends: k = 0 flat ... 1 = closed ring"""
    C, w, h = cont(txt, font, tr); s = size / 200.; ka = 2 * math.pi * k / (w * 1.12); o = []
    for q in C:
        x, y = q[:, 0], h / 2 - q[:, 1]; f = x * ka; K = max(ka, 1e-7); X = np.sin(f) / K - np.sin(f) * y; Y = (1 - np.cos(f)) / K + np.cos(f) * y; o.append(np.stack([X, h / 2 - Y], 1) * s)
    return frompts(o), w * s, h * s
def solid2(c, p, b, size, st='gold', depth=.10, dirn=(1, 1), e=None):
    """flat-on lettering from any path: ink, extrusion, gold, dots"""
    st = STY[st] if isinstance(st, str) else st; e = e or size * .085; n = max(2, int(size * depth))
    for q in np.linspace(n + e * .55, 0, 8): c.save(); c.translate(q * dirn[0], q * dirn[1]); c.drawPath(p, P(st['ink'], 1, e * 1.9, 'round')); c.restore()
    for q in range(n, 0, -2): c.save(); c.translate(q * dirn[0], q * dirn[1]); c.drawPath(p, P(mixc(st['side'][1], st['side'][0], q / n))); c.restore()
    c.drawPath(p, P(st['ink'], 1, e, 'round')); c.drawPath(p, grad((0, b[1]), (0, b[3]), st['cs'], [0, .52, 1.])); dotfill(c, p, b, st['dot'], max(5, size * .058), 22, (-.05, .50), .8); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); c.translate(-size * .014, -size * .02); c.drawPath(p, P(st['hl'], .75, size * .018)); c.restore()
@functools.lru_cache(None)
def shards(txt, font, size, tr, n, seed):
    """the word cut into n pieces: (path, middle, random numbers)"""
    p, w, h = textpath(txt, font, size, size * tr); r = np.random.default_rng(seed); cells = [np.array([(-w / 2 - 9, -h / 2 - 9), (w / 2 + 9, -h / 2 - 9), (w / 2 + 9, h / 2 + 9), (-w / 2 - 9, h / 2 + 9)], float)]; area = lambda q: abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1))) / 2
    while len(cells) < n:
        k = int(np.argmax([area(q) for q in cells])); q = cells.pop(k); m = q.mean(0); m = m + (q[r.integers(len(q))] - m) * r.uniform(0, .35); ext = np.ptp(q, 0); a = (math.pi / 2 if ext[0] > ext[1] else 0.) + r.normal(0, .55); d = np.array([math.cos(a), math.sin(a)]); nn = np.array([-d[1], d[0]]); sd = (q - m) @ nn; A_, B_ = [], []
        for i in range(len(q)):
            j = (i + 1) % len(q); (A_ if sd[i] >= 0 else B_).append(q[i])
            if sd[i] * sd[j] < 0: x = q[i] + (q[j] - q[i]) * sd[i] / (sd[i] - sd[j]); A_.append(x); B_.append(x)
        cells += [np.array(A_), np.array(B_)]
    o = []
    for q in cells:
        z = skia.Op(p, poly(q), skia.PathOp.kIntersect_PathOp)
        if z is None: continue
        b = z.computeTightBounds()
        if b.width() * b.height() > size * size * .002: o.append((z, np.array([b.centerX(), b.centerY()]), r.normal(0, 1, 4), (b.left(), b.top(), b.right(), b.bottom())))
    return o, w, h
def broken(c, txt, x, y, size, rot, e, st='gold', font='jost-900', tr=.02, n=46, seed=3, spread=1., al=1.):
    """a word that has flown apart by e (0 = whole)"""
    S, w, h = shards(txt, font, size, tr, n, seed); st = STY[st]; c.save(); c.translate(x, y); c.rotate(rot)
    if al < 1: c.saveLayerAlpha(None, int(255 * al))
    for z, m, r, b in S:
        d = m * np.array([.42, .95]) * e * spread + r[:2] * size * .16 * e; c.save(); c.translate(float(d[0] + m[0]), float(d[1] + m[1] + .10 * size * e * e)); c.rotate(float(r[2] * 24 * e)); k = 1 + .10 * e * r[3]; c.scale(k * math.cos(min(1.2, abs(r[3]) * .55 * e)), k); c.translate(float(-m[0]), float(-m[1])); g = size * .085
        for q in (8., 4.): c.save(); c.translate(q, q); c.drawPath(z, P(st['side'][0] if q > 5 else st['side'][1])); c.drawPath(z, P(st['ink'], 1, g * .55, 'round')); c.restore()
        c.drawPath(z, P(st['ink'], 1, g * .55, 'round')); c.drawPath(z, grad((0, -h / 2), (0, h / 2), st['cs'], [0, .52, 1.])); c.restore()
    if al < 1: c.restore()
    c.restore()
# ---------------------------------------------------------------- light at night
BL = {}
def blur(s, st=skia.kNormal_BlurStyle): return BL.setdefault(round(s, 1), skia.MaskFilter.MakeBlur(st, max(.3, round(s, 1))))
def neon(c, p, col, on, w=9., core='#fffaf0'):
    """glass tube along the outline p: on 0..1"""
    c.drawPath(p, P('#0c0716', .85, w * 1.7, 'round')); c.drawPath(p, P(mixc('#4a3a5a', col, .25), .9, w, 'round'))
    if on > 0:
        for s, a, k in ((w * 5.5, .34, 5.), (w * 2.2, .55, 2.8), (w * .9, .8, 1.7)): q = P(col, a * on, w * k, 'round'); q.setMaskFilter(blur(s)); c.drawPath(p, q)
        c.drawPath(p, P(mixc(col, core, .55), on, w, 'round')); c.drawPath(p, P(core, on, w * .45, 'round'))
@functools.lru_cache(None)
def lamps(txt, font, tr, g):
    """points on a slanted grid inside the letters (200 px high line)"""
    p, w, h = tp(txt, font, tr); o = []; ny = int(h / g) + 1
    for j in range(ny + 1):
        y = -h / 2 + (j + .5) * h / (ny + .0)
        for i in range(int(w / g) + 2):
            x = -w / 2 + (i + .5 * (j % 2)) * g
            if p.contains(float(x), float(y)): o.append((x, y))
    return np.array(o), w, h
def bulbs(c, txt, x, y, size, rot, f, font='jost-900', tr=.05, g=13., col='#ffc24a', core='#fff6d8', r=.36, al=1.):
    """letters made of small warm lamps; f(u, v) = brightness at 0..1 across, 0..1 down"""
    Q, w, h = lamps(txt, font, tr, g); s = size / 200.; c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); a = np.array([f(px / w + .5, py / h + .5) for px, py in Q]) * al
    for (px, py), k in zip(Q, a):
        if k > .02: q = P(col, .50 * k); q.setMaskFilter(blur(g * .55)); c.drawCircle(float(px), float(py), g * r * 1.7, q)
    for (px, py), k in zip(Q, a):
        if k > .02: c.drawCircle(float(px), float(py), g * r * (.75 + .25 * k), P(mixc(col, core, k), min(1., k * 1.2)))
    c.restore()
# ---------------------------------------------------------------- story captions
def cap(c, txt, x, y, t, dur, size=40, style='cream', seed=0, font='jost-800', anchor='l'):
    """calm caption box: slides in, stays, leaves"""
    a = ez((t + 1) / 7.) * (1 - ez((t - dur + 7) / 7.))
    if a <= 0: return
    p, w, h = textpath(txt, font, size, size * .055); hc = textpath('H', font, size, 0)[2]; r = np.random.default_rng(seed + 11); px, py = size * .62, size * .50; j = lambda: r.uniform(-1, 1, 2) * size * .055; hw, hh = w / 2 + px, hc / 2 + py; Q = poly([np.array(q) + j() for q in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]); cs = {'cream': ('#fffaf0', '#fbeccb', '#f4d8a2'), 'gold': ('#ffe08a', '#f9b733', '#ef8a26'), 'night': ('#3a2a78', '#2a1c5c', '#1c1040')}[style]; tc = {'cream': INK, 'gold': INK, 'night': '#ffe6a8'}[style]; cx = x + hw if anchor == 'l' else (x - hw if anchor == 'r' else x); c.saveLayerAlpha(None, int(255 * a)); c.translate(cx + (1 - ez((t + 1) / 9.)) * (-46 if anchor != 'r' else 46), y); c.save(); c.translate(7, 8); c.drawPath(Q, P(INK)); c.restore(); c.drawPath(Q, grad((0, -hh), (0, hh), cs)); c.drawPath(Q, P(INK if style != 'night' else '#0d0720', 1, 4.5)); c.drawPath(p, P(tc)); c.restore()
# ---------------------------------------------------------------- echoes of the dance
class Masks:
    """his outline in the last frames (reads only the small mask film)"""
    def __init__(s, n, d='plates'): s.P = sorted((json.load(open(p))['f0'], json.load(open(p))['f1'], p[:-5]) for p in glob.glob(f'{d}/{n}_[0-9]*.json')); s.p = None; s.at = None; s.c = {}
    def get(s, f):
        f = min(max(int(f), s.P[0][0]), s.P[-1][1] - 1)
        if f in s.c: return s.c[f]
        k = [i for i, q in enumerate(s.P) if q[0] <= f < q[1]][0]; a, b, p = s.P[k]
        if s.at is None or s.at[0] != k or not 0 <= f - s.at[1] < 20:
            if s.p: s.p.stdout.close(); s.p.kill(); s.p.wait()
            s.p = sp.Popen(['ffmpeg', '-v', 'fatal', '-threads', '1', *(['-ss', '%.4f' % ((f - a) / 24. - .01)] if f > a else []), '-i', p + '_m.mkv', '-vf', 'scale=960:540:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=sp.PIPE); s.at = (k, f)
        while True:
            m = np.frombuffer(s.p.stdout.read(960 * 540), 'u1').reshape(540, 960); g = s.at[1]; s.at = (k, g + 1)
            if len(s.c) > 26: s.c.pop(next(iter(s.c)))
            s.c[g] = m
            if g == f: return m
MK = {}
def sil(m, col, a):
    """flat coloured cut-out"""
    q = np.empty((540, 960, 4), 'u1'); v = m.astype('u2'); r = [int(col[i:i + 2], 16) for i in (1, 3, 5)]
    for i in range(3): q[..., i] = v * r[i] // 255
    q[..., 3] = m; return skia.Image.fromarray(q)
MINI = {}
def mini(name, sf):
    """the little sun on screen: x, y, radius, how far it stands in front of him (0..1)"""
    if name not in MINI: MINI[name] = {k: v for k, v in np.load(f'cams/{name}_mini.npz').items()}
    z = MINI[name]; t = np.arange(len(z['x'])) + int(z['f0']); x, y, r, d = (float(np.interp(sf, t, z[k])) for k in 'xyrd'); return x, y, r, min(max(d / .25 + .5, 0.), 1.)
def echo(c, name, sf, fin=None, gaps=(10, 7, 4), cols=('#5b2bd0', '#e0317a', '#ffb52e'), al=.8, dx=(0., 0.), sun=False):
    """earlier poses hang behind him as flat colours (sun: they make room for the little sun when it floats in front of him)"""
    if al <= 0: return
    if os.environ.get('ALT') and not all(any(a <= g < b for a, b, _ in Masks(name).P) for g in (max(int(sf) - max(gaps), 0), int(sf))): return
    K = MK.setdefault(name, Masks(name)); lo = max([a for a, b, _ in K.P if a <= int(sf) < b] or [0])
    while any(a < lo <= b for a, b, _ in K.P): lo = min(a for a, b, _ in K.P if a < lo <= b)      # first picture of this take: before the cut there is nothing to echo
    [K.get(f) for f in range(max(int(sf) - max(gaps), lo), int(sf) + 1)]; M = F2(fin) @ np.diag([2., 2., 1.])
    if sun: c.saveLayer()
    for i, (g, h) in enumerate(zip(gaps, cols)):
        if sf - g < lo: continue
        c.save(); c.concat(sk(np.array([[1, 0, dx[0] * g], [0, 1, dx[1] * g], [0, 0, 1.]]) @ M)); c.drawImage(sil(K.get(sf - g), h, 1.), 0, 0, SM, skia.Paint(Alphaf=al)); c.restore()
    if sun:
        x, y, r, w = mini(name, sf); c.save(); c.concat(sk(F2(fin))); c.drawCircle(x, y, r * 2.7, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut, Shader=skia.GradientShader.MakeRadial((x, y), r * 2.7, [skia.Color4f(0, 0, 0, w).toColor(), skia.Color4f(0, 0, 0, w).toColor(), skia.Color4f(0, 0, 0, 0).toColor()], [0., .74, 1.]))); c.restore(); c.restore()
# ---------------------------------------------------------------- pictures inside pictures
def img(q, al=None):
    a = (q >> 8).astype('u1').copy()
    if al: m = a[..., 3:].astype('u2'); a[..., :3] = (a[..., :3] * m // 255).astype('u1')
    else: a[..., 3] = 255
    return skia.Image.fromarray(a)
PAPER = {}
def paper():
    if 'i' not in PAPER: a = np.full((H, W, 4), 255, 'u1'); a[..., :3] = (fx.paper() * 255 + .5).astype('u1'); PAPER['a'] = a; PAPER['i'] = skia.Image.fromarray(a)
    return PAPER['i']
FULL = [(0, 138), (1920, 138), (1920, 942), (0, 942)]
def cell(i, j, q=FULL): return [(x + 1920 * i, y + 1080 * j) for x, y in q]
@functools.lru_cache(64)
def path_of(n, k, d='plates'):
    """smooth curve through the place of a body point over the whole shot"""
    o = {}
    for p in glob.glob(f'{d}/{n}_[0-9]*.json'): j = json.load(open(p)); o.update({j['f0'] + i: q[k][:2] for i, q in enumerate(j['m']) if k in q})
    if len(o) < 40: return None
    t = np.array(sorted(o), float); q = np.array([o[int(i)] for i in t]); return np.polyfit(t, q[:, 0], 2), np.polyfit(t, q[:, 1], 2)
def steady(n, k, sf, m): p = path_of(n, k); return m[k][:2] if p is None else (float(np.polyval(p[0], sf)), float(np.polyval(p[1], sf)))
class Board:
    """a comic page under a moving camera. Panels: dict(s=shot, a=source frame when the page starts, q=corners in page units (screen cells of 1920 x 1080), S=scale, at=page point for the picture point foc, t=frame it lands, d=where it comes from, full=True: it fills a cell exactly). view(f) -> (x, y, zoom) in page units; notes(c, f, cut) draws on the page"""
    def __init__(s, t0, t1, panels, view, notes=None, under=None): s.t0, s.t1, s.P, s.view, s.notes, s.under = t0, t1, panels, view, notes, under
    def vis(s, p, a, b): return max(a, p.get('t', -1e9) - 9, p.get('on', -1e9)), min(b, p.get('off', 1e9))
    def sf(s, p, f):
        if 'loop' in p: a, t, n = p['loop']; u = (f - t) % (2 * n); return a + (u if u <= n else 2 * n - u)              # to and fro between two poses, always on the beat
        return p['a'] + (f - s.t0) * p.get('sp', 1)
    def need(s, a, b): return [(p['s'], p['loop'][0], p['loop'][0] + p['loop'][2] + 1) if 'loop' in p else (p['s'], max(0, s.sf(p, max(x, a))), s.sf(p, y - 1) + 1) for p in s.P for x, y in [s.vis(p, a, b)] if y > x]
    def draw(s, cut, f):
        V = lambda g: np.array(s.view(g), float); a, b = V(f - .21), V(f + .21); cor = [np.abs((np.array(q) - a[:2]) * a[2] - (np.array(q) - b[:2]) * b[2]).max() for q in ((a[0] - 960 / a[2], a[1] - 540 / a[2]), (a[0] + 960 / a[2], a[1] + 540 / a[2]))]; n = int(min(max(math.ceil(max(cor) / 3.2), 1), 20)); acc = None; I = {}
        for i, p in enumerate(s.P):
            x, y = s.vis(p, s.t0 - 99, s.t1 + 99)
            if x <= f < y and s.seen(p, V(f)): cl = cut.clip(p['s'] + ('@2' if p.get('lo') else '')); cl.keep = sum(w['loop'][2] + 2 for w in s.P if 'loop' in w and w['s'] == p['s']) or 1; q, m = cl.get(max(0, round(s.sf(p, f)))); I[i] = (img(q), img(q, 1) if p.get('pop', True) else None, m)
        for k in range(n):
            v = a + (b - a) * ((k + .5) / n) if n > 1 else V(f); L = fx.Layer(); c = L.c; c.translate(W / 2, H / 2); c.scale(v[2], v[2]); c.translate(-v[0], -v[1]); pt = skia.Paint(); pt.setShader(paper().makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear) if abs(v[2] - 1) > 1e-6 else skia.SamplingOptions())); c.drawPaint(pt)
            if s.under: s.under(c, f, cut)
            for w in (0, 1):
                for i, p in enumerate(s.P):
                    if i in I: s.panel(c, p, f, I[i], v, cut, w)
            if s.notes: s.notes(c, f, cut, {s.P[i].get('n', i): x[2] for i, x in I.items()})
            L.s.flushAndSubmit(); acc = L.a[..., :3].astype('u2') if acc is None else acc + L.a[..., :3]
        o = np.zeros((H, W, 4), '<u2'); o[..., :3] = (acc.astype('u4') * 257 // n).astype('<u2'); return o, {}
    def seen(s, p, v): q = (np.array(p['q'], float) - v[:2]) * v[2]; return q[:, 0].max() > -1400 and q[:, 0].min() < 1400 and q[:, 1].max() > -1000 and q[:, 1].min() < 1000
    def place(s, p, m, sf=0):
        """picture -> page: scale, shift"""
        S = p.get('S', 1.); foc = p.get('foc', (960, 540)); foc = (steady(p['s'], foc[1:], sf, m) if foc[0] == '~' else m[foc][:2]) if isinstance(foc, str) else foc; at = p.get('at'); at = at if at is not None else tuple(np.mean(p['q'], 0)); return S, at[0] - foc[0] * S, at[1] - foc[1] * S
    def panel(s, c, p, f, I, v, cut, w):
        im, cu, m = I; e = 1 - eo((f - p['t'] + 7) / 9., 3.2) if 't' in p else 0.; d = p.get('d', (1, 0)); q = p['q']; path = poly(q); mid = np.mean(q, 0); S, tx, ty = s.place(p, m, max(0, round(s.sf(p, f)))); lit = ez((1 - v[2] * S) / .10) if p.get('full') else 1.; k = 1 + p.get('beat', .010) * cut.A.kick(f) * lit; c.save(); mo = p['mv'](v[2]) if 'mv' in p else (0., 0.); c.translate(d[0] * 1150 * e + mo[0], d[1] * 900 * e + mo[1]); c.translate(float(mid[0]), float(mid[1])); c.rotate(d[0] * 6 * e); c.scale(k, k); c.translate(-float(mid[0]), -float(mid[1]))
        if w:
            if cu is not None: b = path.getBounds(); c.save(); c.clipRect(skia.Rect.MakeLTRB(b.left() - p.get('px', 60), b.top() - 42 * S, b.right() + p.get('px', 60), b.bottom() + 42 * S)); c.translate(tx, ty); c.scale(S * W / cu.width(), S * W / cu.width()); c.drawImage(cu, 0, 0, SM if S != 1 or v[2] != 1 else skia.SamplingOptions()); c.restore()
            c.restore(); return
        if lit > 0: sh = P('#000000', .55 * lit); sh.setMaskFilter(blur(9.)); c.save(); c.translate(10, 14); c.drawPath(path, sh); c.restore()
        c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.save(); c.translate(tx, ty); c.scale(S * W / im.width(), S * W / im.width()); c.drawImage(im, 0, 0, SM if S != 1 or v[2] != 1 else skia.SamplingOptions()); c.restore(); g = P('#000000', .50, 34 * S); g.setMaskFilter(blur(11 * S)); c.drawPath(path, g); c.restore()
        if lit > 0: c.drawPath(path, P('#f0b63c', lit, 5)); c.drawPath(path, P(INK, lit, 1.5))
        c.restore()
def scroll(K, w=7.):
    """camera path over page cells: K = [(frame of the move's middle, x cell, y cell)], first entry = start"""
    def v(f):
        x, y = K[0][1], K[0][2]
        for t, a, b in K[1:]: u = ez((f - t + w) / (2 * w)); u = u * u * (3 - 2 * u) if w > 9 else u; x, y = mix(x, a, u), mix(y, b, u)
        return 960 + 1920 * x, 540 + 1080 * y, 1.
    return v

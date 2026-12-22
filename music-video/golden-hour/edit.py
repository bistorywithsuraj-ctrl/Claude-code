"""The cut: picture + graphics + lettering, one final 1080p frame at a time"""
from comic import *; import fx, skia
AUD = np.load('aud.npz'); BLK = fx.paper(); K = AUD['kick']; BANDS = AUD['bands']; ez = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.), 1.)); eo = lambda t, p=3: 1 - (1 - min(max(t, 0.), 1.)) ** p; ei = lambda t, p=3: min(max(t, 0.), 1.) ** p; _C = {}
def src(shot, f):
    st = 2 if shot in ('p1', 'p2', 'p3', 'p4') else 1; f = f - f % st; k = (shot, f)
    if k not in _C:
        cd = 'cf' if os.path.exists(f'out/{shot}/{f:04d}.json') else 'cf_test'; p = f'{cd}/{shot}/{f:04d}'; os.makedirs(f'{cd}/{shot}', exist_ok=True)
        if not os.path.exists(p + '.json'): c, pop, m = comic(shot, f, kick=float(K[f])); u = f'{p}.{os.getpid()}'; save(u + '.png', c); cv2.imwrite(u + '_p.png', (pop * 255 + .5).astype('u1')); json.dump(m, open(u + '.json', 'w')); [os.replace(u + x, p + x) for x in ('.png', '_p.png', '.json')]
        if len(_C) > 8: _C.clear()
        _C[k] = (cv2.imread(p + '.png')[..., ::-1].astype(f4) / 255, cv2.imread(p + '_p.png', 0).astype(f4) / 255, json.load(open(p + '.json')))
    return _C[k]
def xf(img, s=1., dx=0., dy=0., rot=0., c=(W / 2, H / 2), bv=None):
    a = math.radians(rot); ca, sa = math.cos(a) * s, math.sin(a) * s; M = np.array([[ca, -sa, c[0] + dx - ca * c[0] + sa * c[1]], [sa, ca, c[1] + dy - sa * c[0] - ca * c[1]]], f4); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT if bv is None else cv2.BORDER_CONSTANT)
def shake(f, f0, amp=16., n=8):
    t = f - f0
    if t < 0 or t >= n: return 0., 0., 0.
    r = np.random.default_rng(f * 7 + 3); e = (1 - t / n) ** 1.6 * amp; return (*(r.uniform(-1, 1, 2) * e), r.uniform(-1, 1) * e * .035)
def window(c, pop, x0, y0, x1, y1, allow=1.):
    """black paper mat with the picture cut into it; the hero may break out over it"""
    rag = (BRUSH2 - .5) * 5; ins = np.minimum.reduce([XX - x0, x1 - XX, YY - y0, y1 - YY]) + rag * .35; B = np.clip(.5 - ins, 0, 1); sh = np.clip(1 - ins / 26., 0, 1) ** 2 * .45 * (1 - pop); c = c * (1 - sh * (1 - B))[..., None]; B = B * (1 - pop * allow); return c * (1 - B[..., None]) + BLK * B[..., None]
def under(L, c, pop, lift=0.):
    """composite a layer behind the hero; lift = how much of it may break out over the bars"""
    c = L.over(c, 1 - pop); return c, np.maximum(pop, L.a[..., 3].astype(f4) / 255 * lift)
def lens(f):
    """centre of the lens on the viewer's right, read from the object-id render"""
    i = load('s1', f)['id']; y, x = np.nonzero(i == 46); x, y = x / 1.5, y / 1.5; k = x > (x.min() + x.max()) / 2; return float(x[k].mean()), float(y[k].mean())
def horizon(shot, f, x):
    """screen row where the water starts under the sun: a line fitted to every spot where the water touches the sun"""
    i = load(shot, f)['id']; h, w = i.shape; P = []
    for cx in np.linspace(x - 330, x + 330, 111):
        k = int(cx / W * w)
        if 0 <= k < w:
            y = np.nonzero(i[:, k] == 232)[0]
            if len(y) and y[0] > 6 and i[y[0] - 5, k] in (240, 241): P.append((cx, y[0] * H / h))
    P = np.array(P); q = np.polyfit(*P.T, 1); r = np.abs(np.polyval(q, P[:, 0]) - P[:, 1]); P = P[r <= 2 * np.median(r) + 1]; return float(np.polyval(np.polyfit(*P.T, 1), x))
def flare(c, pop, x, y, a=1., hue='#ff8a3c', core='#fff0c8', L=560., keep=.88):
    """anamorphic lens streak + glow, kept behind the hero"""
    dx, dy = np.abs(XX - x), YY - y; r = np.hypot(dx, dy * 1.6); st = .80 * np.exp(-(dy / 7.) ** 2) * np.exp(-(dx / L) ** 1.2) + .50 * np.exp(-(dy / 26.) ** 2) * np.exp(-(dx / (L * 1.15)) ** 1.4); gl = .62 * np.exp(-(r / 230.) ** 1.25)
    fl = (st + gl)[..., None] * hx(hue) + (np.exp(-(dy / 3.4) ** 2) * np.exp(-(dx / (L * .62)) ** 1.2))[..., None] * hx(core) * .62
    fl = np.clip(fl * a * (1 - pop * keep)[..., None], 0, 1).astype(f4); return 1 - (1 - np.clip(c, 0, 1)) * (1 - fl)
HAND = json.load(open('hand_track.json')) if os.path.exists('hand_track.json') else {}
def stroke(c, p, q, bulge, w, col, al):
    """brush stroke from p to q: swells in the middle, bows by `bulge`"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d)); t = np.linspace(0, 1, 15)[:, None]; m = p + d * t + n * bulge * 4 * t * (1 - t); h = n * (w / 2 * np.sin(np.pi * np.clip(t * .94 + .03, 0, 1)) ** .7); c.drawPath(fx.poly(np.vstack([m + h, (m - h)[::-1]])), fx.P(col, al))
def knuckles(L, f):
    """ink creases, tendons and nails on the open hand, placed from the finger bones"""
    D = HAND[str(f)]; c = L.c; r = np.random.default_rng(5)
    for n, k in (('index', .96), ('mid', 1.), ('ring', .95), ('pinky', .80)):
        b1, b2, b3 = (D[f'{n}{i}.L'] for i in (1, 2, 3)); fp = b1[4]; R = lambda z: .0088 * k * fp / z; dr = lambda b: (lambda v: v / max(1e-6, np.hypot(*v)))(np.array(b[1][:2]) - np.array(b[0][:2])); up = lambda b: R(b[0][2]) * math.sqrt(max(0, 1 - b[2] ** 2)) * (1 if b[3] < 0 else 0)
        d1, d3 = dr(b1), dr(b3); n1, n3 = np.array([-d1[1], d1[0]]), np.array([-d3[1], d3[0]])
        J = np.array(b1[0][:2]) + d1 * up(b1); w = R(b1[0][2]) * .92; stroke(c, J - n1 * w, J + n1 * w, -w * .50, 6.5, fx.INK, .62); stroke(c, J - n1 * w * .55 + d1 * 15, J + n1 * w * .60 + d1 * 15, -w * .26, 4., fx.INK, .45)
        we = np.array(D['hand.L'][0][:2]); t = we - J; t = t / np.hypot(*t); stroke(c, J + t * 34, J + t * (165 - 30 * (k < .9)), 5, 4.2, fx.INK, .30)
        J = np.array(b2[0][:2]) + d1 * up(b2) * .6; w = R(b2[0][2]) * .66; stroke(c, J - n1 * w, J + n1 * w, -w * .30, 5.5, fx.INK, .62); stroke(c, J - n1 * w * .8 - d1 * 13, J + n1 * w * .72 - d1 * 13, w * .16, 4., fx.INK, .46)
        s = b3[2]; al = 1. if s > .30 and b3[3] < 0 and float(d3 @ d1) > .4 else 0.
        if al > 0:
            ln = np.hypot(*(np.array(b3[1][:2]) - np.array(b3[0][:2]))); C = np.array(b3[0][:2]) + d3 * (.60 * ln + up(b3)); a = R(b3[1][2]) * .60; h = max(.0070 * k * fp / b3[1][2] * s, a * .42); th = np.linspace(0, 2 * np.pi, 40); q = np.stack([np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .72 * a, np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .80 * h], 1); P = C + q[:, :1] * n3 + q[:, 1:] * d3; pa = fx.poly(P); c.drawPath(pa, fx.P('#bd6a5a', al)); c.save(); c.clipPath(pa, skia.ClipOp.kIntersect, True); stroke(c, C + d3 * h * .55 - n3 * a * .8, C + d3 * h * .55 + n3 * a * .3, -4, 6, '#ffc39a', al); c.restore(); c.drawPath(pa, fx.P(fx.INK, al, 3.2)); w = a * 1.05; J = C - d3 * (h + 13); stroke(c, J - n3 * w * .8, J + n3 * w * .8, w * .20, 4.2, fx.INK, .50 * al)
def credit(L, f):
    a = ez((f - 5) / 4.) * (1 - ez((f - 38) / 4.))
    if a <= 0: return
    c = L.c; p, w, h = fx.textpath('OMAR', 'jost-900', 46, 5); q, w2, h2 = fx.textpath('GOLDEN HOUR', 'jost-800', 30, 7); y = 1080 - 69; x = 118; c.save(); c.translate(x + w / 2, y); c.drawPath(p, fx.P('#f3b63a', a)); c.restore(); c.drawLine(x + w + 26, y - 20, x + w + 26, y + 20, fx.P('#f3b63a', a, 3)); c.save(); c.translate(x + w + 52 + w2 / 2, y); c.drawPath(q, fx.P('#efe0bd', a)); c.restore()
    for k in range(14): v = float(BANDS[f][k % 10]) if f < 240 else 0; hh = 6 + 34 * v; X = 1640 + k * 12; c.drawRect(skia.Rect.MakeLTRB(X, y - hh / 2, X + 6, y + hh / 2), fx.P('#f3b63a', a))
def pulse(L, cup, f, every=12, R=70, n=3, side=0, mask=None):
    """sound rings leaving the headphones on every kick"""
    t = f % every; x, y = cup[:2]
    for k in range(n):
        q = (t - k * 1.6) / 8.
        if 0 <= q < 1: r = R + 330 * eo(q, 2); a = (1 - q) ** 1.1; fx.arcs(L.c, x, y, r, side - 44, side + 44, 15 * (1 - q) + 5, fx.INK, a); fx.arcs(L.c, x, y, r, side - 43, side + 43, 9 * (1 - q) + 2, '#ffc02e', a)
# ---------- alternative print styles for the "dimension glitch"
def style(shot, f, kind):
    c, pop, q = comic(shot, f, kick=1.2, parts=True); hero, S = q['hero'], q['S']; ink = np.clip(np.maximum.reduce([q['lo'], q['li'], q['le']]), 0, 1); l = cv2.GaussianBlur((c @ LUM).astype(f4), (0, 0), 1.2)
    if kind == 3:                                                                             # raw inks on paper
        o = np.ones((H, W, 3), f4) * hx('#fbf0d6') * (1 + (PAPER - .5) * .14)[..., None]; bk = ss(cv2.GaussianBlur((c @ LUM).astype(f4), (0, 0), 2.), .17, .10) * (1 - q['sky'] * .85); hd = q['m'].get('head', [0, 0, 1]); bo = (f // 2 % 3) * 2.6; hv = ss(l, .42, .12) * .55; h_ = hatch(hv, 9, 40, off=(-hd[0] + bo, -hd[1])) * (hero > .5) + hatch(hv, 9, 40, off=(bo, 0.)) * (hero <= .5); o = mixc(o, hx('#1a0d22'), np.clip(np.maximum(ink * 1.25, np.maximum(bk * .96, h_ * .75)), 0, 1)); g_ = cv2.resize((load(shot, f)['id'] == 46).astype(f4), (W, H), interpolation=cv2.INTER_AREA); hal = cv2.GaussianBlur(g_, (0, 0), 34) * (1 - g_); o = mixc(o, hx('#ffb52e'), np.clip(hal * .55, 0, 1)); return mixc(o, np.clip(c * 1.08, 0, 1), g_), pop, q['m']
    if kind == 0:                                                                             # brush and ink on gold paper
        o = np.ones((H, W, 3), f4) * hx('#ffcf52') * (1 + (PAPER - .5) * .10)[..., None]; d = np.clip(hatch(ss(l, .60, .10) * .92, 9, 40) + dots(ss(l, .40, .0) * .8, 10, 15), 0, 1) * (1 - q['sun']); o = mixc(o, hx('#fff6dc'), q['sun'] * .9); o = mixc(o, hx('#1a0d22'), np.clip(d, 0, 1) * .95); o = mixc(o, hx('#d8402a'), hero * ss(l, .10, .5) * .6); lead = q['sun'] * np.clip(np.maximum(l < .25, cv2.dilate(np.abs(cv2.Laplacian(l, cv2.CV_32F, ksize=3)), np.ones((3, 3), 'u1')) * 3.2 - .16), 0, 1); return mixc(o, hx('#1a0d22'), np.clip(ink * 1.2 + lead, 0, 1)), pop, q['m']
    if kind == 1:                                                                             # two-colour riso print, badly registered
        o = np.ones((H, W, 3), f4) * hx('#fbeccb'); a = dots(1 - ss(l, .05, .95) * 1.05, 11, 15); b = dots(np.clip(1.05 - c[..., 0], 0, 1), 11, 75, off=(16., -9.)); o = o * (1 - a[..., None] * (1 - hx('#ff5a3c'))); o = o * (1 - b[..., None] * (1 - hx('#2b3fb8'))); return mixc(o, hx('#1b1a6a'), np.roll(ink, (-7, 11), (0, 1))), pop, q['m']
    o = np.ones((H, W, 3), f4) * hx('#0b0730') * (1 + .8 * ss(YY, H, 0))[..., None]; g = cv2.GaussianBlur(ink.astype(f4), (0, 0), 7); nl = np.where(hero[..., None] > .4, hx('#ffd23f'), np.where((q['sun'] + q['sky'])[..., None] > .5, hx('#ff4f8a'), hx('#35d6ff'))); e = np.clip(np.abs(cv2.Laplacian(l, cv2.CV_32F, ksize=3)) * 1.6, 0, 1) * q['sun']; o = o + nl * (np.clip(ink + e, 0, 1) * 1.15 + g * 1.0)[..., None]; return np.clip(o, 0, 1), pop, q['m']        # neon outline
def impact(shot, f):
    """two-tone impact frame"""
    c, pop, q = comic(shot, f, kick=1., parts=True); l = (c @ LUM); lit = np.clip(q['sun'] + q['sky'] * .0 + q['shard'], 0, 1); o = np.ones((H, W, 3), f4) * hx('#1a0f4a'); return c, pop, q, o, lit, l
def wipe(c, D, colr, p=46, ang=20):
    """half-tone wipe"""
    d = dots(np.clip(D, 0, 1.25), p, ang, 2.); d = np.maximum(d, ss(D, .92, 1.15)); return mixc(c, colr, d)
PX = {'p1': [(30, 30), (812, 30), (706, 520), (30, 492)], 'p2': [(840, 30), (1890, 30), (1890, 466), (734, 521)], 'p3': [(30, 520), (1150, 549), (1056, 1050), (30, 1050)], 'p4': [(1178, 547), (1890, 494), (1890, 1050), (1083, 1050)]}; PT = {'p1': 144, 'p2': 156, 'p3': 168, 'p4': 180}
PV = {'p1': (.54, 500, 280, 900, 560), 'p2': (.62, 1312, 262, 960, 560), 'p3': (.70, 629, 742, 960, 560), 'p4': (.54, 1490, 780, None, None)}
def rgba(im, al=None):
    al = np.ones((H, W), f4) if al is None else al; return skia.Image.fromarray(np.dstack([np.clip(im * al[..., None], 0, 1) * 255 + .5, al * 255]).astype('u1').copy())
def sketch(n):
    """gold line art of a panel's first frame, shown until its beat arrives"""
    f0 = PT[n] if os.path.exists(f'out/{n}/{PT[n]:04d}.json') else 184; s = 'p3e' if n == 'p3' and os.path.exists('out/p3e/0168.json') else n; p = f'cf/sketch_{s}_{f0}'
    if not os.path.exists(p + '.json'):
        c, _, q = comic(s, f0, kick=1., parts=True); l = cv2.GaussianBlur((c @ LUM).astype(f4), (0, 0), 1.2); ed = cv2.dilate(np.abs(cv2.Laplacian(l, cv2.CV_32F, ksize=3)), np.ones((3, 3), 'u1')); a = np.maximum.reduce([np.clip(np.maximum.reduce([q['lo'], q['li'], q['le']]) * 1.15, 0, 1), np.clip(ed * 3.2 - .16, 0, 1) * q['sun'], hatch(ss(l, .36, .10) * .55, 9, 40) * .42 * (1 - np.clip(q['sky'] + q['sun'], 0, 1))]); u = f'{p}.{os.getpid()}'; cv2.imwrite(u + '.png', (a * 255 + .5).astype('u1')); json.dump(q['m'], open(u + '.json', 'w')); [os.replace(u + x, p + x) for x in ('.png', '.json')]
    if n not in _S: _S[n] = (cv2.imread(p + '.png', 0).astype(f4) / 255, json.load(open(p + '.json')))
    return _S[n]
_S = {}
def rhythm(c, f):
    """the word bounces with the spectrum; when the last panel opens, its letters hop and drop off the page one by one"""
    t = f - 168; X = 452
    for k, ch in enumerate('RHYTHM'):
        p, w, h = fx.textpath(ch, 'jost-900', 238); v = float(BANDS[min(f, 239)][[0, 2, 4, 5, 7, 9][k]]); a = t - k * .45; d = max(0., f - 182.4 - k * .38)
        if a >= 0: c.save(); c.translate(X + w / 2, 1006 - 44 * d + 23 * d * d); c.rotate((-2.4, 3., -1.8, 2.6, -3.2, 2.)[k] * d); c.scale(1, .72 + .60 * v); fx.big(c, ch, 0, -h / 2, 238, 0, a, 0, skew=0, depth=.085); c.restore()
        X += w + 42
def page(f):
    """comic page: one panel per beat"""
    L = fx.Layer(); c = L.c; sm = skia.SamplingOptions(skia.CubicResampler.Mitchell()); g = (f - 144) / 48.; sc = 1 + .030 * g; sx, sy, sr = (0, 0, 0)
    for t0 in PT.values(): a = shake(f, t0, 15, 6); sx, sy, sr = sx + a[0], sy + a[1], sr + a[2]
    c.translate(W / 2 + sx, H / 2 + sy); c.rotate(sr); c.scale(sc, sc); c.translate(-W / 2, -H / 2)
    for n, q in PX.items():
        t = f - PT[n]; path = fx.poly(q); m = np.mean(q, 0)
        if t < 0:
            a, mt = sketch(n); S, px, py, fx_, fy_ = PV[n]; foc = (mt['sun'][0], mt['sun'][1]) if fx_ is None else (fx_, fy_); jx, jy = np.random.default_rng(f // 2 * 5 + len(n)).uniform(-1.3, 1.3, 2); al = .42 + .40 * (1 + t / 36.) + (.18 if t > -3 else 0)
            c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.translate(px + float(jx), py + float(jy)); c.scale(S, S); c.translate(-float(foc[0]), -float(foc[1])); c.drawImage(rgba(np.ones((H, W, 3), f4) * hx('#f0b440'), np.clip(a * (1.75 if n == 'p2' else 1.), 0, 1) * min(al, 1.)), 0, 0, sm); c.restore(); c.drawPath(path, fx.P('#e0a23a', .85, 3)); continue
        im, pop, mt = src(n, f); s = [1.34, 1.10, .975, 1.008, 1.][min(t, 4)]; S, px, py, fx_, fy_ = PV[n]; foc = (mt['sun'][0], mt['sun'][1]) if fx_ is None else (fx_, fy_); fl = (.62, .26, .08)[t] if t < 3 else 0.; im = im + (hx('#fff3c4') - im) * fl
        c.save(); c.translate(float(m[0]), float(m[1])); c.rotate([-3, 1.2, -.4, 0, 0][min(t, 4)]); c.scale(s, s); c.translate(-float(m[0]), -float(m[1])); c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.translate(px, py); c.scale(S, S); c.translate(-float(foc[0]), -float(foc[1])); c.drawImage(rgba(im), 0, 0, sm); c.restore(); c.drawPath(path, fx.P('#f0b63c', 1, 5)); c.drawPath(path, fx.P(fx.INK, 1, 1.5))
        if n == 'p3': c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 300, 1200, 1050)); c.translate(px, py); c.scale(S, S); c.translate(-float(foc[0]), -float(foc[1])); c.drawImage(rgba(im, pop), 0, 0, sm); c.restore()
        if n == 'p1' and t % 12 < 9: cu = mt['cupL']; X, Y = px + (cu[0] - foc[0]) * S, py + (cu[1] - foc[1]) * S; c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); [pulse(L, (X, Y), f, R=58, side=sd) for sd in (0, 180)]; c.restore()
        c.restore()
    fx.box(c, 'FEEL', 200, 122, 96, -5, f - 150, K[f], seed=11); fx.box(c, 'THE', 132, 240, 64, 3, f - 161, K[f], seed=12, style='ink')
    if 168 <= f < 182: rhythm(c, f)
    o = L.over(BLK.copy())
    if f >= 182:                                                                              # the sun panel opens up and becomes the finale
        e = min(1., max(0., (f - 183) / 8.4)) ** 2.1; m4, (i6, _, m6) = src('p4', f)[2], src('s6', 192); k = ez(e * 1.25); o = o * (1 - k) + BLK * k; L = fx.Layer(); c = L.c; T = lambda q: (np.array(q) - (W / 2, H / 2)) * sc + (W / 2 + sx, H / 2 + sy); q = np.array([T(p) for p in PX['p4']]); q = q + (np.array([(-12, 138), (W + 12, 138), (W + 12, H - 138), (-12, H - 138)]) - q) * e; r0 = m4['sunRpx'] * PV['p4'][0] * sc; s0 = T(PV['p4'][1:3]); r = r0 * (m6['sunRpx'] / r0) ** e; sp = s0 + (np.array(m6['sun'][:2]) - s0) * e; path = fx.poly(q); c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True)
        for im, mm, al in ((src('p4', f)[0], m4, 1.), (i6, m6, (.45, .85)[f - 182] if f < 184 else 1.)): z = r / mm['sunRpx']; pt = skia.Paint(AntiAlias=True, Alphaf=al); c.save(); c.translate(*map(float, sp)); c.scale(z, z); c.translate(-mm['sun'][0], -mm['sun'][1]); c.drawImage(rgba(im), 0, 0, sm, pt); c.restore()
        c.restore(); c.drawPath(path, fx.P('#f0b63c', 1 - e, 5)); c.drawPath(path, fx.P(fx.INK, 1 - e, 1.5)); c.translate(W / 2 + sx, H / 2 + sy); c.rotate(sr); c.scale(sc, sc); c.translate(-W / 2, -H / 2); rhythm(c, f); o = L.over(o)
    return o
def final(f):
    k = float(K[f]); L = fx.Layer(); Lb = fx.Layer(); bars = (0, 138, W, H - 138)
    if f < 24:
        c, pop, m = src('s1', f); s = 1 + .010 * k
        if f < 13:                                                                            # ink drawing; the colour floods out of the glasses on the second kick
            ci, _, _ = style('s1', f, 3); R = {9: .075, 10: .135, 11: .24, 12: .60}.get(f, 0.)
            if R: i = load('s1', f)['id'] == 46; y_, x_ = np.nonzero(i); y_, x_ = (y_.min() + y_.max()) / 3, (x_.min() + x_.max()) / 3; r = np.hypot((XX - x_) * .80, YY - y_) / W; D = np.clip((R - r) / .10, 0, 1.25); d = np.maximum(dots(D, 34, 20, 2.), ss(D, .92, 1.15)); c = mixc(ci, c, d); rim = np.exp(-((r - R) / (.012 + .05 * R)) ** 2) * (1 - .5 * pop); c = c + (hx('#ffe08a') - c) * np.clip(rim * .85, 0, 1)[..., None]
            else: c = ci
        c, pop = xf(c, s), xf(pop, s); pulse(Lb, m['cupL'], f, R=95, side=-8); pulse(Lb, m['cupR'], f, R=95, side=188); c = Lb.over(c, 1 - pop); c = window(c, pop, *bars); credit(L, f); gl = {11: .30, 12: 1., 13: .86, 14: .62, 15: .40, 16: .20}.get(f, 0.)
        if gl: x_, y_ = lens(f); x_, y_ = x_ + 62, y_ - 46; R_ = 190 * gl; L.c.drawCircle(x_, y_, R_ * .42, fx.P('#fff3c4', .35)); q_ = fx.star(x_, y_, R_ * .10, R_, 4, 1, .10 * (f - 12), 0.); L.c.drawPath(q_, fx.P(fx.INK, .9, 7)); L.c.drawPath(q_, fx.P('#fffbe6'))
        c = L.over(c)
    elif f < 48:
        if f >= 42: c, pop, m = style('s2', f, (f - 42) // 2); s = 1.03 + .03 * ((f - 42) // 2); rr = (-1.5, 1.2, -1.)[(f - 42) // 2]; c, pop = xf(c, s, rot=rr), xf(pop, s, rot=rr)
        else: c, pop, m = src('s2', f); c = flare(c, pop, m['sun'][0], horizon('s2', f, m['sun'][0]), .30 + .40 * k); s = 1 + .008 * k; c, pop = xf(c, s), xf(pop, s)
        c = window(c, pop, *bars); credit(L, f); c = L.over(c)
        if f < 26: c = wipe(c, np.full((H, W), (.62, .22)[f - 24], f4), hx('#ffc64c'))
    elif f < 72:
        c, pop, m = src('s3a', f); s = 1 + .010 * k; t = (f - 48) % 6; foot = m['footL'] if ((f - 48) // 6) % 2 == 0 else m['footR']; j = (f - 48) // 6
        if t < 4 and foot[2] > 0: fx.burst(Lb.c, foot[0] + 20 - t * 26, foot[1] + 34, (105, 150, 128, 84)[t], 60 + j, .3 * j, .46, 13); fx.ticks(Lb.c, foot[0] - 30 - t * 24, foot[1] + 30, 130 + 22 * t, 190 + 34 * t, math.pi * 1.02, math.pi * 1.42, 4, fx.INK, 8, j)
        Lc = fx.Layer(); fx.speed(Lc.c, math.radians(-1.5), 26, 400 + f // 2, '#fff0bf', .55, (300, 1000), (1.2, 5), (150, 640)); c, _ = under(Lc, c, pop); c, pop = under(Lb, c, pop, 1.); c, pop = xf(c, s), xf(pop, s); c = window(c, pop, *bars); fx.box(L.c, 'CATCH', 306, 262, 118, -6, f - 56, k, seed=1); fx.box(L.c, 'LAST', 440, 430, 114, -3, f - 70, k, seed=3, style='red'); fx.box(L.c, 'THE', 158, 436, 68, 3, f - 67, k, seed=2, style='ink'); c = L.over(c)
        if f < 50: c = xf(c, 1.05 - .025 * (f - 48), rot=.8)
    elif f < 84:
        c, pop, m = src('s3b', f); a = shake(f, 72, 30, 9); t = f - 72; ft = m['footL']
        if t < 6: Lc = fx.Layer(); fx.focus(Lc.c, ft[0] + 40, ft[1] + 60, 46, 90 + t // 2, 300 + 60 * t, '#fff0c0', .85 * (1 - t / 7.)); c, _ = under(Lc, c, pop); fx.burst(Lb.c, ft[0] + 60, ft[1] + 90, (300, 440, 400, 330, 250, 160)[t], 81, .1 * t, .52, 18)
        c, pop = under(Lb, c, pop, 1.); c, pop = xf(c, 1.03, *a), xf(pop, 1.03, *a); c = window(c, pop, *bars); fx.box(L.c, 'CATCH', 306, 262, 118, -6, 9, k, seed=1); fx.box(L.c, 'LAST', 440, 430, 114, -3, f - 70, k, seed=3, style='red'); fx.box(L.c, 'THE', 158, 436, 68, 3, f - 67, k, seed=2, style='ink'); c = L.over(c)
        if t < 2: l = (c @ LUM)[..., None]; c = np.where(t == 0, 1 - np.clip(l * 1.5, 0, 1) * (1 - hx('#1a0f4a')) * .98, c * .55 + .45 * hx('#ffdf8a')).astype(f4) if t == 0 else np.clip(c * 1.15 + .10, 0, 1)
    elif f < 96:
        c, pop, m = src('s3c', f); t = f - 84; h = m['chest']; fx.focus(Lb.c, h[0], h[1], 54, 120 + f // 2, 520, '#ffe9b0', .55); Lc = fx.Layer(); c, _ = under(Lb, c, pop); fx.big(Lc.c, 'LIGHT', 950, 650 - 5 * t, 484 + 4 * t, -5, t, k, depth=.10); c, pop = under(Lc, c, pop, 1.); s = 1 + .012 * k; c, pop = xf(c, s), xf(pop, s); c = window(c, pop, *bars)
        if f >= 94: c = wipe(c, np.full((H, W), (.25, .70)[f - 94], f4), hx('#ffc64c'))
    elif f < 120:
        c, pop, m = src('s4a', f); c = flare(c, pop, m['sun'][0], horizon('s4a', f, m['sun'][0]), .34 + .44 * k, L=460.); t = f - 96; fx.speed(Lb.c, math.radians(88), 0, 1); h = m['chest']; fx.focus(Lb.c, m['sun'][0], m['sun'][1], 40, 150 + f // 2, 760, '#fff0c0', .50 * max(.35, 1 - t / 14.)); c = Lb.over(c, 1 - pop); s = 1 + .012 * k + .10 * (1 - eo(t / 5.)); c, pop = xf(c, s), xf(pop, s); c = window(c, pop, *bars); fx.box(L.c, 'CATCH', 330, 288, 122, -6, f - 104, k, seed=21); fx.box(L.c, 'THE', 190, 452, 72, 3, f - 114, k, seed=22, style='ink'); c = L.over(c)
        if f < 98: c = wipe(c, np.full((H, W), (.66, .24)[t], f4), hx('#ffc64c'))
    elif f < 144:
        t = f - 120; tt = f - 132; c, pop, m = src('s4b', f); hd = m['handL']; cx, cy = hd[0], hd[1] + 40
        if tt < 0: Lk = fx.Layer(); knuckles(Lk, f); c = Lk.over(c, pop)
        if tt >= 0: fx.focus(Lb.c, cx, cy, 64, 170 + f // 2, 330 + 26 * tt, '#fff4cc', .85 * max(.45, 1 - tt / 10.), .022)
        a = shake(f, 132, 26, 9); c = Lb.over(c, 1 - pop); c, pop = xf(c, 1.02 + .012 * k, *a), xf(pop, 1.02 + .012 * k, *a)
        if 0 <= tt < 2: _, p2, q, o, lit, l = impact('s4b', f); o = np.ones((H, W, 3), f4) * (hx('#fff3c4') if tt == 0 else hx('#ff7a1e')); F = fx.Layer(); fx.focus(F.c, cx, cy, 90, 5 + tt, 260, '#1a0b3a' if tt == 0 else '#ffd23f', 1., .03, .5); o = F.over(o); hv = q['hero'][..., None]; hc = hx('#140826') * (1 - .0) + 0 * o; o = o * (1 - hv) + (hc + (hx('#ffb52e') - hc) * (ss(l, .30, .62) * .95)[..., None]) * hv; c, pop = xf(o, 1.05, *a), xf(p2, 1.05, *a)
        c = window(c, pop, *bars); sz = 224; g_, h_ = fx.textpath('GOLDEN', 'jost-900', sz, sz * .01)[1], fx.textpath('HOUR', 'jost-900', sz, sz * .01)[1]; gp = 74; X0 = W / 2 - (g_ + gp + h_) / 2; fx.big(L.c, 'GOLDEN', X0 + g_ / 2 - 10, 886, sz, -2.5, t, k, depth=.10); fx.big(L.c, 'HOUR', X0 + g_ + gp + h_ / 2 - 10, 862, sz, -2.5, tt, k, depth=.10); c = L.over(c)
        if f >= 139: g = (f - 138) / 5.; r = np.hypot(XX - cx, YY - cy) / W; c = wipe(c, 1.9 * ei(g, 1.5) - r * 1.1, hx('#ffc64c'), 40)
    elif f < 192:
        c = page(f)
        if f < 147: c = wipe(c, np.full((H, W), (.80, .38, .12)[f - 144], f4), hx('#ffc64c'), 40)
    else:
        c, pop, m = src('s6', f); c = flare(c, pop, m['sun'][0], horizon('s6', f, m['sun'][0]), .38 + .42 * float(K[f])); t = f - 192; g = ez((f - 206) / 11.); x0, y0, y1 = 118 * g, 138 - 22 * g, H - 138 + 8 * g; fl = (.26, .13, .05)[t] if t < 3 else 0.; c = c + (hx('#fff0b8') - c) * fl; c = window(c, pop, x0, y0, W - x0, y1, 1.); sc = m['sun']; lc = L.c
        TX = lambda q: fx.textpath(q, 'jost-800', 54, 12); gp = 46; wF, wT, wQ, wP = (TX(q)[1] for q in ('FEEL', 'THE', 'QUIET', 'POWER')); hx_ = m['chest'][0]; xl, xr = min(hx_ - 150, 830), max(hx_ + 150, 1090)
        for wd, f0, x in (('THE', 208, xl - wT / 2), ('FEEL', 198, xl - wT - gp - wF / 2), ('QUIET', 216, xr + wQ / 2), ('POWER', 228, xr + wQ + gp + wP / 2)):
            a = ez((f - f0 + 1) / 4.)
            if a > 0: p = TX(wd)[0]; lc.save(); lc.translate(x, 806 + 12 * (1 - a)); lc.drawPath(p, fx.P('#2a0f3a', .42 * a, 13, 'round')); lc.save(); lc.translate(2.5, 3.5); lc.drawPath(p, fx.P(fx.INK, .8 * a, 4, 'round')); lc.restore(); lc.drawPath(p, fx.P('#fff0cc', a)); lc.restore()
        if f >= 219: rv = ez((f - 219) / 14.); fx.wave(lc, sc[0] + 27, W - x0 + 2, sc[1] + 3, (.55 + .45 * rv) * (1 + .22 * k), rv, w=9., amp=.47)
        c = L.over(c, 1 - pop * .0); L2 = fx.Layer()
        if f >= 216: fx.big(L2.c, 'GOLDEN HOUR', 960, 106, 204, 0, f - 216, 0, 'jost-800', depth=.0, cs=('#ffe08a', '#f5bc3e', '#e79a2a'), side='#120a1c', skew=0, track=.022, out=.135)
        if f >= 220: a = f - 220; p, w_, h_ = fx.textpath('OMAR', 'jost-900', 60, 3); L2.c.save(); L2.c.translate(W - x0 - 24 - w_ / 2, 262); sq = fx.POP[min(a, 4)]; L2.c.scale(sq, sq); L2.c.drawPath(p, fx.P('#1a0f16')); L2.c.restore()
        if f >= 222: a = ez((f - 222) / 5.); p, w_, h_ = fx.textpath('POP HOUSE ANTHEM', 'jost-800', 46, 5); L2.c.save(); L2.c.translate(960, H - 62); L2.c.drawPath(p, fx.P('#e8b33a', a)); L2.c.restore()
        c = L2.over(c)
    return grade(c, f)
if __name__ == '__main__':
    import time; out = sys.argv[1]; os.makedirs(out, exist_ok=True); a = sys.argv[2]; fs = range(*map(int, a.split(':'))) if ':' in a else [int(q) for q in a.split(',')]
    for f in fs:
        if len(sys.argv) > 3 and os.path.exists(f'{out}/{f:04d}.png'): continue
        t = time.time(); save(f'{out}/{f:04d}.png', final(f)); print(f, round(time.time() - t, 1), flush=True)

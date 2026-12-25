"""2D graphics layer (skia): lettering, caption boxes, bursts, speed lines, paper"""
import skia, numpy as np, math, cv2
W, H = 1920, 1080; INK = '#120a1c'; TF = {}
def col(h, a=1.): h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * a))
def face(n): return TF.setdefault(n, skia.Typeface.MakeFromFile(f'fonts/{n}.ttf'))
def P(c='#000000', a=1., w=0, join='miter'): 
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin({'miter': skia.Paint.kMiter_Join, 'round': skia.Paint.kRound_Join}[join]); p.setStrokeCap(skia.Paint.kRound_Cap)
    return p
def grad(p0, p1, cs, ps=None): p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], [col(c) for c in cs], ps)); return p
class Layer:
    def __init__(s, w=W, h=H): s.a = np.zeros((h, w, 4), 'u1'); s.s = skia.Surface(s.a, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType); s.c = s.s.getCanvas()
    def over(s, img, mask=None, alpha=1.):
        """composite on float rgb image; mask limits where it shows"""
        s.s.flushAndSubmit(); b = s.a.astype('f4') / 255; al = b[..., 3:] * alpha
        if mask is not None: al = al * mask[..., None]; rgb = b[..., :3] * (alpha * mask[..., None])
        else: rgb = b[..., :3] * alpha
        return img * (1 - al) + rgb
def poly(pts, close=True): p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in pts], close); return p
def textpath(txt, font, size, track=0.):
    f = skia.Font(face(font), size); f.setSubpixel(True); g = f.textToGlyphs(txt); w = f.getWidths(g); x = 0.; p = skia.Path()
    for k, (gi, wi) in enumerate(zip(g, w)):
        q = f.getPath(gi)
        if q is not None: p.addPath(q, x, 0.)
        x += wi + track
    p = skia.Simplify(p); b = p.computeTightBounds(); p.offset(-b.centerX(), -b.centerY()); return p, b.width(), b.height()
def dotfill(c, clip, bounds, colr, p=9, ang=20, grow=(.05, .6), a=1., axis='y'):
    """half-tone gradient inside a path"""
    c.save(); c.clipPath(clip, skia.ClipOp.kIntersect, True); x0, y0, x1, y1 = bounds; n = int(math.hypot(x1 - x0, y1 - y0) / p) + 2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); pt = P(colr, a)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            u, v = i * p, j * p; x, y = cx + u * ca - v * sa, cy + u * sa + v * ca
            if x0 - p < x < x1 + p and y0 - p < y < y1 + p: t = (y - y0) / (y1 - y0) if axis == 'y' else (x - x0) / (x1 - x0); r = p * math.sqrt(max(0, grow[0] + (grow[1] - grow[0]) * min(max(t, 0), 1)) / math.pi); c.drawCircle(x, y, r, pt)
    c.restore()
def spring(t):
    """0 -> 1 with one soft overshoot; smooth at every frame, no jump"""
    return 0. if t <= 0 else 1 - math.exp(-t * .52) * (math.cos(t * .62) + .30 * math.sin(t * .62))
def pose(c, x, y, rot, t, kick=0., scale=1.):
    q = spring(t + 3.); s = max(q, 1e-3) * scale * (1 + .022 * kick); c.translate(x, y); c.rotate(rot - 10 * (1 - q)); c.scale(s, s)
def box(c, txt, x, y, size, rot, t, kick=0., font='jost-900', seed=0, style='gold', pad=(.42, .30)):
    """hand-cut caption box"""
    if t <= -3: return
    r = np.random.default_rng(seed + 7); p, w, h = textpath(txt, font, size, size * .012); hw, hh = w / 2 + size * pad[0], h / 2 + size * pad[1]; j = lambda: r.uniform(-1, 1, 2) * size * .085; Q = [np.array(q) + j() for q in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]; bx = poly(Q); c.save(); pose(c, x, y, rot, t, kick); lw = max(4., size * .055); sh = size * .11
    c.save(); c.translate(sh, sh * 1.05); c.drawPath(bx, P(INK)); c.restore(); g = {'gold': ('#ffe08a', '#f7b02c', '#ee7a22'), 'red': ('#f2643a', '#d8402a', '#a92a2c'), 'cream': ('#fffaf0', '#f8e9c6', '#f0cf92'), 'ink': ('#241634', '#150c22', '#0d0716')}[style]; c.drawPath(bx, grad((0, -hh), (0, hh), g)); dotfill(c, bx, (-hw, -hh, hw, hh), {'gold': '#e2561c', 'red': '#7d1c2c', 'cream': '#f0a24a', 'ink': '#3f2a86'}[style], max(6, size * .10), 22, (0., .42), .85); c.drawPath(bx, P(INK, 1, lw)); tc = INK if style in ('gold', 'cream') else '#ffe6a8'
    if style in ('red', 'ink'): c.save(); c.translate(size * .035, size * .035); c.drawPath(p, P('#07040c')); c.restore()
    else: c.save(); c.translate(-size * .022, 0); c.drawPath(p, P('#d8402a', .85)); c.restore()
    c.drawPath(p, P(tc)); c.restore()
def big(c, txt, x, y, size, rot, t, kick=0., font='jost-900', depth=.13, dirn=(1, 1), cs=('#fff3c0', '#ffc63a', '#f07a1e'), side='#a92a1c', skew=-.10, track=.01, out=.085):
    """display lettering: gold, inked, extruded"""
    if t <= -3: return
    p, w, h = textpath(txt, font, size, size * track); c.save(); pose(c, x, y, rot, t, kick); c.skew(skew, 0); n = max(2, int(size * depth)); e = size * out
    for k in (n + e * .55, ): 
        for q in np.linspace(k, 0, 10): c.save(); c.translate(q * dirn[0], q * dirn[1]); c.drawPath(p, P(INK, 1, e * 1.9, 'round')); c.restore()
    for q in range(n, 0, -1): c.save(); c.translate(q * dirn[0], q * dirn[1]); c.drawPath(p, P(side)); c.restore()
    c.drawPath(p, P(INK, 1, e, 'round')); c.drawPath(p, grad((0, -h / 2), (0, h / 2), cs, [0, .52, 1.])); dotfill(c, p, (-w / 2, -h / 2, w / 2, h / 2), '#e0481c', max(5, size * .058), 22, (-.05, .50), .8); c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); c.translate(-size * .014, -size * .02); c.drawPath(p, P('#fffbe6', .75, size * .018)); c.restore(); c.restore()
def star(cx, cy, r0, r1, n, seed, rot=0., jit=.35):
    r = np.random.default_rng(seed); q = []
    for k in range(n): a = rot + 2 * math.pi * k / n + r.uniform(-.25, .25) * math.pi / n; R = r1 * (1 + r.uniform(-jit, jit)); q.append((cx + R * math.cos(a), cy + R * math.sin(a))); a += math.pi / n; q.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a)))
    return poly(q)
def burst(c, cx, cy, R, seed, rot=0., sq=1., n=16):
    """impact star, squashed vertically by sq"""
    c.save(); c.translate(cx, cy); c.scale(1, sq); a = star(0, 0, R * .52, R, n, seed, rot); b = star(0, 0, R * .36, R * .74, n, seed + 1, rot + .1); d = star(0, 0, R * .20, R * .44, n, seed + 2, rot); c.drawPath(a, P('#ef5a1e')); c.drawPath(a, P(INK, 1, 7)); c.drawPath(b, P('#ffc02e')); c.drawPath(b, P(INK, .9, 3.5)); c.drawPath(d, P('#fff7d6')); c.restore()
def speed(c, ang, n, seed, colr='#fff2c4', a=.8, L=(260, 900), wd=(1.5, 7), y=(0, H), x=(-200, W + 200)):
    """parallel tapered streaks"""
    r = np.random.default_rng(seed); u = np.array([math.cos(ang), math.sin(ang)]); nn = np.array([-u[1], u[0]])
    for _ in range(n): p = np.array([r.uniform(*x), r.uniform(*y)]); l = r.uniform(*L); w = r.uniform(*wd) * r.uniform(.4, 1); c.drawPath(poly([p, p + u * l * .4 + nn * w, p + u * l, p + u * l * .4 - nn * w]), P(colr, a * r.uniform(.45, 1)))
def focus(c, cx, cy, n, seed, r0=420, colr='#fff4cc', a=.9, wd=.018, jit=.35):
    """manga focus lines pointing at a centre"""
    r = np.random.default_rng(seed)
    for k in range(n): t = 2 * math.pi * (k + r.uniform(-.5, .5)) / n; R = r0 * (1 + r.uniform(-jit * .4, jit)); w = wd * r.uniform(.25, 1.); q = lambda R_, a_: (cx + R_ * math.cos(a_), cy + R_ * math.sin(a_)); c.drawPath(poly([q(R, t), q(2400, t - w), q(2400, t + w)]), P(colr, a * r.uniform(.5, 1)))
def ticks(c, cx, cy, r0, r1, a0, a1, n, colr=INK, w=6, seed=0):
    r = np.random.default_rng(seed)
    for k in range(n): t = a0 + (a1 - a0) * (k + .5) / n + r.uniform(-.06, .06); l = r.uniform(.75, 1.15); u = np.array([math.cos(t), math.sin(t)]); p, q = np.array([cx, cy]) + u * r0, np.array([cx, cy]) + u * (r0 + (r1 - r0) * l); nn = np.array([-u[1], u[0]]) * w / 2; c.drawPath(poly([p - nn * .3, q - nn, q + nn, p + nn * .3]), P(colr))
def arcs(c, cx, cy, r, a0, a1, w, colr, a=1., wob=0, seed=0):
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), a0, a1 - a0); c.drawPath(p, P(colr, a, w))
def krackle(c, cx, cy, R, n, seed, colr=INK, a=1.):
    """Kirby-style energy dots"""
    r = np.random.default_rng(seed)
    for _ in range(n): t = r.uniform(0, 2 * math.pi); d = R * (.7 + .6 * r.random() ** 1.5); c.drawCircle(cx + d * math.cos(t), cy + d * math.sin(t), R * .07 * r.uniform(.25, 1.2) ** 1.2, P(colr, a))
def paper(seed=5):
    """worn black paper, like the border of the cover"""
    r = np.random.default_rng(seed); g = cv2.GaussianBlur(r.random((H, W)).astype('f4'), (0, 0), .8); g = (g - g.mean()) / g.std(); b = cv2.resize(r.random((14, 24)).astype('f4'), (W, H), interpolation=cv2.INTER_CUBIC); a = .058 + g * .0085 + (b - .5) * .018; L = Layer(); 
    for _ in range(30): p = r.uniform((0, 0), (W, H)); t = r.uniform(0, 6.28); l = r.uniform(15, 90); q = skia.Path(); q.moveTo(*map(float, p)); q.quadTo(*map(float, p + np.array([math.cos(t), math.sin(t)]) * l * .5 + r.normal(0, 7, 2)), *map(float, p + np.array([math.cos(t), math.sin(t)]) * l)); L.c.drawPath(q, P('#cfc3b4', r.uniform(.10, .34), r.uniform(.8, 1.5)))
    for _ in range(520): L.c.drawCircle(*map(float, r.uniform((0, 0), (W, H))), float(r.uniform(.5, 1.5)), P('#e6dccb', r.uniform(.10, .50)))
    return np.clip(L.over(np.stack([a * 1.02, a * .97, a * 1.0], -1).astype('f4')), 0, 1).astype('f4')
WAVE = np.array([(20, 548), (330, 548), (360, 508), (388, 558), (416, 492), (452, 630), (497, 400), (550, 740), (598, 355), (645, 838), (708, 70), (780, 888), (843, 305), (912, 940), (968, 185), (1013, 808), (1054, 420), (1100, 668), (1150, 492), (1208, 626), (1255, 515), (1285, 548), (1303, 553)], float)
def wave(c, x0, x1, yc, grow=1., reveal=1., colr=INK, w=9., amp=1.):
    """the waveform drawn on the cover, traced point for point"""
    k = (x1 - x0) / (1435 - 20); X = lambda x: x0 + (x - 20) * k; Y = lambda y: yc + (y - 548) * k * amp * grow; c.save(); c.clipRect(skia.Rect.MakeLTRB(x0 - 20, 0, x0 + (x1 - x0) * reveal, H)); p = poly([(X(a), Y(b)) for a, b in WAVE], False); q = P(colr, 1, w); q.setStrokeMiter(8); q.setStrokeCap(skia.Paint.kButt_Cap); c.drawPath(p, q); c.drawPath(poly([(X(1303), Y(553)), (X(1334), Y(478)), (X(1365), Y(553)), (X(1334), Y(636))]), q); c.drawPath(poly([(X(1365), Y(553)), (X(1437), Y(553))], False), q); c.restore()
if __name__ == '__main__':
    L = Layer(); img = np.ones((H, W, 3), 'f4') * np.array([.95, .5, .2], 'f4'); c = L.c; burst(c, 1500, 780, 230, 3, sq=.6); box(c, 'CATCH', 330, 170, 120, -6, 9, seed=1); box(c, 'THE', 610, 200, 74, 4, 9, seed=2, style='ink'); box(c, 'LAST', 860, 160, 110, -3, 9, seed=3, style='red'); big(c, 'LIGHT', 480, 480, 260, -5, 9); big(c, 'GOLDEN', 1300, 420, 230, 4, 9); focus(c, 960, 540, 60, 2, 700); ticks(c, 1500, 780, 240, 330, 3.4, 6, 7); krackle(c, 200, 850, 120, 26, 4); box(c, 'RHYTHM', 700, 860, 150, -4, 9, seed=5, style='cream'); wave(c, 1100, 1880, 640); img = L.over(img);  pp = paper(); img[:90] = pp[:90]; img[-90:] = pp[-90:]; cv2.imwrite('tt/fx.png', (np.clip(img[..., ::-1], 0, 1) * 255).astype('u1'))

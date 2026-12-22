"""Set dressing: tiled terraces, string lights, laundry, planters, antennas"""
from world import *
def seg(b, p, q, w, m): p, q = np.array(p, float), np.array(q, float); u = q - p; L = np.linalg.norm(u); u /= L; n = np.cross(u, [0, 0, 1.]); n = n / (np.linalg.norm(n) + 1e-9) if np.linalg.norm(n) > 1e-6 else np.array([1., 0, 0]); b.box((p + q) / 2, (L, w, w), m, ax=np.stack([u, n, np.cross(u, n)], 1))
def lights(b, p, q, n=12, sag=.7, r=.075):
    p, q = np.array(p, float), np.array(q, float); P = [p + (q - p) * t - np.array([0, 0, sag * 4 * t * (1 - t)]) for t in np.linspace(0, 1, n + 1)]
    for a, c in zip(P, P[1:]): seg(b, a, c, .022, 'trim')
    for a in P[1:-1]: b.box(a - [0, 0, .12], (r * 1.5, r * 1.5, r * 2.2), 'bulb'); b.box(a - [0, 0, .03], (.05, .05, .07), 'trim')
def laundry(b, p, q, rng, n=5, sag=.25):
    p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); nn = np.cross(u, [0, 0, 1.]); seg(b, p, q, .02, 'trim')
    for i in range(n):
        t = (i + .5 + rng.uniform(-.12, .12)) / n; w, h = np.linalg.norm(q - p) / n * rng.uniform(.55, .82), rng.uniform(.7, 1.25); c = p + (q - p) * t; r = rng.uniform(0, .999); ks = 6; pr = rng.uniform(0, 6)
        X = [(k / ks - .5) * w for k in range(ks + 1)]; T = [c + u * x + nn * .02 for x in X]; Bt = [c + u * x * 1.04 + nn * (.10 * math.sin(k * 1.5 + pr)) - np.array([0, 0, h]) for k, x in enumerate(X)]
        for k in range(ks): b.face([Bt[k], Bt[k + 1], T[k + 1], T[k]], 'cloth', r)
def bush(b, c, R, rng, n=26):
    c = np.array(c, float)
    for _ in range(n): d = nrm(rng.normal(size=3) * [1, 1, .9] + [0, 0, .45]); s_ = nrm(np.cross(d, rng.normal(size=3))); t = np.cross(d, s_); L = R * rng.uniform(.8, 1.35); w = R * .26; b.face([c + d * R * .15, c + d * L * .6 + s_ * w, c + d * L, c + d * L * .6 - s_ * w], 'leaf', rng.uniform(0, .999)); 
def planter(b, c, rng, s=1.): c = np.array(c, float); b.box(c + [0, 0, .17 * s], (.42 * s, .42 * s, .34 * s), 'pot'); b.box(c + [0, 0, .34 * s], (.50 * s, .50 * s, .08 * s), 'pot'); bush(b, c + [0, 0, .42 * s], .42 * s, rng)
def antenna(b, c, h=2.2): c = np.array(c, float); b.box(c + [0, 0, h / 2], (.05, .05, h), 'trim'); [b.box(c + [0, 0, h - .16 - .22 * k], (.9 - .16 * k, .035, .035), 'trim') for k in range(4)]
def chimney(b, c, h=1.6, w=.62): c = np.array(c, float); b.box(c + [0, 0, h / 2], (w, w, h), 'wallB', 'trim'); b.box(c + [0, 0, h], (w + .24, w + .24, .14), 'trim'); b.box(c + [0, 0, h + .22], (w * .45, w * .45, .34), 'roofA')
def terrace(b, x0, x1, y0, y1, z, rng, tile=.95, win=True, lip=.10, H=16.):
    """block with tiled floor at height z"""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0; b.box((cx, cy, z - .10 - H / 2), (w, d, H), 'wallA', 'trim'); b.box((cx, cy, z - .13), (w + .36, d + .36, .20), 'trim', 'trim'); nx, ny = max(1, round(w / tile)), max(1, round(d / tile)); sx, sy = w / nx, d / ny
    xs = [x0 + (i + (0 if i in (0, nx) else rng.uniform(-.16, .16))) * sx for i in range(nx + 1)]
    for i in range(nx):
        ys = [y0 + (j + (0 if j in (0, ny) else rng.uniform(-.2, .2))) * sy for j in range(ny + 1)]
        for j in range(ny):
            g = .016; h = rng.uniform(-.012, .012); a0, a1, c0, c1 = xs[i] + g, xs[i + 1] - g, ys[j] + g, ys[j + 1] - g; r = rng.uniform(0, .999)
            if rng.uniform() < .30: r2 = rng.uniform(0, .999); Z = z + h; b.face([(a0, c0, Z), (a1, c0, Z), (a1, c1, Z)], 'tile', r); b.face([(a0, c0, Z), (a1, c1, Z), (a0, c1, Z)], 'tile', r2)
            else: b.box(((a0 + a1) / 2, (c0 + c1) / 2, z - .05 + h), (a1 - a0, c1 - c0, .10), 'tile', r=r)
    if lip: [b.box((cx, y, z + lip / 2), (w + .3, .26, lip + .06), 'cream', 'roofA') for y in (y0, y1)]; [b.box((x, cy, z + lip / 2), (.26, d + .3, lip + .06), 'cream', 'roofA') for x in (x0, x1)]
    if win:
        for yy, sg in ((y0, -1), (y1, 1)):
            for i in range(max(2, int(w / 2.4))): xx = x0 + w * (i + .5) / max(2, int(w / 2.4)); b.box((xx, yy + sg * .03, z - 2.2), (1.15, .12, 1.65), 'cream'); b.box((xx, yy + sg * .08, z - 2.2), (.92, .10, 1.42), 'lit' if rng.uniform() < .55 else 'pane'); b.box((xx, yy + sg * .12, z - 2.2), (.06, .06, 1.42), 'trim')

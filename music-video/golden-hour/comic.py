"""Comic-book finish: turns one rendered 3D frame (beauty + depth/normal/id) into an inked, half-toned, misprinted panel."""
import numpy as np, cv2, json, zlib, os, sys, math, OpenEXR
cv2.setNumThreads(1); W, H, DW, DH = 1920, 1080, 2880, 1620; f4 = np.float32
hx = lambda h: np.array([int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)], f4)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mixc = lambda c, col, a: c + (col - c) * (a[..., None] if np.ndim(a) == 2 else a)
YY, XX = np.mgrid[0:H, 0:W].astype(f4); LUM = np.array([.2126, .7152, .0722], f4)
def noise(shape, cell, seed, oct_=1):
    r = np.random.default_rng(seed); o = np.zeros(shape, f4); a = 1.; s = 0.
    for k in range(oct_): c = max(1.5, cell / 2 ** k); g = r.random((int(shape[0] / c) + 3, int(shape[1] / c) + 3)).astype(f4); o += a * cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); s += a; a *= .5
    return o / s
PAPER = noise((H, W), 3, 1, 1) * .5 + noise((H, W), 1.6, 2) * .5; BRUSH = cv2.resize(noise((H * 2, W // 5), 7, 3, 3), (W, H), interpolation=cv2.INTER_CUBIC); BRUSH2 = noise((H, W), 60, 4, 4); BOIL = [(noise((H, W), 34, 10 + i) - .5, noise((H, W), 34, 20 + i) - .5) for i in range(4)]; WOB = noise((H, W), 90, 31, 2) - .5
def load(shot, f):
    d = f'out/{shot}/{f:04d}'; ch = {}
    if not os.path.exists(d + '.json'): d = f'old/kf/{shot}/{f:04d}'
    for p in OpenEXR.File(d + '_b.exr').parts: ch.update({k.split('ViewLayer.')[-1]: v.pixels for k, v in p.channels.items()})
    g = {}; b = open(d + '_d.bin', 'rb').read(); o = 0; out = []
    for dt, sh in (('f4', (DH, DW)), ('i1', (DH, DW, 3)), ('u2', (DH, DW))): n = int.from_bytes(b[o:o + 8], 'little'); out.append(np.frombuffer(zlib.decompress(b[o + 8:o + 8 + n]), dt).reshape(sh)); o += 8 + n
    if shot == 's4b' and (out[2] == 15).any():                                             # rib cuff pokes through the wrist: paint it out
        from scipy.ndimage import distance_transform_edt as edt; out = [x.copy() for x in out]; mk = cv2.dilate((out[2] == 15).astype('u1'), np.ones((9, 9), 'u1')) > 0; y0, y1, x0, x1 = (lambda y, x: (max(0, y.min() - 60), y.max() + 60, max(0, x.min() - 60), x.max() + 60))(*np.nonzero(mk)); sl = (slice(y0, y1), slice(x0, x1)); ok = (out[2][sl] == 10) & ~mk[sl]; ix = edt(~ok, return_indices=True)[1]; M_ = mk[sl]
        for x in out: v = x[sl]; v[M_] = v[ix[0], ix[1]][M_]
        for k_ in ('Combined', 'Diffuse Color'):
            v = ch[k_].astype(f4).copy(); h_, w_ = v.shape[:2]; sy_, sx_ = h_ / DH, w_ / DW; m2 = cv2.dilate(cv2.resize(mk.astype('u1'), (w_, h_), interpolation=cv2.INTER_AREA), np.ones((5, 5), 'u1')) > 0; o2 = cv2.resize((g_id := (out[2] == 10)).astype('u1'), (w_, h_), interpolation=cv2.INTER_NEAREST) > 0; a_ = (slice(int(y0 * sy_), int(y1 * sy_)), slice(int(x0 * sx_), int(x1 * sx_))); j = edt(~(o2[a_] & ~m2[a_]), return_indices=True)[1]; q_ = v[a_]; f_ = cv2.GaussianBlur(q_[j[0], j[1]], (0, 0), 3); q_[m2[a_]] = f_[m2[a_]]; ch[k_] = v
    up = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC); x_ = np.clip(ch['Combined'][..., :3].astype(f4), 0, 60); y_ = np.clip(up(np.sqrt(x_ / (1 + x_))), 0, .992) ** 2; g['rgb'] = y_ / (1 - y_); g['alb'] = np.clip(up(ch['Diffuse Color'].astype(f4)), 0, 1); g['iz'], g['n'], g['id'] = out; g['m'] = json.load(open(d + '.json')); return g
hero_ = lambda i: (i >= 10) & (i <= 60)
def disk(r): k = int(math.ceil(r)) * 2 + 1; y, x = np.mgrid[:k, :k] - k // 2; return (np.hypot(x, y) <= r + .25).astype('u1')
def lines(g, wt=1., far=1.):
    """anti-aliased ink: returns (outline alpha, inner alpha) at 1080p"""
    iz, n, i = g['iz'], g['n'], g['id']; h = hero_(i); n = n.astype(f4) / 127; sky, sea, sun, shard = i == 0, i == 232, i == 240, (i == 242) | (i == 241) | (i == 243); E = lambda a: np.zeros((DH, DW), bool)
    def nb(fn):
        o = E(0); a = fn(slice(None), slice(None, -1), slice(None), slice(1, None)); o[:, :-1] |= a; a = fn(slice(None, -1), slice(None), slice(1, None), slice(None)); o[:-1] |= a; return o
    idc = nb(lambda a, b, c, d: i[a, b] != i[c, d]); hb = nb(lambda a, b, c, d: h[a, b] != h[c, d]); zmax = np.maximum(iz, 1e-6)
    lap = np.zeros_like(iz); lap[:, 1:-1] = np.abs(iz[:, 2:] - 2 * iz[:, 1:-1] + iz[:, :-2]) / zmax[:, 1:-1]; q = np.abs(iz[2:] - 2 * iz[1:-1] + iz[:-2]) / zmax[1:-1]; lap[1:-1] = np.maximum(lap[1:-1], q)
    dot = lambda a, b, c, d: np.einsum('ijk,ijk->ij', n[a, b], n[c, d]); cr = lambda th: nb(lambda a, b, c, d: dot(a, b, c, d) < math.cos(math.radians(th))); c1 = cr(24); skip = sea | sun | shard | sky; hair = i == 60; env = ~h & ~skip; near = iz > 1 / 14.; mid = iz > 1 / 60.
    hid, hz, hc = h & idc & ~hb, h & (lap > .012) & ~hb, h & c1 & ~hair; hrc = hair & (lap > .006); ez = env & (lap > .05); eid = (idc & ~hb & ~shard & ~(sea & nb(lambda a, b, c, d: sky[a, b] | sky[c, d] | sun[a, b] | sun[c, d]))) & (env | nb(lambda a, b, c, d: env[a, b] | env[c, d])); ec = env & c1
    D = lambda m, r: cv2.dilate(m.astype('u1'), disk(r * wt)).astype(f4) if r > .3 else m.astype(f4); rs = lambda x: cv2.resize(cv2.GaussianBlur(x, (0, 0), .7), (W, H), interpolation=cv2.INTER_AREA)
    out = rs(D(hb, 3.0)); inn = np.maximum.reduce([rs(D(hid, 1.35)), rs(D(hz, 1.35)), rs(D(hrc, 1.1)) * .95, rs(D(hc, .55)) * .75])
    e = np.maximum.reduce([rs(D((eid | ez) & near, 2.1)), rs(D((eid | ez) & mid & ~near, 1.35)) * .95, rs(D((eid | ez) & ~mid, .6)) * .75, rs(D(ec & near, 1.05)) * .9, rs(D(ec & mid & ~near, .6)) * .7, rs((ec & ~mid).astype(f4)) * .28]) * far; return out, inn, e
def dots(D, p, ang, soft=1.1, off=(0., 0.)):
    a = math.radians(ang); u = (XX + off[0]) * math.cos(a) + (YY + off[1]) * math.sin(a); v = -(XX + off[0]) * math.sin(a) + (YY + off[1]) * math.cos(a); du, dv = u - np.round(u / p) * p, v - np.round(v / p) * p; return np.clip((p * np.sqrt(np.maximum(D, 0) / math.pi) - np.sqrt(du * du + dv * dv)) / soft + .5, 0, 1) * (D > .012)
def hatch(D, p, ang, soft=1.1, wob=9., off=(0., 0.)):
    a = math.radians(ang); u = (XX + off[0]) * math.cos(a) + (YY + off[1]) * math.sin(a) + WOB * wob; du = np.abs(u - np.round(u / p) * p); return np.clip((p * .5 * D - du) / soft + .5, 0, 1) * (D > .05)
def tone(c, ex=1.):
    c = c * ex; m = c.max(-1, keepdims=True) + 1e-6; k = np.where(m < .72, m, .72 + .28 * (1 - np.exp(-(m - .72) / .55))); c = c * (k / m); w = ss(m, 2.2, 9.) * .55; c = c + (np.array([1, .97, .86], f4) - c) * w; return np.where(c <= .0031308, 12.92 * c, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055).astype(f4)
def misprint(c, amt, dx, dy, blk=1.):
    """slide the cyan / magenta plates against the black plate; amt = per-pixel offset in px"""
    q = 1 - np.clip(c, 0, 1); k = q.min(-1, keepdims=True); w = (1 - k) ** 3 + 1e-3; col = np.clip((q - k) / np.maximum(1 - k, 1e-3), 0, 1); B = lambda x: cv2.GaussianBlur(x, (0, 0), 2.2); fill = B(col * w) / B(w[..., 0])[..., None]; t = np.clip((k - .45) / .3, 0, 1); col = col * (1 - t) + fill * t; out = []
    for ch, s in ((0, -1.), (1, 1.), (2, .15)): out.append(cv2.remap(col[..., ch], XX + dx * amt * s, YY + dy * amt * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    return (1 - np.stack(out, -1)) * (1 - k)
def zoomblur(img, c, n=6, s=.035):
    h, w = img.shape[:2]
    for k in range(n): z = 1 + s * 1.7 ** k / 1.; M = np.array([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]], f4); img = .5 * img + .5 * cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return img
CFG = dict(s1=dict(mis=5.5, blur=2.6, wrap=4., envl=.55, rays=.0, haze=.10), s2=dict(mis=3.0, rays=.55), s3a=dict(mis=3.4, rays=.5, hx=1.25), s3b=dict(mis=4., rays=0., haze=.30), s3c=dict(mis=3.5, rays=0., haze=.25, hx=1.5), s4a=dict(mis=3., rays=.6), s4b=dict(mis=4., rays=.75, blur=1.2, wrap=6.), p1=dict(mis=4., blur=1.6, rays=.0, hx=1.12), p2=dict(mis=2.5, rays=0., haze=.25), p3=dict(mis=3.0, rays=.45, hx=1.4), p4=dict(mis=2.5, rays=.5), s6=dict(mis=2.2, rays=.6))
def comic(shot, f, g=None, kick=0., parts=False):
    g = g or load(shot, f); C = dict(mis=3., blur=0., envl=1., rays=.4, haze=.16, wrap=2.2, hx=1.); C.update(CFG.get(shot, {})); m = g['m']; q2 = f // 2; rs = lambda x, it=cv2.INTER_AREA: cv2.resize(x.astype(f4), (W, H), interpolation=it); i = g['id']
    hero = rs(hero_(i)); sky, sea, sun, shard = rs(i == 0), rs(i == 232), rs(i == 240), rs((i == 242) | (i == 243)); env = np.clip(1 - hero - sky - sea - sun - shard, 0, 1); iz = rs(np.maximum(g['iz'], 1e-6)); z = 1 / iz; sx, sy = m['sun'][:2] if m.get('sun') and m['sun'][2] > 0 else (W * .5, -H); L, A_ = g['rgb'] @ LUM, g['alb'] @ LUM; S = np.where(A_ > .012, L / np.maximum(A_, .012), 1.); S = cv2.GaussianBlur(np.clip(S, 0, 3), (0, 0), 1.6)
    c = tone(g['rgb'] * (1 + (C['hx'] - 1) * hero)[..., None], 1.06); r = np.hypot(XX - sx, YY - sy) / H
    # atmosphere: warm near the sun, violet away from it
    warm = np.exp(-(r / .75) ** 2); hz = (hx('#ff9a3c') * warm[..., None] + hx('#6a3f9e') * (1 - warm[..., None])); fog = (1 - np.exp(-np.maximum(z - 12, 0) / 190.)) * (env + .25 * sea) * C['haze'] * 2.4; c = mixc(c, hz, np.clip(fog, 0, .75))
    # hand-painted texture on world and sky, gold-leaf mottling on the sun
    pt = (BRUSH - .5) * .16 + (BRUSH2 - .5) * .16; c *= 1 + (pt * (env + sky + .5 * sea + .9 * sun))[..., None]; c = np.clip(c, 0, 1.15)
    # half-tone: violet dots in shadow, cream dots where the sun hits, big ben-day gradient in the sky
    ak = {'s1': 'head', 'p1': 'head', 's4b': 'handL'}.get(shot, 'chest'); an = m.get(ak, [0, 0, 1]); an = (-an[0], -an[1]) if an[2] > 0 and abs(an[0]) < 9000 else (0., 0.); two = lambda fn: fn(an) * (hero > .5) + fn((0., 0.)) * (hero <= .5)
    D = ss(S, .80, .16); D *= (hero + env); Db = cv2.GaussianBlur(D, (0, 0), 1.5) * .42; d1 = two(lambda o: dots(Db, 8.5, 22, off=o)); c = mixc(c, np.clip(c * .55 + hx('#5a3fd0') * .42, 0, 1), d1 * (.42 * hero + .36 * env)); hD = ss(S, 1.15, 1.9) * (hero + env); d2 = two(lambda o: dots(hD * .36, 8.5, 67, off=o)); c = mixc(c, hx('#fff0b8'), d2 * .34)
    sk = ss(r, .35, 1.25); d3 = dots((.06 + .40 * sk) * sky, 13., 15, 1.2); c = mixc(c, np.clip(c * np.array([.80, .58, .72], f4), 0, 1), d3 * .55 * sky); d4 = dots(ss(r, .95, .30) * .34 * sky, 13., 15, 1.2, (6.5, 6.5)); c = mixc(c, hx('#ffd060'), d4 * .38)
    h1 = hatch(ss(S, .50, .10) * .50 * hero, 7.5, 38, off=(an[0] + (q2 // 2 % 2) * 1.6, an[1])); c = mixc(c, hx('#150a26'), h1 * .50); h2 = hatch(ss(S, .42, .08) * .42 * env, 8.5, -42); c = mixc(c, hx('#1c0d33'), h2 * .30)
    # ink
    lo, li, le = lines(g, far=C['envl']); bx, by = BOIL[q2 % 4]; mx, my = XX + bx * 3.2, YY + by * 3.2; w = lambda a, dx=0., dy=0.: cv2.remap(a, mx + dx, my + dy, cv2.INTER_LINEAR); br = .82 + .30 * BRUSH; ink = hx('#140a20'); lit = np.exp(-(r / .55) ** 2); inkc = ink[None, None] * (1 - lit[..., None] * .5) + hx('#4a1410') * (lit[..., None] * .5)
    lw, liw, lew = w(lo), w(li), w(le); c = mixc(c, inkc, np.clip(lew * br, 0, 1) * .92); c = mixc(c, ink, np.clip(np.maximum(lw, liw) * 1.05, 0, 1) * .97); c = mixc(c, ink, w(lo, 5., -4.) * .16)
    # misprint instead of lens blur
    zf = m['chest'][2] if 'chest' in m and m['chest'][2] > 0 else 60.; zf = {'s1': .95, 'p1': 1.6, 's4b': .34}.get(shot, zf); coc = np.clip(np.abs(1 - zf * iz), 0, 1) * (1 - hero) + .16 * hero; coc = cv2.GaussianBlur(coc, (0, 0), 1.2); dm = C['mis'] * (1 + .9 * kick)
    if C['blur']: k = np.clip(coc * (1 - hero), 0, 1); b = cv2.GaussianBlur(c, (0, 0), C['blur']); c = c + (b - c) * k[..., None]
    c = misprint(c, (.55 * coc + .45) * dm * .95, .94, -.34); ca = coc * dm * (.42 - .22 * sun); dx, dy = ca, ca * .30; ch = [cv2.remap(c[..., k], XX + dx * s, YY + dy * s, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for k, s in ((0, -1.), (1, 0.), (2, 1.))]; c = np.stack(ch, -1)
    # light: shafts from the sun, bloom, warm wrap
    q = lambda x: cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA); lum = q(np.clip(g['rgb'], 0, 4) @ LUM); src = q(np.clip(sun + sky * np.exp(-(r / .42) ** 2) * .8 + shard, 0, 1)) * np.clip(lum, 0, 1.6); up = lambda x: cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)
    if C['rays']: ry = zoomblur(src, (sx / 4, sy / 4)); occ = cv2.GaussianBlur(src, (0, 0), 3); ray = np.clip(up(ry) * 1.15 - .08, 0, 2) * np.exp(-(r / 1.15) ** 2); c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip(ray[..., None] * hx('#ff9c38') * C['rays'] * (.30 * hero + .5 * env + .22 * sky + .18 * sea + .05 * sun)[..., None] * (1 + .35 * kick), 0, .9))
    hot = q(np.clip(g['rgb'] - 1.05, 0, 5) @ LUM); bl = up(cv2.GaussianBlur(hot, (0, 0), 5) * .5 + cv2.GaussianBlur(hot, (0, 0), 16) * .6 + cv2.GaussianBlur(hot, (0, 0), 44) * .55); bl = bl * (1 - .80 * hero); c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip(bl[..., None] * hx('#ff8a35') * .42, 0, .75)); bh = q(1 - hero); bg = q(np.clip(c, 0, 1) * (1 - hero)[..., None] * np.clip(1 - 0 * env, 0, 1)[..., None]); wr = up(cv2.GaussianBlur(bg, (0, 0), C['wrap'])); lw_ = (wr @ LUM); wr = wr * (np.clip((lw_ - .10) * 2.6, 0, 1.25) * hero * (1 - .75 * np.clip(lw + liw, 0, 1)))[..., None]; c = 1 - (1 - np.clip(c, 0, 1)) * (1 - np.clip(wr, 0, .9))
    pop = np.clip(np.maximum(hero, cv2.remap(lo, mx, my, cv2.INTER_LINEAR)), 0, 1)
    return (np.clip(c, 0, 1), pop, dict(sun=sun, shard=shard, sky=sky, env=env, sea=sea, lo=lw, li=liw, le=lew, S=S, hero=hero, m=m)) if parts else (np.clip(c, 0, 1), pop, m)
def grade(c, f, vig=.32):
    """contrast, split-tone, paper grain, vignette"""
    c = np.clip(c, 0, 1).astype(f4); c = np.clip(c + .42 * (c - cv2.GaussianBlur(c, (0, 0), 1.3)), 0, 1); l = (c @ LUM)[..., None]; c = l + (c - l) * 1.10; c = c + .055 * np.sin((np.clip(c, 0, 1) - .5) * 2 * math.pi) * -1 * -1; c = c + (hx('#2a0f5a') - .12) * .10 * (1 - l) ** 2 + np.array([.030, .012, -.030], f4) * l; s = np.random.default_rng(f // 2); ox, oy = s.integers(0, W), s.integers(0, H); p = np.roll(PAPER, (oy, ox), (0, 1)); c = c * (1 + (p - .5) * .085)[..., None]; v = 1 - vig * np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H * .8) * 1.45, 0, 1) ** 2.6; return np.clip(c * v[..., None], 0, 1)
save = lambda p, c: cv2.imwrite(p, (np.clip(c, 0, 1)[..., ::-1] * 255 + .5).astype('u1'))
if __name__ == '__main__':
    import time; aud = np.load('aud.npz')
    for a in sys.argv[1:]: s, f = a.split('_'); t = time.time(); c, pop, m = comic(s, int(f), kick=float(aud['kick'][int(f)])); save(f'tt/c_{a}.png', grade(c, int(f))); print(a, round(time.time() - t, 2), {k: np.round(v, 1).tolist() for k, v in m.items() if k in ('sun', 'chest', 'sunRpx')})

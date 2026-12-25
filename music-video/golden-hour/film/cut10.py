"""The 10-second piece, second version: same story, no flashes, everything moves smoothly"""
import os, math, numpy as np, skia, fx, sys
from cut import Cut, ez, eo, ring, W, H
SM = skia.SamplingOptions(skia.CubicResampler.Mitchell())
def img(q, al=None):
    a = (q >> 8).astype('u1').copy()
    if al: m = a[..., 3:].astype('u2'); a[..., :3] = (a[..., :3] * m // 255).astype('u1')
    else: a[..., 3] = 255
    return skia.Image.fromarray(a)
def credit(c):
    f = c.f; a = ez((f - 6) / 6.) * (1 - ez((f - 38) / 6.)); L = c.L()
    if a <= 0: return
    p, w, h = fx.textpath('OMAR', 'jost-900', 46, 5); q, w2, h2 = fx.textpath('GOLDEN HOUR', 'jost-800', 30, 7); y = 1080 - 69; x = 118; L.save(); L.translate(x + w / 2, y); L.drawPath(p, fx.P('#f3b63a', a)); L.restore(); L.drawLine(x + w + 26, y - 20, x + w + 26, y + 20, fx.P('#f3b63a', a, 3)); L.save(); L.translate(x + w + 52 + w2 / 2, y); L.drawPath(q, fx.P('#efe0bd', a)); L.restore(); B = c.cut.A.bands(f)
    for k in range(14): hh = 6 + 34 * float(B[k % 10]); X = 1640 + k * 12; L.drawRoundRect(skia.Rect.MakeLTRB(X, y - hh / 2, X + 6, y + hh / 2), 3, 3, fx.P('#f3b63a', a))
def rings(L, cup, f, R=70, n=3, side=0, t0=0):
    """sound rings leaving the headphones on every kick"""
    for q0 in (f - (f - t0) % 12 - 12, f - (f - t0) % 12):
        for k in range(n):
            q = (f - q0 - k * 2.2) / 13.
            if 0 <= q < 1: r = R + 330 * eo(q, 1.7); a = (1 - q) ** 1.3 * min(q * 6, 1.); fx.arcs(L, cup[0], cup[1], r, side - 44, side + 44, 13 * (1 - q) + 5, fx.INK, a * .9); fx.arcs(L, cup[0], cup[1], r, side - 43, side + 43, 8 * (1 - q) + 2, '#ffc02e', a)
def o_s1(c): m = c.m; rings(c.B(), m['cupL'], c.f, 95, side=-8); rings(c.B(), m['cupR'], c.f, 95, side=188)
def words(*W_):
    """lettering that belongs to a stretch of the cut: (frame it lands, function)"""
    def go(c): [fn(c.L(), c.f - t, c.k) for t, fn in W_ if c.f >= t - 3]
    return go
B1 = words((56, lambda L, t, k: fx.box(L, 'CATCH', 306, 262, 118, -6, t, k, seed=1)), (70, lambda L, t, k: fx.box(L, 'LAST', 440, 430, 114, -3, t, k, seed=3, style='red')), (67, lambda L, t, k: fx.box(L, 'THE', 158, 436, 68, 3, t, k, seed=2, style='ink')))
def steps(c):
    """ink star under each landing foot"""
    t = (c.f - 48) % 6; j = (c.f - 48) // 6; foot = c.m['footL'] if j % 2 == 0 else c.m['footR']
    if foot[2] > 0 and t < 5: a = eo((t + 1) / 3.) * (1 - ez((t - 1.5) / 3.5)); fx.burst(c.B(), foot[0] + 10 - t * 26, foot[1] + 34, 150 * max(a, .01), 60 + j, .1 * t, .46, 13)
def light(c):
    t = c.f - 84; L = c.B(); h = c.m['chest']; q = ez((t + 3) / 6.)
    if q > 0: fx.focus(L, h[0], h[1], 54, 120, 560 + 260 * (1 - q), '#ffe9b0', .42 * q); fx.big(L, 'LIGHT', 950, 640 - 3.2 * t, 470 + 3.2 * t, -5, t, c.k, depth=.10)
def glide(c): t = c.f - 104; fx.box(c.L(), 'CATCH', 330, 288, 122, -6, t, c.k, seed=21); fx.box(c.L(), 'THE', 190, 452, 72, 3, c.f - 114, c.k, seed=22, style='ink')
def grab(c):
    f = c.f; t, tt = f - 120, f - 132; L = c.L(); q = ez((tt + 2) / 6.); hd = c.m.get('handL') if f < 143 else None; G = c.cut.__dict__.setdefault('iris', {}); u = (f - 137.5) / 9.
    if f < 138: G['c'] = tuple(hd[:2])
    elif 'c' not in G: G['c'] = tuple(c.cut.clip('s4b').get(137)[1]['handL'][:2])
    if u > 0:                                                                      # the opening iris swallows lines and lettering too
        R = 1900. * u ** 1.8 + 18; X, Y = c.cut.clip('s4b').get(min(f, 146))[1]['handL'][:2]; p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(X - R, Y + 40 - R / 1.08, X + R, Y + 40 + R / 1.08)); [k.clipPath(p, skia.ClipOp.kDifference, True) for k in (L, c.B())]; hd = (X, Y)
    if q > 0: fx.focus(c.B(), hd[0], hd[1] + 40, 64, 170, 330 + 200 * (1 - q) + 9 * tt, '#fff4cc', .62 * q, .020)
    knuckles(L, c.m, 1 - ez((tt + 3) / 4.)) if 'hb' in c.m and tt < 1 else None; sz = 206; g_, h_ = fx.textpath('GOLDEN', 'jost-900', sz, sz * .01)[1], fx.textpath('HOUR', 'jost-900', sz, sz * .01)[1]; gp = 118; X0 = W / 2 - (g_ + gp + h_) / 2; fx.big(L, 'GOLDEN', X0 + g_ / 2 - 10, 886, sz, -2.5, t, c.k, depth=.10); fx.big(L, 'HOUR', X0 + g_ + gp + h_ / 2 - 10, 862, sz, -2.5, tt, c.k, depth=.10)
HB = [f'{n}{i}.L' for n in ('index', 'mid', 'ring', 'pinky', 'thumb') for i in (1, 2, 3)] + ['hand.L']
def stroke(c, p, q, bulge, w, col, al):
    """brush stroke from p to q: swells in the middle, bows by `bulge`"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / max(1e-6, np.hypot(*d)); t = np.linspace(0, 1, 15)[:, None]; m = p + d * t + n * bulge * 4 * t * (1 - t); h = n * (w / 2 * np.sin(np.pi * np.clip(t * .94 + .03, 0, 1)) ** .7); c.drawPath(fx.poly(np.vstack([m + h, (m - h)[::-1]])), fx.P(col, al))
def knuckles(c, m, fade=1.):
    """ink creases, tendons and nails on the hand, placed from the finger bones; they fade out as the fingers fold away"""
    H_ = np.array(m['hb']).reshape(-1, 8); fp = m['fp'][0]; D = {n: (h[:3], h[3:6], h[6], h[7]) for n, h in zip(HB, H_)}; un = lambda v: v / max(1e-6, np.hypot(*v))
    for n, k in (('index', .96), ('mid', 1.), ('ring', .95), ('pinky', .80)):
        b1, b2, b3 = (D[f'{n}{i}.L'] for i in (1, 2, 3)); R = lambda z: .0088 * k * fp / z; dr = lambda b: un(b[1][:2] - b[0][:2]); up = lambda b: R(b[0][2]) * math.sqrt(max(0, 1 - b[2] ** 2)) * (1 if b[3] > 0 else 0)
        d1, d3 = dr(b1), dr(b3); n1, n3 = np.array([-d1[1], d1[0]]), np.array([-d3[1], d3[0]]); a1 = ez((b1[2] - .35) / .35) * fade
        J = b1[0][:2] + d1 * up(b1); w = R(b1[0][2]) * .92; stroke(c, J - n1 * w, J + n1 * w, -w * .50, 6.5, fx.INK, .62 * a1); stroke(c, J - n1 * w * .55 + d1 * 15, J + n1 * w * .60 + d1 * 15, -w * .26, 4., fx.INK, .45 * a1)
        t = un(D['hand.L'][0][:2] - J); stroke(c, J + t * 34, J + t * (165 - 30 * (k < .9)), 5, 4.2, fx.INK, .30 * fade)
        a2 = ez((b2[2] - .45) / .25) * a1; J = b2[0][:2] + d1 * up(b2) * .6; w = R(b2[0][2]) * .66; stroke(c, J - n1 * w, J + n1 * w, -w * .30, 5.5, fx.INK, .62 * a2); stroke(c, J - n1 * w * .8 - d1 * 13, J + n1 * w * .72 - d1 * 13, w * .16, 4., fx.INK, .46 * a2)
        s = b3[2]; al = ez((s - .28) / .14) * ez((float(d3 @ d1) - .3) / .3) * a2 * (1 if b3[3] > 0 else 0)
        if al > .02:
            ln = np.hypot(*(b3[1][:2] - b3[0][:2])); C = b3[0][:2] + d3 * (.60 * ln + up(b3)); a = R(b3[1][2]) * .60; h = max(.0070 * k * fp / b3[1][2] * s, a * .42); th = np.linspace(0, 2 * np.pi, 40); q = np.stack([np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .72 * a, np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .80 * h], 1); P = C + q[:, :1] * n3 + q[:, 1:] * d3; pa = fx.poly(P); c.drawPath(pa, fx.P('#bd6a5a', al)); c.save(); c.clipPath(pa, skia.ClipOp.kIntersect, True); stroke(c, C + d3 * h * .55 - n3 * a * .8, C + d3 * h * .55 + n3 * a * .3, -4, 6, '#ffc39a', al); c.restore(); c.drawPath(pa, fx.P(fx.INK, al, 3.2)); w = a * 1.05; J = C - d3 * (h + 13); stroke(c, J - n3 * w * .8, J + n3 * w * .8, w * .20, 4.2, fx.INK, .50 * al)
PX = {'p1': [(30, 30), (812, 30), (706, 520), (30, 492)], 'p2': [(840, 30), (1890, 30), (1890, 466), (734, 521)], 'p3': [(30, 520), (1150, 549), (1056, 1050), (30, 1050)], 'p4': [(1178, 547), (1890, 494), (1890, 1050), (1083, 1050)]}; PT = {'p1': 137, 'p2': 156, 'p3': 168, 'p4': 180}
PV = {'p1': (.54, 500, 280, 900, 560), 'p2': (.62, 1312, 262, 960, 560), 'p3': (.70, 629, 742, 960, 560), 'p4': (.54, 1490, 780, None, None)}; DIR = {'p1': (-1, 0), 'p2': (1.1, -.25), 'p3': (-1.1, .3), 'p4': (1, .35)}
class Page:
    """comic page: one panel slides in on every beat, then the sun panel opens up into the ending"""
    def need(s, a, b): return [(n, max(a, PT[n] - 8), b) for n in PX] + [('s6', 184, b)]
    def draw(s, cut, f):
        L = fx.Layer(); c = L.c; A = cut.A; k = A.kick(f); g = (f - 144) / 48.; sc = 1 + .030 * g; c.save(); c.translate(W / 2, H / 2); c.scale(sc, sc); c.translate(-W / 2, -H / 2); M = {}
        for n, q in PX.items():
            t = f - PT[n]; a = 1 - ez((t + 3) / 5.) if n != 'p1' else 0.
            if a > 0: h = fx.poly(q); c.drawPath(h, fx.P('#1b1024', a)); b = h.getBounds(); fx.dotfill(c, h, (b.left(), b.top(), b.right(), b.bottom()), '#3a2352', 15, 22, (.02, .30), a); c.drawPath(h, fx.P('#8a6430', a, 3))
            if t < -7: continue
            e = 1 - eo((t + 7) / 9., 3.2) if n != 'p1' else 0.; path = fx.poly(q); im, mt = cut.clip(n).get(f); M[n] = mt; S, px, py, fx_, fy_ = PV[n]; foc = (mt['sun'][0], mt['sun'][1]) if fx_ is None else (fx_, fy_); m = np.mean(q, 0); b = 1 + .012 * k
            c.save(); c.translate(DIR[n][0] * 1150 * e, DIR[n][1] * 900 * e); c.translate(float(m[0]), float(m[1])); c.rotate(DIR[n][0] * 7 * e); c.scale(b, b); c.translate(-float(m[0]), -float(m[1])); c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); c.translate(px, py); c.scale(S, S); c.translate(-float(foc[0]), -float(foc[1])); c.drawImage(img(im), 0, 0, SM); c.restore(); c.drawPath(path, fx.P('#f0b63c', 1, 5)); c.drawPath(path, fx.P(fx.INK, 1, 1.5))
            if n == 'p3': c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 300, 1200, 1050)); c.translate(px, py); c.scale(S, S); c.translate(-float(foc[0]), -float(foc[1])); c.drawImage(img(im, 1), 0, 0, SM); c.restore()
            if n == 'p1': cu = mt['cupL']; X, Y = px + (cu[0] - foc[0]) * S, py + (cu[1] - foc[1]) * S; c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); [rings(c, (X, Y), f, 58, side=sd) for sd in (0, 180)]; c.restore()
            c.restore()
        fx.box(c, 'FEEL', 200, 122, 96, -5, f - 150, k, seed=11); fx.box(c, 'THE', 132, 240, 64, 3, f - 161, k, seed=12, style='ink')
        if f < 184: s.rhythm(c, f, A)
        c.restore(); mm = M.get('p1')
        if f >= 184:
            e = ez((f - 184) / 10.) ** 1.15; m4 = M['p4']; i6, m6 = cut.clip('s6').get(f); T = lambda q: (np.array(q) - (W / 2, H / 2)) * sc + (W / 2, H / 2); q = np.array([T(p) for p in PX['p4']]); q = q + (np.array([(-12, 138), (W + 12, 138), (W + 12, H - 138), (-12, H - 138)]) - q) * e; c.drawRect(skia.Rect.MakeWH(W, H), fx.P('#0f0e11', e)); r0 = m4['sunR'][0] * PV['p4'][0] * sc; s0 = T(PV['p4'][1:3]); r = r0 * (m6['sunR'][0] / r0) ** e; sp = s0 + (np.array(m6['sun'][:2]) - s0) * e; path = fx.poly(q); c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True); i4 = cut.clip('p4').get(f)[0]
            for im, mt, al in ((i4, m4, 1.), (i6, m6, ez((f - 184) / 5.))):
                if al > 0: z = r / mt['sunR'][0]; pt = skia.Paint(AntiAlias=True, Alphaf=al); c.save(); c.translate(*map(float, sp)); c.scale(z, z); c.translate(-mt['sun'][0], -mt['sun'][1]); c.drawImage(img(im), 0, 0, SM, pt); c.restore()
            c.restore(); c.drawPath(path, fx.P('#f0b63c', 1 - e, 5)); mm = m6; c.save(); c.translate(W / 2, H / 2); c.scale(sc, sc); c.translate(-W / 2, -H / 2); s.rhythm(c, f, A); c.restore()
        L.s.flushAndSubmit(); a = L.a; al = a[..., 3:].astype('u2'); o = np.zeros((H, W, 4), '<u2'); o[..., :3] = a[..., :3].astype('u2') * 257; o[..., 3] = 0; s.cover = al; o[..., :3] += ((255 - al) * np.array([15, 14, 17], 'u2') // 255 * 257).astype('<u2'); return o, mm
    def rhythm(s, c, f, A):
        X = 452; B = A.bands(f)
        for k, ch in enumerate('RHYTHM'):
            p, w, h = fx.textpath(ch, 'jost-900', 238); a = f - 168 - k * .7; d = max(0., f - 184 - k * .5)
            if a > -3: c.save(); c.translate(X + w / 2, 1006 - 34 * d + 15 * d * d); c.rotate((-2.4, 3., -1.8, 2.6, -3.2, 2.)[k] * d * .7); c.scale(1, .76 + .50 * float(B[[0, 2, 4, 5, 7, 9][k]])); fx.big(c, ch, 0, -h / 2, 238, 0, a, 0, skew=0, depth=.085); c.restore()
            X += w + 42
def ending(c):
    f, m = c.f, c.m; g = ez((f - 204) / 14.); x0 = 118 * g; lc = c.L(); TX = lambda q: fx.textpath(q, 'jost-800', 54, 12); gp = 46; wF, wT, wQ, wP = (TX(q)[1] for q in ('FEEL', 'THE', 'QUIET', 'POWER')); hx_ = m['chest'][0]; xl, xr = min(hx_ - 150, 830), max(hx_ + 150, 1090)
    for wd, f0, x in (('FEEL', 198, xl - wT - gp - wF / 2), ('THE', 208, xl - wT / 2), ('QUIET', 216, xr + wQ / 2), ('POWER', 228, xr + wQ + gp + wP / 2)):
        a = ez((f - f0 + 3) / 7.)
        if a > 0: p = TX(wd)[0]; lc.save(); lc.translate(x, 806 + 14 * (1 - a)); lc.drawPath(p, fx.P('#2a0f3a', .42 * a, 13, 'round')); lc.save(); lc.translate(2.5, 3.5); lc.drawPath(p, fx.P(fx.INK, .8 * a, 4, 'round')); lc.restore(); lc.drawPath(p, fx.P('#fff0cc', a)); lc.restore()
    if f >= 217: rv = ez((f - 217) / 17.); fx.wave(lc, m['sun'][0] + 27, W - x0 + 2, m['sun'][1] + 3, (.55 + .45 * rv) * (1 + .16 * c.k), rv, w=9., amp=.47)
    if f >= 211: fx.big(lc, 'GOLDEN HOUR', 960, 106, 204, 0, f - 216, 0, 'jost-800', depth=.0, cs=('#ffe08a', '#f5bc3e', '#e79a2a'), side='#120a1c', skew=0, track=.022, out=.135)
    a = ez((f - 219) / 7.)
    if a > 0: p, w_, h_ = fx.textpath('OMAR', 'jost-900', 60, 3); lc.save(); lc.translate(W - x0 - 24 - w_ / 2, 262 - 10 * (1 - a)); lc.drawPath(p, fx.P('#1a0f16', a)); lc.restore(); p, w_, h_ = fx.textpath('POP HOUSE ANTHEM', 'jost-800', 46, 5); lc.save(); lc.translate(960, H - 62); lc.drawPath(p, fx.P('#e8b33a', ez((f - 221) / 8.))); lc.restore()
def f_end(f): g = ez((f - 204) / 14.); return dict(WIN=(118 * g, 138 - 22 * g, W - 118 * g, H - 138 + 8 * g))
kk = lambda f, a, b=0.: dict(SC=1.012 + a * math.exp(-((f % 12) / 4.5)) * min((f % 12) / 1.5, 1.) + b)
T = [dict(t=0, s='s1', fin=lambda f: dict(FADE=1 - ez((f + 1) / 6.))), dict(t=24, s='s2'), dict(t=48, s='s3a'), dict(t=72, s='leap', fin=lambda f: dict(LIFT0=1., OFS=(0., ring(f - 72, 9.)), SC=1.02)), dict(t=96, s='s4a'), dict(t=120, s='s4b', fin=lambda f: dict(OFS=(ring(f - 132, 6., 10, 4.5), ring(f - 132, 8.)), SC=1.02 + .02 * ez((f - 131) / 5.))), dict(t=144, s=Page(), fin=dict(WAMT=0., VIG=.12), tr=('iris', 6, 3, lambda a, b: dict(handL=(a['handL'][0], H - a['handL'][1] - 40, 1900., 1.))['handL'])), dict(t=192, s='s6', fin=f_end)]
O = [(0, 48, credit), (0, 24, o_s1), (48, 72, steps), (48, 96, B1), (80, 96, light), (96, 120, glide), (117, 147, grab), (195, 240, ending)]
CUT = Cut(240, T, O, song='song.wav', ss=8.08414); CUT.name = 'cut10'

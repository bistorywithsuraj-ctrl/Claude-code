"""GOLDEN HOUR - the whole film. 109 bars at 120 beats a minute: 12 frames a beat, 48 a bar, 5232 frames (3:38)"""
import os, math, json, glob, numpy as np, skia, fx, fx3
from cut import Cut, ez, eo, ring, W, H
from fx3 import *
import cut10 as C10
N = 5232; T, O = [], []; RX, UP = v3(-1, 0, 0), v3(0, 0, 1)                      # looking out to sea, "right" is -x
def shot(t, s, a=0, sp=1, fin=None, tr=None, **k):
    e = dict(t=t, s=s, a=a, sp=sp, **k); fin is not None and e.update(fin=fin); tr is not None and e.update(tr=tr); T.append(e)
def over(a, b, *mb): return lambda fn: (O.append((a, b, fn, *mb)), fn)[1]                 # mb: moments averaged for motion blur in the letters
def punch(t0, a=.012, amp=0., b=0., **k):
    """picture breathes with the kick; amp: shake after a big hit at t0"""
    return lambda f: dict(SC=1.012 + b + a * math.exp(-((f % 12) / 4.5)) * min((f % 12) / 1.5, 1.) + (.016 * math.exp(-(f - t0) / 7.) if amp else 0.), OFS=(ring(f - t0, amp * .7, 11, 5.), ring(f - t0, amp)) if amp else (0., 0.), **k)
def spot(name, dy=0.): return lambda a, b: (a[name][0], H - a[name][1] - dy, 1900., 1.)
def hole(c, t, bef, aft, at, dy=0.):
    """lettering of the old picture is swallowed by the opening iris too; at = its centre on screen"""
    u = (c.f - (t - bef) + .5) / (bef + aft)
    if u <= 0: return False
    R = 1900. * min(u, 1.) ** 1.8 + 18; p = skia.Path(); X, Y = at[0], at[1] + dy; p.addOval(skia.Rect.MakeLTRB(X - R, Y - R / 1.08, X + R, Y + R / 1.08)); [q.clipPath(p, skia.ClipOp.kDifference, True) for q in (c.L(), c.B())]; return u >= 1
def title2(c, txt, x, y, size, rot, t, k=0., st='gold', depth=.11, tr=.01, skew=-.10, al=1.):
    """hand-set word that lands on the beat, any colour style"""
    if t <= -3 or al <= 0: return
    p, w, h = fx.textpath(txt, 'jost-900', size, size * tr); c.save(); al < 1 and c.saveLayerAlpha(None, int(255 * al)); fx.pose(c, x, y, rot, t, k); c.skew(skew, 0); solid2(c, p, (-w / 2, -h / 2, w / 2, h / 2), size, st, depth); al < 1 and c.restore(); c.restore()
# =============================================================== intro
def foot(c, a, l='OMAR', r='POP HOUSE ANTHEM'):
    if a <= 0: return
    L = c.L(); y = 1080 - 69
    for t, f_, s, tr, x, al in ((l, 'jost-900', 44, 5, 118, 'l'), (r, 'jost-800', 30, 6.5, 1802, 'r')): p, w, h = fx.textpath(t, f_, s, tr); L.save(); L.translate(x + w / 2 if al == 'l' else x - w / 2, y); L.drawPath(p, fx.P('#e9b545', .92 * a)); L.restore()
shot(0, 'sea', fin=lambda f: dict(FADE=1 - ez((f + 2) / 12.)))
@over(0, 100)
def o_title(c):
    f = c.f; A = track('sea').A(c.cut.sfo('sea', f), c.fin); h = 6.0; o = v3(0, -92, 0); L = c.L(); foot(c, ez((f - 40) / 12.) * (1 - ez((f - 84) / 8.)))
    if f > 88: hole(c, 96, 8, 3, c.m['sun'] if f < 92 else (960, 480))
    each = lambda i, n: dict(dz=-(1 - eo((f - 16 - 2.1 * i) / 30., 3.4)) * h * 1.25 + .10 * math.sin(f * .11 + i * .7))
    c.k and None; mirror(L, A, 'GOLDEN HOUR', o, RX, UP, h, 0., f, '#2a0f3c', .55 * ez((f - 18) / 20.), 7., each=each); L.save(); above(L, A, o, RX); word(L, A, 'GOLDEN HOUR', o, RX, UP, h, 'ink', depth=.30, each=each, n=12); L.restore()
shot(96, 'arrive', tr=('iris', 8, 3, spot('sun')))
@over(108, 190)
def c1(c): cap(c.L(), '6:47 PM', 78, 168, c.f - 110, 78, 44, 'gold', 1); cap(c.L(), 'EVERY DAY ENDS WITH ONE GOLDEN HOUR.', 78, 244, c.f - 118, 70, 36, 'cream', 2)
# =============================================================== verse 1: his evening
shot(192, 'ledge_crane', fin=punch(192, .006))
@over(212, 288)
def c2(c): cap(c.L(), 'TODAY HE WANTS TO KEEP IT.', 1842, 898, c.f - 216, 70, 36, 'cream', 3, anchor='r')
shot(288, 'cup', fin=punch(288, .010))
@over(288, 336)
def rings1(c): u = ez((c.f - 296) / 10.); L = c.B(); m = c.m['cupL']; u > 0 and [C10.rings(L, m, c.f, 120, side=s_, t0=0) for s_ in (0, 180)]
shot(336, 'face_gold', fin=punch(336, .008))
shot(384, 'st_back', tr=('iris', 7, 3, spot('lensR')), fin=punch(384, .008))
shot(480, 'st_feet', a=0, fin=punch(480, .010)); shot(504, 'st_front', a=0, fin=punch(504, .008)); shot(576, 'st_over', a=0, fin=punch(576, .008)); shot(624, 'wall_walk', a=0, fin=punch(624, .006), tr=('slide', 5, 4, dict(G=(1., 0, 0, 0))))
# "... before the" is painted on the wall behind him
@over(698, 720, 5)
def w_before(c):
    f = c.f; A = track('wall_walk').A(c.sf, c.fin); B = c.B(); R_ = v3(1, 0, 0); x = .0
    pop = lambda t: dict(al=0.) if t <= -2 else dict(sc=1 + .55 * math.exp(-(t + 2) / 2.2) * math.cos((t + 2) * .8), al=min(1., (t + 2) / 2.))
    word(B, A, 'BEFORE', v3(x, 1.96, 27.06), R_, UP, .51, 'white', depth=.12, each=lambda i, n: pop(f - (701 if i < 2 else 707)), n=7); word(B, A, 'THE', v3(x + 0., 1.96, 26.30), R_, UP, .51, 'white', depth=.12, each=lambda i, n: pop(f - 714), n=7)
# blue turns into grey - the colour leaves the world, he keeps his
def grey(f): return 1 - .88 * ez((f - 795) / 24.)
shot(720, 'face_grey', a=0, fin=lambda f: dict(SC=1.012, WSAT=1 - .70 * ez((f - 746) / 28.))); shot(792, 'greywave', a=16, fin=lambda f: dict(SC=1.012, WSAT=grey(f)), tr=('iris', 7, 3, spot('lensR')))
@over(720, 796, 4)
def w_blue(c):
    f = c.f; B, L = c.B(), c.L()
    if f >= 785: hole(c, 792, 7, 3, c.cut.clip('face_grey').get(min(f - 720, 71))[1]['lensR'])
    g = ez((f - 748) / 22.); fx.box(L, 'BEFORE THE', 300, 232, 58, -5, f - 690, c.k, seed=33, style='cream'); title2(B, 'BLUE', 344, 420, 232, -5, f - 720, c.k, mst('blue', 'grey', g)); fx.box(L, 'TURNS', 262, 622, 80, 3, f - 733, c.k, seed=31, style='ink'); fx.box(L, 'INTO', 430, 748, 66, -3, f - 745, c.k, seed=32, style='cream'); title2(L, 'GREY', 1590, 858, 204, -4, f - 762, c.k, 'grey')
shot(828, 'st_upb', a=0, fin=dict(SC=1.012, WSAT=.12)); shot(852, 'st_up', a=0, fin=dict(SC=1.012, WSAT=.12)); shot(876, 'runfront', a=0, fin=dict(SC=1.012, WSAT=.12))
def row(W_, h, gap=.42, tr=.03):
    """middles of the words of one line, in metres, first word at the left end"""
    w = [letters(t, 'jost-900', tr)[1] / letters(t, 'jost-900', tr)[2] * h for t in W_]; g = gap * h; tot = sum(w) + g * (len(w) - 1); x = -tot / 2; o = []
    for q in w: o.append(x + q / 2); x += q + g
    return o, tot
@over(790, 828)
def w_dont(c):
    """the words come up out of the grey sea where the sun went down"""
    f = c.f; A = track('greywave').A(c.sf, c.fin); L = c.L(); y0 = -92.; h = 8.8; W4 = ("DON'T", 'LET', 'THE', 'MOMENT'); X4 = row(W4, h)[0]
    for t, f0, x in zip(W4, (797, 804, 808, 812), X4):
        x = 3.4 - x
        e = eo((f - f0 + 3) / 11., 2.6)
        if e <= 0: continue
        o = v3(x, y0, 0); each = lambda i, n: dict(dz=-(1 - e) * h * 1.3 + .10 * math.sin(f * .16 + i * .8 + x), turn=2.2 * math.sin(f * .09 + i)); mirror(L, A, t, o, RX, UP, h, 0., f, '#ffb63a', .42 * e, 6., each=each); L.save(); above(L, A, o, RX); word(L, A, t, o, RX, UP, h, 'gold', depth=.26, each=each, n=9); L.restore()
@over(828, 876, 9)
def w_slip(c):
    f = c.f; t = f - 829; q = max(0., t - 5); B = c.B()
    title2(B, 'SLIP', 420 + 2.2 * q, 400 + .42 * q * q, 250, -4 + 1.25 * q, t, c.k, 'gold', al=1 - ez((f - 846) / 6.)); u = f - 841
    if u > -3 and f < 876: d = max(0., u - 6); x = 1420 + .55 * d ** 2.05; [title2(B, 'AWAY', x - 58 * j * min(d / 8., 1.), 470, 238, 3, u, c.k, ('gold', 'red', 'blue')[j], al=(1., .5, .28)[j] * (1 if j == 0 else ez(d / 6.)), depth=.10 if j == 0 else .02) for j in (2, 1, 0)]
# =============================================================== the ten seconds everybody knows: 912 - 1152
class OldCut:
    def __init__(s, c): s.c = c; s.clip = c.clip; s.A = type('A', (), dict(bands=lambda q, t: c.A.bands(t + 912), kick=lambda q, t: c.A.kick(t + 912)))()
def oc(c): return c.__dict__.setdefault('_old', OldCut(c))
class Old:
    def __init__(s, c): s.f = c.f - 912; s.m, s.k, s.fin, s.B, s.L = c.m, c.k, c.fin, c.B, c.L; s.cut = oc(c.cut)
def old(fn): return lambda c: fn(Old(c))
class OldPage:
    P = C10.Page()
    def need(s, a, b): return s.P.need(a - 912, b - 912)
    def draw(s, cut, f): return s.P.draw(oc(cut), f - 912)
F0 = lambda fn: (lambda f: fn(f - 912))
shot(912, 's1', a=0, tr=('iris', 5, 4, lambda a, b: (a['head'][0], H - a['head'][1] - 80, 1900., 1.))); shot(936, 's2', a=24, fin=punch(936, .008))
shot(960, 's3a', a=48); shot(984, 'leap', a=72, fin=F0(lambda f: dict(LIFT0=1., OFS=(0., ring(f - 72, 9.)), SC=1.02))); shot(1008, 's4a', a=96); shot(1032, 's4b', a=120, fin=F0(lambda f: dict(OFS=(ring(f - 132, 6., 10, 4.5), ring(f - 132, 8.)), SC=1.02 + .02 * ez((f - 131) / 5.))))
shot(1056, OldPage(), fin=dict(WAMT=0., VIG=.12), tr=('iris', 6, 3, lambda a, b: (a['handL'][0], H - a['handL'][1] - 40, 1900., 1.))); shot(1104, 's6', a=192, fin=lambda f: dict(SC=1.0))
O += [(912, 936, old(C10.o_s1)), (960, 984, old(C10.steps)), (960, 1008, old(C10.B1), 4), (992, 1008, old(C10.light)), (1008, 1032, old(C10.glide), 4), (1029, 1059, old(C10.grab), 4)]
@over(1105, 1156)
def w_quiet(c):
    f = c.f - 912; lc = c.L(); m = c.cut.clip('s6').get(min(f, 239))[1]; tx = lambda q: fx.textpath(q, 'jost-800', 62, 13); gp = 52; wF, wT, wQ, wP = (tx(q)[1] for q in ('FEEL', 'THE', 'QUIET', 'POWER')); hx_ = m['chest'][0]; xl, xr = min(hx_ - 160, 820), max(hx_ + 160, 1100); go = 1 - ez((c.f - 1144) / 9.)
    for wd, f0, x in (('FEEL', 198, xl - wT - gp - wF / 2), ('THE', 208, xl - wT / 2), ('QUIET', 216, xr + wQ / 2), ('POWER', 228, xr + wQ + gp + wP / 2)):
        a = ez((f - f0 + 3) / 7.) * go
        if a > 0: p = tx(wd)[0]; lc.save(); lc.translate(x, 812 + 14 * (1 - ez((f - f0 + 3) / 7.))); lc.drawPath(p, fx.P('#2a0f3a', .50 * a, 14, 'round')); lc.save(); lc.translate(2.5, 3.5); lc.drawPath(p, fx.P(INK, .85 * a, 5, 'round')); lc.restore(); lc.drawPath(p, fx.P('#fff0cc', a)); lc.restore()
# =============================================================== drifting / the day breaks / the shadow bends
shot(1152, 'dr_back', a=0, tr=('fade', 8, 6), fin=dict(SC=1.012)); shot(1248, 'daybreak', a=0, tr=('fade', 4, 4), fin=lambda f: dict(SC=1.012 + .022 * ez((f - 1270) / 5.) * math.exp(-max(f - 1272, 0) / 16.), OFS=(ring(f - 1272, 8., 12, 5.), ring(f - 1272, 12., 12, 5.)))); shot(1284, 'fold_up', a=0, fin=dict(SC=1.012))
@over(1152, 1250)
def w_drift(c):
    """solid words swim beside the boat"""
    f = c.f
    if not 1152 <= f < 1248: return
    A = track('dr_back').A(f - 1152, c.fin); L = c.B(); y = -146 - .05 * (f - 1152); go = 1 - ez((f - 1238) / 9.)
    def raft(rows, x, y, h, ph, gap=.40):
        """two lines on the water: small line on top, big line half under the surface"""
        for z, sz, W_, T_ in rows:
            X_ = row(W_, h * sz, gap)[0]
            for t, f0, dx in zip(W_, T_, X_):
                e = eo((f - f0 + 3) / 12., 2.6)
                if e <= 0: continue
                o = v3(x - dx, y, 0); b = .10 * math.sin(f * .085 + ph); each = lambda i, n: dict(dz=z * h + b - (1 - e) * h * (1.4 + z), roll=1.6 * math.sin(f * .07 + ph)); z == 0 and mirror(L, A, t, o, RX, UP, h * sz, 0., f, '#5a1a4a', .5 * e * go, 5., each=each); L.save(); above(L, A, o, RX); word(L, A, t, o, RX, UP, h * sz, 'white', depth=.30, each=each, n=9, al=go); L.restore()
    raft(((1.14, .60, ("WE'RE",), (1157,)), (0., 1., ('DRIFTING',), (1160,))), 13.5, y, 2.05, 0.)
    far = eo((f - 1167) / 14., 2.6); X = 3.6 - .030 * (f - 1170)
    if far > 0: o = v3(X, y - 22 - .10 * (f - 1170), 0); each = lambda i, n: dict(dz=.12 * math.sin(f * .08 + 1) - (1 - far) * 5.); mirror(L, A, 'OUT', o, RX, UP, 2.75, 0., f, '#5a1a4a', .45 * far * go, 4., each=each); L.save(); above(L, A, o, RX); word(L, A, 'OUT', o, RX, UP, 2.75, 'white', depth=.30, each=each, n=8, al=go); L.restore()
    raft(((1.14, .60, ('WHERE', 'THE'), (1184, 1194)), (0., 1., ('OCEAN', 'ENDS'), (1198, 1213))), -15.7, y - 3., 2.0, 1.7, .56)
@over(1250, 1284, 6)
def w_breaks(c):
    f = c.f; L = c.L()
    if f >= 1284: return
    fx.box(L, 'WHERE', 236, 262, 84, -5, f - 1256, c.k, seed=41); fx.box(L, 'THE', 470, 306, 60, 3, f - 1263, c.k, seed=42, style='ink'); title2(L, 'DAY', 330, 470, 210, -5, f - 1266, c.k); t = f - 1270
    if t > -3: e = 0. if t < 3 else .50 * (1 - math.exp(-(t - 3) / 6.)) + .012 * (t - 3); q = fx.spring(t + 3.); broken(c.B(), 'BREAKS', 1496, 806, 158 * max(q, .02), -4, e, spread=1.05) if t >= 3 else title2(c.B(), 'BREAKS', 1496, 806, 158, -4, t, c.k)
@over(1284, 1348)
def w_bends(c):
    """one line of words over the horizon - and it bends with the town"""
    f = c.f; t = f - 1284
    if t < -2 or f >= 1345: return
    L = c.L(); k = .60 * (lambda q: q * q * (3 - 2 * q))(min(max((t - 14) / 40., 0), 1)); go = 1 - ez((f - 1339) / 5.); s = c.m['sun']; R0 = 455.; W4 = (('AND', 1284), ('THE', 1290), ('SHADOW', 1292), ('BENDS', 1306)); size = 118; full, w, h = cont('AND THE SHADOW BENDS', 'jost-900', .03); xs = {}; x = -w / 2; sp_ = fx.textpath('H H', 'jost-900', 200, 6)[1] - 2 * fx.textpath('H', 'jost-900', 200, 6)[1]
    for wd, f0 in W4: ww = cont(wd, 'jost-900', .03)[1]; xs[wd] = x + ww / 2; x += ww + sp_
    ka = max(2 * math.pi * k / (w * 1.0), 1e-7); top = min(300., 300.); y0 = s[1] - R0 if k > .3 else None; Y0 = 300 + (max(s[1] - R0, 215) - 300) * ez((t - 14) / 40.); sc = size / 200.
    for wd, f0 in W4:
        a = ez((f - f0 + 3) / 6.) * go
        if a <= 0: continue
        C, ww, hh = cont(wd, 'jost-900', .03); o = []
        for q in C: X_ = q[:, 0] + xs[wd]; y = -q[:, 1]; fi = X_ * ka; K = max(ka, 1e-7); X = np.sin(fi) * (1 / K + y); Y = -(1 - np.cos(fi)) / K + np.cos(fi) * y; o.append(np.stack([X, -Y], 1) * sc)
        L.save(); L.translate(960, Y0 - 26 * (1 - a)); a < 1 and L.saveLayerAlpha(None, int(255 * a)); solid2(L, frompts(o), (-900., -size * .5, 900., size * .5 + 380 * k), size, 'gold' if wd != 'SHADOW' else 'ink', .12, (0, 1)); a < 1 and L.restore(); L.restore()
# =============================================================== drop 1: the town rolls up, he dances, his shadows dance with him
HIT = lambda t, z=1.: dict(G=(960, 520, z))
shot(1344, 'fold_fly', a=0, tr=('zoom', 5, 4, lambda a, b: (a['sun'][0], a['sun'][1], 1.5)), fin=punch(1344, .012, 12.))
shot(1440, 'solo_front', a=0, tr=('zoom', 4, 4, lambda a, b: (a['sun'][0], a['sun'][1], 1.3)), fin=punch(1440, .012, 7.))
shot(1536, 'solo_low', a=0, fin=punch(1536, .014)); shot(1560, 'shoes', a=0, fin=punch(1560, .016)); shot(1584, 'solo_side', a=48, fin=punch(1584, .014)); shot(1608, 'solo_low', a=72, fin=punch(1608, .014))
def trail(c, n, al, **k):
    """echoes that fly on with the zoom into the next shot"""
    L = c.B(); L.save(); c.cut.push(L, c.f); echo(L, n, c.cut.sfo(n, c.f), c.fin, al=al, **k); L.restore()
O += [(1536, 1560, lambda c: echo(c.B(), 'solo_low', c.sf, c.fin, al=.80)), (1608, 1632, lambda c: trail(c, 'solo_low', .80))]
shot(1632, 'vinyl', a=0, tr=('zoom', 4, 4, dict(G=(960, 520, 1.2))), fin=punch(1632, .012)); shot(1728, 'eqtown', a=0, fin=punch(1728, .010), tr=('slide', 5, 4, dict(G=(1., 0, 0, 0)))); shot(1776, 'solo_back', a=48, fin=punch(1776, .012))
shot(1824, 'crew', a=0, fin=punch(1824, .008))
# how to dance it: four pictures, two beats each
def lesson_under(c, f, cut):
    for i, (t0, q) in enumerate(zip((1916, 1944, 1968, 1992), LQ)):
        a = ez((f - t0 + 5) / 5.) if i else 1.
        if a < 1: h = poly(q); b = h.getBounds(); c.drawPath(h, fx.P('#1b1024', 1 - a)); fx.dotfill(c, h, (b.left(), b.top(), b.right(), b.bottom()), '#3a2352', 15, 22, (.02, .30), 1 - a); c.drawPath(h, fx.P('#8a6430', 1 - a, 3))
def lesson_notes(c, f, cut, M):
    k = cut.A.kick(f)
    for i, (t0, w, x) in enumerate(((1922, 'CATCH IT', 0), (1946, 'CATCH IT AGAIN', 1), (1970, 'LET IT GO', 2), (1994, 'RIDE THE WAVE', 3))): X = 255 + 470 * x; fx.box(c, w, X, 1080 + 962, 41 if len(w) > 12 else 50, (-3, 2, -2, 3)[i], f - t0 - 3, k, seed=51 + i, style=('gold', 'red', 'gold', 'red')[i], pad=(.40, .42)); fx.box(c, str(i + 1), X - 158, 1080 + 120, 92, (-5, 4, -4, 5)[i], f - t0, k, seed=61 + i, style='ink')
LQ = [[(x0 + 36, 1110), (x0 + 452, 1110), (x0 + 416, 2130), (x0, 2130)] for x0 in (28, 498, 968, 1438)]
LESSON = Board(1824, 2030, [dict(s='crew', a=0, q=cell(0, 0), full=True, off=1932), dict(s='tunnel', a=-192, q=cell(0, 2), full=True, on=2006), dict(s='solo_front', loop=(0, 1920, 12), q=LQ[0], S=1.16, foc='~hips', at=(254, 1700), on=1908), dict(s='solo_low', loop=(24, 1944, 12), q=LQ[1], S=1.30, foc='~hips', at=(724, 1850), t=1944, d=(0, 1.)), dict(s='solo_side', loop=(48, 1968, 12), q=LQ[2], S=1.16, foc='~hips', at=(1194, 1700), t=1968, d=(0, 1.)), dict(s='solo_back', loop=(72, 1992, 12), q=LQ[3], S=1.16, foc='~hips', at=(1664, 1710), t=1992, d=(0, 1.))], scroll([(0, 0, 0), (1920, 0, 1), (2016, 0, 2)], 8.), lesson_notes, lesson_under)
shot(1911, LESSON, fin=dict(WAMT=0.)); shot(2025, 'tunnel', a=9, fin=punch(2016, .010))
# =============================================================== verse 2: the day is gone, he kept a little
shot(2112, 'lapse', a=0, tr=('fade', 12, 8), fin=dict(SC=1.012))
@over(2150, 2236)
def c3(c): cap(c.L(), '8:31 PM', 78, 168, c.f - 2160, 74, 44, 'gold', 4); cap(c.L(), 'THE SUN IS GONE.', 78, 244, c.f - 2169, 64, 36, 'cream', 5)
shot(2208, 'nl_back', a=0, tr=('fade', 6, 6), fin=dict(SC=1.012)); shot(2280, 'nl_front', a=0, fin=dict(SC=1.012))
@over(2280, 2352)
def c4(c): cap(c.L(), 'BUT HE KEPT A LITTLE.', 78, 896, c.f - 2288, 62, 36, 'cream', 6)
shot(2352, 'face_night', a=0, fin=punch(2352, .006), popin=(0, 928)); shot(2400, 'ns_front', a=0, tr=('iris', 6, 3, spot('lensR')), fin=punch(2400, .006)); shot(2496, 'ns_close', a=0, fin=punch(2496, .006)); shot(2544, 'ns_back', a=0, fin=punch(2544, .006)); shot(2592, 'nightwave', a=0, fin=punch(2592, .006))
shot(2688, 'gift', a=0, tr=('slide', 6, 4, dict(G=(1., 0, 0, 0))), fin=dict(SC=1.012))
@over(2700, 2784)
def c5(c): cap(c.L(), 'LIGHT GROWS WHEN YOU SHARE IT.', 960, 900, c.f - 2708, 72, 38, 'cream', 7, anchor='c')
shot(2784, 'climb', a=0, fin=punch(2784, .008))
# =============================================================== chorus 2: everybody's light, the words are lamps now
def line(c, J, y, size, f, st, k, gone=1e9, gap=.40, tr=.05, bob=None, w=5.2, pre=9):
    """one line of night lettering in the lower third: J = [(word, frame it lights up, colour)]"""
    g = 1 - ez((f - gone) / 7.); wd = lambda z: sum(fx.textpath(t, 'jost-900', z, z * tr)[1] for t, _, _ in J) + gap * z * (len(J) - 1); size = min(size, round(size * 1640 / wd(size), 1)); P_ = [fx.textpath(t, 'jost-900', size, size * tr) for t, _, _ in J]; W_ = [p[1] for p in P_]; tot = wd(size); x = 960 - tot / 2; L = c.L()
    if g <= 0 or f < min(q[1] for q in J) - pre: return
    al = ez((f - min(q[1] for q in J) + pre) / min(7., pre)) * g; al < 1 and L.saveLayerAlpha(None, int(255 * al))
    for i, ((t, f0, col), (p, w_, h)) in enumerate(zip(J, P_)):
        on = ez((f - f0 + 2) / 5.); L.save(); L.translate(x + w_ / 2, y + (bob(i, f) if bob else 0.)); L.rotate((bob(i + .5, f) * .12) if bob else 0.)
        if st == 'neon': back = fx.P('#0a0612', .62, size * .24, 'round'); back.setMaskFilter(blur(size * .07)); L.drawPath(p, back); neon(L, p, col, on * (.86 + .14 * k), w)
        else: back = fx.P('#0a0612', .80, size * .16, 'round'); L.drawPath(p, back); L.drawPath(p, fx.P('#1c1030')); bulbs(L, t, 0, 0, size, 0, lambda u, v, on=on: .10 + .90 * min(max(on * 1.6 - .6 * u, 0.), 1.) * (.84 + .16 * k), tr=tr, col=col)
        L.restore(); x += w_ + gap * size
    al < 1 and L.restore()
GO, PI, BU, OR = '#ffb52e', '#ff4f8b', '#4fa8ff', '#ff7a2e'
shot(2880, 'raise_', a=0, tr=('fade', 5, 4), fin=punch(2880, .008)); shot(2976, 'roofs', a=0, fin=lambda f: dict(SC=1.32 - .10 * ez((f - 2976) / 96.) + .008 * math.exp(-((f % 12) / 4.5)) * min((f % 12) / 1.5, 1.), OFS=(0., 158. - 60 * ez((f - 2976) / 96.)))); shot(3072, 'wh_town', a=0, fin=punch(3072, .006)); shot(3168, 'nwall', a=0, fin=punch(3168, .010))
@over(2880, 2976)
def n1(c): line(c, (('CATCH', 2888, GO), ('THE', 2899, PI), ('LAST', 2902, OR), ('LIGHT', 2916, GO)), 884, 148, c.f, 'neon', c.k, 2926); line(c, (('CATCH', 2936, GO), ('THE', 2946, PI), ('GOLDEN', 2952, GO), ('HOUR', 2964, OR)), 884, 148, c.f, 'neon', c.k, 2969, pre=3)
@over(2976, 3072)
def n2(c): line(c, (('FEEL', 2982, GO), ('THE', 2993, OR), ('RHYTHM', 3000, GO)), 884, 158, c.f, 'lamp', c.k, 3020, tr=.08, bob=lambda i, f: -26 * float(c.cut.A.bands(f)[[1, 3, 6][int(i) % 3]]) * ez((f - 3000) / 8.)); line(c, (('FEEL', 3030, GO), ('THE', 3040, OR), ('QUIET', 3048, GO), ('POWER', 3060, OR)), 884, 142, c.f, 'lamp', c.k, 3065, tr=.08, pre=3)
@over(3072, 3168)
def n3(c): sw = lambda i, f: 15 * math.sin(f * .10 - i * .9); line(c, (("WE'RE", 3077, BU), ('DRIFTING', 3080, GO), ('OUT', 3090, BU)), 884, 142, c.f, 'neon', c.k, 3095, bob=sw); line(c, (('WHERE', 3104, BU), ('THE', 3114, BU), ('OCEAN', 3118, GO), ('ENDS', 3133, PI)), 884, 128, c.f, 'neon', c.k, 3160, bob=sw, pre=3)
@over(3168, 3216)
def n4(c): L = c.L(); L.save(); c.cut.push(L, c.f); line(c, (('WHERE', 3176, GO), ('THE', 3183, GO), ('DAY', 3186, OR), ('BREAKS', 3192, PI)), 890, 138, c.f, 'neon', c.k, 3195); line(c, (('AND', 3204, GO), ('THE', 3210, GO), ('SHADOW', 3212, PI)), 890, 146, c.f, 'neon', c.k, 3240, pre=3); L.restore()
shot(3216, 'bullet', a=0, tr=('zoom', 3, 3, dict(G=(960, 460, .7))), fin=dict(SC=1.012))
@over(3214, 3266, 13)
def n5(c):
    """time stands still, the words hang in the air round him"""
    f = c.f; sf = c.cut.sfo('bullet', f); A = track('bullet').A(sf, c.fin); cen = track('bullet').val('w_hips', sf); eye = track('bullet').val('loc', sf); R = 1.75; al = ez((f - 3217) / 8.) * (1 - ez((f - 3258.5) / 5.5)); h = .37; w_ = (cen - eye) * (1, 1, 0); dd = np.linalg.norm(w_); w_ /= dd
    if al <= 0: return
    T_ = track('bullet'); side = lambda q: (lambda e, m: math.atan2(e[1] - m[1], e[0] - m[0]))(T_.val('loc', q), T_.val('w_hips', q)); turn = math.radians(-20 - 20) + .65 * (side(sf) - side(10.))      # the ring turns along with the camera: its letters pass at a third of the speed (a pattern that moves half a letter per picture flickers), BENDS is in front when it is sung
    L, w, hp = letters('AND THE SHADOW BENDS', 'jost-900', .06); s_ = h / hp; J = []
    for p, x in L: a = turn + x * s_ / R; q = v3(cen[0] + R * math.cos(a), cen[1] + R * math.sin(a), 0); s1 = (q - cen) @ w_ / R; q[2] = eye[2] + (cen[2] - .20 + .42 * s1 - eye[2]) * (dd + s1 * R) / dd; n = v3(math.cos(a), math.sin(a), 0); J.append((np.linalg.norm(q - eye), (eye - q) @ n > 0, p, q, v3(-math.sin(a), math.cos(a), 0), n))
    for d, front, p, q, ex, n in sorted(J, key=lambda j: -j[0]):
        if pr(A, q)[2] < .35: continue
        near = (q - eye) @ (cen - eye) / np.linalg.norm(cen - eye) < np.linalg.norm(cen - eye); cv = c.L() if near else c.B(); cv.save(); c.cut.push(cv, f); a_ = al * min(1., max(0., (d - .45) / .5)); X = ex if front else ex; b = p.computeTightBounds()
        if a_ < 1: cv.saveLayerAlpha(None, int(255 * a_))
        nn = n if front else -n; slab(cv, lambda t: plane(A, q - nn * .10 * t, X * s_, UP * s_), p, (b.left(), -hp, b.right(), 0.), STY['gold' if front else 'red'], .1, 6, 13.); a_ < 1 and cv.restore(); cv.restore()
# =============================================================== drop 2: the party
shot(3264, 'pn_front', a=0, tr=('zoom', 4, 4, dict(G=(960, 520, 1.5))), fin=punch(3264, .014, 12.))
shot(3360, 'cone', a=0, fin=punch(3360, .020)); shot(3384, 'pn_feet', a=0, fin=punch(3384, .016)); shot(3408, 'pn_low', a=48, fin=punch(3408, .014)); shot(3432, 'cone', a=24, fin=punch(3432, .020))
shot(3456, 'pn_top', a=0, tr=('zoom', 4, 4, dict(G=(960, 540, -1.2))), fin=punch(3456, .012)); shot(3552, 'pn_duo', a=0, fin=punch(3552, .014)); shot(3600, 'pn_dj', a=0, fin=punch(3600, .014))
@over(3456, 3552, 4)
def ringtext(c):
    """the name of the song on the square, left and right of the glass sun"""
    f = c.f; tr = track('pn_top'); A = tr.A(c.sf, c.fin); B = c.B(); h = .92; R = 5.55; o = v3(0, 10., 25.03); r_ = tr.val('r', c.sf); u = (f - 3456) / 96.
    for t, side in (('GOLDEN', -1), ('HOUR', 1)):
        L, w, hp = letters(t, 'jost-900', .10); s_ = h / hp; a0 = math.atan2(*(side * r_)[[1, 0]]) + math.radians(9 - 18 * u); al = ez((f - 3462 - 6 * (side > 0)) / 9.)
        for i, (p, x) in enumerate(L):
            sg = 1 if side < 0 else -1; a = a0 - sg * x * s_ / (R + h / 2) * (1 if side < 0 else -1); r = v3(math.cos(a), math.sin(a), 0); ex = v3(math.sin(a), -math.cos(a), 0); q = o + r * R; M = plane(A, q, ex * s_, r * s_); B.save(); B.concat(sk(M)); B.drawPath(p, fx.P(INK, .85 * al, 13, 'round')); B.drawPath(p, fx.P(mixc('#f2a52c', '#ffe08a', .35 + .5 * c.k), al)); B.restore()
# one light becomes many: the picture splits, splits again, and on every beat some of the sixteen pictures change
WL = ('pn_duo', 'pn_side', 'pn_front', 'raise_', 'solo_front', 'crew', 'pn_dj', 'solo_low'); PITCH = lambda z: 1080 - 230 * ez((1 - z) / .42)
def mos(f):
    e = lambda t, w=6.: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(min(max((f - t + w) / (2 * w), 0.), 1.)); a, b, d = e(3672), e(3696), e(3739, 8.); z = 1. * (1 - a) + .5 * a; z = z * (1 - b) + .25 * b; X, Y = 960 + 960 * a, a; z = math.exp(math.log(z) * (1 - d)); return X * (1 - d) + 960 * d, 540 + PITCH(z) / 2 * Y * (1 - d), z
def wall():
    o = [dict(s='pn_low', a=0, q=cell(0, 0), full=True, beat=0., on=3648, off=3760)]; r = np.random.default_rng(8); C = [(i, j) for j in range(-1, 3) for i in range(-1, 3) if (i, j) != (0, 0)]; cur = {}
    first = {(1, 0): 'pn_duo', (0, 1): 'pn_side', (1, 1): 'solo_front'}
    for k, t in enumerate((3654, 3696, 3708, 3720, 3732)):
        for n, (i, j) in enumerate(C):
            if k == 0: new = first.get((i, j)) or WL[(n * 3 + 1) % 8]
            elif (n * 7 + k) % 4: continue
            else: near = {cur[q][1] for q in cur if abs(q[0] - i) + abs(q[1] - j) == 1}; new = [w for w in WL[k + n:] + WL[:(k + n) % 8] + WL if w not in near and w != cur[(i, j)][1]][0]
            if (i, j) in cur: q = cur[(i, j)][0]; q['off'] = t
            q = dict(s=new, a=0, q=cell(i, j), full=True, beat=0., lo=True, on=t if k else (3662 if i in (0, 1) and j in (0, 1) else 3690), off=3760, mv=lambda z, j=j: (0., j * (PITCH(z) - 1080))); cur[(i, j)] = (q, new); o.append(q)
    return o
shot(3648, Board(3648, 3752, wall(), mos), fin=dict(WAMT=0.))
shot(3744, 'pn_side', a=0, tr=('zoom', 4, 4, dict(G=(960, 520, 1.1))), fin=punch(3744, .014)); shot(3792, 'pn_low', a=48, fin=punch(3792, .014)); shot(3840, 'pn_crane', a=0, tr=('whip', 4, 3, dict(G=(-1., 0., 0, 0))), fin=punch(3840, .012)); shot(3888, 'pn_duo', a=48, fin=punch(3888, .014)); shot(3912, 'pn_djc', a=48, fin=punch(3912, .014)); shot(3936, 'pn_back', a=0, fin=punch(3936, .012))
# =============================================================== bridge: weightless
shot(4032, 'dream_orbit', a=0, tr=('fade', 14, 8), fin=dict(SC=1.012)); shot(4152, 'dream_close', a=0, tr=('fade', 6, 6), fin=dict(SC=1.012)); shot(4224, 'wh_ride', a=0, tr=('fade', 6, 6), fin=dict(SC=1.012)); shot(4320, 'throw', a=0, tr=('fade', 7, 7), fin=dict(SC=1.012))
O += [(4032, 4158, lambda c: echo(c.B(), 'dream_orbit', c.cut.sfo('dream_orbit', c.f), c.fin, sun=True, gaps=(24, 16, 8), al=.55 * ez((c.f - 4040) / 20.) * (1 - ez((c.f - 4146 + .5) / 12.))))]
@over(4322, 4380)
def c6(c): cap(c.L(), '5:58 AM', 78, 168, c.f - 4326, 50, 44, 'gold', 8); cap(c.L(), 'TIME TO GIVE IT BACK.', 78, 244, c.f - 4332, 44, 36, 'cream', 9)
# =============================================================== final: the new day
shot(4416, 'dawnwave', a=0, fin=punch(4416, .008)); shot(4512, 'pd_front', a=0, tr=('zoom', 4, 4, dict(G=(960, 560, 1.3))), fin=punch(4512, .014, 12.))
def marks(n):
    o = {}
    for p in glob.glob(f'plates/{n}_[0-9]*.json') or (glob.glob(f'{os.environ["ALT"]}/{n}_[0-9]*.json') if os.environ.get('ALT') else []): j = json.load(open(p)); o.update({j['f0'] + i: m for i, m in enumerate(j['m'])})
    return o
LENS = json.load(open('cams/lens.json'))
def align(n, a, k, cx=960., foot_=912., size=655.):
    """same size and same place in every world, so that only the world changes behind him"""
    M = marks(n)
    if not M: return dict(SC=1.012)
    g = [M[min(M, key=lambda q: abs(q - a - i))] for i in range(k)]; x = np.mean([m['hips'][0] for m in g]); y1 = np.mean([max(m['footL'][1], m['footR'][1]) for m in g]) + 14; zz = np.mean([m['hips'][2] for m in g]); full = 1.80 * 1920. * LENS[n] / 36. / zz                       # his height in pixels
    z = size / full; ok = lambda z: abs(cx - 960 - (x - 960) * z) <= 960 * (z - 1) and 138 <= 138 + 0 * z and (540 - (442 * z) + (foot_ - 540 - (y1 - 540) * z)) <= 138 and (540 + (442 * z) + (foot_ - 540 - (y1 - 540) * z)) >= 942
    z = max(z, 1.0)
    while not ok(z) and z < 2.2: z += .01
    return dict(SC=z, OFS=(cx - 960 - (x - 960) * z, foot_ - 540 - (y1 - 540) * z))
def world(t, n, k):
    a = t - 4608; D = {}; shot(t, n, a=a, fin=lambda f: dict(D.setdefault(0, align(n, a, k))))
for t, n, k in ((4608, 'solo_front', 24), (4632, 'wa_front', 24), (4656, 'crew', 12), (4668, 'pd_front', 12), (4680, 'solo_front', 12), (4692, 'wa_front', 12)): world(t, n, k)
shot(4704, 'pd_crane', a=0, fin=punch(4704, .012)); shot(4752, 'pd_low', a=48, fin=punch(4752, .014)); shot(4776, 'pd_feet', a=0, fin=punch(4776, .016)); shot(4800, 'wh_fly', a=0, tr=('zoom', 4, 4, dict(G=(960, 480, 1.2))), fin=punch(4800, .008)); shot(4896, 'wa_front', a=0, tr=('whip', 4, 3, dict(G=(1., 0., 0, 0))), fin=punch(4896, .012)); shot(4944, 'wa_back', a=48, fin=punch(4944, .012))
O += [(4896, 4944, lambda c: echo(c.B(), 'wa_front', c.sf, c.fin, al=.8 * ez((c.f - 4902) / 8.)))]
# =============================================================== the end: the cover
def f_out(f): g = ez((f - 5046) / 26.); return dict(SC=1.0, WIN=(118 * g, 138 - 22 * g, W - 118 * g, H - 138 + 8 * g), FADE=ez((f - 5206) / 24.))
shot(4992, 'outro', a=0, tr=('fade', 8, 6), fin=f_out)
@over(5030, N)
def o_end(c):
    f, m = c.f, c.m; g = ez((f - 5046) / 26.); x0 = 118 * g; lc = c.L(); out = 1 - ez((f - 5206) / 24.)
    if f >= 5066: rv = ez((f - 5066) / 30.); fx.wave(lc, m['sun'][0] + 27, W - x0 + 2, m['sun'][1] + 3, (.55 + .45 * rv) * (1 + .16 * c.k), rv, w=9., amp=.47)
    if f >= 5050: title2(lc, 'GOLDEN HOUR', 960, 106, 204, 0, f - 5056, 0., dict(cs=('#ffe08a', '#f5bc3e', '#e79a2a'), side=('#120a1c', '#120a1c'), dot='#e79a2a', ink='#120a1c', hl='#fff0b8'), depth=.02, tr=.022, skew=0.)
    a = ez((f - 5072) / 10.)
    if a > 0: p, w_, h_ = fx.textpath('OMAR', 'jost-900', 60, 3); lc.save(); lc.translate(W - x0 - 24 - w_ / 2, 262 - 10 * (1 - a)); lc.drawPath(p, fx.P('#1a0f16', a)); lc.restore(); p, w_, h_ = fx.textpath('POP HOUSE ANTHEM', 'jost-800', 46, 5); lc.save(); lc.translate(960, H - 62); lc.drawPath(p, fx.P('#e8b33a', ez((f - 5078) / 12.))); lc.restore()
CUT = Cut(N, T, O, lib='film4', aud='aud_full.npz' if os.path.exists('aud_full.npz') else 'aud.npz', song='guide.wav' if os.path.exists('guide.wav') else None, ss=0.); CUT.name = 'cutfull'

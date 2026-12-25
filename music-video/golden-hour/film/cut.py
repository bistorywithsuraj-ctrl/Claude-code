"""The edit: clean plates + transitions + lettering + black paper mat -> finished frames"""
import os, sys, json, glob, math, subprocess as sp, importlib, time
os.environ.setdefault('THREADS', '1')
import numpy as np, skia, fx
from scene import Eng, compose, Audio, mgl
ez = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.), 1.)); eo = lambda t, p=3: 1 - (1 - min(max(t, 0.), 1.)) ** p; W, H = 1920, 1080
LUMV = np.array([.2126, .7152, .0722], 'f4')
def ring(t, amp, n=9., per=5.5): return 0. if t < 0 else amp * math.exp(-t / (n / 3.)) * math.sin(2 * math.pi * t / per) * min(t / 1.5, 1.)
ALT = os.environ.get('ALT', '')                                       # preview only: folder with single test frames
class Clip:
    """sequential reader for one shot's plates"""
    def __init__(s, name, d='plates'):
        s.n = name
        if name.endswith('@2'):                                                  # half-size copy (mkhalf.py) for small pictures
            s.n = name = name[:-2]; d = d + '_h' if glob.glob(f'{d}_h/{name}_[0-9]*.json') else d
        s.P = []
        for p in sorted(glob.glob(f'{d}/{name}_[0-9]*.json')): j = json.load(open(p)); s.P.append((j['f0'], j['f1'], p[:-5], j['m']))
        assert s.P or ALT, 'no plates for ' + name; s.p = None; s.at = None; s.c = {}
    def alt(s, f):
        """preview only: the nearest single test frame"""
        P = [(abs(j['f0'] - f), p[:-5], j) for p in glob.glob(f'{ALT}/{s.n}_[0-9]*.json') for j in [json.load(open(p))]] + [(min(abs(a - f), abs(b - 1 - f)), None, (a, b)) for a, b, _, _ in s.P]; assert P, 'nothing for ' + s.n; _, p, j = min(P, key=lambda q: q[0])
        if p is None: return s.get(min(max(f, j[0]), j[1] - 1))
        if p not in s.c: o = [np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', p + e, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', q, '-']), t).reshape(H, W, n) for e, q, t, n in (('.mkv', 'rgb48le', '<u2', 3), ('_m.mkv', 'gray', 'u1', 1))]; s.c[p] = np.concatenate([o[0], o[1].astype('u2') * 257], 2)
        return s.c[p], j['m'][0]
    def _open(s, k, f):
        s.close(); a, b, p, _ = s.P[k]; w = s.wh = getattr(s, 'wh', None) or tuple(map(int, sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p + '.mkv'], text=True).strip().split(',')[:2])); ss = ['-ss', '%.4f' % ((f - a) / 24. - .01)] if f > a else []
        s.p = [sp.Popen(['ffmpeg', '-v', 'fatal', '-threads', '1', *ss, '-i', p + e, '-f', 'rawvideo', '-pix_fmt', q, '-'], stdout=sp.PIPE, bufsize=1 << 24) for e, q in (('.mkv', 'rgb48le'), ('_m.mkv', 'gray'))]; s.at = (k, f)
    def close(s):
        for q in s.p or []: q.stdout.close(); q.kill(); q.wait()
        s.p = None
    def get(s, f):
        if ALT and not any(q[0] <= f < q[1] for q in s.P): return s.alt(f)
        f = min(max(int(f), s.P[0][0]), s.P[-1][1] - 1); k = [i for i, q in enumerate(s.P) if q[0] <= f < q[1]][0]
        if f not in s.c:
            if s.at is None or s.p is None or s.at[0] != k or not (0 <= f - s.at[1] < 12): s._open(k, f)
            w, h = s.wh
            while True:
                a = s.p[0].stdout.read(w * h * 6); m = s.p[1].stdout.read(w * h); g = s.at[1]; s.at = (k, g + 1); assert len(a) == w * h * 6, (s.n, f, len(a))
                if g == f: break
            if len(s.c) > getattr(s, 'keep', 1): s.c.pop(next(iter(s.c)))
            q = np.empty((h, w, 4), '<u2'); q[..., :3] = np.frombuffer(a, '<u2').reshape(h, w, 3); q[..., 3] = np.frombuffer(m, 'u1').reshape(h, w).astype('u2') * 257; s.c[f] = q
        return s.c[f], s.P[k][3][f - s.P[k][0]]
class Cut:
    """T: list of dict(t=start, s=shot or function, a=source frame at t, sp=speed, fin=dict or f->dict, tr=(kind, before, after, params)); O: list of (f0, f1, function(c))"""
    def __init__(s, n, T, O=(), lib='shots', aud='aud.npz', song=None, ss=0., d='plates'): s.n, s.T, s.O, s.lib, s.audf, s.song, s.ss, s.d = n, sorted(T, key=lambda q: q['t']), list(O), lib, aud, song, ss, d; s.E = None; s.C = {}; s.now = 0
    def srcf(s, e, f): return e.get('a', e['t']) + (f - e['t']) * e.get('sp', 1)
    def sfo(s, n, f):
        """source picture of shot n at film time f - also while the change to the next shot runs, when c.sf already belongs to the new one"""
        i = min((i for i, e in enumerate(s.T) if e['s'] == n), key=lambda i: max(s.span(i)[0] - f, f - s.span(i)[1] + 1, 0)); return s.srcf(s.T[i], f)
    def push(s, L, f):
        """a zoom out of a shot carries its letters along (L.save() first)"""
        for e in s.T:
            tr = e.get('tr')
            if tr and tr[0] == 'zoom' and e['t'] - tr[1] <= f < e['t'] and isinstance(tr[3], dict): x, y, z = tr[3]['G'][:3]; k = math.exp(ez((f - (e['t'] - tr[1]) + .5) / (tr[1] + tr[2])) * z); L.translate(x, y); L.scale(k, k); L.translate(-x, -y)
    def span(s, i): e = s.T[i]; nx = s.T[i + 1] if i + 1 < len(s.T) else None; return e['t'] - (e['tr'][1] if 'tr' in e else 0), (nx['t'] + (nx['tr'][2] if 'tr' in nx else 0) if nx else s.n)
    def need(s):
        """frames wanted from every shot"""
        o = {}
        for i, e in enumerate(s.T):
            a, b = s.span(i); L = [(e['s'], s.srcf(e, a), s.srcf(e, b - 1) + 1)] if isinstance(e['s'], str) else e['s'].need(a, b)
            for n, x, y in L: q = o.get(n, (10 ** 9, -1)); o[n] = (min(q[0], math.floor(x)), max(q[1], math.ceil(y)))
        return o
    def clip(s, n):
        c = s.C.get(n) or s.C.setdefault(n, Clip(n, s.d)); c.last = s.now; return c
    def open(s):
        import engine, post2; engine.PO.FINAL, engine.PO.TRANS = post2.FINAL, post2.TRANS; s.E = E = Eng(W, H, edit=True); s.A = Audio(s.audf); s.up = [E.c.texture((W, H), 4, dtype='nu2') for _ in range(2)]; [setattr(t, 'filter', (mgl.LINEAR, mgl.LINEAR)) for t in s.up]; [setattr(t, a, False) for t in s.up for a in ('repeat_x', 'repeat_y')]
    lum = [0., 0.]
    def tex(s, i, e, f):
        if isinstance(e['s'], str): q, m = s.clip(e['s']).get(round(s.srcf(e, f)))
        else: q, m = e['s'].draw(s, f)
        if 'popin' in e: a, b = e['popin']; q = q.copy(); q[:a, :, 3] = 0; q[b:, :, 3] = 0                                          # rows in which he may break out of the picture
        s.lum[i] = float((q[138:942:8, ::8, :3] @ LUMV).mean()) / 65535.; s.up[i].write(np.ascontiguousarray(q[::-1]).tobytes()); return s.up[i], m
    def frame(s, f):
        if s.E is None: s.open()
        s.now = f; [(c.close(), c.c.clear()) for c in s.C.values() if c.p and abs(f - getattr(c, 'last', f)) > 3]
        E = s.E; i = max(k for k, e in enumerate(s.T) if s.span(k)[0] <= f); e = s.T[i]; g = lambda q: (q(f) if callable(q) else dict(q)) if q else {}; tr = e.get('tr'); fin = g(e.get('fin'))
        if tr and f < e['t'] + tr[2] and i > 0:
            p = s.T[i - 1]; t = (f - (e['t'] - tr[1]) + .5) / (tr[1] + tr[2]); t0, m0 = s.tex(0, p, f); t1, m1 = s.tex(1, e, f); k = {'fade': 0, 'iris': 1, 'slide': 2, 'whip': 3, 'zoom': 4}[tr[0]]; q = tr[3] if len(tr) > 3 else {}; mv = ez(t)
            G = q(m0, m1) if callable(q) else q.get('G', (0, 0, 0, 0)); T = {0: mv, 1: t ** 1.8, 2: eo(t, 2.4), 3: mv, 4: mv}[k]
            if k == 3: G = (*G[:2], 6 * t * (1 - t) / (tr[1] + tr[2]) * .9, 0)
            if k == 4: G = (G[0] / W, 1 - G[1] / H, G[2], 6 * t * (1 - t) / (tr[1] + tr[2]) * .6)
            E.full(E.p['TRANS'], E.pf, dict(P0=t0, P1=t1), RES=(float(W), float(H)), PXS=1., KIND=k, T=float(T), G=tuple(map(float, G))); tx = E.pic; m = m1 if t > .5 else m0; F0 = g(p.get('fin'))
            fin = {k_: (tuple(np.array(F0.get(k_, d)) * (1 - mv) + np.array(fin.get(k_, d)) * mv) if isinstance(d, tuple) else F0.get(k_, d) * (1 - mv) + fin.get(k_, d) * mv) for k_, d in dict(SC=1., ROT=0., OFS=(0., 0.), LIFT0=0., WIN=(0., 138., 1920., 942.), WAMT=1., FADE=0., WSAT=1., VIG=.32, SAT=1.10).items()}
            if k == 4: now = float((np.frombuffer(E.pf.read(components=4, dtype='f2'), 'f2').reshape(H, W, 4)[H - 942:H - 138:8, ::8, :3].astype('f4') @ LUMV).mean()); fin['GAIN'] = float(np.clip(((s.lum[0] * (1 - mv) + s.lum[1] * mv) / max(now, 1e-3)) ** .8, .6, 1.5))      # a dive into the sun must not flash: brightness goes evenly from one picture to the other
        else: tx, m = s.tex(0, e, f)
        fin.setdefault('WSAT', 1.); fin.setdefault('GAIN', 1.); L = [None, None]; c = type('C', (), {})(); c.f, c.m, c.k, c.cut, c.e, c.fin = f, m, s.A.kick(f), s, e, fin; c.sf = s.srcf(e, f) if isinstance(e['s'], str) else f; c.B = lambda: s._l(L, 0); c.L = lambda: s._l(L, 1)
        for o in s.O:
            if o[0] <= f < o[1]: s.blurred(c, o[2], o[3], L) if len(o) > 3 else o[2](c)
        return compose(E, L, fin, tx)
    def _l(s, L, i): L[i] = L[i] or fx.Layer(); return L[i].c
    def blurred(s, c, fn, k, L, sh=.42):
        """moving letters get the same motion blur as the picture: the mean of k moments"""
        A = [None, None]; tl = s.__dict__.setdefault('tl', [fx.Layer(), fx.Layer()]); sp_ = c.e.get('sp', 1) if isinstance(c.e['s'], str) else 1
        for j in range(k):
            d = ((j + .5) / k - .5) * sh; use = [False, False]; q = type('C', (), {})(); q.__dict__.update(c.__dict__); q.f, q.sf = c.f + d, c.sf + d * sp_
            def cv(i):
                if not use[i]: use[i] = True; tl[i].c.save(); tl[i].c.clear(0)
                return tl[i].c
            q.B, q.L = (lambda: cv(0)), (lambda: cv(1)); fn(q)
            for i in (0, 1):
                if use[i]: tl[i].c.restoreToCount(1); tl[i].s.flushAndSubmit(); A[i] = tl[i].a.astype('u2') if A[i] is None else np.add(A[i], tl[i].a, out=A[i])
        for i in (0, 1):
            if A[i] is not None: a = ((A[i] + k // 2) // k).astype('u1'); g = skia.Surface(a, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType); s._l(L, i).drawImage(g.makeImageSnapshot(), 0, 0)
    def make(s, out, f0=0, f1=None, crf=16, preset='slow', extra=(), procs=4, chunk=8):
        """all frames in order through 4 workers into one encode"""
        f1 = f1 or s.n; mod = os.path.splitext(os.path.basename(sys.modules[s.__module__].__file__))[0]; sh = f'/dev/shm/gh{os.getpid()}'; os.makedirs(sh, exist_ok=True); ch = [(a, min(a + chunk, f1)) for a in range(f0, f1, chunk)]; w = [sp.Popen([sys.executable, 'cut.py', 'work', s.name, sh, str(k), str(procs), str(f0), str(f1), str(chunk)]) for k in range(procs)]
        au = ['-ss', '%.5f' % (s.ss + f0 / 24.), '-t', '%.5f' % ((f1 - f0) / 24.), '-i', s.song, '-c:a', 'aac', '-b:a', '256k'] if s.song else []; p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', *au, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.0', '-preset', preset, '-crf', str(crf), '-maxrate', '20M', '-bufsize', '25M', '-g', '96', '-bf', '3', '-refs', '3', '-movflags', '+faststart', *extra, out], stdin=sp.PIPE)
        for a, b in ch:
            q = f'{sh}/{a:06d}.raw'
            while not os.path.exists(q):
                time.sleep(.02); assert all(x.poll() in (None, 0) for x in w), 'a worker stopped'
            with open(q, 'rb') as h: p.stdin.write(h.read())
            open(q[:-4] + '.gone', 'w').close(); os.remove(q)
        p.stdin.close(); r = p.wait(); [x.wait() for x in w]; [os.remove(f'{sh}/{x}') for x in os.listdir(sh)]; os.rmdir(sh); assert r == 0
if __name__ == '__main__':
    if sys.argv[1] == 'work':
        n, sh, k, P, f0, f1, ch = sys.argv[2], sys.argv[3], *map(int, sys.argv[4:9]); C = importlib.import_module(n).CUT
        for j, a in enumerate(range(f0, f1, ch)):
            if j % P != k: continue
            while a > f0 + ch * P * 2 and not os.path.exists(f'{sh}/{a - ch * P * 2:06d}.gone'): time.sleep(.05)
            h = open(f'{sh}/{a:06d}.tmp', 'wb'); [h.write(C.frame(min(max(f, 0), C.n - 1)).tobytes()) for f in range(a, min(a + ch, f1))]; h.close(); os.replace(f'{sh}/{a:06d}.tmp', f'{sh}/{a:06d}.raw')
    else:
        C = importlib.import_module(sys.argv[1]).CUT; import cv2
        if sys.argv[2] == 'still': [cv2.imwrite(f'out/{sys.argv[1]}_{f:05d}.png', C.frame(f)[..., ::-1]) for f in map(int, sys.argv[3].split(','))]
        else: t = time.time(); C.make(sys.argv[2], *map(int, sys.argv[3:5])); print(round(time.time() - t, 1), 's')

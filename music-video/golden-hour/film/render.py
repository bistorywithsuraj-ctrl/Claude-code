"""clean plates: python3 render.py shot f0 f1 [N]  ->  plates/shot_f0.mkv (picture, 10 bit 4:4:4), _m.mkv (hero mask), .json (positions of things on screen)"""
import sys, os, json, subprocess as sp
os.environ.setdefault('THREADS', '1'); [os.environ.setdefault(k, '1') for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import importlib, time, numpy as np
LONG = dict(st_feet=(.50, 14), st_upb=(.80, 12), st_up=(.80, 12), tunnel=(.45, 16))              # shots with stairs rushing by: longer shutter, more moments, so that the steps do not shimmer
def enc(p, fmt, W, H, pf, crf): return sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', fmt, '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', pf, '-x264-params', 'threads=2:keyint=24', p], stdin=sp.PIPE)
def job(E, G, name, f0, f1, N=8, lib=None, aud=None, d='plates'):
    b = f'{d}/{name}_{f0:05d}'
    if os.path.exists(b + '.json') and json.load(open(b + '.json'))['f1'] >= f1: return 0
    S, fr = lib.SHOTS[name][0](E, aud); sh, N = LONG.get(name, (S.cfg.get('shutter', .42), N)) if N > 2 else (LONG.get(name, (.42,))[0], N); t = time.time(); W, H = E.W, E.H; A, B = enc(f'{b}.t{os.getpid()}.mkv', 'rgb48le', W, H, 'yuv444p10le', 9), enc(f'{b}.t{os.getpid()}_m.mkv', 'gray', W, H, 'gray', 8); M = []
    for f in range(f0, f1):
        S.frame(fr, float(f), N, sh, fin='plate'); q = np.frombuffer(E.pf.read(components=4, dtype='f2'), 'f2').reshape(H, W, 4)[::-1].astype('f4'); np.clip(q, 0, 1, q); A.stdin.write((q[..., :3] * 65535 + .5).astype('<u2').tobytes()); B.stdin.write((q[..., 3] * 255 + .5).astype('u1').tobytes()); M.append({k: np.round(np.atleast_1d(v), 2).tolist() for k, v in S.m2.items()})
    for q in (A, B): q.stdin.close(); assert q.wait() == 0
    os.replace(f'{b}.t{os.getpid()}.mkv', b + '.mkv'); os.replace(f'{b}.t{os.getpid()}_m.mkv', b + '_m.mkv'); json.dump(dict(f0=f0, f1=f1, m=M), open(f'{b}.t{os.getpid()}.json', 'w')); os.replace(f'{b}.t{os.getpid()}.json', b + '.json'); return time.time() - t
if __name__ == '__main__':
    import scene as G; lib = importlib.import_module(os.environ.get('LIB', 'shots')); E = G.Eng(int(os.environ.get('RW', 1920)), int(os.environ.get('RW', 1920)) * 9 // 16); aud = G.Audio(os.environ.get('AUD', 'aud.npz'))
    for a in sys.argv[1:]: n, f0, f1 = a.split(':'); t = job(E, G, n, int(f0), int(f1), int(os.environ.get('N', 8)), lib, aud, os.environ.get('PD', 'plates')); print(a, round(t, 1), flush=True)

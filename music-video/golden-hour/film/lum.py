"""does the brightness pump? python3 lum.py [shot...] : biggest change of the average brightness from picture to picture and over 4 pictures, in % (whole picture, and the worst quarter-size region)"""
import sys, os, glob, json, numpy as np, subprocess as sp
D = os.environ.get('PD', 'plates'); N = sys.argv[1:] or sorted({os.path.basename(p)[:-11] for p in glob.glob(f'{D}/*_[0-9]*.json')}); R = []
for n in N:
    x, F = [], []
    for p in sorted(glob.glob(f'{D}/{n}_[0-9]*.json')): r = sp.run(['ffmpeg', '-v', 'error', '-i', p[:-5] + '.mkv', '-vf', 'crop=iw:ih*804/1080:0:ih*138/1080,scale=16:8:flags=area,format=gray16le', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; a = np.frombuffer(r, '<u2').reshape(-1, 8, 16) / 65535.; x.append(a); f0 = json.load(open(p))['f0']; F += range(f0, f0 + len(a))
    if not x: continue
    x = np.concatenate(x); F = np.array(F); ok1 = np.diff(F) == 1; ok4 = F[4:] - F[:-4] == 4
    if len(x) < 6: continue
    w = x.mean((1, 2)); q = x.reshape(len(x), 2, 4, 4, 4).mean((2, 4)); d1 = abs(np.diff(w)) / w[:-1] * 100; d1 = d1[ok1]; d4 = (abs(w[4:] - w[:-4]) / w[:-4] * 100)[ok4]; e4 = (abs(q[4:] - q[:-4]) / (q[:-4] + .02) * 100)[ok4]; R.append((n, d1.max(), d4.max(), e4.max(), int(F[int(np.argmax(d1))])))
for r in sorted(R, key=lambda r: -r[2]): print('%-12s one picture %4.1f %%  four pictures %4.1f %%  worst region %5.1f %%  (frame %d)' % r)

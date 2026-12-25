"""where he breaks out over the black bars: do things in front of him cut holes into him there?  python3 bites.py [shot...]   -> share of narrow gaps in his outline inside the bars, worst frame of every shot"""
import sys, os, glob, json, subprocess as sp, numpy as np, cv2
D = os.environ.get('PD', 'plates'); N = sys.argv[1:] or sorted({os.path.basename(p)[:-11] for p in glob.glob(f'{D}/*_[0-9]*.json')}); R = []
for n in N:
    b = (0., None, None)
    for p in sorted(glob.glob(f'{D}/{n}_[0-9]*.json')):
        j = json.load(open(p)); r = sp.run(['ffmpeg', '-v', 'error', '-i', p[:-5] + '_m.mkv', '-vf', "select='not(mod(n,4))',scale=960:540:flags=area,format=gray", '-vsync', '0', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; a = np.frombuffer(r, 'u1').reshape(-1, 540, 960)
        for i, m in enumerate(a):
            for nm, z in (('top', m[50:68]), ('bottom', m[472:491])):
                h = (z > 128).astype('u1')
                if h.sum() < 60: continue
                c = cv2.morphologyEx(cv2.copyMakeBorder(h, 0, 0, 40, 40, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, np.ones((1, 33), 'u1'))[:, 40:-40]; q = float((c & (1 - h)).sum()) / h.sum()
                if q > b[0]: b = (q, j['f0'] + i * 4, nm)
    if b[1] is not None: R.append((n, *b))
for r in sorted(R, key=lambda r: -r[1]): print('%-12s %5.1f %%  frame %d  %s' % (r[0], r[1] * 100, r[2], r[3]))

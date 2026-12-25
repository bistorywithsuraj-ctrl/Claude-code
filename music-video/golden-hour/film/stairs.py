"""how far do stair edges move from picture to picture, against the distance between two steps?  python3 stairs.py plate.mkv x0 x1 y0 y1   (0..1 of the picture)
   near 0 = calm, above about 0.35 = the eye may see them jump or run backwards"""
import sys, subprocess as sp, numpy as np, json
p = sys.argv[1]; r = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'json', p], stdout=sp.PIPE).stdout)['streams'][0]; W, H = r['width'], r['height']
x = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'format=gray16le', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout, '<u2').reshape(-1, H, W) / 65535.
x0, x1, y0, y1 = [float(v) for v in sys.argv[2:6]]; q = x[:, int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]; n = q.shape[1]; b = 6; hh = n // b
for k in range(b):
    s = q[:, k * hh:(k + 1) * hh].mean(2); s = s - np.array([np.convolve(np.pad(v, 12, 'edge'), np.ones(25) / 25, 'valid') for v in s]); a = np.array([np.correlate(v, v, 'full')[hh - 1:] for v in s]).mean(0); a /= a[0] + 1e-12; m = [i for i in range(2, len(a) - 1) if a[i] > a[i - 1] and a[i] >= a[i + 1] and a[i] > .15]; per = m[0] if m else 0; D = []
    for i in range(len(s) - 1): c = np.correlate(s[i + 1], s[i], 'full'); L = max(3, per); c = c[hh - 1 - L:hh + L]; D.append(int(np.argmax(c)) - L)
    print(f'band {k}: steps every {per} px, move per picture {np.mean(D):+.1f} px (min {min(D)}, max {max(D)})' + (f' = {abs(np.mean(D)) / per:.2f} of a step' if per else ''))

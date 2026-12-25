"""does a compressed copy 'breathe'?  python3 pulse.py copy.mp4 [master.mp4]
   change of the coding error from one picture to the next, only where the master itself is calm; listed at the refresh pictures (keyframes) and elsewhere"""
import sys, subprocess as sp, numpy as np
W, H, B = 960, 540, 20
def dec(p): return sp.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-i', p, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=W * H * 4)
def keys(p):
    o = sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', p], stdout=sp.PIPE, text=True).stdout.split()
    return {round(float(l.split(',')[0]) * 24) for l in o if 'K' in l.split(',')[1]}
def main(c, m):
    K = keys(c); a, b = dec(c), dec(m); n = 0; R = []; pa = pb = None; bl = lambda z: z.reshape(H // B, B, W // B, B).mean((1, 3))
    while True:
        x, y = a.stdout.read(W * H), b.stdout.read(W * H)
        if len(x) < W * H or len(y) < W * H: break
        x = np.frombuffer(x, 'u1').reshape(H, W).astype('f4'); y = np.frombuffer(y, 'u1').reshape(H, W).astype('f4')
        if pa is not None:
            calm = bl(np.abs(y - pb)) < .8; e = bl(np.abs((x - pa) - (y - pb))); s = np.abs(bl((x - pa) - (y - pb)))      # e: fine change (texture comes and goes), s: change of the brightness of a whole tile
            if calm.mean() > .08: R.append((n, n in K, float(e[calm].mean()), float(np.quantile(e[calm], .95)), float(np.quantile(s[calm], .95)), float(calm.mean())))
        pa, pb = x, y; n += 1
    R = np.array(R); k = R[:, 1] > 0
    f = lambda r: f'fine {r[:, 2].mean():.2f}  strongest tiles {r[:, 3].mean():.2f} (max {r[:, 3].max():.2f})  brightness of tiles {r[:, 4].mean():.2f} (max {r[:, 4].max():.2f})'
    print(c.split('/')[-1], n, 'pictures,', len(R), 'with calm areas'); print('  refresh pictures', int(k.sum()), f(R[k]) if k.any() else ''); print('  all others      ', int((~k).sum()), f(R[~k]))
    q = R[k][np.argsort(-R[k][:, 3])][:12]; print('  strongest refreshes (film frame, fine, tiles, brightness, calm share):', [(int(r[0]) - 2, *(round(float(v), 2) for v in r[2:6])) for r in q])
main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'out/film.mp4')

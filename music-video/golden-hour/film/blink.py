"""local blinking: spots that go A-B-A from picture to picture.  python3 blink.py film.mp4 [first last]
   for every scene: mean blink over the picture, the worst 48x48 tile and where/when it is"""
import sys, os, numpy as np, subprocess as sp
from concurrent.futures import ProcessPoolExecutor as PX
W, H, B = 960, 540, 24
def rd(p, a, n):
    r = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.5f' % max(0, (a - .25) / 24), '-i', p, '-frames:v', str(n), '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout
    return np.frombuffer(r, 'u1').reshape(-1, H, W).astype('f4')
def work(a):
    p, x, n = a; F = rd(p, x, n + 2); out = []
    for i in range(len(F) - 2):
        p0, p1, p2 = F[i], F[i + 1], F[i + 2]; d1, d2 = p1 - p0, p1 - p2; s = np.where(d1 * d2 > 0, np.minimum(abs(d1), abs(d2)), 0.); s = np.maximum(s - abs(p2 - p0), 0.)      # up and back again
        t = s[:H // B * B, :W // B * B].reshape(H // B, B, W // B, B).mean((1, 3)); out.append((x + i + 1, float(s.mean()), t.astype('f2')))
    return out
if __name__ == '__main__':
    p = sys.argv[1]; n = int(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], stdout=sp.PIPE).stdout.decode().strip().strip(',')); off = int(os.environ.get('OFF', 0))
    a, b = (int(sys.argv[2]) - off, int(sys.argv[3]) - off) if len(sys.argv) > 3 else (0, n); J = [(p, x, min(96, b - x - 2)) for x in range(a, b - 2, 96)]
    with PX(int(os.environ.get('PROCS', 2))) as E: R = [r for q in E.map(work, J) for r in q]
    f = np.array([r[0] for r in R]) + off; m = np.array([r[1] for r in R]); T = np.stack([r[2] for r in R]).astype('f4'); np.savez_compressed('out/blink.npz', f=f, m=m, T=T)
    import cutfull; cuts = [e['at'] if isinstance(e, dict) and 'at' in e else cutfull.CUT.span(i)[0] for i, e in enumerate(cutfull.CUT.T)] + [cutfull.CUT.n]; nm = [e['s'] if isinstance(e['s'], str) else type(e['s']).__name__ for e in cutfull.CUT.T]
    print('scene                     mean blink   worst tile (value, frame, x, y in 1080p)')
    for i in range(len(nm)):
        k = (f > cuts[i] + 1) & (f < cuts[i + 1] - 1)
        if k.sum() < 4: continue
        t = T[k]; q = np.median(np.sort(t, 0)[-max(3, len(t) // 4):], 0); y, x = np.unravel_index(q.argmax(), q.shape); j = t[:, y, x].argmax(); print(f'{cuts[i]:5d} {nm[i]:14s}  mean {m[k].mean():5.2f}  max {m[k].max():5.2f}   tile lasting {q.max():5.1f} at x {x * 2 * B + B}, y {y * 2 * B + B} (worst frame {f[k][j]}, {t[j, y, x]:.1f})')

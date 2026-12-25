"""where a compressed copy of the film may renew its whole picture without anyone seeing it:  python3 keys.py film.mp4  -> times in seconds, for ffmpeg -force_key_frames
   per cut: the last picture of the scene change that still changes a lot; a soft fade, or a change that leaves half of the picture still, gets none, because there the eye would see the renewal"""
import sys, subprocess as sp, numpy as np, cutfull, exp
def changes(p, W=320, H=180):
    q = sp.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=W * H * 8); o = [(0., 1.)]; a = None
    while len(b := q.stdout.read(W * H)) == W * H:
        b = np.frombuffer(b, 'u1').astype('i2'); o += [] if a is None else [(float(np.abs(b - a).mean()), float((np.abs(b - a).reshape(H, W)[:H // 10 * 10].reshape(H // 10, 10, W // 10, 10).mean((1, 3)) < .8).mean()))]; a = b
    return np.array(o).T                                                                    # by file picture: how much it changes, and how much of it stands still
D, S = changes(sys.argv[1]); K = []; note = []
for e in cutfull.CUT.T[1:]:
    t = e['t'] + exp.HEAD; a, b = (e['tr'][1], e['tr'][2]) if 'tr' in e else (0, 0); w = np.arange(max(1, t - int(a) - 1), min(len(D), t + int(b) + 2)); m = D[w].max()
    if m < 4: note.append(f"{e['t']} soft ({m:.1f})"); continue
    k = int(w[D[w] >= .6 * m][-1])
    if S[k] > .5: note.append(f"{e['t']} half still ({S[k]:.2f})"); continue
    K.append(k)
    if k != t: note.append(f"{e['t']}->{k - exp.HEAD}")
K = sorted(set(K)); print(len(K), 'renewals; moved or left out:', ', '.join(note), '; longest way between two:', max(np.diff([0] + K + [len(D)])), 'pictures', file=sys.stderr)
print(','.join('%.4f' % max(0, k / 24 - .01) for k in K))

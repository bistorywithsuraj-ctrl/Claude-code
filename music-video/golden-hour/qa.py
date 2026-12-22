"""checks on the finished MP4:  python3 qa.py demo.mp4"""
import sys, json, subprocess as sp, numpy as np, cv2
p = sys.argv[1]; j = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p], capture_output=True, text=True).stdout)
for s in j['streams']: print({k: s.get(k) for k in ('codec_name', 'profile', 'width', 'height', 'pix_fmt', 'r_frame_rate', 'nb_frames', 'duration', 'color_space', 'color_range', 'sample_rate', 'channels', 'bit_rate') if s.get(k)})
print('size MB', round(int(j['format']['size']) / 1e6, 1), 'duration', j['format']['duration'])
v = cv2.VideoCapture(p); G = []; M = []
while True:
    ok, f = v.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (320, 180), interpolation=cv2.INTER_AREA).astype('f4'); G.append(g); M.append(f.reshape(-1, 3).mean(0))
G = np.array(G); d = np.abs(np.diff(G, axis=0)).mean((1, 2)); m = G.mean((1, 2)); print('frames', len(G), 'mean luma', m.min().round(1), m.max().round(1)); print('identical neighbours', [i + 1 for i in np.nonzero(d < .05)[0]]); print('biggest changes', [(int(i) + 1, float(d[i].round(1))) for i in np.argsort(-d)[:22]])
# single-frame pops: a frame that differs from both neighbours while the neighbours agree
pop = [(i, round(float(min(d[i - 1], d[i]) - np.abs(G[i + 1] - G[i - 1]).mean()), 1)) for i in range(1, len(G) - 1)]; print('one-frame flashes', [q for q in pop if q[1] > 6])
# sound onsets against the cut
a = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '24000', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); print('audio s', len(a) / 24000, 'peak', float(np.abs(a).max()).__round__(3))
import scipy.signal as ss; lo = ss.sosfiltfilt(ss.butter(4, 110, 'low', fs=24000, output='sos'), a); e = np.sqrt(np.convolve(lo ** 2, np.ones(240) / 240, 'same')); de = np.maximum(0, np.diff(e[::120])); pk, _ = ss.find_peaks(de, height=np.percentile(de, 97), distance=60); print('kick frames', [round(float(q * 120 / 24000 * 24), 1) for q in pk])
# photosensitivity (WCAG / Harding style): opposing brightness swings of 10 %+ over a quarter of the picture, max 3 pairs a second
v = cv2.VideoCapture(p); R = []; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
while True:
    ok, f = v.read()
    if not ok: break
    c = lin(cv2.resize(f, (96, 54), interpolation=cv2.INTER_AREA).astype('f4') / 255); R.append(c @ np.array([.0722, .7152, .2126], 'f4'))
R = np.array(R); n, h, w = R.shape; T = np.zeros((n, h, w), 'i1'); ext = R[0].copy(); dirn = np.zeros((h, w), 'i1')
for i in range(1, n):                                                                          # per cell: a transition = moving 10 %+ away from the last turning point
    up = (R[i] - ext >= .10) & (np.minimum(R[i], ext) < .80) & (dirn != 1); dn = (ext - R[i] >= .10) & (np.minimum(R[i], ext) < .80) & (dirn != -1); T[i][up] = 1; T[i][dn] = -1
    dirn = np.where(up, 1, np.where(dn, -1, dirn)); keep = ((dirn == 1) & (R[i] > ext)) | ((dirn == -1) & (R[i] < ext)) | up | dn | (dirn == 0) & (np.abs(R[i] - ext) < 0); ext = np.where(keep, R[i], ext)
worst = []
for s in range(0, max(1, n - 24)): cnt = (np.abs(T[s:s + 24]).sum(0)) / 2; q = [k for k in range(1, 9) if (cnt >= k).mean() >= .25]; worst.append((max(q) if q else 0, s))
print('flash pairs in the worst second:', max(worst), '(limit 3)'); print('per second', [w_[0] for w_ in worst[::12]])

"""does the fine comic pattern shimmer when a player shrinks the picture?  Players shrink fast and roughly (4 neighbours only), so fine lines can come and go.
python3 shrink.py film.mp4 [step]     5 pictures in a row, every <step> pictures; prints the shimmer that only the shrinking adds, in grey levels (over 3 = visible)"""
import sys, subprocess as sp, numpy as np, cv2
p = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 48; W, H = 1920, 1080; Z = (.65, .5, .4, .333); cv2.setNumThreads(2)
r = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '3', '-i', p, '-vf', f"select='lt(mod(n,{step}),5)'", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=sp.PIPE); R = []; k = 0
while True:
    F = []
    for i in range(5):
        b = r.stdout.read(W * H)
        if len(b) < W * H: break
        F.append(np.frombuffer(b, 'u1').reshape(H, W))
    if len(F) < 5: break
    o = []
    for z in Z:
        w, h = int(W * z), int(H * z); a = np.stack([cv2.resize(f, (w, h), interpolation=cv2.INTER_LINEAR) for f in F]).astype('f4'); g = np.stack([cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA) for f in F]).astype('f4'); e = a - g; d = np.abs(np.diff(e, 2, axis=0)).mean(0) / 2; t = cv2.resize(d, (32, 18), interpolation=cv2.INTER_AREA); o += [float(d.mean()), float(np.sort(t.ravel())[-12:].mean())]
    R.append([k * step] + o); k += 1
R = np.array(R); print('pictures looked at', k * 5); [print(f'shrunk to {z:.2f}:  whole picture mean {R[:, 1 + 2 * i].mean():.2f}, worst scene {R[:, 1 + 2 * i].max():.2f};  strongest patches mean {R[:, 2 + 2 * i].mean():.2f}, worst scenes', [(int(R[j, 0]) - 2, round(R[j, 2 + 2 * i], 1)) for j in np.argsort(-R[:, 2 + 2 * i])[:8]]) for i, z in enumerate(Z)]

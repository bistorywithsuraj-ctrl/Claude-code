"""the whole film at a glance, four pictures a second, black bars cut off: python3 dense.py film.mp4 outdir [step]"""
import sys, os, subprocess as sp, numpy as np, cv2
F, O = sys.argv[1:3]; S = int(sys.argv[3]) if len(sys.argv) > 3 else 6; os.makedirs(O, exist_ok=True); W, H, C, R = 384, 161, 5, 12
p = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-i', F, '-vf', f'select=not(mod(n-2\\,{S})),crop=1920:804:0:138,scale={W}:{H}:flags=area:in_color_matrix=bt709:in_range=tv:out_range=pc', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE); k = 0; I = []; n = 0
def out():
    global I, n
    if I: I += [np.zeros((H, W, 3), 'u1')] * (C * R - len(I)); cv2.imwrite(f'{O}/{n:02d}.jpg', np.vstack([np.hstack(I[i:i + C]) for i in range(0, C * R, C)]), [1, 86]); n += 1; I = []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    z = np.frombuffer(b, 'u1').reshape(H, W, 3).copy(); t = str(k * S); cv2.putText(z, t, (4, 14), 0, .45, (0, 0, 0), 3, cv2.LINE_AA); cv2.putText(z, t, (4, 14), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); I.append(z); k += 1
    if len(I) == C * R: out()
out(); print(k, 'pictures on', n, 'sheets')

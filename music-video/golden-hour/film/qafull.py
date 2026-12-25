"""checks a finished video in 4 parallel parts: python3 qafull.py film.mp4 [cutfull]
   length, format, one-frame flashes, frames that stand still, black or broken frames, steady parts of the picture (flicker)"""
import sys, subprocess as sp, json, numpy as np, os
from concurrent.futures import ThreadPoolExecutor
V = sys.argv[1]; W, H = 320, 180
J = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', V], text=True)); v = [s for s in J['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in J['streams'] if s['codec_type'] == 'audio']; D = float(J['format']['duration'])
print(v['codec_name'], v.get('profile'), v.get('level'), v['width'], v['height'], v['r_frame_rate'], v['pix_fmt'], v.get('color_space'), '| sound', a and (a[0]['codec_name'], a[0]['sample_rate'], a[0]['duration'][:8]), '| %.3f s' % D, '| %.1f MB' % (int(J['format']['size']) / 1e6), '| %.1f Mbit/s' % (int(J['format']['bit_rate']) / 1e6))
n = round(D * 24); P = 4; cut = [round(n * i / P) for i in range(P + 1)]
def part(i):
    a, b = cut[i], cut[i + 1]; q = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', '%.4f' % max(a / 24. - .01, 0), '-i', V, '-frames:v', str(b - a), '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE); o = []
    while True:
        r = q.stdout.read(W * H)
        if len(r) < W * H: break
        o.append(np.frombuffer(r, 'u1').reshape(H, W).copy())
    return o
with ThreadPoolExecutor(P) as ex: F = np.array(sum(ex.map(part, range(P)), [])).astype('i2')
print('frames', len(F), 'wanted', n); L = F.reshape(len(F), -1).mean(1); d = np.abs(np.diff(F, axis=0)).reshape(len(F) - 1, -1).mean(1)
# one-frame flash: frame i differs from both neighbours while the neighbours are alike
d2 = np.abs(F[2:] - F[:-2]).reshape(len(F) - 2, -1).mean(1); fl = [i + 1 for i in range(len(d2)) if min(d[i], d[i + 1]) > 6 and d2[i] < .35 * min(d[i], d[i + 1])]; print('one-frame flashes', len(fl), fl[:20])
lum = [i + 1 for i in range(len(L) - 2) if min(abs(L[i + 1] - L[i]), abs(L[i + 1] - L[i + 2])) > 5 and (L[i + 1] - L[i]) * (L[i + 1] - L[i + 2]) > 0]; print('one-frame brightness blinks', len(lum), lum[:20])
st = [i + 1 for i in range(len(d)) if d[i] < .02]; print('frames that stand still', len(st), st[:12]); print('very dark frames', [i for i in range(len(L)) if L[i] < 3][:40])
# up-down brightness changes per second (3 or more big ones in a second would be a strobe)
sg = []; last = L[0]; dr = 0
for i in range(1, len(L)):
    if abs(L[i] - last) > 20: s_ = np.sign(L[i] - last); (sg.append(i) if s_ != dr else None); dr = s_; last = L[i]
    elif (L[i] - last) * dr > 0: last = L[i]
m = max([sum(1 for q in sg if i <= q < i + 24) for i in range(0, len(L), 6)] or [0]); print('big brightness swings: %d in all, at most %d inside one second' % (len(sg), m), [i for i in range(0, len(L), 24) if sum(1 for q in sg if i <= q < i + 24) >= 3][:12]); c = [i + 1 for i in range(len(d)) if d[i] > 18]; print('hard cuts seen', len(c), c[:200])
np.savez(os.path.splitext(V)[0] + '_qa.npz', L=L, d=d)

"""python3 tiles.py film.mp4 out.jpg frame:x:y ...   five pictures in a row, cropped around a spot (320x200 px of the 1080p picture, twice as large)"""
import sys, os, cv2, numpy as np, subprocess as sp
off = int(os.environ.get('OFF', 0)); R = []
for a in sys.argv[3:]:
    f, x, y = map(int, a.split(':')); x0 = min(max(x - 120, 0), 1680); y0 = min(max(y - 80, 0), 920)
    r = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.5f' % max(0, (f - 2 - off - .25) / 24), '-i', sys.argv[1], '-frames:v', '5', '-vf', f'crop=240:160:{x0}:{y0},scale=384:256:flags=neighbor,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout
    F = np.frombuffer(r, 'u1').reshape(-1, 256, 384, 3).copy(); q = np.hstack([cv2.putText(g.copy(), f'{f - 2 + i}', (6, 18), 0, .55, (255, 255, 255), 1) for i, g in enumerate(F)])
    R.append(q if q.shape[1] == 1920 else np.pad(q, ((0, 0), (0, 1920 - q.shape[1]), (0, 0))))
cv2.imwrite(sys.argv[2], np.vstack(R), [1, 90])

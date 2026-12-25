"""how much a video flickers: difference of every frame from the average of its two neighbours, inside each shot. python3 flick2.py a.mp4 cut,cut,... out.png"""
import sys, cv2, numpy as np
v = cv2.VideoCapture(sys.argv[1]); cuts = list(map(int, sys.argv[2].split(','))); Y = []
while True:
    ok, f = v.read()
    if not ok: break
    Y.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (960, 540), interpolation=cv2.INTER_AREA).astype('f2'))
Y = np.array(Y); tiles = []; tot = []
for a, b in zip(cuts, cuts[1:]):
    y = Y[a:b].astype('f4'); h = np.abs(y[1:-1] - (y[:-2] + y[2:]) / 2); bars = np.r_[0:60, 480:540]; g = y.mean((1, 2)); gg = np.abs(g[1:-1] - (g[:-2] + g[2:]) / 2); tot.append((h[:, 75:465].mean(), h[:, bars].mean(), gg.max(), b - a))
    print(f'{a:4d}-{b:4d}  picture {tot[-1][0]:5.2f}   bars {tot[-1][1]:5.2f}   largest whole-frame brightness jump {gg.max():5.2f} at f{a + 1 + gg.argmax()}')
    m = np.clip(h.mean(0) * 12, 0, 255).astype('u1'); m = cv2.applyColorMap(m, cv2.COLORMAP_INFERNO); cv2.putText(m, f'{a}-{b}', (10, 40), 0, 1.2, (255, 255, 255), 2); tiles.append(cv2.resize(m, (480, 270), interpolation=cv2.INTER_AREA))
t = np.array(tot); w = t[:, 3] / t[:, 3].sum(); print('average: picture %.2f  bars %.2f  biggest brightness jump %.2f' % ((t[:, 0] * w).sum(), (t[:, 1] * w).sum(), t[:, 2].max()))
while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
if len(sys.argv) > 3: cv2.imwrite(sys.argv[3], np.vstack([np.hstack(tiles[k:k + 4]) for k in range(0, len(tiles), 4)]))

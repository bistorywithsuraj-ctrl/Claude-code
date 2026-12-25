"""GUIDE SOUND for checking the cut: only the public 30-second preview, looped and filtered to the length of the film. The real song replaces it.
   python3 guide.py  ->  guide.wav + aud_full.npz"""
import numpy as np, soundfile as sf, librosa, os
from scipy.signal import butter, sosfiltfilt
SR = 48000; BAR = 2 * SR; NB = 109; W = 'sound/'; st = 0.08413832
rd = lambda p: np.stack([librosa.resample(c, orig_sr=44100, target_sr=SR) for c in sf.read(W + p)[0].T], 1)
mix, voc, ins = rd('prev.wav'), rd('sep/htdemucs/prev/vocals.wav'), rd('sep/htdemucs/prev/no_vocals.wav')
S0 = round(st * SR); PRE = round(.012 * SR); XF = round(.012 * SR)
def bar(x, b, n=1):
    """bars b .. b+n of the preview, with a little run-in for the cross-fade"""
    a = S0 + b * BAR - PRE; L = n * BAR + PRE; o = np.zeros((L, 2)); q = x[max(a, 0):a + L]; o[max(-a, 0):max(-a, 0) + len(q)] = q
    if len(q) < L and b + n == 15:                                     # the preview ends 0.1 s before the bar does: take that tail from the bar before
        k = len(q) - XF; r = x[a + k - BAR:a + L - BAR]; f = np.linspace(0, 1, XF)[:, None]; o[k:k + XF] = o[k:k + XF] * (1 - f) + r[:XF] * f; o[k + XF:] = r[XF:]
    return o
out = np.zeros((NB * BAR + PRE, 2)); wt = np.zeros((NB * BAR + PRE, 1))
def lay(dst, x, b, g=1.):
    """put a piece at song bar b, cross-faded over 12 ms with what was there"""
    a = b * BAR; f = np.ones((len(x), 1)); f[:PRE, 0] = np.linspace(0, 1, PRE); dst[a:a + len(x)] = dst[a:a + len(x)] * (1 - f) + x * f * g
lp = lambda x, fc, o=4: sosfiltfilt(butter(o, fc, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, fc, o=4: sosfiltfilt(butter(o, fc, 'high', fs=SR, output='sos'), x, axis=0)
def loop(x, b, n, a, e):
    o = np.zeros((NB * BAR + PRE, 2)); q = bar(x, b, n)
    for k in range(a, e, n): lay(o, q[:(min(n, e - k)) * BAR + PRE], k)
    o[e * BAR + PRE:] = 0; return o
def env(pts):
    """level over the song, points (bar, level), smooth"""
    t = np.arange(NB * BAR + PRE) / BAR; p = np.array(pts, float); return np.interp(t, p[:, 0], p[:, 1])[:, None]
def sweep(x, pts):
    """low-pass whose corner moves: blend of fixed filters, pts (bar, Hz)"""
    F = np.geomspace(180, 16000, 9); Q = [lp(x, f) for f in F[:-1]] + [x]; t = np.arange(len(x)) / BAR; p = np.array(pts, float); c = np.interp(t, p[:, 0], np.log(p[:, 1])); u = (c - np.log(F[0])) / (np.log(F[-1]) - np.log(F[0])) * 8; o = np.zeros_like(x)
    for i, q in enumerate(Q): o += q * np.clip(1 - np.abs(u - i), 0, 1)[:, None] if i not in (0, 8) else q * np.clip(1 - np.abs(np.clip(u, 0, 8) - i), 0, 1)[:, None]
    return o
D = loop(ins, 13, 2, 0, NB)                                            # the drop, looped
V = loop(ins, 0, 4, 0, NB)                                             # the verse without voice, looped
cut = lambda x, a, e: x * env([(0, 0), (a - 1e-4, 0), (a, 1), (e - 1e-4, 1), (e, 0), (NB + 1, 0)])
seg = lambda x, a, e: x[a * BAR:e * BAR + PRE]
lay(out, seg(sweep(D, [(0, 180), (4, 700)]), 0, 4), 0, .8)
lay(out, seg(sweep(V, [(4, 900), (12, 12000), (15, 16000)]), 4, 15), 4, .9)
if os.path.exists(W + 'apple.wav'):                                      # the second public preview starts 2.985 s earlier: "... before the" (bars 13.5 - 15)
    ap = rd('apple.wav'); i0 = round((2.9848 + st - 3.) * SR) - PRE; q = ap[i0:i0 + PRE + 3 * SR + PRE]; a = round(13.5 * BAR); f = np.ones((len(q), 1)); f[:PRE, 0] = np.linspace(0, 1, PRE); out[a:a + len(q)] = out[a:a + len(q)] * (1 - f) + q * f
lay(out, bar(mix, 0, 15), 15)
lay(out, seg(D, 30, 44), 30)
lay(out, seg(sweep(V, [(44, 420), (50, 1500), (60, 14000)]), 44, 60), 44, .95)
lay(out, bar(mix, 5, 8), 60)
lay(out, seg(D, 68, 84), 68)
B = hp(sweep(V, [(84, 900), (89, 1500), (92, 9000)]), 130); lay(out, seg(B, 84, 92), 84, .9)
lay(out, seg(D, 92, 104), 92)
lay(out, seg(sweep(D, [(104, 9000), (109, 220)]), 104, 109), 104)
vv = np.zeros_like(out); lay(vv, bar(voc, 5, 2), 94); lay(vv, bar(voc, 5, 2), 96); vv *= env([(0, 0), (93.9, 0), (94, .9), (98, .9), (98.02, 0), (110, 0)]); 
bv = np.zeros_like(out); lay(bv, bar(voc, 0, 3), 86); e_ = np.zeros_like(bv)
for k in range(1, 7): d = round(k * .375 * SR); e_[d:] += bv[:-d] * .5 ** k                                             # the verse line far away, with echoes, in the bridge
out += vv + lp(bv, 3500) * .5 + lp(e_, 2500) * .5
out *= env([(0, 0), (.3, .7), (1.5, 1), (106.5, 1), (108.7, 0), (NB + 1, 0)])
out = out[:NB * BAR]; pk = np.abs(out).max(); out *= min(1., .89 / pk); sf.write('guide.wav', out.astype('f4'), SR, subtype='PCM_16')
# ---------------- numbers for the picture
N = NB * 48; hop = SR // 24; y = out.mean(1); S = np.abs(librosa.stft(np.pad(y, (0, 4096)).astype('f4'), n_fft=4096, hop_length=hop, center=True))[:, :N]; f = librosa.fft_frequencies(sr=SR, n_fft=4096); ed = np.geomspace(45, 12000, 11)
Bn = np.stack([S[(f >= a) & (f < b)].mean(0) for a, b in zip(ed[:-1], ed[1:])], 1); ref = slice(1344, 2112); Bn = np.log1p(Bn * 30 / Bn[ref].mean(0)); lo, hi = np.percentile(Bn[720:2112], 8, axis=0), np.percentile(Bn[720:2112], 97, axis=0); Bn = np.clip((Bn - lo) / (hi - lo), 0, 1.1)
for i in range(1, N): Bn[i] = np.maximum(Bn[i], Bn[i - 1] * .72)
lv = np.zeros(N)                                                        # how strongly the kick may move the picture
for a, b, v in ((0, 192, .15), (192, 720, .55), (720, 912, .75), (912, 1296, 1.), (1296, 1344, .2), (1344, 2112, 1.), (2112, 2400, .25), (2400, 2880, .7), (2880, 3216, 1.), (3216, 3264, .1), (3264, 4032, 1.), (4032, 4416, .15), (4416, 4992, 1.), (4992, 5232, .6)): lv[a:b] = v
from scipy.ndimage import gaussian_filter1d; lv = gaussian_filter1d(lv, 2.)
rm = lambda x: np.sqrt((x[:N * hop].reshape(N, hop) ** 2).mean(1)); r = rm(y); np.savez('aud_full.npz', bands=Bn, vox=np.zeros(N), rms=r / np.percentile(r, 97), kick=np.exp(-(np.arange(N) % 12) / 3.2), bar=np.exp(-(np.arange(N) % 48) / 7.), per=12., off=0., lv=lv)
print('peak', round(pk, 3), 'length', len(out) / SR); print('level per 4 bars', np.round([r[a:a + 192].mean() / r[1344:1536].mean() for a in range(0, N, 192)], 2)); print('bands mean', np.round(Bn[1344:2112].mean(0), 2))
j = np.abs(np.diff(out[:, 0])); print('biggest step at bar edges vs. overall', round(max(j[k * BAR - 700:k * BAR + 50].max() for k in range(1, NB)), 3), round(j.max(), 3))

import numpy as np, librosa, json
st = json.load(open('beat.json'))['start']; W = 'stems/'; sr = 48000; N = 240; hop = sr // 24
y, _ = librosa.load('song.wav', sr=sr, mono=True, offset=st - .02, duration=10.2); nv, _ = librosa.load(W + 'no_vocals.wav', sr=sr, mono=True, offset=st - .02, duration=10.2); vo, _ = librosa.load(W + 'vocals.wav', sr=sr, mono=True, offset=st - .02, duration=10.2)
S = np.abs(librosa.stft(y, n_fft=4096, hop_length=hop, center=True))[:, :N]; f = librosa.fft_frequencies(sr=sr, n_fft=4096); ed = np.geomspace(45, 12000, 11); B = np.stack([S[(f >= a) & (f < b)].mean(0) for a, b in zip(ed[:-1], ed[1:])], 1)
B = np.log1p(B * 30 / B.mean(0)); lo, hi = np.percentile(B, 8, axis=0), np.percentile(B, 97, axis=0); B = np.clip((B - lo) / (hi - lo), 0, 1.1)
for i in range(1, N): B[i] = np.maximum(B[i], B[i - 1] * .72)
rm = lambda x: (lambda e: e / np.percentile(e, 97))(np.array([np.sqrt((x[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(N)]))
fr = np.arange(N); np.savez('aud.npz', bands=B, vox=np.clip(rm(vo), 0, 1), rms=rm(y), kick=np.exp(-(fr % 12) / 3.2), bar=np.exp(-(fr % 48) / 7.))
print('bands', B.shape, np.round(B.mean(0), 2)); print(np.round(rm(vo)[48:96], 1))

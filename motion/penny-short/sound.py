"""Soundtrack + sound effects for PENNY, synthesised from scratch with numpy.

    python3 sound.py out.wav
"""
import sys
import wave

import numpy as np

SR = 44100
DUR = 20.0
FPS = 24
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def tt(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def lowpass(x, k):
    y = np.empty_like(x)
    a = 0.0
    for i, v in enumerate(x):
        a += k * (v - a)
        y[i] = a
    return y


def box(m, d=1.6):  # music-box pluck
    t = tt(d)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9) \
        + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 16)
    return s * np.exp(-t * 3.2) * np.minimum(1, t * 400)


def pad(notes, d):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * hz(m) * t + rng.uniform(0, 6)) + 0.4 * np.sin(2 * np.pi * hz(m) * 2 * t)
            for m in notes)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.2)
    return s * env / len(notes) * (1 + 0.08 * np.sin(2 * np.pi * 0.4 * t))


def clink(f=3100, d=0.5):
    t = tt(d)
    s = sum(a * np.sin(2 * np.pi * f * r * t) for r, a in [(1, 1), (1.47, 0.6), (2.09, 0.4), (2.9, 0.25)])
    return s * np.exp(-t * 14) * np.minimum(1, t * 2000)


def thud():
    t = tt(0.35)
    return np.sin(2 * np.pi * (110 * np.exp(-t * 14) + 45) * t) * np.exp(-t * 11)


def boing(f0, f1, d):
    t = tt(d)
    f = f0 + (f1 - f0) * (t / d) ** 0.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 0.7


def whoosh(d):
    t = tt(d)
    return lowpass(rng.normal(0, 1, len(t)), 0.12) * np.sin(np.pi * t / d) ** 2


def F(frame):
    return frame / FPS


# ---- score: C  Am  F  G, lullaby that brightens when the coin lands
chords = [(48, 55, 64, 71), (45, 52, 60, 67), (41, 53, 60, 69), (43, 55, 62, 71), (48, 55, 64, 72)]
for i, c in enumerate(chords):
    add(pad(c, 4.4), i * 4.0, 0.16)
melody = [  # (time, midi)
    (0.5, 76), (1.5, 79), (2.5, 84), (3.25, 83), (4.5, 81), (5.5, 76), (6.5, 72), (7.25, 76),
    (8.5, 77), (9.0, 81), (9.5, 84), (10.5, 88), (11.25, 86), (12.0, 84),
    (13.0, 88), (13.33, 91), (13.67, 96), (14.33, 95), (14.67, 91), (15.33, 88), (15.67, 86),
    (16.5, 84), (17.0, 88), (17.5, 91), (18.0, 96), (18.75, 100),
]
for t0, m in melody:
    add(box(m), t0, 0.2, pan=rng.uniform(-0.3, 0.3))
    add(box(m), t0 + 0.28, 0.05, pan=rng.uniform(-0.6, 0.6))

# ---- sfx
# coin rolling in (frames 60..130) from the right
d = F(130) - F(60)
t = tt(d)
roll = lowpass(rng.normal(0, 1, len(t)), 0.35) * (0.5 + 0.5 * np.sin(2 * np.pi * (9 + 4 * t / d) * t)) ** 2
roll += 0.25 * np.sin(2 * np.pi * 2400 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t))
for ch, g in ((L, 0.3 + 0.7 * t / d), (R, 1.0 - 0.4 * t / d)):
    i = int(F(60) * SR)
    ch[i:i + len(t)] += roll * (t / d) ** 1.5 * 0.22 * g
add(clink(2600, 0.3), F(130), 0.35)                 # tap on the snout
add(thud(), F(130), 0.25)
for k, f in enumerate((146, 152, 156, 159)):         # topple rattle
    add(clink(3300 + 150 * k, 0.18), F(f), 0.22 / (k + 1), pan=0.3)
add(boing(500, 1100, 0.14), F(137), 0.22)            # eyes pop open
add(boing(700, 500, 0.08), F(158), 0.08)             # blinks
add(boing(700, 500, 0.08), F(170), 0.08)
add(boing(300, 220, 0.6), F(205), 0.16)              # crouch
add(boing(260, 900, 0.45), F(222), 0.3)              # jump
add(whoosh(0.5), F(222), 0.5)
add(thud(), F(246), 0.9)                             # landing
add(clink(3500, 0.25), F(248), 0.3, pan=0.3)
d = F(302) - F(250)                                  # coin flipping
t = tt(d)
add(np.sin(2 * np.pi * 3900 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) ** 3 * np.sin(np.pi * t / d), F(250), 0.1)
add(clink(2900, 0.7), F(304), 0.5)                   # into the slot
add(clink(4350, 0.9), F(308), 0.4)
add(thud(), F(308), 0.35)
for k, m in enumerate((84, 88, 91, 96)):             # ka-ching sparkle
    add(box(m + 12, 1.2), F(312) + k * 0.07, 0.16, pan=-0.5 + k * 0.33)
for f0 in (334, 352):                                # happy hops
    add(boing(420, 760, 0.2), F(f0), 0.2)
    add(thud(), F(f0 + 12), 0.35)
add(boing(380, 700, 0.22), F(398), 0.2)              # hop-turn
add(thud(), F(410), 0.4)
add(boing(200, 1300, 0.9), F(393), 0.2, pan=-0.4)    # sprout grows
for i in range(3):
    add(boing(900 + 300 * i, 1500 + 300 * i, 0.12), F(412 + i * 7), 0.22, pan=-0.4)   # leaf pops

# ---- master
mix = np.stack([L, R], 1)
t = np.arange(N) / SR
mix *= (np.minimum(1, t / 0.4) * np.minimum(1, (DUR - t) / 1.5))[:, None]
mix = np.tanh(mix * 1.6) / np.tanh(1.6)
mix *= 0.89 / np.abs(mix).max()
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "penny.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())

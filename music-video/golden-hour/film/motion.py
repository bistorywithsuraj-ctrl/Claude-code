"""jerks in the movement of the camera and of his body, from cams/*.npz only (no pictures): python3 motion.py [shot...]
   a jerk = a frame whose change of speed is far bigger than that of its neighbours"""
import sys, glob, os, numpy as np
d = {}; exec(open('plan.py').read(), d); L = [s for s, a, b in d['LIST']]; seen = []
for s in (sys.argv[1:] or L):
    if s in seen or not os.path.exists(f'cams/{s}.npz'): continue
    seen.append(s); z = np.load(f'cams/{s}.npz'); f0 = int(z['f0']); n = len(z['loc']); hip = z['w_hips'] if 'w_hips' in z else None; o = []; C = z['loc']; F = z['f']; dist = np.linalg.norm(hip - C, axis=1) if hip is not None else np.full(n, 40.)
    def test(nm, x, unit, lim):
        a = np.linalg.norm(np.diff(x, 2, axis=0), axis=1) / unit[1:-1]                  # change of speed, as seen on the screen (radians per frame^2)
        for i in np.flatnonzero(a > lim):
            nb = np.r_[a[max(0, i - 6):max(0, i - 1)], a[i + 2:i + 7]]; m = np.median(nb) if len(nb) else 0.
            if a[i] > 5 * m + lim: o.append((nm, f0 + i + 1, round(float(a[i] * 1000), 1), round(float(m * 1000), 1)))
    test('camera place', C, dist, .0015); test('camera look', F, np.ones(n), .0012)
    for k in ('w_head', 'w_hips', 'w_footL', 'w_footR'):
        if k in z: test(k[2:], z[k], dist, .006 if 'foot' in k else .004)
    # feet that slide: on the floor (lowest) but moving
    sl = ''
    if hip is not None and 'w_footL' in z:
        for k in ('w_footL', 'w_footR'):
            p = z[k]; low = p[:, 2] < p[:, 2].min() + .02; v = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1); q = low[1:] & low[:-1]; sl += f' {k[-1]} floor {q.mean() * 100:.0f}% slide {np.percentile(v[q], 90) * 100 if q.any() else 0:.1f} cm'
    print(f'{s:12s} {n:4d} frames ', 'smooth' if not o else o[:7], sl)

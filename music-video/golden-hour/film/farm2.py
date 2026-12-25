"""renders what plan.py asks for and is not there yet, first things first, 4 workers; safe to stop and start again: LIB=film4 python3 farm2.py [piece]"""
import sys, os, glob, json, time, subprocess as sp
P = int(sys.argv[1]) if len(sys.argv) > 1 else 34; N = int(os.environ.get('PROCS', 4)); R = {}; bad = {}; t0 = time.time(); n0 = 0
def plan(): d = {}; exec(open('plan.py').read(), d); return d['LIST']
def have():
    o = {}
    for p in glob.glob('plates/*.json'):
        if '.t' in p: continue
        try: j = json.load(open(p))
        except Exception: continue
        o.setdefault(os.path.basename(p)[:-11], set()).update(range(j['f0'], j['f1']))
    return o
def runs(q):
    o = []
    for f in sorted(q):
        if o and o[-1][1] == f: o[-1][1] = f + 1
        else: o.append([f, f + 1])
    return o
def nxt(H):
    for s, a, b in plan():
        busy = {f for j in R.values() if j[0] == s for f in range(j[1], j[2])}
        for x, y in runs(set(range(a, b)) - H.get(s, set()) - busy):
            k = max(1, round((y - x) / P)); j = (s, x, x + (y - x + k - 1) // k)
            if bad.get(j, 0) < 2: return j
def left(H): return sum(len(set(range(a, b)) - H.get(s, set())) for s, a, b in plan())
H = have(); print('to do', left(H), 'frames', flush=True)
while True:
    while len(R) < N:
        j = nxt(H)
        if not j: break
        R[sp.Popen([sys.executable, 'render.py', '%s:%d:%d' % j], stdout=sp.DEVNULL, stderr=open('out/err_%s_%d.txt' % j[:2], 'w'), env={**os.environ, 'AUD': 'aud.npz'})] = j
    if not R: break
    time.sleep(.5)
    for p in [p for p in R if p.poll() is not None]:
        j = R.pop(p); H = have()
        if set(range(j[1], j[2])) <= H.get(j[0], set()): n0 += j[2] - j[1]; os.remove('out/err_%s_%d.txt' % j[:2]); print('%s %d-%d  done %d, left %d  %.0fs' % (*j, n0, left(H), time.time() - t0), flush=True)
        else: bad[j] = bad.get(j, 0) + 1; print('FAILED', j, open('out/err_%s_%d.txt' % j[:2]).read()[-600:], flush=True)
print('ALL DONE' if left(have()) == 0 else 'STOPPED, left %d' % left(have()), flush=True)

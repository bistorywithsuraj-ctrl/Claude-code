"""export every part as soon as its scenes are rendered, then look for flashes in it:  python3 auto.py E F F2 ...   (log: out/auto.log)"""
import sys, os, time, subprocess as sp, numpy as np
HALF = 'pn_duo pn_side pn_front raise_ solo_front crew pn_dj solo_low'.split()                 # small copies for the wall of pictures (part F2)
def say(*a): print(time.strftime('%H:%M:%S', time.gmtime()), *a, flush=True)
def blink(p, a):
    r = sp.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'crop=iw:804:0:138,scale=1:1:flags=area,format=gray16le', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; v = np.frombuffer(r, '<u2') / 655.35; d = np.diff(v)
    return len(v), [a + i + 1 for i in range(len(d) - 1) if d[i] * d[i + 1] < 0 and min(abs(d[i]), abs(d[i + 1])) > 1.2]
import exp, cutfull
for k in sys.argv[1:]:
    a, b = exp.PART[k]; t = None
    while exp.missing(cutfull.CUT, a, b):
        if not os.path.exists('/proc/' + open('out/farm2.pid').read().strip()): say(k, 'WAITING but the farm is gone', exp.missing(cutfull.CUT, a, b)); time.sleep(240)
        time.sleep(15)
    say(k, a, b, 'ready')
    if k == 'F2': say('half-size copies'); sp.run(['python3', 'mkhalf.py', *HALF], check=True)
    env = {q: w for q, w in os.environ.items() if q != 'ALT'}; r = sp.run(['python3', 'exp.py', k], env=env, stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
    say('\n'.join(l for l in r.stdout.splitlines() if 'arn' not in l and 'ontconf' not in l)[-900:]); p = f'out/part_{k}.mp4'
    if r.returncode or not os.path.exists(p): say(k, 'EXPORT FAILED', r.returncode); continue
    n, L = blink(p, a); say(k, 'pictures', n, 'of', b - a, 'OK' if n == b - a else 'WRONG', '| single pictures that stand out:', L)
say('AUTO FINISHED')

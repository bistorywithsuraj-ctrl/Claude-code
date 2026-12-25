"""export the film in parts (cut at hard cuts), so one part can be made again on its own:  python3 exp.py A B ...   |   python3 exp.py join film.mp4
   a part whose scenes are not finished yet is refused"""
import sys, os, json, glob, subprocess as sp, time
# The beat of the released song starts about 0.08 s after 0:00 and the song lasts 218.84 s. So the film waits 2 frames and holds its last black
# picture for 18 frames: 5252 frames, and the original song file fits under it from 0:00.
HEAD, TAIL = 2, 18
PART = dict(A=(-HEAD, 190), A2=(190, 912), B=(912, 1032), B1=(1032, 1284), B2=(1284, 1344), C=(1344, 1560), C2=(1560, 1608), C3=(1608, 1728), C4=(1728, 2112), D=(2112, 2880), E=(2880, 3264), F=(3264, 3648), F2=(3648, 3792), F3=(3792, 4032), G=(4032, 4416), G2=(4416, 4608), H=(4608, 4896), H2=(4896, 5232 + TAIL)); O = 'out/part_%s.mp4'
def have(d='plates'):
    o = {}
    for p in glob.glob(d + '/*.json'):
        if '.t' in p: continue
        j = json.load(open(p)); o.setdefault(os.path.basename(p)[:-11], set()).update(range(j['f0'], j['f1']))
    return o
def missing(C, a, b):
    """frames this stretch needs that are not rendered"""
    H = have(); m = {}; a, b = max(a, 0), min(b, C.n)
    for i, e in enumerate(C.T):
        x, y = C.span(i); x, y = max(x, a), min(y, b)
        if y <= x: continue
        L = [(e['s'], C.srcf(e, x), C.srcf(e, y - 1) + 1)] if isinstance(e['s'], str) else e['s'].need(x, y)
        for n, p, q in L:
            n = n.replace('@2', ''); w = set(range(max(0, int(p)), max(1, int(q)))) - H.get(n, set())          # before its first picture a scene that is coming in waits on that picture
            if w: m.setdefault(n, set()).update(w)
    return {n: (min(w), max(w) + 1, len(w)) for n, w in m.items()}
if __name__ == '__main__':
    import cutfull; C = cutfull.CUT; song = C.song
    if sys.argv[1] == 'check':
        for k, (a, b) in PART.items(): m = missing(C, a, b); print(k, a, b, 'ready' if not m else m)
    elif sys.argv[1] == 'join':
        # python3 exp.py join film.mp4 [song.wav]   guide sound: moved by HEAD frames; a real song file: laid under it from 0:00
        T = (5232 + HEAD + TAIL) / 24.; open('out/parts.txt', 'w').write(''.join(f"file 'part_{k}.mp4'\n" for k in PART)); assert all(os.path.exists(O % k) for k in PART); own = sys.argv[3:]; af = 'apad' if own else f'adelay={HEAD * 2000}S:all=1,apad'
        sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'out/parts.txt', '-i', own[0] if own else song, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af, '-ar', '48000', '-c:a', 'aac', '-b:a', '320k', '-t', '%.5f' % T, '-movflags', '+faststart', sys.argv[2]], check=True); print('joined', round(os.path.getsize(sys.argv[2]) / 1e6, 1), 'MB')
    else:
        C.song = None
        for k in sys.argv[1:]:
            a, b = PART[k]; m = missing(C, a, b)
            if m: print(k, 'NOT READY', m); continue
            t = time.time(); C.make(f'out/part_{k}.t.mp4', a, b, procs=int(os.environ.get('PROCS', 4))); os.replace(f'out/part_{k}.t.mp4', O % k); print(k, a, b, 'done', round(time.time() - t), 's', round(os.path.getsize(O % k) / 1e6, 1), 'MB', flush=True)

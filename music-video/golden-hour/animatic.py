import sys; from shots import *
name, step = sys.argv[-2], int(sys.argv[-1]); fn, a, b, _ = SHOTS[name]; W, H_ = 512, 288; t0 = time.time(); fr = fn(W, H_, 4); os.makedirs('ani', exist_ok=True); sc = bpy.context.scene; sc.cycles.max_bounces = 2; t1 = time.time(); fs = list(range(a, b, step)) if len(sys.argv) < 4 or sys.argv[1] != '-f' else [int(q) for q in sys.argv[2].split(',')]
for f in fs: fr(f); render(f'ani/{name}_{f:04d}.png')
print(name, 'setup', round(t1 - t0, 1), 'per frame', round((time.time() - t1) / len(fs), 2))

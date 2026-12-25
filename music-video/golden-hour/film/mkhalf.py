"""half-size copies of the plates used for small pictures (the wall of many pictures): python3 mkhalf.py shot ..."""
import sys, glob, os, shutil, subprocess as sp
os.makedirs('plates_h', exist_ok=True)
for n in sys.argv[1:]:
    for j in sorted(glob.glob(f'plates/{n}_[0-9]*.json')):
        b = os.path.basename(j)[:-5]
        if os.path.exists(f'plates_h/{b}.json'): continue
        for e, pf, crf in (('', 'yuv444p10le', 12), ('_m', 'gray', 10)): sp.run(['ffmpeg', '-v', 'error', '-y', '-i', f'plates/{b}{e}.mkv', '-vf', 'scale=960:540:flags=area', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', pf, '-x264-params', 'threads=2:keyint=24', f'plates_h/{b}{e}.mkv'], check=True)
        shutil.copy(j, f'plates_h/{b}.json'); print(b, flush=True)

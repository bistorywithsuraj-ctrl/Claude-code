"""Stained-glass sun emblem (own drawing in the cover's language): RGBA jacket patch"""
import numpy as np
from PIL import Image, ImageDraw
import math
S = 2048; ss = 2; N = S * ss
pal = ['#F6C945', '#F2A93B', '#E9822E', '#F8DB7A', '#D9502A', '#F4B63F', '#EE9A33', '#F9E39A']; ink = '#140d1c'
im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = N / 2; rng = np.random.default_rng(11)
pt = lambda r, a: (c + r * c * math.cos(a), c + r * c * math.sin(a))
R0 = .50; n = 20; lw = int(N * .0085)
for k in range(n):                                                                            # rays: long / short, split into two facets
    a = 2 * math.pi * k / n; L = .97 if k % 2 == 0 else .79; w = math.pi / n * .92; t = pt(L, a); l = pt(R0 * .97, a - w); r = pt(R0 * .97, a + w); m = pt(R0 * .97, a)
    d.polygon([l, t, m], fill='#F6C945' if k % 2 == 0 else '#E9822E'); d.polygon([m, t, r], fill='#EE9A33' if k % 2 == 0 else '#D9502A')
    for a_, b_ in ((l, t), (t, r), (m, t)): d.line([a_, b_], fill=ink, width=lw)
d.ellipse([c - R0 * c, c - R0 * c, c + R0 * c, c + R0 * c], fill='#F4B63F')
disc = Image.new('L', (N, N), 0); ImageDraw.Draw(disc).ellipse([c - R0 * c, c - R0 * c, c + R0 * c, c + R0 * c], fill=255)
sh = Image.new('RGBA', (N, N), (0, 0, 0, 0)); e = ImageDraw.Draw(sh)
P = [(-.50, -.05), (-.20, -.22), (-.32, -.52), (.02, -.50), (.08, -.16), (.34, -.40), (.52, -.10), (.22, .02), (.50, .22), (.18, .24), (.26, .52), (-.04, .50), (-.08, .16), (-.30, .40), (-.52, .22), (-.24, .08)]
q = lambda p: (c + p[0] * c, c + p[1] * c); ctr = (0.0, .02)
for i in range(len(P)): e.polygon([q(ctr), q(P[i]), q(P[(i + 1) % len(P)])], fill=pal[(i * 5 + 1) % len(pal)])
for i in range(len(P)): e.line([q(ctr), q(P[i])], fill=ink, width=lw); e.line([q(P[i]), q(P[(i + 1) % len(P)])], fill=ink, width=lw)
im.paste(sh, (0, 0), Image.composite(sh.split()[3], Image.new('L', (N, N), 0), disc)); d = ImageDraw.Draw(im)
d.ellipse([c - R0 * c, c - R0 * c, c + R0 * c, c + R0 * c], outline=ink, width=int(lw * 1.5)); d.ellipse([c - .075 * c, c - .06 * c, c + .075 * c, c + .09 * c], fill='#F9E39A', outline=ink, width=lw)
im.resize((S, S), Image.LANCZOS).save('emblem.png'); bg = Image.new('RGBA', (S, S), '#26245e'); bg.alpha_composite(im.resize((S, S), Image.LANCZOS)); bg.convert('RGB').resize((600, 600)).save('emblem_view.png')

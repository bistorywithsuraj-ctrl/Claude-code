"""YouTube thumbnail, 1920 x 1080 without bars: python3 cut.py thumb still 0,1"""
from cutfull import *
def big(c, x, y, size, rot, words, lead=.92, st='gold', depth=.10):
    for i, w in enumerate(words): title2(c, w, x + (26 * i), y + size * lead * i, size, rot, 40, 0., st, depth)
def a0(c):
    L = c.L(); big(L, 470, 400, 262, -6, ('GOLDEN', 'HOUR'))
def a1(c):
    B = c.B(); title2(B, 'GOLDEN', 960, 300, 330, -4, 40, 0., 'gold', .10); title2(B, 'HOUR', 960, 640, 330, -4, 40, 0., 'gold', .10)
F_ = dict(SC=1.2218, WAMT=0., SAT=1.18, VIG=.22)
CUT = Cut(2, [dict(t=0, s='face_grey', a=4, fin=dict(F_)), dict(t=1, s='leap', a=88, fin=dict(F_))], [(0, 1, a0), (1, 2, a1)], lib='film4', aud='aud_full.npz', song=None, ss=0.); CUT.name = 'thumb'

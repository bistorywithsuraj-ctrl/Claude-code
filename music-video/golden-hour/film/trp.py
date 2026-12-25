"""like trs.py, but reads one exported part: python3 trp.py E out.jpg first:count ..."""
import sys, subprocess as sp, exp
k, o = sys.argv[1:3]; a = exp.PART[k][0]; sys.exit(sp.call([sys.executable, 'trs.py', exp.O % k, o] + ['%d:%s' % (int(q.split(':')[0]) - a - 2, q.split(':')[1]) for q in sys.argv[3:]]))

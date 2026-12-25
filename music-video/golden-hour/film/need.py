"""which frames does the edit need that neither exist nor stand in the plan?  prints the gaps"""
import exp, cutfull as C, glob, json, os
d = {}; exec(open('plan.py').read(), d); L = d['LIST']; H = exp.have(); P = {}
for s, a, b in L: P.setdefault(s, set()).update(range(a, b))
m = exp.missing(C.CUT, 0, 5232); N = {}
E = C.CUT
for i, e in enumerate(E.T):
    x, y = E.span(i); Q = [(e['s'], E.srcf(e, x), E.srcf(e, y - 1) + 1)] if isinstance(e['s'], str) else e['s'].need(x, y)
    for n, p, q in Q: N.setdefault(n.replace('@2', ''), set()).update(range(max(0, int(p)), int(q)))
gap = {n: sorted(w - H.get(n, set()) - P.get(n, set())) for n, w in N.items()}; gap = {n: (g[0], g[-1] + 1, len(g)) for n, g in gap.items() if g}
print('needed by the edit', sum(map(len, N.values())), 'not rendered yet', sum(len(w - H.get(n, set())) for n, w in N.items())); print('NOT IN THE PLAN:', gap or 'nothing')
ex = {n: len(P[n] - N.get(n, set()) - H.get(n, set())) for n in P}; print('planned but not needed', {k: v for k, v in ex.items() if v > 4}, sum(ex.values()))

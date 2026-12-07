"""Does a printed number of a difference lie on the same side of every edge of its tests as the number of the file? (reads only)"""
import json, re
from decimal import Decimal as D
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
m = json.load(open(BASE + '/harness/runs/makings/making_1.json'))
lines = open(BASE + '/report/report.md', encoding='utf-8').read().split('\n')
def cells(l): return [c.strip() for c in l.strip().strip('|').split('|')]
title = re.compile(r'^\*\*Row (S[0-9xK\-]+): the differences from the runs of (2,000|4,000) steps\*\*')
row = key = None; n = 0; turned = []
def sides(d, mean, sd, mar, b):
    s = []
    s += [x > 0 for x in d] + [x < 0 for x in d]
    if b is not None:
        s += [x <= b for x in d] + [x >= -b for x in d] + [x < b for x in d] + [x > -b for x in d]
        s += [mean + 2 * sd <= b, abs(mean) + 2 * sd <= b, abs(mean + 2 * sd) <= b]
    if mar is not None:
        s += [mean > mar, mean < -mar]
    s += [mean > 2 * sd, -mean > 2 * sd]
    return s
for i, l in enumerate(lines):
    mt = title.match(l)
    if mt: row = mt.group(1); key = 'comparisons' if mt.group(2) == '4,000' else 'comparisons_at_2000_steps'
    if l.startswith('| `') and row and len(cells(l)) == 13 and cells(l)[4].isdigit():
        c = cells(l); name = c[0].strip('`'); comp = m[row][key].get(name)
        if comp is None: continue
        def num(t): return None if t in ('null', '') else D(t)
        pd = [D(x) for x in c[5:8]]; pm = D(c[8]); ps = D(c[9]); pmar = num(c[10]); pb = num(c[11])
        td = [D(repr(x)) for x in comp['d']]; tm = D(repr(comp['mean'])); ts = D(repr(comp['sd']))
        tmar = None if comp['margin'] is None else D(repr(comp['margin'])); tb = None if comp['bound'] is None else D(repr(comp['bound']))
        a = sides(pd, pm, ps, pmar, pb); b = sides(td, tm, ts, tmar, tb); n += 1
        if a != b: turned.append((i + 1, row, key, name, [k for k, (x, y) in enumerate(zip(a, b)) if x != y]))
        # and the making's own outcomes against the printed numbers
        if comp['margin'] is not None:
            cp = all(x > 0 for x in pd) and pm > pmar and pm > 2 * ps
            if cp != comp['counts_at_plus_margin']: turned.append((i + 1, row, key, name, 'counts_at_plus_margin by the printed numbers', cp, comp['counts_at_plus_margin']))
            cm = all(x < 0 for x in pd) and pm < -pmar and -pm > 2 * ps
            if cm != comp['counts_at_minus_margin']: turned.append((i + 1, row, key, name, 'counts_at_minus_margin by the printed numbers', cm, comp['counts_at_minus_margin']))
        if comp['bound'] is not None:
            st = all(x <= pb for x in pd) and pm + 2 * ps <= pb
            if st != comp['stays_at_or_below_bound']: turned.append((i + 1, row, key, name, 'stays by the printed numbers', st, comp['stays_at_or_below_bound']))
print('lines of differences held:', n, '; where a printed number lies on another side of an edge than the number of the file:', len(turned))
for t in turned: print('  ', t)

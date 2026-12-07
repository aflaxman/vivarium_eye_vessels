"""Hold the tables of section C of the report against making_1.json (reads only)."""
import json, re, sys
from decimal import Decimal, ROUND_HALF_EVEN

BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
m = json.load(open(BASE + '/harness/runs/makings/making_1.json'))
lines = open(BASE + '/report/report.md', encoding='utf-8').read().split('\n')

def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

def close(text, value, what):
    """text printed in the report; value from the file. True if text is value rounded to the printed decimals."""
    t = text.strip('`').strip()
    if t in ('null', '-', ''):
        return value is None
    if value is None:
        return False
    try:
        d = Decimal(t)
    except Exception:
        return False
    places = -d.as_tuple().exponent
    q = Decimal(1).scaleb(-places)
    # the file's float printed with repr, rounded half-even and half-up both accepted
    v = Decimal(repr(float(value)))
    r1 = v.quantize(q, rounding=ROUND_HALF_EVEN)
    ok = (r1 == d) or abs(v - d) <= q / 2 + Decimal('1e-15')
    return ok

title = re.compile(r'^\*\*Row (S[0-9xK\-]+): the differences from the runs of (2,000|4,000) steps\*\*')
row = None; key = None
n_cells = 0; bad = []
i = 0
tables = 0
sign_tables = 0
while i < len(lines):
    l = lines[i]
    mt = title.match(l)
    if mt:
        row = mt.group(1); key = 'comparisons' if mt.group(2) == '4,000' else 'comparisons_at_2000_steps'
    if l.startswith('| difference | first | second | score | n |') and row:
        tables += 1
        j = i + 2
        names = []
        while j < len(lines) and lines[j].startswith('|'):
            c = cells(lines[j])
            name = c[0].strip('`')
            names.append(name)
            comp = m[row][key].get(name)
            if comp is None:
                bad.append((j + 1, row, key, name, 'no such comparison'))
                j += 1; continue
            checks = [
                (c[1].strip('`'), comp['first'], 'first'),
                (c[2].strip('`'), comp['second'], 'second'),
                (c[3].strip('`'), comp['score'], 'score'),
            ]
            for t, v, w in checks:
                n_cells += 1
                if t != v:
                    bad.append((j + 1, row, key, name, w, t, v))
            n_cells += 1
            if int(c[4]) != comp['n']:
                bad.append((j + 1, row, key, name, 'n', c[4], comp['n']))
            d = comp['d']
            for k in range(3):
                n_cells += 1
                if not close(c[5 + k], d[k] if k < len(d) else None, 'd'):
                    bad.append((j + 1, row, key, name, 'd%d' % k, c[5 + k], d[k] if k < len(d) else None))
            for t, v, w in [(c[8], comp['mean'], 'mean'), (c[9], comp['sd'], 'sd'), (c[10], comp['margin'], 'margin'), (c[11], comp['bound'], 'bound'), (c[12], comp['caught_nine_in_ten'], 'caught')]:
                n_cells += 1
                if not close(t, v, w):
                    bad.append((j + 1, row, key, name, w, t, v))
            j += 1
        if names != list(m[row][key].keys()):
            bad.append((i + 1, row, key, 'order or set of differences', names, list(m[row][key].keys())))
        i = j; continue
    if l.startswith('| difference | row | mean of the d_i | recall of the first | recall of the second |') and row:
        sign_tables += 1
        j = i + 2
        cur = None
        seen = []
        while j < len(lines) and lines[j].startswith('|'):
            c = cells(lines[j])
            if c[0]:
                cur = c[0].strip('`'); seen.append(cur)
            comp = m[row][key][cur]
            rname = c[1]
            rr = comp['rows'][rname]
            mean = comp['mean'] if rname == 'all' else rr['mean']
            for t, v, w in [(c[2], mean, 'rows.mean'), (c[3], rr['recall_first'], 'recall_first'), (c[4], rr['recall_second'], 'recall_second')]:
                n_cells += 1
                if not close(t, v, w):
                    bad.append((j + 1, row, key, cur, rname, w, t, v))
            if c[5]:
                n_cells += 1
                if c[5].strip('`') != str(comp['rows_disagree_in_sign']).lower():
                    bad.append((j + 1, row, key, cur, 'rows_disagree_in_sign', c[5], comp['rows_disagree_in_sign']))
            j += 1
        want = [k for k, v in m[row][key].items() if 'rows' in v]
        if seen != want:
            bad.append((i + 1, row, key, 'rows-beside set', seen, want))
        i = j; continue
    i += 1
print('tables of differences:', tables, '; tables of rows beside:', sign_tables, '; cells held:', n_cells, '; apart:', len(bad))
for b in bad[:40]:
    print('  APART', b)
# which comparisons have rows_disagree_in_sign true
for r in m:
    for key in ('comparisons', 'comparisons_at_2000_steps'):
        t = [k for k, v in m[r][key].items() if v.get('rows_disagree_in_sign') is True]
        if t:
            print('rows_disagree_in_sign true:', r, key, t)
# counts
n = sum(len(m[r][k]) for r in m for k in ('comparisons', 'comparisons_at_2000_steps'))
nul = sum(1 for r in m for k in ('comparisons', 'comparisons_at_2000_steps') for v in m[r][k].values() if v['caught_nine_in_ten'] is None)
print('comparisons in both sets:', n, '; with caught_nine_in_ten null:', nul)

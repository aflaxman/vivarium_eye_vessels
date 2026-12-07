import json, re, pathlib
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP
base = pathlib.Path('/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1')
m = json.load(open(base/'harness/runs/makings/making_1.json'))
lines = (base/'report/report.md').read_text().split('\n')
def same(shown, val):
    shown = shown.strip().strip('`')
    if shown in ('null', '-', ''):
        return val is None, 'null'
    if isinstance(val, bool):
        return shown == str(val).lower(), str(val)
    if val is None:
        return False, 'None'
    if isinstance(val, str):
        return shown == val, val
    s = shown.replace(',', '')
    dec = len(s.split('.')[1]) if '.' in s else 0
    r = round(val, dec)
    ok = abs(float(s) - val) <= 0.5 * 10 ** (-dec) + 1e-12
    return ok, repr(val)
cur_row = None; cur_set = None; n_checked = 0; bad = []
leak = []
i = 0
while i < len(lines):
    ln = lines[i]
    mm = re.match(r'^\*\*Row (S[0-9x\-K]+): the differences from the runs of ([0-9,]+) steps\*\*', ln)
    if mm:
        cur_row = mm.group(1); cur_set = 'comparisons' if mm.group(2) == '4,000' else 'comparisons_at_2000_steps'
    if ln.startswith('| difference | first | second | score | n |') and cur_row:
        j = i + 2
        comps = m[cur_row][cur_set]
        seen = []
        while j < len(lines) and lines[j].startswith('|'):
            c = [x.strip() for x in lines[j].strip().strip('|').split('|')]
            name = c[0].strip('`'); seen.append(name)
            e = comps[name]
            vals = [e['first'], e['second'], e['score'], e['n'], e['d'][0], e['d'][1], e['d'][2], e['mean'], e['sd'], e['margin'], e['bound'], e['caught_nine_in_ten']]
            for k, (sh, v) in enumerate(zip(c[1:], vals)):
                ok, tv = same(sh, v); n_checked += 1
                if not ok: bad.append((cur_row, cur_set, name, k, sh, tv))
            leak.append((cur_row, cur_set, name, e.get('counts_at_plus_margin'), e.get('counts_at_minus_margin'), e.get('stays_at_or_below_bound'), e.get('within_bound_of_0'), e.get('not_decided'), e['caught_nine_in_ten']))
            j += 1
        if seen != list(comps.keys()):
            bad.append((cur_row, cur_set, 'ORDER/SET', seen, list(comps.keys())))
        i = j; continue
    if ln.startswith('| difference | row | mean of the d_i |') and cur_row:
        j = i + 2; name = None
        comps = m[cur_row][cur_set]
        while j < len(lines) and lines[j].startswith('|'):
            c = [x.strip() for x in lines[j].strip().strip('|').split('|')]
            if c[0]: name = c[0].strip('`')
            e = comps[name]; rw = c[1]
            mean = e['mean'] if rw == 'all' else e['rows'][rw]['mean']
            vals = [mean, e['rows'][rw]['recall_first'], e['rows'][rw]['recall_second']]
            for k, (sh, v) in enumerate(zip(c[2:5], vals)):
                ok, tv = same(sh, v); n_checked += 1
                if not ok: bad.append((cur_row, cur_set, name, rw, k, sh, tv))
            if c[0]:
                ok, tv = same(c[5], e['rows_disagree_in_sign']); n_checked += 1
                if not ok: bad.append((cur_row, cur_set, name, 'disagree', c[5], tv))
            j += 1
        i = j; continue
    i += 1
print('checked', n_checked, 'bad', len(bad))
for b in bad: print(b)
print('--- caught vs counts')
for l in leak:
    print(l)

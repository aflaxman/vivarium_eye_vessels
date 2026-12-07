"""Hold the tables of every run in Annex 3 of the report against scores.json (reads only)."""
import json, re, math
from decimal import Decimal, ROUND_HALF_EVEN
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
sc = json.load(open(BASE + '/harness/runs/scores.json'))
gate = json.load(open(BASE + '/gate/gate.json'))
lines = open(BASE + '/report/report.md', encoding='utf-8').read().split('\n')
def cells(l): return [c.strip() for c in l.strip().strip('|').split('|')]
def same(text, value):
    t = text.replace(',', '').strip('`* ')
    if t in ('-', ''):
        return value is None or (isinstance(value, float) and math.isnan(value))
    if value is None: return False
    try: d = Decimal(t)
    except Exception: return False
    places = -d.as_tuple().exponent if d.as_tuple().exponent < 0 else 0
    v = Decimal(repr(float(value)))
    return abs(v - d) <= Decimal(1).scaleb(-places) / 2 + Decimal('1e-12')
sect = ''; held = 0; bad = []; tables = 0; skipped = {}
k = 0
while k < len(lines):
    l = lines[k]
    if l.startswith('#### Annex '): sect = l[5:].strip()
    if l.startswith('| arm | seed | steps | thresholds |') and sect.startswith('Annex 3.'):
        head = cells(l); tables += 1; j = k + 2
        while j < len(lines) and lines[j].startswith('|'):
            c = cells(lines[j]); arm, seed, steps, tset = c[0], c[1], c[2], c[3]
            run = f'{arm}_s{seed}' + ('_4000' if steps.replace(',', '') == '4000' else '')
            try:
                part = sc['runs'][run][{'of eye 6006': 'eye6006'}.get(tset, tset)]
            except KeyError:
                bad.append((j + 1, sect, run, tset, 'no such run or set')); j += 1; continue
            for h, t in zip(head[4:], c[4:]):
                name = h.strip('`')
                src = None
                if sect.startswith('Annex 3.15'): src = part['own_family']
                elif sect.startswith('Annex 3.14'): src = None
                else: src = part['main']
                if src is None or (name not in src and t not in ('-', '')):
                    skipped[sect] = skipped.get(sect, 0) + 1; continue
                held += 1
                if not same(t, src.get(name)):
                    bad.append((j + 1, sect, run, tset, name, t, src.get(name)))
            j += 1
        k = j; continue
    k += 1
print('tables of runs held:', tables, '; cells held against scores.json:', held, '; apart:', len(bad), '; cells not held (other layout):', skipped)
for b in bad[:25]: print('  APART', b)
# the 36 numbers of C2 (c)
rows = gate['steps']['9 printed for the report']['by_the_maker']['C1_to_C4_of_the_training_scans_printed_and_not_asked']['rows']
i = next(n for n, l in enumerate(lines) if l.startswith('| tube field | scan 0 | scan 1 |'))
n36 = 0; bad36 = []
for l in lines[i + 2:i + 8]:
    c = cells(l); f = int(c[0])
    for q in range(6):
        r = [x for x in rows if x['field'] == f and x['q'] == q][0]
        v = r['C2c'][1][1]; t = c[1 + q].replace('**', '').replace('(outside)', '').strip()
        n36 += 1
        if float(t) != v: bad36.append((f, q, t, v))
print('the 36 numbers of C2 (c):', n36, '; apart:', len(bad36), bad36[:5], '; outside 0.90:', [(x['field'], x['q'], x['C2c'][1][1]) for x in rows if x['field'] >= 7001 and x['C2c'][1][1] < 0.90])

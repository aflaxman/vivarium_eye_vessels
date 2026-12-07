"""Find every passage in curly quotation marks of the report and of the page in a text of the experiment (reads only)."""
import re, json, sys
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
SOURCES = {
    'protocol': 'protocol/protocol.md', 'addendum 1': 'protocol/addendum_1.md', 'addendum 2': 'protocol/addendum_2.md',
    'FORMAT': 'reading/records/FORMAT.md', 'SILENCES': 'reading/SILENCES.md', 'COORDINATOR': 'COORDINATOR.md',
    'DISCLOSURES': 'DISCLOSURES.md', 'gate.json': 'gate/gate.json', 'gate report': 'gate/report.md', 'harness README': 'harness/README.md',
}
def norm(s):
    s = s.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
    s = s.replace('\\"', '"')
    s = re.sub(r'^\s*>\s?', ' ', s, flags=re.M)
    s = s.replace('`', '').replace('*', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()
texts = {k: norm(open(BASE + '/' + p, encoding='utf-8').read()) for k, p in SOURCES.items()}
out = {}
for name in ('report.md', 'summary_for_the_owner.md'):
    raw = open(BASE + '/report/' + name, encoding='utf-8').read()
    quotes = re.findall('“(.*?)”', raw, flags=re.S)
    missing = []
    where = {}
    for q in quotes:
        nq = norm(q)
        hit = [k for k, t in texts.items() if nq in t]
        if not hit:
            # a trailing full stop or comma inside the marks may be the report's
            hit = [k for k, t in texts.items() if nq.rstrip('.,;:') in t]
        if not hit:
            missing.append(q)
        for h in hit[:1]:
            where[h] = where.get(h, 0) + 1
    print(name, ': passages in curly marks:', len(quotes), '; found:', len(quotes) - len(missing), '; not found:', len(missing))
    print('   first source of each:', where)
    for q in missing:
        print('   NOT FOUND:', q[:300])
    out[name] = {'passages': len(quotes), 'not_found': missing}
json.dump(out, open(BASE + '/report/check/quotes.json', 'w'), indent=1)

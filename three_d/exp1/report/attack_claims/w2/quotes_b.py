import re, json, sys, pathlib
base = pathlib.Path('/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1')
texts = {
 'protocol': base/'protocol/protocol.md',
 'addendum_1': base/'protocol/addendum_1.md',
 'addendum_2': base/'protocol/addendum_2.md',
 'FORMAT': base/'reading/records/FORMAT.md',
 'SILENCES': base/'reading/SILENCES.md',
 'COORDINATOR': base/'COORDINATOR.md',
 'DISCLOSURES': base/'DISCLOSURES.md',
 'gate_report': base/'gate/report.md',
 'reading_README': base/'reading/README.md',
}
def norm(s):
    s = re.sub(r'(?m)^>\s?', '', s)
    s = s.replace('**', '')
    return re.sub(r'\s+', ' ', s).strip()
def soft(s):
    s = norm(s)
    for a in '“”"‘’\'`*':
        s = s.replace(a, '')
    return re.sub(r'\s+', ' ', s)
src = {k: p.read_text() for k, p in texts.items()}
srcn = {k: norm(v) for k, v in src.items()}
srcs = {k: soft(v) for k, v in src.items()}
out = []
for name in ['report.md', 'summary_for_the_owner.md']:
    t = (base/'report'/name).read_text()
    lines = t.split('\n')
    for i, line in enumerate(lines, 1):
        for m in re.finditer(r'“([^”]*)”', line):
            q = m.group(1)
            qn = norm(q)
            exact = [k for k, v in srcn.items() if qn in v]
            softk = [k for k, v in srcs.items() if soft(q) in v]
            # where the report says it is from: text after the quote up to 80 chars
            after = line[m.end(): m.end()+90]
            before = line[max(0, m.start()-90): m.start()]
            out.append({'file': name, 'line': i, 'quote': q, 'exact_in': exact, 'soft_in': softk, 'after': after, 'before': before})
json.dump(out, open(base/'report/attack_claims/w2/quotes_b.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'quotes')
bad = [o for o in out if not o['exact_in']]
print(len(bad), 'not found exactly')
for o in bad:
    print('---', o['file'], o['line'], 'soft:', o['soft_in'])
    print(o['quote'][:400])

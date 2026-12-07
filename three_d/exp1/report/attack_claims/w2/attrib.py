import re, json, pathlib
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
def clean(s):
    s = re.sub(r'(?m)^>\s?', '', s)
    return s.replace('**', '')
def norm(s):
    return re.sub(r'\s+', ' ', clean(s)).strip()
# build normalised text with mapping to headings: process line by line
idx = {}
for k, p in texts.items():
    raw = p.read_text().split('\n')
    pos = 0; parts = []; marks = []  # (pos, heading)
    head = '(head)'
    sub = ''
    for ln in raw:
        c = clean(ln)
        m = re.match(r'^(#+)\s+(.*)', c)
        if m:
            head = m.group(2)[:70]
            sub = ''
        m2 = re.match(r'^\s*(\*\*)?((?:[A-G]\.)?\d+(?:\.\d+)*)\.?\s', ln.replace('> ', '').replace('**',''))
        n = re.sub(r'\s+', ' ', c).strip()
        if n:
            marks.append((pos, head, ln[:40]))
            parts.append(n); pos += len(n) + 1
    idx[k] = (' '.join(parts), marks)
q = json.load(open('quotes_b.json'))
import bisect
for o in q:
    qn = norm(o['quote'])
    res = []
    for k in o['exact_in']:
        t, marks = idx[k]
        i = t.find(qn)
        if i < 0:
            res.append(k + ':?'); continue
        j = bisect.bisect_right([m[0] for m in marks], i) - 1
        cnt = t.count(qn)
        res.append('%s[%s]%s' % (k, marks[j][1], ' x%d' % cnt if cnt > 1 else ''))
    claimed = re.findall(r'\(([^()]{3,60})\)', o['after'][:75])
    cb = re.findall(r'\(([^()]{3,60})\)[:,]?\s*$', o['before'])
    print(o['line'], '|', ' ; '.join(res), '|| claimed after:', claimed[:1], 'before:', cb, '||', o['quote'][:50])

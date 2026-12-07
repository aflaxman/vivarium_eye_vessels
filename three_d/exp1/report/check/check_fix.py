"""Hold every sentence that fix.md gives as new against the built report and page (reads only)."""
import re, json
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/report'
def norm(s):
    for a in '“”‘’"\'`*':
        s = s.replace(a, '')
    return re.sub(r'\s+', ' ', s).strip()
built = norm(open(BASE + '/report.md', encoding='utf-8').read()) + ' ' + norm(open(BASE + '/summary_for_the_owner.md', encoding='utf-8').read())
fix = open(BASE + '/fix.md', encoding='utf-8').read()
blocks = re.split(r'^### ', fix, flags=re.M)[1:]
res = []; n_pieces = 0; n_missing = 0
for b in blocks:
    head = b.split('\n', 1)[0].strip()
    m = re.search(r'^- \*\*New\.\*\* (.*)$', b, flags=re.M)
    decision = head.rsplit(':', 1)[-1].strip()
    entry = {'finding': head, 'decision': decision, 'pieces': 0, 'missing': []}
    if m:
        quoted = re.findall(r'"([^"]+)"', m.group(1))
        for q in quoted:
            for piece in re.split(r'\s*\.\.\.\s*', q):
                piece = norm(piece).strip(' .:;,')
                if len(piece) < 12:
                    continue
                entry['pieces'] += 1; n_pieces += 1
                if piece not in built:
                    entry['missing'].append(piece); n_missing += 1
    res.append(entry)
from collections import Counter
print('findings in fix.md:', len(res), Counter(e['decision'] for e in res))
print('quoted pieces held:', n_pieces, '; not found in the built files:', n_missing)
for e in res:
    if e['missing']:
        print('  ', e['finding'])
        for p in e['missing']:
            print('      MISSING:', p[:220])
    if e['pieces'] == 0:
        print('   (no quoted piece)', e['finding'])
json.dump(res, open(BASE + '/check/fix_pieces.json', 'w'), indent=1)

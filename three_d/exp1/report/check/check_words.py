"""Hold every word of a row and of an arm in the report and in the page against making_1.json and trained_out.json (reads only)."""
import json, re
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
m = json.load(open(BASE + '/harness/runs/makings/making_1.json')); tr = json.load(open(BASE + '/harness/runs/trained_out.json'))
rep = open(BASE + '/report/report.md', encoding='utf-8').read(); page = open(BASE + '/report/summary_for_the_owner.md', encoding='utf-8').read()
lines = rep.split('\n')
rows = list(m.keys()); bad = []; held = 0
def cells(l): return [c.strip() for c in l.strip().strip('|').split('|')]
# 1. the table of 'How to read this section'
i = next(k for k, l in enumerate(lines) if l.startswith('| row | `word` | `word_on_three_seeds` |'))
for l in lines[i + 2:i + 9]:
    c = cells(l); r = c[0]; x = m[r]
    want = ['`%s`' % x['word'], '`%s`' % x['word_on_three_seeds'], 'null' if x['word_on_five_seeds'] is None else x['word_on_five_seeds'], '{:,}'.format(x['read_at_steps']), str(x['cut']), str(x['seeds_3_and_4']['called']).lower(), str(x['seeds_3_and_4']['trained']).lower(), str(len(x['two_readings'])), str(len(x['sentences'])), 'null' if x['comparisons_on_five_seeds'] is None else '?']
    held += len(want)
    if c[1:] != want: bad.append(('how to read', r, c[1:], want))
# 2. the table 'row | its arms | ...'
i = next(k for k, l in enumerate(lines) if l.startswith('| row | its arms |'))
for l in lines[i + 2:i + 9]:
    c = cells(l); r = c[0]; x = m[r]
    arms = [a for a in x['trained_out'] if a != '2D-P']
    n2 = [a for a in arms if x['trained_out'][a]['at_2000'] == 'not trained out']; n4 = [a for a in arms if x['trained_out'][a]['at_4000'] == 'not trained out']
    want = [', '.join(arms), ', '.join(n2), '{:,} steps'.format(x['read_at_steps']), ', '.join(n4), '`%s`' % x['word']]
    held += len(want)
    if c[1:] != want: bad.append(('rows and arms', r, c[1:], want))
# 3. the table of the arms in THE GUARD (word at 2,000 / 4,000) and in B
for head in ('| arm | what it was taught on | rows that read it |', '| arm | runs of 2,000 steps | runs of 4,000 steps |'):
    i = next(k for k, l in enumerate(lines) if l.startswith(head))
    for l in lines[i + 2:i + 10]:
        c = cells(l); a = c[0]
        w2 = '`%s`' % tr['at_2000'][a]['word']; w4 = ('`%s`' % tr['at_4000'][a]['word']) if a in tr['at_4000'] else None
        held += 2
        if head.startswith('| arm | what'):
            if c[3] != w2: bad.append(('arms table', a, c[3], w2))
            if (c[5] != w4) and not (w4 is None and c[5] == 'no entry'): bad.append(('arms table', a, c[5], w4))
            rows_reading = [r for r in rows if a in m[r]['trained_out'] and a != '2D-P']
            held += 1
            txt = c[2]
            for r in rows:
                inn = re.search(r'\b%s\b(?!-K|x)' % re.escape(r), txt) is not None if r in ('S4', 'S2') else (r in txt)
                if (r in rows_reading) != inn and not (a in ('R0', '2D-P')):
                    bad.append(('arms table rows', a, r, txt))
        else:
            if c[3] != w2: bad.append(('B table', a, c[3], w2))
            if (c[4] != w4) and not (w4 is None and c[4] == '-'): bad.append(('B table', a, c[4], w4))
# 4. each guard table of a row in section C
k = 0; ntab = 0
while k < len(lines):
    if lines[k].startswith('| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps |'):
        ntab += 1; j = k + 2
        # which row: the nearest heading '### Row' above, and for S2x/S4-K the nearest bold line
        up = '\n'.join(lines[max(0, k - 12):k])
        while j < len(lines) and lines[j].startswith('|'):
            c = cells(lines[j]); a = c[0]
            w2 = '`%s`' % tr['at_2000'][a]['word']
            held += 2
            if c[1] != w2: bad.append(('row guard', a, c[1], w2))
            for t, v in ((c[2], tr['at_2000'][a]['loss_at_2000']), (c[3], tr['at_2000'][a]['loss_at_4000']), (c[4], tr['at_2000'][a]['ratio'])):
                held += 1
                if t != '%.6f' % v: bad.append(('row guard number', a, t, v))
            if a in tr['at_4000']:
                if c[5] != '`%s`' % tr['at_4000'][a]['word']: bad.append(('row guard', a, c[5], tr['at_4000'][a]['word']))
                for t, v in ((c[6], tr['at_4000'][a]['loss_at_4000']), (c[7], tr['at_4000'][a]['loss_at_8000']), (c[8], tr['at_4000'][a]['ratio'])):
                    held += 1
                    if t != '%.6f' % v: bad.append(('row guard number', a, t, v))
            else:
                if c[5] not in ('no entry', '-', 'null'): bad.append(('row guard', a, c[5], 'no entry'))
            j += 1
        k = j; continue
    k += 1
# 5. the guard's own table: 14 lines
i = next(k for k, l in enumerate(lines) if l.startswith('| arm | steps: n to 2 n |'))
for l in lines[i + 2:i + 16]:
    c = cells(l); a = c[0]; st = 'at_2000' if c[1].startswith('2,000') else 'at_4000'; e = tr[st][a]
    l1, l2 = (e['loss_at_2000'], e['loss_at_4000']) if st == 'at_2000' else (e['loss_at_4000'], e['loss_at_8000'])
    want = ['%.6f' % l1, '%.6f' % l2, '%.6f' % e['ratio'], '0.95', '%+.6f' % (e['ratio'] - 0.95), '%.2f %%' % ((1 - e['ratio']) * 100), ('%.2f %% higher' % ((0.95 / e['ratio'] - 1) * 100)) if e['ratio'] < 0.95 else ('%.2f %% lower' % ((1 - 0.95 / e['ratio']) * 100)), '`%s`' % e['word']]
    held += len(want)
    if c[2:] != want: bad.append(('guard table', a, st, c[2:], want))
    if abs(l2 / l1 - e['ratio']) > 1e-15: bad.append(('ratio is not the second loss over the first', a, st))
# 6. every place where a word of a row or of an arm is printed in backticks: only the words of the making and of the guard
ticks = set(re.findall(r'`((?:not decided|trained out|not trained out|pass|fail|no pass and no fail|wiring:)[^`]*)`', rep)) | set(re.findall(r'`((?:not decided|trained out|not trained out|pass|fail)[^`]*)`', page))
print('words in backticks in the report and the page:', sorted(ticks))
# 7. the words of each row section
for r in rows:
    pat = {'S1': '**The word.** `', 'S2': '**The word of S2.** `', 'S2x': '**The word of S2x.** `', 'S3': '**The word.** `', 'S4': '**The word of S4.** `', 'S4-K': '**The word of S4-K.** `', 'S5': '**The word.** `'}[r]
    sec = rep[rep.index('### Row ' + ('S2' if r == 'S2x' else 'S4' if r == 'S4-K' else r)):]
    sec = sec[:sec.index('\n### ', 5)] if '\n### ' in sec[5:] else sec
    idx = sec.find(pat); held += 1
    got = sec[idx + len(pat):].split('`')[0] if idx >= 0 else None
    if got != m[r]['word']: bad.append(('word of the row section', r, got, m[r]['word']))
print('row guard tables:', ntab, '; cells and words held:', held, '; apart:', len(bad))
for b in bad: print('  APART', b)
print('page: the word stands to the letter:', '`not decided: not trained out`' in page, '; other words of a row on the page:', [w for w in ('pass', 'fail') if re.search(r'\b%s\b' % w, page)])
for w in ('pass', 'fail'):
    print('  page,', w, ':', re.findall(r'[^.]*\b%s\b[^.]*\.' % w, page))

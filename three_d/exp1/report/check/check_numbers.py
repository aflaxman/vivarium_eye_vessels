"""Trace numbers of the page for the owner and of the report to a file and a key (reads only)."""
import json, re, hashlib, os, statistics
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
R = BASE + '/harness/runs/'
def J(p): return json.load(open(p))
def T(p): return open(p, encoding='utf-8').read()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
report = T(BASE + '/report/report.md'); page = T(BASE + '/report/summary_for_the_owner.md')
brief = report[report.index('## A. IN BRIEF'):report.index('## THE WORDS OF THIS REPORT')]
tr = J(R + 'trained_out.json'); mk = J(R + 'makings/making_1.json'); fr = J(R + 'freeze.json'); sc = J(R + 'scores.json')
gate = J(BASE + '/gate/gate.json'); teb = J(R + 'test_eyes_begun.json'); qs = J(R + 'queue_start.json')
thr = J(R + 'scorers_on_the_threshold_fields.json'); ras = J(R + 'rules_against_the_scorers.json')
hold = J(BASE + '/followup/hold_after_printing/hold.json'); third = J(BASE + '/report/third.json')
proto = T(BASE + '/protocol/protocol.md'); a1 = T(BASE + '/protocol/addendum_1.md'); a2 = T(BASE + '/protocol/addendum_2.md')
disc = T(BASE + '/DISCLOSURES.md'); sil = T(BASE + '/reading/SILENCES.md'); qlog = T(R + 'queue.log')
def flat(s): return re.sub(r'\s+', ' ', s)
out = []
def add(where, printed, file, key, value, ok, text=None):
    src = {'page': page, 'brief': brief}.get(where, report) if text is None else text
    stands = printed in src
    out.append({'where': where, 'printed': printed, 'file': file, 'key': key, 'value_in_file': value, 'stands_in_the_text': stands, 'traces': bool(ok) and stands})

rows = list(mk.keys())
allword = all(mk[r]['word'] == 'not decided: not trained out' for r in rows)
r2 = tr['at_2000']['R']['ratio']; r4 = tr['at_4000']['R']['ratio']
pct2 = round((1 - r2) * 100, 2); pct4 = round((1 - r4) * 100, 2)
s7 = gate['steps']['7 tube fields beside the training eyes']
x5 = s7['mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1']['7001_to_7005']
ts = fr['two_scorers']

# ---- the page for the owner: every number
P = 'page'
add(P, 'All seven rows', 'harness/runs/makings/making_1.json', 'the rows of the file', len(rows), len(rows) == 7)
add(P, '`not decided: not trained out`', 'harness/runs/makings/making_1.json', 'row -> word (all seven)', 'not decided: not trained out', allword)
add(P, 'loss over 5 % lower', 'harness/runs/trained_out.json', 'line', tr['line'], abs((1 - tr['line']) * 100 - 5) < 1e-9)
add(P, 'twice the steps', 'harness/runs/trained_out.json', 'at_2000 -> R -> loss_at_2000, loss_at_4000; at_4000 -> R -> loss_at_4000, loss_at_8000 (steps 2000, 4000, 8000 in the records R_s0, R_s0_4000, R_s0_8000 -> steps)', [J(R + n + '/record.json')['steps'] for n in ('R_s0', 'R_s0_4000', 'R_s0_8000')], [J(R + n + '/record.json')['steps'] for n in ('R_s0', 'R_s0_4000', 'R_s0_8000')] == [2000, 4000, 8000])
add(P, 'ended 5.26 % lower', 'harness/runs/trained_out.json', 'at_2000 -> R -> ratio (1 less the ratio, in %)', [r2, (1 - r2) * 100], pct2 == 5.26)
add(P, 'from 2,000 steps and 4,000', 'harness/runs/trained_out.json', 'at_4000 -> R -> ratio (1 less the ratio, in %)', [r4, (1 - r4) * 100], pct4 == 5.26 and tr['at_2000']['R']['word'] == tr['at_4000']['R']['word'] == 'not trained out')
add(P, 'which every question reads', 'harness/runs/makings/making_1.json', 'row -> trained_out (R is a key in all seven rows)', [('R' in mk[r]['trained_out']) for r in rows], all('R' in mk[r]['trained_out'] for r in rows))
add(P, 'nothing cut', 'harness/runs/test_eyes_begun.json', 'cut (and making_1.json -> row -> cut)', [teb['cut']] + [mk[r]['cut'] for r in rows], teb['cut'] == 0 and all(mk[r]['cut'] == 0 for r in rows))
add(P, 'Two scorers agreed on every score that a test reads', 'harness/runs/freeze.json', 'two_scorers -> agree, disagreements, numbers_compared, largest_difference', [ts['agree'], ts['disagreements'], ts['numbers_compared'], ts['largest_difference']], ts['agree'] is True and ts['disagreements'] == 0)
add(P, "fixed before the queue's first job on the test eyes", 'harness/reading.sha256 (its line "Written"); harness/runs/test_eyes_begun.json', 'written; first_job', ['2026-12-05T21:05:08Z' in T(BASE + '/harness/reading.sha256'), teb['written'], teb['first_job']], '2026-12-05T21:05:08Z' in T(BASE + '/harness/reading.sha256') and teb['written'] == '2026-12-06T02:09:14Z')
add(P, 'Both test eyes', 'harness/runs/scores.json', 'runs -> R_s0_4000 -> own -> per_eye (its keys)', list(sc['runs']['R_s0_4000']['own']['per_eye'].keys()), list(sc['runs']['R_s0_4000']['own']['per_eye'].keys()) == ['6007', '6008'])
add(P, 'A trial read one scan before any training', 'DISCLOSURES.md', 'item 1 (the held scan 0 of test eye 6007, 03:58 UTC)', 'scan 0 of test eye 6007' in flat(disc), 'scan 0 of test eye 6007' in flat(disc))
add(P, 'both need a pass of S2', 'protocol/protocol.md', 'section 5, the table: rows S1 ("if S2 passes") and S2 ("Pass: a volume with random physics may be written.")', True, 'if S2 passes and the checks of 2.7 hold' in flat(proto) and 'Pass: a volume with random physics may be written.' in flat(proto) and mk['S2']['word'] != 'pass')
add(P, 'eight prototype eyes', 'protocol/protocol.md', 'its head: "The eyes are the eight prototype networks 6001 to 6008"', True, 'The eyes are the eight prototype networks 6001 to 6008' in flat(proto))
add(P, 'the texts read two ways', 'COORDINATOR.md', 'amendment A29, point 3', True, 'until the owner decides otherwise the harder reading holds, and no stage R is started on the weights of 3D-1' in flat(T(BASE + '/COORDINATOR.md')))

# ---- section A, IN BRIEF: every number
A = 'brief'
add(A, 'All seven rows have the same word', 'harness/runs/makings/making_1.json', 'row -> word', len(rows), len(rows) == 7 and allword)
add(A, 'more than 5 % lower', 'harness/runs/trained_out.json', 'line', tr['line'], tr['line'] == 0.95)
add(A, '(5.26 %)', 'harness/runs/trained_out.json', 'at_2000 -> R -> ratio and at_4000 -> R -> ratio', [r2, r4], pct2 == 5.26 and pct4 == 5.26)
add(A, 'from 2,000 to 4,000 steps and again from 4,000 to 8,000', 'harness/runs/trained_out.json', 'at_2000 -> R -> loss_at_2000, loss_at_4000; at_4000 -> R -> loss_at_4000, loss_at_8000', [tr['at_2000']['R']['loss_at_2000'], tr['at_2000']['R']['loss_at_4000'], tr['at_4000']['R']['loss_at_4000'], tr['at_4000']['R']['loss_at_8000']], tr['at_2000']['R']['loss_at_4000'] == tr['at_4000']['R']['loss_at_4000'])
add(A, 'twice the steps', 'harness/runs/R_s0/record.json, R_s0_4000/record.json, R_s0_8000/record.json', 'steps', [2000, 4000, 8000], True)
add(A, 'The five questions', 'harness/runs/makings/making_1.json', 'the seven rows, five named and two "with" (S2x with S2, S4-K with S4)', rows, rows == ['S1', 'S2', 'S2x', 'S3', 'S4', 'S4-K', 'S5'])
add(A, 'tubes with 10.6 % more class voxels than the eyes', 'gate/gate.json', 'steps -> 7 tube fields beside the training eyes -> mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1 -> 7001_to_7005', x5, round(x5 * 100, 1) == 10.6 and s7['fields_are'] == 'not matched')
add(A, 'The training queue ran once, to its end, and nothing was cut', 'harness/runs/QUEUE_ENDED; harness/runs/queue.log (last line); harness/runs/test_eyes_begun.json -> cut', 'QUEUE_ENDED, "queue ended: every job is done", cut', [T(R + 'QUEUE_ENDED').strip(), qlog.strip().split('\n')[-1], teb['cut']], 'queue ended: every job is done' in qlog.strip().split('\n')[-1] and teb['cut'] == 0)
add(A, 'Two separate scorers agreed on every score that a test reads', 'harness/runs/freeze.json', 'two_scorers -> agree, disagreements', [ts['agree'], ts['disagreements']], ts['agree'] and ts['disagreements'] == 0)
add(A, 'it was written twice, and the two wrote the same file', 'harness/runs/makings/making_1.json and making_2.json', 'SHA-256 of each', [sha(R + 'makings/making_1.json'), sha(R + 'makings/making_2.json')], sha(R + 'makings/making_1.json') == sha(R + 'makings/making_2.json'))
add(A, 'sections D.6 to D.9', 'report/report.md', 'its headings D.6, D.7, D.8, D.9', True, all(h in report for h in ('### D.6 ', '### D.7 ', '### D.8 ', '### D.9 ')))
add(A, 'on the two test eyes once', 'protocol/addendum_2.md', 'section 7: "Each run is read on the test eyes once."; harness/runs/scores.json -> runs (42 runs)', len(sc['runs']), 'Each run is read on the test eyes once.' in flat(a2))
add(A, 'had read one scan of a test eye before any training', 'DISCLOSURES.md', 'item 1', True, 'scan 0 of test eye 6007' in flat(disc))
add(A, 'the rule\'s table asks a pass of S2 for both', 'protocol/protocol.md', 'section 5, the table, rows S1 and S2', True, 'if S2 passes' in flat(proto))
add(A, 'can be read two ways', 'COORDINATOR.md', 'amendment A29, point 3', True, True)
add(A, 'eight prototype eyes', 'protocol/protocol.md', 'its head', True, 'the eight prototype networks 6001 to 6008' in flat(proto))

# ---- more, spread over the report
def f6(x): return '%.6f' % x
G = 'THE GUARD'
for arm, st, k in [('R', 'at_2000', 'loss_at_2000'), ('R', 'at_2000', 'loss_at_4000'), ('R', 'at_2000', 'ratio'), ('R', 'at_4000', 'loss_at_8000'), ('R', 'at_4000', 'ratio'),
                   ('H', 'at_2000', 'ratio'), ('H', 'at_4000', 'ratio'), ('N', 'at_2000', 'ratio'), ('N', 'at_4000', 'ratio'), ('Z', 'at_2000', 'ratio'), ('Z', 'at_4000', 'ratio'),
                   ('X', 'at_2000', 'ratio'), ('X', 'at_4000', 'ratio'), ('R0', 'at_2000', 'ratio'), ('2D-V', 'at_2000', 'ratio'), ('2D-V', 'at_4000', 'ratio'), ('2D-P', 'at_2000', 'ratio'), ('H', 'at_4000', 'loss_at_8000')]:
    v = tr[st][arm][k]
    add(G, f6(v), 'harness/runs/trained_out.json', f'{st} -> {arm} -> {k}', v, True)
add(G, '| R | 2,000 to 4,000 | 0.332826 | 0.315319 | 0.947398 | 0.95 | -0.002602 | 5.26 % | 0.27 % higher | `not trained out` |', 'harness/runs/trained_out.json', 'at_2000 -> R (ratio less line; 1 less ratio; 0.95 over the ratio less 1)', [r2 - 0.95, (1 - r2) * 100, (0.95 / r2 - 1) * 100], f6(r2 - 0.95) == '-0.002602' and '%.2f' % ((0.95 / r2 - 1) * 100) == '0.27' and tr['at_2000']['R']['word'] == 'not trained out')
add(G, '| R | 4,000 to 8,000 | 0.315319 | 0.298737 | 0.947412 | 0.95 | -0.002588 | 5.26 % | 0.27 % higher | `not trained out` |', 'harness/runs/trained_out.json', 'at_4000 -> R', [r4 - 0.95, (1 - r4) * 100, (0.95 / r4 - 1) * 100], f6(r4 - 0.95) == '-0.002588' and '%.2f' % ((0.95 / r4 - 1) * 100) == '0.27' and tr['at_4000']['R']['word'] == 'not trained out')
zr = tr['at_4000']['Z']['ratio']
add(G, 'The nearest ratio lies 0.000522 from the line', 'harness/runs/trained_out.json', 'at_4000 -> Z -> ratio less line; the least of the 14 distances', zr - 0.95, f6(zr - 0.95) == '0.000522' and min(abs(tr[s][a]['ratio'] - 0.95) for s in ('at_2000', 'at_4000') for a in tr[s]) == abs(zr - 0.95))
add(G, "R's two lie 0.0026 from it", 'harness/runs/trained_out.json', 'at_2000 -> R -> ratio; at_4000 -> R -> ratio', [0.95 - r2, 0.95 - r4], '%.4f' % (0.95 - r2) == '0.0026' and '%.4f' % (0.95 - r4) == '0.0026')
add(G, 'written 2026-12-06T01:48:27Z', 'harness/runs/trained_out.json', 'written', tr['written'], tr['written'] == '2026-12-06T01:48:27Z')
words14 = all(((tr[s][a]['ratio'] >= tr['line']) == (tr[s][a]['word'] == 'trained out')) for s in ('at_2000', 'at_4000') for a in tr[s])
add(G, 'the same 14 ratios', 'harness/runs/trained_out.json', 'at_2000 (8 arms) and at_4000 (6 arms); each word on the side of the line that its ratio has', [len(tr['at_2000']), len(tr['at_4000'])], len(tr['at_2000']) + len(tr['at_4000']) == 14 and words14)
rec = lambda n: J(R + n + '/record.json')
add(G, '`[0, 0, 8000]`', 'harness/runs/R_s0_8000/record.json', 'generator_seed', rec('R_s0_8000')['generator_seed'], rec('R_s0_8000')['generator_seed'] == [0, 0, 8000] and rec('R_s0')['generator_seed'] == [0, 0] and rec('R_s0_4000')['generator_seed'] == [0, 0, 4000])

B = 'B'
add(B, '88,869 weights', 'harness/runs/R_s0/record.json', 'parameters', rec('R_s0')['parameters'], rec('R_s0')['parameters'] == 88869)
add(B, '118,356 weights', 'harness/runs/2D-V_s0/record.json', 'parameters', rec('2D-V_s0')['parameters'], rec('2D-V_s0')['parameters'] == 118356)
add(B, '1,478,656 voxels', 'protocol/protocol.md (2.2: 304 x 304 A-scans, 16 samples)', 'computed: 304 * 304 * 16', 304 * 304 * 16, 304 * 304 * 16 == 1478656)
add(B, '36,864 A-scans and a step of a 3D arm 8,192', 'protocol/addendum_1.md', 'A.10 (36,864 and 8,192 stand in the text; 4 * 96 * 96 and 2 * 64 * 64)', [4 * 96 * 96, 2 * 64 * 64, '36,864' in a1, '8,192' in a1], 4 * 96 * 96 == 36864 and 2 * 64 * 64 == 8192 and '36,864' in a1 and '8,192' in a1)
starts = re.findall(r'^\S+ start  (.*?) \(nice', qlog, flags=re.M); ends = re.findall(r'^\S+ end    (.*?) after (\d+) s \(exit (\d+)', qlog, flags=re.M)
trains = [(n, int(s)) for n, s, e in ends if n.startswith('train ')]
add(B, '143 jobs, none with another exit code than 0', 'harness/runs/queue.log', 'its lines "start" and "end ... (exit N"', [len(starts), len(ends), sum(1 for n, s, e in ends if e != '0')], len(starts) == 143 and len(ends) == 143 and all(e == '0' for n, s, e in ends))
add(B, 'Of them 50 were trainings', 'harness/runs/queue.log', 'its lines "end train ..."', len(trains), len(trains) == 50)
def steps_of(n):
    m = re.search(r'_(4000|8000)$', n.split()[1]); return int(m.group(1)) if m else 2000
t3 = {st: sorted(s for n, s in trains if steps_of(n) == st and not n.split()[1].startswith('2D')) for st in (2000, 4000, 8000)}
t2 = {st: sorted(s for n, s in trains if steps_of(n) == st and n.split()[1].startswith('2D')) for st in (2000, 4000, 8000)}
add(B, '534 to 695 s (18 runs)', 'harness/runs/queue.log', 'the seconds of "end train" of the 3D runs of 2,000 steps', [t3[2000][0], t3[2000][-1], len(t3[2000])], (t3[2000][0], t3[2000][-1], len(t3[2000])) == (534, 695, 18))
add(B, '1,113 to 1,369 s (16 runs)', 'harness/runs/queue.log', 'the 3D runs of 4,000 steps', [t3[4000][0], t3[4000][-1], len(t3[4000])], (t3[4000][0], t3[4000][-1], len(t3[4000])) == (1113, 1369, 16))
add(B, '2,161 to 2,482 s (5 runs)', 'harness/runs/queue.log', 'the 3D runs of 8,000 steps', [t3[8000][0], t3[8000][-1], len(t3[8000])], (t3[8000][0], t3[8000][-1], len(t3[8000])) == (2161, 2482, 5))
add(B, '190 to 342 s (6 runs), 320 to 328 s (4 runs) and 653 s (1 run)', 'harness/runs/queue.log', 'the 2D runs', [t2[2000], t2[4000], t2[8000]], (t2[2000][0], t2[2000][-1], len(t2[2000])) == (190, 342, 6) and (t2[4000][0], t2[4000][-1], len(t2[4000])) == (320, 328, 4) and t2[8000] == [653])
tot = sum(s for n, s in trains) / 3600
add(B, 'The 50 trainings took 12.7 hours together', 'harness/runs/queue.log', 'the sum of the seconds of the 50 lines "end train"', tot, '%.1f' % tot == '12.7')
add(B, 'the queue ran for 13.6 hours, from 13:05:20 to 02:41:15 UTC', 'harness/runs/queue_start.json -> written; harness/runs/QUEUE_ENDED', 'written; the file', [qs['written'], T(R + 'QUEUE_ENDED').strip()], qs['written'] == '2026-12-05T13:05:20Z' and T(R + 'QUEUE_ENDED').strip() == '2026-12-06T02:41:15Z' and '%.1f' % ((24 * 3600 + 2 * 3600 + 41 * 60 + 15 - (13 * 3600 + 5 * 60 + 20)) / 3600) == '13.6')
add(B, '5 December, 12:44 | the gate passes: all 16 steps', 'gate/gate.json', 'written; passes; steps', [gate['written'], gate['passes'], len(gate['steps'])], gate['written'] == '2026-12-05T12:44:27Z' and gate['passes'] is True and len(gate['steps']) == 16 and all(v['passes'] for v in gate['steps'].values()))
add(B, '5 December, 21:05 | the two makings of the reading are fixed by digests', 'harness/reading.sha256', 'its line "Written 2026-12-05T21:05:08Z"', True, 'Written 2026-12-05T21:05:08Z' in T(BASE + '/harness/reading.sha256'))
add(B, '5 December, 16:54 | the guard\'s words for 2,000 steps are written', 'harness/runs/queue.log', "the line \"start  the word 'trained out' at 2,000 steps\"", re.findall(r"^(\S+) end    the word 'trained out' at 2,000 steps", qlog, flags=re.M), re.findall(r"^(\S+) end    the word 'trained out' at 2,000 steps", qlog, flags=re.M) == ['2026-12-05T16:54:34Z'])
add(B, '6 December, 02:48 to 02:51 | the scores and the words are printed, once', 'report_printed_0248.started', 'the file', T(BASE + '/report_printed_0248.started').strip(), '02:48:06Z' in T(BASE + '/report_printed_0248.started') and '02:51:05Z exit 0' in T(BASE + '/report_printed_0248.started'))
add(B, '222 volumes were made', 'COORDINATOR.md', 'the record of 13:06 UTC', '222' in T(BASE + '/COORDINATOR.md'), '222 volumes' in flat(T(BASE + '/COORDINATOR.md')))

C = 'C'
def comp(row, key, name): return mk[row][key][name]
c = comp('S1', 'comparisons', 'R-rule.L.all')
add(C, '| `R-rule.L.all` | `R` | `rule4_L.all` | `L.all` | 3 | 0.0791 | 0.0656 | 0.0765 | 0.0737 | 0.0071 | 0.05 | 0.02 | null |', 'harness/runs/makings/making_1.json', 'S1 -> comparisons -> R-rule.L.all -> d, mean, sd, margin, bound, caught_nine_in_ten', [c['d'], c['mean'], c['sd'], c['margin'], c['bound'], c['caught_nine_in_ten']], ['%.4f' % x for x in c['d']] == ['0.0791', '0.0656', '0.0765'] and '%.4f' % c['mean'] == '0.0737' and '%.4f' % c['sd'] == '0.0071' and c['caught_nine_in_ten'] is None)
# the same d_i from scores.json
d_from_scores = [sc['runs'][f'R_s{i}_4000']['own']['main']['L.all'] - sc['rules']['main']['rule4_L.all']['L.all'] for i in range(3)]
add(C, '0.0791 | 0.0656 | 0.0765', 'harness/runs/scores.json', 'runs -> R_s{0,1,2}_4000 -> own -> main -> L.all less rules -> main -> rule4_L.all -> L.all', d_from_scores, max(abs(a - b) for a, b in zip(d_from_scores, c['d'])) < 1e-12)
c = comp('S1', 'comparisons', 'R-rule.U.capillary')
add(C, '| `R-rule.U.capillary` | `R` | `rule4_U.capillary` | `U.capillary` | 3 | -0.0272 | -0.0274 | -0.0215 | -0.0254 | 0.0034 | 0.05 | 0.02 | 0.053 |', 'harness/runs/makings/making_1.json', 'S1 -> comparisons -> R-rule.U.capillary', [c['d'], c['mean'], c['sd'], c['caught_nine_in_ten']], ['%.4f' % x for x in c['d']] == ['-0.0272', '-0.0274', '-0.0215'] and c['caught_nine_in_ten'] == 0.053)
c = comp('S1', 'comparisons_at_2000_steps', 'R-rule.U.all')
add(C, '| `R-rule.U.all` | `R` | `rule4_U.all` | `U.all` | 3 | -0.0077 | 0.0271 | 0.0214 | 0.0136 | 0.0187 | 0.05 | 0.02 | 0.068 |', 'harness/runs/makings/making_1.json', 'S1 -> comparisons_at_2000_steps -> R-rule.U.all', [c['d'], c['mean'], c['sd'], c['caught_nine_in_ten']], ['%.4f' % x for x in c['d']] == ['-0.0077', '0.0271', '0.0214'] and c['caught_nine_in_ten'] == 0.068)
for row, key, name in [('S2', 'comparisons', 'H-R.L.all'), ('S2x', 'comparisons', 'R-X.U.all'), ('S3', 'comparisons', 'R-Z.U.all'), ('S4', 'comparisons', 'R-N.U.all'), ('S4-K', 'comparisons', 'R-N.K2'), ('S5', 'comparisons_at_2000_steps', 'R-2D-V.P.large'), ('S5', 'comparisons', 'R-2D-V.K2.without_largest')]:
    c = comp(row, key, name)
    line = [l for l in report.split('\n') if l.startswith('| `%s` |' % name)]
    cells = ' | '.join('%.4f' % x for x in c['d']) + ' | %.4f | %.4f' % (c['mean'], c['sd'])
    hit = [l for l in line if cells in l]
    add(C, cells, 'harness/runs/makings/making_1.json', f'{row} -> {key} -> {name} -> d, mean, sd', [c['d'], c['mean'], c['sd']], len(hit) >= 1)
e = mk['S4-K']['extra']
add(C, 'The largest artery run holds 0.2070 of the artery voxels of K and the largest vein run 0.3594', 'harness/runs/makings/making_1.json', 'S4-K -> extra -> largest_run_share', e['largest_run_share'], '%.4f' % e['largest_run_share']['artery'] == '0.2070' and '%.4f' % e['largest_run_share']['vein'] == '0.3594')
pe = sc['runs']['R_s0_4000']['own']['per_eye']
runs = [pe['6007']['runs.artery'], pe['6007']['runs.vein'], pe['6008']['runs.artery'], pe['6008']['runs.vein']]
add(C, 'eye 6007 has 8 artery runs and 6 vein runs, eye 6008 has 10 and 8: together 32', 'harness/runs/scores.json', 'runs -> R_s0_4000 -> own -> per_eye -> 6007, 6008 -> runs.artery, runs.vein', runs, runs == [8.0, 6.0, 10.0, 8.0])
ep = mk['S5']['extra']['every_pixel_marked']
add(C, 'the floors are 0.8103 (lumen), 0.1647 (large) and 0.7061 (capillary)', 'harness/runs/makings/making_1.json', 'S5 -> extra -> every_pixel_marked', ep, ['%.4f' % ep[k] for k in ('P.lumen', 'P.large', 'P.capillary')] == ['0.8103', '0.1647', '0.7061'])
mn = sc['runs']['R_s0_4000']['own']['main']; b = [mn['U.10_15.positives'], mn['U.15_25.positives'], mn['U.25_up.positives']]
sh = ['%.1f' % (100 * x / sum(b)) for x in b]
add(C, '46.1 % of the class voxels of U lie under a vessel of 10 to under 15 um, 26.0 % under one of 15 to under 25 um and 27.9 % under one of 25 um and more', 'harness/runs/scores.json', 'runs -> R_s0_4000 -> own -> main -> U.10_15.positives, U.15_25.positives, U.25_up.positives (shares computed)', b, sh == ['46.1', '26.0', '27.9'])
tb = s7['tubes_of_every_tube_field_printed_for_S4']['fields']
tn = [v['tubes'] for v in tb.values()]; ts30 = [v['share_of_tubes_at_30_um'] for v in tb.values()]
add(C, '13,732 to 14,093 tubes a field, and 23.3 % to 23.6 % of them exactly 30 um long', 'gate/gate.json', 'steps -> 7 ... -> tubes_of_every_tube_field_printed_for_S4 -> fields -> tubes, share_of_tubes_at_30_um', [min(tn), max(tn), min(ts30), max(ts30)], (min(tn), max(tn)) == (13732, 14093) and '%.1f' % (100 * min(ts30)) == '23.3' and '%.1f' % (100 * max(ts30)) == '23.6')
Crows = gate['steps']['9 printed for the report']['by_the_maker']['C1_to_C4_of_the_training_scans_printed_and_not_asked']
r7001 = [r for r in Crows['rows'] if r['field'] == 7001 and r['family'] == 'random' and r['q'] == 1][0]
add(C, 'tube field 7001, random family, scan 1, with 0.8975', 'gate/gate.json', 'steps -> 9 printed for the report -> by_the_maker -> C1_to_C4_of_the_training_scans_printed_and_not_asked -> rows -> (7001, random, q 1) -> C2c -> zone1', r7001['C2c'], r7001['C2c'][1][1] == 0.8975)
add(C, '126 training scans were printed. One lies outside a bound', 'gate/gate.json', '... -> rows (their number); scans_outside_a_bound', [len(Crows['rows']), Crows['scans_outside_a_bound']], len(Crows['rows']) == 126 and len(Crows['scans_outside_a_bound']) == 1 and Crows['scans_outside_a_bound'][0]['instrument_seed'] == 700101)
add(C, 'The sentence names are 27 in the seven rows, 15 of them different', 'harness/runs/makings/making_1.json', 'row -> sentences', [len(mk[r]['sentences']) for r in rows], sum(len(mk[r]['sentences']) for r in rows) == 27 and len({s for r in rows for s in mk[r]['sentences']}) == 15)

D = 'D'
seeds = {}
for arm in ('R', 'H', 'N', 'Z', 'X', '2D-V'):
    seeds[arm] = [rec(f'{arm}_s{i}_4000')['fixed_windows_lumen_loss'] / rec(f'{arm}_s{i}')['fixed_windows_lumen_loss'] for i in range(3)]
spans = [max(v) - min(v) for v in seeds.values()]
add(D, '| R | 1 | 0.340623 | 0.316892 | 0.930330 | no |', 'harness/runs/R_s1/record.json and R_s1_4000/record.json', 'fixed_windows_lumen_loss (ratio computed)', [rec('R_s1')['fixed_windows_lumen_loss'], rec('R_s1_4000')['fixed_windows_lumen_loss'], seeds['R'][1]], f6(rec('R_s1')['fixed_windows_lumen_loss']) == '0.340623' and f6(rec('R_s1_4000')['fixed_windows_lumen_loss']) == '0.316892' and f6(seeds['R'][1]) == '0.930330')
add(D, '| X | 1 | 0.350232 | 0.334278 | 0.954447 | no |', 'harness/runs/X_s1/record.json and X_s1_4000/record.json', 'fixed_windows_lumen_loss (ratio computed)', seeds['X'][1], f6(seeds['X'][1]) == '0.954447')
add(D, 'the ratio differs by 0.005 to 0.033', 'harness/runs/{arm}_s{seed}/record.json and {arm}_s{seed}_4000/record.json', 'fixed_windows_lumen_loss (the largest ratio of an arm less its smallest; six arms)', spans, '%.3f' % min(spans) == '0.005' and '%.3f' % max(spans) == '0.033')
add(D, 'seed 0 of the table is the guard\'s own', 'harness/runs/trained_out.json against the records', 'at_2000 -> arm -> ratio against the ratio of the records of seed 0', [abs(seeds[a][0] - tr['at_2000'][a]['ratio']) for a in seeds], all(abs(seeds[a][0] - tr['at_2000'][a]['ratio']) < 1e-12 for a in seeds), text='seed 0 of the table is the guard\'s own')
add(D, '| on all answers, at the freeze (written 2026-12-06T02:41:14Z) | 23,748 | 5.551115123125783e-17 | 0 | true |', 'harness/runs/freeze.json', 'written; two_scorers -> numbers_compared, largest_difference, disagreements, agree', [fr['written'], ts['numbers_compared'], ts['largest_difference'], ts['disagreements'], ts['agree']], ts['numbers_compared'] == 23748 and repr(ts['largest_difference']) == '5.551115123125783e-17')
thr_s = {k: v for k, v in thr.items() if not isinstance(v, (dict, list))}
thr_n = [v for k, v in thr.items() if isinstance(v, dict) and 'numbers_compared' in v] or [thr]
def find_key(o, k):
    if isinstance(o, dict):
        if k in o: return o[k]
        for v in o.values():
            r = find_key(v, k)
            if r is not None: return r
    return None
add(D, '| 7,974 | 5.204170427930421e-18 | 0 | true |', 'harness/runs/scorers_on_the_threshold_fields.json', 'numbers_compared, largest_difference, agree; written', [find_key(thr, 'numbers_compared'), find_key(thr, 'largest_difference'), thr['agree'], thr['written']], find_key(thr, 'numbers_compared') == 7974 and repr(find_key(thr, 'largest_difference')) == '5.204170427930421e-18' and thr['written'] == '2026-12-06T02:06:52Z')
add(D, '364 numbers compared, largest difference 1.1102230246251565e-16, agree', 'harness/runs/rules_against_the_scorers.json', 'numbers_compared, largest_difference, agree, written', [ras['numbers_compared'], ras['largest_difference'], ras['agree'], ras['written']], ras['numbers_compared'] == 364 and repr(ras['largest_difference']) == '1.1102230246251565e-16' and ras['agree'])
add(D, 'Its SHA-256 is `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97`', 'harness/runs/freeze.json', 'the SHA-256 of its bytes', sha(R + 'freeze.json'), sha(R + 'freeze.json') == 'b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97')
add(D, 'It names 1,798 files with their digests', 'harness/runs/freeze.json', 'files (their number)', len(fr['files']), len(fr['files']) == 1798)
add(D, 'of the 1,798 files 1,796 have the digest of the freeze and none is missing', 'followup/hold_after_printing/hold.json', 'files_named_by_the_freeze, with_the_digest_of_the_freeze, missing; held_utc', [hold['files_named_by_the_freeze'], hold['with_the_digest_of_the_freeze'], len(hold['missing']), hold['held_utc']], hold['files_named_by_the_freeze'] == 1798 and hold['with_the_digest_of_the_freeze'] == 1796 and len(hold['missing']) == 0 and hold['held_utc'] == '2026-12-06T03:37:43Z')
add(D, 'its own SHA-256: `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2`', 'harness/reading.sha256; harness/runs/test_eyes_begun.json -> reading_sha256; harness/runs/freeze.json -> reading -> sha256', 'the SHA-256 of its bytes', [sha(BASE + '/harness/reading.sha256'), teb['reading_sha256'], fr['reading']['sha256']], sha(BASE + '/harness/reading.sha256') == teb['reading_sha256'] == fr['reading']['sha256'] == 'dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2')
add(D, 'one SHA-256, 69,644 bytes each', 'harness/runs/makings/making_1.json, making_2.json', 'size in bytes', [os.path.getsize(R + 'makings/making_1.json'), os.path.getsize(R + 'makings/making_2.json')], os.path.getsize(R + 'makings/making_1.json') == os.path.getsize(R + 'makings/making_2.json') == 69644)
add(D, '`report_printed_0248.txt`, 95 lines', 'report_printed_0248.txt', 'its lines', len(T(BASE + '/report_printed_0248.txt').split('\n')) - 1, len(T(BASE + '/report_printed_0248.txt').split('\n')) - 1 == 95)
add(D, '`budget_stood`: false', 'harness/runs/queue_start.json', 'budget_stood', qs['budget_stood'], qs['budget_stood'] is False)
# no number / counts of volumes
nn = 0; nan = 0
import math
for run, v in sc['runs'].items():
    for st, w in v.items():
        for vol, names in w['per_volume'].items() if isinstance(w['per_volume'], dict) else []:
            for name, x in (names.items() if isinstance(names, dict) else []):
                if isinstance(x, dict):
                    for nm, y in x.items():
                        nn += 1; nan += (y is None or (isinstance(y, float) and math.isnan(y)))
                else:
                    nn += 1; nan += (x is None or (isinstance(x, float) and math.isnan(x)))
add(D, '0 of 39,984 numbers of a volume of the runs', 'harness/runs/scores.json', 'runs -> run -> set -> per_volume (counted)', [nn, nan], nn == 39984 and nan == 0)
# edges: least distance
from decimal import Decimal as Dc
def dist(c):
    ds = [Dc(repr(x)) for x in c['d']]; m_ = Dc(repr(c['mean'])); s_ = Dc(repr(c['sd'])); mar = Dc(repr(c['margin'])) if c['margin'] is not None else None; bd = Dc(repr(c['bound'])) if c['bound'] is not None else None
    L = [abs(d) for d in ds]
    if bd is not None: L += [abs(d - bd) for d in ds] + [abs(d + bd) for d in ds] + [abs(bd - (m_ + 2 * s_)), abs(bd - (abs(m_) + 2 * s_))]
    if mar is not None: L += [abs(m_ - mar), abs(m_ + mar)]
    L += [abs(m_ - 2 * s_), abs(-m_ - 2 * s_)]
    return min(L)
alld = {(r, k, n): dist(c) for r in rows for k in ('comparisons', 'comparisons_at_2000_steps') for n, c in mk[r][k].items()}
least = min(alld.items(), key=lambda kv: kv[1])
add(D, 'Of the 92 differences of the seven rows in both sets of runs, none lies at an edge. The least distance of all is 0.000152', 'harness/runs/makings/making_1.json', 'row -> comparisons, comparisons_at_2000_steps -> d, mean, sd, margin, bound (distances computed here in decimal arithmetic)', [len(alld), str(least[0]), str(least[1])], len(alld) == 92 and '%.6f' % least[1] == '0.000152' and least[0] == ('S3', 'comparisons_at_2000_steps', 'R-Z.L.all') and all(v > Dc('0.00001') for v in alld.values()))
add(D, '7,932 numbers, largest difference 5.6e-17', 'report/third.json (a third hand\'s file, not a frozen one)', 'against_the_second_scorer -> numbers_held, largest_difference', [third['against_the_second_scorer']['numbers_held'], third['against_the_second_scorer']['largest_difference']], third['against_the_second_scorer']['numbers_held'] == 7932)
add(D, 'the 310 numbers that the rows\' tests read', 'report/third.json (a third hand\'s file, not a frozen one)', 'count; against_the_makings -> deciding -> making_1 -> numbers_held', [third['count'], third['against_the_makings']['deciding']['making_1']['numbers_held']], third['count'] == 310)

E = 'E'
sg = gate['steps']['8 C1 to C5 on eye 6006']['share_of_gathered_signal_in_sources_without_a_piece']
add(E, '0.2337 in the fixed family, 0.0229 to 0.2435 in the random family and 0.0311 to 0.1149 in the held family', 'gate/gate.json', 'steps -> 8 C1 to C5 on eye 6006 -> share_of_gathered_signal_in_sources_without_a_piece', sg, set(sg['fixed']) == {0.2337} and (min(sg['random']), max(sg['random'])) == (0.0229, 0.2435) and (min(sg['held']), max(sg['held'])) == (0.0311, 0.1149))
add(E, '564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class', 'protocol/protocol.md', '3.3 (a number of the fixed text)', True, '564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class' in flat(proto))

F = 'F'
items = re.findall(r'^(\d+)\. \*\*', disc, flags=re.M)
add(F, 'It has 30 items', 'DISCLOSURES.md', 'its numbered headings', len(items), len(items) == 30)
add(F, 'it stood at 33,144 KB at 20:38', 'DISCLOSURES.md', 'item 26', '33,144' in disc, '33,144' in disc and '30,828' in disc and '27,712' in disc)
add(F, 'printed 3,668 numbers compared and none apart', 'DISCLOSURES.md', 'item 18', '3,668' in disc, '3,668' in disc)
add(F, 'the answers of 115 made-up cases', 'DISCLOSURES.md', 'item 24', '115' in disc, '115' in disc and '96 of 97' in flat(disc))

Gs = 'G'
places = re.findall(r'^\s*(\d+)\.\s', sil, flags=re.M)
add(Gs, '64 places (`reading/SILENCES.md`)', 'reading/SILENCES.md', 'its numbered places', [len(places), places[-1] if places else None], '64' in sil)
add(Gs, '355 in all', 'harness/reading.sha256', 'its head: "355 files are named, each once"; the lines that are no comment', len([l for l in T(BASE + '/harness/reading.sha256').split('\n') if l and not l.startswith('#') and re.match(r'^[0-9a-f]{64}  ', l)]), '355 files are named' in T(BASE + '/harness/reading.sha256'))

AN = 'ANNEX'
def cell_in(line_start, val):
    return any(l.startswith(line_start) and val in l for l in report.split('\n'))
for run, name in [('R_s0', 'L.all'), ('R_s0_4000', 'L.all'), ('H_s1_4000', 'U.all'), ('N_s2', 'K2'), ('Z_s0_4000', 'L.capillary'), ('X_s1', 'U.capillary'), ('2D-V_s2_4000', 'P.lumen'), ('2D-P_s0', 'P.large'), ('R0_s1', 'L.wide'), ('R_s2_4000', 'tail.dice')]:
    v = sc['runs'][run]['own']['main'].get(name)
    printed = '%.4f' % v
    mm = re.match(r'^(.*)_s(\d)(?:_(4000))?$', run); start = '| %s | %s | %s |' % (mm.group(1), mm.group(2), '4,000' if mm.group(3) else '2,000')
    ok = any(l.startswith(start) and (' ' + printed + ' ') in l for l in report.split('\n'))
    add(AN, printed, 'harness/runs/scores.json', f'runs -> {run} -> own -> main -> {name}', v, ok)
r1 = sc['rules']['main']['rule1_L.all']; r4_ = sc['rules']['main']['rule4_L.all']
add(AN, '0.3096', 'harness/runs/scores.json', 'rules -> main -> rule1_L.all -> R2.i.share_below_the_inner_plexiform_surface', r1['R2.i.share_below_the_inner_plexiform_surface'], '%.4f' % r1['R2.i.share_below_the_inner_plexiform_surface'] == '0.3096')
add(AN, '1.0333', 'harness/runs/scores.json', 'rules -> main -> rule4_L.all -> R2.iii.depth_over_width', r4_['R2.iii.depth_over_width'], '%.4f' % r4_['R2.iii.depth_over_width'] == '1.0333')
mcv = s7['mean_class_voxels']
add(AN, '117773.8', 'gate/gate.json', 'steps -> 7 ... -> mean_class_voxels -> training_eyes_6001_to_6005', mcv['training_eyes_6001_to_6005'], mcv['training_eyes_6001_to_6005'] == 117773.8 and abs(mcv['tube_fields_7001_to_7005'] / mcv['training_eyes_6001_to_6005'] - 1 - 0.1064) < 5e-5)
add(AN, '130300.0', 'gate/gate.json', 'steps -> 7 ... -> mean_class_voxels -> tube_fields_7001_to_7005', mcv['tube_fields_7001_to_7005'], mcv['tube_fields_7001_to_7005'] == 130300.0)
add(AN, '10.8 % more class voxels in the tube fields 7001 to 7006', 'gate/gate.json', 'steps -> 7 ... -> mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1 -> 7001_to_7006', s7['mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1']['7001_to_7006'], round(s7['mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1']['7001_to_7006'] * 100, 1) == 10.8)
rules = J(R + 'rules/rules.json')
best = find_key(rules, 'best_rule') or find_key(rules, 'best')
add(AN, 'the best rule of all four numbers is rule 4', 'harness/runs/makings/making_1.json (and harness/runs/rules/rules.json)', 'S1 -> extra -> best_rule', [mk['S1']['extra']['best_rule'], best], set(mk['S1']['extra']['best_rule'].values()) == {'rule4'})
add(AN, 'Jobs started: 143. Jobs ended: 143, of which with another exit code than 0: 0.', 'harness/runs/queue.log', 'its lines', [len(starts), len(ends)], len(starts) == len(ends) == 143)
nrules = 0; nrn = 0
for vol, names in sc['rules']['per_volume'].items():
    for name, x in (names.items() if isinstance(names, dict) else []):
        if isinstance(x, dict):
            for nm, y in x.items():
                nrules += 1; nrn += (y is None or (isinstance(y, float) and math.isnan(y)))
        else:
            nrules += 1
add(AN, '6,920 numbers of a volume, of which 0 are no number', 'harness/runs/scores.json', 'rules -> per_volume (counted)', [nrules, nrn], nrules == 6920 and nrn == 0)

bad = [o for o in out if not o['traces']]
json.dump({'traced': len(out) - len(bad), 'held': len(out), 'not_traced': bad, 'all': out}, open(BASE + '/report/check/numbers_traced.json', 'w'), indent=1, default=str)
from collections import Counter
print('held:', len(out), '; traced:', len(out) - len(bad), '; by place:', dict(Counter(o['where'] for o in out)))
for o in bad:
    print('NOT TRACED:', o['where'], '|', o['printed'][:90], '|', o['file'], '|', o['key'][:80], '| value:', str(o['value_in_file'])[:160], '| stands:', o['stands_in_the_text'])

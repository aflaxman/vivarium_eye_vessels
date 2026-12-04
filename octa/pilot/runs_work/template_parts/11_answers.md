## 9. Answers, and what this run cannot say

### 9.1 Does a network trained on these prototype pictures alone come near the filter, the null set and the earlier simulator?

Primary score on the whole development part (in brackets the filter on the validation part, where it is
clean); the prototype rows are single trainings or means of two.

| test | best filter | null set | earlier simulator | prototype sets |
|---|---|---|---|---|
| OCTA-500, Dice | {{B('best_filter', 'octa500_3m')}} ({{B('best_filter', 'octa500_3m', 'val')}}) | {{B('null_set', 'octa500_3m')}} | {{B('earlier_simulator', 'octa500_3m')}}; with a stroke label {{B('earlier_simulator_stroke_label', 'octa500_3m')}} | {{R('octa500_3m')}} (six sets) |
| ROSE-1 superficial, Dice | {{B('best_filter', 'rose1_svc')}} ({{B('best_filter', 'rose1_svc', 'val')}}) | {{B('null_set', 'rose1_svc')}} | {{B('earlier_simulator', 'rose1_svc')}} | {{R('rose1_svc')}} (six sets) |
| Giarratano, Dice | {{B('best_filter', 'giarratano')}} ({{B('best_filter', 'giarratano', 'val')}}) | {{B('null_set', 'giarratano')}} | {{B('earlier_simulator', 'giarratano')}} | units_export_svc {{P('units_export_svc', 'giarratano')}}; trees_export_svc {{P('trees_export_svc', 'giarratano')}} |
| ROSE-1 deep, cl-F1@3 | {{B('best_filter', 'rose1_dvc')}} ({{B('best_filter', 'rose1_dvc', 'val')}}) | {{B('null_set', 'rose1_dvc')}} | {{B('earlier_simulator', 'rose1_dvc')}} | units_export_dvc {{P('units_export_dvc', 'rose1_dvc')}}; units_physics_dvc {{P('units_physics_dvc', 'rose1_dvc')}} |

(ROSE-1 rows: {{ROSE_NOTE}}.)

- **The null set: yes, clear of it** on the two tests that can tell a simulator from curves without
  anatomy: by {{RDU('octa500_3m', 'null_set')}} points on OCTA-500 and {{RDU('rose1_svc', 'null_set')}} on
  ROSE-1 superficial. Two of the twelve margins (the two mesh sets on OCTA-500) are inside what trainings
  can differ by. On Giarratano the set with capillaries is level with the null set, as the earlier
  simulator is: that test cannot tell. On ROSE-1 deep one set is far above and one level.
- **The earlier simulator: reached on ROSE-1 superficial, not on OCTA-500.** Below it on OCTA-500 by
  {{RDU('octa500_3m', 'earlier_simulator')}} points ({{RDU('octa500_3m', 'earlier_simulator_stroke_label')}}
  below its pictures with a stroke label, the like-for-like row); around it on ROSE-1 superficial
  ({{RD('rose1_svc', 'earlier_simulator')}} points, one set above it by less than a point); level on
  Giarratano; at or above it on ROSE-1 deep, where it has no ring to learn.
- **The filter: no.** Below it on every superficial test: by {{RDU('octa500_3m', 'best_filter')}} points
  on OCTA-500, {{RDU('rose1_svc', 'best_filter')}} on ROSE-1 superficial and
  {{DP('units_export_svc', 'giarratano', 'best_filter')}} on Giarratano (set with capillaries); on the
  validation parts, where the filter is clean, by {{RDU('octa500_3m', 'best_filter', part='val')}},
  {{RDU('rose1_svc', 'best_filter', part='val')}} and
  {{DP('units_export_svc', 'giarratano', 'best_filter', 'val')}}. The one row above a filter,
  units_physics_dvc on ROSE-1 deep, is there for a reason that is no merit of its pictures (section 8).
- **Why, on OCTA-500.** Not because these pictures teach a network to rank pixels worse: marking as many
  pixels as the graders, the four sets with capillaries score {{XR(CAP, 'octa500_3m', 'break_even_dice')}}
  and the earlier simulator's set {{X('kreitner', 'octa500_3m', 'break_even_dice')}}. Their networks mark
  {{f"{100 * min(x(n, 'octa500_3m', 'pred_fraction') / x(n, 'octa500_3m', 'label_fraction') for n in SVC6):.0f} to {100 * max(x(n, 'octa500_3m', 'pred_fraction') / x(n, 'octa500_3m', 'label_fraction') for n in SVC6):.0f} %"}}
  of what the graders mark; the likeliest cause is the `large` label, which cuts by a lumen that the
  pictures do not show (sections 6 and 7), and the slab of the test images may add to it.

### 9.2 What do capillaries add over trees only?

- **With the picture-plane instrument** (two seeds each) the set with capillaries is ahead on both tests
  in both seeds: by {{pts(e('units_export_svc', 'trees_export_svc', 'octa500_3m', 0)['mean'])}} and
  {{pts(e('units_export_svc', 'trees_export_svc', 'octa500_3m', 1)['mean'])}} points on OCTA-500 and by
  {{pts(e('units_export_svc', 'trees_export_svc', 'rose1_svc', 0)['mean'])}} and
  {{pts(e('units_export_svc', 'trees_export_svc', 'rose1_svc', 1)['mean'])}} on ROSE-1 superficial. The sign is safe, the
  size is not: it follows the trees-only set, whose two trainings lie
  {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} and {{pts(SEEDR('trees_export_svc', 'rose1_svc'))}} points
  apart.
- **With the thin-volume instrument** (one training each) they add nothing to a row
  (units: {{EP('units_physics_svc', 'trees_physics_svc', 'octa500_3m')}} and
  {{EP('units_physics_svc', 'trees_physics_svc', 'rose1_svc')}} points) or take from it (mesh:
  {{EP('mesh_physics_svc', 'trees_physics_svc', 'octa500_3m')}} and
  {{EP('mesh_physics_svc', 'trees_physics_svc', 'rose1_svc')}}).
- **What they change in a network**, on OCTA-500, in every pair: it stops taking clumps of capillaries
  for large vessels ({{XRPC(CAP, 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} of its centre line away
  from a labelled vessel, against {{XPC('trees_export_svc', 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}}
  and {{XPC('trees_physics_svc', 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} for trees only), it ranks
  pixels better (at the graders' number of pixels
  {{pts(x('units_export_svc', 'octa500_3m', 'break_even_dice') - x('trees_export_svc', 'octa500_3m', 'break_even_dice'))}},
  {{pts(x('units_physics_svc', 'octa500_3m', 'break_even_dice') - x('trees_physics_svc', 'octa500_3m', 'break_even_dice'))}}
  and {{pts(x('mesh_physics_svc', 'octa500_3m', 'break_even_dice') - x('trees_physics_svc', 'octa500_3m', 'break_even_dice'))}}
  points ahead), and it marks less, which is what the rows show. In the one pair with two seeds it is
  also the steadier between trainings ({{pts(SEEDR('units_export_svc', 'octa500_3m'))}} against
  {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} points).
- **On Giarratano** the set with capillaries is {{pts(e('units_export_svc', 'trees_export_svc', 'giarratano')['mean'])}}
  points ahead, and that measures the label: a set without capillaries has no capillary to mark, and
  random curves do as well as the capillaries here.

### 9.3 What do the thin twigs change?

Nothing that this run can see. mesh_physics_svc minus meshnotwigs_physics_svc:
{{EP('mesh_physics_svc', 'meshnotwigs_physics_svc', 'octa500_3m')}} points on OCTA-500 and
{{EP('mesh_physics_svc', 'meshnotwigs_physics_svc', 'rose1_svc')}} on ROSE-1 superficial, one training each,
with opposite signs and both inside what two trainings on one set can differ by.

### 9.4 What went wrong or was awkward?

Section 10 has the list. The five that a next run should not repeat or should know:

1. a `large` label cut by a lumen that the picture does not show (it decided the OCTA-500 rows);
2. one training per set (a second moved one set by {{pts(SEEDR('units_export_svc', 'octa500_3m'))}} points
   and another by {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}});
3. tables without a column that is free of the threshold (the harness shows a score at one operating
   point; the ranking had to be dug out of the saved weights);
4. a deep label that fills the ring (the faintest pictures got the best row);
5. the harness's own check fails after any development run until its protocol is filled again, and the
   protocol says the development mode does not touch it.

### 9.5 The three questions of the pilot as first asked

- *Does a network trained only on these pictures do better on real labels than a classical filter, a
  set without anatomy and the earlier simulator?* Than the set without anatomy: yes, on the two tests
  that can tell. Than the earlier simulator: no; level on ROSE-1 superficial. Than the filter: no.
- *Which combination does best?* Not to be chosen from this run: the instruments are superseded, and
  one training per set does not order sets (section 4). As the rows stand: units_export_svc on ROSE-1
  superficial ({{P('units_export_svc', 'rose1_svc')}}, the only set above the earlier simulator there),
  {{best('octa500_3m')}} on OCTA-500 ({{P(best('octa500_3m'), 'octa500_3m')}}, one training, by marking
  capillary clumps as vessels); at the graders' number of pixels on OCTA-500
  {{max(SVC6, key=lambda n: x(n, 'octa500_3m', 'break_even_dice'))}}
  ({{X(max(SVC6, key=lambda n: x(n, 'octa500_3m', 'break_even_dice')), 'octa500_3m', 'break_even_dice')}}).
- *How much do the capillaries matter?* Section 9.2: by the rows,
  {{pts(min(e('units_export_svc', 'trees_export_svc', t, sd)['mean'] for t in ('octa500_3m', 'rose1_svc') for sd in (0, 1)))}}
  to {{pts(max(e('units_export_svc', 'trees_export_svc', t, sd)['mean'] for t in ('octa500_3m', 'rose1_svc') for sd in (0, 1)))}}
  points with the picture-plane instrument and nothing or less with the thin-volume one; by what the
  networks do, in every pair.

### 9.6 What this run cannot say

- Anything about the simulator that is being built. Both instruments are prototypes that passed
  neither measurement nor a blind panel and are superseded; neither was calibrated for this; the
  capillary patterns are being redesigned.
- How good the pictures are apart from their labels. No label rule was tuned, and two of them (the
  `large` cut, the deep ring) decided their rows. A row here is a rule's row as much as a picture's.
- A result in the protocol's sense. Development parts only: home ground for the label rules, with
  clean validation parts of {{NIMG('octa500_3m', 'val')}}, {{NIMG('rose1_svc', 'val')}},
  {{NIMG('giarratano', 'val')}} and {{NIMG('rose1_dvc', 'val')}} images; the ROSE-1 rows are not free of the
  test pictures; no test part was read.
- An order of the sets. One small network, 2,000 steps, one training for {{NROWS(1)}} of the {{NROWS()}} rows, and a
  second seed that moved one set by {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} points.
- Whether pre-training on such pictures helps once a few real labels exist, which is what the
  project wants from them: there was no few-label run (it belongs to the test mode).
- Which design or instrument is better. It was not asked, and sections 4 and 5 show that this run
  could not have answered it.
- What a picture that looks real would score. The reverse test (section 7) says the real-trained
  networks read the picture-plane capillaries easily and disagree with the sets' labels; it does not
  say that any of these pictures passes for real, and two blind panels have said that they do not.


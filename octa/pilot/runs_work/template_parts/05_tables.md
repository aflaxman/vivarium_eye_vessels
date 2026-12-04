## 3. The tables

In every table: the primary score of the test on the whole development part, on the training part and
on the validation part; in a cell with several seeds the mean stands first and the seeds in brackets.
"The set's own label marks" is the share of pixels of the training target on the simulated training
pictures; "marked / labelled" the share that the network marks on the real images and the share that the
graders marked. The tables of differences are on the same real images: mean +- standard deviation of
the per-image differences and, in brackets, the number of images on which the set is the better one; a
set or a row of the bar with several seeds enters with its mean over the seeds.

### 3.1 OCTA-500 3 mm: large vessels (Dice)

The one test on which both instruments carry the same label rule, and the one for which the check of
the sets found nothing of the test part in a preset or a label constant of a prototype (the stroke
width of the pilot's `large` rule, 2.3 px, is the protocol's, measured on all 200 labels and the same on
the 140 training labels). The sets show the superficial slab only (section 2).

{{T('main', 'octa500_3m')}}

{{T('differences', 'octa500_3m')}}

- Above the null set: every set, by {{RDU('octa500_3m', 'null_set')}} points. The two smallest margins,
  {{DP('meshnotwigs_physics_svc', 'octa500_3m', 'null_set')}} and {{DP('mesh_physics_svc', 'octa500_3m', 'null_set')}}
  points (the two mesh sets, one training each, better on
  {{DN('meshnotwigs_physics_svc', 'octa500_3m', 'null_set')}} and {{DN('mesh_physics_svc', 'octa500_3m', 'null_set')}}
  eyes), are not safe against the spread between trainings that section 4 finds; the other four are.
  At the graders' number of pixels all six stand
  {{pts(min(x(n, 'octa500_3m', 'break_even_dice') for n in SVC6) - x('nullcurves', 'octa500_3m', 'break_even_dice'))}}
  to {{pts(max(x(n, 'octa500_3m', 'break_even_dice') for n in SVC6) - x('nullcurves', 'octa500_3m', 'break_even_dice'))}}
  points above the null set (section 6).
- Below the earlier simulator: every set, by {{RDU('octa500_3m', 'earlier_simulator')}} points; and by
  {{RDU('octa500_3m', 'earlier_simulator_stroke_label')}} points below the earlier simulator's pictures with
  a stroke label, which is the like-for-like row, because the pilot's `large` label is a stroke of
  constant width as well.
- Below the best filter: every set, by {{RDU('octa500_3m', 'best_filter')}} points on the whole development
  part and {{RDU('octa500_3m', 'best_filter', part='val')}} on the validation part, where the filter's
  parameters were not searched. No set is better than the filter on more than
  {{max(d(n, 'octa500_3m', 'best_filter')['a_better_on'] for n in SVC6)}} of the {{NIMG('octa500_3m')}} eyes.
- What the six have in common is that they are precise and incomplete: cl-prec@3
  {{RS('octa500_3m', 'cl_precision')}}, cl-rec@3 {{RS('octa500_3m', 'cl_recall')}}; they mark
  {{RS('octa500_3m', 'pred_fraction')}} of the pixels where the graders mark {{LF('octa500_3m')}} and their
  own training labels {{OWN('trees_export_svc', 'octa500_3m')}} to {{OWN('units_export_svc', 'octa500_3m')}}.
  Section 6 takes this apart: it is the operating point, not the ranking of the pixels, that puts
  them below the earlier simulator.
- The order of the rows on this test: {{', '.join(f"{n} {P(n, 'octa500_3m')}" for n in sorted(SVC6, key=lambda n: -p(n, 'octa500_3m')))}}.
  It is an order of single trainings and, for two sets, of means of two that lie
  {{pts(SEEDR('units_export_svc', 'octa500_3m'))}} and {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} points
  apart (section 4): not an order of the sets.

### 3.2 ROSE-1 superficial: thick vessels as pixels and centre lines (Dice)

Every row of a prototype set in this table: {{ROSE_NOTE}}. A network of such a row has seen no ROSE
image or label, but its training pictures were shaped by statistics of the test pictures as well.

{{T('main', 'rose1_svc')}}

{{T('differences', 'rose1_svc')}}

- Above the null set: every set, by {{RDU('rose1_svc', 'null_set')}} points, on all
  {{NIMG('rose1_svc')}} images. This floor depends on which curves a null set traces: the protocol's
  quick null set, which has no row in the tables, scored 0.606 on the test part (protocol, section 9.3);
  held against that floor, about {{pts(rng('rose1_svc')[0] - 0.606)}} to {{pts(rng('rose1_svc')[1] - 0.606)}}
  points remain, across two different parts of the data.
- Around the earlier simulator: from {{RD('rose1_svc', 'earlier_simulator')}} points. Only
  {{best('rose1_svc')}} is above it ({{D(best('rose1_svc'), 'rose1_svc', 'earlier_simulator')}}, better on
  {{DN(best('rose1_svc'), 'rose1_svc', 'earlier_simulator')}} images), by less than a point.
- Below the best filter: every set, by {{RDU('rose1_svc', 'best_filter')}} points on the whole development
  part and {{RDU('rose1_svc', 'best_filter', part='val')}} on the validation part (five images); no set is
  better than the filter on a single image of the 30
  ({{sum(d(n, 'rose1_svc', 'best_filter')['a_better_on'] for n in SVC6)}} of {{len(SVC6) * NIMG('rose1_svc')}}
  comparisons).
- In the centre-line scores the sets are where the earlier simulator is and above the filter in cl-F1@3
  ({{RS('rose1_svc', 'cl_f1')}} against {{BS('earlier_simulator', 'rose1_svc', 'cl_f1')}} and
  {{BS('best_filter', 'rose1_svc', 'cl_f1')}}): they find the labelled vessels (cl-rec@3
  {{RS('rose1_svc', 'cl_recall')}}) and lose Dice by where and how wide they mark.
- The handicap that the check of the sets expected for the picture-plane sets does not show as
  over-marking: units_export_svc was trained on a label that marks {{OWN('units_export_svc', 'rose1_svc')}}
  of its pictures and marks {{S('units_export_svc', 'rose1_svc', 'pred_fraction')}} of the real ones
  (graders {{LF('rose1_svc')}}). Section 6 and section 8 say what it marks instead.

### 3.3 Giarratano: every visible vessel (Dice)

Two sets only (stage ii). Without labels this test cannot tell a simulator from the null set
(protocol, section 9.3), and the rows say so again.

{{T('main', 'giarratano')}}

{{T('differences', 'giarratano')}}

- units_export_svc is level with the null set ({{D('units_export_svc', 'giarratano', 'null_set')}}, better
  on {{DN('units_export_svc', 'giarratano', 'null_set')}} regions) and with the earlier simulator
  ({{D('units_export_svc', 'giarratano', 'earlier_simulator')}}, {{DN('units_export_svc', 'giarratano', 'earlier_simulator')}}),
  and {{DP('units_export_svc', 'giarratano', 'best_filter')}} points below the filter
  ({{DP('units_export_svc', 'giarratano', 'best_filter', 'val')}} on the validation part). It marks
  {{S('units_export_svc', 'giarratano', 'pred_fraction')}} of the pixels where the rater marked
  {{LF('giarratano')}}: here the wide marks of its training label
  ({{OWN('units_export_svc', 'giarratano')}}) do come through (section 6).
- trees_export_svc, which has never seen a capillary, marks
  {{S('trees_export_svc', 'giarratano', 'pred_fraction')}} of the pixels and scores
  {{P('trees_export_svc', 'giarratano')}}: {{pts(p('units_export_svc', 'giarratano') - p('trees_export_svc', 'giarratano'))}}
  points below the set with capillaries and {{DP('trees_export_svc', 'giarratano', 'null_set')}} below the
  null set. On this test the capillaries are the label.

### 3.4 ROSE-1 deep: centre lines at the avascular zone (cl-F1@3)

Every row of a prototype set in this table: {{ROSE_NOTE}}. Two sets (stage iii), one training each, on
a test that the protocol calls weak (section 11, point 3) and with a label rule that the check of the
sets calls a test of the ring only. Read cl-rec@1 and the marked fraction in the zone beside cl-F1@3.

{{T('main', 'rose1_dvc')}}

{{T('differences', 'rose1_dvc')}}

- units_physics_dvc scores {{P('units_physics_dvc', 'rose1_dvc')}}: above the best filter
  ({{D('units_physics_dvc', 'rose1_dvc', 'best_filter')}} on the whole development part, better on
  {{DN('units_physics_dvc', 'rose1_dvc', 'best_filter')}} images; {{D('units_physics_dvc', 'rose1_dvc', 'best_filter', 'val')}}
  on the five validation images) and far above the null set and the earlier simulator, neither of
  which has a ring to learn. It is the only row of this pilot that is above a filter. The network
  trained on all real labels stands at {{SUP('rose1_dvc')}} on the validation part (under-trained:
  protocol, section 11).
- units_export_dvc scores {{P('units_export_dvc', 'rose1_dvc')}}, with a spread over the images of
  {{f3(row('units_export_dvc', 'rose1_dvc')['by_part']['all']['sd_over_images'])}}: on some images it marks next
  to nothing. It is {{DP('units_export_dvc', 'rose1_dvc', 'best_filter')}} points below the filter and
  {{DP('units_export_dvc', 'rose1_dvc', 'null_set')}} above the null set, which is inside what one seed
  leaves open on these 30 images (the protocol reads 3 points of cl-F1@3 as nothing there).
- So the instrument that the check called the weaker one for this test comes out ahead, by
  {{pts(e('units_export_dvc', 'units_physics_dvc', 'rose1_dvc')['mean'])}} points, on
  {{NIMG('rose1_dvc') - e('units_export_dvc', 'units_physics_dvc', 'rose1_dvc')['a_better_on']}} of the
  {{NIMG('rose1_dvc')}} images. Section 8 says why this is no praise of its pictures: its network has
  learned the place of the ring, which the faint thin-volume pictures leave as the only thing to learn.


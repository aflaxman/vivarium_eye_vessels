## 6. Label policy or picture: how much a network marks, and what that costs

The sets' labels were known to mark more than the graders did (`pilot/sets.md`, section 4;
`pilot/check.md`, section 4.1): `all` 0.54 to 0.60 of a picture against the rater's 0.43, thick or thin
of the picture-plane sets 0.28 to 0.31 against 0.198, and `large` a little less (0.057 against 0.066).
What a network makes of that on real pictures was measured here (`runs_work/diagnose.py`: every saved
network on the development images again, no training), in three readings:

1. its row: the score at the threshold that the simulated validation pictures gave;
2. the best threshold of the harness's grid, chosen with the real labels;
3. the Dice when the network marks, in each image, exactly as many pixels as the graders did (its most
   probable ones).

Readings 2 and 3 use real labels to move the operating point, so they are diagnoses and never rows.
Reading 3 takes the density of a label policy out of the score and leaves which pixels a network puts
first. The column after it is the Dice that the marked and the labelled share of each image would
allow if every mark were right. Seed 0 of every set, and of the bar. (Reading 3 does not hang on how equal
probabilities are ordered: tried for six networks of the mask tests on 20 images each, it is the same
to the last digit under random orders of tied pixels; `runs_work/logs/break_even_ties.json`.)

### OCTA-500

{{T('diagnosis', 'octa500_3m')}}

- Trained on labels that mark {{OWN('trees_export_svc', 'octa500_3m')}} to {{OWN('units_export_svc', 'octa500_3m')}}
  of a simulated picture, the six networks mark {{XR(SVC6, 'octa500_3m', 'pred_fraction')}} of a real one,
  where the graders mark {{X('units_export_svc', 'octa500_3m', 'label_fraction')}}. They do so with
  confidence: for {{sum(1 for n in SVC6 if dia(n, 'octa500_3m')['oracle_threshold'] == 0.05)}} of the six
  sets the best threshold of the grid is its lowest
  ({{dia('units_export_svc', 'octa500_3m')['oracle_threshold']}}), and there they still mark
  {{f3(dia('units_export_svc', 'octa500_3m')['sweep'][0]['predicted_fraction'])}} of the pixels
  (units_export_svc) and gain {{pts(x('units_export_svc', 'octa500_3m', 'oracle_mean') - x('units_export_svc', 'octa500_3m', 'mean_primary_record'))}}
  points.
- At the graders' number of pixels the four sets with capillaries score
  {{XR(CAP, 'octa500_3m', 'break_even_dice')}}: where the earlier simulator stands by the same reading
  ({{X('kreitner', 'octa500_3m', 'break_even_dice')}}), below its pictures with a stroke label
  ({{X('kreitnerstroke', 'octa500_3m', 'break_even_dice')}}) and far above the null set
  ({{X('nullcurves', 'octa500_3m', 'break_even_dice')}}). The two trees-only sets score
  {{X('trees_export_svc', 'octa500_3m', 'break_even_dice')}} and {{X('trees_physics_svc', 'octa500_3m', 'break_even_dice')}}.
- So the {{pts(min(x('kreitner', 'octa500_3m', 'mean_primary_record') - x(n, 'octa500_3m', 'mean_primary_record') for n in CAP))}}
  to {{pts(max(x('kreitner', 'octa500_3m', 'mean_primary_record') - x(n, 'octa500_3m', 'mean_primary_record') for n in CAP))}}
  points by which the rows of the sets with capillaries lie below the earlier simulator's row (seed 0 of
  each) are the operating point:
  {{pts(min(x(n, 'octa500_3m', 'break_even_dice') - x(n, 'octa500_3m', 'mean_primary_record') for n in CAP))}}
  to {{pts(max(x(n, 'octa500_3m', 'break_even_dice') - x(n, 'octa500_3m', 'mean_primary_record') for n in CAP))}}
  points lie between their rows and reading 3, against
  {{pts(x('kreitner', 'octa500_3m', 'break_even_dice') - x('kreitner', 'octa500_3m', 'mean_primary_record'))}}
  for the earlier simulator. Their marks are nearly all right (of their marked pixels only
  {{XRPC(CAP, 'octa500_3m', 'surplus_share_of_marks', digits=1)}} lie outside the label) and too few.
- Is the too-few label policy or picture? Both, and this pilot cannot split them. The rule marks a vessel
  from a lumen of 19.8 um whatever it looks like; the check of the sets found that in the simulated
  pictures the vessels just under the cut look like those just over it, and that both instruments draw
  the trees bolder than real pictures show them. A network that has to learn such a cut marks only what
  is unmistakably large; and the real images are projections of both plexuses, in which a large vessel
  may stand out less than in a superficial slab (not tested here). A set whose `large` label follows
  what a picture shows would tell label and picture apart.
- The between-set order of section 3.1 is mostly this operating point: by reading 3 the order is
  {{', '.join(f"{n} {X(n, 'octa500_3m', 'break_even_dice')}" for n in sorted(SVC6, key=lambda n: -x(n, 'octa500_3m', 'break_even_dice')))}}.

### ROSE-1 superficial

Every row of a prototype set: {{ROSE_NOTE}}.

{{T('diagnosis', 'rose1_svc')}}

- Here the three readings agree for every set to
  {{pts(max(x(n, 'rose1_svc', 'break_even_dice') - x(n, 'rose1_svc', 'mean_primary_record') for n in SVC6))}}
  points or less: the networks mark {{XR(SVC6, 'rose1_svc', 'pred_fraction')}} of the pixels where the
  graders mark {{X('units_export_svc', 'rose1_svc', 'label_fraction')}}, and the shares would allow a Dice of
  {{XR(SVC6, 'rose1_svc', 'ceiling_dice_of_the_fractions')}}. What is lost between that and
  {{R('rose1_svc')}} is which pixels, not how many.
- The excess of the picture-plane label does not come through: units_export_svc was trained on a label
  that marks {{OWN('units_export_svc', 'rose1_svc')}} of a picture and marks
  {{X('units_export_svc', 'rose1_svc', 'pred_fraction')}} of a real one; trees_export_svc, trained on
  {{OWN('trees_export_svc', 'rose1_svc')}}, marks {{X('trees_export_svc', 'rose1_svc', 'pred_fraction')}}. The
  real pictures show fewer of the bright, unbroken capillaries that the set's thin and thick policies
  taught the network to trace (in the picture-plane pictures a capillary has 0.77 of the grey of a wide
  vessel, in ROSE-1 0.42: check, section 7). Two faults that cancel in the count of pixels, not a label
  that fits.
- Which pixels: section 8. In short, the wide vessels and most traced capillaries are found, and
  {{XRPC(SVC6, 'rose1_svc', 'marks_elsewhere')}} of the marks lie on capillaries that the graders did not
  trace or beside a line.

### Giarratano

{{T('diagnosis', 'giarratano')}}

- Here the excess does come through, as width: units_export_svc, trained on a label that marks
  {{OWN('units_export_svc', 'giarratano')}} of a picture, marks {{X('units_export_svc', 'giarratano', 'pred_fraction')}}
  of a region where the rater marked {{X('units_export_svc', 'giarratano', 'label_fraction')}}. Marking as
  many pixels as the rater it would score {{X('units_export_svc', 'giarratano', 'break_even_dice')}} instead of
  {{X('units_export_svc', 'giarratano', 'mean_primary_record')}}:
  {{pts(x('units_export_svc', 'giarratano', 'break_even_dice') - x('units_export_svc', 'giarratano', 'mean_primary_record'))}}
  points of its Dice are the width of its label's marks. By that reading it is
  {{pts(x('units_export_svc', 'giarratano', 'break_even_dice') - x('nullcurves', 'giarratano', 'break_even_dice'))}}
  points above the null set ({{X('nullcurves', 'giarratano', 'break_even_dice')}}) and
  {{pts(x('units_export_svc', 'giarratano', 'break_even_dice') - x('kreitner', 'giarratano', 'break_even_dice'))}}
  above the earlier simulator ({{X('kreitner', 'giarratano', 'break_even_dice')}}), and at the level of the
  best filter at its own operating point ({{B('best_filter', 'giarratano')}}). One training, 30 regions:
  a direction to look in, not a result.
- trees_export_svc marks {{X('trees_export_svc', 'giarratano', 'pred_fraction')}}; even at the rater's
  number of pixels it reaches {{X('trees_export_svc', 'giarratano', 'break_even_dice')}}.

### ROSE-1 deep

Every row of a prototype set: {{ROSE_NOTE}}.

{{T('diagnosis', 'rose1_dvc')}}

- Both sets were trained on a grown label that marks {{OWN('units_export_dvc', 'rose1_dvc')}} of a
  picture; the graders' lines, grown alike, mark {{X('units_export_dvc', 'rose1_dvc', 'label_fraction')}} of a
  real image. The networks mark {{X('units_export_dvc', 'rose1_dvc', 'pred_fraction')}} and
  {{X('units_physics_dvc', 'rose1_dvc', 'pred_fraction')}}:
  {{round(x('units_export_dvc', 'rose1_dvc', 'pred_fraction') / x('units_export_dvc', 'rose1_dvc', 'label_fraction'), 1)}}
  and {{round(x('units_physics_dvc', 'rose1_dvc', 'pred_fraction') / x('units_physics_dvc', 'rose1_dvc', 'label_fraction'), 1)}}
  times the graders' share (the check expected about twice). The null set and the earlier simulator
  mark {{X('nullcurves', 'rose1_dvc', 'pred_fraction')}} and {{X('kreitner', 'rose1_dvc', 'pred_fraction')}}.
- The thresholds from the simulated validation pictures are
  {{REC('units_export_dvc', 'rose1_dvc', 'thresholds')[0]}} (the top of the grid) and
  {{REC('units_physics_dvc', 'rose1_dvc', 'thresholds')[0]}}; the best thresholds of the grid on the real
  images are {{dia('units_export_dvc', 'rose1_dvc')['oracle_threshold']}} and
  {{dia('units_physics_dvc', 'rose1_dvc')['oracle_threshold']}}. The break-even column is a Dice against
  lines grown to three pixels and says little on this test.


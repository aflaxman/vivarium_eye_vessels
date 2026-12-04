## 4. Spread between seeds

Two prototype sets have a second training (stage iv); the rows of the bar that have several stand
beside them. Primary score on the whole development part.

{{T('seeds')}}

- The two trainings of units_export_svc are {{pts(SEEDR('units_export_svc', 'octa500_3m'))}} points apart
  on OCTA-500 and {{pts(SEEDR('units_export_svc', 'rose1_svc'))}} on ROSE-1 superficial: as close as the
  trainings on the earlier simulator's set ({{pts(BSEEDR('earlier_simulator', 'octa500_3m'))}} and
  {{pts(BSEEDR('earlier_simulator', 'rose1_svc'))}}).
- The two trainings of trees_export_svc are {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} points apart
  on OCTA-500 and {{pts(SEEDR('trees_export_svc', 'rose1_svc'))}} on ROSE-1 superficial; the trainings on
  the null set, the least steady row of the bar, are {{pts(BSEEDR('null_set', 'octa500_3m'))}} and
  {{pts(BSEEDR('null_set', 'rose1_svc'))}} points apart on the same two tests.
- The difference is again the operating point. On OCTA-500 the two networks of trees_export_svc mark
  {{S0('trees_export_svc', 'octa500_3m', 'pred_fraction', 0)}} and
  {{S0('trees_export_svc', 'octa500_3m', 'pred_fraction', 1)}} of the pixels (units_export_svc:
  {{S0('units_export_svc', 'octa500_3m', 'pred_fraction', 0)}} and
  {{S0('units_export_svc', 'octa500_3m', 'pred_fraction', 1)}}), on ROSE-1
  {{S0('trees_export_svc', 'rose1_svc', 'pred_fraction', 0)}} and
  {{S0('trees_export_svc', 'rose1_svc', 'pred_fraction', 1)}} (units_export_svc:
  {{S0('units_export_svc', 'rose1_svc', 'pred_fraction', 0)}} and
  {{S0('units_export_svc', 'rose1_svc', 'pred_fraction', 1)}}). At the graders' number of pixels (reading 3 of
  section 6) the two networks of trees_export_svc are still
  {{pts(x('trees_export_svc', 'octa500_3m', 'break_even_dice', 0) - x('trees_export_svc', 'octa500_3m', 'break_even_dice', 1))}}
  points apart on OCTA-500 ({{X('trees_export_svc', 'octa500_3m', 'break_even_dice', 0)}} and
  {{X('trees_export_svc', 'octa500_3m', 'break_even_dice', 1)}}), those of units_export_svc
  {{pts(x('units_export_svc', 'octa500_3m', 'break_even_dice', 0) - x('units_export_svc', 'octa500_3m', 'break_even_dice', 1))}}
  ({{X('units_export_svc', 'octa500_3m', 'break_even_dice', 0)}} and
  {{X('units_export_svc', 'octa500_3m', 'break_even_dice', 1)}}).
- What follows for the rows with one training. How far two trainings on one set lie apart depends on
  the set, and it was measured for two sets of one instrument. The protocol's yardstick (a difference
  under a point between two sets is nothing, under two points against the null row) fits
  units_export_svc and does not fit trees_export_svc. For the four thin-volume sets, for Giarratano and
  for the deep slab the spread was not measured (outside the scope). Until it is, a difference between
  two single trainings of up to about {{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} points on OCTA-500
  and {{pts(SEEDR('trees_export_svc', 'rose1_svc'))}} on ROSE-1 superficial can be the seed; on the 30 deep
  images the protocol reads three points of cl-F1@3 as nothing, from sets that are not these.


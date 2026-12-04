**Read against the bar** (the protocol, section 9.3: a set passes the first test when its row is above the best
filter and above the earlier simulator's rows, on OCTA-500 the row with stroke labels, in Dice and in clDice,
with a marked fraction near the labelled one, and clear of the null set by more than seeds explain).

- In Dice at their own thresholds. Above the best filter on the validation part ([[f3(F('octa500_3m')['validation_part'])]]) by
  more than a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if (T('octa500_3m', t)['against'].get('filter_validation_part_own')) is not None and (T('octa500_3m', t)['against'].get('filter_validation_part_own')) > 0.01) or 'none']]; within a point of it: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if (T('octa500_3m', t)['against'].get('filter_validation_part_own')) is not None and abs(T('octa500_3m', t)['against'].get('filter_validation_part_own')) <= 0.01) or 'none']]. Above the earlier simulator
  ([[f3(m('octa500_3m', 'kreitner', 'own'))]]) by more than a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if (T('octa500_3m', t)['against'].get('earlier_own')) is not None and (T('octa500_3m', t)['against'].get('earlier_own')) > 0.01) or 'none']]; within a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if (T('octa500_3m', t)['against'].get('earlier_own')) is not None and abs(T('octa500_3m', t)['against'].get('earlier_own')) <= 0.01) or 'none']]. Above the earlier
  simulator's pictures with stroke labels ([[f3(m('octa500_3m', 'kreitnerstroke', 'own'))]]) by more than a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if (T('octa500_3m', t)['against'].get('stroke_own')) is not None and (T('octa500_3m', t)['against'].get('stroke_own')) > 0.01) or 'none']];
  within a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if (T('octa500_3m', t)['against'].get('stroke_own')) is not None and abs(T('octa500_3m', t)['against'].get('stroke_own')) <= 0.01) or 'none']].
- In clDice at their own thresholds. Above the filter ([[f3(F('octa500_3m')['cldice'])]]) by more than a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if ((mean(T('octa500_3m', t)['cldice_own']) - F('octa500_3m')['cldice'])) is not None and ((mean(T('octa500_3m', t)['cldice_own']) - F('octa500_3m')['cldice'])) > 0.01) or 'none']];
  within a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if ((mean(T('octa500_3m', t)['cldice_own']) - F('octa500_3m')['cldice'])) is not None and abs((mean(T('octa500_3m', t)['cldice_own']) - F('octa500_3m')['cldice'])) <= 0.01) or 'none']]. Above the earlier simulator's pictures with stroke labels
  ([[f3(m('octa500_3m', 'kreitnerstroke', 'cldice_own'))]]) by more than a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if ((mean(T('octa500_3m', t)['cldice_own']) - m('octa500_3m', 'kreitnerstroke', 'cldice_own'))) is not None and ((mean(T('octa500_3m', t)['cldice_own']) - m('octa500_3m', 'kreitnerstroke', 'cldice_own'))) > 0.01) or 'none']]; within a point: [[', '.join('`' + t + '`' for t in R2('octa500_3m') if ((mean(T('octa500_3m', t)['cldice_own']) - m('octa500_3m', 'kreitnerstroke', 'cldice_own'))) is not None and abs((mean(T('octa500_3m', t)['cldice_own']) - m('octa500_3m', 'kreitnerstroke', 'cldice_own'))) <= 0.01) or 'none']].
- Every round 2 set is clear of the null set: by [[pts(a_lo('octa500_3m', R2('octa500_3m'), 'null_own'))]] to
  [[pts(a_hi('octa500_3m', R2('octa500_3m'), 'null_own'))]] points at their own thresholds and by
  [[pts(a_lo('octa500_3m', R2('octa500_3m'), 'null_graders'))]] to
  [[pts(a_hi('octa500_3m', R2('octa500_3m'), 'null_graders'))]] at the graders' fraction (the null set's trainings lie up to [[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'] == 'nullcurves' and y['test'] == 'octa500_3m'))]] points apart).
- No round 2 network marks what the graders mark ([[f3(T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])]]): the sets
  of the pilot's label mark [[f3(lo('octa500_3m', INNER + SVC + ALL_INNER, 'marks_real'))]] to
  [[f3(hi('octa500_3m', INNER + SVC + ALL_INNER, 'marks_real'))]] of a real image, the sets of the second label
  [[f3(lo('octa500_3m', LARGE2, 'marks_real'))]] to [[f3(hi('octa500_3m', LARGE2, 'marks_real'))]]; every one marks its own
  label's share on its own pictures. The threshold at which a network of the pilot's label marks the graders'
  amount is [[lo('octa500_3m', INNER + SVC + ALL_INNER, 'graders_threshold')|.4f]] to
  [[hi('octa500_3m', INNER + SVC + ALL_INNER, 'graders_threshold')|.4f]], far below the harness's grid (0.05 to 0.95);
  for the second label it is [[lo('octa500_3m', LARGE2, 'graders_threshold')|.3f]] to
  [[hi('octa500_3m', LARGE2, 'graders_threshold')|.3f]].

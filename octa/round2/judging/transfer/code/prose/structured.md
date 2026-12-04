@@question Q1. The slab: does a network trained on the slab of both read real OCTA-500 images better than one trained on the superficial slab (the pilot's mismatch)? Same eyes, same label rule, form "loss".
@@carried yes
@@answer
Yes. The network trained on the slab of both is ahead of the one trained on the superficial slab of the same
eyes by [[pts(Q['Q1_slab']['summary']['graders']['mean'])]] points of Dice when both mark what the graders mark
and by [[pts(Q['Q1_slab']['summary']['row']['mean'])]] points when each stands at its own threshold, with the
same sign in every one of the [[Q['Q1_slab']['summary']['pairings']]] pairings of an inner with a superficial
training ([[', '.join(k + ' ' + str(len(p['seeds_a'])) + ' x ' + str(len(p['seeds_b'])) for k, p in Q['Q1_slab']['pairs'].items() if p)]]).
Most of the difference in the rows is how MUCH is marked: at their own thresholds the inner networks mark
[[f3(Q['Q1_slab']['summary']['marks_real_a']['mean'])]] of a real image and the superficial ones
[[f3(Q['Q1_slab']['summary']['marks_real_b']['mean'])]], where the graders mark
[[f3(T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])]] and both mark their label's
[[f3(Q['Q1_slab']['summary']['label_own_pictures_a'])]] on their own pictures; moved to equal marked fractions
the two are [[pts(Q['Q1_slab']['summary']['equal']['mean'])]] points apart. One superficial set, lobules, is unsteady (its
two trainings lie [[apart(Q['Q1_slab']['pairs']['lobules']['between_seeds_b']['row'])]] points apart in the rows); the smallest of
the [[Q['Q1_slab']['summary']['pairings'] ]] differences is still [[pts(Q['Q1_slab']['summary']['row']['min'])]] in the rows and
[[pts(Q['Q1_slab']['summary']['graders']['min'])]] at the graders' fraction. The slab does not close the gap to
the graders' amount: the inner networks still mark
[[100 * (1 - Q['Q1_slab']['summary']['marks_real_a']['mean'] / Q['Q1_slab']['summary']['marks_own_pictures_a'])|.0f]] % less on real
images than on their own pictures ([[f3(Q['Q1_slab']['summary']['marks_own_pictures_a'])]]), and
[[100 * (1 - Q['Q1_slab']['summary']['marks_real_a']['mean'] / T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])|.0f]] % less than
the graders.
@@size
Inner minus superficial, points of Dice: at the graders' fraction [[pts(Q['Q1_slab']['summary']['graders']['mean'])]]
([[pts(Q['Q1_slab']['summary']['graders']['min'])]] to [[pts(Q['Q1_slab']['summary']['graders']['max'])]] over the
pairings); at their own thresholds [[pts(Q['Q1_slab']['summary']['row']['mean'])]]
([[pts(Q['Q1_slab']['summary']['row']['min'])]] to [[pts(Q['Q1_slab']['summary']['row']['max'])]]); at equal marked
fractions [[pts(Q['Q1_slab']['summary']['equal']['mean'])]] ([[pts(Q['Q1_slab']['summary']['equal']['min'])]] to
[[pts(Q['Q1_slab']['summary']['equal']['max'])]]); each at its best single threshold
[[pts(Q['Q1_slab']['summary']['best']['mean'])]]. Per design at the graders' fraction:
[[', '.join(k + ' ' + pts(p['graders']['mean']) for k, p in Q['Q1_slab']['pairs'].items() if p and p.get('graders'))]].
Spread: two trainings of one of these sets are at most
[[apart(Q['Q1_slab']['summary']['graders']['largest_spread'])]] points apart at the graders' fraction and
[[apart(Q['Q1_slab']['summary']['row']['largest_spread'])]] at their own thresholds. Trainings of this question
with a record: [[P['Q1']['done']]] of [[P['Q1']['planned']]].

@@question Q2. The pattern: do the four sources (lobules, sprouts, fitted, round 1 units) differ? Inner sets on OCTA-500, superficial sets on ROSE-1 superficial and Giarratano, form "loss".
@@carried in sign only
@@answer
Hardly, and nowhere in a way that can be put on a pattern. OCTA-500 (the inner sets; the `large` label holds the
same vessels in all four): at the graders' fraction the four lie within
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['difference'])]] points ([[Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['highest'] ]] [[f3(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['means'][Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['highest']])]], [[Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['lowest'] ]] [[f3(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['means'][Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['lowest']])]]), which is what two trainings of one
set differ by ([[apart(Q['Q2_pattern']['tests']['octa500_3m']['largest_spread_between_two_trainings_of_one_set']['graders'])]]). In the rows lobules stands
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['pairs']['units__minus__lobules']['row']['mean'])]] points under units ([[apart(Q['Q2_pattern']['tests']['octa500_3m']['pairs']['units__minus__lobules']['row']['min'])]] to
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['pairs']['units__minus__lobules']['row']['max'])]] over the four pairings), [[apart(Q['Q2_pattern']['tests']['octa500_3m']['pairs']['lobules__minus__sprouts']['row']['mean'])]]
under sprouts and [[apart(Q['Q2_pattern']['tests']['octa500_3m']['pairs']['lobules__minus__fitted']['row']['mean'])]] under fitted, because its networks mark less of a real
image ([[f3(m('octa500_3m', 'r2_lobules_loss_inner', 'marks_real'))]] against
[[f3(m('octa500_3m', 'r2_units_loss_inner', 'marks_real'))]]); with the networks marking equally much that is
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['pairs']['units__minus__lobules']['equal']['mean'])]]. ROSE-1 superficial: within
[[apart(Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_graders']['difference'])]] points at the graders' fraction and within
[[apart(Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['difference'])]] in the rows ([[Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['highest'] ]] [[f3(Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['means'][Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['highest']])]], [[Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['lowest'] ]] [[f3(Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['means'][Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['lowest']])]]), in the order of how little each design's
label marks. Giarratano: the designs part into two pairs. Units and lobules stand
[[apart(min(Q['Q2_pattern']['tests']['giarratano']['pairs'][k]['graders']['mean'] for k in ('units__minus__sprouts', 'units__minus__fitted', 'lobules__minus__sprouts', 'lobules__minus__fitted')))]] to [[apart(max(Q['Q2_pattern']['tests']['giarratano']['pairs'][k]['graders']['mean'] for k in ('units__minus__sprouts', 'units__minus__fitted', 'lobules__minus__sprouts', 'lobules__minus__fitted')))]] points above
sprouts and fitted at the graders' fraction (every pairing between [[pts(min(Q['Q2_pattern']['tests']['giarratano']['pairs'][k]['graders']['min'] for k in ('units__minus__sprouts', 'units__minus__fitted', 'lobules__minus__sprouts', 'lobules__minus__fitted')))]] and
[[pts(max(Q['Q2_pattern']['tests']['giarratano']['pairs'][k]['graders']['max'] for k in ('units__minus__sprouts', 'units__minus__fitted', 'lobules__minus__sprouts', 'lobules__minus__fitted')))]]; two trainings of one set differ by up to
[[apart(Q['Q2_pattern']['tests']['giarratano']['largest_spread_between_two_trainings_of_one_set']['graders'])]]) and [[apart(min(Q['Q2_pattern']['tests']['giarratano']['pairs'][k]['row']['mean'] for k in ('units__minus__sprouts', 'units__minus__fitted', 'lobules__minus__sprouts', 'lobules__minus__fitted')))]] to
[[apart(max(Q['Q2_pattern']['tests']['giarratano']['pairs'][k]['row']['mean'] for k in ('units__minus__sprouts', 'units__minus__fitted', 'lobules__minus__sprouts', 'lobules__minus__fitted')))]] in the rows. They are the two pairs of the sets' own check: in sprouts and
fitted the renderer's `all` label holds a quarter to a third more skeleton and marks more than the picture shows
(README of the sets, 3.1 and 3.5), and their networks mark more of a region
([[f3(m('giarratano', 'r2_sprouts_loss_svc', 'marks_real'))]] and [[f3(m('giarratano', 'r2_fitted_loss_svc', 'marks_real'))]] against
[[f3(m('giarratano', 'r2_units_loss_svc', 'marks_real'))]] and [[f3(m('giarratano', 'r2_lobules_loss_svc', 'marks_real'))]]; the rater
[[f3(T('giarratano', 'kreitner')['graders_mark'])]]). Picture and label are not split by this run, so that gap is a finding
about the label before it is one about a pattern. Read from the superficial slab, the wrong slab for OCTA-500 (the sets of Q1; the same
`large` label in all four), the four lie farther apart in the rows, [[apart(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['difference'])]]
points ([[Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['highest'] ]] [[f3(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['means'][Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['highest']])]],
[[Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['lowest'] ]] [[f3(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['means'][Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_own']['lowest']])]]),
but one of these sets, lobules, lies [[apart(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['sets']['lobules']['between_seeds']['row'])]] points apart from itself between
its two trainings; the one gap between two steady sets is units over fitted,
[[pts(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['pairs']['units__minus__fitted']['row']['mean'])]] ([[pts(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['pairs']['units__minus__fitted']['row']['min'])]] to
[[pts(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['pairs']['units__minus__fitted']['row']['max'])]]), and at the graders' fraction it is
[[pts(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['pairs']['units__minus__fitted']['graders']['mean'])]] and the four lie within
[[apart(Q['Q2_pattern']['tests']['octa500_3m_from_the_superficial_slab']['range_between_designs_graders']['difference'])]]. For the choice between the four designs the test gives nothing.
@@size
Highest minus lowest design, means over the two trainings of each set, points of Dice (at the graders' fraction /
at their own thresholds); beside it what two trainings of one of these sets differ by at most. OCTA-500:
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['difference'])]] / [[apart(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_own']['difference'])]]; two trainings
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['largest_spread_between_two_trainings_of_one_set']['graders'])]] / [[apart(Q['Q2_pattern']['tests']['octa500_3m']['largest_spread_between_two_trainings_of_one_set']['row'])]]. ROSE-1 superficial:
[[apart(Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_graders']['difference'])]] / [[apart(Q['Q2_pattern']['tests']['rose1_svc']['range_between_designs_own']['difference'])]]; two trainings
[[apart(Q['Q2_pattern']['tests']['rose1_svc']['largest_spread_between_two_trainings_of_one_set']['graders'])]] / [[apart(Q['Q2_pattern']['tests']['rose1_svc']['largest_spread_between_two_trainings_of_one_set']['row'])]]. Giarratano:
[[apart(Q['Q2_pattern']['tests']['giarratano']['range_between_designs_graders']['difference'])]] / [[apart(Q['Q2_pattern']['tests']['giarratano']['range_between_designs_own']['difference'])]]; two trainings
[[apart(Q['Q2_pattern']['tests']['giarratano']['largest_spread_between_two_trainings_of_one_set']['graders'])]] / [[apart(Q['Q2_pattern']['tests']['giarratano']['largest_spread_between_two_trainings_of_one_set']['row'])]]. The two that are more than a point and
more than the yardstick: lobules against units in the rows of OCTA-500
([[pts(-Q['Q2_pattern']['tests']['octa500_3m']['pairs']['units__minus__lobules']['row']['mean'])]]; [[pts(-Q['Q2_pattern']['tests']['octa500_3m']['pairs']['units__minus__lobules']['graders']['mean'])]] at the graders'
fraction), and units and lobules against sprouts and fitted on Giarratano (label and picture together). Trainings of
this question with a record: [[P['Q2']['done']]] of [[P['Q2']['planned']]] (the inner sets of units and sprouts are counted
under Q1).

@@question Q3. The form: every capillary ("all") against the stand-in loss ("loss"); units and sprouts, the inner set on OCTA-500 and the superficial set on ROSE-1 superficial and Giarratano.
@@carried yes
@@answer
Every capillary is the better form: in the rows on OCTA-500 and on Giarratano, at the graders' fraction on ROSE-1
superficial, and on no test the worse one. OCTA-500 (the inner sets; the `large` label holds the
same vessels in both forms): "all" minus "loss" [[pts(Q['Q3_form']['summary']['octa500_3m']['row']['mean'])]] ([[pts(Q['Q3_form']['summary']['octa500_3m']['row']['min'])]] to [[pts(Q['Q3_form']['summary']['octa500_3m']['row']['max'])]]) points of Dice at the networks' own thresholds and
[[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['mean'])]] ([[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['min'])]] to [[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['max'])]]) at the graders' fraction; the "all" networks mark [[f3(Q['Q3_form']['summary']['octa500_3m']['marks_real_a']['mean'])]] against [[f3(Q['Q3_form']['summary']['octa500_3m']['marks_real_b']['mean'])]] of a real image for the "loss" networks
(graders [[f3(T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])]]). Giarratano: [[pts(Q['Q3_form']['summary']['giarratano']['row']['mean'])]] ([[pts(Q['Q3_form']['summary']['giarratano']['row']['min'])]] to [[pts(Q['Q3_form']['summary']['giarratano']['row']['max'])]]) and [[pts(Q['Q3_form']['summary']['giarratano']['graders']['mean'])]] ([[pts(Q['Q3_form']['summary']['giarratano']['graders']['min'])]] to [[pts(Q['Q3_form']['summary']['giarratano']['graders']['max'])]]); here
"all" marks less, [[f3(Q['Q3_form']['summary']['giarratano']['marks_real_a']['mean'])]] against [[f3(Q['Q3_form']['summary']['giarratano']['marks_real_b']['mean'])]] (the rater [[f3(T('giarratano', 'kreitner')['graders_mark'])]]). ROSE-1 superficial:
[[pts(Q['Q3_form']['summary']['rose1_svc']['row']['mean'])]] ([[pts(Q['Q3_form']['summary']['rose1_svc']['row']['min'])]] to [[pts(Q['Q3_form']['summary']['rose1_svc']['row']['max'])]]) in the rows and [[pts(Q['Q3_form']['summary']['rose1_svc']['graders']['mean'])]] ([[pts(Q['Q3_form']['summary']['rose1_svc']['graders']['min'])]] to [[pts(Q['Q3_form']['summary']['rose1_svc']['graders']['max'])]]) at the graders' fraction; "all" marks more, [[f3(Q['Q3_form']['summary']['rose1_svc']['marks_real_a']['mean'])]] against [[f3(Q['Q3_form']['summary']['rose1_svc']['marks_real_b']['mean'])]] (graders
[[f3(T('rose1_svc', 'kreitner')['graders_mark'])]]), and loses by that what it gains in which pixels it puts first.
The stand-in loss buys nothing on any of the three tests, ROSE-1 included, to whose pictures it stands nearest
by the sets' own measurements.
@@size
"All" minus "loss", points of Dice, mean (range over the pairings). OCTA-500: at their own thresholds [[pts(Q['Q3_form']['summary']['octa500_3m']['row']['mean'])]] ([[pts(Q['Q3_form']['summary']['octa500_3m']['row']['min'])]] to [[pts(Q['Q3_form']['summary']['octa500_3m']['row']['max'])]]), at the graders' fraction [[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['mean'])]] ([[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['min'])]] to [[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['max'])]]), at equal marked fractions [[pts(Q['Q3_form']['summary']['octa500_3m']['equal']['mean'])]]; two trainings of one of these sets up to [[apart(Q['Q3_form']['summary']['octa500_3m']['row']['largest_spread'])]] and [[apart(Q['Q3_form']['summary']['octa500_3m']['graders']['largest_spread'])]] points apart (own thresholds, graders' fraction); [[Q['Q3_form']['summary']['octa500_3m']['pairings'] ]] pairings. ROSE-1 superficial: at their own thresholds [[pts(Q['Q3_form']['summary']['rose1_svc']['row']['mean'])]] ([[pts(Q['Q3_form']['summary']['rose1_svc']['row']['min'])]] to [[pts(Q['Q3_form']['summary']['rose1_svc']['row']['max'])]]), at the graders' fraction [[pts(Q['Q3_form']['summary']['rose1_svc']['graders']['mean'])]] ([[pts(Q['Q3_form']['summary']['rose1_svc']['graders']['min'])]] to [[pts(Q['Q3_form']['summary']['rose1_svc']['graders']['max'])]]), at equal marked fractions [[pts(Q['Q3_form']['summary']['rose1_svc']['equal']['mean'])]]; two trainings of one of these sets up to [[apart(Q['Q3_form']['summary']['rose1_svc']['row']['largest_spread'])]] and [[apart(Q['Q3_form']['summary']['rose1_svc']['graders']['largest_spread'])]] points apart (own thresholds, graders' fraction); [[Q['Q3_form']['summary']['rose1_svc']['pairings'] ]] pairings. Giarratano: at their own thresholds [[pts(Q['Q3_form']['summary']['giarratano']['row']['mean'])]] ([[pts(Q['Q3_form']['summary']['giarratano']['row']['min'])]] to [[pts(Q['Q3_form']['summary']['giarratano']['row']['max'])]]), at the graders' fraction [[pts(Q['Q3_form']['summary']['giarratano']['graders']['mean'])]] ([[pts(Q['Q3_form']['summary']['giarratano']['graders']['min'])]] to [[pts(Q['Q3_form']['summary']['giarratano']['graders']['max'])]]), at equal marked fractions [[pts(Q['Q3_form']['summary']['giarratano']['equal']['mean'])]]; two trainings of one of these sets up to [[apart(Q['Q3_form']['summary']['giarratano']['row']['largest_spread'])]] and [[apart(Q['Q3_form']['summary']['giarratano']['graders']['largest_spread'])]] points apart (own thresholds, graders' fraction); [[Q['Q3_form']['summary']['giarratano']['pairings'] ]] pairings. Trainings of
this question with a record: [[P['Q3']['done']]] of [[P['Q3']['planned']]].

@@question Q4. The label: the second large-vessel rule against the pilot's; units and sprouts, `_loss_inner_large2` against `_loss_inner` on OCTA-500.
@@carried yes
@@answer
Yes, and it is the largest effect of this test. On the SAME pictures (the inner sets of units and sprouts, form
"loss") the network of the second label is ahead of the network of the pilot's label by [[pts(Q['Q4_label']['summary']['row']['mean'])]]
points of Dice at their own thresholds ([[pts(Q['Q4_label']['summary']['row']['min'])]] to [[pts(Q['Q4_label']['summary']['row']['max'])]] over [[Q['Q4_label']['summary']['pairings'] ]]
pairings) and by [[pts(Q['Q4_label']['summary']['graders']['mean'])]] with both at the graders' fraction ([[pts(Q['Q4_label']['summary']['graders']['min'])]] to
[[pts(Q['Q4_label']['summary']['graders']['max'])]]); it marks [[f3(Q['Q4_label']['summary']['marks_real_a']['mean'])]] of a real image where the pilot's marks
[[f3(Q['Q4_label']['summary']['marks_real_b']['mean'])]] and the graders [[f3(T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])]]. On the ten
validation eyes, the only ones of the 150 that the rule's two numbers were not set on, the difference is the same
([[pts(Q['Q4_label']['summary']['row_val']['mean'])]] and [[pts(Q['Q4_label']['summary']['graders_val']['mean'])]]). With the second label the two inner sets stand at
[[f3(lo('octa500_3m', LARGE2, 'own'))]] to [[f3(hi('octa500_3m', LARGE2, 'own'))]] at their own thresholds: above the best filter
([[f3(F('octa500_3m')['whole'])]]; on the validation part [[f3(lo('octa500_3m', LARGE2, 'own_validation_part'))]] to
[[f3(hi('octa500_3m', LARGE2, 'own_validation_part'))]] against [[f3(F('octa500_3m')['validation_part'])]]) and above the earlier
simulator's pictures with stroke labels ([[f3(m('octa500_3m', 'kreitnerstroke', 'own'))]]), the first simulated sets of this
project to be so; in clDice ([[f3(lo('octa500_3m', LARGE2, 'cldice_own'))]] to [[f3(hi('octa500_3m', LARGE2, 'cldice_own'))]]) they are
above the filter ([[f3(F('octa500_3m')['cldice'])]]) and not above the earlier simulator's rows
([[f3(m('octa500_3m', 'kreitner', 'cldice_own'))]]; with stroke labels [[f3(m('octa500_3m', 'kreitnerstroke', 'cldice_own'))]]). What the
rule changes is what is asked of the network, not what carries over to real pictures: its networks mark
[[100 * (1 - Q['Q4_label']['summary']['marks_real_a']['mean'] / Q['Q4_label']['summary']['marks_own_pictures_a'])|.0f]] % less on real images than on their own pictures, as
those of the pilot's label do ([[100 * (1 - Q['Q4_label']['summary']['marks_real_b']['mean'] / Q['Q4_label']['summary']['marks_own_pictures_b'])|.0f]] %), and at the graders'
fraction they find no more of the graders' centre line (cl-rec@3
[[f3(mean([m('octa500_3m', t, 'cl_recall_graders') for t in LARGE2]))]] against
[[f3(mean([m('octa500_3m', t, 'cl_recall_graders') for t in ('r2_units_loss_inner', 'r2_sprouts_loss_inner')]))]]). They draw a wide vessel as wide as the graders drew it
(error analysis: [[WM(0, 'own', 'label_area_3_to_5px_marked')|.2f]] of the label's area on vessels drawn 3 to 4 px wide is
marked, against [[WM(2, 'own', 'label_area_3_to_5px_marked')|.2f]] with the pilot's strokes of one width) and reach the graders'
amount without going on to clutter. The gain is a gain of the label rule on these pictures: the earlier simulator's
pictures were not given this rule.
@@size
Second rule minus the pilot's, points of Dice, mean (range over [[Q['Q4_label']['summary']['pairings'] ]] pairings): at their own thresholds
[[pts(Q['Q4_label']['summary']['row']['mean'])]] ([[pts(Q['Q4_label']['summary']['row']['min'])]] to [[pts(Q['Q4_label']['summary']['row']['max'])]]); at the graders' fraction
[[pts(Q['Q4_label']['summary']['graders']['mean'])]] ([[pts(Q['Q4_label']['summary']['graders']['min'])]] to [[pts(Q['Q4_label']['summary']['graders']['max'])]]); at equal marked fractions
[[pts(Q['Q4_label']['summary']['equal']['mean'])]]; each at its best single threshold [[pts(Q['Q4_label']['summary']['best']['mean'])]]; on the validation part alone
[[pts(Q['Q4_label']['summary']['row_val']['mean'])]] ([[pts(Q['Q4_label']['summary']['row_val']['min'])]] to [[pts(Q['Q4_label']['summary']['row_val']['max'])]]) and
[[pts(Q['Q4_label']['summary']['graders_val']['mean'])]] ([[pts(Q['Q4_label']['summary']['graders_val']['min'])]] to [[pts(Q['Q4_label']['summary']['graders_val']['max'])]]). Per design at their
own thresholds: units [[pts(Q['Q4_label']['pairs']['units']['row']['mean'])]], sprouts
[[pts(Q['Q4_label']['pairs']['sprouts']['row']['mean'])]]. Spread: two trainings of one of these four sets are at most
[[apart(Q['Q4_label']['summary']['row']['largest_spread'])]] points apart at their own thresholds and [[apart(Q['Q4_label']['summary']['graders']['largest_spread'])]] at
the graders' fraction ([[apart(Q['Q4_label']['summary']['row_val']['largest_spread'])]] and [[apart(Q['Q4_label']['summary']['graders_val']['largest_spread'])]] on the ten
validation eyes). Trainings of this question with a record: [[P['Q4']['done']]] of [[P['Q4']['planned']]].

@@question Q5. The renderer: round 1 units through this renderer against the same design through the pilot's two instruments. What did the renderer change?
@@carried in sign only
@@answer
Two things for the better and none on the pilot's own ground. (a) It renders the slab of both, which neither instrument of the pilot did, and
that is what lifted round 1 units on OCTA-500: against the pilot's picture-plane set the renderer's inner set stands
at [[pts(Q5('loss_inner', 'export_svc', 'octa500_3m', 'row'))]] and [[pts(Q5('loss_inner', 'export_svc', 'octa500_3m', 'graders'))]] points (their own thresholds, the graders' fraction) in the form "loss" and
at [[pts(Q5('all_inner', 'export_svc', 'octa500_3m', 'row'))]] and [[pts(Q5('all_inner', 'export_svc', 'octa500_3m', 'graders'))]] in the form "all". (b) Its deep picture is the first from which the pilot's ring
rule teaches a network where the ring is: cl-F1@3 [[f3(D['r2_units_loss_dvc']['own'])]] against
[[f3(D['pilot_units_export_dvc']['own'])]] and [[f3(D['pilot_units_physics_dvc']['own'])]], with
[[f3(D['r2_units_loss_dvc']['share_of_marks_in_zone'])]] of the marks in the graders' zone against
[[f3(D['pilot_units_export_dvc']['share_of_marks_in_zone'])]] and [[f3(D['pilot_units_physics_dvc']['share_of_marks_in_zone'])]] (one training
each; Q6 says what such a row is). (c) Superficial against superficial, the slab the pilot trained on, the renderer is no gain over the pilot's
picture-plane instrument: with the networks marking what the graders mark it stands within about a point of it on
all three tests, mostly under it, and in the rows it is under it on OCTA-500 and on ROSE-1 superficial (their own
thresholds / the graders' fraction; "loss", then "all": OCTA-500 [[pts(Q5('loss_svc', 'export_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('loss_svc', 'export_svc', 'octa500_3m', 'graders'))]] and
[[pts(Q5('all_svc', 'export_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('all_svc', 'export_svc', 'octa500_3m', 'graders'))]]; ROSE-1 superficial [[pts(Q5('loss_svc', 'export_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('loss_svc', 'export_svc', 'rose1_svc', 'graders'))]] and [[pts(Q5('all_svc', 'export_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('all_svc', 'export_svc', 'rose1_svc', 'graders'))]];
Giarratano [[pts(Q5('loss_svc', 'export_svc', 'giarratano', 'row'))]] / [[pts(Q5('loss_svc', 'export_svc', 'giarratano', 'graders'))]] and [[pts(Q5('all_svc', 'export_svc', 'giarratano', 'row'))]] / [[pts(Q5('all_svc', 'export_svc', 'giarratano', 'graders'))]]). Against the pilot's thin-volume
instrument it is under on OCTA-500 ([[pts(Q5('loss_svc', 'physics_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('loss_svc', 'physics_svc', 'octa500_3m', 'graders'))]] and [[pts(Q5('all_svc', 'physics_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('all_svc', 'physics_svc', 'octa500_3m', 'graders'))]]) and ahead on
ROSE-1 superficial at the graders' fraction ([[pts(Q5('loss_svc', 'physics_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('loss_svc', 'physics_svc', 'rose1_svc', 'graders'))]] and [[pts(Q5('all_svc', 'physics_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('all_svc', 'physics_svc', 'rose1_svc', 'graders'))]]). None of this is the renderer alone: the
pilot's sets hold 128 pictures of 32 other eyes, and on ROSE-1 superficial and Giarratano the labels differ as well.
@@size
Round 2 minus pilot, points of Dice (their own thresholds / the graders' fraction; means over the pairings).
OCTA-500, inner against the pilot's superficial sets: "loss" [[pts(Q5('loss_inner', 'export_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('loss_inner', 'export_svc', 'octa500_3m', 'graders'))]]
(picture plane) and [[pts(Q5('loss_inner', 'physics_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('loss_inner', 'physics_svc', 'octa500_3m', 'graders'))]] (thin volume); "all"
[[pts(Q5('all_inner', 'export_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('all_inner', 'export_svc', 'octa500_3m', 'graders'))]] and [[pts(Q5('all_inner', 'physics_svc', 'octa500_3m', 'row'))]] /
[[pts(Q5('all_inner', 'physics_svc', 'octa500_3m', 'graders'))]]. OCTA-500, superficial against superficial: "loss" [[pts(Q5('loss_svc', 'export_svc', 'octa500_3m', 'row'))]] /
[[pts(Q5('loss_svc', 'export_svc', 'octa500_3m', 'graders'))]] and [[pts(Q5('loss_svc', 'physics_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('loss_svc', 'physics_svc', 'octa500_3m', 'graders'))]]; "all"
[[pts(Q5('all_svc', 'export_svc', 'octa500_3m', 'row'))]] / [[pts(Q5('all_svc', 'export_svc', 'octa500_3m', 'graders'))]] and [[pts(Q5('all_svc', 'physics_svc', 'octa500_3m', 'row'))]] /
[[pts(Q5('all_svc', 'physics_svc', 'octa500_3m', 'graders'))]]. ROSE-1 superficial: "loss" [[pts(Q5('loss_svc', 'export_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('loss_svc', 'export_svc', 'rose1_svc', 'graders'))]]
and [[pts(Q5('loss_svc', 'physics_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('loss_svc', 'physics_svc', 'rose1_svc', 'graders'))]]; "all" [[pts(Q5('all_svc', 'export_svc', 'rose1_svc', 'row'))]] /
[[pts(Q5('all_svc', 'export_svc', 'rose1_svc', 'graders'))]] and [[pts(Q5('all_svc', 'physics_svc', 'rose1_svc', 'row'))]] / [[pts(Q5('all_svc', 'physics_svc', 'rose1_svc', 'graders'))]]. Giarratano
(picture plane only, one training of the pilot's set): "loss" [[pts(Q5('loss_svc', 'export_svc', 'giarratano', 'row'))]] / [[pts(Q5('loss_svc', 'export_svc', 'giarratano', 'graders'))]]; "all"
[[pts(Q5('all_svc', 'export_svc', 'giarratano', 'row'))]] / [[pts(Q5('all_svc', 'export_svc', 'giarratano', 'graders'))]]. Spread: two trainings of one of these sets are up to
[[apart(max(p['largest_spread_between_two_trainings_of_one_set']['row'] for p in Q['Q5_renderer']['pairs'].values() if p['largest_spread_between_two_trainings_of_one_set'].get('row') is not None))]]
points apart at their own thresholds and
[[apart(max(p['largest_spread_between_two_trainings_of_one_set']['graders'] for p in Q['Q5_renderer']['pairs'].values() if p['largest_spread_between_two_trainings_of_one_set'].get('graders') is not None))]]
at the graders' fraction; the pilot's thin-volume set and its picture-plane set on Giarratano have one training.

@@question Q6. The deep slab: the four deep sets, form "loss", on ROSE-1 deep, one seed. What can the row be read as?
@@carried yes
@@answer
The four deep sets score [[f3(min(DV('own')))]] to
[[f3(max(DV('own')))]] in cl-F1@3 ([[', '.join(d + ' ' + f3(D['r2_' + d + '_loss_dvc']['own']) for d in ('units', 'lobules', 'sprouts', 'fitted') if 'r2_' + d + '_loss_dvc' in D)]]), every one at the threshold 0.95, the
END OF THE HARNESS'S GRID; the best filter has [[f3(F('rose1_dvc')['whole'])]], the null set [[f3(D['nullcurves']['own'])]], the
earlier simulator [[f3(D['kreitner']['own'])]], and the pilot's deep sets of round 1 units had
[[f3(D['pilot_units_export_dvc']['own'])]] and [[f3(D['pilot_units_physics_dvc']['own'])]]. What the row CAN be read as: these
networks mark where the ROSE-1 graders traced. [[f3(min(DV('share_of_marks_in_zone')))]] to
[[f3(max(DV('share_of_marks_in_zone')))]] of their marks lie in the ring round the avascular zone, which is
[[f3(D['nullcurves']['zone_fraction'])]] of an image (the pilot's networks: [[f3(D['pilot_units_export_dvc']['share_of_marks_in_zone'])]]
and [[f3(D['pilot_units_physics_dvc']['share_of_marks_in_zone'])]]; the filter [[f3(F('rose1_dvc')['extra']['share_of_marks_in_zone'])]]; the
null set [[f3(D['nullcurves']['share_of_marks_in_zone'])]]), at about the graders' amount ([[f3(min(DV('marks_real')))]] to
[[f3(max(DV('marks_real')))]] of an image against [[f3(D['nullcurves']['graders_mark_grown'])]]), in lines within 3 px of
[[f3(min(DV('cl_recall')))]] to [[f3(max(DV('cl_recall')))]] of the graders' lines and within 1 px of
[[f3(min(DV('cl_recall_t1')))]] to [[f3(max(DV('cl_recall_t1')))]]; no network has a ceiling on its outputs. So on a real deep
picture a network of the renderer's deep slab and the ring label finds the edge of the zone and the band beyond it,
which the pilot's deep networks did not. What it CANNOT be read as: a row inside the grid (beyond 0.95 the score
goes on rising, by [[apart(min(b - o for b, o in zip(DV('best_tried', 'cl_f1'), DV('own'))))]] to
[[apart(max(b - o for b, o in zip(DV('best_tried', 'cl_f1'), DV('own'))))]] points, a different amount for each set); a score
of how a deep bed looks (the label covers a ring of an eighth of the image, and inside it a tolerance of 3 px
separates little: the null set's network has [[f3(D['nullcurves']['zone_cl_f1'])]] there); an order of the four designs
(one training each, labels that differ by where each design's deep bed ends, and an order that turns between the
row and the best threshold: units stands with the others at 0.95 and
[[apart(mean([D['r2_' + d + '_loss_dvc']['graders']['cl_f1'] for d in ('lobules', 'sprouts', 'fitted')]) - D['r2_units_loss_dvc']['graders']['cl_f1'])]]
points under the three round 2 designs at the fraction of the graders' lines); a win over the filter as a segmentation of deep capillaries (the filter has no notion
of the ring); or a test on ground the simulator has not seen (a renderer fitted to ROSE-1, a ring width set on the
ROSE-1 deep training labels).
@@size
cl-F1@3 at the threshold 0.95: [[', '.join(d + ' ' + f3(D['r2_' + d + '_loss_dvc']['own']) for d in ('units', 'lobules', 'sprouts', 'fitted') if 'r2_' + d + '_loss_dvc' in D)]]; on the validation part
[[', '.join(d + ' ' + f3(D['r2_' + d + '_loss_dvc']['own_validation_part']) for d in ('units', 'lobules', 'sprouts', 'fitted') if 'r2_' + d + '_loss_dvc' in D)]]; at the best threshold tried beyond the grid
[[', '.join(d + ' ' + f3(D['r2_' + d + '_loss_dvc']['best_tried']['cl_f1']) + ' at ' + str(D['r2_' + d + '_loss_dvc']['best_tried']['threshold']) for d in ('units', 'lobules', 'sprouts', 'fitted') if 'r2_' + d + '_loss_dvc' in D)]]; at
the fraction of the graders' grown lines [[', '.join(d + ' ' + f3(D['r2_' + d + '_loss_dvc']['graders']['cl_f1']) for d in ('units', 'lobules', 'sprouts', 'fitted') if 'r2_' + d + '_loss_dvc' in D)]]. Best filter
[[f3(F('rose1_dvc')['whole'])]] (validation part [[f3(F('rose1_dvc')['validation_part'])]]). Spread between seeds: not measured (one
training per set, as the task asks); the four sets, which share their eyes, lie
[[apart(max(DV('own')) - min(DV('own')))]] points apart at 0.95 and
[[apart(max(DV('best_tried', 'cl_f1')) - min(DV('best_tried', 'cl_f1')))]] at their best thresholds. Trainings of this question with
a record: [[P['Q6']['done']]] of [[P['Q6']['planned']]].

@@not_run
- [['All 54 planned trainings have a record.' if not P['all']['missing'] else str(len(P['all']['missing'])) + ' of the 54 planned trainings have no record yet, because the queue had not come to them when this was written: ' + ', '.join(P['all']['missing']) + '.']]
- Test parts and few-label runs, by rule: the test parts of Giarratano (regions 31 to 55), ROSE-1 (its test folder) and OCTA-500 (eyes 10451 to 10500) were read by nothing here, and the development mode has no few-label run. So nothing here says how a set scores on a test part, or whether it helps once a few real labels exist.
- No training beyond the plan: no third seed; one seed for the deep sets, as the task asks; the form "all" for units and sprouts only; the second label only on the "loss" inner sets of units and sprouts, because only those two sets carry it.
- The combination that the answers point to (the slab of both, every capillary, the second label) does not exist as a set and was not trained. Making it is the set maker's work, and the second rule's cut and width curve would have to be measured again for that form (README of the sets).
- The earlier simulator's pictures with the second label rule: its set has no such label. "Above the earlier simulator" is therefore a statement about pictures and label rule together.
- The full-resolution network (`frnet`): the task's command is `--nets unet`.
- An error analysis on ROSE-1 and Giarratano images: the task asks for the best and the worst inner set, which are OCTA-500 sets, and no sheet may show a ROSE image.
- The reverse test of the pilot (networks trained on real labels read the simulated pictures): not part of this task.
- A verification of this report by a second person.

@@verdict
[[P['all']['done']]] of [[P['all']['planned']]] planned trainings have a record, [[len(R['queue']['failed'])]] failed, and every
one was read again from its weights. Development parts only: no test image was read and no few-label run exists. Two
trainings per set, one per deep set.
(1) THE BAR ON OCTA-500, the test that tells a simulator from a set without anatomy. With the pilot's label no round
2 set passes by its row. At their own thresholds the inner sets score [[f3(lo('octa500_3m', INNER, 'own'))]] to
[[f3(hi('octa500_3m', INNER, 'own'))]] in the form "loss" and [[f3(lo('octa500_3m', ALL_INNER, 'own'))]] to
[[f3(hi('octa500_3m', ALL_INNER, 'own'))]] in the form "all"; the best filter has [[f3(F('octa500_3m')['whole'])]]
([[f3(F('octa500_3m')['validation_part'])]] on the validation part), the earlier simulator
[[f3(m('octa500_3m', 'kreitner', 'own'))]] and its pictures with stroke labels [[f3(m('octa500_3m', 'kreitnerstroke', 'own'))]]: the
"loss" sets are under all three, the "all" sets level with the filter, above the earlier simulator's own row and
under its stroke-label row. Their networks mark [[f3(lo('octa500_3m', INNER + ALL_INNER, 'marks_real'))]] to [[f3(hi('octa500_3m', INNER + ALL_INNER, 'marks_real'))]] of
an image where the graders mark [[f3(T('octa500_3m', 'r2_units_loss_inner')['graders_mark'])]]; taken down to the graders'
amount, which no simulator can do without real labels, they stand at [[f3(lo('octa500_3m', INNER + ALL_INNER, 'graders'))]] to
[[f3(hi('octa500_3m', INNER + ALL_INNER, 'graders'))]], where the earlier simulator has [[f3(m('octa500_3m', 'kreitner', 'graders'))]] and
its stroke-label row [[f3(m('octa500_3m', 'kreitnerstroke', 'graders'))]]. With the second label rule the same pictures score
[[f3(lo('octa500_3m', LARGE2, 'own'))]] to [[f3(hi('octa500_3m', LARGE2, 'own'))]] at their own thresholds
([[f3(lo('octa500_3m', LARGE2, 'own_validation_part'))]] to [[f3(hi('octa500_3m', LARGE2, 'own_validation_part'))]] on the ten validation
eyes, which the rule did not see): the first simulated sets of this project above the best filter and above both rows
of the earlier simulator in Dice. In clDice ([[f3(lo('octa500_3m', LARGE2, 'cldice_own'))]] to
[[f3(hi('octa500_3m', LARGE2, 'cldice_own'))]]) they are above the filter ([[f3(F('octa500_3m')['cldice'])]]) and not above the
earlier simulator's rows ([[f3(m('octa500_3m', 'kreitner', 'cldice_own'))]], [[f3(m('octa500_3m', 'kreitnerstroke', 'cldice_own'))]]), and
they still mark less than the graders ([[f3(lo('octa500_3m', LARGE2, 'marks_real'))]] to
[[f3(hi('octa500_3m', LARGE2, 'marks_real'))]]). It is a gain of the label rule on these pictures: the earlier simulator's
pictures were not given the rule.
(2) THE BAR ELSEWHERE. ROSE-1 superficial (a renderer fitted to ROSE-1; labels that mark half as much again as the
graders): every set is under the best filter, on the validation part by
[[apart(a_hi('rose1_svc', SVC + ALL_SVC, 'filter_validation_part_own'))]] to
[[apart(a_lo('rose1_svc', SVC + ALL_SVC, 'filter_validation_part_own'))]] points at its own threshold and by
[[apart(a_hi('rose1_svc', SVC + ALL_SVC, 'filter_validation_part_graders'))]] to
[[apart(a_lo('rose1_svc', SVC + ALL_SVC, 'filter_validation_part_graders'))]] at the graders' fraction, and at the earlier
simulator's level ([[pts(a_lo('rose1_svc', SVC + ALL_SVC, 'earlier_own'))]] to [[pts(a_hi('rose1_svc', SVC + ALL_SVC, 'earlier_own'))]]
points in the rows, [[pts(a_lo('rose1_svc', SVC + ALL_SVC, 'earlier_graders'))]] to
[[pts(a_hi('rose1_svc', SVC + ALL_SVC, 'earlier_graders'))]] at the graders' fraction). Giarratano, which cannot tell the earlier
simulator from the null set: [[f3(lo('giarratano', SVC + ALL_SVC, 'own'))]] to [[f3(hi('giarratano', SVC + ALL_SVC, 'own'))]] at their
own thresholds, where the filter has [[f3(F('giarratano')['whole'])]] ([[f3(F('giarratano')['validation_part'])]] on the validation
part), the null set [[f3(m('giarratano', 'nullcurves', 'own'))]] and the earlier simulator [[f3(m('giarratano', 'kreitner', 'own'))]]; no
set is above the filter by its row. ROSE-1 deep: cl-F1@3 [[f3(min(DV('own')))]] to [[f3(max(DV('own')))]], every one at the end of
the harness's grid, where the filter has [[f3(F('rose1_dvc')['whole'])]] and the pilot's deep sets had
[[f3(D['pilot_units_export_dvc']['own'])]] and [[f3(D['pilot_units_physics_dvc']['own'])]]; such a row says that a network marks in
the ring where the graders traced ([[f3(min(DV('share_of_marks_in_zone')))]] to [[f3(max(DV('share_of_marks_in_zone')))]] of the marks
lie in a zone that is [[f3(D['nullcurves']['zone_fraction'])]] of the image), not how a deep bed looks.
(3) WHAT MOVES A ROW ON OCTA-500, in points of Dice at the networks' own thresholds / with both at the graders'
fraction: the label rule [[pts(Q['Q4_label']['summary']['row']['mean'])]] / [[pts(Q['Q4_label']['summary']['graders']['mean'])]] (Q4), the slab
[[pts(Q['Q1_slab']['summary']['row']['mean'])]] / [[pts(Q['Q1_slab']['summary']['graders']['mean'])]] (Q1), the form [[pts(Q['Q3_form']['summary']['octa500_3m']['row']['mean'])]] /
[[pts(Q['Q3_form']['summary']['octa500_3m']['graders']['mean'])]] (Q3), the pattern at most [[apart(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_own']['difference'])]] /
[[apart(Q['Q2_pattern']['tests']['octa500_3m']['range_between_designs_graders']['difference'])]] between the highest and the lowest of four (Q2); two trainings
of one inner set lie up to
[[apart(max(abs(y['row']) for y in R['yardstick'] if y['tag'].startswith('r2_') and '_inner' in y['tag'] and y['test'] == 'octa500_3m'))]] /
[[apart(max(abs(y['graders']) for y in R['yardstick'] if y['tag'].startswith('r2_') and '_inner' in y['tag'] and y['test'] == 'octa500_3m'))]] apart
(one superficial set, lobules, [[apart(Q['Q1_slab']['pairs']['lobules']['between_seeds_b']['row'])]] /
[[apart(Q['Q1_slab']['pairs']['lobules']['between_seeds_b']['graders'])]]). The
renderer (Q5) brought the slab of both and a deep picture from which a network learns the ring; superficial against
superficial it is no gain over the pilot's picture-plane instrument.
(4) FOR THE CHOICE BETWEEN THE FOUR DESIGNS the test gives nothing that can be put on a pattern: where the label is
the same in all four, the designs lie within what two trainings differ by at the graders' fraction, and where they
part by about a point (Giarratano: units and lobules above sprouts and fitted) the labels part with them. For the
next training sets it gives three things, with the sizes of point 3: the second label rule
([[pts(Q['Q4_label']['summary']['row']['mean'])]] in the rows of OCTA-500), the slab of both ([[pts(Q['Q1_slab']['summary']['row']['mean'])]]) and every capillary in
place of the stand-in loss ([[pts(Q['Q3_form']['summary']['octa500_3m']['row']['mean'])]]). No set has all three; that combination was not trained, and
whether the three add up is not known.
(5) WHAT THE NETWORKS GET WRONG on real OCTA-500 images is one thing under both labels: they are exact and timid.
At their own thresholds [[min(WM(i, 'own', 'line_marked_not_labelled') for i in range(len(R['wrong']['tags'])))|.3f]] to
[[max(WM(i, 'own', 'line_marked_not_labelled') for i in range(len(R['wrong']['tags'])))|.3f]] of their marks' centre line is off the
label, and they miss [[WM(0, 'own', 'line_labelled_missed')|.2f]] (best inner set) to
[[WM(1, 'own', 'line_labelled_missed')|.2f]] (worst) of the labelled centre line: thin vessels, ends and side branches, most of
all towards the fovea, on vessels that are dimmer in the real picture. The pilot's label adds a second fault, which
the second rule mends: wide vessels are found and drawn too narrow ([[WM(2, 'own', 'label_area_3_to_5px_marked')|.2f]] of the
label's area on vessels drawn 3 to 4 px wide is marked, against [[WM(0, 'own', 'label_area_3_to_5px_marked')|.2f]]).
(6) WEAK: development parts only; two trainings per set; the readings at the graders' fraction are diagnoses, not
rows; the second rule was set on 140 of the 150 images it is scored on (the ten others agree); ROSE-1 rows are of a
renderer fitted to ROSE-1; Q5 compares sets that differ in more than the renderer; every sheet was looked at by one
AI vision model and no person.
(7) FOR WHOEVER RUNS THIS MACHINE: `nice` orders nothing between sessions here (every session is a scheduling group of
its own and the groups share the cores equally), so the trainings got a core only after the queue's own group was
given more weight; the other sessions' `nice 15` makes no room for anything outside their own session (log, 18:48).

Looked at for the best and the worst inner set by the Dice at the graders' fraction, means over their two
trainings (`code/wrong.py`, numbers in `out/wrong.json`): the best is `[[WTAG(0)]]`
([[f3(m('octa500_3m', WTAG(0), 'graders'))]]; [[f3(m('octa500_3m', WTAG(0), 'own'))]] at its own thresholds), the worst
`[[WTAG(1)]]` ([[f3(m('octa500_3m', WTAG(1), 'graders'))]]; [[f3(m('octa500_3m', WTAG(1), 'own'))]]). The order of all inner
sets by that reading: [[', '.join('`' + r['tag'] + '` ' + f3(r['graders']) for r in R['inner_sets_ranked'])]]. Each network
is read at two operating points: its own threshold, and the one threshold at which it marks what the graders mark.
All 150 development images of OCTA-500; no ROSE image was opened for this. Sheets: `sheets/wrong_<eye>.png` and
`sheets/wrong_overview.png`, six development eyes fixed before any network was looked at (every 28th from the
first: 10301, 10329, 10357, 10385, 10413, 10441), with the real picture, the graders' label and the marks of
seed 0 of each set (white: marked and labelled; orange: marked, not labelled; blue: labelled, not marked).
A third set stands beside the two: the best set's twin, `[[WTAG(2)]]`, the same pictures with the pilot's label
([[f3(m('octa500_3m', WTAG(2), 'graders'))]]; [[f3(m('octa500_3m', WTAG(2), 'own'))]] at its own thresholds).
The sheets were looked at by one AI vision model, no person: weak evidence, and no number rests on it.

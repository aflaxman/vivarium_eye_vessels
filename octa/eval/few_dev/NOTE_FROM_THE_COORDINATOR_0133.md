# Note from the coordinator, 01:33 UTC, 4 December: the grader stage was checked; what it means for the few-label test

The independent check of the grader stage returned at 01:33 UTC (octa/grader/verify/verify_answer.md). For this test:

- **None of the eight starts is wrong as a number.** All eight networks came out of their saved weights again (largest
  difference on a picture 0.0024), and none has the fault of the two deep variants of block C.
- **The two deep starts carry no difference between them.** Two trainings of g1_units_dvc lie 6.6 points apart (0.669,
  0.734), and the old label's rows (0.615, 0.593) sit at the end of the harness's threshold grid (0.95): at a
  threshold of 0.998 they are 0.704 and 0.688, so with the threshold free the new label minus the old one is +0.6
  (-3.5 to +4.6). Read the deep test as 'a simulated start against scratch, the null set and the earlier
  simulator', not as one of our labels against the other; and where a threshold is taken from a grid, say when it
  is the end of the grid. A deep training can also end in a network whose output has a ceiling (it then marks
  either a fixed share or nothing): check every deep network that you start from, and every one that you train,
  for it (the highest output on a real picture, and the share of pixels that have it).
- **g1s_units_svc is one training**, and the best ROSE-1 superficial row at its own threshold only (0.692 against
  0.673); with the threshold set by a real number the old label (r2_units_all_svc) is ahead by 0.3 to 0.5.
- **On OCTA-500 the lumen form (g1lumen_units_inner) is the best label in every reading** (+4 points over the
  picture form at equal amount, 150 of 150 eyes), so the pair of starts there is a real contrast.
- For the reading: a network taught a label that is a rule of the picture does that rule on real pictures (it
  agrees with the rule's own marks at 0.82 to 0.97 and with the graders only as far as the rule does). So where a
  start gains little before any real label, the question of this test is still open: how fast k real labels move
  it to what the graders mark.
- The validation parts of ROSE-1 and Giarratano are not clean for the PICTURES of our sets: the renderer's
  AngioVue numbers were fitted on all 30 scans of the ROSE-1 training folder and the stroke of an 'all' label on
  Giarratano regions 1 to 30 (octa/round2/judging/transfer/verify.md, point 4). Say so beside every validation
  number of these two sets.

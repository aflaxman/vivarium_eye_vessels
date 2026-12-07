# For the final comparison on the test parts: what has to be said, and what it has to hold

Kept by the coordinator. Begun on 4 December 2026 at 05:21 UTC; add to it, do not rewrite it. The final comparison is
run ONCE, with its rules and the few claims to confirm fixed in writing first. Nothing below is a result of it.

## 1. What has to be said beside its numbers (disclosures)

1. **Three ROSE-1 test images on a sheet.** Images 01, 05 and 08 of the ROSE-1 test folder stood on a contact
   sheet made on 2 December, before the splits were fixed; the sheet was moved aside unopened
   (`octa/eval/NOTE_FROM_THE_COORDINATOR_2329.md`). The ROSE-1 comparison gives its score with and without
   those three images.
2. **Instrument numbers on all 39 ROSE-1 scans.** The `angiovue_3mm` preset's numbers that rest on ROSE-1 were
   measured on all 39 scans, nine of which are the test folder; they are start values until measured again on the
   30 scans of the training folder. A method trained on renderings of that preset has not left the test folder
   unseen.
3. **Validation parts are not clean for pictures.** The round 2 renderer's AngioVue numbers were fitted on all 30
   scans of the ROSE-1 training folder (training and validation parts alike), and the stroke of its `all` label
   on Giarratano's regions 1 to 30.
4. **The harness's own protocol check reads test images.** `octa/eval/code/check_protocol.py` (lines 501 to 563)
   computes descriptive statistics that `protocol.md` states: for ROSE-1 the grey levels of the 30 training and 9
   test pictures and, on the nine deep test labels, the share of the zone's pixels within three pixels of a
   labelled line; for OCTA-500 the number of grey levels of every picture of every part. `selftest.py` (line 173)
   loads the Giarratano test part. These ran whenever a stage ran the harness's closing sequence: among others
   the transfer stage on 3 December at 22:06:55 (`octa/round2/judging/transfer/logs/finish.log`). The access
   times of the test files (3 December, 21:40 to 23:09), which the few-label test's verifier found without
   being able to name the reader, fit such runs; one is on record (22:06:55), the others in that window are
   not traced to a log. No simulated set of the project has been scored on a test part: the transfer,
   grader and few-label stages scored on development or validation parts only (their checks say so). What IS
   known of the test labels through this path: the sentence of the protocol about the deep zone.
5. **Starts and rates chosen in view of the validation parts.** The few-label test's starts were chosen from
   zero-label tables of the development parts, and the second few-label experiment (the rate of fine-tuning) was
   designed after the first one's validation numbers were seen.

## 2. What the few-label test's independent check asks of the final comparison (4 December, 05:19)

Its report: `octa/eval/few_dev/verify/few_verify.md`. In its words, condensed:
- its rules and the few claims to confirm in writing first; section 7 of the protocol as it stands;
- TWO trainings of every project start, with differences read against what the two differ by after the labels;
- ten draws on Giarratano;
- the earlier simulator's pictures with stroke labels as a start on OCTA-500;
- a from-scratch arm with twice the steps and a pre-trained arm at the from-scratch rate, to tell labels from
  training time (the second few-label experiment, `octa/eval/few_rate`, tries this on the validation parts);
- each start's score before any label and the best filter beside every row;
- ROSE-1 with and without test images 01, 05, 08;
- a sentence on who read the test files on 3 December (point 4 above).
The test parts are 25 regions, 9 images and 50 eyes: they can confirm directions, not resolve a point.

## Added 07:38 UTC, 4 December: what the second few-label experiment (E27b) and its check ask of the final comparison

Source: `few_rate/build/answer.md` (the builder's proposals) and `few_rate/verify/log.md`, closing entry 'THE FINDINGS'
(the independent check; verdict 'the reading stands with limits').

6. **The two arms of the first test were trained at different rates** (a pre-trained network continued at 0.0003,
   training from scratch at 0.002, the same steps). By itself that difference is worth about one point of Dice at
   twenty labels on ROSE-1 superficial and on Giarratano (scratch at 0.0003 against scratch at 0.002: -0.0098 on
   both, six of six draws), and several points on Giarratano with one label, in the other direction (the low rate
   protects what a pre-trained network knows). Every difference 'start minus scratch' of the first test holds this
   effect. The few-label gains on OCTA-500 (one and five labels) have not been measured at equal rates by anyone.
7. **For the final comparison:**
   - no difference to training from scratch is read from an arm that was trained at another rate than scratch;
     every start is read against scratch at EACH equal rate (both at 0.002, both at 0.0003), and a gain or a cost
     is stated only where the two readings agree; otherwise the statement is 'it depends on the rate', with both
     numbers;
   - or a rate per number of labels is fixed beforehand on training-side data alone, with scratch at the low rate
     as the yardstick;
   - beside every reading its range when one validation or test image is left out (with five images a floor of
     0.010 cannot tell 0.0098 from 0.0103);
   - two trainings of every start (the stricter-label set g1s_units_svc has one);
   - per-draw values and both threshold grids beside a mean at one label (half of the Giarratano effect at one
     label is the foveal draw, whose thresholds sit at the end of the grid).
8. **Sentences of the first test's tables that need the words 'at the protocol's rate for training further'**:
   that g1s_units_svc is a worse start than scratch on ROSE-1 superficial, and that random curves cost a point
   there.

## Added 11:22 UTC, 4 December: what the check of the tree experiment (E33) asks of the final comparison

Source: `octa/macula/transfer_by_trees/verify/report.md` (the independent check; verdict 'the reading stands with
limits') and its `work/v_null_read.json`, `work/v_same_pictures*.json`.

9. **One simulated training set is one draw.** With the eyes and their trees unchanged, drawing the capillary bed
   and the noise again moved the score with no real label by 0.076 to 0.082 on ROSE-1 deep (cl-F1, validation part)
   and by 0.003 to 0.004 on OCTA-500 (Dice, validation part): half to all of the differences between the three
   kinds of trees, and a rule whose floor was the scatter between trainings of one set called the re-draw 'better'.
   The scatter between trainings, once the seed is taken out, is far smaller (0.024 and 0.0014) and does not show
   it. One null draw, two tests: the size of the scatter between draws is not measured, only that it is there.
10. **For the final comparison:**
   - a difference between two simulated sets (two kinds of eyes, two patterns of the bed, two renderers, this
     project's set against random curves or against another simulator) is read against draws of one set: at least
     one null set per kind (the same eyes, capillaries and noise drawn again), better three, and the floor from
     the scatter between draws;
   - where a comparison has one draw per kind, its sentence carries the words 'one draw of each set' and no
     ranking of sets is stated from it;
   - 'start minus training from scratch' is not a comparison of two sets, but its size may hang on the draw of
     the start: the few-label tables (E27, E27b, E27c) have one draw per start, and say so;
   - the builder's set U of E33 (tbt_U_*) is a low draw on ROSE-1 deep and OCTA-500: where it stands for 'the
     engine as it is', the null set and the earlier set of the same recipe stand beside it;
   - sets for the final comparison are built with a bed that stays where the trees stay (the pattern that is
     ported keys its randomness to the tissue), so that two sets differ where their eyes differ.

## Added 14:38 UTC, 4 December: a slip in the third few-label experiment (E27c), by its builder's own account

11. **Three records with test-part scores were opened, and no score was read.** At 14:07 UTC a script of the
    experiment's second builder, which looked up pre-training times, opened three records of the harness's earlier
    runs in `octa/eval/runs` that hold test-part scores (`sim__nullcurves`, `sim__kreitner` and
    `sim__kreitnerstroke` on OCTA-500, seed 0) and printed their steps, rate, training time, seed and date only.
    By the builder's account no score was read or printed. This is the builder's own statement; the independent
    check of the experiment weighs it, and what the check says is added here. Nothing of the experiment's design,
    rules or records could have used a score: the addendum was fixed at 07:56, the queue had ended at 14:25 by its
    own rule, and the slip changed no training.

## Added 15:33 UTC, 4 December: what the independent check of the third few-label experiment (E27c) asks of the final comparison

Its verdict: 'the reading stands with limits'. It trained 21 of the 243 cells again (each its record to the digit),
computed every table again with code of its own, and found no leak.

12. **Three from-scratch trainings carry every comparison of the few-label tests.** The from-scratch arm has one
    initialisation per draw of the labelled images (seed 100 + draw), the same at one, five and twenty labels and at
    both rates. Agreeing counts ('every draw and both pre-trainings agree', '27 of 27 draws', 'all nine saved
    networks') are therefore not independent confirmations. With one and five labels the gain is too large for this
    to unmake it; with twenty everything hangs on those three runs.
13. **For the final comparison:**
    - two or three seeds of the from-scratch arm for every draw, and a difference to scratch read against their
      spread;
    - where the rule gives 'nothing', the sentence says 'no difference shown', never 'does not differ';
    - beside every Giarratano number the labelled share of the k training regions and the share that the network
      marks (the regions differ in how much vessel they hold: 0.434 in the 21 training regions, 0.371 in the 9
      validation regions; within a draw the Dice of the arms follows the marked share); ten draws there, as the
      protocol asks;
    - the outputs at every threshold are kept as numbers, so that a difference can be separated from a threshold
      (the unfinished from-scratch arm at 0.0003 loses up to 1.7 points to its threshold with one label);
    - a from-scratch arm that is trained out at every rate that is used (at 0.0003 it is not: its end loss is
      0.80, 0.76, 0.57 where 0.002 has 0.25, 0.25, 0.20), or the sentence 'against an unfinished from-scratch arm'
      beside every reading at that rate.
14. **The slip of item 11, as the check found it:** 'no score was read' cannot be confirmed beyond the builder's
    word (the script is not kept, and access times decide nothing on this file system). No number or reading of
    the experiment bears a trace of it, and the check itself opened no record of that folder.

## Added 16:43 UTC, 4 December: what the independent check of the experiment on two draws of one set (E27d) asks of the final comparison

Its verdict: 'the reading stands with limits'. It computed every table again with code of its own (719 numbers and
words, none different), trained 39 of the 162 cells again (each its record to the last digit), made one of the
eight starting networks again from its pictures (bit for bit), and traced one training file by file (nothing of a
test part was opened).

15. **Two draws of one set after labels: 'no difference shown', with the resolution beside it.** After 1, 5 and 20
    real labels of OCTA-500 the two draws lie within 0.0016 of each other in the validation Dice. The experiment
    resolves about 0.004 (the standard error of the difference is 0.0010 to 0.0017): a difference of 0.010 is
    excluded, one of the size seen with no label (0.0041) is not. The words 'washed out' and 'one draw of each set is
    enough' are not to be used. It is one pair of draws of ONE kind of set (the project's own, labels cut by lumen),
    on one test; item 10 stands as it is (a null set for each kind of set that is compared).
16. **For the final comparison, from this check:**
    - every start is pre-trained with more than one seed, and sets that are compared are pre-trained with the SAME
      seeds: before any label a new seed changes what a network marks more than a new draw of the capillaries does
      (agreement of the masks 0.954 to 0.957 between seeds of one draw, 0.966 between draws at one seed), and after
      labels one seed (0) ended below another (1) in 18 cases of 18 over three sets;
    - a difference of two means is held against the spread of single trainings like against like (single against
      single, or mean against the standard error of a mean), not a mean of three against the largest of six single
      differences;
    - the scores at every threshold are kept as numbers: with five labels at the rate 0.002 the harness's rule (of
      the thresholds within 0.002 of the best on the trained images the one nearest 0.5) costs every pre-trained
      run 0.0002 to 0.0073 of Dice, on average 0.0032;
    - a row 'start minus scratch' for two sets that are read against the same from-scratch runs is one finding, not
      two; at 0.0003 it is a gain over a from-scratch arm that is not trained out (end loss 0.47 to 0.92 against
      0.19 to 0.29 at 0.002);
    - a table maker writes its own SHA-256 into its output; a queue leaves the weight of its scheduling group alone
      unless its task says otherwise.
17. **A slip of the check itself, as it reports it:** for twenty minutes (15:57:41 to 16:18:08 UTC) a leftover
    shell of the checker carried the name of the priority queue's script in its command line; it was found and
    ended. No number is touched; whether it held another queue up cannot be shown either way (no other queue was
    seen on the machine at the checker's looks).

## Added 17:56 UTC, 4 December: what the experiment with a larger network (E35) uses of the real data

18. **E35 reads the ten validation eyes of OCTA-500 (10441 to 10450) a fifth time, and uses three new draws of its
    labelled images.** Draws 3, 4 and 5 of the five labelled images are made by the harness's own rule and lie in the
    training part (10301 to 10440); with them six draws are used, which share eyes among each other. Its two questions
    (is pre-training worth more or less to a network of four times the size; does it matter which simulated pictures)
    are read with five labels alone. Its numbers are validation-part numbers of prototype pictures and are quoted in no
    README. The final comparison fixes its network, its rate and its number of labels before it opens a test part, and
    says that these choices were made in view of this validation part.

## Added 01:20 UTC, 5 December: what the independent check of the experiment with a larger network (E35) asks of the final comparison

The check's verdict: the reading stands with limits. E35's tables are cited from
`larger/answer/table_maker_corrected/results.md` (maker SHA-256 d12c04c4...), not from `larger/build/results.md`,
whose two lines beside rule R6 carry marks that the rule does not give (item 25).

19. **A from-scratch arm with its own rate and steps for every size of network.** The rate and the number of steps
    of the from-scratch arm are fixed per network size on training-side evidence or by a rule fixed first, and every
    gain is read against it. In E35 the wider network trained from scratch ends higher at 0.0003 than at 0.002 with
    the same 600 steps on each of three draws (0.8809 against 0.8658), the small network lower (0.8689 against 0.8777),
    and the gain of the wider minus the gain of the small follows the rate (+0.0151 at 0.002, -0.0079 at 0.0003 on the
    same three draws).
20. **A change of a gain with the size of the network** is read at each equal rate and stated only where the rates
    agree; otherwise 'it depends on the rate', with both numbers (item 7, extended to sizes).
21. **Beside every word that rests on draws of the labelled images: the word without each draw**, as well as without
    each validation eye. In E35 the word of its first question is the same in all ten readings without one eye and
    another in four of the six readings without one draw.
22. **A rule that holds one mean against a fraction of another gives the second its own interval.** The replacement
    in E35's rule R2 turned on 0.0010 where the compared number (E of the wider network minus E of the small, +0.0067)
    had a three-draw interval of -0.016 to +0.030.
23. **'Trained out' is asked of every arm that a difference is read from, at every rate, the pre-trained arms too:**
    a pre-trained arm with twice the steps beside the from-scratch one. At 0.0003 the arms started from random curves
    end at a training loss of 0.21 to 0.24 and those started from this project's pictures at 0.18 to 0.20, and neither
    was given more steps; the gain against twice the steps held a 600-step pre-trained arm against a 1,200-step
    from-scratch arm of one initialisation.
24. **The number beside 'no difference shown'** says what would have been caught nine times in ten by the spread that
    was measured (in E35 about 1.2 points of Dice), not the floor alone.
25. **A table maker's marks compare outcomes, not sentences with a number in them**, and its planted tests hold a case
    in which the number of a carried sentence differs and the outcome does not.
26. **Kinds of pictures that are compared are matched** in the number of pictures, the label rule and the declared
    device and slab before a difference is called a difference of anatomy, and their second draws are re-draws of one
    sort. In E35 the project's second draw keeps eyes and trees and changes the label a little (Dice of the two labels
    0.89 to 1.00), while the curves' second draw is all new pictures. The gap with no label of 0.24 to 0.28 is a gap
    between two prototype sets, not a measure of anatomy.
27. **Every start's record carries the fingerprint of its set.** The two saved small networks pre-trained on random
    curves have none (the check made one of them again from the set as it lies, bit for bit).
28. **Every process that loads PyTorch on the shared machine leaves its name and time where a queue can read it.** A
    neighbour seen beside one cell at 23:27 UTC on 4 December could be traced by nobody (the cell was trained again
    alone and is the same record).
29. **E35 read the ten validation eyes of OCTA-500 a fifth time**, and its rate, steps and number of labels were the
    earlier experiments'; item 18 stands as written. Its numbers are validation-part numbers of prototype pictures and
    go into no README.
30. **For the experiments in three dimensions nothing of E35 carries over as a number.** What carries over is method:
    a from-scratch arm with its own rate, enough steps and more than one initialisation, and the rule for 'trained
    out' fixed before the first training.

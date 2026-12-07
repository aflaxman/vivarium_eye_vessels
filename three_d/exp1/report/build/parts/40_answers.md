## C. THE ANSWERS

### How to read this section

Each row has the same word, `not decided: not trained out`. So this section tells no pass and no fail. For each row it gives: the question in plain words; the word; the sentences of the fixed texts that the word carries; the guard for the row's arms, which is what decides the word; the differences of both sets of runs, as numbers; what stands beside; how sharp the test was; and what the word does not show.

[[T:words]]

Keys: `harness/runs/makings/making_1.json` -> row -> `word`, `word_on_three_seeds`, `word_on_five_seeds`, `read_at_steps`, `cut`, `seeds_3_and_4`, `two_readings`, `sentences`, `comparisons_on_five_seeds`. The sentence names are 27 in the seven rows, 15 of them different.

Four things hold for every row.

1. **The numbers are given, and the guard gives them no word.** The differences of the runs of 4,000 steps are those that the row is read at; the differences of the runs of 2,000 steps stand beside, as the protocol asks (4.2). The report prints each d_i, the mean and the standard deviation, the margin m and the bound b. It gives no word of a test and no summary word of a row, because no test gave a word here. One column of the tables shows an outcome of a test all the same; the paragraph below the four points says which, and what it is worth.
2. **The sentences.** The format of the reading says which sentences the guard's word carries (2.9): [[Q:F.2.9.carry]] Making 1 names them for each row, and the report carries exactly those, each in the words of the fixed text. That a sentence applies is held by the two makings alone: [[Q:C.A26.21d]] (amendment A26, point 21 (d)). The worked answers of the made-up cases hold no sentences. So that a sentence applies rests on the two makings agreeing in every name, and on the reader who held both against the format.
3. **The sentences that the guard's word does not carry.** Making 1 names no sentence of a pass, of a fail or of a plain 'not decided', and the report gives none of them as a sentence of the reading: not 'S1 has not failed', not 'as fail' (S2), not 'R1 is read as it falls' (S5), not 'one fixed physics does not carry', not 'drawing the physics at random bought nothing', not 'the loss of Z cannot be told', not 'tubes teach more', not 'it depends on where the threshold was set', not '2D-P was tested in the physics it was taught in'. Their absence says nothing about the numbers: under the guard's word the format carries the sentences marked 'always' and a few others, whatever the differences are. The sentence that 2D-P is not trained out is not named either: 2D-P was trained out at 2,000 steps.
4. **Where the numbers come from.** Every score is one on simulated volumes of the two prototype test eyes 6007 and 6008, in the held family, with depth physics that is assumed. The eyes are prototype networks whose flow is not solved. A difference of a 3D arm against 2D-P reads 2D-P at 2,000 steps, where it was trained out.

**The column 'caught nine times in ten', and what an empty cell is.** The protocol asks for this number (section 5): [[Q:P.nine]] It is found by simulating the test with a normal form that is assumed. A number x in that column says: at the spread that was measured, a true difference of x or more would have been caught nine times in ten by the test 'counts'. It says how sharp the test was, and no more: [[Q:P.nine2]] The column is printed as making 1 gives it, and `null` is the making's own value. The reading gives the number for a difference that does not count at its margin and leaves it out for one that does. So an empty cell (`null`) in that column shows that the difference counted at its margin. Under the guard this is no word and no finding: a difference of an arm that is not trained out may count only because one side has come further. The report reads nothing from it.

**Keys of making 1 that the report does not print.** Beside the word, making 1 holds keys that are read from the differences. They hold outcomes of tests. The report names them here and prints none of their values. In `extra`: `fails_in` and `nothing_to_learn_in` (S1); `word_of_the_score` (S2); `counts_in` and `within_in` (S2x); `pass_earned_in` and `z_loss_not_told` (S3); `depends_on_where_the_threshold_was_set` and `tubes_teach_more` (S4); `sign_against_2D-P_differs` (S4-K and S5); `passes_on` and `stays_on` (S5). In every difference: `counts_at_plus_margin`, `counts_at_minus_margin`, `stays_at_or_below_bound`, `within_bound_of_0` and `not_decided`. The rule for leaving them out: under a word of the guard their sentences are not carried, and the report gives no summary word of a row, only its differences as numbers (amendment A26, point 18; section G, place 30). The other keys of `extra` are told in their rows (`best_rule`, `shortcut`, `wiring`, `depth`, `word_with_thresholds_from_eye_6006`, `runs`, `largest_run_share`, `every_pixel_marked`), and `x_was_cut` is false in S2x and S3: nothing was cut.

Arm R0 enters no row. Addendum 1 says (A.12): [[Q:A1.A12.R0]] They stand in Annex 3.10.

### Row S1: the network against the rules

**The question.** Does the network that was taught on our random physics (arm R) find lumen better than the best rule without learning? The table of the rule (protocol, section 5): [[Q:P.S1.row]]. A pass would have needed all four differences to count at +0.05.

**The word.** `not decided: not trained out`, read from the runs of 4,000 steps; and in the difference R less the best rule in U the rows 'all', 'wide' and 'capillary' do not have one sign, in both sets of runs.

**The sentences that the word carries** (four names).

- *The rules were set in the held family.* [[Q:P.S1.always]] (protocol, section 5, row S1). And (4.2): [[Q:P.thresholds.favour]] In this run the best rule of all four numbers is rule 4 ('stands out from the largest value above'). It was chosen on eye 6006: [[Q:P.bestrule]] (4.4). So another rule may score higher on the test eyes: [[Q:F.1.3.best]] (FORMAT, 1.3). All seven rules stand in Annex 4.
- *What U is made of.* [[Q:A1.A13.U]] (addendum 1, A.13). The protocol's own words (3.4): [[Q:P.U]] The tenth and the four fifths are the protocol's count on the eight eyes; no file of the run holds them for the test volumes. The share of each band, worked out here from the frozen counts of the twelve main test volumes: [[V:share_10_15]] % of the class voxels of U lie under a vessel of 10 to under 15 um, [[V:share_15_25]] % under one of 15 to under 25 um and [[V:share_25_up]] % under one of 25 um and more (Annex 3.3).
- *The rows disagree in sign.* [[Q:P.rows.sign]] (section 5). Making 1 says it of `R-rule.U.all`, from the runs of 4,000 steps and from the runs of 2,000 steps. The report reads nothing from it.
- *Read at 4,000 steps.* The row was read from the runs of 4,000 steps; the numbers of the runs of 2,000 steps stand beside.

**The guard and the differences.**

[[T:row:S1]]

**What stands beside.** The guard gives none of it a word.

- *The rows.* [[Q:P.rows.three]] (protocol, section 5). The rows 'wide' and 'capillary' of the differences are in the tables above; L and U of every run in three rows with recall are in Annex 3.2 and 3.3.
- *The seven rules and a floor.* Every rule stands in Annex 4, with the numbers that the search set. [[Q:A1.A13.prior]] (addendum 1, A.13). It marks whole depth samples by how often they hold vessel, and looks at no volume.
- *U in three bands.* [[Q:A1.A13.bands]] (addendum 1, A.13). Annex 3.4 and 4.5.
- *The score without a threshold.* The protocol asks (3.6) [[Q:P.aupr]]. It is the one score that the second scorer did not compute again: [[Q:A2.1.5.once]] (addendum 2, 1.5). Annex 3.8.
- *Printed beside by the protocol (3.6).* [[Q:P.beside]], the Dice of the tail label and the share of marks in voxels with tail and no class voxel. Per eye: Annex 3.14. Every arm in its own family: Annex 3.15 (H and 2D-P have no such part). L with a tolerance and the tail label: Annex 3.12. The share of marks: Annex 3.7.

**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences above; 'How to read this section' says what the column is and what an empty cell is.

**What the word does not show.** It does not show that the network finds more than a rule. It does not show that it finds no more. The one refutation that stage S could give is a fail of S1 (protocol, 7.4): [[Q:P.refute]] S1 has no fail. Nothing was shown in its place either: S1 has the guard's word and no word of a test: no pass, no fail and no plain 'not decided'.

### Row S2: physics that the network never saw (with row S2x)

**The question of S2.** Arm H was taught on the physics of the test itself; it is the ceiling. What does it cost arm R that the test's physics is of a form it never saw? The table of the rule: [[Q:P.S2.row]]. A pass would have needed both differences to stay at or below 0.05, and H to count at +0.05 above the best rule in both scores.

**The word of S2.** `not decided: not trained out`, read from the runs of 4,000 steps. Both arms of the row, H and R, were not trained out at 4,000 steps.

**The sentences that the word carries** (four names).

- *Easier to pass than in version 2.* [[Q:A1.B7.S2]] (addendum 1, B.7). Addendum 1 moved the tails that R is taught on nearer to those of the test. The report says so here although S2 has no pass.
- *The rules were set in the held family.* S2 holds H against the best rule, so the sentence of S1 stands here too: [[Q:P.thresholds.favour]] (protocol, 4.2).
- *What U is made of.* As beside S1: about a tenth of the class, four fifths of it capillaries (the protocol's count); the bands hold [[V:share_10_15]] %, [[V:share_15_25]] % and [[V:share_25_up]] % of its class voxels in the test volumes.
- *Read at 4,000 steps.*

**The guard and the differences of S2.**

[[T:row:S2]]

**The question of S2x.** Does one fixed physics carry to another? Arm X was taught on one physics only. The table of the rule: [[Q:P.S2x.row]]. This row has no pass and no fail; it would have carried one of two sentences.

**The word of S2x.** `not decided: not trained out`, read from the runs of 4,000 steps.

**The sentences that the word carries** (two names): what U is made of, as above; and that the row was read at 4,000 steps.

**Beside S2x: arm X was taught a hard physics.** Addendum 1 moved the one fixed physics to what the one raw research volume gave, and says what that does to the task (B.4): [[Q:A1.B4.X]] In version 2's fixed family a plain threshold had found 0.71. The 0.43 is a number of the fixed text (simulated eye 6006, one scan), not of a record. [[Q:A1.B4.X2]] The sentences of the format that carry the 0.43 by name are sentences of a difference that counts; under the guard's word they are not carried, whatever the differences are.

**The other reading of 'within'.** Amendment A26 (point 10) asks the report to say, from the d_i, the mean and the standard deviation of R less X, whether the other reading of the test 'within' would say the sentence of S2x. The report does not give that, and this is why: under the guard's word neither reading says a sentence of S2x, and a 'would have said' would tell a sentence that the guard's word does not carry. What can be said without a word: a third hand made every test of this record again in exact arithmetic, and 'within' came out the same with the ends and without them in every difference that a test of a row reads, R less X among them (place 4 of section G; `report/third.json` -> `against_the_makings` -> `in_exact_arithmetic_on_the_decimal_numbers_of_the_record`). The other way of taking the size (place 5) was not worked out by anybody. The d_i, the mean and the standard deviation stand in the tables below.

**The guard and the differences of S2x.**

[[T:row:S2x]]

**How sharp the test was (S2 and S2x).** See the column 'caught nine times in ten' of the tables of differences of both rows.

**What the words of S2 and S2x do not show.** They do not show that unseen physics costs the network, and they do not show that it costs nothing. They do not show whether one fixed physics carries. The leave that a pass of S2 would have given was not earned (section H).

### Row S3: the stack as built and the shortcut

**The question.** The stack as built is the control family: thin slabs stacked as the instrument model computes them, with a tail that is the same picture in every sample below a vessel. Does a network taught on it (arm Z) find lumen worse in the test than one taught on random physics (R) and than one taught on one fixed physics (X)? The table of the rule (addendum 1, A.9): [[Q:A1.A9.row]] The word 'shortcut' would have needed more: that Z marks empty voxels with a tail more than X and R do. That is the rate e.

**The word.** `not decided: not trained out`, read from the runs of 4,000 steps; and in the differences X less Z in L and X less Z in U the rows 'all', 'wide' and 'capillary' do not have one sign, in the runs of 4,000 steps. The word 'shortcut' was not given: the making's key for it is `null`.

**The sentences that the word carries** (four names).

- *The stack as built is not written.* [[Q:P.S3.always]] (protocol, section 5, row S3). Addendum 1 keeps it (A.9): [[Q:A1.A9.stack]] It holds whatever the word of S3 is.
- *What U is made of.* As beside S1.
- *The rows disagree in sign.* Making 1 says it of `X-Z.L.all` and of `X-Z.U.all`, from the runs of 4,000 steps. The report reads nothing from it.
- *Read at 4,000 steps.*

**The guard and the differences.** The last four differences are those of the rate e, with the margin 0.

[[T:row:S3]]

**What stands beside: the rate e.** For an arm and a volume, e says how much more of the empty voxels with a tail the arm marks than of the empty voxels without a tail, sample by sample (addendum 2, 6.3). Empty means away from every vessel. [[Q:A1.A9.printed]] (addendum 1, A.9). And: [[Q:A2.6.3.printed]] (addendum 2, 6.3). For the U marks the two parts are not counted in the same place: [[Q:A2.6.3.U]] A volume may have no e: [[Q:A2.6.3.e]] All of it stands in Annex 3.7, for the L marks and for the U marks.

**Beside S3: arm X was taught a hard physics.** As beside S2x: in the fixed family a plain threshold finds lumen at L = 0.43 (addendum 1, B.4; a number of the text).

**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences above.

**What the word does not show.** It does not show that a network taught on the stack as built learns a shortcut, and it does not show that it learns none. The objection to the stack as built is neither borne out nor withdrawn by this stage.

### Row S4: eyes beside tubes (with row S4-K)

**The question of S4.** Arm N was taught on fields of random tubes in place of eyes. Does arm R, taught on eyes, find lumen better than arm N, taught on tubes with 10.6 % more class voxels than the eyes? The rule reads R less N, in L and in U, at the margin 0.02.

**How arm N is named.** The gate counted the class voxels of the tube fields beside those of the training eyes, before any training. The bound is the protocol's, 10 %: [[Q:A2.3.matched]] (addendum 2, section 3; M_R is the mean of the five training eyes).

[[T:anatomy]]

Keys: `gate/gate.json` -> `steps` -> `7 tube fields beside the training eyes`. The gate's word is 'not matched'. So, by addendum 2 (section 3): [[Q:A2.3.words1]] Every sentence that holds R against N [[Q:A2.3.words2]]. **In this report arm N is: tubes with 10.6 % more class voxels than the eyes.** The report uses neither the word 'anatomy' nor the words 'the eye model' for R beside N. That the count lay outside was known before any training, from two of the six fields, and nothing was drawn again for it: [[Q:A2.3.nodraw]]; [[Q:A2.3.probably]] And: [[Q:A2.3.gate]]

**What a tube field is.** [[Q:P.N.without]] (protocol, 2.8). Its tubes are short and random: [[Q:A2.1.1.clip]] (addendum 2, 1.1), so a drawn length below 30 um was set to 30 um.

[[T:tubes]]

Keys: `gate/gate.json` -> `steps` -> `7 tube fields beside the training eyes` -> `tubes_of_every_tube_field_printed_for_S4`.

**The word of S4.** `not decided: not trained out`, read from the runs of 4,000 steps; and in the difference R less N in L the rows 'all', 'wide' and 'capillary' do not have one sign, with either set of thresholds of N and in both sets of runs. The key `word_with_thresholds_from_eye_6006` holds the guard's word as well.

**The sentences that the word carries** (six names).

- *The words by the gate.* As above: N is tubes with 10.6 % more class voxels than the eyes.
- *Against short random tubes.* [[Q:A2.1.1.tubes]] (addendum 2, 1.1). And (section 3): [[Q:A2.3.shorttubes]] S4 has no pass. The sentence says what a pass would have been a pass against, and no more. The numbers are in the table above: 13,732 to 14,093 tubes a field, and 23.3 % to 23.6 % of them exactly 30 um long.
- *Arm N stays in stage R.* [[Q:P.S4.stays]] (protocol, section 5, row S4). It holds whatever the word of S4 is.
- *What U is made of.* As beside S1.
- *The rows disagree in sign.* Making 1 says it of `R-N.L.all` and of `R-N.L.all.eye6006`, from the runs of 4,000 steps and from the runs of 2,000 steps. The report reads nothing from it.
- *Read at 4,000 steps.*

**The guard and the differences of S4.** Three of the five differences stand beside the row: the two that read N with the thresholds of eye 6006, and the score without a threshold.

[[T:row:S4]]

**What stands beside S4.** The protocol asks (4.2): [[Q:P.Nthresholds]] Both are in the tables above as differences, and in Annex 3.9 and 3.8 run by run. The protocol's sentence [[Q:P.Ndepends]] is not said: under the guard's word the report gives no reading of R against N, with either set of thresholds.

**Beside S4: one check on the noise in the tube fields.** The gate's check C2 (c) asks that the largest noise over the samples of a noise zone lies within 10 % of what the instrument model gives for the zone. In a tube field it is printed and not asked. Addendum 2 (8.2): [[Q:A2.8.2.what]] [[Q:A2.8.2.parts]] The 36 numbers, for the outer zone, as a share of the mean:

[[T:c2c]]

Keys: `gate/gate.json` -> `steps` -> `9 printed for the report` -> `by_the_maker` -> `C1_to_C4_of_the_training_scans_printed_and_not_asked` -> `rows` -> `C2c` (the first number of `zone1`; all four numbers of each scan are in Annex 6.4). One scan lies outside the bound of 0.90: tube field 7001, random family, scan 1, with 0.8975. It is a training scan of arm N. The price is said in the fixed text and here: [[Q:A2.8.2.price]]

**Beside S4: the least room of each check over the training scans.** [[Q:A2.8.3]] [[Q:A2.8.3b]] (addendum 2, 8.3).

[[T:room]]

Keys: `gate/gate.json` -> ... -> `least_room_of_each_bound`, `scans_outside_a_bound`. Below 0 the scan lies outside its bound. 126 training scans were printed. One lies outside a bound: tube field 7001, random family, scan 1 (instrument seed 700101), in C2 (c). It trains arm N, which S4 and the wiring half of S4-K read.

**How sharp the test was (S4).** See the column 'caught nine times in ten' of the two tables of differences above.

**The question of S4-K.** Artery or vein. The row has two halves. Wiring: [[Q:P.S4K.wiring.row]] Here too N is tubes with 10.6 % more class voxels than the eyes. Depth (addendum 1, A.10): [[Q:A1.A10.depth]] Both forms are: all vessels, and without the largest vessel of each kind.

**The word of S4-K.** `not decided: not trained out`, read from the runs of 4,000 steps. Both halves hold the guard's word.

**The sentences that the word carries** (four names).

- *On about 32 vessels of two eyes.* [[Q:P.S4K.always]] (protocol, section 5, row S4-K). And (section 1): [[Q:P.K32]] [[Q:P.Kbeyond]] By the frozen scores eye 6007 has 8 artery runs and 6 vein runs, eye 6008 has 10 and 8: together 32. The largest artery run holds 0.2070 of the artery voxels of K and the largest vein run 0.3594 of the vein voxels (making 1, `extra` -> `runs`, `largest_run_share`: the mean over the twelve main test volumes, for the run of R's seed 0 that the row reads).
- *The references see 4.5 times the A-scans.* [[Q:A1.A10.45]] (addendum 1, A.10). The same passage goes on: [[Q:A1.A10.45b]] Both sides were held to the guard, and arm R did not meet it. So in this run a difference may be how far each has come.
- *The words by the gate.* For the wiring half, as beside S4.
- *Read at 4,000 steps.*

**The guard and the differences of S4-K.**

[[T:row:S4-K]]

**What stands beside S4-K.** K2 in both forms for every run, with K3, Kv, the share of the largest run of each kind and the number of runs: Annex 3.5. [[Q:P.K.forms]] (protocol, 3.6). The second form, as addendum 2 fixes it (1.5): [[Q:A2.1.5.K2]] K3 and Kv are read by no row; of Kv the protocol says: [[Q:P.Kv]] The reference of K: [[Q:A1.A15.commoner]] (addendum 1, A.15). The commoner kind on eye 6006 is vein (Annex 3.5 and 6.7). Which kind is on top where an A-scan holds both: [[Q:P.ontop]] (Annex 3.5). The differences against the second 2D reference, 2D-P, are in the table above; no rule reads them. The differences of K2 of R in its own family stand in row S5 and belong beside the depth half as well. The one training scan outside a bound (above) trains arm N.

**How sharp the test was (S4-K).** See the column 'caught nine times in ten' of the two tables of differences above.

**What the words of S4 and S4-K do not show.** They do not show that a network taught on eyes finds lumen better than one taught on tubes with 10.6 % more class voxels than the eyes, and they do not show that tubes teach as much. They do not show whether the simulated wiring carries a cue for artery and vein, nor whether depth helps to tell the two apart.

### Row S5: picture against volume

**The question.** Can a picture show what a volume adds? The answers of arm R are projected to a picture and held beside the 2D reference 2D-V, which saw the same volumes without depth. The table of the rule (addendum 1, A.10): [[Q:A1.A10.S5]]

**The word.** `not decided: not trained out`, read from the runs of 4,000 steps.

**The sentences that the word carries** (three names).

- *The references see 4.5 times the A-scans.* As beside S4-K: [[Q:A1.A10.45]] Both sides were held to the guard, and arm R did not meet it; so in this run a difference may be how far each has come.
- *On about 32 vessels of two eyes.* As beside S4-K, for K2: 8 and 6 runs in eye 6007, 10 and 8 in eye 6008; the largest run holds 0.2070 of the artery voxels and 0.3594 of the vein voxels.
- *Read at 4,000 steps.*

**The guard and the differences.** The first five differences are those of the row. The other ten stand beside: [[Q:A1.A10.beside]] (addendum 1, A.10). For these ten the report prints numbers only: [[Q:F.2.4.norule]] (FORMAT, 2.4).

[[T:row:S5]]

**What stands beside.** P on the three labels for every run, each beside its floor: [[Q:A1.A10.floor]] (addendum 1, A.10). On the label 'lumen' the floor is high, because the label holds most pixels of a field: [[Q:P.Plumen]] (protocol, 3.6). For the run of R's seed 0 that the row reads, the floors are 0.8103 (lumen), 0.1647 (large) and 0.7061 (capillary) (making 1, `extra` -> `every_pixel_marked`). All runs: Annex 3.6. 2D-P beside 2D-V: Annex 3.11.

**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences above.

**What the word does not show.** It does not show whether a projection can show what a volume adds. It does not decide how the first reading on real labels may be read (section H).

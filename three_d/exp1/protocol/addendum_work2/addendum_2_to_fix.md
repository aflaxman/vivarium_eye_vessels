# Addendum 2 to the protocol of experiment 3D-1

**This addendum is fixed. It lies beside the protocol and addendum 1 with a digest of its own
(`protocol/addendum_2.sha256`) and is not changed by anybody; a later change is addendum 3. It is
in force from the time its digest file stands (6.2).**

Addendum to `three_d/exp1/protocol/protocol.md`, version 2 (SHA-256
6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4), and to
`protocol/addendum_1.md` (SHA-256
be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e). Both digests were computed
again when this text was fixed; neither file is changed. Where this text and one of them differ,
this text holds. Whatever is not named stands.

Fixed at @@TIME@@ UTC on 5 December 2026 (the clock was read in the step that wrote this time).
**No training of the experiment had run, no cache of volumes had been made and the whole gate
had not run. No score of a run of the experiment existed, and no score of any method on any eye
was made, printed or read for this text.** What exists are trials of the code: networks of at
most 100 steps on eyes 6001 to 6006, whose records hold sealed scores that nobody read, and the
trial of 03:58 UTC on a test eye (section 7). The outputs of that trial (`harness/runs_trial`,
`harness/rules_trial.log`) were not opened. Of `harness/kept_for_the_record` the names of its
two entries were listed and no file was opened.

What it does. It moves no range of a family and no bound of a check. It makes the builders'
readings the rule where the text was silent (section 1). Four things it rules otherwise than
they are built: K2 without the largest vessel, the score without a threshold, the rate e of S3,
and what the 2D references are taught. It says what follows when the two scorers disagree (2),
which count decides the word "anatomy" (3), how the reading of the scores is made and when it
is fixed (4), and what holds on the machine (5). It corrects places of addendum 1, each named
in section 6, the rate e among them. It says what a read of a test eye is (7). It settles what
the second pass, the reader of its code and the mend listed (8).

A draft of this text (`protocol/addendum_work2/addendum_2_draft.md`, SHA-256
dc75c7a504d22781f800ebf38becbdc23c1a29bcf20ef469717426b7d92ba018) was attacked by an independent
reader before it was fixed (`followup/addendum2_attack.json`: 16 findings, 7 that weaken a
reading, none that breaks one). Appendix A says, finding by finding, what was changed. Since the
draft the coordinator added amendments A16 to A20 (`COORDINATOR.md`); where a choice was the
coordinator's, the entry names the amendment.

How a choice was made. By what sections 2 to 5 intend, and by no score. The tie rule: where two
readings are equally the text's, the harder one is taken. **Harder means that a word the project
hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and
"anatomy", a gain of R1. Where two readings give "fail" and "not decided", the word is "not
decided" and the report gives both.**

Words. As in version 2 and addendum 1. *As built*: as the code stands when this text is fixed,
after the second pass and the mend. *H 9* is point 9 of `harness/DEPARTURES.md`, *V 15* point 15
of `volumes/DEPARTURES.md`; a reason that those files hold is named by its point and not
repeated. *The second pass*: the work that brought addendum 1 into the volume maker and the
harness (`followup/maker.json`, `followup/harness.json`). *The reader of the code*:
`followup/reader.json`. *The mend*: `followup/mend.json`. *The reader of the draft*: the reader
of the draft of this text. *The gate's scans*: the six scans of eye 6006 in each family (2.7)
and the two scans of 8.4. Every number below is of the simulated prototype eyes 6001 to 6006 or
of the tube fields 7001 and 7006, with the protocol's seeds (instrument seed 100 e + q;
`numpy.random.default_rng([e, q, family, stream])`), or it is arithmetic. The eyes are prototype
networks whose flow is not solved. The preset `angiovue_3mm` is under its notice: numbers only.
The measured numbers that sections 6 and 8 name are of one raw research volume of a system that
is not a clinical device (data as cited in the head of addendum 1: Jie T, Ruiz Lopera S, Bouma BE,
Uribe-Patarroyo N, figshare 2026, doi:10.6084/m9.figshare.30334420.v1).

---

## 1. The readings where the text is silent

"As built" makes the built reading the rule. Not as built: 1.3 and three entries of 1.5.

### 1.1 The tube fields (2.8, 12.5): as built (H 8, H 9)

- The table has two more columns than 12.5 names: the bed of a piece and its length in space.
  The slope of a row is the arcsine of the difference of its two end depths over that length. A
  tube takes kind, calibre, bed, slope and the depth of its middle from its row.
- **"Cut to 30 to 600 um" is a clip** (the coordinator's choice, A19, point 2): a drawn length
  below 30 um is 30 um, one above 600 um is 600 um. The builder read it so before any count
  existed, and the protocol's other cut, at zero (2.5), is a clip too. The other reading, draw
  again until inside, gives fewer and longer tubes. It would move the count that decides the
  word "anatomy" after that count was seen to lie outside (section 3), so it is not taken.
  What the clip does: it sets 18.1 % of the drawn lengths to 30 um and 1.8 % to 600 um
  (arithmetic on an exponential of mean 150 um). Tube field 7001 (generator [7001, 0]) has
  14,063 tubes of mean length 102.9 um; 23.6 % of them are exactly three pieces of 10 um and
  none is shorter (`addendum_work2/attack/tube_lengths.py`, the network files of
  `harness/cache_few/tubes`). Beside S4 the report gives the number of tubes of every tube
  field and the share of them at 30 um, and says that a pass of S4 is a pass against short
  random tubes.
- After the clip the tube is shortened so that its two ends lie at most 50 um apart in depth and
  both inside the 16 samples. It is made of as many whole pieces of 10 um as fit, the middle of
  the chain at the depth of the row's middle. Where less than 10 um fits it is one shorter
  piece. Where less than 1 um fits, or the row's middle lies outside the 16 samples, no tube is
  made and a new row is drawn.
- The draws of a tube, in this order: start x, start y, first direction, up or down, length,
  the turns. The margin is that of the eyes' networks, 0.4 mm. A group is full when its length
  in the field has reached its target, so the last tube may pass it (by at most 0.18 mm in a
  group of tube field 7001: `harness/cache_few/tubes/field7001_counts.json`).

### 1.2 Thresholds and equal answers (4.2, 12.6, 3.6): as built (H 11, H 22)

- "Within 0.002 of the best" holds for a value whose mean score is at or above the best less
  0.002. A voxel or pixel is marked when its answer is at or above the threshold. Of two values
  equally near 0.5 the higher is taken (0.55 before 0.45), the distance rounded to nine places.
  The rule is the same for every network and both 2D references. It was mended and tested on
  made-up values at 04:10 UTC (H, part 0a), after the trial of section 7 had printed the
  thresholds of a network of 20 steps; those say nothing of a trained arm.
- At equal answers, equal sums, equal counts or equal votes the kind is artery: the forced
  choice of K3 and K2, the commoner kind, the vote of Kv. 3.2 has "an artery at equal shares".

### 1.3 The 2D references (4.3, 3.6): changed (the coordinator's choice, A19, point 1)

"Taught the 2D labels of 3.6" means this. Lumen is taught on the label "lumen" at every pixel,
by cross-entropy plus soft Dice. The three kinds are taught by one softmax, weight 0.5, at the
pixels that have one kind: artery at the artery pixels of K2, vein at its vein pixels, capillary
at the pixels of the label "capillary". So far as built (H 24). **New: the two projected answers
"large", p(lumen) (p(artery) + p(vein)), and "capillary", p(lumen) p(capillary), are each held
against their own 2D label of 3.6 at every pixel, by cross-entropy plus soft Dice on the
answer, each with the weight 0.5.** The projected answers of a reference are these two and
p(lumen), each cut at a threshold of its own (addendum 1, A.10); for K2 it answers with the
larger of p(artery) and p(vein). "Trained out" reads the lumen loss, as before (1.6).
Reason. As built a reference was taught no kind at 3,909 to 4,801 lumen pixels a field (6.0 to
7.5 % of them; truth files of eyes 6001 to 6006, no seed;
`addendum_work2/attack/counts_on_truth.py`), above all where an A-scan holds wide vessels under
15 um alone. Its answer "large" was free there, and S5 passes on any one of four scores. A
reference that is taught less than it is scored on makes S5 easier for arm R, so the stronger
reference is the rule. Whether it makes a reference stronger is not known: nothing is trained.

### 1.4 The seven rules (4.4): as built (H 14 to H 19)

- "A level", "a cut" and "a low level" are everywhere the 40 levels of rule 1: the percentiles
  50 to 99.5, in equal steps, of the values that the rule cuts in that volume (the bytes; the
  smoothed values in rules 2 and 7; the measure in rule 3). "Above" is strictly above.
- Rule 3: alpha is 0.5, Frangi's own value, and is not searched; 4.4 searches "the grid given",
  and alpha is not in it. c is the named share of the largest Hessian norm of each scale. A
  second derivative is multiplied by the square of its scale. The measure is the largest over
  the four scales, and 0 where the two eigenvalues of larger size are not both below 0.
- Rule 4: the top sample has nothing above it, so its second condition holds.
- Rule 6: "above q times the largest value" is "at or above"; 4.4 says that q = 1 keeps the
  largest value of each neighbourhood, and no value is above itself.
- Rule 7: "not below" is "at or above". A neighbour outside the volume does not count against a
  voxel. The high levels of a low level are the third, sixth, ninth ... level above it, or none.
- The search: of equal mean scores the first choice in the order of the search is taken. That
  order: every number from its least value up, the level last, "none" before a high level; the
  sigma in the plane runs slower than the sigma in depth, beta slower than c, and r of rule 6
  slower than q. Of equal rules the one with the lower number is the best rule. A score that is
  no number counts as 0 in the mean of a search; on eye 6006 none arises, because every row has
  class voxels.

### 1.5 The scores (3.5, 3.6)

- **K2 without the largest vessel: not as built** (the coordinator's choice, A16, point 2). In
  the second form a pixel counts when it counts in the first form and its A-scan holds no voxel
  of the largest artery run or of the largest vein run of its eye. Reason: 3.6 says "left out,
  voxels and pixels"; the second form takes away and adds nothing. As built (H 22) the pixels
  are made again from the voxels that are left. That counts 8, 21, 11, 7, 31 and 34 pixels more
  in eyes 6001 to 6006 (of 6,117, 4,683, 5,269, 5,878, 8,327 and 6,870): pixels that the first
  form leaves out because they hold both kinds, and pixels of the first form whose A-scan holds
  the largest run and another vessel of its kind (3 in eye 6002, 7 in eye 6005). The rule here
  counts no pixel that as built does not (truth files, no seed;
  `addendum_work2/attack/counts_on_truth.py`). K3 without the largest vessel stays as built.
- Of runs of one size the first in the order of the array is the largest. Kv: a run called
  artery at exactly half of its voxels votes artery. As built (H 22).
- The rows of U: a false mark is given to a row by its distances to the class voxels of the
  whole volume, as for L; 3.6 gives a false mark its row "by where it lies". As built (H 20).
- A score of a volume whose counts are all 0 is no number. It is left out of the mean over the
  volumes, and the report says in how many volumes that happened. As built (H 21).
- **The score without a threshold: not as built.** Equal answers count as one step: every voxel
  of P among them has the precision that is reached after all of them. Reason: a number of the
  report must not rest on the order of an array, and bytes have 256 values, so rule 1 has many
  equal answers. As built (H 30) equal answers stand in the order of the array. No rule reads
  this number; it stays computed once, by the harness.
- **The rate e of S3: not as built.** The rule is in 6.3.
- The old share of addendum 1, A.9 (the share of an arm's marks that lie in voxels with tail
  and no class voxel) is printed for the marks of each score: the L marks, and the U marks
  inside the mask of 3.4. As built (H 36). No rule reads it.
- Printed, read by no rule, as built (H 23, H 25, H 29, H 31, H 32): "which is on top" is the
  share of the pixels with both kinds at which the choice at the uppermost voxel of K is that
  voxel's kind; the answer `tail` is p(tail) at 0.5 or more; the numbers of R2 on simulated
  volumes are made from the marks at the L threshold, and of gate (ii) only the part that needs
  no 3D zone is made (the zone is a label of the release: 7.5, entry 8); the bands of U give the
  row "all", its recall and its voxels of P; the levels of the prior by sample are the 16 shares
  themselves, the lowest level at equal scores.

### 1.6 The training (4.2, 12.6): as built (H 25 to H 28)

The tail is taught at every voxel. The loss of "trained out" is the mean, over the batches in
the order drawn (32 of two windows; 16 of four for a 2D reference), of the lumen loss as the
training computes it. A run of 8,000 steps has the generator [arm, seed, 8000]. Gamma is applied
to the values on 0 to 1 before a window is standardised, and the volume's mean and standard
deviation are moved with it, as the 2D harness does for an image.

### 1.7 Files (12.4, 12.5, 12.7): as built (H 6 to H 8)

The files lie where H 6 says (the cache under `harness/cache`, the records and scores under
`harness/runs`, the thresholds of a run in its record). `lumen` is kept as half floats, and the
tube table is gzipped. 12.4, 12.5 and 12.7 still say what each file holds.
Two rules tie the cache to the checks (first gate, fault 7), both as built. The bytes of each
scan that the gate makes for C1 to C5, and for 8.4, have the SHA-256 of the bytes of the cached
volume of that scan where the cache holds one, or the gate does not pass. And the cache's list,
every row of its index and the `physics` of every volume that is not a test eye's name the
maker's digest (its code, its table, the two together); the gate asks that it is the maker's
as it stands. Reason: without them a cache made by an older maker with the same table would
pass.

### 1.8 The volume maker's first fourteen points: nothing is open

Addendum 1 settles its points 1 to 10 (B.5, B.6), confirms points 11, 12 and 14 (B.6) and calls
point 13 no departure. The three confirmations stand in B.6 and not in section E, so section 9
repeats them. The maker's later points (V 15 to V 34) are settled in section 8.

## 2. When the two scorers disagree (section 6)

Adds to section 6, after "the two must agree to 1e-6".

The two scorers disagree when, in any volume, a score that a test reads differs by more than
1e-6; or, of the scores that a test reads or that section 6 or addendum 1, E.4, has both
scorers give, one scorer has a number where the other has none, whichever of the two; or the
second scorer's file is missing; or the second scorer did not make the mask of 3.3 itself from
the instrument's cells. The harness gives the runs of K beside a 2D answer too, as the second
scorer does (the coordinator's choices, A18, point 2, and A19, point 6).

They are held against each other twice: on the answers of the threshold fields before the first
job of step 9 starts, and on all answers at the freeze. **The queue does not read the test eyes
while they disagree.** While they disagree the queue has not ended: the freeze writes the
digests of the weights and of the answers and no file `QUEUE_ENDED`, and no score of any run or
rule is printed or read. Each disagreement is printed with its run, its volume, the name of the
score with its row and the size of the difference, and with nothing else.

The coordinator then decides in writing, as an amendment with its time, before any score is
read: which scorer is held against the cases worked by hand, and what is mended. A fault is
sought on planted cases, and on the threshold fields by the names and sizes of what differs.
Thresholds and numbers of rules that a faulty score set are set again from the saved weights,
for every run, before the test eyes are read. A disagreement that first shows at the freeze
moves no threshold and no number of a rule, and no network reads a test eye a second time for
it, because each run is read on the test eyes once (section 7); what else follows then is the
coordinator's written decision (A16, point 6). No training is repeated. The report says all of
it.

Reason: the freeze once wrote `QUEUE_ENDED` before it looked at the agreement (first gate,
fault 8; mended). A mend made with the scores in view is a mend chosen by them. And a fault that
is first sought after the test eyes are read is sought while test answers exist.

## 3. The word "anatomy" (2.8; section 5, S4)

The bound of 10 % is version 2's own and stands. This says which count decides, and the words
(the coordinator's choice, A16, point 3).

The count. Before any training, the gate counts in the truth files of the whole cache the class
voxels (`klass` above 0, all 16 samples, shown or not) of every tube field and of every training
eye, and prints them with the voxels that hold any lumen. M_R is the mean over the five training
eyes 6001 to 6005 (117,773.8). **The fields are matched when the mean over the six tube fields
7001 to 7006 lies within 10 % of M_R and the mean over the five that train arm N (7001 to 7005)
does too.** The second half is the tie rule: 2.8 says "the tube fields", amendment A10 speaks of
the training data, and the word is the stronger claim. The gate writes both percentages and
"matched" or "not matched" into `gate/gate.json`. Nothing after the gate changes the word.

**No tube field is drawn again, and the rule of 2.8 by which tube fields are drawn does not
move, although the count is known to lie outside**: tube field 7001 has 130,237 class voxels and
tube field 7006 has 131,146, which is 10.6 % and 11.4 % above M_R (generators [7001, 0] and
[7006, 0]; `gate.py --few`, step 7). The other four are not made. So the word will probably not
be earned. A field is not drawn again because a count fell on the wrong side of a bound.

The words. Matched: S4 is said as section 5 has it, and a difference of R from N may be called
a difference of anatomy, "the eye model" being wiring, pit, zone and bending layers together.
Not matched: the tests and the three outcomes of S4 stand. The report does not use the word
"anatomy" for R against N anywhere. Every sentence that holds R against N (S4, S4-K wiring, and
in stage R "from the eye model" and (b2)) names N as "tubes with x % more (or fewer) class
voxels than the eyes", x being the percentage of the five fields that train N. A pass of S4
then reads: "R found lumen better than a network taught on tubes with x % more class voxels;
this test cannot part the eye model from the number of lumen voxels." A fail reads: "tubes with
x % more class voxels taught as much as eyes; whether tubes with as many would, this test does
not say." In both cases the sentence of 1.1 on short random tubes stands beside.

## 4. The reading of the scores (section 5, section 6)

1. Twice. Section 5, as addendum 1 (A.9, A.10, A.15 point 3, section C) and this addendum have
   it, is made into code twice, by two makers who share no code and do not read each other's.
   Both may call `protocol/power_of_the_rule.py`, which is frozen (12.8). Each gives for every
   row of the table the d_i, their mean and standard deviation, the outcome of every test, the
   guards, the word, whether seeds 3 and 4 are called, and what a "no" would have caught.
2. Tried. Both are tried on made-up records, which hold the names of a real record and planted
   numbers: for every row a pass, a fail and a "not decided"; every guard; an arm that was cut;
   an arm that is not trained out; a reading that calls seeds 3 and 4, and the same on five
   seeds. On every made-up record the two give the same words, and the same numbers to 1e-9.
3. Fixed before the test eyes are read (the coordinator's choice, A19, point 3). The SHA-256 of
   both makings and of the made-up records are written with the time into
   `harness/reading.sha256` **before the first job of step 9 starts. The queue refuses that job
   without the file**, the freeze takes the file's digest into `freeze.json`, and the command
   that prints scores refuses without it. So both makings are written and tried while steps 1
   to 8 run. Neither is changed afterwards. A fault found after a score was seen is not mended
   in silence: the report gives the word by the code as fixed, and beside it the word by the
   mended code.
4. Silences. Where section 5 is silent and the two makers read it differently, both take the
   harder reading (the tie rule of the head) before the digests are written, and the report
   lists every such place. Three are settled here. The rate e of S3 calls no seeds 3 and 4: it
   decides a word inside a pass, and a reading that was decided on three seeds stands
   (addendum 1, A.15, point 3); where seeds 3 and 4 were trained for S3, the tests on e read
   five d_i too. The arms of a reading, for seeds 3 and 4, are all arms that a test of its row
   reads: S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R
   and 2D-V. S2x has no pass and no fail and calls none.
5. Who sees what, and when. Until the file `QUEUE_ENDED` stands, no person and no process
   outside the queue opens the test part of a record, `scores.json`, `scores_second.json` or a
   file of answers on eye 6007 or 6008, with any tool: a record is plain text, so the seal of
   the harness's scripts is a rule for people too. **Nobody reads a score on the threshold
   fields before the freeze** (the coordinator's choice, A16, point 4): until then those scores
   are read by the search of the thresholds and of the rules' numbers and by the comparison of
   section 2, which prints names and sizes. What may be seen while the queue runs: the losses
   of the training side, times, counts, names, the word "trained out", the largest difference
   of the two scorers. The makers of the reading see names and made-up records only. The
   records of trial runs (the gate's own trainings of 100 steps, scored on eye 6006) hold sealed
   scores too; nobody reads them, and they enter nothing.
   Once `QUEUE_ENDED` stands, the two makings are first held against each other blind (the
   coordinator's choice, A19, point 4): both are run on the real records and only this is
   printed: for each row, whether the two agree in the word and in every number to 1e-9. Where
   they differ, the coordinator decides in writing which making holds, from the names of what
   differs and from made-up records alone. Then scores and words are printed, in one step. From
   then on everything is open, and nothing is changed: no threshold, no number of a rule, no
   margin, no line of either making.
6. Step 11 of the queue. Seeds 3 and 4 and the second freeze are commands of the queue, built
   and tried on made-up records before the queue starts. The coordinator starts them when the
   reading calls for them. Each new run is read on the test eyes once; no run of the first
   freeze is scored again; the second freeze is a second file. The five-seed numbers are read
   by the two makings as they were fixed.

Reason: the reading is not built (first gate, fault 12; amendment A15, point 5). Code that is
written with the scores in view is fitted to them. And an addendum cannot be written after the
gate (section 6), so the rule for a silence that is found later has to stand now.

## 5. The machine (section 6, 12.6; amendments A8 and A15)

- Replaces, in section 6, "at nice 15 with two threads" and, in 12.6, "nice 15": a training runs
  at nice 5 with two threads (`OMP_NUM_THREADS=2`, `torch.set_num_threads(2)`); every other job
  of the experiment runs at nice 15; one training at a time. The number says how the machine
  shares its processors, and no weight depends on it: with two threads the same run gave the
  same weights twice (arms R and 2D-V, seed 0, eye 6001, 30 steps, first gate; arm R0, seed 0,
  30 steps, second pass).
- Hours. A step's time is set by what else runs: a 3D step took 0.32 to 2.8 s and a 2D step
  0.11 to 1.84 s within one hour (first gate, arms R and 2D-V, seed 0, eye 6001, 04:45 to 05:05
  UTC). So the hours of version 2, section 8, and of addendum 1, section D, are hours alone on
  the machine and promise nothing. No budget of hours is written with this addendum, and the
  coordinator has said that none will be (A19, point 5); then nothing is cut.
- Cuts (the coordinator's choice, A19, point 5). **The queue writes at its first start whether
  `harness/budget.txt` stood, and its number. A budget that appears, changes or goes later is
  refused: the queue stops before the next job and says why, until the file is as it was. The
  queue has no option to cut by hand.** The hours of a budget run from the queue's first start.
  Before each job, and only until the first job on the test eyes starts, the queue takes the
  fewest cuts, in the order of section 6, with which the rest fits at the median seconds a step
  of the trainings of that kind that are done; a cut that was taken stays. The report gives
  with each cut its time and those seconds. A queue that cannot end in one go is stopped after
  a job and started again; that is no cut.
- Disk. The whole experiment may hold 1.0 GB, where amendment A8, version 2 (7.3, gate (ii))
  and addendum 1 (A.12) say 0.5 GB. The queue's guard reads one bound and stops before a job at
  950 MB. Nothing is dropped to fit, and the grid stays at 16 samples. The machine's floor of
  8 GB of free disk stands: the cache maker asks for 8.3 GB before it begins and 8.1 GB before
  every further field, the queue 8.1 GB before every job. A stop by a guard is no cut. Reason:
  the cache, the answers and the weights come to 550 to 660 MB (first gate), and the experiment
  held 141 MB at 08:32 UTC.

## 6. Corrections to addendum 1

Addendum 1 says that nobody but its writer had read six things: the rate e, entry 6 as it
stands, C1 and C3 as restated, the three mends of B.5, m from 0.3 and c to 100 um, and section
E. They were read for the draft of this text, and the second pass and the reader of the code
ran them on made volumes (8.1). Entry 6 (for stage S), the mends below the zone and of a zone
without thickness, and section E were found without a fault of a rule. What was found:

### 6.1 Errata: numbers of the fixed text that do not hold

No range, no bound and no rule depends on any of them.

- B.3, row "m, random", and the last paragraph of appendix G. Replaces "0.3 gives 0.10 to 0.11
  and 0.16 at 17.7 and 28.9 um over the range of c, under the box's intervals by 0.04 to 0.06":
  "0.3 gives 0.10 to 0.17 at 17.7 um and 0.16 to 0.18 at 28.9 um over the range of c (0.10 to
  0.11 and 0.16 for c from 37.5 to 100 um; 0.17 and 0.18 at c = 7.5 um). The lowest values, at
  c = 100 um, lie 0.05 and 0.06 under the lower ends of the box value's intervals (0.15 and
  0.22)." (Arithmetic on the form of w(d): `addendum_work2/erratum_m_random.py`.)
- B.5, "the median count, 1.38 a full sample (arithmetic; not run)": by the rule as written it
  is 1.328 on eye 6006 (median thickness of the outer zone 84.53 um) and 1.372 on eye 6001
  (80.54 um; `volumes.zones`, V 23).
- B.5, "Where the grid holds the whole zone, that has the same law as the rule above at r = 0":
  this holds for the outer zone only where its lower border cuts no sample, since the cut sample
  has the count psi(s) K + K_b(s).
- B.6, "The new form reads 0.001 to 0.006 above the old one. So the room at the long end of G
  is 0.01 to 0.03": the new form of C1 reads up to 0.011 above version 2's wording at
  G = 40 um (0.9374 against 0.9262; eye 6001, scan 0, seed 600100, `volumes/corners.py`) and
  up to 0.05 above on 36 drawn scans (`volumes/run_checks.py`). The room at the corners of the
  ranges is 0.013 to 0.031 (0.9190 to 0.9374 at the nine corners with G = 40 um on eye 6001;
  0.9273 to 0.9369 at one such corner on eyes 6002 to 6005 and tube fields 7001 and 7006, scan
  0, `addendum_work2/attack/corner_c1_c2c.py`). **At a point inside the ranges that is no
  corner the room is 0.002 to 0.015**: with G = 40 um, a fade of 15 um, W = 9 um and m = 0.3,
  every other number as drawn, C1 reads 0.9365 to 0.9482 on ten scans of eyes 6001, 6002, 6003,
  6005 and 6006, the largest on eye 6005, scan 5 (seed 600505, generator [6005, 5, 2, stream];
  `followup/reader/c1_at_long_grain.py`, made again by `followup/mend/reproduce.py`). Of the
  drawn scans that anybody has read the largest is 0.9317 (eye 6005, scan 4, random,
  G = 35.7 um, D = 16.2 um, seed 600504). No scan fails. G stays at 5 to 40 um: nothing has
  failed, and no range is moved for a room that is small (8.3).
- B.6, "(c) ... held on eye 6006 within 3 %": that was the draft's rule of addendum 1, before
  its three mends. With the rule as built (c) reads 0.933 to 1.042 of the chain's mean on eyes
  6001 to 6006 (6.5).
- E.2, row `checks.least_voxels`, "for C1, for C3 (ii) and for C4": C4 has no least number of
  voxels, as built and as B.6 confirms it (V 26, V 31). The key serves C1 and C3 (ii).
- A.12, "the experiment stays under the 0.5 GB of A8": 1.0 GB (section 5).

### 6.2 When an addendum is in force (the coordinator's choice, A20, point 1)

Replaces, in the head of addendum 1, "Builders and the gate take it up once the coordinator has
named it in `protocol/READY_FOR_THE_CACHE.md`".
**An addendum is in force from the time its digest file stands beside it; builders and the gate
take it up from then.** The maker's table and `gate/gate.json` name every addendum in force with
its digest. The queue does not start while a digest file stands that `gate.json` does not name.
**The cache may be made only when `protocol/READY_FOR_THE_CACHE.md`, which the coordinator
writes, names exactly the addenda that have digest files, each with the SHA-256 of its text,
and the SHA-256 of the protocol.** The cache maker and the gate read those digests out of the
file and refuse where they are not exactly those of the digest files and of the addenda that the
maker's table names. As built (H 46): the file may also hold the three digests of the maker as
it stands (its code, its table, the two together); any other SHA-256 in it is refused, that of
a gate's file too; an addendum is named by its digest, its name alone is not enough.
Reason: as addendum 1 worded it, builders waited for a file that is written only once they hold
the addendum (amendment A14, point 1).

### 6.3 The rate e of S3 (A.9, E.4)

Replaces, in A.9 and in E.4, row S3: the sentence "For an arm, e is the part ... with neither
tail nor class voxel"; the sentence "The marks are those of the score in which the pass was
earned: the L marks, or the U marks with both parts counted inside the mask of 3.4"; and "Where
L and U both pass, it has to hold in both".

> A voxel is away from every vessel when no class voxel, shown or not, lies within 2 voxels of
> it (each side of a voxel counted as 1, Euclidean, a distance of 2 or less: the distance of
> the row rule of 3.6). The first part of a volume is its voxels with the tail label (3.5) that
> are away from every vessel; the second part is its voxels without the tail label that are
> away from every vessel. For the L marks both parts are counted in the whole volume. For the U
> marks the first part is counted inside the mask of 3.4 and the second in the whole volume.
> Both parts are counted sample by sample. For an arm and a volume, e is the mean, over the
> samples that hold 500 voxels or more of each part, weighted by the voxels of the first part
> in the sample, of the marked share of the first part less the marked share of the second
> part in that sample. A volume without such a sample has no e and is left out of the mean
> over the volumes (1.5).
> The word "shortcut" needs the tests on e (e of Z less e of X counts at +0, and e of Z less e
> of R counts at +0) on the L marks in every case, and on the U marks as well where the pass
> was earned in U. For U the second part lies outside the mask, and the sentence of the word
> says so.

What is printed stands, with two rates more, each under a name of its own and read by no rule:
e as addendum 1 worded it, and e with both parts pooled over the volume (the draft's form).

Reason, in two steps. (1) As addendum 1 worded it the second part was not empty (the
coordinator's choice, A16, point 1). Eye 6006, held scan 0, seed 600600: of the 421,387 voxels
with neither tail nor class voxel, 52 % have a class voxel among their 26 neighbours and 16 %
hold lumen; inside the mask of 3.4 the second part has 4,463 voxels, every one beside a class
voxel and 95 % with lumen. An arm that marks thinner marks fewer of them, and its e rises with
nothing changed in the tails. Away from every vessel the same scan has 476,560 voxels with tail
and 171,073 without; inside the mask 55,289 and none, which is why the second part of U is
taken in the whole volume (`addendum_work2/what_the_parts_of_e_hold.py`,
`parts_of_e_away_from_vessels.py`; counted on version 2's forms and again on addendum 1's by
`addendum_work2/attack/parts_of_e_as_addendum_1_words_it.py`: the same).
(2) Pooled over the volume the two parts lie at different depths (the coordinator's choice,
A19, point 8). In the same scan the first part lies at a mean sample of 10.3 and the second at
2.2 (73.3 % of the second part in samples 0 to 2, 2.8 % of the first), and the noise is half as
bright at the top: 0.012 V in samples 0 to 2 against 0.021 to 0.024 V in samples 9 to 15, alike
in both parts at one depth (eye 6004, held scan 0, seed 600400: 10.8 and 2.1). An arm whose
false marks rise evenly from 0 in sample 0 to 0.10 in sample 15, the same with and without a
tail, would have a pooled e of +0.054 (eye 6006) and +0.057 (eye 6004): the word could be
earned by marks on deep noise. Sample by sample that arm has an e of 0. Samples 1 to 15 hold 1,289
voxels or more of each part in eye 6006 and 1,238 or more in eye 6004 (for U: samples 4 to 15;
`addendum_work2/attack/counts_on_truth.py`, `control_of_e_at_one_depth.py`).
Both steps make the word harder to earn. Both were found on truth, tail labels and noise alone:
no mark of any arm was read.

### 6.4 C3 reads the noise before the cut at zero (B.6, E.3): as built

Adds to C3: "(i) and (ii) read N as the maker holds it, before the composed value is cut at
zero (2.5)." Reason: B.6 does not say it. Cut at zero, about four tenths of the voxels below
the zone would be exactly 0 in any formed family (0.5 to the power 1.328, the count of a full
sample below the zone on eye 6006: arithmetic), and no family could pass the tenth.

### 6.5 C2 (c) and the two sets of samples (B.5, B.6): said; neither changes

In addendum 1 as fixed there are two sets of samples, and each has its reason (the coordinator,
A17, point 1, which takes A16, point 5, back). A zone's largest value is taken over the samples
that take part in the zone: every sample that overlaps it, and for the outer zone the sample
that the lower border cuts, wherever its centre lies. Over that set the identity of B.5 holds:
the largest part is the zone's value at every A-scan. A test of the maker holds it; the reader
of the draft found a largest difference of 0.0 V in both zones of eyes 6002 to 6005 and of tube
fields 7001 and 7006 (r = 0.9, p = 1.75, scan 0; `addendum_work2/attack/corner_c1_c2c.py`); the
reader of the code formed the zone's value outside the maker's parts and found it equal to
6e-8, the 32-bit numbers of a scan, in four scans of eyes 6001, 6004 and 6006
(`followup/reader/identity_by_the_reader.py`). C2 (c) reads the composed noise, one value a
voxel, over the samples whose centre lies in the zone: that is what a user of the volume has.
The two differ because a sample at a border holds the larger of two parts, and because the
outer zone's largest part lies in a sample centred outside the zone at 6 to 14 % of the A-scans
of an eye. So (c) reads a little under the chain's mean in the outer zone and a little over in
the inner: 0.944 to 0.975 and 1.017 to 1.038 in the 22 fixed and random scans with r above 0
that the second pass made (eyes 6001, 6003, 6005, 6006; `volumes/run_checks.py`), and 0.98 to
1.00 with r = 0. At the corner r = 0.9, p = 1.75, fixed numbers otherwise, scan 0 of eyes 6001
to 6006 (seeds 600100 to 600600): outer zone 0.9404, 0.9631, 0.9328, 0.9517, 0.9645 and 0.9562,
inner zone 1.0185 to 1.0302 (the reader of the code, `followup/reader/`; the reader of the
draft read the same on eyes 6002 to 6005; the maker's own corner volume of eye 6001 read
0.937). All lie inside the 10 %, the least by 0.033. **Neither the rule nor the check
changes.** What (c) reads in a tube field is in 8.2.

### 6.6 C4: of what the 2 % are (2.7, B.6): as built

"The same value in the next sample to within 2 %" is within 2 % of the voxel's own value (V 27).
Rule 5 of 4.4 has "of the larger of the two"; the two readings differ by 0.0014 in the Dice on
the tail label (0.1519 against 0.1533, limit 0.5; eye 6006, scan 0, fixed, seed 600600;
`followup/mend/reproduce.py`), and no verdict moves.

### 6.7 A.17: volumes of the test eyes did exist

Replaces, in the sentence that A.17 adds to section 11, "No volume of these eyes existed, and
no score, training or threshold was touched":

> When these rules were set (before 02:23 UTC on 5 December 2026) no volume of these eyes
> existed. Between 03:19 and 04:02 UTC volumes of them were made and read four times, before any
> training: the stack as built of scan 0 of both eyes, held to C1 to C3 (03:19); the truth, the
> held scan 0 and the picture of eye 6007 (03:46); the trial of 03:58 UTC on that scan (section
> 7 of addendum 2); and the noise rule on the zones of eye 6007 (before 04:02). Numbers of the
> first and the last stand in addendum 1 (B.5, B.6). C1 was restated because the stack as built
> passed it on eye 6007, and the counts over eight eyes behind the second half of C3 hold both
> test eyes. Both are checks that the control family must fail, and the gate asks them on eye
> 6006 alone. No threshold, no number of a rule and no training was set from a test eye, and by
> its builder's account no value of a score was printed from the trial.

## 7. The test eyes (2.1; section 6, step 9; amendment A14)

What happened (`torch_processes.log`; H, part 0a; `DISCLOSURES.md`, items 1, 5, 9 and 12). At
03:58 UTC on 5 December 2026, before any training and four minutes before addendum 1 was fixed,
the builder of the harness tried the scoring code on the held scan 0 of test eye 6007, a volume
of version 2's forms: a network of 20 steps (03:58:07) and the rules with numbers searched on
scan 0 of eye 6006 (03:58:46). Until 04:05 UTC the builder printed from the outputs thresholds
and chosen numbers (both set on eye 6006), names of scores, times and loads; by its account no
value of a score. Since 04:07 UTC the outputs are refused to every process of the harness.
Three more reads lie before 04:07 UTC, none of them a score of a method: they are the first,
second and fourth of 6.7. Two gates and two readers have looked for a later read and found
none.

What the report says, in its section on what was not as planned: the sentences above; that the
outputs are kept (`harness/runs_trial`, `harness/rules_trial.log`, `harness/kept_for_the_record`)
and were opened for neither addendum and by no gate; that the scoring files were changed after
03:58 UTC for the reasons listed in H, parts 0a and F, and by this addendum; and that no copy
of them as they stood at 03:58 UTC exists, so "no change follows a number of the trial" rests on
their builder's word and on the reasons given. It does not say "opened by nobody" for 03:58 to
04:05 UTC.

The rule. "Read once" (the table of 2.1 and step 9 of section 6) stands for everything after
04:07 UTC. **No process opens a file of eye 6007 or 6008 (network, truth, volume, picture,
answers) but these: the cache maker, which writes truth, volumes and pictures; the gate and the
freeze, which take digests of bytes; the jobs of step 9, and of step 11 for the runs of seeds 3
and 4, with the second scorer's run on their answers. Every other is a read that the gate
lists.** Each run is read on the test eyes once. A job of step 9 that ended without its record
is run again from its start; that is one read. No trial, self-test, timing or check reads a
test eye in any family: trials use eyes 6001 to 6006. Drawing the numbers of a scan from stream
0 opens no file and is no read (8.6). The gate lists every read from the record of processes
and from the scripts, and names the reads of 6.7 as known. A read other than those of 6.7 and
of steps 9 and 11 stops the reading of the scores until the coordinator has decided in writing.

From the fixing of this addendum on, whoever changes a file on the path of a score (`rules.py`,
`scores.py`, `scores_second.py`, `evaluate.py`, `freeze.py`, `print_scores.py`, the two makings
of the reading) first keeps a copy of it as it stood, with its SHA-256, and lists the change
with its reason in `DEPARTURES.md`. Reason: a later change must not rest on a word again.

## 8. From the second pass

The second pass brought addendum 1 into the maker and the harness; a reader who built neither
held both against it; the mend answered that reader. Each listed for the coordinator what needs
the protocol's word. Every such point is settled here or in the section named, and the end of
this section says where. The coordinator's amendments A17 to A20 decided the points that were
the coordinator's; this text carries them and adds none of its own to them but where it says so.

### 8.1 What the checks read on made volumes

C1, C2 and C3 as addendum 1 restates them, C4 and C5 were computed on made volumes: 60 scans
and 12 corner volumes of eyes 6001, 6003, 6005 and 6006 by the second pass (05:40 to 05:49 UTC;
`volumes/run_checks.py`, `volumes/corners.py`), 64 scans of eyes 6001 to 6006 and of two tube
fields by the reader of the code with checks of its own, which agree with the maker's to 1e-15
(`followup/reader/reader_checks.py`), and the six scans of eye 6006 in the five families by
the mend (08:06 to 08:09 UTC, seeds 600600 to 600605; `followup/mend/checks_eye_6006.py`).
Nothing was drawn again and no number was tuned. On every scan of an eye that anybody made, fixed,
random and held pass C1 to C4, the scans without tails pass, and the stack as built fails C1,
C2, C3 (by its second half) and C4. On eye 6006, the gate's eye:

| check, bound | fixed | random | held | as built |
|---|---|---|---|---|
| C1, at most 0.95 | 0.541 to 0.552 | 0.218 to 0.873 | 0.249 to 0.782 | 0.9998 to 1.0000 |
| C2 (a), at most 0.85 | 0.495 to 0.504 | 0.205 to 0.599 | 0.208 to 0.710 | 1.000 |
| C2 (b), at most 0.5 | 0.004 to 0.019 | -0.039 to 0.035 | -0.048 to 0.036 | 1.000 |
| C2 (c), outer and inner zone, 0.90 to 1.10 | 0.958 to 0.975; 1.019 to 1.038 | 0.959 to 0.972; 1.017 to 1.035 | printed: 0.67 to 0.68; 0.73 to 0.74 | 0.31 to 0.32 |
| C3 (ii), at most 0.10 | 0.000 | 0.000 | 0.000 | 0.957 to 0.958 |
| C4, Dice below 0.5 and lift below 0.05 | 0.151 to 0.152; 0.002 | 0.030 to 0.106; 0.001 | 0.051 to 0.084; 0.002 | 0.831 to 0.832; 0.20 |

(The lift is the largest of the six scans.) C3 (i) alone would pass as built in all six scans,
as amendment A13 found. C5 holds for the five families on scan 0. Every formed scan read 12 to
14 pairs for C1 and 18 and 13 pairs for C2 (a) and (b). **One drawn scan lies outside a bound,
and it is no scan of an eye: 8.2.** The least room on an eye: C1 0.018 on a drawn scan (6.1);
C2 (a) 0.05 (0.800 at the corner r = 0.9, p = 1.75); C2 (c) 0.033 (0.9328 at that corner on eye
6003).

### 8.2 C2 (c) in a tube field (the coordinator's choice, A19, point 8)

What was read. Tube field 7001, scan 1, random family (seed 700101, generator [7001, 1, 2,
stream], r = 0.877, p = 1.325): the largest noise over the samples whose centre lies in the outer
zone has 0.8975 of the mean of the chain's zone noise (standard deviation 0.993 of the chain's),
where 0.90 is asked. It is a training scan of arm N. Tube field 7006, scan 2 (seed 700602,
r = 0.882, p = 1.497) reads 0.9001. Scans 0 to 2 of the two fields were read. The other four
lie at 0.909 to 0.945, and the reading falls as r rises: 0.9446 and 0.9375 at r = 0.06, 0.9316
at r = 0.47, 0.9093 at r = 0.79. With r = 0.9 and p = 1.75 set, fixed numbers otherwise, it is
0.8877 and 0.8883 (scan 0 of both fields; `addendum_work2/attack/c2c_on_tube_fields_as_drawn.py`,
`corner_c1_c2c.py`; the reader of the code and the maker's own check give the same digits). The
inner zone reads 0.970 to 0.998. Tube fields 7002 to 7005 are not made.

Whether a range is at fault. By B.6 a drawn scan that fails a check is a fault of a range and
not of the draw. The range that this reading speaks against is the top of r. Its evidence: r
reaches 0.9 so that the family holds the largest correlation of neighbouring samples that was
measured, 0.77 (0.76 to 0.78) on the bright band, and it holds that number without room; the
form reaches 0.74 to 0.78 at r = 0.9 with p = 1.75 and less elsewhere in the range (addendum 1,
B.5: 0.61 to 0.66 at r = 0.9 with p = 1). A lower top of r would let that number go, for a
reading that the range does not make. What makes it is the
place of a border. In a tube field the lower border of the outer zone is one plane at 188.6 um,
1.1 um into sample 15. That sample takes part in the zone with the count of a full sample
(1.33; arithmetic, `addendum_work2/arithmetic_for_the_fixing.py`), its centre lies outside the
zone at every A-scan, and the zone's largest part lies in a sample centred outside the zone at
24 % of the A-scans (eyes 6002 to 6005: 8 to 14 %). And what (c) is there to guard is kept in
the tube fields as in the eyes: over the samples that take part, the largest part is the
zone's value at every A-scan, with a largest difference of 0.0 V in both fields (6.5).
**So no range is at fault and none moves: r stays 0 with chance 0.2 and else uniform 0 to 0.9,
p uniform 1 to 1.75. No scan is drawn again, and neither the noise rule nor the check
changes.**

What does follow. 2.7 computes each check "on the six scans of eye 6006 in each family", and
the sentence of B.6 on a drawn scan that fails speaks of the scans that the gate reads. **C2 (c)
is asked of the gate's scans. In a tube field it is printed and not asked.** The gate prints
it for all 36 scans of the tube fields. The report gives the 36 numbers beside S4 and says
what they show: in a tube field the outer zone's largest noise lies in a sample centred
outside the zone at about a quarter of the A-scans, where an eye has about a tenth, so the
samples of the outer zone show less of the chain's zone noise in a tube field (0.90 to 0.94 of
its mean in the six scans read so far) than in an eye (0.93 to 0.98). That is one more thing
that parts the tube fields from the eyes, and it comes from layers that do not bend (2.8).
The two lowest scans drew r = 0.877 and 0.882. About 2 % of the random scans draw r above 0.88
(0.8 x 0.02 / 0.9; arithmetic), so about one scan of the 36 is expected below 0.90, and one is
known.
This was decided after the number 0.8975 was seen. It moves no rule, no range and no bound, and
it is the reading of 2.7 as version 2 fixed it; the price is said here and in the report.

### 8.3 The checks are printed for every formed training scan and asked of the gate's scans

(The coordinator's choice, A20, point 4.) On the whole cache the gate prints C1 to C4 for every
formed scan of eyes 6001 to 6005 and for every scan of every tube field (126 scans), with the
least room of each bound and every scan that lies outside one. They are printed and not asked:
the gate's verdict is that of the gate's scans, as 2.7 has it. The report gives the least room
of each check over the training scans and names every scan that lies outside a bound, beside
the readings of the arm that is trained on it. No scan is drawn again and no range is moved for
a training scan. Reason: 56 of the 90 formed training scans of the eyes have been read by
nobody, and C1 has little room where the grain is long and the fade short (6.1); a range that
is moved after the checks of 126 scans were read would be fitted to them.
For the gate's scans B.6 stands as it is: if a formed family fails a check there, no training
starts, nothing is drawn again, and the range is mended by an addendum before the gate is run
again. The scans of the test eyes are checked by nobody (section 7).

### 8.4 A scan with r = 0, and the gate reads two of them

(The coordinator's choices, A17, points 2 and 4.) **A scan with r = 0 is version 2's rule
itself**: a voxel has one value, from the zone that holds its centre; the sample at the border
of the two zones holds the part of its centre's zone only; where the inner zone has no
thickness it gives no value. With version 2's numbers and its count below the border such a
scan has the bytes of the old maker (a test of the maker; V 15). B.5's sentences "a part of
each and holds the larger" and "lies in the sample that holds its place" are for r above 0.
What that leaves: in a scan with r = 0 the A-scans of the pit (168, 241, 0 and 292 in eyes
6001, 6003, 6005 and 6006) carry no inner noise. The two mends that B.5 itself carries to
r = 0 hold at every r: the count below the border by the median thickness, and the sum of the
two counts in the sample that the border cuts.
The gate's eye draws no scan with r = 0 (its twelve random and held scans draw r from 0.25 to
0.82), though a fifth of all random and held scans have it. **So the gate also asks C1 to C4 of
the first random and of the first held scan with r = 0 among eyes 6001 to 6005**, in the order
field, then scan; the scans without tails are not among them. They are asked like the scans of
eye 6006 (in the held one C2 (c) is printed), and each has the bytes of its cached volume (1.7).
By the drawn numbers they are eye 6002, scan 1 (random) and eye 6001, scan 1 (held); both pass
by the reader of the code's own checks.

### 8.5 The other readings of the checks

- The scans without tails (`random_notail`) are printed beside and not asked in C1 to C4 (the
  coordinator's choice, A18, point 3; H 34): their noise is the random scan's to the bit, so
  what C2 and C3 would ask of them is asked of the random scan, and C1 and C4 have no tail to
  read. C5 is asked of all five families. Their tail label is 0 in every voxel, so arm R0 is
  taught a tail label of 0 in every voxel of half of its scans (A17, point 5; H 43, V 24).
- **As built fails C1, C2, C3 (by its second half) and C4 in each of the six scans of eye 6006**
  (H 35). If it passes one check in one scan, the gate does not pass and no training starts;
  the coordinator decides in writing what the check then is, by an addendum before the gate is
  run again, and no scan is drawn again.
- A check that reads no pair passes, as B.6 words it (C1: "every pair of samples with 500 such
  voxels or more"; C2 (a) and (b): 5,000 A-scans; V 22, V 32). The gate asks of fixed, random
  and held that C1 and C2 (a), (b) read at least one pair in every scan of eye 6006 (the
  coordinator's choice, A20, point 3; H 47).
- C4 has no least number of voxels (6.1), and its 2 % are of the voxel's own value (6.6).
- "The chain's zone noise" of C2 (c) is `compose.static_noise` on a slab that is the zone. At
  the A-scans where the inner zone has no thickness the outer zone's value then also holds the
  inner zone's, as the chain's own function gives it (V 28; up to 128 of 92,416 A-scans, and
  0.0002 in the ratio).
- The maker's other readings are confirmed as built: the cut sample takes part with psi(s) K +
  K_b(s) in Y(s), and M has the zone's own K (V 16); "the sample that holds its place" is the
  sample whose depths hold the depth of the zone, a face belonging to the sample below, at the
  pit sample 0 (V 17); the fields of all 16 samples of a zone are drawn and mixed with the
  lower Cholesky factor of rho itself, and at r = 0 only the fields of the samples that hold a
  voxel of the zone (V 18); a family without a range of W or m draws the uniform number and has
  no value, and `physics` holds the eleven uniform numbers (V 19); `constants.tail_by_calibre_um`
  is out of the table (V 20); the cap is for the form by calibre only (V 21); C2 (a) and (b)
  read N / f before any cut at zero, and "wholly inside" means that the 12.5 um of the sample
  lie between the zone's top and bottom at the A-scan (V 22); `random_notail` is a row that
  names `random` with m = 0 (V 24); the count below the outer zone has one value in force
  (V 25). Of C4 the maker's scripts write the Dice and the lift and not the L of a threshold.

### 8.6 Printed by the gate, read by no rule

- The share of the gathered signal in sources without a piece in reach, which throw no tail
  (2.5, 2.7): 0.219 to 0.242 in the fixed family, where version 2's narrower shape gave 0.106
  to 0.109, and 0.023 to 0.243 in the random family (60 scans of eyes 6001, 6003, 6005 and 6006,
  `volumes/run_checks.py`). The report names it among the limits of the assumed forms (A17,
  point 6). Nothing changes.
- The count of 2.7 (the voxels with a noise-free cell signal of half of free flow or more, and
  how many of them are class voxels) is built, not dropped (A20, point 2), for every field that
  is no test eye. For the test eyes the count of version 2, 3.3, made before any training,
  stands; the gate opens no file of theirs for it.
- The numbers that each of the 222 scans draws from stream 0, the scans of the test eyes among
  them (A20, point 4). Drawing them opens no file of an eye. No threshold marks a scan in this
  print, and no rule reads it.
- For every tube field the number of its tubes and the share of them at 30 um (1.1).
- The gate runs the tests that load PyTorch as a step, and its step on the reads of a test eye
  says that it reads the record of PyTorch processes and names the reads of 6.7 (A20, point 3).

### 8.7 The order before the cache and before the queue

The maker's table names every addendum in force, this one too; that changes the table, and so
the maker's digest that every volume carries. Then the gate on a few volumes. Then the
coordinator's `READY_FOR_THE_CACHE.md` (6.2). Then the cache. Then the whole gate. Then the
start of the queue. An addendum that is fixed after the cache changes the table again, and the
cache is then made again before the gate (A17, point 7; H, part M).

### 8.8 What is built with this addendum, and how

(The coordinator's choices, A18, points 1, 2 and 4; A19, points 1, 3, 4 and 6.) The changes of
section 9 that say "change" are built by whoever brings this addendum in, and nowhere before:
first a copy of every file on the path of a score as it stands, with its SHA-256 (section 7);
then the change, each with its line in `DEPARTURES.md`; then the numbers worked by hand are
worked again by someone who does not look at what the code gives. The gate then plants cases of
its own for K2 without the largest vessel, the rate e and the score without a threshold, and
holds each scorer that gives the number against numbers that it works by hand. For a 2D
reference "twice the same" is shown again after 1.3 is built.

### 8.9 Housekeeping

`harness/cache_few_version_2` (version 2's five volumes, read by nothing) may be removed by
whoever next changes the harness, with a line saying so (A18, point 6). The disk lay below the
machine's floor for twenty minutes on 5 December 2026 (7.03 GB free at 06:39 UTC) by files that
are none of this experiment's; the coordinator keeps at least 10 GB free before the cache is
made (A18, point 6), and the guards of section 5 stand. The tests that hold the texts of the
maker's table against its keys, and every bound of a check against its verdict, are built
(A20, point 5); whoever names this addendum in the table moves no number.

### 8.10 Where each listed point is settled

- The maker's second pass, for the coordinator (`followup/maker.json`): 1 and 7 in 6.5; 2 in
  8.4; 3 in 6.1; 4 in 8.7; 5 was built by the harness's second pass and needs no word; 6 in
  8.5; 8 in 6.1 and 8.3; 9 in 8.6; 10 in 8.4. Its readings V 15 to V 26: V 15 in 8.4, V 23 and
  V 26 in 6.1, the others in 8.5.
- The harness's second pass, for the coordinator (`followup/harness.json`): 1 in section 5 and
  8.9; 2 in 1.5, 6.3 and 8.8; 3 in section 2 and section 4, points 3 and 6; 4 in section 3; 5
  in 8.4; 6 in 8.5; 7 in 8.7; 8 in 8.9 and section 4, point 5; 9 in 8.5. Its readings H 34 to
  H 45: 8.5 (34, 35, 43), 1.5 (36), section 2 (37), section 5 (38, 40), section 3 (39), 6.2
  (41), 8.4 (44), section 4, point 6, and section 7 (45). H 42, the hours of a dry run, is no
  rule: the hours promise nothing (section 5).
- The reader of the code (`followup/reader.json`, findings and the list for whoever fixes this
  text): no cut by hand, in section 5; C2 (c) in a tube field, in 8.2; the room of C1, in 6.1
  and 8.3; when an addendum is in force, in 6.2; C4, in 6.1, 6.6 and 8.5; A.17, in 6.7; the old
  share, in 1.5; the count of 2.7, in 8.6; the control that passes a check, in 8.5; the texts
  and bounds of the table, the tests with PyTorch and a check that reads no pair, in 8.5, 8.6
  and 8.9.
- The mend, for the coordinator (`followup/mend.json`): 1 in 8.2; 2 in section 5 (the hours run
  from the first start; "refused" is a stop that says why: both as built); 3 in 6.1 and 8.6; 4
  in 6.2; 5 in 6.6 and 8.5; 6 in 6.7; 7 in 6.1; 8 in 8.6; 9 in 1.5; 10 in 8.5; 11 in 8.2 and 8.3
  (every scan of every tube field, not one); 12 in 8.5; 13 in 6.5; 14 in 8.8; 15 needs no word.

## 9. For those who build

**Addenda in force: two. Addendum 1 (`protocol/addendum_1.md`, SHA-256
be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e) and this addendum
(`protocol/addendum_2.md`; its SHA-256 stands in `protocol/addendum_2.sha256`).** Builders and
the gate read the protocol, then addendum 1, then this text. Where they differ, the later holds.

Every new rule once. "Change" marks what the maker or the harness as it stands does not do yet;
everything else is as built and is to stay so. Before a file on the path of a score is changed,
a copy of it as it stood is kept with its SHA-256 (section 7, 8.8). No number of a family, of a
check or of a preset moves by this addendum.

**The volume maker has one thing to change:** `volumes/families.json`, `addenda_in_force`, names
this addendum with its name, its file and the SHA-256 of its text, after addendum 1; the last
line of `test_the_table_names_exactly_the_addenda_that_have_digest_files` in
`volumes/test_volumes.py` names both. No other line of `volumes.py`, `families.json` or
`checks.py` changes. The maker's digest changes with the table (8.7).

| place | the rule | the code as it stands |
|---|---|---|
| addenda in force; the coordinator's file (6.2) | in force once the digest file stands; the maker's table and `gate.json` name each with its digest; no start of the queue while a digest file stands that `gate.json` does not name; the cache only when `READY_FOR_THE_CACHE.md` holds the SHA-256 of the protocol and of every addendum with a digest file, and no other SHA-256 but the maker's three | as built in the harness (H 41, H 46); **change** in the maker: the table names addendum 2 |
| tube table (1.1) | two more columns: bed, length in space; slope = arcsine of the depth difference over that length | as built |
| a tube (1.1) | length set to 30 or 600 um outside that range (a clip); shortened to 50 um of depth and to the 16 samples; whole pieces of 10 um, middle at the row's middle depth; one shorter piece from 1 um; else a new row; draws in the order start x, start y, direction, up or down, length, turns; margin 0.4 mm; a group is full at or above its target | as built |
| printed for S4 (1.1, 8.6) | for every tube field the number of tubes and the share at 30 um | **change**: the gate's step for the tube fields prints both |
| thresholds (1.2) | within 0.002 of the best, the nearest to 0.5, of two equally near the higher; marked at or above the threshold | as built |
| equal kinds (1.2) | artery at equal answers, sums, counts and votes | as built |
| 2D references (1.3) | lumen on "lumen" at every pixel; kinds by one softmax, weight 0.5, at K2's artery and vein pixels and at the pixels of "capillary"; **the answers p(lumen) (p(artery) + p(vein)) and p(lumen) p(capillary) each against its 2D label at every pixel, cross-entropy plus soft Dice, each weight 0.5**; K2 by the larger of p(artery), p(vein) | **change**: targets and losses of the two references in `train.py`, with tests; "twice the same" shown again for a reference |
| rules (1.4) | levels: 40 percentiles of the values a rule cuts; rule 3: alpha 0.5, c by scale; rule 4: the top sample passes its second condition; rule 6: at or above; rule 7: at or above, edges do not count, high levels every third above the low one or none; first of equal choices, lower number of equal rules; no number counts as 0 in a search | as built |
| K2 without the largest vessel (1.5) | the pixels of the first form, less every pixel whose A-scan holds a voxel of the largest artery run or the largest vein run of its eye | **change**: `scores.py`, `scores_second.py`, and the numbers worked by hand in `selftest.py` and in the gate's planted cases |
| score without a threshold (1.5) | equal answers are one step | **change**: `scores.area_under_precision_recall` and its number worked by hand |
| rows of U; a score that is no number; the old share (1.5) | rows from the class voxels of the whole volume; no number is left out of the mean and counted in the report; the old share for the L marks and for the U marks inside the mask | as built |
| training (1.6) | tail at every voxel; "trained out": mean over the batches of the lumen loss; 8,000 steps: [arm, seed, 8000] | as built |
| the cache and the checks (1.7) | every scan that the gate checks has the bytes of its cached volume; the cache's list, index and volumes name the maker's digest as it stands | as built |
| stream 3; grain; the door (1.8) | one generator of stream 3 for the tail of both volumes, volume 0 first; the grain independent between A-scans; the door with the truth outside the maker's module | as built |
| the two scorers (2) | they disagree at a difference above 1e-6 in a score that a test reads, or where one has a number that the other has not, whichever of the two, among the scores that a test reads or that section 6 has both give, or without the second scorer's file or its own mask of 3.3; held against each other on the threshold fields before the first job of step 9, and the queue refuses that job while they disagree; again at the freeze; no `QUEUE_ENDED` and no printed score while they disagree; each disagreement printed with run, volume, name and size | as built: the freeze and `print_scores.py` (H, part H, fault 8). **Change**: "one has a number" counts both ways (`freeze.py`); the harness gives the runs of K beside a 2D answer; the comparison on the threshold fields and the queue's refusal (`run_queue.py`); a planted case for each direction |
| the word "anatomy" (3) | class voxels of tube fields 7001 to 7006, and of 7001 to 7005, each mean within 10 % of the mean of eyes 6001 to 6005; both percentages and the word in `gate.json`; no field drawn again | as built (H 39) |
| the reading (4) | two makings, tried on made-up records; digests in `harness/reading.sha256` before the first job of step 9; the queue refuses that job without it; the freeze takes its digest; the command that prints scores refuses without it; first only whether the two makings agree, row by row, then scores and words in one step; the arms of a reading as point 4 has them | **change**: not built. `run_queue.py`, `freeze.py`, `print_scores.py`, the two makings and their records. The arms are as built (`places.READINGS`) |
| step 11 (4) | seeds 3 and 4 and the second freeze are commands of the queue, tried on made-up records before the queue starts; each new run read on the test eyes once | **change**: not in the queue (H 12, H 45); no mark is set by hand |
| the machine (5) | trainings at nice 5, every other job at nice 15, two threads; a budget only if `harness/budget.txt` stood at the first start, a later one refused by a stop; no cut by hand; cuts only until the first job on the test eyes starts; the experiment under 1.0 GB, the queue stops at 950 MB; 8.3 GB free before the cache maker begins, 8.1 GB before every further field and every job | as built (H 4, H 40, H 45) |
| the rate e (6.3) | both parts over voxels with no class voxel within 2 voxels; for U the first part inside the mask of 3.4, the second in the whole volume; sample by sample over the samples with 500 voxels or more of each part, weighted by the voxels of the first part; the word needs e on the L marks in every case and on the U marks where the pass was earned in U; printed beside: e as addendum 1 worded it, and e pooled over the volume | **change**: `scores.py` (`tail_rates`), `scores_second.py`, the numbers worked by hand; the reading takes the rule of the word |
| C3 (6.4); C4 (6.1, 6.6) | C3 (i) and (ii) on N before the cut at zero; C4 without a least number of voxels, 2 % of the voxel's own value | as built |
| C2 (c) (6.5, 8.2, 8.3) | asked of the gate's scans; printed for all 36 scans of the tube fields and for every formed scan of eyes 6001 to 6005, with the least room of each bound and every scan outside one | as built (H 50) |
| the gate's scans (8.4, 8.5) | the six scans of eye 6006 in each family, and the first random and the first held scan with r = 0 among eyes 6001 to 6005; fixed, random and held pass C1 to C4 and read at least one pair for C1 and C2 (a), (b) in every scan of eye 6006; as built fails C1, C2, C3 (ii) and C4 in each of the six scans, or no training starts; the scans without tails printed; C5 for the five families | as built (H 34, H 35, H 44, H 47) |
| a scan with r = 0 (8.4) | version 2's rule itself: one value a voxel from the zone of its centre; no inner noise where the inner zone has no thickness | as built (V 15) |
| printed by the gate (8.6) | the share of signal in sources without a piece; the count of 2.7 for every field that is no test eye; the drawn numbers of all 222 scans; the tests with PyTorch as a step; the known reads of a test eye named | as built (H 48 to H 50) |
| the gate's own cases (8.8) | planted cases of the gate for K2 without the largest vessel, the rate e and the score without a threshold, against numbers worked by hand | **change**: built with the three scores |
| test eyes (7) | no file of eye 6007 or 6008 is opened but by the cache maker, by the gate and the freeze for digests, and by the jobs of steps 9 and 11 with the second scorer's run; each run once; a job that ended without its record is run again from its start | as built since 04:07 UTC (H, part F), but for step 11 |
| housekeeping (8.9) | `harness/cache_few_version_2` may go, with a line saying so | may change |

After the changes: the tests of both folders, the self-test, and the gate on a few volumes; then
8.7. Each folder's `DEPARTURES.md` says under "Second pass: addendum 1" what was changed for
this addendum, and its README what holds now.

## 10. What was checked, and what was not

Checked.
- Read whole for the fixing: the coordinator's amendments A1 to A20; `DISCLOSURES.md` (items 1
  to 12); addendum 1; the draft and its reader's result; the results of the second pass (for
  the coordinator, the readings, what was not done), of the reader of the code (verdict,
  findings, the list for this text, the readings held against section 5) and of the mend (for
  the coordinator, the answers, the checks of eye 6006); the first gate's faults; the parts
  "Second pass: addendum 1" of both `DEPARTURES.md`, and parts A to E of the harness's. Of
  version 2: the head, sections 1 to 6, 10 to 12.
- Read in the code as it stands, at the lines that a rule of this text names: how both scorers
  count "within 2 voxels" (a distance of 2 or less); K2's second form, the rate e and the
  score without a threshold in `scores.py` (as addendum 1 and H have them: not yet as ruled
  here); `print_scores.py` whole; the options of `run_queue.py` (no cut by hand);
  `places.READINGS`; how the harness and the maker's test find an addendum with its digest
  file; the maker's table, key `addenda_in_force`.
- Both digests of the head were computed again. Arithmetic made for the fixing:
  `addendum_work2/arithmetic_for_the_fixing.py` (no eye, no seed).
- Every other number is taken from the file named beside it and was not made again here.

Not checked.
- **No rule that this text marks "change" exists in any code**: K2's second form as ruled, the
  rate e sample by sample, equal answers as one step, the labels of the 2D references at every
  pixel, the reading with its digest, the comparison of the scorers before step 9, step 11 as
  a command. No mark of any method was read, so whether an arm ever marks the voxels of e is
  not known, nor whether 500 voxels of each part are found in every sample of the test eyes'
  volumes. Whether the new loss makes a 2D reference stronger is not known.
- No volume was made for this text and no check was run again: every number of 8.1 and 8.2 is
  the second pass's, the readers' or the mend's. Tube fields 7002 to 7005 do not exist; of the
  36 scans of the tube fields six were read for C2 (c). 56 of the 90 formed training scans of
  the eyes were read by nobody. The whole cache and the whole gate do not exist.
- Sentences that the draft held and that were not held against their source again: the mend of
  the threshold rule at 04:10 UTC (1.2), what R2 reads on simulated volumes (1.5), the counts
  of 6.3, step (1), and the account of the trial in section 7.
- The 24 volumes of the test eyes are checked by nobody, and the numbers that their scans draw
  were not printed yet.
- "As built" in sections 1, 5 and 9 rests on the builders' accounts (`DEPARTURES.md`, the three
  result files) and on the readers who held the code against them, but for the lines named
  above. The rules, the tube fields, the training, the second scorer, the gate and the queue
  were not read line by line for the fixing.
- The loss of 1.3 "on the answer" was not written out as code; its builder shows with a test
  what it computes.
- That a job of step 9 which ended without its record is run again from its start was read off
  the queue's rule for a job that is done, not tried.
- Stage R: nothing is settled here but what sections 3 and 7 say of it.
- Not opened: `harness/runs_trial`, `harness/rules_trial.log`, any file of
  `harness/kept_for_the_record`, any file of a test eye, any real data, the closed folders.
- This text as fixed was read by nobody but its writer. The draft was; what changed since is in
  appendix A and in section 8.

## Appendix A. What a reader found in the draft of this addendum, and what was changed

The draft (SHA-256 dc75c7a5...92ba018) was attacked by an independent reader with scripts of its
own, on simulated eyes 6002 to 6006 and tube fields 7001 and 7006 only
(`protocol/addendum_work2/attack/`; the result in full: `followup/addendum2_attack.json`).
Verdict: "The draft stands after the fixes listed; nothing in it breaks a reading." Seven
findings weaken a reading; nine are wording. The coordinator took the fixes as proposed unless
amendment A19 says otherwise. Every finding led to a change; none was left standing.

**A.1 The corrected rate e still held deep tails against shallow empty voxels (weakens a
reading): changed.** e is counted sample by sample, over the samples with 500 voxels or more of
each part, and the word needs e on the L marks in every case. The pooled rate keeps a name and
is printed beside (6.3).

**A.2 C2 (c) as worded fails on tube fields, one drawn training scan of arm N among them
(weakens a reading): settled, and nothing of a rule or a range changed.** 6.5 says what the two
sets of samples are, with the numbers at the corner on eyes 6002 to 6005. 8.2 holds the reading
against the range of r, leaves the range, and says that (c) is asked of the gate's scans and
printed for all 36 scans of the tube fields. 8.3 says what is asked and what is printed.

**A.3 That no reading teaches a 2D reference more was not shown (weakens a reading): changed.**
The sentence is struck. The answers "large" and "capillary" of a reference are held against
their labels at every pixel (1.3).

**A.4 "Cut to 30 to 600 um" was ruled as a clip with no word on what that does (weakens a
reading): the clip stays, and the word is said.** 1.1 gives the shares, the reason why the
other reading is not taken, and what the report says beside S4.

**A.5 The reading was fixed after the test eyes are read (weakens a reading): changed.**
`harness/reading.sha256` stands before the first job of step 9, and the queue refuses that job
without it (section 4, point 3).

**A.6 A difference of the two makings was decided with the scores in view (weakens a reading):
changed.** First only whether the two agree, row by row; the coordinator decides blind (section
4, point 5).

**A.7 A budget file or a cut by hand could still cut arms in the middle of the queue (weakens a
reading): changed.** No cut by hand; a budget stands at the first start or not at all; cuts only
until the first job on the test eyes starts, where the draft said "is done" (section 5). The
mend has built it.

**A.8 "One scorer has a number where the other has none" could not be followed as worded
(wording): changed.** It counts both ways among the scores that a test reads or that section 6
has both scorers give, and the harness gives the runs of K beside a 2D answer (section 2).

**A.9 The two scorers were first held against each other after the test eyes were read
(wording): changed.** They are held against each other on the threshold fields before step 9,
and the queue does not read the test eyes while they disagree. Thresholds that a faulty score
set are set again, with no choice left (section 2).

**A.10 "Harder on R and R0" was no rule that two makers follow alike (wording): changed.**
"Harder" is defined once, in the head, with its second sentence.

**A.11 Nothing said which arms get seeds 3 and 4 (wording): changed.** Section 4, point 4.

**A.12 The definition of a read of a test eye was narrower than amendment A14 (wording):
changed.** Section 7 names the processes that may open a file of a test eye. Added to the
reader's sentence: the freeze, which takes digests, and the second scorer's run, which belongs
to steps 9 and 11.

**A.13 Three numbers of addendum 1 did not hold on made volumes, and the draft repeated one
(wording): changed.** The errata are in 6.1, with the smaller room of C1 that the reader of the
code found later; 6.4 has 1.328.

**A.14 Sentences were missing because they were decided after the draft (wording): added.** A
scan with r = 0 and the gate's two scans (8.4); the scans without tails, the control in every
scan and what follows if it passes, a check that reads no pair, C4 without a least number
(8.5, 6.1); the share of signal that is printed (8.6); the order (8.7); how the changes of
scores are built (8.8); the maker's digest in every cached volume (1.7).

**A.15 The reason for K2 without the largest vessel named one of two kinds of pixel (wording):
changed.** 1.5 names both, with the counts of the six eyes.

**A.16 The terms, and loose ends (wording): changed.** (a) The citation of the raw research
volume stands in "Words". (b) 6.3 says that the counts were made on version 2's forms and
again on addendum 1's. (c) Section 3 says which percentage x is. (d) Step 11 and the second
freeze are commands of the queue (section 4, point 6). (e) The lines about the draft are gone.
(f) Reasons that `harness/DEPARTURES.md` holds are named by their point. The text is about
twice as long as the draft all the same: amendments A17 to A20 brought rules that the draft
did not have, and section 8, the list of code in section 9 and this appendix were added.

What the reader checked of addendum 1 and found in order: C1 in its new form fails the stack as
built in eyes 6001 to 6006 and passes its worst corner; C3 (ii) fails the stack as built; the
three mends keep the identity of B.5 to the last bit; C2 (c) at the corner r = 0.9, p = 1.75
lies inside its 10 % on eyes 6002 to 6005.

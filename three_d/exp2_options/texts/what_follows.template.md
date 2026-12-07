# What the fixed texts of experiment 3D-1 say follows

Written [[v:now]] UTC (the clock was read in the step that wrote this file).

**What this is.** Experiment 3D-1 ended with the word "not decided: not trained out" in every
row of its rule. This text reads that rule to the letter and answers five questions: what
follows from the word; what is never done, and what may be done again; what the texts hold
about a later stage; which limits of 3D-1 the texts name themselves; and how the guard "trained
out" is written. It is for those who design options for a second experiment. It proposes no
option and fixes nothing.

**In three sentences.** [[v:three]]

**The five things a designer must know.**

[[v:five]]

**What was read.** Whole: the protocol, version 2; addendum 1; addendum 2; the coordinator's
amendments A1 to A27; the list of what was not as planned (25 items); the plan for three
dimensions; the written format of the reading and its list of silences (50 places). In part:
the harness's departures (the points on training and on step 11); the gate's result file (its
steps 7, 8 and 8b); the specification of the truth volume (its head and its section 10). Of the frozen records: `trained_out.json`; the reading as the fixed program wrote
it (`makings/making_1.json`: a script printed its words, steps, guard words and sentence names
and nothing else); what the fixed printer printed (the whole file was read; only its words are
used here); two lines of `queue.log`; the names of the run folders. The three fixed texts have the
SHA-256 that their digest files name (computed again for this text). Nothing closed was opened.
**No score of a test eye is used in this text.** The losses of section 0 and section 5 are
losses on training windows; the guard reads nothing else.

**How to read it.** Words between « and » are quoted exactly from the file and the section
named after them, or, where a few words are taken up again inside a sentence, from the passage
quoted just before. A quoted passage may run over several lines of its file; line breaks, and
the '>' marks of a quoted block in the addenda, are left out. Every passage was searched for in
its file by a script when this text was written: [[v:passages]] passages in the list, all
found (`quotes_checked.json` has each with its file and section), and then every one of the
[[v:spans]] stretches between « and » in this text once more, in the files. In the short
forms (the three sentences, the five things, sections 6 and 7) words of a text stand in single
quotes; those were searched for in the files as well. Four marks tell kinds of sentence apart. *The text*: what a fixed text says. *The record*: a number or a word
of a file, with its key. *My reading*: what I conclude from the quoted words; another reader
may conclude otherwise. *Silent*: the texts say nothing.

**Words.** *Arm*: one kind of training, a network taught on one kind of data (R, H, N, Z, X,
R0, 2D-V, 2D-P). *Seed*: one training of an arm with random numbers of its own. *Twin*: seed 0
of an arm trained once more with twice the steps. *Row*: one reading of the rule (S1, S2, S2x,
S3, S4, S4-K, S5). *Guard*: a condition that a row must meet before it is given a word.
*Held family*: the depth physics that only the test uses. *Tail*: the copy that a vessel's
signal leaves below it. *The rules*: seven methods without learning that a network is held
against. *Stage S*: the simulated part, which ran. *Stage R*: the part on real volumes, which
did not.

| short name | file, from the folder `three_d` of the run's scratch space |
|---|---|
[[v:sources]]

The frozen records lie under `three_d/exp1/harness/runs`, the gate's files under
`three_d/exp1/gate`. This text and its files lie under `three_d/exp2_options/texts`; the same
result as one JSON file is `three_d/exp2_options/texts.json`.

---

## 0. The state that the texts are read against

*The record* (`harness/runs/makings/making_1.json`; for each row the keys `word`,
`read_at_steps`, `trained_out`, `seeds_3_and_4`). The fixed printer printed the same words
(`report_printed_0248.txt`, for example [[i:pr_s1]]).

[[table:rows]]

*The record* (`harness/runs/trained_out.json`; keys `at_2000.<arm>` and `at_4000.<arm>` with
`loss_at_2000`, `loss_at_4000`, `loss_at_8000`, `ratio`, `word`; `line` is [[v:line]];
written [[v:trained_out_written]]). A ratio is the loss of the run with twice the steps over
the loss of the run with half of them. An arm is trained out when the ratio is not below the
line.

[[table:trained_out]]

*The record* (the names of the folders in `harness/runs`). [[v:runs_all]] trainings stand:
[[v:runs_2000]] with 2,000 steps (eight arms, three seeds), [[v:runs_4000]] with 4,000 (the
eight twins, and seeds 1 and 2 of R, H, N, Z, X and 2D-V) and [[v:runs_8000]] with 8,000 (the
twins of R, H, N, Z, X and 2D-V).

What the two tables say together. Arm R is an arm of every row
([[is:a2_4_4_arms]]; S2x reads R and X). R is "not trained out" at 2,000 and at 4,000 steps. So
every row has the guard's word. H is "not trained out" at 4,000 steps as well; it is an arm of
S1 and S2. R0 and 2D-P were trained out at 2,000 steps and were not trained again.

---

## 1. What follows from the word "not decided: not trained out"

### 1.1 Where the word comes from

*The text.*

[[q:p_42_why]]

[[q:p_42_twin]]

[[q:p_42_line]]

[[q:p_42_not]]

[[q:p_5_guard1]]

[[q:p_6_7b]]

The format of the reading, which was fixed by digest before a test eye was read, says the same
of the arms that are trained again and of the word: [[is:f_14_again]];
[[is:f_25_guard]]

Whose twin of 8,000 steps judges a row was a silence of the protocol. The reading settled it
the harder way, for every arm of the row that was trained again: [[is:s_24]] That is why H can
take S1 and S2 at 4,000 steps though it was trained out at 2,000.

*My reading.* The word is the last rung of a ladder that was fixed before any training: 2,000
steps; where an arm is not trained out, 4,000 steps on three seeds, «once», with a twin of 8,000
steps as the judge; and where 4,000 was not enough, the word. The texts have no rung after it.

### 1.2 The column "what follows", row by row

The table of section 5 of the protocol has a column "what follows". Addendum 1 gave the rows
S3, S4-K (its half on depth) and S5 new tests and left that column as it was:
[[is:a1_a9_follows]]; [[is:a1_a10_follows]] Addendum 2 does not change it.

**S1** (the truth against the rules).

[[q:p_5_S1_follows]]

**S2** (the physics).

[[q:p_5_S2_follows]]

**S2x** (one fixed physics). It has no pass and no fail.

[[q:p_5_S2x_follows]]

**S3** (the shortcut).

[[q:p_5_S3_follows]]

**S4** (the eye model).

[[q:p_5_S4_follows]]

**S4-K** (wiring, and depth).

[[q:p_5_S4K_follows]]

**S5** (picture against volume).

[[q:p_5_S5_follows]]

*The text, read to the letter.* In every row the column speaks of three states: pass, fail and
not decided (S2x: counts, within). **It has no line for "not decided: not trained out".** Three
lines hold whatever the word of the row is: «The stack as built is not written in any case»
(S3), «Arm N stays in stage R either way» (S4), and the sentences that every statement about a
row must carry (S1: the rules' numbers were set in the held family; S4-K: "on about 32 vessels
of two eyes").

### 1.3 Is the guard's word the "not decided" of that column?

*The text* gives grounds for both answers.

For yes. Section 4.2 calls it «the word of the reading», and it begins with the words "not
decided". Section 5 has: [[is:p_5_not_decided]]

For no. The guard says: «no word from arms that were not». Of the sister word of the same guard
the protocol says: [[is:p_6_no_twin]] And section 5 has: [[is:p_5_earned]]

*The coordinator's amendment A26*, written while the queue trained and before any score
existed, decides it for the reading:

[[q:c_a26_14]]

[[q:c_a26_18]]

*The format of the reading* (amended by A26, fixed by digest before the test eyes were read)
lists the guard's word as a word of its own beside `pass`, `fail` and `not decided` (its 2.10),
and says:

[[q:f_29_guard]]

The list of silences of the reading has the same choice with its reason: [[is:s_29]]

*The record* (`makings/making_1.json`, key `sentences` of each row). The sentences that the
format ties to "not decided" are `S1.not_decided.has_not_failed`, `S2.not_decided.as_fail` and
`S5.not_decided.R1_is_read_as_it_falls`. None of them is carried by a row of 3D-1:

[[table:sentences]]

*My reading.* The three fixed texts do not settle the question in so many words. The
coordinator's amendment and the format that was fixed with it do: a row under the guard has
no word of the reading, and nothing that the column ties to "pass", "fail" or "not decided" is
said of it. The amendments show why that is the careful answer. Of a like case (a row that
cannot be read) A26 says: [[is:c_a26_19a]] and the list of silences: [[is:s_27]] The same
holds here: a "not decided" that comes from arms that were not trained out was not earned by
a test either.

### 1.4 Row by row: what holds today

| row | what the column offers | what holds today |
|---|---|---|
| S1 | pass: a signal volume may be written, with S2 and the checks. Fail: none is written. Not decided: S1 has not failed, a signal volume may still be written if S2 passes | Neither a pass nor a fail was given. The sentence "S1 has not failed" is not said by the fixed reading (1.3). The truth is written in any case |
| S2 | pass: a volume with random physics may be written. Fail, and not decided "as fail": no volume with one fixed physics; the signal volume waits for measurements | No pass. Whether "as fail" applies hangs on 1.3. Either way S2 has not passed |
| S2x | a sentence in the report where R less X counts or lies within 0.02 | Neither sentence is said |
| S3 | pass: the objection to the stack as built holds. Fail: the claim of a shortcut is withdrawn | Neither. The stack as built is not written in any case |
| S4 | pass: the eye model helps to find lumen. Fail: it is not needed | Neither. Arm N stays in stage R. The word "anatomy" may not be used whatever the scores are (section 4, limit 11) |
| S4-K | decides how R1 on arteries and veins may be read | Not decided by stage S. *Silent* on how R1 is then read |
| S5 | pass: R1 on that label is a test of gain. Fail: projections can only show that depth does no harm. Not decided: R1 is read as it falls | Neither. The sentence "R1 is read as it falls" belongs to "not decided" and is not carried under the guard |

### 1.5 What may be written into the package, and after which word

Several places speak. In the protocol: the default sentence of section 5, point 8 of section
9, and the table (1.2). In the plan that the protocol follows: its decision 3, its step 9 and
its paragraph on what would refute. *The text:*

[[q:p_5_defaults]]

[[q:plan_dec3]]

[[q:plan_step9]]

[[q:p_9_8]]

[[q:plan_refute_sim]]

and the lines of S1, S2 and S3 in 1.2. The owner's answers: the last word of the texts on them
is of 00:34 UTC on 5 December 2026: [[is:c_head_defaults]] *Not known*: whether the owner has
answered one of the ten questions since. No later entry of the amendments says so.

**The truth volume.** *The text.* It hangs on no word: «the truth is written now», and even
after a fail of S1 «no signal volume is written; the truth still is». *Holds today:* yes. What
stands before it is building, not a word (the plan's steps 3 and 6).

**The stack as built.** *The text.* Never: «the stack as built never» (the defaults);
[[is:p_26_as_built]]; «The stack as built is not written in any case: the checks of 2.7 are
properties of the data.» *Holds today:* it is not written, whatever the words are. A fail of S3
would only have withdrawn a claim about what a network learns from it.

**A signal volume.** Three conditions stand in the texts, in three places.

1. The checks of 2.7 pass. *The record:* the gate on the whole cache says [[i:gr_8]] and
   [[i:gr_8b]] (`gate/report.md`); in `gate/gate.json`, under `steps` -> `8 C1 to C5 on eye
   6006`, `fixed_random_held_pass_C1_to_C4` is true and `as_built_fails_in_every_scan` is true
   for C1, C2, C3 and C4. *My reading:* this holds for the scratch volume maker of 3D-1 and its
   volumes. The plan asks the checks again of the package's own code: [[is:plan_step9_done]]
2. Stage S has not failed S1 (the default sentence; the plan's decision 3 and step 9).
   *To the letter this holds:* "fail" is a word that S1 can have, and S1 does not have it.
   *But:* no word was given from arms that were not trained out; the fixed reading does not
   carry "S1 has not failed" under the guard (1.3); and the amendments ask that this sentence
   be borne out by scores ([[i:c_a26_19a]]). *My reading:* the letter of the default holds, its
   sense does not. S1 was not put to the test. Nobody can say that it did not fail a test.
3. S2 passes (the table, row S1, in its line for a pass and in its line for "not decided":
   «if S2 passes and the checks of 2.7 hold»; «if S2 passes and the checks hold»).
   *This does not hold:* S2 has no pass. If the guard's word counts as the table's "not
   decided", row S2 adds: «Not decided: as fail», and so «no volume with one fixed physics may
   be written, and the signal volume waits for measurements (step 8 of the plan)».

*My reading.* By the table no signal volume follows from 3D-1, however 1.3 is answered: S2 has
not passed. The default sentence, read alone, would allow one. The two places of section 5
differ, and the table is the stricter and the more detailed one. *Silent:* which of the two
holds for a product where they differ. The tie rule of addendum 2 takes the harder reading, and
it speaks of the words of the reading, not of products: [[is:a2_head_tie]]
[[is:a2_head_harder]]

If a signal volume were written all the same, after a plain "not decided" of S1, the text
binds its README: «its README then says that stage S did not show that it teaches more than a
rule».

Two more things stand before a signal volume in the package, apart from every word. The plan's
step 9 also depends on its steps 6 and 8. Step 6 is the truth in the data set, which is in
work (by the brief of this run: built on a side branch of the package, not merged). Step 8 is
the measurement of the forms of depth: [[is:plan_step8_done]] Addendum 1 holds
its ranges against such a measurement, on one raw volume of a research system, and says what
it does not give: [[is:a1_b1_not_measured]] *Silent:* whether that measurement is the one that
«the signal volume waits for».

**A volume with one fixed physics.** *The text.* Only a pass of S2 allows «a volume with random
physics»; a fail of S2 forbids «one fixed physics». S2 has not passed. Nothing in the texts
allows a volume with one fixed physics today.

### 1.6 As a whole

- *The report.* Under the guard it gives numbers and no word: «the report gives both sets of
  numbers» (4.2: the runs of 2,000 and of 4,000 steps); [[i:c_a26_18]]. Beside them stands what
  the rule could have seen: [[is:p_5_no_worth]]
- *No second try.* [[is:f_25_called]] The list of silences gives the reason:
  [[is:s_11e]] *The record:* [[is:d_25_no_call]]
- *The refutation in simulation.* [[is:p_74_sim]] S1 did not fail. To the letter the owner's
  expectation is «not refuted; it is not proven». *My reading:* it was not tested. The texts'
  own word for the most a result can be: [[is:p_1_pass]]
- *Stage R.* Section 3 below.
- *Silent.* The texts have no sentence for the case that every row ends under the guard. They
  do not say that the experiment is void, that it may be run again, or that anything is trained
  further. They say what the word is, and that the numbers are printed.

### 1.7 Addendum 1 on R0 and on stage R; addendum 2; the amendments

**Addendum 1 on R0.** R0 is R without tails in half of its scans. It is trained in stage S for
stage R alone:

[[q:a1_a12_r0_arm]]

[[q:a1_a12_r0_trained]]

*The record:* R0 is "trained out" at 2,000 steps (ratio 0.9564, `trained_out.json`,
`at_2000.R0`). So its three seeds of 2,000 steps are its frozen weights, and the clause
«nothing is read from R0» does not act.

**Addendum 1 on stage R with arm R.** Which arm stage R reads is decided on arrival of the
real volumes, by whether they hold tails:

[[q:a1_a12_there]]

[[q:a1_a12_removed]]

[[q:a1_a12_unclear]]

[[q:a1_a12_gain]]

[[q:a1_a12_r3_start]]

*Silent:* what stage R does where arm R is not trained out. The texts foresee it for R0 only.
What they hold for R is this: R0 is held to the guard «like every arm»; guard (1) stands «for
every reading»; and section 7.3 calls R1, R2 and R3 «The readings» and gives them the tests of
section 5: [[is:p_73_tests]] Section 3.3 below says what that leaves.

**Addendum 2.** It says nothing on what follows from the word. It fixes how the guard's loss is
computed ([[is:a2_16]]) and which arms a row has (section 0), and it lets the word be seen
while the queue trains: [[is:a2_4_5_seen]] Of stage R: [[is:a2_10_stageR]]

**The amendments.** A10 is the reason for the guard (section 5 below). A26, point 14 and point
18: a row under the guard holds no word of the reading (1.3). A26, points 9 and 20 (a): how a
comparison with 2D-P is read where 2D-P is not trained out; 2D-P was trained out, so they do
not act. A26, point 13: a row whose arm lost its seeds 1 and 2 to a cut is "not decided"
whatever runs stand; no cut was in force. A27: a mend of the second try (seeds 3 and 4) was
fixed by digest and was not put in place, because no row called. No amendment says what follows
from the guard's word for a product, for stage R or for a later experiment.

### 1.8 Where the texts are silent, for this point

1. What follows from "not decided: not trained out" in the column "what follows": no line.
2. Which of the two places of section 5 holds for a signal volume where they differ (the
   default sentence; the table with «if S2 passes»).
3. Whether the measurement on the one raw research volume is the one that «the signal volume
   waits for».
4. How R1 on arteries and veins is read where S4-K decided nothing.
5. What stage R reads, and whether it may give a word, where arm R is not trained out.
6. What follows where every row of the rule ends under the guard.

---

## 2. What is never done, and what may be done again

### 2.1 Never done

*The text*, each in its own words:

- The fixed texts do not change. [[is:p_head_fixed]] [[is:p_6_addendum]]
- No margin and no test moves. «No margin is moved after a score is seen. No third round.»
  [[is:p_a11]]
- Nothing is changed once scores are printed. [[is:a2_4_5_open]]
- The reading is not mended in silence. [[is:a2_4_3]] The reason: [[is:a2_4_reason]]
- No weights are chosen. [[is:p_42_last_weights]]
- No test eye chooses anything, and no trial reads one. [[is:p_44_no_test_eye]]
  [[is:a2_7_once]] [[is:c_a22_5]]
- No arm gets less than another. [[is:p_6_never_done]] [[is:p_6_never_cut]]
- No cut after the test eyes are begun. [[is:a1_a15_4]]
- Nothing is drawn again because a number fell badly. [[is:a1_b6_drawn]] [[is:a2_3_field]]
  [[is:a2_83_fitted]]
- No form changes after the gate. [[is:p_26_no_form]] [[is:a2_3_nothing_after]]
- No training is repeated. [[is:a2_2_norepeat]] (section 2 of addendum 2, on what follows when
  the two scorers disagree).
- The stack as built is never written (1.5).
- Real data never enters the simulation. [[is:p_7_octa]] [[is:p_75_none]]
- No weights are trained after real files were read. Addendum 1 turned down a cheaper way for
  this reason: [[is:a1_a12_cheaper]]

### 2.2 More steps

*The text.* The steps of an arm are doubled once for the reading: «both of its arms are trained
with 4,000 steps on three seeds, once». The twin of 8,000 steps is a judge and not a rung:
«A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word
of the reading is "not decided: not trained out"». *The record:* this ran as written (section
0). *Silent:* nothing in the texts speaks of 8,000 steps on three seeds, of training an arm on
from its saved weights, or of any step count above 8,000.

*My reading.* For 3D-1 itself more steps are closed. A third rung would be a rule that the
texts do not have, made after scores were seen. The texts say twice, of other things, what
they hold of such a rule: [[is:p_9_16]] [[is:a2_2_reason]] The weights are frozen, and the
rule takes a run as it was trained: [[i:p_42_last_weights]]

### 2.3 More seeds

*The text.* [[is:p_5_seeds34]] [[is:a1_a15_3]] Under the guard no seeds are called (1.6).
*My reading.* For 3D-1 more seeds are closed too: a second try belongs to a plain "not
decided" with a wide spread, is made once, and no row called it.

### 2.4 The test eyes a second time

*The text.* [[is:p_21_test]] [[is:p_6_step9]] [[is:a2_4_6]] And where the two scorers disagree
at the freeze: [[is:a2_2_second_time]]

*Silent:* the texts speak of the runs of 3D-1. They say nothing on whether a later experiment
may read eyes 6007 and 6008. *The record:* their scores were printed on 6 December
(`report_printed_0248.txt`). *My reading:* by the texts' own reason they cannot be a test
again. A rule that is written by people who have seen scores on those eyes is, in the texts'
words, «fitted to them». The brief of this run rules the same: the two eyes are spent. One
more thing was seen before: [[is:a1_a17]]

### 2.5 A change of the rule after scores were seen

*The text.* Never, for 3D-1: [[is:p_6_addendum]] «No margin is moved after a score is seen.»
[[is:a2_4_5_open]] *My reading.* Every change to the guard, the margins, the arms or the
scores is therefore a matter for a new protocol with eyes that nobody has scored. The texts do
not forbid a new protocol. They do not name one either (3.4).

### 2.6 What the texts do let be done again

All of it lies before a test eye is read, or is a job that left no record:

- A job without its record: «A job of step 9 that ended without its record is run again from
  its start; that is one read.»
- Thresholds after a faulty score: [[is:a2_2_again]]
- The cache after a late addendum: [[is:a2_87_again]]
- The 4,000 steps on three seeds, and seeds 3 and 4: each «once» (2.2, 2.3).

---

## 3. What the texts hold about a later stage

### 3.1 Stage R as the texts fix it

*The text.* [[is:p_head_both]] [[is:p_7_nobody]] [[is:p_7_start]] The plan makes it wait for
the owner: step 10 [[i:plan_step10]] (step 1 is the owner's request for OCTA-500; step 5 is
stage S), and [[is:plan_dec1]] What stage R can show at the most: [[is:p_1_no_result]]
[[is:p_1_one_reading]] What was tried of it: [[is:a1_f_stageR]]

### 3.2 What stage R takes over from stage S

| what | the text |
|---|---|
| the weights | [[is:p_6_frozen]] R3 starts from them: [[is:p_73_r3_starts]] [[is:p_73_r3_init]] |
| the thresholds | [[is:p_72_thresholds]] [[is:p_73_r1large]] The score for arteries and veins needs none |
| the rules | [[is:p_73_r2_rules]] [[is:a1_a15_5]] |
| the bounds of its gates | from the truth of the simulated eyes, for example [[is:p_73_gate_i]] |
| the arms | R or R0 by entry 6 of 7.5 (1.7); N: «Arm N stays in stage R either way»; 2D-V and 2D-P as references: [[is:p_73_gain]] |
| the tests, the margins, the guards | [[is:p_73_tests]] [[is:p_5_guard1]] |
| the words about N | [[is:a2_3_names]] |
| the split of the real eyes | [[is:a1_72]] [[is:p_72_once]] |
| how R1 may be read | from S4-K and S5 (1.2): not decided by stage S |

So stage R takes over from stage S: every frozen weight and threshold, the share of voxels
that rules 1 and 4 mark on eye 6006, the tests with their margins and guards, and the words
that the gate fixed for arm N. It reads no simulated eye again.

### 3.3 What stage R could still read, with arm R not trained out

*The record.* R: not trained out at 2,000 and at 4,000 steps. R0: trained out at 2,000. N: not
trained out at 2,000, trained out at 4,000. 2D-V and 2D-P: trained out at 2,000.

*My reading*, step by step from the words quoted in 1.7 (the texts do not draw this
conclusion themselves):

- Tails are there: R1, R2 and R3 read R. Guard (1) gives no word from R. No refutation and no
  gain could be said.
- Tails are removed: the refutations (a), (b1) and (c) and the sentence (b2) are read on R0,
  which is trained out. They could be read. A gain could not: [[is:a1_a12_real_gain]]
- Tails are unclear: a refutation (a) or (c), and a gain, need R and R0 both, so neither could
  be said. R3 starts from R0, and the refutation (b1) is read on those starts.
- *Silent:* which weights of R and of N (2,000 or 4,000 steps) stage R reads, and whether N,
  which is trained out at 4,000 steps only, may be read at 2,000. For R0 alone the text names
  the weights.
- *Silent:* whether stage R is still to be run after such a stage S. No text withdraws it.

So a stage R on the weights of 3D-1 could at the most refute, and only where it reads R0. The
one reading that the texts call able to show a gain, R1 on arteries and veins, could not be
given the word "a gain" from these weights.

### 3.4 A second experiment

*Silent.* No fixed text and no amendment names a second experiment, a successor, or a way to
take 3D-1 up again (searched for: "second experiment", "successor", "later experiment", "train
further", "more steps"). The only later things that the texts know are stage R and the plan's
later pieces: [[is:plan_order]]

*My reading:* what of 3D-1 stands for anybody who builds on it, by the texts' own rules.

- The words of 3D-1 stay as they are. Nothing can be added to them (section 2).
- The frozen files stay as they are: weights, answers, thresholds, scores, the reading.
- Thresholds and the numbers of the rules were set on eye 6006 for the arms and the families
  of 3D-1. A later experiment with other volumes sets its own; the texts give it no licence to
  carry them over, and none is needed.
- The split of the eyes: [[i:p_21_train]] [[i:p_21_threshold]] [[i:p_21_test]] (protocol,
  2.1). The two test eyes were read. Eye 6006 was read many times, by design: every threshold,
  every number of a rule, the checks of the gate.
- The definitions of the scores (the class, the bound of U, the runs of K, gate (i)) were set
  by people who knew the counts of the truth of all eight eyes (2.4), and the list of what was
  not as planned has: [[is:d_13]] A later experiment that keeps the definitions should say so;
  one that takes new test eyes is free of that.
- The tube fields 7001 to 7006 are used numbers as well, and so are the seeds of the scans:
  [[is:p_28_seed]] [[is:p_23_seed]]
- What the rule can see at a given spread is in the protocol and holds for any experiment
  with the same tests: [[is:p_5_power]] [[is:p_5_two_more]]

---

## 4. The limits that the texts name themselves, and what lifting each would take

"What lifting would take" is my judgement in every line. It names the limit's other side. It
is no proposal: the options are another text's.

| # | limit | the text | what lifting would take |
|---|---|---|---|
| 1 | Two test eyes, twelve test volumes, about 32 vessels for K | [[is:p_1_K]] [[is:p_36_mean]] [[is:p_a4]] | More test eyes, so that a score of artery against vein rests on more vessels than one vessel can turn |
| 2 | The largest vessel | [[is:p_35_runs]] [[is:p_5_guard2]] | The guard stays needed as long as one run holds a large share of a kind. More eyes lower that share |
| 3 | The truth of the test eyes was seen when the scores were defined | [[is:a1_a17]] | Test eyes that are grown after the definitions are fixed |
| 4 | The eyes are prototypes | [[is:p_head_limits]] [[is:c_a2]] [[is:p_37_through]] [[is:p_37_nfl]] [[is:p_37_nothing_mended]] [[is:plan_port]] | Eyes of the package once its capillary beds are merged, with their own count of the faults of depth. What those eyes give is not known |
| 5 | The depth physics is assumed, in training and in test | [[is:p_1_assumed]] [[is:p_1_sim]] [[is:p_26_all]] [[is:p_26_shared]] | Measurements on a clinical device, or real volumes as a test (stage R). Inside simulation it cannot be lifted, only varied |
| 6 | The one measurement is of a research system | [[is:a1_head_device]] [[is:a1_b1_not_measured]] [[is:a1_f_ranges]] [[is:a1_f_clinical]] | More volumes, another eye, a clinical device |
| 7 | The random family leans away from what was measured, and its hardest corner is untried | [[is:a1_b3_corner]] [[is:a1_b3_chances]] [[is:a1_f_corner]] [[is:a1_b4_hard]] | A choice of chances before a new gate; addendum 1 names it and says it costs no hours |
| 8 | The held family is nearer to the random one than in version 2 | [[is:a1_b7_easier]] [[is:a1_b7_way]] | A held family with one more form that the random one never draws; addendum 1 names one and did not build it |
| 9 | The 2D references see more A-scans a step, and one is tested in its own physics | [[is:a1_a10_point]] [[is:a1_a10_45]] [[is:a1_a10_not_taken]] [[is:a2_13_unknown]] | A 2D training with the 3D arm's A-scans a step, which nobody has tried |
| 10 | The tube fields differ from the eyes in everything at once | [[is:p_28_without]] [[is:p_a5]] [[is:a2_82_part]] | Arms that take away one thing at a time |
| 11 | The tube fields are not matched, so the word "anatomy" may not be used | [[is:c_a10_matched]] [[is:p_28_anatomy]] [[is:a2_3_matched]] [[is:a2_3_no_field]] [[is:a2_3_probably]] [[is:c_start_gate7]] [[is:a2_3_pass_reads]] | Tube fields whose rule matches the class voxels, fixed before a field is drawn. The rule of 3D-1 matched length: [[is:p_28_groups]] |
| 12 | The tubes are short | [[is:a2_11_clip]] [[is:a2_11_short]] | Another rule for the length of a tube, fixed before a count is seen |
| 13 | The rules are favoured | [[is:p_42_favours]] | It is a choice that makes a pass of S1 harder. It can be kept |
| 14 | The margins come from 2D, and the test asks twice the spread | [[is:p_5_spread]] [[is:plan_spread]] [[is:p_5_two_more]] [[is:p_11_untried]] | The spread of a 3D training is in the records of 3D-1 now, as pilot information. Margins and the number of seeds can be set against it before a new rule is fixed |
| 15 | The guard was untried | section 5 | section 5 |
| 16 | Nothing of 3D-1 can be shown | [[is:p_head_notice]] [[is:c_a3]] | A preset that is not under the notice |
| 17 | No motion, a flat top, sixteen samples | [[is:p_23_motion]] [[is:p_22_flat]] [[is:p_73_grid]] | These are limits of the model and of the disk bound of that day (0.5 GB, later 1.0 GB) |
| 18 | The scores read a thin class under a fat signal | [[is:p_34_U]] [[is:p_33_fatter]] | A matter of definition. Arm H was there to say what can be learned at all |

*The record for limit 11* (`gate/gate.json`, `steps` -> `7 tube fields beside the training
eyes`):

[[table:gate7]]

---

## 5. The guard "trained out" as it is written

### 5.1 What it reads

*The text.* [[is:p_42_line]] [[is:a2_16]] The seeds and the generators: [[is:p_42_seeds]]
[[is:p_126_gen]] The schedule that is stretched: [[is:p_42_schedule]] *As built:*
[[is:hd_26]]

So the guard holds one number against another: the loss of seed 0 after 2,000 steps, and the
loss of its twin after 4,000, both on the same 64 windows of training volumes. At the second
rung it holds the twin of 4,000 steps against a twin of 8,000 in the same way. A twin is a
whole new run, with the same seed, a longer schedule and training windows of its own. It is
not seed 0 trained on. The guard reads no score, no threshold eye and no test eye.

### 5.2 When it was fixed, and why

*The text.* The guard came with amendment A10. [[is:p_a9_time]] It entered the protocol with
version 2: [[is:p_head_time]] [[is:p_head_nothing]] So it was fixed before any training. The
first reader was reading version 1 when A10 was written. Version 1 had no such guard: its kept
file (`protocol/protocol_before_the_reader.md`) holds neither "trained out" nor "twin". The
finding behind it:

[[q:c_a10_head]]

[[q:c_a10_every]]

[[q:c_a10_rule]]

The protocol took it up: [[is:p_9_27]] [[is:p_a9_2]] The first reader had proposed another
line, on a score of the threshold field. It was not taken, because A10 asks for the training
side: [[is:a1_a11]]

A10 names its source: [[i:c_a10_source]]. That file lies in a folder that is closed to this
run. It was not opened.

### 5.3 What the texts say they did not know

[[q:p_11_untried]]

*Silent:* where the number 0.95 comes from. No text gives a reason or a measurement for it.
The same number stands in R3 (5.5).

### 5.4 Did the texts foresee an arm that is not trained out at 4,000 steps either?

Yes, as a case. *The text:* «A twin with 8,000 steps of seed 0 then says whether 4,000 was
enough; if it was not, the word of the reading is "not decided: not trained out".» For R0:
«If 4,000 steps were not enough either, nothing is read from R0». The cost was foreseen as
well, in hours alone on the machine: [[is:p_8_cost]] [[is:a1_d_r0]] Addendum 2 says of all
such hours: [[is:a2_5_hours]]

What they ask then: the word, and both sets of numbers in the report. Nothing else.

What they did not foresee. *My reading:* the texts treat the case arm by arm and row by row.
They name R the main arm ([[i:p_41_R]]) and H the ceiling ([[i:p_41_H]]), put R into every
row, and never cut either: [[is:p_6_cut_first]] [[is:p_6_never_cut]] They do not say what
follows where the main arm itself misses the line at both rungs, so that no row has a word.

### 5.5 The same line a second time, with another end

*The text.* In stage R the same line sets the steps of the few-label test:

[[q:p_73_r3_steps]]

[[q:p_73_r3_so]]

*My reading.* The two uses end differently. In stage S an arm that misses the line at the last
rung is given no word. In R3 the steps stop at a cap («4,000 is the most») and the arm is read
all the same. The texts do not say why. A designer has both forms before them in the fixed
texts.

### 5.6 What the record shows of the guard itself

These are losses on training windows, the only thing the guard reads. They are no scores, and
they say nothing about which arm is better.

[[table:moves]]

*The record.* R has the same ratio at both doublings, 0.9474, which is 0.0026 below the line.
H is trained out at 2,000 steps and not at 4,000. N, Z and X are the other way round. 2D-V
passes at both rungs, and 2D-P and R0 at their one rung (section 0). The ratio of one arm
moves by up to 0.026 from one doubling to the next (X).

*My reading* (judgement, from six arms and one seed each):

- The guard reads one seed and one twin. A twin has other windows and another schedule, so a
  ratio carries the spread between two trainings. The texts give the line no allowance for
  that spread. Four of six arms changed their word from one rung to the next, in both
  directions, and each of the four lies within 0.006 of the line at one of its two rungs (the
  last column).
- For R the loss fell by the same share at each doubling. The record does not say at how many
  steps R would meet the line. *Not known.*
- The line asks the training loss to stop falling. Whether the scores still move is another
  question. The guard does not read it, by A10's own choice.

### 5.7 What the texts leave to whoever writes a guard again

Questions, not proposals. Each is a place where 3D-1's text was silent or untried.

1. What follows at the last rung: no word (stage S), or the arm is read all the same (R3).
2. What allowance the line has for the spread of one training against another.
3. Whether the longer run is a new run with a stretched schedule, or the same run trained on.
4. Whether the guard is asked of an arm once for all rows, as now, so that one arm can take
   every row.
5. Where the number of the line comes from.

---

## 6. For the coordinator

[[v:coordinator]]

## 7. Not known

[[v:not_known]]

## 8. Refused by a safeguard

[[v:refused]]

## 9. Not done

No training, scoring or evaluation was run. No file of a test eye, no file of answers and no
closed folder was opened. `scores.json`, `scores_second.json`, `freeze.json` and the logs of
the runs were not opened for this text. `making_1.json` was loaded by a script that printed
only the keys named in section 0 and `sentences`; no difference and no score of it was looked
at. The file that the fixed printer printed holds the scores of every run on the test eyes; it
was read whole, and none of its scores is used or told here. Of `queue.log` the two lines on
the word "trained out" and a count of its lines were looked at. The harness's code was not read line by line: how the guard is
built is taken from the protocol, from addendum 2 and from point 26 of the harness's
departures; of `train.py` and `run_queue.py` only the lines that set the seeds of a run and
that form the word were looked at. The readers' reports in `protocol/addendum_work` and
`protocol/attack` were not opened; what they found is quoted from the fixed texts. Of version
1 of the protocol only two words were searched for. The specification of the truth volume was
read at its head and in its section 10 only. The volume maker's README and departures, the
two worktrees of the package and the scouts' file were not read: this text is about the fixed
texts.

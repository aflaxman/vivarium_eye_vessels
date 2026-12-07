# What the fixed texts of experiment 3D-1 say follows

Written 2026-12-06 03:34 UTC (the clock was read in the step that wrote this file).

**What this is.** Experiment 3D-1 ended with the word "not decided: not trained out" in every
row of its rule. This text reads that rule to the letter and answers five questions: what
follows from the word; what is never done, and what may be done again; what the texts hold
about a later stage; which limits of 3D-1 the texts name themselves; and how the guard "trained
out" is written. It is for those who design options for a second experiment. It proposes no
option and fixes nothing.

**In three sentences.** The fixed texts of 3D-1 give the word 'not decided: not trained out' no consequence of its own: their column 'what follows' speaks of a pass, a fail and a plain 'not decided' only, and the reading that was fixed before the test eyes were read gives a row under the guard no word of the reading. So the truth volume may be written whatever the words are, the stack as built never, and a signal volume does not follow from 3D-1, because the table asks that S2 passes and S2 has no pass. For 3D-1 itself more steps, more seeds, a second read of the test eyes and a change of the rule are all closed, no text names a second experiment, and the guard that took every row was untried by the protocol's own words: arm R, which every row reads, lay 0.0026 below a line of 0.95 at both doublings.

**The five things a designer must know.**

1. One arm took all seven rows. R is an arm of every row and missed the line twice: its ratio was 0.9474 from 2,000 to 4,000 steps and 0.9474 from 4,000 to 8,000, against a line of 0.95 (trained_out.json, at_2000.R.ratio and at_4000.R.ratio; losses on training windows, no scores). The texts foresaw an arm that is not trained out at 4,000 steps either (protocol, 4.2: 'if it was not, the word of the reading is "not decided: not trained out"') and ask nothing then but the word and both sets of numbers; they did not foresee it for the main arm, and say nothing for the case that no row has a word.
2. The guard was untried, and its line has no stated source. Protocol, 11: '"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not known.' It holds seed 0 against a twin that is a new run with a stretched schedule and windows of its own; four of six arms changed their word from one doubling to the next (H one way; N, Z and X the other), and one arm's ratio moved by up to 0.026 (X: 0.9443, then 0.9699; trained_out.json, at_2000.X.ratio and at_4000.X.ratio). The same line stands a second time in the texts with another end: in R3 the steps are doubled up to a cap, and at the cap the arm is read all the same ('4,000 is the most'; protocol, 7.3, R3, item 3).
3. Nothing of 3D-1 can be done again. 4,000 steps on three seeds 'once'; seeds 3 and 4 'once', and not under the guard; 'No third round'; 'No margin is moved after a score is seen'; an addendum 'never after a score was seen'; each run is read on the test eyes 'once'; 'No training is repeated'. The texts name no second experiment and no way to take 3D-1 up again, so a successor is a new protocol with test eyes that nobody has scored: eyes 6007 and 6008 were read and printed, and their truth was known when the scores were defined (addendum 1, A.17).
4. Of what may go into the package, only the signal volume hangs on 3D-1, and it does not follow from it. The truth volume: 'the truth is written now' (protocol, 5). The stack as built: never. A signal volume: the table of section 5 asks 'if S2 passes and the checks hold', and S2 has no pass; the default sentence beside the table ('stage S has not failed S1') holds to the letter, but the fixed reading does not say it of a row under the guard. A successor that is to decide about a signal volume has to earn words for S1 and for S2, and its text should have one place for the condition, not two.
5. The limits that the texts name themselves are the list of what a successor could lift: two test eyes and 'about 32 vessels' for artery against vein; eight prototype eyes that are not the package's, with flow not solved; depth physics assumed in training and in test and held against one volume of a research system; 2D references that see 4.5 times the A-scans a step; tube fields that lack wiring, pit, zone and bending layers all at once and are not matched (10.6 % and 10.8 % more class voxels: gate.json, step 7), so that the word 'anatomy' may not be used; margins taken from 2D. Stage R of 3D-1 is withdrawn by no text, but with R not trained out it could, by my reading of addendum 1 (A.12) and of guard (1), at the most refute, on arm R0, and never show a gain.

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
its file by a script when this text was written: 197 passages in the list, all
found (`quotes_checked.json` has each with its file and section), and then every one of the
249 stretches between « and » in this text once more, in the files. In the short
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
| protocol, version 2 | `three_d/exp1/protocol/protocol.md` |
| addendum 1 | `three_d/exp1/protocol/addendum_1.md` |
| addendum 2 | `three_d/exp1/protocol/addendum_2.md` |
| the coordinator's amendments | `three_d/exp1/COORDINATOR.md` |
| what was not as planned | `three_d/exp1/DISCLOSURES.md` |
| the format of the reading | `three_d/exp1/reading/records/FORMAT.md` |
| the silences of the reading | `three_d/exp1/reading/records/SILENCES.md` |
| the plan for three dimensions | `three_d/spec_truth/inputs/plan_of_the_judge.md` |
| the harness's departures | `three_d/exp1/harness/DEPARTURES.md` |
| the gate's report | `three_d/exp1/gate/report.md` |
| what the fixed printer printed | `three_d/exp1/report_printed_0248.txt` |

The frozen records lie under `three_d/exp1/harness/runs`, the gate's files under
`three_d/exp1/gate`. This text and its files lie under `three_d/exp2_options/texts`; the same
result as one JSON file is `three_d/exp2_options/texts.json`.

---

## 0. The state that the texts are read against

*The record* (`harness/runs/makings/making_1.json`; for each row the keys `word`,
`read_at_steps`, `trained_out`, `seeds_3_and_4`). The fixed printer printed the same words
(`report_printed_0248.txt`, for example «S1: not decided: not trained out»).

| row | word | read at steps | its arms: word at 2,000 / word at 4,000 | seeds 3 and 4 called |
|---|---|---|---|---|
| S1 | not decided: not trained out | 4,000 | R: not trained out / not trained out; H: trained out / not trained out | no |
| S2 | not decided: not trained out | 4,000 | H: trained out / not trained out; R: not trained out / not trained out | no |
| S2x | not decided: not trained out | 4,000 | R: not trained out / not trained out; X: not trained out / trained out | no |
| S3 | not decided: not trained out | 4,000 | R: not trained out / not trained out; Z: not trained out / trained out; X: not trained out / trained out | no |
| S4 | not decided: not trained out | 4,000 | R: not trained out / not trained out; N: not trained out / trained out | no |
| S4-K | not decided: not trained out | 4,000 | R: not trained out / not trained out; N: not trained out / trained out; 2D-V: trained out / trained out; 2D-P: trained out / no entry | no |
| S5 | not decided: not trained out | 4,000 | R: not trained out / not trained out; 2D-V: trained out / trained out; 2D-P: trained out / no entry | no |

*The record* (`harness/runs/trained_out.json`; keys `at_2000.<arm>` and `at_4000.<arm>` with
`loss_at_2000`, `loss_at_4000`, `loss_at_8000`, `ratio`, `word`; `line` is 0.95;
written 2026-12-06T01:48:27Z). A ratio is the loss of the run with twice the steps over
the loss of the run with half of them. An arm is trained out when the ratio is not below the
line.

| arm | loss at 2,000 | loss at 4,000 | ratio | word at 2,000 | loss at 8,000 | ratio | word at 4,000 |
|---|---|---|---|---|---|---|---|
| R | 0.3328 | 0.3153 | 0.9474 | not trained out | 0.2987 | 0.9474 | not trained out |
| H | 0.3601 | 0.3464 | 0.9619 | trained out | 0.3271 | 0.9442 | not trained out |
| N | 0.4092 | 0.3870 | 0.9457 | not trained out | 0.3698 | 0.9555 | trained out |
| Z | 0.3305 | 0.3113 | 0.9420 | not trained out | 0.2959 | 0.9505 | trained out |
| X | 0.3505 | 0.3310 | 0.9443 | not trained out | 0.3210 | 0.9699 | trained out |
| R0 | 0.3277 | 0.3134 | 0.9564 | trained out | no twin of 8,000 steps | - | not asked |
| 2D-V | 0.3761 | 0.3649 | 0.9702 | trained out | 0.3566 | 0.9772 | trained out |
| 2D-P | 0.2839 | 0.2757 | 0.9711 | trained out | no twin of 8,000 steps | - | not asked |

*The record* (the names of the folders in `harness/runs`). 50 trainings stand:
24 with 2,000 steps (eight arms, three seeds), 20 with 4,000 (the
eight twins, and seeds 1 and 2 of R, H, N, Z, X and 2D-V) and 6 with 8,000 (the
twins of R, H, N, Z, X and 2D-V).

What the two tables say together. Arm R is an arm of every row
(«The arms of a reading, for seeds 3 and 4, are all arms that a test of its row reads: S1: R and H; S2: H and R; S3: R, Z and X; S4: R and N; S4-K: R, N and 2D-V; S5: R and 2D-V.» (addendum 2, 4, point 4); S2x reads R and X). R is "not trained out" at 2,000 and at 4,000 steps. So
every row has the guard's word. H is "not trained out" at 4,000 steps as well; it is an arm of
S1 and S2. R0 and 2D-P were trained out at 2,000 steps and were not trained again.

---

## 1. What follows from the word "not decided: not trained out"

### 1.1 Where the word comes from

*The text.*

> «A difference between two arms after the same number of steps can be a difference in how far each has come.» (protocol, version 2, 4.2, paragraph 'Trained out')

> «So every arm from which a difference is read has a twin: seed 0 again, the same data and the same schedule stretched to 4,000 steps.» (protocol, version 2, 4.2, paragraph 'Trained out')

> «The line, fixed now, reads the training side only: the lumen loss on a fixed set of 64 windows of the arm's own training volumes (drawn once with the generator seeded [arm, 99]; no changes of the values). An arm is trained out at 2,000 steps when the twin's loss on that set is not below 0.95 times the loss of seed 0. This is asked of R, H, N, Z, X, 2D-V and 2D-P.» (protocol, version 2, 4.2, paragraph 'Trained out')

> «Where an arm of a reading is not trained out, the reading is not given a word from the runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once, the rule of section 5 is applied to those, and the report gives both sets of numbers. A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word of the reading is "not decided: not trained out". No score on a threshold or test field enters this decision.» (protocol, version 2, 4.2, paragraph 'Trained out')

> «Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not.» (protocol, version 2, 5, 'Three guards')

> «(7b) Where an arm is not trained out: three seeds with 4,000 steps of both arms of every reading it enters, and the twin with 8,000 steps (4.2).» (protocol, version 2, 6, the queue)

The format of the reading, which was fixed by digest before a test eye was read, says the same
of the arms that are trained again and of the word: «Where an arm is not trained out at 2,000 steps, every arm of every reading that it enters is trained again» (the format of the reading, 1.4);
«Else, where the row is read at 4000 and an arm of the row has `not trained out` in `at_4000`: `word` is `not decided: not trained out`.» (the format of the reading, 2.5)

Whose twin of 8,000 steps judges a row was a silence of the protocol. The reading settled it
the harder way, for every arm of the row that was trained again: «Taken: (b), the harder one: no word from an arm that is not trained out (section 5, guard 1).» (the silences of the reading, place 24) That is why H can
take S1 and S2 at 4,000 steps though it was trained out at 2,000.

*My reading.* The word is the last rung of a ladder that was fixed before any training: 2,000
steps; where an arm is not trained out, 4,000 steps on three seeds, «once», with a twin of 8,000
steps as the judge; and where 4,000 was not enough, the word. The texts have no rung after it.

### 1.2 The column "what follows", row by row

The table of section 5 of the protocol has a column "what follows". Addendum 1 gave the rows
S3, S4-K (its half on depth) and S5 new tests and left that column as it was:
«What follows is as in version 2: the stack as built is not written in any case.» (addendum 1, A.9, the new row S3); «Else not decided. What follows is as in version 2.» (addendum 1, A.10, the new row S5) Addendum 2 does not change it.

**S1** (the truth against the rules).

> «Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold. Fail: in that score a network trained on our random physics finds no more than a rule can read, where a network trained on the test's own physics does; no signal volume is written; the truth still is. Not decided: S1 has not failed, so by step 9 of the plan a signal volume may still be written if S2 passes and the checks hold; its README then says that stage S did not show that it teaches more than a rule. Every sentence about S1 says that the rules' numbers were set in the held family and the network's thresholds were not.» (protocol, version 2, 5, table, row S1, column 'what follows')

**S2** (the physics).

> «Pass: a volume with random physics may be written. Fail: the expectation is not refuted, but no volume with one fixed physics may be written, and the signal volume waits for measurements (step 8 of the plan). Not decided: as fail.» (protocol, version 2, 5, table, row S2, column 'what follows')

**S2x** (one fixed physics). It has no pass and no fail.

> «Counts at +0.05 in either: one fixed physics does not carry to another form, said in the report. Both within 0.02 of 0: drawing the physics at random bought nothing here.» (protocol, version 2, 5, table, row S2x, column 'what follows')

**S3** (the shortcut).

> «The stack as built is not written in any case: the checks of 2.7 are properties of the data. A fail withdraws the claim that a network trained on it learns a shortcut.» (protocol, version 2, 5, table, row S3, column 'what follows')

**S4** (the eye model).

> «Said with the words of 2.8: "the eye model" is wiring, pit, zone and bending layers together, and the word "anatomy" is used only if the fields are matched. Beside it stand N with thresholds from eye 6006 and the score without a threshold (4.2). Arm N stays in stage R either way.» (protocol, version 2, 5, table, row S4, column 'what follows')

**S4-K** (wiring, and depth).

> «Decides how R1 on arteries and veins may be read: without a cue in simulation, a gain there is not expected. Every sentence about K says "on about 32 vessels of two eyes" and gives the share of the largest run.» (protocol, version 2, 5, table, row S4-K, column 'what follows')

**S5** (picture against volume).

> «Pass: on that label a projection can show what a volume adds, and R1 on it is a test of gain. Fail: projections cannot show what a volume adds; the projections of stage R can only show that depth does no harm. Not decided: stage S did not show whether a projection can show what a volume adds; R1 is read as it falls, with that sentence beside it.» (protocol, version 2, 5, table, row S5, column 'what follows')

*The text, read to the letter.* In every row the column speaks of three states: pass, fail and
not decided (S2x: counts, within). **It has no line for "not decided: not trained out".** Three
lines hold whatever the word of the row is: «The stack as built is not written in any case»
(S3), «Arm N stays in stage R either way» (S4), and the sentences that every statement about a
row must carry (S1: the rules' numbers were set in the held family; S4-K: "on about 32 vessels
of two eyes").

### 1.3 Is the guard's word the "not decided" of that column?

*The text* gives grounds for both answers.

For yes. Section 4.2 calls it «the word of the reading», and it begins with the words "not
decided". Section 5 has: «**Not decided**: anything else.» (protocol, version 2, 5, the three words)

For no. The guard says: «no word from arms that were not». Of the sister word of the same guard
the protocol says: «A reading whose arm has no twin says "trained out: not checked" and is given no word.» (protocol, version 2, 6, the cuts) And section 5 has: «A pass and a fail are both words that have to be earned.» (protocol, version 2, 5, after the three words)

*The coordinator's amendment A26*, written while the queue trained and before any score
existed, decides it for the reading:

> «UNDER A WORD OF THE GUARD 'trained out' NO KEY OF THE ROW HOLDS A WORD OF THE READING: word, word_on_three_seeds, word_on_five_seeds and, in extra, wiring, depth and word_with_thresholds_from_eye_6006 hold the guard's word. A row that is given no word shows no 'pass' anywhere.» (the coordinator's amendments, A26, point 14)

> «(the report gives no summary word of a row under the guard, only its differences as numbers)» (the coordinator's amendments, A26, point 18)

*The format of the reading* (amended by A26, fixed by digest before the test eyes were read)
lists the guard's word as a word of its own beside `pass`, `fail` and `not decided` (its 2.10),
and says:

> «A sentence of a pass, a fail or a `not decided` applies by `word`. The words `trained out: not checked` and `not decided: not trained out` carry only the sentences marked "always", `2D-P_is_not_trained_out` and the last six.» (the format of the reading, 2.9, below the table)

The list of silences of the reading has the same choice with its reason: «Taken: (b), the harder one: a row that is given no word shows no "pass" anywhere.» (the silences of the reading, place 29)

*The record* (`makings/making_1.json`, key `sentences` of each row). The sentences that the
format ties to "not decided" are `S1.not_decided.has_not_failed`, `S2.not_decided.as_fail` and
`S5.not_decided.R1_is_read_as_it_falls`. None of them is carried by a row of 3D-1:

| row | the sentence names that the row carries |
|---|---|
| S1 | `S1.rules_were_set_in_the_held_family`, `U.what_it_is_made_of_and_the_share_of_each_band`, `rows_disagree_in_sign`, `read_at_4000_steps` |
| S2 | `S2.easier_to_pass_than_in_version_2`, `S2.rules_were_set_in_the_held_family`, `U.what_it_is_made_of_and_the_share_of_each_band`, `read_at_4000_steps` |
| S2x | `U.what_it_is_made_of_and_the_share_of_each_band`, `read_at_4000_steps` |
| S3 | `S3.the_stack_as_built_is_not_written`, `U.what_it_is_made_of_and_the_share_of_each_band`, `rows_disagree_in_sign`, `read_at_4000_steps` |
| S4 | `S4.words_by_the_gate`, `S4.against_short_random_tubes`, `S4.arm_N_stays_in_stage_R`, `U.what_it_is_made_of_and_the_share_of_each_band`, `rows_disagree_in_sign`, `read_at_4000_steps` |
| S4-K | `S4-K.on_about_32_vessels_of_two_eyes`, `S4-K.the_references_see_4.5_times_the_A-scans`, `S4-K.wiring.words_by_the_gate`, `read_at_4000_steps` |
| S5 | `S5.the_references_see_4.5_times_the_A-scans`, `S5.on_about_32_vessels_of_two_eyes`, `read_at_4000_steps` |

*My reading.* The three fixed texts do not settle the question in so many words. The
coordinator's amendment and the format that was fixed with it do: a row under the guard has
no word of the reading, and nothing that the column ties to "pass", "fail" or "not decided" is
said of it. The amendments show why that is the careful answer. Of a like case (a row that
cannot be read) A26 says: «A 'not decided' of S1 says that S1 has not failed, and no score bears that out.» (the coordinator's amendments, A26, point 19 (a)) and the list of silences: «a "not decided" of S1 says that S1 has not failed, and a word read from no scores was not earned.» (the silences of the reading, place 27) The same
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

> «The owner has answered none of the plan's ten questions yet, so its defaults hold: the truth is written now; a signal volume only once the checks of 2.7 pass and stage S has not failed S1; the stack as built never; OCTA-500 stays out of every fit.» (protocol, version 2, 5, last paragraph)

> «If you do not answer: (a) now, and (b) once the four checks pass and stage S has not failed S1; the stack as built is never written.» (the plan for three dimensions, decisions for the owner, 3)

> «depends on: Step 5 with S1 not failed; steps 6 and 8; decision 3.» (the plan for three dimensions, steps, 9)

> «What follows from "not failed" is the plan's. For S2, "not decided" is treated as a fail.» (protocol, version 2, 9, point 8)

> «In simulation: S1 fails: our volumes teach a network nothing that a rule cannot read, and no signal volume is written (T still is). If S2 fails the expectation is not refuted, but no volume with one fixed physics may be written, and V waits for measurements.» (the plan for three dimensions, 'What would refute the owner's expectation')

and the lines of S1, S2 and S3 in 1.2. The owner's answers: the last word of the texts on them
is of 00:34 UTC on 5 December 2026: «The owner has not answered any of the plan's ten questions yet: every default of the plan ("if you do not answer") is in force.» (the coordinator's amendments, head, written 00:34 UTC on 5 December 2026) *Not known*: whether the owner has
answered one of the ten questions since. No later entry of the amendments says so.

**The truth volume.** *The text.* It hangs on no word: «the truth is written now», and even
after a fail of S1 «no signal volume is written; the truth still is». *Holds today:* yes. What
stands before it is building, not a word (the plan's steps 3 and 6).

**The stack as built.** *The text.* Never: «the stack as built never» (the defaults);
«"As built" is the stack of thin slabs as the chain computes them (design A), on this grid. It is a control and is never written as a product.» (protocol, version 2, 2.6); «The stack as built is not written in any case: the checks of 2.7 are
properties of the data.» *Holds today:* it is not written, whatever the words are. A fail of S3
would only have withdrawn a claim about what a network learns from it.

**A signal volume.** Three conditions stand in the texts, in three places.

1. The checks of 2.7 pass. *The record:* the gate on the whole cache says «- pass: 8 C1 to C5 on eye 6006» and
   «- pass: 8b C1 to C4 on the first random and held scan with r = 0» (`gate/report.md`); in `gate/gate.json`, under `steps` -> `8 C1 to C5 on eye
   6006`, `fixed_random_held_pass_C1_to_C4` is true and `as_built_fails_in_every_scan` is true
   for C1, C2, C3 and C4. *My reading:* this holds for the scratch volume maker of 3D-1 and its
   volumes. The plan asks the checks again of the package's own code: «done when: C1 to C4 pass on 8 eyes.» (the plan for three dimensions, steps, 9)
2. Stage S has not failed S1 (the default sentence; the plan's decision 3 and step 9).
   *To the letter this holds:* "fail" is a word that S1 can have, and S1 does not have it.
   *But:* no word was given from arms that were not trained out; the fixed reading does not
   carry "S1 has not failed" under the guard (1.3); and the amendments ask that this sentence
   be borne out by scores («A 'not decided' of S1 says that S1 has not failed, and no score bears that out.»). *My reading:* the letter of the default holds, its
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
it speaks of the words of the reading, not of products: «The tie rule: where two readings are equally the text's, the harder one is taken.» (addendum 2, head, 'How a choice was made')
«Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1. Where two readings give "fail" and "not decided", the word is "not decided" and the report gives both.» (addendum 2, head, 'How a choice was made')

If a signal volume were written all the same, after a plain "not decided" of S1, the text
binds its README: «its README then says that stage S did not show that it teaches more than a
rule».

Two more things stand before a signal volume in the package, apart from every word. The plan's
step 9 also depends on its steps 6 and 8. Step 6 is the truth in the data set, which is in
work (by the brief of this run: built on a side branch of the package, not merged). Step 8 is
the measurement of the forms of depth: «done when: A second reader has checked the numbers and they set the ranges of V's forms.» (the plan for three dimensions, steps, 8) Addendum 1 holds
its ranges against such a measurement, on one raw volume of a research system, and says what
it does not give: «Not measured at all: the level of a clinical device's noise, its mask on weak signal, its grey scale, vessels of 8 to 15 um, 840 nm, another eye (first measurement, section 4).» (addendum 1, B.1) *Silent:* whether that measurement is the one that
«the signal volume waits for».

**A volume with one fixed physics.** *The text.* Only a pass of S2 allows «a volume with random
physics»; a fail of S2 forbids «one fixed physics». S2 has not passed. Nothing in the texts
allows a volume with one fixed physics today.

### 1.6 As a whole

- *The report.* Under the guard it gives numbers and no word: «the report gives both sets of
  numbers» (4.2: the runs of 2,000 and of 4,000 steps); «(the report gives no summary word of a row under the guard, only its differences as numbers)». Beside them stands what
  the rule could have seen: «Beside every "stays at or below", every "within" and every "not decided" the report prints the smallest true difference that the test "counts" would have caught nine times in ten at the spread that was measured.» (protocol, version 2, 5, 'What a "no" is worth')
- *No second try.* «`seeds_3_and_4.called` is then false. The comparisons are given all the same.» (the format of the reading, 2.5) The list of silences gives the reason:
  «(e) No seeds where an arm of the row was cut or lacks three seeds (the queue refuses them too), nor for a word of the guard "trained out".» (the silences of the reading, place 11 (e)) *The record:* «No row called seeds 3 and 4, so step 11 was not started and the mend of amendment A27 was not put in place.» (what was not as planned, item 25)
- *The refutation in simulation.* «In simulation: S1 fails. If S2 fails the expectation is not refuted. If none of these happens the expectation is not refuted; it is not proven (section 1).» (protocol, version 2, 7.4) S1 did not fail. To the letter the owner's
  expectation is «not refuted; it is not proven». *My reading:* it was not tested. The texts'
  own word for the most a result can be: «A pass is "not refuted", never "proven".» (protocol, version 2, 1)
- *Stage R.* Section 3 below.
- *Silent.* The texts have no sentence for the case that every row ends under the guard. They
  do not say that the experiment is void, that it may be run again, or that anything is trained
  further. They say what the word is, and that the numbers are printed.

### 1.7 Addendum 1 on R0 and on stage R; addendum 2; the amendments

**Addendum 1 on R0.** R0 is R without tails in half of its scans. It is trained in stage S for
stage R alone:

> «Arm R0 is trained in stage S whatever the files hold: R with the tail weight 0 (m = 0) in the scans q = 1, 3 and 5 of every training eye and of eye 6006, every other number of the scan as drawn. Three seeds, a twin with 4,000 steps, thresholds on eye 6006 in its own volumes, frozen with the rest. It enters no reading of stage S; its scores stand beside R's. On arrival entry 6 only says which frozen arm is read.» (addendum 1, A.12, the new entry 6 of 7.5)

> «R0 is held to "trained out" like every arm (4.2), by its twin. If it is not trained out, its three seeds are trained with 4,000 steps and a twin with 8,000 (queue, step 7b), and stage R reads those weights. If 4,000 steps were not enough either, nothing is read from R0: where entry 6 names R0, the word is "not decided: R0 not trained out".» (addendum 1, A.12, the new entry 6 of 7.5)

*The record:* R0 is "trained out" at 2,000 steps (ratio 0.9564, `trained_out.json`,
`at_2000.R0`). So its three seeds of 2,000 steps are its frozen weights, and the clause
«nothing is read from R0» does not act.

**Addendum 1 on stage R with arm R.** Which arm stage R reads is decided on arrival of the
real volumes, by whether they hold tails:

> «Tails are there (above 0.15): (a) to (c), R1, R2 and R3 read R, and R0 stands beside.» (addendum 1, A.12, the new entry 6 of 7.5)

> «Removed (below 0.05): the refutations (a), (b1) and (c) and the sentence (b2) are read on R0.» (addendum 1, A.12, the new entry 6 of 7.5)

> «Unclear: R1 and R2 are computed for R and for R0. A refutation (a) or (c) holds only when it holds for both. A gain, and "from the eye model", hold only when R and R0 both pass the test. Else the word is "not decided: tails unclear".» (addendum 1, A.12, the new entry 6 of 7.5)

> «The words "a gain" (R1) and "from the eye model" (R above N) are not given on R0: a gain of R0 could come from its scans without tails.» (addendum 1, A.12, the new entry 6 of 7.5)

> «R3 is started from one arm only, so its starts never double: from R when tails are there, from R0 when they are removed or unclear (R0 saw scans with tails and scans without). In "unclear", (b1) is read on those starts and (b2) is "not decided: tails unclear".» (addendum 1, A.12, the new entry 6 of 7.5)

*Silent:* what stage R does where arm R is not trained out. The texts foresee it for R0 only.
What they hold for R is this: R0 is held to the guard «like every arm»; guard (1) stands «for
every reading»; and section 7.3 calls R1, R2 and R3 «The readings» and gives them the tests of
section 5: «The score of a run is its mean over the eyes read; d_i runs over the three seeds; the tests are those of section 5 at the margin 0.02.» (protocol, version 2, 7.3, R1) Section 3.3 below says what that leaves.

**Addendum 2.** It says nothing on what follows from the word. It fixes how the guard's loss is
computed («The loss of "trained out" is the mean, over the batches in the order drawn (32 of two windows; 16 of four for a 2D reference), of the lumen loss as the training computes it. A run of 8,000 steps has the generator [arm, seed, 8000].» (addendum 2, 1.6)) and which arms a row has (section 0), and it lets the word be seen
while the queue trains: «What may be seen while the queue runs: the losses of the training side, times, counts, names, the word "trained out", the largest difference of the two scorers.» (addendum 2, 4, point 5) Of stage R: «Stage R: nothing is settled here but what sections 3 and 7 say of it.» (addendum 2, 10, 'Not checked')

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

- The fixed texts do not change. «From now on this file does not change. A later need for a change is an addendum file beside it» (protocol, version 2, head) «This file does not change again; an addendum is written before the gate or not at all, and never after a score was seen, except the entries of 7.5 by their own procedures.» (protocol, version 2, 6, first paragraph)
- No margin and no test moves. «No margin is moved after a score is seen. No third round.»
  «The margins 0.02 and 0.05 and the test "twice the spread" are the plan's and stand.» (protocol, version 2, appendix A, A.11)
- Nothing is changed once scores are printed. «From then on everything is open, and nothing is changed: no threshold, no number of a rule, no margin, no line of either making.» (addendum 2, 4, point 5)
- The reading is not mended in silence. «Neither is changed afterwards. A fault found after a score was seen is not mended in silence: the report gives the word by the code as fixed, and beside it the word by the mended code.» (addendum 2, 4, point 3) The reason: «Code that is written with the scores in view is fitted to them. And an addendum cannot be written after the gate (section 6), so the rule for a silence that is found later has to stand now.» (addendum 2, 4, the reason)
- No weights are chosen. «The last weights are used: no early stopping, no choice among weights.» (protocol, version 2, 4.2, 'Training')
- No test eye chooses anything, and no trial reads one. «No test eye chooses anything.» (protocol, version 2, 4.4)
  «Each run is read on the test eyes once. A job of step 9 that ended without its record is run again from its start; that is one read. No trial, self-test, timing or check reads a test eye in any family: trials use eyes 6001 to 6006.» (addendum 2, 7, 'The rule') «NOBODY RUNS THE SCORING COMMANDS OF THE TEST EYES BY HAND (evaluate.py test, rules.py test), not even to see them refused» (the coordinator's amendments, A22, point 5)
- No arm gets less than another. «Never done: fewer steps or a smaller window for some arms only.» (protocol, version 2, 6, the cuts) «Never cut: three seeds of R and of H, their twins, the rules, 2D-V.» (protocol, version 2, 6, the cuts)
- No cut after the test eyes are begun. «A cut is decided before step 9 (the test eyes), never after.» (addendum 1, A.15, point 4)
- Nothing is drawn again because a number fell badly. «A family whose drawn scan fails a check is a fault of the range and not of the draw: no scan is drawn again, no training starts, and the range is mended by an addendum before the gate is run again.» (addendum 1, B.6, 'The gate asks') «A field is not drawn again because a count fell on the wrong side of a bound.» (addendum 2, 3)
  «a range that is moved after the checks of 126 scans were read would be fitted to them.» (addendum 2, 8.3)
- No form changes after the gate. «After the gate no form changes.» (protocol, version 2, 2.6, last paragraph) «Nothing after the gate changes the word.» (addendum 2, 3)
- No training is repeated. «No training is repeated.» (addendum 2, 2) (section 2 of addendum 2, on what follows when
  the two scorers disagree).
- The stack as built is never written (1.5).
- Real data never enters the simulation. «Nothing of OCTA-500 enters a training of stage S or sets a number of the simulation (decision D18; A5).» (protocol, version 2, 7, first paragraph) «None may look at 10451 to 10500. None changes a number of the simulation.» (protocol, version 2, 7.5)
- No weights are trained after real files were read. Addendum 1 turned down a cheaper way for
  this reason: «The cheaper way, R0 only on demand, costs nothing now and leaves the fault: weights would be trained after real files were read, against the freeze of section 6.» (addendum 1, A.12, the cost)

### 2.2 More steps

*The text.* The steps of an arm are doubled once for the reading: «both of its arms are trained
with 4,000 steps on three seeds, once». The twin of 8,000 steps is a judge and not a rung:
«A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word
of the reading is "not decided: not trained out"». *The record:* this ran as written (section
0). *Silent:* nothing in the texts speaks of 8,000 steps on three seeds, of training an arm on
from its saved weights, or of any step count above 8,000.

*My reading.* For 3D-1 itself more steps are closed. A third rung would be a rule that the
texts do not have, made after scores were seen. The texts say twice, of other things, what
they hold of such a rule: «Reason: a rule that is fixed after the files are seen is no rule.» (protocol, version 2, 9, point 16, on the rules of stage R) «A mend made with the scores in view is a mend chosen by them.» (addendum 2, 2, the reason) The weights are frozen, and the
rule takes a run as it was trained: «The last weights are used: no early stopping, no choice among weights.»

### 2.3 More seeds

*The text.* «Fixed now: if a reading comes out "not decided" and the standard deviation of its d_i is above half its margin, seeds 3 and 4 are trained for the two arms of that reading, once, and the same tests are applied to the five d_i. If it is still not decided, that is the result, and the report prints the mean and the spread. No margin is moved after a score is seen. No third round.» (protocol, version 2, 5, 'Where the margins come from') «A reading that was decided on three seeds stands. Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word.» (addendum 1, A.15, point 3) Under the guard no seeds are called (1.6).
*My reading.* For 3D-1 more seeds are closed too: a second try belongs to a plain "not
decided" with a wide spread, is made once, and no row called it.

### 2.4 The test eyes a second time

*The text.* «| test | 6007, 6008 | scores; read once, after all trainings are done |» (protocol, version 2, 2.1, the table of parts) «(9) The test eyes, once.» (protocol, version 2, 6, the queue) «Each new run is read on the test eyes once; no run of the first freeze is scored again; the second freeze is a second file.» (addendum 2, 4, point 6) And where the two scorers disagree
at the freeze: «no network reads a test eye a second time for it, because each run is read on the test eyes once (section 7)» (addendum 2, 2)

*Silent:* the texts speak of the runs of 3D-1. They say nothing on whether a later experiment
may read eyes 6007 and 6008. *The record:* their scores were printed on 6 December
(`report_printed_0248.txt`). *My reading:* by the texts' own reason they cannot be a test
again. A rule that is written by people who have seen scores on those eyes is, in the texts'
words, «fitted to them». The brief of this run rules the same: the two eyes are spent. One
more thing was seen before: «The truth of the test eyes 6007 and 6008 was read before any training: when the positive class was chosen (3.1), for the counts of 3.2 to 3.6, for the gates of R2 (7.3) and by the reader. The class rule, the bound of U, the size of the runs of K and the number of gate (i) were set by people who knew these counts.» (addendum 1, A.17)

### 2.5 A change of the rule after scores were seen

*The text.* Never, for 3D-1: «This file does not change again; an addendum is written before the gate or not at all, and never after a score was seen, except the entries of 7.5 by their own procedures.» (protocol, version 2, 6, first paragraph) «No margin is moved after a score is seen.»
«From then on everything is open, and nothing is changed: no threshold, no number of a rule, no margin, no line of either making.» (addendum 2, 4, point 5) *My reading.* Every change to the guard, the margins, the arms or the
scores is therefore a matter for a new protocol with eyes that nobody has scored. The texts do
not forbid a new protocol. They do not name one either (3.4).

### 2.6 What the texts do let be done again

All of it lies before a test eye is read, or is a job that left no record:

- A job without its record: «A job of step 9 that ended without its record is run again from
  its start; that is one read.»
- Thresholds after a faulty score: «Thresholds and numbers of rules that a faulty score set are set again from the saved weights, for every run, before the test eyes are read.» (addendum 2, 2)
- The cache after a late addendum: «An addendum that is fixed after the cache changes the table again, and the cache is then made again before the gate» (addendum 2, 8.7)
- The 4,000 steps on three seeds, and seeds 3 and 4: each «once» (2.2, 2.3).

---

## 3. What the texts hold about a later stage

### 3.1 Stage R as the texts fix it

*The text.* «It fixes both stages: stage S on simulated volumes, stage R on the real volumes of OCTA-500.» (protocol, version 2, head) «Nobody here has seen a file of OCTA-500.» (protocol, version 2, 7, first paragraph) «Stage R starts only after the freeze of section 6.» (protocol, version 2, 7, first paragraph) The plan makes it wait for
the owner: step 10 «depends on: Steps 1 and 5.» (step 1 is the owner's request for OCTA-500; step 5 is
stage S), and «If you do not answer: no real volume is read, stage S runs and is frozen, and no claim about real volumes is made.» (the plan for three dimensions, decisions for the owner, 1) What stage R can show at the most: «Real volumes can refute a method trained on simulated 3D truth; they cannot confirm its voxels.» (protocol, version 2, 1)
«The one reading that can show a gain against human labels is R1 on arteries and veins.» (protocol, version 2, 1) What was tried of it: «Stage R: nothing was tried. R0, the written-out R3, the sentence of entry 5 and the budget file are untried.» (addendum 1, F, 'Not checked')

### 3.2 What stage R takes over from stage S

| what | the text |
|---|---|
| the weights | «Frozen before any real volume is read: the weights of every run, the answers of every run on the threshold and test volumes (packed bits), every threshold, every score.» (protocol, version 2, 6, second paragraph) R3 starts from them: «Three kinds of start: from R, from N, from nothing.» (protocol, version 2, 7.3, R3) «Every start is run three times for each draw: the three trained seeds of R and of N, and three initialisations of the network from nothing.» (protocol, version 2, 7.3, R3, item 1) |
| the thresholds | «Thresholds are those frozen in stage S; no real label is used before scoring, except in R3.» (protocol, version 2, 7.2) «R1-large: the projected answer "large" of 3.6, cut at the threshold frozen in stage S, as a Dice against the official label of large vessels.» (protocol, version 2, 7.3, R1) The score for arteries and veins needs none |
| the rules | «Rules 1 and 4 are run on the same volumes, their levels set on eyes 10301 to 10310 without labels so that each marks the share of voxels it marks on simulated eye 6006.» (protocol, version 2, 7.3, R2) «The share that rules 1 and 4 match on real volumes is that of the rule as set for L in the row 'all'.» (addendum 1, A.15, point 5) |
| the bounds of its gates | from the truth of the simulated eyes, for example «Gate: at most 0.293. That is the greatest share in the truth of the eight simulated eyes, 0.243, plus 0.05 (assumed)» (protocol, version 2, 7.3, R2, gate (i)) |
| the arms | R or R0 by entry 6 of 7.5 (1.7); N: «Arm N stays in stage R either way»; 2D-V and 2D-P as references: «A gain against human labels: in R1-AV, R counts at +0.02 against 2D-V and against 2D-P. Then R against N says where it comes from.» (protocol, version 2, 7.3, R1) |
| the tests, the margins, the guards | «The score of a run is its mean over the eyes read; d_i runs over the three seeds; the tests are those of section 5 at the margin 0.02.» (protocol, version 2, 7.3, R1) «Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not.» (protocol, version 2, 5, 'Three guards') |
| the words about N | «Every sentence that holds R against N (S4, S4-K wiring, and in stage R "from the eye model" and (b2)) names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the percentage of the five fields that train N.» (addendum 2, 3, 'The words') |
| the split of the real eyes | «Eyes 10311 to 10450 for the first reading. Eyes 10301 to 10310 are the settling eyes of 7.5: their large-vessel labels are seen by entries 6 and 9 before any score, so they enter no score.» (addendum 1, A.12, the new first sentence of 7.2) «10451 to 10500 once, at the end, after the report of the first reading is written.» (protocol, version 2, 7.2) |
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
  which is trained out. They could be read. A gain could not: «with tails removed, stage R can refute and cannot show a gain.» (addendum 1, A.12, the cost)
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
later pieces: «First: lumen and kind per voxel, with the three parts of the signal. With stage R: arteries and veins from the volume. Later: beds and the vessels between them (after steep vessels are drawn right, and dimmed if that can be measured), the graph in depth, true measures per eye.» (the plan for three dimensions, 'The order of 3D tasks')

*My reading:* what of 3D-1 stands for anybody who builds on it, by the texts' own rules.

- The words of 3D-1 stay as they are. Nothing can be added to them (section 2).
- The frozen files stay as they are: weights, answers, thresholds, scores, the reading.
- Thresholds and the numbers of the rules were set on eye 6006 for the arms and the families
  of 3D-1. A later experiment with other volumes sets its own; the texts give it no licence to
  carry them over, and none is needed.
- The split of the eyes: «| train | 6001, 6002, 6003, 6004, 6005 | trainings of the arms R, X, Z, H and of the 2D references |» «| threshold | 6006 | every threshold of a network and every number of a rule |» «| test | 6007, 6008 | scores; read once, after all trainings are done |» (protocol,
  2.1). The two test eyes were read. Eye 6006 was read many times, by design: every threshold,
  every number of a rule, the checks of the gate.
- The definitions of the scores (the class, the bound of U, the runs of K, gate (i)) were set
  by people who knew the counts of the truth of all eight eyes (2.4), and the list of what was
  not as planned has: «Two checks on the control family were shaped with numbers of the test eyes in view» (what was not as planned, item 13) A later experiment that keeps the definitions should say so;
  one that takes new test eyes is free of that.
- The tube fields 7001 to 7006 are used numbers as well, and so are the seeds of the scans:
  «Field n has the seed n: `numpy.random.default_rng([n, 0])`.» (protocol, version 2, 2.8) «The instrument's seed of scan q of eye e is 100 e + q (600100 to 600105 for eye 6001).» (protocol, version 2, 2.3)
- What the rule can see at a given spread is in the protocol and holds for any experiment
  with the same tests: «with three seeds and a spread of 0.005, 0.01, 0.02 or 0.03, a true difference of 0.024, 0.033, 0.065 or 0.097 is caught nine times in ten at the margin 0.02, and one of 0.054, 0.058, 0.070 or 0.097 at the margin 0.05.» (protocol, version 2, 5, 'What a "no" is worth') «two more seeds sharpen the test little, because it asks for twice the spread and not for twice the error of the mean.» (protocol, version 2, 5, 'What a "no" is worth')

---

## 4. The limits that the texts name themselves, and what lifting each would take

"What lifting would take" is my judgement in every line. It names the limit's other side. It
is no proposal: the options are another text's.

| # | limit | the text | what lifting would take |
|---|---|---|---|
| 1 | Two test eyes, twelve test volumes, about 32 vessels for K | «K, the score of artery against vein, is a reading on about 32 vessels of two eyes. By the count the K voxels of test eye 6007 form 8 artery and 6 vein runs of 200 voxels or more, those of eye 6008 10 and 8, and the largest vein run of eye 6007 holds 46 % of that eye's vein voxels. A difference in K says how these vessels were called. It says nothing beyond these two eyes.» (protocol, version 2, 1) «The score of a run is the mean over the 12 main test volumes of the score of each volume. All scores are computed in the held family.» (protocol, version 2, 3.6) «Fault. K is decided by about 33 vessels in two eyes, and one vessel weighs several times the margin.» (protocol, version 2, appendix A, A.4) | More test eyes, so that a score of artery against vein rests on more vessels than one vessel can turn |
| 2 | The largest vessel | «In the test eyes: eye 6007 has 8 and 6 such runs, the largest with 19 and 46 % of its kind; eye 6008 has 10 and 8, with 22 and 26 %.» (protocol, version 2, 3.5) «(2) The largest vessel: a difference in K counts only when it also counts with the largest run of each kind left out of each eye (3.6).» (protocol, version 2, 5, 'Three guards') | The guard stays needed as long as one run holds a large share of a kind. More eyes lower that share |
| 3 | The truth of the test eyes was seen when the scores were defined | «The truth of the test eyes 6007 and 6008 was read before any training: when the positive class was chosen (3.1), for the counts of 3.2 to 3.6, for the gates of R2 (7.3) and by the reader. The class rule, the bound of U, the size of the runs of K and the number of gate (i) were set by people who knew these counts.» (addendum 1, A.17) | Test eyes that are grown after the definitions are fixed |
| 4 | The eyes are prototypes | «The eyes are the eight prototype networks 6001 to 6008, read through `scene.legacy_network`. They are not the package's networks. Their flow is not solved, so every vessel renders at full signal and there is no label of speed.» (protocol, version 2, head, 'Limits that hold for every number below') «They are the round 3 prototype's networks, not the package's (the port is not merged), and their flow is not solved (no speed).» (the coordinator's amendments, A2) «Lumens through each other: 3,815 places; 32,374 voxels, 1.08 % of the voxels with lumen; 0.49 % of the lumen volume is claimed twice.» (protocol, version 2, 3.7) «Capillaries of the nerve fibre bed with their centre below their layer: 111.6 of 516.2 mm (21.6 %; 19.6 to 26.5 % by eye), four times what the capillary specification names for the nerve head.» (protocol, version 2, 3.7) «Nothing is mended, and no fault is hidden from a method.» (protocol, version 2, 3.7) «What the port's networks will give. My counts are from the prototype's networks through the legacy adapter. Flow is not solved, so there is no label of speed.» (the plan for three dimensions, 'Not settled') | Eyes of the package once its capillary beds are merged, with their own count of the faults of depth. What those eyes give is not known |
| 5 | The depth physics is assumed, in training and in test | «The depth physics of every volume here (axial shape, tail, grain, noise by depth) is assumed. The held family is of our own making too. It shares the model of the looks, the smoothing in the plane, the grid and the pieces of the eye with the families a network is trained on, so a network that learned our generator's habits carries them to the test. A pass in stage S says nothing about real scans.» (protocol, version 2, 1) «Stage S is simulated on both sides: it says what our volumes teach, not what real scans hold.» (protocol, version 2, 1) «All four are declared assumptions. None is a device's volume.» (protocol, version 2, 2.6) «What stays shared, and so is not tested: the ranges of W, G, m and f; the model of the looks (8 seen; one more than the height gives); the smoothing in the plane; the grid; the eye.» (protocol, version 2, 2.6, 'How far "held" lies from "random"') | Measurements on a clinical device, or real volumes as a test (stage R). Inside simulation it cannot be lifted, only varied |
| 6 | The one measurement is of a research system | «The measured volume is a custom swept-source research system at 1040 nm, one healthy fovea. It is not a clinical device.» (addendum 1, head, 'The rule for every number of Part B') «Not measured at all: the level of a clinical device's noise, its mask on weak signal, its grey scale, vessels of 8 to 15 um, 840 nm, another eye (first measurement, section 4).» (addendum 1, B.1) «The ranges are judgments held against one volume of one eye of a research system.» (addendum 1, F, 'Not checked') «Nothing here says what a clinical device does.» (addendum 1, F, 'Not checked') | More volumes, another eye, a clinical device |
| 7 | The random family leans away from what was measured, and its hardest corner is untried | «What was measured for the split, the first device's kind, lies in a corner of the family, and arm R is taught mostly on tails that are weaker or shorter than the one volume showed» (addendum 1, B.3, 'Which shares of the random family's scans lie where') «If the coordinator wants more weight on the measured corner, that is a change of chances ("none" more often, or m drawn higher) for an addendum before the gate; it costs no hours.» (addendum 1, B.3) «Whether a network or a rule can do the task at the strong corner of the random family (a plain threshold finds L = 0.30 to 0.32 there) is not known.» (addendum 1, F, 'Not checked') «So arm X is taught where a plain threshold finds 0.43.» (addendum 1, B.4) | A choice of chances before a new gate; addendum 1 names it and says it costs no hours |
| 8 | The held family is nearer to the random one than in version 2 | «So S2 is easier to pass than in version 2, and the report says so beside S2.» (addendum 1, B.7) «A way to win distance back, the held family with another form of the noise's correlation, was not taken: one form of it is built (amendment A13).» (addendum 1, B.7) | A held family with one more form that the random one never draws; addendum 1 names one and did not build it |
| 9 | The 2D references see more A-scans a step, and one is tested in its own physics | «A 2D reference sees 4.5 times the A-scans of a 3D arm a step (36,864 against 8,192). 2D-P is tested in the physics it was taught in and R in a held one, yet R had to beat both, and S5 could fail on 2D-P alone.» (addendum 1, A.10, 'Point') «A 2D reference is taught with the window and batch of its own harness and sees 4.5 times the A-scans of a 3D arm a step. This favours the references. Both sides are held to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 and S4-K.» (addendum 1, A.10, point 3) «Not taken: a 2D training with the 3D arm's A-scans a step. It would be a setting of the 2D harness that nobody has tried, and the twin already guards the reading.» (addendum 1, A.10, point 3) «Whether it makes a reference stronger is not known: nothing is trained.» (addendum 2, 1.3) | A 2D training with the 3D arm's A-scans a step, which nobody has tried |
| 10 | The tube fields differ from the eyes in everything at once | «What arm N is without, all at once: the wiring (trees, beds as sheets, the vessels between them), the pit and the zone, the bending of the layers. A difference of R from N is a difference of "the eye model" in this whole sense, never of one of these alone.» (protocol, version 2, 2.8) «A tube field has no pit and no zone, so R less N is never the wiring alone.» (protocol, version 2, appendix A, A.5) «That is one more thing that parts the tube fields from the eyes, and it comes from layers that do not bend (2.8).» (addendum 2, 8.2) | Arms that take away one thing at a time |
| 11 | The tube fields are not matched, so the word "anatomy" may not be used | «kinds of training data that are compared are matched in the number of volumes, the label rule and the grid before a difference is called a difference of anatomy (arm N against arm R).» (the coordinator's amendments, A10, last item) «If the mean number of class voxels of the tube fields lies more than 10 % from that of the training eyes (117,774 by the count), the report does not use the word "anatomy" for R against N; it says "tubes with so many more (or fewer) lumen voxels".» (protocol, version 2, 2.8) «The fields are matched when the mean over the six tube fields 7001 to 7006 lies within 10 % of M_R and the mean over the five that train arm N (7001 to 7005) does too.» (addendum 2, 3, 'The count') «No tube field is drawn again, and the rule of 2.8 by which tube fields are drawn does not move, although the count is known to lie outside» (addendum 2, 3) «So the word will probably not be earned.» (addendum 2, 3) «Its step 7: the tube fields are NOT matched (10.6 % more class voxels in fields 7001 to 7005 than in the five training eyes, 10.8 % with field 7006; the bound is 10 %), so the word 'anatomy' may not be used for R against N; the report says 'tubes with more vessel voxels'.» (the coordinator's amendments, the record of 13:06 UTC, 5 December 2026 ('what stood when the queue was started')) «A pass of S4 then reads: "R found lumen better than a network taught on tubes with x % more class voxels; this test cannot part the eye model from the number of lumen voxels."» (addendum 2, 3, 'The words') | Tube fields whose rule matches the class voxels, fixed before a field is drawn. The rule of 3D-1 matched length: «Tubes are added group by group until the length in the field of each of eight groups is the mean of the five training fields» (protocol, version 2, 2.8) |
| 12 | The tubes are short | «What the clip does: it sets 18.1 % of the drawn lengths to 30 um and 1.8 % to 600 um (arithmetic on an exponential of mean 150 um).» (addendum 2, 1.1) «Beside S4 the report gives the number of tubes of every tube field and the share of them at 30 um, and says that a pass of S4 is a pass against short random tubes.» (addendum 2, 1.1) | Another rule for the length of a tube, fixed before a count is seen |
| 13 | The rules are favoured | «A network's threshold never sees the held family unless the arm is H; a rule's numbers do. That still favours the rules, and it is said beside every reading against a rule.» (protocol, version 2, 4.2, 'Thresholds') | It is a choice that makes a pass of S1 harder. It can be kept |
| 14 | The margins come from 2D, and the test asks twice the spread | «The spread of a 3D training is not known.» (protocol, version 2, 5, 'Where the margins come from') «The spread between seeds of a 3D training. The margins (0.02 and 0.05) come from the 2D harness and from two designers' probes on two simulated eyes.» (the plan for three dimensions, 'Not settled') «two more seeds sharpen the test little, because it asks for twice the spread and not for twice the error of the mean.» (protocol, version 2, 5, 'What a "no" is worth') «"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not known. The margins were not tested against a 3D training.» (protocol, version 2, 11, 'Not checked') | The spread of a 3D training is in the records of 3D-1 now, as pilot information. Margins and the number of seeds can be set against it before a new rule is fixed |
| 15 | The guard was untried | section 5 | section 5 |
| 16 | Nothing of 3D-1 can be shown | «The preset `angiovue_3mm` is under a non-commercial notice of its own: its numbers may be reported; no picture, array or label rendered with it goes into anything for the owner or the public.» (protocol, version 2, head, 'Limits that hold for every number below') «a picture for the owner is made with a preset that is not under the notice (plex_3mm, plex_6mm, angiovue_6mm_hd)» (the coordinator's amendments, A3) | A preset that is not under the notice |
| 17 | No motion, a flat top, sixteen samples | «Acquisition: `randomise.Acquisition(motion=0.0)`: no motion and no line artifacts (the model has no motion along depth).» (protocol, version 2, 2.3) «The inner surface is a plane in these networks, so the volume is flat at its top.» (protocol, version 2, 2.2) «The grid stays at 16 samples: 24 would take the volumes past the 0.5 GB of A8.» (protocol, version 2, 7.3, R2, gate (ii)) | These are limits of the model and of the disk bound of that day (0.5 GB, later 1.0 GB) |
| 18 | The scores read a thin class under a fat signal | «U is a score on about a tenth of the class, four fifths of it capillaries.» (protocol, version 2, 3.4) «A threshold on a noise-free signal therefore has a Dice of 0.71 to 0.74 with the class.» (protocol, version 2, 3.3) | A matter of definition. Arm H was there to say what can be learned at all |

*The record for limit 11* (`gate/gate.json`, `steps` -> `7 tube fields beside the training
eyes`):

| key of step 7 | value |
|---|---|
| `mean_class_voxels.training_eyes_6001_to_6005` | 117,773.8 |
| `mean_class_voxels.tube_fields_7001_to_7005` | 130,300.0 |
| `mean_class_voxels.tube_fields_7001_to_7006` | 130,441.0 |
| `mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1.7001_to_7005` | 0.1064 |
| `mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1.7001_to_7006` | 0.1076 |
| `within_10_percent_of_the_training_eyes` | {"7001_to_7006": false, "7001_to_7005": false} |
| `the_word_anatomy_may_be_used_for_R_against_N` | false |
| `fields_are` | not matched |
| `tubes_of_every_tube_field_printed_for_S4.fields.*.tubes`, least and most of the six fields | 13,732 and 14,093 |
| `...share_of_tubes_at_30_um`, least and most | 0.2329 and 0.2361 |
| `...mean_length_um`, least and most | 102.5 and 104.1 |

---

## 5. The guard "trained out" as it is written

### 5.1 What it reads

*The text.* «The line, fixed now, reads the training side only: the lumen loss on a fixed set of 64 windows of the arm's own training volumes (drawn once with the generator seeded [arm, 99]; no changes of the values). An arm is trained out at 2,000 steps when the twin's loss on that set is not below 0.95 times the loss of seed 0. This is asked of R, H, N, Z, X, 2D-V and 2D-P.» (protocol, version 2, 4.2, paragraph 'Trained out') «The loss of "trained out" is the mean, over the batches in the order drawn (32 of two windows; 16 of four for a 2D reference), of the lumen loss as the training computes it. A run of 8,000 steps has the generator [arm, seed, 8000].» (addendum 2, 1.6) The seeds and the generators: «Seeds 0, 1, 2 set Python, NumPy and PyTorch; windows and changes of the values come from one NumPy generator seeded with [arm, seed].» (protocol, version 2, 4.2, 'Training')
«`numpy.random.default_rng([arm, seed])`; a run with 4,000 steps `[arm, seed, 4000]`; the fixed set of 64 windows for "trained out" `[arm, 99]`» (protocol, version 2, 12.6) The schedule that is stretched: «AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %.» (protocol, version 2, 4.2, 'Training') *As built:*
«"Trained out": the loss is the mean over the batches (32 of two windows; 16 of four for a 2D network) of the lumen loss of the fixed 64 windows, with the network in evaluation mode.» (the harness's departures, point 26)

So the guard holds one number against another: the loss of seed 0 after 2,000 steps, and the
loss of its twin after 4,000, both on the same 64 windows of training volumes. At the second
rung it holds the twin of 4,000 steps against a twin of 8,000 in the same way. A twin is a
whole new run, with the same seed, a longer schedule and training windows of its own. It is
not seed 0 trained on. The guard reads no score, no threshold eye and no test eye.

### 5.2 When it was fixed, and why

*The text.* The guard came with amendment A10. «The amendment was added at 01:20 UTC, while the reader was at work.» (protocol, version 2, appendix A, A.9) It entered the protocol with
version 2: «Version 2, fixed in writing at 02:23 UTC on 5 December 2026.» (protocol, version 2, head) «Nothing was trained when this text was fixed: no training had been started and no volume had been made.» (protocol, version 2, head) So it was fixed before any training. The
first reader was reading version 1 when A10 was written. Version 1 had no such guard: its kept
file (`protocol/protocol_before_the_reader.md`) holds neither "trained out" nor "twin". The
finding behind it:

> «In E35 a comparison of a pre-trained start with training from scratch could not be read, because the from-scratch arm was not trained out and its best rate differed with the size of the network.» (the coordinator's amendments, A10 (added 01:20 UTC, 5 December 2026))

> «'trained out' is asked of EVERY arm from which a difference is read, the pre-trained ones too (the same arm with twice the steps beside it), at every rate that is read, with the line fixed now;» (the coordinator's amendments, A10, second item)

> «the from-scratch arm has a rate and a number of steps of its own, fixed by a rule that is written now and that reads the training side only (the loss on the volumes it is trained on, never a score on validation or test eyes), and more than one initialisation;» (the coordinator's amendments, A10, first item)

The protocol took it up: «A twin with twice the steps for every arm, and a line for "trained out" on the training side. The plan has 2,000 steps for all. Reason: amendment A10.» (protocol, version 2, 9, point 27) «"Trained out" is asked of every arm from which a difference is read: 4.2 for stage S (a twin with twice the steps for R, H, N, Z, X, 2D-V and 2D-P, and a line on the training loss); R3, item 3, for stage R.» (protocol, version 2, appendix A, A.9, point 2) The first reader had proposed another
line, on a score of the threshold field. It was not taken, because A10 asks for the training
side: «(1) "trained out" is there (twins; the line reads the training side, as A10 asks, not L on the threshold field as the reader proposed).» (addendum 1, A.11)

A10 names its source: «(octa/eval/FOR_THE_FINAL_COMPARISON.md, items 19 to 30; they are words about method, and hold no score of a test part)». That file lies in a folder that is closed to this
run. It was not opened.

### 5.3 What the texts say they did not know

> «"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not known. The margins were not tested against a 3D training.» (protocol, version 2, 11, 'Not checked')

*Silent:* where the number 0.95 comes from. No text gives a reason or a measurement for it.
The same number stands in R3 (5.5).

### 5.4 Did the texts foresee an arm that is not trained out at 4,000 steps either?

Yes, as a case. *The text:* «A twin with 8,000 steps of seed 0 then says whether 4,000 was
enough; if it was not, the word of the reading is "not decided: not trained out".» For R0:
«If 4,000 steps were not enough either, nothing is read from R0». The cost was foreseen as
well, in hours alone on the machine: «| an arm not trained out (4.2) | up to 15 trainings with 4,000 steps | 19 to 24 minutes | up to 6 |» (protocol, version 2, 8, the table) «| R0 not trained out: three trainings of 4,000 steps and a twin of 8,000 | - | 1.6 to 2.0, only then | A.12; 20,000 steps |» (addendum 1, D, the table) Addendum 2 says of all
such hours: «So the hours of version 2, section 8, and of addendum 1, section D, are hours alone on the machine and promise nothing.» (addendum 2, 5, 'Hours')

What they ask then: the word, and both sets of numbers in the report. Nothing else.

What they did not foresee. *My reading:* the texts treat the case arm by arm and row by row.
They name R the main arm («| R | random family, eyes 6001 to 6005 | the main arm |») and H the ceiling («| H | held family, eyes | the ceiling: trained on the physics it is tested on |»), put R into every
row, and never cut either: «Cut first if time runs out, in this order: the own-family test volumes; 2D-P; arm X (it has no pass or fail); seeds 1 and 2 of Z (S3 is then "not decided"); seeds 1 and 2 of N (S4 likewise).» (protocol, version 2, 6, the cuts) «Never cut: three seeds of R and of H, their twins, the rules, 2D-V.» (protocol, version 2, 6, the cuts) They do not say what
follows where the main arm itself misses the line at both rungs, so that no row has a word.

### 5.5 The same line a second time, with another end

*The text.* In stage R the same line sets the steps of the few-label test:

> «For each start, k and rate the number of steps is doubled from 250 (250, 500, 1,000, 2,000, 4,000) until the loss on the labelled volumes it is trained on (fixed windows, no changes of the values) is not below 0.95 times the loss at the count before; the count before is taken, and 4,000 is the most.» (protocol, version 2, 7.3, R3, item 3)

> «So every arm is trained out by one line, the starts from R and from N as well, and the arm from nothing has a number of steps of its own.» (protocol, version 2, 7.3, R3, item 3)

*My reading.* The two uses end differently. In stage S an arm that misses the line at the last
rung is given no word. In R3 the steps stop at a cap («4,000 is the most») and the arm is read
all the same. The texts do not say why. A designer has both forms before them in the fixed
texts.

### 5.6 What the record shows of the guard itself

These are losses on training windows, the only thing the guard reads. They are no scores, and
they say nothing about which arm is better.

| arm | ratio, 2,000 to 4,000 | ratio, 4,000 to 8,000 | the second less the first | distance of the nearer one from 0.95 |
|---|---|---|---|---|
| R | 0.9474 | 0.9474 | +0.0000 | 0.0026 |
| H | 0.9619 | 0.9442 | -0.0177 | 0.0058 |
| N | 0.9457 | 0.9555 | +0.0097 | 0.0043 |
| Z | 0.9420 | 0.9505 | +0.0085 | 0.0005 |
| X | 0.9443 | 0.9699 | +0.0255 | 0.0057 |
| 2D-V | 0.9702 | 0.9772 | +0.0070 | 0.0202 |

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

1. A row under the guard has no word of the reading (amendment A26, points 14 and 18; format, 2.9). Nothing that the column 'what follows' ties to a plain 'not decided' is said of 3D-1: not 'S1 has not failed', not 'as fail' for S2, not 'R1 is read as it falls'. Whoever writes about 3D-1 for the owner should not write them as results.
2. The two places of section 5 on a signal volume differ. The default sentence asks that the checks pass and that stage S has not failed S1; the table adds 'if S2 passes'. By the table no signal volume follows from 3D-1. The owner alone answers the plan's question 3; the options should say in one sentence that a signal volume is not earned, and a new protocol should have one place for the condition.
3. A successor that keeps the guard as it is can end as 3D-1 did, at any number of steps. Five things about it are open in the texts and need a written answer before a new rule is fixed (what_follows.md, 5.7): what follows at the last rung; what allowance the line has for the spread between two trainings; whether the longer run is a new run or the same run trained on; whether one arm may take every row; where the number of the line comes from.
4. The texts hold two ends for the same line: no word (stage S, protocol 4.2) and 'the count before is taken, and 4,000 is the most' (R3, protocol 7.3, item 3). Neither is a proposal of mine; both are before a designer in the fixed texts.
5. Stage R of 3D-1 is withdrawn by no text, and no text says what it reads where arm R is not trained out. Read to the letter it could at the most refute, on arm R0, and never give the word 'a gain'. If the owner asks for OCTA-500, somebody has to decide in writing whether a stage R is run on the frozen weights of 3D-1 or waits for a successor's.
6. The source that amendment A10 names for the guard (octa/eval/FOR_THE_FINAL_COMPARISON.md, items 19 to 30) lies in a folder that is closed to this run and was not opened. If it holds a reason for the line of 0.95, somebody who may read it should bring that reason to the designers.
7. Numbers that are used beyond the eyes named in the brief: the tube fields 7001 to 7006 (a field n is drawn from the generator [n, 0]) and the instrument's scan seeds 100 e + q of every field (600100 to 600805 and 700100 to 700605). A successor names other numbers for tube fields and scans as well.
8. The conditions of section 1.5 rest on the plan's defaults. The last word of the texts on the owner's ten questions is of 00:34 UTC on 5 December 2026 ('has not answered any'). Whether that still holds is not in the texts that I read.
9. The scores of 3D-1 were defined by people who knew counts of the truth of all eight eyes (addendum 1, A.17), and two checks on the control family were shaped with numbers of the test eyes in view (what was not as planned, item 13). A successor that keeps those definitions and takes new test eyes should say so in its text.

## 7. Not known

1. Where the 0.95 of the line comes from. No text gives a source; the protocol says the line was untried.
2. At how many steps arm R would meet the line, if at any. The record has two doublings with the same ratio.
3. Whether the guard's word is the 'not decided' of the column 'what follows'. The three fixed texts do not say; amendment A26 and the fixed format say that it is no word of the reading.
4. Which of the two places of section 5 holds for a signal volume, and whether the measurement on the one raw research volume is the one that the signal volume 'waits for'.
5. What stage R reads where arm R is not trained out, which weights it takes for R and for N, and whether it is still to be run.
6. Whether the owner has answered one of the plan's ten questions since 00:34 UTC on 5 December 2026.
7. What the depth physics of a clinical device is. The texts say that nobody has measured it.
8. What the package's own eyes will give in the place of the prototypes. The plan lists it as not settled.
9. Whether a 2D reference taught with the 3D arm's A-scans a step is weaker or stronger (addendum 1: nobody has tried it), and whether the loss that addendum 2 added made the references stronger.
10. What the source of amendment A10 says beyond the amendment's own sentence: its folder is closed to this run.

## 8. Refused by a safeguard

Nothing was refused. No tool and no safeguard stopped a step of this task.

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

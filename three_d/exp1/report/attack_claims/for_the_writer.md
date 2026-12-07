# The claims of the report of stage S, attacked: a list for the writer

Written at 04:59 UTC on 6 December 2026 and last mended at 05:03 UTC (the clock was read in the step of the mend). The reader
of this list wrote nothing of the report and changed nothing of it. Read: `report/report.md` (2,418 lines, built
04:31 UTC), `report/summary_for_the_owner.md` (249 words; the same bytes as `report/build/owner/for_the_owner.md`),
the figure, the two notes of the coordinator. Held against: `harness/runs/trained_out.json`,
`harness/runs/makings/making_1.json`, `harness/runs/scores.json`, `harness/runs/freeze.json`, the records of the
trainings, `gate/gate.json`, the three fixed texts, `reading/records/FORMAT.md`, `reading/SILENCES.md`,
`COORDINATOR.md`, `DISCLOSURES.md` (27 items), `report/third.json`. Nothing of the cut reader's folder
(`attack_claims/work`) was used. The scripts of this reading are in `report/attack_claims/w2/`.

**14 findings. 5 of them change what a reader takes away (marked so). Four of the five stand in the page for the
owner (1 to 4). In 1 and 3 the page says what the report's body does not bear; in 2 and 4 the body has the same
words.**

**The gravest fault was looked for and not found in any sentence.** No sentence of the report, of the page for
the owner, of a caption, of a heading or of the figure reads a difference between two arms, or between an arm and
a rule, as a finding, a trend or a hint. No table is ordered by a score. One thing does the same work without a
sentence: finding 5.

---

## Findings that change what a reader takes away

### 1. The page for the owner: the guard did not measure how long the networks need [CHANGES THE TAKEAWAY]

**The sentence** (`summary_for_the_owner.md`, line 7): "The guard measured how long these networks need: trained
twice as long, the main network's loss still fell by 5.3 %, where the line allows 5 %."

**What the files and the texts say.** `harness/runs/trained_out.json` holds, for an arm and a number of steps, two
losses, their ratio and a word, and nothing else. For arm R: `at_2000` -> `R` -> `ratio` 0.9473983504001829,
`word` "not trained out"; `at_4000` -> `R` -> `ratio` 0.9474119908786526, `word` "not trained out". R was not
trained out at either number, so how many steps it needs is exactly what was not found. The report says so itself
(D.1, 'What is not known'), and the protocol said before any training (section 11): "whether a line of 0.95 is
too strict or too lax for a 3D training is not known."

**The sentence that would be true.** "What the guard measured: trained twice as long, the main network's loss
still fell by 5.26 %, after 2,000 steps and after 4,000, where the line allows 5 %. How many steps these networks
need is not known."

### 2. 'Before any test eye was read', 'read once', 'read for the first time', 'before any network was trained' [CHANGES THE TAKEAWAY in the page for the owner; a contradiction inside the report]

**The sentences.**

- `summary_for_the_owner.md`, line 7: "The rule for the words was fixed before any test eye was read".
- `summary_for_the_owner.md`, line 9: "The two test eyes were read once, and their scores are printed."
- `report.md`, line 5: "Its rule was fixed in writing before any network was trained: a protocol (version 2) and
  two addenda."
- `report.md`, line 172: "The rule by which the scores are read was written down before any network was trained,
  in three texts with fixed digests."
- `report.md`, line 184 (the table of times): "the test eyes are read for the first time, by the queue's own step".
- `report.md`, line 956 (D.9): the heading "Fixed before any test eye was read." and "The test eyes were first
  read five hours later, at 02:09:14 UTC".
- The same words at lines 903 ("when the test eyes were first read"), 938 and 2299 ("before any test eye was
  read"), 2296, 2356 and 2357 ("the test eyes were first read").

**What the files and the texts say.** The report's own section F has the heading "The test eyes were read before
any training". `DISCLOSURES.md`, item 1, heading: "The test eyes were read once in a trial, before the
trainings": "a network of 20 steps (03:58:07 UTC) and the rules (03:58:46 UTC)" on scan 0 of test eye 6007, on
5 December. Item 12: "Three more reads of the test eyes before the rule of 04:07 UTC" (03:19, 03:46, before
04:02). Addendum 1, A.17: "The truth of the test eyes 6007 and 6008 was read before any training". So a network
had been trained (20 steps) and tried on a scan of a test eye before addendum 1 (fixed 04:02:22 UTC) and addendum
2 (08:56:14 UTC) were fixed, and 17 hours before the reading was fixed (21:05:08 UTC). The two addenda themselves
say less than the report's line 5: "No run of the experiment had been trained" (addendum 1, its head) and "No
training of the experiment had run" (addendum 2, its head). And the fixed text bounds 'read once' (addendum 2,
section 7): "\"Read once\" (the table of 2.1 and step 9 of section 6) stands for everything after 04:07 UTC."
What the file shows is narrower than 'first read': `harness/runs/test_eyes_begun.json` -> `first_job`: "rules:
the test eyes", `written`: "2026-12-06T02:09:14Z". That is the queue's first job on the test eyes. The fixed
text's own words for when the reading had to be fixed are (addendum 2, section 4, point 3): "before the first job
of step 9 starts". The phrase "before any score of a test eye existed" at line 1069 is a quotation
(`reading/SILENCES.md`, its head) and at line 1032 it is the word of `DISCLOSURES.md`, item 22; the outputs of
the trial of 03:58 hold scores of a 20-step network and of the rules on one scan of eye 6007, unopened (items 1
and 5), so a sentence of the report's own should say 'no score of the queue'.

**The sentences that would be true.**

- Page for the owner: "The rule for the words was fixed before the queue scored anything on the test eyes; its
  two versions agreed." And: "Every trained network was scored on the two test eyes once, and the scores are
  printed. They are no longer unseen. (One scan of a test eye had been read in a trial before any training; the
  report lists it.)"
- Line 5: "Its rule was fixed in writing before any run of the experiment was trained: a protocol (version 2) and
  two addenda. (A trial network of 20 steps had been tried on one scan of a test eye four minutes before
  addendum 1 was fixed; section F, item 1.)" Line 172 the same way.
- Line 184: "the queue reads the test eyes for the first time (the reads before any training are in section F)".
- Line 956: "Fixed before the queue's first job on the test eyes." and "The queue first read the test eyes five
  hours later, at 02:09:14 UTC".
- Lines 903, 938, 2296, 2299, 2356, 2357: 'by the queue' added, or 'before the first job of step 9'.

### 3. The page for the owner: on a signal volume the texts are not silent [CHANGES THE TAKEAWAY]

**The sentence** (`summary_for_the_owner.md`, line 11): "On a signal volume, and on which weights the stage on
real volumes reads, the texts are silent for this word. Those choices are the owner's."

**What the texts and the report say.** Protocol, section 5, the table, row S1, both cells that give the leave:
"Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold." and "Not decided: S1 has not
failed, so by step 9 of the plan a signal volume may still be written if S2 passes and the checks hold". Row S2:
"Pass: a volume with random physics may be written." S2 has no pass (`making_1.json` -> `S2` -> `word`: "not
decided: not trained out"). The report's body says it (H.3): "S2 has no pass, so the condition 'if S2 passes' is
not met", and of the volume with random physics: "The leave was not earned." The coordinator's note of 03:39
(point 7): "No row has a pass, so the leave that a pass of S2 gives was not earned." What the texts leave open
is one thing only: whether the guard's word counts as 'has not failed'. The page says more than the body bears.

**The sentence that would be true.** "No leave was earned for a signal volume or for a volume with random
physics: the table asks a pass of S2 for both, and S2 has no pass. Whether the guard's word counts as 'has not
failed' the texts do not say. On which weights the stage on real volumes reads, see the next point."

### 4. The stage on real volumes: 'the texts are silent' is the softer of two readings [CHANGES THE TAKEAWAY; the coordinator's note of 03:39, point 8, fixed this wording, so the coordinator decides]

**The sentences.** `report.md`, line 1200 (H.6): "For arm R the texts say no such thing: not whether stage R
reads its weights of 2,000 or of 4,000 steps, and not what follows from the fact that R is not trained out at
either." "The report says that the texts are silent here." And `summary_for_the_owner.md`, line 11 (above).

**What the texts say.** Four sentences bear on the second half ('what follows from the fact that R is not
trained out'):

- Protocol, section 5: "Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were
  not." The report quotes it in the same paragraph and calls it "worded for every reading".
- `COORDINATOR.md`, amendment A10: "wherever a reading of 3D-1 holds a start from a trained network against
  training from scratch (stage R, reading R3) or holds two arms against each other after training: [...]
  'trained out' is asked of EVERY arm from which a difference is read".
- Protocol, 7.3, reading R1: "Each score is read for R against 2D-V [...], against 2D-P [...] and against N.
  [...] the tests are those of section 5 at the margin 0.02."
- Addendum 1, A.12, for the one arm of which the texts do name the case: "If 4,000 steps were not enough
  either, nothing is read from R0".

Read with these, the texts are silent on which weights of R stage R reads, and they are not plainly silent on
what follows: by the first guard as worded, a reading that takes a difference from arm R has no word while R is
not trained out. The other reading (the guard is a matter of stage S, and stage R reads R as frozen) is possible
too. For two readings that are equally the text's, addendum 2 names which holds (its head): "The tie rule: where
two readings are equally the text's, the harder one is taken. Harder means that a word the project hopes for is
harder to earn: [...] a gain of R1."

**The sentence that would be true.** "The texts do not say which weights of R stage R reads. On what follows
from R not being trained out they can be read two ways. Their first guard is worded for every reading: 'no word
from arms that were not'; read so, a reading of stage R that takes a difference from arm R has no word as R
stands, as the texts say of R0 in so many words. Read the other way, the guard was asked in stage S alone. The
texts' own tie rule takes the harder reading where two are equally the text's. The report does not decide it."
The page for the owner: "On what the stage on real volumes may read from the main network, the texts can be read
two ways; by the harder one it gets no word from it as it stands."

### 5. 'It prints no outcome of a test': one column and one line of section G print one [CHANGES THE TAKEAWAY for a reader who holds section G against the tables; the coordinator's note of 03:39, point 3, decided the column, so the coordinator decides]

**The sentence** (`report.md`, line 223, section C, 'How to read', point 1): "It prints no outcome of a test and
no summary word of a row, because no test gave a word here."

**What the files say.** In `making_1.json` the key `caught_nine_in_ten` of a comparison is `null` exactly where
its key `counts_at_plus_margin` is `true`: in 33 of the 92 comparisons of the seven rows (both sets of runs),
and it is a number in the other 59 (counted in `attack_claims/w2/check_c.py`; `report/third.json` ->
`against_the_makings` -> `what_a_no_would_have_caught` has the same: "held": 59, and
`a_number_exactly_where_the_difference_does_not_count_at_plus_m`: "held": 92). The report prints that column in
all 14 tables of differences, and it tells the reader the rule: line 1086 (section G, place 6): "It is given
beside every difference that does not count at +m and has three or five d_i." (so `reading/SILENCES.md`, place
6: "beside every comparison that does not count at +m"). The six paragraphs 'How sharp the test was' (lines
326, 475, 574, 724, 780 and 856) then list, row by row and for each set of runs, the differences that have a
number; a difference that is missing from the list is one that counts at +m, and row S2, whose cells are all
empty, has no such paragraph at all. So the report, taken together, prints the outcome of the test 'counts at
+m' for every one of the 92 differences, and the pass and fail cells of the protocol's table are worded in
that test. The coordinator's note (point 3) kept the column and added: "the report says nothing about which
cells are empty." Line 1086 says it.

**What would be true.** Two ways, and the choice is the coordinator's:

- (a) Keep the silence of the note: place 6 in section G gives the silence and not the rule ("Holds: that of
  'counts'; no silence, the sentence names the test."), and the paragraphs 'How sharp the test was' are left
  out, since each is the column once more as a list. Line 223 then reads: "It prints no word of a test and no
  summary word of a row. The numbers of a test stand in the tables."
- (b) Say it openly, once, at line 223: "It prints no word of a test and no summary word of a row. One column
  shows an outcome all the same: making 1 gives 'caught nine times in ten' only for a difference that does not
  count at +m, so an empty cell there is a difference that counts at +m. The guard gives that no word, and the
  report reads nothing from it."

---

## Findings that do not change the takeaway, and should be mended

### 6. The page for the owner: the two scorers did not agree on 'every score'

**The sentence** (`summary_for_the_owner.md`, line 7): "Two separate scorers agreed on every score".

**What the texts and the files say.** Protocol, section 6: "Every score that a test of section 5 reads is
computed by the harness and again by a second scorer" and "The score without a threshold is computed once, by
the harness, and is marked so." The report's D.7: "One score was computed once." `harness/runs/freeze.json` ->
`two_scorers` -> `numbers_compared`: 23748, `largest_difference`: 5.551115123125783e-17, `disagreements`: 0.

**The sentence that would be true.** "Two separate scorers agreed on every score that a test reads".

### 7. 'No word at all', 'has no word': every row has a word

**The sentences.** `report.md`, line 328 (row S1) and line 1158 (H.1): "the guard gave S1 no word at all."
Line 1171 (the table of H.2): "S4-K has no word."

**What the files say.** `making_1.json` -> `S1` -> `word`: "not decided: not trained out"; -> `S4-K` -> `word`:
"not decided: not trained out". The report's own line 866: "The guard gave every row its word". The rule for
this report is that a word is the making's, to the letter.

**The sentences that would be true.** "S1 has the guard's word and no word of a test: no pass, no fail and no
plain 'not decided'." "S4-K has the guard's word and no word of its tests."

### 8. Section F, item 1: three things that addendum 2 asks the report to say are missing

**The sentence** (`report.md`, line 1018): "At 03:58, before any training, the builder of the scoring code tried
it on scan 0 of test eye 6007: a network of 20 steps and the rules."

**What the fixed text says.** Addendum 2, section 7: "What the report says, in its section on what was not as
planned: the sentences above". Those sentences are: "At 03:58 UTC on 5 December 2026, before any training and
four minutes before addendum 1 was fixed, the builder of the harness tried the scoring code on the held scan 0
of test eye 6007, a volume of version 2's forms: a network of 20 steps (03:58:07) and the rules with numbers
searched on scan 0 of eye 6006 (03:58:46)." The report has none of "four minutes before addendum 1 was fixed",
"a volume of version 2's forms" and "with numbers searched on scan 0 of eye 6006" (searched in the whole file).
The first of the three is the one that a reader needs: one of the three fixed texts was fixed after the trial
(`DISCLOSURES.md`, item 1: "Addendum 1 was fixed at 04:02:22 UTC by a writer who did not open them (its head
says so)."). Item 12 (c) is thinned the same way: the list has "the second reader of addendum 1 ran the noise
rule on the zones of eye 6007 (quoted in its B.5)"; the report (line 1021) has "The noise rule was run on the
zones of eye 6007 (before 04:02)".

**The sentences that would be true.** "At 03:58, before any training and four minutes before addendum 1 was
fixed, the builder of the scoring code tried it on the held scan 0 of test eye 6007, a volume of version 2's
forms: a network of 20 steps, and the rules with numbers searched on scan 0 of eye 6006. The writer of addendum
1 did not open the outputs." And in item 12: "Before 04:02 the second reader of addendum 1 ran the noise rule on
the zones of eye 6007; addendum 1 quotes it (B.5)."

### 9. The page for the owner: 'could not answer'

**The sentence** (`summary_for_the_owner.md`, line 3): "The experiment as it was fixed could not answer its
questions."

**What the files and the report say.** The files show that the rule gave no pass and no fail. No file and no
test shows what the experiment could have answered; 'could not' is a judgement on the design that nothing
measured. The report's body does not say it: "The rule, fixed before any training, gives no word from such an
arm. There is no pass and no fail." (line 11); "The question of stage S is open in all seven rows." (line
1158). The sentence blames neither the simulated volumes nor the networks; only its 'could' is unborne.

**The sentence that would be true.** "Stage S did not answer its questions."

### 10. The page for the owner: 5.3 % where the report has 5.26 %

**The sentence** (`summary_for_the_owner.md`, line 7): "the main network's loss still fell by 5.3 %, where the
line allows 5 %."

**What the file says.** `trained_out.json` -> `at_2000` -> `R` -> `ratio` 0.9473983504001829 and `at_4000` -> `R`
-> `ratio` 0.9474119908786526: the loss fell by 5.2602 % and by 5.2588 %. The report has 5.26 % (lines 98, 106,
121). The whole matter is how far that lies from 5 %: 0.26 of a point reads as 0.3 on the page, a sixth more.

**The sentence that would be true.** "... still fell by 5.26 %, where the line allows 5 %."

### 11. 'Nobody opened a score while the queue ran' is told as a fact of the files

**The sentences** (`report.md`, line 923, D.6): "**Nobody opened a score while the queue ran.**" and "the command
that printed the scores began at 02:48:06 UTC, and it was the first outside the queue to read them."

**What the files say.** `QUEUE_ENDED` holds 2026-12-06T02:41:15Z and `report_printed_0248.started` holds
"started 2026-12-06T02:48:06Z". Neither shows that nothing opened a score before or between. That rests on the
coordinator's account (`COORDINATOR.md`, A28, point 5, says what the coordinator had read when the report was
ordered; `DISCLOSURES.md`, item 17, the one direct look). A file cannot show an absence.

**The sentence that would be true.** "By the coordinator's account nobody opened a score while the queue ran,
and the command that printed the scores, begun at 02:48:06 UTC, was the first outside the queue to read them. No
file can show this; what the files show is the two times."

### 12. Rows S4-K and S5: which half 'does not hold'

**The sentences.** `report.md`, line 733: "Its first half does not hold in this run: arm R is not trained out."
Line 792: "The half on 'trained out' does not hold in this run."

**What the text says.** Addendum 1, A.10: "Both sides are held to 'trained out' (4.2), so a difference is not
how far each has come; the report says the 4.5 beside S5 and S4-K." Both sides were held to the guard: that half
holds. What does not hold is what the text drew from it.

**The sentence that would be true.** "Both sides were held to the guard, and arm R did not meet it. So in this
run a difference may be how far each has come."

### 13. 'No ratio lies within 0.0005 of the line': a bound made to measure

**The sentence** (`report.md`, line 126): "No ratio lies within 0.0005 of the line."

**What the file says.** `trained_out.json` -> `at_4000` -> `Z` -> `ratio` 0.9505219084311427: 0.000522 above the
line. The sentence is true by 0.000022, and its bound appears nowhere else. `report/third.json` words the same
fact without a chosen bound: "No ratio lies within 1e-3 of the line but Z's at 4,000 steps, and none within
1e-6."

**The sentence that would be true.** "The nearest ratio lies 0.000522 from the line (Z at 4,000 steps, on which
no row's word rests); R's two lie 0.0026 from it."

### 14. D.1, the table of seeds 1 and 2: numbers that the texts do not ask for (for the coordinator)

**The place.** `report.md`, lines 872 to 895: "Beside the guard, and read by no rule: seeds 1 and 2 at 2,000
steps", with a column 'ratio less line (computed)' for seeds that the guard does not read.

**What the files and the texts say.** Every loss of the table is in its record (`harness/runs/{arm}_s{seed}/
record.json` and `{arm}_s{seed}_4000/record.json` -> `fixed_windows_lumen_loss`; all 36 losses, 18 ratios and the
range 0.005 to 0.033 were computed again here and are right). The ratios of seeds 1 and 2 stand in no frozen
file, and the text asks the line of seed 0 only (protocol, 4.2). The column tells on which side of the line a
seed lies that the guard does not read: in numbers, what the guard's word of an arm would have been from
another seed. The report draws nothing from it and says so. `report/third.json` offered the numbers "for the
coordinator to use or leave".

**What would be true.** The table as it stands is true. Whether a table of what another seed would have given
belongs in a report that tells no 'would have been' is the coordinator's choice. If it stays: without the
column 'ratio less line' for seeds 1 and 2.

---

## What was held and found sound

- **The words.** `word`, `word_on_three_seeds`, `read_at_steps`, `cut`, `seeds_3_and_4` and the 27 sentence
  names of the seven rows are those of `making_1.json`, to the letter. No word of a pass, of a fail or of a
  plain 'not decided' is given anywhere, and none of the making's keys that hold outcomes of tests
  (`word_of_the_score`, `counts_in`, `within_in`, `fails_in`, `z_loss_not_told`, `passes_on`, `stays_on`) is carried by its name or by its content (searched in both files); but see finding 5 for one that is carried by another road.
- **The quotations.** All 193 passages in quotation marks stand word for word in a text of the experiment
  (protocol, addendum 1, addendum 2, `FORMAT.md`, `SILENCES.md`, `COORDINATOR.md`, `DISCLOSURES.md`), found by
  a script once the marks of a block quote and of bold type were taken out of the sources
  (`attack_claims/w2/quotes_b.json`). Where the report names a text and a section for a passage, the passage
  stands there; that was looked through by eye in a list of the 193 (`attack_claims/w2/attrib.txt`), not by a
  test.
- **The numbers of the guard.** The 28 losses, 14 ratios and 14 words of the table are those of
  `trained_out.json`; each ratio is the second loss over the first; each word lies on its side of 0.95; the
  three computed columns are right for all 14 lines (R: -0.002602 and -0.002588; 5.26 % and 5.26 %; 0.27 % and
  0.27 %).
- **The numbers of section C.** All 1,464 cells of the 14 tables of differences and of the 10 tables of rows
  are those of `making_1.json` at the digits printed, in the making's order (`attack_claims/w2/check_c.py`).
  Where a number lies within 0.0005 of an edge it is printed with six decimals; no rounding turns a sign.
- **The gate.** 117773.8, 117774, 130300.0, 130441.0, 0.1064, 0.1076, 'not matched' and `false` are those of
  `gate/gate.json` -> `steps` -> `7 tube fields beside the training eyes`; 10.6 % is 130300.0 over 117773.8 less
  1. Neither 'anatomy' nor 'the eye model' is said of R beside N anywhere.
- **Other numbers opened in their files.** The SHA-256 of `freeze.json`, its 1,798 files, 23,748 numbers and
  5.551115123125783e-17; 7,974 and 364; the times of `queue_start.json`, `test_eyes_begun.json`, `QUEUE_ENDED`
  and of the printing; 69,644 bytes and one SHA-256 for the two makings; 8 and 6, 10 and 8 runs, 0.2070 and
  0.3594; 0.8103, 0.1647 and 0.7061; 46.1 %, 26.0 % and 27.9 %; 42 scored runs; 143 jobs as the sum of their
  kinds; what the report says of `report/third.json`.
- **Annex 3.1.** All 432 cells of the nine names of the 48 runs and threshold sets are those of
  `report_printed_0248.txt`, and those are `scores.json` -> `runs` -> run -> set -> `main` to four decimals.
- **Section F.** All 27 items of `DISCLOSURES.md` are there, each under its number; none is told against its
  body (but for finding 8).
- **Real data.** No sentence claims anything about real OCTA, a clinical device or pre-training on real data.
- **The figure.** It holds losses of the training side only, in the order of the file, and its title and labels
  say nothing of a score.

## Not checked

- The annex's tables of every run and rule (sections 3.2 to 3.15, 4 and 5) were not held number by number
  against `scores.json` by this reader; the report's own `tables/checks.json` does that, and it was not run
  again here. Opened by this reader in `scores.json`: the run counts, the counts of the bands of U, the runs of
  K and the floors of P.
- The 36 numbers of the check C2 (c) and the table of tubes were not held against `gate/gate.json` cell by cell
  (the least room, the scan outside its bound and the tubes of field 7001 were).
- The 64 places of section G were not held one by one against `reading/SILENCES.md`; its counts and place 6
  were.
- `report/met.md`, `report/obligations.md` and `report/write.json` were not read.

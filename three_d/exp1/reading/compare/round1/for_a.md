# For the maker of `reading/a`: what round 1 of the comparison asks

Both makings were run on every made-up case, held against each other by the rule of the
harness (words and truth values the same, numbers to 1e-9) and against the answers by
construction. They were read against the three fixed texts, and 41 faults were planted in a
copy of `a/read.py`, one at a time.

Where it stands. On the 52 cases that the records held, the two makings agree in every name
and both agree with every answer. The records now hold 65 cases (the 13 new ones are listed
at the end). On them your making differs from the answer in one case
(`cut_6_N_trained_again_no_seeds`) and agrees in 64. Of the 41 planted faults 38 are noticed
by a case; the other three cannot change any output (said at the end).

Five points. Points 1 and 5 are on records that the queue can write. Points 2 to 4 arise
on no record of the queue, but the harness holds the two makings against each other name
by name, so they are asked all the same. Point 5 waits for the coordinator: nothing is
built for it yet.

This list holds what round 1 found against the format as it stood at 12:45 UTC
(`FORMAT.md`, SHA-256 fabc172d...948edf). Amendment A26 of the coordinator (13:55 UTC,
`COORDINATOR.md`) was written while this round ran. The keeper of the records brings it
into the format, the cases and the answers after this round
(`reading/records/CHANGED_BY_A26.md`); what it asks of a making beyond this list comes with
that file. Points 2 and 3 below are decided by A26; points 1, 4 and 5 are not in it.

## 1. Seeds 3 and 4 are called for a row whose arm lost seeds 1 and 2 to a cut

The sentences. Addendum 1, A.15, point 3: "if a reading comes out 'not decided' and, in at
least one score that its row of the table names, the test is not decided and the standard
deviation of that score's d_i is above half the margin", seeds 3 and 4 are trained.
Protocol, section 6: "seeds 1 and 2 of Z (S3 is then 'not decided'); seeds 1 and 2 of N (S4
likewise)". `FORMAT.md`, 2.7: called where "no arm of the row was cut and every arm has
seeds 0, 1 and 2". `records/SILENCES.md`, 11 (e): "No seeds where an arm of the row was cut
or lacks three seeds (the queue refuses them too)". The queue: `run_queue.arms_of_step_11`
refuses a reading with "seeds 1 and 2 of arm N were cut: it has no three seeds", by the
number of the cut and not by the runs that stand.

The case: `cut_6_N_trained_again_no_seeds` (new). Cut 6, and N is not trained out at 2,000
steps. The queue then trains R, N and 2D-V with 4,000 steps on three seeds
(`run_queue.plan`, step 7b, takes no seed away), so S4 is read at 4,000 steps from three
seeds of N. R less N in L is 0.02, 0.01, 0.04: not decided, spread 0.0153 above 0.01.

Your making gives: `S4.seeds_3_and_4` = `{"called": true, "arms": ["R", "N"], "trained":
false}` and the sentence `seeds_3_and_4_are_called`.

The texts ask: `{"called": false, "arms": [], "trained": false}`, and no such sentence.
"No arm of the row was cut" can be read two ways: an arm that a cut took whole, or also an
arm of which a cut took seeds. The second gives fewer second tries, so a pass is harder to
earn (the tie rule of addendum 2's head), and it is what the queue does. The other making
gives no call here.

What to change: a row calls no seeds where the number of the cut took seeds 1 and 2 of one
of its arms (cut 5 or more with Z among the arms of the row; cut 6 or more with N), whatever
runs stand at the steps the row is read at. Your `SILENCES.md`, A11, last sentence ("Which
seeds cuts 5 and 6 left is read from the runs that stand") holds for the differences and
not for the call; say so there.

## 2. A record that the harness does not write is given words (decided by A26, point 12)

The sentences. `COORDINATOR.md`, A26, point 12: "A row that cannot be read at all ... has
exactly two keys, word: null, and not_read_because with one of these three sentences, to
the letter: 'scores.json does not stand or holds no runs'; 'test_eyes_begun.json does not
stand or its cut is no number from 0 to 6'; 'a record has a form that the harness does not
write'. The other rows are given. A file that is missing where a rule of the format says
what follows (no trained_out.json: 'trained out: not checked') follows that rule."
Protocol, section 5: "A pass and a fail are both words that have to be earned." Row S1,
what follows: "Not decided: S1 has not failed, so by step 9 of the plan a signal volume may
still be written if S2 passes and the checks hold".

Shown on `all_pass` with one file changed in memory (`compare/round1/outside.json`; no
made-up case holds this yet, because `make_records.py` writes every file):

| the record | your making gives | A26 asks, for every row |
|---|---|---|
| without `test_eyes_begun.json` | every row its word as if nothing were cut, `cut` null | `word` null, `not_read_because` "test_eyes_begun.json does not stand or its cut is no number from 0 to 6" |
| `cut` is 7 | S3 "not decided: X was cut", the other rows their words | the same |
| without `scores.json`, or with one that is no JSON | "not decided" in S1, S2, S3, S4 and S5, "wiring: not decided; depth: not decided", "no pass and no fail", each with the sentences of its word (`S1.not_decided.has_not_failed` among them) | `word` null, `not_read_because` "scores.json does not stand or holds no runs" |

The other making gives no word on these records. That is the harder reading, and it was so
before A26 named the form: a "not decided" of S1 lets a signal volume be written, and a
word read from no scores was not earned. Your `SILENCES.md`, A5, took the other one.

What to change: on these records every row has the two keys of A26, point 12, and nothing
else. Without `trained_out.json` you give "trained out: not checked" in every row, as the
other making does: that stays.

## 3. The form of a row whose reading ends in an error (both makers; decided by A26, point 12)

You give `{"word": null, "not_read_because": "<the type and the text of the error>"}`.
A26, point 12, asks exactly the two keys `word` and `not_read_because`, the second with the
sentence "a record has a form that the harness does not write", to the letter. The error
itself is printed (the harness keeps what a making prints in its log) and is not written
into the row: two makings cannot agree on the text of an error, and a string that is not
the same is a difference for the harness.

This point stands in both lists.

## 4. The digest of the helper is held by the making: no sentence asks it

The sentences. Addendum 2, section 4, point 1: "Both may call
`protocol/power_of_the_rule.py`, which is frozen (12.8)." `FORMAT.md`, 2.1: "It loads
`three_d/exp1/protocol/power_of_the_rule.py` from its place ... and calls
`caught_nine_in_ten`; it does not copy it." Protocol, section 5: "Beside every 'stays at or
below', every 'within' and every 'not decided' the report prints the smallest true
difference".

Your making computes the SHA-256 of the helper and, where it is not
f1b6694c...dc485e, writes null for every `caught_nine_in_ten`, ends with exit code 0 and
says so in a line that goes to a log nobody is shown (your `SILENCES.md`, A4). The other
making calls what stands at that place. No made-up case can show it: nobody changes the
helper. If the file were another one, the two makings would differ in every such name and
the report would lose what a "no" is worth without a word.

What to change: take the check out and call the helper as it stands. The digest of the
helper is the harness's to hold: the result of this round asks that
`protocol/power_of_the_rule.py` be named in `harness/reading.sha256`, so that
`places.reading_refusal()` computes it again before a making is run.

## 5. Open, for the coordinator: after a cut of seeds a row can earn a pass from three seeds of 4,000 steps (both makers)

The sentences. Protocol, section 6: "Cut first if time runs out, in this order: ... seeds
1 and 2 of Z (S3 is then 'not decided'); seeds 1 and 2 of N (S4 likewise)." Protocol, 4.2:
"Where an arm of a reading is not trained out, the reading is not given a word from the
runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once,
the rule of section 5 is applied to those". The queue trains seeds 1 and 2 of an arm again
where the arm is trained again, whatever the cut took (`run_queue.plan`, step 7b).

Shown on the case `cut_6_N_trained_again_no_seeds` with one thing changed in memory: L.all
of N at 4,000 steps is 0.61, 0.62, 0.64, so that R less N is 0.05, 0.05, 0.04 and counts
(`compare/round1/outside.json`).

Both makings give: S4 "pass" and "wiring: pass" in S4-K, with the sentence
`seeds_1_and_2_of_N_were_cut` beside the pass.

Two readings. (a) Section 6 is a rule: after cut 6 the word of S4 is "not decided",
whatever is trained later, and after cut 5 that of S3. (b) Section 6 says what follows from
one seed; where step 7b gives the arm three seeds, 4.2 holds and the row can earn any
word. Both makings took (b). Harder is (a): a pass of S4 is harder to earn, and where (b)
gives "fail" the word is "not decided" and the report gives both (the tie rule of addendum
2's head).

Neither `FORMAT.md` nor A26 speaks of this place, and how the other word would be given (a
place of `two_readings`, and whether the wiring half of S4-K follows S4) is the format's to
name. So nothing is built for this point until the coordinator has decided. It stands in
both lists and in the result of the round, so that it is not lost.

## What was read and found right

Held against the texts, sentence by sentence, and against planted faults: the three words
with their strict and loose comparisons, decided on exact fractions; the standard
deviation with n - 1; when seeds 3 and 4 are called, for which arms, that S2x and the rate
e call none, that it is asked once from the three seeds, and that the same tests read five
d_i (the tests on e too); what a "no" would have caught; the three guards; every cell of
the table (S1 with its capillary rows and H in "that score"; S2 with the ceiling; S3 with
"both in that one score", the fail in L and in U, X cut; S4 "either" and "both"; S4-K in
both forms in both halves; S5 against 2D-V alone, K2 in both forms); the sentences by name;
the cuts; the steps a row is read at and the two words of the guard "trained out". Your
reading of the guard's word in `extra.wiring`, `extra.depth` and
`extra.word_with_thresholds_from_eye_6006` (your `SILENCES.md`, A1) is the harder one and
is now the answer of the case `guard_not_checked_N`; the other making has to change there.

## The planted faults

41 faults, one at a time, in a copy of your file that lived in memory (what each was and
which cases notice it: `compare/round1/faults.json`, under `a`). The folder `compare/round1`
also holds a copy of the other making and the texts of the faults planted in it: do not
open `b`, `faults.py` or `outputs.json.gz` there. 38 change a word or a number on at least one
case (every fault was tried on all 65 cases). Thirteen of them were
noticed by no case of the 52 and are noticed by a new one: a difference that is decided
calls seeds; the rate e calls seeds; K2 passes S5 in its first form alone; S3 passes with
R less Z in one score and X less Z in the other; "either" for "both" in the fail of S3;
depth hurts in one form of K2; the rate e read on three seeds where five decide; S4-K, S5,
S1 or S2 never call (four faults); the word with the thresholds of eye 6006 kept under the
guard; the sentences of a word said beside the guard's word.

Three cannot change any output and are no faults:

- "A d_i of exactly 0 counts" (`x >= 0` for `x > 0`). With n seeds no d_i lies further from
  the mean than (n - 1) / sqrt(n) standard deviations: 1.155 for three seeds, 1.789 for
  five. So "the mean is above twice the standard deviation" already puts every d_i above
  0 for up to five seeds, and the first condition of "counts" never decides.
- "A half of S4-K that was decided calls with the other": every difference of a half that
  passed or failed is itself decided, so it calls nothing.
- "S2x calls seeds": its word is never "not decided" and none of its differences is marked
  as calling; one change does not make it call.

One fault (the sentences of a word beside the guard's word) is noticed only by the other
making and by the making as it stands: the answers by construction list no sentences.

## The cases that are new

In `reading/records` (`write_cases.py`, `cases.json`, `digests_of_the_cases.json`,
`answers/work.py`, `answers/<case>.json`, `answers/WORKED.md`); no old case was changed, and
the digest of every old case is the one it had. `make_records.py`, `FORMAT.md` and
`SILENCES.md` of the records are as they were.

| case | what it is for |
|---|---|
| `guard_not_checked_N` | the guard on S4 and S4-K: no key of the row holds a word of the reading |
| `guard_not_checked_Z_sentences` | a word of the guard carries no sentence of a word |
| `S3_e_not_decided_no_seeds` | the rate e calls no seeds |
| `S3_counts_in_different_scores` | R less Z counts in L only, X less Z in U only: no pass |
| `S3_stays_in_one_score` | R less Z stays in U only: no fail |
| `S3_five_seeds_e_on_five` | S3 called and decided on five seeds; the tests on e read five d_i |
| `S4K_depth_hurts_in_one_form` | depth hurts in one form only; a decided difference calls no seeds |
| `S4K_depth_calls_seeds` | a half of S4-K calls seeds for the three arms |
| `S5_K2_first_form_counts_alone` | K2 counts in its first form only, no label counts |
| `S1_calls_seeds`, `S2_calls_seeds`, `S5_calls_seeds` | each of these rows calls seeds |
| `cut_6_N_trained_again_no_seeds` | point 1 of this list |

Your tests take the cases from `cases.json`; run them again with the 65.

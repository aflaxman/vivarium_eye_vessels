# For the maker of `reading/b`: what round 1 of the comparison asks

Both makings were run on every made-up case, held against each other by the rule of the
harness (words and truth values the same, numbers to 1e-9) and against the answers by
construction. They were read against the three fixed texts, and 40 faults were planted in a
copy of `b/read.py`, one at a time.

Where it stands. On the 52 cases that the records held, the two makings agree in every name
and both agree with every answer. The records now hold 65 cases (the 13 new ones are listed
at the end). On them your making differs from the answer in one case
(`guard_not_checked_N`) and agrees in 64. Of the 40 planted faults 37 are noticed by a
case; the other three cannot change any output (said at the end).

This list holds what round 1 found against the format as it stood at 12:45 UTC
(`FORMAT.md`, SHA-256 fabc172d...948edf). Amendment A26 of the coordinator (13:55 UTC,
`COORDINATOR.md`) was written while this round ran. The keeper of the records brings it
into the format, the cases and the answers after this round
(`reading/records/CHANGED_BY_A26.md`); what it asks of a making beyond this list comes with
that file. Point 2 below is decided by A26; points 1, 3 and 4 are not in it.

Four points. Points 1 and 4 are on records that the queue can write. Points 2 and 3 arise
on no record of the queue, but the harness holds the two makings against each other name
by name, so they are asked all the same. Point 4 waits for the coordinator: nothing is
built for it yet.

## 1. Under the guard "trained out", three keys of `extra` still hold a word of the reading

The sentences. Protocol, section 5, the three guards: "(1) Trained out (4.2): no word from
arms that were not." Protocol, section 6: "A reading whose arm has no twin says 'trained
out: not checked' and is given no word." Protocol, 4.2: "the word of the reading is 'not
decided: not trained out'". `FORMAT.md`, 2.6, calls `wiring` and `depth` "the two words"
and gives `word_with_thresholds_from_eye_6006` as "the same rule" as the word of S4; 2.5
puts the guard's word into `word` and `word_on_three_seeds` and does not say what these
three keys hold.

The case: `guard_not_checked_N` (new). N has no twin; S4 and S4-K say "trained out: not
checked".

Your making gives: `S4.extra.word_with_thresholds_from_eye_6006` = "pass",
`S4-K.extra.wiring` = "pass", `S4-K.extra.depth` = "pass".

The texts ask: "trained out: not checked" in all three (and "not decided: not trained out"
where that is the guard's word). The two makers read this place differently (your
`SILENCES.md`, B.4, takes these keys from the comparisons), so both take the harder
reading (addendum 2, section 4, point 4): a row that is given no word holds no "pass" in
any key that is a word of the reading. The depth half too: the guard holds for the row
(your `SILENCES.md`, A.16). The other making gives the guard's word in the three keys.
The comparisons are given all the same, and so are the lists that say where a test holds
(`fails_in`, `nothing_to_learn_in`, `word_of_the_score`, `counts_in`, `within_in`,
`passes_on`, `stays_on`, the signs against 2D-P): there the two makings agree.

The same three names differ on a record without `trained_out.json` (`all_pass` with that
file taken away in memory: `compare/round1/outside.json`).

## 2. The form of a row that cannot be read (both makers; decided by A26, point 12)

The sentence. `COORDINATOR.md`, A26, point 12: "A row that cannot be read at all ... has
exactly two keys, word: null, and not_read_because with one of these three sentences, to
the letter: 'scores.json does not stand or holds no runs'; 'test_eyes_begun.json does not
stand or its cut is no number from 0 to 6'; 'a record has a form that the harness does not
write'. The other rows are given. A file that is missing where a rule of the format says
what follows (no trained_out.json: 'trained out: not checked') follows that rule."

Shown on `all_pass` with one file changed in memory (`compare/round1/outside.json`; no
made-up case holds this yet, because `make_records.py` writes every file).

Your making gives, without `scores.json` (or with one that is no JSON): every row
`{"word": null, "sentences": ["no word: scores.json does not stand or holds no runs"]}`;
without `test_eyes_begun.json`, or with `cut` 7: every row `{"word": null, "sentences":
["no word: test_eyes_begun.json gives no cut from 0 to 6"]}`; for a row whose reading ends
in an error: `sentences` with the type and the text of the error.

A26 asks: the key `not_read_because` in place of `sentences`, no other key beside `word`,
and its three sentences to the letter; for an error in a row the third one, with the error
itself printed (the harness keeps what a making prints in its log) and not written into
the row. That you give no word on these records is the harder reading and stands; the
other making gives words there and has to change.

This point stands in both lists.

## 3. The recall of a rule beside a difference that has no seeds

The sentence. `FORMAT.md`, 2.3: "a recall is the mean over the seeds of the comparison of
`{score}.{row}.recall` (a rule: its one number); null where a number is missing or no
number".

Shown on `all_pass` with the runs of H taken out of `scores.json` in memory
(`compare/round1/outside.json`): the differences `H-rule.L.all` and `H-rule.U.all` of S1
and S2 then have no seeds. It arises on no record of the queue: no cut takes R or H.

Your making gives: `rows.all.recall_second`, `rows.wide.recall_second` and
`rows.capillary.recall_second` null (your `SILENCES.md`, B.7). The other making gives the
rule's one number there, which is the letter of 2.3. No word depends on it and the tie rule
does not choose; the two have to give the same, and the letter of the format is the rule's
number.

## 4. Open, for the coordinator: after a cut of seeds a row can earn a pass from three seeds of 4,000 steps (both makers)

The sentences. Protocol, section 6: "Cut first if time runs out, in this order: ... seeds
1 and 2 of Z (S3 is then 'not decided'); seeds 1 and 2 of N (S4 likewise)." Protocol, 4.2:
"Where an arm of a reading is not trained out, the reading is not given a word from the
runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once,
the rule of section 5 is applied to those". The queue trains seeds 1 and 2 of an arm again
where the arm is trained again, whatever the cut took (`run_queue.plan`, step 7b; your
`SILENCES.md`, C.2).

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
the cuts; the steps a row is read at and the two words of the guard "trained out".

One place where the two makers read differently and yours is the harder reading, now the
answer of the case `cut_6_N_trained_again_no_seeds`: a row calls no seeds where the number
of the cut took seeds 1 and 2 of one of its arms, though the queue trained three seeds of
that arm again with 4,000 steps (your `SILENCES.md`, A.11 (d)). The other making calls
seeds there and has to change.

## The planted faults

40 faults, one at a time, in a copy of your file that lived in memory (what each was and
which cases notice it: `compare/round1/faults.json`, under `b`). The folder `compare/round1`
also holds a copy of the other making and the texts of the faults planted in it: do not
open `a`, `faults.py` or `outputs.json.gz` there. 37 change a word or a number on at least one
case (every fault was tried on all 65 cases). Twelve of them were
noticed by no case of the 52 and are noticed by a new one: a difference that is decided
calls seeds; the rate e calls seeds; K2 passes S5 in its first form alone; S3 passes with
R less Z in one score and X less Z in the other; "either" for "both" in the fail of S3;
depth hurts in one form of K2; the rate e read on three seeds where five decide; S4-K, S5,
S1 or S2 never call (four faults); the sentences of a word said beside the guard's word.

Three cannot change any output and are no faults:

- "A d_i of exactly 0 counts" (`x >= 0` for `x > 0`). With n seeds no d_i lies further from
  the mean than (n - 1) / sqrt(n) standard deviations: 1.155 for three seeds, 1.789 for
  five. So "the mean is above twice the standard deviation" already puts every d_i above
  0 for up to five seeds, and the first condition of "counts" never decides.
- "A half of S4-K that was decided calls with the other": every difference of a half that
  passed or failed is itself decided, so it calls nothing.
- "S2x calls seeds": its word is never "not decided", so one change does not make it call.

One fault (the sentences of a word beside the guard's word) is noticed only by the other
making and by the making as it stands: the answers by construction list no sentences.

## The cases that are new

In `reading/records` (`write_cases.py`, `cases.json`, `digests_of_the_cases.json`,
`answers/work.py`, `answers/<case>.json`, `answers/WORKED.md`); no old case was changed, and
the digest of every old case is the one it had. `make_records.py`, `FORMAT.md` and
`SILENCES.md` of the records are as they were.

| case | what it is for |
|---|---|
| `guard_not_checked_N` | point 1 of this list |
| `guard_not_checked_Z_sentences` | a word of the guard carries no sentence of a word |
| `S3_e_not_decided_no_seeds` | the rate e calls no seeds |
| `S3_counts_in_different_scores` | R less Z counts in L only, X less Z in U only: no pass |
| `S3_stays_in_one_score` | R less Z stays in U only: no fail |
| `S3_five_seeds_e_on_five` | S3 called and decided on five seeds; the tests on e read five d_i |
| `S4K_depth_hurts_in_one_form` | depth hurts in one form only; a decided difference calls no seeds |
| `S4K_depth_calls_seeds` | a half of S4-K calls seeds for the three arms |
| `S5_K2_first_form_counts_alone` | K2 counts in its first form only, no label counts |
| `S1_calls_seeds`, `S2_calls_seeds`, `S5_calls_seeds` | each of these rows calls seeds |
| `cut_6_N_trained_again_no_seeds` | cut 6 with N trained again: no seeds are called |

Your tests take the cases from `cases.json`; run them again with the 65.

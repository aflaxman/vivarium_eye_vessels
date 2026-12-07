# The silences of the two makings and of the records, held against each other (round 3)

For the report. The tie rule is that of addendum 2 (its head): where two readings are equally
the text's, the harder one is taken, by which a pass of S1, S2, S3, S4, S4-K or S5 and the
words "shortcut" and "anatomy" are harder to earn; where two readings give "fail" and "not
decided", the word is "not decided" and both are given. Amendment A26 of the coordinator
(`three_d/exp1/COORDINATOR.md`, points 1 to 21) decided every place below that it names; for
each place this file gives what A26 decided. "A" is the making in `reading/a`, "B" the one
in `reading/b`. The places of the records are those of `reading/records/SILENCES.md` (43
places after this round).

## 1. Where the two makings took different readings

1. **What names a best rule** (protocol, 4.4; addendum 1, A.13; place 42 of the records, new).
   `rules/rules.json` names, for a number, a word that is no rule's, and `scores.json` holds
   an entry under the key that the word makes; in the harness's layout that is `prior` for
   `L.all` or `U.all`. A: the word names no best rule, and S1 and S2 cannot be read (its place
   B7). B: a text that is not empty is a name, and the rows are read against the entry (its
   part B, place 17, lists the empty text and what is no text, not this). In the case
   `best_rule_is_the_prior` B gives "pass" for S1 and for S2, with the sentences that a signal
   volume and a volume with random physics may be written. Harder: A's. The best rule is one
   of the seven rules ("The best rule for each number is the one with the highest score on
   eye 6006"), the prior by sample stands "beside the rules" and "reads no volume", and by B's
   reading a pass of S1 and of S2 is earned against that floor. A26 does not decide this
   place (its point 21 (b) decides the empty text; its point 19 (a) a best rule without a
   score). By addendum 2, section 4, point 4, both makings take the harder reading; the
   records have it as place 42, `FORMAT.md` in 1.3 and 2.11, and the coordinator confirms or
   turns it. The queue cannot write this state (`rules.best_rule` chooses among the keys that
   begin with `rule`).
2. **What "a helper that cannot be loaded" covers** (place 38; A26, points 19 (d) and 21
   (c): the making ends with an error, an exit code that is not 0, and writes no reading,
   whatever the records hold). Both end with exit code 1 and write nothing where the file is
   not there, is no Python, ends in an error while it is loaded, or has no name
   `caught_nine_in_ten`. They part in two states (`helper_states.json`):
   (a) the name `caught_nine_in_ten` of the file is no function. A goes on: exit code 0 and a
   reading in which S1 has its word (no number of the helper is asked where every difference
   counts) and the six other rows are rows that cannot be read, with "a record has a form
   that the harness does not write", which is not true of the record. B ends with exit code 1
   and writes none (its part B, place 19). Harder: B's: no word of a row comes from a reading
   that was made without the helper.
   (b) The file ends the process while it is loaded, with exit code 0. A ends with exit code
   0 and writes nothing; B ends with exit code 1 and writes nothing. The tie rule does not
   choose (no reading either way); the letter of A26, point 19 (d), asks an exit code that is
   not 0: B's.
   A26 decided the rule and not which states it covers; by addendum 2, section 4, point 4,
   both makings take the harder reading, the records have it as place 43 and in
   `FORMAT.md`, 2.1, and the coordinator confirms or turns it. Under the harness none of this can
   arise: the helper is named in `harness/reading.sha256` (A26, point 15), and a making that
   ends with exit code 0 and writes no file is refused by `print_scores.run_making` as well.

No other place was found where the two differ: on the 108 made-up cases they agree in every
name but in `best_rule_is_the_prior`; on 500 records changed at random outside the cases
(`outside.json`) they differ in none; on twenty records changed by hand where a best rule is
named or scored oddly (`by_hand.json`) they differ only where the best rule is a word that
is no rule's with an entry under its key.

## 2. Where both took the same reading, and it was not the harder one

None in this round. Place 35, which stood here in round 2, is read the harder way by both
now.

## 3. Where both took the same reading, and it is the harder one or A26 decided it

Both makings take the 41 places that the records listed before this round as the records
have them, place 35 among them now (a best rule that is named and has no score: the rows
that read it cannot be read, row by row; A26, points 19 (a) and 21 (a); both give the
answers of `best_rule_without_an_entry` and `best_rule_without_a_number`), and place 38
where the file of the helper is not there (A26, points 19 (d) and 21 (c)). In groups:

- **"Fail" against "not decided"** (places 4, 5, 9, 10, 21: the ends and the size of
  "within", the fail of S2 without a ceiling, the fail of S5 in K2's first form): both give
  "not decided" and the other word under `two_readings`, as the tie rule says; a row that is
  "fail" by the other reading calls no seeds (A26, point 1). For S2x no other reading is
  built (A26, point 10).
- **Seeds 3 and 4** (places 11, 21, 22, 23, 26, 34): both call by the row's own differences
  alone, not by the rate e, not by 2D-P beside, not by a score of S2 that is not read (A26,
  point 3), not after a cut of seeds 1 and 2 (A26, point 13), not for S2x. A half of S4-K
  that did not call keeps its word only where five seeds give the same (A26, point 2). Runs
  of seeds 3 and 4 are taken at the steps of the row and at no others, also where the arm
  has runs of step 11 at both steps (A26, points 5 and 17). Each is the harder way: no word
  on five seeds comes from runs or from a call that the texts do not give.
- **The guards** (places 12, 16, 24, 25, 29, 30, 33, 41): under a word of the guard no key
  holds a word of the reading (A26, point 14); `word_on_five_seeds` is the guard's word
  where the row has five seeds and null where it has none (A26, points 18 and 20 (c)); every
  arm of the row has to be trained out at 4,000 steps; "trained out: not checked" comes
  first. The harder way throughout.
- **Cuts** (places 17, 28): after a cut of seeds 1 and 2 the rows of that arm are "not
  decided" whatever runs stand (A26, point 13); with X cut S3 cannot pass. Both read a cut
  by its number, also where runs of the cut arm stand (A, place A11; B, part B, place 8):
  the harder way for S3.
- **A test needs three d_i on three seeds or five on five** (places 3, 36; A26, points 4 and
  19 (b)): both; no test on two or four d_i, nor on three of five. The harder way.
- **2D-P** (places 8, 19, 39): R as the row reads it, 2D-P at 4,000 steps where it was not
  trained out at 2,000 (A26, point 9); without runs of 4,000 steps its differences have no
  seeds (A26, point 20 (a)). 2D-P is read by no rule; A26 decided.
- **"Tubes teach more"** (place 14): said wherever N counts above R, beside a pass too (A26,
  point 8).
- **A row that cannot be read** (places 27, 37, 40): two keys and one of three sentences; a
  cut that is not a whole number written as one reads no row (A26, point 19 (c)); such a
  row holds no word of the guard (A26, point 20 (b)). Both.
- **The scorer, the arithmetic, the helper's digest, the recall of a rule** (places 1, 2, 31,
  32): as A26, points 7, 15 and 16, have them. The tie rule does not choose.
- **Which seeds `extra` and the sentences read where five seeds stand beside** (A, place
  A15; B, part B, place 12): the seeds that give `word` (FORMAT 2.7). So the word
  "shortcut" reads three seeds where S3 was decided on three, also where seeds 3 and 4 of R,
  Z and X stand. Addendum 2, section 4, point 4, has "where seeds 3 and 4 were trained for
  S3, the tests on e read five d_i too"; they are trained for S3 only where S3 called, and
  then `word` is of five seeds. The two readings part only where step 11 was started for S3
  without a call. The tie rule does not choose; the tests on e on five seeds stand under
  `comparisons_on_five_seeds` in every case.
- **A word in `trained_out.json` that is none of the three** (A, place A2; B reads it the
  same way): the row says "trained out: not checked". The harder way.
- **What is no number of a best rule** (A, place 35 of its part 2; B, part B, place 21):
  `NaN`, an infinite number, `null`, a truth value, a text, a list: the row that reads it
  cannot be read. Both; the harder way. A26, point 19 (a), says "no number" and no more.
- **An error of the helper in a call, after it was loaded** (A, place B4; B, part B, place
  20): an error of the reading of that row; the row has no word, with the third sentence of
  `FORMAT.md`, 2.11, and the other rows are given. Both. Not decided by A26; the tie rule
  does not choose (the row has no word either way). Where the function gives `NaN`, the
  number is `null` and the words are given, in both. Where the function ends the process in
  a call, both end with the exit code that it gave and write nothing; no text speaks of it,
  and with the frozen helper it cannot arise.

## 4. A fault that cannot be planted

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in "counts") changes no output of
either making, on any record. With n d_i of which one is 0 and none is below 0, the standard
deviation (n - 1) is at least the mean times the root of n, divided by n - 1 (the others
all equal): 0.87 times the mean for three d_i and 0.56 times for five. Twice that is
above the mean, so "the mean is above twice the standard deviation" fails by itself. The
strict "above 0" of section 5 is borne by its third condition with three and with five
seeds.

# The silences of the two makings and of the records, held against each other (round 2)

For the report. The tie rule is that of addendum 2 (its head): where two readings are equally
the text's, the harder one is taken, by which a pass of S1, S2, S3, S4, S4-K or S5 and the
words "shortcut" and "anatomy" are harder to earn; where two readings give "fail" and "not
decided", the word is "not decided" and both are given. Amendment A26 of the coordinator
(`three_d/exp1/COORDINATOR.md`, points 1 to 20) decided every place below that it names; for
each place this file gives what A26 decided. "A" is the making in `reading/a`, "B" the one
in `reading/b`. The places of the records are those of `reading/records/SILENCES.md` (41
places after this round).

## 1. Where the two makings took different readings

1. **A helper that cannot be loaded** (`protocol/power_of_the_rule.py`). A: the making ends
   with an error and writes no reading (its place B3). B: the making goes on; a row in which
   a difference does not count, and so needs what a "no" would have caught, comes out as a
   row that cannot be read ("a record has a form that the harness does not write"), a row
   in which every difference counts is given its word, and the exit code is 0 (no place in
   its list). The tie rule does not choose: neither earns a hoped-for word. A26, point 19
   (d), decided: A's. Under the harness it cannot arise (the helper is named in
   `harness/reading.sha256`, A26, point 15). Tried by running both from a place without the
   helper (`as_the_harness.json`, "without the helper").
2. **A best rule that is written as an empty text** in `rules/rules.json`. A: it is a name;
   the differences from that rule have d_i that are no numbers, and S1 and S2 are "not
   decided". B: it names no rule; S1 and S2 cannot be read. Harder: B's. A "not decided" of
   S1 says that S1 has not failed, by which a signal volume may still be written (protocol,
   section 5, row S1, "what follows"); no score bears that out. A26, points 12 and 19 (a),
   give the same end by either sentence: no rule is named, and no entry of the scores is
   its. Case: `best_rule_is_an_empty_text` (new).

No other place was found where the two differ: on the 106 made-up cases they agree in every
name but in that one case, and on the made-up records outside the cases (`outside.json`)
they differ only where a best rule is an empty text.

## 2. Where both took the same reading, and it was not the harder one

3. **A best rule that is named and has no score** (no entry `{rule}_{number}` under `rules`
   -> `main` of `scores.json`, or no number in it). Both: the d_i are no numbers and the
   row is "not decided" (A, place A7, reading (b); B, part B, place 10, reading (b)). The
   harder one is the other: the row cannot be read, for the reason of place 2. A26, point
   19 (a), decided so, and point 20 (d) says that both bring it to that in this round.
   Cases: `best_rule_without_an_entry`, `best_rule_without_a_number` (new). It is place 35
   of the records.

## 3. Where both took the same reading, and it is the harder one or A26 decided it

Both makings take the 33 places that the records listed before this round as the records
have them, and the eight that came with points 17, 19 and 20 of A26 but for place 35
(above) and, for B, place 38 (the helper). In groups:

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

## 4. A fault that cannot be planted

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in "counts") changes no output of
either making, on any record. With n d_i of which one is 0 and none is below 0, the standard
deviation (n - 1) is at least the mean times the root of n over n - 1: 0.87 times the mean
for three d_i and 0.56 times for five. Twice that is above the mean, so "the mean is above
twice the standard deviation" fails by itself. The strict "above 0" of section 5 is borne
by its third condition with three and with five seeds.

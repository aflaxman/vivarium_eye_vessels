# The silences of the two makings and of the records, held against each other (round 5)

For the report. The tie rule is that of addendum 2 (its head): where two readings are equally
the text's, the harder one is taken, by which a pass of S1, S2, S3, S4, S4-K or S5 and the
words "shortcut" and "anatomy" are harder to earn; where two readings give "fail" and "not
decided", the word is "not decided" and both are given. Amendment A26 of the coordinator
(`three_d/exp1/COORDINATOR.md`, points 1 to 24) decided every place below that it names; for
each place this file gives what A26 decided. "A" is the making in `reading/a`, "B" the one
in `reading/b`. The places of the records are those of `reading/records/SILENCES.md` (50
places after this round: 44 to 47 now say what point 24 of A26 decided, and 48 to 50 are
new).

By point 24 (d) of A26, from this round on a place where the two makings part that A26 does
not decide, and that no record of the queue and no run under the harness can reach, is no
finding for either making and adds no case: it is listed here, with the two readings and the
harder one, and the makings stay as they are. Part 1 has the one such place.

## 1. Where the two makings took different readings

1. **A name that the helper's file gives only when it is asked** (A26, point 24 (b): "what
   stands under the name caught_nine_in_ten in protocol/power_of_the_rule.py is taken only if
   it is a function of Python defined in that file (a def)"; place 50 of the records, new).
   The state: the file in the helper's place has no name `caught_nine_in_ten` of its own; it
   has a `__getattr__` that hands out, to whoever asks the file for that name, a function
   that a `def caught_nine_in_ten` in that file made. A asks the file for the name as any
   caller would, is given the function, finds it to be a `def` of that name in that file,
   and reads with it: exit code 0 and a reading. B looks at what stands in the file under
   the name, finds nothing, and ends with exit code 1 and no reading
   (`helper_states.json`, the state "the file gives the name only when it is asked").
   Harder: B's. By A's reading rows are given their words by a function that does not stand
   under the name in the file; by B's no reading is made. A26 does not decide it: "what
   stands under the name" speaks for B's reading, "a function of Python defined in that file
   (a def)" is true of what A is handed. No record of the queue and no run under the harness
   can reach it: the frozen helper is held by its digest before a making is run (A26, point
   15), and it has a plain `def caught_nine_in_ten` and no `__getattr__`. So it is no finding
   and has no case; both makings stay as they are.

No other place was found where the two differ. On the 115 made-up cases they agree in every
name; `outside.json`, `by_hand.json`, `names.json` and `helper_states.json` say on which
records and states outside the cases they were held against each other.

The two places of round 4 (the digits of a rule's word; what a function of the helper's file
is: places 44 and 46) are read alike by both now, and point 24 of A26 decided both.

## 2. Where both took the same reading, and it is not the harder one

None. The place of round 4 (which numbers a rule's word may hold: place 45) was decided by
A26, point 24 (a), the harder way, and both makings follow: `rule0`, `rule8` and `rule10`
name no best rule.

## 3. Where both took the same reading, and A26 does not decide the place

1. **A file in the helper's place that asks Python for the end of the process while it is
   loaded** (`sys.exit`, `raise SystemExit`; place 48 of the records, new; A, place B13; B,
   part B, place 24, last paragraph). A26, points 22 (c) and 23: a helper that "ends the
   process while it is loaded" is a helper that cannot be loaded, "an error and no reading".
   A26, point 24 (c): a helper that ends the process "while it is loaded or in a call, ends
   the making with the exit code that the helper gave, 0 among them ... No making can do
   otherwise". (a) Point 24 (c) holds for every end while the file is loaded: exit code 0
   where the file named 0. (b) Point 24 (c) speaks of what no making can do otherwise
   (`os._exit`); where Python hands the end to the making, points 22 (c) and 23 hold: an
   error. Both take (b): exit code 1 and no reading, whatever code the file named
   (`helper_states.json`). The tie rule does not choose: no reading is written by either
   reading. Under the harness it cannot arise.
2. **What "a function of Python defined in that file (a def)" covers** (A26, point 24 (b);
   place 49 of the records, new; A, place B12; B, part B, place 23). A function that `lambda`
   makes; a `def` of another name that the file puts under the name, also where it was given
   the name afterwards; a `def` of that name that the file made from a text under another
   file's name; a function of another file under the name. (a) Each is a function of Python
   under the name: taken. (b) Only what a `def` of that name in the helper's own file made
   is taken. Both take (b), the harder one: in each of these states both end with exit code
   1 and write no reading. A `def` of that name within a `def` or a class of the file, and
   one that the file made from a text under its own file name, are taken by both. Under the
   harness none can arise.

## 4. Where both took the same reading, and it is the harder one or A26 decided it

Both makings take the 47 places that the records listed before this round as the records
have them now. In groups (the groups of round 4; what changed since is said in each):

- **"Fail" against "not decided"** (places 4, 5, 9, 10, 21: the ends and the size of
  "within", the fail of S2 without a ceiling, the fail of S5 in K2's first form): both give
  "not decided" and the other word under `two_readings`, as the tie rule says; a row that is
  "fail" by the other reading calls no seeds (A26, point 1). For S2x no other reading is
  built (A26, point 10).
- **Seeds 3 and 4** (places 11, 21, 22, 23, 26, 34): both call by the row's own differences
  alone, not by the rate e, not by 2D-P beside, not by a score of S2 that is not read (A26,
  point 3), not after a cut of seeds 1 and 2 (A26, point 13), not for S2x. A half of S4-K
  that did not call keeps its word only where five seeds give the same (A26, point 2). Runs
  of seeds 3 and 4 are taken at the steps of the row and at no others (A26, points 5 and
  17). Each is the harder way.
- **The guards** (places 12, 16, 24, 25, 29, 30, 33, 41): under a word of the guard no key
  holds a word of the reading (A26, point 14); `word_on_five_seeds` is the guard's word
  where the row has five seeds and null where it has none (A26, points 18 and 20 (c)); every
  arm of the row has to be trained out at 4,000 steps; "trained out: not checked" comes
  first. The harder way throughout.
- **Cuts** (places 17, 28): after a cut of seeds 1 and 2 the rows of that arm are "not
  decided" whatever runs stand (A26, point 13); with X cut S3 cannot pass. Both read a cut
  by its number, also where runs of the cut arm stand.
- **A test needs three d_i on three seeds or five on five** (places 3, 36; A26, points 4 and
  19 (b)): both.
- **2D-P** (places 8, 19, 39): R as the row reads it, 2D-P at 4,000 steps where it was not
  trained out at 2,000 (A26, point 9); without runs of 4,000 steps its differences have no
  seeds (A26, point 20 (a)).
- **"Tubes teach more"** (place 14): said wherever N counts above R, beside a pass too (A26,
  point 8).
- **A row that cannot be read** (places 27, 35, 37, 40): two keys and one of three
  sentences; a best rule without a score, row by row (A26, points 19 (a) and 21 (a)); what
  is no number (A26, point 22 (b)); a cut that is not a whole number written as one (A26,
  point 19 (c)); no word of the guard in such a row (A26, point 20 (b)). Both.
- **What names a best rule** (places 42, 44, 45): one of the seven words `rule1` to `rule7`,
  spelled exactly so, and nothing else (A26, point 24 (a), in the place of the form of
  point 22 (a)). Both changed in their fourth mend. Each of the seven is read by both (the
  case `best_rules_are_four_other_rules`, which the queue can write, and the cases that name
  `rule3`, `rule6` and `rule7`). The prior, the empty text, `rule07`, `rule0`, `rule8`,
  `rule10`, a rule's word with a letter, a blank or a line end after it or a blank before
  it, a capital letter, a sign, a digit of another script and what is no text name none, in
  both (`names.json`; the cases `best_rule_is_the_prior`, `best_rule_is_an_empty_text`,
  `best_rule_with_a_leading_zero`, `best_rule_with_a_line_end`, `best_rule_is_rule8`,
  `best_rule_is_rule10`, `best_rule_is_rule0`, `best_rule_with_a_blank_before`).
- **A helper that cannot be loaded** (places 38, 43, 46): the file is not there, is no
  Python, ends in an error or asks for the end of the process while it is loaded, has no
  name `caught_nine_in_ten`, or what stands under the name is no function that a `def` of
  that name in that file made (a number, a text, nothing, a class, an object that can be
  called, a built-in, a function with some arguments set, a function that `lambda` makes):
  both end with exit code 1 and write no reading, whatever the records hold (A26, points 19
  (d), 21 (c), 22 (c), 23 and 24 (b)). Both changed in their fourth mend.
- **An error of the helper in a call, after it was loaded** (A, place B4; B, part B, place
  20): the row that asked for it cannot be read, with the fixed sentence and the error
  printed, and the other rows are given (A26, point 22 (c)). Both. Where the function gives
  `NaN` or an infinite number, the number is `null` and the words are given, in both; a
  truth value is read as the number 1.0 or 0.0 by both.
- **A helper that ends the process and cannot be stopped from it** (place 47; A, places B9
  and B10; B, part B, place 24): the file ends the process at once while it is loaded
  (`os._exit`), or the function ends it in a call (`sys.exit`, `os._exit`). Both makings end
  with the exit code that the helper gave, 0 among them, and write no reading
  (`helper_states.json`). A26, point 24 (c), decided it so: "an exit code that is not 0" of
  point 19 (d) does not hold in that one state. FOR THE REPORT, as point 24 (c) asks: a
  making that ends with exit code 0 and without a reading has not read; under the harness
  the state cannot arise, and `print_scores.run_making` refuses a making that wrote no file
  whatever its exit code.
- **The scorer, the arithmetic, the helper's digest, the recall of a rule** (places 1, 2, 31,
  32): as A26, points 7, 15 and 16, have them. The tie rule does not choose.
- **Which seeds `extra` and the sentences read where five seeds stand beside**: the seeds
  that give `word` (FORMAT 2.7; A26, point 21, for the report). Both.
- **A word in `trained_out.json` that is none of the three**: "trained out: not checked", in
  both. The harder way.

## 5. A fault that cannot be planted

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in "counts") changes no output of
either making, on any record. With n d_i of which one is 0 and none is below 0, the standard
deviation (n - 1) is at least the mean times the root of n, divided by n - 1 (the others
all equal): 0.87 times the mean for three d_i and 0.56 times for five. Twice that is
above the mean, so "the mean is above twice the standard deviation" fails by itself. The
strict "above 0" of section 5 is borne by its third condition with three and with five
seeds. It was planted in both makings again in this round, and no case notices it.

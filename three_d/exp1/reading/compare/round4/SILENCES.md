# The silences of the two makings and of the records, held against each other (round 4)

For the report. The tie rule is that of addendum 2 (its head): where two readings are equally
the text's, the harder one is taken, by which a pass of S1, S2, S3, S4, S4-K or S5 and the
words "shortcut" and "anatomy" are harder to earn; where two readings give "fail" and "not
decided", the word is "not decided" and both are given. Amendment A26 of the coordinator
(`three_d/exp1/COORDINATOR.md`, points 1 to 23) decided every place below that it names; for
each place this file gives what A26 decided. "A" is the making in `reading/a`, "B" the one
in `reading/b`. The places of the records are those of `reading/records/SILENCES.md` (47
places after this round: 44 to 47 are new, and 42 and 43 now say what points 22 and 23 of
A26 decided).

## 1. Where the two makings took different readings

1. **The digits of a rule's word** (A26, point 22 (a): "THE NAME OF A BEST RULE is the word
   'rule' and digits, as the harness names its rules (rules.py: rule1 to rule7). Any other
   word under best_rule names no best rule"; place 44 of the records, new).
   `rules/rules.json` names, for a number, the word `rule` and digits that begin with a zero
   (`rule07`, `rule00`, `rule007`), and `scores.json` holds an entry under the key that the
   word makes. A: any digits make a name (its pattern is `rule` and one digit or more), and
   the rows are read against that entry: in the case `best_rule_with_a_leading_zero` A gives
   "pass" for S1 and for S2. B: the digits are those of a number as a record writes it,
   without a zero before it (its part B, place 22, second place): S1 and S2 cannot be read.
   Harder: B's. The harness writes a rule as `rule` and its number (`rules.py`,
   `f"rule{rule}"`), never with a zero before it; `FORMAT.md`, 1.3, has "the digits of the
   rule's number"; and by A's reading a pass of S1 and of S2 is read from an entry that the
   harness cannot write. A26 does not decide this place: point 22 (a) can be read both ways
   (by "digits" alone, or with "as the harness names its rules"). By addendum 2, section 4,
   point 4, both makings take the harder reading; the records have it as place 44, in
   `FORMAT.md`, 1.3, and in the case; the coordinator confirms or turns it. The queue cannot
   write this state.
2. **What a function of the helper's file is** (A26, point 22 (c): "A helper that loads
   without its function ... is a helper that cannot be loaded"; point 23: "a helper whose
   function is no function"; protocol, section 5: "function `caught_nine_in_ten(spread,
   margin, n)`"; place 46 of the records, new). The name `caught_nine_in_ten` of the file can
   be called and is no function: an object with a call, a class, a built-in function, a
   function with some arguments set. A: only a function (one that `def` or `lambda` makes)
   is the helper; in these four states it ends with exit code 1 and writes no reading (its
   place B8). B: whatever can be called is the helper; it ends with exit code 0 and writes a
   reading with the words of the base (`helper_states.json`). Harder: A's: no word of a row
   comes from a reading that was made with something else than the function of the frozen
   file; it is also the letter of point 23. A26 does not name these states. By addendum 2,
   section 4, point 4, both take the harder reading; the records have it as place 46 and in
   `FORMAT.md`, 2.1; the coordinator confirms or turns it. Under the harness it cannot arise
   (A26, point 15: the helper is held by its digest).

The two places of round 3 (what names a best rule; what "a helper that cannot be loaded"
covers: places 42 and 43) are read alike by both now, and points 22 and 23 of A26 decided
both as the records had taken them.

No other place was found where the two differ: on the 110 made-up cases they agree in every
name but in `best_rule_with_a_leading_zero`; `outside.json`, `by_hand.json`, `names.json` and
`helper_states.json` say on which records and states outside the cases they were held
against each other and where they part (only in the two places above).

## 2. Where both took the same reading, and it is not the harder one

1. **Which numbers a rule's word may hold** (protocol, 4.4: "Seven rules without learning";
   A26, point 22 (a); place 45 of the records, new; A, place B7; B, part B, place 22, first
   place). `rules/rules.json` names `rule10`, `rule8` or `rule0`, and `scores.json` holds an
   entry under its key. Both read the rows against that entry: the word has the form that
   point 22 (a) gives ("the word 'rule' and digits"), and the list of the comparison of round
   3 said in words that `rule10` with an entry of its own would be read. The harder reading
   is that only `rule1` to `rule7` name a best rule: the rules are seven (`rules.py`, `RULES`),
   and by the form a pass of S1 could be read against an entry that is none of theirs. It is
   not taken, because A26 gives the name by its form; B's maker built it, tried it and put
   it back (`reading/mend_b_round3.json`). The coordinator confirms or turns it. If it is
   turned, each making changes one pattern, and place 1 of part 1 falls with it (`rule07` is
   none of `rule1` to `rule7`). The queue cannot write this state.

## 3. Where both took the same reading, and it is the harder one or A26 decided it

Both makings take the 43 places that the records listed before this round as the records
have them. In groups (the groups of round 3; what changed since is said in each):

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
  is no number (A26, point 22 (b): an infinite value, a value that is not a number, a truth
  value, a text, an entry that is no object); a cut that is not a whole number written as
  one (A26, point 19 (c)); no word of the guard in such a row (A26, point 20 (b)). Both.
- **What names a best rule** (place 42): the word `rule` and digits; any other word names
  none, the prior among them, also with an entry under its key, and the empty text (A26,
  points 21 (b), 22 (a) and 23). Both now; B changed in its third mend. A rule's word with
  something after it (a letter, a blank, a line end), a capital letter, a sign, a digit of
  another script: no name, in both (`names.json`; the case `best_rule_with_a_line_end`).
- **A helper that cannot be loaded** (places 38, 43): the file is not there, is no Python,
  ends in an error or ends the process (`sys.exit`) while it is loaded, has no name
  `caught_nine_in_ten`, or that name is a number, a text or nothing: both end with exit code
  1 and write no reading, whatever the records hold (A26, points 19 (d), 21 (c), 22 (c) and
  23). A changed in its third mend.
- **An error of the helper in a call, after it was loaded** (A, place B4; B, part B, place
  20): the row that asked for it cannot be read, with the fixed sentence and the error
  printed, and the other rows are given (A26, point 22 (c)). Both. Where the function gives
  `NaN` or an infinite number, the number is `null` and the words are given, in both; a
  truth value is read as the number 1.0 or 0.0 by both.
- **A helper that ends the process and cannot be stopped from it** (place 47, new; A, places
  B9 and B10): the file ends the process at once while it is loaded (`os._exit`), or the
  function ends it in a call (`sys.exit`). Both makings end with the exit code that the
  helper gave and write no reading (`helper_states.json`). With the exit code 0 that is not
  "an exit code that is not 0" (A26, point 19 (d)); no making can catch the first, and for
  the second both took the reading by which no row is given a word. The tie rule does not
  choose between two exit codes where no reading is written. Not decided by A26. Under the
  harness neither can arise, and `print_scores.run_making` refuses a making that wrote no
  file.
- **The scorer, the arithmetic, the helper's digest, the recall of a rule** (places 1, 2, 31,
  32): as A26, points 7, 15 and 16, have them. The tie rule does not choose.
- **Which seeds `extra` and the sentences read where five seeds stand beside**: the seeds
  that give `word` (FORMAT 2.7; A26, point 21, for the report). Both.
- **A word in `trained_out.json` that is none of the three**: "trained out: not checked", in
  both. The harder way.

## 4. A fault that cannot be planted

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in "counts") changes no output of
either making, on any record. With n d_i of which one is 0 and none is below 0, the standard
deviation (n - 1) is at least the mean times the root of n, divided by n - 1 (the others
all equal): 0.87 times the mean for three d_i and 0.56 times for five. Twice that is
above the mean, so "the mean is above twice the standard deviation" fails by itself. The
strict "above 0" of section 5 is borne by its third condition with three and with five
seeds.

"A zero before the number of a rule is taken for its name" cannot be planted in making A:
it is what A does as it stands (part 1, place 1). Planted in B it is noticed by the case
`best_rule_with_a_leading_zero`.

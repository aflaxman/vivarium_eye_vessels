# For the maker of `reading/a`: what round 3 of the comparison asks

Both makings were run from copies (`a/read.py`, SHA-256 6c207ad7...48718d65) on every made-up
case, each case made anew by `records/make_records.py`. They were held against each other by
the rule of the harness (words and truth values the same, numbers to 1e-9, lists of one
length and order, an entry that one alone has is a difference) and against the answers by
construction. Both were read whole against section 5 of the protocol as the addenda have it
and against amendment A26 of the coordinator, which has 21 points now (point 21 was added at
16:38 UTC; read it to its last line). 82 faults were planted in a copy of `a/read.py`, one at
a time.

Where it stands. The records hold 108 cases: the 106 that you tried and two new ones (listed
at the end). Your making gives the answer by construction in all 108. It agrees with the other
making in every name in 107; in the one case where the two differ (`best_rule_is_the_prior`)
yours gives the answer. Of the 82 planted faults 81 are noticed by a case; the one that is
left cannot change any output (said at the end).

Two points. Neither arises on a record that the queue can write or under the harness, where
the helper is named in `harness/reading.sha256`. But A26 decided what a making does without
its helper, and in two states of the helper your making does something else.

## 1. A file in the helper's place that does not give the function: the making ends with an error and writes no reading

The sentences. A26, point 19 (d): "A HELPER THAT CANNOT BE LOADED
(protocol/power_of_the_rule.py): the making ends with an error (an exit code that is not 0)
and writes no reading. Under the harness this cannot arise (point 15)." A26, point 21 (c): "A
MAKING THAT CANNOT LOAD THE HELPER ends with an error whatever the records hold (FORMAT 2.1 as
the comparison wrote it): the helper is loaded before a row is read, also where no difference
would need a number of it and where no row can be read." Protocol, section 5, what a "no" is
worth: "It is found by simulating the test: `protocol/power_of_the_rule.py`, function
`caught_nine_in_ten(spread, margin, n)`". `FORMAT.md`, 2.1: a making "loads
`three_d/exp1/protocol/power_of_the_rule.py` from its place ... and calls
`caught_nine_in_ten`"; "A making that cannot load the helper ends with an error (an exit code
that is not 0) and writes no reading, whatever the records hold", and, as it stands now: "The
helper is the function `caught_nine_in_ten` of that file: it is not loaded either where the
file gives no function of that name, or ends in an error or ends the process while it is
loaded (`SILENCES.md`, 43)." Addendum 2, section 4, point 4: "Where section 5 is silent and
the two makers read it differently, both take the harder reading (the tie rule of the
head)". A26 says what a making does where it cannot load the helper, not which states that
covers: the two makings read it differently, the records have it as place 43 of
`SILENCES.md` now, and the coordinator confirms or turns it.

The case. No made-up record shows it, as point 21 says of point 19 (d). Each making was copied
to a place where another file stands at `../../protocol/power_of_the_rule.py`, and run on the
case `all_pass` as the harness runs a making (`compare/round3/helper_states.py`; what was
found: `compare/round3/helper_states.json`). The frozen helper was not touched.

Two states in which your making does not do what the sentences ask:

- **`caught_nine_in_ten` of the file is no function** (the file holds
  `caught_nine_in_ten = 0.1`).
  Your making gives: exit code 0 and a file of `--out` with seven rows. S1 has its word,
  "pass": every difference that it reads counts, so no number of the helper is asked for.
  The six other rows are
  `{"word": null, "not_read_because": "a record has a form that the harness does not write"}`.
  The record is as the harness writes it; the sentence is not true of it.
  The text asks: an exit code that is not 0, and no file of `--out`. The helper is the
  function `caught_nine_in_ten` of that file. Where the file gives no function of that name
  the helper is not loaded, and that is found before a row is read, whatever the records
  hold. The other making ends with exit code 1 here and writes no file. By the tie rule the
  harder reading is that one too: no word of a row, and no "pass" of S1, comes from a reading
  that was made without the helper.
- **The file ends the process while it is loaded, with exit code 0** (the file holds
  `import sys` and `sys.exit(0)`).
  Your making gives: exit code 0 and no file of `--out`.
  The text asks: an exit code that is not 0. The other making ends with exit code 1 here.
  (Where the file ends the process with exit code 3, your making ends with 3: that is an
  exit code that is not 0.)

What your making does as the sentences ask, held by the same run: the file is not there; it
is no Python; it ends in an error while it is loaded; it has no name `caught_nine_in_ten`. In
each: exit code 1 and no file. And where the two makings do the same: the function fails in a
call (the row has no word, with the third sentence; the other rows are given); the function
gives `NaN` (`caught_nine_in_ten` is `null`; every word is given); the function gives a text
(as a call that fails).

## 2. Your `SILENCES.md` and your tests follow point 1

- Its head says that A26 has twenty points. It has 21: point 21 (16:38 UTC) decided that
  point 19 (a) is read row by row, that an empty text names no rule, that the helper is
  loaded before a row is read whatever the records hold, and that the answers hold no
  sentences. Your making does all four.
- Part 2 speaks of forty-one places of the records. There are 43. Place 42 is "what names a
  best rule": your place B7, with the reading that you took. Place 43 is what "a helper
  that cannot be loaded" covers: point 1 above. A26 decides neither; the coordinator
  confirms or turns them.
- B3 and place 38 say what your making does where the helper cannot be loaded. They do not
  say what "cannot be loaded" covers; after point 1 it covers the two states above.
- A test of your own for each of the two states of point 1.

## What changed in the records (read `reading/records/CHANGED_BY_A26.md`, part 7)

`FORMAT.md`: the head; 1.3 (a best rule is one of the rules, its word is `rule` and the digits
of its number; an empty text names no rule, A26, point 21 (b); a word that is no rule's names
none: the prior by sample stands beside the rules); 2.1 (what a helper that cannot be loaded
covers); 2.11, the third sentence of the table (as 1.3, in its bracket). `SILENCES.md`: places
42 and 43. `make_records.py`: a case can plant
`rules_beside`, entries that the scores of the rules hold under a key which the harness does
not write. Two new cases, each with its answer and its working in `answers/WORKED.md`:

| case | for | your making |
|---|---|---|
| `best_rule_is_the_prior` | what names a best rule (`SILENCES.md`, 42; not decided by A26): `rules/rules.json` names `prior` as the best rule of `L.all`, and `scores.json` holds the entry `prior_L.all` (`L.all` 0.15). S1 and S2 cannot be read. The two makings differ here | gives the answer |
| `best_rule_is_an_empty_text_with_an_entry` | A26, point 21 (b), and a planted fault that no case noticed (an empty text taken for the name of a best rule): the best rule of `L.all` is written `""` and an entry `_L.all` stands under `rules` -> `main`. S1 and S2 cannot be read | gives the answer |

The 106 cases that stood have the digests they had, and their answers the bytes they had.

A choice of the comparison that the coordinator may turn: the answer of
`best_rule_is_the_prior` is the reading of your place B7 (a word that is no rule's names no
best rule). It is the harder reading by the tie rule: by the other one S1 and S2 pass against
a floor that reads no volume. If the coordinator turns it, the case and its answer change, and
this list would name your making, not the other one. Point 1 above rests on a choice of the
same kind (place 43): if the coordinator reads "cannot be loaded" as a file that cannot be
read and no more, point 1 falls.

## What was held and found right

Read against the texts, sentence by sentence of section 5 as the addenda have it: the three
words (every d_i above 0, the mean above m, the mean above twice the standard deviation; "at
or below" for "stays"; the ends and the size of "within" the harder way, with the other
reading given); the standard deviation with n - 1; exact arithmetic on the decimal numbers;
seeds 3 and 4 (the row "not decided", a difference of its own that is not decided with a
standard deviation above half its margin; the arms of addendum 2, section 4, point 4; none for
S2x, for the rate e, for 2D-P beside, for a score of S2 that is not read, after a cut, under
the guard, or where the row fails by the other reading of a place; no third round; a word
decided on three seeds stands; S4-K half by half; the runs of step 11 at the steps of the row
and at no others); what a "no" is worth; the three guards, each where it applies; every cell
of the table as addendum 1 (A.9, A.10) and addendum 2 (6.3) have it; the sentences by name and
in the order of `FORMAT.md`, 2.9 (all 55 are said in some case); the cuts; "trained out" and
the runs of 4,000 steps; a best rule without a score, row by row (A26, points 19 (a) and 21
(a)); the keys of a row and of a difference in the order of 2.3. Beyond point 1 no place was
found where your making does something that no sentence asks.

As the harness runs a making (a process of its own, started in the folder of the file, nice
15, two threads, the frozen helper called for real): exit code 0 on the 28 cases tried
(both new ones among them), the same output as in memory, and every file of the made-up runs
directory left as it was. From a place without the helper: exit code 1, no file.

Outside the cases, on records changed by hand where a best rule is named or scored oddly
(`compare/round3/by_hand.json`), the two makings differ only where the best rule is a word
that is no rule's and the scores hold an entry under its key; there yours takes the harder
reading.

## The planted fault that no case can notice

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in the test "counts"): with three or
five d_i of which one is 0 and none below 0, twice the standard deviation is above the mean
(at least 1.73 times the mean for three d_i, 1.12 times for five), so the test fails by its
third condition whatever the first says. It changes no output on any record and is no
fault.

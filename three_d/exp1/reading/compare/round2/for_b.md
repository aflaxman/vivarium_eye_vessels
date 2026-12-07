# For the maker of `reading/b`: what round 2 of the comparison asks

Both makings were run from copies (`b/read.py`, SHA-256 a75fdb58...432d9189) on every
made-up case, held against each other by the rule of the harness (words and truth values the
same, numbers to 1e-9, lists of one length and order, an entry that one alone has is a
difference) and against the answers by construction. They were read against the three fixed
texts and against amendment A26 of the coordinator, all twenty points (`COORDINATOR.md`;
points 17 to 20 were added between 14:23 and 15:49 UTC). 72 faults were planted in a copy of
`b/read.py`, one at a time.

Where it stands. The records hold 106 cases: the 93 that you tried, and thirteen new ones
(listed at the end). On the 93 your making gives every answer by construction and agrees
with the other making in every name. On the thirteen new ones it gives the answer in eleven
and differs from it in two; both are point 1 below. In one new case the two makings differ,
and there yours gives the answer. Of the 72 planted faults 71 are noticed by a case; the
one that is left cannot change any output (said at the end).

Three points. None arises on a record that the queue can write or under the harness, but
A26 decided each, and the harness holds the two makings against each other name by name.

## 1. A best rule that is named and has no score: the row cannot be read

The sentences. A26, point 19 (a): "Where rules/rules.json names a best rule for a number
that a row reads and scores.json has no entry for that rule, or no number, under rules ->
main, the row is read as where rules.json names no best rule for that number (FORMAT 2.11;
point 18): S1 and S2 cannot be read, with 'word: null' and the third sentence of point 12. A
'not decided' of S1 says that S1 has not failed, and no score bears that out." A26, point 20
(d): "BOTH MAKINGS read point 19 (a) the other way when they were brought to this amendment
(d_i null and 'not decided' for a best rule without a score): each brings it to point 19 (a)
in the next round." `FORMAT.md`, 2.11, third sentence of its table, as it stands now: a row
cannot be read where `rules/rules.json` "is not there, or names no best rule for a number
that the row reads (S1 reads the four numbers, S2 `L.all` and `U.all`), or names one for
which `scores.json` has no entry `{best}_{number}` under `rules` -> `main` or no number
`{number}` in that entry". Protocol, section 5, row S1, what follows: "Not decided: S1 has
not failed, so by step 9 of the plan a signal volume may still be written if S2 passes and
the checks hold".

The cases (both new):

- `best_rule_without_an_entry`: `rules/rules.json` names `rule7` for `L.all`, and
  `scores.json` has no entry `rule7_L.all` under `rules` -> `main`.
  Your making gives: S1 `word` "not decided", with `R-rule.L.all` and `H-rule.L.all` of `n`
  3 and `d` [null, null, null], and the sentence `S1.not_decided.has_not_failed`; S2 `word`
  "not decided", `word_of_the_score.L` "not read: H is no ceiling".
  The text asks: S1 and S2 are each exactly
  `{"word": null, "not_read_because": "a record has a form that the harness does not write"}`.
  The other five rows are given as they are.
- `best_rule_without_a_number`: the entry `rule6_L.capillary` stands and its score
  `L.capillary` is no number (`NaN`).
  Your making gives: S1 `word` "not decided" (`R-rule.L.capillary` with `d` [null, null,
  null]), with `S1.not_decided.has_not_failed`.
  The text asks: S1 cannot be read, the same two keys. S2 reads the best rules of `L.all`
  and `U.all` alone and is given: "pass" (your making gives that).

What the rule is, for every number that the row reads (S1: `L.all`, `L.capillary`, `U.all`,
`U.capillary`; S2: `L.all`, `U.all`): `rules/rules.json` -> `best_rule` -> `{number}` is a
text that is not empty (your making has that; the case `best_rule_is_an_empty_text`, new,
which it gives already); `scores.json` -> `rules` -> `main` holds the entry
`{best}_{number}`; and `{number}` in that entry is a number (not absent, not `NaN`). Where
one of the three fails, the row cannot be read, with the third sentence. The numbers beside
in the same entry (the rows "wide" and "capillary", the recalls) do not decide this: where
they are missing they are `null`, as 2.3 has it. It comes before the guard: a row that
cannot be read holds no word of the guard (A26, point 20 (b); the case
`no_rules_json_and_H_without_twin`, which your making gives already).

## 2. A helper that cannot be loaded: the making ends with an error and writes no reading

The sentence. A26, point 19 (d): "A HELPER THAT CANNOT BE LOADED
(protocol/power_of_the_rule.py): the making ends with an error (an exit code that is not 0)
and writes no reading. Under the harness this cannot arise (point 15)." `FORMAT.md`, 2.1, as
it stands now: "A making that cannot load the helper ends with an error (an exit code that
is not 0) and writes no reading, whatever the records hold". Protocol, section 5, what a
"no" is worth: "Beside every 'stays at or below', every 'within' and every 'not decided'
the report prints the smallest true difference that the test 'counts' would have caught
nine times in ten".

The case. No made-up record shows it. Your making was copied to a place from which
`../../protocol/power_of_the_rule.py` is not found and run on the case `all_pass`, as the
harness runs a making (`as_the_harness.json`, "without the helper, on all_pass").

Your making gives: exit code 0 and a file of `--out` with seven rows. S1 has its word,
"pass": every difference that it reads counts, so no number of the helper is asked for. The
six other rows are
`{"word": null, "not_read_because": "a record has a form that the harness does not write"}`:
the helper was first asked for inside the reading of a row, and the error of loading it was
taken for an error of that row. The other making ends with exit code 1 here and writes no
file.

The text asks: an exit code that is not 0, and no file of `--out`. The helper is loaded
before a row is read, whatever the records hold (also where no difference would need it),
and an error of loading it is not an error of a row.

## 3. Your `SILENCES.md` and your tests follow points 1 and 2

- Part B, place 10, took reading (b); A26, point 19 (a), decided (a). It is place 35 of the
  records' list now.
- Your list has no place for a helper that cannot be loaded; it is place 38 of the records
  (A26, point 19 (d)).
- Part C, place 2, says that `FORMAT.md`, 1.6, and A26 (17) differ and that the records hold
  no case with runs of both steps for one arm. They do not differ any more, and the case is
  `step_11_two_rows_at_different_steps`, which your making gives.
- The records list 41 places now: 34 to 41 are those of points 17, 19 and 20 of A26. Your
  making takes 34, 36, 37, 39, 40 and 41 as A26 has them already.
- A test of your own that holds "not decided" for a best rule without a score holds the
  reading that A26 turned.

## What changed in the records (read `reading/records/CHANGED_BY_A26.md`, part 6)

`FORMAT.md`: 1.6 (point 17), 2.1 (19 (d)), 2.2 (19 (b)), 2.4 (20 (a)), 2.7 (17), 2.11 (19
(a), 19 (c), 20 (b)). `SILENCES.md`: places 34 to 41. Thirteen new cases, each with its
answer and its working in `answers/WORKED.md`:

| case | for | your making |
|---|---|---|
| `step_11_two_rows_at_different_steps` | A26 (17): R has runs of step 11 at both steps; S1 finds its five seeds at 4,000 steps, S4 at 2,000 | gives the answer |
| `best_rule_without_an_entry` | A26 (19 (a)) | point 1 |
| `best_rule_without_a_number` | A26 (19 (a)) | point 1 |
| `best_rule_is_an_empty_text` | A26 (12, 19 (a)); the two makings differ here | gives the answer |
| `five_seeds_asked_three_d_i` | A26 (19 (b)) | gives the answer |
| `cut_written_as_3.0` | A26 (19 (c)) | gives the answer |
| `cut_written_as_true` | A26 (19 (c)) | gives the answer |
| `2D-P_not_trained_out_without_runs_of_4000` | A26 (20 (a)) | gives the answer |
| `no_rules_json_and_H_without_twin` | A26 (20 (b)) | gives the answer |
| `S4K_wiring_stays_in_one_form` | a planted fault that no case noticed: 'either' for 'both' in the fail of the wiring half | gives the answer |
| `S2x_within_in_one_score` | a planted fault that no case noticed: 'either' for 'both' in the sentence of S2x on random physics | gives the answer |
| `S1_fail_in_U` | two sentences of `FORMAT.md`, 2.9, that no case said, and a planted fault that no case noticed (the fail of S1 read in L alone): S1 fails in U | gives the answer |
| `S1_nothing_to_learn_in_U` | the same for "the held family leaves nothing to learn" in U | gives the answer |

A case can now plant: `not_scored`, `rules_without`, `rules_no_number`,
`best_rule_written`, and in `step_11` a list of `steps` with `scores_4000`
(`make_records.py`). The 93 cases that stood have the digests they had.

## What was held and found right

Read against the texts, sentence by sentence: the three words (every d_i above 0, the mean
above m, the mean above twice the standard deviation; "at or below" for "stays"; the ends
and the size of "within" the harder way, with the other reading given); the standard
deviation with n - 1; exact arithmetic on the decimal numbers; seeds 3 and 4 (the row "not
decided", a difference of its own that is not decided with a standard deviation above half
its margin; the arms of addendum 2, section 4, point 4; none for S2x, for the rate e, for
2D-P beside, for a score of S2 that is not read, after a cut, under the guard, or where the
row fails by the other reading of a place; no third round; a word decided on three seeds
stands; S4-K half by half); what a "no" is worth; the three guards, each where it applies;
every cell of the table as addendum 1 (A.9, A.10) and addendum 2 (6.3) have it; the
sentences by name and in the order of `FORMAT.md`, 2.9; the cuts; "trained out" and the
runs of 4,000 steps; the keys of a row and of a difference in the order of 2.3. Beyond
point 2 no place was found where your making does something that no sentence asks.

As the harness runs a making (a process of its own, started in the folder of the file, nice
15, two threads): exit code 0 on the eighteen cases tried (all thirteen new ones among them), the same output as in memory, and
every file of the made-up runs directory left as it was.

## The planted fault that no case can notice

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in the test "counts"): with three or
five d_i of which one is 0 and none below 0, twice the standard deviation is above the mean
(at least 1.73 times the mean for three d_i, 1.12 times for five), so the test fails by its
third condition whatever the first says. It changes no output on any record and is no
fault.

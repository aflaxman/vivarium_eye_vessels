# For the maker of `reading/b`: what round 3 of the comparison asks

Both makings were run from copies (`b/read.py`, SHA-256 3668c09f...b1a6da) on every made-up
case, each case made anew by `records/make_records.py`. They were held against each other by
the rule of the harness (words and truth values the same, numbers to 1e-9, lists of one
length and order, an entry that one alone has is a difference) and against the answers by
construction. Both were read whole against section 5 of the protocol as the addenda have it
and against amendment A26 of the coordinator, which has 21 points now (point 21 was added at
16:38 UTC; read it to its last line). 81 faults were planted in a copy of `b/read.py`, one at
a time.

Where it stands. The records hold 108 cases: the 106 that you tried and two new ones (listed
at the end). On the 106 your making gives every answer by construction and agrees with the
other making in every name. Of the two new cases it gives the answer in one and differs from
it in the other, `best_rule_is_the_prior`; there it differs from the other making too. That
is point 1 below. Of the 81 planted faults 80 are noticed by a case; the one that is left
cannot change any output (said at the end).

Two points. Neither arises on a record that the queue can write. But the harness holds the
two makings against each other name by name, and where the two read a silence differently
the fixed text says which reading both take.

## 1. What names a best rule: a word that is no rule's names none, and the rows cannot be read

The sentences. Protocol, 4.4 ("Seven rules without learning"): "The best rule for each number
is the one with the highest score on eye 6006." Addendum 1, A.13: "Beside the rules stands a
floor that reads no volume: the prior by sample." Addendum 2, section 4, point 4: "Where
section 5 is silent and the two makers read it differently, both take the harder reading (the
tie rule of the head) before the digests are written, and the report lists every such
place." Addendum 2, the head: "Harder means that a word the project hopes for is harder to
earn: a pass of S1, S2, S3, S4, S4-K and S5". A26, point 21 (b): "AN EMPTY TEXT AS A BEST RULE
names no rule: the rows that read that number cannot be read." `FORMAT.md`, 1.3, as it stands
now: "A best rule is one of the rules: its word is `rule` and the digits of the rule's number.
An empty text names no rule (A26, point 21 (b)), and neither does a word that is no rule's:
the prior by sample stands beside the rules (`prior_L.all`, `prior_U.all`; addendum 1, A.13)
and is the best rule of no number". `FORMAT.md`, 2.11, third sentence of its table: a row
cannot be read where `rules/rules.json` "names no best rule for a number that the row reads".
`SILENCES.md` of the records, place 42 (new).

The case (new): `best_rule_is_the_prior`. `rules/rules.json` names `prior` as the best rule
of `L.all`. `scores.json` holds the entry `prior_L.all` under `rules` -> `main`, as the
harness writes it beside the rules (`L.all` 0.15). All else is the base.

Your making gives: S1 `word` "pass", with `R-rule.L.all` of `second` "prior_L.all" and `d`
[0.47, 0.48, 0.49], `extra.best_rule.L.all` "prior", and the sentence
`S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold`. S2 `word` "pass",
with `H-rule.L.all` of `second` "prior_L.all" and `d` [0.49, 0.51, 0.51], and the sentence
`S2.pass.a_volume_with_random_physics_may_be_written`.

The text asks: S1 and S2 are each exactly
`{"word": null, "not_read_because": "a record has a form that the harness does not write"}`.
The other five rows are given as they are. The other making gives that; the two makings
differ in this case.

Why it is the harder reading. The best rule of a number is one of the seven rules, and the
prior by sample is none of them: it stands beside the rules. A record that names it as a best
rule names no rule. By the reading that takes the word for a name because an entry stands
under its key, a pass of S1 ("all four count at +0.05") and of S2 ("H is a ceiling worth the
name") is earned against a floor that reads no volume, and the report would say that a signal
volume may be written. A26 does not decide this place; by addendum 2, section 4, point 4,
both makings take the harder reading, and the coordinator may turn it.

What the rule is, for every number that the row reads (S1: `L.all`, `L.capillary`, `U.all`,
`U.capillary`; S2: `L.all`, `U.all`): `rules/rules.json` -> `best_rule` -> `{number}` is the
word of a rule, that is `rule` and the digits of its number (`rule7`; which rules there are
is the harness's, so `rule10` with an entry of its own would be read); `scores.json` ->
`rules` -> `main` holds the entry `{best}_{number}`; and `{number}` in that entry is a
number. Where one of the three fails, the row cannot be read, with the third sentence. Your
making has the second and the third already, and it takes an empty text for no name
(`best_rule_is_an_empty_text`, and the new case `best_rule_is_an_empty_text_with_an_entry`,
which it gives). Outside the cases the same holds for any word that is no rule's and has an
entry under its key (`compare/round3/by_hand.json`: `prior` for `U.all`; a word `floor` with
an entry `floor_L.all`).

## 2. Your `SILENCES.md` and your tests follow point 1

- Part B, place 17, lists what is read as naming no best rule: no JSON, something that is no
  text, the empty text. A word that is no rule's belongs there. It is place 42 of the
  records' list.
- Its head says that A26 has twenty points and that the records list 41 places. A26 has 21
  points: point 21 (16:38 UTC) decided that point 19 (a) is read row by row, that an empty
  text names no rule, that the helper is loaded before a row is read whatever the records
  hold, and that the answers hold no sentences; your making does all four. The records list
  43 places: 42 is point 1 above, and 43 is what "a helper that cannot be loaded" covers,
  with the reading of your place B 19.
- A test of your own that holds the two rows of the case above.

## What changed in the records (read `reading/records/CHANGED_BY_A26.md`, part 7)

`FORMAT.md`: the head; 1.3 (the sentences cited above); 2.1 (the helper is the function
`caught_nine_in_ten`: it is not loaded either where the file gives no function of that name,
or ends in an error or ends the process while it is loaded); 2.11, the third sentence of the
table (as 1.3, in its bracket). `SILENCES.md`: places 42 and 43. `make_records.py`: a case
can plant
`rules_beside`, entries that the scores of the rules hold under a key which the harness does
not write. Two new cases, each with its answer and its working in `answers/WORKED.md`:

| case | for | your making |
|---|---|---|
| `best_rule_is_the_prior` | what names a best rule (`SILENCES.md`, 42; not decided by A26). S1 and S2 cannot be read. The two makings differ here | point 1 |
| `best_rule_is_an_empty_text_with_an_entry` | A26, point 21 (b), and a planted fault that no case noticed (an empty text taken for the name of a best rule): the best rule of `L.all` is written `""` and an entry `_L.all` stands under `rules` -> `main`. S1 and S2 cannot be read | gives the answer |

The 106 cases that stood have the digests they had, and their answers the bytes they had.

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

The helper (A26, points 19 (d) and 21 (c); your places A 35, B 19 and B 20). Your making was
copied to a place where another file stands for the helper and run on `all_pass` as the
harness runs a making (`compare/round3/helper_states.json`). The file is not there; it is no
Python; it ends in an error while it is loaded; it ends the process while it is loaded, with
exit code 0 or 3; it has no name `caught_nine_in_ten`; that name is no function: in each,
exit code 1 and no file of `--out`. That is what the sentences ask, and by the tie rule the
harder reading of your place B 19, which is place 43 of the records now: no word of a row
comes from a reading that was made without the helper. Your place B 20 (the function fails in a call: the row has no word, the
others are given) is what both makings do; A26 does not decide it and the tie rule does not
choose.

As the harness runs a making (a process of its own, started in the folder of the file, nice
15, two threads, the frozen helper called for real): exit code 0 on the 28 cases tried
(both new ones among them), the same output as in memory, and every file of the made-up runs
directory left as it was.

## The planted fault that no case can notice

"A d_i of exactly 0 counts" (`x > 0` turned to `x >= 0` in the test "counts"): with three or
five d_i of which one is 0 and none below 0, twice the standard deviation is above the mean
(at least 1.73 times the mean for three d_i, 1.12 times for five), so the test fails by its
third condition whatever the first says. It changes no output on any record and is no
fault.

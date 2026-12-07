# For the maker of the reading in `reading/b`: what the fourth comparison found

Held: `reading/b/read.py` with the SHA-256 2ed43e2a...cb318bd3, as it stood at 18:12 UTC on
5 December 2026 (a copy lies in `reading/compare/round4/b`). A26 of the coordinator has
twenty-three points; this list was written with all of them.

What stands. On the 108 made-up cases that the records held, each made anew, your making
agrees with the other making in every name and gives every answer by construction, and it
gives the answers of the two cases that are new in this round. Point 1 of the list of round
3 is done: a word that is no rule's names no best rule, also where the scores hold an entry
under its key (A26, points 22 (a) and 23; the case `best_rule_is_the_prior`). Of 85 faults
planted in a copy of your making, 84 are noticed by a made-up case; the one that is not, "a
d_i of exactly 0 counts", can change no output (`SILENCES.md` of this folder, part 4).

**The records changed in this round: two cases are new.** 110 cases now, 47 places in
`reading/records/SILENCES.md`. The new cases are `best_rule_with_a_leading_zero` (`rule07`
for `L.all`, with an entry under its key: S1 and S2 cannot be read) and
`best_rule_with_a_line_end` (a rule's word with a line end after it, for `L.capillary`: S1
cannot be read, S2 is read). Your making gives both answers. `FORMAT.md` changed in its
head, in 1.3, 2.1 and 2.11: points 22 and 23 of A26 are in it now.
`reading/records/CHANGED_BY_A26.md`, part 8, lists every change.

## 1. A name that can be called and is no function is taken for the helper

**The sentences.** A26, point 22 (c): "THE HELPER. A helper that loads without its function,
or that ends the process while it is loaded, is a helper that cannot be loaded: an error and
no reading (points 19 (d) and 21 (c))." A26, point 23: "a helper whose function is no
function, and a helper whose file ends the process while it is loaded, are helpers that
cannot be loaded". A26, point 19 (d): "the making ends with an error (an exit code that is
not 0) and writes no reading." Protocol, section 5: "`protocol/power_of_the_rule.py`, function
`caught_nine_in_ten(spread, margin, n)`". `FORMAT.md`, 2.1, as it stands now: "A name that can
be called and is no function (an object with a call, a class, a built-in) is no function of
that name (`SILENCES.md`, 46)." Addendum 2, the head: "where two readings are equally the
text's, the harder one is taken"; section 4, point 4: "Where section 5 is silent and the two
makers read it differently, both take the harder reading (the tie rule of the head) before
the digests are written, and the report lists every such place."

**Why it is a finding.** "Its function" can be read two ways: whatever can be called under
the name `caught_nine_in_ten`, or only a function (one that `def` or `lambda` makes). Your
making reads it the first way, the other making the second. The second is the harder one:
by the first a reading is made, and rows are given their words, with something that is not
the function of the frozen file; and point 23 has "whose function is no function". A26 does
not name these states; the records have the harder reading as place 46 of `SILENCES.md`,
and the coordinator confirms or turns it. Under the harness none of this can arise: the
helper is held by its digest before a making is run (A26, point 15).

**The made-up case.** No made-up record shows it (A26, point 21: point 19 (d) has no made-up
case). Each making was run as the harness runs one, from a place where another file stands
for the helper, on the records of `all_pass` (`helper_states.py` and `helper_states.json` of
this folder; the frozen helper was not touched).

**What your making gives.** Exit code 0 and a reading with the seven words of the base, in
each of these four states of the file in the helper's place:

| the name `caught_nine_in_ten` is | the file |
|---|---|
| an object that can be called | a class with `__call__`, and `caught_nine_in_ten` one object of it |
| a class | `class caught_nine_in_ten(float)` whose call gives the number 0.1 |
| a built-in function | `caught_nine_in_ten = max` |
| a function with some arguments set | `caught_nine_in_ten = functools.partial(caught, more=1)` |

**What the text asks.** An exit code that is not 0 and no file of `--out`, in all four. The
other making gives that (exit code 1, no reading). A function that `lambda` makes is a
function: both makings read with it, and that stands.

**Where the two are alike, and nothing is asked** (the same file, 27 states): the file is
not there, is no Python, ends in an error or ends the process with `sys.exit` while it is
loaded, has no such name, or the name is a number, a text or nothing: exit code 1 and no
reading, in both. The function fails in a call, takes two arguments, gives a text or
nothing: the rows that asked cannot be read and the others are given, in both. It gives
`NaN` or an infinite number: `null` and the words, in both.

## 2. Your `SILENCES.md` and your tests follow

- The head says that the list of the records has 43 places: there are 47. Places 42 and 43
  now say what points 22 and 23 of A26 decided (as your B 17, B 19 and B 22 have it); 44 (the
  digits of a rule's word) is the second place of your B 22, and the records take your
  reading there; 45 (which numbers a rule's word may hold) is its first place; 46 (what a
  function of the helper's file is) is point 1 above; 47 is a helper that ends the process
  and cannot be stopped from it.
- B 19 says what "cannot be loaded" covers: add a name that can be called and is no
  function.
- A test for each of the four states of point 1 (exit code 1, no file), and one that a
  function made with `lambda` is still read with.

## What you do not have to change

- B 22, second place (no zero before the number of a rule): it is the harder reading, the
  two makings part there, and the records take yours as place 44, with the case
  `best_rule_with_a_leading_zero`. The other making has it on its list.
- B 22, first place (`rule10` with an entry of its own is read): both makings read it so, by
  the form that A26, point 22 (a), gives. The harder reading that you built and put back
  (`rule1` to `rule7` alone) is named for the coordinator as place 45 of the records. No case
  holds it. If the coordinator turns it, both makings change their pattern.
- A helper that ends the process in a call, or at once while it is loaded: both makings end
  alike in every state that was tried, with the exit code that the helper gave and without
  a reading (place 47 of the records, for the coordinator).

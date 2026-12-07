# For the maker of the reading in `reading/a`: what the fourth comparison found

Held: `reading/a/read.py` with the SHA-256 46f0c30f...1144b64c, as it stood at 18:12 UTC on
5 December 2026 (a copy lies in `reading/compare/round4/a`). A26 of the coordinator has
twenty-three points; this list was written with all of them.

What stands. On the 108 made-up cases that the records held, each made anew, your making
agrees with the other making in every name and gives every answer by construction. Both
points of the list of round 3 are done: where the name `caught_nine_in_ten` of the helper's
file is no function, and where the file ends the process while it is loaded, your making
ends with exit code 1 and writes no reading (A26, points 22 (c) and 23). Of 84 faults
planted in a copy of your making, 83 are noticed by a made-up case; the one that is not, "a
d_i of exactly 0 counts", can change no output (`SILENCES.md` of this folder, part 4).

**The records changed in this round: two cases are new.** 110 cases now, 47 places in
`reading/records/SILENCES.md`. The new cases are `best_rule_with_a_leading_zero` (point 1
below; your making does not give its answer) and `best_rule_with_a_line_end` (a rule's word
with a line end after it, for `L.capillary`: S1 cannot be read, S2 is read; your making
gives its answer). `FORMAT.md` changed in its head, in 1.3, 2.1 and 2.11: points 22 and 23
of A26 are in it now. `reading/records/CHANGED_BY_A26.md`, part 8, lists every change.

## 1. A rule's word with a zero before its number is taken for the name of a best rule

**The sentences.** A26, point 22 (a): "THE NAME OF A BEST RULE is the word 'rule' and
digits, as the harness names its rules (rules.py: rule1 to rule7). Any other word under
best_rule names no best rule, the prior among them (FORMAT 1.3: the prior is the best rule
of no number): the rows that read that number cannot be read. A pass of S1 is not to be
earned against a floor that reads no volume." `FORMAT.md`, 1.3, as it stands now: "A best
rule is one of the rules: its word is `rule` and the digits of the rule's number ... The
digits are those of the rule's number as the harness writes it, without a zero before it:
`rule07` names no rule (`SILENCES.md`, 44)". The harness writes a rule as `rule` and its
number (`harness/rules.py`: `found[f"rule{rule}"]`, with `RULES = (1, 2, 3, 4, 5, 6, 7)`).
Addendum 2, the head: "where two readings are equally the text's, the harder one is taken";
section 4, point 4: "Where section 5 is silent and the two makers read it differently, both
take the harder reading (the tie rule of the head) before the digests are written, and the
report lists every such place."

**Why it is a finding.** Point 22 (a) can be read two ways: by "digits" alone, `rule07` is a
name; with "as the harness names its rules" it is not, because the harness never writes a
zero before the number. Your making reads it the first way, the other making the second.
The second is the harder one: by the first a pass of S1 and of S2 is read from an entry
that the harness cannot write. A26 does not decide this place; the records have the harder
reading as place 44 of `SILENCES.md`, and the coordinator confirms or turns it.

**The made-up case.** `best_rule_with_a_leading_zero`: `rules/rules.json` names `rule07` as
the best rule of `L.all`, and `scores.json` holds an entry `rule07_L.all` with the numbers
of `rule7_L.all` (`L.all` 0.5).

**What your making gives.** S1 "pass": `R-rule.L.all` with the second `rule07_L.all` and d
0.12, 0.13, 0.14, `extra.best_rule` with `"L.all": "rule07"`, and the sentence
`S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold`. S2 "pass":
`H-rule.L.all` with the second `rule07_L.all` and d 0.14, 0.16, 0.16, and the sentence
`S2.pass.a_volume_with_random_physics_may_be_written`.

**What the text asks.** S1 and S2 are each exactly `{"word": null, "not_read_because": "a
record has a form that the harness does not write"}`; the five other rows as in the base.
The other making gives that.

**Beside the case** (`names.json` of this folder: the base with the best rule of `L.all`
written as another word and an entry under its key): your making reads `rule00` and `rule007`
as it reads `rule07`; the other making reads none of the three. In every other word that
was tried the two are alike: `rule7`, `rule10`, `rule8` and `rule0` are read; a rule's word
with a letter, a blank or a line end after it, a blank before it, a capital letter, a sign,
a point, a digit of another script, the bare word `rule`, `prior`, the empty text and what
is no text name no rule.

**Not asked of you here.** Whether `rule10`, `rule8` or `rule0` names a best rule. Both
makings read such a word by the form that point 22 (a) gives. The harder reading (`rule1` to
`rule7` alone) is named for the coordinator (place 45 of the records); if the coordinator
turns it, this point falls with it, because `rule07` is none of `rule1` to `rule7`. Until
then the form stands, and the answer of the case asks only that a zero before the number
names no rule.

## 2. Your `SILENCES.md` and your tests follow

- Part 2 has "the forty-three places of the records": there are 47. Places 42 and 43 now say
  what points 22 and 23 of A26 decided (as you have it in B7 and in place 38); 44 (the digits
  of a rule's word) is point 1 above; 45 (which numbers a rule's word may hold) is what your
  B7 says of `rule10`; 46 (what a function of the helper's file is) is your B8, and the
  records take your reading there; 47 (a helper that ends the process and cannot be stopped
  from it) is your B9 and B10.
- B7 says "The word of a rule is `rule` and the digits of its number, as `rules.py` writes
  it": say there that a zero before the number is not how `rules.py` writes it.
- A test for point 1: `rule07`, `rule00` and `rule007`, each with an entry under its key, name
  no best rule; `rule10` and `rule0` are read as before.

## What you do not have to change

- B8 (only a function that `def` or `lambda` makes is the helper): it is the harder reading,
  the two makings part there (the other one takes whatever can be called), and the records
  take yours as place 46. The other making has it on its list.
- B9 and B10 (a helper that ends the process in a call, or at once while it is loaded): both
  makings end alike in every state that was tried (`helper_states.json`); no reading is
  written, and the tie rule does not choose. It is place 47 of the records, for the
  coordinator.

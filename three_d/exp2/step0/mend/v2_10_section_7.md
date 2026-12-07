## 7. What stops the step before any training, and what ends the plan

By rule 9, what ends the plan is fixed here with numbers, each with where its number comes from.
By ruling 5 a failed check does not end the plan by itself: it stops the step, and the plan then
ends only by the coordinator's or the owner's word. The rules are read from the files of
sections 4 and 5, by a script, before the second call of the gate and before any training of
the step. They are written into `stops.json` with the fixed sentences below. **While a stop of
7.1 stands, and once the plan has ended, no run and no rehearsal starts.** Ending the plan
means: the judged design is not carried on as it stands; what follows is the owner's to decide,
with the step's numbers in hand. Nothing is drawn again, moved or mended so that a rule passes.

### 7.1 A family fails a check of the maker on eyes of the package: the step stops

**The rule** (ruling 5). The step stops before any training, and goes to the coordinator with
the numbers of the scan, when one asked scan (4.3) of the random or of the held family fails one
of C1 to C4 by the bounds of the maker's table, or when C1 or C2 (a) or (b) reads no pair in an
asked scan. In the held family C2 (c) is printed and not asked. Nothing is drawn again and no
scan is taken out. **The plan ends only by the coordinator's or the owner's word after such a
stop.** That word says that the plan ends, or that the step goes on with the failing scan named
in the result. It moves no bound. An asked scan without a record in `checks.json` is no pass: it
stops the step too (7.4).

**The fixed sentence, if the rule acts.** "The step stopped before any training by the rule of
7.1: scan Q of eye E in the family F failed check C (it read X; the bound is Y)", or "... read
no pair of samples for check C". Every scan that fails is named. Then the word that was given,
with its time and who gave it: "The plan ends", or "The step went on".

**Where the numbers come from.** The bounds are those of 3D-1 (addendum 1, B.6 and E.2; the
maker's table, `checks`). They were set on prototype eyes, to tell the formed families from the
stack as built. None is set anew here.

**Why nothing is mended.** The maker is unchanged by rule 4. 3D-1 took a failing scan for a
fault of a range (addendum 1, B.6). It also found another cause once, after the number was seen:
the place of a border in a tube field, where it then printed C2 (c) and did not ask it (addendum
2, 8.2). On eyes of the package, whose layers the maker has read once, a failure can come from
the eye as well. The step does not ask for the cause before it stops. Whatever the cause, a mend
is another table with another digest, or other eyes: another maker or another plan.

**What is known of the asked scans** (4.3). Two bounds have little room.

- C1, where the grain is long. With G = 40 um it read 0.919 to 0.937 on prototype eyes at the
  corners of the ranges, and up to 0.948 at one point inside them, against the bound of 0.95
  (addendum 2, 6.1). One asked scan draws such a grain: eye 385001, random, scan 5, with G
  39.4 um. By rough arithmetic on those readings and on the one scan of an eye of the package
  that was checked, its C1 may read 0.917 to 0.947 (`attack_validity/attack.json`, A2; the
  arithmetic was made again for this text; it is a rough guide and no forecast). Whether that
  scan fails on an eye of the package is not known.
- C2 (c), where r is high. The one drawn scan of 3D-1 that ever lay outside a bound failed
  there: a tube field with r 0.877 read 0.8975 where 0.90 is asked. On eyes the least room was
  0.033, at the corner r = 0.9 (addendum 2, 8.1 and 8.2). Two asked random scans draw r 0.841
  and 0.836. How an eye of the package reads there is not known.

**What is already open of a rule on an eye of the package** (ruling 3). An earlier check of one
eye of the package ran C4 as the maker has it and kept one of its inner numbers, the L of the
best plain threshold: eye 2001, family random, scan 0, which is no eye of the step. The number
stands in three files: `S/three_d/exp2_options/package/contact_b.json`, `contact_b.log` beside
it, and `S/three_d/exp2_options/package.json`. Those three files are closed from now on to
whoever writes or reads for the second experiment; the guard of the step refuses them (11.1,
point 3). No file of the step repeats the number. That scan passed C1 to C4, and its C1 read
0.848 at G 26.7 um and r 0.79 (the package note, 3.4). One held scan of that eye was made and
not checked. The register holds eye 2001 and its scan seed 200100 as seen.

### 7.2 Too few voxels in the base of U: the plan ends *(a backstop; its numbers are judgements)*

**The rule**, kept as the draft had it (ruling 8). Let B be the base of U of an eye (5.1), on
all 22 eyes as they are grown with the defaults. The plan ends

- when the median of B over the 22 eyes (the mean of the eleventh and the twelfth in order) is
  below 2,225 voxels, or
- when more than two of the 22 eyes have a B below 500 voxels.

**The fixed sentence, if the rule acts.** "The plan ends by the rule of 7.2: the median base of
U over the 22 eyes is B voxels, below 2,225", or "... N of the 22 eyes have fewer than 500
voxels in the base of U". Then: "No training was run. What follows is the owner's to decide."

**A backstop.** By what is known this rule can hardly act. One eye of the package was counted
before this text: 5,382 (the package note, 1.5). The rule was written with that number known,
and that eye alone would not end the plan. The rule guards against eyes of the package that have
far fewer such voxels than that one eye. The outcome to expect is the sentence "between the stop
and the prototypes" below. The count itself is the result (section 5).

**Where 2,225 comes from.** The least base among the eight prototype fields of 3D-1 was 8,900
(its protocol, 3.4: 8,900 to 12,823; a count of geometry). 2,225 is a quarter of it. Why a
quarter:

- Measured on prototype eyes, as a spread and nothing more: the U of single volumes of one eye
  lay 0.063 apart between scans, and the mean U of two eyes 0.028 apart (standard deviations;
  the pilot note, section 1). These were measured on the two test eyes of 3D-1. The base of
  those two eyes is not in the open texts; it lies between 8,900 and 12,823. So a quarter of the
  base at which the spreads were measured lies between 2,225 and 3,206. The rule has the lower
  end, at which the plan ends latest: a judgement.
- **Not measured by anybody:** how these spreads grow when the base shrinks.
- Assumed here, as one case: all of that spread is the noise of counting, which grows as one
  over the square root of the base. Then a quarter of the base doubles it. The truth may differ
  both ways. A part of the spread is the depth physics of a scan, which does not depend on the
  base: then the growth is slower. The part between eyes may grow faster: fewer vessels throw
  the mask, and by the package's own document its eyes differ more from each other than those
  of the prototype did (0.17 against 0.10 in the length of the superficial bed; `docs/model.md`
  at the commit, section 10, the capillary beds, item 9).
- The judged design gives a word nine times in ten only where the truth lies 0.018 to 0.028 from
  a line, "further if eyes differ, and further again by the shift for the move" (its section 3,
  the table of the ways to end without a yes or a no; the numbers come from simulated draws,
  which nobody has tested). So the two numbers are a floor. Doubled, they are 0.036 to 0.056:
  more than the 0.03 that lie between the two default lines.
- Judgement: an experiment that most likely gives no word for any gain within 0.036 of a line
  is not worth its 18 to 22 machine hours.
- At the one count that is known, 5,382, the same assumption gives 0.023 to 0.036 from a line
  (against the least prototype field) or 0.028 to 0.043 (against the greatest): arithmetic. So
  at the count that is to be expected the reach already comes near the limit of that judgement,
  and the plan goes on there. The result says so in numbers (below).

What is judgement in this: the assumed case; "doubled" as the place to stop; the lower end of
the quarter; the median as the number that is read. The reasoning uses the default lines as the
owner was given them. The number 2,225 stays as it is written if the owner sets other lines, and
the step reads no count against a line.

**Where 500 comes from.** 500 is a judgement and nothing else. The code of 3D-1 uses that number
for other things: a pair of samples of C1, the second half of C3, and a sample of the rate e
(the maker's table, `checks.least_voxels`; `scores.LEAST_OF_A_PART`; addendum 2, 6.1 and 6.3).
It asks no least number of voxels of U: U is a number whenever one of its counts is above 0.
"More than two of 22" is about one eye in ten: judgement.

**Between the stop and the prototypes.** Where the median of B lies from 2,225 to under 8,900,
the plan goes on, and the result says in these words: "Eyes of the package, grown with its
default rule for which vessels are drawn, have fewer voxels under another vessel than the
prototype fields had: a median of B, against 8,900 to 12,823. Every reach number of the judged
design was planned with the spreads of prototype fields. If a spread grows as one over the
square root of the base, which nobody has measured, its 0.018 to 0.028 from a line become X to
Y. The later protocol plans its reach anew." `stops_step0.py` works X and Y out from the
median: X is 0.018 times the square root of 8,900 over B, and Y is 0.028 times the square root
of 12,823 over B. The sentence sets them beside no line. The sentence of 5.2 on the six eyes
with every row drawn follows it. At 8,900 or more the result says that the median lies in or
above the range of the prototype fields.

### 7.3 What neither stops the step nor ends the plan

- The scores of R, at any look or end, high or low. They are sealed, and no rule but that of
  section 8 reads a move.
- The moves of the looks. Section 8 says what the two ends call for; it ends nothing.
- What a step costs. The result gives the seconds, and what the later trainings would then take.
- A training or development scan that lies outside a bound of a check. It is printed, named and
  not asked (4.3).
- A seed that the package refuses (3.3).
- A base of U between the stop and the prototypes (7.2).
- Any other count of section 5, the second count among them. They are printed, and no rule reads
  them.

### 7.4 What else stops the step

Each of these stops the step until the coordinator has decided in writing (see "An addendum" at
the head of this text for what such a word may change). None is mended in silence, and none ends
the plan:

- a digest that is not the one named in section 2;
- a module that was loaded from a place that is not the step's, or a module `places` that is
  not `places_step0.py` (2.4);
- an eye whose two growths differ, also where only the recorded version of the package differs
  (3.4);
- an eye that the maker refuses or reads through the adapter (4.2);
- a volume whose `physics` names another maker;
- an asked scan without a record in `checks.json` (7.1);
- the control that passes a check (4.3);
- the three calls of 4.3 that do not give C1 to C3 of `checks.run` on an asked scan (4.4);
- a mask that its second making does not give again, or cannot make (5.1);
- two scorers that disagree (6.2);
- a rehearsal that does not show the same weights, a loss on the fixed windows that a look does
  not give again to the last digit, or a run that is not tied to the rehearsal (6.4);
- a level of R outside `sealed/`, or a file of `sealed/` that no longer has its digest (6.5);
- a number of the test range where a number is a seed, in a file or a command of the step
  (11.2, point 12);
- the disk below its floor or the step's folder above its bound (section 10).

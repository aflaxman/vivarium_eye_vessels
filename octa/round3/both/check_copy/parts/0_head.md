# The copy and the rules: a check of the probe with both mends, from outside the stage

Check `check_copy` (octa/round3/both/check_copy), 4 December 2026, 15:08 to 16:05 UTC. I did not make the probe and wrote
none of its measuring scripts; I used none of them and none of an earlier judge's. Everything below was counted with code of
my own (`check_copy/code/`), on a copy of the probe (`check_copy/proto`, the same bytes as `both/judge/proto`), on simulated
eyes only. No real picture was opened, no ROSE data used, no picture was judged. There is no composite score: every number
stands by itself. Nothing went into the package or the repository.

Hard limit kept: `nfl.py`, `assemble.py` and the mended bed's `design.md` were not opened in full or in long stretches. Of
`nfl.py` I read the list of its functions, single lines found by `grep`, and seven short stretches (72 lines in all: the
two places that read `revive`, the lines of `standing_interface` that read the flag, `left_standing`, `drawn_interface`,
`_drawn_ends`, the seven lines that count bare tips); of `assemble.py` the list of its functions, the head of `make`
(8 lines) and single lines found by `grep`. No tool and no service refused
anything.

Eyes: for my own runs the judging eyes 6929, 6930, 6931, 6932, 6933, 6934, 6802, 6804 (grown by an earlier stage, read
from its cache through links) and the fresh eye 7122 (grown by me), none of which any stage had built with the probe; for
the hold against the three stages the shaping eyes 6001 to 6004 and 6007; for order F the stage's eyes 6701, 6803, 6928.
52 builds in all. One process at a time, every compute behind one lock, but for about half a minute at 15:28 UTC, when a
queue that I stopped and started again (to put it behind the lock) left its first build running beside the last count of
the queue before it.

## In short

1. **The probe's own lines are right** (section 1): the flag by counting what `nfl.lay` appended, the two `stays` lines
   and the record, each by a test that fails if the line is wrong; and a fourth line that acts in order A and that
   ordinary fields cannot show, the flag "left standing" after the mended removal, by a test with a lowered bound.
2. **The probe is the three stages when it is switched to be** (section 2): eight builds, six fields that the stage had
   not used, bytes or every shared column.
3. **Order A keeps the rules in everything I built** (section 3). A4: nothing on no way, no blind end, no island, no bare
   tip in the field proper of 15 fields of nine eyes, and not one dead piece or free end anywhere in their built boxes.
   A1: eight pairs of fields, 0.93 million pieces, none without its partner, among them two fields whose box ends exactly
   where a search found the deepest part that a box edge kills. A2: the same bytes from five processes. A3: no sum
   holds, as the stage says; measured with halos of 1.5, 0.6, 0.3 mm and none, everything that a box edge changes lies
   within 0.68 mm of it (growth's reach, as before the mends) and what the two steps of the order touch within 0.41 mm.
   **The case nobody had constructed, I could not construct either**: in 384 cuts through the 6 mm fields of three eyes
   the deepest part that is dead only because a box ends stops 0.39 mm outside what the smaller field would save (the
   superficial bed: 0.57 mm), and no cut leaves a part standing.
4. **What rules order F out is what the findings say, and the cause is the one given** (section 4), with one thing
   sharper: the bed's pieces that end on no way were laid on no way.
5. **The text of the steps is the code for order A**, sentence by sentence, but for four places where it says less than
   the code does or otherwise (two sentences, one list, the step numbers), and six things that the code does and the text
   does not say (section 5).

**Against order A for a first data set of macular fields I found nothing.** What I found is about its edges: the rule
of the removal is a bound and nothing refuses a field in which something wider is left (the removal's judge says the
same); the reach is measured, not bounded; and a builder who works from the text alone lacks part of what the bed is
handed.

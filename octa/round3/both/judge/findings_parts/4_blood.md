## 4. The blood, and the bed that carries it

Blood by the second judge's solve of round 3 (`code_b/flow_solve.py`, unchanged; it is not the prototype's solve and not the
package's), read per vessel by `code/jb_flowstat.py` of the first agent; speed is that of the red cells. No lumen and no
geometry reads any of it.

### 4.1 The beds as wholes

@@include work/tables_blood.md

The beds as wholes do not tell the orders apart: in every bed the mean speed and the share of the length below a tenth of
it are the same under A, F and G to two digits. The one vessel without any flow is F's island.

### 4.2 What only one order holds, part by part

The parts of the superficial bed that order first holds and order after does not (pieces that hang together; the twelve
largest of every field), by how fast the blood runs in them and by what joins them to the rest (`code/jc_blood.py`):

```
@@run jc_blood.py F G
```

- **Does the blood run as in the bed around, or does it all but stand?** Both, and mostly the second. About two fifths of
  the length that only order first keeps (37 to 43 % by kind of field) lies in parts whose MEAN speed is below a tenth of
  their bed's mean; another two fifths (39 to 44 %) in parts at a tenth to a half of it; 13 to 24 % in parts at half of
  their bed's mean or faster. Piece by piece, 53 to 56 % of that length is below a tenth of the bed's mean, where the bed
  around has 14 to 17 %, and 2 to 14 % has no flow at all (the second table of 4.1).
- **Do the links of the mended bed carry those parts?** Yes. Of the 626 parts of all fields 613 have a link of the bed (of the 340 listed
  ones, all but one of 0.3 mm), and half of the blood that enters or leaves the parts passes through links (49 to 56 %;
  the second table of 4.1). 28 to 37 % of the length lies in parts that hang on links of the bed AND ON NOTHING ELSE: no piece of
  their own bed joins them to the rest. The
  patch of eye 6803 (5.99 mm of superficial bed, 0.78 mm across, about the twigs of a drawn venule) hangs on 39 links and
  runs at 0.24 of its bed's mean speed.
- This is what the pattern as delivered did with round 1's bed, and what the builder and the judge of the removal found:
  the parts that only D holds run at 0.6 of the bed's mean with 43 % of their length below a tenth of it (the row "D
  delivered" above; eight eyes). The mended bed carries them the same way.

### 4.3 Is a bed that carries them still the bed that its own judge found fit?

The second judge's rows of the pattern (`code_b/measure_net.py`: basic, nasal, wiring) on the 4 mm field about (0.5, 0) in
every state, two eyes (`code/jc_more.sh`; H = G with the bed's tip ties on the nerve head only):

@@run jc_mnetcmp.py 6803 A,F,G,H

@@run jc_mnetcmp.py 7115 A,F,G,H

- **As a texture it is the same bed.** Amount, lumens, loops, closedness and the count of vessels that pass through each
  other are the same under both orders where the removal took nothing nearby (to the last digit in eye 7115; in eye 6803
  the ring holds 3 % more of the bed under order first), and the bed as a whole is 1 to 7 % longer under order first with
  1 to 9 % more links (the pairs of 2.2): it is made where order after has nothing for it to land on. No vessel of the bed
  passes through another vessel in any state.
- **Its work is another.** (a) Under order first the bed is the only thing that holds about a third of the kept
  parts on a way (28 to 37 % of their length), with blood that all but stands in two fifths of them. Its own judge met exactly this under the switch
  `revive`, in two fields, and wrote: turn `revive` off; a count of "0 vessels on no way" should be taken without the bed
  too. Order first is `revive` for every dead part of every field, with no flag left to count by. (b) As built, the bed
  takes 23 to 59 terminals of drawn vessels per built box before the pattern can tie them (decision 4), where it takes 0
  to 12 under order after: about half of the terminals that growth left bare then drain into or feed the bed of the nerve
  fibre layer instead of the superficial bed. H, the variant "tips on the nerve head only", gives the terminals back to
  the pattern in the two fields built (74 of 86 and 68 of 71 bare tips tied by the pattern; under A 80 of 107 and 68 of 72),
  leaves no tip bare in a field proper and nothing on no way.
- So: the verdict of the bed's judge ("fit to replace round 1's bed in macular fields") was given for the bed laid AFTER
  the removal. It carries over to order A as it stands (there the bed has even less to do than when it was judged: nothing
  is left standing for it at the bound of 1.0 mm). It does not carry over to order first without a judgement of its own:
  the texture would pass, the wiring is what that judge asked to be switched off.

### 4.4 A rendered scan at two holes (a look, not a measurement)

Eye 7113, 6 mm, built WITH the prototype's own solve so that slow blood shows more weakly, one scan per state through the
instrument code of the side branch (preset `plex_6mm`, 12 um a pixel, no residual motion; unfinished code, start values).
`pictures/render/places_e7113.png`. Looked at by both agents of this stage; we are AI vision models. At the two places where
only order A has a hole in the superficial bed (249 and 245 um across) neither of us can tell A from F or from D by eye:
the ground between the drawn vessels is dark and speckled in all three. Measured by the first agent (taken over from the
log, not measured again): the brightness inside the circle over the ground of the same picture is 0.99 (D), 0.87 (A), 0.85
(F) at the first place and 0.79, 0.84, 0.89 at the second; the avascular zone of the same pictures has 0.70 to 0.72. At the
first place order F is as dark as order A: the part that F keeps there runs at 0.08 of its bed's mean speed. One eye, one
scan, two places.

## 5. The targets of bed 0

Measured on the delivered networks of the development eyes 6001 to 6008 with the judges' code (`measured.json`). A target
"holds" when the mean of the eight eyes lies in its tolerance.

| target | asks | the bed has | |
|---|---|---|---|
| A1 length in the window at 2 mm nasal | 21.0 +- 12 % mm/mm2 (Chan 2012) | [[A1]] | [[A1_VERDICT]] |
| A3 mean area of closed loops there | 4,940 +- 25 % um2 (Chan 2012) | wall to wall [[A3]]; between centrelines [[A3C]] | [[A3_VERDICT]] |
| A4 how closed (round 1's rule) | at least 0.60 | wall to wall [[A4]]; between centrelines [[A4C]] | PROPOSED AS A DECLARED MISS |
| A5 lumen: mean by length; SD | 6.5 +- 0.4; 0.9 +- 0.3 um | 6.77; 0.87 | holds |
| A6 junctions with four or more vessels | at most 0.10 | [[A6]] | [[A6_VERDICT]] |
| A7 length over chord of a vessel between junctions | at least 1.10 | [[A7]] (a whole capillary 1.013) | PROPOSED AS A DECLARED MISS for bed 0 |
| C4 spacing of the capillaries 0.25 to 1.0 mm beyond the disc margin | 30 to 42 um (Yu 2015) | 32.9 to 43.3 um in three eyes, 40.2 to 49.2 in eye 6004 | holds in three eyes of four |
| C5 share of the length below the border to the ganglion cell layer | 0, at most 1 % | 0 | holds |
| C6 bed on the nerve head | more than 5 mm/mm2 | 24.1 to 31.2 | holds |
| E1 tips of drawn vessels with nothing at them (disc field) | 0 | 12, 15, 17, 15 | MISS, as in every build so far (the delivered prototype 18 and 25; the first rebuild 28 to 30) |
| lumens through each other with the bed in the pair, at one depth | 0 | 0 in all fourteen fields | holds |
| blind ends, islands, vessels on no way | 0 | 0 in every field built | holds (rule A4) |
| F5 (asked of beds 1 to 3): share of the length below a tenth of the mean speed | at most 0.06 | 0.106 +- 0.027 | not asked of bed 0; the superficial bed has 0.129 |

**A3: which definition the target means.** The table of targets says "wall to wall", and the number of the rule
(`join_every` = 0.14 mm) was derived from 4,940 um2 at a spacing of 35 um between centrelines. According to PubMed, Chan
et al. 2012 (Invest Ophthalmol Vis Sci 53: 5502; https://doi.org/10.1167/iovs.12-10265) labelled the vessels by perfusion
with phalloidin and measured "capillary loop area" on confocal images; the abstract does not say how a loop was outlined,
and the full text was not read in this stage. A loop outlined on an image of labelled vessels is the area that the
vessels enclose, which is the wall-to-wall reading. PROPOSED: A3 means wall to wall; whoever has the full text confirms
it. The bed is given both ways above.

**A4, proposed as a declared miss.** No design of any round met 0.60 (round 1's bed 0.099, the first rebuild 0.145, this
bed [[A4]]). Long capillaries along the fibres with a join every 0.14 mm leave most of the window in open lanes; a bed
that closed 60 % of it would need joins every 40 to 50 um, which is the ladder made worse. Either the target is not of
this bed (Chan's loops are of the networks of the layers together) or the miss is declared.

**A7, proposed as a declared miss for bed 0** (or bed 0 is exempt): its capillaries are long and nearly straight. With
the wander and the leaning joins a vessel between junctions has [[A7]]; a wander that met 1.10 by itself would need waves
of 60 to 120 um.

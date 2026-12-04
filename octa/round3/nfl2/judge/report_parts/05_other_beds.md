## 5. The other beds: what they are without bed 0, and what the bed now carries of them

**The probe.** `code/jm_probe_build.py --probe no_bed0` builds a field with the mended prototype in which `nfl.lay` lays
nothing: a PROBE, no model. `code/jm_other.py` then holds the network with the bed against it piece for piece (place,
lumen, kind, bed, role). Thirteen fields of ten eyes (the development eyes 6002, 6004, 6005, 6006 and the judging eyes 6102, 6104, 6701, 6801,
6802, 6803):

@@include work/other_beds.md@@

**Read, for the pieces:** the drawn vessels and the beds 1 to 3 are the same piece for piece in nine fields of thirteen
(2.73 million pieces held against each other). In four fields of three eyes they are not: the 6 mm field of eye 6005 (15
pieces, 0.157 mm, of the superficial bed are there only with the bed: the builder's number), the 6 mm field of eye 6002
(6 pieces, 0.059 mm: new) and both fields of eye 6801 (1 piece of the superficial bed and 3 upright pieces between beds:
new). Each is a twig of a dead patch that the bed keeps on a way and that the pattern's own last step peels off when
nothing holds it. On the two disc fields the only difference is the bed's ties (7,861 and 5,134 pieces, 32.1 and 26.3
mm), as it should be.

**What the count of pieces does not show: "revive".** The pattern's removal of what lies on no way has a bound of 0.5 mm
(`wire.prune_dead`, not this stage's): a dead part that is wider stays in the network. The first rebuild left such parts
dead (fault 1). The mended bed lands links on them and lets them lie on its ears (the switch `revive`), each such piece
counting a ten-thousandth of its length in the way. By the rule of the round they then lie on a way. I measured what
that means in the two eyes where the bed's own record has the most of it, both judging eyes that nobody had built:

| eye, field | with the bed: vessels on no way, field proper (judge B's rows) | PROBE without the bed, the same field: judge B's rows; my count | pieces of the superficial bed that lie on a way ONLY through the bed (`code/jw_revived.py`) | the widest group | blood in them, by judge B's solve |
|---|---|---|---|---|---|
| 6803, 4 mm about (0.5, 0) | 0 | 34 vessels, 2.77 mm, all superficial; 264 pieces, 2.82 mm (558 pieces, 5.88 mm in what is saved less the rim) | 601 pieces, 5.95 mm; 2.71 mm in the field proper | 558 pieces, 5.55 mm, 0.76 mm across, at x 1.18 to 1.86, y 1.83 to 2.16 | mean speed 0.157 mm/s where the superficial bed of the field has 0.667; 47 % of their length below a tenth of that mean (the superficial bed itself 14.8 %) |
| 6801, 4 mm about (0.5, 0) | 0 | 17 vessels, 1.13 mm, all superficial; 109 pieces, 1.18 mm (442 pieces, 4.65 mm less the rim) | 487 pieces, 4.91 mm; 1.15 mm in the field proper | 442 pieces, 4.46 mm, 0.69 mm across, at x 0.22 to 0.68, y -2.33 to -1.82 | mean speed 0.024 mm/s against 0.690; 91 % below a tenth, 75 % below a hundredth: at rest |

And by the bed's own record over all 18 eyes (`work/records_all.json`; what is saved): pieces of other beds brought onto
an ear in eye 6003 (2.01 mm, the disc field: the builder's number), 6005 (0.15 mm), 6002 (0.06 mm), 6801 (4.31 mm; 3.37
mm in the odd 3 mm field; 0.35 mm in the 3 mm field at the fovea) and 6803 (5.27 mm in three fields; 2.15 mm in the disc
field; 0.38 mm at 3 mm); pieces still on no way in what is saved in eye 6701 (1.42 mm, the island), 6801 (0.26), 6004
(0.22, 6 mm), 6005 (0.12) and 6002 (0.08 mm).

**What follows.**

1. **The pattern without the bed breaks rule A4 in the field proper of a macular field in three of the ten judging
   eyes, in the fields I built** (6701: an island of 0.67 to 1.54 mm, known; 6801 and 6803: 1.13 and 2.77 mm, new). That is the pattern's fault
   (the bound of its removal), not this bed's, and it was there in the delivered refined prototype. It has to be mended
   where it is made.
2. **With the bed, "0 vessels on no way" in such a field is true by the rule and hollow in substance**: a patch of the
   superficial bed half to three quarters of a millimetre across hangs on capillaries of another layer and its blood
   nearly stands. Judge B's row cannot see that, and neither can mine: both count ways, not blood.
3. **The first judge's repair number 6 ("the other beds no longer depend on it") is taken back where such a patch
   stands**: up to 5.95 mm of the superficial bed per field carries blood only through the bed. In round 1's bed it was
   122 to 637 pieces in every 3 mm field (the first judge's number); now the bed's record has none in fifteen of
   eighteen 3 mm fields at the fovea, under 0.4 mm in the three others, and more than 2 mm in a larger field of three eyes
   of eighteen (6003, 6801, 6803).
4. The builder says what revive does and gives the largest case of the development eyes (eye 6003, 2.01 mm). What the
   summary does not bear is the size of it outside those eyes: its rule line reads "the same but for 15 pieces in one field of seven".

PROBE_REVIVE_OFF

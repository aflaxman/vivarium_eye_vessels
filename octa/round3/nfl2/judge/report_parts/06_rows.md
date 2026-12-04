## 6. The rows of the bed: round 1's bed, the first rebuild, the mended bed

Eight development eyes (6001 to 6008); mean +- SD over the eyes; each number stands by itself. "Round 1's bed" is the
delivered refined prototype (judge B's and the first judge's own files of it), "first rebuild" the first judge's files of
the builds of that judging, "mended" my files of my builds (which have the delivered bytes). The scripts are judge B's (`measure_net.py`)
and the first judge's (`jm_bed.py`, `jm_ends.py`, `jm_through.py`), unchanged; `code/jc_rows.py` and `code/jc_bed.py` only
put the three columns side by side, and they give the first judge's two columns to the digit.

### 6.1 Amount, lumens, course, joins and links, ends, lumens in space (the first judge's rows)

`round 1's bed | first rebuild | mended`

@@include work/bed_three.md@@

### 6.2 The ladder, measured (rows of my own: `code/jw_ladder.py`, with a self-test on a ladder, a bent ladder and a tangle)

@@include work/ladder_rows.md@@

### 6.3 Judge B's rows (3 mm fields; the window of 1 x 1 mm at 2 mm nasal in the 4 mm fields)

`round 1's bed | first rebuild | mended`

@@include work/rows_three.md@@

### 6.4 Read

- **Amount.** In the ring 0.5 to 1.4 mm 4.84 +- 1.63 mm/mm2 (first rebuild 4.72 +- 1.60, round 1's bed 4.71 +- 2.18); by
  side: nasal 6.85, temporal 1.61, superior 5.33, inferior 5.56. In the window at 2 mm nasal 19.86 +- 4.38 mm/mm2
  (20.57 +- 4.63; 20.87 +- 6.33) against the target 21.0 +- 12 % for the mean of eight eyes (18.5 to 23.5): inside. By
  eye it runs from 14.6 to 25.8 (23.2, 25.8, 23.8, 14.6, 21.9, 15.0, 15.9, 18.8), which is the rule's spread between eyes
  and not the bed's doing: against what rule 2.2 asks eye by eye (section 6.5) the ring stands at 0.99 and the window at
  0.96 in the mean (0.80 to 1.08 and 0.81 to 1.06).
- **Lumens.** 6.77 +- 0.35 um, SD within an eye 0.87 um: the first rebuild's, unchanged.
- **Course.** A capillary's length over its chord 1.018 (first rebuild 1.000, round 1's bed 1.026); its mean angle to the
  fibre axis 10.5 degrees (0.5; 16.8); 49.0 % of the bed's length within 10 degrees of the fibre axis (84.5 %; 30.4 %) and
  2.9 % within 10 degrees of the perpendicular (11.1 %; 2.4 %). The capillaries now turn as much as round 1's did (over 50
  um 10.5 degrees at the median; 0.4; 9.0), but in step: 72 % of the length has its neighbour to the side within 10
  degrees of its own direction (98 %; 46 %). Real radial peripapillary capillaries are described as long and straight;
  nobody in this round has a measured target for how much they bend, so I can say that the ruler is gone and cannot say
  that 10 degrees is right.
- **Joins and links.** 3.14 joins per mm of capillary (4.18; 1.83), at 68.9 degrees to the fibre axis (82.0; 64.5); 28 %
  of the rungs within 10 degrees of square to the capillary beside them (77 %; 16 %). Links 60.1 per mm2 and 10.9 per mm
  of capillary (61.2 and 11.3; none): not moved, as the builder says. Capillaries without any link 9.8 % by number
  (3.4 %), because an end at a capillary of higher priority now takes a join.
- **The pitch.** Distance across to the neighbour 41.6 um at the median, SD over mean 0.356 (first rebuild 43.0 and 0.341;
  round 1's bed 35.4 and 0.490). **The even pitch of the first rebuild is the mended bed's too.** This is the part of
  fault 3 that the picture still shows (section 9).
- **Ends.** 46.1 ends of parts per mm2 (46.9; 18.9); 26.8 % of them nearer than 8 um to the wall of a drawn vessel of the
  layer (26.8 %; 3.0 %), 13.9 % in the band 3 to 6 um from it (13.5 %; 0.1 %): not moved, as the builder says.
- **How closed, how large the loops.** Closedness wall to wall 0.159 +- 0.092 (0.145 +- 0.072; 0.099 +- 0.078) where A4
  of the specification asks at least 0.60: far, as before. Loop area wall to wall 4,685 +- 995 um2 (3,450 +- 762; 6,961 +-
  2,130) against 4,940 +- 25 % (3,705 to 6,175): inside now; between centrelines 6,010 +- 1,200 um2 (4,464; 5,311).
  Length over chord between junctions 1.087 +- 0.025 (1.071; 1.366) where A7 asks at least 1.10: three eyes of eight reach
  it.
- **A row that looks worse and is not.** Judge B's slivers under 100 um2 between centrelines: 19.6 +- 29.7 per mm2 (2.8;
  50.8), in eye 6001 92. I found judge B's 92 again with judge B's raster (0.5 um) and every one is a single enclosed pixel of 0.25
  um2 at a sharp corner that a shifted landing of a join makes (`code/jw_faces2.py`). The bed does not cross itself en
  face more than before (6 pairs per mm2 in that window against 12 in the first rebuild and 122 in round 1's bed, all 13
  um or more apart in depth; `code/jw_slivers.py`), and 2.1 % of its length lies within 6 um en face of a capillary of
  another sheet (2.5 %; `code/jw_stack.py`). No loop of the network is that small.
- **Lumens in space** (`jm_through.py`): the bed against a drawn artery or vein 0 pieces, against the superficial bed 0
  pieces in all eight fields (round 1's bed 457 and 86); pieces of the bed whose lumen overlaps any other lumen beyond 20
  um of a junction they share 2.4 per field (0 to 5; first rebuild 1.25; round 1's bed 676), none with an axis inside
  another lumen. Links that lean
  into another lumen beyond 20 um: 14.3 per field (6 to 25; first rebuild 20.4), 0.75 with an axis inside (2.1). In the 6
  mm field of eye 6005 the bed against itself: 53 pieces with overlap, 4 with an axis inside; 32 pairs by a second count
  (`code/jw_bedbed.py`), mostly a join that leaves or reaches a capillary at 34 to 43 degrees: joins are tested against
  capillaries and against joins they cross, not against joins beside them.

### 6.5 The amount eye by eye, the judging eyes among them (what stands over what rule 2.2 asks)

`code/jc_judging.py`: `jm_bed.py` on my builds over `jm_expect.py` (the first judge's writing of rules 2.1 and 2.2 with the
prototype's layer model; nothing built).

@@include work/judging_rows.md@@

## 3. The rules A1 to A5 on the judging eyes (task 2)

All with the frozen copy as it is, no bed 0.

### A1, the same tissue in every field: KEPT

The second judge of round 3's `same_tissue.py`, unchanged: a piece of one network has the same piece in the other
(two ends to 1 nm), the same lumen and the same kind, bed and role; every comparison is made BOTH WAYS (the small
field in the large one and back); "pieces" below are those of the region in the smaller field, counted once.

| pairs of fields | region | comparisons | pieces | without the same piece | another lumen | another label |
|---|---|---|---|---|---|---|
| 3 mm at the fovea in 4 mm about (0.5, 0) (shifted), all 22 eyes | what the 3 mm field saves | 22 | «A1_F3M4S» | 0 | 0 | 0 |
| the same | its field proper | 22 | «A1_F3M4F» | 0 | 0 | 0 |
| 3 mm in 6 mm (concentric), 4 mm in 6 mm (shifted), 4.5 mm about the nerve head in 6 mm (overlapping), «A1_NEYES6» eyes; an odd 3 mm field about (0.137, -0.291) in 6 mm, 6 eyes | what the smaller field saves (for the nerve head: what both save) | «A1_REST_N» | «A1_REST_P» | 0 | 0 | 0 |
| fields whose edge cuts a dead part, against a 5 mm field (section 8) | what the smaller saves | 8 | 808,550 | 0 | 0 | 0 |
| the fovea at the edge and in the corner of a field, against a 5 mm field | what the smaller saves | 6 | 682,111 | 0 | 0 | 0 |
| four tiles of 6 mm of a 12 mm field, the strips that two tiles both save | both | 5 | 152,438 | 0 | 0 | 0 |

No piece of any pair was without its partner, in the superficial, the intermediate or the deep bed, among the vessels
between beds or among the drawn vessels. The field proper is a part of what is saved, so 0 in what is saved is 0 in
the field proper; it was counted by itself for the 22 shifted pairs.

### A2, the same bytes from fresh processes with other hash seeds: KEPT (first judge)

Six fields, each built in fresh processes: eye 6701 at 3 mm, eye 6803 at 4 mm and eye 6921 at 3 mm with
`PYTHONHASHSEED` 0, 1 and 4242; eye 6801 at 4 mm with 1, 4242 and one not set (random); eye 6702 at 6 mm and eye 6802
at the nerve head with 1 and 4242. Node table, segment table and layer file the same bytes (md5) in all six. And the
three networks of the builder that were built again here have the delivered bytes (section 7.1).

### A3, a bounded reach, stated as a sum and measured with smaller halos: KEPT AT THE HALO OF 1.0 mm, WITH NO ROOM TO SPARE

*Measured* (first judge; four fields: eye 6701 at 3 mm, eyes 6801 and 6803 at 4 mm, which hold the two widest dead
parts, eye 6921 at 3 mm; each built with another halo and held against its default build in what is saved):

| halo | result |
|---|---|
| 1.5 mm | the same piece for piece and lumen for lumen, four of four (650,900 pieces) |
| 0.8 mm | the same, four of four |
| 0.6 mm | the two fields with the wide dead parts the same; eye 6701: 5 lumens of the deep bed differ (0.03 um), up to 47 um inside what is saved; eye 6921: 11 and 15 pieces of the deep bed without the same piece and 15 lumens (1.4 um), up to 74 um inside what is saved; nothing in a field proper. «WHOSE» |
| the removal ALONE, on graphs cut inside a box built with a halo of 1.5 mm (the copy's own check, five cuts) | 0 pieces of what is saved decided otherwise with a halo of 1.2, 1.0, 0.8, 0.6 and 0.4 mm left, in all four fields |
| the removal's own check on a box 0.3 mm smaller, every build with the default halo | 0 pieces in every one of the builds; 1, 9 and 1 pieces in three builds with a halo of 0.6 mm |

*The stated sum against the code.* The text: "with `prune_reach` <= `halo` the removal cannot take out of what is saved
a part that a larger field would keep". By the code this holds, and only just: a part that is dead only because the
box ends holds a node within one link of the edge to which growth is built; growth is built to 0.08 mm beyond the
built box (`field.py`, `pad_box`), what is saved begins 1.08 mm inside that edge, and a link is at most 0.08 mm (a
growth step, a capillary between beds of up to 0.06 mm, a tie of up to 0.08 mm). So the sum that holds is
*bound + one link <= halo + 0.08 mm*, with 0 to 0.07 mm to spare, and it rests on a pad that the text does not name
(first judge's reading; I read `field.py` for the pad and agree). Three things the sentence does not cover:

1. The copy does not refuse `prune_reach` > `halo`; the text asks for the rule, the code has none.
2. The other way round (a small field KEEPS what a large one takes): a dead part that the cut turns into an island
   wider than the bound keeps its small twigs, which the large field takes. Found by reading; it needs a dead part
   wider than the bound that reaches what is saved, which no field had.
3. Beyond the rim of the finely meshed tissue the halo holds tissue of another kind, and there a part of a branch
   that is wider than the bound stood 0.12 mm outside what one field saves (section 8).
4. What the rule leaves standing is not a fixed point of the rule (section 7.2). That does not touch the sum: the
   rule is applied once, and its one decision reads tissue within the bound. Applied a second time it would read
   tissue up to two bounds away, which a halo of 1.0 mm does not hold.

The reach of the pattern as a whole is growth's, as before; nothing here adds to it.

### A4, every vessel on a way, no blind end, no island, in every field: KEPT IN EVERY FIELD BUILT; NOT A PROPERTY OF THE RULE

Section 2: «N_AFTER_FIELDS» fields of 22 judging eyes after the mend; nothing on no way in a field proper by the
rows, nothing in what is saved by the count on the built graph, no blind end, no island with length in a field
proper. It is kept by a bound, not by the rule: the widest dead branch with a piece in what a field saves is
«CENSUS_F6_WIDEST_SAVED» mm across in the macular fields and 0.879 mm in a field at the edge of the fine tissue
(0.12 mm under the bound); of a branch that is wider with all that hangs on it a part stays and is counted, and
nothing refuses the field (sections 8 and 10).

### A5, cost: KEPT

Seconds of the build alone and peak memory of the process, every build of the frozen copy with the default halo
in the queues up to 15:28 (161 builds; the one built with the prototype's own solve left out), under a load of 3 to
8 on four processors (so the seconds are an upper reading):

| field | builds | seconds, median (most) | peak memory MB, median (most) | the removal itself with its check, seconds, median (most) |
|---|---|---|---|---|
| 3 mm | «C3N» | «C3S» | «C3M» | «C3R» |
| 4 mm | «C4N» | «C4S» | «C4M» | «C4R» |
| 4.5 mm at the nerve head | «C45N» | «C45S» | «C45M» | «C45R» |
| 6 mm | «C6N» | «C6S» | «C6M» | «C6R» |

A 3 mm field takes 11.2 s in the median and stays under 1 GB in every build (462 MB at most). 76 of the 81 builds
took less than 20 s; the five that did not (20.9 to 32.8 s) ran while the machine carried a load of 6 to 8 on its four
processors. A 6 mm field costs 23.6 s and 578 MB in the median (636 MB at most; 61 s in one build under a load of 8).
The mend itself adds nothing that can be told from the scatter of the load: built in the same queues, the prototype
as it is without bed 0 took 12.5 s against 12.6 s after the mend at 3 mm (22 pairs, medians), 16.5 against 16.5 s at
4 mm, 25.1 against 27.1 s at 6 mm (14 pairs), with the same memory (383 and 374 MB; 465 and 467; 580 and 583). The
delivered pattern, with round 1's bed, takes about 60 MB more at 6 mm (638 MB in the median).

### The three further rules: KEPT

No generator and no hash is in the removal; it reads no pressure and no flow; blocks, cut nodes and boxes are
properties of the graph, and the same bytes come from every hash seed. (That its result is a function of the graph
does not make it a fixed point of itself: section 7.2.)

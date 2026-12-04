# The bed of the nerve fibre layer, mended by its judge's list (round 3, fourth stage)

What this is: the bed that the third stage built by rule 3.6 (`octa/round3/nfl/build`, "the first rebuild"), mended
against the eight faults of its second judge (`octa/round3/nfl/judge/report.md`, section 13), so that it can stand in
the place of round 1's bed in every field, the nerve head included; and its rule written down from the code
(`spec_3_6_amended.md`). Only the module of the bed (`proto/nfl.py`), its numbers (`proto/beds.py`, `PARAMS["nfl"]`), four
streams (`proto/hashing.py`) and the one call (`proto/field.py`) differ from the prototype of the first rebuild. Nothing of
this stage is in the package or the repository.

No number here is a score. Every quantity stands by itself beside its target or its real value. Rules were shaped and
numbers set on the development eyes 6001 to 6008 only (section 5 says which); eyes 6101, 6102, 6701 and 6702 were built
after the code was frozen, for one row (section 2.1). A network that was changed for a test is called a PROBE. Where I
judge a picture I say so: I am an AI vision model, and that is weak evidence. What I pass on from the second judge's
report and did not measure again is marked "(the judge's number)".

## 1. In brief

| fault of the second judge | state now |
|---|---|
| 1 vessels on no way where a dead part is wider than the bound | CLOSED for the bed: nothing of it is removed any more, a piece is made only on an ear (a way of at most 0.45 mm between two places where the bed hangs on what stands). Judge B's rows: 0 blind ends, 0 islands, 0 vessels on no way, 0 one-sided parts in the field proper of all fourteen delivered networks; of the twelve 6 mm fields that the judge built eleven are clean too, and eye 6701, a judging eye, holds an island of the superficial bed (15 vessels, 1.535 mm, about 1.6 mm inferior of the fovea) that is there without the bed too (a PROBE without the bed holds the same island) and that the second judge found in the delivered prototype; nothing of the bed lies on no way in any field built |
| 2 the nerve head | CLOSED as asked: the rule takes 6.5 to 9.2 % of the bed on the head (was 40.7 to 53.5 %); 0.81 to 0.89 of rule 2.2 stands there (24.1 to 31.2 mm/mm2; was 13.1 to 21.2); 12, 15, 17, 15 bare tips (was 28 to 30; the delivered prototype 18 and 25); 0 pieces inside a drawn lumen (was 30 to 47). The ties give the head away (section 6) |
| 3 the ladder | BETTER: the courses wander (within 10 degrees of the fibre axis 84 -> 49 % of the length), the rungs lean (across the fibres 11.1 -> 2.9 %), loop area and A7 nearer their targets. NOT CHANGED: a link at every end, the ends in rows at drawn walls (every variant tried pays with 7 to 25 % of the amount) |
| 4 no picture row nearer to the real scans | NOT CLOSED: no row at equal length of line moves by more than two acquisitions differ; the tracer's free ends on the AngioVue stay where the first rebuild put them (7.48 per mm; first rebuild 7.36; round 1's bed 8.23; real 10.09) |
| 5 a tenth of the bed stands nearly still | NOT CLOSED: 0.106 +- 0.027 (first rebuild 0.094 +- 0.012; F5 asks 0.06; the superficial bed itself has 0.129). A rule of sides gains 0.006 and costs 30 % more length of links: not kept |
| 6 the stated bound of the reach is not a bound | CLOSED for what the bed reads of the other beds: no peel, and a sum of 0.84 mm that holds. For the drawn vessels on the head the sum is 1.20 mm for a piece of the bed and 1.38 mm for a piece of a tie, against 1.25 mm of drawn pieces that the pattern hands: 0.13 mm short for ties. Measured: 12 of 25 builds with halos of 0.2 to 1.5 mm save the network of the default build. THE BED AND ITS LINKS ARE THE SAME IN 24 OF THE 25 BUILDS, down to a halo of 0.4 mm in every field and to 0.2 mm in two eyes of three. With 0.2 mm in eye 6003, 6 pieces of the bed carry another lumen and 20 pieces of links differ, at most 121 um inside the saved edge, where the superficial bed they land on differs (146 pieces). With 0.8 and 1.5 mm nothing differs in any bed (12 of 12); what differs below that is the pattern's deep bed and, below 0.6 mm, its other beds |
| 7 the amount hangs on what is about to change | NOT CLOSED (rule 2.2 is unchanged, as asked); the table is in section 2.7 |
| 8 two wordings were not the rules built | CLOSED: the text is written from the code; the wall in space is the first builder's probe, and with it alone the eight macular fields have the bytes of the first rebuild |

Rules of the pattern after the mend: section 3. What is not closed and what still gives the bed away: section 6.

## 2. Fault by fault

### 2.1 Nothing on no way (fault 1; rule A4)

*Before.* The first rebuild laid everything and then removed what lay on no way: the prototype's block rule with a bound
of 0.5 mm, then a peel of blind ends without a bound. A dead part wider than the bound stayed: 34 vessels (3.17 mm) in
the disc field of eye 6003, an island (0.28 mm) in that of eye 6002, 44 pieces (0.43 mm) in the 6 mm field of eye 6005
(the judge's numbers).

*What was done.* The removal and the peel are gone. A piece is made only if it lies on an EAR (`nfl._ears`;
`spec_3_6_amended.md`, 1.10): a way without a repeated node, of at most `ear` = 0.45 mm, between two different feet (a
landing on a vessel of the superficial bed that lies on a way; the root of a tie on a drawn artery or vein; not two
arteries and not two veins), found from the shortest ways to the nearest foot and said again with what stands until
nothing is added. By construction every piece made lies on a way from an artery to a vein, in any field: there is no
blind end and no island to take out afterwards, so there is no bound to test "after the peel". A part that is wider than
the bound and has only one foot gets a second foot where one can be made (a link at every end of a part and every
0.30 mm; on the head two ties per stretch); else it is on no ear and is not made. A vessel of another bed that the
prototype's own removal left standing on no way may be landed on and may lie on an ear (`revive`): that is how the patch
of the superficial bed in the disc field of eye 6003 (2.01 mm in what is saved) lies on a way again.

*The probe that shows why.* First tries, on the eight 3 mm fields: ties counted at their full length in every ear:
28.6, 32.4 and 28.5 % of the bed on the head of eyes 6001 to 6003 on no ear; with the witness length and the debt
(1.10, item 2) 5.9, 7.6, 4.4 %. The bound: eye 6001, made over asked 0.894 with 0.45 mm and 0.897 with 0.55, 0.70 and
5.0 mm: the bound costs 0.3 %.

*Now* (judge B's `jm_wiring3.py` and `jm_saved_wiring.py`, unchanged; `work/m/fin`, `work/m/extra.json`):

| fields | blind ends | islands | vessels on no way | one-sided parts |
|---|---|---|---|---|
| 3 mm at the fovea, eyes 6001 to 6008 (field proper) | 0 | 0 | 0 | 0 |
| 6 mm, eyes 6001 and 6005 | 0 | 0 | 0 | 0 |
| 4.5 mm about the nerve head, eyes 6001 to 6004 | 0 | 0 | 0 | 0 |
| 6 mm, the twelve eyes that the judge built (6001 to 6008, 6101, 6102, 6701, 6702) | 0 | 1 (eye 6701: the superficial bed) | 15 (eye 6701: 1.535 mm of the superficial bed; of the bed 0) | 1 (the same island) |

The check that every build records (the prototype's block rule with no bound, on the built box; it takes nothing out)
finds 0 pieces of the bed off a way in every build of the stage.

*What stays, and whose it is.* Over what is saved less a rim of 50 um judge B's row finds 0 to 4 vessels of the deep,
the intermediate or the superficial bed on no way in nine of the fourteen fields (0.02 to 0.50 mm; none of the bed): the
artefact that the second judge names in section 3 of its report for this row, and dead branches of those beds wider than
the bound of their own removal that the bed does not reach (in what is saved: 0.08 mm in the 3 mm field of eye 6002,
0.12 mm in the 6 mm field of eye 6005). The bed takes no piece of another bed out (the other beds stay piece for piece);
a rule for those is the pattern's own removal's to make. The twelve 6 mm fields: in the field proper: eye 6701: 15 vessels on no way (1.535 mm: (superficial 1.535 mm)), 1 islands, 0 blind ends. Over what is saved less a rim of 50 um: 7 of twelve fields hold vessels on no way, eye 6001: 3 (0.398 mm: (superficial 0.384 mm, deep 0.013 mm); islands 0); eye 6005: 1 (0.086 mm: (deep 0.086 mm); islands 0); eye 6006: 2 (0.488 mm: (deep 0.488 mm); islands 0); eye 6007: 1 (0.039 mm: (deep 0.039 mm); islands 0); eye 6008: 2 (0.342 mm: (deep 0.342 mm); islands 0); eye 6701: 22 (2.024 mm: (superficial 1.568 mm, intermediate 0.136 mm, deep 0.231 mm, connecting 0.089 mm); islands 1); eye 6702: 1 (0.184 mm: (deep 0.184 mm); islands 0); of the bed 0.00 mm. The island of eye 6701 (about 1.6 mm inferior of the fovea) is there without the bed too (a PROBE of that field without the bed: the same island, 1.535 mm; `work/m/fin_nobed6701`), and the second judge found it in the 3 mm field of the delivered prototype: the pattern's removal marks its pieces as left standing on no way, and no ear of the bed can be laid through it.

### 2.2 The wall in space (faults 2 and 8)

*Before.* The wall of a drawn vessel was asked in the plane with the depth of the drawn piece at the nearest point; a
drawn piece that is steep in depth could be passed: 44, 47, 47, 30 pieces of the bed inside a drawn lumen in the four
disc fields (the judge's count in space).

*What was done.* The first builder's probe as the one rule (`Walls.hit`, 1.5a): both tests, in the plane and in space.
Then the same test for the other lumens: a capillary and a join are not laid through a vessel of the superficial bed or
between beds (`clear_of_beds`), a tie not through such a vessel, a link not through a tie, the tie of a tip not through a
link.

*Shown.* With the wall in space alone on the first rebuild's code (`work/steps/proto_2a_wall_in_space`): the eight 3 mm
fields at the fovea have the bytes of the first rebuild's delivered networks (8 of 8; nodes, segments, layers), and
the four disc fields have 0 pieces of the bed overlapping a drawn artery or vein in space (`jm_through.py`).

*Now* (the second judge's `jm_through.py`, pieces beyond 20 um of a junction they share; `work/m/fin`): the bed against a
drawn artery or vein: 0 in all fourteen fields. The bed against the superficial bed: 0 in all fourteen (v6 of this
stage, before `clear_of_beds`: 20, 18, 14, 14 in the disc fields). The bed against another lumen at all: 0 to 5 pieces
per 3 mm field, none with its axis inside (the first rebuild 0 to 3). Links against another lumen: 6 to 25 pieces per
3 mm field, 0 to 3 with the axis inside (the first rebuild 12 to 35, 0 to 5): these are links beside the superficial
bed they land on, and 2 to 6 pieces per large field against the intermediate or deep bed, whose lumens the bed does
not read. Crossings of the bed with itself at one depth (judge B): 0 in all fourteen fields.

### 2.3 The nerve head (fault 2)

*Before.* Places on a lattice, one tie each; the removal then took 40.7 to 53.5 % of the bed on the head; 13.1 to
21.2 mm/mm2 stood where rule 2.2 asks 29.6 to 35.2; 28 to 30 bare tips (the judge's numbers).

*What was done* (`nfl._head_ties`, `_tip_ties`; 1.8, 1.11). The places of the bed are the two ends of the stretch of
every part of a capillary that lies on the head; the inner one wants an artery, the outer one a vein; a place finds the
nearest end of a drawn piece of each kind within 0.18 mm with a clear way; the two places of a stretch take one artery
and one vein, the way round that makes the two ties shorter together (a pair only within 0.50 mm). A join in the way of
a tie is not made. A tip of a drawn vessel that is still bare after the ears takes the nearest free point that stands.

*Probes* (all on disc fields of the development eyes; share of the bed on the head on no ear):
12 roots tried per place 13.6 %, 48 roots 11.8 % (eye 6002: the ends of drawn pieces lie 12 um apart on one vessel);
joins give way to ties 8.4 %; the reach of a tie 0.08 / 0.12 / 0.18 / 0.30 mm: 27.5 / 14.9 / 9.4 / 8.4 % with
15.1 / 23.6 / 29.3 / 32.8 mm of ties (eye 6002; 0.18 taken, also because at 0.30 the ties were a hairball in a drawing:
an AI vision model's look); the pair rule 9.4 -> 7.6 %; how far outside the head a root may lie 0 / 0.06 / 0.18 mm:
12.1 / 9.7 / 9.2 % (eye 6002) and 8.7 / 6.5 / 6.6 % (eye 6003); the pair only within 0 / 0.2 / 0.35 / 0.5 mm / any
distance: 17.6 / 15.2 / 10.7 / 9.2 / 9.2 % (eye 6002).

*Now* (eyes 6001, 6002, 6003, 6004; the build records, the second judge's `jm_head.py`, judge B's rows):

| | first rebuild | now | aim |
|---|---|---|---|
| share of the bed on the head that is not made | 40.7 to 53.5 % | 7.0, 7.7, 6.5, 9.2 % | under a tenth |
| bed on the head, 0.55 to 1.0 disc radii (mm/mm2) | 21.2, 17.8, 15.9, 13.1 | 31.2, 30.1, 27.9, 24.1 | rule 2.2 asks 35.2, 35.1, 33.8, 29.6; C6 more than 5 |
| the same over rule 2.2 | 0.60, 0.51, 0.47, 0.44 | 0.89, 0.86, 0.83, 0.81 | |
| bare tips of drawn vessels in the field proper (judge B) | 28, 30, 30, 30 | 12, 15, 17, 15 | no more than the delivered prototype: 18 and 25 (eyes 6001, 6003) |
| pieces of the bed inside a drawn lumen in space | 44, 47, 47, 30 | 0, 0, 0, 0 | 0 |
| spacing of the capillaries 0.25 to 1.0 mm beyond the margin (um) | 31.6 to 38.5; 37.9 to 47.7 in eye 6004 | 32.9 to 43.3; 40.2 to 49.2 in eye 6004 | 30 to 42 (Yu 2015) |
| bed 0 to 1.25 mm beyond the margin over rule 2.2 | 0.84 to 1.02 | 0.79 to 0.98 | 1 |
| ties: number; length (mm) | (not read) | 484, 572, 548, 461 made; 23.5, 24.8, 27.3, 22.1 mm, of which 18 to 21 mm outside the lumen they hang on | |

How much of rule 2.2 stands on the head: 0.81 to 0.89 (the capillaries alone 0.72 to 0.78 of what is asked there; the
joins the rest). What is missing is what the drawn walls of the head take.

### 2.4 The ladder (faults 3 and 4)

Tried one at a time as rules with hashes, each a PROBE on eyes 6001, 6002 and 6005 (3 mm at the fovea, and 4 mm about
(0.5, 0) for the window at 2 mm nasal), rows by the judges' code, unchanged (`work/rows.py`; mean of the three eyes):

| row (target) | first rebuild | mended, no switch | (a) wander 6 um | (a) wander 12 um | gap end: a join | (c) landing moved 20-60 um, hashed spacing | (c) moved 20-60 um | (c) hashed spacing | (c) moved 0-40 um |
|---|---|---|---|---|---|---|---|---|---|
| A3 loop area wall to wall, um2 (4,940 +- 25 %) | 3,998 | 4,623 | 4,297 | 4,661 | 4,305 | 3,142 | 4,145 | 2,566 | 4,826 |
| loop area between centrelines, um2 | 5,235 | 5,900 | 5,540 | 6,098 | 5,483 | 4,216 | 5,634 | - | - |
| A4 closedness wall to wall (0.60) | 0.204 | 0.199 | 0.164 | 0.188 | 0.250 | 0.050 | 0.096 | 0.093 | 0.180 |
| A7 length over chord between junctions (1.10) | 1.048 | 1.060 | 1.074 | 1.060 | 1.048 | 1.138 | 1.091 | 1.081 | 1.064 |
| share of the length within 10 degrees of the fibre axis | 0.835 | 0.839 | 0.754 | 0.479 | 0.837 | 0.849 | 0.834 | - | - |
| share across the fibres (within 10 degrees of the perpendicular) | 0.120 | 0.118 | 0.100 | 0.069 | 0.116 | 0.008 | 0.009 | 0.107 | 0.039 |
| links per mm2 | 74.7 | 73.9 | 73.7 | 75.3 | 71.9 | 73.2 | 76.1 | 75.9 | 76.2 |
| ends of parts per mm2 | 57.7 | 57.3 | 57.5 | 58.3 | 54.8 | 58.0 | 60.7 | 59.1 | 60.0 |
| made over asked, eye 6001 / 6002 / 6005 | 0.898 / - / - | 0.886 / 0.901 / 0.840 | 0.883 / 0.892 / 0.828 | 0.888 / 0.900 / 0.837 | 0.901 / 0.908 / 0.848 | 0.854 / 0.866 / 0.786 | 0.880 / 0.892 / 0.807 | 0.861 / 0.867 / 0.813 | 0.893 / 0.904 / 0.842 |

(b) the end that a drawn wall made (same eyes; a dense field of 1.5 mm at (1.6, 0.4) of eye 6001 for the last two):

| variant | made over asked | links | ends |
|---|---|---|---|
| a link like at every end (kept) | 0.886 / 0.901 / 0.840; dense field 0.974 | 73.9 per mm2 | 57.3 per mm2, 12.8 % of them 3 to 6 um from a wall |
| no link at a wall end | 0.662 / 0.708 / 0.608 | 40.2 per mm2 | 29.8 per mm2, 1.2 % |
| the capillary stops a hashed 0 to 60 um before the wall | 0.762 / 0.803 / 0.712 | 67.6 per mm2 | - |
| a link there only where the part lies on no ear without it (the ears said twice) | dense field 0.906 | 454 of 749 such links not made; 18.6 -> 15.0 mm of links | - |
| the same, and a join asked at every wall end | dense field 0.952 | 18.6 -> 14.3 mm of links; joins 17.5 -> 19.4 mm | - |

What was kept, and why:

- **(a) the wander, 12 um** (a noise of the tissue across the fibre axis, wavelengths 0.15 to 0.5 mm, applied before every
  test). It costs nothing of the amount and breaks no row. LOOKED at the densest corner of eye 6001 on the Triton,
  enlarged, beside two parts of a real scan (`sheets/with_real_probes_of_the_wander_triton_3mm_eye_6001.png`; an AI vision
  model's look, weak evidence): without it faint straight parallel streaks at an even pitch; with 6 um still there in
  places; with 12 um I do not find them; the real parts show none. A7 hardly moves with it, because a vessel between two
  junctions is 68 to 80 um long and the waves are 150 um and longer: a wander that met A7 by itself would need waves of
  60 to 120 um, which is no longer a straight capillary of this bed.
- **an end that the least gap to a capillary of higher priority made reaches out with a join and has no link**: A4
  0.199 -> 0.250, the amount + 1.5 %, links - 3 %.
- **(c) the landing of a join is moved 0 to 40 um along** (hashed length, hashed side): the share of the bed's length across
  the fibres 0.118 -> 0.039, the join angle 82 -> 69 degrees, A3 4,826 um2, the amount the same. With 20 to 60 um a
  quarter of the joins fail the test against the capillary they land on (they come in flat and run beside it), and A4
  and the amount fall. A hashed spacing makes clusters and gaps: loops of 2,566 um2, A4 0.093: not kept.
- **(b) not kept**, any variant: the link at a wall end is what holds the stretch between the last join and the wall;
  without it that stretch is a blind end and is not made. The rows of ends at walls and the link at every end stay.

*The delivered bed, eight eyes* (3 mm fields and the 4 mm fields at 2 mm nasal; the judges' code; `measured.json`):

| row | target | round 1's bed (the judge's number) | first rebuild (the judge's number) | now |
|---|---|---|---|---|
| A1 length in the window at 2 mm nasal, by label (mm/mm2) | 21.0 +- 12 % (Chan 2012) | 20.87 +- 6.33 | 20.57 +- 4.63 | 19.86 +- 4.38 |
| A3 mean area of closed loops, wall to wall (um2) | 4,940 +- 25 % (Chan 2012) | 6,961 +- 2,130 | 3,450 +- 762 | 4,685 +- 995 |
| the same between centrelines | | | 4,464 | 6,010 +- 1,203 |
| A4 how closed, round 1's rule, wall to wall | at least 0.60 | 0.099 +- 0.078 | 0.145 +- 0.072 | 0.159 +- 0.092 |
| the same between centrelines | | | 0.198 | 0.203 +- 0.111 |
| A6 junctions with four or more vessels | at most 0.10 | 0.045 | 0.020 | 0.021 +- 0.005 |
| A7 length over chord between junctions | at least 1.10 | 1.37 | 1.07 | 1.087 +- 0.024 |
| a capillary: length over chord; angle to the fibre axis | 0 degrees by the rule | 1.032; 16.8 | 1.000; 0.49 | 1.013; 10.5 |
| share of the length within 10 degrees of the axis; of the perpendicular | none | 30.4 %; 2.4 % | 84.5 %; 11.1 % | 49.0 %; 2.9 % |
| joins per mm of capillary; length (um); angle to the fibre axis | every 0.14 mm | 1.83; 59; 64.5 | 4.18; 41; 82 | 3.14; 45; 69 |
| links per mm of capillary; per mm2; capillaries without a link by length | each end and every 0.30 mm | none | 11.3; 61; 0.9 % | 10.9; 60.1; 3.0 % |
| ends of parts per mm2; share nearer than 8 um to a drawn wall | none | 18.9; 1 to 5 % | 46.9; 24 to 28 % | 46.1; 26.8 % |

*Pictures at equal length of line* (render_v1 unchanged; judge B's `pic_measure.py`, unchanged; eyes 6001 to 6004, the
mean of two acquisitions; real | round 1's bed | first rebuild | now; in brackets how far two acquisitions of one network
differ):

| row | Triton | PLEX Elite |
|---|---|---|
| closed share of the dark ground | 0.158 | 0.395 | 0.385 | 0.379 (0.018) | 0.088 | 0.302 | 0.285 | 0.282 (0.038) |
| share of the line in links | 0.311 | 0.457 | 0.446 | 0.456 (0.021) | 0.303 | 0.415 | 0.405 | 0.407 (0.015) |
| alignment between strands | 0.069 | -0.159 | -0.153 | -0.145 (0.047) | -0.095 | -0.151 | -0.112 | -0.141 (0.053) |
| free ends per mm of line | 24.7 | 21.3 | 20.9 | 20.9 (0.3) | 19.6 | 19.9 | 19.9 | 20.1 (0.5) |
| largest connected piece | 0.096 | 0.193 | 0.197 | 0.197 (0.017) | 0.128 | 0.181 | 0.175 | 0.151 (0.026) |

The macula study's harness on the AngioVue (unchanged; quick; the same four eyes, two acquisitions; `work/htab.py`):
the tracer's free ends per mm: real 10.09 (4.35) | 8.23 | 7.36 | 7.48 (0.20); closed share 0.089 | 0.318 | 0.298 |
0.291 (0.020); largest piece 0.110 | 0.162 | 0.178 | 0.162 (0.030); alignment 0.187 | -0.185 | -0.152 | -0.168 (0.013).

So fault 4 stands: no row at equal length of line comes nearer to the real scans by more than the noise of two
acquisitions, and the row that the first rebuild moved away from real (the tracer's free ends on the AngioVue) is where
the first rebuild put it. The second judge's PROBE without any bed has 0.356 and 0.304 for the closed share and 9.25
free ends: most of what misses the real scans is not this bed's.

*Looked at* (an AI vision model's look; weak evidence): `sheets/with_real_triton_3mm_densest_corner_enlarged.png`: in eye
6001 the straight parallel streaks of the first rebuild are gone; in eye 6002, where the bed is densest, a bundle of
parallel curved lines can still be told; the real parts show nothing of the kind.

**Targets that cannot be met, proposed as declared misses** (`spec_3_6_amended.md`, section 5): A4 (0.60 closed) was met by
no design of any round and is not met by a bed of long capillaries with a join every 0.14 mm (0.159 +- 0.092 wall to wall); A7
(1.10) for bed 0, whose capillaries are long and nearly straight (1.087 +- 0.024 between junctions). A3: the table says "wall to
wall"; by that reading the bed has 4,685 +- 995 um2, between centrelines 6,010 +- 1,203.

### 2.5 The still tenth (fault 5)

Judge B's solve with the specification's boundary conditions (`jcode/flow_solve.py`, unchanged; case A; the ring 0.5 to
1.4 mm; `work/ftab.py`). Share of the bed's length below a tenth of its mean speed:

| | eyes | share |
|---|---|---|
| first rebuild (the judge's files, read here) | 6001 to 6008 | 0.094 +- 0.012 (0.091, 0.119, 0.088, 0.102, 0.087, 0.082, 0.091, 0.090) |
| now | 6001 to 6008 | 0.106 +- 0.027 (0.081, 0.064, 0.092, 0.134, 0.122, 0.100, 0.143, 0.109) |
| PROBE: mended, no switch of 2.4 | 6001, 6002, 6005 | 0.091, 0.101, 0.087 |
| PROBE: the same with the rule of sides | 6001, 6002, 6005 | 0.086, 0.093, 0.082 |
| the superficial bed in the same solve, now | 6001 to 6008 | 0.129 +- 0.014 (F5 asks at most 0.06) |

The rule of sides that was tried (`link_sides`): the link points of a part want in turn the clear node of the superficial
bed with the largest and with the least lean (the way to a draining place less the way from a feeding place, 3.1, step
9j: places and ways, no solve), the first by a hash of the capillary. It gains 0.006 in each of three eyes, makes the
links 30 % longer (41.0 -> 53.3 mm in eye 6001) and costs 2 % of the amount: NOT KEPT. What it needs in the interface:
`lean` of the nodes of the superficial bed, which `NerveFibreRequest.nodes` has. The delivered bed is not better than
the first rebuild in this row (eye by eye it moves by -0.055 to +0.052; the mean by +0.012), and it stands no stiller
than the superficial bed it hangs on. Below 0.1 mm/s: 16.4 % (first rebuild 15.7 %); mean speed 0.66 mm/s (0.63). The
other beds' flow rows are the first rebuild's to 0.003 (`measured.json`, rows 26 to 30).

### 2.6 The reach (fault 6; rule A3)

The sum, term by term, is section 3 of `spec_3_6_amended.md`. In short: nothing is removed, so the peel has the bound 0;
what the bed reads of the other beds lies within 0.45 mm (the ear: witness length and debt) + 0.2504 mm (a link that
touches a link of that ear) + 0.12 mm (the landing of that link) + about 0.018 mm (lumens about its way) = 0.84 mm, at
most the 0.85 mm that the interface allows a generator. Two things were changed to make the sum hold: the two
competitions of the links are one step (the first rebuild's had two, 0.51 mm), and "a fifth of the vessel's length from
its junctions" became 15 um along the vessel (the fifth read the whole vessel). On the head the bed reads drawn vessels
within 1.20 mm (a piece of a capillary or a join) and 1.38 mm (a piece of a tie); the pattern hands drawn pieces 1.25 mm
beyond what is saved, so for the pieces of ties the sum needs 0.40 mm of drawn pieces beyond the built box where the
pattern gives 0.25.

Measured as the judge measured it (builds with another halo against the default 1.0 mm, what is saved compared piece
by piece with judge B's `same_tissue.py`): 12 of 25 builds save the same network as the build with 1.0 mm (3 mm at the fovea of eyes 6001, 6003, 6007 with 0.2, 0.4, 0.6, 0.8, 1.5 mm; the dense field about (1.45, 0.45) of eyes 6001 and 6002 with 0.4, 0.6, 0.8, 1.5 mm; the disc field of eye 6001 with 0.6 and 1.5 mm). What differs (pieces without the same piece or with another lumen, both ways, by bed): 6001_dense_h0.4: deep 66; 6001_dense_h0.6: deep 2; 6001_disc_h0.6: deep 4; 6001_fovea_h0.2: superficial 14, intermediate 58, deep 1652, connecting 92; 6001_fovea_h0.4: deep 356, connecting 24; 6001_fovea_h0.6: deep 25; 6002_dense_h0.4: deep 483, connecting 30; 6003_fovea_h0.2: nerve fibre layer 12, superficial 146, intermediate 91, deep 1518, connecting 96; 6003_fovea_h0.4: deep 209, connecting 2; 6003_fovea_h0.6: deep 177, connecting 2; 6007_fovea_h0.2: superficial 48, intermediate 102, deep 2608, connecting 142; 6007_fovea_h0.4: deep 726, connecting 25; 6007_fovea_h0.6: deep 260, connecting 9. The bed and its links apart from the other beds (the second judge's `jm_other.py`, exact pieces), for every build in which the bed or a vessel between beds differs: 6001_fovea_h0.2: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 92; 6001_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 24; 6002_dense_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 30; 6003_fovea_h0.2: the bed 6 pieces, its links 20, other vessels between beds (the ties of the bed among them) 76, the farthest 121 um inside the saved edge; 6003_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 2; 6003_fovea_h0.6: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 2; 6007_fovea_h0.2: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 142; 6007_fovea_h0.4: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 25; 6007_fovea_h0.6: the bed 0 pieces, its links 0, other vessels between beds (the ties of the bed among them) 9. In words: THE BED AND ITS LINKS ARE THE SAME IN 24 OF THE 25 BUILDS, down to a halo of 0.4 mm in every field and to 0.2 mm in two eyes of three. With 0.2 mm in eye 6003, 6 pieces of the bed carry another lumen and 20 pieces of links differ, at most 121 um inside the saved edge, where the superficial bed they land on differs (146 pieces). With 0.8 and 1.5 mm nothing differs in any bed (12 of 12); what differs below that is the pattern's deep bed and, below 0.6 mm, its other beds.

### 2.7 The amount (fault 7; rule 2.2 unchanged)

What rule 2.2 asks, by itself (the second judge's `jm_expect.py` and `jm_expect_package.py`, run here), and what stands
(the second judge's `jm_bed.py`, `jm_head.py`; judge B's window), mm/mm2:

| region | asked, the prototype's layer model (eyes 6001 to 6008) | asked, the package's layer model (seeds 1 to 300, mean +- SD) | stands now (eyes 6001 to 6008) | stands over asked |
|---|---|---|---|---|
| ring 0.5 to 1.4 mm about the fovea | 4.92 | 3.77 +- 1.42 | 4.84 +- 1.63 | by eye 1.02, 0.99, 1.08, 1.03, 0.80, 0.98, 1.05, 0.93 |
| ring, nasal / temporal / superior / inferior | 6.87 / 1.59 / 5.75 / 5.43 | 5.54 / 0.80 / 4.30 / 4.42 | 6.85 / 1.61 / 5.33 / 5.56 | 1.00 / 1.01 / 0.93 / 1.02 |
| rings 0.5-0.75 / 0.75-1.0 / 1.0-1.25 / 1.25-1.5 mm | 0.07 / 2.15 / 6.55 / 10.04 | - | 0.06 / 2.23 / 6.28 / 9.59 | |
| window 1 x 1 mm at 2 mm nasal | 26.1, 25.7, 22.4, 15.3, 21.6, 18.5, 17.1, 18.1 | 18.69 +- 2.98 | 23.2, 25.8, 23.8, 14.6, 21.9, 15.0, 15.9, 18.8 | |
| on the nerve head, 0.55 to 1.0 disc radii (eyes 6001 to 6004) | 35.2, 35.1, 33.8, 29.6 | - | 31.2, 30.1, 27.9, 24.1 | 0.89, 0.86, 0.83, 0.81 |

In what a 3 mm field saves (the build records; capillaries and joins that are made over what the rule asks): 0.883,
0.905, 1.005, 0.969, 0.833, 0.940, 0.877, 0.935 (mean 0.918 +- 0.054; the first rebuild 0.928 +- 0.044). Step by
step, eye 6001: asked 184.9 mm; traced where the sheet is 218.5; clear of drawn walls and of the other beds 182.2;
clear of a capillary of higher priority 162.1; without parts under 40 um 159.3; on ears 134.1; joins on ears 29.2.

*What share the drawn walls take*: 13.4 to 18.8 % of what is traced (eight eyes; 16.6 % in eye 6001). *When the
thinnest drawn vessels are no walls* (PROBES, no model: a drawn piece with a lumen below the limit is not read as a wall
by the bed; the other beds are not built again): below 12 um: made over asked 0.883 / 0.905 / 0.833 -> 0.901 / 0.927 /
0.842 (eyes 6001, 6002, 6005); below 15 um: 0.918 / 0.941 / 0.873. So a drawn table without its thinnest twigs moves
the amount by 1 to 4 points of what is asked, and the rows of ends with it.

Not changed, and still true: with the prototype's layer model the ring of a macular field holds about 5 mm/mm2 of this
bed, with the package's about 3.8; the threshold of 17.9 um stands against a layer of about 20 um there.

### 2.8 The text (fault 8)

`spec_3_6_amended.md` is written from the code as it stands (md5 of `proto/nfl.py` in its head): the rule item by item
with every hash (stream, names), every number and every order of handling; the amount; the reach; the interface; the
targets; the tests; and what became of each of the first rebuild's fourteen departures. The two wordings that the judge
found not to be the rules built are gone: the wall is the probe's rule (both tests), and the capillary of higher
priority is "a piece, itself clear of a wall, of another capillary of its sheet whose priority is higher".

## 3. The rules of the pattern after the mend

| rule | how it was held | result |
|---|---|---|
| A1 the same tissue in every field | judge B's `same_tissue.py`, field proper and what is saved | 38 of 40 comparisons hold the same pieces with the same lumens, both ways (4,847,717 pieces held against each other). The two that do not are of one small field, the 3 mm field on the head of eye 6003 against the disc field and against the 6 mm field beside the head, over what is saved: 2 pieces of the DEEP bed carry another lumen there; no piece is missing, and nothing of the bed of the nerve fibre layer or of its links and ties differs in any of the 40 |
| A2 the same bytes | every delivered field a second time from a fresh process with another PYTHONHASHSEED | 14 of 14 with the same bytes in all three files (the fourteen delivered fields; PYTHONHASHSEED the seed of the eye and 7 x seed + 13) |
| A3 a bounded reach | the sum of section 2.6; halos | the sum holds for the other beds (0.84 mm) and is 0.13 mm short for the pieces of ties on the head; measured: 12 of 25 builds with halos of 0.2 to 1.5 mm save the network of the default build. THE BED AND ITS LINKS ARE THE SAME IN 24 OF THE 25 BUILDS, down to a halo of 0.4 mm in every field and to 0.2 mm in two eyes of three. With 0.2 mm in eye 6003, 6 pieces of the bed carry another lumen and 20 pieces of links differ, at most 121 um inside the saved edge, where the superficial bed they land on differs (146 pieces). With 0.8 and 1.5 mm nothing differs in any bed (12 of 12); what differs below that is the pattern's deep bed and, below 0.6 mm, its other beds |
| A4 every vessel on a way, no blind end, no island, in every field | judge B's rows; section 2.1 | kept for the bed in every field built; 0 blind ends, 0 islands, 0 vessels on no way, 0 one-sided parts in the field proper of 31 of 32 fields (the fourteen delivered, ten more 6 mm fields, six fields on and across the nerve head, two dense fields); the 6 mm field of eye 6701 holds an island of the superficial bed (15 vessels, 1.535 mm, about 1.6 mm inferior of the fovea) that is there without the bed too (a PROBE without the bed holds the same island) and that the second judge found in the delivered prototype. NOT KEPT FOR THE OTHER BEDS in that one field; the bed does not take a piece of another bed out |
| A5 cost and peak memory | the build records (loads 3.7 to 5.4) | 3 mm: 10.1 to 12.4 s and 421 to 518 MB (the bed 1.8 to 2.9 s); disc field 16.1 to 22.8 s, 597 to 686 MB; 6 mm 30.5 to 33.4 s, 705 to 779 MB. Beside a build of the same field without the bed (a PROBE, later in the same session, so not at one load): eye6001_3mm_fovea: 12.4 s and 518 MB with it, 8.7 s and 379 MB without; eye6001_4p5mm_disc: 22.8 s and 686 MB with it, 11.1 s and 471 MB without; eye6003_3mm_fovea: 11.3 s and 491 MB with it, 8.3 s and 354 MB without; eye6003_4p5mm_disc: 16.1 s and 636 MB with it, 10.0 s and 453 MB without; eye6005_3mm_fovea: 11.5 s and 484 MB with it, 9.1 s and 345 MB without; eye6005_6mm_fovea: 30.5 s and 705 MB with it, 16.6 s and 555 MB without; eye6007_3mm_fovea: 10.5 s and 466 MB with it, 7.7 s and 346 MB without. The delivered refined prototype, with round 1's bed (the second judge's numbers, not measured here): 3 mm 9.3 to 9.6 s and 383 to 447 MB; 6 mm 24.3 s and 656 MB; the disc field 13.0 to 14.7 s and 537 to 542 MB. |
| no generator with a state | the syntax tree of `nfl.py` holds no name of a generator of random numbers; every draw is a hash of the eye's key, a stream and names | kept |
| no lumen from a solve; geometry reads no pressure and no flow | the code of `nfl.py` does not hold the words; lumens are hashes of names (1.12) | kept |
| the other beds piece for piece what they are without the bed | PROBE without the bed (length asked 0), the second judge's `jm_other.py` | 7 fields (3 mm of eyes 6001, 6003, 6005, 6007; the disc fields of eyes 6001 and 6003; 6 mm of eye 6005): of 1,203,250 pieces of the drawn vessels and of the superficial, the intermediate and the deep bed, 15 are not the same piece with the same lumen, kind, bed and role (eye6001_3mm_fovea 0; eye6001_4p5mm_disc 0; eye6003_3mm_fovea 0; eye6003_4p5mm_disc 0; eye6005_3mm_fovea 0; eye6005_6mm_fovea 15; eye6007_3mm_fovea 0); 108,067 carry another running number of their vessel (the labels `unit` and `link` of the table, no property of the tissue). Vessels between beds: 12,788 pieces are there only with the bed (its ties), 0 only without it, 0 with another lumen or label. THE 15 PIECES: in the 6 mm field of eye 6005, 153 um inside the saved edge, 0.15 mm of the superficial bed are there only WITH the bed: a twig that the pattern's own removal left standing on no way, on which a link of the bed lands and through which an ear runs (`revive`; the build's record: 0.152 mm brought onto a way in what is saved), and which a later step of the pattern takes out when nothing hangs on it. So the rule holds in six fields of seven, and in the seventh the bed keeps 15 pieces of another bed that would otherwise go; with `revive` off it would hold in all, and the patch of the superficial bed in the disc field of eye 6003 (2.01 mm) would stand dead again |

## 4. What was tried and is off

Kept as switches in `PARAMS["nfl"]`, each off, each measured above: `wall_end` ("none", "shift", "spare"), `wall_join`,
`join_spacing` ("hashed"), `link_sides`, `link_ground` (a link only on the ground of its own point: 2,277 of 7,135 link
points found no node, made over asked 0.798), `need_bed1` (the first rebuild's departure 3), `walls_from_um` (a probe).

## 5. Every number of a rule that was set or changed in this stage

| number | value | set on | by |
|---|---|---|---|
| `ear`: the longest ear | 0.45 mm | eye 6001 (3 mm) for its cost; the value itself from the sum of the reach (0.45 + 0.39 = 0.84 <= 0.85 mm) | made over asked 0.894 with 0.45, 0.897 with 0.55, 0.70 and 5.0 |
| `link_keep`: a landing keeps from the junctions of its vessel | 0.015 mm along the vessel (was a fifth of its length) | no eye: the first value tried, chosen to be local | - |
| `tie_reach` | 0.18 mm (5.2 has 0.30) | the head of eye 6002 | the share of the bed on the head on no ear (0.08: 27.5 %, 0.12: 14.9, 0.18: 9.4, 0.30: 8.4) and an AI vision look at a drawing of that head |
| `tie_tries`; `link_tries`; `tip_tries` | 48; 12 (the first rebuild's); 16 | the head of eye 6002 (48); not varied (16) | 12 roots: 13.6 % on no ear; 48: 11.8 % |
| `tie_root_beyond`: how far outside the head a root may lie | 0.18 mm | disc fields of eyes 6002 and 6003 | 0 / 0.06 / 0.18: 12.1 / 9.7 / 9.2 % and 8.7 / 6.5 / 6.6 % on no ear |
| `tie_pair`: the two places of a stretch are a pair within | 0.50 mm | the head of eye 6002 | 0: 17.6 %, 0.2: 15.2, 0.35: 10.7, 0.5 and any distance: 9.2 |
| the lumen of an arterial tie | a1 (1.22 capillary lumens; was a2) | no eye: specification 5.3 | - |
| `wander_um`; `wander_lengths` | 12 um; 0.15 to 0.5 mm | eyes 6001, 6002, 6005 (rows; 0, 6, 12 um tried); eye 6001 (an enlarged rendering); the wavelengths were not varied | section 2.4 |
| `join_shift` | 0 to 0.04 mm | eyes 6001, 6002, 6005 | (0, 0), (0, 0.04), (0.02, 0.06) tried: section 2.4 |
| `gap_end` | "join" | eyes 6001, 6002, 6005 | A4 0.199 -> 0.250 |
| `clear_of_beds`, `wall_in_space`, `revive`, `link_reads_joins` | on | disc fields of eyes 6001 to 6004 (lumens in space) | section 2.2 |
| in the code: a tie is taken 1.35 widest capillary lumens wide in the tests; a tie counts 1e-4 of its length in an ear; hashed lengths under a picometre break ties | | no eye | derived (v1 x exp(0.3) / 1.45), not tuned |

No number was set on eyes 6101, 6102, 6701 or 6702, on a test part of a dataset, or on a judge's number. Giarratano's
regions, ROSE and OCTA-500 were not opened in this stage.

## 6. What is not closed, and what still gives the bed away

1. **The ends and the links (faults 3, 4).** 46 ends of parts per mm2, 27 % of them nearer than 8 um to a drawn wall, a
   link at every end and every 0.30 mm (60 per mm2). Every way tried to thin them pays with the amount. What would do it
   without that price is not a rule of this bed: a capillary that passes a thin drawn vessel in depth instead of ending
   at its wall, which is the layer model's and the drawn table's to give.
2. **The pictures (fault 4).** No row at equal length of line is nearer to the real scans.
3. **The still tenth (fault 5).** 0.106 +- 0.027.
4. **The ties on the head.** 461 to 572 straight twigs per head, 22 to 27 mm of them where 42 to 56 mm of bed stand,
   some in stars about the end of one drawn twig (`sheets/for_the_owner_nerve_head_*.png`; an AI vision model's look).
   The rule reads no pathway: a tie goes to the nearest end of any drawn piece of the kind, a trunk included.
5. **The reach of a tie in the sum** (1.38 mm against 1.25 mm of drawn pieces handed): section 2.6.
6. **Links against lumens the bed does not read**: 2 to 6 pieces of links per large field overlap a vessel of the
   intermediate or the deep bed in space (the bed reads the lumens of the superficial bed and of the vessels between
   beds only); 6 to 25 pieces of links per 3 mm field overlap the superficial bed within the second judge's count,
   0 to 3 with the axis inside.
7. **Dead branches of the other beds wider than the bound of their own removal** that the bed does not reach stay
   (section 2.1).
8. **The amount** depends on the drawn table and on the layer model as before (section 2.7).
9. **The mapping onto `NerveFibreRequest` and `NerveFibreBed` was not built**; `spec_3_6_amended.md`, section 4, says what
   the two classes lack for this bed (which vessels of the superficial bed lie on a way; where their nodes are written;
   their lumens and those of the vessels between beds; a role per piece of the return; the bed takes no waviness; the
   call behind the removal).
10. Not measured again in this stage: the AngioVue picture rows other than the harness's; the lane beside a drawn artery
    (the judge's row 36); judge B's row of lumens side by side (row 21); a 6 mm rendering.

## 7. Mistakes of mine in this stage (each in `log.md` at its time)

- I changed `proto/nfl.py` while a queue was building: one field met the file half changed. Since then every queue runs
  on a frozen copy (`work/steps/`).
- I stopped a queue script and not its child, which went on building old code into the new folder: seen within a
  minute, the probe deleted and run again.
- The first freeze of the final code let two joins cross (1 to 7 crossings of the bed with itself at one depth per
  field, found by judge B's row on the delivered networks): mended (1.7, item 7), frozen again, everything built again.
- A removal with a wildcard that I asked for was refused by a safety check of the tool; nothing was removed. The fourteen
  networks were built again over their names, and the folders of the first freeze stay (`work/m/final`, records only).
- Three times I wrote the time of a log entry before reading the clock; all three are corrected to the clock.

## 8. Files

- `proto/`: the prototype with the mended bed (`nfl.py`, `beds.py`, `hashing.py`, `field.py` differ from the first
  rebuild's); `work/steps/proto_final2` is the frozen copy that built everything delivered (the same bytes).
- `networks/`: eyes 6001 to 6008 at 3 mm, 6001 and 6005 at 6 mm, 6001 to 6004 at 4.5 mm about the nerve head; each with
  `.build.json` (seconds, peak memory, md5 of nodes, segments and layers, PYTHONHASHSEED) and the bed's record in
  `.json` under `growth.nfl`. Build one: `work/run.sh work/make.py OUT SEED SIDE [--centre X Y | --disc]`.
- `measured.json`: the second judge's 37 rows before (round 1's bed), after the first rebuild (both the judge's words) and
  now (the judges' code, unchanged, `jcode/`); `work/m/extra.json`: the rules and the amount; `work/m/`: every result file.
- `spec_3_6_amended.md`: the text for the specification.
- `sheets/`: `for_the_owner_*` hold simulated panels only; `with_real_*` hold real scans too (OCTAGON healthy eyes on the
  Triton, AROMA scans graded Good on the PLEX Elite; no ROSE picture was opened in this stage).
- `log.md`: every hypothesis, run and result at its time.

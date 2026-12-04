# Stage "dead": the removal of what lies on no way, mended (round 3, prototype "combined")

4 December 2026. Builder's design and findings. Folder `octa/round3/dead/build/`: the mended copy in `proto/`, the
log in `log.md`, the short findings in `findings.md`, the amended text of the specification in
`spec_step11_amended.md`. Shaping eyes: 6001 to 6008 and 6901 to 6916; every number of a rule was set on them. The
judging eyes were not built or looked at. Judgements of drawings are those of an AI vision model (me).

## 0. In short

1. **The fault** (task 1). On the graph that the removal will see in the package (no bed of the nerve fibre layer in
   it), the delivered rule with its bound of 0.5 mm leaves a dead branch standing in what is saved in **8 of 24 shaping
   eyes** (9 branches, 0.54 to 0.71 mm across, all superficial bed; 17 of 96 fields). By the second judge's rows the
   field proper holds vessels on no way in 5 of 96 fields, of 4 eyes. With round 1's bed in the graph, as the
   prototype was delivered, 3 of 96 fields.
2. **The cause** (task 2), shown by building: **the seam**. Each of the nine is a piece of the superficial bed in a
   place that sleeves of arteries bound; built without sleeves every one is gone. Not the cut of the box, not
   regression, not a missing pathway, not the rim of the zone, not the crossing rule.
3. **The candidates** (task 3), each measured: (a) a larger bound: nothing left from 0.75 mm on in 96 fields; (b)
   joins to a live vessel: on a way by the graph, and three of the four large parts all but stand (58 % of what was
   made live below a tenth of its bed's speed); (c) the hashed switch under arteries: leaves 3 of 9; (d) a feed from
   the artery beside the part: blood runs 3 to 12 times too fast, because the solve hands such a root too much.
4. **The rule built** (task 4): candidate (a), **the bound 1.0 mm** (the halo), one number in the prototype's own
   function. Built without bed 0. Rules: A4 kept in every field built (62 fields; nothing left standing in
   what is saved; judge B: 0 on no way, 0 blind ends, 0 islands in every field proper; in the halo of one field a
   dead part wider than the bound, cut by the box, stays); A1: 0 pieces
   without the same piece in every pair of fields; A2: the same bytes; A3: the removal reaches 0.81 mm of its 1.0, and
   a halo of 1.5 mm gives the same network; A5: no slower, less memory (section 5).
5. **What it costs, and where the cost comes from** (section 6; the coordinator's note of 10:35). The bound itself
   takes little: 4.1 / 7.5 / 10.4 mm of superficial bed in 3 / 4 / 7 of 24 fields of 3 / 4 / 6 mm. **The order takes
   twenty times as much, in every field**: with the bed of the nerve fibre layer laid after the removal, 3.0 / 6.3 /
   10.0 mm of the superficial bed per field that lay on a way only through round 1's bed are dead and go under the
   delivered bound. As a picture would show it: the largest gap of the superficial bed in a 6 mm field is
   201 (165 to 273) um across before and 231 (186 to 283) um after; where the largest gap of an eye is new, the order made
   it in 19 of 24 eyes and the bound in 0 (6 mm). Seen through all beds the largest gap
   does not change (96 (80 to 136) um before, 96 (80 to 136) after).
6. **The order is not my subject and is the larger decision.** With a bed in the graph and the bound of 1.0 mm
   nothing is left in any of the 96 fields either, and the superficial bed keeps what the bed carries; in the
   delivered network those parts ran at 0.2 to 0.8 of their bed's speed, 45 % of their length below a tenth of it
   (six eyes, section 6.4). The copy builds either order.
7. **The root** (section 6.5): the growth engine feeds such a cell from the artery beside it, below vessel level; the
   pattern has no pathway there. What the solve would need is said; nothing of it is built.

## 1. How common, how wide (task 1)

**What was built.** The prototype as it is (`proto0/`, the files of `octa/round3/combined/proto` unchanged; md5 in
`work/proto_md5_combined.txt`), 24 shaping eyes (6001 to 6008; 6901 to 6916, grown here), four fields each: 3 mm
at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea (the three of the task) and 4.5 mm about the nerve head (added,
because the judges of the bed of the nerve fibre layer found the widest dead part of a development eye there). 96
builds, one process each (`code/census.py`, `code/q_census.sh`, `code/q_census_disc.sh`; records `census/e<eye>_<field>.json`).
The removal is watched, not changed: `wire.prune_dead` is wrapped and the graph it is given is copied before it runs.

**Two graphs from every build.** (a) *With round 1's bed 0*: the prototype as it is; the bed "stays" in the graph of the
removal. (b) *Without bed 0*: the links of bed 0 are left out of the copied graph, and the prototype's own removal, ties
of bare tips, courses and tables are run on it. That is a PROBE and equals a build in which bed 0 is not laid (bed 0 is
laid last and changes nothing of the other beds before the removal). (b) is the graph that the removal will see in the
package, where the bed is laid after it; every rule below was shaped on (b).

**Three counts beside each other.**
1. *The prototype's own record* (`growth.wiring` of the description): vessels left standing on no way in the built box;
   pieces left in what is saved. Lengths in the plane at the places of growth.
2. *My count of branches* (`code/deadlib.py`: the prototype's graph once more with its tree of blocks kept open). A
   *top branch* is a block that hangs on the live block, with all that hangs on it, or an island. For each: the diagonal
   of the box of all its vessels (its width), its vessels and length by bed, what it hangs on, and what the rule leaves
   standing of it (the vessels whose own branch is wider than 0.5 mm), in the built box, in what is saved and in the
   field proper.
3. *The second judge's rows* (`r2wiring.both_sides`, `ends_and_islands`, called unchanged on the saved files): vessels
   between junctions on no way in the field proper, a cut end at the edge of what is saved counting as joined to both
   sides; and the same over what is saved less a rim of 50 um, done as the judge of the mended bed did
   (`jm_saved_wiring.py`).

### 1.1 Without bed 0: by eye and field

Every field with something left in what is saved, or with a vessel on no way in the field proper by judge B's rows
(all other fields of the 96: nothing in what is saved, nothing in the field proper):

| eye | field | prototype's record, built box: vessels left; mm | prototype's record, what is saved: pieces; mm | branches wider than 0.5 mm left in what is saved (my count): width mm / vessels left / mm left (of it in the field proper) / hangs on | judge B, field proper: vessels on no way; mm | judge B, saved less 50 um: vessels; mm |
|---|---|---|---|---|---|---|
| 6002 | 3 mm at the fovea | 6; 3.07 | 13; 0.14 | 0.59 / 1 / 0.14 (0.14) / one node | 0; 0.00 | 4; 0.33 |
| 6911 | 3 mm at the fovea | 102; 11.33 | 297; 3.35 | 0.57 / 41 / 3.35 (0.68) / one node | 0; 0.00 | 0; 0.00 |
| 6912 | 3 mm at the fovea | 11; 1.36 | 56; 0.65 | 0.71 / 9 / 0.65 (0.65) / one place of an artery | 0; 0.00 | 1; 0.03 |
| 6002 | 4 mm about (0.5, 0) | 6; 2.82 | 13; 0.14 | 0.59 / 1 / 0.14 (0.14) / one node | 0; 0.00 | 4; 0.33 |
| 6906 | 4 mm about (0.5, 0) | 24; 4.38 | 41; 0.44 | 0.70 / 3 / 0.44 (0.00) / one node | 0; 0.00 | 3; 0.50 |
| 6911 | 4 mm about (0.5, 0) | 101; 8.72 | 557; 6.23 | 0.57 / 41 / 3.35 (3.35) / one node; 0.62 / 44 / 2.88 (0.40) / one node | 45; 4.14 | 82; 6.57 |
| 6912 | 4 mm about (0.5, 0) | 9; 0.65 | 56; 0.65 | 0.71 / 9 / 0.65 (0.65) / one place of an artery | 0; 0.00 | 0; 0.00 |
| 6002 | 6 mm at the fovea | 4; 1.30 | 13; 0.14 | 0.59 / 1 / 0.14 (0.14) / one node | 0; 0.00 | 0; 0.00 |
| 6004 | 6 mm at the fovea | 2; 0.41 | 21; 0.22 | 0.54 / 1 / 0.22 (0.22) / one node | 0; 0.00 | 1; 0.03 |
| 6005 | 6 mm at the fovea | 10; 1.89 | 26; 0.27 | 0.62 / 1 / 0.30 (0.00) / one node | 0; 0.00 | 1; 0.09 |
| 6904 | 6 mm at the fovea | 57; 6.84 | 229; 2.45 | 0.54 / 32 / 3.29 (0.00) / one node | 0; 0.00 | 19; 2.04 |
| 6906 | 6 mm at the fovea | 44; 7.20 | 41; 0.44 | 0.70 / 3 / 0.44 (0.44) / one node | 2; 0.46 | 3; 0.54 |
| 6911 | 6 mm at the fovea | 112; 9.70 | 557; 6.23 | 0.62 / 44 / 2.88 (2.88) / one node; 0.57 / 41 / 3.35 (3.35) / one node | 85; 6.78 | 85; 6.78 |
| 6912 | 6 mm at the fovea | 36; 4.53 | 56; 0.65 | 0.71 / 9 / 0.65 (0.65) / one place of an artery | 0; 0.00 | 1; 0.04 |
| 6003 | 4.5 mm about the nerve head | 30; 3.07 | 186; 2.01 | 0.56 / 26 / 2.01 (2.01) / one node | 26; 2.14 | 26; 2.14 |
| 6005 | 4.5 mm about the nerve head | 2; 0.43 | 28; 0.30 | 0.62 / 1 / 0.30 (0.30) / one node | 0; 0.00 | 0; 0.00 |
| 6904 | 4.5 mm about the nerve head | 55; 7.36 | 307; 3.29 | 0.54 / 32 / 3.29 (3.29) / one node | 32; 3.54 | 32; 3.54 |

| field | fields | with something left in the built box (sum mm) | with something left in what is saved (sum mm) | judge B, field proper: fields; vessels; mm | judge B, saved less 50 um: fields; vessels; mm |
|---|---|---|---|---|---|
| 3 mm at the fovea | 24 | 23 (64.0) | 3 (4.14) | 0; 0; 0.00 | 13; 46; 4.79 |
| 4 mm about (0.5, 0) | 24 | 24 (61.6) | 4 (7.46) | 1; 45; 4.14 | 11; 102; 9.15 |
| 6 mm at the fovea | 24 | 24 (82.1) | 7 (10.41) | 2; 87; 7.24 | 18; 140; 13.05 |
| 4.5 mm about the nerve head | 24 | 23 (59.9) | 3 (5.60) | 2; 58; 5.68 | 9; 69; 6.31 |

So, without bed 0: **8 of 24 shaping eyes hold a branch wider than 0.5 mm that the removal leaves standing in what is
saved** of at least one of the four fields (9 distinct branches: two in eye 6911). In five of them the part left is a
piece of bed of 2.0 to 3.3 mm (eyes 6003, 6904, 6911 twice) or 0.4 to 0.65 mm (6906, 6912); in three only the stalk of
the branch is left (6002, 6004, 6005: 0.14 to 0.30 mm; everything that hung on it was at most 0.5 mm across and went).
**By judge B's rows the field proper holds vessels on no way in 5 of 96 fields, of 4 eyes** (6003, 6904, 6906, 6911;
2 to 85 vessels, 0.46 to 6.78 mm). That is one shaping eye in six by the judge's row in these four fields and one in
three by the prototype's record; the judges found three of ten.

### 1.2 With round 1's bed 0 (the prototype as it is)

| field | fields | prototype's record: with something left in the built box (sum mm) | with something left in what is saved (sum mm) | judge B, field proper: fields; vessels; mm (of bed 0 mm) |
|---|---|---|---|---|
| 3 mm at the fovea | 24 | 22 (36.3) | 0 (0.00) | 0; 0; 0.00 (0.00) | 
| | | | | none |
| 4 mm about (0.5, 0) | 24 | 20 (30.9) | 1 (0.44) | 1; 1; 0.28 (0.28) | 
| | | | | 6904: saved 0.00 mm, judge 1 vessels 0.28 mm; 6906: saved 0.44 mm, judge 0 vessels 0.00 mm |
| 6 mm at the fovea | 24 | 24 (51.6) | 2 (0.67) | 2; 3; 0.74 (0.28) | 
| | | | | 6004: saved 0.22 mm, judge 0 vessels 0.00 mm; 6904: saved 0.00 mm, judge 1 vessels 0.28 mm; 6906: saved 0.44 mm, judge 2 vessels 0.46 mm |
| 4.5 mm about the nerve head | 24 | 22 (23.8) | 0 (0.00) | 1; 2; 1.06 (1.06) | 
| | | | | 6916: saved 0.00 mm, judge 2 vessels 1.06 mm |

With the bed in the graph the same builds have next to nothing left: the bed's capillaries, which are never taken out,
carry the parts that are dead without them (in every 3 mm field 0.9 to 5.8 mm of the superficial bed lies on a way only
through bed 0: section 6.2). By the task's note the switch "revive" of the mended bed hid dead parts in the same way (I
did not run that bed); and it is why the specification could report 49 clean fields of 50.

### 1.3 The widths

| width of the dead branch mm | 0.1 to 0.2 | 0.2 to 0.3 | 0.3 to 0.4 | 0.4 to 0.5 | 0.5 to 0.6 | 0.6 to 0.7 | 0.7 to 0.8 | 0.8 to 1 | 1 to 1.25 | over 1.25 |
|---|---|---|---|---|---|---|---|---|---|---|
| all in the built boxes (96 fields): branches (mm of vessel) | 9057 (2097) | 3035 (1241) | 1557 (898) | 739 (559) | 240 (275) | 99 (160) | 43 (92) | 13 (31) | 2 (10) | 0 (0) |
| box at least 0.3 mm inside the built box: branches (mm of vessel) | 3804 (1028) | 895 (457) | 256 (233) | 56 (82) | 14 (35) | 5 (14) | 6 (11) | 0 (0) | 0 (0) | 0 (0) |
| with a piece in what is saved: branches (mm of vessel) | 2516 (687) | 624 (322) | 190 (175) | 49 (72) | 11 (28) | 4 (11) | 6 (11) | 0 (0) | 0 (0) | 0 (0) |
| with a piece in the field proper: branches (mm of vessel) | 1805 (490) | 444 (234) | 141 (132) | 39 (58) | 9 (23) | 3 (8) | 5 (10) | 0 (0) | 0 (0) | 0 (0) |

Distinct branches wider than 0.5 mm with a piece in what is saved (a branch seen in several fields counted once): 0.54 mm (eye 6004), 0.54 mm (eye 6904), 0.56 mm (eye 6003), 0.57 mm (eye 6911), 0.59 mm (eye 6002), 0.62 mm (eye 6005), 0.62 mm (eye 6911), 0.70 mm (eye 6906), 0.71 mm (eye 6912).

What the branches left standing in the built boxes hang on (330 branches in 96 fields, a branch in two fields of an eye counted in each): one node: a junction of a live vessel: 262; places on drawn veins only: 26; one place on a drawn vein (nothing live at it): 19; nothing (an island): 13; one node: a place on a drawn vein that live vessels enter too: 4; one place on a drawn artery (nothing live at it): 4; one node: a place on a drawn artery that live vessels leave too: 1; places on drawn arteries only: 1.

The tail falls about threefold per 0.1 mm: 190, 49, 11, 4 (and 6 between 0.7 and 0.8 mm, which are two branches seen
in three fields each), none from 0.8 mm on with a piece in what is saved. In the BUILT box every field has branches left
standing (0.4 to 11 mm per field, 60 to 82 mm per 24 fields), and 305 of 330 lie within 0.3 mm of the edge of the built
box (303 within 0.1 mm): dead because the box cuts them, up to 1.2 mm wide. Those are no fault: they are why the removal has a bound.
All nine branches in what is saved are of the superficial bed; eight hang on one node, one on one place of an artery.

### 1.4 Where the two counts differ (shown on cases, `code/dbg_tie.py`)

1. **A cut end at the edge of what is saved.** Eye 6911, 3 mm: the branch (41 vessels, 3.35 mm, 0.68 mm of it in the
   field proper) is dead in the built box, before and after the ties of bare tips; its box ends 2.4 um inside the edge of
   what is saved (y -1.8976; edge -1.9). One piece is cut there, the cut end counts as joined to both sides, and judge B's
   row has 0. The 4 mm and the 6 mm field hold it whole: 45 and 85 vessels. The judge's row is a lower bound at the edge,
   as its docstring says.
2. **The ties of bare tips.** They are made after the removal and take "the nearest node on which a vessel still stands",
   dead or not. Eye 6912: the 0.65 mm left standing hangs on one place of an artery; a bare tip is tied to it, and after
   that it lies on a way. Prototype's record 56 pieces; judge B 0.
3. **The last peel.** The prototype counts pieces before `assemble.tables` takes blind ends once more; a stalk that is
   left alone ends blind and is gone in the file (eyes 6002, 6004, 6005). Judge B counts the file.
4. **Units.** The prototype counts links and lengths in the plane at the places of growth; judge B vessels between
   junctions and lengths in space along the wavy course (4.14 mm where the record has 3.75 mm in the field proper).
5. **A mistake of mine, corrected** (log 08:50): my first count "over what is saved less a rim" moved the edge of what
   is saved and so lost every cut end (100 to 230 vessels "on no way" per field). It is now the judge's own way
   (`jm_saved_wiring.py`), and the eight records made before were made again.

## 2. Why (task 2)

**The cases.** All nine distinct branches wider than 0.5 mm with a piece in what is saved, in eight eyes (6002, 6003,
6004, 6005, 6904, 6906, 6911 twice, 6912). Each was built again in a 2 mm field about its own middle with the
unchanged prototype and its records open (`code/why.py`, `code/q_why2.sh`; records and drawings in `why2/`,
`work/why_cases.json`). Nothing of the prototype is changed for that: its functions are wrapped (`sprout.grow`: every
tip and how it ended; `sprout.regress`: what regression took; `field.grow_bed`: the places and what the tips of a bed may
not enter; `wire.prune_dead`: the graph before the removal). In the small field every case is the branch of the census
to the last number (rule A1, seen nine times). Then the same field was built three more times with ONE step changed.

| eye | box of the branch (mm) | width mm | vessels; mm | hangs on | the old rule leaves mm | tips of its sprouts: fused / ended within a step of a sleeve / left the plane | capillaries between beds at it | nearest live vessel of its own bed um (mean of its nearest tenth) | regression: parts taken at it; of them that had joined it to something that is live now | BUILT WITHOUT SLEEVES: superficial bed in its box mm (as delivered); of it on no way | built with under_artery_every 0.8: on no way in its box mm; branches wider than 0.5 mm left | built with a halo of 1.5 mm | drawing |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6002 | [1.0052, -1.1291, 1.5402, -0.8815] | 0.59 | 26; 2.04 | one node, a junction of a live vessel | 0.14 | 32 / 6 / 0 | 0 | 0.0 (42.6) | 9; 0 | 4.41 (2.27); 0.00 | 2.04; 1 | the same branch | `why2/e6002_x127ym101_00_0.59mm.png` |
| 6003 | [3.6441, -1.1138, 4.0741, -0.7611] | 0.56 | 26; 2.01 | one node, a junction of a live vessel | 2.01 | 20 / 3 / 0 | 0 | 0.0 (53.7) | 4; 0 | 4.10 (2.37); 0.00 | 0.00; 0 | the same branch | `why2/e6003_x386ym94_00_0.56mm.png` |
| 6004 | [-2.3585, -2.065, -1.8808, -1.8176] | 0.54 | 20; 1.58 | one node, a junction of a live vessel | 0.22 | 26 / 2 / 0 | 0 | 0.0 (23.9) | 6; 0 | 4.07 (2.15); 0.00 | 0.07; 0 | the same branch | `why2/e6004_xm212ym194_00_0.54mm.png` |
| 6005 | [3.2388, 2.1242, 3.6706, 2.5705] | 0.62 | 23; 2.62 | one node, a junction of a live vessel | 0.30 | 21 / 5 / 0 | 0 | 0.0 (41.6) | 5; 0 | 4.59 (3.26); 0.00 | 1.19; 0 | the same branch | `why2/e6005_x345y235_00_0.62mm.png` |
| 6904 | [3.1288, -0.9961, 3.5382, -0.6446] | 0.54 | 32; 3.29 | one node, a junction of a live vessel | 3.29 | 35 / 5 / 1 | 1 | 51.8 (70.1) | 7; 0 | 3.94 (3.27); 0.00 | 0.00; 0 | the same branch | `why2/e6904_x333ym82_00_0.54mm.png` |
| 6906 | [-1.2372, 1.5371, -0.9572, 2.1828] | 0.70 | 11; 1.69 | one node, a junction of a live vessel | 0.44 | 18 / 6 / 0 | 0 | 0.0 (47.6) | 13; 1 | 6.31 (1.88); 0.00 | 0.58; 0 | the same branch | `why2/e6906_xm110y186_00_0.70mm.png` |
| 6911 | [0.3439, -1.8976, 0.6296, -1.4021] | 0.57 | 41; 3.35 | one node, a junction of a live vessel | 3.35 | 57 / 3 / 0 | 1 | 53.4 (77.4) | 15; 0 | 5.04 (3.31); 0.00 | 3.31; 1 | the same branch | `why2/e6911_x42ym215_00_0.57mm.png` |
| 6911 | [0.2422, -2.4018, 0.6073, -1.8986] | 0.62 | 44; 2.88 | one node, a junction of a live vessel | 2.88 | 41 / 5 / 0 | 0 | 0.0 (53.3) | 9; 0 | 5.94 (3.00); 0.00 | 2.88; 1 | the same branch | `why2/e6911_x42ym215_01_0.62mm.png` |
| 6912 | [1.1247, 0.4755, 1.5792, 1.0255] | 0.71 | 29; 2.12 | one place on a drawn artery | 0.65 | 35 / 7 / 0 | 0 | 41.1 (57.4) | 16; 0 | 10.02 (4.68); 0.00 | 0.56; 0 | the same branch | `why2/e6912_x135y75_00_0.71mm.png` |

**What the records say, case by case, is one thing nine times: the seam.**
- **Built without sleeves (`sleeve_scale` 0) every case is gone.** The superficial bed in the box of the case is longer
  (2.2 to 4.7 mm becomes 3.9 to 10.0 mm) and none of it lies on no way; no branch wider than 0.5 mm meets the box. That
  is the proof by building: the part has no way because the sleeves of the arteries round it cut it off.
- **Not the cut of the built box**: with a halo of 1.5 mm each case is the same branch to the last number; every box
  lies 0.86 to 2.0 mm inside the built box of the census field.
- **Not regression**: it took 4 to 16 parts at each case, and none of them had joined the case to anything that is live
  now (one part of thirteen in eye 6906).
- **Not a pathway that was not made**: no case holds a node of a drawn vein, and only one (eye 6912) a place of a drawn
  artery; no arm or stem is missing at any of them. The cases are tissue that no pathway enters at all.
- **Not the rim of the avascular zone**: the nearest case lies 1.2 mm from the fovea.
- **Not the crossing rule**: no case ends at a junction that a crossing made.
- What is left: 2 to 7 tips of each case ended within a step of a sleeve; no tip left the plane at a node of any case
  (one in eye 6904, with its capillary); at most one capillary between beds stands at a case. A part of the bed in a
  place that sleeves bound on all sides but a narrow one grows as a small net of its own and gets no second join.
- The cells are NOT closed: with the plane of the bed cut into cells by what its tips may not enter, every case lies
  in a cell that opens to the rest of the plane, also when a way has to be 64 um wide. The bed does not cross the
  mouth all the same. (My first run of this measure read every cell as closed: the erosion took the edge of the window
  for a barred place. Corrected; the first run is kept in `why2_first/`.)

Two drawings stand for the nine (`why/e6911_3_00_0.57mm.png`: the fork of two arteries; `why/e6904_f6_00_0.54mm.png`:
three arteries round one part; `why/e6912_f3_00_0.71mm.png`: a strip between two arteries that run side by side, of
which the removal leaves one loop on a place of a twig). My reading of the drawings is an AI vision model's.

**Why the judges' eyes have more.** Not built here (they are the judges'); what follows is unverified by me. By the report of the judge of the mended
bed the two parts of eyes 6801 and 6803 are of the superficial bed, 0.69 and 0.76 mm across, 4.5 and 5.6 mm long: the
same kind and size as the two of eye 6911.

## 3. The candidates, each measured before one was chosen (task 3)

All on the graph without bed 0. The fields: the 96 of the census for (a); for (b), (c) and (d) the nine cases, each in
a field that holds it whole with at least 1.2 mm round it (3 mm about its own middle, `code/q_caseflow.sh`,
`caseflow/`), because a case at the edge of what is saved has its blood cut by the solve (below). Blood is the second
judge's solve, run unchanged (`flow_solve.py`): red-cell speed per piece, by length.

### (a) A larger reach

The prototype's rule with another bound, computed in the census run itself from one tree of blocks per field
(`code/cand_a_table.py`, `work/cand_a.json`):

| bound mm | fields of 96 with something left in what is saved | left: vessels; mm | taken out of what is saved, sum of 24 fields of 3 / 4 / 6 mm / disc (mm) | of it more than with 0.5 mm | saved pieces decided otherwise with the graph cut 0.3 mm inside the built box (a halo of 0.7 mm) | cut 0.5 mm inside (a halo of 0.5 mm) |
|---|---|---|---|---|---|---|
| 0.35 | 66 | 824; 77.6 | 187.7 / 322.2 / 626.6 / 270.1 | -9.3 / -11.3 / -24.5 / -4.8 | 0 in every field | 0 in every field |
| 0.5 (as delivered) | 17 | 333; 27.6 | 197.1 / 333.5 / 651.1 / 274.9 | | 0 | 0 |
| 0.75 | 0 | 0; 0 | 201.2 / 341.0 / 661.5 / 280.5 | 4.1 / 7.5 / 10.4 / 5.6, all but 0.2 mm of the superficial bed | 0 | 52 pieces in one disc field, up to 0.14 mm inside what is saved |
| 1.0, 1.5, 2.0, none | 0 | 0; 0 | the same | the same | 0 | 143 pieces in one 3 mm field (0.31 mm inside) and the 52 |

- **Left on no way:** nothing in any of the 96 fields from 0.75 mm on.
- **Taken out:** 27.6 mm more in 96 fields than now (the nine branches as far as each field holds them), 0.016 % of the
  length not drawn in what is saved. Nothing is added.
- **Blood:** nothing is made live, so nothing new can stand.
- **The reach as a sum:** the rule reads a branch of at most the bound, the node it hangs on and the fact that nothing
  else joins it: the bound, and nothing beyond it. A part that is dead only because the graph ends holds a place where
  the graph ends, so with a bound b it lies within b of the edge of the graph: with b at most the halo it cannot lie in
  what is saved. Measured on the graph cut inside the built box: with 0.7 mm of halo left no piece of what is saved is
  decided otherwise in 96 fields, whatever the bound, also with none; with 0.5 mm left a bound of 0.75 mm decides 52
  pieces otherwise in one field, 0.64 mm from the edge of the graph, and a bound of 1.0 mm or none 143 more in another,
  0.81 mm from it. So the rule with a bound of 1.0 mm is seen to reach 0.81 mm of its 1.0 (the delivered bound: 0.3
  to 0.4 mm of its 0.5, by the specification). Section 5 has the builds with smaller halos.
- **A1, cost:** section 5, on real builds; the cost is that of the delivered rule (one tree of blocks).

### (b) A join to a live vessel on the missing side

Built in the copy (`proto/wire.py`: `_joins`, `_decide`, `POLICIES`; `dead_wide` "join"). A dead branch wider than 0.5
mm and at most 1.0 mm gets a join at every end of its core (the vessels that the old rule would leave standing), at
the node farthest from where it hangs, and further joins while a node is 0.3 mm from every join made; what is still on
no way after that goes. Four kinds of join were measured. Every one of them puts all nine cases on a way by the graph
(judge B's rows: 0 vessels on no way in the field proper in every one of the nine fields under every policy). The
question was the blood.

First on eye 6911 (4 mm and 6 mm fields; the bed's mean speed there is 1.6 to 2.1 mm/s):

| what the join leads to | the first part (it hangs by a capillary between beds) | the second part (it hangs on a junction of its own bed) |
|---|---|---|
| "other": a capillary to a live node of ANOTHER BED | 0.05 mm/s in both together, all of their length below a tenth of the bed's mean | |
| "sides": a vessel from the DRAWN ARTERY beside it (wall within 80 um) | 18.8 mm/s (quartiles 7.6, 13.6, 26.6); 32 mm/s in the join | cut by the edge of what is saved in that field |
| "under": ITS OWN BED, by the prototype's capillary under an artery made at the end of the part | 1.83 mm/s (0.55, 1.35, 2.60); 11 % below 0.2 mm/s | 0.035 mm/s; with three such joins 0.013 mm/s |
| "vein": a vessel to the DRAWN VEIN that crosses it | 0.17 mm/s | 0.092 mm/s |

Then policy "lack" (the bed that the branch lacks: its own bed under the artery if it hangs on another bed, another bed
if it hangs on its own) on all nine cases:

| eye | joins in the built box (by kind) | the part made live in the box of the case: mm; mean red-cell speed mm/s (quartiles); share of its length below a tenth of its bed's mean | its bed in what is saved, mean mm/s | the other vessels in its box: intermediate mm/s (share below a tenth of that bed's mean); deep |
|---|---|---|---|---|
| 6002 | 5 {'bed': 4, 'vein': 1} | 0.14; 0.123 (0.11, 0.12, 0.14); 0.091 | 0.932 | -; - |
| 6003 | 2 {'bed': 2} | 2.14; 0.073 (0.02, 0.06, 0.11); 0.957 | 2.292 | 0.222 (0.203); 0.2 (0.203) |
| 6004 | 4 {'bed': 4} | 0.23; 0.978 (0.70, 0.88, 1.27); 0.0 | 0.901 | 0.163 (0.0); 0.202 (0.0) |
| 6005 | 4 {'bed': 3, 'vein': 1} | 0.30; 4.772 (3.69, 4.56, 5.37); 0.0 | 1.081 | 0.308 (0.122); 0.755 (0.018) |
| 6904 | 5 {'bed': 5} | 3.54; 0.096 (0.04, 0.06, 0.14); 0.838 | 1.755 | 0.681 (0.089); 0.768 (0.035) |
| 6906 | 3 {'bed': 2, 'same': 1} | 0.46; 0.14 (0.09, 0.13, 0.18); 0.455 | 1.084 | 0.228 (0.121); 0.174 (0.146) |
| 6911 | 3 {'bed': 2, 'under': 1} | 3.69; 1.836 (0.56, 1.35, 2.61); 0.066 | 1.564 | 0.789 (0.091); 0.112 (0.464) |
| 6911 | 3 {'bed': 2, 'under': 1} | 3.09; 0.061 (0.02, 0.04, 0.08); 0.93 | 1.564 | 0.162 (0.409); 0.114 (0.484) |
| 6912 | 3 {'bed': 2, 'vein': 1} | 0.75; 3.692 (2.08, 3.57, 4.96); 0.0 | 0.963 | 0.534 (0.055); 0.243 (0.0) |

All parts together: 14.3 mm made live in the boxes of the cases; 8.3 mm of it (58 %) below a tenth of its bed's mean speed; 1.1 mm in parts whose mean is more than three times its bed's.

Policy "both" (a join to its own bed AND a capillary to another bed at every end): 6002 0.45, 6003 0.004, 6004 1.14,
6005 4.5, 6904 0.20, 6906 0.25, 6911 1.16 and 0.061, 6912 3.8 mm/s; the same 58 % of the length below a tenth
(`design_parts/joins_both.md`).

- **Left on no way:** nothing, by the graph.
- **Added:** 2 to 5 capillaries per case, 0.03 to 0.21 mm each; made live 14.3 mm in the nine cases.
- **Blood: it runs in five parts and all but stands in three of the four large ones** (eye 6003, eye 6904, the second
  of eye 6911: 0.07, 0.2, 0.06 mm/s where their bed has 1.6 to 2.3). 58 % of all that was made live runs below a tenth
  of its bed's mean. That is the fault of "revive" over again: on a way by the rule, and no blood.
- **Why:** a part that sleeves cut off lies in tissue that no feeding pathway enters. In the box of the second part of
  eye 6911 the intermediate and the deep bed of the DELIVERED pattern run at 0.16 and 0.11 mm/s (their beds: 0.83 and
  0.75), under eye 6003 at 0.22 and 0.20: the cell is quiet in all three beds, and every place a capillary can lead to
  has nearly the pressure of the place where the part hangs. Where the part hangs on one bed and the join leads to
  another that is fed from elsewhere (the first part of eye 6911) blood runs like the bed's.
- **A1:** the rule's own check (the same rule on the graph cut 0.3 mm inside) has 0 pieces and 0 joins decided
  otherwise in every case field. Not held against another field with `same_tissue.py`: set aside before that.
- **Reach as a sum:** the bound of the branch (1.0 mm), the join (sleeve up to 0.2 mm, 12 um beyond it, 50 um to the
  nearest node: 0.26 mm), and the liveness of the node it lands on.
- **Cost:** one more tree of blocks per round of joins (two or three rounds): 14 to 22 s for the 4 mm field of eye
  6911 where the delivered rule takes 14 s.

### (c) A mend of the step that makes such branches

The step is the seam. The prototype has a switch for it, off as delivered: `under_artery_every`, one capillary of the
superficial bed under an artery with a sleeve at hashed nodes, about one per 0.8 mm. Each case built with it (last but
one column of the table of section 2): **six of nine are no longer wider than 0.5 mm** (0 to 1.2 mm of the case's box
stay on no way and go as small branches), **three stay as they are** (eye 6002 and both parts of eye 6911, 2.0, 3.3
and 2.9 mm). A hashed rule lowers the number of cases; it cannot keep a rule that says "every". The builders of the
pattern set this switch aside for two other rows (the bed held together no better; 0.102 of the plateau within 20 um
of the wall of arteries of 20 to 30 um, where at most 0.10 is asked: the combined design, section 0); I did not
measure those again. Made only where the removal finds a dead part, the same capillary is the join "under" of (b).

### (d) What the cases suggest besides: a feed from the artery

The cases are cells without a feeding pathway. Policy "feed": vessels from the drawn artery beside the part (wall
within 80 um), one at every end and one more every 0.15 mm, and capillaries to another bed:

| eye | joins in the built box (by kind) | the part made live in the box of the case: mm; mean red-cell speed mm/s (quartiles); share of its length below a tenth of its bed's mean | its bed in what is saved, mean mm/s | the other vessels in its box: intermediate mm/s (share below a tenth of that bed's mean); deep |
|---|---|---|---|---|
| 6002 | 9 {'artery': 4, 'bed': 5} | 0.14; 11.813 (10.10, 10.94, 14.00); 0.0 | 0.938 | -; - |
| 6003 | 6 {'artery': 4, 'bed': 2} | 2.14; 5.529 (2.36, 4.65, 7.86); 0.04 | 2.348 | 1.585 (0.079); 0.425 (0.116) |
| 6004 | 7 {'artery': 3, 'bed': 4} | 0.23; 10.556 (6.52, 8.51, 15.21); 0.0 | 0.905 | 1.211 (0.0); 0.203 (0.177) |
| 6005 | 8 {'artery': 4, 'bed': 4} | 0.30; 6.244 (1.93, 2.67, 12.03); 0.0 | 1.078 | 0.582 (0.0); 1.786 (0.014) |
| 6904 | 9 {'artery': 4, 'bed': 5} | 3.54; 7.38 (1.95, 4.89, 11.10); 0.0 | 1.807 | 2.204 (0.008); 2.583 (0.0) |
| 6906 | 4 {'artery': 1, 'bed': 3} | 0.46; 2.584 (1.70, 2.37, 3.41); 0.0 | 1.08 | 2.053 (0.0); 1.127 (0.116) |
| 6911 | 13 {'artery': 10, 'bed': 3} | 3.69; 7.072 (2.29, 6.27, 10.18); 0.025 | 1.598 | 2.832 (0.003); 0.918 (0.154) |
| 6911 | 13 {'artery': 10, 'bed': 3} | 3.09; 7.126 (2.16, 4.13, 9.34); 0.0 | 1.598 | 1.417 (0.129); 1.24 (0.023) |
| 6912 | 4 {'artery': 1, 'bed': 3} | 0.75; 3.692 (2.08, 3.57, 4.96); 0.0 | 0.963 | 0.534 (0.055); 0.243 (0.0) |

All parts together: 14.3 mm made live in the boxes of the cases; 0.2 mm of it (1 %) below a tenth of its bed's mean speed; 11.7 mm in parts whose mean is more than three times its bed's.

Blood runs in all nine and stands nowhere, and it runs 3 to 12 times too fast; the beds below are carried along (under
the second part of eye 6911 the intermediate bed goes from 0.16 to 1.42 mm/s, the deep from 0.11 to 1.24; under eye
6904 from 0.68 and 0.77 to 2.2 and 2.6). The reason is the solve's reading, not anatomy: it gives every arterial root
the demand of all tissue nearer to it than to another root, and a root where the pattern has none takes a wide cell
(770 pL/s through one precapillary arteriole in eye 6911). Whether such a cell should have a pathway, and how much
blood it gets, is a question for the plan of the solve (specification 5.4, which is owed) and for the rule "no place
inside a sleeve". It is not built further here.

### The choice

**(a) with a bound of 1.0 mm.** It is the only candidate that keeps rule A4 and leaves no vessel standing without
blood that it put there; it adds nothing; it is one number in a function that the port carries anyway. Joins of
capillaries (b) keep the rule by the graph and fail it in substance in three of the four large cases; feeds from the
artery (d) bring blood at several times the speed of the bed and change what the solve is given; the hashed switch
(c) leaves three of nine. What (a) costs is said in section 6: the dead parts go, and with them 2.0 to 3.3 mm of the
superficial bed in a place between arteries (written before the gaps were measured: section 6.3 and 6.4 show that
the larger cost is the order in which the bed of the nerve fibre layer is laid, and that round 1's bed did carry
blood into the two wide parts of eye 6911).

**Why 1.0 mm.** Set on the 96 fields of eyes 6001 to 6008 and 6901 to 6916: the widest dead branch with a piece in
what is saved is 0.71 mm, and from 0.75 mm on nothing is left; the two of the judges' eyes are 0.69 and 0.76 mm (read
from their report; I did not build those eyes, so this is unverified by me). 0.75 mm would leave the next eye's 0.8 mm standing; the tail falls about threefold per
0.1 mm, so about one field in a thousand should hold a branch wider than 1.0 mm (an extrapolation from 21 branches
between 0.5 and 0.8 mm in 96 fields, not a measurement). And 1.0 mm is the halo: a dead branch that reaches what is
saved and is at most as wide as the halo lies whole in the built box; a wider bound would let the rule take out parts
that the box cuts.

## 4. The rule that was built (task 4)

In the copy `proto/` (the prototype's files; four of them changed: `wire.py`, `field.py`, `assemble.py`, `beds.py`).
The frozen choice is the last block of `proto/beds.py`:

| parameter of the copy | value | what it is |
|---|---|---|
| `bed0` | "none" | round 1's bed of the nerve fibre layer is not laid; so no piece of bed 0 is in the graph of the removal ("before": as delivered) |
| `dead_wide` | "remove" | the rule below ("leave": the delivered rule by the delivered code; "join": the candidates of section 3 (b) and (d), set aside) |
| `dead_wide_reach` | 1.0 mm | THE BOUND of the removal |
| `prune_reach` | 0.5 mm | the delivered bound; read by the record only (what goes on a branch wider than this is counted by itself) |
| `prune_check_shrink` | (0.3,) mm | unchanged: the rule run again on the graph of a box smaller by this on every side |

**Built without bed 0.** The task leaves the choice ("without bed 0, or with round 1's bed as the prototype has it");
the copy lays none, because that is the graph the removal will see in the package, where the mended bed is laid after
it with "revive" off. Everything in sections 4 to 6 is of networks without a bed of the nerve fibre layer.

**The rule, from the code** (`wire.prune_dead` -> `wire._decide` -> `wire.tree_of_blocks`):

1. *The graph.* Every link of the built box that is not drawn (`role != tree_role`); bed 0 would stay and never go
   (`stays`), and there is none. Vessels between junctions are found by `sprout.chains` (a node with three or more
   links, or a node of a drawn vessel, is a junction). A vessel with two different junctions is an edge. One node more,
   the source, is joined to every junction that is a node of a drawn artery, one, the sink, to every junction on a
   drawn vein, and an edge joins source and sink.
2. *The live block* is the biconnected part that holds the edge between source and sink. A vessel is on a way without
   a repeated node from a drawn artery to a drawn vein exactly when it is in that block.
3. *The tree of blocks.* From the live block outwards, a block hangs on its parent at one cut node (`via`). The box of
   a block is the smallest rectangle along the axes that holds the end nodes of the links of its vessels; the box of
   its *branch* is that of the block and of all blocks that hang on it, seen from the live block. Blocks that the live
   block does not reach are islands; the branch of each is the whole island. A vessel that is in no block (a loop on
   one node, a ring without a junction, a vessel with a free end) is a branch by itself, with the box of its own
   links.
4. *The decision.* `goes = not in the live block and diagonal of the box of its branch <= dead_wide_reach` (1.0 mm).
   A dead vessel on a wider branch is left standing and counted (`left_standing_on_no_way_in_the_built_box`, and
   `..._in_what_is_saved` for the links both of whose ends lie in the save box).
5. *The record* (`growth.wiring` of the description): the rule and its numbers; vessels taken out, their length, by
   bed; of these, those the delivered bound takes and those on a branch wider than 0.5 mm (in all, and of what is
   saved); pieces of the ring taken out; left standing (built box, what is saved); the length taken out of what is
   saved and its share of the length not drawn there; and the links of what is saved that the rule decides otherwise
   on the graph of a box smaller by 0.3 mm on every side.

Nothing is drawn: no hash, no generator. Nothing is read of a pressure or a flow. Every step is a property of the
graph (blocks, cut nodes, boxes), so no order of handling can change the result; rule A2 is measured in section 5.

**It is the prototype's function with one number changed.** `_decide` with "remove" and the prototype's own
`_no_blood` with `prune_reach` = 1.0 give the same network, every column of both tables, in the three fields held
against each other (eye 6911 at 4 mm, eye 6002 at 3 mm, eye 6904 in a 3 mm field about its case:
`rules/equal_*.txt`). And with its two switches back (`bed0` "before", `dead_wide` "leave") the copy builds the
delivered networks: eye 6001 at 3 mm and at 6 mm, eye 6002 at 3 mm, every shared column of both tables equal
(`rules/delivered_*.txt`; the copy's segment table has one column more, `mended`, 0 in every row under the chosen rule).

**What else is in the copy, and is not the rule:** `wire._joins`, `wire.POLICIES` and the switch `dead_wide` "join"
(the candidates (b) and (d) of section 3), with `join_reach`, `join_tie_reach`, `join_policy`, `join_every`,
`join_only_saved`; they are not run by the frozen copy. `wire.prune_dead_as_delivered` is the prototype's function
under another name.

## 5. The rules A1 to A5 after the mend, measured (task 4)

All with the frozen copy (no bed 0, bound 1.0 mm). The builds: `code/full_eye.sh` (the 3 mm, the 4 mm and the 6 mm
field of an eye, an odd 3 mm field about (0.137, -0.291) for ten eyes; on each the second judge's wiring rows and
solve, unchanged; `same_tissue.py` on the pairs), `code/q_rules.sh`, `code/q_extra.sh`, `code/q_last.sh`; records in
`full/`, `rules/`; summed by `code/summ.py` into `work/summ.json`.

**What was built, said plainly.** The three fields with the second judge's wiring rows and solve and the same tissue on the pairs: 12 eyes (6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6904, 6906, 6911, 6912); the odd field for 10 of them. For 12 more eyes (6901, 6902, 6903, 6905, 6907, 6908, 6909, 6910, 6913, 6914, 6915, 6916) only the 6 mm field was built with the frozen copy, with the judge's wiring rows and without the solve: the queue was cut for time. Fields at the nerve head with the frozen copy: 4 eyes (6001, 6003, 6005, 6904). For the fields that were not built with the frozen copy, what the rule leaves and takes is known from the census (all 24 eyes, four fields each, every bound), whose decision is the copy's: held equal, every column of both tables, on three fields (section 4).

### A4: every vessel on a way from an artery to a vein, in every field

| field | fields built (eyes) | left standing on no way: in what is saved / in the built box (fields) | judge B, field proper: vessels on no way / blind ends / islands / bare tips of drawn vessels | taken on a branch wider than 0.5 mm, of what is saved: fields; mm | taken out of what is saved, % of the length not drawn: mean (least to most) | pieces of what is saved decided otherwise on the smaller box |
|---|---|---|---|---|---|---|
| 3 mm at the fovea | 12 | 0 / 0 | 0 / 0 / 0 / 0 | 3; 4.14 | 0.85 (0.56 to 1.21) | 0 |
| 4 mm about (0.5, 0) | 12 | 0 / 0 | 0 / 0 / 0 / 0 | 4; 7.46 | 0.87 (0.64 to 1.17) | 0 |
| 6 mm at the fovea | 24 | 0 / 1 | 0 / 0 / 0 / 0 | 7; 10.41 | 0.85 (0.63 to 1.19) | 0 |
| 3 mm about (0.137, -0.291) | 10 | 0 / 0 | 0 / 0 / 0 / 0 | 2; 5.36 | 0.81 (0.57 to 1.18) | 0 |
| 4.5 mm about the nerve head | 4 | 0 / 0 | 0 / 0 / 0 / 165 | 3; 5.60 | 0.76 (0.60 to 0.87) | 0 |

- **Nothing is left standing on no way in what is saved, in any field built**, and by the census scan in none of the
  96 fields. Before the mend the same graphs left a branch wider than 0.5 mm in what is saved in 17 of the 96 census
  fields (8 of 24 eyes).
- **In the built box, outside what is saved, one field of 96 holds a dead part wider than the bound**: eye 6916 at
  6 mm, 11 vessels, 1.9 mm (three beds), in the corner of the halo and partly beyond the built box (its box reaches
  0.74 mm past the edge), hanging on places of drawn veins only. It is dead because the box ends, which is what the
  bound is there for; none of it is saved. (With 0.5 mm, 94 of the 96 built boxes held such parts, 268 mm in all.)
- **By the second judge's rows the field proper holds no vessel on no way, no blind end, no island and no bare tip
  of a drawn vessel in any macular field.** In the four fields at the nerve head: 39 to 44 bare tips of drawn vessels
  in the field proper (eyes 6001, 6003, 6005, 6904), where the delivered networks of the same fields have 18 to 25 and
  the order alone gives the same 39 to 44: tips on the nerve head that only round 1's bed 0 touched; the bed that is
  laid afterwards has to take them.
- **Parts joined to one side only:** one each in two fields (eye 6005 at 4 mm, eye 6906 at 3 mm), of no length in the
  field proper, and the same part in the delivered networks: the save box cuts them.
- **The count over what is saved LESS A RIM OF 50 um** (the way of the judge of the mended bed) has a few vessels in
  the margins: 3 mm at the fovea: 29 vessels (2.8 mm) in 8 of 12 fields, where the delivered networks of the same fields have 24 (2.4 mm) in 6; 4 mm about (0.5, 0): 11 vessels (1.2 mm) in 5 of 12 fields, where the delivered networks of the same fields have 14 (2.0 mm) in 5; 6 mm at the fovea: 34 vessels (3.8 mm) in 16 of 24 fields, where the delivered networks of the same fields have 32 (4.7 mm) in 16. They are the cut of the save box, not dead parts: by the copy's record no piece of what is saved
  is on no way in the graph of the built box, of which what is saved is a part; and shown on eye 6001: a 7 mm field holds all that the 6 mm field
  saves inside its field proper, the judge's row there is 0, and what the 6 mm field saves is piece for piece in it
  (404,912 pieces held against each other, 0 without the same piece; `rules/wide7_e6001*.json`). A junction near the
  edge loses an arm whose middle lies outside, and no end is left that the count could read as cut. A judge who counts
  this way will find these; the delivered networks have as many.
- **Tips of drawn vessels left bare in the built box** (the ties of 5.2, item 4, run after the removal): mended 16 / 127 / 570 in 12 / 12 / 24 fields of 3 / 4 / 6 mm; delivered 13 / 97 / 386; with the order alone 14 / 123 / 558. Nearly all of the increase is the order: a tip that only round 1's bed 0 touched is bare when the ties are made, and is tied to a node of the three beds within 0.08 mm or left bare. None is in a field proper of the macula by the judge's row.

### A1: the same tissue in every field

The second judge's `same_tissue.py`, unchanged: every piece of what the smaller field saves is looked for in the larger
field and the reverse (place of both ends, lumen, kind, bed, role).

| pair (the smaller field in the larger, and the reverse) | region | eyes | pieces held against each other | without the same piece | another lumen | another kind, bed or role |
|---|---|---|---|---|---|---|
| 3 mm in 6 mm at the fovea: concentric | its field proper | 3 | 488,592 | 0 | 0 | 0 |
| 3 mm in 6 mm at the fovea: concentric | what the smaller field saves | 12 | 3,025,814 | 0 | 0 | 0 |
| 3 mm at the fovea in 4 mm about (0.5, 0): shifted | its field proper | 3 | 488,592 | 0 | 0 | 0 |
| 3 mm at the fovea in 4 mm about (0.5, 0): shifted | what the smaller field saves | 12 | 3,025,814 | 0 | 0 | 0 |
| 4 mm about (0.5, 0) in 6 mm: shifted | its field proper | 3 | 863,530 | 0 | 0 | 0 |
| 4 mm about (0.5, 0) in 6 mm: shifted | what the smaller field saves | 12 | 4,736,072 | 0 | 0 | 0 |
| 3 mm about (0.137, -0.291) in 6 mm: odd | its field proper | 3 | 485,876 | 0 | 0 | 0 |
| 3 mm about (0.137, -0.291) in 6 mm: odd | what the smaller field saves | 10 | 2,503,168 | 0 | 0 | 0 |

No piece without the same piece, no other lumen, no other label, in any pair. The removal's own check (the rule on the
graph of a box smaller by 0.3 mm on every side) decides no piece of what is saved otherwise in any field built.

### A2: the same bytes from two fresh processes

Eye 6001 at 3 mm, eye 6003 at 3 mm, eye 6911 at 4 mm (the eye with the most to remove), each built twice in fresh
processes with PYTHONHASHSEED 1 and 4242: the node table, the segment table and the layer file are the same bytes
(md5), and the description is the same but for its clock and its memory (`rules/bytes_*.txt`).

### A3: a bounded reach

*By its rule* the removal reads the tissue within **1.0 mm** of a vessel (the bound; 0.5 mm before): a branch of at
most the bound, the node it hangs on, and the fact that nothing else joins it. *As a sum:* a part that is dead only
because the graph ends holds a place where the graph ends; with the bound b it lies within b of the edge of the built
box; what is saved begins `halo` = 1.0 mm inside that edge; so with b <= halo the removal cannot take out of what is
saved a part that a larger box would show to be live. That sum holds for the removal on a graph that is the tissue.
**It is not a sum for the whole pattern**: the graph near the edge of the built box is not the tissue (growth has a
measured reach of 0.73 to 0.87 mm and no proven bound: specification 6.2), and by rule the two reaches add to more
than the halo, as they did with 0.5 mm. What holds the pattern is the measurement, as before:

- *The removal alone, on the census graphs cut inside the built box* (96 fields, section 3 (a)): with 0.7 mm of halo
  left no piece of what is saved is decided otherwise, whatever the bound; with 0.5 mm left the bound of 1.0 mm
  decides 195 pieces otherwise in two fields, the farthest 0.81 mm from the edge of the graph. So the removal with the
  bound of 1.0 mm is seen to reach 0.81 mm of its 1.0 (with 0.5 mm: 0.3 to 0.4 of 0.5, by the specification).
- *The whole pattern built with another halo* (`same_tissue.py` against the default build, what the field saves):

  | eye and field | halo 0.6 mm: pieces of what is saved without the same piece (each way); another lumen; in the field proper; how far inside what is saved | halo 0.8 mm | halo 1.5 mm |
  |---|---|---|---|
  | 6001, 3 mm at the fovea | 25 and 0; 0; 0; 0.12 mm (deep 25) | 0 and 0; 0; 0 | 0 and 0; 0; 0 |
  | 6002, 3 mm at the fovea | 0 and 0; 0; 0 | 0 and 0; 0; 0 | 0 and 0; 0; 0 |
  | 6003, 3 mm about its case | 2 and 2; 17; 0; 0.10 mm (deep 2) | 0 and 0; 10; 0 | 0 and 0; 0; 0 |
  | 6007, 3 mm at the fovea | 76 and 83; 55; 0; 0.13 mm (deep 70, connecting 6) | 0 and 0; 0; 0 | 0 and 0; 0; 0 |
  | 6904, 3 mm about its case | 0 and 62; 4; 0; 0.17 mm | 0 and 0; 13; 0 | 0 and 0; 0; 0 |
  | 6911, 4 mm about (0.5, 0) | 0 and 0; 10; 0 | 0 and 0; 0; 0 | 0 and 0; 0; 0 |
  | 6912, 3 mm at the fovea | 0 and 0; 0; 0 | 0 and 0; 0; 0 | 0 and 0; 0; 0 |

  **With 1.5 mm in place of 1.0 mm the saved network is the default build piece for piece, lumen for lumen, in all
  seven fields.** With 0.8 mm every piece is there in all seven; in the two fields near the nerve head (3 mm about the
  cases of eyes 6003 and 6904) 10 and 13 pieces of the deep bed have another lumen (by up to 2.7 um), 0.06 and 0.13 mm
  inside what is saved. With 0.6 mm four fields differ in pieces of the deep and the intermediate bed up to 0.17 mm
  inside what is saved, none in a field proper.
  **None of it is the removal's.** In the four fields where it was asked (eyes 6001 and 6007 at 0.6 mm; the fields
  about the cases of eyes 6003 and 6904 at 0.8 mm) the same pieces differ in the same way when the removal is the
  delivered one (bound 0.5 mm; `rules/halo_old_*`). It is growth's reach, which the specification has.
- **Seen on the way, and not the mend's: growth reaches farther than the specification measured.** The lumens that
  move with a halo of 0.8 mm in the field of eye 6904 lie 0.13 mm inside what is saved, which is 0.93 mm from the edge
  of the built box (eye 6003: 0.86 mm). The specification's largest was 0.87 mm, with "room to spare 0.13 mm of 1.0",
  and it names a reach above 0.9 mm as the reason to raise `halo`. That field lies near the nerve head (about (3.3,
  -0.8) mm); whether the specification's measurement had a field there I did not check. With 1.0 mm against 1.5 mm
  nothing moves in it. The room to spare is 0.07 mm by this one field.

### A5: cost and peak memory, beside the delivered prototype

Each build in a process of its own, the delivered prototype (`proto0`, with its bed 0) and the mended copy in turn,
twice, on a machine with a load of about 5 on four cores (`rules/cost_*.json`):

| field | delivered: seconds; peak MB | mended: seconds; peak MB | the removal itself, both |
|---|---|---|---|
| 3 mm (eyes 6001, 6002, 6911) | 11.0 to 13.2; 435 to 449 | 8.9 to 12.0; 357 to 379 | 0.8 to 1.2 s |
| 6 mm (eyes 6001, 6911) | 25.7 to 34.5; 626 to 683 | 20.5 to 36.2; 567 to 592 | 2.3 to 4.9 s |

The mended copy is no slower and needs less memory, because it lays no bed 0; the removal costs what it cost (one
tree of blocks, and one more for its check on the smaller box). A 3 mm field stays under 20 s and under 1 GB; a 6 mm
field costs 21 to 36 s and under 0.6 GB (a 7 mm field of eye 6001: 24 s, 641 MB). Over all fields built:
3 mm at the fovea: build 12 s in the median and 19 s at most, peak 353 MB and 372 MB at most (12 fields); 4 mm about (0.5, 0): build 16 s in the median and 22 s at most, peak 450 MB and 472 MB at most (12 fields); 6 mm at the fovea: build 22 s in the median and 33 s at most, peak 561 MB and 597 MB at most (24 fields) (with two to five queues of this stage and other work on the machine).

## 6. The pattern after the mend: what moved, what it costs, and where the cost comes from

Two things separate the mended copy from the delivered prototype, and they are measured apart wherever they can be:
**the order** (the bed of the nerve fibre layer is no longer in the graph of the removal: given by the task) and
**the bound** (1.0 mm for 0.5 mm: the mend). Three networks of the same field say which did what: *delivered* (bed 0
of round 1 in the graph, bound 0.5), *order alone* (no bed 0, bound 0.5) and *mended* (no bed 0, bound 1.0).

### 6.1 The rows of the pattern that the mend could move

The second judge's `measure_net.py` (parts basic and nasal) and solve, unchanged, on the 4 mm field about (0.5, 0)
of the eight eyes 6001 to 6008 (`code/q_rows.sh`, `rows/`, `work/rows.json`); mean and SD of the eyes:

| row | delivered (round 1's bed 0 in the graph, bound 0.5 mm) | mended (no bed 0, bound 1.0 mm) | largest change in one eye |
|---|---|---|---|
| length at 2 mm nasal, superficial (mm/mm2) | 27.49 +- 3.85 | 27.07 +- 4.3 | -1.66 (eye 6006) |
| length in the ring 0.5 to 1.4 mm, superficial (mm/mm2) | 25.55 +- 2.51 | 25.44 +- 2.59 | -0.376 (eye 6003) |
| loop area wall to wall at 2 mm nasal, superficial (um2) | 3649 +- 465 | 3683 +- 474 | +115 (eye 6006) |
| closedness wall to wall at 2 mm nasal, superficial | 0.4433 +- 0.0788 | 0.44 +- 0.0816 | -0.0122 (eye 6005) |
| share of length below a tenth of the mean speed, superficial (field proper) | 0.1454 +- 0.012 | 0.152 +- 0.0135 | +0.0114 (eye 6007) |
| mean red-cell speed, superficial (mm/s, field proper) | 1.177 +- 0.265 | 1.298 +- 0.311 | +0.214 (eye 6003) |
| share of the bed in its largest connected part, superficial | 0.933 +- 0.0325 | 0.9395 +- 0.0324 | +0.00906 (eye 6006) |
| length at 2 mm nasal, intermediate (mm/mm2) | 25.31 +- 1.62 | 25.31 +- 1.62 | +0 (eye 6001) |
| length in the ring 0.5 to 1.4 mm, intermediate (mm/mm2) | 26.26 +- 1.45 | 26.26 +- 1.45 | +0 (eye 6001) |
| loop area wall to wall at 2 mm nasal, intermediate (um2) | 6181 +- 1.01e+03 | 6181 +- 1.01e+03 | +0 (eye 6001) |
| closedness wall to wall at 2 mm nasal, intermediate | 0.646 +- 0.0312 | 0.646 +- 0.0312 | +0 (eye 6001) |
| share of length below a tenth of the mean speed, intermediate (field proper) | 0.09904 +- 0.0051 | 0.09911 +- 0.00576 | +0.0077 (eye 6007) |
| mean red-cell speed, intermediate (mm/s, field proper) | 0.5624 +- 0.0997 | 0.6071 +- 0.113 | +0.0767 (eye 6007) |
| share of the bed in its largest connected part, intermediate | 0.9956 +- 0.00185 | 0.9956 +- 0.00185 | -3.81e-08 (eye 6005) |
| length at 2 mm nasal, deep (mm/mm2) | 23.77 +- 2.11 | 23.77 +- 2.11 | +0 (eye 6001) |
| length in the ring 0.5 to 1.4 mm, deep (mm/mm2) | 23.47 +- 1.96 | 23.47 +- 1.96 | +0 (eye 6001) |
| loop area wall to wall at 2 mm nasal, deep (um2) | 6627 +- 538 | 6627 +- 538 | +0 (eye 6001) |
| closedness wall to wall at 2 mm nasal, deep | 0.6241 +- 0.074 | 0.6241 +- 0.074 | +0 (eye 6001) |
| share of length below a tenth of the mean speed, deep (field proper) | 0.09857 +- 0.00856 | 0.09964 +- 0.0108 | +0.007 (eye 6005) |
| mean red-cell speed, deep (mm/s, field proper) | 0.5797 +- 0.11 | 0.6209 +- 0.12 | +0.0657 (eye 6003) |
| share of the bed in its largest connected part, deep | 0.9951 +- 0.00239 | 0.9951 +- 0.00239 | -2.22e-16 (eye 6007) |
| ring 0.5 to 1.4 mm, three beds: share of length below a tenth of the mean speed | 0.1188 +- 0.00648 | 0.1223 +- 0.0084 | +0.00757 (eye 6003) |
| length taken out of what is saved, % of the length not drawn | 0.419 +- 0.0918 | 0.7986 +- 0.118 | +0.579 (eye 6002) |
| vessels on no way in the field proper (judge B) | 0 +- 0 | 0 +- 0 | +0 (eye 6001) |
| tips of drawn vessels left bare (built box) | 8.375 +- 4.03 | 10.75 +- 6.02 | +6 (eye 6006) |

- **The two deeper beds do not move**: their amounts, loop areas and closedness are the same to the last digit
  (nothing of them hung on bed 0, and no dead part of them is wider than 0.5 mm in these fields).
- **The superficial bed** loses 0.1 mm/mm2 in the ring and 0.4 mm/mm2 at 2 mm nasal in the mean (1.7 mm/mm2 in one
  eye, 6006): that is the order (eye by eye the column "without bed 0, old removal" equals the mended one but in eye
  6911, `work/rows_table.txt`). Loop area +1 %, closedness -0.003, the share of the bed in its largest part +0.007.
- **The speeds** rise by 7 to 10 % in all three beds and the still share of the superficial bed from 0.145 to 0.152:
  the networks compared have no bed 0, so the blood that the judge's solve hands the roots passes three beds and not
  four. This is the absence of the bed, not the removal, and it will move again when the mended bed is laid.
- **Eye 6911**, where the bound takes most: still share of the superficial bed 0.133 delivered, 0.149 with the order
  alone (two dead parts standing, counted as still), 0.143 mended.

### 6.2 What goes: the order and the bound

From the census (one tree of blocks per field, every bound; `work/order_options.json`), length in the plane taken out
of what is saved, sums over the 24 fields of a kind:

| field | all beds: delivered / order alone / mended (mm; % of the length not drawn) | superficial bed: delivered / order alone / mended (mm) | the ORDER takes of the superficial bed, per field | the BOUND takes, per field (in how many fields of 24) |
|---|---|---|---|---|
| 3 mm at the fovea | 124.2 / 197.1 / 201.2 (0.49 / 0.78 / 0.79 %) | 73.9 / 146.5 / 150.6 | 3.0 mm (0.9 to 5.8) | 0.17 mm (3) |
| 4 mm about (0.5, 0) | 182.5 / 333.5 / 341.0 (0.45 / 0.83 / 0.84 %) | 97.4 / 247.9 / 255.3 | 6.3 mm (2.8 to 10.1) | 0.31 mm (4) |
| 6 mm at the fovea | 410.5 / 651.1 / 661.5 (0.53 / 0.84 / 0.85 %) | 210.3 / 450.2 / 460.5 | 10.0 mm (5.9 to 15.6) | 0.43 mm (7) |
| 4.5 mm about the nerve head | 153.9 / 274.9 / 280.5 (0.42 / 0.75 / 0.76 %) | 23.0 / 142.4 / 148.0 | 5.0 mm (2.1 to 8.7) | 0.23 mm (3) |

**The order takes twenty times what the bound takes, and it takes it in every field.** What goes with the order are
parts of the superficial bed of at most 0.5 mm across that lay on a way only through capillaries of round 1's bed of
the nerve fibre layer. Those that were drawn (section 6.3) lie in a place between arteries, as the nine wide parts do;
whether all of them are parts that sleeves cut off was not measured. With the bed laid after the removal they are
dead when the removal runs, and the DELIVERED bound takes them. The target of the specification (7.1, H3: at most 0.5 % of the length not drawn taken
out of what is saved) is met by the delivered pattern (0.42 to 0.53 %) and not by any network without the bed in the
graph (0.75 to 0.85 %), whatever the bound.

### 6.3 What it costs as a picture would show it: the gaps (the coordinator's note of 10:35)

**One definition** (`code/gaps.py`; it is written into every record, `gaps/e<eye>.json`). The gap at a place is the
radius of the largest circle about it that holds no vessel and no place where the pattern lets no capillary be. The
largest gap of a field is the largest such circle whose centre lies in the field proper; it is given by its diameter.
Measured in the plane on a grid of 4 um over what the field saves.
- *View "superficial"*: the vessels are the pieces of bed 1 that are not drawn, and the lumens of the drawn arteries
  and veins. Barred are the places where the prototype's own barrier of the superficial bed is whole: its avascular
  zone, the nerve head, and the sleeves of arteries. The barrier is not rebuilt: the tool reads the function that the
  build hands the removal.
- *View "all beds"*: the vessels are the pieces of beds 1 to 3 and the capillaries between beds and to the drawn
  vessels (bed 4), and the drawn lumens; barred are the places that the barriers of all three beds bar. Bed 0 is left
  out of every network of this view (the mended copy lays none), so that the views compare the same beds.
- *The loop about a gap*: the pixels free of vessels and barred places that are joined to its centre, as an area.
- A gap is *one that the mend made* when its circle holds a place where the delivered network had a piece of the view
  and the mended network has none. It is *the order's* when the network "order alone" has none there either, and *the
  bound's* otherwise.
- The three networks (delivered, order alone, mended) are built for the 6 mm field at the fovea of every eye; the 4 mm
  and the 3 mm field are read as windows of it (the same tissue by rule A1, section 5). 24 shaping eyes.

No number for healthy eyes is named here: I read no source for one in this stage.

| view | field | eyes | largest gap BEFORE: median (least to most), um across | with the ORDER alone | AFTER | eyes whose largest gap after is the pattern's own / the order's / the bound's | eyes in which the largest gap grew by more than 20 um | far from every vessel, 99.9th centile of the tissue: before -> after (um, median of the eyes) | tissue farther than 75 um from every vessel: before -> after (share, median; most) |
|---|---|---|---|---|---|---|---|---|---|
| superficial | 6 mm at the fovea | 24 | 201 (165 to 273) | 231 (186 to 283) | 231 (186 to 283) | 5 / 19 / 0 | 13 | 68 -> 78 | 0.00051 -> 0.00128; 0.00242 -> 0.00371 |
| superficial | 4 mm about (0.5, 0) | 24 | 160 (143 to 215) | 195 (157 to 274) | 195 (157 to 274) | 5 / 18 / 1 | 15 | 62 -> 74 | 0.00003 -> 0.00096; 0.00124 -> 0.00420 |
| superficial | 3 mm at the fovea | 24 | 160 (129 to 215) | 164 (129 to 225) | 164 (129 to 233) | 18 / 5 / 1 | 6 | 61 -> 66 | 0.00005 -> 0.00016; 0.00193 -> 0.00204 |
| all beds | 6 mm at the fovea | 24 | 96 (80 to 136) | 96 (80 to 136) | 96 (80 to 136) | 23 / 1 / 0 | 0 | 31 -> 32 | 0.00000 -> 0.00000; 0.00000 -> 0.00000 |
| all beds | 4 mm about (0.5, 0) | 24 | 94 (80 to 136) | 94 (80 to 136) | 94 (80 to 136) | 22 / 2 / 0 | 0 | 32 -> 32 | 0.00000 -> 0.00000; 0.00000 -> 0.00000 |
| all beds | 3 mm at the fovea | 24 | 94 (80 to 136) | 94 (80 to 136) | 94 (80 to 136) | 24 / 0 / 0 | 0 | 32 -> 32 | 0.00000 -> 0.00000; 0.00000 -> 0.00000 |

By eye, the 6 mm field:

| eye | SUPERFICIAL BED, 6 mm field: largest gap before / with the order alone / after (um across) | place after (mm) | what emptied it | loop about it before -> after (mm2) | largest gap about a place that the bound emptied (um; place) | taken in the field proper by the order / by the bound (mm of the bed, in the plane) | ALL BEDS, 6 mm: largest gap before -> after (um) | what emptied it | largest gap about an emptied place, all beds (um) |
|---|---|---|---|---|---|---|---|---|---|
| 6001 | 171 / 231 / 231 | (1.57, 2.41) | the order | 0.002 -> 0.135 | none | 11.9 / 0.0 | 82 -> 89 | the order | 89 |
| 6002 | 189 / 218 / 218 | (1.77, -2.64) | the order | 0.052 -> 0.124 | none | 15.4 / 0.0 | 86 -> 86 | the pattern's own | 72 |
| 6003 | 171 / 232 / 232 | (1.34, -2.18) | the order | 0.031 -> 0.098 | none | 8.4 / 0.0 | 112 -> 112 | the pattern's own | 82 |
| 6004 | 200 / 242 / 242 | (1.32, -2.85) | the order | 0.009 -> 0.187 | none | 8.8 / 0.0 | 122 -> 122 | the pattern's own | 98 |
| 6005 | 165 / 225 / 225 | (0.61, 1.18) | the order | 0.013 -> 0.093 | none | 8.1 / 0.0 | 94 -> 94 | the pattern's own | 64 |
| 6006 | 208 / 217 / 217 | (2.13, -0.31) | the order | 0.004 -> 0.152 | none | 10.7 / 0.0 | 97 -> 97 | the pattern's own | 91 |
| 6007 | 261 / 261 / 261 | (-1.90, 2.65) | the pattern's own | 0.095 -> 0.095 | none | 11.7 / 0.0 | 113 -> 113 | the pattern's own | 86 |
| 6008 | 192 / 204 / 204 | (2.09, 3.00) | the order | 0.090 -> 0.135 | none | 5.5 / 0.0 | 93 -> 93 | the pattern's own | 56 |
| 6901 | 273 / 273 / 273 | (-1.63, -2.97) | the pattern's own | 0.112 -> 0.112 | none | 5.7 / 0.0 | 111 -> 111 | the pattern's own | 94 |
| 6902 | 187 / 197 / 197 | (0.91, -0.86) | the order | 0.009 -> 0.060 | none | 5.5 / 0.0 | 104 -> 104 | the pattern's own | 104 |
| 6903 | 193 / 273 / 273 | (-2.53, 2.95) | the order | 0.126 -> 0.131 | none | 9.2 / 0.0 | 104 -> 104 | the pattern's own | 57 |
| 6904 | 265 / 265 / 265 | (-2.45, 2.25) | the pattern's own | 0.098 -> 0.098 | none | 5.8 / 0.0 | 109 -> 109 | the pattern's own | 72 |
| 6905 | 230 / 230 / 230 | (-1.69, -2.92) | the pattern's own | 0.100 -> 0.100 | none | 8.2 / 0.0 | 88 -> 88 | the pattern's own | 61 |
| 6906 | 194 / 194 / 194 | (-1.48, -0.45) | the pattern's own | 0.091 -> 0.091 | 190; (-1.17, 2.11) | 9.2 / 0.5 | 80 -> 80 | the pattern's own | 64 |
| 6907 | 201 / 238 / 238 | (2.14, -0.47) | the order | 0.092 -> 0.101 | none | 5.6 / 0.0 | 104 -> 104 | the pattern's own | 62 |
| 6908 | 204 / 283 / 283 | (0.27, 2.95) | the order | 0.147 -> 0.168 | none | 6.2 / 0.0 | 96 -> 96 | the pattern's own | 68 |
| 6909 | 227 / 235 / 235 | (1.93, -2.38) | the order | 0.006 -> 0.085 | none | 12.7 / 0.0 | 94 -> 94 | the pattern's own | 76 |
| 6910 | 215 / 274 / 274 | (2.92, 2.02) | the order | 0.000 -> 0.212 | none | 7.2 / 0.0 | 121 -> 121 | the pattern's own | 68 |
| 6911 | 208 / 267 / 267 | (1.85, -2.53) | the order | 0.104 -> 0.130 | 251; (0.35, -2.03) | 9.1 / 7.0 | 85 -> 85 | the pattern's own | 74 |
| 6912 | 208 / 229 / 229 | (0.11, 1.86) | the order | 0.082 -> 0.109 | 162; (1.13, 0.58) | 12.6 / 0.8 | 90 -> 90 | the pattern's own | 68 |
| 6913 | 208 / 232 / 232 | (1.75, -1.63) | the order | 0.055 -> 0.083 | none | 10.4 / 0.0 | 96 -> 96 | the pattern's own | 76 |
| 6914 | 180 / 188 / 188 | (2.67, 0.19) | the order | 0.043 -> 0.087 | none | 11.3 / 0.0 | 136 -> 136 | the pattern's own | 86 |
| 6915 | 182 / 186 / 186 | (2.57, -2.65) | the order | 0.073 -> 0.074 | none | 14.3 / 0.0 | 89 -> 89 | the pattern's own | 72 |
| 6916 | 180 / 206 / 206 | (-0.25, 1.66) | the order | 0.006 -> 0.098 | none | 12.9 / 0.0 | 129 -> 129 | the pattern's own | 72 |

**What the numbers say.**
1. **The delivered pattern has such gaps already.** Its largest gap of the superficial bed is 201 (165 to 273) um across
   in a 6 mm field. Whether the delivered removal made them (it takes 3.1 mm of the superficial bed per 3 mm field)
   or growth left them was not measured.
2. **After the mend the largest gap is 231 (186 to 283) um across** (6 mm), 195 (157 to 274) (4 mm), 164 (129 to 233) (3 mm). In
   13 of 24 eyes the largest gap of the 6 mm field grew by more than 20 um.
3. **In how many eyes the largest gap is one that the mend made**: 6 mm field: the pattern's own in 5 eyes,
   the ORDER's in 19, the BOUND's in 0. 4 mm: 5 / 18 / 1.
   3 mm: 18 / 5 / 1. So where the largest gap of an eye is new, it is nearly always
   the order that made it: the bed of the nerve fibre layer is no longer there to carry the part. The bound's own
   gaps in these fields are three of the nine cases (the others lie outside the 6 mm field or leave only a stalk):
   eye 6906 190 um at (-1.17, 2.11); eye 6911 251 um at (0.35, -2.03); eye 6912 162 um at (1.13, 0.58).
4. **The loop about the largest gap** (the superficial bed's hole as an area): 0.064 (0.000 to 0.147) mm2 at that place
   before, 0.101 (0.060 to 0.212) mm2 after (6 mm field; median, least to most).
5. **The bulk of the bed does not move**: the tissue that lies farther than 75 um from every superficial vessel and
   barred place is 0.05 % before and 0.13 % after; 0.24 % and 0.37 % of the field (median; most).
6. **Seen through all beds the mend does not show**: the largest gap of a 6 mm field is 96 (80 to 136) um before and
   96 (80 to 136) um after; it is one that the mend made in 1 of 24 eyes (4 mm: 2; 3 mm:
   0), and the largest gap about any emptied place is 72 (56 to 104) um. The intermediate and the deep bed
   run under the place where the superficial part went. A slab from the inner limiting membrane to the outer
   plexiform layer would show no hole; a slab of the superficial plexus alone would show one of up to 0.28 mm across
   where the delivered network drew a small net or strand.

**The three worst gaps that the mend made** (6 mm field; drawings with the beds in colours, four panels each: before
and after, the superficial bed alone and all beds; `gaps/`): eye 6908, 283 um across at (0.27, 2.95) mm, made by the order, 8 um there before (`gaps/e6908_largest.png`); eye 6910, 274 um across at (2.92, 2.02) mm, made by the order, 0 um there before (`gaps/e6910_largest.png`); eye 6903, 273 um across at (-2.53, 2.95) mm, made by the order, 79 um there before (`gaps/e6903_largest.png`). My reading of the drawings is an AI vision
model's: in each the delivered network holds a small net or strand of the superficial bed in a place bounded by
drawn vessels (two arteries in eyes 6908 and 6910, with a vein in the second; an artery and a vein in eye 6903),
with capillaries of round 1's bed 0 running over it; after the mend the place is empty of superficial capillaries and
the two deeper beds cross it. The drawings of eye 6911 show the gap that the bound made (`gaps/e6911_bound.png`: the
wedge between two arteries where its two wide parts stood) and that eye's largest (`gaps/e6911_largest.png`).

**A second measure, from the coordinator's note of 11:16: tissue far from every centre line.** The note names a
published yardstick (Chen, Moult and others 2021: the share of the parafoveal ring that lies more than 30 um from the
nearest vessel skeleton on pictures of an instrument: superficial slab 3.8 +- 1.1 %, 6 x 6 mm scans 8.1 +- 1.9 %; these
are the coordinator's reading of the paper, I did not read it). The same share **on the graph** (`code/gaps.py --far30`,
`far30/`): the centre lines are those of the pieces of the view that are not drawn and of every drawn vessel; the
tissue is the region less the places barred to all three beds and less the lumens of drawn vessels of 25 um and more.
9 eyes (6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6911), 6 mm field. A graph is not a picture (no blur, no threshold, no skeleton of a
picture), so the numbers stand beside the paper's as what they are and are not held against them here:

| view | region | share of the tissue farther than 30 um from the nearest centre line: BEFORE (delivered), mean +- SD of the eyes (least to most) | with the ORDER alone | AFTER (mended) | farther than 50 um: before -> after | farther than 75 um: before -> after |
|---|---|---|---|---|---|---|
| superficial | ring 0.5 to 1.5 mm from the fovea | 7.12 +- 1.73 % (3.64 to 9.73) | 7.50 +- 1.95 % (3.64 to 10.54) | 7.52 +- 1.95 % (3.64 to 10.54) | 1.29 -> 1.58 % | 0.123 -> 0.233 % |
| superficial | ring 1.5 to 3.0 mm from the fovea | 10.65 +- 2.24 % (5.93 to 13.11) | 11.62 +- 2.18 % (7.15 to 14.01) | 11.73 +- 2.18 % (7.15 to 14.01) | 2.60 -> 3.47 % | 0.337 -> 0.738 % |
| superficial | the 6 mm field | 10.89 +- 1.89 % (7.03 to 13.45) | 11.73 +- 1.88 % (7.92 to 14.00) | 11.80 +- 1.84 % (7.92 to 14.00) | 2.78 -> 3.54 % | 0.384 -> 0.773 % |
| all beds | ring 0.5 to 1.5 mm from the fovea | 0.04 +- 0.02 % (0.01 to 0.08) | 0.04 +- 0.03 % (0.01 to 0.08) | 0.04 +- 0.03 % (0.01 to 0.08) | 0.00 -> 0.00 % | 0.000 -> 0.000 % |
| all beds | ring 1.5 to 3.0 mm from the fovea | 0.10 +- 0.05 % (0.03 to 0.16) | 0.10 +- 0.06 % (0.03 to 0.18) | 0.11 +- 0.06 % (0.03 to 0.18) | 0.00 -> 0.00 % | 0.000 -> 0.000 % |
| all beds | the 6 mm field | 0.14 +- 0.07 % (0.05 to 0.24) | 0.15 +- 0.08 % (0.06 to 0.27) | 0.15 +- 0.08 % (0.06 to 0.27) | 0.00 -> 0.00 % | 0.000 -> 0.000 % |

In the ring of 0.5 to 1.5 mm the superficial bed has 7.12 +- 1.73 % (3.64 to 9.73) before and 7.52 +- 1.95 % (3.64 to 10.54) after (most
of what goes lies farther out); in the ring of 1.5 to 3.0 mm 10.65 +- 2.24 % (5.93 to 13.11) and 11.73 +- 2.18 % (7.15 to 14.01); in the
whole 6 mm field 10.89 +- 1.89 % (7.03 to 13.45) and 11.80 +- 1.84 % (7.92 to 14.00). The column "with the order alone" says how much of
the change is the order's. Through all beds next to no tissue lies 30 um from every centre line, before or after. The closed spaces between capillaries by distance from the zone (the note's measure (b)) were not measured by
me: that is left to the judge.

### 6.4 The order: did blood run in what the bed of the nerve fibre layer carried, and what the other order gives

**Blood in what the order takes.** The delivered 4 mm field of six eyes, the second judge's solve, the pieces of the
superficial bed that are gone when bed 0 is out of the graph, by themselves (`code/q_order.sh`, `order/`; `cand.py
--mark-missing-in`):

| eye | vessels of the superficial bed that the order takes (field proper, 4 mm); mm | their red-cell speed in the DELIVERED network: mean (median), mm/s | the superficial bed there, mean mm/s | share of their length below a tenth of the bed's mean | the same share in the bed around them | share below a hundredth |
|---|---|---|---|---|---|---|
| 6001 | 102; 5.77 | 0.24 (0.10) | 1.20 | 65 % | 17 % | 14 % |
| 6002 | 121; 7.82 | 0.74 (0.23) | 0.99 | 35 % | 15 % | 5 % |
| 6003 | 70; 5.49 | 0.59 (0.36) | 1.64 | 28 % | 13 % | 0 % |
| 6005 | 53; 3.75 | 0.58 (0.28) | 0.73 | 14 % | 12 % | 1 % |
| 6006 | 72; 6.40 | 0.25 (0.14) | 1.25 | 58 % | 14 % | 9 % |
| 6911 | 90; 6.44 | 0.76 (0.18) | 1.77 | 59 % | 14 % | 3 % |

In the delivered network these parts run at 0.2 to 0.8 of their bed's mean speed, and 45 % of their length (14 to 65 %
by eye) runs below a tenth of it, where the bed around them has 12 to 17 %. So round 1's bed carried them in the
graph, and in the solve half of their length all but stood. Eye 6911, all that the mended copy lacks (what the order
takes and the two wide parts): 147 vessels, 10.3 mm, 0.94 mm/s (median 0.47), 39 % below a tenth; by difference the
two wide parts (3.9 mm in that field proper) ran at about 1.2 mm/s with about 5 % below a tenth: **with round 1's
bed in the network the two wide parts of eye 6911 carried blood like their bed** (1.77 mm/s), where capillary joins
left the second of them standing (section 3 (b)). A bed of long capillaries that is fed elsewhere brings a pressure
that a short join to the neighbourhood does not.

**The other order** (the bed laid before the removal and staying in its graph, as the prototype had it; the bound 1.0
mm). From the census, with round 1's bed: nothing left on no way in any of the 96 fields, and 1.1 mm more taken than in
the delivered pattern in all 96 fields together. Built with the frozen copy and one switch (`{"bed0": "before"}`):
three fields (`code/q_order2.sh`, `order/bedfirst_*.json`). Eye 6911 at 4 mm: nothing left in the built box; 7.3 mm taken out of what is saved (0.42 %), the delivered amount to the hundredth of a millimetre; the superficial bed keeps 619.6 mm in what is saved where the mended copy keeps 605.8; judge B: 0 vessels on no way, 0 blind ends; the solve: the speeds and still shares of the delivered network (superficial 1.77 mm/s, 0.133). Eye 6904 at 6 mm: nothing left by the record; 16.4 mm taken (0.53 %); judge B: one vessel on no way in the field proper, and it is a capillary of round 1's bed 0 itself (277 um, a loop on one node at (0.85, -1.61)), the same one as in the delivered network: the pieces of that bed never go. Eye 6003 at the nerve head: nothing left; 4.9 mm taken (0.31 %); judge B: 0 on no way, 25 bare tips of drawn vessels in the field proper as in the delivered network (40 without the bed).

**What this means for the decision that is not mine.** The bound of 1.0 mm keeps rule A4 in either order. The order
decides what the superficial bed loses: with the bed laid AFTER the removal (the task's order, and the frozen copy)
3 / 6 / 10 mm per field of 3 / 4 / 6 mm and the gaps of 6.3; with a bed in the graph next to nothing, and parts that
are on a way through that bed with blood that runs slowly or not at all in half of their length. Which is the lesser
fault for pictures and labels is the owner's and the coordinator's call. It also depends on the mended bed, which I did
not build with: every number here is of round 1's bed.

### 6.5 The root: what such a cell would need to carry blood at the speed of its bed (for the plan of the solve; nothing of this is built)

The coordinator's note of 10:35, point 3. What is measured, then what follows from it.

**Measured.**
1. The nine dead parts are pieces of the superficial bed in a cell that sleeves of arteries bound on all sides but a
   mouth; no feeding pathway enters the cell and no drawn vein is in it (section 2). Built without sleeves they are
   live.
2. In the delivered pattern the two beds below such a cell are slow as well: 0.16 and 0.11 mm/s under the second part
   of eye 6911 (their beds: 0.83 and 0.75), 0.22 and 0.20 under eye 6003 (section 3 (b); the second judge's solve).
3. Joined by capillaries to their own bed or to a bed below, three of the four large parts all but stand: every place
   that a capillary can lead to has nearly the pressure of the place where the part hangs (section 3 (b)).
4. Fed from the artery beside them, they race: 5.5 to 11.8 mm/s, 3 to 12 times their bed's speed, 770 pL/s through one
   new vessel in eye 6911 (section 3 (d)). The solve as the judges run it (specification 5.4, item 3) gives an arterial
   root the demand of all tissue nearer to it than to any other arterial root.
5. **What the growth engine's own tree says** (`code/cell_feed.py`, read from the cached eyes; `work/cell_feed.json`).
   For the tissue sites in the box of each case: the drawn vessel at which the site's path towards the root first
   meets the node table, in the arterial and in the venous tree.

| eye | box of the branch mm2 | tissue sites in it | their demand pL/s (all beds) | ARTERIAL: share of that demand that the engine hangs on drawn arteries of 18 um and more (their lumens); on twigs under 18 um | steps below vessel level from a site to its drawn artery; mm along the tree at most | VENOUS: lumens um of the drawn veins that the sites drain to; mm in a straight line at most | share of the demand that drains to a drawn vein inside the box |
|---|---|---|---|---|---|---|---|
| 6002 | 0.133 | 8 | 285 | 0.62 (23 to 34 um); 0.38 | 0 to 2; 0.28 | 11 to 22; 0.25 | 0.50 |
| 6003 | 0.152 | 6 | 288 | 0.84 (19 to 113 um); 0.17 | 0 to 1; 0.11 | 12 to 132; 0.38 | 0.00 |
| 6004 | 0.118 | 7 | 234 | 1.00 (19 to 32 um); 0.00 | 0 to 1; 0.16 | 9 to 11; 0.23 | 0.43 |
| 6005 | 0.193 | 7 | 226 | 0.71 (30 to 120 um); 0.29 | 0 to 2; 0.39 | 17 to 153; 0.21 | 0.86 |
| 6904 | 0.144 | 5 | 279 | 1.00 (33 to 43 um); 0.00 | 0 to 2; 0.36 | 11 to 55; 0.35 | 0.00 |
| 6906 | 0.181 | 10 | 470 | 0.90 (26 to 36 um); 0.10 | 0 to 2; 0.28 | 11 to 25; 0.28 | 0.00 |
| 6911 | 0.142 | 7 | 345 | 1.00 (26 to 31 um); 0.00 | 0 to 1; 0.18 | 10 to 22; 0.31 | 0.00 |
| 6911 | 0.184 | 5 | 246 | 1.00 (33 to 42 um); 0.00 | 0 to 2; 0.31 | 12 to 18; 0.40 | 0.40 |
| 6912 | 0.250 | 14 | 480 | 0.92 (18 to 32 um); 0.07 | 0 to 2; 0.30 | 9 to 14; 0.17 | 0.85 |

   In all nine cases **the engine feeds the cell from the arteries that bound it**: 62 to 100 % of the demand of the
   sites in the box hangs on drawn arteries of 18 um and more (lumens 19 to 120 um), by 0 to 2 steps below vessel
   level, at most 0.39 mm along the tree. The rest hangs on twigs of about 10 um. The sites drain into drawn veins of 9
   to 26 um (in three cases also wider ones, 55 to 153 um) at most 0.40 mm away, inside the box in five cases, just outside in the others.
   The demand of the sites in a box is 226 to 480 pL/s for all beds (0.12 to 0.25 mm2; 1,200 to 2,600 pL/s per mm2),
   with the blood flow of the eye as the network's trait has it. (The box of a branch holds 5 to 14 sites, some of
   them nodes of the bounding arteries themselves; this is a reading of the engine's tree, not a solve.)

**What follows.** The pattern makes a pathway only at the end of a drawn twig (5.1: the rows of a twig within 0.3 mm
of its terminal), and no place inside a sleeve (5.1, item 4 of the superficial bed). The engine's feed of such a cell
is neither: it is a channel below vessel level that leaves an artery of 20 to 40 um through its side. So the demand of
the cell is in the `flow` of the artery beside it, and the pattern has no vessel by which to deliver it. That is the
root of the dead parts (the superficial bed of the cell joins nothing that is fed) and of the quiet beds below.

For such a cell to carry blood at the speed of its bed, three things are needed, in this order:

1. **A feeding pathway where the engine has one**: at the drawn node of the bounding artery on which the engine's
   tree hangs sites below vessel level (the nodes of the table above), a vessel that leaves the artery
   through its sleeve and ends in places of the beds of the cell, as a terminal twig does. This needs an exception to
   "no place inside a sleeve" for the side of an artery from which the engine's tree itself leaves, or a drawn table
   that keeps the first step below vessel level as a twig.
2. **Its share of the demand: that of the sites that hang on it, and not the tissue nearest to it.** By the engine's
   tree that is the sum of `site_demand` over the sites that reach the node without passing another drawn node:
   226 to 480 pL/s per case for all beds, where the judges' reading gave one such vessel 770 pL/s in eye 6911 (the
   two boxes of that eye ask for 345 and 246). The specification's own rule (5.4: "hands the demand of a feeding cell
   to its roots through its plan of places and ties") would do this; the reading by the nearest root, which both
   judges use for want of a plan, cannot, because the roots round such a cell are far away by construction. An
   estimate, not a solve: 250 pL/s through a part of 3.3 mm of capillary with paths of about 0.5 mm (six or seven in
   parallel, red-cell column 17 um2) is about 2 mm/s if all of it passed the superficial bed and about 0.7 mm/s for a
   third of it; the bed there has 1.6 to 2.1 mm/s.
3. **A way out at the other end**: the venules that the engine drains these sites into (9 to 26 um, 0.1 to 0.4 mm
   from the site). Where they lie outside the cell the blood has to leave through the mouth of the cell or through
   the beds below; the joins of candidate (b) (to the own bed under the artery, or a capillary to the bed below) are
   that way out, and they carried blood wherever the far end had another pressure.

Not measured here, and the first thing to measure there: how many cells of an eye are fed this way (the nine cases are
the ones whose superficial part happens to be dead; the quiet places of the two deeper beds were looked at under two
of them only), and whether the speed comes out as the estimate says.

## 7. For the port (work package H1, `places.dead_branches`, after the checkpoint)

What the builder of that package has to know, beside the amended text (`spec_step11_amended.md`):

1. **The functions.** Nothing new. `places.dead_branches(n, a, b, may_go, stays, drawn_node, vtype, x, y, reach)` as
   specification 9.2 has it is the rule; the mend is its argument: `reach` = `prune_reach` = **1.0** (0.5 before). In
   the prototype that is `wire._no_blood(..., reach=1.0)`; in the mended copy `wire._decide` with `wide` "remove",
   which reads `wire.tree_of_blocks` (the same graph and the same tree of blocks, kept open) and decides
   `goes = not in the live block and across <= 1.0`. The two are the same decision: the same network, every column of both tables, in the three fields held against each other (eye 6911 at 4 mm, eye 6002 at 3 mm, eye 6904 in a 3 mm field about its case; `rules/equal_*.txt`).
2. **The order among the steps.** dedupe (two vessels between the same two nodes: the first stays) -> **the removal**
   -> the ties of bare terminals -> **the bed of the nerve fibre layer**, with "revive" off. The removal is given no
   piece of bed 0 (`stays` empty). The bed then lands only on nodes on which a piece still stands. Round 1's bed, which
   the reference networks hold, was laid BEFORE the removal and stayed in its graph; that order is gone.
   **This order, and not the bound, is what changes the networks most** (points 5 and 6). If the owner chooses the
   other order after all (the bed first, staying in the graph), the function is the same with `stays` = the pieces of
   the bed, and the bound of 1.0 mm stands: section 6.4 has what that gives with round 1's bed.
3. **The record** (`meta["removed"]`): `reach_mm` 1.0; one entry more, `wide`: what goes on a branch wider than
   `prune_small` = 0.5 mm (strands, mm, by bed; in all and in what is saved), counted in `capillaries` from the widths
   that `dead_branches` returns for every strand (`across`; the function has them, the prototype's record only keeps
   the widest). In the copy the keys are `of_these_on_a_branch_wider_than_the_reach` and
   `taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach`. The check on the smaller box is unchanged.
4. **The reach and the halo.** By its rule the removal reads 1.0 mm (0.5 before). `prune_reach` may not be above
   `halo`: the built box has to hold a dead branch whole (the copy does not refuse a smaller halo, so that the reach can
   be measured). Measured reach and room: section 5, A3: the removal alone reaches 0.81 mm of its 1.0 on cut graphs;
   with a halo of 1.5 mm in place of 1.0 mm the saved network is the same piece for piece in seven fields. Test 51 of
   the specification (the default halo against 1.5 mm, the same network to the last bit) guards it.
5. **What the reference networks lose** (the delivered prototype's networks against the same fields by the mended
   copy; lengths in the plane, what is saved; section 6.2 has the table):
   - all of bed 0 (it is laid afterwards, by another rule);
   - **what lay on a way only through round 1's bed 0**: 3.0 mm of the superficial bed per 3 mm field on average
     (0.9 to 5.8 mm in 24 fields), 6.3 mm per 4 mm field, 10.0 mm per 6 mm field, 5.0 mm per field at the nerve head.
     This is the larger loss by far, it is in EVERY field, and it comes from the order of point 2, not from the bound:
     with the bed laid afterwards these parts are dead when the removal runs, and at most 0.5 mm across, so the
     delivered bound takes them too;
   - **the dead parts between 0.5 and 1.0 mm across**: nothing in most fields; 0.14 to 6.2 mm of the superficial bed in
     3 of 24 fields of 3 mm, 4 of 24 of 4 mm, 7 of 24 of 6 mm (eyes 6002, 6004, 6005, 6904, 6906, 6911, 6912);
   - some ties of bare terminals land elsewhere or are new, where their node went; and more tips of drawn vessels
     are bare when the ties are made, because the bed that touched them is not there yet (section 5, A4): the bed
     that is laid afterwards has to take the tips that are its own, at the nerve head above all (39 to 44 bare tips
     in the field proper of four fields there, 18 to 25 in the delivered networks of the same fields);
   - everything else is piece for piece the delivered network: with the two switches back (`bed0` "before", `dead_wide`
     "leave") the copy builds the delivered networks of eye 6001 at 3 and 6 mm and of eye 6002 at 3 mm, every column of
     both tables equal (`rules/delivered_*.txt`).
   So the reference test of the port (specification 8.1) holds up to the checkpoint and cannot hold after it: after
   H1 the fixtures have to be made again, by the mended copy or by the package itself.
6. **What a picture shows of it** (section 6.3): the superficial bed gets holes where a part went, up to 0.28 mm
   across, in a place between drawn vessels; in most eyes the largest hole of a field is one that the order
   made. Seen through all beds the largest gap of a field does not change. The target H3 (at most 0.5 % of the length
   not drawn taken out of what is saved) is not met without a bed in the graph: 0.76 to 0.85 % (delivered: 0.42 to
   0.53 %).
7. **A count that will mislead** (section 5, A4): "vessels on no way over what is saved less a rim of 50 um" finds a
   few vessels in the margin of most fields, in the delivered networks as in the mended ones. They are the cut of the
   save box. The test of rule A4 belongs on the field proper, or on the built box before the cut (the record).
8. **Blocks without the graph library.** Unchanged from the specification: the port has its own search for the
   blocks; the copy uses networkx as the prototype does. `tree_of_blocks` in the copy returns per strand `alive`,
   `across`, `block`, and per block `parent`, `via` (the node by which it hangs), `top`: a second implementation to
   hold the port's function against, strand for strand.
9. **What is in the copy and is NOT to be carried**: `wire._joins`, `wire.POLICIES`, the switch `dead_wide` "join" with
   `join_policy`, `join_reach`, `join_tie_reach`, `join_every`, `join_only_saved`; the column `mended` of the segment
   table (0 everywhere under the chosen rule). They are the candidates that were measured and set aside (section 3).
10. **Numbers and the eyes they were set on.** `prune_reach` 1.0 mm: the 96 fields of eyes 6001 to 6008 and 6901 to
    6916 (nothing left from 0.75 mm on; the widest part 0.71 mm), with the judges' 0.69 and 0.76 mm read from their
    report and not checked by me; equal to `halo`. `prune_small` 0.5 mm: the delivered bound, kept for the record. No
    other number.
11. **Open, for whoever plans the solve (5.4; work package K):** section 6.5. The places where a part went are tissue
    that the growth engine feeds from the artery beside it, below vessel level; the pattern has no pathway there, and
    the two deeper beds are slow there in the delivered pattern too. The removal does not mend that.

## 8. What is delivered, and one command for any other field (task 6)

- **The mended copy**: `octa/round3/dead/build/proto/` (its `README.txt` begins with what differs from the prototype).
- **Networks for the judge**, built by the frozen copy (no bed of the nerve fibre layer; bound 1.0 mm), exchange
  format version 1, four files each (`_nodes.parquet`, `_segments.parquet`, `_layers.npz`, `.json`), in
  `octa/round3/dead/build/networks/`: `eye6001_3mm_fovea`, `eye6001_6mm_fovea`, and the same for eyes 6002, 6003 and
  6004. The segment table has one column more than the prototype's (`mended`, 0 in every row).
- **Any other field, one command** (from `octa/round3/dead/build/`; `py.sh` puts the copy, the pinned engine and the
  kit on the path, one thread, nice 15):

      ./py.sh -c "import assemble as A; A.make(6005, (0.5, 0.0), 4.0, 0.4, prefix='/some/dir/eye6005_4mm')"

  `A.make(seed, centre, side, margin=0.4, prefix=None, params=None, flow=False, halo=None)`, as in the prototype.
  An eye that is not in `build/cache/` is grown first with the pinned engine. Variants by `params`:
  `{"bed0": "before", "dead_wide": "leave"}` builds the delivered prototype's network; `{"dead_wide": "leave"}` the
  order alone (no bed 0, bound 0.5 mm); `{"bed0": "before"}` the other order (round 1's bed in the graph, bound 1.0
  mm). The judging eyes were not built or looked at by me.
- **The amended text**: `octa/round3/dead/build/spec_step11_amended.md`.
- **Records**: `census/` (task 1), `why2/` and `why/` (task 2, with the drawings), `cand/`, `caseflow/`, `look/` (task
  3), `full/`, `rules/`, `rows/` (task 4), `gaps/` (the gaps, with the drawings), `order/` (blood in what the order
  takes; the other order), `work/` (logs and tables), `code/` (every tool and queue), `log.md`.

## 9. What I did not manage, and what is not known

1. **The full run on all 24 eyes.** The three fields with the judge's rows, the solve and the same tissue were built
   with the frozen copy for 12 eyes (6001 to 6008, 6904, 6906, 6911, 6912); for the other twelve only the 6 mm field,
   with the judge's wiring rows and without the solve. Their 3 mm and 4 mm fields rest on the census scan (the same
   decision). Fields at the nerve head with the frozen copy: four eyes.
2. **The order is not settled, and it is the larger matter.** I built without bed 0, as the task allows. What the
   mended bed of the nerve fibre layer does to these numbers when it is laid after the removal was not built: every
   number about a bed 0 here is of round 1's bed.
3. **The join candidates were not held against another field with `same_tissue.py`** (only their own check on the
   smaller box): they were set aside before that.
4. **The hashed switch under arteries (candidate (c))**: the builders' two other rows against it were not measured
   again.
5. **No strict sum of reaches for the whole pattern below the halo.** The removal's own reach is bounded by its
   bound; together with growth the pattern is held by measurement, as before (section 5, A3).
6. **The quiet cells are not mended** (section 6.5): what they need is said, nothing of it is built, and the count
   of such cells in an eye is not known.
7. **Whether the delivered pattern's own largest gaps (165 to 273 um) come from the delivered removal** was not
   measured; nor was any gap held against a real picture or a number from the literature.
8. **The rows of the pattern** (`measure_net.py`) were measured on the 4 mm field of eyes 6001 to 6008, 6904 and 6911
   only.
9. **The judging eyes** (6701, 6702, 6801 to 6804, 6921 to 6936) were not built or looked at, as ruled; what is said
   of the judges' eyes is read from their report and was not checked by me.
10. **Blood in what the order takes** was read in the delivered 4 mm field of six eyes only, and by the second
    judge's solve with its one reading of the demand.
11. **The coordinator's second note (11:16)**: measure (a), tissue farther than 30 um from every centre line, was
    made on the graph for nine eyes only and is not held against the published numbers, which I did not read;
    measure (b), the closed spaces between capillaries by distance from the zone, was not made.
12. **Growth's reach of 0.93 mm in one field near the nerve head** (section 5, A3) is seen and not followed up: it is
    not the removal's, and whether the halo should grow is for the specification.
13. **31 MB of test networks of the join candidates are still in `tmpnet/`**: my command to delete them was refused
    by the harness's safety check, and I did not go round it. They are not deliverables and can be deleted.

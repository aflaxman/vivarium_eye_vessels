# Running log: answering the attack on capillaries_spec.md

Kept while working, newest entry last. Each entry says what I suspected (hypothesis), what I ran
or read, what came out, and what it means for the specification. Scripts and outputs of this
round are in `judging/answer_work/`. The answers themselves, fault by fault, are in
`judging/spec_answers.md`; the specification in its final form is `design/capillaries_spec.md`,
the version that was attacked is kept as `design/capillaries_spec_v1.md`.

## 0. Start (3 December 2026, 05:23)

- Copied the specification as it stood (105,342 bytes, md5 00c5a69d...) to
  `design/capillaries_spec_v1.md` before touching anything.
- Read the specification (1,308 lines), the attack (`spec_attack.md`, 32 faults) and its log
  (`spec_attack_log.md`).
- How I will work: one fault at a time, in the attacker's order. For each: (1) say what would
  make it real and what would refute it; (2) run its script again or read the lines it cites,
  and where a remedy is proposed that nobody ran, run the remedy if a small experiment can
  decide; (3) change the text; (4) write the answer. No target is loosened to make a fault go
  away: where the chosen algorithm cannot meet a target the specification says so and the risk
  list gets an entry.
- Machine: 4 cores, 15 GB shared; one process at a time, under 2 GB each.

First sorting of the 32 faults by what kind of check each needs (before any check):

| Kind of check | Faults |
|---|---|
| Rerun the attacker's script and compare numbers | 1, 2, 9, 10, 11, 12, 14, 15, 17, 26, 28, 31 |
| Read the cited code or text | 3, 4, 5, 6, 7, 8, 13, 23, 24, 25, 27, 29, 32 |
| The remedy itself needs an experiment, because the attacker did not run it | 2 (moved places), 12 (bed 1 place of an "I" cell tied elsewhere), 18 (cells take free tips), 19 (deep feeding at the diving arteriole), 20 (jitter against evenness), 21 (places of the ring), 14 (lower cap against zone statistics), 16 (a part gets a place instead of going) |
| Cannot be decided here, goes to the risks or to the owner | 13 (layer model or preset rule), 22 (chains beside arteries: needs pictures and a panel), 30 (pressures) |

## 1. Reruns of the attacker's scripts (05:25 to 05:50)

Hypothesis for all of them: the attacker's numbers are what their scripts give (nothing
mistyped, nothing that only held once). Run from `answer_work/` so that their outputs land
here and nothing in `attack_work/` is overwritten; `answer_work/run.sh` holds the environment.

| Script | Fault | What I compared | Result |
|---|---|---|---|
| `s1_fields.py` | 1 | worst corner of field, + margin, + halo in units of the fine ellipse | same table: temporal field 1.07, 12 mm at the fovea 1.11, 6 mm on the disc 1.02 with the halo; 0.91, 0.95, 0.87 without it. **Confirmed.** A 12 mm field centred between fovea and disc is outside even without margin (1.05): a limit of the engine, not of the rule |
| `c2_thin_retina.py` | 9 | share of the fine retina beyond 1.5 mm without a deep bed | 54 % in the average eye, 43 to 71 % in the eight eyes, as reported. **Confirmed.** Read `units/proto/field.py` lines 156, 497 to 515: the edge there is `outline(eye, seed, icp_from_um, ...)`, a closed line about the fovea, and `keep_out_inner` only acts when the field is near the fovea |
| `f1_saturation.py` | 2, 32 | made over target; places farther than 0.12 mm | identical to the last digit: 0.3 % at 9 mm/mm2, 1.8 % at 7, 12 % at 5, 65 % at 3.7; mesh closed and 5 % long at 5 to 9, broken at 3.7 |
| `c3_plan.py 4242` | 3, 18, 27, 30, 31 | every number of the JSON | identical |
| `b1_sleeve.py 4242 2.3 spec` and `arteries` | 10, 16, 22 | every number of the JSON | identical: 34 parts and 8.4 % removed as specified, 4 parts and 0.4 % with arterial sleeves only |
| `b1_sleeve.py` `arteries` on the other seven eyes | 10, 16 | the attacker's files of 04:45 lack `removed_parts`, so I ran them again | 3.9 ± 0.9 parts, largest 0.99, removed 0.54 ± 0.36 % of bed 1, border share 18 %; 2.1 removed parts per field (0.2 to 1.7 mm of capillary each), a feeding place in one of them in 2 eyes of 8 |

Also read: `units/proto/field.py` lines 173 to 178 and 556 (`rise` is "the share of the points of
a bed that exist" and multiplies points per area): fault 11 is a transfer error, as said.

## 2. X5: do the remedies for faults 2, 6, 9, 10 and 11 work together? (`rig2.py`, `x5_fields.py`)

Hypothesis: if (a) beds 2 and 3 exist outside a closed contour, (b) a bed ends where its target
falls below a least length at which the generator still closes its mesh, with empty cells
beyond the end, (c) sleeves stand beside kept arteries only, (d) the fill-in multiplies cells,
and (e) the plan lets a place exist wherever its bed exists and moves a place whose point is
not of kind 0 to the nearest point of kind 0, then no place of the plan is left without a
capillary, in any standard field. What would refute it: a place farther from its bed than
the halo allows a search (0.3 to 0.5 mm).

Rig: `answer_work/rig2.py` imports the attacker's `speclib.py` unchanged and replaces the
fields of 3.2, steps 1 to 3. Least length 5 mm/mm2 (F1: the mesh is closed and all junctions
three-way from 5 up, and broken at 3.7). Moving rule: rings of 8 directions (the first hashed),
20 um apart, out to 0.12 mm; the first point of kind 0 where the bed exists is taken.
Sixteen fields: 3 mm at the fovea of all eight eyes; the temporal field (-4.24, 4.24) of four;
4.5 mm on the disc of two; 3 mm at (-6.5, 0), where the intermediate bed ends, of two.

| What | Result |
|---|---|
| deep bed in the temporal field | present on 100 % of the field, 18.7 to 19.8 mm/mm2 (as written: absent on 17 to 96 %) |
| intermediate bed there | on 80 to 88 % of the field, made 1.00 to 1.03 of its target |
| end of the intermediate bed (field at -6.5 mm) | one part, no blind end, 3.5 to 5 % two-way junctions, made 1.03 to 1.08 of target: the end is a closed border |
| places farther than 0.12 / 0.20 / 0.30 mm from a capillary of their bed, of about 11,000 | 0 to 6 per field / 3 in all / **none** |
| the same to the nearest junction of three vessels (see entry 5) | median 24 to 40 um in a full bed, 64 to 81 um in the thin part of bed 2; beyond 0.30 mm: 2 in all (0.32 and 0.34 mm, where the target is 5.0 and 5.1 mm/mm2); beyond 0.40 mm: none |
| cells of bed 1 whose point is not of kind 0 | 31 to 44 % (sleeve, no-centre band, band of the ring); after the move 0 to 3 % of the cells have no place (up to 5 % in one disc field) |
| bed 1 at the fovea: parts, share of the largest | 3 to 5, 0.98 to 0.996 |
| bed 1 in the temporal and disc fields | 2 to 14 parts, largest 0.24 to 0.98: an artery that crosses the whole field cuts the bed in two, by geometry. So "0.95 in one part" can be a target at the fovea only |
| small parts (extent under 0.5 mm, wholly inside), removed before the places are joined | 2 to 4 per macular field, 0.36 to 1.85 % of bed 1 (mean 0.8 %, about 0.3 % of all capillary length) |
| parts left wholly inside without a feeding or without a draining place | none in 16 fields |
| bed 1 made over target x excess | 0.76 to 0.87: the sleeves of kept arteries take 13 to 24 % of the bed. `length_svp` is calibrated on A1, so this is absorbed there; said in the text |

Outcome: **the hypothesis holds on these fields.** `place_reach` 0.12 mm was the fault, not the
idea of a plan. The intermediate bed now ends at 5 mm/mm2 (about 7.0 mm on the
temporal-superior diagonal): target C3 (below 10 % of the plateau at 8.2 ± 0.8 mm) is then
missed by the algorithm by about 0.4 mm; said in the specification and in the risks, not
hidden by a wider tolerance.

## 3. W1: the order of the ties, rewritten, on real node tables (`w1_wiring.py`)

Hypothesis (the attacker's remedy for fault 18, untested by them): if every cell first takes a
free tip of its side within about 0.2 mm, few tips are left bare and the straight extra ties
nearly vanish. Second hypothesis (mine): the tips that are still bare can take over the place
of bed 2 of a feeding cell (they become the pathways that dive straight to the intermediate
bed), so that no arterial pathway needs a kind by hash and no cell loses its place of bed 1
(fault 12). What would refute it: E2 (79 : 21) far off, or as many extra vessels as before.

Order run: kinds of the venous pathways of the node table; collecting venules on those alone,
the trunk entering at the tip; places; feeding cells take tips (nearest pairs first), else
the nearest piece; bare arterial tips take over places of bed 2; draining places take tips
whose kind holds their bed, else the nearest piece; tips still bare get a tie.
Four eyes (4242, 3011, 3001, 3004), within 3 mm of the fovea.

| | as written (attacker's C3) | tips first, "I" by hash and a helper tie for the place of bed 1 | tips first, bare tips take over (chosen) |
|---|---|---|---|
| feeding cells on a tip / on a kept artery | 0 / 27 to 36 % | 58 to 66 % / 14 to 17 % | the same |
| feeding tie, median / 90th percentile (um) | 73 to 79 / 167 to 196 | 109 to 126 / 184 to 198 | the same |
| arterial tips bare after the lattice | 59 to 63 % | 25 to 29 % | 27 to 29 % |
| extra arterial vessels per mm2 (mm/mm2) | 4.5 (0.73) and every "I" cell without its place | 2.9 to 3.4 (0.51 to 0.59) | **1.8 to 2.1 (0.33 to 0.38)**, of which ties that share a place: 0 to 0.1 |
| arterial tips bare for good | 0 | 0 | 0 |
| E2, share that meets the intermediate bed first, by pathway / by tie | 21 % by hash | 14 to 17 / 11 to 16 % | **16 to 19 / 18.5 to 20 %** (target 21 ± 7) |
| venous tips bare after the lattice | 49 to 61 % | 9 to 14 % | the same |
| extra venous ties per mm2 (mm/mm2) | 4 (0.62) | 0.57 to 0.96 (0.11 to 0.18) | the same |
| arterial / venous pathways of the node table with something attached | 68 % / - | 96 to 99 % / 99 % | 98 to 99.5 % / 99 % |
| E6: pathways per mm2, feeding / draining (tolerance 7 to 13) | 5.8 / 7.6 (eye 4242) | 6.0 to 9.3 / 7.1 to 10.1 | the same |
| feet of collecting venules per mm2 (E4: 3 to 5; measured 3.5 to 4.3) at a least distance of 0.25 / 0.15 / 0.10 mm, three passes | 3.7, 2.6, 3.9, 2.4 (one pass) | 3.9, 3.2, 3.4, 3.2 / 4.5, 4.7, 3.7, 4.5 / 4.8, 4.7, 3.9, 4.5 | the same |

With `tip_reach` 0.25 mm: bare arterial tips 16 to 23 %, E2 12 to 17 %; so 0.20 mm is where to
start, and it is the knob for E2.
Outcome: **both hypotheses hold.** The take-over is taken into the specification, marked as
new. Fault 31 is real in direction (0.25 mm gives 3.4 on average, below the measured 3.5 to
4.3); 0.20 mm is the starting value, calibrated on E4. One number of the attacker's is partly
luck of a hash: eye 4242 drew 25 % of kinds with D where the table has 37 %.

## 4. X2: feeding the deep bed without stars (`x2_deep_feed.py`; fault 19)

Hypothesis (the attacker's remedy, which they asked to be tested in E10b's setting first): one
feeding place of the deep bed under the end of each diving arteriole, with the ways of the
mesh out of it widened, is as even as 25 straight terminal arterioles per mm2.
E10b reproduced first (0.91 and 7.6 % slow against the author's 0.90 and 8 %). Three trials.

| Layout (collecting venules 4 per mm2 with converging venules within 0.15 mm in all) | SD over mean | below a tenth / a quarter | arteriole in the plane of the bed (mm/mm2) |
|---|---|---|---|
| specification: 25 feeding places per mm2, each with a straight arteriole | 0.91 | 7.6 / 19 % | 3.4 straight (attacker's K2) |
| one place under each feeding cell (8 per mm2), nothing widened | 0.99 | 7.7 / 19 % | 0 |
| the same, ways of the mesh out of it 8.4 um where they feed 4 junctions or more, within 0.10 mm | 0.98 | 7.6 / 19 % | 0.05 |
| the same within 0.15 mm | **0.92** | **7.1 / 18 %** | 0.98, curved ways of the mesh |
| the same within 0.20 mm | 0.94 | 6.8 / 18 % | 1.9 |
| a place under every cell, feeding or draining (16 per mm2) | 0.96 | 8.9 / 21 % | 0 |

Outcome: **hypothesis holds.** One place under each feeding cell with terminal arterioles
along the mesh within 0.15 mm is as even as the 25 spokes and draws no straight vessel in
the plane of the deep bed. Taken.

## 5. X3 and X4: jitter of the lattice, the ring, and a find on the way (`x3_jitter.py`, `x4_ring.py`, `x4_ring_b.py`)

X3 (fault 20). Hypothesis: jitter can be raised without losing the evenness the lattice is
there for. A3's setting, five trials.

| Jitter (pitches) | SD over mean | below a tenth | first peak of the lattice in the places: feeding cells / all cells |
|---|---|---|---|
| 0 | 0.84 | 6.7 % | 1.00 / 1.00 |
| 0.2 (specification) | 0.87 | 6.6 % | 0.82 / 0.68 (the attacker's arithmetic: 0.82 / 0.66) |
| 0.3 | 0.90 | 7.5 % | 0.64 / 0.40 |
| 0.35 | 0.92 | 7.4 % | 0.54 / 0.28 |
| 0.45 | 0.97 | 7.7 % | 0.35 / 0.10 |
| 0.6 | 1.01 | 8.5 % | 0.13 / 0.00 |

Outcome: **refuted in part.** Jitter costs evenness steadily; there is no free jitter. The
peak is real as computed. 0.3 is the most that keeps 0.90 on the synthetic bed before cross
vessels are out; taken as the start, with work package 6 to measure 0.2, 0.3 and 0.4 on real
trees. What is drawn at a place is the end of a tie, after the place was moved out of a
sleeve (a third of the places of bed 1, by 40 to 120 um) and onto a junction (25 to 40 um), so
the pattern in the picture is weaker than these peaks.

X4 (fault 21). Hypothesis: with places wherever the bed exists (entry 2) the ring is no longer
a peninsula. Bed 1 at the fovea with the fill-in on cells, four eyes.

| | as written (attacker's A2) | places wherever the bed is, moved out of the band of the ring | the same with places of the ring's own every 0.25 mm (0.18 mm) |
|---|---|---|---|
| nearest place to the ring (um) | 60 to 150 | 46 to 49 | - |
| speed in the ring over the plateau | 0.37 to 0.66 | 0.72, 1.31, 0.90, 1.25 | 0.84 to 1.35 (0.92 to 1.25) |
| ring length below a quarter of the plateau mean | 22 to 46 % | 8 to 31 % | 0 to 21 % (9 to 16 %) |
| signal of the ring over the plateau (PLEX response) | 0.83 to 0.90 | 0.85 to 1.14 | 0.96 to 1.16 |

Outcome: **mostly cured by the new rule for where a place exists**; places of the ring's own
add a little (eye 4242: 0.72 to 0.84) and cost a new kind of place. Not taken; the ring speed
becomes a target instead, so that the calibration sees it.

**A find on the way, not in the attack.** In these runs the plateau of bed 1 had SD over mean
1.01 to 1.03 although every cell had its place, where the synthetic bed gives 0.87. Not the
edge of the box (the same at a box of 4.4 mm). The cause: 5.1, item 4 puts a place "to the
middle of the nearest capillary; the junction made there has three vessels", so blood leaves
a place through two half capillaries. E10 and A3 put a place on the nearest junction, where it
leaves through three. Same beds, same places, snapped to the nearest junction instead: 0.92,
0.86, 0.89, 0.91 and 5.7 to 6.6 % slow. **So the rule of 5.1 as written costs 0.13 of the
evenness that E10 promised.** Changed: a place is the nearest junction of three vessels of its
bed, which then has four with its tie (3 to 4 % of the junctions of a bed: inside target A6).

## 6. X6: the zone and the drawn vessels (`x6_zone.py`; fault 14)

Hypothesis of the attacker: a lower cap (about 0.86 of the engine's zone) keeps drawn vessels
out of the ring. What would refute it: a grown eye whose innermost wall lies inside that cap
less the wander of the ring, or zone statistics that move.

Part 1, 24 grown eyes (the eight on disk and seeds 5001 to 5016, grown here, 5 s each).
Innermost axis of a drawn vessel: never below 0.900 of the engine's radius in that direction
(as the engine promises); innermost wall: 0.874 (eye 5003), 0.881 (eye 3003), median 0.965.
Eye 3003 at the cap of 0.93: 0.137 mm of drawn vessel inside the outline, up to 29 um: **the
attacker's number, reproduced.** At 0.86 it is clear by 12 um, at 0.84 by 24 um; eye 5003 would
be clear by 5 um at 0.86 if its outline stood at the cap there.
Part 2, 300 eyes not grown. Zone area: 0.265 ± 0.104 mm2 at 0.93; 0.263 ± 0.101 at 0.86;
0.261 ± 0.099 at 0.84; 0.258 ± 0.094 at 0.80 (target 0.278 ± 0.101, mean within 0.025).
Eyes with the outline at the cap somewhere: 11, 25, 30, 39 %.
Outcome: a lower cap costs the statistics little, but **no fixed cap is safe**: with walls at
0.874 a cap of 0.86 leaves 5 um, less than the ring wanders (median 8, up to 26 um, entry 7).
Taken instead, the attacker's second remedy in a form that needs no case distinction in the
layer model: the outline of the ring is kept inside every drawn vessel by the plan (a limit
that rises to both sides of a vessel), the layer model keeps its cap of 0.93, and the
statistics of eyes that are not grown are made without the limit, said so.

## 7. X9, X9b: the fill-in on cells, and what it did to the ring (`x9_fovea.py`, `dbg_ring.py`, `x9b_ring.py`)

Hypothesis: with the fill-in on cells B2 comes into its tolerance and start values for
`rise_*` can be given. Result on eight eyes (no sleeves): B1 30.5 ± 0.8 mm/mm2; B2 0.73 ± 0.09
with units' constants, 0.75 with (0.15, 60) and (0.4, 50), **0.79 ± 0.09 with (0.15, 45) and
(0.4, 40)**; B3 28.3 and 53.3 with the last (targets 35 and 46, ± 20 %). Those are the start
values now.

**A find on the way.** In the first of these runs the ring was one closed chain in 7 eyes of
8; the attacker's own files show the same for their "cells" run (eye 3006: 4 ring nodes of
degree other than 2), which their report does not mention: it counts 8 of 8 for the rule as
written. So the remedy of fault 11 uncovers a fault of the ring. Traced in eye 3006:
1. The two rows of the ring stand at equal steps of *angle* (growth's rule, made for the
   engine's smooth outline). On units' outline, which wobbles with wavelengths down to 0.1 mm,
   neighbours of a row are 8 to 111 um apart where 58 um is meant.
2. Where a row has a gap of 100 um a centre that is not of the ring becomes a neighbour of
   both rows, and the chain "between an empty and a non-empty `always` centre" has a hole,
   although the border between the zone and the bed is closed there.
3. With kept vessels in the picture (eye 3006 has a kept artery 33 um from the outline) the
   empty cells of the sleeve meet the empty cells of the zone.
Tried, each on the eight eyes:

| Change | Ring closed (rows only / as border of the zone) | Strays from the outline, median / 95th / max |
|---|---|---|
| as written, fill-in on cells | 7 of 8 / - | - |
| rows by arc length, outline as it is | 7 of 8 / 8 of 8 | 7 / 23 / 35 um |
| the same on the outline low-passed over 0.12 mm of arc, jitter of growth (± 0.25 step) | 7 of 8 / 8 of 8 | 8 / 17 / 32 um |
| the same, jitter ± 0.15 step | **8 of 8 / 8 of 8** | 8 / 15 / 26 um |
| the same with kept arteries: outline kept 45 um inside every drawn wall before the low-pass, sleeves fading out between 150 and 50 um from the outline | **8 of 8 / 8 of 8** | 9 / 16 / 23 um; least distance from a drawn wall to a node of the ring 30 to 160 um; the limit moved the outline in 3 eyes of 8 (2.6, 5 and 13 % of its length, by up to 33, 16 and 74 um) |

Outcome: the ring rule is rewritten (3.2, step 4): rows by arc length on the outline of the
ring, which is R_w kept inside the drawn vessels and low-passed along its arc; the ring is the
border between the bed and the empty cells whose centres lie inside that outline; no sleeve
near the outline. With it D3 (no vessel inside the declared outline) holds by 30 um in all
eight eyes.

## 8. X7: courses (`x7_courses.py`; fault 15)

Hypothesis of the attacker: step 9 on the honeycomb cannot reach a length over chord of 1.10.
K1 reproduced: 1.048 per vessel (1.070 by length) with a tenth of the length out. Scan of the
two parameters of step 9 in the same setting:

| swing (of the length) | warp (um) | length over chord, per vessel / by length | vessels above 1.10 |
|---|---|---|---|
| 0.05 | 4.5 (specification) | 1.05 / 1.07 | 10 % |
| 0.10 | 4.5 | 1.07 / 1.09 | 18 % |
| 0.15 | 4.5 | 1.10 / 1.12 | 34 % |
| 0.05 | 7 | 1.09 / 1.12 | 30 % |
| **0.10** | **7** | **1.11 / 1.14** | 39 % |
| 0.12 | 6 | 1.10 / 1.13 | 34 % |
| 0.05 | 6, waves of 0.03 to 0.10 mm | 1.14 / 1.18 | 56 % |

Outcome: **the fault is real for the defaults and the target is within reach of the same
rule.** A7 stays at 1.10; `swing` 0.10 and `warp` 7 um are the start values, calibrated on A7,
and the specification says that what the courses add to the length (a tenth) has to be in the
calibration of `length_*` and that the look has to be seen before a panel.

## 9. X8: slabs of the devices (`x8_slabs.py`; fault 13)

G1 reproduced first (Zeiss rule with the layer file's `z_rpe`: deep bed in the superficial slab
on 80 % of a 3 mm field, 63 % of 6 mm; with a surface 20 um higher 22 % and 5 %).
Read `physics/proto/octa_instrument.py` lines 93 to 112 and 279 to 348: the instrument reads
eleven boundaries and has no reader for a layer file. **Confirmed.**
Hypothesis for the remedy: with a surface of its own for what a device fits (`z_rpe`, a
quarter of the distance from the ELM to Bruch's membrane above the latter: 20 um, the
instrument's own assumption), each preset's rule puts the deep bed into its deep slab.
Ring 1 to 3 mm, eight eyes:

| Preset rule | deep bed in the deep slab | deep bed below the cut, median (5th percentile) | intermediate bed |
|---|---|---|---|
| Zeiss, fit surface = `z_rpe` | 99.9 % (all eyes 100) | 12.5 um (6.8) | superficial slab, 20 um above the cut |
| Zeiss, fit surface = Bruch's membrane | 40 % (28 to 49) | -1.5 um (-7.2); 80 % within one gate of the cut | superficial |
| Triton | 100 % | 18 um (16) | superficial slab, 14 um above the cut |
| AngioVue | 100 % | 43 um (41) | deep complex, 10.5 um below the cut |

Outcome: with the surface named, the target "95 % of the deep bed in the deep slab" is met by
all three rules; with Bruch's membrane it fails for Zeiss. The whole of it hangs on 20 um that
are assumed: a question for the owner, as the attacker says. The ELM-to-Bruch distance itself
can be sourced: Najeeb's total less the sum of Najeeb's layers is 89 um at the centre, 81 in the
inner ring, 79 in the outer ring.

## 10. X10: the chain of capillaries beside kept arteries (`x10_chains.py`, `x10_width.py`; fault 22)

The attacker proposes no rule without pictures, and names one to try: a border edge dropped
where a hash says so. Tried on eyes 4242, 3011, 3004 and rendered for 4242
(`answer_work/x10_4242_chains.png`: instrument prototype, triton_3mm, superficial slab).
Hypothesis: the border becomes arcades of loops. Result:

| Border edges taken out | width of the free zone beside kept arteries of 20 to 70 um (I2: 25 to 45 um) | bed 1 (mm/mm2) |
|---|---|---|
| none (specification) | 38, 39, 42 um | 24.5, 22.4, 21.6 |
| a quarter | 60, 62, 65 um | 21.0, 19.4, 18.0 |
| half | 75, 75, 79 um | 18.9, 17.7, 15.7 |
| all | 86, 87, 87 um | 16.9, 15.7, 13.7 |

Outcome: **refuted.** The margin of a closed mesh is always a chain: take the chain out and
the next row of edges is the chain, one cell further out. Opening it does not make arcades,
it widens the zone to two or three times its measured width and costs a seventh to a third
of the bed. In the picture the chains as specified read as the edge of a narrow even
corridor; with edges out, as black holes beside the arteries. So the chain stays, the fault
goes to the risks as a matter of look, and the picture goes to the next panel.

## 11. Smaller checks

- T20 (`t20_caliber.py` rerun, 15 s): seed 57 with `eye_caliber_sd` 0 and 0.2 has another
  number of rows and the same drawn sites. Fault 26 confirmed.
- H1, K3 to K7: read the stored numbers (the scripts of K4 to K7 are not in the folder). K6
  follows from the rule by arithmetic: on the disc a thin vessel rides at R + 6 + 0.3 (N - 2R
  - 6) um, off it at N - 3 um; with N = 200 um that is a step of 134 um. Faults 17, 23, 24,
  28 confirmed by reading.
- C3's pressures (fault 30) read again: head left by the trees 14 to 29 mmHg in the median,
  negative at 6.8 % of the places of eye 3011. Confirmed; nothing here can cure it.
- Not rerun: A2, A3, A4 as they stand (A3 runs once inside X3 and gives the attacker's
  numbers; A2 is superseded by X4). The attacker's count "ring closed in 8 of 8" holds for the
  text as written only (entry 7).

## 12. Jitter of the places on real beds; what is left of the lattice in the picture (`x4_ring_b.py`, `x3b_peak.py`; fault 20, second round)

Entry 5 took a jitter of 0.3 as the start, from the synthetic bed alone. Hypothesis to check
before writing it down: on the superficial bed of real eyes, with places on junctions, 0.3
still keeps SD over mean at or below 0.90 (target F4).

| Jitter (pitches) | SD over mean of speed, bed 1 of eyes 4242, 3011, 3001, 3004 | below a tenth of the mean | first peak of the lattice in the feeding places: lattice points / after the move out of sleeves / on their junctions |
|---|---|---|---|
| 0.2 | 0.92, 0.86, 0.89, 0.91 | 5.7 to 6.4 % | 0.80 to 0.84 / 0.62 to 0.70 / 0.45 to 0.59 |
| 0.3 | 0.93, 0.92, 0.93, 0.92 | 6.3 to 7.3 % | 0.60 to 0.66 / 0.41 to 0.55 / 0.29 to 0.47 |
| 0.4 | 0.97, 0.95, 0.94, 0.95 | not kept | not measured |

(35 to 50 % of the places are moved out of a sleeve or a band; a place lies 23 to 31 um from
the junction it is put on.)
Outcome: **the hypothesis fails.** At 0.3 every eye is above 0.90 and three of four above 6 %
slow, before real ties and three beds have had their say. So entry 5 is corrected: the jitter
stays at 0.2, the specification says what period is left in the ends of the ties (0.45 to
0.59 of a perfect lattice's peak) as risk 20, work package 7 measures 0.2 and 0.3 with cross
vessels out and takes 0.3 only if F4 and F5 hold in every bed, and which of the two aims
weighs more is put to the owner (question 13). The attacker's remedy (the largest jitter that
keeps F4) is what the gate does; their expectation that it would be 0.35 to 0.45 is refuted.

## 13. X2, last configuration (`x2_deep_feed_b.py`; fault 19)

The configuration that the specification now has, run once more as written: one place of the
deep bed per feeding cell (6.3 per mm2 after the places near feet are left out), terminal
arterioles along the mesh within 0.15 mm where at least 4 junctions lie beyond, converging
venules within 0.18 mm. SD over mean 0.90 (0.89 by length), 7.2 % below a tenth; 0.98 mm/mm2
of arteriole and 0.85 mm/mm2 of venule along the mesh, 24.8 mm/mm2 of capillary. Target F4
for the deep bed (0.95) holds on the synthetic mesh; F5 (6 %) does not yet (7.2 %), before
cross vessels are out. Written into the specification with both numbers and into risk 23.

## 14. The specification written, then read as the engineer who builds it tomorrow

Version 2 was put together from parts (`answer_work/spec_parts/p00` to `p11`), assembled to
`answer_work/spec_draft.md` and installed as `design/capillaries_spec.md` (2,043 lines;
version 1 is `design/capillaries_spec_v1.md`, 1,308 lines, byte for byte as it was attacked).
Then one reading from the first line, asking of every sentence: could I write this function
tomorrow, with nothing else at hand? What that reading found, by kind:

| Kind | What was unclear or wrong | What it is now |
|---|---|---|
| Import graph | the parameter dictionary lived in `capillaries`, which `fields` and `wiring` may not import | defined in `fields.py`, given again by `capillaries` |
| Engine interface | `eye_layers` reads `state["seed"]`, which the documented interface does not name; `on_nerve_head` and `state["trees"]` were listed and read by nothing (checked in the engine: `weight` already holds the nerve head's demand) | the first goes into work package 0; the other two are gone |
| Per eye or per field | crossings were an entry of the plan of an eye, which would need every vessel of the eye lowered | found per field, same in every field by the hash of the tissue cell |
| Names | a place by a "lattice" that no longer exists; the parts of an edge split by a link; a tie that other ties leave | 1.3, "Names in the tissue" |
| "Present" and "built" | a bed is present by the layer model, built only outside the outline of the ring and at its least length; bed 0 has no kinds | 2.2, 3.2 step 3, `fields.target_length` |
| Order of the ties | where the places come in the order; kinds after the feet are thinned; the tip of a kept vein; the feet on junctions | 5.2 |
| Flow | inflow at a root in a field; pressure along a segment of the trees; a piece cut at a root; haematocrit of a tie | 5.4, 3.4 rule 1 |
| Bed 0 | version 1's "no blind end" covered every vessel; my first draft had lost it for this bed. Links "every 0.30 mm" had no start; a join had no role; steps of 20 um against pieces of 10 um | 3.6 items 4, 6, 7 |
| The files | which pieces are saved, the order of rows, which end of a piece is `a` | 1.3 |
| Work packages | the gate is package 7; three places still said 6 | corrected |
| Tests | 13, 24, 25, 36, 50, 53 could not be written as they stood (for example "beside a kept vein no place is of kind 1, 2 or 3" is false next to an artery) | reworded; test 13 also holds the depth continuous at the disc edge (fault 17 had no test) |
| Streams | no stream for the names of edges nor for which radial capillary stays | `edge`, `rpc_keep`; 47 in all |

A check made by script, not by eye: the target and the tolerance of all 46 rows of version 1
are the same in version 2 (7 rows added, 12 definitions worded more exactly). And every
cross-reference to a step, item, rule, test, work package, risk and question was listed by
`grep` and looked up once.

## 15. Every quoted rig number looked up in its stored output

Hypothesis: the numbers that the specification and the answers quote are the ones in the
files of `answer_work/`. Looked up: X2 (both files), X3, X4 (all variants), X5 (temporal field
of eye 3003), X6 (caps), X7, X8, X9 (three settings, means of 8 recomputed), X9b, W1 (eye
4242). Two did not match and are corrected in the specification and in the answers:

- The slow share of bed 1 with places on junctions is 5.9, 5.7, 6.4, 6.1 % (entry 5 says "5.7
  to 6.6 %"). The mean is 6.0 %, the bound of F5 is 6 %: so F5 is **at** its bound in bed 1
  and above it in the deep bed (7.2 %), before cross vessels are out. The specification said
  "the bounds are met without room to spare" for both; it now says this, and risks 1 and 23
  carry the numbers.
- The ring of eye 3001 runs at 0.71 of the plateau with places on junctions; the row of F9
  now gives the four values 0.72, 1.12, 0.71, 0.83.

Also noted: the spreads after "±" in X9 are standard deviations over the eight eyes with
numpy's default (divided by 8, not 7).

## 16. Where things are (closing entry)

- **Verdicts.** All 32 faults are real. 31 is real in direction, part of its size being the
  luck of one eye's hashes. Remedies run and not taken as proposed: 14 (a lower cap), 20 (more
  jitter), 21 (places of the ring's own), 22 (opening the chains). One target is a declared
  miss (C3, the far end of the intermediate bed); no target was loosened.
- **Found beside the attack**: a place belongs on a junction, not on the middle of a capillary
  (N1); growth's ring rule leaves the ring open once cells stand behind it (N2); a sleeve can
  meet the zone (N3); nothing kept ties out of the zone (N4); the superficial bed loses 13 to
  24 % to sleeves and is in one part only at the fovea (N5); E5 depends on what counts as a
  pathway (N6).
- **Hypotheses that failed**: that jitter is free (entry 5, then 12); that a lower cap keeps
  vessels out of the ring (6); that dropping border edges makes arcades (10); that 0.3 of
  jitter keeps F4 on real beds (12).
- **Hypotheses that held**: places decided by the fields alone leave no place without a bed
  (2); cells that take tips first, and tips that take over, leave few straight extras and give
  the measured share of arterioles that dive straight (3); one deep place per feeding cell with
  arterioles along the mesh is as even as 25 spokes (4, 13); a surface of its own for what a
  device fits puts the deep bed into every preset's deep slab (9).
- **Not known after all this**: whether three beds with real ties meet F4 and F5 (work package
  7 is the gate); what the bed of the nerve fibre layer does (never run); what any of it looks
  like to a rater.
- **Files**: `design/capillaries_spec.md` (version 2), `design/capillaries_spec_v1.md`,
  `design/judging/spec_answers.md` (fault by fault), this log, `design/judging/answer_work/`.

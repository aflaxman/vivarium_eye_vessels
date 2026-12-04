# Answers to the attack on the capillary specification

Written 3 December 2026. The attack is
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/spec_attack.md`
(32 faults). The specification in its final form (version 2) is
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/capillaries_spec.md`;
the version that was attacked is kept unchanged as
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/capillaries_spec_v1.md`
(1,308 lines, md5 00c5a69d48457c4221f0f821a282563e). The running log of what was suspected,
run and found while answering, in order, is `judging/spec_answers_log.md`; scripts, numbers and
one picture are in `judging/answer_work/`. Nothing in the designers' folders, in the attacker's
folder or in the repository was changed; the attacker's scripts were run again from
`answer_work/`, so that their outputs landed there.

## In short

- **All 32 faults are real.** Each was checked by running the script it cites again or by
  reading the lines it cites, and for 17 of them an experiment of my own decided or confirmed
  what to change (X2 to X10 and W1 of the log). None was answered by loosening a target: no
  target value and no tolerance differs between the two versions (compared row by row by
  script: all 46 rows of version 1 are there with the same target and the same tolerance; 7
  targets are added; in 12 rows the definition is worded more exactly, for instance E1 "no
  root within 30 um" for "nothing attached", H3 counting two steps of removal where it counted
  one, I3 split into I3 and I4).
- **One target is now a declared miss.** Curing fault 6 the way the attack asks (let the
  intermediate bed fade instead of cutting it) runs into what the chosen generator can do: it
  makes a closed mesh down to 5 mm/mm2 and a broken one at 3.7. The bed therefore ends at
  5 mm/mm2, about 7.0 mm on the temporal-superior diagonal, where target C3 has it fade to a
  tenth of its plateau at 8.2 ± 0.8 mm: a miss of about 0.4 mm beyond the tolerance, written
  into the target row, section 2.2, risk 18 and question 12.
- **Four remedies of the attack were run and not taken as proposed**: a lower cap for the zone
  (14: no fixed cap is safe), a larger jitter of the places (20: it costs the evenness the
  lattice is there for), places of the ring's own (21: the new rule for places does most of
  it), and opening the chain of capillaries beside arteries (22: it makes the zone two to three
  times too wide). Each has another cure or is reported as a risk; details below.
- **Six faults that the attack did not report were found on the way** (N1 to N6 below), two of
  them serious: version 1 put a place on the middle of a capillary where the experiment it
  rests on used a junction (SD over mean of speed 1.01 to 1.03 instead of 0.86 to 0.92), and
  the rule for the terminal ring leaves the ring open in one eye of eight as soon as the
  fill-in of fault 11 is cured.
- **What the rig still does not show**: three beds solved together with real ties, the cross
  vessels out, the courses, the bed of the nerve fibre layer. Target F4 is met in the rig with
  no room to spare and F5 is not met yet (it leans on the rule for cross vessels). These stand
  in the specification as risks 1, 3, 5 and 23 and are what work package 7 (the gate) decides.

| # | Severity | Fault, in a few words | How checked | Verdict | Where the change is |
|---|---|---|---|---|---|
| 1 | B | `check_field` refuses standard fields | `s1_fields.py` rerun | real | 1.1; test 50; risk 13; question 14 |
| 2 | B | `network` raises when a place finds no capillary | `f1_saturation.py`, `b1_sleeve.py` rerun; X5 | real | 2.2; 5.1 items 2 and 5; H4; test 43 |
| 3 | B | ties cannot be made in the order written | reading; `c3_plan.py` rerun; W1 | real | 5.2 (rewritten); 1.3 (names); test 32 |
| 4 | B | the plan needs what only a field builds | reading | real | 1.1 (`fields.py`); 3.2 step 3; packages 6 to 8; test 26 |
| 5 | B | `Layers` cannot compute the pit | reading; engine source | real | 1.1; 2.1; 2.3; test 10 |
| 6 | B | a bed has no border where it ends | reading; rig2; X5 | real | 2.2; 3.2 step 1; **C3 declared miss** |
| 7 | B | bed 0 has no rule where it meets the trees | reading | real | 3.6 item 7; 5.1 items 2, 4; 5.2 item 9; 5.4 |
| 8 | B | a local change has no way in | reading | real | 1.1; 6.3; tests 33, 44, 51 |
| 9 | A | deep and intermediate bed only where the retina is thick | `c2_thin_retina.py` rerun; units' code; X5 | real | 2.2; C7; test 13 |
| 10 | A | sleeves beside veins | `b1_sleeve.py` rerun on 8 eyes | real | 3.2 step 3; 3.3; I4, H5; tests 25, 52 |
| 11 | A | fill-in on length instead of cells | units' code; X9 | real | 2.2; 3.2 step 1; package 11 |
| 12 | A | "I" pathways take places out of the lattice | A3 inside X3; W1; X4 | real | 5.2 (kinds, items 3 and 4); package 7 |
| 13 | A | Zeiss rule cuts the deep bed; layer file too small | G1 inside X8; instrument source | real | 1.3; 2.1; K1; test 53; question 4 |
| 14 | A | a drawn vessel inside the ring | X6 (24 grown eyes, 300 not grown) | real; first remedy not taken | 2.4 item 3; tests 24, 39 |
| 15 | A | A7 quoted from another mesh | K1 inside X7 | real | 3.2 step 9; A7 unchanged; package 11 |
| 16 | A | removed parts are in the flows of the plan | `b1_sleeve.py` rerun; X5 | real | 3.2 steps 6 and 8; 6.2; H3 |
| 17 | A | depth step at the edge of the disc | arithmetic; stored numbers | real | 3.4 rule 2; test 13 |
| 18 | L | a straight tie for three fifths of the tips | `c3_plan.py` rerun; W1 | real | 5.2 items 3 to 6 |
| 19 | L | 25 straight arterioles per mm2 in the deep bed | stored numbers; X2 | real | 5.1 item 2; 5.2 items 3, 7 |
| 20 | L | the lattice of places repeats | X3, X4, X3b | real; remedy costs evenness | 5.1 item 1; risk 20; question 13 |
| 21 | L | the ring runs at half speed | stored numbers; X4 | real; cured otherwise | 5.1 items 2, 5; F9 |
| 22 | L | a capillary along both sides of every artery | `b1_sleeve.py` rerun; X10 | real; named remedy refuted | 3.3; risk 16 |
| 23 | L | network outside the instrument's volume | instrument source; stored numbers | real | 1.3; 2.2; 3.4 rules 5, 6; risks 8, 24 |
| 24 | M | the test field meets few rules | stored numbers; reading | real | section 8 (three fixtures) |
| 25 | M | pinned hash of rounded tables | reading | real | test 49 |
| 26 | M | test 20 cannot be written | `t20_caliber.py` rerun | real | test 23 |
| 27 | U | targets and names missing | reading | real | 1.3; section 7; 5.1; 5.4 |
| 28 | M | the solve is ten times too large | stored numbers | real | 5.4 "per field"; section 9 |
| 29 | M | `tree_flow` per row cannot balance | reading | real | 1.1 (`roots`); 3.4 rule 1; 5.4 rule 5 |
| 30 | U | the trees leave too little pressure | `c3_plan.py` numbers | real; not cured here | 5.4; F7; risk 19; question 11 |
| 31 | M | collecting venules short of their count | `c3_plan.py` rerun; W1 | real in direction; size partly luck | 5.2 item 2; package 11 |
| 32 | M | three statements of 3.1 and 3.2 | `f1_saturation.py` rerun; reading | real | 3.1 step 5; 3.2 step 7 |

How to read a rig number: the rig is the attacker's `attack_work/speclib.py` (a literal reading
of sections 2 and 3 of version 1, on byte copies of units' layers and growth's generator) with
my `answer_work/rig2.py` on top (the same with the remedies). It stops before the cross
vessels, the courses, bed 0 and the solve in three beds; its flows are of single beds with
ideal ties. Eyes: the eight grown eyes of average calibre that the author and the attacker
used (3001 to 3006, 3011, 4242), plus 16 grown here for one count and 300 that are not grown.

## The faults, one by one

### Blocks implementation

**1. `check_field` refuses the fields that are asked for.**
Checked: `s1_fields.py` run again, same table: worst corner at 1.07 (temporal field), 1.11
(12 mm at the fovea), 1.02 (6 mm on the disc) of the ellipse with the halo; 0.91, 0.95, 0.87
with field and margin only; largest centred field 10.55 mm with the halo, 12.75 mm without.
Verdict: real.
Changed: 1.1, "Which fields can be built": the field with its margin is tested, the halo is
not; `check_field` returns the distance from the saved region to the edge of the fine part and
`network` writes it to `meta["field"]["to_fine_edge"]`; the paragraph says what is built in
the part of a halo that lies outside the fine part (beds by the same rules, the drawn vessels
that the node table has there, no place and no tie). Test 50 requires the four standard
fields, a 6 mm field on the disc and a 12 mm field at the fovea to be accepted, and the
temporal field to run. (The attack's "five standard fields" are five networks of four fields;
1.1 now lists the four.)
What remains: a 12 mm field centred between fovea and disc lies outside the ellipse even
without a margin (1.05). That is a limit of the engine's `fine_axes`; risk 13 and question 14.

**2. `network` raises whenever a place of the plan finds no capillary.**
Checked: `f1_saturation.py` run again, identical to the last digit (places farther than 0.12
mm from any capillary: 0.3 % at a target of 9 mm/mm2, 1.8 % at 7, 12 % at 5, 65 % at 3.7);
`b1_sleeve.py` run again; the counts of `c1_places_far.py` read from its files (not run again,
because X5 repeats the count on the same kinds of field under the new rules).
Verdict: real, both causes.
Changed: (a) 5.1, item 2: whether a place exists is decided by the fields alone: the bed is
built at the point (`fields.target_length` > 0, which holds the least length of 2.2) and the
point is of kind 0; a point that cannot hold a place is moved to the nearest point that can,
on rings of 8 directions 20 um apart out to 0.12 mm. (b) 5.1, item 5: in a field the place is
put on the nearest junction of three vessels within `place_reach` = 0.40 mm (0.12 mm in
version 1). (c) `network` never raises for a place: one that finds no junction in reach is put
on the nearest however far and listed in `meta["flow"]["places_far"]`; target H4 and test 43
want the list empty. (d) 2.2: a bed ends where its target falls to `least_length` = 5 mm/mm2.
Two differences from the remedy proposed. The threshold is 5, not "about 10" mm/mm2: the
attack's own F1 shows the mesh closed with all junctions three-way from 5 up, and X5 confirms
it on real fields. And a place without a junction is not dropped with its demand handed on per
field, which would make the flows of the plan depend on the field; it keeps its demand.
Evidence (X5: 16 fields of 8 eyes, among them the temporal field, the disc and the end of the
intermediate bed; about 11,000 places): none farther than 0.30 mm from a capillary of its bed;
to the nearest junction of three vessels 24 to 40 um in the median in a full bed and 64 to 81
um in the thin part of bed 2, twice beyond 0.30 mm (0.32 and 0.34), never beyond 0.40.

**3. The ties cannot be made in the order written.**
Checked: by reading 5.2 of version 1: (a) to (e) are as the attack says; `c3_plan.py 4242` run
again, identical (ties on kept vessels are the common case: 27 to 36 % and 36 to 47 %).
Verdict: real.
Changed: 5.2 is rewritten. Kinds: a venous pathway of the node table draws its kind by hash;
an arterial pathway draws none; a tie on a kept vessel is a pathway of its own with the kind
that its tie gives it (no hash) and never gets a collecting venule. Order: (1) kinds of the
venous pathways; (2) collecting venules, on pathways of the node table alone; then the places
of 5.1; (3) feeding cells; (4) arterial tips that are still bare take over; (5) draining
cells; (6) tips that are bare even now; (7), (8) arterioles and venules inside the deep bed,
per field; (9) the nerve head. No item needs a later one, and test 32 holds that. For the
single points: (c) a tie is named by its role and its place, a pathway on a kept vessel by
(vessel type, name of the place), and it has no trunk, so "the tip" and "the nearest piece of
its pathway" are no longer asked of it (1.3, "Names in the tissue"); (d) the diving arteriole
of a cell without a place of bed 1 leaves the root itself (item 3); (e) item 6 says which
place a bare tip is tied to.
Evidence: the order was run on the node tables of four eyes (W1; numbers under 12 and 18).

**4. The plan of an eye needs things that only a field builds.**
Checked: by reading 1.1, 3.2 step 3, 5.1 and section 9 of version 1; as said.
Verdict: real.
Changed: a module of its own, `fields.py` (1.1: `BedFields` with `kept`, `pieces`,
`ring_outline`, `target_length`, `kind`, `cells_per_area`, `axis_stretch`, `enters_zone`),
which `wiring` and `capillaries` both import and which imports neither (test 26). The share f
of a sleeve takes the depth of the artery by rule 2 of 3.4 alone, before any crossing, and 3.2
step 3 says so. Work packages: 6 is `fields`, 7 the gate, 8 the plan, 9 one field.

**5. `Layers(seed, anat, params)` cannot compute the pit.**
Checked: by reading 1.1, 2.1 and 2.3 of version 1 and the engine (`faz_radius` and
`faz_radius_sd` are entries of `plexus.PARAMS`, not of the anatomy).
Verdict: real.
Changed: `Layers(seed, anat, engine_params, params)`; `eye_layers(state, layer_params)` for a
grown eye, `plexus.eye_anatomy` and `plexus.parameters` for one that is not; `plexus.
parameters` is among the engine entries used; 2.1 and 2.3 name `engine_params["faz_radius"]`
and `["faz_radius_sd"]`. Test 10 grows an eye with `faz_radius` 0.5 and requires the pit of
that parameter, which a copied constant would miss.

**6. A bed can only end with a border at the fovea and at a sleeve.**
Checked: by reading, and by building the fields in `rig2.py` (the same gap showed there).
Verdict: real.
Changed: 2.2 keeps three things apart: `bed_present` (where a bed ends: at a closed line about
the fovea and at the nerve head), `bed_length` (a formula with a value at every place, present
or not) and `bed_depth`. 3.2, step 1 gives every empty place a density: inside an inner edge
that of the bed just outside; in a sleeve, on the nerve head and in a hole of a changed layer
model the value of the formula; beyond the end of the intermediate bed that of the end, out to
where the formula has fallen to half the least length. One disc radius for beds 1 to 3
(`disc_edge` 1.0; version 1 had 0.98 for bed 1 and none for the others). The cut of bed 2 at
e = 0.93 (`icp_end`) is gone: the bed ends where its target reaches the least length.
Evidence (X5, fields at (-6.5, 0)): the end of the intermediate bed is one part without a
blind end, 3.5 to 5 % of its junctions two-way, made 1.03 to 1.08 of its target.
What this costs, said and not hidden: **target C3**. The attack asks to "let bed 2 fade to the
least length", and that is what is done; but the generator cannot draw the bed below 5 mm/mm2
(F1: broken at 3.7), so the bed ends about 7.0 mm out on the temporal-superior diagonal and
the second number of C3 (a tenth of the plateau at 8.2 ± 0.8 mm) is missed by about 0.4 mm
beyond its tolerance. The tolerance is unchanged; the row says "declared miss"; risk 18;
question 12 asks whether single capillaries for that ring are to be designed.

**7. The bed of the nerve fibre layer has no rule where it meets the trees.**
Checked: by reading 3.6 item 7, 5.1 and 5.4 of version 1.
Verdict: real.
Changed: 3.6, item 7. Off the nerve head a link (role 12) goes to the nearest point of an edge
of bed 1 within `rpc_link_reach` = 0.12 mm, kept a fifth of the edge away from its junctions,
none within 10 um of another; where no edge is in reach there is no link. On the nerve head
the plan gives the bed places of its own (5.1, items 2 and 4: p0) with ties of roles 2 and 3
and their lumens (5.2, item 9), and the demand of the nerve head enters through them (5.4,
rule 3). A part of the bed with neither link nor place is removed (3.2, step 8); what is left
of a capillary beyond its last join, link or place goes as a blind end.
What remains: none of it was run, in a prototype or in the rig (risk 5).

**8. A local change has no way in, and two tests want opposite things of it.**
Checked: by reading 1.1, 6.3 and tests 40 and 41a of version 1.
Verdict: real.
Changed: `eye_plan` and `network` take a `Layers` object; a change that no number expresses is
a subclass that overrides `bed_present` or `bed_length`, and plan and field are made from the
same object (1.1, 6.3). `network` with a plan uses the plan's layers and raises when a
`layers` argument of another model is given with it (test 44). Version 1's test 41a is gone
with fault 2; tests 33 (the plan has no place in the hole) and 51 (the network is in place
outside the reach of the rules) take the place of test 40.

### Will give wrong anatomy

**9. The deep and the intermediate bed exist only where the retina is thick.**
Checked: `c2_thin_retina.py` run again: deep bed absent on 54 % of the fine retina beyond
1.5 mm in the average eye, 43 to 71 % in the eight eyes; units' `field.py` read (lines 156 and
497 to 515: the edge there is a closed line about the fovea).
Verdict: real; a transfer error.
Changed: 2.2: beds 2 and 3 are present everywhere outside their closed line
`zone_radius(theta, 20)` and `(theta, 32)`, and `bed_present` is never a condition on the
thickness at the place. New target C7 (deep bed on at least 0.99 of the temporal field, also
with *t_crit* at + 2 SD); test 13.
Evidence (X5): deep bed on 100 % of the temporal field of four eyes, 18.7 to 19.8 mm/mm2,
among them the eye with *t_crit* 84.5 um (as written: absent on 17 to 96 %).

**10. Sleeves beside veins make a zone that is not there and cut the bed to pieces.**
Checked: `b1_sleeve.py` run again as specified (eye 4242: 34 parts, 8.4 % removed, identical)
and with arterial sleeves only on all eight eyes (the attacker's files of that run lacked one
key, so all were made again): 3.9 ± 0.9 parts, largest 0.99, removed 0.54 ± 0.36 % of bed 1,
border capillaries 18 % of the bed.
Verdict: real.
Changed: 3.2, step 3: kinds 1, 2 and 3 beside kept arteries only; the paragraph "Kept veins
have no sleeve" says why; `vein_clearance` is gone. 3.3 says the requirement. New targets I4
(beside kept veins under 45 um the bed reaches half of its plateau within 5 um) and H5 (the
largest part of bed 1). Tests 25 and 52.
One correction to the remedy: "at least 0.95 of bed 1 of a field in one connected part" holds
at the fovea (X5: 0.98 to 0.996) and cannot hold elsewhere: an artery that crosses a whole
field cuts the bed of that field in two (temporal and disc fields: 0.24 to 0.98). H5 is
therefore defined on 3 mm at the fovea and reported elsewhere (see N5).

**11. The fill-in was a share of points and became a share of length.**
Checked: units' `field.py` read (lines 173 to 178, 361, 556: `rise` multiplies points per
area); X9 on eight eyes.
Verdict: real; a transfer error.
Changed: 2.2: g_b is the share of the cells of a bed, the length carries its square root; 3.2
step 1: n carries g_b. Start values from X9: `rise_svp` (0.15, 45 um), `rise_icp` (0.4, 40 um)
in the place of units' (0.08, 60) and (0.3, 50), with which B2 was 0.73 ± 0.09; with the new
ones 0.79 ± 0.09 (target 0.78 ± 0.08), B1 30.6 ± 0.8, B3 28 and 53 (35 and 46 ± 20 %: the
first is low). `rise_*` are calibrated on B2 and B3 in work package 11.
Curing this uncovered N2 (the ring).

**12. The "I" pathways and the sleeves take a third of the places out of the lattice.**
Checked: A3 repeated inside X3 (0.87, as reported); `c3_plan.py` run again; X4 on four eyes.
Verdict: real.
Changed: no arterial pathway draws a kind (`arterial_kinds` is gone), and every feeding cell
keeps its place of bed 1. An arterial pathway is "I" when a bare tip took over the place of
bed 2 of a cell (5.2, item 4), so the share of arterioles that dive straight is an outcome. A
place whose point lies in a sleeve is moved out of it (5.1, item 2). The gate reports F3, F4
and F5 bed by bed (work package 7).
Why not the remedy as proposed (the place of bed 1 of an "I" cell tied to the nearest "SI"
pathway): W1 ran both on four eyes. As proposed: 2.9 to 3.4 extra straight vessels per mm2
and 14 to 17 % of the pathways meeting the intermediate bed first; with the take-over: 1.8 to
2.1 per mm2 and 16 to 19 % (An 2020: 21 %; tolerance ± 7 points).
Evidence for the place of every cell (X4, bed 1 of four eyes, places on junctions): SD over
mean 0.92, 0.86, 0.89, 0.91 (bound 0.90 on the mean), slow share 5.9, 5.7, 6.4, 6.1 % (bound
6 %), before cross vessels are out.

**13. The Zeiss rule cuts through the deep bed, and the layer file does not hold what the
instrument reads.**
Checked: G1 repeated inside X8 (deep bed in the superficial slab on 80 % of a 3 mm field with
the layer file's `z_rpe`, 22 % with a surface 20 um higher: as reported);
`physics/proto/octa_instrument.py` read (lines 93 to 112, 279 to 348: eleven boundaries, no
reader for a layer file).
Verdict: real.
Changed: 1.3: the layer file has eleven arrays, `z_ilm` to `z_bm`; what version 1 wrote as
`z_rpe` was Bruch's membrane and is now `z_bm`. 2.1, "Inside the outer retina": the distance
from the ELM to Bruch's membrane from Najeeb 2022 (89, 81, 79 um), and three shares for
`z_hfl_onl`, `z_ez` and `z_rpe` that are the instrument prototype's own proportions and are
marked as assumed. New target K1 with the three slab rules written out, test 53, and three
requirements on the instrument (1.3).
Evidence (X8, ring 1 to 3 mm, 8 eyes): deep bed in the deep slab 99.9 % (Zeiss, counted from
`z_rpe`), 100 % (Topcon), 100 % (Optovue); with Bruch's membrane in the place of `z_rpe` 40 %.
What remains: the whole of it hangs on 20 um that are assumed (risk 22), and the instrument
prototype reads none of it yet (risk 24). Question 4 puts the decision to the owner, as the
attack asks.

**14. A drawn vessel can lie inside the terminal ring.**
Checked: X6. Eye 3003 at the cap of 0.93: 0.137 mm of drawn vessel inside the outline, up to
29 um: the attack's number. On 24 grown eyes the innermost wall of a drawn vessel lies at
0.874 of the engine's radius (eye 5003), 0.881 (3003), 0.965 in the median.
Verdict: real. The first remedy (a cap of 0.86) was measured and not taken: with a wall at
0.874 it leaves 5 um, less than the ring strays from its outline (8 um in the median, up to
23 um); and no fixed cap follows the vessels. The zone statistics would have borne it (300
eyes: 0.265 ± 0.104 mm2 at 0.93, 0.263 ± 0.101 at 0.86).
Changed: the second remedy, in a form that leaves the layer model alone: 2.4, item 3. The
outline on which the ring is laid is R_w kept 45 um inside the wall of every drawn vessel (the
limit rises to both sides of a vessel) and then low-passed along its arc; it is made by
`fields`, which has the node table. The cap of the layer model stays 0.93; the statistics of
eyes that are not grown (D1, D2) are made on R_w without this step, and 2.4 says so. D3 keeps
its tolerance of 3 um. Tests 24 and 39.
Evidence (X9b, 8 eyes with their vessels): no drawn wall nearer than 30 um to a node of the
ring; the step moved the outline in 3 eyes (2.6, 5 and 13 % of its length).

**15. Target A7 is quoted from a mesh that the specification does not build.**
Checked: K1 repeated inside X7: 1.048 per vessel, 1.070 by length.
Verdict: real.
Changed: the target stays (at least 1.10); the alternative the attack offers first, a
tolerance of 1.04 to 1.08, would have been a weaker target. 3.2, step 9: `swing` 0.10 and
`warp` 7 um as start values, with which the rig gives 1.11 per vessel (1.14 by length);
both are calibrated on A7 in work package 11. 2.2 says that the courses add about a tenth to
every length, which the calibration of `length_*` has to follow.
What remains: nobody has seen these courses; risk 4 asks that they be looked at before a
panel does.

**16. What rule 8 takes out is already in the flows of the plan, and can differ between
fields.**
Checked: `b1_sleeve.py` with arterial sleeves on eight eyes: 2.1 removed parts per field,
0.2 to 1.7 mm of capillary each, a feeding place in one of them in 2 eyes of 8; the extents of
K4 read from its file.
Verdict: real.
Changed: two steps where version 1 had one. 3.2, step 6: a part of a bed with an extent below
0.5 mm that lies wholly more than 0.3 mm inside the built region goes before the places are
put on junctions, so no place lands on one and its demand is not lost; a part of that size
that touches what is saved lies at least 0.6 mm inside the built region, so every field
decides alike. 3.2, step 8, after the ties: a part that reaches no root on an artery carries
no blood of the plan (demand enters at roots) and goes with its ties; a part with arterial
roots and no vein is given a postcapillary venule to the nearest vein and listed (`repaired`),
which is the attack's remedy in the form that keeps the flows of the plan; a part that reaches
the rim is left and, if it cannot be solved, listed (`unsolved`). 6.2 names this as one of two
things that the halo does not bound. H3 keeps its 0.5 % and now counts both steps.
Evidence (X5, 16 fields): 2 to 4 small parts per macular field, 0.4 to 1.9 % of bed 1, about
0.3 % of all capillary length; after step 6 no part wholly inside was left without a feeding
or without a draining place.

**17. The depth of a thin vessel steps by 120 to 150 um at the edge of the disc.**
Checked: by arithmetic from rule 2 of version 1 (on the disc a thin vessel rides at R + 6 +
0.3 (N - 2R - 6) um, off it at N - 3 um: 134 um apart for N = 200 um) and the numbers of K6.
Verdict: real.
Changed: 3.4, rule 2: `large` = max(the rule of the calibre, 1 - smoothstep(distance outside
the disc / 0.3 mm)) (`large_from_disc`), as proposed. Test 13 holds `vessel_depth` continuous
across the edge of the disc; the disc-edge fixture must hold a vessel thinner than 60 um
across the edge.

### Will look wrong

**18. Three fifths of all tips get a straight tie of 160 um of their own.**
Checked: `c3_plan.py` run again, identical (bare tips 59 to 63 % arterial, 49 to 61 % venous).
Verdict: real.
Changed: the remedy, and one step more. 5.2, item 3: a feeding cell first takes a free
arterial tip within `tip_reach` = 0.20 mm (nearest pairs first, by distance, then site, then
name); item 4: a tip that is still bare takes over the place of bed 2 of a cell, so that its
vessel carries a share of its own instead of doubling a tie; item 5: the same on the venous
side by kinds; item 6: what is left. `tie_tip_bonus` is gone.
Evidence (W1, 4 eyes): feeding cells on a tip 58 to 66 % (0 as written); arterial tips bare
after the lattice 27 to 29 % (59 to 63 %); extra arterial vessels 1.8 to 2.1 per mm2 and 0.33
to 0.38 mm/mm2 (4.5 and 0.73); venous tips bare 9 to 14 % (49 to 61 %), extra venous ties 0.6
to 1.0 per mm2 (4); no arterial tip and at most 1 % of the venous tips bare in the end.
What remains: the take-over is new and no flow was solved on it (risk 21).

**19. The deep bed gets 25 straight arterioles per mm2.**
Checked: the numbers of K2 read; the remedy run in E10b's setting, as the attack asks (X2;
E10b reproduced first: 0.91 and 7.6 % slow).
Verdict: real.
Changed: 5.1, item 2: one place of the deep bed per feeding cell, 20 um from its place of bed
2, none within 0.14 mm of the foot of a collecting venule; 5.2, item 3: a second leg of the
diving arteriole reaches it; item 7: terminal arterioles are the ways of the deep mesh out of
that place, within 0.15 mm, where at least 4 junctions lie beyond (`diverge_reach`,
`diverge_count`). `deep_pitch` is gone, and with it the second lattice of fault 20.
Evidence (X2): 25 straight arterioles 0.91 and 7.6 % slow; one place per cell with nothing
widened 0.99; with arterioles along the mesh 0.90 and 7.2 %, 1.0 mm/mm2 of curved arteriole
and no straight vessel in the plane of the bed.
What remains: 7.2 % slow is above the 6 % of F5 before cross vessels are out (risk 23).

**20. Places on a square lattice with little jitter repeat.**
Checked: the arithmetic (X3 measures 0.82 and 0.68 of the first peak where the attack
computes 0.82 and 0.66), and the remedy.
Verdict: real; the expectation behind the remedy (a jitter of 0.35 to 0.45 that keeps F4) is
refuted. SD over mean rises steadily with the jitter: on the synthetic bed 0.87, 0.90, 0.92,
0.97 at 0.2, 0.3, 0.35, 0.45 (X3); on bed 1 of four real eyes 0.86 to 0.92 at 0.2, 0.92 to
0.93 at 0.3, 0.94 to 0.97 at 0.4 (X4).
Changed: the jitter stays 0.2 (5.1, item 1, with these numbers). What is left of the period in
the picture was measured (X3b): the feeding places as they end up, moved out of sleeves and
put on junctions, keep 0.45 to 0.59 of the peak of a perfect lattice (0.29 to 0.47 at a jitter
of 0.3). Work package 7 measures 0.2 and 0.3 with cross vessels out and takes 0.3 only if F4
and F5 hold in every bed; risk 20; question 13 puts the order of the two aims to the owner.
Not tried: the attack's second proposal (places from a hard core with two colours). E10 has
places at random at 1.06, and a hard core without the alternation is nearer to that than to
the lattice; it stays an option for the gate.

**21. The terminal ring runs at half speed.**
Checked: the numbers of `a2_ring_flow.py` read from its files (0.37 to 0.66); the script was
not run again as it stands, because X4 runs the same beds with the new rules.
Verdict: real for the text as written.
Changed: nothing for the ring alone. The rule that a place exists wherever its bed is built,
moved out of the band of the ring (5.1, item 2), brings the nearest place from 60 to 150 um to
46 to 49 um from the ring (30 to 46 um once it sits on its junction), and with places on
junctions the speed in the ring over that of the plateau is 0.72, 1.12, 0.71 and 0.83 in the
four eyes; 8 to 32 % of the ring is still below a quarter of the plateau's mean. New target F9
(at least 0.6), so that the calibration sees it.
Not taken: places of the ring's own, as proposed. Tried (X4): 0.84 to 1.35; a small gain in
one eye for a new kind of place.

**22. A capillary runs along both sides of every kept artery.**
Checked: `b1_sleeve.py`: border capillaries are 18 % of bed 1 with arterial sleeves. The one
rule the attack names for trying (a border edge dropped where a hash says so) was run on
three eyes and rendered for one (X10; `answer_work/x10_4242_chains.png`).
Verdict: real as an observation; the named remedy is refuted. With a quarter, half and all of
the border edges out, the zone beside arteries is 60 to 65, 75 to 79 and 86 to 87 um wide (I2:
25 to 45 um; 38 to 42 um as specified) and bed 1 loses a seventh to a third. The margin of a
closed mesh is a chain again, one cell further out.
Changed: no rule. 3.3 says what the border is and why it stays; risk 16; the picture goes to
the next panel, as the attack asks.

**23. Near the disc the network is deeper than the instrument's volume, and far out it is
higher.**
Checked: `octa_instrument.py` read (`TOP_UM` -45, `INNER_BOTTOM_UM` 205, slabs from depth 0);
the numbers of K5 and G1 read.
Verdict: real.
Changed: 1.3: `depth` may be negative, and the layer file has `z_ilm`, the inner surface with
the bulge over wide vessels (3.4, rule 6: new, a minimal shape); three requirements on the
instrument (read the boundaries, take the top and the bottom of its volume from the file,
start a slab at `z_ilm`). 2.2: the levels of the sheets of bed 0 blend over 10 um of thickness
(`rpc_sheet_blend`; test 13).
Not taken: the other form of the remedy (keep the lumen under the ILM and let the lower wall
pass `z_inl_opl`): it would give up target H2.
What remains: risks 8 and 24.

### Tests and definitions

**24. The test field never meets most of the rules.**
Checked: the counts of K7 read; section 8 of version 1 read.
Verdict: real.
Changed: section 8 has three fixtures of one eye (1.2 mm at the fovea; 1.5 mm on the temporal
edge of the disc; 1.5 mm at (-4.24, 4.24)), with what the pinned eye must hold in each, and
the sentence "a test that needs something a fixture lacks fails; it does not pass empty".
Version 1's test 16 is now 18, with a density that falls from 30 to 5 mm/mm2 (not 4: no bed
is built below 5); 31 is 39, on every role; 32 and 33 are 40 and 41, on all three fixtures; 36
is 47, on each fixture against a field twice as wide; 37 is 48, skipped and not passed where
the processor lacks the feature.

**25. A pinned hash of rounded tables fails where nothing is wrong.**
Checked: by reading (the differences between numpy's code paths are the engineering judge's
measurements).
Verdict: real.
Changed: test 49, as proposed: the hash of what is whole, and a stored table for places,
lumens and flows compared to the tolerances of 1.2.

**26. Test 20 cannot be written as it stands.**
Checked: `t20_caliber.py` run again: 60,195 and 60,196 rows, the same sites drawn.
Verdict: real.
Changed: test 23 compares the flags of the rows that have a site, by (site, type).

**27. Targets and names that are missing or not defined.**
Checked: by reading. Verdict: real, every line.
Changed, line by line: targets I4 (kept veins), H5 (parts of bed 1) and K1 (slab by a preset's
rule) are added. A capillary is a piece of roles 9 to 12, never a lumen (1.3; section 7); with
it A1 counts the vessels of a bed by its label. A place is a junction now, so it splits no
capillary; where a link of bed 0 splits an edge, the parts have names of their own (1.3,
`strand`). A pathway of the node table is named by (vessel type, site). The main course is, at
every fork, the child of the larger flow, then of the lower site. When the built region of a
field touches the ring, the whole ring is built, so `outline_mm` is closed (2.4, item 5).
`tie_reach` is tested on the true distance (the bonus is gone). Where deep feeding places
exist: 5.1, item 2; the deep lattice is gone. The territory of a foot is counted on a grid of
0.05 mm at absolute coordinates (5.4, rule 6).

**28. "The pressure at every node" makes the solve ten times as large as it needs to be.**
Checked: the numbers of `h1_solve_cost.jsonl` read. Verdict: real.
Changed: 5.4, "Per field": the unknowns are the junctions, the pieces of a vessel are in
series, inner nodes follow by their share of the resistance. Section 9 says under 1.5 GB for
a 12 mm field, to be measured in work package 9 (risk 9).

**29. `tree_flow` per row cannot balance a segment that two ties leave.**
Checked: by reading. Verdict: real.
Changed: `EyePlan.roots` (row, position, flow, pressure); 5.4, rule 5: the flow of a piece is
`tree_flow` less the demands of the roots before it; 3.4, rule 1: a piece is cut at a root;
test 29 holds the balance at every root.

**30. The trees leave less pressure than the beds need in some eyes.**
Checked: the pressures of `c3_plan.py` read again (14 to 29 mmHg left in the median; in eye
3011 less than nothing at 6.8 % of the places). Verdict: real. Nothing in this specification
cures it, and no experiment here could.
Changed: it is reported: `meta["flow"]` holds both pressures of every root and the share of
arterial roots whose tree pressure lies below the solved one; F7 reports that share; risk 19;
question 11 asks which of three things is to give.

**31. Collecting venules come out short of their count.**
Checked: `c3_plan.py` run again (eye 4242 identical); W1 with three passes of the rule.
Verdict: real in direction. With 0.25 mm and three passes the four eyes have 3.9, 3.2, 3.4,
3.2 feet per mm2 (mean 3.4; measured 3.5 to 4.3; tolerance 3 to 5), where the attack counts
3.7, 2.6, 3.9, 2.4 with one pass. Part of that difference is the luck of one eye's hashes (eye
4242 drew 25 % of kinds with D in the attacker's run where the table has 37 %).
Changed: `collecting_apart` 0.20 mm as the start, between the two values measured (3.4 at
0.25, 4.3 at 0.15, 4.5 at 0.10); three passes (`collecting_passes`); both distances are said
to be measured in the plane, the cover from tip to tip; both are calibrated on E4 in work
package 11 (5.2, item 2). 0.20 itself was not run.

**32. Three statements of 3.1 and 3.2 that are not so.**
Checked: `f1_saturation.py` run again; reading. Verdict: real.
Changed: 3.1, step 5: a centre is decided by candidates within three to four gaps, and the
limit of 0.5 mm acts below about 4.5 mm/mm2; 3.2, step 7: one `cross_score` per bed, each
calibrated on its own excess, and the way of at most six vessels is looked for in the mesh
without any candidate of the round.

## Faults found while answering, not in the attack

**N1. A place on the middle of a capillary is not the place that E10 tested.** Version 1 (5.1,
item 4) put a place "to the middle of the nearest capillary; the junction made there has three
vessels": blood leaves it through two half capillaries. E10 and the attacker's A3 put it on a
junction, where it leaves through three. Same beds, same places, four eyes (X4): 1.01 to 1.03
on the middle of a capillary, 0.92, 0.86, 0.89, 0.91 on the nearest junction; not an effect of
the edge of the box. Changed: 5.1, item 5; the junction then has four vessels (3 to 4 % of
the junctions of a bed, inside A6); test 42.

**N2. The rule for the terminal ring leaves it open once cells stand behind it.** With the
fill-in on cells (fault 11) the ring was one closed chain in 7 eyes of 8; the attacker's own
file for that run shows the same (eye 3006: 4 nodes of the ring with another degree than 2),
while the report counts 8 of 8, which holds for the fill-in as written. Cause: growth's two
rows stand at equal steps of angle, and on units' outline neighbours of a row are then 8 to
111 um apart; a centre that is not of the ring gets between the rows. Changed: 3.2, step 4:
rows by arc length on the smoothed outline of 2.4, item 3, less jitter (0.3 of a step), and
the ring defined as the border edges whose empty cell lies inside the outline. X9b: closed in
8 of 8, with vessels. New target D6; tests 20 and 39.

**N3. The sleeve of a kept artery can meet the zone.** In eye 3006 a kept artery lies 33 um
from the outline; its empty cells joined those of the zone and the ring had a gap. Changed:
3.2, step 3: the sleeve fades out between 150 and 50 um from the outline (`sleeve_from_ring`);
2.4, item 3 keeps the outline 45 um inside every drawn wall.

**N4. Nothing kept a tie out of the zone.** The attack found no tie of the lattice across it
in four eyes and had not checked the ties of tips, which are now the majority. Changed: 5.2,
second rule for every tie (`fields.enters_zone`); test 27.

**N5. Two things about the superficial bed that the text did not say.** The sleeves of kept
arteries take 13 to 24 % of the bed of a field (X5), which the calibration of `length_svp` has
to give back (2.2); and the bed is in one part only at the fovea (see fault 10).

**N6. E5 depends on what counts as a pathway.** Of the venous pathways of the node table with
a tie 44 to 52 % carry blood of the deep bed; if every tie on a kept vein counts as a pathway
it is 25 to 28 % (W1); the judge's definition lies between. The row of E5 says so and names
the three knobs. Not resolved here.

## Found on the last reading, as the engineer who has to build it

The specification was read once more from its first line. What was unclear or wrong and is
now changed (none of it changes a decision):

- The parameter dictionary is defined in `fields.py`, the lowest module that reads it, and
  given again by `capillaries` (in the draft `wiring` would have had to import `capillaries`).
- `eye_layers` reads `state["seed"]`, which the state holds and the documented interface does
  not name: added to work package 0 and to question 6. `on_nerve_head`, which version 1 asked
  the engine for, is read by nothing and is not added; `state["trees"]` likewise left the list.
- Crossings cannot be an entry of the plan of an eye without lowering every vessel of the eye;
  they are found per field, and the hash of their tissue cell keeps them the same in every
  field (test 31).
- Names: a place by (cell, bed); the parts of an edge that a link splits; a tie that other
  ties leave; streams `edge` and `rpc_keep` added, 47 in all.
- "Present" against "built": a bed is built where it is present, outside the outline of the
  ring and (beds 1 to 3) at its least length; bed 0 has no kinds and no least length.
- 5.2: the places are made between items 2 and 3; the kinds are set right after the feet are
  thinned (a pathway that keeps a foot gets its D, one without loses it); the tip of a kept
  vein takes part as "SI"; the foot of a collecting venule is put on a junction in the same
  queue as the places; where the diving arteriole leaves a feeding arteriole shorter than
  15 um; the last two cases of a venule of bed 2 written out; the depth of a trunk and where a
  venule enters it.
- 5.4: the inflow at a root in a field; the pressure along a segment of the trees; the
  haematocrit of a tie; a piece of the trees is cut at a root.
- Bed 0: blind ends go (version 1 said it for every vessel; the first draft of version 2 had
  lost it for this bed); links at every 15th step; the role of a join; pieces of 10 um.
- 1.3: which pieces are saved (by their middle), the order of rows, the direction of a piece.
- The gate is work package 7 (three places still said 6).
- Tests 13, 24, 25, 36, 50 and 53 reworded so that each can be written as it stands.
- 5.4 said the two bounds on uneven flow were "met without room to spare". Exact, from the
  stored outputs: F4 is (mean of four eyes 0.895 against 0.90); F5 is at its bound in bed 1
  (5.7 to 6.4 %, mean 6.0 %) and above it in the deep bed on a synthetic mesh (7.2 %), all
  before the cross vessels are out. Checking every quoted rig number against the stored
  outputs corrected two: the slow share with places on junctions is 5.7 to 6.4 % (entry 5 of
  my log says 6.6), and the row of F9 now gives the four values (0.72, 1.12, 0.71, 0.83) where
  it said 0.72 to 1.12.

## What was not done

- No flow was solved in three beds at once, with real ties, with cross vessels out or with
  courses: that is work package 7, and its outcome can still send the places back to growth's.
- Bed 0, its joins, links and places were not run at all.
- A2, A4, C1 and K2 to K7 of the attack were not run again as they stand; their stored numbers
  were read. For K4 to K7 the scripts are not in the attacker's folder.
- `collecting_apart` 0.20 and the hard-core alternative for fault 20 were not run.
- Nothing was looked at through the instrument but one picture (X10), and no rater has seen
  any of it.

## Files

All under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/`:

- `capillaries_spec.md`: the specification, version 2. `capillaries_spec_v1.md`: version 1.
- `judging/spec_answers.md`: this file. `judging/spec_answers_log.md`: the running log.
- `judging/answer_work/rig2.py`: the rig with the remedies. `run.sh`: the environment.
- `judging/answer_work/x5_fields.py` (faults 2, 6, 9, 10, 16); `w1_wiring.py` (3, 12, 18, 31);
  `x2_deep_feed.py`, `x2_deep_feed_b.py` (19); `x3_jitter.py`, `x3b_peak.py` (20);
  `x4_ring.py`, `x4_ring_b.py` (12, 20, 21, N1); `x6_zone.py` (14); `x7_courses.py` (15);
  `x8_slabs.py` (13); `x9_fovea.py`, `x9b_ring.py`, `dbg_ring.py` (11, N2, N3);
  `x10_chains.py`, `x10_width.py`, `x10_sheet.py`, `x10_4242_chains.png` (22); the outputs of
  the attacker's scripts that were run again (`b1_*`, `c2_*`, `c3_*`, `f1_*`, `g1_*`, `t20_*`).
- `judging/answer_work/spec_parts/`: the parts from which the specification was put together.

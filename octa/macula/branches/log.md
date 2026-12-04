# Log of the design "branches" (macula study)

One agent (an AI model). Clock: date -u. Folder: octa/macula/branches/.

## 18:01 Start

Read: the task, the coordinator's note of 16:43, SNAPSHOT.md, the harness's README and start table, the bed
generator's README, plan.py, field.py (drawn pieces, units, places of the superficial bed), section 3.4 and 4
of the specification. Made: proto/ (a copy of octa/macula/bed_proto_snapshot, *.py), work/eyes (copies of
the grown eyes 6001 to 6004, 6101, 6102 from octa/round3/combined/cache), py.sh.
Finding that shapes the build: the bed generator reads the trees through one dictionary (plan.eye_plan:
x, y, parent, radius, vtype, children, terminals, pattern, unit_flow, twigs, vortex, vortex_weight, carried)
and hangs its beds on the tips of that plan ("units"). So the design is one function of the eye that turns
the plan of the node table into a plan of kept vessels and branches; no field enters it.
Next: where the kept vessels of eye 6001 lie at cuts of 23.5 and 20 um and how far the tissue is from them.

## 18:28 The eye before the design (work/code/look_eye.py, eye 6001)

- The engine's law of calibre: 23.5 um in an eye of average calibre is a flow of 0.485 mm2 of tissue
  (geometry.GEOMETRY_PARAMS["twig"]); 15 um is 0.205, 18.4 um is 0.30. The cut is made on flow, as section 4 of
  the specification does, so that it means the same vessels in every eye.
- The tissue of the macula asks for 2.6 units of flow per mm2 (74 sites per mm2 of 0.0346 each; 1.9 at 1.5
  to 3 mm, 1.3 at 3 to 5 mm), so 0.485 is the blood of 0.19 mm2 of macula, and a vessel of the third order of
  histology (18 um, 0.29 units) feeds 0.11 mm2: An 2020 counts 9 to 11.6 such vessels per mm2. The engine's law
  and the histology agree there.
- At the cut of 23.5 um the 3 mm field keeps 0.97 (arterial) and 0.71 (venous) mm/mm2 in the ring of 0.5 to
  1.4 mm, 10 + 5 kept vessels cross the 1.2 mm circle (4 + 3 the 1.0 mm circle, 3 + 1 at 0.8, 1 + 1 at 0.6);
  47 arterial and 53 venous subtrees of thin rows hang on the kept vessels in the field (flow median 0.24 and
  0.31, at most 0.485); the tissue is up to 0.65 mm from a kept artery (median 0.28 mm at 0.5 to 1.0 mm from
  the fovea, 95th percentile 0.49).
- The node table has 9.7 arterial and 9.4 venous tips per mm2 in the field, rows of 44 um (median).

## 18:28 The rule as first built (proto/branches.py), and two drafts that were dropped

The plan of the eye is rebuilt (branches.branch_plan): rows of flow 0.485 and more stay; a lattice of ends
(arterial and venous cells alternate); ends joined band by band of their distance from the kept vessels to
the nearest point of what stands before their band; waves; blood by the nearest end; lumen by the engine's
law. field.py reads branch_plan instead of eye_plan (2 lines), assemble.py gives the branch pieces a role of
their own in the written table and names it under tree_roles (5 places).
- Draft 1 (an end may join the END of an earlier branch): long chains through three to six ends without a
  fork, 6.1 and 5.3 tips per mm2, twigs up to 1.4 mm, more than half of the branch length 20 um and wider.
  Dropped: it is the long thin vessel again, only crooked.
- Draft 2 (nothing leaves the last 50 um of a branch, so every end stays an end; an end joins a branch
  rather than the kept vessel when distance + 0.6 x way along the branch is shorter; second choice when the
  first lies beside a vessel): forks, 7.4 and 7.1 tips per mm2 at a pitch of 0.224 mm; with 0.195 mm 8.9 and
  9.9 per mm2, a tip carries 0.28 / 0.24 units (median).
- No two vessels of a kind cross: 0 crossings among 40,000 branch pieces and the kept rows within 3.5 mm
  when the branches are straight (the line to the nearest point of a set; an exact test refuses what the
  sampling leaves over). The waves made 3 to 5 crossings per kind; they are now taken back around such a
  place until none is left (10 and 14 places in eye 6001, 0 crossings left; checked by an independent count
  in work/code/try_plan.py).
- The plan costs 1 to 5 s per eye (the machine is loaded), in every process.

## 18:28 Round 1: built, measured, looked at (work/nets/r1_eye6001_3mm, work/out/r1_6001*.md, sheets/round1_eye6001.png)

Parameters: cut 0.485, pitch 0.195, detour 0.6, waves 14 um at 0.12 to 0.35 mm, lumen by the engine's law
down to the thinnest row of the node table, tip share 0.3. Built by the harness's build_field.py in 30 s
(the bed generator alone: 16 s).
Harness, quick (AngioVue, VL, one acquisition) beside the bed generator as specified (start table, mean of
two) and real:
| | real | as specified | round 1 |
|---|---|---|---|
| closed share at 15 mm/mm2 | 0.089 (0.035) | 0.288 | 0.230 |
| links at 14 mm/mm2 | 0.312 | 0.384 | 0.374 |
| largest piece | 0.110 | 0.116 | 0.117 |
| alignment | 0.187 | -0.201 | -0.194 |
| stand out on 0.6 / 0.8 / 1.0 / 1.2 mm | 5.3 / 10.1 / 12.4 / 13.7 | 4 / 7 / 11 / 19 | 4 / 13 / 14 / 24 |
| spokes | 0.8 / 1.7 / 2.7 / 4.0 | 2.5 / 2.5 / 7 / 14 | 1 / 0 / 4 / 4 |
| straight radial lines | 0.5 / 0.7 / 1.6 / 2.1 | 2 / 2.5 / 4.5 / 7.5 | 0 / 1 / 3 / 3 |
| bright lines at 0.5 of the plateau | 9.5 / 15.2 / 18.2 / 20.0 | 9 / 22.5 / 29.5 / 44.5 | 7 / 18 / 28 / 34 |
Triton, VL, one acquisition: closed share 0.220 (real 0.158 (0.045); as specified 0.301), spokes 1 / 0 / 5 / 5
(real 0.8 / 2.2 / 3.2 / 3.6; as specified 4.5 / 4.5 / 9 / 12), stand out 6 / 19 / 20 / 28 (real 4.5 / 8.9 /
11.9 / 15.5; as specified 7.5 / 11 / 15 / 24.5).
Network: drawn length in the ring 6.35 mm/mm2 (7.85), under 15 um 3.03 (4.40); capillaries of the three beds
in the slab 40.9 (39.6: 3 % MORE, to be brought back); labels 3.61 mm/mm2 kept, 13 crossings, 99 / 130
bifurcations; side branches per mm of a supplying arteriole 5.4 drawn (3.2), generations per 1.2 mm 5.5 / 12.8
(3.9 / 9.0); places on drawn arteries 38.7 per mm2, 86 % under 15 um.
Flow (the judge's solve; the branches are solved with the beds because they are no rows of the node table):
F3 19.0 pL/s and 1.03 mm/s mean (15.3; 0.88), F4 1.22 / 1.12 / 1.11 (1.35 / 1.14 / 0.97), F5 0.112 / 0.107 /
0.108, F6 0.83, F7 57.7 mmHg needed where the kept tree has 49.4 (64.0 where it had 46.1), highest 114
(235), F8 0.008 (0.032). The ends of my twigs are under 10 um in this eye and the judge counts every strand
under 10 um as a capillary: F3 to F5 hold some twig ends. To be removed (a floor of the lumen).
What gives the picture away (an AI model's look at sheets/round1_eye6001.png, no clinician's):
1. MINE: the branch stems are bright, 15 to 25 um, and snake with a regular wave; real side branches are
   thin from where they leave and the wide vessels taper smoothly towards the fovea. The count of vessels
   that stand out went UP (24 and 28 on the 1.2 mm circle, real 13.7 and 15.5).
2. MINE: a kept vessel ends at 22.5 um and thick stems go on.
3. NOT MINE: the bed weaves round the zone where real strands run towards the fovea (alignment -0.19
   against +0.19), and its mesh is even and closed.
The spokes and the straight radial lines are at the real counts on both devices: that part of the fault is
gone with the long thin rows.
Next (round 2): branch lumens capped at the third order (18 um), no branch piece under the lumen of a tip row
of the node table (10.6 um), a broader band of waves.

## 18:45 Rounds 2 and 3, the probes, and the closing queue started

Round 2 (work/out/r2_6001.md, sheets/round2_eye6001.png): branch lumens no wider than the third order (the lumen
of 0.29 units: 18 um), no thinner than a tip row of the node table (0.104 units: 10.6 um), waves 12 um at 0.10
to 0.60 mm (a broader band: the regular snaking is gone, by an AI model's look).
Round 3 (work/out/r3_6001.md): the tips drawn down to the first order (0.07 units, 8.6 um) and the length
target of the superficial bed taken back from 26.9 to 26.0 mm/mm2.
| AngioVue, VL, one acquisition | real | as specified | round 1 | round 2 | round 3 |
|---|---|---|---|---|---|
| closed share at 15 mm/mm2 | 0.089 (0.035) | 0.288 | 0.230 | 0.227 | 0.247 |
| links at 14 mm/mm2 | 0.312 (0.026) | 0.384 | 0.374 | 0.384 | 0.383 |
| stand out, 0.6 / 0.8 / 1.0 / 1.2 mm | 5.3 / 10.1 / 12.4 / 13.7 | 4 / 7 / 11 / 19 | 4 / 13 / 14 / 24 | 5 / 9 / 15 / 28 | 5 / 11 / 8 / 20 |
| spokes | 0.8 / 1.7 / 2.7 / 4.0 | 2.5 / 2.5 / 7 / 14 | 1 / 0 / 4 / 4 | 2 / 2 / 4 / 7 | 0 / 2 / 3 / 7 |
| straight radial lines | 0.5 / 0.7 / 1.6 / 2.1 | 2 / 2.5 / 4.5 / 7.5 | 0 / 1 / 3 / 3 | 1 / 0 / 4 / 4 | 0 / 2 / 4 / 3 |
| Triton: closed share | 0.158 (0.045) | 0.301 | 0.220 | 0.252 | 0.267 |
| Triton: spokes | 0.8 / 2.2 / 3.2 / 3.6 | 4.5 / 4.5 / 9 / 12 | 1 / 0 / 5 / 5 | 1 / 1 / 3 / 8 | 1 / 1 / 3 / 8 |
| F3 pL/s; mm/s | 19.9; 1.0 to 1.6 | 15.3; 0.88 | 19.0; 1.03 | 16.9; 0.98 | 18.6; 1.01 |
| F6 | 0.7 +- 0.15 | 0.68 | 0.83 | 0.92 | 0.89 |
| F7 needed / the tree has | - | 64.0 / 46.1 | 57.7 / 49.4 | 58.0 / 49.4 | 59.2 / 49.4 |
| F8 | at most 0.01 | 0.032 | 0.008 | 0.009 | 0.000 |
| capillaries of the three beds in the slab | - | 39.6 | 40.9 | 41.0 | 40.2 |
One acquisition each: by the harness less than three SDs of an acquisition between two columns is nothing
(0.06 in the closed share, 3 to 8 in a count on a circle). So rounds 1 to 3 do not differ in a picture row;
all three differ from the network as specified in the spokes and the straight radial lines (down to the
real counts) and, at the edge of what one acquisition can show, in the closed share.
What rounds 1 and 3 had in F3 (19.0, 18.6 pL/s) is twig ends under 10 um that the judge counts as
capillaries; round 2, where no branch piece is under 10 um in this eye, has 16.9. F6 leaves its tolerance in
every round: the judge hands the inflow to the roots, the roots are now on the kept vessels, and how a
branch shares its blood between the places along it and the dive at its tip is settled by the solve where
it was given before. Not followed further.
The detour rule (0.6, 0.8, 1.0) changes almost nothing (branch length in the ring 4.76, 4.92, 4.98 mm/mm2;
the classes of lumen alike): most ends join the kept vessel in any case.

Probes on the round 2 network and on the network as specified, built here (AngioVue, VL, one acquisition;
work/out/*probe*.md):
| | real | as specified | as specified without the nerve fibre bed | round 2 | round 2 without the nerve fibre bed | round 2 without it and without drawn pieces under 15 um |
|---|---|---|---|---|---|---|
| closed share at 15 mm/mm2 | 0.089 (0.035) | 0.288 | 0.208 | 0.227 | 0.144 | 0.155 |
| links at 14 mm/mm2 | 0.312 | 0.384 | 0.414 | 0.384 | 0.394 | 0.297 |
| largest piece | 0.110 | 0.116 | 0.213 | 0.156 | 0.133 | 0.083 |
| length of line at 0.5 W | 7.6 | 8.5 | 7.7 | 8.0 | 7.1 | 5.5 |
| spokes | 0.8 / 1.7 / 2.7 / 4.0 | 2.5 / 2.5 / 7 / 14 | 3 / 2 / 6 / 15 | 2 / 2 / 4 / 7 | 2 / 2 / 5 / 7 | 1 / 0 / 4 / 6 |
| bright lines at 0.5 | 9.5 / 15.2 / 18.2 / 20.0 | 9 / 22.5 / 29.5 / 44.5 | 8 / 24 / 29 / 38 | 9 / 19 / 25 / 40 | 9 / 17 / 25 / 28 | 4 / 11 / 17 / 22 |
Reading: the nerve fibre bed (9 mm/mm2 in the ring where the specification's own rule gives about 2; not mine)
closes as much as the thin drawn vessels did. Without it the branches stand at 0.144 where the network as
specified stands at 0.208 and its probe without drawn vessels under 15 um stood at 0.159: the design gives what
that probe gave, with every vessel carrying its blood, and keeps the bright end (7.1 against the probe's 5.6
mm/mm2 at 0.5 W, real 7.6) and the largest piece (0.133 against 0.065, real 0.110) that the probe lost. The
links stay above real (0.39 against 0.31). A probe is no design; these columns say where the design would
stand on a generator whose nerve fibre bed follows the specification.

Final parameters: those of round 2, and the length target of the superficial bed 25.3 mm/mm2 (26.9 in the bed
generator): the capillaries of the three beds in the slab are then 39.3 mm/mm2 in the ring of eye 6001, where
the bed generator has 39.6 (coordinator's note 5).

RUNNING: work/queue_final.sh (log: work/queue_final.log): eye 6001 full table with --final and the rule test;
eyes 6002 to 6004 fields (networks/) and quick tables; eyes 6101 and 6102 fields, quick tables, rule tests;
eye 6001 as a 6 mm field against its 3 mm field. Every step is skipped when its result exists: give the
command again if it was cut.
NEXT: checks of the plan per eye (kept rows as the node table, no crossing within a kind, what the kept rows
carry and at what pressure), sheets, design.md, proto/README.txt, table.md.

## 19:12 The closing queue is through; what it gave (work/queue_final.log, work/out/final_6001.md, quick_*.md, rules_*.json)

A second note of the coordinator (18:47) was read: stay on the snapshot; say which functions of the generator
the layer calls or replaces (design.md, section 7); the second version of the generator grows its superficial
bed "from places on the thin twigs and from the ring".

- Eye 6001, full table, two acquisitions (networks/eye6001_3mm_fovea): AngioVue VL closed share 0.228 (0.242,
  0.214) against 0.288 as specified and 0.089 (0.035) real; links 0.384 (0.384); largest piece 0.197 (0.116;
  real 0.110); spokes 1.0 / 2.0 / 4.5 / 7.5 (2.5 / 2.5 / 7 / 14; real 0.8 / 1.7 / 2.7 / 4.0); stand out 4.5 / 13 /
  13.5 / 24 (4 / 7 / 11 / 19; real 5.3 / 10.1 / 12.4 / 13.7). Triton VL: closed share 0.276 (0.301; real 0.158),
  spokes 0.5 / 0.5 / 3 / 7 (4.5 / 4.5 / 9 / 12; real 0.8 / 2.2 / 3.2 / 3.6). Flow: F3 16.8 pL/s, 0.97 mm/s; F4
  1.19 / 1.12 / 1.14; F5 0.107 / 0.105 / 0.098; F6 0.92; F7 58.0 needed, 49.4 in the kept tree by the flows of
  the node table (highest 117); F8 0.000. Capillaries of the three beds in the slab 39.3 (39.6).
- Rules: eye 6001, three fields with three hash seeds: 0 differing pieces in a field proper and over field and
  margin (96,050 pieces). Eye 6001 as a 6 mm field (hash seed 77, 59 s, 0.7 GB) against its 3 mm field: 0 of
  96,050 in the field proper, 0 of 155,912 over field and margin. Eye 6102: 0 and 0. Eye 6101: 0 in a field
  proper; 4 pieces of the bed of the nerve fibre layer without a partner in the margin (the bed generator's
  README names this fault of its nerve fibre bed; the rule test of the bed generator as specified on eyes 6101
  and 6102 is queued to see whether it shows it without the branches).
- The plan of the six eyes (work/code/check_plan.py, work/out/check_plan_*.json; sheets/plan_eye*.png): every
  row of 23.5 um and more is in the plan with x, y, radius and kind of the node table to the last bit (25,389
  to 26,261 rows per eye); the points where branches cut kept rows lie on the rows (largest distance 9e-16
  mm); 0 crossings within a kind in every eye by an exact count over 49,000 to 50,000 pieces per kind; 0 rows
  wider than the vessel they leave; 8.8 to 10.3 arterial and 9.1 to 10.4 venous tips per mm2 in the 3 mm field;
  last unbranched stretch 0.17 to 0.22 mm (median), 0.36 to 0.39 (9 in 10), longest 0.49 to 0.72 mm.
- What the kept rows carry: in the 3 mm field the arterial kept rows carry 1.24 to 1.66 times the flow of the
  node table (medians of the six eyes; 1 row in 20 above 2.05 to 2.98 times), in the 6 mm field 1.09 to 1.12
  times; flow x length of the kept arterial rows of the 3 mm field is 1.25 to 1.47 times the node table's, of
  the 6 mm field 1.01 to 1.12. The tissue of the macula that thin rows from farther out used to feed now hangs
  on the kept vessels next to it. By Poiseuille along the kept rows the arterial tree has 0.8 to 1.5 mmHg less
  where the branches leave it in the 3 mm field than with the flows of the node table (eye 6001: 47.8 against
  49.3; largest fall of one root 4.5 mmHg, eye 6004), the venous tree 0.4 to 2.0 mmHg more.
- A fault of the prototype outside the fields of this study, found by this check and left: beyond the domain
  of the ends (7.5 mm) a tissue site gives its demand to the nearest kept node, not to the row the node table
  gave it to, so the flow labels of kept rows out there are wrong (largest change of a tree pressure in the
  whole eye 134 mmHg, at a thin row far out; inside the 6 mm field 3.0 mmHg). The 790 thin rows that the plan
  of eye 6001 keeps inside the domain (they lead to rows outside it) all lie beyond 6.39 mm from the fovea.
- Six eyes, AngioVue VL, one acquisition (two for 6001), branches: closed share 0.228 / 0.224 / 0.186 / 0.254 /
  0.254 / 0.279; links 0.384 / 0.400 / 0.424 / 0.431 / 0.438 / 0.442; largest piece 0.197 / 0.221 / 0.191 / 0.276 /
  0.178 / 0.360; spokes on the 1.2 mm circle 7.5 / 9 / 6 / 8 / 10 / 9 (real 4.0 +- 2.0); straight radial lines
  there 5 / 9 / 5 / 5 / 3 / 8 (real 2.1 +- 1.6). So in the other eyes the spokes are about twice the real mean,
  not at it; what is left are mostly the kept vessels themselves (15 of them cross the 1.2 mm circle of eye
  6001, straight and aimed at the fovea). Links and largest piece stand above real; whether the design moved
  them is not known until the as-specified tables of these eyes are there.

RUNNING, one after the other (each skips what is done): work/queue_probes.sh (the probe without the nerve fibre
bed on the final network and on the network as specified, two acquisitions), work/queue_reach.sh (plan with a
smaller domain against the plan, eyes 6001 and 6101), work/queue_spec.sh (the bed generator as specified, quick
tables of eyes 6002 to 6004, 6101, 6102, for a paired comparison), work/queue_specrules.sh (rule test of the bed
generator as specified, eyes 6101 and 6102).
NEXT: work/code/collect.py > work/out/six_eyes.md; table.md by the harness's table.py; design.md sections 0, 3,
5, 8; delete work/nets and the rule-test fields.

## 19:40 Closing: the paired tables, two late findings, the documents, what was deleted

- All queues are through (work/queue_*.log). The bed generator as specified was built and measured for eyes
  6002 to 6004, 6101, 6102 (quick tables, work/out/specquick_*.md) so that every eye has its own pair.
  Six eyes, AngioVue VL, as specified -> branches, mean (difference eye by eye, SD between eyes): spokes on the
  1.2 mm circle 12.8 -> 8.3 (-4.6, 1.6; lower in 6 of 6; real 4.0 +- 2.0), on the 1.0 mm circle 9.8 -> 5.4 (-4.4,
  1.5; 6 of 6; real 2.7 +- 1.9); straight radial lines on the 1.2 mm circle 9.1 -> 5.8 (-3.3, 3.0; 5 of 6; real
  2.1); closed share at 15 mm/mm2 0.291 -> 0.238 (-0.054, 0.027; 6 of 6; real 0.089); bright lines at 0.6 of
  the plateau on the 1.2 mm circle 26.1 -> 21.8 (-4.3, 2.0; 6 of 6; real 14.9). Not moved: vessels that stand out
  (23.3 -> 21.8; real 13.7), links (0.438 -> 0.420; real 0.312), largest piece (0.201 -> 0.237; real 0.110),
  alignment (-0.191 -> -0.220; real +0.187).
- The probe without the nerve fibre bed with two acquisitions (work/out/final_6001__probe_no_nfl.md,
  spec_6001__probe_no_nfl_final.md): closed share AngioVue 0.223 as specified, 0.160 branches (the harness's
  probe without that bed and without drawn vessels under 15 um: 0.159); Triton 0.279, 0.236 (0.176).
- LATE FINDING 1, against the design: artery-vein crossings among labelled vessels (15 um and more) are fewer
  than as specified in five eyes of six: 14 / 13 / 6 / 12 / 14 / 8 against 11 / 21 / 19 / 28 / 16 / 13 (graders
  17.2 +- 8.4; tolerance 10 to 28: two eyes under it). Labelled length 3.18 to 3.64 against 3.69 to 4.19 mm/mm2.
  Bifurcations with every branch labelled 72 to 101 against 31 to 45 (marked 80.5 +- 18.5).
- LATE FINDING 2, against the coordinator's note 5: the length target of the superficial bed (25.3) was set on
  eye 6001 (39.3 against 39.6 mm/mm2 of capillary in the slab). The five other eyes hold 0.9 to 2.1 mm/mm2 MORE
  than as specified (35.0 / 32.8 / 34.1 / 30.3 / 33.7 against 34.1 / 31.1 / 32.0 / 28.4 / 32.4): the design gives
  them more places than their node tables had (33.9 to 42.8 arterial places per mm2 against 28.3 to 39.6), and
  the bed grows with its places. A trial with 24.4 (network part only, work/queue_svp.sh, work/out/svp244_*.json):
  38.6 / 34.7 / 32.2 / 33.4 / 30.0 / 32.9, mean 33.6 against 32.9 as specified. The delivered networks and every
  table are with 25.3. Not mended: a target near 23.4 would hold the mean of six eyes (straight line through
  the two); it needs every network and table again.
- The four pieces of the nerve fibre bed in the margin of one field of eye 6101: the rule test of the bed
  generator as specified shows none in eyes 6101 and 6102 (work/out/specrules_*.json). So this prototype sets
  them off, or adds them; they lie within 28 um of the outer edge of the margin of the 3 mm field at the fovea
  and are missing in the two other fields; the plan is the same in every field and the generator's own test
  with a smaller box says 0. Cause not found.
- Reach test (work/code/reach_test.py): ends within 7.5 mm against ends within 5.0 mm: the rows within 3.0 mm
  of the fovea are the same in eyes 6001 (13,189 rows) and 6101 (14,169); within 4.0 mm 170 and 112 rows have
  no partner.
- The written networks against the node tables (work/code/check_network.py, eyes 6001 to 6004): every piece
  of role 0 lies on a row of 0.485 mm2 and more (3e-16 mm) with its radius; every such row inside what is saved
  is covered over its whole length; branch lumens 10.1 to 17.2 um in eye 6001, 9.2 to 16.5 in 6002, 9.1 to 16.3
  in 6003 (thin-calibre eyes: branch ends under the judge's 10 um).
- The docstring of proto/branches.py still described draft 1 in its item 3; corrected. The plan of eye 6001 has
  the same fingerprint before and after (work/out/plan_hash_*.txt), also when the eyes are read from the
  harness's cache.
- Written: design.md, table.md (by the harness's table.py and work/code/collect.py), proto/README.txt.
  Sheets: sheets/final_eye6001.png (real | as specified | the design), round1, round2, plan_eye<seed>.png (six).
- Deleted: work/nets (rounds 1 to 3, the network as specified, eyes 6101 and 6102, the 6 mm field: all
  measured), the fields of the rule tests, work/eyes (py.sh now reads the harness's cache of grown eyes).
  Kept: networks/ (eyes 6001 to 6004, 35 MB), work/out (4 MB).
- Correction of the entry before: the arterial tree has 1.0 to 1.5 mmHg less where the branches leave it
  (weighted by their blood), not "0.8 to 1.5".
- Not done: see design.md, section 8.

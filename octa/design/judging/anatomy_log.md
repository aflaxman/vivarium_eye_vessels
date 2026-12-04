# Running log: measuring the three capillary designs (anatomy judge)

Times are UTC on 2026-12-03. Newest entries at the bottom. Each entry says what was asked of
the data (hypothesis or question), what was run, and what came out.

## 00:27 Start of this run (the run before was cut off by a restart of the machine)

State found:
- Code of the run before: `anatomy_code/` (netlib, paths, m1 ... m9, wiring, flowgraph, fovea,
  crossings, self-tests, a script `many.py` that repeats the macular measurements on eight eyes).
- Results of the run before: `anatomy_work/` m1, m24, m3, m57, m6, m8, m9 (.json), a snapshot of
  the designers' networks with md5 sums, networks of seven further eyes (4 x 4 mm at (0.5, 0),
  seeds 1 to 6 and 57) for every design, and a rebuild of the 3 mm field of seed 2001 with an
  unchanged copy of each prototype.
- `many.json` holds 4 of 24 eye-by-design rows (mesh: seeds 2001, 57, 1, 2); the restart came there.
- The task text says item 9 was missing; in fact `m9_overlap.py` and `m9.json` are there.

Checks made first:
- `snapshot.py check`: no network of a designer has changed since the snapshot (md5).
- The code files m1 and m57 (and paths, design_layers, many) were changed at 00:20, after m1.json
  (23:35) and m57.json (23:58) were written. So those two results are of older code and are
  redone, not kept.

Plan: (1) read all code and the verified research, (2) run the self-tests, (3) repeat one
measurement on one network and compare with the kept result, (4) review every definition against
the research tables and redo what is not sound, (5) finish the eight-eye run, (6) report.

## 00:28 to 00:36 Reading and first checks

Read: all code of the run before (about 4,500 lines), the two verified tables of targets
(plexuses_verified.md, depth_flow_verified.md), the three design.md files (growth's is there now),
the designers' claims as the run before had extracted them (`anatomy_work/designers_claims.txt`:
52 rows mesh, 74 units, 36 growth).

Experiment 1. Do the self-tests still pass? `selftest_lib.py`, `selftest_flow.py`: yes.
(honeycomb of known mesh: length per area 28.868 against 28.868; loop area 4157 against 4157 um2;
capsule raster area within 0.05 %; mixing along the flow exact on small graphs).

Experiment 2. Do the kept numbers stand when a measurement is repeated on one network?
New script `verify_kept.py` recomputes and compares number by number.
- m24 (fovea) on mesh, 3 mm, seed 2001: 273 of 273 numbers identical.
- m9 (overlap) on growth: 70 of 70 identical.
- m6 (free zone) on units, 3 mm, seed 57: 448 of 448 identical.
- m57 (wiring and flow) on mesh, 3 mm, seed 2001: 572 identical, 10 differ, all in the block
  "conservation at nodes" (the code was corrected after the kept file was written: tips of drawn
  vessels are no longer counted as nodes out of balance). So m57 is run again; so is m1, whose
  kept file lacks the part "by depth layer of the design" that the code now has.
Conclusion: m24, m3, m6, m8, m9 kept as results of the present code; m1 and m57 redone.

Things noticed while reading the kept results, to be followed up (hypotheses):
- H1. In the temporal-superior field the beds of 'growth' lie 50 to 70 um below the layer borders
  that its own layer model gives at 4.5 to 5.5 mm. Checked (`scratch/look_lowered.py`): the diagonal
  of that field runs along the temporal arcade (drawn vessels of 110 to 122 um in the patches) and
  the design lowers every bed under a wide vessel by what the vessel takes (node column
  `lowered`, up to 225 um). So the depth patches of the kept m3 on that diagonal are not a clean
  measure of the layer model for any design. To do: measure depth also away from wide vessels.
- H2. Drawn arteries and veins run through each other at crossings in 'mesh' (18 of 72) and
  'growth' (12 of 72), not in 'units' (kept m8). To confirm in space, not only in projection.
- H3. Capillary lengths about the fovea are far above the adaptive-optics numbers in every design
  when all beds are counted; which beds the instrument saw decides. Report by bed.
- H4. Seed 2001 and 57 are two eyes; several numbers (edge band, 300 to 400 um ring) swing with the
  size of the zone. The eight-eye run must be finished before a design is called nearest.

## 00:36 to 00:44 Redoing m1 and m57, new readings, first findings

Experiment 3. m1 again with the present code: all 3,348 kept numbers identical, 240 new (by depth
layer). So the kept m1 was sound; the new file replaces it.

Experiment 4 (definition check). What did Chan 2012 call a loop area? Opened the manuscript kept by
the research step (work_verify_plexuses/dl/uwa_chan2012): "the area circumscribed within visually
enclosed capillary loops", traced by hand on the z projection of all slices of one network, 6 to
9 loops per specimen; density is "percentage of the sample area occupied by capillary lumens".
Consequence: the loop of the source is the area inside the walls, not between centrelines, and
the network is a slab in depth, not a label. Added to m1: loops from wall to wall (model lumens
and 8.3 um) and loops of all vessels of a depth layer of the design's own layer model.
Self-test added (honeycomb, wall to wall: 3359.8 against 3359.4 um2).

Experiment 5 (H1). Added to m3: depth of each bed away from wide vessels, depth less the lowering
that 'growth' declares, and the maxima of the depth profile without labels (blurred to 6.3 um, the
instrument's axial resolution, maxima nearer than 9 um merged: the rule of Lavia 2020).
At 1 mm temporal, seed 2001: mesh 58.5 / 116.5 / 153.5, units 64.5 / 107.5 / 141.5,
growth 58.5 / 111.5 / 145.5 um (target 67 / 115 / 157).

Experiment 6. m57 again on five fields per design (3 mm x 2, 6 mm, temporal, disc). Findings:
- F1 (mesh). 27 to 35 % of the blood of the beds appears at nodes that no vessel feeds: 144 nodes
  in the 3 mm field of seed 2001 (16 per mm2), on vessels of role 'a1' inside the superficial,
  intermediate and deep meshes; a third of the blood of the deep bed appears in the deep bed
  itself. Confirmed with a second, independent reading of the designer's files with pandas
  (`scratch/mesh_sources.py`): net outflow 8,016 pL/s at 144 nodes, none with net inflow.
  The description of the network says "largest residual over inflow 1.9e-13".
- F2 (mesh). On 11 to 16 % of the length of the drawn veins blood runs away from the disc
  (`tree_flow_direction.py`); with the flows given to the drawn vessels the graph has closed
  circuits of flow. units and growth: right way on 99.5 to 100 %.
- F3 (growth, mesh). About 30 % of the tips of drawn vessels in a macular field have nothing
  attached (mesh 31 and 47 %, growth 29 and 30 %, units 2 and 0 %); a quarter to a third of the
  thin venous parts of the trees collect nothing.
- F4 (all). Flow at the nodes where the beds join the drawn vessels is out of balance by more
  than 1 % at 6 to 14 % of them (mesh, units) and at 44 to 59 % (growth).
- F5 (all). Speed in drawn arterioles of 20 to 40 um is 1.3 to 2.9 mm/s against 8.9 measured
  (one vessel); only mesh says so.
- F6 (units). Half of the junctions of its beds join four or more vessels (mesh 7 %, growth 16 to 24 %).
- F7 (growth). In eye 2001 the capillary-free zone beside arteries is almost absent by the density
  profile (reaches half of the plateau 5 um from the wall; mesh 35 to 70, units 40 um); its
  designer notes that this eye has the trait at -2 SD. To be checked on more eyes.

Next: the eight-eye run (`many.py`, 24 networks), then crossings in space, zone statistics of
many eyes with the designers' generators, the report.

## 00:44 to 00:58 The eight-eye run started; scripts written for what follows

Running: `many.py` (started 00:43:28; 24 networks at about 75 s each on a machine with a load of 9
to 10, so until about 01:14). It repeats m1 (1.0 and 0.64 mm windows at 2 mm nasal), m24 (zone
and densities about the fovea), the depth patch at 1 mm temporal and m57 (wiring, flow) on eyes
2001, 57 and 1 to 6 for each design. The cut-off file of the run before is kept as
`anatomy_work/many_cut_off_0021.json`.

Written meanwhile, queued to run one after the other when it ends (`queue_after_many.sh`):
- `m8b_node_tables.py`: crossings, bifurcations, circle counts and pathways on the node tables
  of the eight eyes (what all three designs inherit). Question: are the two delivered eyes
  typical for "25 arterioles and 20 venules across the 1.2 mm circle"?
- `m9b_overlap_57.py`: a second pair of overlapping fields (3 mm against 4 mm, eye 57), and
  whether the judge's rebuild of a delivered network equals it number for number.
- `cycles.py`: closed circuits of flow (F2), counted as strongly connected parts.
- `collisions.py` (H2 and more): lumens that run through each other in space: capillaries inside
  drawn lumens, drawn arteries against drawn veins, vessels below the inner retina.
- `zones_many.py`: zones of 300 eyes (mesh, units) and 60 eyes (growth) from the designers' own
  generators, measured by the judge. Question: do the zone statistics that the designers report
  for hundreds of eyes come out?
- `m6b_more_eyes.py` (F7): the capillary-free zone on three more eyes.
- `build_report.py`, `rep.py`, `join_report.py`: the table of the report from the result files.

Small checks made meanwhile (no heavy computing):
- Why blood appears inside the meshes of 'mesh' (F1): read its `build.py`. "Port nodes" are taken
  as one end of every piece of a vessel of role a1 or dive, so every node along such a vessel
  counts as a port, and the demand of a tissue site whose own arteriole has no port is injected
  at the nearest of these in projection, in whatever bed it lies. A slip of the prototype, not
  a choice of the design; but its consequence (a third of the flow enters without a vessel) is
  in every flow number of that design.
- Labels of kind against lumen, 3 mm fields: vessels labelled capillary of 10 um or more: mesh
  530 to 612 pieces (to 13.5 um), units 63 to 133, growth 5 to 64; vessels labelled artery or
  vein under 8 um: mesh 1,728 to 2,404 pieces, units 0 to 4,888, growth 142 to 202. So `kind`
  follows the role of a vessel, not its calibre, in all three; the judge uses calibre.
- Vessels with a flow of exactly zero in the 3 mm fields: mesh 31 to 34, units 27 to 30,
  growth 11 (eye 2001) and 0 (eye 57). 'growth' reports none.
- ROSE-O junction labels (numbers only, measured by the run before, kept): 80.5 ± 18.7
  bifurcations and 17.2 ± 8.5 crossings per image; the label is 28 to 59 um wide at the marks
  (5th to 90th percentile); at three crossings in four both vessels are drawn 3 pixels wide or
  more. So a crossing that a grader marks is between two vessels of about 15 um of lumen or more.

## 00:58 to 01:10 The eight-eye run finished; a first report written before it did

- 01:00. A first `anatomy.md` and `anatomy.json` were written from what was there (two eyes for
  'growth'), marked preliminary, so that a report existed if the machine restarted again.
- 01:09:42. `many.py` finished: 24 networks, 36 to 84 s each. `many.json` holds every number
  per eye, the table of the report takes mean and SD over the eight eyes from it.
- Result (H4): the eight eyes change several verdicts of the two delivered eyes. Examples:
  length per area at 2 mm nasal of 'growth' is 22.9 / 25.8 / 24.3 / 21.0 (eye 2001 alone:
  21.2 / 22.5 / 20.5 / 18.3, a sparse eye as its designer says); 'mesh' injects 35 ± 3 % of the
  blood of its beds at nodes without a vessel (F1 holds in every eye); 'growth' has one blind
  end (eye 3) and one island of 0.69 mm (eye 5) in the further eyes it delivered.

## 01:10 to 01:31 The queued measurements

All ran one after the other (`queue.log`, `queue2.log`).
- `m8b` (node tables of 8 eyes, 3 x 3 mm at the fovea): 80 ± 8 crossings of an artery and a vein,
  24 ± 5 between two vessels of 15 um or more; 99 ± 7 bifurcations; 25.4 ± 3.3 arterioles and
  22.9 ± 3.4 venules across the 1.2 mm circle, of which 9.8 ± 1.2 and 8.9 ± 1.4 are of 20 um or
  more. So the surplus over the 9 pairs of histology is all in twigs under 20 um.
- `m9b`: eye 57, 3 mm against 4 mm: mesh 84,963 of 84,963 pieces the same, units 81,180 of 81,195,
  growth 51,844 of 51,844; flows as in the first pair. The judge's rebuilds of the delivered 3 mm
  network of eye 2001 equal it number for number in all three designs.
- `cycles`: two closed circuits of flow per 3 mm field in 'mesh' when the drawn vessels are taken
  in; none in the others (F2 holds, but it is small: 1.06 mm of vessel).
- `collisions` (H2 confirmed in space): drawn arteries and veins run through each other at 26 of 76,
  104 of 228, 13 of 27, 36 of 125 crossing pairs in 'mesh'; 16 of 76, 33 of 228, 0 of 27, 45 of
  125 in 'growth'; 0, 0, 0 and 1 in 'units'. New: capillaries inside the lumens of wide drawn
  vessels in all three (6 mm field: 34, 29 and 56 mm). A first run counted the nerve head in
  "below the inner retina" (25 % of the drawn length of 'mesh' in the disc field); the layers
  end at the disc margin, so the nerve head was left out and the measure run again (0.9 %).
- `zones_many`: mesh 300 eyes (designed outline) area 0.280 ± 0.097; units 300 eyes (ring)
  0.271 ± 0.108; growth 60 eyes (plexus) 0.282 ± 0.100 mm2: the designers' many-eye claims come
  out. The designed outline of 'mesh' has its long axes nearer the horizontal than measured
  (IQR 32 deg against 48).
- `m6b` (F7 revised): on five eyes the mean distance from an artery wall to the nearest
  capillary in 'growth' is 48 to 51 um, as its designer says; what is wrong is that the zone is
  not empty (32 to 63 % of the plateau density within 20 um of the wall). The first reading
  ("almost absent") was of the density profile of one eye and was too strong.
- `bare_twigs` (F3 made exact): the first number counted end nodes; a vessel can hang on a twig
  before its end. By whole end twigs: venous twigs with nothing on them 15 to 38 % (mesh), 29 to
  40 % (growth), 0 to 1 % (units); arterial 7 to 9 %, 0 to 1 %, 0 %.
- `speed_ratio_by_label`: speed in the deep bed over the two beds above, counted three more
  ways, because 'growth' reports 0.81 and the judge found 0.96: 1.00, 1.03, 1.01 for 'growth';
  0.95, 0.92, 0.89 for 'mesh'; 0.87, 0.89, 0.88 for 'units'. The claim does not come out.

## 01:31 to 01:40 The report

`build_report.py` makes the table (115 rows) from the result files; the prose is in
`anatomy_code/report_text/`; `join_report.py` writes `anatomy.md` and `anatomy.json`.
Self-tests and the snapshot check were run again at the end: both pass, no file of a designer
has changed since the snapshot.

What was not done, and why:
- 'mesh' measured its zone on 208 grown eyes; growing them was beyond this run (about 6 s of
  growth and 60 s of building per eye on this machine). Its designed outline was checked instead.
- Nothing was rendered: how the slabs look is another judge's question.
- The free zone was measured on five eyes, not eight (5 minutes per three networks).

# Round 3, anatomy judge A: running log

Times are UTC (date -u), 3 December 2026. Folder: octa/round3/judging/anatomy_a/.

## 15:14 start

- Read the four notes of the coordinator in octa/round3/ (13:11, 13:45, 14:21, 15:04). What they change for
  this judging: the rule T6+T3@20 is withdrawn (15:04), so the switch `drawn_rule` of the prototype is judged only
  as "off by default"; the nerve fibre bed is to be reported apart (13:45); the removal of vessels on no way must
  be shown not to hang on the box (task text).
- Read the round 2 report in full (section 0, the table, section 3, the faults per design, sections 5 to 7) and
  the README of its code.
- Load at the start 4.2 (three heavy jobs of other colleagues). Nothing of mine is started while the load of the
  other jobs is 4 or more: `code/env.sh` (`waitload`) holds every build and every measurement back; waits of more
  than a minute are written to `work/waitload.log`.

## 15:16 set-up

- `code/`: the round 2 judge's code copied file by file (42 files, md5 in `work/md5_round2_code.txt`). Changed in
  the copy so far, none of it a definition of a measure: `env.sh` (J is this folder; `waitload`), `run1.sh` and
  `build.sh` (wait for the load, mark the end of a process), `manifest.py` (the folder of "combined").
- `build/combined/proto`: a copy of `round3/combined/proto` as it stood at 15:16 (the builder's last change to a
  file of the design: beds.py 14:39; README.txt 14:41). Its cache of grown eyes is `build/cache_shared` in this
  folder: every eye is grown again by this judge with the pinned engine, not taken from the builder's cache.
- `work/md5_delivered_combined_before.txt`: checksums of the builder's networks, prototype, design.md and
  measured.json before anything of mine ran.

## 15:18 the rule tests started (`code/q3_rules.sh` -> `work/q3_rules.out`)

- Hypothesis to test: the prototype is the same tissue in every field (A1), although its removal of vessels on no
  way reads the whole built graph (A4, C3 in the coordinator's words). Test: for ten eyes (6001 to 6008, 6101,
  6102) build 3 mm at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea, 3 mm about (0.137, -0.291), each in a
  fresh process under another PYTHONHASHSEED, and compare piece by piece with the round 2 judge's
  `same_tissue.py` (unchanged): concentric, shifted, odd; field proper and what is saved.
- 15:18:45 / 15:18:58: eye 6001 at 3 mm built twice (hash seeds 0 and 4242): the same md5 of node table, segment
  table and layer file, and the same as the delivered files; the 6 mm field of eye 6001 (hash seed 225) is byte for
  byte the delivered one too. 11.9 and 12.4 s, 442 MB; 6 mm 26.0 s, 658 MB.
- A mistake of mine at 15:20: I started the measuring queue beside the rule queue; both go through one lock, so
  one process ran at a time, but a measurement of a minute held every build back. Stopped the measuring queue at
  15:21 (the parts of eye 6001 that were measured stay in `work/m/combined/6001_fovea3.json`); it runs after
  the rule tests (`code/q3_chain.sh`).
- 15:20 to 15:28, eyes 6001 to 6006: 0 pieces without the same piece, 0 other lumens, 0 other labels, both ways,
  in all six comparisons of each eye (nerve fibre bed included).

## 15:22 read the builder's design.md and log.md in full, and the code that is new against sprouts

- `diff` of `proto/` against `round2/sprouts/proto`: field.py (290 lines), beds.py (68), bedgrow.py (38),
  assemble.py (25), sprout.py (19), hashing.py (1), make_networks.py; wire.py is new; layers.py, plan.py,
  tissue.py, grow.py unchanged.
- Generators with state (grep for np.random, default_rng, RandomState, random, shuffle, permutation): only
  units' `layers.py` (traits; seeded with eye and stream), `plan.py` (one number per tissue site; eye and
  stream) and `tissue.py` (points per tile and waves; eye, stream and tile), as in every round 2 design;
  `hashing.py` uses `np.random.SeedSequence` only to turn the seed into a key. Nothing new draws from a
  generator. No `hash()` of Python and no `id()` in the files of the design.
- Order: `wire.prune_dead` works on sets (biconnected part); `wire.tie_bare_tips` takes the nearest node, then
  the smaller coordinates; the steep capillaries between the two planes of the intermediate bed are mutual
  nearest neighbours named by a hash of their 1 um cell. I found no rule that takes things in turn and lets the
  later ones depend on the earlier (lobules' fault). What decides is the test above.
- What `prune_dead` is, read from the code: (1) the bed of the nerve fibre layer is part of the graph and is
  never taken out; (2) blind ends go, repeatedly; (3) of the vessels between junctions those stay that lie in
  the biconnected part of the tie between one source (all drawn arterial nodes that a vessel hangs on) and one
  sink (all such venous nodes). An end at the edge of the built box is a blind end like any other (it is not
  "open to both" as in the judge's count), so the rule is strict at the edge of the box, and what it decides
  near that edge is not what a larger box would decide. The prototype's own check cuts the built graph 0.3 mm
  smaller and runs the rule again; it does not grow the beds again in the smaller box. So the check is weaker
  than a comparison of two builds; the comparisons of this judge are builds.
- A leftover that must not go into the package: `proto/rose_sheet.py` (round 1's, came with the copy of
  sprouts, unchanged, called by nothing) reads the TEST folder of ROSE-1. It was not run in round 3 (nothing new
  under octa/restricted/_sheets/ since 09:33). `proto/compare.py` reads AROMA_test (AROMA is in no test).

## 15:23 a new measure of mine: `code/r3third.py` (the third dimension), with `code/selftest_r3.py`

- Why: requirement B2 lets capillaries of one bed cross in projection at different depths inside the
  thickness that the layer model gives the bed, if their lumens do not overlap. Round 2's count ("at one
  depth": distance of the centres in depth at the crossing point less the two radii below 0) is kept and
  checked against (`check_against_round2`: 43 = 43 in eye 6001, the nerve fibre bed included). Added: the gap
  for every crossing, the same gap in space (the least distance of the two pieces: a steep vessel passes
  nearer than the difference of depths at the crossing point says), and whether the bed lies inside the
  limits of section 2.2 of the specification, read from the layer file of the network.
- Self-test (three crossings with known gaps, one of them a vessel that climbs at 60 degrees: 10 um in depth,
  2 um in space; inclination): passes. A first version of the test had the steep vessel run along the level
  one instead of across it (my mistake in the test, not in the measure); corrected.
- First result, eye 6001 (3 mm): the two planes of the intermediate bed cross en face 104 times per mm2 (938
  per field); 1 with lumens overlapping in depth (round 2's rule), 3 in space; 7 more with walls nearer than
  2 um in space. Superficial bed: 2 crossings en face, none at one depth by round 2's rule, 1 with lumens
  overlapping in space (a piece that dips steeply).
- First result on the thickness: at 1.5 mm and more from the fovea 24.5 % of the length of the intermediate
  bed has its centre outside the limits of the layer model (z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl, 28.8 um
  there) and 44.5 % has its lumen reaching outside, by up to 15 um above and 17 um below. The code
  (`field.depth_icp_plane`) puts the planes at the clipped sheet of units -+ (6.5 + 8 x noise) um and does not
  hold them inside the limits. To be measured on every eye and in the window at 2 mm nasal before it is said.

## 15:27 self-tests of the round 2 code in my copy

- `selftest_r2.py`: ok (honeycomb, ladder, square lattice, rectangles, directions, wiring, fans, local order).
  `selftest_flow.py`: ok.

## 15:34 the rule tests of the ten eyes are done (`work/q3_rules.out`, `work/rules/`)

- Same bytes: the eight delivered 3 mm fields and the delivered 6 mm field came out of my copy of the prototype
  byte for byte (node table, segment table, layer file), each in a fresh process under another PYTHONHASHSEED
  (0, 86 to 92, 4242, 225). So what I measure is what the prototype makes.
- Same tissue: 60 comparisons (ten eyes x concentric, shifted, odd x field proper, what is saved): in every one 0
  pieces without the same piece, 0 other lumens, 0 other labels, both ways, the nerve fibre bed included.
  The builder had the concentric comparison for one eye and the odd one for three; here all ten have all
  three.
- Cost so far: 3 mm 9.5 to 13.0 s (median 10.8), 0.36 to 0.45 GB; 4 mm 12.7 to 15.0 s, 0.45 to 0.50 GB; 6 mm
  21.6 to 26.0 s, 0.57 to 0.66 GB (load 4.0 to 4.5 from the other jobs).
- The record of the removal in the description of each field (19 fields so far): it takes 1.9 to 3.8 % of the
  length that is not drawn out of the built box (the specification's H3 allows 0.5 % for small parts and parts
  without a way together); the prototype's own check against a box 0.3 mm smaller finds 0 pieces in every
  field. Tips of drawn vessels: none bare in what the files hold (checked on three networks with a count of my
  own: tree tips without a vessel, more than 25 um inside the saved edge: 0); the record's "tips left bare"
  (0 to 6 per field) are in the halo.
- Started behind it: `q3_chain.sh` (reach, small fields, the measurements, flow of 6001 and 6006, the third
  dimension) and `q3_rules_more.sh` for the eyes 6103, 6104, 6201, 6202.

## 15:39 reach, first results (`work/q3_reach.out`; halo 0.6 mm against the default 1.0 mm, what is saved)

- Hypothesis of the builder: "with a halo of 0.6 mm the pieces of the grown beds change in eye 6201 only".
  Not so in a larger sample: pieces of the grown beds change in eyes 6003 (19 deep, 5 between beds; farthest
  0.17 mm inside the saved edge), 6007 (39 deep; 0.06 mm) and 6008 (6); lumens change in 6001 (15), 6002 (1),
  6003 (26), 6004 (5), 6005 (3), 6007 (24), 6008 (5). The nerve fibre bed: 12 pieces in 6003, 14 in 6101 (to
  0.33 mm inside: 0.93 mm, the builder's number). The field proper is unchanged in every eye so far.
- To see how far the tail goes I wrote `code/r3reach_depth.py` (every changed piece with its distance from the
  edge of the BUILT box of the smaller build) and `code/q3_reach0.sh`: the twelve eyes built with no tissue
  beyond what is saved. What changes there farther than 1.0 mm from the edge is what a default build gets
  wrong inside what it saves.
- Eyes 6103, 6104, 6201 (first built by this judge): concentric, shifted and odd comparisons all 0.

## 15:42 the same tissue: fourteen eyes, and small fields (`work/q3_rules_more.out`, `work/q3_box.out`)

- Eyes 6103, 6104, 6201, 6202 added (6201 and 6202 are the builder's extra eyes; first built here by me):
  concentric, shifted and odd, field proper and what is saved: 0 in all. With the ten before: 84 comparisons
  on fourteen eyes, none with a piece, a lumen or a label that differs.
- Hypothesis: if the removal hangs on the box, fields whose built boxes end at other places will show it.
  Test: nine fields of 1 mm (centres (-0.937, 0.041, 0.913) x (-0.889, 0.067, 0.951); built box 3.8 mm) over
  the 3 mm field of eyes 6001, 6102 (smallest zone) and 6104 (largest zone), each against the 3 mm field over
  what both save. Result: 27 fields, 0 pieces, 0 lumens, 0 labels differ, field proper and margin. 5 to 6 s
  and 0.28 GB per field of 1 mm.

## 15:47 reach (`work/q3_reach.out`, `work/q3_reach0.out`, `work/reach/`, `work/prune_reach.json`)

- Halo 0.6 mm, thirteen eyes: the field proper is unchanged in all thirteen. In what is saved the grown beds
  change pieces in 5 eyes (6003: 24 / 44 pieces both ways; 6007: 39 / 77; 6008: 0 / 6; 6102: 21 / 0; 6201:
  12 / 9), lumens in 9 eyes (1 to 26 lumens, by up to 1.5 um), one label in 6104; the farthest change of a
  grown bed lies 0.198 mm inside the saved edge (eye 6001, lumens of the deep bed): the rules reach at least
  0.80 mm. The nerve fibre bed changes in 6003, 6007, 6101, 6103, 6201, farthest 0.327 mm inside (6101):
  0.93 mm. The builder's numbers (0.80 and 0.93 mm) reproduce; his "pieces change in eye 6201 only" does not
  (he had three eyes).
- Halo 0.3 mm, five eyes: the field proper is unchanged in 6001, 6101, 6102, 6104 and CHANGED in 6201 (17
  pieces, nerve fibre bed, up to 0.54 mm inside the saved edge: 0.84 mm); grown beds to 0.31 mm inside (0.61 mm).
- Halo 0 (twelve eyes, `r3reach_depth.py`): changes of the grown beds by distance from the edge of the built
  box, all eyes together, pieces without a partner in steps of 0.1 mm: 67,345 / 34,807 / 15,550 / 5,925 / 1,626 /
  258 / 32 / 0 beyond 0.7 mm (farthest 0.69 mm); lumens to 0.67 mm; labels to 0.45 mm; nerve fibre bed 9,675 /
  4,510 / 1,720 / 626 / 266 / 100 / 55 / 25, farthest 0.78 mm. No drawn piece changes.
- So the farthest change seen in 30 builds with less tissue is 0.80 mm (grown beds) and 0.93 mm (nerve fibre
  bed) from the edge of a built box; 1.0 mm is built. The longest reaches are at the nasal edge of the field
  (towards the nerve head), where the nerve fibre bed is.
- The removal by its own check, on the default build of twelve eyes, with the cut at 0.7 / 0.6 / 0.5 / 0.4 / 0.3 /
  0.2 / 0.1 / 0.05 mm outside the saved edge (`r3prune_reach.py`; pieces of what is saved decided otherwise): 0 in
  all eyes at 0.7 and 0.6 mm; at 0.5 mm 10 pieces in eye 6102; at 0.4 mm in three eyes (26, 10, 10); at 0.3 mm
  in six (4 to 55); at 0.2 mm in all (18 to 147); at 0.1 mm 287 to 619; at 0.05 mm 1,251 to 1,696. The removal
  alone reaches 0.5 to 0.6 mm in the worst of twelve eyes; the widest part it takes out of what is saved is
  0.18 to 0.56 mm across (the builder: "at most 0.2 to 0.4 mm").
- Started `q3_far.sh`: two fields away from the fovea (towards the nerve head; the specification's temporal
  field) in eyes 6001 and 6101, 3 mm inside 4 mm with another centre.

## 15:59 the eight 3 mm fields are measured (`work/queue_measures.out`); first reading (`code/r3extra.py`)

- `collect.py` (unchanged) on the round 2 judge's stored measurements of units, lobules, sprouts and fitted
  (linked read-only into `work/m/`) gives every one of their 340 cells as the round 2 table has it: the
  columns of the three designs in my table are the round 2 report's.
- The builder's numbers for B1 and B2 reproduce: superficial bed in its largest part 0.956 +- 0.019 (by eye
  0.988, 0.964, 0.955, 0.964, 0.949, 0.955, 0.952, 0.921: two eyes under 0.95); same-bed crossings at one depth
  1, 13, 0, 2, 4, 7, 3, 5 per field. No vessel on no way, no blind end, no bare tip, no island, no one-sided
  part in the eight eyes.
- NEW, from the judge's table of pairs (`wiring.crossings_without_a_junction.pairs`), which round 2's rows do
  not show: two capillaries of DIFFERENT beds that cross with their lumens through each other: 14.5 +- 7.2
  per field in combined (3 to 23), against 0.9 +- 1.4 in sprouts, 5.3 in lobules, 3.5 in fitted. Where
  (r3third, eye 6002): superficial against intermediate 9, all nearer than 0.5 mm to the foveal centre;
  intermediate against deep 12, 9 of them nearer than 0.75 mm. Cause as far as I read it: the two planes
  stand 6.5 to 14.5 um to either side of units' sheet of the intermediate bed, and near the fovea the
  specification lets the three beds converge on one sheet (2.2: "one"), so the upper plane comes to the
  superficial sheet and the lower one to the deep bed. A capillary of a bed against a vessel between beds: 88 +- 21
  per field (sprouts 64, lobules 91, fitted 129).
- `r3third.py` extended by these crossings and by the share of the intermediate bed beyond two slab borders;
  self-test still passes.
- Away from the fovea, eye 6001 (`work/q3_far.out`): the field towards the nerve head, 3 mm about (2.4, 0.3)
  in 4 mm about (2.7, 0): 0 pieces of the smaller field without a partner, 1 piece of the larger (nerve fibre
  bed, 5 um inside the saved edge); the temporal field (-4.24, 4.24): 0 both ways.

## 16:08 all measurements of the manifest are in (`work/queue_measures.out`), flow, the third dimension

- Measured with `measure_net.py` (unchanged): the eight delivered 3 mm fields (all nine parts), the eight 4 mm
  fields (nasal, strands), the delivered 6 mm field (basic, nasal, free), the unseen eyes 6101 to 6104 (basic,
  strands, zone, wiring). `collect.py` (unchanged) -> `work/table.json`, `work/table.md` with five columns.
- Unseen eyes (declared zones 0.236, 0.070, 0.354, 0.440 mm2): zone of the graph over declared 1.008, 1.018,
  1.006, 1.005; deepest vessel inside 0.4, 0.9, 1.9, 0.7 um; ring one closed chain in 4 of 4; no vessel on no
  way, no blind end, no bare tip, no island; same-bed crossings at one depth 7, 8, 6, 9; superficial bed in its
  largest part 0.929, 0.942, 0.937, 0.933: all four under 0.95 (the eight eyes it was set on: 0.956, two under).
- A number of the builder that the judge's row does not give: design.md, B4, "first 200 um over plateau
  0.70 +- 0.07" against the target 0.78 +- 0.08. The target is for beds 1 and 2 together (specification B2, the
  judge's row), and there the eight eyes have 0.88 +- 0.08 (0.76 to 0.98): outside by 0.02, on the full side.
  0.70 is the judge's other key, all beds together (0.702).
- Behind the ring by the judge's bands (cos^2 to the radius at 10-30 / 30-60 / 60-100 / 100-150 um): 0.65 / 0.52 /
  0.43 / 0.42. The first 60 um are spokes on the ring (lobules had 0.57 / 0.66; sprouts 0.32 / 0.36), 10.4 vessels
  per mm of ring leave it. The builder's B7 "meets" rests on his own code, which draws the ring's stroke into
  the first band; not repeated by me (no tracing was opened by this judge).
- Flow (`flow_solve.py`, unchanged; `code/r3flow_summary.py`): eyes 6001 and 6006 first, then the other six.
  Eight eyes: speed within 0.75 mm 0.85 +- 0.26 mm/s (0.46 to 1.28), 15.9 +- 4.5 pL/s; SD over mean 1.34 / 1.15 /
  1.07; below a tenth of the mean 12.9 / 10.9 / 9.8 % of the length; deep over upper 0.64; venous roots that give
  blood 3.9 %; pressure needed 67.5 +- 16 mmHg (38 to 94) beside 46.8 of the tree, highest root 108 to 840. The
  builder's flow numbers reproduce to the digit (he used the same code).
- By the solve, eye 6001: four vessels in the field proper carry no blood, 4.3 mm; all four are capillaries of
  the nerve fibre bed, 0.9 to 1.3 mm long, that run out of what is saved (the solve lets nothing through a cut);
  eye 6006: none (`code/r3still.py`). No vessel of a grown bed is without flow.
- C3 (`q3_flowtrue.sh`): eyes 6001 and 6006 built with flow=True against the build without: 0 pieces, 0 lumens,
  0 labels differ, field proper and margin; the arrays of radius and of the two ends are identical; every piece
  carries a flow (103 and 21 pieces with flow 0); 2 s more.
- The third dimension (`r3third.py` on 20 networks of combined and the eight delivered 3 mm fields of sprouts,
  lobules and fitted, read where they lie; `r3third_summary.py` -> `work/third3.json`). Its count of same-bed
  crossings at one depth equals round 2's function in every one of the 44 networks. Combined: the two planes of
  the intermediate bed cross en face 76.8 +- 24.5 times per mm2; lumens overlap at 1.4 of them per field in
  depth (round 2's rule), 2.1 in space, and 8.1 more have walls nearer than 2 um in space; gap between the
  walls in depth: 5 % point 6.9 um, median 14.1 um. The bed against the thickness of the layer model (2 mm
  nasal, eight eyes): 22 % of its length with the centre outside (15 to 30 %), 40 % with the lumen reaching
  outside, by up to 14.5 um above and 15.8 um below; 23 % above z_ipl_inl - 9 um and 13 % below z_ipl_inl +
  15.6 um (sprouts 1.5 % and 0). Capillaries of two beds with lumens through each other, per field:
  superficial against intermediate 3.9 (sprouts 0.9), intermediate against deep 10.6 (0 in sprouts, 0.1 in
  lobules, 0 in fitted), a capillary of the intermediate bed against a vessel between beds 46.8 (sprouts 28.5).
- The intermediate bed plane by plane (`r3planes.py`, eight 4 mm fields, window at 2 mm nasal): both together
  0.62 of the window in closed loops (round 2's number, 0.23 to 0.94 by eye); the part above the local middle
  alone 0.012, the part below 0.006 (1 to 10 loops per mm2 each). The loops that the raster sees are closed
  by vessels that pass over each other.
- What the removal takes out of what is saved (my count on twelve 3 mm fields): 1.07 % of the length not drawn
  (0.53 to 1.63 %); of the built box 1.9 to 4.2 % (the halo holds the parts that the box itself cut off); in
  the temporal field 4.2 to 7.1 %. Widest part taken out that touches what is saved: 0.18 to 0.63 mm in 32
  default fields.
- Vessels that leave drawn arteries (judge's strands part, ring): 97.5 % leave arteries under 15 um (sprouts
  95.6 %, lobules 95.2 %, fitted 100 %); 1.6 per mm2 leave arteries of 15 um and more (sprouts 2.6).
- Cost, default builds: 3 mm at the fovea 9.5 to 12.4 s (median 10.2), 0.35 to 0.43 GB (15 fields); 4 mm 12.6
  to 15.0 s, to 0.49 GB; 6 mm 19.4 to 26.0 s, 0.56 to 0.64 GB (14 fields); 1 mm 4.3 to 7.2 s.

## 16:20 a correction of the entry of 15:47

- The removal by its own check: at a cut 0.3 mm outside the saved edge a piece of what is saved is decided
  otherwise in SEVEN of twelve eyes (6001, 6006, 6007, 6101, 6102, 6103, 6104), not six as I wrote.
- Looked for new notes of the coordinator at 16:17: none after 15:04.

## 16:26 the report

- `code/r3table.py` -> `work/table3.json`, `work/table3.md`: the 85 rows of round 2 with a column for combined and
  my reading of each row for combined (inside the target / near / outside / no target; no count of them is
  made), and 14 rows of round 3 (section G). `code/r3report.py` -> `report.md`, `report.json`,
  `work/structured_output.json` (49 rows with short names for the workflow; the same cells).
- Faults ordered by me: first what is new and changes pictures of some eyes (the intermediate bed in sparse
  eyes; its planes outside the layer limits and through other beds), then flow (left from round 2), then the
  removal and the reach (risks that have not shown), then the rest.
- A sentence of mine corrected while writing: I had put the bare band behind the ring down as a fault of this
  prototype ("the ring itself is 57 % of the 45 um band"); the same count on the round 2 designs gives 58 to
  66 %, so that is common to all and is said so.
- Checked at the end: the builder's files are unchanged (65 checksums before and after); of the round 2
  judge's code five files differ in my copy (env.sh, run1.sh, build.sh, manifest.py, build_one.py), none a
  measure; no step of any queue failed; one wait for the load (80 s at 16:06).
- Deleted, by name, what I built: the tables of 81 files of networks (265 MB; records, checksums and
  descriptions stay) and my cache of 14 grown eyes (153 MB). The folder holds 26 MB.
- Not done: no tracing or picture was opened (B7 against tracings, the bright centres of B9, evenness, the
  probe); the variant with longer strands was not measured; fields away from the fovea were tested for the
  rules only.

## 16:31 delivered

- `report.md` (96 thousand characters), `report.json`, `work/structured_output.json` (48 rows of the table with
  short names; the full table of 106 rows is in the report). Looked for notes of the coordinator once more at
  16:29: none after 15:04. The folder holds 26 MB.

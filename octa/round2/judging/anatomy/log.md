# Log of the anatomy judge of round 2

Times are UTC, 3 December. Every hypothesis, what was run, what came out. Code in `code/`, numbers in
`work/`, networks the judge built himself in `nets/<design>/` (with `NAME.build.json`), unchanged
copies of the prototypes in `build/<design>/proto`.

## 09:19 Start
- Delivered: `round2/lobules` (design.md 08:18), `round2/sprouts` (design.md 08:06). `round2/fitted`
  has networks and a prototype by now but no design.md: not judged here; the code takes any design
  that is a folder with `networks/` and `proto/`.
- md5 of every delivered file of proto/ and networks/ taken first (`work/md5_delivered_*.txt`), to be
  taken again at the end: the networks are read in place, not copied (disk).
- Copies of the three prototypes (`build/lobules/proto`, `build/sprouts/proto`, `build/units/proto` from
  `design/units/proto`): identical by md5 to the delivered files. The copies share one cache of grown
  eyes (`build/cache_shared`; `grow.py` is the same file in all three). The designers' folders are not
  written to.
- All processes of this judge go through `code/run1.sh` or `code/build.sh`, which hold one lock: one
  process at a time. Engine: the pinned copy (`wt/engine_pin/src`, commit c632059).

## 09:21 to 09:35 Builds with the copies of the prototypes (`code/build.sh`, `code/queue_builds.sh`)
- One process per field, `PYTHONHASHSEED=0` (one field again with 4242). Per design: the 3 mm field of eye
  6001 twice, 4 mm fields at (0.5, 0) of the eight eyes (window at 2 mm nasal), 3 mm fields of the unseen
  eyes 6101 to 6104, 6 mm fields of 6101 and 6001; for units also the 3 mm fields of 6002 to 6008 (its
  folder holds no network of these eyes). Units with margin 0.6 as its own `make_networks.py`, the others
  with their default 0.4. All exit 0. Records: `nets/<design>/<name>.build.json`.
- Result: the copies rebuild the delivered networks of eye 6001 (3 mm and 6 mm) byte for byte: md5 of node
  table, segment table and layer file equal for lobules and for sprouts; the description differs only in
  times. The same under PYTHONHASHSEED 4242. Units: equal under both hash seeds.

## 09:36 Round 1's library and the new measures
- Copied from round 1 (`design/judging/anatomy_code`): netlib.py (reader now takes a prefix), fovea.py,
  crossings.py, flowgraph.py, wiring.py, synthetic.py; m6_free_zone.py became r2free.py (same definitions,
  raw rings kept for pooling over eyes).
- New: r2graph.py (vessels between junctions, their course, junction angles, through vessels), r2fields.py
  (densities, loops and their shapes with a padded raster, directions, local order), r2zone.py (zone, ring),
  r2deep.py (collecting venules, lobules, inlets, the intermediate bed against the deep one), r2wiring.py
  (blind ends, islands, vessels on no way from an artery to a vein by biconnected parts, crossings without a
  junction), measure_net.py (driver, resumable by part), flow_solve.py, same_tissue.py.
- `selftest_r2.py`: honeycomb (strands of 40 um, junctions of 120 degrees, no through vessel), ladder (T
  junctions 180 / 90 degrees, rails are through vessels of 1000 um), square lattice (junctions of four, loops
  2500 um2 between centrelines and 1849 wall to wall, expected 1884), rectangles (length over width 2.50),
  spokes and circles (cos^2 to the radius 1 and 0), rungs between an artery and a vein, a wiring case with one
  dead branch, one loop on a node, one island, two crossings without a node (one at one depth), fans on
  collecting venules: all pass. First runs found three mistakes of the tests themselves (a mask that cut the
  lattice, the rim of a lattice that is one closed through vessel, a field wider than its lattice), none of
  the measures.
- `selftest_flow.py`: one artery, one vein, two capillaries of 0.2 and 0.8 mm in parallel, one tissue site:
  the root receives the whole demand (0.6000 of 0.6 uL/min), the capillaries share it 4.000 : 1, the venous
  root has the pressure of the venous tree, the arterial root stands above it by flow over conductance. Pass.
- Note on round 1's "closedness": it rasterises the window alone and divides by 1 - 2 w. On rectangles of
  100 x 40 um that tile a window exactly it gives 1.05 where the mesh is fully closed (and 1.56 where the
  window happens to sit on the lattice lines). The padded raster needs no correction; both are reported.

## 09:40 First whole run on one network of each design (eye 6001, 3 mm); what it showed
- Timing per 3 mm network on the loaded machine: basic 1 to 2 s, loops 30 s, strands 3 to 4 s, zone 21 to 27 s,
  directions 4 to 6 s, deep 15 to 30 s, free 21 to 31 s, wiring 1 to 2 s. About 100 s a network.
- H: two capillaries of one bed that cross en face are always joined (a planar bed). Lobules: no. 922 pairs
  of segments of one bed (410 superficial, 315 intermediate, 197 deep) cross without a common node with their
  centres nearer in depth than the two radii; 433 of them are two vessels that leave one junction and cross
  again within some 10 um, 475 are two vessels with no junction in common (a plain X), 14 a vessel over
  itself. Sprouts: 6. Units (round 1): 277. `code/look_crossings.py`; checked that the pairs share no node,
  that the crossing lies inside both pieces (median 1.3 um from the nearest end of a piece) and at angles of
  7 to 85 degrees (median 43).
- H: no vessel without a way from an artery to a vein. Lobules, eye 6001: none. Sprouts, eye 6001: 31 vessels
  between junctions, 2.2 mm (0.23 % of the length), 9 of them loops on one node, the longest 256 um.
- H: the ring is one closed chain. Sprouts, eye 6001: yes. Lobules, eye 6001: the vessels that touch the zone
  fall into two parts that are not joined by a node where they meet (to be looked at on eight eyes, and on
  wider bands behind the edge: `closed_by_junctions_within_30um / 60um`, added 10:00).

## 09:50 Flow (`code/flow_solve.py`), eye 6001, 3 mm, three cases
- All of the length that is not drawn gets a pressure in every network (nothing unsolved); balance at free
  nodes to 1e-9 of the throughput.
- Case A (the specification: inflow at every arterial root, lumens as saved), ring 0.5 to 1.4 mm, three beds,
  red cells: lobules median 0.67, mean 1.08 mm/s, SD over mean 1.31, 10.7 % of the length below a tenth of
  the mean; sprouts 0.59, 0.94, 1.24, 10.6 %; units 0.35, 0.65, 1.39, 13.5 %.
- Case B (roots of one thin arterial part at one pressure): lobules 0.64, 1.00, 1.09, 10.6 %; sprouts 0.55,
  0.84, 1.16, 10.7 %; units 0.25, 0.46, 1.36, 12.9 %. The reading of the roots moves the mean by a tenth and
  not the conclusion.
- Case C (every vessel 6.5 um): 1.28, 1.29, 1.30 SD over mean and 12.6 to 13.9 % below a tenth in all
  three: the patterns are equally uneven. The deep bed falls to a quarter of the speed of the beds above
  (0.25 to 0.30) when lumens are equal: the lumens of the designs, not their patterns, carry the deep bed.
- Units' own saved flow (its maker's boundary conditions and lumens set from flow): median 0.57, mean 0.82,
  SD over mean 0.86, 4.0 % below a tenth: as the specification's experiment E4 found, the evenness is in
  how the lumens were written.
- The solve needs 58 to 63 mmHg at the arterial roots (weighted by inflow) in lobules and sprouts where the
  arterial tree has 46 there, and up to 206 to 333 mmHg at single roots: a root that the nearest-root rule
  gives much tissue and one thin capillary.

## 09:45 to 10:05 Same tissue, bytes, reach (`code/same_tissue.py`, `work/rules/`)
- Bytes: see 09:21. Generators with state: only in files kept from units (`layers.py` traits of the eye,
  `plan.py` one number per tissue site, `tissue.py` waves and points per tile), each seeded with the eye and
  a stream or a tile; nothing reads the engine's generator (`grow.py` drops it from the state). Sets are
  used for membership only.
- Lobules, eye 6001, delivered 3 mm in delivered 6 mm: field proper 39 of 119,183 pieces without a partner,
  all of the nerve fibre bed; over what is saved (with the margin) 162, all nerve fibre bed; no other lumen.
  Eye 6101 (never built by the designer): field proper 85, all nerve fibre bed; with the margin 303, of which
  23 superficial (one vessel 160 to 220 um inside the saved edge, that is in the margin) and 3 deep at the
  very edge.
- Sprouts, eye 6001: 0 of 155,542 both ways (with the margin). Eye 6101: field proper 0; with the margin 10
  pieces of the nerve fibre bed, 296 to 322 um inside the saved edge.
- Units (round 1, margin 0.6, no halo): field proper 35 and 14 pieces without a partner, a third of the
  pieces with another lumen, as round 1 found.
- Reach, 3 mm field of eye 6001 built with a smaller halo against the default build, over what is saved:
  sprouts halo 0: 7,646 pieces differ, up to 563 um inside the saved edge; 0.3 mm: 675, up to 228 to 262 um;
  0.6 mm: 8 pieces of the nerve fibre bed and 46 lumens, up to 45 to 71 um. Lobules halo 0: 26,307, up to
  1,077 um; 0.3 mm: 4,110, up to 944 um; 0.6 mm: 407 (207 nerve fibre bed, 30 superficial, 141 deep, 29
  between beds), up to 944 um (which bed reaches that far: run again with the farthest piece per bed).

## 10:05 to 10:20 Why a vessel deep inside a lobules field changes with the halo
- Ran the comparison again with the farthest differing piece per bed. Lobules with halo 0.6 mm: nerve fibre
  bed up to 944 um inside the saved edge (round 1's code), superficial 86 um, deep 222 um, and vessels between
  beds up to 831 um: a descending arteriole (11 of its 15 pieces) 720 to 771 um inside and a capillary between
  beds 831 um inside, at about (-1.1, 0.55): inside the field proper. The same place differs with halo 0.3
  and 0.
- Hypothesis: a rule that depends on the order in which things are handled, not on a distance. Read
  `build/lobules/proto/field.py` lines 683 to 714: the landings of descending arterioles on ribs of the
  deep bed are taken in one loop `for u in feeding:` with a set `used_seeds`; what an earlier unit took, a
  later one cannot take, and `deep_inlets` then leave out the used seeds. A unit at the rim of the built box
  that is there in one build and not in another changes what every later unit may take. That is a chain
  without a bound. CONFIRMED by reading; the measured dependence is at least 0.6 + 0.83 = 1.43 mm against the
  stated 1.3 mm (design.md section 4 calls its own test "a test, not a proof").
- With the default halo (0.9 mm) the three eyes compared (6001, 6101, 6102) show no difference of the three
  new beds in the field proper; eye 6101 has 23 superficial pieces 160 to 220 um inside the saved edge (in
  the margin) and 3 deep pieces at the edge.

## 10:05 to 10:20 Crossings without a junction, looked at
- Hypothesis: the 922 same-bed crossings "at one depth" of lobules (eye 6001) are an artefact of my rule
  (centres nearer in depth than the two radii) at junctions. Split them: 433 are between vessels that share
  a junction (a cross-link that leaves a strand and crosses it again, braids, slivers), 475 are plain
  crossings of two vessels with no junction in common, 14 of a vessel with itself. Drew two places
  (`work/look/lobules_cross_icp.png`, `lobules_cross_svp.png`): plain X crossings of two strands of one
  bed, braided pairs, and capillaries that hug a drawn twig. NOT an artefact. Sprouts has 6 in the same
  field, units 277.
- Sprouts: the 31 vessels (2.16 mm) that my graph rule calls "on no way from an artery to a vein" in eye
  6001 against the solve: 34 vessels carry less than 1e-9 of the median flow in case A
  (`code/check_dead_against_flow.py`). The two counts agree to three vessels; I did not trace the three.

## 10:10 to 10:30 Eight eyes (`code/queue_measures.sh`), units' eight eyes built by the judge
- All parts of the eight 3 mm fields of lobules and sprouts measured by 10:17, of units by 10:29 (about
  80 s a network). Then the 24 fields of 4 mm at (0.5, 0) for the window at 2 mm nasal, the three 6 mm
  fields of eye 6001 and the twelve unseen fields (6101 to 6104).
- Check of my code against round 1's judge on units: junctions per mm2 of field and share of four or more
  were 458 +- 37 and 0.52 +- 0.011 in round 1 (other eyes); mine on eyes 6001 to 6008 502 +- 33 and
  0.50 +- 0.017. Agrees. (The fitted designer's 0.16 / 0.10 / 0.11 for units is from a raster of 1 um by his
  own code; not the same quantity.)
- Extended two measures after the first networks were through (closure of the ring on bands of 30 and 60 um;
  stubs of drawn vessels; two lumens side by side along their course). `code/queue_fixups.sh` measures these
  parts again where a result file lacks them; it runs after the main queue (`code/after_main.sh`).

## 10:20 to 10:35 What shaped the patterns (rule 10), read in design.md, log.md and the scripts
- Lobules: `proto/*.py` of the generator read no data file. Looks: `work/giar_look.py`; the designer writes
  that at 05:31 region 37 (test part) stood on one sheet with regions 1, 12, 23, and that the reading of that
  sheet ("barbs") is behind the parameter "distance along twig / arm / stem that counts 0.6 / 0.4 / 0.5"
  together with OCTAGON "combs". His tracing comparison read all 55 regions at 07:12; the log's next change
  of the superficial proportions (cross-link gap 1.9, spacing 44 then 48 um) names an OCTAGON look and the
  length target as reasons. `proto/measure_trace.py` now reads 1 to 30. ROSE and OCTA-500: no script reads
  them (grep over proto and work).
- Sprouts: first look showed test regions 33, 38, 44, 50, 53, 55; tracing measures on all 55 until 07:55.
  Set with those in view and set again afterwards (designer's statement, checked against the parameter
  table): lives of sprouts (now 12 to 30 steps "from target A4"), band along the zone edge (now 100 to
  220 um "from OCTAGON"), pull to the fovea (1.5 lowered to 0.8 "for the traced 0.295"; the development
  part gives 0.304 and the number stayed). `proto/beds.py` line 169 still cites the traced 0.30 beside the
  pull. ROSE and OCTA-500: no script reads them.
- Fitted (delivered 09:36): every script that reads the tracings names regions 1 to 30
  (`work/measure_giarratano.py`: `ids = list(range(1, 31))`; `work/look_giarratano2.py` asserts
  1 <= i <= 30; `work/giarratano_dev_stats.json` holds regions 1 to 30); OCTAGON by `rglob`; ROSE and
  OCTA-500: no script reads them. Numbers from the tracings: superficial aspect, edge rule, axis waves,
  cell gap, warp. Nothing leans on a test part that I can find.

## 10:25 to 10:35 Design "fitted" arrives; the pipeline made general for it
- `round2/fitted` holds design.md (09:36), log.md (09:37), proto/ and nine networks (eight 3 mm fields, the
  6 mm field of eye 6001). Checksums of what was delivered: `work/md5_delivered_fitted.txt`; unchanged copy
  of the prototype in `build/fitted/proto` (checked by md5).
- My build of the 3 mm field of eye 6001 gives the delivered node table, segment table and layer file byte
  for byte; a second fresh process with PYTHONHASHSEED 4242 too (5.2 to 6.6 s, 445 MB).
- Generators with state in fitted's prototype: the ones kept from units (`layers.py`, `plan.py`,
  `tissue.py` points per tile), seeded by eye and stream or tile; `eyes.py` makes `default_rng(seed)` to
  recompute the anatomy; `grow.py` drops the engine's generator. The new pattern uses hashes of whole numbers.
- Fitted has no halo parameter: it builds field + margin + `field.BUILD_PAD` (0.30 mm, a constant) and saves
  field + margin (0.6). Its stated reaches (a vertex 0.5 mm, stems 0.42 + 0.32 mm) are longer than 0.3 mm,
  so the saved margin cannot be the same in every field; the designer's same-place test covers the field
  proper only. Reach test for a prototype like this: the same field saved with margin 0 and 0.3, and with
  the constant at 0 (`build_one.py --set field.BUILD_PAD=0.0`, which changes the number in the process, not
  the file), against the default build (`code/queue_reach_margin.sh`, `code/queue_reach_compare.sh`).
- Mistake: I rewrote `code/queue_rules.sh` while a shell was running it (a shell reads its script as it
  goes). Put the file back to its bytes at once (same length, the loop it was in was already read) and
  wrote the new loop into `code/queue_reach_compare.sh` instead. The queue finished in order (10:33).

## 10:38 to 10:45 Check of the designers' loop numbers; what "round 1's rule" was
- Lobules' design gives 4,073 um2 for the superficial loop where my row had 3,103. Printed every variant over
  eight eyes: with the bed's own vessels alone (round 1's main number) 4,088 ± 607; with the drawn vessels
  3,103. His number is the first. Intermediate and deep: 7,007 and 7,275 against his 7,017 and 7,303.
  Sprouts: 2,846 / 6,584 / 7,677 against his 2,873 / 6,572 / 7,661; closedness 0.67 / 0.79 / 0.74 as his.
  Lengths at 2 mm nasal come out to the digit for both (26.8 / 23.1 / 21.9 and 27.4 / 24.2 / 22.5).
  The table now shows round 1's rule with the bed's own vessels and, beside it, the padded raster.

## 10:42 to 11:17 Same tissue in a field with another centre (`code/queue_same_shifted.sh`, `queue_odd_field.sh`)
- Hypothesis: the concentric comparison (3 mm in 6 mm) that every designer ran cannot find a lattice that
  hangs on the corner of the built box (the corners differ by 1.5 mm on every side), nor a rule that depends on
  the order of things. Two more comparisons, with networks that were there already or cost one build:
  (a) the 3 mm field at the fovea against the 4 mm field about (0.5, 0) of the same eye, field proper, eight
  eyes; (b) a 3 mm field about (0.137, -0.291) of eye 6001 against the 6 mm field.
- Sprouts: (a) 0 pieces in 8 of 8 eyes, nerve fibre bed included; (b) 0 of 94,804 in the field proper, 0 of
  156,592 with the margin. Its field proper is also unchanged with a halo of 0.3 mm.
- Fitted: (a) its own beds 0 pieces in 8 of 8 eyes, nerve fibre bed 1 to 57 pieces in 7 of 8; (b) 0 of
  132,729 in the field proper; with the margin 1,581 (944 nerve fibre bed, 464 deep, 109 between beds, 64
  intermediate), the beds' own up to 0.19 mm inside the saved edge. Concentric, eyes 6101 and 6102: 39 and 27
  pieces in the field proper, all nerve fibre bed; with the margin about 1 % of the pieces. With
  `field.BUILD_PAD` at 0: 22,868 pieces differ, up to 0.45 mm inside (between beds), deep 0.44 mm. So its
  rules reach at least 0.45 to 0.57 mm and it builds 0.3 mm beyond what it saves: the field proper is the
  same in every field, the saved margin is not.
- Lobules: (a) its own beds differ in the field proper in 4 of 8 eyes. Eye 6001: the descending arteriole of
  one pathway lands at (-1.157, 0.545) in the 3 mm field (8 pieces, 73 um) and at (-1.185, 0.550) in the 4 mm
  field (6 pieces) with a capillary between beds beside it (7 pieces) (`code/look_shift.py`). The same place
  flips in the field about (0.137, -0.291) and with every smaller halo; the 3 mm and the 6 mm field at the
  fovea agree. Eye 6003: a superficial capillary of 53 um at (0.83, 1.13) against one of 65 um at
  (0.80, 1.14). Eyes 6007 and 6008: 2 and 27 superficial pieces. Both places looked at lie more than 1.6 mm
  from where the built boxes differ. (b) 13 and 8 pieces between beds (the same landing) and the nerve fibre
  bed. No mass difference: the lattices are tissue-fixed; single choices are not.
  Reading: the landings are taken in a loop over pathways with a shared set of what is taken
  (`field.py` 692 to 714), and strands are laid in order ("a strand ends where a strand that goes before it
  comes closer"). I did not trace the chain from the edge to the vessel.
- The designer's own reach numbers reproduce over the field proper (`work/rules/reachfield_*`): with 0.7 mm
  round the field 16 deep and 13 pieces between beds differ (his "29 pieces"), with 1.0 mm 13.
- Units: (a) beds differ in 6 of 8 eyes, lumens in 8 of 8; (b) 44 pieces and 35,446 lumens.

## 11:14 to 11:18 Main queue done; fix-ups; flow again
- All networks of lobules, sprouts and units measured by 11:13:51. Fix-ups (zone bands of lobules 6001 to
  6004, wiring of lobules and of sprouts 6001 to 6005) by 11:17:34. Lobules' ring: one chain of vessels at
  the wall of the zone in 4 of 8 eyes; closed in 8 of 8 when the vessels within 30 um count. Lobules' drawn
  stubs: 0.78 ± 0.18 mm per field, the longest 659 um (my earlier 261 um was of four eyes).
- Flow again with what feeds the deep bed: through vessels between beds labelled capillary / artery 0.14 /
  0.86 (lobules), 0.34 / 0.66 (sprouts), 0.24 / 0.76 (units); out through collecting venules 0.96, 0.90, 0.66.
- Sprouts, unseen eye 6104 (the largest zone, 0.44 mm2): 107 vessels (9.3 mm) on no way from an artery to a
  vein; the eight delivered eyes have 11 to 83.
- 6 mm fields take minutes in the parts `deep` (3.5 min) and `free` (3 min); from sprouts on they are measured
  for what the table reads of them (basic, nasal, free). Fitted's 3 mm fields take 4 min each (its deep bed
  has more pieces); for its unseen eyes the part `deep` is left out.

## 11:18 to 11:48 Fitted through the same code (`code/after_main.sh`)
- Eight delivered 3 mm fields (about 3 min each: the part `deep` takes 2 min on its denser deep bed), eight
  4 mm fields, the 6 mm field (basic, nasal, free), four unseen eyes (without `deep`); flow of eye 6001.
- What its own numbers say and mine too: lengths at 2 mm nasal 26.8 / 23.8 / 23.9 (to the digit), collecting
  venules 4.28 per mm2 and 18.1 um, zone 0.288 mm2, loops of eye 6001 (1,566 / 5,913 to 6,039 / 3,698 by
  round 1's rule against his 1,505 / 5,932 / 3,627), same pieces in the field proper.
- Hypothesis from its design ("every point of a drawn vessel in the sheet is a seam, an empty cell"): there
  is a lane without a mesh beside every drawn vessel, not only beside arteries. CONFIRMED: beside veins of
  15 to 45 um half of the plateau at 25 to 30 um from the wall, 0.25 to 0.37 of the plateau within 20 um
  (units and lobules 0 um, sprouts 5 um); beside twigs under 15 um 20 um. Where the nearest drawn vessel is
  90 to 150 um away the superficial bed holds 38 to 45 mm/mm2 (units and lobules 26 to 31, sprouts 34 to 37).
  Its superficial bed holds together for 0.55 ± 0.07 of its length.
- Hypothesis from its design ("the two edges that make the straightest pair run on into each other"): through
  vessels are long. REFUTED: 0.56 of junctions of three have two branches straight on (lobules 0.89, sprouts
  0.79), 0.41 are like a Y; a vessel followed through junctions is 100 / 162 / 172 um long.
- Not expected: 297 same-bed crossings without a junction per field, three in four in the intermediate bed
  (warp 2.2 times that of the superficial bed). Junctions of four or more 0.11 over all junctions (0.53 where
  two labels meet). Band of 45 um outside the declared polygon 38.2 ± 2.6 (he measures 30.1 outside the
  planned outline). The deep bed's length by calibre differs between eyes by SD over mean 0.22 (by label
  0.16): in eyes with a wide lumen 17 to 27 % of its length is over 10 um.
- Flow of eye 6001: median 0.41, mean 0.71 mm/s, SD over mean 1.3 / 1.1 / 1.0, deep over upper beds 0.38,
  13 % of venous places give blood to the bed (83 venous places per mm2).
- Unseen eyes: all built; 0, 0, 7, 0 vessels on no way; superficial bed in its largest part 0.33 to 0.72.

## 11:20 to 11:55 The report
- `code/build_report.py` puts report.md and report.json together from `work/table.json` (collect.py),
  `work/rules.json` (rules_summary.py) and the texts in `report_parts/`. The table of the intermediate bed is
  made from the measurements, not typed.
- Corrected while proofreading: the table's row for the 6 mm field of eye 6001 no longer names a nearest
  design (one dense eye against the target of a mean); "share of all length" of the row on lumens side by
  side is the share inside any other lumen; the target text of the deep bed's blood now separates anatomy
  from the specification's count; case B of the flow does lower the spread (1.2 to 1.4 down to 1.1 to 1.2),
  I had written that it did not.
- Checked at the end: the md5 sums of every delivered network and prototype file of lobules, sprouts and
  fitted and of units' prototype are the ones taken at the start (`work/md5_delivered_*_after.txt`). Nothing
  outside `round2/judging/anatomy/` was written. No ROSE file was opened; no web request was made.
- Deleted to save disk (records of cost and checksums stay in `nets/<design>/*.build.json`): the judge's
  builds of eye 6001 at 3 and 6 mm of the three designs (byte for byte the delivered ones), the 6 mm fields
  of 6101 and 6102, the builds with less tissue, the fields with an odd centre, two test results. The
  folder holds 0.8 GB.

## What I did not do
- No measurement on real pictures or tracings (another judge's task); no rating.
- The route by which a lobules vessel depends on tissue 1.6 mm away is named (rules that take things in
  order), not traced.
- Flow for one eye only, and only by the specification's boundary conditions and one other reading.
- The parts `deep`, `zone`, `loops` on 6 mm fields other than lobules' (minutes each; the table reads the
  window at 2 mm nasal and the capillary-free zone of a 6 mm field).

## 11:55 to 12:05 Last checks
- `selftest_r2.py` and `selftest_flow.py` run once more after the last changes to the code: both pass.
- "Nearest" for the two rows of loop areas is now said bed by bed: the mean over the three beds named fitted,
  whose superficial loop is far below the tolerance.
- How far the differing vessels of lobules lie from where two built boxes differ: by geometry at least 1.3 mm
  for any place of the field proper (the boxes differ beyond x = 2.8 and |y| = 2.8); 2.25 mm (eye 6001) and
  1.67 mm (eye 6003) for the two places looked at. The report says so.
- Final: report.md (about 87,000 characters; 85 rows), report.json, work/structured_output.json (41 rows).
- 12:05: found `NOTE_FROM_THE_COORDINATOR_0940.md` in this folder only now (written 09:39, after my start; I
  had not listed the folder's top level since). It says that fitted was delivered and asks to treat it as
  the third design in every table if the work is not finished. That is what was done from 10:25 on, when I
  saw the delivery myself; nothing to change.

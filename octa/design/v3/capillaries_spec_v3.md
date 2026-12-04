# Capillary beds and the depth of every vessel: the specification

Version 3, 3 December 2026. It says what is to be built in `vivarium_eye_vessels`, in a form
that can be implemented without the prototypes at hand, and how the prototype that stands is
carried into the package.

**How this version came about.** Version 2 (kept unchanged as `../capillaries_spec.md`; version
1 beside it) specified a planar bed as a honeycomb between hard-core cells and named that
pattern as its largest risk. Three rounds of prototypes then replaced the pattern. What stands
is a bed that is grown: tips leave seeds on a lattice fixed in the tissue, advance by local
rules, fuse, branch and regress. Its code was measured by two independent measurers with one
code that no builder wrote. This version is version 2 with sections 3.1 and 3.2 replaced by
the rules of that code, and with everything that follows from them: how the beds meet the
trees (5), randomness and the reach of a rule (6), the targets with what was measured (7), the
tests (8) and the plan of the port (9). Sections 3.6 (the bed of the nerve fibre layer) and 4
(the thinnest drawn vessels) are being settled elsewhere; they keep the text of version 2,
marked as under revision, behind an interface that is stated exactly.

**What this version is for.** To get the pattern that stands into the package, correct and
tested. It does not improve the pattern. One experiment, not yet checked independently, found
that for pre-training on simulated pictures the rule of the labels and the choice of slab
moved the score of a trained network more than the capillary pattern did; it is the reason
why no further round of design is spent on the pattern now, and it is not cited here as
established.

Evidence, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`:

- `round3/combined/`: the prototype (`proto/`, 4,300 lines in ten files), its builders'
  account (`design.md`, `log.md`, `measured.json`) and its networks (`networks/`: eyes 6001 to
  6008 as fields of 3 mm at the fovea, eye 6001 as a field of 6 mm). **Where the account and
  the code differ, this text follows the code**; the places are listed in 0.2.
- `round3/judging/anatomy_b/report.md`, `report.json`: the second independent measurement of
  that prototype (code in `code/`); `round3/judging/anatomy_a/` the first, of its first version.
- `round2/sprouts/`: the design of round 2 from which the prototype starts.
- `design/judging/`: the evidence of versions 1 and 2, as version 2 lists it.
- `design/v3/checks/`: what was run for this version (the engine of the base against the
  engine that grew the prototype's eyes; the layer model and the hashes of the package against
  the prototype's; the prototype's parameters as in force), with the outputs in
  `design/v3/log.md`.
- The package code that is built: branch `wip/capillaries-base` (worktree `wt/cap_base` beside
  `octa/`): `retina/tissue.py`, `layers.py`, `hemo.py`, `interchange.py`,
  `vnv/capillary_anatomy.py`, `docs/model.md` section 12, as of commit 6acab4b (3 December,
  20:50 UTC), which mended what two reviews of the base had found. An independent check of
  that commit was still running when this was written, so a name may still move; the last
  stage of the port checks every name again.

Four kinds of statement are kept apart throughout:

- **built**: package code with tests on the base;
- **from the prototype**: its code runs the rule, and its networks were measured;
- **from version 2**: the text stands, and no code of the pattern has it. Each such item says
  so;
- **untested**: nobody has run it. Each such item says so.

"Measured" without a name is the second independent measurement (eight eyes, 6001 to 6008,
unless a row says otherwise). "Set on" says on which data a number of the generator was set.

Words used throughout. **Node table**: the table of drawn arterioles and venules that the
package makes today; it is not changed. **Drawn vessel**: a vessel of the node table.
**Network**: the three-dimensional structure of one field of one eye. **Bed**: one of four
capillary beds: of the nerve fibre layer (0), superficial (1), intermediate (2), deep (3).
**Terminal**: a row of the node table that has a parent and no child (version 2 called it a
tip). **Twig**: the last unbranched stretch of a tree: from a terminal upward as long as the
parent has one child and is not a root. **Pathway**: a terminal with its twig and the vessels
that tie it to the beds. **Place**: a point at which a pathway or a drawn vessel meets a bed,
fixed before the bed is grown: feeding, draining or neither ("passing"). **Seed**: a point of
a lattice fixed in the tissue from which growth starts. **Tip**: the growing end of a
capillary; it has a name, a heading and an age, and what it has laid is its **course**.
**Junction**: a node of a bed at which other than two of its vessels meet, or a place.
**Strand**: the vessel between two junctions. **Piece**: a straight part of a vessel: of at
most 12 um of a drawn vessel, of at most 12.5 um of any other. **Sleeve**: the tube about an
artery that the superficial bed does not enter. **Declared outline**: the closed line about
the fovea on which the terminal ring is laid (2.4). **Built box**: field + margin + halo;
**what is saved**: field + margin. **Order of creation**: the order in which the nodes, tips
and pieces of a bed are made (6.3).

Lengths are mm unless um is written; depths are below the inner limiting membrane (ILM) of the
layer model at the same (x, y); the frame is the engine's (fovea at the origin, disc at
positive x, +y superior). `smoothstep(t)` = 3t^2 - 2t^3 on t clipped to 0..1. "The 1 um cell
of a place" is the pair of whole numbers (floor(x / 0.001), floor(y / 0.001)).

## 0. What changed, and the decisions

### 0.1 What version 3 changes against version 2, and why

| Section | Version 2 | Version 3 | Why, and the evidence |
|---|---|---|---|
| 3.1, 3.2 | A honeycomb: Delaunay foam between hard-core cells; empty cells make zones and edges; cross vessels removed by a score | A bed grown by tips from seeds on a lattice, in 24 rounds: fuse, turn, step, branch, a second wave; then what a bed loses | Version 2 named the honeycomb as its largest risk (its section 10, risk 4); all raters named "regular polygons". Measured for the grown pattern: length per area of every bed inside the target (27.5 / 25.3 / 23.8 mm/mm2 for 26.9 / 23.6 / 21.7), junctions of four or more 0.044, length over chord 1.17 / 1.16 / 1.11, the same tissue in 64 comparisons of two fields |
| 3.2, steps 6 to 8 | Small parts go; cross vessels go by a score; parts without a way are repaired or listed | One rule on the finished graph: what lies on no way from a drawn artery to a drawn vein goes if its branch is at most 0.5 mm across | Measured: no vessel on no way, no blind end, no island, no bare terminal in sixteen eyes; 0.46 % of the length not drawn taken out of what is saved |
| 2.4 item 3, 3.2 step 4 | The ring: border edges between two rows of cells, on an outline that drawn vessels move and that is smoothed | The ring: one closed chain of nodes 10 um apart, laid 1.5 um outside the declared outline; the outline is the layer model's and nothing moves it | Measured: closed in sixteen of sixteen eyes; zone of the graph over the declared outline 1.008; deepest vessel inside it 1.0 um. The rig's case of a drawn vessel inside the outline (one eye of 24) did not occur in sixteen eyes and stays a risk (10, risk 7) |
| 3.2 step 3, 3.3 | Capillary-free zone by empty cells; a capillary runs along its border | A sleeve about an artery at which a tip ends; the border is made of ends of loops | Measured: 0.047 of the plateau within 20 um of arteries of 20 to 30 um, 29.8 um a side, no fence at the edge, none beside veins or twigs |
| 3.2 steps 9, 10 | Courses as curves with a swing and a warp; every capillary dips under drawn vessels | A grown capillary has its course from its tip; the superficial sheet is lowered under drawn vessels; only vessels between beds bow | Measured: length over chord inside the target; 14.2 vessels per mm2 still pass through the lumen of a drawn vessel (open, 10, risk 9) |
| 2.2 | Fill-in by cells (square root); the intermediate bed begins 20 um beyond the critical thickness | Fill-in by a power per bed; the intermediate bed begins 2 um beyond it, as one net on two levels | Set on pictures and on the published width of the intermediate zone (appendix); measured: zone of the intermediate label 590 +- 74 um for 522 +- 120 |
| 4 | A cut by flow (0.205 mm2 of tissue) between kept and pathway vessels | Under revision. The pattern as built has no cut by flow: a sleeve follows the lumen, a twig is the last unbranched stretch | The code (0.2, item 1); the decision is pending elsewhere |
| 5.1, 5.2 | A lattice of places; ties by rules of nearest pairs; take-overs; arterioles and venules along the deep mesh | The beds meet the trees at the terminals and along their twigs; the kinds of pathways by the published shares; collecting venules laid as fixed chains | The lattice of places was never built. What is built wires every vessel onto a way and leaves flow as uneven as before (5.4) |
| 5.3 | One lumen per role | One number per strand, a ripple along it, wider by what the strand gathers along ways of at most 0.30 mm | Measured: 6.48 / 6.68 / 6.72 um, SD 1.1 / 1.1 / 1.2 |
| 5.4 | Flow designed to be even (targets F3 to F8 as bounds) | Flow is owed: the solve is specified, its numbers are reported, the rule of places and pathways is the open point | Measured: SD over mean of speed 1.41 / 1.10 / 1.04; the solve needs 67.8 mmHg at the arterial roots where the tree has 46.8 |
| 6 | Reach bounded rule by rule; halo 1.1 mm | Three requirements (the same tissue, hashes only, a reach that is stated or measured); halo 1.0 mm; growth has a measured reach of 0.87 mm and no proven bound | Measured (6.2) |
| 1.3 | Thirteen roles of the specified wiring | Twelve roles: what the pattern makes | The base says its roles stand only until a generator is in the package |
| 8, 9 | Tests and packages for a build from the text | Tests and packages for a port, with a reference test against the prototype's networks | The task of this version |

### 0.2 Where the prototype's code and its builders' account differ

The text follows the code in each.

1. **The cut.** `design.md` lists "the cut of section 4 of the specification" among what is
   unchanged. The code has no cut by flow: `twig_cut` and its 0.205 mm2 appear nowhere. What
   the code has is a twig (the last unbranched stretch of a tree, `plan.py`) and a sleeve
   that follows the lumen: none up to 12 um and whole from 20 um on an artery, none up to 15
   um on a twig (`field.py`, `sleeve_kept_um`, `sleeve_twig_um`). Section 4 says so.
2. **Parameters read by nothing.** `design.md` section 0.1 names five names of the two-plane
   intermediate bed as read by nothing. Read by nothing are 23 names of `PARAMS`; one more
   is read only by a function that nothing calls (`free_zone_taper`), two only by the
   prototype's own flow solve (`regress_below`, `regress_rounds`), and two rules of a tip only
   on a path that the field never opens (`rim_far`, `rim_arrive_sin`). The appendix lists
   them under "not carried".
3. **The turn towards a found vessel.** `sprout.py` has a turn of a tip towards a vessel that
   its filopodia have found (`seek_cap_deg`). With the values in force (`link` = `reach` =
   24 um) every vessel found is fused with in the same round, so that turn never acts (3.1,
   round, step 1).
4. **Branching at the inner edge.** `sprout.py` lets a tip that arrives at an inner edge send
   a branch along the edge (`rim_split`, `rim_arrive_sin`, `rim_far`, places on the edge). The
   field passes no edge to the superficial bed and sets `rim_ends` for the two deeper beds,
   so no such branch is made; `design.md` section 2 says the same in other words ("no
   arcade") and its parameter table still lists `rim_site_every`.
5. **The swing of a course.** `design.md` section 2, step 7: "Catmull-Rom pieces of at most
   10 um, a swing, the waviness of the tissue". In the code a piece of a grown bed is one step
   of a tip (10 um), written as one straight piece (the limit is 12.5 um), so the curve and the
   swing act only on the longer vessels between beds and on the bed of the nerve fibre layer
   (3.2, step 13).
6. **Generators.** `design.md` section 3: "no generator with state is added". True of what
   was added; the code that came with the layer model, the plan and the bed of the nerve
   fibre layer makes generators seeded by eye and stream or tile, and five choices are a
   sine of a floating-point place (`beds._hash01`): which vessel is on top at a crossing, the
   bow and the swing of a course, and three numbers of the bed of the nerve fibre layer
   (6.1 lists them and what the package puts in their place).
7. **A rule per field.** The code builds a box that lies farther than 1.3 mm from the fovea
   without the lines of the zone (`fovea_near`). The account does not name it. It is a rule
   with a reach that has to be stated (6.2).

### 0.3 The decisions of version 2, each with its source and its evidence

The table is version 2's, unchanged. A decision that version 3 replaces or amends is named in
0.4. "growth", "units" and "mesh" are the three designs of the first round.

| # | Decision | Taken from | Evidence that decided |
|---|---|---|---|
| D1 | Code base, tissue-fixed hashing, flow solver, boundary conditions of the flow | growth | Engineering judge: flow of a place the same in every field for 99.9 % of segments to 2 % (mesh 45 %, units 66 %), balanced at every junction, typed and staged code; units gives another network on another numpy code path |
| D2 | Contract of the bed generator: fields in (density, direction, where the bed is absent), rules of bounded reach, no flow in the geometry | mesh | Engineering judge: the only prototype in which a lesion stays local (every segment in place from 0.3 mm outside a dropout) and one bed can be changed alone |
| D3 | Pattern inside that contract: honeycomb between hard-core cells at absolute lattice places | growth | Anatomy judge: nearest length per area in every bed at 2 mm nasal, loop areas within a fifth, most closed meshes (0.88 to 0.91). E4: under one physics no pattern is more even than another. Rig (attack, F1): made over asked 0.99 to 1.02 from 11 to 44 mm/mm2, closed down to 5 mm/mm2 |
| D4 | No remodelling by solved flow. Cross vessels go by a rule without flow, one threshold per bed | idea of mesh; form untested in a prototype | Engineering judge: remodelling is 79 % of growth's time and makes a lesion non-local. E4: growth's remodelled beds are as uneven as the others (1.2). E10c: on a synthetic bed the rule without flow lowers the slow share from 6 to 4 to 5 % |
| D5 | Layer model, traits of the layers; the outer boundaries that an instrument reads, and the inner surface raised over wide vessels, added in version 2 | units; the outer boundaries from the instrument prototype's own list, with shares that are assumed | E7: nearest to Najeeb 2022 (rms 1.56 um over 40 sector means; mesh 1.89, growth 2.72). Anatomy judge: bed depths by the source's own method 67.6 / 113 / 149 against 67 / 115 / 157. Rig (X8): with a surface of its own for what a device fits, each preset's rule puts the deep bed in its deep slab (99.9 to 100 % between 1 and 3 mm); with Bruch's membrane in its place 40 % |
| D6 | Avascular zone: the contour on which the inner retina has the critical thickness of the eye, inside the engine's zone and inside every drawn vessel; its label is the polygon through the terminal ring | contour: units; ring: growth, with its two rows laid by arc length on a smoothed outline (version 2); label rule from the engineering judge | Anatomy judge: zone of the graph over declared outline 0.995, acircularity 1.13, areas of 300 eyes 0.271 ± 0.108 against 0.278 ± 0.101. Rig (X6, X9b): at the cap of version 1 a drawn vessel lies up to 29 um inside the ring in one eye of 24, and growth's rule for the rows leaves the ring open in 1 eye of 8; as specified now the ring is one closed chain in 8 of 8 and no drawn wall comes nearer than 30 um |
| D7 | Capillary-free zone beside kept arteries only, made with empty cells of the generator; none beside veins | where it is and how wide: units; the way of making it: new | Anatomy judge: units has 2 to 4 % of the plateau density within 20 um of the wall (growth 32 to 63 %). Rig (attack B1, 8 eyes): beside kept arteries 0.04 / 0.01 / 0.03 of the plateau within 20 um and a width of 35 / 39 / 42 um for three classes of calibre; the same sleeves beside veins made a zone that is not there and cut the bed into 33 parts per field |
| D8 | Depth of drawn vessels and their crossings, drawn vessels cut into pieces of 12 um | units | Both judges: 0 to 2 crossings per field with overlapping lumens (mesh 18 to 75, growth 4 to 32); artery on top 0.73 / 0.64 against 0.74 / 0.60 |
| D9 | The drawn twigs below 15 um (by flow) are pathway vessels of the superficial bed: course and lumen kept, no capillary-free zone | new (the task allows it); no prototype | E5 on eight eyes of average calibre: 20.5 ± 3.8 artery-vein crossings among kept vessels (marked on real images: 17.2 ± 8.4; all twigs: 76), 4.2 mm/mm2 of kept vessel (drawn wide on real labels: 4.4), 8.4 + 8.5 pathways per mm2 (9 to 11.6, 10 to 11) |
| D10 | Beds meet the trees at places that alternate on a tissue-fixed lattice. A place is a junction of its bed. Every cell first takes a free tip of a drawn vessel; a tip that no cell took dives straight to the intermediate bed | ties and "every drawn tip is tied": units; the lattice: new (E10); tips first and the take-over: new (version 2) | E4, E8, E9: no pattern, no lumen rule and no joining along the twigs makes flow even (SD over mean 1.1 to 1.5). E10: alternating places 0.77 to 0.87, places at random 1.06. Rig (X4, 4 eyes): places on junctions 0.86 to 0.92, on the middle of a capillary 1.01 to 1.03. Rig (W1, 4 eyes): tips bare after the lattice 27 to 29 % (as written in version 1: 59 to 63 %), extra straight vessels 1.8 to 2.1 per mm2 (4.5), share of pathways that meet the intermediate bed first 16 to 19 % (measured 21 %) |
| D11 | Bed of the nerve fibre layer: capillaries traced along the fibres in sheets, joined to their neighbours; kept inside its layer; onto the nerve head, where it has places of its own | growth; the nerve head from units; the limits in depth from mesh; places on the nerve head: new, untested | Anatomy judge: spacing 31 to 33 um against 30 to 42 (units 39 to 48, mesh 35 to 47), 22.9 mm/mm2 at 2 mm nasal against 21.0 (mesh 9.0); only units has capillaries on the nerve head; only mesh keeps the bed in its layer (0.4 % below; growth 9.6 %) |
| D12 | Deep bed: one feeding place under each diving arteriole; collecting venules where pathways drain it; arterioles and venules inside the bed are ways of the mesh itself, wider by what they carry | counts: units and growth; widening by what is gathered: mesh; the feeding side: new (version 2) | Anatomy judge: 3.6 to 4.1 collecting venules per mm2 against 3.5 to 4.3. Panel: growth's stars with straight spokes named by all raters. E10b: converging venules along the mesh 0.85 to 0.90 against 1.10. Rig (X2): the 25 straight terminal arterioles per mm2 of version 1 give 0.91; one place per feeding cell with arterioles along the mesh 0.90 to 0.92 and no straight vessel |
| D13 | No lumen follows solved flow. A lumen follows from what a vessel is | against units and growth | E4: lumens set from flow and not solved again make any of the three networks look even (0.68 to 0.93); solved again, units has 1.4 to 1.5; solved until flow and lumen agree 1.5 to 3.8. E9: the opposite sign fails too. E11: the lumen a tie needs for the blood it carries |
| D14 | Courses of capillaries: smooth curves through the junctions, swung and warped by tissue-fixed waves, pieces of 10 um; swing and warp calibrated on the measured length over chord | units | Anatomy judge: length over chord 1.12 in units (mesh 1.09, growth 1.06; measured 1.31 on chosen segments). Rig (X7): on this mesh units' values give 1.05, a swing of 0.10 and a warp of 7 um give 1.11 |
| D15 | Exchange format version 1: slabs by depth with a layer file, `role`, `strand`, `pathway`, node `pressure`, `tree_node`, one definition of `kind` and `bed` | proposals of all three, listed in 1.3 | All three ask for the first four; the engineering judge asks for the definitions |

Where a row names two designs, the parts are separate things and each is taken whole; nothing
is an average of two designs.

### 0.4 The decisions of version 3

"The prototype" is the refined combined prototype of the third round; "sprouts", "lobules" and
"fitted" are designs of the second round. Numbers are of the second independent measurement
unless said.

| # | Decision | Replaces or amends | Taken from | Evidence that decided |
|---|---|---|---|---|
| D16 | A planar bed is grown: tips leave seeds on a lattice fixed in the tissue, and in 24 rounds each fuses, turns, steps and branches by what it reads within 24 um; a second wave fills what is still empty; then crossings get junctions, blind ends and small meshes go | D3 (the honeycomb); keeps the contract of D2 (fields in, no flow in the geometry) | sprouts; the seam, the ring and the inner edges from the prototype | The honeycomb was version 2's largest risk and no prototype of it was judged in pictures. Grown beds: length per area inside the target in every bed and in sparse eyes; junctions of four or more 0.044 (target at most 0.10); length over chord 1.17 / 1.16 / 1.11; a strand of 69 / 69 / 72 um; loop of the superficial and deep bed inside 25 % (3,175 and 8,275 um2), of the intermediate bed 38 % over |
| D17 | What lies on no way from a drawn artery to a drawn vein goes, by one rule on the finished graph (the tree of blocks and cut nodes), and only if its dead branch is at most 0.5 mm across; a wider one stays and is counted. Nothing goes by a flow | D4 (cross vessels by a score), steps 6 and 8 of 3.2 | the prototype | Sixteen eyes: no vessel on no way, no blind end, no island, no part joined to one side; the bound holds in test (the removal's own check reaches 0.3 to 0.4 mm); it takes 0.46 % of the length not drawn out of what is saved; one vessel of 0.22 mm left standing in one field of 50 |
| D18 | The terminal ring is laid, not grown: one closed chain of nodes on the declared outline, 1.5 um outside it; a vessel leaves it outward about every 110 um, at 35 to 70 degrees to the radius. The declared outline is the layer model's line and nothing moves it | D6 (ring between two rows of cells; outline moved by vessels and smoothed) | the prototype; the idea of a laid chain from version 2 (D6) | Ring one closed chain in sixteen of sixteen eyes; zone of the graph over the declared outline 1.008 +- 0.002; deepest vessel inside it 0.96 um (2.2 um at most on unseen eyes); no spokes and no second ring by the bands behind it (cos^2 to the radius 0.43 / 0.42 / 0.39 / 0.42) |
| D19 | The capillary-free zone beside an artery is a sleeve of its radius and the clearance of the eye, at which a tip ends; what the tip leaves regresses. None beside veins, none beside thin twigs | D7 (empty cells of the generator); keeps where the zone is and how wide | the prototype, after fitted's empty lane and version 2's 3.3 | Arteries of 20 to 30 um: 0.047 of the plateau within 20 um, 29.8 um a side (target 25 to 45; published 36 to 39); 6 mm field: 28.8 / 31.7 / 33.3 um for three classes; veins and twigs: half the plateau at 0 um; no fence. Cost: the superficial bed in its largest part 0.948 (0.938 on eight other eyes) for 0.95 asked |
| D20 | The superficial sheet is lowered under every drawn vessel it meets; drawn vessels in depth and their crossings as in D8, without the limits and the raised inner surface that version 2 added | amends D8 (rules 5 and 6 of 3.4 are not carried) and step 10 of 3.2 | units for the drawn vessels; the prototype for the sheet | Veins and twigs keep nothing away (0.81 to 1.0 of the plateau within 20 um of a vein). Open: 14.2 vessels per mm2 through the lumen of a drawn vessel, 6 of 623 crossings of an artery and a vein with lumens through each other |
| D21 | The beds meet the trees at the terminals and along their twigs: a pathway has a kind by the published shares; its places on the superficial bed lie on its twig, its hub and its venule of the intermediate bed beside its terminal, its collecting venule in the deep bed | D10 (lattice of places), D12 (feeding side of the deep bed), 5.1 and 5.2; D9 (the cut by flow) is not in the pattern and is under revision (4) | units, as the prototype carries it | No prototype has the lattice of places. What is built gives every vessel a way; flow is as uneven as in every design before (D28) |
| D22 | The intermediate bed is one net in plan; every strand keeps to one of two levels of the bed's thickness and every junction to one of the two; a strand whose level is not its junction's runs obliquely over 25 um | new | the prototype (its first version had two planes grown apart) | No centre outside the thickness that the layer model gives the bed, 0.3 % of the length with the lumen reaching outside; no lumen through the deep bed (two planes: 19 %, 38 %, 10.6 per field); 23.8 and 22.5 mm/mm2 in the two sparse eyes (12.6 and 15.1). Cost: loop 38 % over; closed in projection (0.96), not the steepest bed (17.1 against 22.1 degrees) |
| D23 | The deep bed converges on its collecting venules: the venule is laid as a fixed chain, with three short venules at either end; a tip heads half for the nearest point of the venule and half for the foot of its ascent | D12 (arterioles and venules along the mesh by counts) | sprouts; the lean to the foot from lobules by another rule | Collecting venules 4.33 per mm2, lumen 19.2 um; order towards the foot 0.67 / 0.64 / 0.63 / 0.62 (lobules 0.69 / 0.65 / 0.62 / 0.62); way to the venule over the straight distance 1.28 |
| D24 | A lumen is one number of the strand (the least hash of its pieces names it), a ripple along it, and a factor for what the strand gathers along ways of at most 0.30 mm; no lumen follows a solved flow | 5.3 (one lumen per role); keeps D13 | sprouts; the limit of the ways from the prototype | Lumen 6.48 / 6.68 / 6.72 um, SD 1.1 / 1.1 / 1.2; no lumen differs between two fields in 64 comparisons; a build with flow written has the lumens of a build without |
| D25 | A grown capillary has its course from its tip: a smooth own turn per step, the lean to an axis; the waviness of the tissue is added to every node; only vessels between beds and of the nerve fibre layer bow | D14 (curves through junctions, swing) | sprouts | Length over chord inside the target in all three beds |
| D26 | A field is built with a halo of 1.0 mm that is not saved. The removal (0.5 mm) and a way (0.30 mm) are bounded by their rules; growth has a reach that is measured, not proven | the reach table of 6.2 | the prototype | Farthest change with a smaller halo: 0.87 mm (lumens of the deep bed of eye 6007); with a halo of 1.5 mm what is saved is the default build piece for piece |
| D27 | Every choice of the pattern is a hash of whole numbers that name something in the tissue, under the stream numbers with which the pattern was built and measured; a place is named by its 1 um cell. The choices that the prototype took from seeded generators and from a sine of the place are hashes in the package | amends 6.1 | sprouts; the base | Same bytes from fresh processes; 144 records of two fields compared agree to the last bit. The base's hashes are the prototype's for equal stream numbers (checked, `v3/checks/c04_layers.py`) |
| D28 | Flow is not designed in this version. The solve is version 2's law with one reading added (an arterial root receives the demand of the tissue nearest to it); its numbers are reported; F3 to F8 are diagnostics that the pattern misses | 5.4's claim that flow is even; the gate of version 2's work package 7 | the measurers' solve | SD over mean of speed 1.41 / 1.10 / 1.04; 13.0 / 9.6 / 9.6 % of the length below a tenth of the mean; 4.5 % of venous roots give blood; 67.8 +- 16 mmHg needed where the tree has 46.8; with every lumen 6.5 um the spread stays (1.35) |
| D29 | The roles of the exchange format are what the pattern makes: twelve, the drawn vessels in two | D15 (thirteen roles of the specified wiring); the rest of the format stands as built | the prototype's eleven roles | The base states that its roles stand only until a generator of beds is in the package |
| D30 | The port is held against the prototype's networks of three eyes piece for piece, with the prototype's numbers fed in through the layer model, the plan and the generator of the nerve fibre bed | new | this version | Checked: the engine of the base grows eye 6001 to the node table that the prototype's eye has, bit for bit; the package's layers with the prototype's traits are the prototype's to the last bit (`v3/checks`) |

## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/retina/`. Type hints on everything, black at 94. "Built"
modules exist on the base with their tests; what the port changes in them is listed after the
names.

| Module | Holds | State | Imports from this list |
|---|---|---|---|
| `tissue.py` | randomness fixed in the tissue (6.1) | built; amended | - |
| `layers.py` | the layer model (section 2) | built; amended | `tissue` |
| `hemo.py` | blood (5.4) | built | - |
| `interchange.py` | files of format version 1 (1.3) | built; amended | - |
| `beds.py` | the growth of one planar bed from fields and places; knows nothing of the retina (3.1) | new | `tissue` |
| `wiring.py` | the plan of an eye: the drawn table, twigs and pathways (4, 5.1); in a field: the places of the pathways, the removal of dead branches, the ties of bare terminals (5.2, 3.2 step 11) | new | `tissue`, `layers`, `beds` |
| `fields.py` | the parameter dictionary of this work; what a bed reads of an eye in a box: drawn vessels in depth, outlines, lengths, depths, barriers, sleeves, axes (3.2 to 3.4) | new | `tissue`, `layers`, `wiring` |
| `nerve_fibre.py` | the generator of the bed of the nerve fibre layer behind its interface (3.6) | new | `tissue`, `layers`, `wiring`, `fields` (for the types of its request) |
| `capillaries.py` | one field: the order of 3.0, vessels between beds, courses, tables, layer grid, description, flow | new | all of the above |

No module imports from one below it in this table. Against version 2: `beds.py` holds a
grower in place of the two generators; `nerve_fibre.py` is a module of its own so that the
rule of 3.6 can be exchanged without touching the rest; `wiring.py` comes before `fields.py`
because the sleeves and the axes read the twigs of the plan, where version 2 had the plan read
the fields.

Public names; everything else is private to its module:

```
# tissue.py (built; the amendments are marked)
Box = tuple[float, float, float, float]      # x0, x1, y0, y1
STREAMS: dict[str, int]                      # amended: the names and numbers of 6.1
def seed_key(seed: int) -> np.uint64
def hash_u64(key: np.uint64 | np.ndarray, stream: int, *keys: np.ndarray,
             any_stream: bool = False) -> np.ndarray     # amended: the key may be an array of names
def hash01(key, stream: int, *keys, any_stream: bool = False) -> np.ndarray
def hash_normal(key, stream: int, *keys, any_stream: bool = False) -> np.ndarray
def rehash(names: np.ndarray) -> np.ndarray               # new: the finaliser once more on names
def cell_names(x: np.ndarray, y: np.ndarray, pitch: float = 0.001
               ) -> tuple[np.ndarray, np.ndarray]         # new: the cell that holds a place, int64
def trait(key: np.uint64, index: int) -> float
def lattice(key, stream, spacing, box, jitter) -> tuple[np.ndarray, np.ndarray, np.ndarray]
def square_lattice(key, stream, pitch, angle, box, jitter
                   ) -> tuple[np.ndarray, np.ndarray, np.ndarray]
def waves(key: np.uint64, stream: int, lengths: tuple[float, float], count: int = 24,
          component: int | None = None) -> tuple[np.ndarray, np.ndarray]   # amended: component
def noise(xy: np.ndarray, field: tuple[np.ndarray, np.ndarray]) -> np.ndarray

# hemo.py (built, unchanged)
MMHG, PLASMA
def relative_viscosity(diameter_um: np.ndarray, haematocrit: float | np.ndarray) -> np.ndarray
def conductance(radius, length, haematocrit, plasma: float = PLASMA) -> np.ndarray
def path_sum(parent: np.ndarray, cost: np.ndarray) -> np.ndarray
def solve(n_nodes: int, a, b, g, source, fixed, fixed_value) -> tuple[np.ndarray, np.ndarray]

# layers.py (built; the amendments are marked)
LAYER_PARAMS, LAYER_NAMES, BOUNDARIES, TRAITS
def parameters(params: dict[str, Any] | None = None) -> dict[str, Any]
class Layers:
    def __init__(self, seed, anat, engine_params, params=None, *, any_anatomy=False) -> None
    @classmethod
    def of_seed(cls, seed, engine_overrides=None, params=None) -> Self
    @classmethod
    def of_state(cls, state, params=None) -> Self
    seed: int;  anat: dict[str, Any];  params: dict[str, Any];  traits: dict[str, float]
    def thickness(self, x, y) -> dict[str, np.ndarray]   # mm: nfl, gcl, ipl, inl, opl, outer
    def boundaries(self, x, y) -> dict[str, np.ndarray]  # mm below the ILM: the ten of BOUNDARIES
    def inner(self, x, y) -> np.ndarray
    def fibre_axis(self, x, y) -> np.ndarray
    def zone_radius(self, theta, extra_um: float = 0.0) -> np.ndarray
    def zone_outline(self, count: int = 2880) -> np.ndarray
    def inner_edge(self, extra_um: float = 0.0, spacing: float = 0.032) -> np.ndarray   # new (2.4)
    def ring_noise(self, x, y) -> np.ndarray             # new: public, so that a subclass can give another
    def depth_noise(self, bed: int, x, y) -> np.ndarray  # new: likewise
    def single_sheet(self, x, y) -> np.ndarray           # new: the one sheet at the edge of the zone (2.2)
    def blend(self, bed: int, x, y) -> np.ndarray        # new: 0 on the single sheet, 1 where a bed has its own depth
    def bed_present(self, bed, x, y, sheet: int = 0) -> np.ndarray
    def bed_length(self, bed, x, y) -> np.ndarray        # amended: the power of the fill-in (2.2)
    def bed_depth(self, bed, x, y, sheet: int = 0) -> np.ndarray
    def vessel_depth(self, x, y, radius, vtype) -> np.ndarray
    def describe(self) -> dict[str, Any]

# beds.py (new)
GROW_NAMES: tuple[str, ...]                  # the rules of a tip that grow() and grow_bed() read (appendix)
BY_BED: tuple[str, ...]                      # those of them that hold the values of the three beds in turn
def rules(params: dict[str, Any], bed: int) -> dict[str, Any]   # the rules of one bed out of the dictionary
@dataclass
class Places:                   # what stands before a bed is grown
    xy: np.ndarray              # (n, 2) mm
    what: np.ndarray            # (n,) int8: 0 passing, 1 draining, 2 feeding
    port: np.ndarray            # (n,) bool: it lies on a vessel that tips may not approach otherwise
    node: np.ndarray            # (n,) int64: the node of the field's graph that it is; -1 for a new one
    links: pd.DataFrame         # fixed vessels between places: a, b (places), radius, kind, role, pathway
    tips: pd.DataFrame          # tips that leave places: place, angle (radians), free (steps), arm (steps
                                # that are a vessel of its pathway), attribute (row of `arms`, -1)
    arms: pd.DataFrame          # radius, kind, role, pathway: what the first steps of an arm are
@dataclass(frozen=True)
class Bed:                      # one grown bed
    x: np.ndarray;  y: np.ndarray;  depth: np.ndarray;  warp: np.ndarray    # (n,) nodes
    place_node: np.ndarray      # (places,) int64: the node of every place; -1 where no vessel came to it
    of_place: np.ndarray        # (n,) bool
    a: np.ndarray;  b: np.ndarray                # (m,) int64 pieces, in the order of creation
    radius: np.ndarray;  kind: np.ndarray;  role: np.ndarray;  pathway: np.ndarray   # (m,)
    name: np.ndarray            # (m,) uint64: the name of the piece in the tissue (1.3)
    strand: np.ndarray          # (m,) uint64: the name of its strand before the removal
    lean: np.ndarray            # (n,) mm: way to a draining place less way from a feeding place; 0 where one is none
    way_out: np.ndarray         # (n,) mm: way to a draining place; inf where there is none within reach
    on_edge: np.ndarray         # (n,) bool: an end of an innermost vessel (ring, border)
    dives: pd.DataFrame         # node, x, y, hx, hy: ends of tips that left the plane
    rises: pd.DataFrame         # node, x, y: ends of tips that joined the bed above
    innermost: np.ndarray       # (k, 2): the first vessel along rays from the fovea, or (0, 2)
    counts: dict[str, int]      # seeds, tips, fused, ended, pieces grown and kept, junctions split ...
def seeds(key: np.uint64, stream: int, box: Box, pitch: float,
          per_area: Callable[[np.ndarray, np.ndarray], np.ndarray], hard: float,
          jitter: float = 0.45) -> dict[str, np.ndarray]         # x, y, i, j, rank
def lattice_places(key: np.uint64, stream: int, box: Box, pitch: float, jitter: float = 0.45
                   ) -> dict[str, np.ndarray]                    # x, y, i, j, rank
def grow(key: np.uint64, box: Box, fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray],
         axis: Axis, barrier: Barrier, rules: dict[str, Any],
         second: dict[str, np.ndarray] | None = None, side_room: Field | None = None,
         can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None = None,
         stop: Mask | None = None) -> dict[str, np.ndarray]
def resolve_crossings(x, y, a, b, longest: float = 0.02, passes: int = 3
                      ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]
def split_junctions(x, y, a, b, exempt: np.ndarray | None = None, passes: int = 3
                    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]
def chains(n: int, a, b, hold: np.ndarray | None = None
           ) -> tuple[np.ndarray, int, np.ndarray, np.ndarray, np.ndarray]
def faces(x, y, a, b) -> tuple[np.ndarray, np.ndarray, np.ndarray]
def regress(x, y, a, b, held, fixed, rank, tiny: float = 6.0e-4, passes: int = 2) -> np.ndarray
def grow_bed(key: np.uint64, bed: int, box: Box, length: Field, depth: Field, barrier: Barrier,
             axis: Axis, places: Places, params: dict[str, Any], lumen: float, plateau: float,
             centre: tuple[float, float] | None = None, inner_limit: Callable | None = None,
             can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None = None,
             stop: Mask | None = None, warp: Field | None = None,
             node_depth: Callable | None = None) -> Bed
# Field = Callable[[x, y], values]; Mask = Callable[[x, y], bool array];
# Barrier = Callable[[x, y], (depth in the margin, out_x, out_y)]; Axis = Callable[[x, y], (ux, uy, coherence)]

# nerve_fibre.py (new; 3.6)
@dataclass(frozen=True)
class NerveFibreRequest: ...    # what a generator of the bed is given (3.6)
@dataclass(frozen=True)
class NerveFibreBed: ...        # what it returns (3.6)
def radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed     # the rule that is carried

# wiring.py (new)
class EyePlan:                  # what is decided once for an eye; no field enters it (4, 5.1)
    seed: int
    layers: Layers
    anat: dict[str, Any]        # the landmarks, as the node table carries them
    table: pd.DataFrame         # the drawn table: x, y, parent, radius, vtype, site, node (the row of the
                                # node table that the row is, -1 for one that a rule made), children,
                                # twig (the terminal whose twig the row lies on, -1), flow (mm3/s)
    pathways: pd.DataFrame      # one per terminal: terminal (row), vessel (1, 2), kind (letters of S, I, D),
                                # widened (bool), flow (mm3/s), x, y, begin_x, begin_y (where its
                                # collecting venule begins), name (int64)
    @classmethod
    def of_eye(cls, state, nodes, params=None, layers=None, drawn_rule=None) -> Self
                                # what eye_plan calls; a subclass inherits it and may give other draws
    def twig(self, terminal: int) -> np.ndarray          # rows from the terminal upward
    def artery_on_top(self, x: np.ndarray, y: np.ndarray) -> np.ndarray      # per crossing (3.4)
    def warp(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]   # two noises (3.2)
    def course_draws(self, x: np.ndarray, y: np.ndarray) -> np.ndarray       # (n, 4) in [0, 1) (3.2)
DrawnRule = Callable[[pd.DataFrame, Layers], pd.DataFrame]                  # section 4
def eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None,
             layers: Layers | None = None, drawn_rule: DrawnRule | None = None) -> EyePlan
def superficial_places(plan, drawn, fields, params) -> tuple[Places, dict[str, Any]]
def intermediate_places(plan, drawn, fields, arrivals: pd.DataFrame, params
                        ) -> tuple[Places, dict[str, Any]]
def deep_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[str, Any], params
                ) -> tuple[Places, dict[str, Any]]
def dead_branches(n: int, a, b, may_go, stays, drawn_node, vtype, x, y, reach: float
                  ) -> tuple[np.ndarray, dict[str, Any]]         # which pieces go, and a record
def bare_terminal_ties(...) -> pd.DataFrame                      # 5.2, item 4

# fields.py (new)
PARAMS: dict[str, Any]                                   # the second table of the appendix
def parameters(params: dict[str, Any] | None = None) -> dict[str, Any]
@dataclass(frozen=True)
class Drawn: ...                # the drawn vessels of a box in pieces, with depth, sleeves, crossings (3.4, 3.3)
def drawn(plan: EyePlan, box: Box, params: dict[str, Any]) -> Drawn
class BedFields:                # what the beds read of an eye in one box (3.2)
    def __init__(self, plan: EyePlan, drawn: Drawn, box: Box, params: dict[str, Any]) -> None
    near_fovea: bool
    outline: np.ndarray                                  # the declared outline, a closed polygon
    def outside(self, bed: int, x, y) -> np.ndarray      # mm beyond the inner edge of a bed (1: the outline)
    def exists(self, bed: int, x, y, extra: float = 0.0) -> np.ndarray
    def length(self, bed: int, x, y) -> np.ndarray       # mm/mm2 asked, read on the lattice of 20 um
    def depth(self, bed: int, x, y) -> np.ndarray        # beds 1 (lowered under drawn vessels) and 3
    def intermediate_depth(self, x, y, a, b, strand, strand_name, end_a, end_b, held) -> np.ndarray
    def barrier(self, bed: int, x, y) -> tuple[np.ndarray, np.ndarray, np.ndarray]
    def rim(self, bed: int, x, y) -> tuple[np.ndarray, np.ndarray, np.ndarray]     # beds 2 and 3
    def in_sleeve(self, x, y) -> np.ndarray
    def axis(self, bed: int, x, y) -> tuple[np.ndarray, np.ndarray, np.ndarray]    # read on the lattice
    def set_collecting(self, points: np.ndarray, feet: np.ndarray, swirl: np.ndarray) -> None
    def warp_share(self, x, y) -> np.ndarray

# capillaries.py (new)
PARAMS, parameters                                       # those of fields.py, given again here
def eye_layers(state: dict[str, Any], layer_params: dict[str, Any] | None = None) -> Layers
def check_field(state: dict[str, Any], centre: tuple[float, float], side: float,
                params: dict[str, Any]) -> float
def network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float, float], side: float,
            params: dict[str, Any] | None = None, layers: Layers | None = None,
            plan: EyePlan | None = None, flow: bool = False,
            nerve_fibre_bed: Callable[[NerveFibreRequest], NerveFibreBed] | None = None
            ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
            # nodes, segments, meta, layer grid: the four files of 1.3

# interchange.py (built; amended in its roles, 1.3)
def save(prefix, nodes, segments, meta, layer_grid) -> None
def load(prefix) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
def validate(nodes, segments, meta, layer_grid=None) -> None
```

**What the port changes in the built modules** (work package A, section 9). Each is a change
that the base expects: it marks these parts as standing "only until a generator of beds is in
the package".

- `tissue.py`. (1) `hash_u64`, `hash01` and `hash_normal` take as `key` the key of an eye or
  an array of unsigned 64-bit names that a hash made: the name of a bed, of a tip or of a
  strand is the key of the numbers that belong to it (today an array is refused with
  `TypeError`). (2) `STREAMS` gets the names and the numbers of 6.1; its numbers are then no
  longer consecutive, and the five streams of the layer model keep theirs. (3) `rehash(names)`
  is the finaliser of splitmix64 applied once to unsigned 64-bit names, and `cell_names` the
  cell of a square lattice at absolute coordinates that holds a place. (4) `waves` with a
  `component` takes the keys (component, wave number, draw) with the draws 0 (wavelength), 1
  (direction), 2 (phase), where without one it takes (wave number, draw) with the draws 1
  (direction), 2 (phase), 3 (wavelength) as today; the noises of the pattern were built with
  the first.
- `layers.py`. (1) The fill-in: `bed_length` raises the share of 2.2 to a power per bed
  (`rise_power`, new) in place of the square root. (2) Defaults: `length_svp`, `length_icp`,
  `length_dcp` 26.9, 23.6, 21.7; `rise_svp`, `rise_icp`, `rise_dcp` (0.30, 60, 0), (0.25, 60,
  2), (0.25, 60, 32); `icp_blend` (2, 30). (3) Five small public methods, so that the pattern
  reads no private member: `inner_edge` (2.4), `ring_noise`, `depth_noise`, `single_sheet`
  and `blend` (2.2). (4) The trait `ring_phase` gets its reader (2.4); `lattice_angle` is
  struck from `TRAITS` (the lattice of places is gone, and nothing ever read the number, so
  index 17 is free for a later trait). The layers of an eye change only through (1) and (2),
  which change no thickness.

  What becomes of everything that the base marks as standing "only until a generator of beds
  is in the package": the 42 streams are replaced by those of 6.1; `ring_phase` is kept and
  read; `lattice_angle` is struck; the square root of the fill-in becomes a power per bed;
  the plateaus are changed to the measured lengths; the thirteen roles become twelve (1.3);
  the fourteen keys of the description are kept, with `moved_by_vessels` always None; the
  five targets A4, A6, D6, H3 and H4 are reworded (7).
- `interchange.py`: the roles and what follows from them (1.3).
- `vnv/capillary_anatomy.py`: the roles by their new names; the five targets that the base
  marks as conditions of the first design (A4, A6, D6, H3, H4) are reworded as section 7 has
  them.

`parameters()` of `layers` and of `fields` merge overrides into the defaults and raise
`ValueError` for a name that the defaults do not have, for a value of another kind than its
default and for a list of another length, as `plexus.parameters` does. Every parameter is a
number or a flat tuple of numbers, so that `CONFIGURATION_DEFAULTS` and the checks of the
components can be generated from the two dictionaries; a rule that differs between the beds
is a tuple in the order superficial, intermediate, deep, and a switch is 0 or 1. The second
dictionary is defined in `fields.py` and given again by `capillaries`, where a user looks for
it.

**The layer model of an eye, and how a local change gets in** (from version 2; built in its
first half). `eye_layers(state, layer_params)` is `Layers.of_state(state, layer_params)`; for
an eye that is not grown, `Layers.of_seed(seed, engine_overrides, layer_params)`. `eye_plan`
and `network` take a `Layers` object; with `None` they make the default one. A region without
capillaries of one bed, or any other change that a number cannot express, is asked for with a
subclass of `Layers` that overrides `bed_present` or `bed_length`; the plan and the field are
then both made from that object. When `network` is given a plan, it uses `plan.layers`; a
`layers` argument whose `describe()` differs from the plan's raises `ValueError`. Untested
with the grown pattern: `bed_length` acts on growth through the seeds and the drive, and what
a hole in it does to a bed has not been built.

**Which fields can be built** (from version 2, as it stands there; the grown pattern was built
and measured on fields of 3, 4 and 6 mm within 0.5 mm of the fovea only). `check_field` raises
`ValueError` when a corner of the field with its margin lies outside the finely meshed part of
the retina less `fine_inset`: with (a, b) = `fine_axes` of the engine, the four corners (x, y)
of field + margin must have hypot(x / (a - 0.2), y / (b - 0.2)) <= 1. It returns the least
distance from the saved square to the edge of the fine part, which `network` writes to
`meta["field"]["to_fine_edge"]`. The halo is not tested. Accepted with the default engine: the
four standard fields (3 and 6 mm at the fovea; 4.5 mm on the disc; "the temporal field", 3 mm
at (-4.24, 4.24)), a 6 mm field on the disc and a 12 mm field at the fovea; refused: a 12 mm
field centred between fovea and disc. A field on the disc and the temporal field have rules in
the pattern (the bed ends at the disc; on the nerve head a pathway has the superficial kind
only) that no measurement has seen: test 60 builds them, and the report of work package I
measures them.

Engine entries used, and only these: `state["seed"]`, `state["pts"]`, `state["anat"]`,
`state["params"]`, `plexus.parameters`, `plexus.eye_anatomy`, `plexus.avascular_zone_radius`,
`plexus.site_demand` (all on the base), the node table, `geometry.diameter_um` and
`geometry.parameters` (only to say a lumen in um in reports). No private function of the
engine and no copied constant of it.

### 1.2 What is deterministic

1. The same seed, engine parameters, geometry parameters, parameters of this module and field
   give the same four files, byte for byte, in the same numerical environment. From the
   prototype: the same bytes from fresh processes under three values of `PYTHONHASHSEED`.
2. Two fields of one eye agree where they overlap, margins included: every piece of the
   smaller that lies in what the larger saves is a piece of the larger with the same two ends,
   the same lumen and the same labels, **to the last bit** in one numerical environment. From
   the prototype: 144 records of two fields compared on twelve eyes (concentric, shifted, at
   an odd centre; field proper and what is saved), in each the largest distance between
   matched ends 0.0 mm and the largest difference of a lumen 0. The flow of a piece is not
   part of this rule (5.4).
3. In another numerical environment (another code path of numpy or of the C library): **from
   version 2 and untested for this pattern.** The node table itself differs there in its last
   digits (CLAUDE.md of the package), so a network cannot be the same to the bit. What is
   asked: the same rows with the same labels, places within 1e-9 mm, lumens within 1e-12 mm.
   What can break it: a choice that a last digit decides. The pattern has three kinds of
   them, each with a probability of the order of 1e-12 per choice: the 1 um cell that names a
   place (a coordinate within a last digit of a whole number of um), a threshold on a
   distance or on a depth in a margin, and two lengths that agree to the picometre at which
   they are rounded. Test 48 of version 2 (the same rows with another set of processor
   instructions) stays; it has not been run on the pattern.
4. Nothing reads or advances the generator of the engine; the growth state, the node table and
   numpy's global generator are the same before and after a call. No existing eye changes.
5. No lumen, no place and no vessel follows from a solve of flow. From the prototype: a build
   that writes flow has the pieces, lumens and labels of a build that does not (140,123
   pieces).

### 1.3 The network: exchange format, version 1

The format is built (`interchange.py`; its docstring and `docs/model.md` 12.4 are its
definition): four files, nodes in the order of (x, y, depth) rounded to 1 nm, segments in the
order of (a, b), a piece in the files when its middle rounded to 1 nm lies in the closed
square of field and margin, a piece of the node table running from the side of the parent to
the side of its row, eleven surfaces on a grid of 20 um. This section states what the port
changes in it and what the port has to supply. No network has been written in the format, so
by the base's own rule these changes need no new version number.

**The rules that the built format added to version 2's text**, all of which a network of the
port has to keep (`interchange.validate` refuses a network that breaks one, by the name of the
rule and the first row):

- a row of the node table is one node of the network (`tree_node` names no row twice), and the
  pieces of one row have one role, one kind and one pathway;
- a piece of the node table runs from the side of the parent (`a`) to the side of its row
  (`b`), so its `a` is never that row and its `b` no other row; every other piece has a < b;
- no piece is without length, no two nodes are joined twice, and every node is an end of a
  piece;
- a table in other units is refused: no depth outside -0.3 to 1.5 mm, no radius above 0.2 mm;
- `speed` is abs(flow) / (pi radius^2) to 1e-9 of it, and NaN where the flow is;
- `strand` is 0 or more on a piece that is not drawn and -1 on a drawn one; `tree_segment` the
  reverse;
- the surfaces of the layer file are in their order from the inside at every grid point, the
  inner surface is nowhere below 0 and no border above it; the grid has steps of 0.02 mm and
  covers field and margin;
- the description holds only what a JSON file gives back as it is, has its fourteen keys, the
  field with its five lengths, and both outlines of the zone as 180 pairs every 2 degrees; a
  network that holds a piece of the terminal ring has `outline_mm`;
- a table is written without an index; `load` names a file that is missing or damaged, runs
  nothing that a file holds, and refuses a prefix that is a directory.

**Roles.** `ROLES`, `ROLE_KINDS` and `ROLE_BEDS` become:

| Role | Name | `kind` | `bed` | In the prototype's files |
|---|---|---|---|---|
| 0 | drawn vessel | 1 or 2, as its row | 1 | role 0 off a twig |
| 1 | drawn vessel of a twig | 1 or 2, as its row | 1 | role 0 on a twig |
| 2 | arteriole of a bed | 1 | 0 to 3 | 1 "precapillary arteriole" |
| 3 | venule of a bed | 2 | 0 to 3 | 2 "postcapillary venule" |
| 4 | arteriole between beds | 1 | 4 | 6 "descending arteriole" |
| 5 | venule between beds | 2 | 4 | 7 "ascending venule" |
| 6 | collecting venule of the deep bed | 2 | 3 | 5 |
| 7 | capillary of a bed | 3 | 1 to 3 | 3 "capillary" |
| 8 | terminal ring | 3 | 1 | 4 |
| 9 | innermost capillary of a deeper bed | 3 | 2, 3 | 10 "border arcade" |
| 10 | radial capillary of the nerve fibre layer | 3 | 0 | 9 |
| 11 | capillary between beds | 3 | 4 | 8 |

`TREE_ROLES` = (0, 1); a capillary is a piece of the roles 7 to 11, whatever its lumen; "vessel
of bed b" is a piece with that `bed`. `kind` follows from `role`. An arteriole or a venule of a
bed (roles 2 and 3) is one of four things: the first steps of an arm of a pathway (5.1), a
grown strand that is at least 1.196 times wider by what it gathers (3.1, step 9), a tie of a
bare terminal to the superficial bed (5.2), or the tie of a radial capillary to a drawn vessel
on the nerve head (3.6). Roles 0 and 1 differ by the twig alone until section 4 is decided;
the pieces of one row have one role. A reader that asks for "the drawn arterioles and venules"
takes both.

**`pathway`** is the name of the pathway that a piece belongs to and -1 where it belongs to
none. A piece of role 1 has the pathway of its twig; a piece of roles 2 to 6 has one when it
was made for a pathway (an arm, a vessel between beds, a collecting venule) and -1 when it
was grown wide or ties a bare terminal. (`interchange` today demands a pathway of every piece
of roles 1 to 8 and of no other; that check becomes: -1 or a number from 0 up; -1 for roles 0
and 7 to 11.)

**Names in the tissue**, from which `strand`, `pathway` and every hashed choice follow.
- A seed, a place of the second wave and a point of any lattice: its two indices.
- A place of a pathway or on a drawn vessel, a junction, the middle of a piece: its 1 um cell.
- A node of the chain of the ring: its number k round the outline (3.2, step 4).
- A bed: the hash of (eye, stream `bed`, its label). A tip: the hash of what made it (3.1).
- A piece of a grown bed: the hash of (bed, stream `lumen`, the 1 um cell of its middle as it
  was grown, before the waviness). A vessel between beds or a tie: the hash of (eye, stream
  `strand`, its role, the 1 um cells of its two ends in the order of the format). A piece of a
  radial capillary: the name that its generator gives (3.6).
- `strand`: the vessel between two junctions of the **finished** network, a junction being a
  node of a drawn vessel or a node at which other than two pieces that are not drawn meet.
  Its number is the least name of its pieces, shifted right by one bit (not negative). It is
  the same in every field because the finished network is (1.2, rule 2). The lumen of a
  strand was given before the removal of dead branches (3.1, step 9), so a strand of the
  finished network can be made of two strands of growth and then has two lumens.
- A pathway is named by the hash of (stream `pathway`, vessel type, tissue site of its
  terminal), shifted right by one bit; a terminal without a site (-1) takes the site of the
  first row with one on its way to the root. `eye_plan` raises `ValueError` if two pathways
  of an eye come to one name. (The prototype numbers pathways by the position of the terminal
  among the terminals, and draws the kind of a terminal without a site by its row number
  modulo the number of sites.)

**Description.** The fourteen keys of `DESCRIPTION_KEYS` stay. What the port writes:
`field.built_beyond` is the halo. `avascular_zone`: `outline_mm` is the polygon through all
nodes of the chain of the ring, each where the waviness puts it (the chain is laid by a rule
of the eye, so the whole polygon can be written also by a field that holds a part of it), and
None for a network that saves no piece of the ring; `ring_outline_deg_mm` the
declared outline and `smooth_outline_deg_mm` the smooth contour, each read every 2 degrees;
`moved_by_vessels` None (nothing moves the outline, D18). `pathways`: one entry per pathway
with its terminal in the built box (`key`, `vessel`, `kind`, `widened`, `x`, `y`,
`flow_mm3_s`). `collecting_venules`: the foot of the ascent and its pathway. `crossings`:
place and `artery_on_top`. `removed`: the record of the removal (3.2, step 11). `flow`: 5.4.
`parameters`: both dictionaries in force and `Layers.describe()`. `provenance` as
`network.provenance` gives it.

**Layer file.** The grid is that of the format, at absolute coordinates so that two fields
share their points: x = 0.02 k for the whole numbers k from floor((cx - half) / 0.02) to
ceil((cx + half) / 0.02), half = side / 2 + margin; y likewise. The ten boundaries are
`Layers.boundaries` and `z_ilm` is 0 everywhere (3.4, rule 5). (The prototype writes six
surfaces over the built box from its corner, with Bruch's membrane under the name `z_rpe`.)

`speed` is the mean over the lumen; red cells run in a column inside a cell-free layer:
`speed_of_red_cells = abs(flow) / (pi (radius - 0.0009)^2)` (from version 2).

## 2. The layer model (built; from units)

The layer model is package code with tests (`layers.py`, `docs/model.md` 12.2). 2.1 and 2.3
are version 2's text, with the two places corrected in which the base departs from it (the
distance from the external limiting membrane to Bruch's membrane, which the base fitted to
its source again, and the blend of the sheets of bed 0, 20 um where version 2 had 10). 2.2
and 2.4 are rewritten for the grown pattern. With the traits of one eye given, the built model
returns the layers of the prototype's model to the last bit: every thickness, every boundary
of the inner retina and the lines about the fovea (`v3/checks/c04_layers.py`: 25,000 places
and 720 directions in each of three eyes; largest difference 0.0). The traits themselves are
others (2.3).

### 2.1 Thicknesses

For a point (x, y): r = hypot(x, y), theta = atan2(y, x) (0 is nasal). R_e(theta) =
`plexus.avascular_zone_radius(anat, theta)`; R_0 = `engine_params["faz_radius"]` (0.42).
Traits in *italics* are those of 2.3.

- **Size of the pit.** sigma(theta, r) = 1 + (*pit_width* R_e(theta) / R_0 - 1) exp(-(r / 1.0)^2):
  the pit is as wide and as oval as the zone that growth kept free.
- **Ganglion cell (gcl), inner plexiform (ipl), inner nuclear (inl), outer plexiform (opl)
  layer**, in um: with u = (r / (rho sigma))^gamma, A = 1 + h1 cos(theta) + h2 cos(2 theta),
  D = far + (1 - far) / (1 + exp((r - mid) / width)), residue = *pit_floor* exp(-(r / (0.33 sigma))^2):

  t = *layer_scale* [a u e^(1 - u) + b A D (1 - e^(-u))] + q residue

  | | a | b | rho | gamma | far | mid | width | h1 | h2 | q |
  |---|---|---|---|---|---|---|---|---|---|---|
  | gcl | 25.8 | 44.4 | 0.840 | 1.79 | 0.30 | 3.6 | 1.3 | 0.055 | 0.007 | 0.30 |
  | ipl | 28.5 | 24.4 | 0.999 | 1.55 | 0.62 | 5.0 | 1.6 | -0.005 | 0.073 | 0.25 |
  | inl | 17.6 | 33.2 | 0.659 | 1.68 | 0.45 | 7.3 | 0.7 | 0.036 | 0.006 | 0.25 |
  | opl | 14.9 | 27.7 | 0.604 | 1.67 | 0.65 | 6.0 | 1.5 | -0.022 | -0.019 | 0.20 |

- **Nerve fibre layer (nfl)**, in um. c = disc centre, f = -c / |c| (unit vector from the disc
  to the fovea), v = (x, y) - c, d = |v|, d_e = max(d, 0.85 disc radius). phi = atan2(across,
  along) with along = v . f / d and across = (f_y v_x - f_x v_y) / d: 0 is temporal, +90 degrees
  superior. lean = 15 degrees per mm of max(d_e - 1.7, 0). Two bells, superior and inferior:
  B_s = exp(8 (cos(phi - c_s) - 1)), B_i = exp(8 (cos(phi + c_i) - 1)), with c_s = max(88.3 +
  *hump_shift_superior* - lean, 43.8) degrees and c_i likewise with the inferior shift.
  profile = 70.5 + 9.2 (1 - cos phi) / 2 + 91.9 B_s + 109.0 B_i.
  power = 1.106 + 0.433 (1 - cos phi) / 2 (1 - min(B_s + B_i, 1)).

  t = *nfl_scale* max(profile (1.7 / d_e)^power exp(-(max(d - 5.5, 0) / 4.0)^2), 9.0) (1 - exp(-(r / (0.932 sigma))^1.6))

- **Outer retina** (`outer`: OPL/ONL border to Bruch's membrane), um:
  150 - 22 (1 - exp(-(r / 3)^2)) + (*outer_centre* - 150) exp(-(r / (0.62 sigma))^1.6).
- **Inside the outer retina** (new in version 2; an instrument reads these, the beds do not).
  E(r) = 77 + 14 exp(-(r / 1.0)^2) um is the distance from the external limiting membrane to
  Bruch's membrane (Najeeb 2022: the total less the sum of the layers of the same table is 89.2 um
  in the centre, 81.6 in the inner ring, 77.4 in the outer ring; fitted again on the base). With N = `outer` - E, the outer
  nuclear layer with Henle's fibres:
  z_hfl_onl = z_opl_onl + 0.36 N; z_elm = z_opl_onl + N; z_ez = z_elm + 0.31 E; z_rpe = z_bm -
  0.25 E; z_bm = z_opl_onl + `outer`.
  The three shares are the proportions of the instrument prototype's flat layers (25 of 69,
  25 of 80, 20 of 80 um) and are **assumed**: no table of these sublayers was verified. The
  last one decides where the Zeiss slab rule cuts (7, target K1; question 4).
- **Boundaries** of the inner layers are the running sums from the ILM; `inner` = `z_opl_onl`.
- **Direction of the nerve fibres** (from growth, whose bed of the nerve fibre layer uses it):
  with p = (x, y) - c, q = (x, y) - (-8, 0), w = 1 - smoothstep((x - (c_x - 2)) / 3):
  e = p / |p|^2 - w q / |q|^2 - 0.08 (x, y) / r^2; the axis is atan2(e_y, e_x): field lines of a
  source at the disc and a sink far along the raphe, pushed round the fovea, radial nasal of the
  disc.

Sources of the constants: fitted by the units designer to Najeeb 2022 (sector means of eyes
under 30), Gabriele 2007 (ring at 1.7 mm), Jia 2017 (48 um on the arcades at 5 to 5.5 mm), Lavia
2020 (separations out to 8 mm), Chui 2014 (66 to 68 um at the edge of the zone). Checked in E7:
rms error 1.56 um over the 40 ring sectors of five layers, largest 3.8 um (nfl, inner nasal).

### 2.2 Where each bed is, how much of it is asked for, and how deep

Three things are said of a bed at a place p, by three methods of `Layers` (built):
`bed_present(b, p)`, whether the bed is there at all; `bed_length(b, p)`, the length of vessel
per area that is asked for, L_b(p), with a value at every place; and `bed_depth(b, p)`. The
grown pattern reads the second and the ingredients of the third. Where a bed ends it reads as
a polygon (2.4, item 3), because growth needs the distance from an edge and not only the side
of it.

F(r) = smoothstep((r - 0.9) / 0.6): 0 on the foveal slope, 1 where its rules no longer apply
(`foveal_reach`). `inner_um` is the inner retina in um. n_1, n_2, n_3 are tissue-fixed noises of
unit variance, one per bed (wavelengths 0.06 to 0.25 mm; `Layers.depth_noise`). d_c is the
distance from the disc centre in disc radii.

**How much.** For beds 1 to 3:

L_b(p) = `length`_b x *density* x *density_bed*_b x fall_b(p) x g_b(p)^`rise_power`_b

- `length_svp`, `length_icp`, `length_dcp` = 26.9, 23.6, 21.7 mm/mm2: the lengths measured at
  2 mm nasal (Chan 2012). They are what growth is asked for; what it leaves is calibrated by
  the drive of each bed (3.1, step 2). (Version 2 and the base: 28.0, 26.0, 22.5, the values
  of the honeycomb.)
- fall_1: 1 to 2.5 mm, 0.77 at 4, 0.50 at 8, 0.36 at 10, 0.30 from 13 mm; fall_3: 1 to 2.5 mm,
  0.88 at 4.5, 0.79 at 8, 0.66 at 10, 0.60 from 13 mm; linear between (Lavia 2020,
  Torres-Villaros 2026). fall_2 = exp(-(e / 0.685)^2.2), e = hypot(x / a_x, y / a_y) with a_x =
  7.9 mm temporal of the fovea (x < 0) and 10 mm nasal, a_y = 8.5 mm superior (y > 0) and 7.0
  mm inferior.
- **The fill-in.** g_b = least + (1 - least) smoothstep((inner_um - *t_crit* - start) / span),
  then g_b + (1 - g_b) F, with (least, span, start) = `rise_svp` (0.30, 60, 0), `rise_icp`
  (0.25, 60, 2), `rise_dcp` (0.25, 60, 32) and `rise_power` = (0.75, 0.5, 0.5). Version 2 had
  (0.15, 45, 0), (0.4, 40, 20), (0.4, 40, 32) with the square root of a mesh of cells for
  every bed. Set on: the superficial values on eyes 6001 to 6008 against the published profile
  near the zone (targets B2, B3); the two deeper beds on pictures of deep slabs beside real
  scans (a hollow with a soft edge) and on the published width of the intermediate zone (522
  +- 120 um). Measured: beds 1 and 2 at 300 to 400 um 34.6 +- 9.6 mm/mm2 (35 +- 20 % asked);
  the first 200 um over the plateau 0.89 +- 0.06 (0.78 +- 0.08 asked: near).
- The pattern multiplies L_b by two fields of its own, a patchiness and, for the superficial
  bed, a dip round the zone (3.2, step 5).

For bed 0 `bed_length` is as built: all sheets together 30 (1 - exp(-(nfl_um - 17.9) / 24)),
0 below 17.9 um. The rule of 3.6 reads it; the rule that the port carries in its place has a
count of its own.

**Where.** `bed_present` is as built: bed 1 outside the outline of the zone, beds 2 and 3
outside the smooth lines on which the inner retina is `rise_icp[2]` = 2 um and `rise_dcp[2]` =
32 um thicker than *t_crit*, all three outside `disc_edge` = 1.0 disc radius; bed 0 as in 3.6.
Beds 2 and 3 are present everywhere outside their line, also where the retina far from the
fovea is thinner than that. The pattern does not ask `bed_present`. Its edges are the polygons
of 2.4 with a ragged margin (3.2, steps 3 and 7), which lie within the wobble of the smooth
lines; at the nerve head it has three numbers of its own: no tip enters within 0.98 disc
radii, a pathway whose terminal lies within 1.02 has the superficial kind only, and no place
of a deeper bed lies within 1.03. A subclass of `Layers` that takes a bed away from a region
has to lower `bed_length` there, which is what growth reads (untested).

**Where a bed is too thin to be grown.** No seed stands and no place of the second wave sends
a tip where L_b < `least_length` = 3 mm/mm2 (3.1); tips still grow in from beside. A pathway
meets the intermediate bed only where fall_2^2 > 0.04 (e < 0.85: 7.0 mm on the
temporal-superior diagonal). Within the fine part of the retina only the intermediate bed
comes that low: its asked length is below 3 mm/mm2 from about e = 0.95. What the grown bed
looks like there has not been built: every field measured lies at the fovea (target C3: not
measured for this pattern).

**How deep.**

| Bed | Depth |
|---|---|
| nerve fibre layer (0) | as built: with s_1 and s_2 the ramps of 20 um about 62 and 125 um of layer, sheet 0 at 0.62 - 0.24 s_1 - 0.11 s_2 of the layer, sheet 1 at 0.78 - 0.23 s_2, sheet 2 at 0.83; never above 10 um under the ILM nor below 4 um above the NFL/GCL border. The rule that the port carries has a level of its own (3.6) |
| superficial (1) | level = clip(0.15 + 0.75 smoothstep((gcl_um - 15) / 25) + 0.18 n_1, 0.1, 1.05); sheet = z_nfl_gcl + level gcl; depth = (1 - w_1) `one` + w_1 sheet. This is `bed_depth(1)`; the pattern lowers it under drawn vessels (3.2, step 2) |
| intermediate (2) | the bed has a thickness: from top = z_gcl_ipl + 0.6 ipl to bottom = z_ipl_inl + 0.45 inl (`icp_limits`). `bed_depth(2)` is a line in it, z_ipl_inl + (1.5 + 5 n_2) um held between the two; the pattern puts every node on one of two levels between them (3.2, step 8) and reads `single_sheet`, `blend(2)` and `depth_noise(2)` |
| deep (3) | z_inl_opl + (-1 + 2 n_3) um |

- `one` = `single_sheet` = (z_ipl_inl + z_inl_opl) / 2: at the edge of the zone there is one
  sheet, in the middle of the inner nuclear layer, and the superficial and the intermediate bed
  converge on it; the intermediate bed lies `one_offset` = 2 um above it there.
- `blend(b)`: w_1 = max(smoothstep((inner_um - *t_crit*) / 45), F); w_2 = max(smoothstep((inner_um
  - *t_crit* - 2) / 30), F) (`icp_blend`; its first number is the start of `rise_icp`, and the
  two are changed together); w_3 = 1.
- Measured: depths by the bed's own vessels are not among the rows of the second measurement;
  the intermediate bed lies inside its thickness (no centre outside beyond 1.5 mm), and 15 %
  of its length (9 to 21 % by eye) lies above z_ipl_inl - 9 um, the lower border of one
  device's superficial slab (10, risk 6).

On the nerve head (d_c <= 1.0) there is no bed but bed 0, which reaches in to d_c = 0.55; in
the cup there is none.

### 2.3 Traits, and why no existing eye changes

A trait is `tissue.trait(key, index)`: a standard normal number from the hash of (seed, stream
"traits", index), clipped to [-2, 2], as the engine clips its own. The index of a
trait never changes and a new trait gets a new index. Nothing is drawn from the engine's
generator, so `plexus.run(seed)` and the node table are bit for bit what they were (tested).
The landmarks come from the state, or from `plexus.eye_anatomy(seed)` for an eye that is not
grown.

| Index | Trait | Distribution (z: the normal number) | Source |
|---|---|---|---|
| 0 | `pit_width` | exp(0.085 z) | pit diameter SD (Dubis 2012); with the engine's zone it gives the SD of zone area |
| 1 | `t_crit` (um) | 67 + 9 z | Chui 2014 |
| 2 | `pit_floor` (um) | clip(8 - 8 size + 4 z, 0, 40), size = (ln(`anat["eye"]["faz_radius"]` / R_0) + 0.085 z_0) / hypot(`engine_params["faz_radius_sd"]`, 0.085), z_0 the normal number of trait 0 | central thickness against zone (Shiihara 2018) |
| 3 | `outer_centre` (um) | 222 - 9 size + 8 z | same |
| 4 | `layer_scale` | exp(0.05 z) | Najeeb 2022 |
| 5 | `nfl_scale` | exp(0.07 z) | Gabriele 2007. Units has 0.10; E7: its nfl varies 1.5 times as much between eyes as Najeeb's. 0.07 is untested |
| 6, 7 | `hump_shift_superior`, `_inferior` (degrees) | 9 z | assumed |
| 8 | `density` | exp(0.10 z) | CV 0.10 in vivo (Pinhas 2014). Units has 0.08 and measures 0.064 between 8 eyes; mesh and growth have 0.10 and measure 0.12 |
| 9 to 12 | `density_bed` (beds 0 to 3) | exp(0.05 z) | assumed |
| 13 | `lumen` (um) | 6.5 exp(0.06 z) | between adaptive optics (4.3 to 7.3) and An 2020 (6.9 ± 0.9); see 5.3 |
| 14 | `free_zone` (um) | 30 exp(0.20 z) | Balaratnasingam 2018; subject means of Arthur 2019 |
| 15 | `blood_flow` (uL/min) | 46 exp(0.18 z) caliber^2.8, caliber = `anat["eye"]["caliber"]` | 12 flow studies (33 to 49); Riva 1985 for the power |
| 16 | `ring_phase` | uniform 0..1 (the hash itself) | - |
| 17 | `lattice_angle` | uniform 0..pi/2 | - |

Not varied: age, sex, axial length; two eyes of one person are unrelated (owner's question 9).

**The eyes of the package are not the eyes that were measured.** The prototype drew its traits
from a generator seeded by the eye, with three other definitions: *density* exp(0.08 z),
*nfl_scale* exp(0.10 z), *lumen* 6.6 exp(0.06 z). The package draws them from hashes, with the
definitions of the table. So seed 6001 of the package is another eye than seed 6001 of the
prototype (critical thickness 61.3 against 71.4 um, density 0.90 against 1.16, lumen 7.12
against 6.56 um), and what was measured on eight eyes holds for the pattern, not for a seed.
Two consequences that are computed, not measured: the lumens of the package are 1.5 % narrower
in the mean (6.5 for 6.6), and the length per area varies more between eyes (0.10 for 0.08 in
the logarithm). Work package I measures eight eyes of the package again. The reference test
gives the package the prototype's traits (8.1). `ring_phase` (index 16) is read by 2.4;
`lattice_angle` (index 17) was the turn of the lattice of places, which is gone: the trait is
struck (1.1), and the row of the table above stands only as version 2 had it.

### 2.4 The avascular zone (contour and outline built; the ring laid on it)

1. **The smooth contour** (`Layers.zone_radius(theta)`): the radius at which `inner_um` =
   *t_crit*, and never more than `zone_cap` = 0.93 of R_e(theta).
2. **The outline with its wobble**, R_w(theta) (`Layers.zone_outline`): at the point of the
   smooth contour in the direction theta the local critical thickness is *t_crit* (1 + 0.09
   n_ring) (n_ring: a noise of 0.10 to 0.40 mm; `Layers.ring_noise`); R_w is the radius at
   which the inner retina has that thickness in that direction, capped as in 1. Items 1 and 2
   need no node table; the statistics of eyes that are not grown (D1, D2) are made on R_w.
3. **The edges that growth reads** (`Layers.inner_edge(extra_um, spacing)`; new in the layer
   model, from the prototype). A closed polygon on the line where the inner retina is
   `extra_um` thicker than the critical thickness, with the wobble of item 2:
   a. r_s = the smooth radius for *t_crit* + extra in 72 directions 5 degrees apart, capped
      only for extra <= 0 (a direction in which the retina has no such thickness within
      1.2 mm of the fovea counts with the end of the search that it ran into, 0 or 1.2 mm);
   b. count = max(12, round(2 pi mean(r_s) / spacing)); theta_k = 2 pi (k + *ring_phase*) /
      count for k = 0 to count - 1;
   c. at theta_k: the smooth radius r, the local thickness (*t_crit* + extra)(1 + 0.09 n_ring)
      with the noise read at (r cos theta_k, r sin theta_k), and the radius R_k at which the
      inner retina has that thickness (capped only for extra <= 0);
   d. the polygon is (R_k cos theta_k, R_k sin theta_k).
   **A polygon is read as a line**: its points are put in the order of their direction
   atan2(y, x), and the radius of the line in any direction is linear between the two
   neighbouring points, round the full circle. "x mm outside an edge" at a place p is |p|
   less that radius in the direction of p. Three polygons are made per eye: the **declared
   outline** = `inner_edge(0, 0.032)` (`ring_spacing`; about 60 points), the inner edge of the
   intermediate bed = `inner_edge(2, 0.040)` and that of the deep bed = `inner_edge(32,
   0.042)`, the 2 and the 32 um being the starts of `rise_icp` and `rise_dcp` (2.2), read
   from the layer model so that no number is kept twice. The spacing only sets how finely a
   line is sampled.
4. **The terminal ring** is laid on the declared outline, 1.5 um outside it (3.2, step 4): one
   closed chain of capillaries, role 8, bed 1, at the depth of the superficial bed there, which
   is `one`.
5. **The label of the zone** is the polygon through the nodes of the chain
   (`meta["avascular_zone"]["outline_mm"]`). The instrument model draws its zone label from it.
6. **Not carried from version 2**: the outline that drawn vessels move and that is smoothed
   (its item 3, from the rig). The pattern lays the ring on the layer model's line as it is.
   Measured on sixteen eyes: no vessel, drawn or grown, deeper than 2.2 um inside the declared
   outline. The rig's case (0.14 mm of drawn vessel up to 29 um inside the outline in one eye
   of 24) is therefore a risk and not a rule (10, risk 7); target D3 counts it.
7. Statistics, as built (seeds 0 to 299, not grown): area of R_w 0.270 +- 0.102 mm2 (0.278 +-
   0.101 measured in 350 eyes, Linderman 2018), perimeter over that of the circle of its area
   1.13 +- 0.04, long over short axis 1.16 +- 0.09. Measured on the eight grown eyes of the
   prototype: 0.282 +- 0.086 mm2; acircularity of the zone of the graph 1.097 +- 0.022 at
   10 um (tolerance from 1.10: the ring is the outline, an even line); axis ratio 1.19.
   Known faults of the model that are taken over with it: the slope of the pit varies too
   little between eyes (1.1 against 2.3 to 3.2 degrees), the area depends on *t_crit* more
   than measured (r 0.51 against 0.26) and falls more steeply with central thickness (-0.0048
   against -0.0029 mm2 per um).

## 3. The beds

### 3.0 The order of a field

The built box is field + margin (0.4 mm) + halo (1.0 mm). The beds are grown on the built box
widened by 0.08 mm on every side (**the padded box**). `capillaries.network` builds a field in
this order; each step names its section.

1. the plan of the eye, if none is given (4, 5.1);
2. the drawn vessels of the box in pieces, their depth and crossings (3.4) and their sleeves
   (3.3);
3. the pathways of the box (5.1) and the fields that the beds read (3.2, steps 1 to 6);
4. the superficial bed: its places and the chain of the ring (5.1; 3.2, step 4), then growth
   (3.1);
5. the intermediate bed: its places, among them the ends of the tips that left the superficial
   bed; growth; its depth on two levels (3.2, step 8); the capillaries to the superficial bed
   (5.2, item 2);
6. the deep bed: its places, the collecting venules and the ends of the tips that left the
   intermediate bed; growth; the capillaries to the beds above;
7. the vessels between a terminal and its places (5.2, item 1) and the capillaries between
   beds at hashed nodes (5.2, item 3);
8. the bed of the nerve fibre layer (3.6);
9. of two vessels between the same two nodes the one made first stays; a vessel from a node
   to itself goes;
10. the removal of dead branches (3.2, step 11), then the ties of bare terminals (5.2, item 4);
11. courses and the waviness of the tissue (3.2, step 13);
12. blind ends once more (3.2, step 14); the cut to what is saved; strands, the order of the
    rows, the layer grid and the description (1.3);
13. the solve, if it is asked for (5.4). Nothing before it depends on it.

**What a bed reads of the bed built before it.** Three things, and no other: (a) where its
tips may leave the plane: where the bed below is to stand (its barrier is 0 and its asked
length at least `least_length`); (b) the ends of the tips that left the bed above, which are
places of this bed (5.1); (c) for a tip that arrives at the inner edge of the intermediate or
the deep bed, whether a node of a bed above lies within `rise_reach` = 0.05 mm in the plane
(of the superficial bed for the intermediate bed; of the intermediate or the superficial bed
for the deep bed). The bed of the nerve fibre layer reads the nodes of the superficial bed.
Because of (b) and (c) the reaches of the three growths add (6.2).

### 3.1 The growth of one planar bed (`beds.grow_bed`)

`grow_bed` knows nothing of the retina. It is given, for the bed with the label b (1, 2, 3):
the key E of the eye; the padded box; the length of the bed on its plateau; functions of the
place: the length asked L(p) (mm/mm2),
an **axis** (a unit vector whose sign does not matter and its coherence, 0 none to 1), a
**barrier** (how deep p lies in the margin before what may not be entered: 0 outside, 1 and
more inside, with the unit vector o that points out of it), optionally the **seam** (true
where a tip ends, 3.3), the **rim** (the margin of the inner edge alone, as a barrier),
whether a bed above is in reach (`rise`) and whether the bed below stands (`can_dive`); the
**places** (5.1); the lumen of the eye; and the rules of a tip (appendix; the values of each
bed are given where they differ). L and the axis are read on a square lattice of `axis_pitch`
= 0.020 mm at absolute coordinates: the value at p is the value of the function at the centre
of the cell (floor(x / 0.02), floor(y / 0.02)), so that a place reads the same number in every
field.

B = `hash_u64(E, bed, b)` is the key of the bed. Streams are named as in 6.1; "hash(K, s, a,
...)" is `hash01` with the key K, the stream s and the whole numbers a, ..., and "normal(...)"
is `hash_normal`. An angle is turned counter-clockwise. A tip moves `step` = 0.010 mm per
round; its filopodia reach `reach` = 0.024 mm.

**Step 1. The drive.** Growth leaves less length where more is asked for, by a power below
one. So growth is driven for D(p) = `drive` x plateau x (max(L(p), 1e-6) / plateau)^(1 /
`response`), with plateau = the length of the bed on its plateau (`length_svp`, `length_icp`,
`length_dcp` of the layer model: 26.9, 23.6, 21.7; given to `grow_bed`), `response` = 0.55 (deep
bed 0.78) and `drive` = (1.30, 0.53, 0.40). Set on: the response measured on the three beds
of the design of round 2; the drives on the length per area at 2 mm nasal of eyes 6001 to
6008 (eye 6001 first), by the measurers' code.

**Step 2. Seeds** (`beds.seeds`). Candidates stand on a jittered square lattice of `lattice` =
0.020 mm. For every cell (i, j) with i from floor(x0 / 0.02) - 1 to floor(x1 / 0.02) + 1 and j
likewise over the padded box:

- its point: 0.02 x (i + 0.5 + 0.45 (2 u_0 - 1), j + 0.5 + 0.45 (2 u_1 - 1)), u_k = hash(B,
  seeds_b, i, j, k);
- the density asked: n = `seed_c` x D^2 at the point (`seed_c` = 0.15, 0.30, 0.30);
- it is a candidate when hash(B, seeds_b, i, j, 2) < n x boost x 0.02^2, with cover = pi x
  `hard`^2 and boost = -ln(1 - cover) / cover (`hard` = 0.45: 1.59), the candidates per seed
  that the next rule leaves;
- its rank is hash(B, seeds_b, i, j, 3) and its gap `hard` / sqrt(max(n, 1e-9)).

Two candidates clash when they are nearer than half the sum of their gaps. A candidate goes
when it clashes with one of higher rank, whether or not that one stays itself: one pass, so no
candidate reads beyond its own gap and that of a neighbour. Of what stays, a seed is one whose
barrier is below 0.3, whose asked length is at least `least_length` = 3 mm/mm2 and which lies
at least 16 um from every place. Seeds are held in the order of (i, j), i first.

**Step 3. The tips of a seed.** With (u, c) the axis and its coherence at the seed: the
heading h is u turned by `seed_dev_deg` x (1 - `seed_dev_tight` x c) x normal(B, seeds_b, i,
j, 5) (`seed_dev_deg` = 18, 45, 18; `seed_dev_tight` = 0.5). The seed sends two tips, one
along h (arm 0) and one along -h (arm 1). With hash(B, seeds_b, i, j, 6) < `third` (0.10,
0.40, 0.25) it sends a third (arm 2): along h turned by an angle between the two of
`third_angle_deg` ((70, 110), (60, 120), (60, 110)), at the share hash(B, seeds_b, i, j, 8),
to the left when hash(B, seeds_b, i, j, 7) < 0.5 and to the right otherwise; a third tip is
*born across the axis*. The name of a tip is `hash_u64(B, seeds_b, i, j, 10 + arm)`.

**Step 4. The tips of the places.** A place that sends tips gives each a direction, a number
of *free* steps for which it may run inside what is barred, and, for an arm of a pathway, the
number of first steps that are a vessel of that pathway (5.1). The tips of one place are
numbered from 0 in the order in which they are given; the name of a tip is `hash_u64(B,
place, c_i, c_j, number)` with (c_i, c_j) the 1 um cell of the place.

**Step 5. The places of the second wave** (`beds.lattice_places`). A second lattice of the
same pitch and jitter, of the stream `second_wave` (point by the draws 0 and 1, rank by the
draw 3). A place of it is kept when its barrier is 0 and its asked length at least
`least_length`. Its heading is the axis there turned by `second_dev_deg` = 25 degrees x
normal(B, second_wave, i, j, 5); its name is `hash_u64(B, second_wave, i, j, 9)`; its distance
is far = `far` / (L^(1 - `far_even`) x plateau^`far_even`) in mm, with (`far`, `far_even`) =
(1.15, 0), (1.05, 0.5), (1.00, 0.5): with `far_even` 0 the distance goes with one over the
length asked, with 0.5 with one over its root, so that sparse tissue is not left with holes as
much wider. Set on: eyes 6001 and 6006, the densest and the sparsest of the eight (the deep
bed of eye 6006 closed 0.70 of a window with a mean loop of 17,000 um2 before, 10,000 after).

**Step 6. What stands before the first round.** The fixed nodes are the places, in their
order, then the seeds. The tips are, in this order: arm 0 of every seed, arm 1 of every seed,
the third arms, then the tips of the places. Every tip has: its name K; the node at its end;
its heading; its age (steps taken, 0); whether it was born across the axis; its free steps and
its arm steps; the place of its birth; `since` (steps since its last branch, 0), the number
of its next branch (0) and the step count at which that branch is due,

  due(K, k) = `branch_least` + floor(-ln(1 - hash(K, branch, k, 0)) x max(`branch_mean` -
  `branch_least`, 0)), `branch_least` = 4, `branch_mean` = (14, 9, 9);

a gain 0.6 + 0.8 hash(K, wobble, 7) on its own turns; a rank hash(K, rank, 1); and, in a bed
whose tips may leave the plane (`dive`: beds 1 and 2, where `can_dive` is given), a life of
lo + floor(hash(K, branch, 77) x (hi - lo + 1)) steps with (lo, hi) = `life` = (12, 30), to
which a tip of a place adds its free and its arm steps.

The **occupancy** is a square lattice of `cell` = 0.012 mm at absolute coordinates that holds
at most one node per cell. Nodes are entered in batches: of the nodes of one batch that fall
into one cell the one of the highest rank stays, and a later batch replaces what an earlier
one left. The fixed nodes are the first batch, each with the rank hash(B, place, its 1 um
cell).

**Step 7. A round.** There are `rounds` = 24 rounds, t = 0 to 23. Before round 13 the second
wave is made (below). In a round every tip that is alive acts, all on the state that the
round began with; a node made in a round is seen from the next.

*7.1 What the filopodia find.* A tip of age 0 finds nothing. For a tip at p with the heading
h, a node c of the 5 x 5 occupancy cells about the cell of p **can be fused with** when all of
this holds:

- |c - p| <= `reach`, and c lies in the cone in front: (c - p) . h >= cos(`cone_deg`) |c - p|
  (`cone_deg` = 45, 75, 55);
- c was not made by the tip itself in its last `own_after` = 6 steps;
- c is at least `birth_clear` = 4 um from the place where the tip was born;
- c was not made by the tip that this tip left as a branch, while this tip is younger than 3
  steps; nor by a branch of this tip that is at most 3 steps old; nor, while this tip is at
  most 3 steps old, by a tip born at the same node;
- c is not one of the last three nodes of a tip that this tip must ignore (7.1, last
  paragraph);
- if c is the end of another tip that is alive and at least one step old: this tip has the
  lower rank of the two or the two headings are opposed (h . h' < -0.5), and c lies in the
  cone or within `tip_reach` = 11 um.

The nearest such node is the one found; of two at one distance the first in the order of the
cells, row by row (y, then x). If the middle between p and the node lies in what is barred
(barrier 1 or more), the node is not a port (a place on a vessel that tips may not approach
otherwise) and the tip has no free step left, the second nearest is tried by the same test,
and no third.

A tip that has found a node within `link` = 0.024 mm **fuses**: a piece is made from its end
to the node, and the tip ends ("fused"). When the node is the end of a live tip T that is not
opposed, T must from now on ignore the tip that joined it: of several that join T in one
round the one of the highest rank is remembered, and the one remembered before moves to a
second memory. (`link` equals `reach`, so every node found is fused with at once. The code
also turns a tip towards a found node that is farther than `link`, by at most `seek_cap_deg` =
50 degrees; with these values that never acts.)

*7.2 The end of life.* In a bed whose tips may leave the plane, a tip that has found nothing,
whose age has reached its life, and at whose end the bed below stands, ends there ("left the
plane"). Its course stays, and its end is handed to the bed below (5.1).

*7.3 The turn.* For every tip that is left: with u the axis at its end, pointed to the side
of h, and c its coherence,

  turn = a x c x angle(h -> u) + gain x own(K, age)

with a = `align` (0.35, 0.22, 0.35), or `align_cross` = 0.06 for a tip born across the axis.
own(K, n) is a smooth course through hashed normal numbers: with w = `wobble_steps` (6, 4, 6),
k = floor(n / w) and s = smoothstep((n mod w) / w), own = `wobble_deg` x ((1 - s) normal(K,
wobble, k) + s normal(K, wobble, k + 1)), `wobble_deg` = (4, 12, 12).

In the margin of a barrier (depth d > 0) a tip without free steps turns along the edge: with
t the tangent to the edge on the side that h points to (o turned by -90 degrees when h x o >=
0, by +90 otherwise) and g = t + clip(2d - 1, 0, 1.5) o,

  turn <- (1 - m) x turn + m x clip(angle(h -> g), +-`barrier_turn_deg`), m = min(1, 1.5 d),

`barrier_turn_deg` = 38. The turn is held within +-`turn_cap_deg` = 40 degrees, and the new
heading h_1 is h turned by it.

*7.4 The step.* The tip would step to q = p + `step` x h_1. If q is barred (barrier 1 or
more) and the tip has no free step:

- **at a seam** (q lies in a sleeve, 3.3): the tip does not turn along it. It looks for a node
  within `reach` in any direction, by the tests of 7.1 without the cone, and fuses with it; if
  there is none it ends where it stands ("ended"). This is what makes the border of a sleeve
  out of the ends of loops.
- **elsewhere**: it tries h_1 turned by s x (25, -25, 50, -50, 75, -75, 100, -100) degrees in
  this order, s = +1 when hash(K, wobble, age, 9) < 0.5 and -1 otherwise, and takes the first
  whose step is not barred. If none is free it fuses with a node within `reach` in any
  direction or, without one, ends; a tip that ends so at a place where the bed below stands,
  and that has taken a step, counts as one that left the plane.

Every tip that is left makes a node at q (it knows its tip, the number of its step and the
round) and a piece from the old end to it; its age and `since` grow by one, its arm steps and
its free steps fall by one (free steps are 0 at once when q is not barred). A tip that has
used its free steps and still stands in what is barred ends. The new nodes of the round are
one batch of the occupancy, each with the rank of its tip.

*7.5 The inner edge* (beds 2 and 3, where a rim is given). A tip without free steps whose new
end lies at a depth of `rim_split` = 0.3 or more in the margin of the inner edge has arrived
there. If a node of a bed above is in reach (3.0), it ends ("joined the bed above"): its
course stays and its end gets a capillary to that bed (5.2, item 2). Otherwise it ends
("ended"), and what it has laid regresses to its last junction (step 9c). So the inner edge
of a deeper bed is made of ends of loops and of vessels that go up, and no arcade runs along
it. Set on: pictures of deep slabs beside real scans (the arcade drew a sharp polygonal edge
round the hollow).

*7.6 Branches* (rounds 0 to 13: `branch_until` = 14). A tip that is alive, has no free step
and whose `since` has reached its due step count asks for a branch: to the left when hash(K,
branch, k, 1) < 0.5 and to the right otherwise (k the number of the branch), at an angle
between the two of `branch_angle_deg` ((50, 85), (50, 85), (40, 70)) at the share hash(K,
branch, k, 2), from its new heading. There is room for it when, at 0.4, 0.7 and 1.0 times the
distance clip(`room` / D, 0.02, 0.08) mm along that direction from the end of the tip (`room`
= 0.81: 30 um where 27 mm/mm2 are driven for), the 3 x 3 occupancy cells about the probe hold
no node but nodes of the tip's own course, and the barrier at the first probe is below 0.5.
Without room the tip asks again two steps later. With room a new tip leaves the end: name
`hash_u64(K, branch, k, 3)`, born across the axis, first acting in the next round, its first
branch due 2 steps later than due(name, 0); it does not fuse with the tip it left until it is
3 steps old. The tip that branched counts its branches up, sets `since` to 0 and draws its
next due step count.

*The second wave* (before round 13: `second_at` = 12). A cell of the occupancy is *supplied*
when it holds a node or lies in what is barred. Barred is asked on every second cell: for
every cell with even indices (i, j), at the corner (0.012 (i + 1), 0.012 (j + 1)) that it
shares with the cells (i + 1, j), (i, j + 1) and (i + 1, j + 1); if the barrier there is 1 or
more, the four are supplied. A place of step 5 is *far* when the distance from its cell to
the nearest supplied cell, in cell centres, is more than its distance `far`. Of two far
places nearer than half the sum of their distances the one of lower rank goes (one pass, as
for seeds). Every far place that stays becomes a fixed node, entered into the occupancy with
its rank, and sends two tips along its heading and against it, with the names `hash_u64(name
of the place, branch, 0, 5)` and `(..., 1, 5)`; they first act in round 13.

**Step 8. After the last round** every tip that is alive and at least one step old fuses with
the nearest node within min(`last_reach`, `reach`) = 0.024 mm in any direction (tests of 7.1
without the cone); one that finds none ends ("unfused"), or has left the plane where the bed
below stands.

**Step 9. What a bed loses, and what it gets** (in this order).

a. *Equal nodes.* Nodes whose coordinates agree when rounded to 1e-7 mm are one node, the
   first made. Of two pieces between the same two nodes the first made stays.
b. *Crossings* (`resolve_crossings`). Where two pieces that share no node cross (both
   parameters of the crossing strictly inside (1e-9, 1 - 1e-9)), a node is made at the
   crossing and both are cut there. Pairs are looked for among pieces whose middles are
   nearer than 0.02 mm; in a pass a piece is cut at most once: the pairs are gone through in
   the order of creation of their first, then of their second piece, for every piece only
   its first partner is tried, and a pair is taken when neither piece was cut in this pass;
   three passes. The point is computed on the piece made first.
c. *Regression* (`regress`). A piece that ends at a node with no other piece goes, again and
   again, unless that node is held (a place, the end of a tip that left the plane or joined
   the bed above) or the piece is a fixed vessel between places. Then, twice: the faces of
   the plane graph are found; a face is *tiny* when its area is below `tiny` = 600 um2; a
   strand (step e) may go when it borders a tiny face, is not a bridge of the graph (the faces
   on its two sides differ), holds no fixed vessel, and each of its two junctions is the end
   of three strands or more; at every junction the strand with the least value of -(its
   length rounded to 1e-9 mm) + 1e-6 x (the least hash(B, rank, 1 um cell of the middle) over
   its pieces) is its candidate, and a strand goes when it is the candidate at both of its
   junctions; blind ends go again.
d. *Junctions of four* (`split_junctions`). A node with four pieces or more that is not a
   place becomes junctions of three: of the two pieces that leave it side by side at the
   smallest angle, the one whose first piece is shorter is moved to the middle of the first
   piece of the other, which is cut there. Nodes are handled in the order of (x, y); a node
   one of whose pieces was touched in the pass waits for the next; three passes.
e. *Strands and ways.* A junction is a node with other than two pieces, or a held node; a
   strand is the chain of pieces between two junctions. From every node the shortest way
   along the bed to a draining place, and the shortest from a feeding place, are found, by
   the lengths of the pieces in the plane; a way longer than `gather_reach` = 0.30 mm is none.
   through(node) is the number of nodes whose way to a draining place passes through it,
   itself included. A piece on such a way is wider by the factor clip((through(of its end
   farther from the place) / 80)^0.4, 1, 1.75) (`gather` = 0.8 mm of vessel per capillary, in
   steps; `gather_power`; `widest_venous`); a piece on a way from a feeding place likewise,
   up to `widest_arterial` = 1.3; a piece on both takes the larger. Of two ways of one length
   the choice is not defined (6.3).
f. *Lumens.* The name of a piece is `hash_u64(B, lumen, 1 um cell of its middle)`; the name of
   a strand is the least name of its pieces. The radius of a piece is

     0.5 x lumen of the eye x `lumen_base` x clip(exp(`lumen_sd` x z), 0.62, 1.45) x exp(`ripple`
     x clip(n_r, -2, 2)) x (the factor of e)

   with z the normal number of `rehash`(name of the strand), n_r a noise of the bed at the
   middle of the piece (stream `ripple`, wavelengths `ripple_lengths` = 0.025 to 0.07 mm, key
   B), `lumen_base` = 0.95, `ripple` = 0.11 and `lumen_sd` = (0.14, 0.10, 0.10). Set on:
   `lumen_base` so that the mean of a bed with its wider vessels is the lumen of the eye
   (target A5); 0.14 on the spread of brightness between capillaries in sixteen real scans of
   one device (not a test part). A fixed vessel between places keeps the radius that the
   place gave it, and the first steps of an arm of a pathway are at least as wide as its arm
   (5.1).
g. *Kinds and roles.* A piece is a capillary of the bed (role 7). It is an arteriole of the
   bed (role 2) when its factor from the feeding side is at least 0.98 x `a1` = 1.196 and not
   below that from the draining side, a venule of the bed (role 3) when its factor from the
   draining side is at least 1.196 and it is no arteriole. Arm steps and fixed vessels have
   the kind, the role and the pathway that their place gives.
h. *The innermost vessels* (when the fovea lies in the built box and the bed has an inner
   edge). The directions about the fovea are cut into 720 bins. Every piece is sampled at
   five points (its ends, its quarters, its middle); of the samples of a bin that lie nearer
   to the fovea than the inner edge plus `ring_depth` = 0.08 mm the nearest marks its piece as
   innermost. An innermost capillary of the bed gets the role of the ring (8) in the
   superficial bed and role 9 in a deeper bed; the ends of innermost pieces are the nodes *on
   the edge*. In the superficial bed the innermost vessels are the laid chain (3.2, step 4).
i. *Depth and waviness.* A node that the bed made gets its depth from the field (3.2, steps
   2, 8 and 9) and the share of the waviness of the tissue that the field gives its place; in
   a deeper bed a node on the edge takes `ring_warp` = 0.15 of it and every other node all.
j. *What the bed hands on* (`Bed`): its nodes and pieces in the order of creation; for every
   place the node that it became, or -1 where no piece came to it; per node the way to a
   draining place and the *lean* (that way less the way from a feeding place; 0 where either
   is none); the ends of the tips that left the plane, with their headings, and of those that
   joined the bed above, as far as a piece still stands on them.

Reach, by rule: a round reads `reach` and moves `step`, so the 24 rounds of one bed read at
most 24 x 0.034 = 0.82 mm of tissue; a way reads 0.30 mm; the second wave reads `far`, 0.05
to 0.4 mm. Measured for the three beds one after the other: 6.2.

### 3.2 Superficial, intermediate and deep bed: what each is given, step by step

Steps 1 to 9 are functions of `fields.BedFields`; the others are in `wiring` and
`capillaries`. E is the key of the eye. A noise "of a to b mm (stream s, component c)" is
`tissue.noise` of `tissue.waves(E, s, (a, b), component=c)`; R_1, R_2, R_3 are the declared
outline and the inner edges of beds 2 and 3, read as lines (2.4, item 3), and o_b(p) is how far
p lies outside R_b.

1. **The rules of the fovea, and where they act.** Everything in this section that reads R_1,
   R_2 or R_3 is a *rule of the fovea*: the barrier of the ring and the chain itself, the dip,
   the pulls along and round the edges, the inner edges of the deeper beds with their rims, and
   the end of a sleeve before the ring. Every one of them is neutral farther than 0.75 mm
   outside the line that it reads. A field applies the rules of the fovea when its built box
   comes nearer to the fovea than rho in both coordinates (|cx| - half < rho and |cy| - half <
   rho, half = side / 2 + margin + halo), with rho = the largest radius of the three polygons
   + 0.75 mm. A field that does not apply them is the same tissue as one that does, because no
   place of its box is touched by them. (The prototype has the constant 1.3 mm for rho. The
   two give the same tissue in every eye whose declared outline stays within 0.55 mm and
   whose deep bed begins within 0.60 mm of the fovea: eyes 6001 to 6003 have 0.35, 0.41 and
   0.41 mm, and 0.48, 0.54 and 0.56 mm, in their widest direction. In an eye with a larger
   zone the constant lets the dip, or the pull round the fovea of the deep bed, act in one
   field and not in another; the rule here is the same for both. No field of the reference
   test is touched by the difference.) One rule needs more: the
   innermost vessels (3.1, step 9h) are marked only when the fovea itself lies in the built
   box. That is so for every field that saves such a vessel as long as the halo is at least
   the largest radius of R_3 + `ring_depth` (0.08 mm): 0.64 mm in the widest of the three
   eyes, with a halo of 1.0 mm.
2. **The depth of the superficial bed.** z = `Layers.bed_depth(1)`. The sheet is lowered under
   a drawn vessel: with j the nearest node of a drawn piece within 0.08 mm, at the distance d
   in the plane, radius r_j and depth z_j (3.4),

     depth = max(z, z + (z_j + r_j + 0.75 lumen + 2 um - z) x (1 - smoothstep((d - r_j - 4 um) /
     16 um)))

   (`under_gap_um` 2, `under_reach_um` (4, 20); 0.75 lumen is the radius of the widest
   capillary). So a capillary of the superficial bed that meets a vein or a thin twig without
   a place passes under it. Only the nodes of the superficial bed are lowered; a vessel
   between beds runs straight between its ends.
3. **What may not be entered.** A barrier is a depth in a margin (0 outside the margin, 1 and
   more inside what is barred) with the direction out of it. Of several the deepest counts
   (of two equal ones the first named).
   - *The nerve head*: depth (0.98 R_disc + 0.012 - d) / 0.012, d the distance from the centre
     of the disc; out: away from that centre (`vessel_band` = 0.012).
   - *The zone* (bed 1): depth (R_1 + 0.004 - r) / 0.004 in the direction of p (`ring_band`;
     `ring_shift` 1.0): barred from the declared outline inward; out: away from the fovea.
   - *The sleeves of arteries* (bed 1): 3.3. A sleeve is also the **seam** of 3.1.
   - *The inner edge of a deeper bed* (beds 2, 3; this part alone is the **rim** of 3.1):
     depth (R_b + 0.15 band - r) / band + (rough / band) x clip(n, -2, 2), with band =
     `edge_band` (0.020, 0.045), rough = `edge_rough` (0.020, 0.022) and n a noise of 0.06 to
     0.18 mm (stream `edge`, component b - 2): a ragged edge that lies up to 40 um nearer or
     farther from place to place.
   - *The zone, for a deeper bed*: depth (R_1 + `zone_keep_deep` + 0.012 - r) / 0.012,
     `zone_keep_deep` = 0.015: whatever its own ragged edge does, no deeper bed comes nearer
     to the declared outline than 15 um (target D3; set after an eye in which a ragged edge
     lay 11 um inside the outline).
   The barrier of bed 1 is the deepest of nerve head, sleeves and zone; that of beds 2 and 3
   the deepest of nerve head, inner edge and zone.
4. **The terminal ring** (bed 1; laid before growth, when the rules of the fovea apply). With
   U the perimeter of the polygon of the declared outline: n = max(24, round(U / 0.010));
   theta_k = -pi + 2 pi (k + 0.5) / n for k = 0 to n - 1; node k stands at the radius
   R_1(theta_k) + `ring_offset` (1.5 um). The nodes within the built box widened by 0.07 mm
   are places of the bed (passing, ports). Between two neighbours k and k + 1 (the last and
   the first too) that both stand runs a fixed capillary of role 8 with the radius 0.5 x lumen
   x `lumen_base` x clip(exp(0.10 x normal(E, ring, floor(k / 6))), 0.62, 1.45): six nodes
   share one lumen (`ring_arc_nodes`). Tips that arrive fuse with the chain; nothing of any
   bed stands inside it. A vessel leaves the ring outward where hash(E, ring, k, 1) < 0.010 /
   `ring_spoke_every` (0.11 mm: one per 110 um of ring): a tip of node k with one free step, at
   the angle theta_k + s x (35 + 35 hash(E, ring, k, 2)) degrees, s = +1 when hash(E, ring, k,
   3) < 0.5 and -1 otherwise (`ring_spoke_lean_deg`). Set on: the offset on target D3; the
   lean and the spacing on eyes 6001 and 6002 by the measurers' bands behind the ring (within
   35 degrees of the radius the vessels stood as spokes: cos^2 to the radius 0.65 in the
   first 30 um where about 0.4 is asked).
5. **How much is asked.** asked_b(p) = L_b(p) x patch_b(p) x dip_b(p), read on the lattice of
   20 um (3.1).
   - patch_b = exp(`density_noise` x clip(n, -2, 2)), `density_noise` = 0.12, n a noise of 0.25
     to 0.7 mm (stream `patch`, component b - 1).
   - dip_1 = 1 - 0.17 x smoothstep((o_1 - 0.03) / 0.24) x (1 - smoothstep((o_1 - 0.27) /
     0.48)) (`foveal_dip` (0.17, 0.03, 0.27, 0.75)): up to 17 % less in a band 0.03 to 0.75 mm
     outside the declared outline, deepest at 0.27 mm; dip_2 = dip_3 = 1. Set on: the
     measurers' rings about the fovea in eye 6001 (a hump of the superficial bed 0.5 to 0.6
     mm from the centre, 22 % over its plateau; the places on the many twigs that end round
     the zone send tips on top of those of the seeds). Measured with it: flat from 400 um
     out (25.1 / 26.4 / 25.8 / 25.0 / 25.6 / 25.6 mm/mm2 in rings to 1.4 mm). Its cost: the
     bed holds together a little less (target H5; eye 6004: 0.919 with the dip, 0.964
     without, by the builders).
6. **The axis** of a bed is a weighted mean of directions whose sign does not matter: for
   parts (u_k, w_k), c = sum w_k (u_kx^2 - u_ky^2), s = sum w_k 2 u_kx u_ky, W = sum w_k; the
   axis has the angle atan2(s, c) / 2 and the coherence clip(hypot(c, s) / max(W, 1e-9) x
   min(W, 1), 0, 1). It is read on the lattice of 20 um. The parts:
   - *the tissue's own orientation* (all beds): with a and b two noises of 0.4 to 1.0 mm
     (stream `axis`, components 2(b - 1) and 2(b - 1) + 1), the direction of the angle
     atan2(b, a) / 2 with the weight `axis_noise` (0.25, 0.35, 0.10) x clip(hypot(a, b), 0, 1);
   - *from artery to vein* (beds 1 and 2): with A the nearest node of a drawn artery and V
     that of a drawn vein, both within `axis_av_reach` = 0.3 mm, g = (p - A) / |p - A| - (p -
     V) / |p - V|: the direction of g with the weight `axis_av` (1.0, 0.5) x |g| / 2;
   - *along the edge of the zone* (bed 1): the direction round the fovea with the weight
     `axis_radial` (0.25) x smoothstep((o_1 - 0.02) / 0.06) x (1 - smoothstep((o_1 - 0.08) /
     0.08)) x clip(0.5 + 0.5 n, 0, 1), n a noise of 0.15 to 0.4 mm (stream `rim`): a pull
     along the edge 20 to 160 um outside it, in places and not all round. No pull to the
     fovea. Set on: hand tracings of the capillaries about the zone, regions 1 to 30 of
     Giarratano's set (its development part; eight of them hold a zone);
   - *round the fovea* (beds 2 and 3): the direction round the fovea with the weight
     `axis_around` (0.3, 0.6) x (1 - smoothstep((o_b - 0.35) / 0.35));
   - *to the collecting venule* (bed 3): with q the nearest point of a collecting venule
     (5.1) within 0.50 mm, at the distance d, and f the foot of the ascent of that venule: g
     = (1 - 0.5) (q - p) / d + 0.5 (f - p) / |f - p| (`axis_foot_lean`), normalised and turned
     by the swirl of the venule x clip(d / 0.15, 0, 1); weight `axis_vortex` (2.5) x (1 -
     smoothstep((d - 0.30) / 0.20)) x clip(d / 0.03, 0, 1). Set on: eye 6001 by the
     measurers' order towards the foot.
7. **What each growth is given** (`grow_bed`):

   | | Superficial (1) | Intermediate (2) | Deep (3) |
   |---|---|---|---|
   | seam | the sleeves | - | - |
   | rim (3.1, 7.5) | - | its ragged inner edge | its ragged inner edge |
   | a bed above in reach | - | a node of bed 1 within 0.05 mm | a node of bed 2 or 1 within 0.05 mm |
   | tips may leave the plane | where bed 2 stands | where bed 3 stands | no |
   | depth of a node | step 2 | step 8 | step 9 |
   | share of the waviness | step 13 | 0.15 on the edge, else 1 | 0.15 on the edge, else 1 |
   | innermost vessels about | R_1 | R_2 | R_3 |

   "Bed b stands" at p: its barrier is 0 and asked_b >= `least_length`.
8. **The depth of the intermediate bed: one net, two levels** (after its growth; `node_depth`
   of `grow_bed`). A junction has the level -1 when hash(E, levels, its 1 um cell, 22) < 0.5
   and +1 otherwise; a strand the level -1 when hash(E, levels, the name of the strand, 21) <
   0.5 and +1 otherwise. A node inside a strand of the level s, at the distances d_1 and d_2
   along it from its two junctions with the levels j_1 and j_2, has

     level = clip(s + (j_1 - s)(1 - smoothstep(d_1 / 0.025)) + (j_2 - s)(1 - smoothstep(d_2 /
     0.025)), -1, 1)

   (`icp_level_run`), which is the same number whichever end is called the first; a junction
   has its own level. With top = z_gcl_ipl + 0.6 ipl + 4.5 um and bottom = z_ipl_inl + 0.45 inl
   - 4.5 um (the thickness of 2.2 less `icp_keep_um` at either limit):

     z = (top + bottom) / 2 + max(bottom - top, 0) / 2 x clip(0.8 level + 0.2 n_2, -1, 1)
     depth = (1 - w_2)(`one` - 2 um) + w_2 z

   (`icp_levels` (0.8, 0.2); n_2, w_2 and `one` of 2.2). A strand whose level is not that of
   its junction runs obliquely over its first 25 um. No capillary of the bed crosses another
   in plan without a junction. Set on: nothing measured; the levels are a choice within the
   thickness that the layer model gives and the widest lumens (9 to 12 um).
9. **The depth of the deep bed**: `Layers.bed_depth(3)`.
10. **Growth**, bed after bed (3.0), each as 3.1 with the places of 5.1.
11. **What lies on no way goes, by a rule with a bound** (`wiring.dead_branches`; after step 9
    of 3.0). The graph is every piece that is not drawn, at the places of growth (before the
    waviness). The pieces of the bed of the nerve fibre layer are part of the graph and never
    go. A node of a drawn vessel is a junction.
    - Every strand with two different junctions is an edge between them. One more node, the
      *source*, is joined to every junction that is a node of a drawn artery, and one, the
      *sink*, to every junction on a drawn vein; an edge joins source and sink.
    - A strand lies on a way without a repeated node from a drawn artery to a drawn vein
      exactly when it is in the block (the biconnected part) of that graph that holds the
      edge between source and sink: the *live* block. Everything else hangs on the live block
      like the branches of a tree, the tree of blocks and cut nodes: a branch is joined to the
      rest at one node, or at nodes of arteries only, or of veins only, or at nothing.
    - The box of a block is the smallest rectangle along the axes that holds the nodes of
      its strands. The box of the *branch* of a block is that of the block and of every block
      that hangs on it, seen from the live block. Blocks that the live block does not reach
      at all form islands; the branch of each of them is the whole island. A strand that is a
      loop on one node, or a ring without a junction, is a branch by itself.
    - A strand that is not in the live block goes when the diagonal of the box of its branch
      is at most `prune_reach` = 0.5 mm. A wider branch stays where it is and is counted.
    The decision on a strand is a function of the tissue within 0.5 mm of it: the branch, the
    node it hangs on and the fact that nothing else joins it all lie that near. The result
    does not depend on any order: blocks are a property of the graph. (The prototype finds
    them with a graph library that the package does not require; the port has its own
    function for them, an iterative search by low points, and test 31 holds it against that
    library where it is installed.)
    `meta["removed"]` holds: the reach; the strands taken out, their length in all and by
    bed, and the widest branch among them; the pieces of the ring among them; what was left
    standing on no way, in the built box and in what is saved (pieces, mm, by bed); the
    length taken out of what is saved and its share of the length not drawn there; and the
    result of the rule run again on the graph of a box that is `prune_check_shrink` = 0.3 mm
    smaller on every side: the pieces of what is saved that it decides otherwise.
    Measured: nothing left standing in what is saved in 49 of 50 fields (one vessel of 0.22
    mm in the 6 mm field of eye 6004); 0.46 % of the length not drawn taken out of what is
    saved (0.16 to 0.78 % by field); the check against the smaller box: 0 pieces in every
    field. With the graph cut 0.4 mm and more outside what is saved no piece of eight eyes is
    decided otherwise, with the cut at 0.3 mm 4 to 14 pieces in three of them: the rule
    reaches 0.3 to 0.4 mm of its 0.5.
12. **The ties of bare terminals**: 5.2, item 4.
13. **Courses, and the waviness of the tissue** (`capillaries`).
    - *The waviness.* Two noises of `warp_lengths` = 0.045 to 0.14 mm (`EyePlan.warp`: streams
      `warp_x` and `warp_y`) displace every node by `warp_um` = 4.5 um x its share x (n_x,
      n_y). The share of a node: 0 on a drawn vessel; in the superficial bed `ring_warp` +
      (1 - `ring_warp`) smoothstep((o_1 - 0.004) / 0.030), 0.15 at the ring and 1 from 34 um
      outside the declared outline (`ring_warp_reach`), so that the waviness carries nothing
      into the zone; in a deeper bed 0.15 on the edge and 1 elsewhere; 0.35 in the bed of the
      nerve fibre layer.
    - *Pieces.* A drawn piece is written as it is. Every other vessel between two nodes is
      cut into max(1, ceil(l / 0.0125)) pieces, l its length in space (`piece`). A step of a
      tip (10 um in the plane) is therefore one piece unless it is steep. A longer vessel (a
      vessel between beds, a tie, a fixed vessel of a place) gets points between its ends:
      on its straight line at the shares t = k / pieces, moved sideways by (bow + swing) x
      its length in the plane, then displaced by the waviness with the share interpolated
      between its ends; depth is interpolated linearly.
    - *Bow* (only vessels of bed labels 0 and 4): 0.16 x (2 h_1 - 1) x sin(pi t), times
      clip((o_1 - 0.004) / 0.030, 0, 1) of the middle of the vessel, so that a vessel that
      joins the ring does not bow into the zone.
    - *Swing*: `sinuous` (0.05) x (0.5 + h_3) x sin(pi t) x sin(2 pi ((0.7 + 0.8 h_2) t + h_4))
      x min(1, the sum of the shares of its two ends).
    - *Sideways* is to the left of the vessel seen from its first node to its second, and t
      runs that way. The first node is: of an arteriole, the end from which its blood comes
      (the terminal, or the upper place); of a venule, the end that it drains (the place, or
      the lower place); of a capillary between beds, its node in the upper bed; of the
      capillary that joins a radial capillary to a bed or to a drawn vessel, the end of the
      radial capillary on a join to a bed and the arterial end on a tie to a drawn vessel.
    - h_1 to h_4 are four numbers in [0, 1) of the vessel (`EyePlan.course_draws`): in the
      package hash(E, course, the 1 um cell of the middle of its straight line, k). A radial
      capillary of the nerve fibre layer is a smooth curve through its points (3.6) and takes
      swing and waviness, no bow.
    Measured: length over chord per strand 1.17 / 1.16 / 1.11 (at least 1.10 asked), which
    for a grown bed comes from the turns of its tips and the waviness.
14. **Blind ends once more, and the cut.** A piece that is not drawn and ends at a node with
    no other piece, where that node is no node of a drawn vessel, goes, again and again
    (what the removal of step 11 cannot have left in the three beds; it takes the stubs of
    the bed of the nerve fibre layer). Then the pieces whose middle lies in the closed square
    of field and margin are what is saved.

### 3.3 The capillary-free zone beside arteries

The superficial bed keeps away from an artery by a **sleeve**; from nothing else. Beds 0, 2 and
3 have no capillary-free zone.

For every node of a drawn piece of an **artery** (3.4), with its radius r, its lumen D = 2r
in um and its depth z:

  sleeve = (r + c) x a x b x f
  c = `sleeve_scale` (1.0) x *free_zone* x (1 + 0.3 clip(n, -2, 2)), n a noise of 0.1 to 0.3 mm
      (stream `sleeve`): the clearance of the eye, wider and narrower along the vessel
      (measured along real vessels: SD 25 um on a mean of 67 um, Arthur 2019);
  a = clip((D - 15) / 5, 0, 1) on a twig, clip((D - 12) / 8, 0, 1) on any other artery
      (`sleeve_twig_um`, `sleeve_kept_um`): no sleeve up to 15 um on a twig and up to 12 um
      elsewhere, the whole sleeve from 20 um;
  b = clip(1 - (below - 30 um) / 40 um, 0, 1), below = `bed_depth(1)` at the node - (z + r):
      1 where the lower wall lies within 30 um of the sheet, 0 where the sheet passes 70 um or
      more beneath (a wide vessel that rides high in a thick fibre layer leaves no gap);
  f = smoothstep((o_1 - 0.05) / 0.10) when the rules of the fovea apply, else 1
      (`sleeve_from_ring`): no sleeve within 50 um of the declared outline, the whole from
      150 um. An artery that comes that near the zone is a terminal arteriole, whatever its
      lumen.

A node has a sleeve when sleeve > r + 2 um (`sleeve_least_um`). A place p lies in a sleeve
when it is nearer than the sleeve of the *nearest* node with a sleeve (looked for within 0.2
mm): the barrier of 3.2, step 3, is (sleeve + 0.002 - d) / 0.002 with d the distance to that
node and the direction away from it (`sleeve_band`). The nodes *on a twig* are, for every row
of a twig other than its topmost: the node of the row and the points between on its segment.

What follows from the rule of the seam (3.1, 7.4): a tip that would step into a sleeve joins a
vessel within reach or ends, and what it leaves regresses to its last junction. So the border
of the zone is made of ends of loops, no capillary runs along it, and no capillary of the
superficial bed crosses an artery of 20 um or more in its plane; blood passes from one side
to the other round the ends of the artery, through its twigs and through the deeper beds.
No place of a pathway lies in a sleeve (5.1), and a tip that leaves a place on an artery has
free steps for the sleeve of its own vessel.

Set on: `sleeve_scale` on eye 6001 by the measurers' width of the zone by missing length;
the two lumens of `sleeve_kept_um` and `sleeve_twig_um` on the measurers' classes (twigs
under 15 um none, the target from 20 um).

Measured (eight 3 mm fields; the 6 mm field of eye 6001 for the wider classes): arteries of
20 to 30 / 30 to 45 / 45 to 70 um have 0.048 / 0.040 / 0.017 of the plateau within 20 um of
the wall and a zone of 28.8 / 31.7 / 33.3 um a side by the missing length (asked: at most
0.10; 25 to 45 um; published 36 to 39); arteries of 15 to 20 um 0.47 of the plateau; twigs
under 15 um and veins of every class reach half the plateau at 0 um from the wall. No fence
at the edge of the zone. Known faults: beside a sleeve the bed is thin over a margin of about
40 um, and between two arteries of 20 um and more that run side by side 0.13 to 0.2 mm apart
it is thin or absent (the builders' look at eye 6001; the two rules they tried against it,
tips that turn back and a capillary under the artery at hashed places, cost more than they
gave and are not carried); what lies behind an artery that leaves the field falls off the
bed (target H5).

### 3.4 Depth of drawn vessels and their crossings (from units, as the prototype carries it)

1. **Pieces** (`fields.drawn`). The rows of the drawn table (4) within the built box widened
   by 0.25 mm, and the segments both of whose rows are; every segment in max(1, ceil(length /
   0.012)) pieces on its straight line (`tree_piece`). The nodes of the box are these rows, in
   the order of their numbers, then the points between, segment after segment. A node has the
   radius and the type of the segment that it lies on (a row: of its own segment). In a
   network a row of the node table carries `tree_node`, a piece `tree_segment`, and a piece
   runs from the side of the parent to the side of its row.
2. **Depth before crossings** (`Layers.vessel_depth`, built), radius R, nfl thickness N at the
   place, d_c the distance from the disc centre in disc radii:
   boundary = z_nfl_gcl - 3 um (artery) or + 8 um (vein);
   riding = R + 6 um + 0.3 max(N - 2R - 6 um, 0);
   large = max(smoothstep((2R in um - 20) / 40), 1 - smoothstep((d_c - 1) x disc radius / 0.3));
   depth = max(R + 6 um, (1 - large) boundary + large riding).
   (The prototype has large = 1 on the disc and the first term alone off it: a step at the
   rim of the disc, which version 2 took out. The two differ at about 200 rows of an eye,
   all within 0.3 mm outside the rim, by up to 0.28 mm; none of them lies in the box of a 3
   mm field at the fovea. With `large_from_disc` = 0 the built function is the prototype's.)
3. **Crossings**: every intersection in the plane of an arterial and a venous segment of the
   box (both parameters within 0 to 1). The artery is on top with probability 0.77 temporal of
   the disc centre and 0.62 nasal of it (x of the crossing above that of the disc centre;
   `artery_on_top`; it gives 0.73 and 0.64 on the graph; Feist 1992: 0.74 and 0.60), by
   `EyePlan.artery_on_top`: in the package hash(E, crossing, the cell of 20 um that holds the
   crossing point rounded to 1 nm) below that probability.
4. **Lowering.** Near a crossing with the vein on top, the nodes of veins and of arteries
   within 0.020 mm + 1.5 x (both radii) of the crossing point change roles: there the artery
   goes under. Elsewhere a vein goes under an artery. "X goes under Y", for a node of X and
   each of the three nodes of Y nearest to it within 0.3 mm, at the distance d in the plane,
   where both nodes are of the same kind of place (both near such a crossing, or both not):
   depth_X = max(depth_X, depth_Y + (r_X + r_Y + 2 um) x smoothstep(1 - (d - r_X - r_Y) / 0.03))
   wherever that smoothstep is above 0. Two passes of: veins under arteries, then arteries
   under veins.
5. **Not carried from version 2: the limits, and the raised inner surface.** Version 2 added
   that the lower wall of a drawn vessel stays 6 um above z_inl_opl, the upper vessel rising
   for it, and an inner surface `z_ilm` that bulges over a vessel that has lost its cover.
   Neither is in the pattern that was built, and nothing in its rules can take the cover of a
   vessel away (rule 2 gives every vessel 6 um, rule 4 only lowers). So `z_ilm` is 0
   everywhere in a network of the port. The fault that the limits were for is still there and
   is counted by target H2; the two rules stay as version 2 wrote them (its 3.4, rules 5 and
   6) for a later change, untested.
6. `meta["crossings"]` lists place and order.

Measured: lumens of an artery and a vein of the node table through each other in 6 of 623
crossings (eight eyes; target G4 asks 0), as in every design that carries this rule.

### 3.5 What is not modelled in depth

The shape of a bulge over wide vessels, the narrowing of a vein at a crossing (16 to 22 %,
Tomita 2023), the depth of the nerve head (an artery and a vein in one plexus edge of the
nerve head, in a few eyes of a hundred, are taken apart by rule 4 like any pair), and any
limit that keeps a wide vessel inside a thin inner retina (rule 5).

### 3.6 The bed of the nerve fibre layer (`nerve_fibre.py`): UNDER REVISION

**State.** The text of version 2 for this bed (sheets by the thickness of the layer, joins
between neighbours, links to the superficial bed along a capillary, an end before the wall of
a drawn vessel) has not been built by anyone. The pattern that was measured carries an older
rule, described below as "the rule that is carried". A bed by the text of version 2 is being
built and judged elsewhere; **its text follows**. Until then the port carries the older rule
behind the interface of this section, so that the bed can be exchanged without touching
another module.

**The interface.** A generator of the bed is a function `Callable[[NerveFibreRequest],
NerveFibreBed]`; `capillaries.network` calls the one it is given (`nerve_fibre_bed`), by
default `nerve_fibre.radial_capillaries`, at step 8 of 3.0: after the three beds and the
vessels between them stand, before the removal of dead branches.

```
@dataclass(frozen=True)
class NerveFibreRequest:        # what a generator is given; it changes none of it
    key: np.uint64              # the eye
    layers: Layers              # thickness of the layer, direction of the fibres, traits
    plan: EyePlan               # the drawn table and the pathways
    box: Box                    # the padded box
    drawn: Drawn                # the drawn vessels of the box in pieces: place, depth, radius, type, row
    nodes: pd.DataFrame         # the nodes of the superficial bed: node (its number in the graph of the
                                # field), x, y, depth, lean (3.1, step 9j)
    pieces: pd.DataFrame        # the pieces of the superficial bed: a, b (node numbers), name
    feeding: pd.DataFrame       # nodes of drawn vessels that may feed the bed where no superficial bed is:
                                # node, x, y, pathway (the first six rows of the twig of every arterial
                                # pathway of the box, from its terminal)
    draining: pd.DataFrame      # likewise the draining places of the superficial bed on twigs: node, x, y
    lumen: float                # mm, of a capillary of the eye
    params: dict[str, Any]      # fields.PARAMS in force

@dataclass(frozen=True)
class NerveFibreBed:            # what a generator returns
    x: np.ndarray;  y: np.ndarray;  depth: np.ndarray      # (n,) its own nodes, mm
    a: np.ndarray;  b: np.ndarray                          # (m,) pieces between its own nodes
    radius: np.ndarray          # (m,) mm
    name: np.ndarray            # (m,) uint64: the name of a piece in the tissue (1.3)
    before: np.ndarray;  after: np.ndarray                 # (m,) the nodes that a smooth course runs
                                # through before a and after b; -1 where there is none
    joins: pd.DataFrame         # ties to what stands: own (one of its nodes), node (a node of the graph
                                # of the field) or piece and share (a piece of the superficial bed to be
                                # cut at that share of its length, where the field makes the node),
                                # radius, role (10, 11, 2 or 3), pathway (-1 or a name)
    reach: float                # mm: how far from a place the generator reads to decide what stands there
    record: dict[str, Any]      # counts for the description
```

What every generator behind the interface has to keep, and what the rest does with its bed:

1. It is a function of the request, and every choice in it is a hash of whole numbers that
   name something in the tissue (6.1). It makes no generator of random numbers.
2. What it returns inside the saved square is the same for every box that holds the saved
   square with `reach` to spare; `reach` is at most the halo less 0.15 mm. The test of two
   fields (8.2, test 50) includes the bed.
3. It adds nodes and pieces of its own and ties them to nodes that exist: a node of the
   superficial bed, a node of a drawn vessel, or a point of a piece of the superficial bed
   that the field then cuts. It removes nothing and moves nothing.
4. Its pieces are radial capillaries (role 10, bed 0). A tie has role 10 when it is the end of
   a capillary dipping to the bed below (bed 0), role 11 when it is a capillary between beds
   (bed 4), and role 2 or 3 with bed 0 when it ties the bed to a drawn artery or vein.
5. `capillaries` gives its nodes the share 0.35 of the waviness, writes its pieces along a
   smooth curve through `before` and `after` (a centripetal form is not asked: the uniform
   Catmull-Rom curve with tension 0.5 through the four points), cuts them like every vessel
   (3.2, step 13), and names their strands (1.3).
6. Its pieces are part of the graph of the removal of dead branches and never go by it; a
   blind end of the bed goes at step 14 of 3.2.

**The rule that is carried** (`nerve_fibre.radial_capillaries`; from units, with two numbers
changed in the third round). Long capillaries along the fibres, one level each, tied at their
two ends.

1. *Candidates*: the points of a process of 520 per mm2 that is fixed in the tissue, each with
   a mark in [0, 1). In the package: tiles of 0.25 mm at absolute coordinates; the number of
   points of the tile (i, j) is the Poisson quantile (mean 32.5) of hash(E, nfl_points, i, j,
   0), and its point k has the place 0.25 x (i + hash(E, nfl_points, i, j, k + 1, 1), j +
   hash(..., k + 1, 2)), the mark hash(..., k + 1, 3) and the name (i, j, k).
2. *How many.* With N the thickness of the nerve fibre layer at the candidate in um:
   per_mm = 1000 / max(30, 46 - 0.065 N) x smoothstep((N - 17.9) / 20.1) x *density* x
   *density_bed_0* x `rpc_more` (0.75): capillaries per mm across the fibres (a spacing of 46
   um falling to 30 um in a thick layer, Yu 2015; none below 17.9 um, the full number from 38
   um, Jia 2017). A candidate stays when per_mm > 1.5 and it lies farther than 0.55 disc radii
   from the centre of the disc.
3. *No two side by side.* The fibre direction of this rule: with v the vector from the centre
   of the disc to the place, d its length, e = v / d, phi the angle of v from the direction
   of the fovea, and t the unit vector across e on the side of the direction of the fovea,
   the direction is e + d x 15 degrees (in radians) x sin^2(phi) x t, normalised, where d >
   1.7 mm and |phi| > 43.8 degrees, and e elsewhere. (This is not `Layers.fibre_axis`, which
   the text of version 2 reads.) A candidate goes when another with a lower mark lies inside
   its ellipse, 0.2475 mm along the fibres and 0.567 / per_mm mm across (semi-axes); one pass.
4. *One capillary per candidate that stays*: its length is 0.25 + 0.45 h_1 mm
   (`rpc_length_range`), its level in the layer 0.25 + 0.65 h_2 of its thickness
   (`rpc_depth`), its radius 0.5 x lumen x clip(exp(0.10 x z), 0.62, 1.45) with z the normal
   quantile of h_3 held within 1e-4 of 0 and 1; h_1 to h_3 are hash(E, nfl_capillary, i, j,
   k, 1 to 3) of its name.
5. *Tracing.* From the candidate both ways along the fibre direction in steps of 0.012 mm,
   each step moved sideways by 1.6 um x a noise of 0.12 to 0.5 mm (stream `nfl_wave`). A side
   ends before the first step that is farther from the candidate than half the length, or
   where the layer has 17.9 um or less, or within 0.5 disc radii of the centre of the disc,
   or within the radius + 4 um of the nearest node of a drawn vessel of 30 um and more
   (looked for within 0.12 mm; whatever its depth). A capillary of fewer than 8 points is
   none.
6. *Its two ends.* An end joins the superficial bed when nodes of that bed lie within
   `rpc_join` = 0.09 mm of it; they are put in the order of their distance, then of x, then of
   y. If both ends have such nodes, one end takes its node of the largest lean and the other
   its node of the least: end 0 the largest when max(lean_0) - min(lean_1) >= max(lean_1) -
   min(lean_0), end 1 otherwise. If one end has such nodes and the other none, the first takes
   its nearest. An end without such nodes is tied to a drawn vessel (on the nerve head, where
   no superficial bed is): of the two ends the one for which (distance to the nearest feeding
   node of the request) + (distance of the other end to the nearest draining node) is the
   smaller is the feeding end; it is tied to that feeding node within `rpc_reach` = 0.30 mm
   by an arteriole (role 2, bed 0, radius 0.5 x lumen x `a1`, the pathway of that node), the
   other to its draining node within 0.30 mm by a venule (role 3, bed 0, 0.5 x lumen x `v1`). A
   capillary one of whose ends is neither joined nor tied is none.
7. *Depth*: max(10 um, level x thickness of the layer at the node). The join of an end to the
   superficial bed is a capillary of role 10 with the lumen of its capillary.

`reach` of this rule: 0.35 mm of half a capillary, 0.09 mm of a join and 0.25 mm of the
ellipse, 0.69 mm in all by its rules. Measured: 0.85 mm (six pieces in one eye with a halo of
0.8 mm; none with 0.9 mm), because a capillary stands only if both its ends are joined, and
what they join hangs on the growth of the superficial bed. So requirement 2 above is kept by
this rule in test and not by its text. Measured: 21.1 +- 6.1 mm/mm2 at 2 mm nasal (21.0
asked); the same in two fields in all 64 comparisons. Known faults: its capillaries are long
parallel lines that stripe a superficial slab; 142 +- 56 times per 3 mm field one of its
lumens passes through another lumen, 112 of them through drawn vessels (it ends before the
wall of vessels of 30 um and more only); on the nerve head it has been built by nobody in
this pattern.

**The text of version 2** (to be built and judged; where it names a section, a risk or a
question, it is one of version 2: its "3.1, step 2" is the hard core of the honeycomb, which
is gone, and its places and ties on the nerve head are those of the lattice of places, which
is gone too. The bed that follows this text has to say what takes their place.)

For each sheet k of 2.2, with `length_per_area` the share of the sheet in L_0 and `present`
as below:

1. Starting places: triangular lattice of 35 um (`rpc_lattice`), jitter 0.5; a place stays with
   probability 3 (target of the sheet) / (mean length x lattice density).
2. Each has a length uniform in 0.25 to 0.70 mm (hash) and a gap across the fibres of
   clip(0.48 / target, 0.014, 0.15) mm.
3. No two side by side: two places up to 0.35 mm apart clash when, in the frame of the fibre
   axis at the one of higher priority, they are nearer across than the mean of their gaps and
   nearer along than a quarter of the sum of their lengths. Which stay is decided as in 3.1,
   step 2, with three passes.
4. Each capillary is traced from its place both ways along `fibre_axis` in steps of 20 um for
   half its length. It ends where `present` says no: where the sheet is not (2.2: the layer too
   thin for it, the zone, the cup inside 0.55 disc radii), and 4 um before the wall of a drawn
   vessel whose lumen holds the depth of the sheet at that place (new, untested). In the
   network every step of 20 um is two straight pieces of 10 um (role 11, bed 0).
5. Depth by 2.2 with its two limits (the limits are mesh's: its bed has 0.4 % of its length
   below the layer, growth's 9.6 %). The levels of the sheets move over 10 um of thickness
   where a sheet is added (version 1 let them jump there: steps of 15, 14 and 29 um in one
   piece of 20 um; attack, fault 23).
6. Joins: along each capillary, every 0.14 mm (the first at a hashed offset), a capillary to
   the nearest point of another capillary of the same sheet within 0.07 mm, if there is one.
   Every capillary reaches out at each of these places. In growth only the one of two
   neighbours whose name comes first does, every 0.125 mm, and its bed is closed to 0.15 to
   0.21 only (anatomy judge). Two joins between the same two capillaries less than 40 um apart
   are one: the one that leaves the capillary whose name comes first. A join is a straight
   capillary of role 11 and bed 0, in pieces of at most 10 um, at the depths of its two ends.
   `rpc_join_every` 0.14 follows from Chan's loop area of 4,940 um2 at a spacing of 35 um.
   Untested.
7. **Where the bed meets the others** (version 1 gave no reach and nothing for the nerve head:
   attack, fault 7).
   - Off the nerve head the bed hangs on bed 1: at each end of a capillary and at every point
     of it whose step number is a multiple of 15 (0.30 mm; `rpc_link_every`), a *link* (role
     12, the lumen of a capillary) runs to the nearest point of an edge of bed 1 within
     `rpc_link_reach` = 0.12 mm in the plane, kept a fifth of the edge's length away from its
     two junctions; the edge is split there (a junction of three vessels). A second link that
     would land nearer than 10 um to one already on that edge is left out. Where no edge is in
     reach there is no link. The bed has no place of its own here: blood runs through it
     between the points where it hangs on bed 1.
   - On the nerve head (beds 1 to 3 are not there) the plan gives the bed places of its own
     (5.1, item 4) and ties to the drawn vessels (5.2, item 9): a place is put on the nearest
     point of a capillary of any sheet within `place_reach`.
   - A connected part of the bed (capillaries with their joins) that has neither a link nor a
     place falls under step 8 of 3.2 and is removed.
   - What is left of a capillary beyond its last join, link or place is a blind end and goes,
     as in step 6 of 3.2 (version 1 said this for every vessel in its step 8). Its length is
     not counted in `meta["removed"]`; `length_nfl` is calibrated on what stays (A1).
   Untested in a prototype and in the rig; how much of the bed the last rule takes on the
   nerve head, where no link holds an end, is not known (risk 5).

## 4. The thinnest drawn vessels: UNDER REVISION

**State.** Which vessels of the node table are drawn at all near the macula, and how the beds
are fed from them, is being decided elsewhere: two designs on top of the prototype are before
a judge, and a study of the growth engine runs beside them. **Its text follows.** Version 2's
decision (a cut by flow at 0.205 mm2 of tissue, below) was never built: the pattern that was
measured has a rule of its own, described here as "the rule that is carried", and the port
carries that rule behind the interface of this section.

**The interface is the plan of an eye** (`wiring.EyePlan`, 1.1). Both designs that are being
judged replace exactly this one thing of the prototype, and neither could use a narrower
hook that hands every drawn piece through a function and takes as many back. Everything
after the plan (`fields`, `beds`, the rest of `wiring`, `capillaries`, the generator of the
nerve fibre bed) reads of the trees of an eye what the plan holds and nothing else:

1. **The drawn table** (`plan.table`): the vessels that are drawn in every field, one row per
   node: `x`, `y`, `parent` (-1 for a root), `radius` (of the segment from the parent to the
   row), `vtype`, `site`, `node` (the row of the node table that the row is; -1 for a row
   that a rule made), `children`, `twig` (the terminal on whose twig the row lies, -1), `flow`
   (mm3/s in its segment). A rule may leave rows of the node table out and add rows of its
   own. Every row that it keeps as it is has the place and the radius of its row of the node
   table; a row that it made needs a role of its own in the format, which the text that
   follows has to add (1.3 has none).
2. **The pathways** (`plan.pathways`): one per terminal of the drawn table, with its vessel
   type, its kind (the beds that it feeds or drains, as letters of S, I, D), whether the kind
   was widened by a rule, its flow, and, for a venous pathway that drains the deep bed, the
   point where its collecting venule begins.
3. **Three draws of the tissue** that are not the pattern's own: which vessel is on top at a
   crossing (3.4), the waviness (3.2, step 13) and the four numbers of a course.

What a rule behind the interface has to keep: it is a function of the eye (the growth state,
the node table, the layer model, the parameters), and no field enters it; every choice is a
hash of whole-number names; the rows stand in an order that is the eye's; the flows of the
arterial rows add up at every fork and to the blood flow of the eye at the roots.

**The rule that is carried** (`wiring.eye_plan` with `drawn_rule=None`; from units, as the
prototype has it).

1. *Drawn*: every row of the node table, as it is. Nothing is left out, moved or widened.
2. *Terminals and twigs*: a terminal is a row with a parent and no child; its twig is the
   terminal and, upward, every row whose parent has one child and is no root (the topmost row
   of a twig is the last of these).
3. *No cut by flow.* The pattern knows three thresholds, all on the lumen and none on flow:
   the sleeve of an artery (none up to 12 um, whole from 20 um; on a twig none up to 15 um:
   3.3); a twig under `twig_ports_under_um` = 15 um takes capillaries anywhere along its last
   0.3 mm (5.1); a vein of `vein_strip_from_um` = 15 um and more can take capillaries
   directly (5.1). A drawn piece has role 1 when its row lies on a twig other than its
   topmost row, and role 0 otherwise.
4. *The flow of a pathway.* What leaves an arterial tree at a row, or enters a venous one, is
   its `flow` of the node table less that of its children, not below 0. Every row hands this
   to the terminal that is nearest to it downstream along the tree (rows are gone through
   from the deepest level upward, within a level in the order of the rows, and a row takes
   the terminal of the first child that makes its way strictly shorter). The flow of a
   pathway is what was handed to its terminal; the flow of a row is the sum over the
   terminals beyond it; both times *blood_flow* over the sum at the arterial roots.
5. *Kinds.* One number u in [0, 1) per pathway: hash(E, pathway_kind, vessel type, tissue
   site of the terminal) (a terminal without a site: 1.3). An arterial pathway is "I" (it
   feeds the intermediate bed straight) when u < 0.21 and "SI" otherwise (An 2020: 31 of 150;
   Cabral 2022: 22 %). A venous pathway takes its kind by the shares S 0.33, SI 0.25, SID
   0.155, ID 0.18, I 0.05, D 0.025, SD 0.01, in this order along u (between An 2020 and
   Cabral 2022). Then the deep bed gets a venule everywhere: every venous pathway whose kind
   holds D covers the disc of `deep_cover` = 0.45 mm about its terminal; the others are gone
   through in the order of the rows of their terminals, and one whose terminal is covered by
   none gets D added to its kind (`widened`) and covers from then on.
6. *Where a collecting venule begins.* For a venous pathway whose kind holds D: the point
   0.7 x 0.26 x (0.25 + 0.75 h_1) mm from its terminal in the direction 2 pi h_2 (h_1, h_2:
   hash(E, collecting_begin, vessel type, site, 1 and 2)). Then, twelve times: every two such
   points nearer than `collecting_apart` = 0.40 mm move apart along their line by 0.25 x
   (0.40 - their distance) each, and every point is pulled back to within
   `collecting_from_terminal` = 0.26 mm of its terminal. Last, a point that lies where the
   deep bed is not goes back to its terminal: where the inner retina has less than *t_crit* +
   45 um within 1.5 mm of the fovea, and within 1.05 disc radii of the centre of the disc.
   This is done once for the eye.
7. *The three draws*, in the package: `artery_on_top` by hash(E, crossing, ...) (3.4);
   `warp` by two noises of the streams `warp_x`, `warp_y`; `course_draws` by hash(E, course,
   ...) (3.2, step 13).

What the prototype has in the place of the hashes of items 5 to 7, and what the reference
test therefore feeds in (8.1): one number per tissue site from a generator seeded by the eye
for the kinds and for h_1, h_2 (a terminal without a site reads the number of its row modulo
the number of sites); a sine of the place for the crossing and for the four numbers of a
course; a generator seeded by the eye for the waviness.

What is known of this rule, none of it by the second measurement: 90.5 % of the places at
which the beds are fed lie on arteries under 15 um (the count of the builders of the first
version, unverified); 23 drawn vessels of 20 um and more enter a 3 mm field where a real
macula has seven to nine pairs, and a superficial slab shows two to three times as many
straight bright lines of middle width as a real scan (passed on by the builders from the
experiment on thin twigs). These are the trees', and they are what the pending decision is
about.

**The text of version 2** (the decision to be revised; "kept vessel" and "pathway vessel" are
its words for a segment at or above and below its cut; its "tip" is a terminal; its
references, to sections, risks and questions, are to version 2's own).

**Decision.** A segment of the node table whose `flow` is below `twig_cut` = 0.205 mm2 of
tissue is a *pathway vessel* (role 1); the others are *kept vessels* (role 0). 0.205 mm2 is six
tissue sites and 15 um of lumen in an eye of average calibre. The cut is on flow so that it
means the same vessels in an eye of thin and of wide calibres (a cut in um would move a large
number of twigs across it with the calibre trait, the effect that made fundus drawings of thin
eyes sparse). A pathway vessel keeps its course, its lumen, its type and its flow label. It
differs from a kept vessel in three ways: it has no capillary-free zone; it does not count as
a drawn arteriole or venule in the labels of large vessels, crossings and bifurcations that the
instrument model makes; and its tip is what the cells of the lattice take first (5.2).
Nothing is replaced and no row of the node table is left out. The cut is made once per eye,
in `fields.BedFields` (`kept`). A tip of a kept vessel (rare: a vessel of six sites that ends)
is treated as any tip.

**Why a cut, and why there.** Counted on eight eyes of average calibre in a 3 x 3 mm field (E5):

| Cut (um) | Artery-vein crossings among kept vessels | Kept arterioles and venules across the 1.2 mm circle | Kept length (mm/mm2) | Twigs below the cut where they leave a kept vessel, per mm2 (arterial, venous) |
|---|---|---|---|---|
| none | 76.4 ± 10.3 | 25.6 and 23.2 | 7.3 | - |
| 12 | 45.9 ± 7.6 | 20.0 and 19.1 | 5.9 | 6.7, 6.4 |
| **15** | **20.5 ± 3.8** | **14.4 and 14.0** | **4.2** | **8.4, 8.5** |
| 18 | 7.9 ± 3.4 | 10.4 and 10.1 | 3.0 | 7.7, 7.9 |
| 20 | 3.9 ± 1.2 | 9.0 and 8.9 | 2.5 | 6.9, 6.9 |
| measured | 17.2 ± 8.4 marked (ROSE-O, 39 images) | about 9 pairs (histology), 7 (OCTA) | 4.4 in labelled vessels drawn 3 pixels or wider (ROSE-O) | 9 to 11.6, 10 to 11 (An 2020, Cabral 2022) |

At 15 um three of the four numbers are met and the number of pathways is the highest of any cut;
the 9 pairs across the 1.2 mm circle would need 20 um, at which 4 crossings and 2.5 mm/mm2 are
left. The vessels below 15 um are single unbranched twigs (1.1 tips each, 0.2 mm long) that
carry half of the tissue of the field: they are what histology calls the arterioles and venules
of the second order (10.9 and 12.1 um), part of the bed.

**Why not the two other things the task allows.**
- *Joined to every capillary that crosses them* (the twig as a line of supply): tested in E8 on
  the real trees of three eyes. SD over mean of capillary speed stays 1.27 to 1.34 (points:
  1.33 to 1.42) and the way from artery to vein is cut short (pressure over the bed falls from
  19 to 6 mmHg, flow per capillary to a half), because arterial and venous twigs of the node
  table lie at any distance from each other.
- *Replaced by the model's own pathways*: no prototype has a generator of arterioles, and the
  engineering judge found that each prototype makes a whole network from a node table without
  the twigs under 12 um; so the twigs are not needed for a whole network, but nothing shows
  what would be gained by drawing others. The simpler option is taken.

**What the rig added.** On the plan of four eyes (W1) the twigs below the cut are what makes
the wiring work: 58 to 66 % of the feeding cells end on the tip of one, 98 to 99.5 % of the
arterial and 99 % of the venous pathways of the node table get something attached, and the
pathways per mm2 by the judge's definition (E6) come to 7.6 feeding and 8.5 draining on
average, inside the tolerance of 7 to 13 that no prototype met.

## 5. Connections and flow

**What is not carried from version 2, and why.** Version 2's 5.1 and 5.2 specified a lattice of
feeding and draining places over the fine retina, the move of a place out of a sleeve, ties
by nearest pairs with the terminals first, take-overs by bare terminals, trunks of collecting
venules chosen by a hard core, and terminal arterioles and converging venules marked along
the deep mesh. None of it was built: it was written for the honeycomb and was to be proven by
the wiring experiment of its work package 7, and the packages which that experiment needs
(the generators and the fields, 5 and 6) were not built before the honeycomb was replaced.
The grown pattern meets the trees at their terminals, as its starting design
did, and its wiring is whole by a rule on the graph (3.2, step 11). What version 2's plan was
for, an even flow, is what the pattern does not have (5.4). The struck rules stay readable in
version 2 (its 5.1 and 5.2); a repair of the flow may take them up again.

### 5.1 Where a pathway meets the beds (from the prototype; `wiring`)

The pathways of a field are those of the plan whose terminal lies in the built box. Of the
twig of each, the rows in the box are known with their distance along the twig from the
terminal. A pathway whose terminal lies within 1.02 disc radii of the centre of the disc has
the kind "S" in this field, whatever the plan drew. E is the key of the eye; "the cell" of a
place is its 1 um cell; a place "in a sleeve" is as in 3.3. "point(s)" of a pathway is the
point 14 um from its terminal in the direction 2 pi hash(E, place, cell of the terminal, 30 +
s).

**An arm** of a pathway at a place is a tip whose first steps are a vessel of the pathway
(with a radius, a kind and a role) and which then goes on as a capillary. n arms of the length
l at a place, with the number s: the first has the direction 2 pi hash(E, place, cell, s), or,
where a point to turn away from is named, the direction from that point to the place; arm k
(0 to n - 1) has that direction + 2 pi k / n + 0.5 (hash(E, place, cell, s, k + 1) - 0.5)
radians, no free step, and max(1, round(l / 0.010)) arm steps (halves to the even number: 8
for 0.085 mm).

**The superficial bed** (`superficial_places`). In this order, which is also the order of the
places:

1. *On twigs.* For a pathway whose kind holds S: the rows of its twig within `twig_reach` = 0.3
   mm along the twig from the terminal.
2. *Kept apart.* A feeding row of item 1 that lies within `apart` = 0.10 mm of a draining row
   of item 1 (of any pathway) goes; a pathway that would lose all its rows keeps the one
   farthest from its terminal. Then the same for the draining rows against the feeding rows
   that are left.
3. *Not closer than the bed is dense.* gap = 0.8 / sqrt(max(240 x *density* x *density_bed_1* x
   fall_1^2 x g_1, 1)) mm, read at the terminal (`points`: 240 per mm2; fall_1 and g_1 of 2.2):
   52 um on the plateau. From the terminal upward a row stays when it lies at least gap from
   the last row that stayed.
4. *Places.* Every row that is left and is not in a sleeve is a place on its drawn node: the
   draining ones in the order of the rows, then the feeding ones. Each sends two tips. With
   beta the direction of the vessel at the node towards its root (the mean of its pieces
   there), tip k (0 or 1) leaves at beta + 180 + s (25 + 30 u) degrees at a terminal and at
   beta + s (75 + 30 u) degrees elsewhere, u = hash(E, place, cell, 20 + k), s = +1 when (k is
   even) = (hash(E, place, cell, 19) < 0.5) and -1 otherwise: to the two sides of a twig, and
   forward at its end. Its free steps are ceil((sleeve of the node + 0.012) / 0.010) + 2.
5. *Veins that take capillaries directly.* A node of a drawn vein of `vein_strip_from_um` = 15
   um and more whose lower wall lies less than 5 um above the sheet (`bed_depth(1)` - depth -
   radius < 5 um) and is not in a sleeve is a draining place with one tip (tip 0 of item 4)
   when hash(E, place, cell, 15) < 0.12 x sqrt(fall_1^2 x g_1) (`spare_drains`).
6. *Thin twigs take capillaries anywhere.* For a pathway whose kind holds S and whose twig has
   two rows or more: every node on its twig (3.3) within 0.3 mm of the terminal, with a lumen
   under `twig_ports_under_um` = 15 um, not in a sleeve and not yet a place, is a place without
   a tip, feeding on an arterial and draining on a venous twig: a tip that arrives fuses.
7. *Twigs at the ring* (when the rules of the fovea apply): every node on any twig that lies
   less than 39 um outside the declared outline (`ring_twig_reach` 0.035 + `ring_band`), not
   in a sleeve and not yet a place, likewise.
8. *The chain of the ring* and the tips that leave it (3.2, step 4).

Every place of items 4 to 8 is a port (3.1, 7.1).

**The intermediate bed** (`intermediate_places`).

1. *Arrivals.* Every end of a tip that left the superficial bed is a passing place that sends
   one tip, along the heading that the tip had.
2. *Where the bed is.* The intermediate bed "is at q" when q lies farther than 1.03 disc radii
   from the centre of the disc, not inside R_2 + 0.02 mm (when the rules of the fovea apply),
   and fall_2^2 > 0.04 there.
3. *Beyond the end of the bed.* A venous pathway whose kind holds I, whose terminal lies off
   the nerve head and farther than `foveal_reach[1]` = 1.5 mm from the fovea, and at whose
   point(1) the bed is not, drains the deep bed instead: its kind becomes "D", or "SD" if it
   held S.
4. *Venules.* A venous pathway whose kind holds I and at whose point(1) the bed is has a
   draining place there, with two arms of 0.085 mm (`arms_icp_drain`; number 41): venules of
   the bed (role 3, radius 0.5 x lumen x `v1`).
5. *Hubs.* An arterial pathway off the nerve head, of either kind, has its hub at point(6);
   but when a draining place of item 4 lies within 0.15 mm of its terminal, at the distance
   d, the hub lies (0.10 - 0.5 d) mm from the terminal on the side away from that place. If
   the bed is at the hub, the hub is a feeding place with three arms of 0.085 mm
   (`arms_icp_feed`; number 42; the first away from that draining place where there is one):
   arterioles of the bed (role 2, radius 0.5 x lumen x `a1`).

**The deep bed** (`deep_places`). "The deep bed is at q, with the margin m" when q lies
farther than 1.03 disc radii from the centre of the disc and not inside R_3 + m.

1. *Arrivals.* Every end of a tip that left the intermediate bed is a feeding place that sends
   one tip along the heading that the tip had. Nothing else of the upper beds feeds the deep
   bed but the capillaries of 5.2.
2. *Collecting venules.* A venous pathway whose kind holds D, and at whose beginning of the
   plan (4) the deep bed is with the margin 0.03 mm, has a collecting venule in the plane of
   the bed. Its foot is point(2) where the bed is (margin 0), and else the beginning itself.
   With c the vector from the beginning to the foot and l its length, the venule is the chain
   of draining places at beginning + s c + 0.12 l (2 hash(E, collecting, cell of the
   beginning, 4) - 1) sin(pi s) n for s = k / count, k = 0 to count, count = ceil(l / 0.010)
   (one place when l is nothing), n being c turned by 90 degrees and normalised. Between
   neighbours runs a fixed vessel of role 6 whose radius rises in equal steps from
   `collecting_begins` (0.8) x 0.5 x lumen x `v3` at the beginning to 0.5 x lumen x `v3` at the
   foot. Three arms of 0.085 mm leave the beginning (`arms_dcp_drain`; number 43; the first
   away from the foot) and, when l is not nothing, three the foot (`arms_dcp_foot`; number
   45; away from the beginning): venules of the bed (role 3, `v1`). The swirl of the venule
   (3.2, step 6) is `swirl_deg` (30) x (2 hash(E, swirl, cell of the beginning) - 1) degrees.
   Set on: the three venules at the foot on the count of vessels at a foot in another design
   of round 2 (3.0 vessels at a foot) and on eye 6001.
3. *Landings.* An arterial pathway off the nerve head (in a box that holds a collecting
   venule) reaches the deep bed at one or two places: want = clip(1 + floor(its flow / 600
   pL/s), 1, 2) (`landings`, `flow_per_landing`). Candidates are the sixteen points 0.06 and
   0.11 mm from its hub (the place of item 5 above, or point(6) where there is none), in the
   directions 0, 45, ... 315 degrees, at which the deep bed is with the margin 0.02 mm. They
   are gone through in the order of falling (distance to the nearest draining place of the
   bed + 0.02 hash(E, place, cell, 8)); one is taken when it lies farther than 0.10 mm from
   every draining place and farther than 0.08 mm from those taken, until want are taken.
   Each is a feeding place with two arms of 0.085 mm (`arms_dcp_feed`; number 44; the first
   away from the nearest draining place): arterioles of the bed (role 2, `a1`).

Measured: collecting venules 4.33 +- 0.69 per mm2 of the ring 0.5 to 1.4 mm, lumen 19.2 +- 1.1
um (3 to 5; 15 to 21 asked); 3.75 vessels of the deep bed at a foot; draining places of the
intermediate bed per collecting venule 1.56 (published 1.53), and 0.87 of the collecting
venules have one within 60 um (0.85 to 0.97 published); inlets of the deep bed 44.1 per mm2,
of which 43.9 from the intermediate bed, 0.19 by an arteriole between beds and 0.19 from the
superficial bed (target E3 asks at most 1 % otherwise: met by count; by the solve of eye 6001,
0.31 of the inflow of the deep bed comes through capillaries between beds and 0.69 through
arterioles between beds).

### 5.2 Vessels between beds, and ties (from the prototype)

1. **The vessels of a pathway** (made when all three beds stand). "Has a vessel" says of a
   place that a piece came to it in growth.
   - Venous: if its place of the intermediate bed has a vessel, a venule between beds (role 5,
     radius 0.5 x lumen x `v2`) runs from that place to the terminal. If the foot of its
     collecting venule has a vessel, a venule between beds (0.5 x lumen x `v3`) runs from the
     foot to that place of the intermediate bed, or to the terminal where there is none.
   - Arterial: if its hub has a vessel, an arteriole between beds (role 4, radius 0.5 x lumen x
     `a3`) runs from the terminal to the hub. From the hub, or from the terminal where the
     hub is none, an arteriole between beds (0.5 x lumen x `a2`) runs to every landing that has
     a vessel.
2. **Where a tip changed beds** (role 11). From the end of every tip that left a bed for the
   bed below, a capillary to the node that its arrival place became there, if a vessel came to
   it. To the end of every tip of the intermediate or the deep bed that joined the bed above,
   a capillary from the nearest node of the bed (or beds) above within 0.05 mm in the plane.
   Their radius is r(p, 11) and r(p, 12) at the end p of the tip, with r(p, k) = 0.5 x lumen x
   clip(exp(0.10 x normal(E, lumen, cell of p, k)), 0.62, 1.45).
3. **At hashed nodes** (role 11). With asked_b of 3.2, step 5, at the node:
   - a node of the intermediate bed is chosen when hash(E, bridge, cell, 11) < 9.0 x 0.010 /
     max(asked_2, 1) (`bridges`: 9 per mm2), or, on the edge of the bed (3.1, step 9h), when
     hash(E, bridge, cell, 12) < 0.085 (`bridges_edge`: 8.5 per mm of edge); a chosen node gets
     a capillary from the nearest node of the superficial bed within 0.045 mm in the plane, of
     the radius r(node, 11);
   - a node of the deep bed likewise with 1.7 per mm2 and the numbers 13 and 14, from the
     nearest node of the intermediate bed, radius r(node, 13);
   - *inlets of the deep bed*: a node of the deep bed whose way to a draining place is longer
     than 0.09 mm, or none, is chosen when hash(E, bridge, cell, 15) < 25 x 0.010 /
     max(asked_3, 1) (`deep_inlets`); it gets a capillary from that node of the intermediate
     bed within 0.06 mm which has the largest lean (of equal ones the first in the order of
     creation), radius r(node, 16).
   A vessel between beds runs straight in space between its two nodes, with the bow and the
   swing of 3.2, step 13.
4. **Bare terminals** (`bare_terminal_ties`; after the removal of 3.2, step 11). A terminal of
   the box at whose node no piece that is not drawn stands is tied to the nearest node on
   which such a piece stands: of the superficial bed within `tip_tie_reach` = 0.08 mm in the
   plane; where there is none, of the intermediate bed; then of the deep bed (of nodes at one
   distance, rounded to 1e-9 mm, the one of the smaller x, then y). To the superficial bed the
   tie is an arteriole or a venule of the bed (role 2 or 3, bed 1), to a deeper bed one
   between beds (role 4 or 5); radius 0.5 x lumen x `a1` or `v1`; no pathway. A terminal with
   no node in reach stays bare and is counted in the description. Such a tie lies on a way
   because its far end does.

Measured (field proper of sixteen eyes): no terminal with nothing at it, no drawn vessel
beyond its last junction. The builders' own record of the built boxes has 0 to 2 terminals
left bare in the eight fields of 3 mm and 23 in the field of 6 mm of eye 6001, none of them in
what was measured; where they lie was not looked at (the built box of that field reaches the
nerve head, where no bed of the pattern stands).

Known faults of these vessels: a capillary of a bed and a vessel between beds pass through
each other's lumens 16.8 / 33.2 / 24.9 times per 3 mm field (superficial / intermediate /
deep), as in the designs of round 2; near the fovea, where the two sheets lie within a lumen
of each other, lumens of the superficial and of the intermediate bed pass through each other
8.9 times per field (2 to 16; all within 0.5 mm of the centre), more than in any design
before. The builders tried the intermediate bed beginning 7 um beyond the critical thickness
instead of 2: half of these overlaps for 35 to 50 um more of intermediate zone (two eyes,
unverified).

### 5.3 Lumens (from the prototype)

All in units of the lumen of the eye (the trait *lumen*, 6.5 um in the mean eye).

| Vessel | Lumen | From |
|---|---|---|
| a piece of a grown bed | 0.95 x a number of its strand (log SD 0.14 superficial, 0.10 deeper; held in 0.62 to 1.45) x a ripple along it (log SD 0.11, held in +-2 SD) x a factor of 1 to 1.75 (draining side) or 1 to 1.3 (feeding side) for what it gathers (3.1, steps 9e, 9f) | round 2; 0.14 set on pictures |
| the ring | 0.95 x a number of every six nodes (log SD 0.10) | the prototype |
| an arm of a pathway, a tie of a bare terminal | `a1` 1.22 (arterial), `v1` 1.42 (venous), at least; an arm keeps the larger of this and its lumen as a grown piece | An 2020: 8.4 and 9.8 um on a capillary of 6.9 um |
| arteriole from a terminal to its hub | `a3` 2.2 | units |
| arteriole from a hub to a landing | `a2` 1.58 | An 2020: 10.9 um |
| venule from the intermediate bed to its terminal | `v2` 1.75 | An 2020: 12.1 um |
| collecting venule, and its ascent | `v3` 2.9 at the foot and in the ascent, 0.8 of that where it begins | 18.8 um on a capillary of 6.5 um (An 2020; target E4) |
| capillary between beds | a number of its place (log SD 0.10; 0.62 to 1.45) | units |
| drawn vessel | the node table's | - |

No lumen is a function of solved flow (D13, D24). Measured: capillaries 6.48 +- 0.30 / 6.68 +-
0.31 / 6.72 +- 0.27 um in the three beds, SD within the ring 1.1 / 1.1 / 1.2 (6.5 +- 0.4 and
0.9 +- 0.3 asked: the SD of the deep bed at the upper edge), on eyes whose lumen trait had
6.6 um for its median (2.3).

### 5.4 Flow: owed

**What stands.** The law, the solver and the units (built: `hemo`): Poiseuille in every piece
with the in vivo viscosity of Pries and Secomb, plasma 1.2 cP, discharge haematocrit 0.42 in
the vessels of the node table and 0.36 in every other vessel, length in space. Nothing of the
geometry, of the lumens or of the labels follows from a solve (1.2, rule 5).

**The solve that the port carries** (`capillaries.network(flow=True)`) is the one that was
measured: version 2's conditions, with one reading added where version 2 used its plan of
places. It was run by both measurers with their own code on the saved networks; the
prototype's own solve (a given inflow at the base of every arterial twig and one pressure at
the base of every venous twig, the twigs being part of the solve) was measured by nobody and
is not carried.

1. *The trees.* The flow of a drawn row is its `flow` of the node table times *blood_flow* over
   the sum of that flow at the arterial roots (the flow of the plan, section 4, item 4, is the
   same wherever no row carries less than its children together). The pressure of the arterial
   tree falls from `artery_pressure` = 62 mmHg at its root, that of the venous tree rises from
   `vein_pressure` = 18 mmHg at its root, segment by segment by flow over conductance (radius
   of the row, length of the segment and not less than 1e-5 mm, haematocrit 0.42;
   `hemo.path_sum`). Along a segment the pressure goes by the share of the length.
2. *Roots.* A node of a drawn vessel at which a piece that is not drawn hangs is a root:
   venous on a vein, arterial on an artery.
3. *Demand.* The demands of the tissue sites (`plexus.site_demand` at `state["pts"]`) are
   spread with a quartic kernel of `demand_kernel` = 0.35 mm (weight (1 - (d / 0.35)^2)^2,
   normalised to 1 over the plane) and scaled so that their sum over the eye is *blood_flow*.
   **The reading added:** every arterial root receives the demand of the tissue that is
   nearer to it than to any other arterial root, summed over the points of a grid of 20 um
   over what is saved.
4. *The solve.* The graph is every piece of what is saved that is not drawn; a vessel that
   leaves what is saved ends there. One unknown pressure per node; the inflow of item 3 at
   every arterial root; the pressure of the venous tree at every venous root; conductance
   `hemo.conductance(radius, length, 0.36)` per piece; one call of `hemo.solve`. A part that
   touches no venous root is not solved and is listed.
5. *What is written.* `flow` and `speed` of every piece, `pressure` of every node; a drawn
   piece has the flow of its row and its nodes the pressure of the tree. `meta["flow"]`: the
   blood flow of the eye, the haematocrits, the rule for red cells (1.3), for every root its
   inflow and both pressures (the tree's and the solve's), the share of arterial roots whose
   tree pressure lies below the solved one, the share of venous roots that give blood, and
   what was not solved. Because of item 4 the flow of a piece near the edge of what is saved
   depends on the cut; flows are to be read in the field proper, as both measurers did
   (within 0.75 mm of the fovea and in the ring of 0.5 to 1.4 mm of a 3 mm field). How far in
   from the edge the cut is felt has not been measured.

**What the solve gives** (eight eyes; in brackets four eyes that no builder tuned on):

| | Target (7) | Measured | |
|---|---|---|---|
| F3 speed of red cells within 0.75 mm of the fovea, mean per strand | 1.0 to 1.6 mm/s | 0.93 +- 0.24 (0.59 to 1.36) [0.81 +- 0.17] | near: under the range in the mean |
| F3 flow per capillary there | 19.9 pL/s +- 25 % | 17.3 +- 4.1 (12.1 to 22.4) [15.6 +- 3.3] | inside in the mean; three of eight eyes under |
| F4 SD over mean of speed per strand, by bed | at most 0.90 / 0.90 / 0.95 | 1.41 / 1.10 / 1.04 [1.49 / 1.16 / 1.05] | outside |
| F5 share of the length of a bed below a tenth of its mean speed | at most 6 % | 13.0 / 9.6 / 9.6 % | outside |
| F6 speed in the deep bed over that in the two above | 0.7 +- 0.15 | 0.64 +- 0.07 | inside |
| F7 pressure that the solve needs at the arterial roots, weighted by inflow, beside that of the tree | reported | 67.8 +- 16 (39.2 to 94.6) beside 46.8 +- 2.9; the highest single root 142 to 893 mmHg [58.3 beside 47.2] | the solve needs 21 mmHg more than the tree has |
| F8 venous roots that give blood | at most 1 % | 4.5 +- 1.7 % | outside |

With every lumen that is not drawn set to 6.5 um the spread stays (SD over mean 1.35 over
the three beds), so it is the pattern's and the places', not the lumens'. With the roots of
one thin arterial part sharing one pressure it is 1.16, and the pressure needed 48.1 mmHg.
Conservation holds: the largest imbalance at a node is 1.5e-9 of its throughput.

**The open point is the rule of places and pathways** (5.1; section 4). A bed is fed and
drained where growth meets a twig, and the solve hands every arterial root the demand of the
tissue nearest to it. The builders' reading of the solve, which no measurer repeated: of the
pressure between the arterial roots and the veins, 32.9 of about 39 mmHg are spent in the
capillaries of the three beds, 1.9 in the vessels between beds and 4.2 in the bed of the nerve
fibre layer; the 8 % of roots that need more than 100 mmHg are single capillaries of the
superficial bed that are asked to carry the demand of a wide territory (122 pL/s where a
root has 48). Version 2's plan of places by demand was written against exactly this and has
never been built on this pattern. **No repair is specified here.** Whoever specifies one has
to settle, in this order: which vessels of the trees feed and drain the beds near the macula
(section 4, pending), how the demand of the tissue is handed to them, and only then lumens or
places. Until then `flow=True` writes a flow that is conserved, solved with a stated rule, and
uneven; the description says so in `meta["flow"]["note"]`, and question 2 of section 10 asks
what the flow is to be used for.

## 6. Randomness, independence of the field, variation between eyes

Three requirements stand over this section. They were the rules of the third round of
prototypes, and the pattern was accepted because it kept them in test; the port has to keep
them, and section 8 has a test for each.

- **R1. The same tissue in every field.** Where two fields of one eye overlap, no piece, no
  lumen and no label differs: field proper and saved margin; the same centre, another centre,
  an odd centre (1.2, rule 2).
- **R2. Randomness fixed in the tissue.** Every choice is a hash of whole numbers that name
  something in the tissue; no generator of random numbers is made; nothing is handled in an
  order that matters to the result (6.3); the same bytes come from fresh processes.
- **R3. A bounded reach.** Every rule reads the tissue within a distance that is stated by the
  rule or measured by building with less tissue round the field, and a field is built with
  room to spare beyond it (6.2).

### 6.1 Randomness fixed in the tissue (built; amended for the pattern)

- `seed_key(seed)`: the first 64-bit word of `numpy.random.SeedSequence(seed)`, so that seeds
  of any length are different eyes.
- `hash_u64(key, stream, *keys)`: h = mix(key xor mix(stream)); for each integer key k: h =
  mix(h xor mix(k)); mix is the finaliser of splitmix64 (z += 0x9E3779B97F4A7C15; z = (z xor (z
  >> 30)) x 0xBF58476D1CE4E5B9; z = (z xor (z >> 27)) x 0x94D049BB133111EB; z xor (z >> 31)).
  `hash01` = (h >> 11) / 2^53. `hash_normal` = the inverse normal distribution function
  (`scipy.special.ndtri`) of hash01 clipped to [2^-53, 1 - 2^-53]. `rehash(names)` = mix(names).
  The key is the key of the eye, or a name that a hash made: a bed, a tip and a place of the
  second wave are keys of the numbers that belong to them (amended: 1.1). Checked: for equal
  stream numbers the base's three functions return the prototype's numbers (`v3/checks`).
- Keys are identities of the tissue and nothing else: the indices of a lattice cell at absolute
  coordinates, a tissue site with the type of its vessel, the number of a node round the ring,
  the name of a tip or of a strand, the cell that holds a place. Never a row number of the
  node table as a key, and never a floating-point number.
- **A place is named by the cell that holds it**: its 1 um cell, (floor(x / 0.001), floor(y /
  0.001)). This is the pattern's way of giving a number to a node that growth made, and it is
  where the rule "never a floating-point number" is met by rounding: two computations of the
  same place that differ in a last digit name it alike unless a coordinate lies within that
  digit of a whole number of um (about one place in 1e12).
- A noise "of a to b mm" is sqrt(2 / 24) times the sum over 24 waves of cos(k . p + phi) at
  absolute coordinates, with direction and phase uniform and the wavelength log-uniform
  between a and b; `tissue.waves` makes the waves and `tissue.noise` sums them element by
  element, so that a place gives the same number wherever it stands in an array. A noise of
  the pattern is `waves(key, stream, (a, b), component=c)`, whose three numbers of wave n are
  hash(key, stream, c, n, 0) for the wavelength, (..., 1) for the direction, (..., 2) for the
  phase; the noises of the layer model keep the base's keys (n, 1 to 3) and their streams.
  `waves` computes a wave vector as 2 pi / (a (b / a)^s) with the functions of the C
  library; the prototype computed exp(ln a + (ln b - ln a) s) and the direction with numpy's.
  The two are the same number but for their last digits, so a wave vector of the port can
  differ from the prototype's by about 1e-16 of its size (8.1).
- No generator of `numpy.random` is made or used, in any module of this work.

**The streams.** `tissue.STREAMS` holds these names with these numbers. The numbers of the
pattern are those under which it was built and measured, so that the tissue of the package is
the tissue that was judged; the five of the layer model keep the numbers of the base; the
others are new. K is the name of a tip, B the key of a bed, E the key of the eye; "cell" is a
1 um cell.

| Name | Number | Key, and the whole numbers | Used for | In the prototype |
|---|---|---|---|---|
| `traits` | 0 | E; index | the traits (2.3) | a generator |
| `ring_noise` | 1 | E; wave, draw | the wobble of the outlines (2.4) | a generator |
| `depth_noise_1`, `_2`, `_3` | 8, 14, 20 | E; wave, draw | the depth of beds 1 to 3 (2.2) | a generator |
| `bed` | 777 | E; label | the key of a bed | the number 777 |
| `seeds_1`, `_2`, `_3` | 51001 to 51003 | B; i, j, draw: 0, 1 the point; 2 kept; 3 rank; 5 heading; 6 a third tip; 7 its side; 8 its angle; 10 + arm the name of a tip | seeds (3.1, steps 2, 3) | `seeds_svp`, `_icp`, `_dcp` |
| `place` | 51010 | B; cell, number: the name of a tip of a place. B; cell: the rank of a fixed node. E; cell, draw: 8 the order of landings; 15 a vein that takes capillaries; 19, 20, 21 the tips of a place on a twig; 31, 32, 36 the points beside a terminal; 41 to 45 and (41 to 45, k + 1) the arms | places (3.1, 5.1) | `place` |
| `wobble` | 51011 | K; 7 the gain; K; knot: the own turn; K; age, 9: the side on which a barred tip tries | a tip (3.1, 7.3, 7.4) | `wobble` |
| `branch` | 51012 | K; 77 the life; K; k, 0 to 3: when branch k is due, its side, its angle, its name; name of a place of the second wave; 0 or 1, 5: its two tips | a tip (3.1) | `branch` |
| `rank` | 51013 | K; 1: the rank of a tip. B; cell: the rank of a piece in the regression | 3.1 | `prune` |
| `lumen` | 51014 | B; cell: the name of a piece. E; cell, 11, 12, 13, 16: a capillary between beds | 3.1 step 9f; 5.2 | `lumen` |
| `bridge` | 51016 | E; cell, 11 to 15 | which nodes get a capillary between beds (5.2) | `bridge` |
| `axis` | 51020 | E; six components | the tissue's own orientation (3.2, step 6) | `axis` |
| `swirl` | 51021 | E; cell | the swirl of a collecting venule | `swirl` |
| `ripple` | 51022 | B; one component | the ripple of a lumen | `lumen_noise` |
| `patch` | 51023 | E; three components | the patchiness of a bed | `density_noise` |
| `collecting` | 51024 | E; cell, 4 | the bow of a collecting venule | `vortex` |
| `edge` | 51025 | E; two components | the ragged inner edges | `edge` |
| `second_wave` | 51026 | B; i, j, draw: 0, 1 the point; 3 rank; 5 heading; 9 name | 3.1, step 5 | `wave2` |
| `rim` | 51027 | E; one component | where the pull along the zone acts | `rim` |
| `sleeve` | 51030 | E; one component | the clearance along an artery | `sleeve` |
| `ring` | 51031 | E; arc: its lumen; E; k, 1 to 3: a vessel that leaves the ring | 3.2, step 4 | `ring_lumen` |
| `levels` | 51032 | E; cell, 22: a junction; E; name of a strand, 21: a strand | 3.2, step 8 | `planes` |
| `pathway_kind` | 52001 | E; vessel type, site | the kind of a pathway (4) | a generator |
| `collecting_begin` | 52002 | E; vessel type, site, 1 or 2 | where a collecting venule begins (4) | a generator |
| `crossing` | 52003 | E; the cell of 20 um | which vessel is on top (3.4) | a sine of the place |
| `course` | 52004 | E; cell, 1 to 4 | bow and swing of a course | a sine of the place |
| `warp_x`, `warp_y` | 52005, 52006 | E; wave, draw | the waviness of the tissue | a generator |
| `strand` | 52007 | E; role, two cells | the name of a vessel between beds (1.3) | a count |
| `pathway` | 52008 | E; vessel type, site | the name of a pathway (1.3) | a count |
| `nfl_points`, `nfl_capillary`, `nfl_wave` | 52010 to 52012 | E; tile, point, draw | the rule of 3.6 that is carried | generators and a sine of the place |

Where one use needs several numbers of one name, the number of the draw is the last key. A new
use gets a new name and a new number. The 42 names that the base carries for the honeycomb
(`cells_1`, `ring_cells`, `places`, `place_move` and the others) are struck; where a name of
this table is one of them (`lumen`, `edge`, `crossing`, `warp_x`, `warp_y`, `strand`,
`pathway`), it takes the number given here. Three streams of the prototype are not carried
because nothing reads them in the pattern that stands: `inlet` (51015), `tie` (51033) and the
draws of options that are switched off.

**What the prototype drew otherwise, and what follows.** Its layer model, its plan and its bed
of the nerve fibre layer came from the first round with generators seeded by the eye and a
stream (the traits; the noises of depth, of the outline and of the waviness; the kinds of
pathways and the beginnings of the collecting venules, one number per tissue site; the
candidates of the nerve fibre bed, tile by tile), and five choices were the number
mod(sin(127.1 x + 311.7 y + 74.7 s) x 43758.5453123, 1) of a floating-point place: which
vessel is on top at a crossing (s = 3), the bow, the turns, the size and the phase of the
swing of a course (31 to 34), and the length, the level and the lumen of a radial capillary
(21 to 23). Both measurers counted the generators as kept within R2, because each is a
function of whole numbers and gives the same bytes; the sine is a function of a last digit
(a change of x by 1e-13 mm moves it by 6e-7) and is what version 2's rule against hashing a
floating-point number was written for. In the package every one of them is a hash of this
table. Three things follow: the eye of a seed is another eye than the prototype's (2.3); the
pattern, which is everything of the rows from `bed` to `levels`, is the prototype's hash for
hash; and the reference test has to feed the prototype's numbers in (8.1).

### 6.2 Independence of the field, and the reach of a rule

- **Per eye and independent of any field by construction**: traits, layers, the three edges,
  the plan (the drawn table, pathways and their kinds, the beginnings of the collecting
  venules, flows), the distance rho of the rules of the fovea.
- **Per field**: the drawn pieces of the box in depth, the places, the three beds, the vessels
  between them, the bed of the nerve fibre layer, the removal, courses, the solve.
- **What is built and what is saved.** The network is built on field + margin (0.4 mm) + halo
  (`halo` = 1.0 mm) and saved on field + margin. A network saved for a small field is, piece
  for piece, the part of the network of a larger field (R1).
- **The reach of each rule**, as far as the rule itself bounds it:

  | Rule | Reads the tissue within | Bounded by |
  |---|---|---|
  | the seeds of a bed | half the sum of the gaps of two candidates, gap = `hard` / sqrt(seeds asked per mm2): 0.03 / 0.07 / 0.09 mm on the plateaus of the three beds, 0.3 to 0.5 mm where a bed is asked for least about the fovea | the rule; **the gap has no upper limit** (below) |
  | a round of growth | 0.034 mm (filopodia 0.024 + step 0.010) | the rule |
  | the 24 rounds of one bed | 0.82 mm | the rule |
  | the second wave | the distance `far` of a place, 0.04 to 0.4 mm, within the rounds | the rule |
  | a way (the factor of a lumen, the lean) | 0.30 mm | the limit of the search (`gather_reach`) |
  | the removal of dead branches | 0.5 mm | the rule (`prune_reach`); 0.3 to 0.4 mm by its own check |
  | a sleeve | 0.2 mm | the search for the nearest node |
  | the axis to a collecting venule; from artery to vein | 0.50 mm; 0.3 mm | the searches |
  | drawn vessels: pieces, lowering at crossings | 0.25 mm beyond the box; 0.3 mm | the searches |
  | places on a twig kept apart; a tie of a bare terminal; a capillary between beds | 0.10 mm; 0.08 mm; 0.06 mm | the searches |
  | the rule of 3.6 that is carried | 0.69 mm by its rules | not bounded: an end joins a node that growth made |
  | the solve | what is saved | the cut (5.4) |

- **Growth has a measured reach and no proven bound below what is built.** The three beds are
  grown one after the other and each reads the one before (3.0), so by rule their reaches
  add: 3 x 0.82 mm and a way of 0.30 mm, about 2.8 mm for a lumen of the deep bed. That bound
  is of no use: it is nearly three times what is built. What holds the pattern is a
  measurement. Built with less tissue round the field and compared with the default build
  (second measurement, seven builds of three eyes): with a halo of 0.6 mm the grown beds
  change up to 0.73 mm (pieces) and 0.87 mm (lumens, the deep bed of eye 6007) from the edge
  of the built box, the bed of the nerve fibre layer up to 0.77 mm; with 0.8 mm one eye loses
  six pieces of the bed of the nerve fibre layer 0.85 mm from that edge and another nothing;
  with 0.9 mm nothing; with 1.5 mm in place of 1.0 mm what is saved is the default build piece
  for piece (two eyes; the builders: 1.2 mm, eight eyes, the same). The builders found 0.87
  and 0.85 mm in 17 builds of 11 eyes, and 0.72 mm in their first seven: more builds may find
  more. **The room to spare is 0.13 mm of 1.0 mm, and it is a measurement of at most twenty
  eyes.**
- **A reach that grows where a bed thins out** (computed from the rule; no such field has
  been built). A candidate for a seed keeps others away as far as its gap, and its gap grows
  as the length asked for falls (3.1, step 2): 0.54 mm where the intermediate bed is asked
  for 7.4 mm/mm2 (the temporal field), 2.8 mm where it is asked for 3 mm/mm2 (about 7.5 mm
  from the fovea). Such a candidate is rare there (0.04 per mm2 at 3 mm/mm2), but it decides
  on seeds 1.4 mm and more from it, which is beyond the halo. In a field at the fovea the
  largest gap is about 0.5 mm by the same computation, inside the zone of a sparse eye, and
  the measured reach includes it. A limit on the gap would bound the rule; it would also change the
  tissue wherever a gap is above the limit, so it is a change of the pattern and not part of
  the port (10, risk 3). Test 51 runs on the temporal fixture too and shows whether the halo
  holds there.
- **The test that guards it** (8.2, test 51): for the eyes of the test, the field built with
  the default halo and with a halo of 1.5 mm must save the same network to the last bit. It
  fails as soon as a reach beyond 1.0 mm is met in one of them. The report of work package I
  measures the reach itself (halo 0.6 mm against the default) on every eye that it builds,
  and prints the largest; a reach above 0.9 mm in any eye is a reason to raise `halo`, which
  costs time by the area of the built box (10.5 s for 3 mm with 1.0 mm; about 12 s with 1.2
  mm).
- **Three things that the halo does not bound, each reported or refused instead of
  hidden**: a dead branch wider than 0.5 mm, which stays (`meta["removed"]`: one vessel of
  0.22 mm in one field of 50, on a branch wider than the bound); the innermost vessels of a
  bed, which are marked only when the fovea lies in the
  built box (3.2, step 1): `network` refuses, with `ValueError`, a field whose saved square
  comes nearer to the fovea than the largest radius of R_3 + `ring_depth` while its built box
  does not hold the fovea, which can happen only with a halo below that number (0.64 mm in
  the widest of three eyes); and the flow of a piece near the edge of what is saved (5.4).

### 6.3 Order: where it enters, and why the result is the same in every field

Arrays are filled in an order, and in several places a rule needs "the first". R1 and R2 hold
because every such order is an order of the tissue. **The order of creation** of a bed is: the
places in the order in which the field lists them (5.1), then the seeds in the order of their
cells (i, then j); the tips of step 6 of 3.1 in the order given there; then round by round:
the two tips of every far place of the second wave (all along their headings, then all
against, each in the order of the cells), and the branches in the order of the tips that
made them; the nodes of a round in the order of their tips; the pieces of a round in the
order: fusions of 7.1, fusions at a seam, fusions of barred tips, steps, each in the order of
the tips.

*The order of creation of any two things of a bed is the same in every box that holds both.*
For the places: the field lists them in an order of the eye (rows of the drawn table; the
nodes of the box, which are rows in the order of their numbers and then the points between,
segment after segment; the nodes of the ring by their number). For the seeds and the places
of the second wave: the order of lattice cells. For everything made in a round, by induction:
it is ordered by the tip that made it, and the order of two tips follows from when and by
what they were made, not from which other tips a box holds.

Where an order is used, and why it is harmless:

1. *A round* reads the state that it began with: what the filopodia find, the turn and the
   step are functions of the nodes of earlier rounds. Within the round the sequence is fixed
   (7.1 fusions, 7.2, 7.4 seam, 7.4 barred, steps, 7.5, 7.6), and a later part reads of an
   earlier one only which tips have ended.
2. *One occupancy cell, several nodes of a batch*: the highest rank, a hash. *Several tips
   that join one tip*: by rank. *Seeds and far places that clash*: by rank, in one pass; the
   rule is a rule on sets.
3. *The nearest of two nodes at one distance*: the first in the order of the occupancy cells,
   which lie at absolute coordinates.
4. *Equal nodes, doubled pieces, crossings*: the first in the order of creation.
5. *Regression*: the longest strand, lengths rounded to 1e-9 mm, then the least hash.
6. *Junctions of four*: in the order of (x, y), places of the tissue. A junction waits when a
   neighbour that shares a piece with it was handled first, so the result at a junction can
   depend on a chain of such neighbours; the chain is as long as junctions of four that touch
   each other, and three passes handle what waited.
7. *The removal*: blocks of a graph; no order.
8. *Ties and joins*: the nearest node, then the smaller coordinates (bare terminals; the ends
   of radial capillaries); the largest lean, then the order of creation (inlets of the deep
   bed).
9. *The plan*: the order of the rows of the node table, twice: the rule of cover for the deep
   bed (4, item 5) and the hand-over of flow to a terminal (item 4). The node table of an eye
   is made once and nothing renumbers it. (Version 2 asked that a node table with its rows in
   another order give the same plan; the pattern does not keep that, and the test is struck.)

Where the result is **not** shown to be independent of an order, each without a case in 144
records of two fields compared: two ways of exactly one length to a draining place (which
one the search takes depends on the numbering of the nodes; the lengths are sums of
floating-point lengths of pieces); two nodes of another bed at exactly one distance from a
node that gets a capillary between beds (the search structure decides); and, at the border
of the built box only, the distance of a far place to the nearest supplied cell, which is
cut off by the edge of the occupancy.

### 6.4 Variation between eyes

From the engine: landmarks, the zone it keeps free, calibres, the demand of the macula. From
2.3: the pit and its floor, the critical thickness, the scale of the layers and of the nerve
fibre layer, capillary density overall and per bed, capillary lumen, the clearance beside
arteries, total flow, the phase of the outlines. From the tissue: every pattern. A wider zone
is asked for through layer parameters (*t_crit*); the zone can widen without the layers
changing. A local change that no number expresses is asked for with a subclass of `Layers`
(1.1). Measured between the eight eyes of the prototype: SD over mean of the length per area
0.11 / 0.06 / 0.09 in the three beds and 0.08 for their sum (0.10 in vivo, Pinhas 2014), with
a density trait of SD 0.08 where the package has 0.10.

## 7. Targets

**A target is a diagnostic, not a test threshold.** Each row is one quantity with its
definition, a value to aim at and the tolerance for the mean of eight eyes. There is no sum of
them, no count of how many are met, and none is to be made: a row is read by itself. Only
invariants are tests (section 8): what a network must have whatever the eye, such as a ring
that is closed or a piece that is the same in two fields. A row marked "outside" is a known
difference from real eyes that is written into the documentation, not a failing test.

Definitions are those of `vnv/capillary_anatomy.py` (built: 53 targets with their measuring
functions, on (nodes, segments, description, layer grid)). "Capillary": a piece of the roles 7
to 11; "vessel of bed b": a piece with that bed label; "drawn": roles 0 and 1 (1.3). "8 eyes":
eight grown eyes, 4 x 4 mm at (0.5, 0) unless said; "3 mm at the fovea" and "the temporal
field": 3 x 3 mm at (0, 0) and at (-4.24, 4.24).

**Measured** is the second independent measurement of the prototype (0.1; eyes 6001 to 6008,
whose traits are the prototype's and not the package's: 2.3), by a code that no builder of the
pattern wrote. **Reading** is that measurer's reading of the row against the target: *inside*,
*near* (outside the tolerance by less than the spread between eyes, or inside in the mean and
outside in single eyes), *outside*, or *not measured* for this pattern. A number that the
builders alone measured is marked so. The last column says what version 3 does with the row:
*stands*, *reworded* (the quantity is the same and the words fit the pattern), *changed* or
*struck*, each with the reason. Work package I measures every row again on eight eyes of the
package.

### 7.1 The targets of version 2

| # | Quantity, and how it is measured on the graph | Target; tolerance for the mean of 8 eyes | Measured | Reading | In version 3 |
|---|---|---|---|---|---|
| A1 | Length of the vessels of each bed per area, by bed label, in a 1 x 1 mm window at (2, 0): projected centreline length over area | 21.0 / 26.9 / 23.6 / 21.7 mm/mm2 (Chan 2012); ± 12 % each | 21.1 ± 6.1 / 27.5 ± 4.1 / 25.3 ± 1.7 / 23.8 ± 2.3 | inside (+2, +7, +10 % in beds 1 to 3) | stands. Bed 0 by the rule that is carried; it is measured again when 3.6 is exchanged |
| A2 | The same by depth, in the layers of the layer file | same; ± 12 % | - | not measured | stands. To expect: the intermediate bed lies on two levels, and 15 % of its length is above `z_ipl_inl` - 9 um (K1) |
| A3 | Mean area of enclosed loops from wall to wall, per bed, same window | 4,940 / 3,954 / 5,424 / 6,867 um2 (Chan 2012); ± 25 % | bed 1 with the drawn vessels 3,175 ± 544 (alone 4,015 ± 510); bed 2 7,469 ± 1,269; bed 3 8,275 ± 1,306 | bed 1 inside (20 % under), bed 3 inside (21 % over), **bed 2 outside (38 % over)**; bed 0 not measured | stands. The numbers are of a raster that reaches beyond the window, so that no loop is lost at its edge. By the rule on which the builders set their numbers (the window alone) they are 3,649 / 6,181 / 6,627. The report states its rule and prints both. Bed 0 has no loops by the rule that is carried (3.6) |
| A4 | How closed a mesh is: share of the window inside enclosed loops over what a closed mesh of that loop size gives | 1; at least 0.85 for beds 1 to 3, at least 0.60 for bed 0 | 0.72 ± 0.13 / 0.78 ± 0.04 / 0.76 ± 0.10; the share itself, uncorrected: 0.89 (bed 1 with the drawn vessels; 0.64 alone) / 0.96 / 0.91 | **outside** in all three beds, as in the design the pattern starts from; bed 0 not measured | stands, and is no longer a condition of one design. The superficial bed is open by rule where it ends at a sleeve (3.3). Both numbers are reported |
| A5 | Capillary lumen, length-weighted mean and SD within the window | 6.5; 0.9 um; ± 0.4; ± 0.3 | 6.48 ± 0.30 / 6.68 ± 0.31 / 6.72 ± 0.27; SD 1.1 / 1.1 / 1.2 | inside; the SD of the deep bed at the upper edge | stands. The eyes measured had a lumen trait of 6.6 um in the median, those of the package have 6.5 |
| A6 | Share of junctions with four or more vessels; capillary length between junctions | three-way junctions; 40 to 230 um; at most 0.10; the length is reported | 0.044 ± 0.005 (by bed 0 / 0 / 0.013; 0.28 where labels meet); 69 / 69 / 72 um | inside | reworded: the pattern has no places with four vessels by rule; a junction of four is split (3.1, step 9d) but at a place of a pathway |
| A7 | Capillary length over chord between junctions, mean per vessel | 1.31 ± 0.40 on chosen segments; at least 1.10 | 1.17 / 1.16 / 1.11 | inside | stands |
| B1 | Superficial capillary length per area in a 45 um band outside the outline of the ring | 30.3 to 34.0 (Tam 2010); 28 to 37 | 33.6 ± 2.5 | inside | stands |
| B2 | Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 (Rosen 2019); ± 0.08 | 0.89 ± 0.06 | **near**: the edge is too full by 0.03 beyond the tolerance | stands |
| B3 | Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre | 35; 46 (Pinhas 2014, one focus); ± 20 % | 34.6 ± 9.6; 51.4 ± 3.2 | inside; two eyes with large zones have 20 in the first ring | stands |
| C1 | Depths at 1 mm temporal: the three highest maxima of the depth profile of all vessels that are not drawn, blurred to 6.3 um | 67 / 115 / 157 um (Lavia 2020); ± 12 um | - | not measured | stands. Untested with two levels in the intermediate bed, which may split its maximum |
| C2 | Separations there by label | 48 / 42 um; ± 8 um | - | not measured | stands |
| C3 | Intermediate bed below 26 % and below 10 % of its plateau on the temporal-superior diagonal | about 6.0 and 8.2 mm; ± 0.8 mm | - | not measured: every field measured lies at the fovea | changed: version 2 declared a miss for the second number because its mesh ended at 5 mm/mm2. The grown bed has no such end by rule (no seed below 3 mm/mm2, tips still grow in); what it does there has not been built (10, risk 5) |
| C4 | Bed 0: spacing across the fibres on circles 0.25 to 1.0 mm beyond the disc edge | 30 to 42 um (Yu 2015); inside | - | not measured | stands; with 3.6 |
| C5 | Bed 0: share of its length below the NFL/GCL border | 0; at most 1 % | - | not measured | stands; with 3.6 |
| C6 | Capillaries on the nerve head | present; more than 5 mm/mm2 | - | not measured; no field on the disc was built | stands; test 60 builds the field |
| C7 | Share of the temporal field on which the deep bed is built, and the intermediate bed at 6 mm temporal, in the eyes with the largest *t_crit* | 1; present; at least 0.99 | - | not measured | stands. `bed_present` is built so (2.2); the grown bed there is not |
| D1 | Zone area over at least 200 eyes that are not grown (outline R_w) | 0.278 ± 0.101 mm2 (Linderman 2018); mean ± 0.025; SD 0.08 to 0.12 | as built, 300 seeds: 0.270 ± 0.102; the eight grown eyes, all vessels projected: 0.282 ± 0.086 | inside | stands |
| D2 | Acircularity of the polygon through the innermost capillaries at 10 um; axis ratio; interquartile range of the long axis | 1.13 to 1.19; 1.19 ± 0.12; 47.6 degrees; tolerance 1.10 to 1.22; 1.12 to 1.24; 40 to 56 | 1.097 ± 0.022; 1.19 ± 0.085; the third not measured on eight eyes | **near** for the first (the ring is the layer model's line, an even line); inside for the second | stands. As built on R_w of 300 seeds: 1.13 ± 0.04 and 1.16 ± 0.09 |
| D3 | Deepest point of any vessel, drawn or made, inside the declared outline | 0; at most 3 um | 0.96 ± 0.62 um; at most 2.2 um in eight more eyes | inside | stands. It also counts the case that the pattern has no rule for: a drawn vessel inside the outline (10, risk 7) |
| D4 | Inner retina at the innermost capillary, over eyes | 68 and 66 ± 9 um (Chui 2014); mean 62 to 72 | - | by construction (*t_crit* 67 ± 9); not measured | stands |
| D5 | Largest circle that fits the zone of each bed label | 515 / 522 / 740 um (Bonnin 2024, 10 eyes); ± 120 um; weighs lightly | 497 ± 81 / 590 ± 74 / 729 ± 100 | inside | stands |
| D6 | The terminal ring is one closed chain of capillaries of the role of the ring | yes; every eye | 16 of 16 eyes | inside | reworded (role 8). It is now also an invariant: the ring is laid as one chain (test 44) |
| E1 | Terminals of drawn vessels in the field with no vessel at them | 0; 0 | 0 in sixteen eyes (field proper); no drawn vessel beyond its last junction | inside | reworded: version 2 counted tips "with no root within 30 um" of its plan of places. By the builders' record 0 to 2 terminals stay bare in the built boxes of the 3 mm fields and 23 in that of one 6 mm field, outside what was measured (5.2); a bare terminal is listed in the description |
| E2 | Arterial pathways by the first bed that their blood meets, superficial : intermediate : deep | 79 : 21 : 0 (An 2020); ± 7 points | - | not measured | stands. By rule 21 % of the arterial pathways are drawn to feed the intermediate bed straight (4, item 5) |
| E3 | Inlets of the deep bed that do not come from the intermediate bed, as a share of its inlets | 0 where bed 2 exists (An 2020, Cabral 2022, Bonnin 2024); at most 1 % | 44.1 inlets per mm2: 43.9 from the intermediate bed, 0.19 by an arteriole straight from a drawn artery, 0.19 from the superficial bed (0.9 %) | inside by count. By the solve of one eye the deep bed takes 0.31 of its inflow through capillaries between beds and 0.69 through arterioles between beds | changed: version 2 asked that the inflow come "through a diving arteriole", which was its own design. The sources say that the deep bed is fed from the intermediate bed, and the measurers held the pattern against that |
| E4 | Collecting venules per mm2 of the ring 0.5 to 1.4 mm; their lumen | 3.5 to 4.3; 18.8 ± 4.0 um; tolerance 3 to 5; 15 to 21 | 4.33 ± 0.69; 19.2 ± 1.1 | inside | stands |
| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 %; 28 to 46 % | - | not measured | stands. By rule 37 % are drawn so, and more after the rule of cover (4, item 5) |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11; tolerance 7 to 13 | - | not measured | stands; it is a number of the trees and waits for section 4 |
| F1 | Nodes of vessels that are not drawn, other than roots, out of balance by more than 1e-9 of their throughput | 0; 0 | largest imbalance 1.5e-9 of the throughput (one eye, the measurer's solver) | at the bound | changed: version 2 counted the nodes of drawn arteries too. In the solve that is carried a drawn row has the flow of the node table and a root the demand of the tissue nearest to it (5.4), so a drawn artery is out of balance by rule. It is also a test (47) |
| F2 | Blood delivered to the veins over nominal, per tile of 1 mm2 | 1; 0.9 to 1.1 | - | not measured | stands |
| F3 | Flow per capillary within 0.75 mm of the fovea (mean per vessel between junctions); speed of red cells there | 19.9 pL/s; 1.18 to 1.49 mm/s; ± 25 %; 1.0 to 1.6 | 17.3 ± 4.1 pL/s (12.1 to 22.4); 0.93 ± 0.24 mm/s (0.59 to 1.36) | flow inside in the mean, three of eight eyes under; speed **near** (under the range in the mean) | stands |
| F4 | SD over mean of capillary speed per vessel between junctions, per bed | 0.50 ± 0.056 (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.41 ± 0.12 / 1.10 ± 0.05 / 1.04 ± 0.06 | **outside** | stands; owed (5.4) |
| F5 | Share of the capillary length of a bed below a tenth of its mean speed | about 2 % of capillaries without red cells; at most 6 % | 13.0 / 9.6 / 9.6 % | **outside** | stands; owed |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 (Hwang 2023); ± 0.15 | 0.64 ± 0.07 (one eye at 0.52) | inside | stands |
| F7 | Pressure that the solve needs at the arterial roots, weighted by inflow, beside that of the tree; share of arterial roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported | 67.8 ± 16 mmHg (39.2 to 94.6) beside 46.8 ± 2.9; the highest single root 142 to 893; 0.64 of the roots of one eye | no target: the solve needs 21 mmHg more than the tree has | stands as a report |
| F8 | Venous roots that give blood to the beds | 0; at most 1 % | 4.5 ± 1.7 % | **outside** | stands; owed |
| F9 | Mean speed in the terminal ring over that of bed 1 at 400 to 1000 um outside it | about 1; at least 0.6 | - | not measured | stands |
| G1 | 3 mm at the fovea: artery-vein crossings among drawn vessels | 17.2 ± 8.4 marked on 39 images (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880); 10 to 28 | - | not measured for this pattern (about 80 in every design before it; the rule is unchanged) | stands; a number of the trees, waits for section 4 |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | - | not measured | stands; with section 4 |
| G3 | Drawn arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA; reported | - | not measured; 23 drawn vessels of 20 um and more enter a 3 mm field (passed on by the builders, unverified) | stands; with section 4 |
| G4 | Pairs of an artery and a vein of the node table whose lumens overlap in space | 0; 0 | 6 of 623 crossings in eight eyes | **near** | stands |
| H1 | Vessels that are not drawn through the lumen of a drawn vessel: crossings at one depth per mm2; length inside such a lumen | 0; 0 | 14.2 ± 4.8 per mm2; 0.44 ± 0.15 mm/mm2 | **outside**, as in every design that carries the drawn vessels in this way | reworded (version 2 gave a length per field). Open (10, risk 9) |
| H2 | Length of drawn vessels whose wall is below z_inl_opl | 0; 0 | - | not measured (no peripheral field) | stands; the limits that version 2 wrote against it are not carried (3.4, rule 5) |
| H3 | Length taken out of what is saved by the removal of dead branches (3.2, step 11), over the length not drawn there; pieces left standing on no way in what is saved | 0; at most 0.5 %; 0 | 0.46 % (0.16 to 0.78 % by field, 50 fields); none left in 49 fields, 21 pieces (one vessel of 0.22 mm) in one | **near**: single fields over | reworded: version 2's small parts and repairs are gone; the removal is one rule |
| H4 | Places of the plan that found no junction within `place_reach` | 0 | - | - | **struck**: there is no lattice of places. What it guarded is counted by E1 and by `Bed.place_node` (a place to which no vessel came is listed in the description) |
| H5 | 3 mm at the fovea: share of the length of bed 1 in its largest connected part | near 1; at least 0.95 | 0.948 ± 0.022 (0.916 to 0.985); 0.938 on eight more eyes (0.902 to 0.976); beds 2 and 3: 1.00 | **near**: under 0.95 in ten of sixteen eyes | stands. The cost of the sleeve (D19) and of the dip (3.2, step 5) |
| I1 | Beside drawn arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over the plateau | near 0; at most 0.10 | 0.047 / 0.057 for 20 to 30 / 30 to 45 um (eight 3 mm fields); 0.048 / 0.040 / 0.017 with 45 to 70 um (one 6 mm field) | inside | stands |
| I2 | The same arteries: width of the zone by the length that is missing; spread of it between the classes | 36 to 39 um a side (Tang 2021); tolerance 25 to 45; spread at most 8 um | 29.8 / 26.0 (3 mm fields); 28.8 / 31.7 / 33.3 (6 mm field) | inside the tolerance, under the published width | stands |
| I3 | Beside arterial twigs under 15 um: distance from the wall at which the density reaches half of its plateau | 0; at most 5 um | 0 um; 0.84 and 0.74 of the plateau within 20 um | inside | reworded: version 2 said "pathway vessels", which its cut by flow defined |
| I4 | Beside drawn veins under 45 um: the same distance | 0; at most 5 um | 0 um; 0.87 / 1.0 / 0.81 of the plateau within 20 um | inside | stands |
| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen | 0; 0 | 0 and 0 in 64 comparisons on twelve eyes | inside | changed: these two are requirements (6, R1) and tests (50), no longer targets. Version 2's third part (the flow of a piece within 2 %) is struck: the flow near the edge of what is saved depends on the cut (5.4), and nobody compared flows |
| K1 | Between 1 and 3 mm from the fovea: share of the deep bed that lies in the slab a device calls deep, by the rule of each preset and the layer file. Beside it: the slab of the intermediate bed | 1; at least 0.95 for each rule | deep bed not measured; intermediate bed: 0.149 of its length (0.093 to 0.207 by eye) above `z_ipl_inl` - 9 um, none below `z_ipl_inl` + 15.6 um | not measured | stands. New fact: a seventh of the intermediate bed falls into the superficial slab of the preset that cuts 9 um above the IPL/INL border (10, risk 6) |

The slab rules for K1 (from version 2; depths in the names of the layer file, an offset added
downward; `z_rpe` is the surface that a device fits, `rpe_share` = 0.25 of the distance from
the external limiting membrane to Bruch's membrane above Bruch's membrane, as built):

| Preset | Superficial slab | Deep slab |
|---|---|---|
| Optovue (AngioVue) | `z_ilm` to `z_ipl_inl` - 9 um | to `z_opl_onl` + 9 um |
| Topcon (Triton) | `z_ilm` + 2.6 um to `z_ipl_inl` + 15.6 um | to `z_ipl_inl` + 70.2 um |
| Zeiss | `z_ilm` to 0.7 (`z_rpe` - 110 um) | to `z_rpe` - 110 um |

### 7.2 Targets that the third round added

Each was a row of the measurers' table; where the sources give no number, the row is
reported and has no tolerance.

| # | Quantity, and how it is measured on the graph | Target; tolerance | Measured | Reading |
|---|---|---|---|---|
| A8 | Spread between eyes of the length per area of a bed (SD over mean), beds 1 to 3; their sum | 0.10 in vivo (Pinhas 2014, 16 eyes); no tolerance | 0.11 / 0.06 / 0.09; 0.08 | inside |
| A9 | Capillary length of the intermediate bed over that of the superficial bed, in the ring 0.5 to 1.4 mm | 0.88 (Chan 2012, at 2 mm); reported | 1.03 (26.3 against 25.6 mm/mm2) | no tolerance; the intermediate bed is longer than the superficial one in the ring |
| A10 | Enclosed loops under 100 um2 between centrelines, per mm2 (bed 1 with the drawn vessels / bed 2 / bed 3) | 0 | 71 ± 21 / 7.6 ± 4.5 / 10.1 ± 2.3 | **outside** for bed 1: the sheet passes under drawn vessels, whose centrelines close slivers with it in projection |
| B4 | Direction of the superficial capillaries to the radius from the foveal centre (cos^2; 0.5 without order): 30 to 300 um outside the edge of the zone; in bands 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um behind the ring | below 0.5; about 0.4 in the bands. Both from hand tracings as two builders measured them, each with his own code (0.30, and 0.39 to 0.46, on regions 1 to 30 of Giarratano's set; 0.40 and 0.41 within 60 um of the border); not repeated by the measurers | 0.45 ± 0.03; 0.43 / 0.42 / 0.39 / 0.42 | inside: no spokes and no second ring |
| D7 | Area of the zone of the graph over that of the declared outline | 1 (the declared outline is the label of the zone); reported | 1.008 ± 0.002 | inside |
| E7 | Draining places of the intermediate bed per collecting venule of the deep bed; share of the collecting venules with one within 60 um | 1.53 (An 2020); 0.85 to 0.97 | 1.56 ± 0.23; 0.87 ± 0.11 | inside |
| E8 | Order of the deep bed: cos^2 of its capillaries to the direction of the nearest foot of a collecting venule, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number) | 0.67 / 0.64 / 0.63 / 0.62 | inside |
| H6 | Two vessels of one bed that cross at one depth without a junction, per 3 mm field (the three beds together) | 0; at most 10 | 4.5 (0 to 10 by eye); 8, 12, 4, 8 in four more eyes | inside in the mean; one eye over |
| H7 | Capillaries of two different beds with lumens through each other, per 3 mm field: superficial with intermediate / intermediate with deep / superficial with deep | 0 | 8.9 (2 to 16) / 0 / 0; all within 0.5 mm of the centre | **outside** for the first (10, risk 8) |
| H8 | A capillary of a bed and a vessel between beds with lumens through each other, per 3 mm field, by bed | 0 | 16.8 / 33.2 / 24.9 | **outside**, as in every design before |
| H9 | In the field proper: blind ends of vessels that are not drawn; parts without a drawn vessel; vessels on no way from a drawn artery to a drawn vein; parts joined to arteries only or to veins only | 0 each | 0 each, in sixteen 3 mm fields and one 6 mm field | inside. Also an invariant (test 43) |
| L1 | Direction of the capillaries to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces between such a pair, both within 0.3 mm), by bed | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number) | 0.66 / 0.55 / 0.51 | inside |
| L2 | Rows: for neighbours side by side 20 to 60 um apart, the mean of cos 2(difference of their directions), by bed | positive in the superficial bed; no number | 0.087 / -0.018 / 0.066 | inside: weakly positive |
| L3 | Length of the vessel that runs straight on through junctions (150 degrees or more) on which a random place lies, by bed | no number; reported | 193 ± 15 / 215 ± 12 / 237 ± 12 um | no target |
| M1 | The intermediate bed inside the thickness that the layer model gives it (2.2), 1.5 mm and more from the centre: share of its length with the centre outside; with the lumen reaching outside | 0; 0 | 0; 0.003 (0 to 0.008) | inside |
| M2 | Inclination of the capillaries to the plane, mean, by bed, in the ring 0.5 to 1.4 mm | the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number) | 22.1 / 17.1 / 4.2 degrees (at 2 mm nasal 16.0 / 13.7 / 3.6) | **near**: twice the inclination of the design before, and not the steepest of the three |
| M3 | Loops of the intermediate bed at 2 mm nasal: share of the window in closed loops for both levels projected; for either level alone | "few closed loops within the plane" (Chan 2012, An 2020; no number); reported | 0.96; 0.002 and 0.001 | no target: closed in projection, open level by level |
| N1 | Cost of one field on an idle machine: 3 mm; 6 mm | at most 20 s and 1 GB; at most 60 s and 2 GB | 10.4 to 11.1 s, 0.37 to 0.46 GB; 25.1 s, 0.68 GB (four cores at a load of 4.5); at a load of 7 to 9: 9.5 to 23.3 s and 21.6 to 59.5 s | inside at that load, with nothing to spare on a fuller machine. A bound of a test at three times the requirement (53) |

Three findings of the same measurement are **not** targets of the graph and are listed so that
nobody takes the table for the whole picture. They were made on rendered pictures of
superficial and deep slabs beside real scans of two devices (neither a test part), through an
instrument model that is not part of this specification: the rendered superficial slab of the
pattern is more closed than a real one (share of the slab inside closed loops 0.385 where
real scans of one device have 0.158), its deep slab is the least closed of the four designs
measured and still about three times as closed as real, and straight vessels to the fovea, an
even deep slab and crisp lines were found in every design alike, which points at the trees
and the renderer and not at the beds.

### 7.3 What was not measured for this pattern

A2, C1 to C7, D4, E2, E5, E6, F2, F9, G1 to G3, H2 and K1 (deep bed); every field that does
not lie at the fovea (the disc, the temporal field, a field of 12 mm); the third number of D2
(it needs many eyes). The eyes of the package have not been measured at all: what the table
holds was measured on the prototype's eyes, whose traits and whose draws for pathways,
crossings, courses, waviness and the bed of the nerve fibre layer are others (6.1). The
pattern is the same hash for hash; work package I measures the eyes of the package and puts
the two tables side by side.

## 8. Tests

Three kinds of test hold the port. **The reference test** (8.1) holds the pattern of the
package against the prototype's networks, piece for piece. **The rules as tests** (8.2) hold
the three requirements of section 6 and the cost on eyes of the package. **The tests of the
modules** (8.3) hold each function against what its rule says. No target of section 7 is a
threshold of a test; where a test has a bound taken from a target (45, 53), the bound is wider
than the target and the test says what it is there to catch.

The numbers are version 3's own. 50 to 55 are the tests of 8.2; the others run through 8.3 in
the order of the modules. What became of each test of version 2 is listed at the end.

**Fixtures of the package's own eyes**, built once per test session from one grown eye (the
seed is chosen and pinned by work package H2 so that the fovea fixture holds at least 1 mm of
drawn artery of 20 um or more and a twig that ends within 0.3 mm of the declared outline). A
test that needs something a fixture lacks fails; it does not pass empty.

- **fovea**: 3 x 3 mm at (0, 0), the field that was measured;
- **small**: 1.5 x 1.5 mm at (0.6137, -0.4051), an odd centre inside the fovea fixture;
- **disc edge**: 1.5 x 1.5 mm centred on the temporal edge of the disc (centre of the disc
  less one disc radius in x);
- **temporal**: 1.5 x 1.5 mm at (-4.24, 4.24).

The last two are fields that the pattern has rules for and that nobody has built (1.1); they
are held to the invariants only (test 60).

### 8.1 The reference test: the port against the prototype's networks

**What is compared.** For the eyes 6001, 6002 and 6003, the field of 3 x 3 mm at (0, 0) with
the margin 0.4 mm and the halo 1.0 mm, built by the package, against the network that the
prototype saved for that eye and field. The three reference networks have 155,275 / 143,623 /
138,471 pieces and 147,930 / 137,179 / 132,259 nodes.

**Where the reference files are.** Today in the working directory of the design, which a
restart of the machine can clear:
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks/`
holds, per eye, `eye600X_3mm_fovea_nodes.parquet` (x, y, depth, pressure),
`eye600X_3mm_fovea_segments.parquet` (a, b, radius, kind, bed, flow, speed, role, unit,
link), `eye600X_3mm_fovea.json` and `eye600X_3mm_fovea_layers.npz`, about 9 MB per eye;
`.../octa/round3/combined/cache/eye600X.pkl` holds the growth state and the node table of the
eye (11 MB each); `.../octa/round3/combined/proto/` is the code that made them. Work package C
copies the three networks, the three cached eyes and the ten core files of `proto/` into
`capillary_reference/` of the data directory of the package (`~/.cache/vivarium_eye_vessels`,
or `VEV_DATA_DIR`), with a file of their checksums that is kept in the repository
(`tests/reference/checksums.json`), and adds the stage records described below. The test is
skipped, with a message that names what is missing, where the directory is absent, and it
fails where a file is there with another checksum. Where the files are to live for good is a
question for the owner (10, question 6). Nothing that opens a dataset under a data-use
restriction travels with them: the ten core files open none.

**What is fed in.** The pattern of the package is the prototype's hash for hash, but three
things around it draw their numbers otherwise in the prototype (6.1). The reference test
gives the package those numbers through the three objects that the port has anyway, so that
the code under test is the code of the package and not a copy of it, and it fixes the
parameters:

1. *The layer model*: `tests/reference/sources.py` has a subclass of `Layers` that takes the
   traits of the eye from the prototype's `layers.eye_traits(seed, anat)` (its `outline_phase`
   as `ring_phase`) and overrides `ring_noise` and `depth_noise` with the prototype's noises
   (`tissue.Noise(seed, 41122)`; `tissue.Noise(seed, 41121)`, three components). Checked on
   the base: with those traits every thickness, the five boundaries of the inner retina and
   the lines of the zone are the prototype's to the last bit, and `vessel_depth` is the
   prototype's rule at every row inside the box of these fields (`v3/checks/c04_layers.py`).
   The layer parameters are the defaults of this version; the three fields hold no row at
   which `large_from_disc` acts.
2. *The plan*: `wiring.eye_plan` is run with the package's rule, and a subclass of `EyePlan`
   in the same file replaces what the prototype draws otherwise: the kind of a pathway and
   the two numbers of the beginning of a collecting venule (one number per tissue site from
   `default_rng([seed, 41011])` for arterial and `41012` for venous kinds; from `41013` first
   the directions of all sites, uniform in 0 to 2 pi, then their shares, uniform in 0.25 to
   1; a terminal without a site by its row number modulo the number of sites), `artery_on_top`, `course_draws` (the sine of the
   place, `beds._hash01`, with the salts 3 and 31 to 34) and `warp` (`tissue.Noise(seed,
   41120)`, two components). `eye_plan` is `EyePlan.of_eye`, which takes these draws from
   methods of the plan object (`_kind_draw`, `_begin_draws`); the test calls `of_eye` of the
   subclass, so that it replaces numbers and no rule.
3. *The bed of the nerve fibre layer*: the prototype's `_radial_capillaries`, wrapped as a
   `Callable[[NerveFibreRequest], NerveFibreBed]` and given to `network` as
   `nerve_fibre_bed`. The rule of `nerve_fibre.radial_capillaries` itself is therefore not
   under this test; tests 25 to 27 and 50 hold it.

4. *The parameters*: those of the appendix as of this version, pinned in a file of the test
   (`tests/reference/params.json`), so that a default that is calibrated later does not
   break the reference.

The prototype's code for these three is test code (`tests/reference/prototype/`, a copy of
its `tissue.py`, `layers.py`, `plan.py` and the two functions of `beds.py` and `field.py`
named above). It makes generators; the rule against generators is a rule for the modules of
the package (test 57).

**What must be equal, and to what tolerance.**

- R1. *The eye.* The node table that the package makes for the seed is the node table of the
  cached eye in all ten columns, bit for bit, and `state["pts"]` is equal (checked for eye
  6001 on the base, `v3/checks/c01_engine.py`). If this fails nothing after it can hold, and
  the cause is a change of the engine, not of the port.
- R2. *The same nodes.* The two networks have the same number of nodes, and every node of one
  has exactly one node of the other within 1e-9 mm in (x, y, depth). (Matching is by nearest
  neighbour, not by rounding, so that a last digit cannot break it.)
- R3. *The same pieces.* The two have the same number of pieces; every piece of one joins the
  matches of the two ends of a piece of the other (ends in either order), and no two pieces
  have one match.
- R4. *The same lumens.* Radius within 1e-12 mm for every matched piece.
- R5. *The same labels.* `kind` and `bed` equal; `role` equal after the mapping of 1.3
  (prototype 0 to 0 or 1, 1 to 2, 2 to 3, 3 to 7, 4 to 8, 5 to 6, 6 to 4, 7 to 5, 8 to 11, 9
  to 10, 10 to 9), where a drawn piece has role 1 exactly when its row lies on a twig other
  than its topmost row; the prototype's `unit` and the package's `pathway` cut the pieces that
  are not drawn into the same groups (two pieces share a `unit` of 0 or more exactly when
  they share a `pathway` of 0 or more).
- R6. *The same surfaces and the same description of the zone.* On the grid points that the
  two layer files share, the five boundaries from `z_nfl_gcl` to `z_opl_onl` agree, and the
  prototype's `z_rpe` is the package's `z_bm`, to the precision in which the reference file
  holds them; `avascular_zone.outline_mm` is the prototype's `avascular_zone_outline_mm` to
  1e-9 mm; the crossings are the same places with the same vessel on top.

Not compared, because the two differ by design: `flow`, `speed` and `pressure` (the
prototype's own solve is not carried, 5.4); `strand` (the prototype's `link` names a strand of
growth, the format a strand of the finished network, 1.3); `tree_node` and `tree_segment`
(the prototype's files have none; test 42); the order of the rows; the six surfaces that only
the package writes. One difference is allowed for and counted: the format saves a piece by
its middle rounded to 1 nm and the prototype by its middle as it is, so a piece whose middle
lies within 1 nm of the border of the saved square may be in one network alone (none is
expected; more than three in an eye fails).

**How exact the port can be.** Everything in the pattern is the same arithmetic on the same
numbers, with one known exception: `tissue.waves` computes a wave vector by another formula
and with the functions of the C library where the prototype used numpy's (6.1), which can
differ in the last digits. Such a difference moves a noise by about 1e-13 at 3 mm from the
fovea and a node by less than 1e-12 mm; it could change a choice only where a hash lies
within that of its threshold. So the networks
are expected equal to within the tolerances above, and equal to the last bit in most
columns. A difference larger than the tolerance is a difference of rules.

**How a builder finds the first piece that differs.** Two aids, both part of work package C.

1. *Stage records.* A script (`tests/reference/record_stages.py`) runs the prototype once per
   eye and stores, after each stage of 3.0, what the stage made, in a form that does not
   depend on any order: counts, and the rows sorted by their places. The stages: the drawn
   pieces with their depth; the sleeves (per drawn node); the pathways of the box with kind
   and beginnings; per bed (1, 2, 3): the places and their tips; the seeds; the places of the
   second wave that became far; the nodes made in each of the 24 rounds (place, and the name
   of the tip); the pieces after growth; after equal nodes and crossings; after regression;
   after the junctions of four; the lumen, the kind and the role of every piece; the depth of
   every node; the ends handed on; then the vessels between beds; the bed of the nerve fibre
   layer; the pieces taken out by the removal; the ties of bare terminals; the nodes after
   courses and waviness; the saved tables. `capillaries.network` is a sequence of private
   functions, one per step of 3.0, that take and return one build object (work package H2), so
   that the test can stop after each and hold it against its record; `beds.grow` returns, for
   every node, the round in which it was made and the name of its tip. The test reports the
   **first stage** whose record differs, and within it the first row in the order of (x, y)
   that has no partner within 1e-9 mm, with the bed, the round and the name of the tip.
   Because a round reads only what earlier rounds made (6.3), the first round that differs
   holds the cause.
2. *The final comparison says where.* On a failure of R2 to R5 the test prints the unmatched
   pieces by bed and role, the nearest unmatched piece to the fovea, and for lumens and
   labels the first ten pieces that differ with both values.

The stage records cannot be made without the prototype's code; they are made once, checked
by building the final network from the same run and comparing it with the saved one, and
stored with the reference files.

**What the reference test does not hold.** The package's own draws for traits, kinds,
crossings, courses, waviness and the candidates of the nerve fibre bed (they are new; test 58
pins them and work package I measures eight eyes with them); fields other than 3 mm at the
fovea; the flow.

### 8.2 The rules as tests (`tests/test_retina_capillaries_rules.py`)

50. **The same tissue in every field** (R1). On the eye of the fixtures: the small fixture in
    the fovea fixture (an odd centre); a field of 1.2 mm at (0, 0) in the fovea fixture
    (the same centre); and two fields of 1.5 mm at (-0.5, 0.2) and (0.6137, -0.4051), neither
    of which holds the other. Every piece of one field whose middle lies in what the other
    saves is a piece of the other: both ends equal to the last bit, the radius equal to the
    last bit, the same role, kind, bed, pathway, strand, `tree_node` and `tree_segment`. The
    bed of the nerve fibre layer is part of it; the layer grids are equal on the points they
    share; `outline_mm` is equal; flow is not compared. A failure names the first piece that
    differs in the order of (x, y, depth), with its bed and role.
51. **The reach** (R3). The fovea fixture, the 3 mm field at the fovea of a second eye and
    the temporal fixture, each built with a halo of 1.5 mm, save the network of the default
    halo to the last bit. The test fails as soon as a rule reads beyond 1.0 mm in one of
    them. (Measured for the prototype on two eyes at the fovea; the temporal field has not
    been built, and the seed rule may reach farther there: 6.2. A failure there is a finding
    to report, not a number to tune.)
52. **The same bytes** (R2). The four files of the small fixture are byte for byte the same
    from two fresh processes started with `PYTHONHASHSEED` 0 and 4242, and from a second
    call in one process.
53. **Cost.** The fovea fixture is built in a fresh process in under 60 s and under 1.5 GB at
    its peak (`resource.getrusage`). The requirement is 20 s and 1 GB on an idle machine (7,
    N1); the bound of the test is three times the time so that a busy machine does not fail
    it, and it is there to catch a port that is several times slower than the prototype (10.4
    to 11.1 s, 0.37 to 0.46 GB).
54. **The removal is bounded.** In every fixture, `meta["removed"]` says that the rule run on
    the graph of a box 0.3 mm smaller decides no piece of what is saved otherwise, and what
    is left standing on no way in what is saved is nothing or is listed with its place and
    its width (above 0.5 mm).
55. **A field that the halo cannot hold is refused.** With `halo` = 0.05, a field of 1 mm at
    (0.98, 0) raises `ValueError` (its saved square comes within 0.08 mm of the fovea and its
    built box does not hold the fovea; 6.2); with the default halo it is built.

### 8.3 The tests of the modules

**tissue** (`tests/test_retina_tissue.py`; built, changed by work package A)

1. `hash_u64`, `hash01`, `hash_normal` with the key of an eye and with an array of names as
   key: pinned numbers. For the stream numbers of 6.1 they are the numbers of the
   prototype's hashes (twenty values pinned in the test, taken with
   `v3/checks/c04_layers.py`).
2. `rehash` is the finaliser of 6.1 (pinned); `cell_names` floors (a place at -0.0004 lies
   in the cell -1), returns int64 and names a place alike wherever it stands in an array.
3. `waves` with a component: wavelengths between the two lengths; the first three waves of
   (key of seed 6001, stream `axis`, component 0) are the prototype's (`hashing.Noise`) to
   1e-12 of their size, and `noise` at five places within 3 mm of the fovea is the
   prototype's to 1e-10.
4. `STREAMS` holds the names and numbers of 6.1, each number once, and none of the 42 names
   that are struck; the module makes no generator (built).

**layers** (`tests/test_retina_layers.py`; built, changed by A)

5. `inner_edge`: the number of its points is the rule's (2.4, item 3b); at every point the
   inner retina has the local thickness of item 3c to 1e-6 mm wherever the cap does not act;
   read as lines, `inner_edge(32, 0.042)` lies outside `inner_edge(2, 0.040)` and that
   outside `inner_edge(0, 0.032)` in 720 directions of 20 eyes.
6. `bed_length` with `rise_power`: at a place where the share g is 0.5 and F is 0 the length
   is the plateau times 0.5 to the power of the bed; it is the plateau where F is 1.
   `bed_depth(1)` is (1 - `blend(1)`) x `single_sheet` + `blend(1)` x its sheet to 1e-15.
7. `ring_noise` and `depth_noise` are what the model reads: a subclass whose `ring_noise` is
   0 has `zone_outline` equal to `zone_radius`; one whose `depth_noise(3)` is 0 has
   `bed_depth(3)` = `z_inl_opl` - 1 um.
8. `TRAITS` has no `lattice_angle`; `ring_phase` lies in [0, 1) and turns the points of
   `inner_edge` round the outline.
9. The thicknesses and boundaries of seed 11 at 1,000 pinned places are the same to the last
   bit before and after the amendments (they change no thickness); the built tests of the
   layer model pass with the new defaults, the pinned numbers of `bed_length` measured again.

**interchange** (`tests/test_retina_interchange.py`; built, changed by A)

10. `ROLES`, `ROLE_KINDS`, `ROLE_BEDS`, `TREE_ROLES` are the table of 1.3; `validate` refuses
    a piece whose kind or bed is not its role's, by the name of the rule and the first row.
11. `pathway`: -1 or a number from 0 up on the roles 1 to 6; -1 on the roles 0 and 7 to 11; a
    table that breaks it is refused.
12. A hand-made network with a piece of every role comes back from `save` and `load` bit for
    bit; a network with a piece of the ring and no `outline_mm` is refused (built).

**beds** (`tests/test_retina_beds.py`; new, work packages B and E)

13. `seeds` and `lattice_places` of a box are those of a larger box that fall into it, with
    the same cells, places and ranks, for a density that falls from 180 to 5 per mm2 across
    the box, as far as they lie farther from the border of the smaller box than the largest
    gap. On a uniform density of 180 per mm2 no two seeds are nearer than `hard` /
    sqrt(180) mm.
14. `grow` on a square without places, barrier or axis, with a uniform length asked: the
    nodes and pieces of a box are those of a box 1 mm larger on every side, in the part of
    the smaller box that lies more than 0.9 mm inside it, to the last bit, and any two of
    them were made in the same order in both.
15. `grow` with a barrier: no node lies where the barrier is 1 or more, but for nodes within
    the free steps of a tip and the fixed nodes. With a seam through the square: no piece
    crosses the seam, and every tip that ended at it is recorded as ended or fused.
16. A tip that reaches its life where the bed below stands ends as "left the plane" and its
    end is among `dives`; where the bed below does not stand it goes on; a bed whose rules
    have no `dive` has no such end.
17. `resolve_crossings`: two pieces that cross get one node at the crossing (to 1e-12 mm)
    and are four pieces; ten chains across ten chains, each of pieces of 10 um and 25 um
    apart, get their 100 nodes, and no two pieces of the result cross; a piece that three
    others cross has its three nodes after two passes (a piece is cut once in a pass); the
    count returned is the number of nodes made.
18. `split_junctions`: a star of five pieces becomes junctions of three; an exempt node keeps
    its pieces; the result is the same set of places and pieces when the nodes are given in
    another order.
19. `chains` on a ladder, on a ring without a junction (one strand) and with held nodes
    (which cut strands); `faces` on a grid of 3 x 3 squares: nine faces of the known area and
    the outer one.
20. `regress`: a blind end goes back to its junction; a held end stays; a face of 500 um2
    loses its longest strand that is no bridge and whose two junctions keep three strands,
    and a face of 700 um2 keeps all; of two strands of one length the one with the least hash
    goes (pinned); a fixed vessel stays.
21. `grow_bed` on a square of 1.2 mm with one feeding and one draining place: every node with
    one piece is held; no junction of four or more off the places; the factor of a lumen is 1
    farther than 0.30 mm along the bed from every place, and along a way to the draining
    place no piece is narrower in its factor than the pieces that drain into it.
22. The length per area that `grow_bed` leaves on a uniform square for 26.9, 23.6 and 21.7
    mm/mm2 asked with the rules of the three beds: three numbers that are measured once on
    the code that passed the reference test and pinned with +-3 %. The test catches a change
    of the grower; the numbers are no targets (the drives were set with places and sleeves
    present).
23. Names: the name of a piece is the hash of the 1 um cell of its middle as grown; the name
    of a strand the least of its pieces; two beds of one eye give different names for one
    place.
24. `beds` imports no module of the retina but `tissue`; a rule name that `GROW_NAMES` does
    not have raises `ValueError`.

**nerve_fibre** (`tests/test_retina_nerve_fibre.py`; new, work package G)

25. `radial_capillaries` returns a `NerveFibreBed` whose pieces join its own nodes only,
    whose joins name nodes of the request or a piece of it with a share in (0, 1), with roles
    of (10, 11, 2, 3), and whose `reach` is at most the halo less 0.15 mm.
26. The candidates of a tile are the same in every box (pinned for one tile); no capillary
    where the layer has 17.9 um or less, none within 0.5 disc radii of the centre of the
    disc; of two candidates that stay, neither lies inside the ellipse of the other with a
    lower mark; a capillary has at least 8 points and both ends joined or tied.
27. A generator that returns an empty bed gives a valid network without a piece of bed 0:
    the bed can be exchanged behind its interface.

**wiring** (`tests/test_retina_wiring.py`; new, work packages D and H1)

28. `eye_plan` on a hand-made tree (a stem that forks twice): terminals, twigs and their
    topmost rows; on a grown eye: the flows of the arterial rows add up at every fork to
    1e-12 of the flow and to *blood_flow* at the roots; no flow of a pathway is negative; no
    two pathways have one name.
29. On three grown eyes together: the venous kinds drawn have their shares within 0.04 of
    the table of 4, item 5, before the rule of cover, and 0.21 +- 0.04 of the arterial
    pathways are "I"; after the rule of cover every venous terminal lies within `deep_cover`
    of the terminal of a pathway whose kind holds D; every beginning of a collecting venule
    lies within `collecting_from_terminal` of its terminal.
30. No field enters the plan: `plan.table` and `plan.pathways` are the same bytes before and
    after two calls of `network` with that plan, and two plans of one eye are equal.
31. `dead_branches` on hand-made graphs: a loop between a node of an artery and a node of a
    vein stays; a branch on one node goes; a part joined to arteries only goes; an island
    goes; a loop on one node goes; a branch wider than the reach stays and is in the record.
    Where the graph library `networkx` is installed (`pytest.importorskip`), on the graph of
    the fovea fixture before the removal: the strands of the live block are those of
    `networkx.biconnected_components`.
32. `bare_terminal_ties`: a bare terminal with a node of bed 1 at 0.05 mm and a node of bed 2
    at 0.02 mm is tied to bed 1; without a node of bed 1 within 0.08 mm, to bed 2; of two
    nodes at one distance to the one of the smaller x; a terminal with no node in reach is
    listed and stays bare.
33. The places of the fovea fixture: none in a sleeve; a feeding and a draining place on
    twigs are at least `apart` from each other unless one is the last of its pathway; every
    landing lies farther than 0.10 mm from every draining place of the deep bed; the nodes of
    a collecting venule are at most 10 um apart and its radius rises to 0.5 x lumen x `v3` at
    the foot; a pathway whose terminal lies within 1.02 disc radii has the kind "S".
34. The interface of section 4: a `drawn_rule` that leaves out every row under 8 um of lumen
    gives a plan whose table lacks those rows and whose terminals and twigs are those of the
    table that is left, and `network` builds a valid field from it.

**fields** (`tests/test_retina_fields.py`; new, work package F)

35. `parameters`: a name that the dictionary does not have, a word for a number and a list
    of another length raise `ValueError`; every default is a number or a flat tuple of
    numbers. The import order of 1.1 holds: `wiring` does not import `fields`, and neither
    imports `capillaries`.
36. `drawn`: pieces of at most 12 um on the segments of the drawn table (1e-12 mm), in the
    order of 3.4, rule 1; the depth before crossings is `Layers.vessel_depth`; at a crossing
    with the artery on top the vein lies lower by both radii and 2 um at the crossing point,
    and the reverse with the vein on top; `artery_on_top` reads the same number for a
    crossing in two boxes.
37. Sleeves on the fovea fixture: a node of an artery of 20 um and more whose lower wall is
    within 30 um of the sheet and that lies more than 150 um outside the declared outline has
    a sleeve of its radius plus the clearance of the eye times 0.4 to 1.6; none on an artery
    of 12 um and less, on a twig of 15 um and less, on a vein, within 50 um of the outline.
38. Barriers: that of bed 1 is 1 or more inside the declared outline and inside 0.98 disc
    radii; those of beds 2 and 3 are 1 or more inside the declared outline + 15 um whatever
    the ragged edge says; a barrier is 0 farther than its band outside every edge.
39. `length` and `axis` read on the lattice of 20 um at absolute coordinates: two places of
    one cell read the same numbers, and a place reads the same numbers in two boxes.
40. `intermediate_depth`: every node lies between the two limits of 3.2, step 8, where the
    blend is 1; the level along a strand is the same whichever end is called the first; a
    strand changes its level within 25 um of a junction and nowhere else.

**capillaries** (`tests/test_retina_capillaries.py`; new, work package H2)

41. `validate` passes on every fixture; roles, kinds and beds as in 1.3.
42. The pieces of the roles 0 and 1 lie on the segments of the node table (1e-9 mm) with its
    radii, carry `tree_node` and `tree_segment`, and cover all of the length of the drawn
    table in what is saved; role 1 exactly on twigs.
43. **Every vessel on a way.** In the fovea and the small fixture, with the network cut to
    the field proper: no blind end of a vessel that is not drawn, no part without a drawn
    vessel, no vessel on no way from a drawn artery to a drawn vein, no part joined to one
    side only, no terminal with nothing at it (H9 and E1 as counts that must be 0, by the
    measuring functions of `capillary_anatomy`); in what is saved, no node farther than 0.02
    mm inside the saved square has one piece, but for the terminals and the roots of the
    node table.
44. **The ring** (fovea fixture): the pieces of role 8 are one closed chain; every node of it
    lies within 4 um of the declared outline (1.5 um outside it, and the waviness); no node
    of a piece that is not drawn lies more than 3 um inside the declared outline.
45. **The sleeve holds** (fovea fixture): beside its drawn arteries of 20 um and more the
    capillary length of bed 1 within 20 um of the wall is below a fifth of the plateau (the
    target is a tenth; the test is there to catch a sleeve that leaks), and beside its drawn
    veins the bed reaches half of its plateau within 10 um of the wall.
46. **Depth**: every node of bed 2 lies inside the thickness of the bed where the blend is 1;
    a vessel between beds lies between the depths of its two ends; no node lies above the
    inner surface less its radius; `z_ilm` is 0 at every grid point.
47. **Flow** (`flow=True` on the small fixture): the same nodes, pieces, lumens and labels as
    without it; every piece has a finite flow or belongs to a part that the description
    lists as not solved; at every node of a vessel that is not drawn, other than a root, the
    flows balance to 1e-9 of the throughput (F1); `speed` is the flow over the lumen;
    `meta["flow"]` has the entries of 5.4, the note among them.
48. **Another numerical environment** (version 2's test 48): with `NPY_DISABLE_CPU_FEATURES`
    set to drop AVX-512 where the processor has it, the small fixture has the same rows,
    places within 1e-9 mm and lumens within 1e-12 mm. Skipped, not passed, where the
    processor has no such feature. It has never been run on this pattern (1.2, rule 3).
49. A plan and a `layers` argument of another model raise `ValueError`; a parameter name
    that `PARAMS` does not have raises; `eye_layers(state)` describes itself as
    `Layers.of_state(state)` does.
56. `network` reads and advances no generator: the growth state, the node table and the
    state of numpy's global generator are the same before and after a call.
57. No module of this work makes a generator or leans on a library that the package does
    not require: the sources of `tissue`, `layers`, `beds`, `nerve_fibre`, `wiring`, `fields`
    and `capillaries` hold no `default_rng`, `RandomState`, `Generator` or `random` module,
    and no import of `networkx`.
58. **A pinned eye of the package.** For the small fixture: the hash of what is whole (the
    names of the strands, roles, beds, kinds, the pairs of nodes by their places rounded to 1
    nm) equals a pinned number, and places and lumens agree with a stored table to the
    tolerances of 1.2. It catches a change of the pattern in the draws that the reference
    test feeds in from outside (traits, kinds, crossings, courses, waviness, the candidates
    of the nerve fibre bed).
59. The layer grid holds the eleven surfaces in their order at every point, on whole
    multiples of 0.02 mm; the description has its fourteen keys, `removed`, `pathways`,
    `collecting_venules`, `crossings`; `outline_mm` is there exactly when a piece of the ring
    is saved.
60. **Fields that nobody has built.** `check_field` accepts the four standard fields of 1.1,
    a 6 mm field on the disc and a 12 mm field at the fovea, and raises `ValueError` for a
    field at (13, 3) and for a 12 mm field centred between fovea and disc. `network` of the
    disc-edge fixture and of the temporal fixture runs, passes `validate` and the tests 42
    and 46, writes `to_fine_edge`, has pieces of the beds 1 to 3, has no node of these beds
    more than 10 um inside 0.98 disc radii of the centre of the disc, has pieces of bed 0 in
    the disc-edge fixture, and its description lists the terminals that stayed bare. What these fields look like is for the report of
    work package I to measure; the test holds only that they can be built and are valid.
61. **A local change** (1.1, untested with the grown pattern): with a subclass of `Layers`
    whose `bed_length(3)` is 0 inside a disc of 0.3 mm, `network` runs, passes `validate`,
    and has no piece of bed 3 within 0.2 mm of the centre of that disc. If the pattern cannot
    meet this, the sentence of 1.1 that offers such a subclass is withdrawn with the test.

**targets** (`tests/test_vnv_capillary_anatomy.py`; built, changed by A)

62. Every measuring function reads the roles by their new numbers: on a synthetic network
    with one vessel of every role, capillaries are the roles 7 to 11, the ring is role 8, the
    drawn vessels are the roles 0 and 1.
63. `TARGETS` holds the rows of section 7 (H4 gone; A6, D6, E1, E3, F1, H1, H3, I3 in their
    new words; the rows of 7.2), each with its kind, and no target is marked as a condition
    of one design.

**the simulation and the package** (work package J)

64. `tests/test_packaging.py` as it is: every import of the new modules is a declared
    requirement, the report command starts; the configuration defaults of the component are
    generated from `layers.LAYER_PARAMS` and `fields.PARAMS`, and a name that neither has
    raises at setup.
65. A `simulate run` of a specification that asks for one field writes four files that
    `interchange.load` reads and `validate` passes.

**What became of the tests of version 2.** Built on the base and kept: 1 to 16 (tissue,
layers, hemo), 34 (as `interchange.validate` and here 41), 54 (the measuring functions on
synthetic networks). Kept under a new number: 35 (42), 36 and 37 (43), 39 (44), 44 (49), 45
(52), 46 and the first half of 38 (47), 41 (46), 47 (50), 48 (48), 50 (60), 51 (61), 52 (45),
53 (59 and K1 in the report), 30 (30), 28 (29), 29 (28), 26 (35); 11 and 5 are extended to
the new modules as 56 and 57. Struck with the rules they tested: 17 to 20
and 22 (the honeycomb and its sleeve of empty cells), 21 (sheets of the nerve fibre bed of
version 2's 3.6, which comes back with that text), 23 (the cut by flow), 24 (the outline that
vessels move), 25 (kinds of cells), 27, 32, 33 and 43 (the lattice of places and its ties),
31 (a node table in another order: the plan reads the order of its rows, 6.3), 38 in its
second half (the law in every piece is `hemo`'s own test), 40 (H1, H2 and G4 as counts that
must be 0: they are not 0 in this pattern, and the raised inner surface is not carried), 42
(junctions of the places), 49 (replaced by 58 and by the reference test), 55 (replaced by the
comparison in the report of work package I: the package's measuring functions on the
prototype's networks beside the measurers' numbers).

## 9. Work packages: the port

### 9.0 How the port is cut

The prototype is 4,300 lines in ten files (`hashing.py`, `tissue.py`, `layers.py`, `plan.py`,
`beds.py`, `sprout.py`, `bedgrow.py`, `wire.py`, `field.py`, `assemble.py`), written to be
measured. The port puts its rules into the modules of 1.1, typed, checked and tested, on top
of the base (branch `wip/capillaries-base`, commit 6acab4b). `v3/port_map.md` lists every
function of the ten files with the function of the package that holds it, or the reason why
it is not ported.

**Three rules of the port.**

1. *The pattern is ported as it runs.* No rule is improved on the way. A builder who finds a
   rule of the prototype wrong, or finds that this text and the code differ, ports the code,
   reports the difference, and leaves the decision to the owner: the reference test (8.1) is
   the judge of the port, and it can only judge a port that changes nothing.
2. *What nothing reads is not ported.* The appendix lists the names of the prototype's
   parameters that are read by nothing, and the code that only they open (0.2, items 2 to 4);
   `port_map.md` lists the functions that nothing calls.
3. *A generator of random numbers and a sine of a place are not ported.* Each becomes a hash
   of 6.1. The numbers of the prototype are kept as test code and fed in by the reference
   test (8.1).

**Waves.** A package is one branch on top of the base. Packages of one wave are built side
by side and merged together; a wave is merged when its own tests pass and the suite of the
base still does. Four builders can work in the first wave, three in the second, two in the
third and in the fourth.

| Wave | Packages | Merged when |
|---|---|---|
| 1 | A (the base amended), B (the grower), C (the reference harness), D (the plan of an eye) | tests 1 to 20, 24, 28 to 30, 62, 63; the substitution runs of B and D (below) |
| 2 | E (one bed from fields), F (what the beds read of an eye), G (the nerve fibre bed that is carried); C goes on | tests 21 to 23, 25, 26, 35 to 40; the substitution run of E |
| 3 | H1 (the wiring of a field), H2 (one field) | **the reference test R1 to R6 on three eyes**; tests 27, 31 to 34, 41 to 46 and 48 to 61 |
| 4 | K (the solve), I (calibration check and report) | test 47; the report runs and its tables are read by the owner |
| 5 | J (into the simulation, documentation) | tests 64, 65; the documents |

Three functions of A are used by everyone (`hash_u64` with a name as key, `rehash`,
`cell_names`, and the stream table). The builder of A commits `tissue.py` first. Until then
the others import the prototype's `hashing.py` through one line of their module, which
returns the same numbers for the same stream numbers (checked, `v3/checks/c04_layers.py`).

**Substitution: an early judge for the packages of the first two waves.** The prototype calls
most of its functions through their modules, so a test can put a function of the package into
the prototype's place and run the prototype: with `sprout.matern_seeds`, `lattice_sites`,
`grow`, `resolve_crossings`, `split_junctions`, `chains`, `faces` and `regress` replaced by
adapters round the functions of `beds` (B), with `field.grow_bed` replaced by an adapter
round `beds.grow_bed` (E), with `field.eye_plan` replaced by the plan of the package with the
reference draws (D), with `wire._no_blood` replaced by `wiring.dead_branches` (H1) and with
every function of `hashing` replaced by `tissue`'s (A), the prototype must still save the
reference network of the eye (R2 to R5 of 8.1). An adapter translates arguments and results
and holds no rule. The functions inside `field.build` (the fields of F, the places of H1) are
closures and cannot be replaced; they are held by the stage records, and at the latest by the
reference test of wave 3.

### 9.1 What replaces the prototype's `hashing.py`, `tissue.py` and `layers.py`

These three files are what the base built anew before the pattern stood. Where the package
returns something else than the prototype did, the port has to know it.

| Prototype | Package | Where they differ in what they return |
|---|---|---|
| `hashing.mix`, `as_u64`, `u01`, `normal` | private parts of `tissue.hash_u64`, `hash01`, `hash_normal`; `tissue.rehash` is `mix` on names | nothing |
| `hashing.seed_key(seed)` | `tissue.seed_key(seed)` | the same number; the package refuses a seed that is no whole number from 0 up |
| `hashing.hash_u64(key, stream, *names)`, `hash01`, `hash_normal` | `tissue.hash_u64(key, stream, *keys, any_stream=False)`, `hash01`, `hash_normal` | the same numbers for the same stream number (checked). The package refuses a stream number that `STREAMS` does not hold unless `any_stream` is set, refuses a key that is no whole number, and today refuses an array as `key` (amended by A) |
| `hashing.cell_names(x, y, pitch)` | `tissue.cell_names(x, y, pitch=0.001)` (new) | nothing: floor(x / pitch) as int64 |
| `hashing.Noise(key, stream, wavelengths, waves, components)`, called with (x, y, component) | `tissue.waves(key, stream, lengths, count, component=c)` once per component, and `tissue.noise(xy, field)` | the same waves by the same hashes ((c, n, 0) wavelength, (c, n, 1) direction, (c, n, 2) phase); the wave vector by another formula (6.1), equal to about 1e-16 of its size; `noise` takes an (n, 2) array of places and returns one number per row |
| `hashing.STREAMS` | `tissue.STREAMS` | the numbers are kept, ten names change (6.1: `seeds_svp`, `seeds_icp`, `seeds_dcp` to `seeds_1`, `seeds_2`, `seeds_3`; `prune` to `rank`; `lumen_noise` to `ripple`; `density_noise` to `patch`; `vortex` to `collecting`; `wave2` to `second_wave`; `ring_lumen` to `ring`; `planes` to `levels`); `inlet` and `tie` are gone |
| `tissue.Noise(seed, stream, wavelengths, waves, components)` (a generator seeded with [seed, stream]) | `tissue.waves` and `tissue.noise` with a stream of 6.1 | **other numbers**: every noise that the prototype made with it (ring, depth, waviness, the sideways wave of a radial capillary) is another noise in the package, of the same wavelengths and variance. The reference test feeds the prototype's in |
| `tissue.candidates(seed, stream, box, per_mm2)` (Poisson points, a generator per tile of 0.25 mm) | private in `nerve_fibre`: hashed points per tile (3.6, item 1) | **other points**, the same density and the same marks in [0, 1); returns places, marks and the names (i, j, k) where the prototype returned places and marks |
| `tissue.thin(points, marks, ...)` (the one-pass rule of the ellipse) | private in `nerve_fibre` | nothing but the order of its result, which is the order of the names |
| `tissue.settle`, `tissue.edge_mark` | not ported | nothing calls the first; the second only the mesh of the first round, which nothing calls |
| `layers.eye_traits(seed, anat)` (a generator seeded with [seed, 41001]; a dict with `t_crit`, `pit_width`, `density`, `density_bed` (four), `lumen_um`, `free_zone_um`, `blood_flow_ul_min`, `outline_phase`, `hump_shift` (two), `vortex_bias` ...) | `Layers.traits` (hashes of the stream `traits`; the names of `layers.TRAITS`) | **other numbers** and three other definitions (2.3): density exp(0.10 z) for exp(0.08 z), the scale of the nerve fibre layer exp(0.07 z) for exp(0.10 z), lumen 6.5 exp(0.06 z) for 6.6 exp(0.06 z). The names differ: `lumen` for `lumen_um`, `free_zone` for `free_zone_um`, `blood_flow` for `blood_flow_ul_min`, `density_bed_0` to `density_bed_3` for the list, `hump_shift_superior` and `hump_shift_inferior` for the pair, `ring_phase` for `outline_phase`. `vortex_bias` has no trait: nothing read it |
| `layers.layers(x, y, eye)` (a dict of thicknesses and of the boundaries `z_nfl_gcl` to `z_opl_onl` and `z_rpe`) | `Layers.thickness(x, y)` and `Layers.boundaries(x, y)` | the six thicknesses and the five inner boundaries are equal to the last bit for equal traits (checked). The prototype's `z_rpe` is Bruch's membrane, the package's `z_bm`; the package's `z_rpe` lies 0.25 of the distance from the external limiting membrane above it (22.7 um in the check), and the package has five boundaries more |
| `layers.inner_thickness(x, y, eye)` | `Layers.inner(x, y)` | nothing |
| `layers.nfl_thickness`, `macular_layers`, `outer_thickness`, `pit_scale`, `_decline`, `_engine_outline` | private parts of `Layers` (built) | nothing in the inner retina; `_engine_outline` is `plexus.avascular_zone_radius` (equal, checked). `layers._variates` (the normal numbers of the generator) has no counterpart: a trait is a hash |
| `layers.zone_radius(theta, eye, t_crit_um=None, capped=True)` | `Layers.zone_radius(theta, extra_um=0.0)` | equal in 720 directions for an extra of 0, 2 and 32 um (checked). The package takes the extra thickness in um where the prototype took the whole thickness; it caps only for an extra of 0 or less, as the pattern called the prototype; it returns NaN in a direction in which the retina has no such thickness, where the prototype returned the end of its search |
| `field.outline(eye, seed, extra_um, spacing, wobble)` | `Layers.inner_edge(extra_um, spacing)` (new, A) | the same polygon for the same traits and the same ring noise (to be shown by test 5 and by the stage records); the phase of its points is the trait `ring_phase` |
| `layers.pit_metrics(eye)` | not ported | the pattern does not use it; the measurements of the pit are `capillary_anatomy`'s |
| the depth of a drawn vessel, written out in `field.build` | `Layers.vessel_depth(x, y, radius, vtype)` | equal off the nerve head but within 0.3 mm outside its rim, where the package lets a thin vessel sink over `large_from_disc` = 0.3 mm and the prototype in one step (about 200 rows of an eye, up to 0.28 mm; none in the box of a 3 mm field at the fovea). The package refuses a radius above 0.2 mm |
| `beds.icp_density`, `beds._piecewise`, the falls and the fill-in in `field.build` (`rise`, `far_from_fovea`) | `Layers.bed_length(bed, x, y)` (amended by A: the power of the fill-in) | to be shown equal for equal traits by test 6 and the stage records |
| `beds.fibre_direction(x, y, eye)` | private in `nerve_fibre` (3.6, item 3) | nothing. It is not `Layers.fibre_axis`, which is another rule (version 2's) and returns an angle in [0, pi) |

### 9.2 The packages

Sizes are lines of package code without tests, estimated from the prototype's lines for the
same rules and from what typing, checks of arguments and docstrings added to the modules of
the base (about a half). "Days" are days of one builder who has this text and the prototype
open, tests included.

**A. The base amended** (wave 1)

- *Files*: `retina/tissue.py`, `retina/layers.py`, `retina/interchange.py`,
  `vnv/capillary_anatomy.py`, their four test files, `docs/model.md` (section 12 where it
  names streams, roles and the defaults that change).
- *Sections*: 1.1 (what the port changes in the built modules), 1.3 (roles, `pathway`), 2.2,
  2.4 item 3, 6.1, 7 (the rows and their words).
- *Ported from the prototype*: `hashing.py` whole (table above); `field.outline`; the power
  of the fill-in and the two blends from `field.build` (`rise`, `depth_one`, the weights in
  `depth_svp` and `icp_node_depth`).
- *Public functions*: `tissue.hash_u64/hash01/hash_normal(key: np.uint64 | np.ndarray, stream:
  int, *keys, any_stream: bool = False) -> np.ndarray`; `tissue.rehash(names: np.ndarray) ->
  np.ndarray`; `tissue.cell_names(x, y, pitch: float = 0.001) -> tuple[np.ndarray,
  np.ndarray]`; `tissue.waves(key, stream, lengths, count=24, component: int | None = None)`;
  `tissue.STREAMS`; `Layers.inner_edge(extra_um: float = 0.0, spacing: float = 0.032) ->
  np.ndarray` ((n, 2)); `Layers.ring_noise(x, y)`, `Layers.depth_noise(bed, x, y)`,
  `Layers.single_sheet(x, y)`, `Layers.blend(bed, x, y)`, all `-> np.ndarray`;
  `Layers.bed_length` with `rise_power`; `interchange.ROLES`, `ROLE_KINDS`, `ROLE_BEDS`,
  `TREE_ROLES`, `PATHWAY_ROLES`, `RING_ROLE` by the table of 1.3; `capillary_anatomy.TARGETS`.
- *Tests*: 1 to 12, 62, 63; the substitution of `hashing` by `tissue` in the prototype.
- *Needs*: nothing.
- *Size*: about 250 lines changed or added in the four modules and as many in their tests.
  The roles are read by name in most of the measuring functions of `capillary_anatomy.py`
  (3,453 lines), and tests of the base pin the old streams and roles: mechanical, and the
  larger half of the work. 2 days.

**B. The grower** (wave 1)

- *Files*: `retina/beds.py` (new), `tests/test_retina_beds.py` (new).
- *Sections*: 3.1, steps 2 to 8 and 9a to 9d; 6.3.
- *Ported from the prototype*: `sprout.py`: `GROW` (as the rule names of the appendix),
  `Occupancy` (`index`, `write`), `matern_seeds`, `lattice_sites`, `_rotate`, `_signed_angle`,
  `grow` with its inner functions (`blank`, `life_of`, `new_branch_time`, `wobble_turn`,
  `ensure`, `ensure_sprouts`, `candidates`, `fuse`, `second_wave`), `unique_edges`,
  `resolve_crossings`, `split_junctions`, `chains`, `faces`, `regress` (`blind_ends`). Not
  ported, because the values in force never open them: the turn towards a found vessel
  (`seek_cap_deg`, `link`), the branch along an inner edge (`rim_arrive_sin`, `rim_far`, the
  case `rim_ends` false), the turn back at a seam (`stop_turn_deg`, `stop_turn_share`),
  `start_spread`, `second_turn_deg`, `branch_room`, the mark `capture` of a fixed node and
  the mark `stays` of a tip (no caller sets either otherwise than by default), and the
  argument `hold_blind` of `regress` (no caller gives it).
- *Public functions*:
  `seeds(key: np.uint64, stream: int, box: Box, pitch: float, per_area: Field, hard: float,
  jitter: float = 0.45) -> dict[str, np.ndarray]` (x, y, i, j, rank);
  `lattice_places(key, stream, box, pitch, jitter=0.45) -> dict[str, np.ndarray]`;
  `grow(key: np.uint64, box: Box, fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray],
  axis: Axis, barrier: Barrier, rules: dict[str, Any], second: dict[str, np.ndarray] | None =
  None, side_room: Field | None = None, can_dive: Mask | None = None, rim: Barrier | None =
  None, rise: Mask | None = None, stop: Mask | None = None) -> dict[str, np.ndarray]`: `fixed`
  has x, y, rank, port and the fixed vessels a, b; `tips` has node, name (uint64), hx, hy,
  across, free, arm, place; `second` has x, y, rank, name, hx, hy, far. The result has, per
  node: x, y, tip (the tip that made it, -1 for a fixed node), step (the step of that tip),
  made (the round); per piece, in the order of creation: a, b, tip, arm (it is an arm step);
  per tip: name, parent (the tip that it left as a branch, -1), born (the round), rank and
  how it ended (alive, fused, ended, left the plane, joined the bed above, unfused); the
  ends of the tips that left the plane (node, hx, hy) and of those that joined the bed above
  (node); the number of far places that the second wave made;
  `resolve_crossings(x, y, a, b, longest: float = 0.02, passes: int = 3) -> tuple[x, y, a, b,
  origin, count]` (origin: the piece that each piece of the result is a part of; count: the
  nodes made); `split_junctions(x, y, a, b, exempt: np.ndarray | None = None, passes: int =
  3)` with the same kind of result; `chains(n: int, a, b, hold: np.ndarray | None = None) ->
  tuple[strand of each piece, number of strands, degree of each node, end_a, end_b]` (the
  ends -1 for a ring without a junction); `faces(x, y, a, b) -> tuple[face on the left of
  each piece from a to b, face on its left from b to a, signed area of each face]` (positive:
  an enclosed mesh; negative: the outside of a connected part); `regress(x, y, a, b, held,
  fixed, rank, tiny: float = 6.0e-4, passes: int = 2) -> np.ndarray` (which pieces stay);
  `GROW_NAMES`, `BY_BED`, `rules(params: dict[str, Any], bed: int) -> dict[str, Any]`.
- *Tests*: 13 to 20, 24; the substitution of the eight functions of `sprout.py`.
- *Needs*: of A the three hash functions (a commit of its first day).
- *Size*: `sprout.py` has 922 lines, `grow` alone 530 in one function with nine inner ones.
  The port cuts `grow` into the steps of 3.1, each a private function on one state object:
  about 1,100 lines. The longest single piece of the port. 5 days.

**C. The reference harness** (waves 1 and 2)

- *Files*: `tests/reference/` (`sources.py`, `compare.py`, `record_stages.py`,
  `checksums.json`, `params.json`, `prototype/` with the copied files of 8.1),
  `tests/test_reference_prototype.py`; in the data directory, `capillary_reference/`.
- *Sections*: 8.1; 6.1 (what the prototype drew otherwise).
- *Ported*: nothing into the package. It wraps `layers.eye_traits`, `tissue.Noise`, the draws
  of `plan.eye_plan`, `beds._hash01` and `field._radial_capillaries` as the sources that are
  fed in, and it makes the stage records with a copy of `field.py`, `bedgrow.py`, `sprout.py`
  and `assemble.py` to which calls of `record(stage, ...)` are added at the borders of the
  stages and nothing else is changed (the copy is checked: its final tables are the saved
  networks, byte for byte).
- *What it provides* (test code): `reference_layers(seed: int, state: dict[str, Any]) ->
  Layers`; `ReferencePlan` (a subclass of `EyePlan`); `reference_nerve_fibre_bed(request:
  NerveFibreRequest) -> NerveFibreBed`; `compare(nodes, segments, meta, layer_grid, prefix:
  Path) -> Report` (R2 to R6; the first piece that differs); `stage_difference(record: Path,
  stage: str, **arrays: np.ndarray) -> str | None`; `substituted(seed: int, **functions:
  Callable) -> tuple[pd.DataFrame, pd.DataFrame]` (the prototype's run with functions
  replaced); `params.json`, the parameter values of the appendix as of this version, so that
  a default that is calibrated later does not break the reference.
- *Tests*: `compare` on the reference network against itself (equal), against a network of
  the prototype built again (equal) and against one with a piece moved by 1e-6 mm, a lumen
  changed by 1e-9 mm and a role changed (each found and named); `reference_layers` against
  the prototype's layers (`v3/checks/c04_layers.py` as a test); then R1 to R6.
- *Needs*: nothing for the records, `compare` and the substitution runner; A for
  `reference_layers`; D and G for the other two sources (wave 2).
- *Size*: about 700 lines of test code. The records are the fiddly part: `field.build` is
  one function of 950 lines whose stages are not functions. 4 days, over two waves.

**D. The plan of an eye** (wave 1)

- *Files*: `retina/wiring.py` (new: `EyePlan`, `eye_plan`, `DrawnRule`),
  `tests/test_retina_wiring.py` (new).
- *Sections*: 4 (the interface and the rule that is carried), 1.3 (the names of pathways),
  3.4 rule 3 and 3.2 step 13 for the three draws.
- *Ported from the prototype*: `plan.py`: `_depths`, `eye_plan` with its inner `covered`
  (the table, the children, the hand-over of flow to the terminals, twigs, kinds, the rule of
  cover, the beginnings of the collecting venules); `beds._hash01` and the two noises of
  `beds.STREAMS["warp"]`, as hashes. Not ported: the cache of plans (`lru_cache`; the caller
  keeps the plan), `vortex_weight` (read by nothing), `grow.grown` (the eye is given).
- *Public functions*: `class EyePlan` with `seed: int`, `layers: Layers`, `anat: dict[str,
  Any]`, `table: pd.DataFrame`, `pathways: pd.DataFrame`, `twig(terminal: int) -> np.ndarray`,
  `artery_on_top(x: np.ndarray, y: np.ndarray) -> np.ndarray` (bool), `warp(x, y) ->
  tuple[np.ndarray, np.ndarray]`, `course_draws(x, y) -> np.ndarray` ((n, 4));
  `DrawnRule = Callable[[pd.DataFrame, Layers], pd.DataFrame]`;
  `eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None,
  layers: Layers | None = None, drawn_rule: DrawnRule | None = None) -> EyePlan`, which is
  `EyePlan.of_eye` with the same arguments. The draws of the kinds and of the beginnings are
  taken through two methods of the plan (`_kind_draw`, `_begin_draws`), which the subclass of
  the reference test overrides.
- *Tests*: 28 to 30, the plan part of 34; the substitution of `field.eye_plan`.
- *Needs*: A (`tissue`, `Layers`). It reads eight entries of `fields.PARAMS`
  (`artery_fed_straight`, `venous_kinds`, `deep_cover`, `collecting_apart`,
  `collecting_from_terminal`, `artery_on_top`, `warp_lengths`, `crossing_cell`); until F
  lands it carries them in a dictionary of its own.
- *Size*: `plan.py` has 186 lines; about 350 with the class, the checks and the names. 2
  days.

**E. One bed from fields** (wave 2)

- *Files*: `retina/beds.py` (adds `Places`, `Bed`, `grow_bed`), tests in
  `tests/test_retina_beds.py`.
- *Sections*: 3.1, steps 1, 3 to 6 and 9e to 9j.
- *Ported from the prototype*: `bedgrow.py`: `LatticeField` (the reading on the lattice of 20
  um), `_ways`, `_gathered`, `grow_bed` with its inner `drive`. (`blend_axes` goes to F.)
- *Public functions*: `@dataclass Places`, `@dataclass(frozen=True) Bed` (1.1);
  `grow_bed(key: np.uint64, bed: int, box: Box, length: Field, depth: Field, barrier:
  Barrier, axis: Axis, places: Places, params: dict[str, Any], lumen: float, plateau: float,
  centre: tuple[float, float] | None = None, inner_limit: Callable[[np.ndarray], np.ndarray] |
  None = None, can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None =
  None, stop: Mask | None = None, warp: Field | None = None, node_depth: Callable | None =
  None) -> Bed`. `centre` and `inner_limit` (the radius of the inner edge in a direction)
  are given where the innermost vessels are to be marked (3.1, step 9h); `node_depth` is the
  rule of 3.2, step 8, for the intermediate bed and takes (x, y, a, b, strand, strand name,
  end_a, end_b, held).
- *Tests*: 21 to 23; the substitution of `field.grow_bed` where its adapter (between the
  prototype's `Net` and `Bed`) stays small; else the stage records.
- *Needs*: B, A.
- *Size*: `bedgrow.py` has 361 lines; about 500. 3 days.

**F. What the beds read of an eye** (wave 2)

- *Files*: `retina/fields.py` (new), `tests/test_retina_fields.py` (new).
- *Sections*: 3.2 steps 1 to 9, 3.3, 3.4, the second table of the appendix.
- *Ported from the prototype*: `beds.PARAMS` (as `fields.PARAMS`, flat), `beds._smoothstep`;
  `bedgrow.blend_axes`; `field.merged` (as `parameters`), `_inside`, `_crossings`; of
  `field.build` the inner functions `in_box`, `push` (the lowering at crossings),
  `depth_svp`, `depth_svp_clear`, `icp_node_depth`, `depth_dcp`, `polar`, `edge_barrier`,
  `disc_barrier`, `deepest`, `noise_axis`, `edge_axes`, `patch`, `svp_density`, `on_lattice`,
  `dip`, `sleeve_barrier`, `svp_stop`, `svp_barrier`, `svp_warp`, `av_axis`, `svp_axis_raw`,
  `exists`, `has_icp`, `inner_rim`, `inner_barrier`, `icp_axis_raw`, `dcp_axis_raw`,
  `below_exists`, and its lines on the pieces of the drawn vessels, their depth and their
  sleeves. Not ported: `depth_icp` (replaced by `icp_node_depth` in the prototype itself),
  `edge_sites` and `svp_rim` (called by nothing), `drawn_pieces` (the hook that section 4
  replaces by the plan).
- *Public functions*: `PARAMS`, `parameters(params: dict[str, Any] | None = None) ->
  dict[str, Any]`; `@dataclass(frozen=True) Drawn` with the arrays `x`, `y`, `depth`,
  `radius`, `vtype`, `row` (per node), `a`, `b`, `segment` (per piece), `sleeve` (per node, mm;
  0 without one), `on_twig` (per node), `crossings` (a table: x, y, artery_on_top);
  `drawn(plan: EyePlan, box: Box, params: dict[str, Any]) -> Drawn`; `class BedFields` with
  the methods of 1.1.
- *Tests*: 35 to 40.
- *Needs*: A, D.
- *Size*: about 550 lines of `field.py` become about 800. 4 days.

**G. The bed of the nerve fibre layer, the rule that is carried** (wave 2)

- *Files*: `retina/nerve_fibre.py` (new), `tests/test_retina_nerve_fibre.py` (new).
- *Sections*: 3.6 (the interface, the six requirements, the rule that is carried).
- *Ported from the prototype*: `field._radial_capillaries` with its inner `march`,
  `field.ndtri_clip`, `beds.fibre_direction`, `tissue.candidates` and `tissue.thin` (as
  hashes: 9.1), the three uses of `beds._hash01` (as hashes of the stream `nfl_capillary`).
- *Public functions*: `@dataclass(frozen=True) NerveFibreRequest`, `@dataclass(frozen=True)
  NerveFibreBed` (3.6); `radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed`.
- *Tests*: 25, 26 (27 with H2).
- *Needs*: A; of D and F only the types `EyePlan` and `Drawn`, whose columns 3.6 names, so
  it can be built beside them.
- *Size*: about 150 lines of the prototype become about 300. 2 days. It is written to be
  thrown away when the text of 3.6 follows.

**H1. The wiring of a field** (wave 3)

- *Files*: `retina/wiring.py` (adds the functions below), tests in
  `tests/test_retina_wiring.py`.
- *Sections*: 5.1, 5.2 item 4, 3.2 steps 4 and 11.
- *Ported from the prototype*: of `field.build`: the class `Specials` (`add`, `link`,
  `sprout`, `arms`: as a private builder of `beds.Places`), `twig_places`, `spread` (rows
  kept apart), `place_sprouts`, `off` (the point beside a terminal), the chain of the ring
  and its leaving tips, `take_dives` (arrivals), the block of the collecting venules and of
  the landings; `wire.py`: `_no_blood` (as `dead_branches`, with a function of its own for
  the blocks in place of `networkx`), `prune_dead` (its record; the call is H2's),
  `tie_bare_tips`.
- *Public functions*:
  `superficial_places(plan: EyePlan, drawn: Drawn, fields: BedFields, params: dict[str, Any])
  -> tuple[Places, dict[str, Any]]`;
  `intermediate_places(plan, drawn, fields, arrivals: pd.DataFrame, params) -> tuple[Places,
  dict[str, Any]]`;
  `deep_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[str, Any], params)
  -> tuple[Places, dict[str, Any]]`: the second result names, per pathway of the box, the
  places that are its own (its place of the intermediate bed, its hub, its landings, the
  beginning and the foot of its collecting venule), which the next call and 5.2 read;
  `dead_branches(n: int, a: np.ndarray, b: np.ndarray, may_go: np.ndarray, stays: np.ndarray,
  drawn_node: np.ndarray, vtype: np.ndarray, x: np.ndarray, y: np.ndarray, reach: float) ->
  tuple[np.ndarray, dict[str, Any]]` (the pieces that go; the record of 3.2, step 11);
  `bare_terminal_ties(terminals: pd.DataFrame, beds: dict[int, pd.DataFrame], lumen: float,
  params: dict[str, Any]) -> pd.DataFrame` (terminal, node, bed, role, radius; a terminal
  without a node in reach has node -1).
- *Tests*: 31 to 33; the substitution of `wire._no_blood`.
- *Needs*: D, E, F.
- *Size*: about 400 lines of the prototype become about 650. 4 days.

**H2. One field** (wave 3)

- *Files*: `retina/capillaries.py` (new), `tests/test_retina_capillaries.py`,
  `tests/test_retina_capillaries_rules.py`, the fixtures in `tests/conftest.py`.
- *Sections*: 3.0, 3.2 steps 10 and 12 to 14, 5.2 items 1 to 3, 5.3 (the lumens between
  beds), 1.1 (`check_field`, the layer model of an eye), 1.3 (tables, names, description,
  layer file), 6.2 (the refusal of a field that the halo cannot hold).
- *Ported from the prototype*: `field.build` as the order of a field, with its inner
  `lumen_at`, `above`, `tie_rises`, `tie_dives`, `chosen_nodes`, `bridges` and the vessels of
  a pathway; `assemble.py`: `courses` (with `displaced`), `tables`, `unsolved` (as a part of
  the description), `make` (as `network`), `save_layers` (as the layer grid). Not ported:
  `assemble.solve` with `without_blind_ends`, `pressures`, `regress` (the prototype's own
  solve, 5.4), `relative_viscosity` and `red_cell_speed` (built in `hemo` and in the
  format), the block of capillaries under an artery (off).
- *Public functions*: `PARAMS`, `parameters`; `eye_layers(state: dict[str, Any],
  layer_params: dict[str, Any] | None = None) -> Layers`; `check_field(state: dict[str, Any],
  centre: tuple[float, float], side: float, params: dict[str, Any]) -> float`;
  `network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float, float], side:
  float, params: dict[str, Any] | None = None, layers: Layers | None = None, plan: EyePlan |
  None = None, flow: bool = False, nerve_fibre_bed: Callable[[NerveFibreRequest],
  NerveFibreBed] | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any],
  dict[str, np.ndarray]]`. `network` is a sequence of private functions, one per step of 3.0,
  that take and return one build object, so that the reference test can stop after each
  (8.1). Until K lands, `flow=True` raises `NotImplementedError`.
- *Tests*: 27, 34, 41 to 46, 48, 49, 56 to 61; 50 to 55; the reference test R1 to R6.
- *Needs*: everything before it.
- *Size*: about 700 lines of the prototype become about 900, and the tests are the largest
  of the port. 6 days; the two halves of H can be taken by two builders once the signatures
  above stand.

**K. The solve** (wave 4)

- *Files*: `retina/capillaries.py` (the private function behind `flow=True`), tests in
  `tests/test_retina_capillaries.py`.
- *Sections*: 5.4 (the solve that the port carries).
- *Ported from*: the measurers' `round3/judging/anatomy_b/code/flow_solve.py`
  (`tree_pressures`, `pressure_at`, `demand_field`, the body of `main` for the roots, the
  inflows and the solve), on `hemo.conductance`, `hemo.path_sum` and `hemo.solve`. The
  prototype's own solve is not ported.
- *Public*: `network(..., flow=True)`; `meta["flow"]` as 5.4 lists it.
- *Tests*: 47; and, with the reference files present, the solve run on the prototype's
  saved networks of the three reference eyes (roles mapped by 1.3) gives, for every piece
  that is not drawn, the flow that the second measurement saved for that eye
  (`round3/judging/anatomy_b/work/flow/combined_600X_fovea3_flow.npz`: `segment`, `flow`,
  `pressure`; its record beside it as `.json`), to 1e-6 of the largest flow: the solve of
  the package is the solve that was measured. Work package C copies the three files into
  the reference directory.
- *Needs*: H2 for `network`; the function itself works on saved tables and can be written
  beside H.
- *Size*: about 300 lines. 2 days.

**I. Calibration check and report** (wave 4)

- *Files*: `vnv/capillary_report.py` (the command `vnv_capillary_report`), `setup.py`
  (`CONSOLE_SCRIPTS`), a section of `docs/validation.md`, `tests/test_vnv_capillary_report.py`.
- *Sections*: 7; 6.2 (the reach); 2.3.
- *What it does*, in this order, and says in its output: (1) the measuring functions of the
  package on the prototype's networks of eyes 6001 to 6008 beside the numbers of the second
  measurement, row by row; a difference is explained by the definitions or mended before
  anything else is read; (2) eight eyes of the package: the tables of section 7, with the
  reading of each row and no sum; (3) on each of them the reach (a halo of 0.6 mm against
  the default) and the cost on an idle machine; (4) the fields that nobody has built: the
  disc field, the temporal field, 6 mm, each with the rows that can be measured there (C3,
  C6, C7, H2, H5, K1); (5) pictures of a superficial slab and of a deep bed alone for the
  next panel. It changes no default. If (2) shows the eyes of the package off where the
  prototype's were on, it says which parameter the builders had set on which row (appendix),
  and the owner decides.
- *Tests*: the command starts (`tests/test_packaging.py`) and runs on a field of 1.2 mm
  with two eyes; no target is a threshold.
- *Needs*: H2; K for the rows F.
- *Size*: about 500 lines; the eight eyes take about 10 minutes of one core. 3 days.

**J. Into the simulation, documentation** (wave 5)

- *Files*: `components/` (an option of the observer that writes the networks of listed
  fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`,
  `README.rst`.
- *What it does*: configuration defaults generated from `layers.LAYER_PARAMS` and
  `fields.PARAMS`; the counts of tests and parameters in the documents; the known
  differences from real eyes (the rows of section 7 that are outside) in `docs/model.md`.
- *Tests*: 64, 65.
- *Needs*: everything.
- *Size*: about 200 lines of code and the documents. 2 days.

### 9.3 Sizes, cost, and what is not in the port

Package code in all: about 5,900 lines for the 4,300 of the prototype (which checks no
argument and has no report), about 700 lines of reference harness, and about as many lines
of tests as of code; 39 days of one builder by the sum of the packages, or about 20 working
days with the waves above (5, 4, 6, 3 and 2 days, by the longest package of each wave),
merging not counted.

Cost of a field (N1): 10 to 11 s and under 0.5 GB for 3 mm, 25 s and 0.7 GB for 6 mm, on four
cores at moderate load; the growth of the eye (about 22 s) and its plan come before, once per
eye. A field of 12 mm has a built box of 14.8 mm, 2.8 times the area of the 6 mm box: about
70 s and 2 GB if the cost goes with the area, which nobody has measured.

Not in the port, each with the place where it plugs in:

- **The text of 3.6** (the nerve fibre bed in sheets): a generator behind `NerveFibreRequest`
  that replaces `nerve_fibre.radial_capillaries` (G), with its own tests and test 50.
- **The decision of section 4** (the trees near the macula): a `DrawnRule`, or another
  function that returns an `EyePlan` (D); test 34 exercises the interface; a row that a rule
  makes needs a role (1.3).
- **A flow that is even** (5.4): open; whoever specifies it starts from the places of 5.1
  and from section 4.
- **The instrument model**: it reads the four files of 1.3 and is specified elsewhere.

## 10. Open risks, and questions for the owner

### Risks

1. **Flow is owed.** The pattern gives every vessel a way and leaves the flow as uneven as
   every design before it: the spread of speed is 1.41 / 1.10 / 1.04 where at most 0.90 /
   0.90 / 0.95 is asked and 0.50 is measured in man; 10 to 13 % of the length of a bed is
   nearly at rest; the solve needs 21 mmHg more at the arterial roots than the tree has
   (5.4). The spread stays when every lumen is made equal, so it is the pattern's and the
   places'. No repair is specified. An instrument model that dims slow capillaries will dim
   a tenth of each bed.
2. **The reach of growth is measured, not proven.** 0.87 mm of the 1.0 mm that is built, on
   at most twenty eyes, all at the fovea; the bound by rule is 2.8 mm (6.2). Test 51 fails
   when an eye of the test exceeds the halo; an eye that is not in the test can still do it,
   and then two fields of that eye differ near their edges without a word.
3. **The seed rule has no bound where a bed thins out** (computed from the rule, not built:
   6.2). In the temporal field a candidate of the intermediate bed decides on seeds 0.5 mm
   from it, farther out more than the halo. Test 51 on the temporal fixture shows whether it
   matters; a limit on the gap would be a change of the pattern.
4. **The port can be held against the prototype only while the reference files exist.**
   They lie in a working directory that a restart clears (8.1). And the reference test feeds
   the prototype's numbers in for traits, pathways, crossings, courses, waviness and the
   nerve fibre bed: the package's own draws for these are new, are held by a pinned eye
   (test 58) and by nothing measured until work package I has run.
5. **Fields off the fovea have never been built with this pattern**: the disc, the temporal
   field, a field of 12 mm, the thin end of the intermediate bed. The rules for them exist
   (the bed ends at the nerve head; a pathway there has the superficial kind only; no seed
   below 3 mm/mm2) and nobody has seen what they give. The builders' record has 23 bare
   terminals in the one built box that reaches the nerve head (5.2). Test 60 builds two such
   fields; work package I measures them.
6. **A seventh of the intermediate bed lies above a slab border.** Its upper level is above
   `z_ipl_inl` - 9 um, where one preset ends its superficial slab: 15 % of the length of the
   bed (9 to 21 % by eye) goes into that preset's superficial picture, ten times what the
   design before had (K1). The levels are a choice inside the thickness that the layer model
   gives the bed (3.2, step 8); which slab the bed belongs to is question 4.
7. **A drawn vessel inside the declared outline.** The pattern lays the ring on the layer
   model's line and has no rule for a drawn vessel that lies inside it. That occurred in one
   eye of 24 in the rig of version 2 (0.14 mm of vessel, up to 29 um inside) and in none of
   sixteen eyes of the pattern; version 2's answer (an outline that vessels move) is not
   carried. Target D3 counts it; if it occurs the label of the zone holds a vessel.
8. **Lumens through each other.** Near the fovea, where the superficial and the intermediate
   sheet lie within a lumen of each other, capillaries of the two beds pass through each
   other's lumens 8.9 times per 3 mm field (2 to 16), more than in any design before; a
   capillary of a bed and a vessel between beds do so 17 / 33 / 25 times per field (H7, H8).
   A solid rendering of the lumens shows them as knots.
9. **Vessels through the lumen of a drawn vessel**: 14.2 per mm2 (0.44 mm/mm2), and 6 of 623
   crossings of a drawn artery and a drawn vein with lumens through each other (H1, G4). The
   superficial sheet is lowered under drawn vessels; vessels between beds, ties and the bed of
   the nerve fibre layer are not, and the nerve fibre bed that is carried adds 112 such
   passages per field by itself (3.6).
10. **The superficial bed is in one part less often than asked**: 0.948 of its length in
    the largest part on the eight eyes and 0.938 on eight more, under 0.95 in ten of
    sixteen (H5). It is the cost of the sleeve, which cuts the bed along every artery of 20
    um and more, and of the dip round the zone. Beside a sleeve the bed is thin over about 40
    um, and between two arteries that run 0.13 to 0.2 mm apart it is thin or absent (3.3).
11. **Loops.** The loop of the intermediate bed is 38 % too large; by the measure of version
    2 no bed is as closed as asked (0.72 to 0.78 for 0.85); the superficial bed has 71
    slivers per mm2 with the drawn vessels (A3, A4, A10). In rendered pictures the same beds
    are more closed than real ones (7.2, last paragraph), which is a finding about the
    instrument model as much as about the beds.
12. **Sections 3.6 and 4 are placeholders.** The nerve fibre bed that is carried is long
    parallel lines that stripe a superficial slab, and its reach holds in test and not by
    its text. The trees bring 23 drawn vessels of 20 um and more into a 3 mm field where a
    real macula has seven to nine pairs (passed on by the builders, unverified). Both are
    behind interfaces (3.6, 4); the interface of section 4 is exercised by a stand-in only
    (test 34), and a rule that makes rows of its own needs a role that the format does not
    have yet.
13. **The eyes of the package are not the eyes that were measured** (2.3). Traits by hash,
    with a wider spread of density (0.10 for 0.08) and a lumen of 6.5 for 6.6 um; other
    kinds of pathways, other waviness, other nerve fibre candidates. What was measured holds
    for the pattern. Work package I measures eight eyes of the package; until then no number
    of section 7 is a number of the package.
14. **Other numerical environments are untested for this pattern** (1.2, rule 3; test 48).
    Three kinds of choice hang on a last digit: the 1 um cell that names a place, a
    threshold in a margin, two lengths that agree to the picometre. And two things are not
    shown to be independent of the numbering of nodes: ways of exactly one length, and two
    nodes at exactly one distance (6.3).
15. **Cost has nothing to spare on a busy machine**: 10 to 11 s for 3 mm at moderate load,
    over 20 s in nine of 21 builds when ten jobs shared four cores; 25 s for 6 mm; a field of
    12 mm has never been built (about 70 s and 2 GB if the cost goes with the area).
16. **A library that the package does not require.** The removal of dead branches was built
    with a graph library; the port has a function of its own for the blocks of a graph
    (about 80 lines), held against the library where it is installed (test 31). A fault in
    it would leave dead vessels standing or take live ones out; test 43 would show the
    first, the reference test the second.
17. **A local change through a subclass of the layer model is untested with growth** (1.1,
    test 61): growth reads the length asked through seeds and drive, and what a hole in it
    does to the bed round it has not been built.
18. **The base may still move.** An independent check of commit 6acab4b was running when
    this was written; the names of 1.1 are those of that commit.
19. **What is taken over from version 2 with its risks**: the pit varies too little in slope
    and its zone depends on the critical thickness more than measured (2.4); the veins are
    labelled with a nominal flow that the beds deliver only in sum (F2); a collecting venule
    (19 um) is wider than the twig it enters; where the rule of one device cuts depends on
    20 um that are assumed (K1); no field outside the finely meshed part of the retina; the
    calibre hierarchy of the trees is the engine's.
20. **The evidence itself.** Eight eyes and eight more; measurers that are AI models running
    a code that no builder wrote, which is the strength of the numbers and their limit; no
    panel has seen this pattern, and the judges of earlier panels were AI vision models, not
    ophthalmologists or trained graders. One experiment, not checked independently, found
    that the rule of the labels and the choice of slab moved the score of a trained network
    more than the pattern did; it is why this version ports and does not redesign, and it is
    not established.

### Questions that only the owner can answer

1. **The trees near the macula** (section 4). Version 2 asked whether a cut at 15 um was the
   right trade. The question is now before a judge with two designs; until it is answered
   the port carries the rule that was measured, with every vessel of the node table drawn.
   Agreed that the port does not wait?
2. **What is the flow for?** For pre-training on segmentation, artery and vein, zone and bed
   labels only the brightness of capillaries depends on it. The port can write the flow of
   5.4, conserved and uneven, with a note that says so. Should the first dataset carry it,
   carry no flow (`flow=False`), or wait for a repair that nobody has designed?
3. **The halo.** 1.0 mm with 0.13 mm to spare on the evidence of at most twenty eyes and a
   test that guards three fields, or 1.2 mm for about a seventh more time on a field of 3 mm
   (by the area of the built box)?
4. **What a "deep slab" is, and which surface a device fits** (version 2's question 4, still
   open). New: 15 % of the intermediate bed lies above the border at which one preset ends
   its superficial slab. Which labels and slabs should the dataset carry: beds, device
   slabs, or both?
5. **The lumen.** 6.5 um is chosen for the speed of red cells; histology has 6.9 to 8.3. Is
   the living lumen the right one for the images?
6. **Where the reference files are to live.** About 60 MB (three networks, three grown eyes,
   the stage records, the ten core files of the prototype): the data directory of whoever
   ports (the test is skipped everywhere else), an asset of a release, or the repository
   with large-file storage? And may a copy of five of the prototype's functions, which make
   generators, stand in the test tree as the source of the numbers that are fed in?
7. **The graph library.** A function of the package's own for the blocks of a graph (risk
   16), or `networkx` as a new requirement?
8. **The next panel.** Human graders or AI raters again; and with which nerve fibre bed and
   which trees, since both are about to change?
9. **Variation not modelled**: age, sex, axial length, left eyes, fellow eyes. Needed for
   the first dataset?
10. **The ROSE-O counts** (17.2 crossings marked on 39 images; Ma et al. 2021, Hao et al.
    2022, doi:10.5281/zenodo.12775880) stay as targets G1 and G2: numbers measured on ROSE,
    which may be published with that citation. No image or label of ROSE is in this document
    or in anything it asks to be built, and the reference files hold none.
11. **Pressures.** The solve needs more pressure than the trees have (risk 1). Should the
    total flow of the eye give, or is a table whose arterial pressures are the trees' and
    whose flows are the beds' acceptable as long as it says so?
12. **Fields off the fovea.** Is a pattern that has been built and measured only within 3
    mm of the fovea acceptable for the first dataset if that dataset holds only fields of 3
    and 6 mm at the fovea? The disc field and the field of 12 mm of the dataset command
    would then wait for test 60 and for the report.
13. **The eyes of the package.** Seed 6001 of the package is not the eye that was measured,
    because the traits are hashes and a generator is not allowed. Accept that the pattern
    was measured and the package's eyes are measured again (work package I), or keep the
    prototype's draws for the traits so that the measured eyes stay?
14. **Widefield placement.** A field of 12 mm centred between fovea and disc needs a larger
    finely meshed part of the engine, which is another eye for every seed. Is it needed?
15. **Three rows that are near or outside by the pattern's own rules**: the superficial bed
    in one part (0.948 for 0.95), the loop of the intermediate bed (38 % over), lumens of two
    beds through each other at the fovea (8.9 per field). Port as it is and write them into
    the documentation as known differences, which is what this version does, or hold the
    port for another round on any of them?

## Appendix: the parameters

Every number of sections 2 to 5 that a user may want to change is an entry of one of two
dictionaries, `layers.LAYER_PARAMS` (built) and `fields.PARAMS` (new; given again as
`capillaries.PARAMS`), so that it can be configured and checked. An entry is a number or a
flat tuple of numbers. Lengths are mm unless um is said.

**Where a number comes from.** "v2": version 2's table, with its source there. For the
pattern, the letters of its builders' accounts, checked against the code where a value is
given:

- **S**: the design of the second round from which the pattern starts, as delivered: **L**
  set while its builder looked at his beds, **C8** calibrated by him on eyes 6001 to 6008
  with the measurers' code, **M** measured by him on his own growth, **D** a choice;
- **U**: the design of the first round whose layer model, plan and nerve fibre bed the
  pattern carries; **T**: a target of version 2;
- **J**: set by the builders of the pattern on eyes 6001 to 6008 with the measurers' code
  (first stage: mostly eye 6001; second stage: eyes 6001 and 6006, the densest and the
  sparsest of the eight, and 6002);
- **G**: set on hand tracings of capillaries, regions 1 to 30 of Giarratano's set (its
  development part; eight of them hold a zone);
- **P**: set on rendered pictures beside real scans of two devices (OCTAGON, healthy eyes;
  AROMA, 3 mm scans from its training folders graded good). Neither is a test part. No
  number of a picture was fitted; the builders looked.

**What was set on data, and on which.** Everything marked C8, J, G or P. Eight further eyes
(6101 to 6104, 6201, 6202, 6301, 6302) were not tuned on, with two exceptions: `zone_keep_deep`
was set after a fault seen in eye 6104, and the decisions not to keep two rules that were
tried (capillaries under an artery, tips that turn back at a sleeve) looked at one target in
eyes 6102 and 6104. **No number leans on a test part**: regions 31 to 55 of Giarratano's set,
the test folders of ROSE-1 and all of OCTA-500 were opened by no script of the pattern
(checked by the second measurement, which read the scripts). One number has a history that
touches a test part: the life of a tip (`life`) was first set by the builder of the second
round at 4 to 12 steps with traced free ends of all 55 regions in view, the test part among
them, and then set again at 12 to 30 steps from target A4, with no traced number; the value
in force is the second. Two other numbers that he had set in the same way (a band along the
zone and a pull to the fovea) are not in the pattern: they were replaced from regions 1 to 30
(`axis_radial`, `axis_rim_from`, `axis_rim`; no pull to the fovea).

### A.1 `layers.LAYER_PARAMS` (built; the entries that the port changes are marked)

| Name | Default | Used in | From |
|---|---|---|---|
| `macula_gcl`, `macula_ipl`, `macula_inl`, `macula_opl` | the rows of the table in 2.1 (ten numbers each) | 2.1 | U; Najeeb 2022, Lavia 2020 |
| `pit_scale_reach`, `pit_floor_reach` | 1.0, 0.33 | 2.1 | U |
| `nfl_ring`, `nfl_base`, `nfl_nasal` | 1.7, 70.5 um, 9.2 um | 2.1 | U; Gabriele 2007 |
| `nfl_hump`, `nfl_hump_angle`, `nfl_hump_kappa` | (91.9, 109.0) um; (88.3, 88.3) degrees; 8 | 2.1 | U |
| `nfl_bend`, `nfl_bend_floor` | 15 degrees per mm, 43.8 degrees | 2.1; 3.6 item 3 | U |
| `nfl_fall`, `nfl_fovea`, `nfl_floor`, `nfl_taper`, `nfl_disc_floor` | (1.106, 1.539); (0.932, 1.6); 9 um; (5.5, 4.0); 0.85 disc radii | 2.1 | U; Jia 2017 |
| `outer`, `outer_reach`, `outer_power` | (150, 128) um; (0.62, 3.0); 1.6 | 2.1 | U (the first number of version 2's triple is the trait `outer_centre`) |
| `elm_to_bm` | (77 um, 14 um, 1.0 mm) | 2.1 | fitted on the base to Najeeb 2022 (version 2: (80, 9, 0.5)) |
| `hfl_share`, `ez_share`, `rpe_share` | 0.36; 0.31; 0.25 | 2.1; K1 | assumed (v2) |
| `fibre_raphe`, `fibre_fovea`, `fibre_nasal` | (-8, 0); 0.08; (2.0, 1.0) | 2.1 | v2. The rule of 3.6 that is carried does not read them |
| `t_crit`, `pit_width_sd`, `pit_floor`, `outer_centre` | (67, 9) um; 0.085; (8, 8, 4, 0, 40) um; (222, 9, 8) um | 2.3 | U; Chui 2014, Dubis 2012, Shiihara 2018 |
| `layer_scale_sd`, `nfl_scale_sd`, `hump_shift_sd` | 0.05; 0.07; 9 degrees | 2.3 | U (the prototype's eyes had 0.10 for the second) |
| `density_sd`, `density_bed_sd` | 0.10; 0.05 | 2.3 | v2 (the prototype's eyes had 0.08 for the first) |
| `lumen`, `free_zone`, `blood_flow` | (6.5 um, 0.06); (30 um, 0.20); (46 uL/min, 0.18, 2.8) | 2.3 | v2 (the prototype's eyes had a lumen of 6.6 um) |
| `zone_cap`, `ring_wobble` | 0.93; (0.09, 0.10, 0.40) | 2.4 | U |
| `length_nfl` | 30.0 mm/mm2 | 2.2 | v2; read by the text of 3.6 only |
| **`length_svp`, `length_icp`, `length_dcp`** | **26.9, 23.6, 21.7 mm/mm2** (base: 28.0, 26.0, 22.5) | 2.2; 3.1 step 1 | T (A1; Chan 2012). The prototype's `length` |
| `svp_fall`, `dcp_fall` | at (0, 2.5, 4, 8, 10, 13) mm: (1, 1, 0.77, 0.50, 0.36, 0.30); at (0, 2.5, 4.5, 8, 10, 13): (1, 1, 0.88, 0.79, 0.66, 0.60) | 2.2 | U; Lavia 2020, Torres-Villaros 2026 |
| `icp_axes`, `icp_fade` | (7.9, 10.0, 8.5, 7.0) mm temporal, nasal, superior, inferior; (0.685, 2.2) | 2.2 | U |
| **`rise_svp`, `rise_icp`, `rise_dcp`** | **(0.30, 60, 0), (0.25, 60, 2), (0.25, 60, 32)**: least, span um, start um (base: (0.15, 45, 0), (0.4, 40, 20), (0.4, 40, 32)) | 2.2; 2.4 item 3 | superficial J (eye 6001: beds 1 and 2 at 300 to 400 um); the two deeper P, with the published width of the intermediate zone (522 +- 120 um). The prototype's `foveal_rise`, `icp_from_um`, `dcp_from_um` |
| **`rise_power`** (new) | **(0.75, 0.5, 0.5)** | 2.2 | S (C8) for the first; J for the others |
| `foveal_reach` | (0.9, 1.5) mm | 2.2 | U |
| `disc_edge`, `disc_inner` | 1.0 and 0.55 disc radii | 2.2 | v2. The pattern has four numbers of its own at the nerve head (constants, below) |
| `rpc_from`, `rpc_rise`, `rpc_sheets`, `rpc_sheet_blend`, `rpc_levels`, `rpc_limits` | 17.9 um; 24 um; (62, 125) um; 20 um; (0.62, 0.38, 0.78, 0.27, 0.55, 0.83); (10, 4) um | 2.2; the text of 3.6 | v2; the blend as built |
| `svp_level`, `svp_blend` | (0.15, 0.75, 15 um, 25 um, 0.18, 0.1, 1.05); 45 um | 2.2 | U. The prototype's `svp_level` and `svp_level_thin` |
| `icp_depth`, `icp_limits`, **`icp_blend`**, `one_offset` | (1.5, 5.0) um; (0.6, 0.45); **(2, 30) um** (base: (20, 30)); 2 um | 2.2; 3.2 step 8 | U; the start of the blend goes with that of `rise_icp` |
| `dcp_depth`, `depth_noise` | (-1, 2) um; (0.06, 0.25) mm | 2.2 | U. The prototype's `dcp_spread_um` |
| `boundary_offset`, `cover`, `ride`, `large`, `large_from_disc` | (-3, 8) um; 6 um; 0.3; (20, 40) um; 0.3 mm | 3.4 | U; the last from version 2 (0 gives the prototype's step at the rim of the disc). The prototype's `artery_above_um`, `vein_below_um`, `vessel_cover_um` |

Struck from `layers.TRAITS`: `lattice_angle` (1.1).

### A.2 `fields.PARAMS`

The prototype keeps the rules of a tip in three places (`sprout.GROW`, and in its `PARAMS`
the entry `grow` with the rules of all beds and of each); the package keeps them in this one
dictionary. A rule of a tip is an entry whose name is in `beds.GROW_NAMES`. Where its
value differs between the beds, the entry holds the values of the superficial, the
intermediate and the deep bed one after the other and its name is in `beds.BY_BED` (marked
"by bed"); a pair by bed is six numbers. `beds.rules(params, bed)` gives the rules of one bed.

**The field**

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `margin`, `halo`, `fine_inset` | 0.4, 1.0, 0.2 | 3.0, 6.2, 1.1 | v2; the halo M: the measured reach (6.2). Version 2 had 1.1 |
| `piece`, `tree_piece` | 0.0125, 0.012 | 3.2 step 13; 3.4 | U |
| `axis_pitch` | 0.020 | 3.1 | S (L) |

**Growth: the rules of a tip** (`beds.GROW_NAMES`)

| Name | Default | Used in (3.1) | From; set on |
|---|---|---|---|
| `step`, `cell`, `rounds`, `lattice`, `hard`, `least_length` | 0.010, 0.012, 24, 0.020, 0.45, 3.0 mm/mm2 | steps 2, 6, 7 | S (D: the rounds bound the reach) |
| `drive` (by bed) | 1.30, 0.53, 0.40 | step 1 | the first J (eye 6001: the density in the ring; the design before had 1.62); the others S (C8) |
| `response` (by bed) | 0.55, 0.55, 0.78 | step 1 | S (M: the length that growth leaves follows what it is driven for by this power) |
| `seed_c` (by bed) | 0.15, 0.30, 0.30 | step 2 | S (C8) |
| `seed_dev_deg` (by bed), `seed_dev_tight` | 18, 45, 18 degrees; 0.5 | step 3 | S (L); the third J (eye 6001) |
| `third` (by bed), `third_angle_deg` (by bed) | 0.10, 0.40, 0.25; (70, 110), (60, 120), (60, 110) degrees | step 3 | S (L) |
| `far` (by bed), `far_even` (by bed), `second_at`, `second_dev_deg` | 1.15, 1.05, 1.00; 0, 0.5, 0.5; 12; 25 degrees | step 5; the second wave | the first bed S (C8); the two deeper J (eyes 6001, 6006: the length at 2 mm nasal and the loops of a sparse eye) |
| `branch_least`, `branch_mean` (by bed), `branch_angle_deg` (by bed), `branch_until` | 4; 14, 9, 9 steps; (50, 85), (50, 85), (40, 70) degrees; 14 | steps 6, 7.6 | S (L); 14 for the first bed J |
| `room`, `room_probes`, `room_least`, `room_most` | 0.81; (0.4, 0.7, 1.0); 0.02; 0.08 | 7.6 | S (M: the density follows the room) |
| `dive` (by bed), `life` | 1, 1, 0; (12, 30) steps | step 6, 7.2 | S (L, and target A4). History: above |
| `reach`, `cone_deg` (by bed), `tip_reach`, `own_after`, `birth_clear`, `last_reach` | 0.024; 45, 75, 55 degrees; 0.011; 6 steps; 0.004; 0.024 | 7.1, step 8 | S (L); 45 for the first bed J (eye 6001: the length of through vessels) |
| `align` (by bed), `align_cross` | 0.35, 0.22, 0.35; 0.06 | 7.3 | S (L); the third J (eye 6001: the order towards the foot) |
| `wobble_deg` (by bed), `wobble_steps` (by bed) | 4, 12, 12 degrees; 6, 4, 6 steps | 7.3 | S (L); 12 for the two deeper beds T (A7) |
| `turn_cap_deg`, `barrier_turn_deg` | 40, 38 degrees | 7.3 | S (L) |
| `rim_split` | 0.3 | 7.5 | S (L) |
| `tiny` | 6.0e-4 mm2 | step 9c | S (L) |
| `gather`, `gather_power`, `gather_reach`, `widest_venous`, `widest_arterial` | 0.8 mm; 0.4; 0.30 mm; 1.75; 1.3 | step 9e | S; the reach J (the design before had 0.45 and no limit on the search; set when the reach of a field was measured, eye 6001) |
| `lumen_base`, `lumen_sd` (by bed), `ripple`, `ripple_lengths` | 0.95; 0.14, 0.10, 0.10; 0.11; (0.025, 0.07) | step 9f | T (A5) and U; **0.14 P** (the spread of the brightness of lines in 16 real scans of one device) |
| `ring_depth`, `ring_warp` | 0.08; 0.15 | steps 9h, 9i | S (D); T (D3) |

**What the beds read of an eye** (3.2 to 3.4)

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `density_noise`, `density_lengths` | 0.12; (0.25, 0.7) | 3.2 step 5 | S (C8) |
| `foveal_dip` | (0.17, 0.03, 0.27, 0.75) | 3.2 step 5 | **J** (second stage: the measurers' rings about the fovea, eye 6001) |
| `vessel_band` | 0.012 | 3.2 step 3 | S (U) |
| `ring_spacing`, `ring_band`, `ring_shift`, `ring_offset`, `ring_arc_nodes`, `ring_warp_reach` | 0.032; 0.004; 1.0; 0.0015; 6; (0.004, 0.034) | 2.4; 3.2 steps 3, 4, 13 | U; T (D3: 3 um) |
| `ring_spoke_every`, `ring_spoke_lean_deg` | 0.11; (35, 70) degrees | 3.2 step 4 | **J** (second stage: eyes 6001 and 6002, the measurers' bands behind the ring) |
| `edge_band`, `edge_shift`, `edge_rough`, `edge_rough_lengths` | (0.020, 0.045); 0.15; (0.020, 0.022); (0.06, 0.18) | 3.2 step 3 | S (L); the bands J (eye 6001); **0.020 P** (the look of the hollow of a deep slab) |
| `zone_keep_deep` | 0.015 | 3.2 step 3 | T (D3), **after a fault seen in eye 6104** |
| `axis_lengths`, `axis_noise` | (0.4, 1.0); (0.25, 0.35, 0.10) | 3.2 step 6 | S (L); the third J (eye 6001) |
| `axis_av`, `axis_av_reach` | (1.0, 0.5); 0.3 | 3.2 step 6 | S (L) |
| `axis_radial`, `axis_rim_from`, `axis_rim` | 0.25; (0.02, 0.08); (0.08, 0.16) | 3.2 step 6 | **G** (regions 1 to 30, eye 6001 drawn like a tracing) |
| `axis_rim_share`, `axis_rim_lengths` | (0.5, 0.5); (0.15, 0.4) | 3.2 step 6 | S (L) |
| `axis_around`, `axis_radial_reach` | (0.3, 0.6); (0.35, 0.7) | 3.2 step 6 | S (L) |
| `axis_vortex`, `axis_vortex_reach`, `swirl_deg`, `axis_foot_lean` | 2.5; (0.3, 0.5); 30 degrees; 0.5 | 3.2 step 6; 5.1 | S (L: hand tracings and pictures of deep slabs); the last **J** (eye 6001: the order towards the foot) |
| `rise_reach` | 0.05 | 3.0 | S (D) |
| `under_gap_um`, `under_reach_um` | 2; (4, 20) um | 3.2 step 2 | T (version 2's 3.2, step 10) |
| `icp_levels`, `icp_keep_um`, `icp_level_run` | (0.8, 0.2); 4.5 um; 0.025 | 3.2 step 8 | D (the thickness that the layer model gives the bed, and the widest lumens); nothing measured |
| `sleeve_scale`, `sleeve_ragged`, `sleeve_kept_um`, `sleeve_twig_um`, `sleeve_from_ring`, `sleeve_least_um`, `sleeve_band` | 1.0; (0.3, 0.1, 0.3); (12, 20) um; (15, 20) um; (0.05, 0.15); 2 um; 0.002 | 3.3 | T (I1, I3, I4; Arthur 2019 for the raggedness); the scale **J** (eye 6001: the width of the zone by the missing length) |
| `artery_on_top`, `crossing_cell`, `crossing_gap_um` | (0.77, 0.62) temporal, nasal; 0.020; 2 um | 3.4 | U; Feist 1992 |
| `warp_um`, `warp_lengths`, `sinuous` | 4.5 um; (0.045, 0.14); 0.05 | 3.2 step 13 | U |

**Places, vessels between beds, lumens, the removal** (5.1 to 5.3; 3.2 steps 11, 12)

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `points`, `twig_reach`, `apart` | 240 per mm2; 0.3; 0.10 | 5.1 | U |
| `vein_strip_from_um`, `spare_drains`, `twig_ports_under_um`, `ring_twig_reach` | 15 um; 0.12; 15 um; 0.035 | 5.1 | U; the last two S (L) |
| `arms_icp_feed`, `arms_icp_drain`, `arms_dcp_feed`, `arms_dcp_drain`, `arms_dcp_foot` | (3, 0.085), (2, 0.085), (2, 0.085), (3, 0.085), (3, 0.085): number, length mm | 5.1 | U; the last **J** (eye 6001; the count of vessels at a foot in another design of the second round) |
| `landings`, `flow_per_landing` | (1, 2); 6.0e-4 mm3/s | 5.1 | U |
| `collecting_begins` | 0.8 | 5.1 | S; T (E4) |
| `bridges`, `bridges_edge`, `deep_inlets` | (9.0, 1.7) per mm2; 8.5 per mm; (25 per mm2, 0.09 mm) | 5.2 | U; the last S |
| `tip_tie_reach` | 0.08 | 5.2 | D |
| `a1`, `a2`, `a3`, `v1`, `v2`, `v3` | 1.22, 1.58, 2.2, 1.42, 1.75, 2.9 capillary lumens | 5.3 | An 2020 (8.4, 10.9, 9.8, 12.1 um on a capillary of 6.9 um); `a3` U; `v3` T (E4: 18.8 um) |
| `lumen_clip`, `vessel_lumen_sd` | (0.62, 1.45); 0.10 | 5.2, 5.3; 3.2 step 4 | U |
| `prune_reach`, `prune_check_shrink` | 0.5; 0.3 | 3.2 step 11 | D (with 0.35 mm one test build left a strand of 0.25 mm standing) |

**The plan of an eye** (section 4, the rule that is carried: these go when the rule goes)

| Name | Default | Used in | From |
|---|---|---|---|
| `artery_fed_straight` | 0.21 | 4, item 5 | U; An 2020, Cabral 2022 |
| `venous_kinds` | (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01): S, SI, SID, ID, I, D, SD | 4, item 5 | U |
| `deep_cover`, `collecting_apart`, `collecting_from_terminal` | 0.45; 0.40; 0.26 | 4, items 5, 6 | U |

**The bed of the nerve fibre layer** (3.6, the rule that is carried: these go when the rule goes)

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `rpc_spacing_um`, `rpc_full_um`, `rpc_more` | (46, 0.065, 30) um; 38 um; 0.75 | 3.6, item 2 | U (Yu 2015, Jia 2017); the last **J** (the measured 24.0 mm/mm2 at 2 mm nasal of the first version) |
| `rpc_length`, `rpc_length_range`, `rpc_depth` | 0.45; (0.25, 0.70); (0.25, 0.90) | 3.6, items 3, 4 | U; the range T (version 2's 3.6) |
| `rpc_join`, `rpc_reach` | 0.09; 0.30 | 3.6, item 6 | U |

**Flow** (5.4)

| Name | Default | Used in | From |
|---|---|---|---|
| `demand_kernel` | 0.35 | 5.4 | v2 |
| `haematocrit`, `artery_pressure`, `vein_pressure`, `cell_free_layer` | (0.42, 0.36); 62 mmHg; 18 mmHg; 0.9 um | 5.4; 1.3 | v2 (`hemo.PLASMA` is 1.2 cP) |

### A.3 Names of the prototype that are not carried

| Names | Why |
|---|---|
| `packing`, `path_noise`, `extra_links`, `forward`, `crossing_cost`, `straighten`, `ring_ease`, `vein_clearance_um`, `points_per_capillary`, `trunk_exponent`, `junction_exponent`, `capillary_flow`, `narrow_exponent`, `narrowest`, `widest`, `thin_clearance_um`, `rim_site_every`, `icp_planes_um`, `icp_plane_lengths`, `icp_link_reach`, `icp_link_share`, `icp_dive_share`, `ring_spoke_dev_deg` | read by nothing (23 names) |
| `free_zone_taper` | read only by a function that nothing calls |
| `regress_below`, `regress_rounds` | read only by the prototype's own solve, which is not carried (5.4) |
| `icp_spread_um`; the second number of `spare_drains`; the second number of the prototype's `rpc_length`; the entries of `points` and of `branches` for the deeper beds | read by nothing, or only by a function that nothing calls |
| `link`, `seek_cap_deg` | the turn towards a found vessel never acts while `link` equals `reach` (0.2, item 3) |
| `rim_arrive_sin`, `rim_far`, `rim_ends` | the branch along an inner edge is never opened: a tip that arrives there ends (3.1, 7.5) |
| `stop_turn_deg`, `stop_turn_share`, `under_artery_every`, `under_artery_probe`, `under_artery_reach`, `drop_undrained`, `axis_rim_always`, `axis_across`, `start_spread`, `second_turn_deg` | switched off or 0 in the pattern that was measured; the two rules that the first three and the next three belong to were tried and not kept |
| `branch_room` | only its larger number is read, as a pad of the occupancy; the pad of the port is `room_most` |
| `branches` (2 tips at a place on a twig) | written into the rule (5.1, item 4) |
| `icp_from_um`, `dcp_from_um`, `foveal_rise`, `foveal_reach`, `icp_axes`, `icp_fade`, `svp_fall`, `dcp_fall`, `ring_wobble`, `svp_level`, `svp_level_thin`, `dcp_spread_um`, `vessel_cover_um`, `artery_above_um`, `vein_below_um`, `rpc_from_um`, `length`, `rise_power` | entries of `layers.LAYER_PARAMS` under the names of A.1; the pattern reads them from the layer model, so that no number is kept twice |
| the streams `inlet`, `tie` | read by nothing in the pattern |

### A.4 Numbers that are written into a rule

Not parameters: each stands in its rule in the text, and a change of it is a change of the
rule.

- *Growth (3.1)*: the jitter of a lattice 0.45; a seed at least 16 um from every place and
  where the barrier is below 0.3; the gain of a tip 0.6 + 0.8 h; fusion with the end of a
  tip only when the headings are opposed beyond -0.5 or by rank; the ages of 3 steps; the
  turn at a barrier (weights 1.5 d and 2d - 1); the eight tries of 25 to 100 degrees; a
  branch asked again 2 steps later; a first branch 2 steps later; nodes equal within 1e-7
  mm; crossings inside (1e-9, 1 - 1e-9); lengths rounded to 1e-9 mm; 720 directions and five
  samples for the innermost vessels; the factor 0.98 x `a1` from which a grown strand is an
  arteriole or a venule.
- *The nerve head*: no tip within 0.98 disc radii; the superficial kind only within 1.02; no
  place of a deeper bed within 1.03; no beginning of a collecting venule within 1.05.
- *The fovea (3.2)*: the rules of the fovea neutral 0.75 mm outside their line; the spacings
  0.040 and 0.042 mm of the two deeper edges; the pad of 0.07 mm for the nodes of the ring;
  the padded box 0.08 mm; the drawn rows 0.25 mm beyond the built box.
- *Sleeves and crossings (3.3, 3.4)*: the lower wall within 30 um of the sheet and the fade
  over 40 um; the search of 0.2 mm; the sheet lowered within 0.08 mm of a drawn node, by
  0.75 lumens; a crossing changes roles within 0.020 mm + 1.5 x both radii; three nearest
  nodes within 0.3 mm; the fade over 0.03 mm; two passes.
- *Places (5.1, 5.2)*: the point 14 um beside a terminal; the spread of arms 0.5 radians;
  the angles 25 + 30 u and 75 + 30 u degrees; the free steps of a tip that leaves a drawn
  vessel; the lower wall of a vein within 5 um of the sheet; the hub 0.15 mm and 0.10 - 0.5 d;
  the rings of 0.06 and 0.11 mm for landings, 0.10 and 0.08 mm apart; the bow 0.12 of a
  collecting venule; the margins 0.02 and 0.03 mm at the inner edges; fall_2^2 above 0.04; a
  capillary between beds within 0.045 mm, an inlet within 0.06 mm.
- *Courses (3.2, step 13)*: the bow 0.16; the turns 0.7 + 0.8 h of a swing and its size 0.5
  + h; the share 0.35 of the waviness in the nerve fibre bed.
- *The plan (4)*: 0.7 x 0.26 x (0.25 + 0.75 h) for the beginning of a collecting venule;
  twelve rounds, each move 0.25 of the lack; no deep bed where the inner retina has less than
  *t_crit* + 45 um within 1.5 mm of the fovea.
- *The nerve fibre bed (3.6)*: 520 candidates per mm2 in tiles of 0.25 mm; the ellipse 0.55 x
  `rpc_length` by 0.567 over the number per mm; steps of 0.012 mm; the wave of 1.6 um over
  0.12 to 0.5 mm; vessels of 30 um and more, their radius + 4 um; at least 8 points; none
  within 0.55 disc radii, a side ends within 0.5; the fibre direction of item 3 (1.7 mm and
  43.8 degrees are `nfl_ring` and `nfl_bend_floor` of the layer model).
- *The solve (5.4)*: the grid of 20 um for the demand of a root; a segment not shorter than
  1e-5 mm.

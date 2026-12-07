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
tests (8) and the plan of the port (9). Section 3.6 (the bed of the nerve fibre layer) is being
settled elsewhere; it keeps the text of version 2, marked as under revision, behind an
interface that is stated exactly. Section 4 (what the network draws of the node table) has its
text: an interim rule with declared misses, chosen by an independent comparison of two
designs, measured on the first version of the bed generator and not on the one that this text
describes; the port carries it behind the same interface as the rule under which the pattern
was measured.

The text of 3 December, 21:52 UTC, was then read by two independent reviewers, one against the
prototype's code and one as a builder who has only the text; what they found is worked in, and
`design/v3/findings.md` has one row for every finding.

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
- `macula/`: the study of the thin vessels near the macula. `macula/judge/judge_answer.md` is
  the independent comparison of two designs on six eyes (its section 11 is the source of
  section 4 here); `macula/dissolve/` (`design.md`, `proto/dissolve.py`) the design that it
  chose, a layer on `macula/bed_proto_snapshot/`, which is the prototype as it stood at 15:14
  UTC on 3 December, before it was refined (**the snapshot**; the prototype of
  `round3/combined/proto` is **the refined prototype**). `macula/engine_verify/` is the
  independent check of a study of the growth engine: the engine does not change, and the eyes
  that a field is built on are the eyes of the package as they are.
- `design/judging/`: the evidence of versions 1 and 2, as version 2 lists it.
- `design/v3/checks/`: what was run for this version (the engine of the base against the
  engine that grew the prototype's eyes; the layer model and the hashes of the package against
  the prototype's; the prototype's parameters as in force; the tissue sites of the rows of a
  node table), with the outputs in `design/v3/log.md`.
- `design/v3/review_code/` and `design/v3/review_builder/`: the two reviews of the first text
  of this version, with the scripts and outputs of their checks; `design/v3/findings.md` says
  what became of each finding.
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

Words used throughout. **Node table**: the table of arterioles and venules that the package
makes today; it is not changed. **Drawn table**: what a network draws of the node table, made
once per eye (section 4): under the rule of section 4 the kept segments of the node table and
the stems; under the rule with which the pattern was measured every row of the node table as
it is. **Drawn vessel**: a vessel of the drawn table. **Kept segment**, **stem**: section 4.
**Network**: the three-dimensional structure of one field of one eye. **Bed**: one of four
capillary beds: of the nerve fibre layer (0), superficial (1), intermediate (2), deep (3).
**Terminal**: a row of the drawn table that has a parent and no child (version 2 called it a
tip). **Twig**: the last unbranched stretch of a tree of the drawn table: the terminal and,
going upward from it row by row, every row that has one child and is no root, up to the first
row that has two children or more or is a root, which is not part of it. The last row of a
twig, the one just below that fork or root, is its **topmost row**. **Pathway**: a terminal
with its twig and the vessels that tie it to the beds. **Place**: a point at which a pathway or a drawn vessel meets a bed,
fixed before the bed is grown: feeding, draining or neither ("passing"). **Seed**: a point of
a lattice fixed in the tissue from which growth starts. **Tip**: the growing end of a
capillary; it has a name, a heading and an age, and what it has laid is its **course**.
**Junction**: a node of a bed at which other than two of its vessels meet, or a place.
**Strand**: the vessel between two junctions. **Piece**: a straight part of a vessel: of at
most 12 um of a drawn vessel, of at most 12.5 um of any other. **Box**: four numbers (x0, x1,
y0, y1), as `tissue.Box` has them (the prototype's functions take (x0, y0, x1, y1): 9.1). **Sleeve**: the tube about an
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
| 2.4 item 3, 3.2 step 4 | The ring: border edges between two rows of cells, on an outline that drawn vessels move and that is smoothed | The ring: one closed chain of nodes 10 um apart, laid 1.5 um outside the declared outline; the outline is the layer model's and nothing moves it | Measured: closed in sixteen of sixteen eyes by the vessels that touch the zone (by the role of the ring in six of the eight delivered networks: 3.1, step 9h); zone of the graph over the declared outline 1.008; deepest vessel inside it 1.0 um. The rig's case of a drawn vessel inside the outline (one eye of 24) did not occur in sixteen eyes and stays a risk (10, risk 7) |
| 3.2 step 3, 3.3 | Capillary-free zone by empty cells; a capillary runs along its border | A sleeve about an artery at which a tip ends; the border is made of ends of loops | Measured: 0.047 of the plateau within 20 um of arteries of 20 to 30 um, 29.8 um a side, no fence at the edge, none beside veins or twigs |
| 3.2 steps 9, 10 | Courses as curves with a swing and a warp; every capillary dips under drawn vessels | A grown capillary has its course from its tip; the superficial sheet is lowered under drawn vessels; only vessels between beds bow | Measured: length over chord inside the target; 14.2 vessels per mm2 still pass through the lumen of a drawn vessel (open, 10, risk 9) |
| 2.2 | Fill-in by cells (square root); the intermediate bed begins 20 um beyond the critical thickness | Fill-in by a power per bed; the intermediate bed begins 2 um beyond it, as one net on two levels | Set on pictures and on the published width of the intermediate zone (appendix); measured: zone of the intermediate label 590 +- 74 um for 522 +- 120 |
| 4 | Every row of the node table drawn; a cut by flow (0.205 mm2 of tissue) between kept and pathway vessels | A drawn table per eye: the node table kept from 0.485 mm2 of flow (23.5 um) outside 1.2 mm of the fovea and from 0.205 mm2 (15 um) inside 0.8 mm; below the cut short stems on the node table's own courses, which hand their blood to the bed and end. An interim rule with declared misses. The pattern itself has no cut by flow: a sleeve follows the lumen, a twig is the last unbranched stretch of the drawn table | An independent comparison of two designs on six eyes, on the snapshot (4). The refined prototype was measured with every row drawn; the port carries both rules behind one interface (9, work package M) |
| 5.1, 5.2 | A lattice of places; ties by rules of nearest pairs; take-overs; arterioles and venules along the deep mesh | The beds meet the trees at the terminals and along their twigs; the kinds of pathways by the published shares; collecting venules laid as fixed chains | The lattice of places was never built. What is built wires every vessel onto a way and leaves flow as uneven as before (5.4) |
| 5.3 | One lumen per role | One number per strand, a ripple along it, wider by what the strand gathers along ways of at most 0.30 mm | Measured: 6.48 / 6.68 / 6.72 um, SD 1.1 / 1.1 / 1.2 |
| 5.4 | Flow designed to be even (targets F3 to F8 as bounds) | Flow is owed: the solve is specified, its numbers are reported, the rule of places and pathways is the open point | Measured: SD over mean of speed 1.41 / 1.10 / 1.04; the solve needs 67.8 mmHg at the arterial roots where the tree has 46.8 |
| 6 | Reach bounded rule by rule; halo 1.1 mm | Three requirements (the same tissue, hashes only, a reach that is stated or measured); halo 1.0 mm; growth has a measured reach of 0.87 mm and no proven bound | Measured (6.2) |
| 1.3 | Thirteen roles of the specified wiring | Twelve roles: what the pattern makes | The base says its roles stand only until a generator is in the package |
| 7 | 53 targets as the aim of a build | The same rows with what was measured and how each reads; eighteen rows that the third round added; a table of what the drawn table moves, with its declared misses; two readings of a network kept apart, by role (the package) and by lumen and label (the measurers) | The second measurement; the comparison of section 4 |
| 8, 9 | Tests and packages for a build from the text | Tests and packages for a port: a reference test against the prototype's networks in six equalities (Q1 to Q6), 75 tests, fourteen packages in five waves | The task of this version |

### 0.2 Where the prototype's code and its builders' account differ

The text follows the code in each.

1. **The cut.** `design.md` lists "the cut of section 4 of the specification" among what is
   unchanged. The code has no cut by flow: `twig_cut` and its 0.205 mm2 appear nowhere. What
   the code has is a twig (the last unbranched stretch of a tree, `plan.py`) and a sleeve
   that follows the lumen: none up to 12 um and whole from 20 um on an artery, none up to 15
   um on a twig (`field.py`, `sleeve_kept_um`, `sleeve_twig_um`). Sections 3.3 and 4 say so;
   the cut by flow of section 4 is a rule on what is drawn, made before the pattern reads the
   trees, and no rule of the pattern reads it.
2. **Parameters read by nothing.** `design.md` section 0.1 names five names of the two-plane
   intermediate bed as read by nothing. Read by nothing are 23 names of `PARAMS`; one more
   is read only by a function that nothing calls (`free_zone_taper`), two only by the
   prototype's own flow solve (`regress_below`, `regress_rounds`), and two rules of a tip only
   on a path that the field never opens (`rim_far`, `rim_arrive_sin`). The appendix lists
   them under "not carried".
3. **The turn towards a found vessel.** `sprout.py` has a turn of a tip towards a vessel that
   its filopodia have found (`seek_cap_deg`). With the values in force (`link` = `reach` =
   24 um) every vessel found is fused with in the same round, so that turn never acts (3.1,
   7.1).
4. **Branching at the inner edge.** `sprout.py` lets a tip that arrives at an inner edge send
   a branch along the edge (`rim_split`, `rim_arrive_sin`, `rim_far`, places on the edge). The
   field passes no edge to the superficial bed and sets `rim_ends` for the two deeper beds,
   so no such branch is made; `design.md` section 2 says the same in other words ("no
   arcade") and its parameter table still lists `rim_site_every`.
5. **The swing of a course.** `design.md` section 2, step 7: "Catmull-Rom pieces of at most
   10 um, a swing, the waviness of the tissue". In the code no curve acts on a grown bed (a
   piece of it names no node before or after it), but the swing does: a fusion makes a piece
   of up to 24 um, and every vessel that is not drawn and is longer than 12.5 um in space is
   written in two pieces or more, with points between its ends that take the swing. In the 3
   mm field of eye 6001 that is 16,489 of the 101,501 vessels between two nodes of the three
   beds in what is saved (`assemble.courses`; 3.2, step 13). The side to which such a point
   swings follows from the order of the two nodes of the vessel, which the bed sets by the
   ways of the blood (`bedgrow.grow_bed`; 3.1, step 9j).
6. **Generators.** `design.md` section 3: "no generator with state is added". True of what
   was added; the code that came with the layer model, the plan and the bed of the nerve
   fibre layer makes generators seeded by eye and stream or tile, and five choices are a
   sine of a floating-point place (`beds._hash01`): which vessel is on top at a crossing, the
   bow and the swing of a course, and three numbers of the bed of the nerve fibre layer
   (6.1 lists them and what the package puts in their place).
7. **A rule per field.** The code builds a box that lies farther than 1.3 mm from the fovea
   without the lines of the zone (`fovea_near`). The account does not name it. It is a rule
   with a reach that has to be stated (6.2).
8. **What a round reads.** The head of `sprout.py` says that a tip reads only what lies within
   the reach of its filopodia and moves one step, so that no influence travels farther than
   their sum in a round (0.034 mm). In the code a tip that asks for a branch also probes the
   occupancy up to 0.08 mm from its new end, and in the occupancy that already holds the nodes
   that the round has made (3.1, step 7 and its last paragraph; 6.2).
9. **The role of the ring.** The account calls the ring "one closed chain, laid, not grown".
   The chain is so. The code also gives the role of the ring to grown capillaries of the
   superficial bed where a chain of fewer than 180 nodes leaves a direction about the fovea
   without a sample of itself: in two of the eight delivered networks (3.1, step 9h).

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
| D18 | The terminal ring is laid, not grown: one closed chain of nodes on the declared outline, 1.5 um outside it; a vessel leaves it outward about every 110 um, at 35 to 70 degrees to the radius. The declared outline is the layer model's line and nothing moves it | D6 (ring between two rows of cells; outline moved by vessels and smoothed) | the prototype; the idea of a laid chain from version 2 (D6) | Ring one closed chain in sixteen of sixteen eyes, by the vessels that touch the zone (the chain is one closed chain by rule; where it has fewer than 180 nodes grown capillaries carry its role too: 3.1, step 9h); zone of the graph over the declared outline 1.008 +- 0.002; deepest vessel inside it 0.96 um (2.2 um at most on unseen eyes); no spokes and no second ring by the bands behind it (cos^2 to the radius 0.43 / 0.42 / 0.39 / 0.42) |
| D19 | The capillary-free zone beside an artery is a sleeve of its radius and the clearance of the eye, at which a tip ends; what the tip leaves regresses. None beside veins, none beside thin twigs | D7 (empty cells of the generator); keeps where the zone is and how wide | the prototype, after fitted's empty lane and version 2's 3.3 | Arteries of 20 to 30 um: 0.047 of the plateau within 20 um, 29.8 um a side (target 25 to 45; published 36 to 39); 6 mm field: 28.8 / 31.7 / 33.3 um for three classes; veins and twigs: half the plateau at 0 um; no fence. Cost: the superficial bed in its largest part 0.948 (0.938 on eight other eyes) for 0.95 asked |
| D20 | The superficial sheet is lowered under every drawn vessel it meets; drawn vessels in depth and their crossings as in D8, without the limits and the raised inner surface that version 2 added | amends D8 (rules 5 and 6 of 3.4 are not carried) and step 10 of 3.2 | units for the drawn vessels; the prototype for the sheet | Veins and twigs keep nothing away (0.81 to 1.0 of the plateau within 20 um of a vein). Open: 14.2 vessels per mm2 through the lumen of a drawn vessel, 6 of 623 crossings of an artery and a vein with lumens through each other |
| D21 | The beds meet the trees at the terminals and along their twigs: a pathway has a kind by the published shares; its places on the superficial bed lie on its twig, its hub and its venule of the intermediate bed beside its terminal, its collecting venule in the deep bed | D10 (lattice of places), D12 (feeding side of the deep bed), 5.1 and 5.2; D9 (the cut by flow) is not in the pattern and is replaced by D31 | units, as the prototype carries it | No prototype has the lattice of places. What is built gives every vessel a way; flow is as uneven as in every design before (D28) |
| D22 | The intermediate bed is one net in plan; every strand keeps to one of two levels of the bed's thickness and every junction to one of the two; a strand whose level is not its junction's runs obliquely over 25 um | new | the prototype (its first version had two planes grown apart) | No centre outside the thickness that the layer model gives the bed, 0.3 % of the length with the lumen reaching outside; no lumen through the deep bed (two planes: 19 %, 38 %, 10.6 per field); 23.8 and 22.5 mm/mm2 in the two sparse eyes (12.6 and 15.1). Cost: loop 38 % over; closed in projection (0.96), not the steepest bed (17.1 against 22.1 degrees) |
| D23 | The deep bed converges on its collecting venules: the venule is laid as a fixed chain, with three short venules at either end; a tip heads half for the nearest point of the venule and half for the foot of its ascent | D12 (arterioles and venules along the mesh by counts) | sprouts; the lean to the foot from lobules by another rule | Collecting venules 4.33 per mm2, lumen 19.2 um; order towards the foot 0.67 / 0.64 / 0.63 / 0.62 (lobules 0.69 / 0.65 / 0.62 / 0.62); way to the venule over the straight distance 1.28 |
| D24 | A lumen is one number of the strand (the least hash of its pieces names it), a ripple along it, and a factor for what the strand gathers along ways of at most 0.30 mm; no lumen follows a solved flow | 5.3 (one lumen per role); keeps D13 | sprouts; the limit of the ways from the prototype | Lumen 6.48 / 6.68 / 6.72 um, SD 1.1 / 1.1 / 1.2; no lumen differs between two fields in 64 comparisons; a build with flow written has the lumens of a build without |
| D25 | A grown capillary has its course from its tip: a smooth own turn per step, the lean to an axis; the waviness of the tissue is added to every node; only vessels between beds and of the nerve fibre layer bow | D14 (curves through junctions, swing) | sprouts | Length over chord inside the target in all three beds |
| D26 | A field is built with a halo of 1.0 mm that is not saved. The removal (0.5 mm) and a way (0.30 mm) are bounded by their rules; growth has a reach that is measured, not proven | the reach table of 6.2 | the prototype | Farthest change with a smaller halo: 0.87 mm (lumens of the deep bed of eye 6007); with a halo of 1.5 mm what is saved is the default build piece for piece |
| D27 | Every choice of the pattern is a hash of whole numbers that name something in the tissue, under the stream numbers with which the pattern was built and measured; a place is named by its 1 um cell. The choices that the prototype took from seeded generators and from a sine of the place are hashes in the package | amends 6.1 | sprouts; the base | Same bytes from fresh processes; 144 records of two fields compared agree to the last bit. The base's hashes are the prototype's for equal stream numbers (checked, `v3/checks/c04_layers.py`) |
| D28 | Flow is not designed in this version. The solve is version 2's law with one reading added (an arterial root receives the demand of the tissue nearest to it); its numbers are reported; F3 to F8 are diagnostics that the pattern misses | 5.4's claim that flow is even; the gate of version 2's work package 7 | the measurers' solve | SD over mean of speed 1.41 / 1.10 / 1.04; 13.0 / 9.6 / 9.6 % of the length below a tenth of the mean; 4.5 % of venous roots give blood; 67.8 +- 16 mmHg needed where the tree has 46.8; with every lumen 6.5 um the spread stays (1.35) |
| D29 | The roles of the exchange format are what the pattern makes: twelve, the drawn vessels in two (kept segments and stems, D31) | D15 (thirteen roles of the specified wiring); the rest of the format stands as built | the prototype's eleven roles | The base states that its roles stand only until a generator of beds is in the package |
| D30 | The port is held against the prototype's networks of three eyes piece for piece, with the prototype's numbers fed in through the layer model, the plan and the generator of the nerve fibre bed | new | this version | Checked: the engine of the base grows eye 6001 to the node table that the prototype's eye has, bit for bit; the package's layers with the prototype's traits are the prototype's to the last bit (`v3/checks`). The reference networks were built with every row of the node table drawn, so the reference test runs that rule |
| D31 | What a network draws of the node table is a drawn table, made once per eye: the segments of the node table are kept from a cut by flow that is 0.485 mm2 of tissue (23.5 um, the thinnest twig of a fundus photograph) farther than 1.2 mm from the fovea and 0.205 mm2 (15 um) within 0.8 mm; a segment below the cut becomes a short stem on the node table's own course, which hands its blood to the bed and ends; what the node table has beyond is not drawn. An interim rule with declared misses; its four numbers are start values | D9 (every row drawn; below 0.205 mm2 a pathway vessel that keeps course and lumen) | the design "dissolve" of the study of the macula, chosen by an independent comparison with a design that lays side branches of its own | Six eyes, on the snapshot, version 2's rule -> this rule (real pictures beside): share of a superficial slab inside closed loops at equal length of line 0.295 -> 0.196 (0.089), share of the line in links 0.429 -> 0.332 (0.312), largest piece 0.170 -> 0.102 (0.110), straight vessels to the fovea on the circles of 1.0 and 1.2 mm 9.8 and 11.7 -> 6.2 and 7.7 (2.7 and 4.0); every row of 23.5 um and more keeps place and lumen bit for bit, and a fundus drawing differs in no pixel. Declared misses: 2.79 mm/mm2 of labelled vessel and 6.5 crossings where graders mark 4.4 and 17.2; the solve needs 17.5 mmHg more than the tree has; the speed in the deep bed over that in the two above is out of tolerance in every eye (4) |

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
| `bed_params.py` | the parameter dictionary of this work: `PARAMS` (appendix A.2) and `parameters` | new | - |
| `beds.py` | the growth of one planar bed from fields and places; knows nothing of the retina (3.1) | new | `tissue` |
| `wiring.py` | the plan of an eye: the drawn table, terminals, twigs and pathways (4) | new | `tissue`, `layers`, `bed_params` |
| `fields.py` | what a bed reads of an eye in a box: drawn vessels in depth, outlines, lengths, depths, barriers, sleeves, axes (3.2 to 3.4) | new | `tissue`, `layers`, `bed_params`, `wiring` |
| `nerve_fibre.py` | the generator of the bed of the nerve fibre layer behind its interface (3.6) | new | `tissue`, `layers`, `bed_params`, `wiring`, `fields` (for the types of its request) |
| `places.py` | in a field: the places of the pathways (5.1), the removal of dead branches (3.2, step 11), the ties of bare terminals (5.2, item 4) | new | `tissue`, `layers`, `bed_params`, `beds`, `wiring`, `fields` |
| `capillaries.py` | one field: the order of 3.0, vessels between beds, courses, tables, layer grid, description, flow | new | all of the above |

No module imports from one below it in this table, and `beds` imports nothing but `tissue`.
Against version 2: `beds.py` holds a grower in place of the two generators; `nerve_fibre.py`
is a module of its own so that the rule of 3.6 can be exchanged without touching the rest;
`wiring.py` comes before `fields.py` because the sleeves and the axes read the twigs of the
plan, where version 2 had the plan read the fields. Two modules are there so that the table
can be kept: `bed_params.py`, because the plan, the fields and the places all read the one
dictionary and none of them may import a module below it; and `places.py`, because the places
of a field are made of the plan, of the drawn vessels of the box and of the fields, which
`wiring` may not import.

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
def normal_of(names: np.ndarray) -> np.ndarray            # new: the normal number of 64-bit names (6.1)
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
    def fall(self, bed: int, x, y) -> np.ndarray         # new: fall_b of 2.2, beds 1 to 3
    def filled(self, bed: int, x, y) -> np.ndarray       # new: g_b of 2.2, before the power, beds 1 to 3
    def bed_present(self, bed, x, y, sheet: int = 0) -> np.ndarray
    def bed_length(self, bed, x, y) -> np.ndarray        # amended: the power of the fill-in (2.2)
    def bed_depth(self, bed, x, y, sheet: int = 0) -> np.ndarray
    def vessel_depth(self, x, y, radius, vtype) -> np.ndarray
    def describe(self) -> dict[str, Any]

# bed_params.py (new)
PARAMS: dict[str, Any]                                   # the second table of the appendix
def parameters(params: dict[str, Any] | None = None) -> dict[str, Any]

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
    links: pd.DataFrame         # fixed vessels between places: a, b (places; the vessel runs from a to b),
                                # radius, kind, role, pathway
    tips: pd.DataFrame          # tips that leave places: place, angle (radians), free (steps), arm (steps
                                # that are a vessel of its pathway), attribute (row of `arms`, -1)
    arms: pd.DataFrame          # radius, kind, role, pathway: what the first steps of an arm are
@dataclass(frozen=True)
class Bed:                      # one grown bed
    x: np.ndarray;  y: np.ndarray;  depth: np.ndarray;  warp: np.ndarray    # (n,) nodes on which a piece stands
    place_node: np.ndarray      # (places,) int64: the node of every place; -1 where no vessel came to it
    of_place: np.ndarray        # (n,) bool: the node is a place. "A node of the bed" in every later rule is a
                                # node for which this is False (3.1, step 9j)
    a: np.ndarray;  b: np.ndarray                # (m,) int64 pieces, in the order of creation; a piece runs
                                # from a to b as blood is meant to run (3.1, step 9j)
    radius: np.ndarray;  kind: np.ndarray;  role: np.ndarray;  pathway: np.ndarray   # (m,); radius in mm
    factor: np.ndarray          # (m,) what the piece gathers: 1 to 1.75 (3.1, step 9e)
    name: np.ndarray            # (m,) uint64: the name of the piece in the tissue (1.3)
    strand: np.ndarray          # (m,) uint64: the name of its strand before the removal
    lean: np.ndarray            # (n,) mm: way to a draining place less way from a feeding place; 0 where one is none
    way_out: np.ndarray         # (n,) mm: way to a draining place; inf where there is none within reach
    on_edge: np.ndarray         # (n,) bool: an end of an innermost vessel (ring, border)
    dives: pd.DataFrame         # node, x, y, hx, hy: ends of tips that left the plane
    rises: pd.DataFrame         # node, x, y: ends of tips that joined the bed above
    counts: dict[str, int]      # seeds, tips, fused, ended, pieces grown and kept, junctions split ...
def seeds(key: np.uint64, stream: int, box: Box, pitch: float,
          per_area: Callable[[np.ndarray, np.ndarray], np.ndarray], hard: float,
          jitter: float = 0.45) -> dict[str, np.ndarray]         # x, y, i, j, rank
def lattice_places(key: np.uint64, stream: int, box: Box, pitch: float, jitter: float = 0.45
                   ) -> dict[str, np.ndarray]                    # x, y, i, j, rank
def grow(key: np.uint64, box: Box, fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray],
         axis: Axis, barrier: Barrier, rules: dict[str, Any], side_room: Field,
         second: dict[str, np.ndarray] | None = None,
         can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None = None,
         stop: Mask | None = None) -> dict[str, Any]     # arguments and result: 9.2, B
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
             # lumen: the capillary lumen of the eye in mm; plateau: mm/mm2; length and axis are given as
             # they are read on the lattice of 20 um (fields: 3.1)
# Field = Callable[[x, y], values]; Mask = Callable[[x, y], bool array];
# Barrier = Callable[[x, y], (depth in the margin, out_x, out_y)]; Axis = Callable[[x, y], (ux, uy, coherence)]

# nerve_fibre.py (new; 3.6)
@dataclass(frozen=True)
class NerveFibreRequest: ...    # what a generator of the bed is given (3.6)
@dataclass(frozen=True)
class NerveFibreBed: ...        # what it returns (3.6)
def radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed     # the rule that is carried

# wiring.py (new)
class EyePlan:                  # what is decided once for an eye; no field enters it (4)
    seed: int
    layers: Layers
    anat: dict[str, Any]        # the landmarks, as the node table carries them
    table: pd.DataFrame         # the drawn table (4): x, y, parent, radius, vtype, site, node, segment, role,
                                # along, children, twig, flow (mm3/s)
    pathways: pd.DataFrame      # one per terminal, in the order of the rows of the terminals: terminal (row),
                                # vessel (1, 2), kind (letters of S, I, D), widened (bool), flow (mm3/s), x, y,
                                # begin_x, begin_y (where its collecting venule begins; the terminal itself
                                # where the kind holds no D), name (int64)
    drawn_record: dict[str, Any]   # which rule made the table, and its counts (1.3, `drawn`)
    @classmethod
    def of_eye(cls, state, nodes, params=None, layers=None, drawn_rule=None) -> Self
                                # what eye_plan calls; a subclass inherits it and may give other draws
    def twig(self, terminal: int) -> np.ndarray          # rows from the terminal upward
    def artery_on_top(self, x: np.ndarray, y: np.ndarray) -> np.ndarray      # per crossing (3.4)
    def warp(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]   # two noises (3.2)
    def course_draws(self, x: np.ndarray, y: np.ndarray) -> np.ndarray       # (n, 4) in [0, 1) (3.2)
DrawnRule = Callable[[pd.DataFrame, Layers, dict[str, Any]], pd.DataFrame]  # section 4: node table, layers,
                                                                            # parameters -> drawn table
def every_row(nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame
                                # the node table as it is: the rule under which the pattern was measured
def drawn_table(nodes: pd.DataFrame, layers: Layers, params: dict[str, Any]) -> pd.DataFrame
                                # kept segments and stems: the rule of section 4 (work package M)
def eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str, Any] | None = None,
             layers: Layers | None = None, drawn_rule: DrawnRule | None = None) -> EyePlan

# fields.py (new)
PARAMS, parameters                                       # those of bed_params.py, given again here
@dataclass(frozen=True)
class Drawn: ...                # the drawn vessels of a box in pieces, with depth, sleeves, crossings (3.4, 3.3;
                                # its arrays: 9.2, F)
def drawn(plan: EyePlan, box: Box, params: dict[str, Any]) -> Drawn      # box: the built box
class BedFields:                # what the beds read of an eye in one box (3.2)
    def __init__(self, plan: EyePlan, drawn: Drawn, box: Box, params: dict[str, Any]) -> None   # the built box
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
                                # the draining places of the deep bed (k, 2), for each the foot of its
                                # collecting venule (k, 2) and its swirl in radians (k,): 3.2, step 6
    def warp_share(self, x, y) -> np.ndarray

# places.py (new)
@dataclass(frozen=True)
class PathwayPlaces:            # what a pathway of the box has in the beds (5.1); -1 or () for none
    terminal: int               # row of the drawn table
    vessel: int                 # 1 artery, 2 vein
    kind: str                   # as the field has it (5.1)
    on_twig: tuple[int, ...]    # rows of the drawn table: what items 1 to 3 of 5.1 leave of its twig
    venule: int                 # index of its draining place among the places of the intermediate bed
    hub: int                    # index of its hub among the places of the intermediate bed
    begin: int;  foot: int      # the two ends of its collecting venule among the places of the deep bed
    landings: tuple[int, ...]   # its landings among the places of the deep bed
def superficial_places(plan: EyePlan, drawn: Drawn, fields: BedFields, params: dict[str, Any]
                       ) -> tuple[Places, dict[int, PathwayPlaces]]      # by the name of the pathway
def intermediate_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[int, PathwayPlaces],
                        params) -> tuple[Places, dict[int, PathwayPlaces]]
def deep_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[int, PathwayPlaces], params
                ) -> tuple[Places, dict[int, PathwayPlaces]]
def dead_branches(n: int, a, b, may_go, stays, drawn_node, vtype, x, y, reach: float
                  ) -> tuple[np.ndarray, dict[str, Any]]         # which pieces go, and a record (9.2, H1)
def bare_terminal_ties(terminals: pd.DataFrame, beds: dict[int, pd.DataFrame], lumen: float,
                       params: dict[str, Any]) -> pd.DataFrame   # 5.2, item 4

# capillaries.py (new)
PARAMS, parameters                                       # those of bed_params.py, given again here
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
ROLES, ROLE_KINDS, ROLE_BEDS, TREE_ROLES, PATHWAY_ROLES, RING_ROLE         # by the table of 1.3
def save(prefix, nodes, segments, meta, layer_grid) -> None
def load(prefix) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]
def validate(nodes, segments, meta, layer_grid=None) -> None
```

**What the port changes in the built modules** (work package A, section 9). Each is a change
that the base expects: it marks these parts as standing "only until a generator of beds is in
the package".

- `tissue.py`. (1) `hash_u64`, `hash01` and `hash_normal` take as `key` the key of an eye or
  an array of unsigned 64-bit names that a hash made: the name of a bed, of a tip or of a
  strand is the key of the numbers that belong to it (today anything but one `np.uint64` is
  refused with `TypeError`). The key is an `np.uint64` or an array of the type uint64, which
  is broadcast with the keys; any other array raises `TypeError`. (2) `STREAMS` gets the names
  and the numbers of 6.1; its numbers are then no longer consecutive, and the five streams of
  the layer model keep theirs. `hash_u64` then refuses a stream that is no value of `STREAMS`
  (today: a number above the last), unless `any_stream` is set. (3) `rehash(names)` is the
  finaliser of splitmix64 applied once to unsigned 64-bit names; `normal_of(names)` the
  normal number of such names as `hash_normal` makes it of a hash (6.1); and `cell_names` the
  cell of a square lattice at absolute coordinates that holds a place. (4) `waves` with a
  `component` takes the keys (component, wave number, draw) with the draws 0 (wavelength), 1
  (direction), 2 (phase), where without one it takes (wave number, draw) with the draws 1
  (direction), 2 (phase), 3 (wavelength) as today; every noise of the pattern is made with a
  component, 0 where it has only one (3.2).
- `layers.py`. (1) The fill-in: `bed_length` raises the share of 2.2 to a power per bed
  (`rise_power`, new) in place of the square root. (2) Defaults: `length_svp`, `length_icp`,
  `length_dcp` 26.9, 23.6, 21.7; `rise_svp`, `rise_icp`, `rise_dcp` (0.30, 60, 0), (0.25, 60,
  2), (0.25, 60, 32); `icp_blend` (2, 30). (3) Seven small public methods, so that the pattern
  reads no private member: `inner_edge` (2.4), `ring_noise`, `depth_noise`, `single_sheet`,
  `blend`, `fall` and `filled` (2.2). `fall(b, x, y)` and `filled(b, x, y)` are fall_b and g_b
  of 2.2 for the beds 1 to 3, the second before the power; `bed_length` is their product with
  the plateau, the traits and the power. The places of 5.1 read them alone (fall_1^2 x g_1;
  fall_2^2). `blend`, `depth_noise`, `fall` and `filled` raise `ValueError` for bed 0. (4) The
  trait `ring_phase` gets its reader (2.4); `lattice_angle` is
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
  them; `removed_share` returns `meta["removed"]["saved_share"]` (today it adds up every
  number that the record holds, which with the record of 1.3 is no quantity). Three of its
  functions read roles that are gone (`first_beds`, `deep_bed_inflow`, `collecting_venules`)
  and are defined anew, with the functions for the rows of 7.2, by work package L.

`parameters()` of `layers` and of `bed_params` merge overrides into the defaults and raise
`ValueError` for a name that the defaults do not have, for a value of another kind than its
default and for a list of another length, as `plexus.parameters` does. Every parameter is a
number or a flat tuple of numbers, so that `CONFIGURATION_DEFAULTS` and the checks of the
components can be generated from the two dictionaries; a rule that differs between the beds
is a tuple in the order superficial, intermediate, deep, and a switch is 0 or 1. The second
dictionary is defined in `bed_params.py`, so that every module of the table above can read
it, and given again by `fields` and by `capillaries`, where a user looks for it. `beds` does
not import it: its functions are given the rules that they read.

**The layer model of an eye, and how a local change gets in** (from version 2; built in its
first half). `eye_layers(state, layer_params)` is `Layers.of_state(state, layer_params)`; for
an eye that is not grown, `Layers.of_seed(seed, engine_overrides, layer_params)`. `eye_plan`
and `network` take a `Layers` object; with `None` they make the default one. A change that a
number cannot express (less of one bed in a region) is asked for with a subclass of `Layers`
that overrides `bed_present` or `bed_length`; the plan and the field are then both made from
that object. When `network` is given a plan, it uses `plan.layers`; a `layers` argument whose
`describe()` differs from the plan's raises `ValueError`. Measured with the grown pattern
(entries 12 and 13 of 9.0): the pattern reads `bed_length` alone, so overriding `bed_present`
changes nothing in a network, and a subclass that asks less of `bed_length` THINS a bed and
does not clear it. `bed_length` acts on
growth through the seeds and the drive, tips grow into a hole from its rim and the places of
the pathways stay, so a disc of 0.3 mm in which nothing of the deep bed is asked keeps 23 to
48 % of that bed's length. A region without the capillaries of a bed is work after the port.

**Which fields can be built** (from version 2, as it stands there; the grown pattern was built
and measured on fields of 3, 4 and 6 mm within 0.5 mm of the fovea only). `check_field` raises
`ValueError` when a corner of the field with its margin lies outside the finely meshed part of
the retina less `fine_inset`: with (a, b) = `fine_axes` of the engine, the four corners (x, y)
of field + margin must have hypot(x / (a - 0.2), y / (b - 0.2)) <= 1. It returns (1 - the
largest hypot(x / a, y / b) of the four corners) x the smaller of a and b: a measure in mm of
the room between the saved square and the edge of the fine part (the ellipse of `fine_axes`
about the fovea, without the inset), not a distance, which has no closed form for an ellipse;
`network` writes it to `meta["field"]["to_fine_edge"]`. The halo is not tested. Accepted with the default engine: the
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
| 0 | kept segment of the node table | 1 or 2, as its row | 1 | 0 "drawn vessel" |
| 1 | stem (4) | 1 or 2, as its row | 1 | none in the networks of the refined prototype, which draw every row; 11 "dissolving stem" in the files of the design that section 4 takes |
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

`TREE_ROLES` = (0, 1): the drawn vessels. `PATHWAY_ROLES` = (1, 2, 3, 4, 5, 6): the roles whose
pieces may have a pathway. `RING_ROLE` = 8. A capillary is a piece of the roles 7 to 11,
whatever its lumen; "vessel of bed b" is a piece with that `bed`. `kind` follows from `role`.
An arteriole or a venule of a bed (roles 2 and 3) is one of four things: the first steps of an
arm of a pathway (5.1), a grown piece whose factor (3.1, step 9e) is at least 1.196 (the
factor, the kind and the role are of the piece, so one strand can change its role along its
length), a tie of a bare terminal to the superficial bed (5.2), or the tie of a radial
capillary to a drawn vessel on the nerve head (3.6).

**Drawn pieces.** The role of a drawn piece is the `role` of its row of the drawn table (4): 0
on a kept segment, 1 on a stem. Under the rule that draws every row of the node table there is
no piece of role 1. `tree_segment` of a drawn piece is the `segment` of its row: the row of the
node table on whose segment the piece lies, which for a kept segment is the row itself.
`tree_node` of a node is the `node` of its row of the drawn table: the row of the node table
at whose place it stands, and -1 for a node of a stem that lies inside a segment of the node
table, as for every node that the field made. With this a network with stems keeps the rules
of the built format as they are: no row of the node table is named twice, a piece of a stem
runs from the side of the parent to the side of the row whose segment it lies on, and the
pieces on one segment of the node table have one role, one kind and one pathway (a stem forks
only where the node table forks). A reader that asks for "the drawn arterioles and venules"
takes both roles; one that asks for the arterioles and venules of the labels applies the label
cut of section 4, item 5, to both.

**`pathway`** is the name of the pathway that a piece belongs to and -1 where it belongs to
none. A piece of role 1 has the pathway on whose twig it lies, and -1 where it lies on none
(the part of a stem above a fork of the stem). A piece of roles 2 to 6 has one when it was
made for a pathway (an arm, a vessel between beds, a collecting venule, the arteriole that
ties a radial capillary to a feeding node: the pathway of that node's twig) and -1 when it was
grown wide, ties a bare terminal, or is the venule that ties a radial capillary to a draining
node. (`interchange` today demands a pathway of every piece of roles 1 to 8 and of no other;
that check becomes: -1 or a number from 0 up on the roles of `PATHWAY_ROLES`; -1 on the roles
0 and 7 to 11.)

**Names in the tissue**, from which `strand`, `pathway` and every hashed choice follow.
- A seed, a place of the second wave and a point of any lattice: its two indices.
- A place of a pathway or on a drawn vessel, a junction, the middle of a piece: its 1 um cell.
- A node of the chain of the ring: its number k round the outline (3.2, step 4).
- A bed: the hash of (eye, stream `bed`, its label). A tip: the hash of what made it (3.1).
- A piece of a grown bed: the hash of (bed, stream `lumen`, the 1 um cell of its middle), the
  middle being that of the piece as it stands when the bed has cut its crossings and split
  its junctions of four (3.1, steps 9b and 9d), at the places of growth, before the waviness.
  A vessel between beds or a tie: the hash of (eye, stream `strand`, its role, the 1 um cells
  of its two ends as grown, before the waviness, the end first whose (x, y, depth) there is
  the smaller). A piece of a radial capillary, and the join or tie at its end: the name that
  its generator gives (3.6).
- `strand`: the vessel between two junctions of the **finished** network as it is built, a
  junction being a node of a drawn vessel or a node at which other than two pieces that are
  not drawn meet. Its number is the least name of its pieces, shifted right by one bit (not
  negative). It is the same in two fields for every strand that lies wholly in what both
  save. A strand that leaves what a field saves is named by its pieces in the halo too, where
  two fields can differ within the reach of growth of the border of a built box (6.2): the
  pieces within a strand's length of the border of what is saved, and a radial capillary
  (one strand of up to 0.7 mm), are where two fields can give one piece two numbers; test 50
  compares the strands that lie wholly in what both save and counts the others apart. The
  lumen of a strand was given before the removal of dead branches (3.1, step 9), so a strand
  of the finished network can be made of two strands of growth and then has two lumens.
- **A terminal** is named by its vessel type and the tissue site of its row, where its row is
  a row of the node table that has a site. A terminal without a site is named by the segment
  of the node table on which it lies (the `segment` of its row of the drawn table): by its
  vessel type and the 1 um cell of the node of that segment's row. Such terminals are the tip
  of a stem that ends inside a segment and a tip at a row that the geometry inserted (four
  rows in five of a node table have no site; every terminal of the node table itself has
  one). Never by a row number, of the node table or of the drawn table. The whole numbers of
  a terminal's name, (vessel type, site) or (vessel type, c_i, c_j), are the keys of every
  hash that belongs to it: the name of its pathway, its kind and the beginning of its
  collecting venule (4).
- A pathway is named by the hash of (eye, stream `pathway`, the name of its terminal), shifted
  right by one bit. `eye_plan` raises `ValueError` if two pathways of an eye come to one
  name. (The prototypes number pathways by the position of the terminal among the terminals
  and draw the kind of a terminal without a site by its row number modulo the number of
  sites. With every row drawn no terminal is without a site, in the five eyes looked at; with
  stems most are, and their kinds then hang on the order in which the rows of the stems were
  written, which section 4 names as a fault. Checked for the rule here: the vessel type and
  the 1 um cell of the node name every row of six node tables once,
  `v3/checks/c06_segment_names.py`; one segment holds at most one tip.)

**Description.** The fourteen keys of `DESCRIPTION_KEYS` stay. What the port writes:
`field.built_beyond` is the halo. `avascular_zone`: `outline_mm` is the polygon through all
nodes of the chain of the ring, each where the waviness puts it (the chain is laid by a rule
of the eye, so the whole polygon can be written also by a field that holds a part of it), and
None for a network that saves no piece of the ring; `ring_outline_deg_mm` the
declared outline and `smooth_outline_deg_mm` the smooth contour, each read every 2 degrees;
`moved_by_vessels` None (nothing moves the outline, D18). `pathways`: one entry per pathway
with its terminal in the built box (`key`, `vessel`, `kind`, `widened`, `x`, `y`,
`flow_mm3_s`); `kind` is the kind as the field has it (5.1), `widened` as the plan has it.
`collecting_venules`: the foot of the ascent and its pathway. `crossings`: place and
`artery_on_top`.

`removed` (3.2, step 11, and 5.2, item 4; lengths are in the plane, at the places of growth):
`reach_mm`; `strands` (taken out) and `widest_branch_mm`; `length_mm` and `length_by_bed_mm`
(five numbers, bed labels 0 to 4), of the built box; `ring_pieces` (pieces of role 8 among
them); `left_built`: `strands`, `length_mm` (left standing on no way in the built box);
`saved_length_mm` and `saved_share` (the length taken out of what is saved, and that over the
length not drawn there); `left_saved`: `pieces`, `length_mm`, `by_bed_mm` (five numbers),
`places` (a list of [x, y, width of the branch in mm], one per strand); `smaller_box`:
`shrink_mm`, `pieces`, `length_mm` (what the rule decides otherwise in what is saved on a box
so much smaller); `bare_terminals`: `terminals`, `tied`, `left` (a list of [x, y, vessel
type]). The prototype's record has these under other names (`growth.wiring`), without the
places of `left_saved` and of `bare_terminals`, which the port adds. `capillary_anatomy.
removed_share` returns `saved_share`, and target H3 reads `left_saved["pieces"]` beside it.

`flow` (5.4): `solved` (true or false) and `note`, always; with a solve also
`blood_flow_mm3_s`, `haematocrit` ([0.42, 0.36]), `artery_pressure_mmhg`, `vein_pressure_mmhg`,
`cell_free_layer_um`, `roots` (a list of dicts: `node`, `vessel`, `x`, `y`, `inflow_mm3_s`
(None on a vein), `tree_mmhg`, `solved_mmhg`), `roots_below` (the share of arterial roots
whose tree pressure lies below the solved one), `veins_giving` (the share of venous roots
that give blood), `largest_imbalance` (as 5.4, item 5, gives it: over the nodes of the solve
that are no venous roots and carry blood, with the inflow of an arterial root taken off;
test 47; reworded by 9.0, entry 14) and `unsolved`: `parts`, `pieces`, `length_mm`.

`parameters`: `layers` (`Layers.describe()`) and `fields` (the second dictionary in force,
tuples as lists). `provenance`: the provenance that the node table carries
(`nodes.attrs["metadata"]`), with tuples as lists and numpy numbers as numbers
(`network.provenance` itself holds tuples, which the description may not, and needs the
geometry parameters, which `network` is not given). One key beside the fourteen: `drawn`, the
`drawn_record` of the plan: `rule` ("stems" or "every row"), `rows_of_the_node_table`,
`rows_kept`, `stems` (the number of stems of the eye) and `rows_of_stems`.

**Order of the rows.** Nodes that agree in (x, y, depth) rounded to 1 nm stand in the order of
their places unrounded, then of creation (none in the reference networks: no two nodes of
eye 6001 lie within 1e-6 mm of each other).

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
- fall_b and g_b are also read alone, by the places of 5.1 (fall_1^2 x g_1, the number of
  points of a mesh of cells that version 2 counted in; fall_2^2): `Layers.fall(b, x, y)` and
  `Layers.filled(b, x, y)` (new; g_b before the power).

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
| 17 | free (`lattice_angle` of version 2 is struck: 1.1) | - | - |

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
struck (1.1), and index 17 is free for a later trait.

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
   a. r_s = the smooth radius for *t_crit* + extra in the 72 directions
      `numpy.linspace(0, 2 pi, 73)[:-1]`, capped only for extra <= 0 (a direction in which
      the retina has no such thickness within 1.2 mm of the fovea counts with the end of the
      search that it ran into, 0 or 1.2 mm);
   b. count = max(12, round(2 pi mean(r_s) / spacing)), with Python's `round` (a half goes to
      the even number); theta_k = 2 pi (k + *ring_phase*) / count for k = 0 to count - 1;
   c. at theta_k: the smooth radius r, the local thickness (*t_crit* + extra)(1 + 0.09 n_ring)
      with the noise read at (r cos theta_k, r sin theta_k), and the radius R_k at which the
      inner retina has that thickness (capped only for extra <= 0);
   d. the polygon is (R_k cos theta_k, R_k sin theta_k).
   **A polygon is read as a line**: its points are put in the order of their direction
   atan2(y, x), and the radius of the line in any direction is interpolated linearly in the
   direction between the radii of the two neighbouring points, round the full circle (not
   along the chord between them). "x mm outside an edge" at a place p is |p| less that
   radius in the direction of p. Three polygons are made per eye: the **declared outline** =
   `inner_edge(0, 0.032)` (`ring_spacing`; about 60 points), the inner edge of the
   intermediate bed = `inner_edge(2, 0.040)` and that of the deep bed = `inner_edge(32,
   0.042)`, the 2 and the 32 um being the starts of `rise_icp` and `rise_dcp` (2.2), read
   from the layer model so that no number is kept twice. The spacing only sets how finely a
   line is sampled. **The three polygons are not nested.** Each has its wobble read at its
   own place and is sampled in its own directions, and read as lines the edge of the
   intermediate bed lies inside the declared outline somewhere in nine eyes of ten, by up to
   18 um, and the edge of the deep bed inside that of the intermediate bed in about one eye
   of eight (the rule written out on the built model for the seeds 0 to 99, eyes not grown:
   89 and 13 of 100). The smooth lines `zone_radius(theta, 0)`, `(theta, 2)` and `(theta,
   32)` are nested in every one of these eyes, by at least 4.5 and 67 um. What keeps the
   deeper beds out of the zone is their barrier of the zone (3.2, step 3), not the order of
   the lines.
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

1. the plan of the eye, if none is given (4);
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

**"A node of a bed"**, in (c), in 5.2, items 2 to 4, and in 3.6, is a node on which a piece of
the bed stands when the bed is handed on and that is no place (3.1, step 9j; `Bed.of_place`
false): a seed, a far place of the second wave, a node that a tip made, a node that a
crossing made (step 9b) or the splitting of a junction (9d), also where it lies on a fixed
vessel. A place is never one: not a node of a drawn vessel, not a laid node of the chain of
the ring, not a hub, a venous place, a node of a collecting venule, a landing or an arrival.

### 3.1 The growth of one planar bed (`beds.grow_bed`)

`grow_bed` knows nothing of the retina. It is given, for the bed with the label b (1, 2, 3):
the key E of the eye; the padded box; the length of the bed on its plateau; functions of the
place: the length asked L(p) (mm/mm2),
an **axis** (a unit vector whose sign does not matter and its coherence, 0 none to 1), a
**barrier** (how deep p lies in the margin before what may not be entered: 0 outside, 1 and
more inside, with the unit vector o that points out of it), optionally the **seam** (true
where a tip ends, 3.3), the **rim** (the margin of the inner edge alone, as a barrier),
whether a bed above is in reach (`rise`) and whether the bed below stands (`can_dive`); the
**places** (5.1); the lumen of the eye (mm); and the rules of a tip (appendix; the values of
each bed are given where they differ). L and the axis are read on a square lattice of
`axis_pitch` = 0.020 mm at absolute coordinates: the value at p is the value of the function
at the centre of the cell (floor(x / 0.02), floor(y / 0.02)), so that a place reads the same
number in every field. Whoever gives `grow_bed` the two functions gives them so (the fields:
`BedFields.length` and `BedFields.axis`, 3.2). Their lattice covers the padded box and one
cell beyond it on every side; a place farther out reads the nearest cell of its border.

B = `hash_u64(E, bed, b)` is the key of the bed. Streams are named as in 6.1; "hash(K, s, a,
...)" is `hash01` with the key K, the stream s and the whole numbers a, ..., and "normal(...)"
is `hash_normal`. An angle is turned counter-clockwise. A tip moves `step` = 0.010 mm per
round; its filopodia reach `reach` = 0.024 mm. Rounds, and every count of them, are counted
from 0.

**Step 1. The drive.** Growth leaves less length where more is asked for, by a power below
one. So growth is driven for D(p) = `drive` x plateau x (max(L(p), 1e-6) / plateau)^(1 /
`response`), with plateau = the length of the bed on its plateau (`length_svp`, `length_icp`,
`length_dcp` of the layer model: 26.9, 23.6, 21.7; given to `grow_bed`), `response` = 0.55 (deep
bed 0.78) and `drive` = (1.30, 0.53, 0.40). Set on: the response measured on the three beds
of the design of round 2; the drives on the length per area at 2 mm nasal of eyes 6001 to
6008 (eye 6001 first), by the measurers' code, with every row of the node table drawn. With
the drawn table of section 4 the superficial bed fills the room that the thin rows leave, and
its drive has to be set again (4: what has to be set again).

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
candidate reads beyond its own gap and that of a neighbour. `beds.seeds` returns every
candidate that the clash leaves, those of the cells one beyond the box among them, in the
order of (i, j), i first. Of these `grow_bed` takes as seeds the ones whose barrier is below
0.3, whose asked length is at least `least_length` = 3 mm/mm2 and which lie at least 16 um
from every place.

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
draw 3), over the same cells as the seeds. A place of it is kept when its barrier is 0 and its
asked length at least `least_length`. Its heading is the axis there turned by `second_dev_deg`
= 25 degrees x normal(B, second_wave, i, j, 5); its name is `hash_u64(B, second_wave, i, j,
9)`; its distance is far = `far` / (L^(1 - `far_even`) x plateau^`far_even`) in mm, with
(`far`, `far_even`) = (1.15, 0), (1.05, 0.5), (1.00, 0.5): with `far_even` 0 the distance goes
with one over the length asked, with 0.5 with one over its root, so that sparse tissue is not
left with holes as much wider. On the plateaus that is 0.043 / 0.044 / 0.046 mm (less where
more is asked), and where a bed is asked for least, 3 mm/mm2, 0.38 mm in the superficial bed
and 0.12 mm in the two deeper ones. Set on: eyes 6001 and 6006, the densest and the sparsest
of the eight (the deep bed of eye 6006 closed 0.70 of a window with a mean loop of 17,000 um2
before, 10,000 after).

**Step 6. What stands before the first round.** The fixed nodes are the places, in their
order, then the seeds. The tips are, in this order: arm 0 of every seed, arm 1 of every seed,
the third arms, then the tips of the places. Every tip has: its name K; the node at its end;
its heading; its age (steps taken, 0); whether it was born across the axis; its free steps and
its arm steps; the place of its birth, which is the place of the node that it leaves; `since`
(steps since its last branch, 0), the number of its next branch (0) and the step count at
which that branch is due,

  due(K, k) = `branch_least` + floor(-ln(1 - hash(K, branch, k, 0)) x max(`branch_mean` -
  `branch_least`, 0)), `branch_least` = 4, `branch_mean` = (14, 9, 9);

a gain 0.6 + 0.8 hash(K, wobble, 7) on its own turns; a rank hash(K, rank, 1); and, in a bed
whose tips may leave the plane (`dive`: beds 1 and 2, where `can_dive` is given), a life of
lo + floor(hash(K, branch, 77) x (hi - lo + 1)) steps with (lo, hi) = `life` = (12, 30), to
which a tip of a place adds its free and its arm steps.

The **occupancy** is a square lattice of `cell` = 0.012 mm at absolute coordinates that holds
at most one node per cell. Nodes are entered in batches: of the nodes of one batch that fall
into one cell the one of the highest rank stays, and a later batch replaces what an earlier
one left. The fixed nodes are the first batch, each, a seed too, with the rank hash(B, place,
its 1 um cell); the rank of a seed by its draw 3 decides the clash of step 2 only.

The occupancy covers the padded box. **Nothing holds a tip inside the padded box**: a tip
that leaves it goes on like any other. A node beyond the padded box is entered into the
nearest cell of the occupancy on its border, and the length asked and the axis of a place
beyond it are read in the nearest cell of their lattice (above). Around the padded box the
occupancy has a border of nine more cells (ceil((`room_most` + `cell`) / `cell`) + 1) in which
no node is ever entered, so that every neighbourhood below can be read; the second wave takes
them for empty. Within the reach of growth of the border of the built box the tissue is
therefore not that of a larger box. None of it is saved (6.2); the stage records of the
reference test hold it as the prototype makes it (8.1).

**Step 7. A round.** There are `rounds` = 24 rounds, t = 0 to 23. Before round 13 the second
wave is made (below). In a round every tip that is alive and whose first round has come acts.
What the filopodia find (7.1), the turn (7.3) and the step (7.4) read the nodes that stood
when the round began. The searches of 7.4 are made after the fusions of 7.1 and the ends of
7.2, that of a barred tip after those at a seam, and see of them which tips have ended: a tip
that has ended in this round is no live tip in the last item of 7.1. The new nodes of the
round are entered into the occupancy as one batch at the end of 7.4, before 7.5 and 7.6: the
room for a branch is probed in the occupancy that holds them.

*7.1 What the filopodia find.* A tip of age 0 finds nothing. For a tip at p with the heading
h, a node c of the 5 x 5 occupancy cells about the cell of p **can be fused with** when all of
this holds:

- |c - p| <= `reach`;
- c was not made by the tip itself in its last steps: no node of its own with a step number
  above its age less `own_after` = 6;
- c is at least `birth_clear` = 4 um from the place where the tip was born;
- c was not made by the tip that this tip left as a branch, while this tip is younger than 3
  steps; nor by a branch of this tip that is at most 3 steps old; nor, while this tip is at
  most 3 steps old, by a tip born at the same node;
- c is not one of the last three nodes of a tip that this tip must ignore (below);
- c lies in the cone in front, (c - p) . h >= cos(`cone_deg`) |c - p| (`cone_deg` = 45, 75,
  55). One exception and one more condition if c is the end of another tip that is alive and
  at least one step old: the cone is not asked where c lies within `tip_reach` = 11 um, in
  any direction; and this tip must have the lower rank of the two, or the two headings be
  opposed (h . h' < -0.5). (The end of a live tip of age 0 is a node like any other.)

The nearest such node is the one found; of two at one distance the first in the order of the
cells, row by row (y, then x). If the middle between p and the node lies in what is barred
(barrier 1 or more), the node is not a port (a place on a vessel that tips may not approach
otherwise) and the tip has no free step left, the second nearest is tried by the same test,
and no third. (A fusion is held against the barrier at its middle alone.)

A tip that has found a node within `link` = 0.024 mm **fuses**: a piece is made from its end
to the node, and the tip ends ("fused"). When the node is the end of a live tip T that is not
opposed, T must from now on ignore the tip that joined it: of several that join T in one of
the three stages of a round in which tips fuse (7.1; the seam and the barred tips of 7.4) the
one of the highest rank is remembered, and the one remembered before moves to a second
memory. (`link` equals `reach`, so every node found is fused with at once. The code also
turns a tip towards a found node that is farther than `link`, by at most `seek_cap_deg` = 50
degrees; with these values that never acts.)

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
  within `reach` in any direction, by the tests of 7.1 without the cone (rank or opposition
  is then all that is asked of the end of a live tip; the second try behind a barred middle
  stays), and fuses with it; if there is none it ends where it stands ("ended"), and it
  never counts as having left the plane. This is what makes the border of a sleeve out of
  the ends of loops.
- **elsewhere**: it tries h_1 turned by s x (25, -25, 50, -50, 75, -75, 100, -100) degrees in
  this order, s = +1 when hash(K, wobble, age, 9) < 0.5 and -1 otherwise, and takes the first
  whose step is not barred. If none is free it fuses with a node within `reach` in any
  direction (the same tests without the cone) or, without one, ends ("ended"); a tip that
  ends so at a place where the bed below stands, and that has taken a step, counts as one
  that left the plane.

Every tip that is left makes a node at q (it knows its tip, the number of its step and the
round) and a piece from the old end to it; its age and `since` grow by one, its arm steps and
its free steps fall by one (free steps are 0 at once when q is not barred). A tip that has
used its free steps and still stands in what is barred ends ("ended"); its node and its
piece are made. A tip with arm steps acts like any other. The new nodes of the round are one
batch of the occupancy, each with the rank of its tip.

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
distance clip(`room` / D, 0.02, 0.08) mm along that direction from the new end of the tip
(`room` = 0.81: 30 um where 27 mm/mm2 are driven for; `room_probes`, `room_least`,
`room_most`; D is read at the new end), the 3 x 3 occupancy cells about the probe hold no node
but nodes that the tip itself made, and the barrier at the first probe is below 0.5. The
occupancy is the one after the steps of this round: the new node of another tip counts, and a
cell that a new node of the tip's own has taken from an older node is free; the node at which
the tip was born is not one that it made. Without room the tip asks again two steps later
(its due count is raised by 2). With room a new tip leaves the end: name `hash_u64(K, branch,
k, 3)`, born across the axis, first acting in the next round, its first branch due 2 steps
later than due(name, 0); it does not fuse with the tip it left until it is 3 steps old. The
tip that branched counts its branches up, sets `since` to 0 and draws its next due step
count.

*The second wave* (made before round 13: `second_at` = 12). A cell of the occupancy is
*supplied* when it holds a node or lies in what is barred. Barred is asked on every second
cell: for every cell whose indices (i, j) are even as absolute cell numbers (floor(x / 0.012),
floor(y / 0.012)), at the corner (0.012 (i + 1), 0.012 (j + 1)) that it shares with the cells
(i + 1, j), (i, j + 1) and (i + 1, j + 1); if the barrier there is 1 or more, the four are
supplied. A place of step 5 is *far* when the distance from its cell to the nearest supplied
cell, in cell centres, is more than its distance far. Of two far places nearer than half the
sum of their distances the one of lower rank goes (one pass, as for seeds). Every far place
that stays becomes a fixed node, entered into the occupancy with its rank, and sends two tips
along its heading and against it, with the names `hash_u64(name of the place, branch, 0, 5)`
and `(..., 1, 5)`; they first act in round 13. A tip of a far place is not born across the
axis, has no free and no arm steps, and its first branch is due at due(name, 0).

**Step 8. After the last round** every tip that is alive and at least one step old fuses with
the nearest node within min(`last_reach`, `reach`) = 0.024 mm in any direction (tests of 7.1
without the cone); no memory of 7.1 is kept of these fusions. One that finds none ends
("unfused"), or has left the plane where the bed below stands.

**Step 9. What a bed loses, and what it gets** (in this order).

a. *Equal nodes.* Nodes whose coordinates agree when rounded to 1e-7 mm are one node, the
   first made. Of two pieces between the same two nodes the first made stays, and a piece
   from a node to itself goes.
b. *Crossings* (`resolve_crossings`). Where two pieces that share no node cross (both
   parameters of the crossing strictly inside (1e-9, 1 - 1e-9)), a node is made at the
   crossing and both are cut there. Pairs are looked for among pieces whose middles are
   nearer than 0.02 mm; in a pass a piece is cut at most once: the pairs that truly cross
   are gone through in the order of creation of their first, then of their second piece, for
   every piece only its first partner is tried, and a pair is taken when neither piece was
   cut in this pass; three passes. The point is computed on the piece made first. A piece
   that is cut keeps its first node and its place in the order of the pieces; its second
   part runs from the new node to its old second node and stands at the end of the list,
   those of the first pieces of all pairs of a pass before those of the second.
c. *Regression* (`regress`). A piece that ends at a node with no other piece goes, again and
   again, unless that node is held (a place, the end of a tip that left the plane or joined
   the bed above) or the piece is a fixed vessel between places. Then, twice: the faces of
   the plane graph are found; a face is *tiny* when its area is below `tiny` = 600 um2; a
   strand (step e) may go when it borders a tiny face, is not a bridge of the graph (the faces
   on its two sides differ), holds no fixed vessel, and each of its two junctions is the end
   of three strands or more; at every junction the strand with the least value of -(its
   length rounded to 1e-9 mm) + 1e-6 x (the least hash(B, rank, 1 um cell of the middle) over
   its pieces), among the strands that may go, is its candidate, and a strand goes when it
   is the candidate at both of its junctions; blind ends go again.
d. *Junctions of four* (`split_junctions`). A node with four pieces or more that is not a
   place becomes junctions of three: of the two pieces that leave it side by side at the
   smallest angle (of two equal smallest angles the pair that stands first in the order of
   the pieces at the node), the one whose first piece is shorter is moved to the middle of
   the first piece of the other, which is cut there. Nodes are handled in the order of (x,
   y); a node one of whose pieces was touched in the pass waits for the next; three passes.
   The piece that is cut (the host) keeps its order with the new node in the place of its
   far end; the moved piece keeps its order with the new node in the place of the junction;
   the new piece runs from the new node to the far end and stands at the end of the list.
e. *Strands and ways.* A junction is a node with other than two pieces, or a held node; a
   strand is the chain of pieces between two junctions. From every node the shortest way
   along the bed to a draining place, and the shortest from a feeding place, are found, by
   the lengths of the pieces in the plane; a way longer than `gather_reach` = 0.30 mm is none.
   through(node) is the number of nodes whose way to a draining place passes through it,
   itself included. A piece on such a way is wider by the factor clip((through(of its end
   farther from the place) / 80)^0.4, 1, 1.75) (`gather` = 0.8 mm of vessel per capillary, in
   steps; `gather_power`; `widest_venous`); a piece on a way from a feeding place likewise,
   up to `widest_arterial` = 1.3; a piece on both takes the larger (`Bed.factor`). Of two
   ways of one length the choice is not defined (6.3).
f. *Lumens.* The name of a piece is `hash_u64(B, lumen, 1 um cell of its middle)`, the middle
   of the piece as it stands after step d; the name of a strand is the least name of its
   pieces. The radius of a piece is

     0.5 x lumen of the eye x `lumen_base` x clip(exp(`lumen_sd` x z), 0.62, 1.45) x exp(`ripple`
     x clip(n_r, -2, 2)) x (the factor of e)

   with z = `tissue.normal_of(tissue.rehash(name of the strand))`, n_r a noise of the bed at
   the middle of the piece (stream `ripple`, component 0, wavelengths `ripple_lengths` = 0.025
   to 0.07 mm, key B), `lumen_base` = 0.95, `ripple` = 0.11 and `lumen_sd` = (0.14, 0.10,
   0.10). Set on: `lumen_base` so that the mean of a bed with its wider vessels is the lumen
   of the eye (target A5); 0.14 on the spread of brightness between capillaries in sixteen
   real scans of one device (not a test part). A fixed vessel between places keeps the radius
   that the place gave it, and the first steps of an arm of a pathway are at least as wide as
   its arm (5.1).
g. *Kinds and roles*, piece by piece. A piece is a capillary of the bed (role 7). It is an
   arteriole of the bed (role 2) when its factor from the feeding side is at least 0.98 x `a1`
   = 1.196 and not below that from the draining side, a venule of the bed (role 3) when its
   factor from the draining side is at least 1.196 and it is no arteriole. Arm steps and
   fixed vessels have the kind, the role and the pathway that their place gives.
h. *The innermost vessels* (when the fovea lies in the built box and the bed has an inner
   edge). The directions about the fovea are cut into 720 bins. Every piece is sampled at
   five points (its ends, its quarters, its middle); of the samples of a bin that lie nearer
   to the fovea than the inner edge plus `ring_depth` = 0.08 mm the nearest marks its piece as
   innermost. An innermost piece that is a capillary of the bed (role 7) gets the role of the
   ring (8) in the superficial bed and role 9 in a deeper bed; the ends of innermost pieces
   are the nodes *on the edge*. In the superficial bed the laid chain (3.2, step 4) is the
   first vessel in every bin that holds one of its samples. Its nodes stand 360 / n degrees
   apart, so its samples are 90 / n degrees apart: a chain of fewer than 180 nodes (a
   declared outline shorter than 1.8 mm round) leaves bins without a sample, and in such a
   bin the nearest grown capillary within `ring_depth` of the outline is marked and carries
   role 8. In the prototype's networks this happens in eyes 6006 and 6007 (169 nodes each;
   in eye 6006, 44 bins and 27 grown capillaries, 4 to 79 um outside the declared outline)
   and not in the six others (196 to 261 nodes). With the traits that the package gives an
   eye the chain has fewer than 180 nodes in about one eye of three (97 of the seeds 0 to
   299, eyes not grown). The port carries the rule as it runs (9.0, rule 1). To give role 8
   to the chain alone would change labels and no place, and no label in the three eyes of
   the reference test: a question for the owner (10).
i. *Depth and waviness.* A node that the bed made gets its depth from the field (3.2, steps
   2, 8 and 9) and the share of the waviness of the tissue that the field gives its place; in
   a deeper bed a node on the edge takes `ring_warp` = 0.15 of it and every other node all.
j. *What the bed hands on* (`Bed`): its nodes and pieces in the order of creation; for every
   place the node that it became, or -1 where no piece came to it; per node the way to a
   draining place and the *lean* (that way less the way from a feeding place; 0 where either
   is none); the ends of the tips that left the plane, with their headings, and of those that
   joined the bed above, as far as a piece still stands on them.

   *The nodes of the bed* that every later rule reads (3.0) are the nodes on which a piece of
   the bed stands when it is handed on and that are no places, in the order of creation:
   seeds; then, round by round, the far places of the second wave and the nodes of the tips;
   then the nodes of crossings; then those of split junctions. None of the places is among
   them: none is chosen for a capillary between beds, none is the end of one, of a join of a
   radial capillary or of a tie of a bare terminal, and none counts as a bed above in reach.
   The way to a draining place and the lean are read for these nodes.

   *Every piece is handed on with a first and a second node*, as blood is meant to run, by
   places and ways and by no solve. A piece on a way to a draining place (step e) runs from
   its end farther from that place to its end nearer; else a piece on a way from a feeding
   place from its end nearer to that place to its end farther; else as it was made: a step
   from the old end of the tip to the new node, a fusion from the end of the tip to the node
   found, a fixed vessel from its first place to its second (the ring: from node k to node k
   + 1; a collecting venule: towards the foot), and what steps b and d made of these as said
   there. The order of the two nodes decides the side to which a vessel swings where it is
   written in more than one piece (3.2, step 13).

Reach, by rule: in a round a tip reads the nodes within `reach` of its end and moves `step`;
where it asks for a branch (rounds 0 to 13) it reads the occupancy as far as its room and two
cells beyond the last probe, clip(`room` / D, 0.02, 0.08) + 0.034 mm from its new end. A round
therefore carries an influence over 0.034 mm where no branch is asked and over 0.064 to 0.124
mm where one is (0.067 / 0.109 / 0.124 mm on the plateaus of the three beds), and the 24
rounds of one bed read at most 1.3 / 1.9 / 2.1 mm of tissue; a way reads 0.30 mm; the second
wave reads far, 0.04 to 0.4 mm. Measured for the three beds one after the other: 6.2.

### 3.2 Superficial, intermediate and deep bed: what each is given, step by step

Steps 1 to 9 are functions of `fields.BedFields`; the others are in `places` and
`capillaries`. E is the key of the eye. A noise "of a to b mm (stream s, component c)" is
`tissue.noise` of `tissue.waves(K, s, (a, b), component=c)` with the key K that is named, E
where none is. A noise for which no component is named has component 0. No noise of the
pattern is made with `component=None`, which draws the other keys of the layer model (1.1).
R_1, R_2, R_3 are the declared outline and the inner edges of beds 2 and 3, read as lines
(2.4, item 3), and o_b(p) is how far p lies outside R_b.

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
   whose deep bed begins within 0.60 mm of the fovea. Of the eyes 6001 to 6003 only the
   first is such an eye: their declared outlines reach 0.39, 0.47 and 0.41 mm and the inner
   edges of their deep beds 0.53, 0.62 and 0.66 mm in the widest direction, so rho is 1.28,
   1.37 and 1.41 mm. In eyes 6002 and 6003, as in every eye with a larger zone, the constant
   lets the pull round the fovea of the deep bed, which reaches 1.32 and 1.36 mm, act in
   one field and not in another; the rule here is the same for both, and it is one of the
   places where the port departs from the code (9.0). No field of the reference test is
   touched by the difference: all three lie at the fovea.) One rule needs more: the
   innermost vessels (3.1, step 9h) are marked only when the fovea itself lies in the built
   box. That is so for every field that saves such a vessel as long as the halo is at least
   the largest radius of R_3 + `ring_depth` (0.08 mm): 0.74 mm in the widest of the three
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
     farther from place to place; out: away from the fovea.
   - *The zone, for a deeper bed*: depth (R_1 + `zone_keep_deep` + 0.012 - r) / 0.012,
     `zone_keep_deep` = 0.015: whatever its own ragged edge does, no deeper bed comes nearer
     to the declared outline than 15 um (target D3; set after an eye in which a ragged edge
     lay 11 um inside the outline); out: away from the fovea.
   The inner edge and the zone are parts of a barrier only when the rules of the fovea
   apply.
   The barrier of bed 1 is the deepest of nerve head, sleeves and zone; that of beds 2 and 3
   the deepest of nerve head, inner edge and zone.
4. **The terminal ring** (bed 1; laid before growth, when the rules of the fovea apply). With
   U the perimeter of the polygon of the declared outline (the sum of its sides): n = max(24,
   round(U / 0.010)), with Python's `round`;
   theta_k = -pi + 2 pi (k + 0.5) / n for k = 0 to n - 1; node k stands at the radius
   R_1(theta_k) + `ring_offset` (1.5 um). The nodes within the built box widened by 0.07 mm
   are places of the bed (passing, ports). Between two neighbours k and k + 1 (the last and
   the first too) that both stand runs a fixed capillary of role 8, from node k to node k + 1,
   with the radius 0.5 x lumen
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
   - Every number of this step and of the drive (3.1, step 1) was set with every row of the
     node table drawn. With the drawn table of section 4 the superficial bed fills the room
     that the thin rows leave, and its length has to be set again (4).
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
   | a bed above in reach | - | a node of bed 1 (3.0: no place) within 0.05 mm | a node of bed 2 or 1 within 0.05 mm |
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
11. **What lies on no way goes, by a rule with a bound** (`places.dead_branches`; after step 9
    of 3.0). The graph is every piece that is not drawn, at the places of growth (before the
    waviness). The pieces of the bed of the nerve fibre layer are part of the graph and never
    go (`stays`); every other piece that is not drawn may go (`may_go`). A node of a drawn
    vessel is a junction.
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
    `meta["removed"]` holds, under the keys of 1.3: the reach; the strands taken out, their
    length in all and by bed, and the widest branch among them; the pieces of the ring among
    them; what was left standing on no way, in the built box and in what is saved (pieces,
    mm, by bed, and for what is saved the place and the width of every branch); the length
    taken out of what is saved and its share of the length not drawn there; and the result
    of the rule run again on the graph of a box that is `prune_check_shrink` = 0.3 mm smaller
    on every side (the pieces both of whose ends lie in that box): the pieces of what is
    saved that it decides otherwise. `dead_branches` itself returns the pieces that go and a
    record of its own (the strands taken out, the widest branch among them, a mask of what is
    left standing and its length); `capillaries` makes the record of the description of it,
    and calls the function a second time for the smaller box.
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
      nerve fibre layer. `EyePlan.warp(x, y)` is called with the place to which the waviness
      is added: a node as grown; a point between two nodes after bow and swing.
    - *Pieces.* A drawn piece is written as it is. Every other vessel between two nodes is
      cut into max(1, ceil(l / 0.0125)) pieces, l its length in space between its two nodes
      as grown, before the waviness (`piece`). A step of a tip (10 um in the plane) is one
      piece unless it is steep: the superficial sheet where it is lowered under a drawn
      vessel, the intermediate bed between its two levels. Every longer vessel gets points
      between its ends: a fused piece of a grown bed (up to 24 um, `reach`), a steep step, a
      vessel of the ring where the outline turns (up to about 15 um), a vessel between beds,
      a tie, the join of a radial capillary. In the 3 mm field of eye 6001 that is one vessel
      in six of the three beds in what is saved (16,489 of 101,501: 11,350 longer than 12.5
      um in the plane, 4,826 steep steps). The points lie on its straight line at the shares
      t = k / pieces from its first node, moved sideways by (bow + swing) x its length in
      the plane, then displaced by the waviness with the share interpolated between its
      ends; depth is interpolated linearly.
    - *Bow* (only vessels of bed labels 0 and 4 that name no node before or after them on a
      smooth course: joins and ties, not the pieces of a radial capillary): 0.16 x (2 h_1 -
      1) x sin(pi t), times clip((o_1 - 0.004) / 0.030, 0, 1) of the middle of the vessel, so
      that a vessel that joins the ring does not bow into the zone (this factor is read in
      every field, also in one that does not apply the rules of the fovea: it is 1 from 34 um
      outside the declared outline).
    - *Swing* (every vessel that is not drawn): `sinuous` (0.05) x (0.5 + h_3) x sin(pi t) x
      sin(2 pi ((0.7 + 0.8 h_2) t + h_4)) x min(1, the sum of the shares of the waviness of
      its two ends).
    - *Sideways* is to the left of the vessel seen from its first node to its second, and t
      runs that way. The first node is: of a piece of a grown bed, whatever its role (a
      step, a fusion, an arm step, a fixed vessel of a place), the first node with which the
      bed hands it on (3.1, step 9j); of an arteriole between beds or a tie, the end from
      which its blood comes (the terminal, or the upper place); of a venule, the end that it
      drains (the place, or the lower place); of a capillary between beds, its node in the
      upper bed; of the capillary that joins a radial capillary to a bed, the end of the
      radial capillary; of its tie to a drawn vessel, the drawn node on an arteriole and the
      end of the radial capillary on a venule. With the two ends of the grown vessels
      exchanged nearly every point between two nodes lies elsewhere, by up to 7 um in eye
      6001, where the reference test asks 1e-9 mm.
    - h_1 to h_4 are four numbers in [0, 1) of the vessel (`EyePlan.course_draws`): in the
      package hash(E, course, the 1 um cell of the middle of its straight line, k).
      `course_draws(x, y)` is called with that middle, 0.5 x (x_a + x_b) and 0.5 x (y_a +
      y_b) of the two ends as grown, before the waviness, not rounded; the package makes the
      cell of it inside the method. A radial capillary of the nerve fibre layer is a smooth
      curve through its points (3.6) and takes swing and waviness, no bow.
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

The number (r + c) x a x b x f is the **sleeve number** of a node; it is 0 on a vein. A node
*has a sleeve* when its sleeve number exceeds r + 2 um (`sleeve_least_um`). A place p lies in
a sleeve when it is nearer than the sleeve of the *nearest* node with a sleeve (looked for
within 0.2 mm): the barrier of 3.2, step 3, is (sleeve + 0.002 - d) / 0.002 with d the
distance to that node and the direction away from it (`sleeve_band`). A node that has a
sleeve lies in its own. The sleeve number of a node without a sleeve is still read: by the
free steps of a tip that leaves a place on it (5.1, item 4). The nodes *on a twig* are, for
every row of a twig other than its topmost: the node of the row and the points between on its
segment.

The rule reads the drawn table (4) and nothing of the label cut: a stem is a drawn vessel of
its lumen, its last unbranched stretch is a twig, and what it has of a sleeve follows from
these two alone, as for any other drawn vessel. That is what was measured with the drawn
table: in the prototype that section 4 takes no rule of the beds was changed. (The text
written there for version 2 words it by the label cut: a sleeve by the rule of a kept artery
on the part of a stem above 0.205 mm2 and none below. The two agree under 12 um and from 20
um; between, this rule goes by the lumen and the twig.) Measured with it on the snapshot: no
place of a bed stands on a kept artery of 20 um or more, and 73 % of the places on arteries
stand on pieces under 15 um; the targets I1 to I4 were not measured with the drawn table.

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

1. **Pieces** (`fields.drawn`). The segments of the drawn table (4) both of whose rows lie
   within the built box widened by 0.25 mm, kept segments and stems alike; every segment in
   max(1, ceil(length / 0.012)) pieces on its straight line (`tree_piece`). The nodes of the
   box are the rows that are an end of such a segment, in the order of their numbers, then
   the points between, segment after segment in the order of the rows and on a segment from
   its row towards the parent. A node has the radius and the type of the segment that it
   lies on (a row: of its own segment). In a network a node carries the `tree_node` and a
   piece the `tree_segment` of 1.3, and a piece runs from the side of the parent to the side
   of its row. (The rule of section 4 lays the rows of a stem at most 25 um apart before
   this.)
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
   crossing point rounded to 1 nm) below that probability. `artery_on_top(x, y)` is called
   with the crossing point as it is computed on the arterial segment, not rounded; the
   package rounds it inside the method.
4. **Lowering.** Near a crossing with the vein on top, every node of a vein and every node
   of an artery (of any vessel, not of the two that cross alone) within 0.020 mm + 1.5 x
   (both radii of the two segments that cross) of the crossing point changes roles: there the
   artery goes under. Elsewhere a vein goes under an artery. "X goes under Y", for a node of
   X and each of the three nodes of Y nearest to it within 0.3 mm, at the distance d in the
   plane, as far as both nodes are of the same kind of place (both near such a crossing, or
   both not; the three nearest are taken first, and the test follows):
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
crossings (eight eyes; target G4 asks 0), as in every design that carries this rule. With the
drawn table of section 4 the rules of this section hold for stems as for any thin drawn
vessel: at the top of the ganglion cell layer, arterioles in front of venules, and nothing
dives. Measured for it on the snapshot (six eyes): 10 +- 3 crossings of an arterial and a
venous drawn piece per 3 mm field where every row drawn gives 72 +- 10; pairs whose lumens
overlap in depth: 0 in five eyes and 1 in one, under both rules alike; no drawn length of the
ring 0.5 to 1.4 mm below the superficial slab in any of 18 networks.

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
    nodes: pd.DataFrame         # the nodes of the superficial bed (3.0: no places), in the order of
                                # creation: node (its number in the graph of the field), x, y, depth,
                                # lean (3.1, step 9j)
    pieces: pd.DataFrame        # the pieces of the superficial bed: a, b (node numbers), name
    feeding: pd.DataFrame       # nodes of drawn vessels that may feed the bed where no superficial bed is:
                                # node, x, y, pathway: of every arterial pathway of the box the first six
                                # rows of its twig that are nodes of the box (3.4, rule 1), from its terminal,
                                # pathway after pathway in the order of the terminals
    draining: pd.DataFrame      # nodes of drawn vessels that may drain it there: node, x, y: the rows of the
                                # venous twigs that items 1 to 3 of 5.1 leave, in a sleeve or not, in the
                                # order of the rows
    lumen: float                # mm, of a capillary of the eye
    params: dict[str, Any]      # bed_params.PARAMS in force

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
                                # first ("own" or "node": the end from which the tie runs, 3.2, step 13),
                                # radius, role (10, 11, 2 or 3), pathway (-1 or a name), name (uint64)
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
   Catmull-Rom curve with tension 0.5 through the four points; where one of the two is -1,
   the point mirrored at the near end of the piece stands for it), cuts them like every
   vessel (3.2, step 13), and names their strands (1.3).
6. Its pieces are part of the graph of the removal of dead branches and never go by it; a
   blind end of the bed goes at step 14 of 3.2.

**The rule that is carried** (`nerve_fibre.radial_capillaries`; from units, with two numbers
changed in the third round). Long capillaries along the fibres, one level each, tied at their
two ends.

1. *Candidates*: the points of a process of 520 per mm2 that is fixed in the tissue, each with
   a mark in [0, 1). In the package: tiles of 0.25 mm at absolute coordinates; the number of
   points of the tile (i, j) is the Poisson quantile (mean 32.5) of hash(E, nfl_points, i, j,
   0), and its point k has the place 0.25 x (i + hash(E, nfl_points, i, j, k + 1, 1), j +
   hash(..., k + 1, 2)), the mark hash(..., k + 1, 3) and the name (i, j, k). The candidates
   of a field are those that lie in the padded box (x0 <= x < x1, y0 <= y < y1), in the order
   of their names; none is made beyond it.
2. *How many.* With N the thickness of the nerve fibre layer at the candidate in um:
   per_mm = 1000 / max(30, 46 - 0.065 N) x smoothstep((N - 17.9) / 20.1) x *density* x
   *density_bed_0* x `rpc_more` (0.75): capillaries per mm across the fibres (a spacing of 46
   um falling to 30 um in a thick layer, Yu 2015; none below 17.9 um, the full number from 38
   um, Jia 2017). A candidate stays when per_mm > 1.5 and it lies farther than 0.55 disc radii
   from the centre of the disc.
3. *No two side by side.* The fibre direction of this rule: with v the vector from the centre
   of the disc to the place, d its length in mm, e = v / d, phi the angle of v from the
   direction of the fovea, and t the unit vector across e on the side of the direction of
   the fovea, g = e + (d x 15 degrees per mm, in radians) x sin^2(phi) x t where d > 1.7 mm
   and |phi| > 43.8 degrees, and g = e elsewhere; the direction is -g / |g|: it points
   towards the disc. (This is not `Layers.fibre_axis`, which the text of version 2 reads.) A
   candidate goes when another with a lower mark lies inside its ellipse, 0.2475 mm along the
   fibres and 0.567 / per_mm mm across (semi-axes); one pass.
4. *One capillary per candidate that stays*: its length is 0.25 + 0.45 h_1 mm
   (`rpc_length_range`), its level in the layer 0.25 + 0.65 h_2 of its thickness
   (`rpc_depth`), its radius 0.5 x lumen x clip(exp(0.10 x z), 0.62, 1.45) with z the normal
   quantile of h_3 held within 1e-4 of 0 and 1; h_1 to h_3 are hash(E, nfl_capillary, i, j,
   k, 1 to 3) of its name. Names (the prototype has none; the format needs them for
   `strand`): the piece m of the capillary, counted from 0 at its end away from the disc, has
   the name `hash_u64(E, nfl_capillary, i, j, k, 10 + m)`; the join or tie at its end e (0:
   away from the disc; 1: towards it) the name `hash_u64(E, nfl_capillary, i, j, k, 4 + e)`.
5. *Tracing.* From the candidate both ways along the fibre direction, s = +1 (towards the
   disc) and s = -1, in steps of 0.012 mm: with u the fibre direction at the place p where
   the march stands and l the unit vector to the left of u (u turned by +90 degrees, the
   same side on both ways), the next place is p + s x 0.012 x u + 1.6 um x w(p) x l, w a noise
   of 0.12 to 0.5 mm (stream `nfl_wave`, component 0); the march goes on from that place. A
   side ends before the first step k (counted from 1) for which k x 0.012 mm exceeds half
   the length, or whose place lies where the layer has 17.9 um or less, or within 0.5 disc
   radii of the centre of the disc, or within the radius + 4 um of the nearest node of a
   drawn vessel of 30 um and more (looked for within 0.12 mm; whatever its depth). The
   points of a capillary run from its end away from the disc (end 0) through the candidate
   to its end towards the disc (end 1). A capillary of fewer than 8 points is none.
6. *Its two ends.* An end joins the superficial bed when nodes of that bed (3.0: no places)
   lie within `rpc_join` = 0.09 mm of it; they are put in the order of their distance, then
   of x, then of y. If both ends have such nodes, one end takes its node of the largest lean
   and the other its node of the least: end 0 the largest when max(lean_0) - min(lean_1) >=
   max(lean_1) - min(lean_0), end 1 otherwise. If one end has such nodes and the other none,
   the first takes its nearest. An end without such nodes is tied to a drawn vessel (on the
   nerve head, where no superficial bed is). Which of the two ends is the feeding one is
   decided for the capillary whether or not an end is joined: end 0 when (distance of end 0
   to the nearest feeding node of the request) + (distance of end 1 to the nearest draining
   node) is at most the same sum with the ends exchanged, end 1 otherwise. An end that is
   not joined is tied as what that makes it: the feeding end to that feeding node, if it
   lies within `rpc_reach` = 0.30 mm, by an arteriole (role 2, bed 0, radius 0.5 x lumen x
   `a1`, the pathway of that node's twig; it runs from the drawn node); the other to its
   nearest draining node within 0.30 mm by a venule (role 3, bed 0, 0.5 x lumen x `v1`, no
   pathway: -1; it runs from the end of the capillary). A capillary one of whose ends is
   neither joined nor tied is none.
7. *Depth*: max(10 um, level x thickness of the layer at the node). The join of an end to the
   superficial bed is a capillary of role 10 with the lumen of its capillary; it runs from
   the end of the radial capillary.

`reach` of this rule: 0.35 mm of half a capillary, 0.09 mm of a join and 0.25 mm of the
ellipse, 0.69 mm in all by its rules. Measured: 0.85 mm (six pieces in one eye with a halo of
0.8 mm; none with 0.9 mm), because a capillary stands only if both its ends are joined, and
what they join hangs on the growth of the superficial bed. So requirement 2 above is kept by
this rule in test and not by its text. Measured: 21.1 +- 6.1 mm/mm2 at 2 mm nasal (21.0
asked); the same in two fields in all 64 comparisons. Known faults: its capillaries are long
parallel lines that stripe a superficial slab; 142 +- 56 times per 3 mm field one of its
lumens passes through another lumen, 112 of them through drawn vessels (it ends before the
wall of vessels of 30 um and more only); on the nerve head it has been built by nobody in
this pattern. In eye 6001 of the snapshot it holds about four times the length that the rule
of version 2 asks, and about half of what a rendered superficial slab still has of closed
loops over a real one is its (from the comparison of section 4: one eye, a probe).

**The text of version 2** (to be built and judged; where it names a section, a risk or a
question, it is one of version 2: its "3.1, step 2" is the hard core of the honeycomb, which
is gone, and its places and ties on the nerve head are those of the lattice of places, which
is gone too. Its role numbers are version 2's: 11 is the radial capillary, role 10 here, and
12 the capillary between beds, role 11 here. The bed that follows this text has to say what
takes their place.)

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

## 4. What the network draws of the node table

**State.** Decided for now, as an interim rule with declared misses. Version 2 drew every row
of the node table and marked the segments below 0.205 mm2 of flow as pathway vessels; the
pattern of this version was measured with every row drawn. Two designs that draw less were
then built on the snapshot of the bed generator and compared, by one independent measurer, on
six eyes (two of them unused by the builders), with pictures through an instrument model that
is not part of this specification. The rule below is the drawn table of the design that the
comparison chose. Everything "measured" in this section without a name is that comparison:
eyes 6001 to 6004, 6103 and 6104, 3 mm fields at the fovea, the prototype
`macula/dissolve/proto` on the snapshot. The real pictures beside which rendered ones are
held are the training folder of ROSE-1 (30 scans of one device, numbers only: Ma et al. 2021,
doi:10.5281/zenodo.12775880; no image or label of it is in this document or in anything it
asks to be built) and 36 healthy eyes of a second device (OCTAGON); neither is a test part,
and no test part was opened. **None of it has run on the refined prototype or in
the package**; work package M moves the rule there, and what has to be set again with it is
listed at the end of the section. The four numbers of the rule (the two lumens of the cut,
its two radii, 1.2 mm2 per mm, the tip share of 0.5) are **start values**, set by the builder
of the design on one acquisition of four eyes or fewer and not varied by the comparison.

The rule takes the node table as it comes. It does not assume that the growth engine will
give other or fewer vessels near the macula: a study of the engine was checked
independently, the engine does not change, and the eyes that a field is built on are the eyes
of the package as they are.

**The interface is the plan of an eye** (`wiring.EyePlan`, 1.1). A rule of this section
replaces exactly one thing, the table that the pattern reads in the place of the node table,
and neither design that was compared could use a narrower hook that hands every drawn piece
through a function and takes as many back. Everything after the plan (`fields`, `beds`,
`places`, `capillaries`, the generator of the nerve fibre bed) reads of the trees of an eye
what the plan holds and nothing else:

1. **The drawn table** (`plan.table`): the vessels that are drawn in every field, one row per
   node: `x`, `y`, `parent` (a row of the drawn table; -1 for a root), `radius` (of the segment
   from the parent to the row), `vtype`, `site` (the tissue site of the row, -1 for none),
   `node` (the row of the node table at whose place the row stands; -1 for a row that a rule
   made elsewhere), `segment` (the row of the node table on whose segment the row lies; for a
   row that is a row of the node table, that row), `role` (0 or 1: the role of the pieces of
   its segment in the format, 1.3), `along` (mm from the foot of its stem, 0 for a kept row),
   `children` (their number), `twig` (the terminal on whose twig the row lies, -1), `flow`
   (mm3/s in its segment, by item 3 of "What the plan makes of the drawn table" below). A
   rule may leave rows of the node
   table out, and may add rows on segments of the node table with a radius of its own, never
   wider than the row whose segment they lie on; it moves nothing and adds no course that
   the node table does not have.
2. **The pathways** (`plan.pathways`): one per terminal of the drawn table, in the order of
   the rows of the terminals, with its vessel type, its kind (the beds that it feeds or
   drains, as letters of S, I, D), whether the kind was widened by a rule, its flow, its
   name, and the point where its collecting venule begins (the terminal itself where the
   kind holds no D; a field that makes such a pathway drain the deep bed, 5.1, begins its
   collecting venule there).
3. **Three draws of the tissue** that are not the pattern's own: which vessel is on top at a
   crossing (3.4), the waviness (3.2, step 13) and the four numbers of a course.

`DrawnRule = Callable[[pd.DataFrame, Layers, dict[str, Any]], pd.DataFrame]`: a rule is given
the node table (all its columns and its `attrs`), the layer model of the eye and the
parameters in force, and returns the columns `x`, `y`, `parent`, `radius`, `vtype`, `site`,
`node`, `segment`, `role`, `along` and `flow` (in the unit of the node table: mm2 of tissue),
with its record for the description in `attrs["drawn"]` (1.3). `eye_plan` adds `children` and
`twig` and puts the flow of the plan (mm3/s) in the place of the rule's. `eye_plan(...,
drawn_rule=None)` takes `wiring.drawn_table` when the parameter `stems` is 1 (the default
once work package M is merged) and `wiring.every_row` when it is 0.

What a rule behind the interface has to keep: it is a function of the eye (the node table,
the layer model, the parameters), and no field enters it; every choice is a hash of
whole-number names; the rows stand in an order that is the eye's, every row after its parent;
the flow that it gives a row is never above the flow of the row of the node table on whose
segment the row lies, nor above that of its parent. The flows of the plan then add up at
every fork of the drawn table, and to the blood flow of the eye at the arterial roots, by the
way the plan makes them (item 3 of "What the plan makes of the drawn table"). In a solve of
flow the kept segments are the trees and carry this flow; the stems are solved with the beds
(5.4).

**Decision.**

1. **The drawn table.** Once per eye, from the node table and the two calibre traits alone, a
   second table is made (`wiring.drawn_table`, called by `eye_plan` before any field is laid;
   one second per eye): the drawn table. Everything the network knows of the trees it reads
   from that table. The node table is read and not changed; no row of it is moved.
2. **Kept segments** (role 0). A segment is kept when its flow is at least the cut at its
   place and its parent is kept (roots are kept). The cut is the flow of a lumen of
   `keep_um`(r) in an eye of average calibre, r being the distance of the node of the segment
   from the fovea: 15 um for r <= 0.8 mm, 23.5 um for r >= 1.2 mm and linear between (`keep_um`
   = (15, 23.5), `keep_radii` = (0.8, 1.2) mm): 0.205 mm2 of tissue inside (the `twig_cut` of
   version 2), 0.485 mm2 outside (the anchor `twig` of `geometry.GEOMETRY_PARAMS`, the
   thinnest twig that a fundus photograph shows). The cut is on flow, as version 2's was, so
   that it means the same vessels in an eye of thin and of wide calibres; the rule computes
   it as the lumen over the calibre traits against `keep_um` (step 1 below), which is the
   same thing: in the eyes looked at a row has 23.5 um or more of it exactly from 0.485 mm2,
   and 15 um exactly from 0.205 mm2. A kept segment keeps course, lumen, type and flow of the
   node table.
   - *Why 0.485 mm2 outside*: it is the highest cut that leaves every fundus drawing of an
     eye as it is. Measured: all 25,628 to 26,149 such rows of an eye are in the drawn table
     bit for bit, every one inside a field is in the network over its whole length, and a
     drawing at 5.2 um per pixel differs in no pixel. A lower cut outside keeps the long
     straight rows of 15 to 23.5 um, which are what pictures do not show (with every row
     drawn 31.3 drawn pieces under 20 um cross the 1.2 mm circle, where a real picture shows
     13.7 to 15.5 vessels that stand out in all).
   - *Why 0.205 mm2 inside 0.8 mm*: real pictures show 5.3 +- 2.3 and 10.1 +- 2.8 vessels that
     stand out on the circles of 0.6 and 0.8 mm (the first device; the second 4.5 and 8.9);
     the node tables hold 3.7 and 9.8 rows of 15 um and more there and 1.3 and 4.2 of 20 um
     and more; with this cut the rendered networks show 5.4 and 13.1 on one device and 4.3
     and 13.2 on the other. With only the rows of 0.485 mm2 and more drawn, the bright lines
     of the inner circles are too few (eye 6001, a probe). The cost: the rows kept inside
     are straight, and the 0.8 mm circle has 3.3 straight vessels to the fovea where real
     pictures have 1.7. The two radii are the builder's, set on four eyes.
3. **Stems** (role 1). A segment below the cut whose parent is kept begins a stem at the node
   of its parent, with the flow F0 that the segment has in the node table.
   - It follows the course of the node table.
   - Along it the blood left falls by `stem_give` = 1.2 mm2 of tissue per mm, and is never
     more than the flow of the node table's row there.
   - Its lumen at a point is the eye's own law of lumen against flow at the blood left there
     (step 4 below). It is never wider than the row of the node table it lies on, nor than
     the piece it hangs on. (The second is a clamp in the code, to the row on which a row of
     a stem hangs where that row has a parent. The first is none: it holds through the law,
     because in a node table of the engine the lumen is a function of flow and type, and
     test 69 holds it; 9.0, entry 14.)
   - At a fork of the node table the blood left, and the amount at which the stem is to end,
     are shared among the children as the node table shares its flow; each child goes on as
     a branch of the stem.
   - It ends where the blood left is `stem_tip_share` = 0.5 of its share of F0, inside a
     segment if need be, or at a terminal of the node table; a branch shorter than 8 um is
     not drawn.
   Measured: 3,121 to 3,253 stems per eye; from foot to farthest tip 71 um in the median,
   nine in ten under 156 to 159 um, the longest 202 um; 300 to 309 mm of stem per eye where
   2,091 to 2,124 mm of rows are no longer drawn (three eyes); 4.8 to 7.6 arterial and 6.1 to
   7.1 venous stems per mm2 of the ring of 0.5 to 1.4 mm where they leave a kept vessel;
   lumens from 7 to 23 um; 1.1 mm/mm2 of stem in a 3 mm field, a quarter of it at 18 um and
   more. Source of 1.2 and 0.5: the builder's trials on one or two eyes (0.6 and 2.4 mm2 per
   mm; tip shares 0.2 and 0.7), unverified and not repeated.
4. **What is not drawn.** The rows of the node table beyond the end of a stem are no part of
   the network; their tissue is supplied through the beds. No row is replaced by a vessel
   that the node table does not have.
5. **Labels.** The label cut stays at 0.205 mm2 (`label_um` = 15 um in an eye of average
   calibre). A kept segment, and a piece of a stem whose blood left is 0.205 mm2 or more, is
   an arteriole or venule in the labels of large vessels, crossings and bifurcations that an
   instrument model makes; the thinner part of a stem is not. A reader of a network applies
   the cut to the pieces of the roles 0 and 1 by their lumen: a piece is labelled when 2000 x
   radius / *caliber* (a vein's also / *vein_to_artery*; the traits of `meta["anat"]["eye"]`)
   is `label_um` or more, which by the law of step 4 is the same. No rule of the network
   reads the label cut.
6. **Held by tests** (8.3, tests 67 to 72): every segment of 0.485 mm2 and more of the node
   table that lies inside field and margin is in the network over its whole length with
   place, lumen and type; no piece of a stem is of 23.5 um of average lumen or more, and none
   is wider than its row; no drawn piece crosses a drawn piece of its kind; two fields of an
   eye hold the same pieces (3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137,
   -0.291), 3 mm in 6 mm), and so do fresh processes with other hash seeds. All measured at
   0, the first on six eyes, the fields on eyes 6001, 6103 and 6101.

**The rule, step by step** (`wiring.drawn_table`; from the code of the design's prototype,
`dissolve.py`).

1. *The average lumen* of a row with a parent: 2000 x radius / *caliber* in um, a vein's
   also / *vein_to_artery*; the two traits are those of `nodes.attrs["anat"]["eye"]`, and
   their product for the type of a row is its *calibre factor*.
2. *The cut at a place*: `keep_um`(r) = k_0 + (k_1 - k_0) x clip((r - r_0) / (r_1 - r_0), 0,
   1), r the distance of the node of the row from the fovea.
3. *Kept rows.* A root is kept. A row with a parent is kept when its average lumen is at
   least the cut at its place and its parent is kept; the rows are gone through from the
   roots outward.
4. *The law of lumen against flow of the eye*, one per vessel type, from the rows of that
   type that have a parent and a finite radius: for every value of flow that occurs among
   them the largest average lumen of its rows, then made never to fall with flow (the
   running largest from the least flow up). Between two such values the law is linear in
   the flow; below the least of them, f_0, it is the lumen at f_0 x (q / f_0)^(1/3); and it
   is never below the capillary lumen of the eye (the trait *lumen*, 2.3) over the calibre
   factor of the type. (Down to the thinnest row of the table, which carries the engine's
   least flow of 0.07 mm2 and has 8.6 um in an eye of average calibre, this is the engine's
   `geometry.diameter_um`; below, the engine's power of 0.52 thins faster than the cube
   root. The form here is the one that was measured; the blood of a stem never falls below
   0.035 mm2.)
5. *Stems.* For every row that is not kept and whose parent is kept, in the order of the
   rows, a stem begins: carried = the flow of the row, last = `stem_tip_share` x that flow,
   run = 0, hanging on the row of its parent. A branch of a stem is walked row by row of the
   node table, the first child first and its whole branch before the next child:
   - carried = min(carried, the flow of the row); with l the length in the plane of the
     segment from the parent P of the row to its node Q: if carried <= last or l is 0, the
     branch is not drawn;
   - share = min(1, (carried - last) / (`stem_give` x l)) is the part of the segment that
     the stem runs; if share < 1 and share x l < `stem_least` = 8 um, the branch is not
     drawn;
   - the part is cut into n = max(1, ceil(share x l / `stem_piece`)) pieces (`stem_piece` =
     0.025 mm). For i = 1 to n, with t = share x i / n: a row at P + t (Q - P) with the flow
     carried - `stem_give` x l x t (the blood left), the radius 0.0005 x law(blood left) x the
     calibre factor of the row (mm), the vessel type of the row, `role` 1, `segment` the row
     of the node table, `along` = run + t l, hanging on the row before it; the last of them,
     when share is 1, stands at the node of the row and has its `site` and `node`, every
     other has -1 for both;
   - if share < 1 the branch ends inside the segment. Otherwise, with left = carried -
     `stem_give` x l and the children of the row in the node table: if there is none, or
     their flows sum to 0, the branch ends there; else every child goes on with carried =
     left x its share of that sum, last = last x the same share, and run + l.
   Last, in the order of the rows of the drawn table: a row of a stem that hangs on a row
   with a parent is not wider than that row (the smaller of the two radii).
6. *The rows of the drawn table*: the kept rows in the order of the node table, then the
   stems in the order of the rows with which they begin, each in the order of its walk. A
   kept row has `role` 0, `along` 0, `node` and `segment` its row of the node table, and
   place, radius, type, site and flow of that row.
7. *With `stems` = 0* (`wiring.every_row`) the drawn table is the node table as it is: every
   row kept, nothing left out, moved or widened. This is the rule under which the pattern
   was measured and its reference networks were built (8.1).

**What the plan makes of the drawn table** (`wiring.eye_plan`; from units, as both prototypes
have it; it reads the drawn table where they read the node table).

1. *Terminals and twigs*: a terminal is a row with a parent and no child; its twig is the
   terminal and, upward row by row, every row that has one child and is no root, up to the
   first row that has two children or more or is a root, which is not part of it. The
   topmost row of a twig is the last of these: the row just below the fork. (With stems a
   twig is the last unbranched stretch of a stem, and can run on into kept rows where a kept
   vessel ends in one stem.)
2. *No cut by flow in the pattern.* The pattern knows three thresholds, all on the lumen of a
   drawn vessel and none on flow: the sleeve of an artery (none up to 12 um, whole from 20
   um; on a twig none up to 15 um: 3.3); a twig under `twig_ports_under_um` = 15 um takes
   capillaries anywhere along its last 0.3 mm (5.1); a vein of `vein_strip_from_um` = 15 um
   and more can take capillaries directly (5.1).
3. *The flow of a pathway.* What leaves an arterial tree at a row, or enters a venous one, is
   its flow of the drawn table (as the rule gave it) less that of its children, not below 0.
   Every row hands this to the terminal that is nearest to it downstream along the tree, by
   the length of the way in the plane (rows are gone through from the deepest level upward,
   within a level in the order of the rows, and a row takes the terminal of the first child
   that makes its way strictly shorter). The flow of a pathway is what was handed to its
   terminal; the flow of a row is the sum over the terminals beyond it; both times
   *blood_flow* over the sum at the arterial roots.
4. *Kinds.* One number u in [0, 1) per pathway: hash(E, pathway_kind, the name of its
   terminal) (1.3: vessel type and tissue site, or vessel type and the 1 um cell of the node
   of the segment on which the terminal lies). An arterial pathway is "I" (it feeds the
   intermediate bed straight) when u < 0.21 and "SI" otherwise (An 2020: 31 of 150; Cabral
   2022: 22 %). A venous pathway takes its kind by the shares S 0.33, SI 0.25, SID 0.155, ID
   0.18, I 0.05, D 0.025, SD 0.01, in this order along u (between An 2020 and Cabral 2022).
   Then the deep bed gets a venule everywhere: every venous pathway whose kind holds D covers
   the disc of `deep_cover` = 0.45 mm about its terminal; the others are gone through in the
   order of the rows of their terminals, and one whose terminal is covered by none gets D
   added to its kind (`widened`) and covers from then on.
5. *Where a collecting venule begins.* For a venous pathway whose kind holds D: the point
   0.7 x 0.26 x (0.25 + 0.75 h_1) mm from its terminal in the direction 2 pi h_2 (h_1, h_2:
   hash(E, collecting_begin, the name of its terminal, 1 and 2)). Then, twelve times, all at
   once on the places that the round began with: every two such points nearer than
   `collecting_apart` = 0.40 mm move apart along their line by 0.25 x (0.40 - their distance)
   each (two points at exactly one place have no line and do not move each other), and
   every point is pulled back to within `collecting_from_terminal` = 0.26 mm of its
   terminal. Last, a point that lies where the deep bed is not goes back to its terminal:
   where the inner retina has less than *t_crit* + 45 um within 1.5 mm of the fovea, and
   within 1.05 disc radii of the centre of the disc. This is done once for the eye. For
   every other pathway the point is its terminal.
6. *The three draws*, in the package: `artery_on_top` by hash(E, crossing, ...) (3.4);
   `warp` by two noises of the streams `warp_x`, `warp_y`; `course_draws` by hash(E, course,
   ...) (3.2, step 13).

What the prototypes have in the place of the hashes of items 4 to 6, and what the reference
test therefore feeds in (8.1): one number per tissue site from a generator seeded by the eye
for the kinds and for h_1, h_2 (a terminal without a site reads the number of its row modulo
the number of sites); a sine of the place for the crossing and for the four numbers of a
course; a generator seeded by the eye for the waviness.

**A requirement that the prototype breaks: the key of a stem's tip.** The kind of a pathway,
and every other choice that belongs to its terminal, is keyed by the name of the terminal
(1.3), never by a row number. The tip of a stem that ends inside a segment has no tissue
site, and the prototype then keys its kind by the number of its row in the drawn table, so
that the kind hangs on the order in which the stems were written. In the package such a
terminal is named by the segment of the node table on which it lies, through the 1 um cell of
the node of that segment's row. Test 73 holds it.

**Why, in numbers** (six eyes, snapshot; every row drawn -> this rule; real pictures beside,
two devices): share of a superficial slab inside closed loops at the cut that leaves 15
mm/mm2 of line 0.295 -> 0.196 (0.089 +- 0.035) and 0.298 -> 0.219 (0.158 +- 0.045); share of
the line in links 0.429 -> 0.332 (0.312) and 0.437 -> 0.335 (0.311); largest piece 0.170 ->
0.102 (0.110) and 0.199 -> 0.106 (0.096); alignment between strands -0.17 -> +0.04 (+0.19) and
-0.17 -> -0.06 (+0.09); straight vessels to the fovea on the circles of 1.0 and 1.2 mm 9.8 and
11.7 -> 6.2 and 7.7 (2.7 +- 1.9 and 4.0 +- 2.0); drawn length of the slab in the ring 7.5 ->
3.5 mm/mm2. These are rows of pictures, made through an instrument model at its start values;
the order of the three networks compared in the first, the second and the fourth of them was
the same under three settings of that model.

**What the rule does not do, declared.**

- *The labels of large vessels.* 2.79 +- 0.12 mm/mm2 (every row drawn: 4.04; graders: 4.4 on
  ROSE-O for vessels drawn 3 pixels or wider; 2.8 in the published statistics of the labels
  of OCTA-500, a set that is a test part, was not opened and on which nothing is set) and 6.5
  +- 3.2 artery-vein crossings (1 to 9; every row drawn: 20.0 +- 5.9; graders 17.2 +- 8.4 on
  ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880). Version
  2's sentence "at 15 um three of the four numbers are met" goes: the rows of 15 to 23.5 um
  that carry the crossings are the long straight vessels that pictures do not show, and no
  cut by calibre on these trees has both. The labels of a network are exact for its picture;
  what is short is the eye.
- *The bright end.* The line at half of white is 5.5 mm/mm2 where a real picture of one
  device has 7.6 +- 1.3 (the other: 5.7 against 6.5), at the instrument model's start values.
- *The trunks.* Straight vessels to the fovea at about twice the real number on the outer
  circles, and 14.2 kept pieces of 20 um and more across the 1.2 mm circle where a real
  picture shows 13.7 to 15.5 vessels that stand out in all: the node table's, kept by any
  rule that keeps the fundus picture. On the 0.8 mm circle the surplus (3.3 against 1.7) is
  the rule's own: the rows of 15 to 23.5 um that it keeps inside 1.2 mm.
- *The number of pathways* (target E6): 6.1 and 6.0 per mm2 where 9 to 11.6 and 10 to 11 are
  published and 7 to 13 tolerated: a stem stands for a small tree of twigs of the node table.
- *Flow.* With the bed parameters of the design's builder the speed in the deep bed over
  that in the two above (F6) is 1.14 +- 0.14, out of tolerance in every eye, and the solve
  needs 17.5 +- 11.3 mmHg more than the tree has; with the generator's own parameters F6 is
  1.04 and 1.16 in two eyes. Why the deep bed then runs as fast as the two above it is not
  known.
- *The end of a stem* is blunt where half of its blood goes down (by eye, an AI model's; a
  thin tail made the rows worse in the builder's trial, unverified).

What is still missing, a few long, crooked side branches of 15 to 25 um and fewer, less
straight trunks, no rule of the network gave. It would be the growth engine's to give, and
the engine does not change.

**Why not the two other things.**

- *Every row drawn, with a label cut (version 2)*: the numbers above.
- *Side branches of the network's own on a lattice* (the other design compared): measured on
  the same six eyes. It takes as many straight vessels off the outer circles (5.2 and 6.9)
  and meets what the rule above misses in labels and anatomy (bifurcations 83 where 80.5 are
  marked, pathways 9.8 and 10.3 per mm2, crossings 10.5, pressure needed 5.9 mmHg above what
  the tree has). But the bright lines stay as linked as with every row drawn (0.413; largest
  piece 0.226; alignment -0.21), the closed share falls by a quarter of its excess only
  (0.241), the kept vessels of the macula carry 1.4 times the blood of the node table with
  its lumens, the slab holds more capillary than with every row drawn in five eyes of six,
  the ends of its branches keep 0.5 to 0.67 of a perfect lattice, two fields of one eye
  differed in four pieces of a margin, and its plan reaches one to two millimetres. It is
  the candidate to take up again if a fitted instrument model draws vessels of 10 to 18 um
  as dim as the bed.

**What has to be set again with the drawn table** (requirements; their numbers are open, and
nothing here was measured on the refined prototype).

- *The length of the superficial bed.* The bed fills the room that the thin rows leave. With
  the generator's own parameters the superficial slab of the ring holds 41.4 and 30.1 mm/mm2
  of capillary in eyes 6001 and 6103 where every row drawn gives 39.6 and 28.3. The design
  lowers the drive of the superficial bed (3.1, step 1) from 1.30 to 1.04 and then holds 37.8
  and 28.1 (31.9 +- 3.4 against 32.7 +- 3.8 over six eyes, lower in every one); in a seventh
  eye, 6101, 30.1 against 28.4: one number set on a few eyes does not hold the length in
  every eye. The drive is the refined generator's to set, on its own eyes; what holds it are
  the targets A1 and B1 and the rule of the study that the slab holds no more capillary than
  with every row drawn. Until it is set, `drive` keeps 1.30.
- *The entries of a stem to the deeper beds.* A stem stands for a small tree of twigs of the
  node table (its foot carries up to 0.485 mm2 where a twig of 15 um carries 0.205), and the
  number of vessels by which its blood enters the two deeper beds has to go with that blood.
  With the generator's own entries (5.1: one landing per 600 pL/s up to two; three, two and
  two short vessels at a hub, at the beginning of a venule and at a landing) the solve needs
  35.4 and 18.0 mmHg more than the tree has in eyes 6001 and 6103 (every row drawn: 17.9 and
  6.4). The design's entries (one landing per 80 pL/s up to six; six, five and three short
  vessels) bring that to 20.3 and 4.7, put 1,157 and 854 arterial pieces of a field into
  loops among the short arterioles where the generator's own leave 290 and 297, and slow the
  capillaries near the fovea (1.12 and 0.82 mm/s where the generator's own give 1.55 and
  1.16). The need is carried; the numbers are not, and `landings`, `flow_per_landing` and the
  arms of 5.1 keep the generator's values. To be set on the refined generator with F3, F6,
  F7 and the pieces in loops among the short arterioles as what is watched.
- *The places.* With the drawn table the beds hang on drawn arteries at 10.8 +- 1.4 places per
  mm2 (every row drawn: 36.3), 73 % of them on pieces under 15 um and none on a kept artery
  of 20 um or more; on drawn veins at 14.4 +- 2.4 (32.9); no length of the beds is left
  without a pressure in any of six eyes; 4 to 8 terminals per 3 mm field find no vessel of a
  bed within reach (every row drawn: 0 to 8).
- *One pathway per tip, or one per stem.* What was built and measured has one pathway per
  terminal of the drawn table, so a stem with three tips is three pathways, each with a kind
  of its own; this text carries that. The text that the comparison wrote for version 2
  names a stem with its branches as one pathway, named by the segment with which it begins,
  with its tip at the end of its main course. Nothing was built so (10).

**What is known of the rule that draws every row** (`stems` = 0), none of it by the second
measurement of the pattern: 90.5 % of the places at which the beds are fed lie on arteries
under 15 um (the count of the builders of the first version, unverified); and from the
comparison above, on the snapshot: a rendered superficial slab has three times the real
number of straight vessels to the fovea on the outer circles and a bright line set that
hangs together too much (links 0.43 against 0.31), while its labels are the ones that fit
the graders' counts (20.0 crossings, 4.04 mm/mm2). Under all three rules compared 18.8 to
21.5 drawn vessels of 20 um and more enter a 3 mm field, where one reading of two abstracts
gives 14 to 18: the trunks are the node table's.

**What version 2 decided** (replaced by the decision above; kept for its table of cuts, in
which "kept vessel" and "pathway vessel" are its words for a segment at or above and below its
cut, its "tip" is a terminal, and its references, to sections, risks and questions, are to
version 2's own).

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

### 5.1 Where a pathway meets the beds (from the prototype; `places`)

The pathways of a field are those of the plan whose terminal lies in the built box, in the
order of the rows of their terminals. Of the twig of each, the rows that are nodes of the box
(3.4, rule 1) are known with their distance along the twig from the terminal. A pathway whose
terminal lies within 1.02 disc radii of the centre of the disc is *on the nerve head* and has
the kind "S" in this field, whatever the plan drew; every other is *off the nerve head*. The
terminals, the twigs and the rows are those of the drawn table (4): with stems the places
below stand on the nodes of stems, and on kept rows where a twig runs on into them. E is the
key of the eye; "the cell" of a place is its 1 um cell; a place "in a sleeve" is as in 3.3.
"point(s)" of a pathway is the point 14 um from its terminal in the direction 2 pi hash(E,
place, cell of the terminal, 30 + s). The three functions are given the plan, the drawn
vessels of the box and the fields of the box (`fields.Drawn`, `fields.BedFields`), and each
returns the places of its bed with, for every pathway of the field, where its places stand
among them (`PathwayPlaces`, 1.1).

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
   fall_1^2 x g_1, 1)) mm, read at the terminal (`points`: 240 per mm2; fall_1 and g_1 of 2.2,
   `Layers.fall(1)` and `Layers.filled(1)`): 52 um on the plateau. From the terminal upward a
   row stays when it lies at least gap, in a straight line, from the last row that stayed;
   the first row of the list always stays.
4. *Places.* Every row that is left and is not in a sleeve is a place on its drawn node: the
   draining ones in the order of the rows, then the feeding ones. Each sends two tips. With
   beta the direction of the vessel at the node towards its root (the direction of the sum
   of the unit vectors of all drawn pieces that end at the node, each from the side of its
   row to the side of the parent: two of them inside a vessel, three at a fork, one at a
   terminal), tip k (0 or 1) leaves at beta + 180 + s (25 + 30 u) degrees at a terminal and
   at beta + s (75 + 30 u) degrees elsewhere, u = hash(E, place, cell, 20 + k), s = +1 when (k
   is even) = (hash(E, place, cell, 19) < 0.5) and -1 otherwise: to the two sides of a twig,
   and forward at its end. Its free steps are ceil((the sleeve number of the node + 0.012) /
   0.010) + 2, with the sleeve number of 3.3, which at a place is at most r + 2 um and is
   read all the same (0 on a vein): 4 steps, and 5 where the number passes 8 um.
5. *Veins that take capillaries directly.* A node of a drawn vein (a row or a point between)
   of `vein_strip_from_um` = 15 um and more whose lower wall lies less than 5 um above the
   sheet (`bed_depth(1)` - depth - radius < 5 um) and is not in a sleeve is a draining place
   with one tip (tip 0 of item 4) when hash(E, place, cell, 15) < 0.12 x sqrt(fall_1^2 x g_1)
   (`spare_drains`); in the order of the numbers of the nodes.
6. *Thin twigs take capillaries anywhere.* For a pathway whose kind holds S and whose twig has
   two rows or more among the nodes of the box: every node on its twig (3.3) within 0.3 mm of
   the terminal in a straight line, with a lumen under `twig_ports_under_um` = 15 um, not in a
   sleeve and not yet a place, is a place without a tip, feeding on an arterial and draining
   on a venous twig: a tip that arrives fuses. Pathway by pathway in the order of their
   terminals, the nodes of each in the order of their numbers.
7. *Twigs at the ring* (when the rules of the fovea apply): every node on the twig of a
   pathway of the field, of whatever kind, that lies less than 39 um outside the declared
   outline (`ring_twig_reach` 0.035 + `ring_band`), not in a sleeve and not yet a place,
   likewise, in the order of the numbers of the nodes.
8. *The chain of the ring* and the tips that leave it (3.2, step 4).

Every place of items 4 to 8 is a port (3.1, 7.1). No place of the intermediate or of the deep
bed is one.

**The intermediate bed** (`intermediate_places`).

1. *Arrivals.* Every end of a tip that left the superficial bed is a passing place that sends
   one tip, along the heading that the tip had.
2. *Where the bed is.* The intermediate bed "is at q" when q lies farther than 1.03 disc radii
   from the centre of the disc, not inside R_2 + 0.02 mm (when the rules of the fovea apply),
   and fall_2^2 > 0.04 there (`Layers.fall(2)`).
3. *Beyond the end of the bed.* A venous pathway whose kind holds I, whose terminal lies off
   the nerve head and farther than `foveal_reach[1]` = 1.5 mm from the fovea, and at whose
   point(1) the bed is not, drains the deep bed instead: its kind becomes "D", or "SD" if it
   held S. The beginning of its collecting venule is its terminal (4), unless the plan had
   drawn it one.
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
   neighbours runs a fixed vessel of role 6, towards the foot, whose radius rises in equal
   steps from r_0 = `collecting_begins` (0.8) x 0.5 x lumen x `v3` at the beginning to r_1 =
   0.5 x lumen x `v3` at the foot: piece m of the count pieces (m from 0) has r_0 + (r_1 -
   r_0) m / (count - 1), and a venule of one piece has r_0. Three arms of 0.085 mm leave the
   beginning (`arms_dcp_drain`; number 43; the first away from the foot) and, when l is not
   nothing, three the foot (`arms_dcp_foot`; number 45; away from the beginning): venules of
   the bed (role 3, `v1`). The swirl of the venule (3.2, step 6) is `swirl_deg` (30) x (2
   hash(E, swirl, cell of the beginning) - 1) degrees. Set on: the three venules at the foot
   on the count of vessels at a foot in another design of round 2 (3.0 vessels at a foot) and
   on eye 6001.
3. *Landings.* An arterial pathway off the nerve head (in a built box that holds a draining
   place of the deep bed; a box without one has no landing) reaches the deep bed at one or
   two places: want = clip(1 + floor(its flow / 600 pL/s), 1, 2) (`landings`,
   `flow_per_landing`). Candidates are the sixteen points 0.06 and 0.11 mm from its hub (the
   place of item 5 above; or point(6) where the hub is no place, because the intermediate bed
   is not there), in the directions 0, 45, ... 315 degrees, at which the deep bed is with the
   margin 0.02 mm. They are gone through in the order of falling (distance to the nearest
   draining place of the bed + 0.02 hash(E, place, cell, 8)), of equal ones the first in the
   order of the sixteen (the eight directions at 0.06 mm, then those at 0.11 mm); one is
   taken when it lies farther than 0.10 mm from every draining place and farther than 0.08
   mm from those taken, until want are taken. Each is a feeding place with two arms of 0.085
   mm (`arms_dcp_feed`; number 44; the first away from the nearest draining place):
   arterioles of the bed (role 2, `a1`).

Measured: collecting venules 4.33 +- 0.69 per mm2 of the ring 0.5 to 1.4 mm, lumen 19.2 +- 1.1
um (3 to 5; 15 to 21 asked); 3.75 vessels of the deep bed at a foot; draining places of the
intermediate bed per collecting venule 1.56 (published 1.53), and 0.87 of the collecting
venules have one within 60 um (0.85 to 0.97 published); inlets of the deep bed 44.1 per mm2,
of which 43.9 from the intermediate bed, 0.19 by an arteriole between beds and 0.19 from the
superficial bed (target E3 asks at most 1 % otherwise: met by count; by the solve of eye 6001,
0.31 of the inflow of the deep bed comes through capillaries between beds and 0.69 through
arterioles between beds). These numbers are by the measurers' reading of a network, from
labels and geometry and not from the roles of this text, and work package L ports that
reading (7.2): a *collecting venule* is a vessel of the bed label 4 labelled vein, with a
lumen of 10 um or more, that touches a node on which a piece of the deep bed stands, its foot
being that node, and feet nearer than 40 um to each other are one venule; its lumen is the
mean by length over the first 30 um from the foot; an *inlet of the deep bed* is a vessel of
the bed label 4 that touches such a node and is no collecting venule, sorted by what stands
at its other end; a *draining place of the intermediate bed* is a node on which a piece of
the intermediate bed stands and that a vessel of the bed label 4 labelled vein, or a drawn
vein, touches.

### 5.2 Vessels between beds, and ties (from the prototype; `capillaries`, and `places` for item 4)

"A node of a bed" in this section is a node of 3.0: one on which a piece of the bed stands
when the bed is handed on and that is no place. A node of a drawn vessel, a node of the chain
of the ring, a hub, a venous place, a node of a collecting venule, a landing and an arrival
are places: none is chosen in item 3, none is the far end of a vessel of item 2, 3 or 4, and
none counts as a bed above in reach (3.0, c). A node that a crossing or the splitting of a
junction made on a fixed vessel is a node of the bed (in eye 6003 a capillary between beds
stands on such a node of the ring).

1. **The vessels of a pathway** (made when all three beds stand). "Has a vessel" says of a
   place that a piece came to it in growth.
   - Venous: if its place of the intermediate bed has a vessel, a venule between beds (role 5,
     radius 0.5 x lumen x `v2`) runs from that place to the terminal. If the foot of its
     collecting venule has a vessel, a venule between beds (0.5 x lumen x `v3`) runs from the
     foot to that place of the intermediate bed, or to the terminal where there is none: no
     such place, or one to which no vessel came.
   - Arterial: if its hub has a vessel, an arteriole between beds (role 4, radius 0.5 x lumen x
     `a3`) runs from the terminal to the hub. From the hub, or from the terminal where the
     hub is no place or no vessel came to it, an arteriole between beds (0.5 x lumen x `a2`)
     runs to every landing that has a vessel.
   Every one of them has the pathway of its terminal, and runs as it is written here: an
   arteriole from the terminal downward, a venule towards the terminal.
2. **Where a tip changed beds** (role 11). From the end of every tip that left a bed for the
   bed below, a capillary to the node that its arrival place became there, if a vessel came to
   it. To the end of every tip of the intermediate or the deep bed that joined the bed above,
   a capillary from the nearest node of the bed above within `rise_reach` = 0.05 mm in the
   plane (for the deep bed: the nearest among the nodes of the intermediate and of the
   superficial bed together). Their radius is r(p, 11) and r(p, 12) at the end p of the tip,
   with r(p, k) = 0.5 x lumen x clip(exp(0.10 x normal(E, lumen, cell of p, k)), 0.62, 1.45).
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
   Each runs from the node of the upper bed to the node of the lower. A vessel between beds
   runs straight in space between its two nodes, with the bow and the swing of 3.2, step 13.
4. **Bare terminals** (`places.bare_terminal_ties`; after the removal of 3.2, step 11). A
   terminal of the box at whose node no piece that is not drawn stands is tied to the nearest
   node of a bed on which such a piece stands after the removal: of the superficial bed
   within `tip_tie_reach` = 0.08 mm in the plane; where there is none, of the intermediate
   bed within the same reach; then of the deep bed (of nodes at one distance, rounded to 1e-9
   mm, the one of the smaller x, then y). Which terminals are bare and on which nodes a
   piece stands is read once, before the first tie is made: a tie does not make a node
   eligible for the next. To the superficial bed the tie is an arteriole or a venule of the
   bed (role 2 or 3, bed 1), to a deeper bed one between beds (role 4 or 5); radius 0.5 x
   lumen x `a1` or `v1`; no pathway; on an artery it runs from the terminal to the node, on a
   vein from the node to the terminal. A terminal with no node in reach stays bare and is
   counted in the description (`removed.bare_terminals`, 1.3). Such a tie lies on a way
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

1. *The trees of the solve are the kept segments* (role 0; with every row drawn: every drawn
   piece). The flow of a kept row, in mm3/s, is the `flow` of its row of the node table times
   *blood_flow* over the sum of that flow at the arterial roots, which is how the measurers
   computed it. It is NOT the flow of the plan (section 4, "What the plan makes of the drawn
   table", item 3; `plan.table["flow"]`, what a pathway hands on), as this sentence said until
   9.0, entry 14: with every row drawn the two differ in 73 % of the rows of eye 6001, by up
   to 9.9 times (a kept segment keeps the flow of the node table, and a stem leaves it with
   the whole flow of the row with which it begins; the sum of the demands of all sites is
   the flow of the node table at the arterial roots: 570.1635 for both in eye 6001). The
   pressure of the arterial tree falls from `artery_pressure` = 62 mmHg at its root, that of
   the venous tree rises from `vein_pressure` = 18 mmHg at its root, kept row by kept row by
   flow over conductance (`hemo.conductance` of the radius of the row, the length of its
   segment in the plane and not less than 1e-5 mm, and the haematocrit 0.42, times
   `hemo.MMHG`; summed towards the root with `hemo.path_sum`). Along a segment the pressure
   goes by the share of the length.
   *The stems* (role 1) *are solved with the beds.* The blood that the rule of section 4 lets
   a stem keep along its course decides its lumen and the flow of its pathways and is not
   written as its flow. This is how the drawn table was measured (7.3), on the snapshot of
   the generator; with every row drawn there is no stem, and the solve is the one that both
   measurers ran on the pattern.
2. *Roots.* A node of a kept segment on which a piece that is no kept segment stands (the foot
   of a stem, or a vessel that is not drawn) is a root: venous when it is a node of a kept
   vein, arterial when it is a node of a kept artery and of no kept vein. (In a 6 mm field of
   the package, on the merged tree: 4.6 and 4.3 arterial roots per mm2 of what is saved with
   the drawn table, where every row drawn gives 22.9; the reference network of eye 6001 has
   29.1. Amended when the port was fixed, by entry 15 of 9.0: this item had 5.1 and 34.7,
   from the snapshot of the generator.)
3. *Demand.* The demands of the tissue sites (`plexus.site_demand` at `state["pts"]`) are
   spread with a quartic kernel of `demand_kernel` = 0.35 mm (weight (1 - (d / 0.35)^2)^2,
   normalised to 1 over the plane: times 3 / (pi 0.35^2)) and scaled by *blood_flow* over
   the flow of the node table at the arterial roots (the scale of item 1; the sum of the
   demands over the eye is then *blood_flow* to 2e-16, and a test holds the two sums equal
   to 1e-12). **The reading added:** every arterial root receives the demand
   of the tissue that is nearer to it, in the plane, than to any other arterial root, summed
   over the points of a grid of 20 um over what is saved: the centres of cells of 20 um
   counted from the corner of the least x and y of what is saved, each with the demand per
   area at its centre times 0.0004 mm2.
4. *The solve.* The graph is every piece of what is saved that is no kept segment: the stems
   and every vessel that is not drawn; a vessel that leaves what is saved ends there. One
   unknown pressure per node; the inflow of item 3 at every arterial root; the pressure of
   the venous tree at every venous root; conductance `hemo.conductance(radius, length, 0.36)`
   x `hemo.MMHG` per piece (mm3/s per mmHg; the length in space and not less than 1e-6 mm;
   the haematocrit of the beds also in a stem, as it was measured); one call of
   `hemo.solve`. A part that touches no venous root is not solved and is listed.
5. *What is written.* `flow` and `speed` of every piece, `pressure` of every node. A kept
   piece has the flow of its row, with the sign of the format (positive on an artery, whose
   blood runs from a to b; negative on a vein, whose blood runs from b to a), and its nodes
   the pressure of the tree; a piece of a stem and every vessel that is not drawn have what
   the solve gives. `meta["flow"]` (its keys: 1.3): the blood flow of the eye, the
   haematocrits, the rule for red cells (1.3), for every root its inflow and both pressures
   (the tree's and the solve's), the share of arterial roots whose tree pressure lies below
   the solved one, the share of venous roots that give blood, the largest imbalance (the
   largest, over the nodes of the solve that are no venous roots and carry blood, of |what
   leaves the node less what enters it less its inflow| over the sum of the |flows| of its
   pieces), and what was not solved. Because of item 4 the flow of a piece near the edge of
   what is saved depends on the cut; flows are to be read in the field proper, as both
   measurers did (within 0.75 mm of the fovea and in the ring of 0.5 to 1.4 mm of a 3 mm
   field). How far in from the edge the cut is felt has not been measured.

In the rows below a *capillary* is a strand of pieces of the solve whose two ends are
junctions (a node at which three or more pieces meet, or a node of a drawn vessel), whose
lumen, averaged over its length, is under 10 um, and that is solved over its whole length:
this is the measurers' reading, by lumen, and it is what the numbers of this table were
measured by. In the package a capillary of the targets F3 to F6 is a piece of a capillary
role (roles 7 to 11; section 7), which is not the same set: an arm of a pathway (7.9 or 9.2
um in the mean eye) and a grown piece that was widened count by lumen and not by role, and
so does the thin end of a stem (on the snapshot, with the drawn table, the reading by lumen
gives 1.74 for the unevenness of the superficial bed where the capillaries by role have
1.35). The report of work package I prints both. The speed of red cells is that of 1.3,
|flow| over pi (radius - 0.9 um)^2 (the measurers' code holds the column at not less than a
quarter of the radius, which no lumen of the pattern reaches), as a mean over the length of
the strand.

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
(section 4: the drawn table is decided for now, and by how many vessels a stem enters the
deeper beds is to be set again with it), how the demand of the tissue is handed to them, and
only then lumens or places. All numbers of this section are of trees with every row drawn;
with the drawn table of section 4 on the snapshot of the generator the solve needs 35.4 and
18.0 mmHg more than the tree has in two eyes (17.9 and 6.4 with every row drawn), and the
table above has to be measured again when work package M is merged. Until a repair
`flow=True` writes a flow that is conserved, solved with a stated rule, and uneven; the
description says so in `meta["flow"]["note"]`, and question 2 of section 10 asks what the
flow is to be used for.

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
  `normal_of(names)` (new) is the normal number of unsigned 64-bit names as `hash_normal`
  makes it of a hash: the inverse normal distribution function of (name >> 11) / 2^53 held
  within [2^-53, 1 - 2^-53]; the number of a strand in 3.1, step 9f, is
  `normal_of(rehash(name))`. The key is the key of the eye, or a name that a hash made: a
  bed, a tip and a place of the second wave are keys of the numbers that belong to them; a
  key is one `np.uint64` or an array of the type uint64, which is broadcast with the whole
  numbers (amended: 1.1). Checked: for equal stream numbers the base's three functions
  return the prototype's numbers (`v3/checks`).
- Keys are identities of the tissue and nothing else: the indices of a lattice cell at absolute
  coordinates, a tissue site with the type of its vessel, the number of a node round the ring,
  the name of a tip or of a strand, the cell that holds a place. Never a row number as a key,
  of the node table or of the drawn table, and never a floating-point number. A terminal
  that has no tissue site (the tip of a stem that ends inside a segment of the node table)
  is named by the 1 um cell of the node of that segment (1.3).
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
  phase. A noise of the pattern for which no component is named has component 0 (the ripple
  of a lumen, the rim, the sleeve, the wave of the nerve fibre bed), and none is made
  without a component: `waves(..., component=None)` draws the keys of the layer model (n, 1
  to 3), which its noises keep with their streams.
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
| `ripple` | 51022 | B; component 0 | the ripple of a lumen | `lumen_noise` |
| `patch` | 51023 | E; three components | the patchiness of a bed | `density_noise` |
| `collecting` | 51024 | E; cell, 4 | the bow of a collecting venule | `vortex` |
| `edge` | 51025 | E; two components | the ragged inner edges | `edge` |
| `second_wave` | 51026 | B; i, j, draw: 0, 1 the point; 3 rank; 5 heading; 9 name | 3.1, step 5 | `wave2` |
| `rim` | 51027 | E; component 0 | where the pull along the zone acts | `rim` |
| `sleeve` | 51030 | E; component 0 | the clearance along an artery | `sleeve` |
| `ring` | 51031 | E; arc: its lumen; E; k, 1 to 3: a vessel that leaves the ring | 3.2, step 4 | `ring_lumen` |
| `levels` | 51032 | E; cell, 22: a junction; E; name of a strand, 21: a strand | 3.2, step 8 | `planes` |
| `pathway_kind` | 52001 | E; the name of the terminal (1.3): vessel type, site; or vessel type and the two indices of the 1 um cell of the node of its segment | the kind of a pathway (4) | a generator, one number per site; by the row number where there is no site |
| `collecting_begin` | 52002 | E; the name of the terminal, 1 or 2 | where a collecting venule begins (4) | a generator, likewise |
| `crossing` | 52003 | E; the cell of 20 um | which vessel is on top (3.4) | a sine of the place |
| `course` | 52004 | E; cell, 1 to 4 | bow and swing of a course | a sine of the place |
| `warp_x`, `warp_y` | 52005, 52006 | E; wave, draw | the waviness of the tissue | a generator |
| `strand` | 52007 | E; role, two cells | the name of a vessel between beds (1.3) | a count |
| `pathway` | 52008 | E; the name of the terminal | the name of a pathway (1.3) | a count |
| `nfl_points`, `nfl_capillary`, `nfl_wave` | 52010 to 52012 | `nfl_points`: E; i, j, 0 the number of points of a tile; E; i, j, k + 1, 1 to 3 place and mark of its point k. `nfl_capillary`: E; i, j, k, draw: 1 to 3 length, level, lumen; 4 + e the name of the join or tie at its end e; 10 + m the name of its piece m. `nfl_wave`: E; component 0 | the rule of 3.6 that is carried | generators and a sine of the place; no names |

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
  (`halo` = 1.5 mm since the port was fixed, by entry 15 of 9.0; 1.0 mm before, which is
  still the halo of the reference networks and of the pinned parameters with which the
  package is held against them) and saved on field + margin. A network saved for a small field is, piece
  for piece, the part of the network of a larger field (R1). What stands in the halo is not
  the tissue of a larger box: nothing holds a tip inside the padded box, a node beyond it is
  entered into the border cell of the occupancy, and the length asked and the axis of a
  place beyond it are read in the border cell of their lattice (3.1). None of that is
  saved, and the stage records of 8.1 hold the halo as the prototype makes it.
- **The reach of each rule**, as far as the rule itself bounds it:

  | Rule | Reads the tissue within | Bounded by |
  |---|---|---|
  | the seeds of a bed | half the sum of the gaps of two candidates, gap = `hard` / sqrt(seeds asked per mm2): 0.03 / 0.07 / 0.09 mm on the plateaus of the three beds, 0.3 to 0.5 mm where a bed is asked for least about the fovea | the rule; **the gap has no upper limit** (below) |
  | a round of growth | 0.034 mm (filopodia 0.024 + step 0.010) where no branch is asked; 0.064 to 0.124 mm where one is (rounds 0 to 13: the step, the room clip(`room` / D, 0.02, 0.08) and two cells of the occupancy beyond the last probe, 0.034 mm; 0.067 / 0.109 / 0.124 mm on the plateaus of the three beds) | the rule |
  | the 24 rounds of one bed | 1.3 / 1.9 / 2.1 mm (14 rounds with a branch and 10 without) | the rule |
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
  add: 1.3, 1.9 and 2.1 mm and a way of 0.30 mm, about 5.5 mm for a lumen of the deep bed.
  That bound is of no use: it is more than five times what is built. What holds the pattern
  is a measurement. Built with less tissue round the field and compared with the default build
  (second measurement, seven builds of three eyes): with a halo of 0.6 mm the grown beds
  change up to 0.73 mm (pieces) and 0.87 mm (lumens, the deep bed of eye 6007) from the edge
  of the built box, the bed of the nerve fibre layer up to 0.77 mm; with 0.8 mm one eye loses
  six pieces of the bed of the nerve fibre layer 0.85 mm from that edge and another nothing;
  with 0.9 mm nothing; with 1.5 mm in place of 1.0 mm what is saved is the default build piece
  for piece (two eyes; the builders: 1.2 mm, eight eyes, the same). The builders found 0.87
  and 0.85 mm in 17 builds of 11 eyes, and 0.72 mm in their first seven: more builds may find
  more. **The room to spare is 0.13 mm of 1.0 mm, and it is a measurement of at most twenty
  eyes.**

  *Amended when the port was fixed (5 December 2026).* The report of the package measured
  more once the drawn table of section 4 was the default: built with a halo of 0.6 mm
  against the default, the bed of the nerve fibre layer differs as far as 1.083 mm from the
  edge of the smaller box in the 4 mm field at (0.5, 0) of eye 2001 and 0.949 mm in that of
  eye 2005, the grown beds as far as 0.823 mm (4.5 mm on the nerve head of eye 2001, every
  row drawn) and 0.813 mm with stems (6 mm at the fovea of eye 2002); 32 fields of eight
  eyes about the fovea and 12 far fields of two, under both rules. `halo` is therefore 1.5 mm,
  0.42 mm more than the largest of these. Two things have to be said of that number. It is
  a reach from a halo of 0.6 mm, how far into what a build with too little tissue saves
  the rules read what lay beyond it, and no difference between two builds with the default
  halo: built with 1.0 mm against 1.5 mm, the two 4 mm fields with the largest reach save
  the same network, node for node and piece for piece, and so do that field of eye 2001
  with every row drawn, the 3 mm field of the default eye and the small fixture under both
  rules. The raise put room between the halo and the reach; it mended no difference that
  anybody saw, and either halo could be defended (a reviewer of the port said so). And with
  1.5 mm the ten fields of eye 2001 that the report builds a third time, with 2.0 mm, save
  what the default saves. The cost: 9.8 to 10.9 s and 0.40 GB with 1.0 mm, 11.9 to 14.8 s
  and 0.48 GB with 1.5 mm, for the 3 mm field of the default eye in a process of its own
  (9.3). Whoever wants the halo back at 1.0 mm changes one default, `bed_params.PARAMS
  ["halo"]`, the table of `tests/test_retina_bed_params.py`, `DEFAULT_HALO` and `WIDE_HALO`
  of `tests/test_retina_capillaries_rules.py`, and the documents; the pair test of 8.2
  (50) then has to report again what differs of the bed of the nerve fibre layer in a
  margin.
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
  fails as soon as a reach beyond 1.0 mm is met in one of them. (Since the port was fixed:
  the default of 1.5 mm against 2.0 mm, and a reach beyond 1.5 mm.) The report of work package I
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
  does not hold the fovea, which can happen only with a halo below that number (0.74 mm in
  the widest of the eyes 6001 to 6003); and the flow of a piece near the edge of what is
  saved (5.4).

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

1. *A round*: what the filopodia find (7.1), the turn (7.3) and the step (7.4) are functions
   of the nodes of earlier rounds. Within the round the sequence is fixed (7.1 fusions, 7.2,
   7.4 seam, 7.4 barred, steps, 7.5, 7.6), and a later part reads of an earlier one which
   tips have ended and, in 7.6, the occupancy with the new nodes of the round: the room for
   a branch is probed after the steps of all tips are entered, so the new node of another
   tip counts there. The batch is entered by rank (item 2), so this too is a rule on sets.
2. *One occupancy cell, several nodes of a batch*: the highest rank, a hash. *Several tips
   that join one tip*: by rank. *Seeds and far places that clash*: by rank, in one pass; the
   rule is a rule on sets.
3. *The nearest of two nodes at one distance*: the first in the order of the occupancy cells,
   which lie at absolute coordinates.
4. *Equal nodes, doubled pieces, crossings*: the first in the order of creation.
5. *Regression*: at a junction the candidate is the strand, of those that may go, with the
   least value of one sum: minus its length in mm, rounded to 1e-9, plus 1e-6 times the least
   hash of its pieces as a number in [0, 1). That is the longest strand, and of several of
   one length the one with the least hash. The two are weighed in one sum and not one after
   the other, a hash of 1 like a length of 1e-6 mm: of two strands whose lengths differ by
   less than a nanometre the shorter is the candidate where its hash is the smaller by more
   than their difference over 1e-6 mm. (Amended when the port was fixed, 5 December 2026:
   this item said 'the longest strand, lengths rounded to 1e-9 mm, then the least hash'. The
   sum is what the prototype computes and what the package carries, bit for bit; the rule
   is still a rule on sets, and nothing in the pattern changed.)
6. *Junctions of four*: in the order of (x, y), places of the tissue. A junction waits when a
   neighbour that shares a piece with it was handled first, so the result at a junction can
   depend on a chain of such neighbours; the chain is as long as junctions of four that touch
   each other, and three passes handle what waited.
7. *The removal*: blocks of a graph; no order.
8. *Ties and joins*: the nearest node, then the smaller coordinates (bare terminals; the ends
   of radial capillaries); the largest lean, then the order of creation (inlets of the deep
   bed).
9. *The plan*: the order of the rows of the drawn table, twice: the rule of cover for the deep
   bed (4, "What the plan makes of the drawn table", item 4) and the hand-over of flow to a
   terminal (item 3). The node table of an eye is made once and nothing renumbers it, and
   the drawn table is made of it once, in an order that follows from its rows alone (4, "The
   rule, step by step", item 6). No choice is keyed by a row number of either (test 73).
   (Version 2 asked that a node table with its rows in another order give the same plan; the
   pattern does not keep that, and the test is struck.)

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
to 11; "vessel of bed b": a piece with that bed label; "drawn": roles 0 and 1 (1.3), the kept
segments and the stems of the drawn table (4); "labelled": a drawn piece of `label_um` = 15 um
of average lumen and more, by the cut of section 4, item 5. "8 eyes": eight grown eyes, 4 x 4
mm at (0.5, 0) unless said; "3 mm at the fovea" and "the temporal field": 3 x 3 mm at (0, 0)
and at (-4.24, 4.24).

Two readings of a network stand side by side in this section, and a row says which one its
number is of. The functions of the package read **roles**. The measurers read **lumens and
labels** (a capillary is a vessel under 10 um that is not drawn; a collecting venule is a
vessel between beds labelled vein of 10 um and more that touches the deep bed: 5.1, 5.4),
because they measured several designs with one code. The two differ where a vessel of an
arteriolar or venular role is thinner than 10 um (an arm of a pathway has 7.9 or 9.2 um in
the mean eye) or a grown capillary was widened beyond it. Work package L ports the measurers'
reading for the rows that it was made for; a capillary of the rows F3 to F6 is, in the
package, a piece of a capillary role, and the report of work package I prints the number by
lumen beside it for as long as the two tables are compared.

**Measured** is the second independent measurement of the prototype (0.1; eyes 6001 to 6008,
whose traits are the prototype's and not the package's: 2.3), by a code that no builder of the
pattern wrote, on networks in which every row of the node table is drawn (`stems` = 0). What
the drawn table of section 4 moves is in 7.3, measured on another six eyes and on the
snapshot of the generator, not on the pattern that this column measures. **Reading** is that measurer's reading of the row against the target: *inside*,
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
| D3 | Deepest point of any vessel, drawn or made, inside the declared outline | 0; at most 3 um | 0.96 ± 0.62 um; at most 2.2 um in eight more eyes | inside | stands. It also counts the case that the pattern has no rule for: a drawn vessel inside the outline (10, risk 7). (Amended when the port was fixed, 5 December 2026: the 0.96 um is of the measurer's outline, the outline of the layer model on which the ring was laid. The package measures against the outline that a network declares, and the prototype's networks declare none, so the package cannot measure this number again on them: converted, the row hangs on the polygon that the converter draws. On the package's own builds of the eight eyes 6001 to 6008, which declare the chain of the ring, the row reads 0.25 ± 0.04 um (0.19 to 0.30). The report prints the row and does not carry the 0.96 over: `NOT_CARRIED`.) |
| D4 | Inner retina at the innermost capillary, over eyes | 68 and 66 ± 9 um (Chui 2014); mean 62 to 72 | - | by construction (*t_crit* 67 ± 9); not measured | stands |
| D5 | Largest circle that fits the zone of each bed label | 515 / 522 / 740 um (Bonnin 2024, 10 eyes); ± 120 um; weighs lightly | 497 ± 81 / 590 ± 74 / 729 ± 100 | inside | stands |
| D6 | The laid chain of the ring is one closed chain about the fovea: the pieces of role 8 hold a closed way of such pieces that winds once about the centre; beside it, the pieces of role 8 that are not on it | yes; every eye; the pieces off the chain are reported | 16 of 16 eyes by the measurers' rule (the vessels that touch the zone); by the pieces that carry the role of the ring in the delivered networks 6 of 8: in eyes 6006 and 6007 grown capillaries carry the role too (28 and 19 pieces; 3.1, step 9h) | inside for the chain | reworded (role 8; the chain, not every piece of the role). That the chain is closed is also an invariant: the ring is laid as one chain (test 44). `terminal_ring` of the base says "not closed" for the two eyes; work package L gives it the two numbers of this row (9.2) |
| E1 | Terminals of drawn vessels in the field with no vessel at them: a terminal is bare when no piece that is not drawn stands on its node | 0; 0 | 0 in sixteen eyes (field proper); no drawn vessel beyond its last junction | inside | reworded: version 2 counted tips "with no root within 30 um" of its plan of places (`bare_tips` of the base, which work package L gives a reach of 0). By the builders' record 0 to 2 terminals stay bare in the built boxes of the 3 mm fields and 23 in that of one 6 mm field, outside what was measured (5.2); a bare terminal is listed in the description. With the drawn table: 7.3 |
| E2 | Arterial pathways by the first bed that their blood meets, superficial : intermediate : deep | 79 : 21 : 0 (An 2020); ± 7 points | - | not measured | stands. By rule 21 % of the arterial pathways are drawn to feed the intermediate bed straight (4, the plan, item 4). The base's `first_beds` follows roles that are gone; work package L defines it anew, and its definition is a proposal that nobody has measured with (9.2) |
| E3 | Inlets of the deep bed that do not come from the intermediate bed, as a share of its inlets | 0 where bed 2 exists (An 2020, Cabral 2022, Bonnin 2024); at most 1 % | 44.1 inlets per mm2: 43.9 from the intermediate bed, 0.19 from the superficial bed, 0.023 by an arteriole straight from a drawn artery (one eye of eight has such an inlet); 0.45 % not from the intermediate bed, mean of the eyes (corrected by 9.0, entry 14: the cell had 0.19 and 0.9 %) | inside by count. By the solve of one eye the deep bed takes 0.31 of its inflow through capillaries between beds and 0.69 through arterioles between beds | changed: version 2 asked that the inflow come "through a diving arteriole", which was its own design. The sources say that the deep bed is fed from the intermediate bed, and the measurers held the pattern against that |
| E4 | Collecting venules per mm2 of the ring 0.5 to 1.4 mm; their lumen | 3.5 to 4.3; 18.8 ± 4.0 um; tolerance 3 to 5; 15 to 21 | 4.33 ± 0.69; 19.2 ± 1.1 | inside | stands |
| E5 | Venous pathways that carry blood of bed 3 | 35 to 39 %; 28 to 46 % | - | not measured | stands. By rule 37 % are drawn so, and more after the rule of cover (4, the plan, item 4) |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11; tolerance 7 to 13 | - | not measured | stands. A number of the trees: with the drawn table a declared miss (7.3) |
| F1 | Nodes of the solve (5.4: nodes of vessels that are not drawn, and of stems), other than roots, out of balance by more than 1e-9 of their throughput | 0; 0 | largest imbalance 1.5e-9 of the throughput (one eye, the measurer's solver) | at the bound | changed: version 2 counted the nodes of drawn arteries too. In the solve that is carried a kept row has the flow of the node table and a root the demand of the tissue nearest to it (5.4), so a kept artery is out of balance by rule. It is also a test (47), which asks 1e-7: the measured 1.5e-9 lies on the bound of the target, and `hemo.solve` documents 4e-10 to 1e-7 for its balance by the conductances it is given |
| F2 | Blood delivered to the veins over nominal, per tile of 1 mm2 | 1; 0.9 to 1.1 | - | not measured | stands |
| F3 | Flow per capillary within 0.75 mm of the fovea (mean per vessel between junctions); speed of red cells there | 19.9 pL/s; 1.18 to 1.49 mm/s; ± 25 %; 1.0 to 1.6 | 17.3 ± 4.1 pL/s (12.1 to 22.4); 0.93 ± 0.24 mm/s (0.59 to 1.36) | flow inside in the mean, three of eight eyes under; speed **near** (under the range in the mean) | stands |
| F4 | SD over mean of capillary speed per vessel between junctions, per bed | 0.50 ± 0.056 (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 | 1.41 ± 0.12 / 1.10 ± 0.05 / 1.04 ± 0.06 | **outside** | stands; owed (5.4) |
| F5 | Share of the capillary length of a bed below a tenth of its mean speed | about 2 % of capillaries without red cells; at most 6 % | 13.0 / 9.6 / 9.6 % | **outside** | stands; owed |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 (Hwang 2023); ± 0.15 | 0.64 ± 0.07 (one eye at 0.52) | inside | stands |
| F7 | Pressure that the solve needs at the arterial roots, weighted by inflow, beside that of the tree; share of arterial roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported | 67.8 ± 16 mmHg (39.2 to 94.6) beside 46.8 ± 2.9; the highest single root 142 to 893; 0.64 of the roots of one eye | no target: the solve needs 21 mmHg more than the tree has | stands as a report |
| F8 | Venous roots that give blood to the beds | 0; at most 1 % | 4.5 ± 1.7 % | **outside** | stands; owed |
| F9 | Mean speed in the terminal ring over that of bed 1 at 400 to 1000 um outside it | about 1; at least 0.6 | - | not measured | stands |
| G1 | 3 mm at the fovea: artery-vein crossings among drawn vessels | 17.2 ± 8.4 marked on 39 images (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880); 10 to 28 | - | not measured for this pattern (about 80 in every design before it; the rule is unchanged) | reworded for the drawn table: among **labelled** vessels (kept segments and the pieces of stems of 0.205 mm2 and more). A number of the trees; with the drawn table a declared miss (7.3) |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | - | not measured | stands; a declared miss with G1 (7.3) |
| G3 | Labelled arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA (neither is a count on a circle); reported | - | not measured; 23 drawn vessels of 20 um and more enter a 3 mm field (passed on by the builders, unverified) | reworded ("labelled" for "drawn"); with the drawn table: 7.3 |
| G4 | Pairs of a drawn artery and a drawn vein whose lumens overlap in space | 0; 0 | 6 of 623 crossings in eight eyes | **near** | reworded ("drawn" for "of the node table"); with the drawn table: 7.3 |
| H1 | Vessels that are not drawn through the lumen of a drawn vessel: crossings at one depth per mm2; length inside such a lumen | 0; 0 | 14.2 ± 4.8 per mm2; 0.44 ± 0.15 mm/mm2 | **outside**, as in every design that carries the drawn vessels in this way | reworded (version 2 gave a length per field). Open (10, risk 9) |
| H2 | Length of drawn vessels whose wall is below z_inl_opl | 0; 0 | - | not measured (no peripheral field) | stands; the limits that version 2 wrote against it are not carried (3.4, rule 5) |
| H3 | Length taken out of what is saved by the removal of dead branches (3.2, step 11), over the length not drawn there; pieces left standing on no way in what is saved | 0; at most 0.5 %; 0 | 0.46 % (0.16 to 0.78 % by field, 50 fields); none left in 49 fields, 21 pieces (one vessel of 0.22 mm) in one | **near**: single fields over | reworded: version 2's small parts and repairs are gone; the removal is one rule |
| H4 | Places of the plan that found no junction within `place_reach` | 0 | - | - | **struck**: there is no lattice of places. What it guarded is counted by E1 and by `Bed.place_node` (a place to which no vessel came is listed in the description) |
| H5 | 3 mm at the fovea: share of the length of bed 1 in its largest connected part | near 1; at least 0.95 | 0.948 ± 0.022 (0.916 to 0.985); 0.938 on eight more eyes (0.902 to 0.976); beds 2 and 3: 1.00 | **near**: under 0.95 in ten of sixteen eyes | stands. The cost of the sleeve (D19) and of the dip (3.2, step 5) |
| I1 | Beside drawn arteries of 20 to 70 um: superficial capillary length within 20 um of the wall over the plateau | near 0; at most 0.10 | 0.047 / 0.057 for 20 to 30 / 30 to 45 um (eight 3 mm fields); 0.048 / 0.040 / 0.017 with 45 to 70 um (one 6 mm field) | inside | stands |
| I2 | The same arteries: width of the zone by the length that is missing; spread of it between the classes | 36 to 39 um a side (Tang 2021); tolerance 25 to 45; spread at most 8 um | 29.8 / 26.0 (3 mm fields); 28.8 / 31.7 / 33.3 (6 mm field) | inside the tolerance, under the published width | stands |
| I3 | Beside arterial twigs under 15 um: distance from the wall at which the density reaches half of its plateau | 0; at most 5 um | 0 um; 0.84 and 0.74 of the plateau within 20 um | inside | reworded: version 2 said "pathway vessels", which its cut by flow defined |
| I4 | Beside drawn veins under 45 um: the same distance | 0; at most 5 um | 0 um; 0.87 / 1.0 / 0.81 of the plateau within 20 um | inside | stands |
| J1 | Two fields of one eye: pieces of the smaller without the same piece in the larger; with another lumen | 0; 0 | 0 and 0 in 64 comparisons on twelve eyes | inside | changed: these two are requirements (6, R1) and a test (50), no longer a target: J1 leaves `TARGETS`, and `compare_fields` stays as the function of the test. Version 2's third part (the flow of a piece within 2 %) is struck: the flow near the edge of what is saved depends on the cut (5.4), and nobody compared flows |
| K1 | Between 1 and 3 mm from the fovea: share of the deep bed that lies in the slab a device calls deep, by the rule of each preset and the layer file. Beside it: the slab of the intermediate bed | 1; at least 0.95 for each rule | deep bed not measured; intermediate bed: 0.149 of its length (0.093 to 0.207 by eye) above `z_ipl_inl` - 9 um, none below `z_ipl_inl` + 15.6 um | not measured | stands. New fact: a seventh of the intermediate bed falls into the superficial slab of the preset that cuts 9 um above the IPL/INL border (10, risk 6) |

The slab rules for K1 (from version 2; depths in the names of the layer file, an offset added
downward; `z_rpe` is the surface that a device fits, `rpe_share` = 0.25 of the distance from
the external limiting membrane to Bruch's membrane above Bruch's membrane, as built):

| Preset | Superficial slab | Deep slab |
|---|---|---|
| Optovue (AngioVue) | `z_ilm` to `z_ipl_inl` - 9 um | to `z_opl_onl` + 9 um |
| [Left out of this copy: a row with numbers of a device preset that carries a notice of its own.] | | |
| Zeiss | `z_ilm` to 0.7 (`z_rpe` - 110 um) | to `z_rpe` - 110 um |

### 7.2 Targets that the third round added

Each was a row of the measurers' table; where the sources give no number, the row is
reported and has no tolerance. "Kind" is the `kind` of the row as a `Target` (1.1):
*measured* in the source that it names, *unsourced* (a value or a direction for real eyes
that no source gives as a number), or *required* of any network, which is no measurement of
an eye and is not printed as one. Work package L gives each row but N1 a measuring function
and puts it into `TARGETS`, with G5 to G8 of 7.3; N1 is a requirement on the cost of a build
and a test (53), and is no entry of `TARGETS`.

| # | Quantity, and how it is measured on the graph | Target; tolerance | Kind | Measured | Reading |
|---|---|---|---|---|---|
| A8 | Spread between eyes of the length per area of a bed (SD over mean), beds 1 to 3; their sum | 0.10 in vivo (Pinhas 2014, 16 eyes); no tolerance | measured | 0.11 / 0.06 / 0.09; 0.08 | inside |
| A9 | Capillary length of the intermediate bed over that of the superficial bed, in the ring 0.5 to 1.4 mm | 0.88 (Chan 2012, at 2 mm); reported | measured | 1.03 (26.3 against 25.6 mm/mm2) | no tolerance; the intermediate bed is longer than the superficial one in the ring |
| A10 | Enclosed loops under 100 um2 between centrelines, per mm2 (bed 1 with the drawn vessels / bed 2 / bed 3) | 0 | required | 71 ± 21 / 7.6 ± 4.5 / 10.1 ± 2.3 | **outside** for bed 1: the sheet passes under drawn vessels, whose centrelines close slivers with it in projection |
| B4 | Direction of the superficial capillaries to the radius from the foveal centre (cos^2; 0.5 without order): 30 to 300 um outside the edge of the zone; in bands 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um behind the ring | below 0.5; about 0.4 in the bands. Both from hand tracings as two builders measured them, each with his own code (0.30, and 0.39 to 0.46, on regions 1 to 30 of Giarratano's set; 0.40 and 0.41 within 60 um of the border); not repeated by the measurers | measured (on the tracings named, by the builders; unverified) | 0.45 ± 0.03; 0.43 / 0.42 / 0.39 / 0.42 | inside: no spokes and no second ring |
| D7 | Area of the zone of the graph over that of the declared outline | 1 (the declared outline is the label of the zone); reported | required | 1.008 ± 0.002 (of the measurer's outline, as D3 of 7.1: the zone of the graph over the outline of the layer model. On the package's own builds of the eight eyes 6001 to 6008 the row reads 0.994 ± 0.001 (0.993 to 0.995), the zone of the graph over the outline that the network declares; the report does not carry the 1.008 over. Amended when the port was fixed, 5 December 2026.) | inside |
| E7 | Draining places of the intermediate bed per collecting venule of the deep bed; share of the collecting venules with one within 60 um (both by the measurers' reading: 5.1) | 1.53 (An 2020); 0.85 to 0.97 | measured | 1.56 ± 0.23; 0.87 ± 0.11 | inside |
| E8 | Order of the deep bed: cos^2 of its capillaries to the direction of the nearest foot of a collecting venule, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number) | unsourced | 0.67 / 0.64 / 0.63 / 0.62 | inside |
| H6 | Two vessels of one bed that cross at one depth without a junction, per 3 mm field (the three beds together) | 0; at most 10 | required | 4.5 (0 to 10 by eye); 8, 12, 4, 8 in four more eyes | inside in the mean; one eye over |
| H7 | Capillaries of two different beds with lumens through each other, per 3 mm field: superficial with intermediate / intermediate with deep / superficial with deep | 0 | required | 8.9 (2 to 16) / 0 / 0; all within 0.5 mm of the centre | **outside** for the first (10, risk 8) |
| H8 | A capillary of a bed and a vessel between beds with lumens through each other, per 3 mm field, by bed | 0 | required | 16.8 / 33.2 / 24.9 | **outside**, as in every design before |
| H9 | In the field proper: blind ends of vessels that are not drawn; parts without a drawn vessel; vessels on no way from a drawn artery to a drawn vein; parts joined to arteries only or to veins only | 0 each | required | 0 each, in sixteen 3 mm fields and one 6 mm field | inside. Also an invariant (test 43) |
| L1 | Direction of the capillaries to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces between such a pair, both within 0.3 mm), by bed | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number) | unsourced | 0.66 / 0.55 / 0.51 | inside |
| L2 | Rows: for neighbours side by side 20 to 60 um apart, the mean of cos 2(difference of their directions), by bed | positive in the superficial bed; no number | unsourced | 0.087 / -0.018 / 0.066 | inside: weakly positive |
| L3 | Length of the vessel that runs straight on through junctions (150 degrees or more) on which a random place lies, by bed | no number; reported | unsourced | 193 ± 15 / 215 ± 12 / 237 ± 12 um | no target |
| M1 | The intermediate bed inside the thickness that the layer model gives it (2.2), 1.5 mm and more from the centre: share of its length with the centre outside; with the lumen reaching outside | 0; 0 | required | 0; 0.003 (0 to 0.008) | inside |
| M2 | Inclination of the capillaries to the plane, mean, by bed, in the ring 0.5 to 1.4 mm | the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number) | unsourced | 22.1 / 17.1 / 4.2 degrees (at 2 mm nasal 16.0 / 13.7 / 3.6) | **near**: twice the inclination of the design before, and not the steepest of the three |
| M3 | Loops of the intermediate bed at 2 mm nasal: share of the window in closed loops for both levels projected; for either level alone | "few closed loops within the plane" (Chan 2012, An 2020; no number); reported | unsourced | 0.96; 0.002 and 0.001 | no target: closed in projection, open level by level |
| N1 | Cost of one field on an idle machine: 3 mm; 6 mm | at most 20 s and 1 GB; at most 60 s and 2 GB | a requirement on the build; no `Target` | 10.4 to 11.1 s, 0.37 to 0.46 GB; 25.1 s, 0.68 GB (four cores at a load of 4.5); at a load of 7 to 9: 9.5 to 23.3 s and 21.6 to 59.5 s. With the halo of 1.5 mm (9.3, amended): 11.9 to 14.8 s and 0.48 GB; 24.8 to 28.2 s and 0.76 GB, at a load of 2.6 to 3.8 | inside at that load, with nothing to spare on a fuller machine. A bound of a test at three times the requirement (53); since the port was fixed the test holds the memory alone and prints the seconds, because a time that a full machine can fail holds nothing of the package |

Three findings of the same measurement are **not** targets of the graph and are listed so that
nobody takes the table for the whole picture. They were made on rendered pictures of
superficial and deep slabs beside real scans of two devices (neither a test part), through an
instrument model that is not part of this specification: the rendered superficial slab of the
pattern is more closed than a real one (share of the slab inside closed loops 0.385 where
real scans of one device have 0.158), its deep slab is the least closed of the four designs
measured and still about three times as closed as real, and straight vessels to the fovea, an
even deep slab and crisp lines were found in every design alike, which points at the trees
and the renderer and not at the beds.

### 7.3 What the drawn table moves

The table of 7.1 was measured with every row of the node table drawn. The rows below are the
ones that the drawn table of section 4 moves, and four new ones. **Every number in this
table was measured on the snapshot of the bed generator, not on its second version, which is
the pattern of this specification**: six eyes (6001 to 6004, 6103, 6104), 3 mm at the fovea,
the prototype of the design with its builder's bed parameters where not said otherwise, by
one independent measurer; "every row drawn" is the same generator on the same eyes with
version 2's rule. Work package M moves the rule onto the pattern, and work package I measures
this table again there. "Declared miss" is the measurer's word for a row that the rule is
known to miss and that is written into the documentation as a difference from real eyes.

| # | Quantity | Target; tolerance | With the drawn table (six eyes, snapshot) | Every row drawn, same eyes | Reading, in the measurer's words |
|---|---|---|---|---|---|
| G1 | 3 mm at the fovea: artery-vein crossings among labelled vessels | 17.2 ± 8.4 marked (ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880); 10 to 28 | 6.5 ± 3.2 (1 to 9) | 20.0 ± 5.9 | **declared miss** |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same; 10 to 28 | not counted apart: between 6.5 (labelled) and 10 ± 3 (any drawn artery with any drawn vein) | 72 ± 10 for any drawn artery with any drawn vein | declared miss with G1 |
| G3 | Labelled arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA (neither is a count on a circle); reported | 9.5 ± 2.1 and 9.2 ± 1.9 | 14.8 and 13.3 | version 2's declared miss of 14 pairs is gone |
| G4 | Pairs of a drawn artery and a drawn vein whose lumens overlap in space | 0; 0 | 0 in five eyes, 1 in one | the same | the generator's, not the rule's |
| G5 (new) | Segments of the node table of 0.485 mm2 and more inside field and margin that are not in the network over their whole length with place, lumen and type; pieces of stems of 23.5 um of average lumen and more | 0; 0 | 0 of 736 to 941 per 3 mm field, 0 of 3,013 in a 6 mm field; 0 | - | inside. Also tests (67, 68) |
| G6 (new) | Pairs of drawn pieces of one kind that cross | 0; 0 | 0 | - | inside. Also a test (70) |
| G7 (new) | Labelled length in the field | 4.4 mm/mm2 (ROSE-O, for vessels drawn 3 pixels or wider; same citation); reported | 2.79 ± 0.12 | 4.04 | **declared miss** against ROSE-O. (The published statistics of the labels of OCTA-500 give 2.8; that set is a test part, was not opened, and the row does not lean on it.) |
| G8 (new) | Drawn pieces of the superficial slab across the 1.2 mm circle: of 20 um and more; under 20 um | reported: real pictures show 13.7 to 15.5 vessels that stand out in all, 9.6 of them 26 um or wider (a count on pictures of two devices, not on a graph) | 14.2 ± 1.3 and 7.6 | 16.2 and 31.3 | no target |
| E1 | Terminals of the drawn table in the field with no vessel of a bed within reach | 0; 0 | 4 to 8 per 3 mm field | 0 to 8 | the generator's reach |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining | 9 to 11.6; 10 to 11; tolerance 7 to 13 | not measured by the definition of the row. By the count of the study (thin drawn vessels where they leave a labelled one, ring of 0.5 to 1.4 mm) 6.1 ± 0.9 and 6.0 ± 1.0; stems at their feet 4.8 to 7.6 and 6.1 to 7.1 (three eyes) | 8.3 and 8.7 | **expected miss**: a stem stands for a small tree of twigs |
| F3 | Flow per capillary within 0.75 mm of the fovea; speed of red cells there (capillaries by role) | 19.9 pL/s ± 25 %; 1.0 to 1.6 mm/s | 19.5 ± 3.7 pL/s and 1.02 ± 0.21 mm/s, two eyes of six inside in the speed; with the generator's own entries (5.1) 1.55 and 1.16 mm/s in two eyes | 15.8 and 0.86 (one eye inside) | open with the entries of a stem (4) |
| F4, F5 | Unevenness of the speed by bed; share of the length below a tenth of the mean speed | at most 0.90 / 0.90 / 0.95; at most 6 % | 1.35 / 1.20 / 1.20; 11.9 / 11.4 / 10.6 % | 1.33 / 1.16 / 1.09; 12.7 / 10.8 / 9.8 % | not moved by the rule and met by neither |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 ± 0.15 | 1.14 ± 0.14; with the generator's own entries 1.04 and 1.16 in two eyes | 0.64 | **out**; why the deep bed then runs as fast as the two above is not known |
| F7 | Pressure that the solve needs at the arterial roots beside that of the tree; share of arterial roots whose tree pressure lies below the solved one | reported | 66.4 mmHg where the tree has 48.9: 17.5 ± 11.3 more; 0.79 of the roots; the highest root 163. With the generator's own entries 35.4 and 18.0 more in two eyes | 24.8 ± 15.8 more; 0.61; 476 | no target |
| F8 | Venous roots that give blood to the beds | 0; at most 1 % | 0.5 % | 4.2 % | inside |
| J1 (test 50) | Two fields of one eye: pieces and lumens that differ in field and margin | 0; 0 | 0 and 0 in eyes 6001, 6103 and 6101, three or four fields each; flow not compared. With half the halo 65 and 108 pieces of the margin differ | with half the halo 28 and 30 | inside |
| H1, H2, H3 to H5, I1 to I4 | as in 7.1 | | not measured in the study | | |

Beside the targets of the graph, the validation of an instrument model carries the picture
rows that a change of section 4 is held to, each by itself and by one code for real and
rendered pictures: the share of a slab inside closed loops, the share of the line in links
and the largest piece, all three at equal length of line; the alignment between strands;
and the straight vessels to the fovea on the circles of 1.0 and 1.2 mm. Their values with
and without the drawn table are in section 4 ("Why, in numbers"). They are rows of pictures
made through an instrument model, which is not part of this specification; they are no
targets of a network, and there is no sum of them.

### 7.4 What was not measured for this pattern

A2, C1 to C7, D4, E2, E5, E6, F2, F9, G1 to G3, H2 and K1 (deep bed); every field that does
not lie at the fovea (the disc, the temporal field, a field of 12 mm); the third number of D2
(it needs many eyes). Nothing at all with the drawn table of section 4: the table of 7.3 is of
the snapshot of the generator, and of it H1 to H5 and I1 to I4 were not measured. The eyes of
the package have not been measured at all: what the tables hold was measured on the
prototype's eyes, whose traits and whose draws for pathways, crossings, courses, waviness
and the bed of the nerve fibre layer are others (6.1). The pattern is the same hash for hash;
work package I measures the eyes of the package, with every row drawn and with the drawn
table, and puts its tables beside these.

## 8. Tests

Three kinds of test hold the port. **The reference test** (8.1) holds the pattern of the
package against the prototype's networks, piece for piece. **The rules as tests** (8.2) hold
the three requirements of section 6 and the cost on eyes of the package. **The tests of the
modules** (8.3) hold each function against what its rule says. No target of section 7 is a
threshold of a test; where a test has a bound taken from a target (45, 53), the bound is wider
than the target and the test says what it is there to catch.

The numbers are version 3's own. 50 to 55 are the tests of 8.2; the others run through 8.3 in
the order of the modules; 66 to 75 were added last (a simulation's numpy, the drawn table of
section 4, the measuring functions of the pattern) and stand with their modules. The six
equalities of the reference test are Q1 to Q6, so that they are not taken for the three
requirements R1 to R3 of section 6. What became of each test of version 2 is listed at the
end.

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
are held to the invariants only (test 60). The fixtures are built with the parameters in
force: with every row drawn until work package M is merged, with the drawn table of section
4 after it (M pins test 58 again and says so). The four fixtures with the tests 50 to 53 and
60 are about twenty builds of a field and two grown eyes: five to six minutes of one core on
an idle machine, which the documentation of the suite has to state (CLAUDE.md, "Testing").

### 8.1 The reference test: the port against the prototype's networks

**What is compared.** For the eyes 6001, 6002 and 6003, the field of 3 x 3 mm at (0, 0) with
the margin 0.4 mm and the halo 1.0 mm, built by the package, against the network that the
prototype saved for that eye and field. The three reference networks have 155,275 / 143,623 /
138,471 pieces and 147,930 / 137,179 / 132,259 nodes. They were made with every row of the
node table drawn: the reference test runs with `stems` = 0 (`wiring.every_row`), whatever
the default is.

**Where the reference files are.** Today in the working directory of the design, which a
restart of the machine can clear:
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/networks/`
holds, per eye, `eye600X_3mm_fovea_nodes.parquet` (x, y, depth, pressure),
`eye600X_3mm_fovea_segments.parquet` (a, b, radius, kind, bed, flow, speed, role, unit,
link), `eye600X_3mm_fovea.json` and `eye600X_3mm_fovea_layers.npz`, about 9 MB per eye;
`.../octa/round3/combined/cache/eye600X.pkl` holds the growth state and the node table of the
eye (11 MB each); `.../octa/round3/combined/proto/` is the code that made them. Work package C
copies into `capillary_reference/` of the data directory of the package
(`~/.cache/vivarium_eye_vessels`, or `VEV_DATA_DIR`): the networks of the eyes 6001 to 6008
and the 6 mm field of eye 6001 (the three reference networks among them; the others are read
by the report of work package I); the cached eyes 6001 to 6003; the ten core files of
`proto/`, with `grow.py` (which `plan.py` imports for its cache of eyes) and the
`interchange.py` of the design kit (`.../octa/design/kit/`, which `assemble.py` imports);
the three flow files of the second measurement and its `report.json` (work package K, 9.2);
and `.../octa/macula/dissolve/proto/dissolve.py` (test 74). With them goes a file of their
checksums that is kept in the repository (`tests/reference/checksums.json`), and the stage
records described below. The test is skipped, with a message that names what is missing,
where the directory is absent, and it fails where a file is there with another checksum.
Where the files are to live for good is a question for the owner (10, question 6). Nothing
that opens a dataset under a data-use restriction travels with them: none of the copied
files opens one.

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
   in the same file replaces what the prototype draws otherwise. `eye_plan` is
   `EyePlan.of_eye`, which takes the draws of the kinds and of the beginnings from two
   methods of the plan object, and the test calls `of_eye` of the subclass, so that it
   replaces numbers and no rule:
   - `_kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray`:
     one number in [0, 1) per terminal (the package: hash(E, pathway_kind, the name of the
     terminal); the reference: one number per tissue site from `default_rng([seed, 41011])`
     for arterial and `41012` for venous kinds, and a terminal without a site by its row
     number modulo the number of sites);
   - `_begin_draws(self, vtype, site, row) -> tuple[np.ndarray, np.ndarray]`: per terminal
     the share in [0.25, 1) and the direction in radians, so that the beginning lies 0.7 x
     `collecting_from_terminal` x share from the terminal (the package: 0.25 + 0.75 hash(E,
     collecting_begin, name, 1) and 2 pi hash(..., 2); the reference: from
     `default_rng([seed, 41013])` first the directions of all sites, uniform in 0 to 2 pi,
     then their shares, uniform in 0.25 to 1; the share is handed over as it is drawn,
     because fed back through 0.25 + 0.75 h it would not return to the bit). `row` is given
     so that a reference can read by row.

   The subclass also replaces `artery_on_top` and `course_draws` (the sine of the place,
   `beds._hash01`, with the salts 3 and 31 to 34) and `warp` (`tissue.Noise(seed, 41120)`,
   two components). Because a sine of a place is a function of its last digit, the places
   at which the three are called are part of the interface: `artery_on_top(x, y)` is called
   with the crossing point of 3.4, rule 3, as it is computed, not rounded;
   `course_draws(x, y)` with the middle of the two ends of the vessel as grown, 0.5 x (x_a +
   x_b) and 0.5 x (y_a + y_b), before the waviness; `warp(x, y)` with the place to which the
   waviness is added (a node as grown; a point between two nodes after bow and swing). The
   package rounds these places to cells inside its three methods, not before the call.
3. *The bed of the nerve fibre layer*: the prototype's `_radial_capillaries`, wrapped as a
   `Callable[[NerveFibreRequest], NerveFibreBed]` and given to `network` as
   `nerve_fibre_bed`. The rule of `nerve_fibre.radial_capillaries` itself is therefore not
   under this test; tests 25 to 27 and 50 hold it.
4. *The parameters*: those of the appendix as of this version, with `stems` = 0, pinned in a
   file of the test (`tests/reference/params.json`), so that a default that is calibrated
   later does not break the reference.
5. *The eye*: Q2 to Q6 are built from the cached eye, its growth state and its node table as
   the file holds them, so that they hold on a processor whose node table differs in its
   last digits (CLAUDE.md of the package); Q1 is reported beside them.

The prototype's code for these sources is test code (`tests/reference/prototype/`, a copy of
its `tissue.py`, `layers.py`, `plan.py` with `grow.py`, and the two functions of `beds.py` and
`field.py` named above). It makes generators; the rule against generators is a rule for the
modules of the package (test 57).

**What must be equal, and to what tolerance.**

- Q1. *The eye.* The node table that the package makes for the seed is the node table of the
  cached eye in all ten columns, bit for bit, and `state["pts"]` is equal (checked for eye
  6001 on the base, `v3/checks/c01_engine.py`). If this fails on the machine on which the
  eyes were cached, the cause is a change of the engine, not of the port; on another
  processor it can fail in last digits by itself, and Q2 to Q6 do not depend on it.
- Q2. *The same nodes.* The two networks have the same number of nodes, and every node of one
  has exactly one node of the other within 1e-9 mm in (x, y, depth). (Matching is by nearest
  neighbour, not by rounding, so that a last digit cannot break it.)
- Q3. *The same pieces.* The two have the same number of pieces; every piece of one joins the
  matches of the two ends of a piece of the other (ends in either order: the format writes
  a piece that is not drawn with a < b, 1.3), and no two pieces have one match.
- Q4. *The same lumens.* Radius within 1e-12 mm for every matched piece.
- Q5. *The same labels.* `kind` and `bed` equal; `role` equal after the mapping of 1.3
  (prototype 0 to 0, 1 to 2, 2 to 3, 3 to 7, 4 to 8, 5 to 6, 6 to 4, 7 to 5, 8 to 11, 9 to
  10, 10 to 9; with every row drawn no piece of the package has role 1); the prototype's
  `unit` and the package's `pathway` cut the pieces that are not drawn into the same groups
  (two pieces share a `unit` of 0 or more exactly when they share a `pathway` of 0 or more).
- Q6. *The same surfaces, the same declared outline, the same crossings.* Every point of the
  package's layer grid has a point of the reference file within 1e-9 mm (the prototype's
  grid starts at the corner of its built box and is not on whole multiples of 0.02 mm to
  the last bit: of the 191 x of the format's grid over what is saved none is equal to the
  last bit to an x of the reference file, and all have one within 6e-15 mm); on these points
  the five boundaries from `z_nfl_gcl` to `z_opl_onl` agree, and the prototype's `z_rpe` is
  the package's `z_bm`, to the precision in which the reference file holds them (32-bit
  numbers). The declared outline (`BedFields.outline`, which is `Layers.inner_edge(0.0,
  0.032)` of the reference layers) is the prototype's `avascular_zone_outline_mm`, point for
  point to 1e-9 mm (59, 72 and 68 points in the three eyes). The package's
  `avascular_zone.outline_mm` (the nodes of the chain where the waviness puts them: 211, 261
  and 234) has no counterpart in the prototype's description: it is held by Q2, Q3 and Q5
  on the pieces of role 8, and the test checks that every point of it is a node of such a
  piece. The crossings are the same places with the same vessel on top.

Not compared, because the two differ by design: `flow`, `speed` and `pressure` (the
prototype's own solve is not carried, 5.4); `strand` (the prototype's `link` names a strand of
growth, the format a strand of the finished network, 1.3); `tree_node` and `tree_segment`
(the prototype's files have none; test 42); the order of the rows and of the two ends of a
piece; the six surfaces that only the package writes. One difference is allowed for and
counted: the format saves a piece by its middle rounded to 1 nm and the prototype by its
middle as it is, so a piece whose middle lies within 1 nm of the border of the saved square
may be in one network alone (none is expected; more than three in an eye fails).

**How exact the port can be.** Everything in the pattern is the same arithmetic on the same
numbers, with two known exceptions. `tissue.waves` computes a wave vector by another formula
and with the functions of the C library where the prototype used numpy's (6.1), which can
differ in the last digits; such a difference moves a noise by about 1e-13 at 3 mm from the
fovea and a node by less than 1e-12 mm. And the length asked: `Layers.bed_length` multiplies
traits, plateau, fall and fill-in in another order than the prototype, and has the fall of
the intermediate bed as exp(-x) where the prototype has the root of exp(-2x). A length
decides thresholds only (candidates, gaps, the distance of the second wave, the drive), so
either difference could change a choice only where a hash or a distance lies within a last
digit of its threshold. So the networks are expected equal to within the tolerances above,
and equal to the last bit in most columns. A difference larger than the tolerance is a
difference of rules. (Q2 to Q5, written as this section says and run on a fresh build of the
prototype against its delivered network, hold with no difference: the delivered files are
what the code makes.)

**How a builder finds the first piece that differs.** Two aids, both part of work package C.

1. *Stage records.* A script (`tests/reference/record_stages.py`) runs the prototype once per
   eye and stores, after each stage of 3.0, what the stage made, in a form that does not
   depend on any order: counts, and the rows sorted by their places. The stages: the drawn
   pieces with their depth; the sleeve numbers (per drawn node, also where they count as no
   sleeve: 3.3); the pathways of the box with kind and beginnings; per bed (1, 2, 3): the
   places and their tips; the seeds; the places of the second wave that became far; the
   nodes made in each of the 24 rounds (place, and the name of the tip); the pieces after
   growth; after equal nodes and crossings; after regression; after the junctions of four;
   the lumen, the factor, the kind and the role of every piece and its first node; the depth
   of every node; the ends handed on; then the vessels between beds; the bed of the nerve
   fibre layer; the pieces taken out by the removal; the ties of bare terminals; the nodes
   after courses and waviness; the saved tables. The records hold the whole built box, the
   halo with what the border of the padded box does to it (3.1: a node beyond the padded
   box is entered into the border cell of the occupancy, a place beyond it reads the border
   cell of its lattice): a port that treats the border otherwise fails a record there while
   it saves the right network. `capillaries.network` is a sequence of private functions,
   one per step of 3.0, that take and return one build object (work package H2) with one
   attribute per stage (`drawn`, `plan`, `fields`, `beds[1..3]`, `between`, `nerve_fibre`,
   `removed`, `ties`, `courses`; each None until its step has run), so that the test can
   stop after each and hold it against its record; `beds.grow` returns, for every node, the
   round in which it was made and the name of its tip (9.2, B). The test reports the
   **first stage** whose record differs, and within it the first row in the order of (x, y)
   that has no partner within 1e-9 mm, with the bed, the round and the name of the tip.
   Because the steps of a round read only what earlier rounds made, and its branches the
   nodes of the round itself (6.3), the first round that differs holds the cause.
2. *The final comparison says where.* On a failure of Q2 to Q5 the test prints the unmatched
   pieces by bed and role, the nearest unmatched piece to the fovea, and for lumens and
   labels the first ten pieces that differ with both values.

The stage records cannot be made without the prototype's code; they are made once, on a
machine that has the graph library `networkx` (the prototype's `wire.py` imports it; the
package does not require it), checked by building the final network from the same run and
comparing it with the saved one, and stored with the reference files.

**The prototype's files as tables of the format.** `compare`, the test of the solve (work
package K) and step (1) of the report (work package I) read the prototype's networks, which
are not files of the format: `interchange.load` refuses them at the description, and their
tables lack four columns and stand in another order. Work package C provides the converter
`as_format(prefix: Path, state, nodes) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]`:
a delivered network as nodes, segments and description of format version 1, with the roles
by the mapping of Q5, `tree_node` and `tree_segment` found again from the cached node table
by place, radius and type, `link` as `strand`, `unit` as `pathway`, the order of the format,
and no layer grid. It holds no rule of the pattern. (A converter of this kind, in 120 lines,
turned the network of eye 6001 into tables that `interchange.validate` accepts with the
twelve roles of 1.3: 147,930 nodes, 155,275 pieces, all 10,966 drawn pieces found again; the
thirteen roles of the base cannot hold it. Passed on from a review of this text and not run
again: unverified; its script is `v3/review_builder/checks/r04_validate.py`.)

**What the reference test does not hold.** The package's own draws for traits, kinds,
crossings, courses, waviness and the candidates of the nerve fibre bed (they are new; test 58
pins them and work package I measures eight eyes with them); fields other than 3 mm at the
fovea; the flow; and the drawn table of section 4, for which no reference network of this
pattern exists (test 74 holds the table itself against the prototype of its design; what the
pattern makes of it is measured by work package I).

### 8.2 The rules as tests (`tests/test_retina_capillaries_rules.py`)

50. **The same tissue in every field** (R1). On the eye of the fixtures: the small fixture in
    the fovea fixture (an odd centre); a field of 1.2 mm at (0, 0) in the fovea fixture
    (the same centre); and two fields of 1.5 mm at (-0.5, 0.2) and (0.6137, -0.4051), neither
    of which holds the other. Every piece of one field whose middle lies in what the other
    saves is a piece of the other: both ends equal to the last bit, the radius equal to the
    last bit, the same role, kind, bed, pathway, `tree_node` and `tree_segment`. `strand` is
    the same for every strand that lies wholly in what both fields save; a strand that
    leaves what one of them saves is named by pieces of the halo too (1.3), and the test
    counts those apart and reports them (a radial capillary, one strand of up to 0.7 mm, and
    the pieces within a strand's length of the border of what is saved). The bed of the
    nerve fibre layer is part of it; the layer grids are equal on the points they share;
    `outline_mm` is equal; flow is not compared. A failure names the first piece that
    differs in the order of (x, y, depth), with its bed and role.
    (Amended when the port was fixed, 5 December 2026, by entry 16 of 9.0: while the halo
    was 1.0 mm the test reported pieces of the bed of the nerve fibre layer that differed in
    a margin and refused them only in a field proper. With the halo of 1.5 mm nothing
    differs in field and margin in any of the three pairs, under either rule for what is
    drawn, nor in the six pairs of the four fields of the design with stems; the test is a
    refusal again, of any piece in one field alone, and one more test shows that the
    comparison finds the difference when the small fixture is built with a halo of 0.5 mm:
    367 pieces, the deepest 0.288 mm inside what both fields save.)
51. **The reach** (R3). The fovea fixture, the 3 mm field at the fovea of a second eye and
    the temporal fixture, each built with a halo of 1.5 mm, save the network of the default
    halo to the last bit. The test fails as soon as a rule reads beyond 1.0 mm in one of
    them. (Measured for the prototype on two eyes at the fovea; the temporal field has not
    been built, and the seed rule may reach farther there: 6.2. A failure there is a finding
    to report, not a number to tune.)
    (Amended when the port was fixed, 5 December 2026: the default halo is 1.5 mm, and the
    test builds with 2.0 mm against it; it fails as soon as a rule reads beyond 1.5 mm in
    one of the fields. The three fields save the same network, and so does the small fixture
    under the other rule for what is drawn.)
52. **The same bytes** (R2). The four files of the small fixture are byte for byte the same
    from two fresh processes started with `PYTHONHASHSEED` 0 and 4242, and from a second
    call in one process.
53. **Cost.** The fovea fixture is built in a fresh process in under 60 s and under 1.5 GB at
    its peak (`resource.getrusage`). The requirement is 20 s and 1 GB on an idle machine (7,
    N1); the bound of the test is three times the time so that a busy machine does not fail
    it, and it is there to catch a port that is several times slower than the prototype (10.4
    to 11.1 s, 0.37 to 0.46 GB).
    (Amended when the port was fixed, 5 December 2026: the test holds the memory, under
    1.5 GB, and prints the seconds without a bound. A time that a full machine can fail
    holds nothing of the package; a build that never ends is stopped after fifteen minutes
    by the process that started it. This departs from the 60 s above and is reported.)
54. **The removal is bounded.** In every fixture, `meta["removed"]["smaller_box"]` says that
    the rule run on the graph of a box 0.3 mm smaller decides no piece of what is saved
    otherwise (`pieces` 0), and what is left standing on no way in what is saved
    (`left_saved`) is nothing or is listed with its place and its width (above 0.5 mm).
55. **A field that the halo cannot hold is refused.** With `halo` = 0.05, a field of 1 mm at
    (0.98, 0) raises `ValueError` (its saved square comes within 0.08 mm of the fovea and its
    built box does not hold the fovea; 6.2); with the default halo it is built.

### 8.3 The tests of the modules

**tissue** (`tests/test_retina_tissue.py`; built, changed by work package A)

1. `hash_u64`, `hash01`, `hash_normal` with the key of an eye and with an array of names as
   key: pinned numbers. For the stream numbers of 6.1 they are the numbers of the
   prototype's hashes (twenty values pinned in the test, taken with
   `v3/checks/c04_layers.py`). An array of uint64 as key is broadcast with the whole
   numbers; an array of another type, and a floating-point number, raise `TypeError`.
2. `rehash` is the finaliser of 6.1 (pinned); `normal_of(names)` is `hash_normal`'s
   conversion of a hash (for ten pinned names, the number that the prototype's
   `hashing.normal(hashing.mix(name))` gives); `cell_names` floors (a place at -0.0004 lies
   in the cell -1), returns int64 and names a place alike wherever it stands in an array.
3. `waves` with a component: wavelengths between the two lengths; the first three waves of
   (key of seed 6001, stream `axis`, component 0) are the prototype's (`hashing.Noise`) to
   1e-12 of their size, and `noise` at five places within 3 mm of the fovea is the
   prototype's to 1e-10. `waves` without a component gives what it gives on the base
   (pinned there).
4. `STREAMS` holds the names and numbers of 6.1, each number once, and none of the 42 names
   that are struck; `hash_u64` refuses a stream number that is no value of `STREAMS` unless
   `any_stream` is set; the module makes no generator (built).

**layers** (`tests/test_retina_layers.py`; built, changed by A)

5. `inner_edge`: the number of its points is the rule's (2.4, item 3b); at every point the
   inner retina has the local thickness of item 3c to 1e-6 mm wherever the cap does not act;
   the smooth lines are nested, `zone_radius(theta, 0) <= zone_radius(theta, 2) <=
   zone_radius(theta, 32)`, in 720 directions of 20 eyes wherever none is NaN. The three
   polygons themselves are not nested (2.4) and no test asks it.
6. `bed_length` with `rise_power`: at a place where the share g is 0.5 and F is 0 the length
   is the plateau times 0.5 to the power of the bed; it is the plateau where F is 1.
   `fall(b, x, y)` and `filled(b, x, y)` are fall_b and g_b of 2.2, and `bed_length` is
   their product with the plateau, the traits and the power, to 1e-12 of it, at 1,000 places
   of three eyes. `bed_depth(1)` is (1 - `blend(1)`) x `single_sheet` + `blend(1)` x its
   sheet to 1e-15. `blend`, `depth_noise`, `fall` and `filled` raise `ValueError` for bed 0.
7. `ring_noise` and `depth_noise` are what the model reads: a subclass whose `ring_noise` is
   0 has `zone_outline` equal to `zone_radius`; one whose `depth_noise(3)` is 0 has
   `bed_depth(3)` = `z_inl_opl` - 1 um.
8. `TRAITS` has no `lattice_angle`, and nothing is read at index 17; `ring_phase` lies in
   [0, 1) and turns the points of `inner_edge` round the outline.
9. The thicknesses and boundaries of seed 11 at 1,000 pinned places are the same to the last
   bit before and after the amendments (they change no thickness); the built tests of the
   layer model pass with the new defaults, the pinned numbers of `bed_length` measured again.

**interchange** (`tests/test_retina_interchange.py`; built, changed by A)

10. `ROLES`, `ROLE_KINDS`, `ROLE_BEDS`, `TREE_ROLES`, `PATHWAY_ROLES` and `RING_ROLE` are the
    table of 1.3; `validate` refuses a piece whose kind or bed is not its role's, by the
    name of the rule and the first row.
11. `pathway`: -1 or a number from 0 up on the roles 1 to 6; -1 on the roles 0 and 7 to 11; a
    table that breaks it is refused. A stem (role 1) written in three pieces on one segment
    of the node table, its inner nodes with `tree_node` -1, passes; two pieces of one
    `tree_segment` with two roles are refused.
12. A hand-made network with a piece of every role comes back from `save` and `load` bit for
    bit; a network with a piece of the ring and no `outline_mm` is refused (built); a
    description with the key `drawn` beside the fourteen passes.

**beds** (`tests/test_retina_beds.py`; new, work packages B and E)

13. `seeds` and `lattice_places` of a box are those of a larger box that fall into it, with
    the same cells, places and ranks, for a density that falls from 180 to 5 per mm2 across
    the box, as far as they lie farther from the border of the smaller box than the largest
    gap (`seeds` also returns the candidates of the cells one beyond its box; those are not
    compared). On a uniform density of 180 per mm2 no two seeds are nearer than `hard` /
    sqrt(180) mm. A box is `tissue.Box`, (x0, x1, y0, y1): the boxes of this test are not
    square about the origin (x from -1.0 to 0.6, y from 0.2 to 1.4), so that a function that
    reads a box in the prototype's order (x0, y0, x1, y1) fails it.
14. `grow` on a square without places, barrier or axis, with the rules of the superficial
    bed, tips made by the test (two per seed of `seeds` for a uniform 180 per mm2, along and
    against a heading drawn by a hash of its cell), places of the second wave made by the
    test (`lattice_places`, each with the distance 0.043 mm and a heading drawn likewise)
    and a constant room of 0.02 mm (`side_room`, which is required): the nodes and pieces of
    a box of 3.2 mm, not square about the origin, are those of a
    box 1.5 mm larger on every side, in the part of the smaller box that lies more than 1.4
    mm inside it, to the last bit, and any two of them were made in the same order in both.
    (By rule the 24 rounds read at most 14 x 0.064 + 10 x 0.034 = 1.24 mm with this room,
    the second wave and a seed 0.08 mm more: 3.1. The 0.9 mm of version 2's wording was the
    measured reach, not the rule's.) Reported beside it, and not asserted: how far inside
    the smaller box the first difference lies.
15. `grow` with a barrier: no node lies where the barrier is 1 or more, but for nodes within
    the free steps of a tip and the fixed nodes. With a seam that is a band wider than
    `reach` through the square: no piece crosses it, and every tip that ended at it is
    recorded as ended or fused. (A fusion is held against what is barred at its middle
    alone, 3.1, 7.1, so a seam that is a line can be crossed, and no test asks otherwise.)
16. A tip that reaches its life where the bed below stands ends as "left the plane" and its
    end is among `dive_node`; where the bed below does not stand it goes on; a bed whose
    rules have no `dive` has no such end.
17. `resolve_crossings`: two pieces that cross get one node at the crossing (to 1e-12 mm)
    and are four pieces; ten chains across ten chains, each of pieces of 10 um and 25 um
    apart, get their 100 nodes, and no two pieces of the result cross; a piece that three
    others cross has its three nodes after two passes when the partner made first crosses
    between the other two, and after three otherwise (a piece is cut once in a pass, and
    only its first partner is tried); a piece that four others cross can keep a crossing
    without a node; a piece that is cut keeps its first node and its place in the list; the
    count returned is the number of nodes made.
18. `split_junctions`: a star of five pieces with unequal angles becomes junctions of three;
    an exempt node keeps its pieces; the result is the same set of places and pieces when
    the nodes are given in another order. (Of two equal smallest angles the pair that stands
    first in the order of the pieces at the node is taken, so a symmetric star is not
    independent of the order, and none is tested.)
19. `chains` on a ladder, on a ring without a junction (one strand) and with held nodes
    (which cut strands); `faces` on a grid of 3 x 3 squares: nine faces of the known area and
    the outer one.
20. `regress`: a blind end goes back to its junction; a held end stays; a face of 500 um2
    loses its longest strand that is no bridge and whose two junctions keep three strands,
    and a face of 700 um2 keeps all; of two strands of one length the one with the least hash
    goes (pinned); a fixed vessel stays.
21. `grow_bed` on a square of 1.2 mm with one feeding and one draining place: every node with
    one piece is held; no junction of four or more off the places; `Bed.factor` is 1
    farther than 0.30 mm along the bed from every place, and along a way to the draining
    place no piece has a smaller factor than the pieces that drain into it; a piece on such
    a way runs towards the draining place (`Bed.a` is its end farther from it); no node of
    the bed (`Bed.of_place` false) is a place, and every place to which a piece came has its
    node in `Bed.place_node`.
22. The length per area that `grow_bed` leaves on a uniform square for 26.9, 23.6 and 21.7
    mm/mm2 asked with the rules of the three beds: three numbers that are measured once on
    the code that passed the reference test and pinned with +-3 %. The test catches a change
    of the grower; the numbers are no targets (the drives were set with places and sleeves
    present). It is written in wave 3, when the reference test has passed.
23. Names: the name of a piece is the hash of the 1 um cell of its middle as it stands after
    the crossings are cut and the junctions of four split (3.1, steps 9b and 9d); the name
    of a strand the least of its pieces; two beds of one eye give different names for one
    place.
24. `beds` imports no module of the retina but `tissue`; a rule name that `GROW_NAMES` does
    not have raises `ValueError`; every name of `GROW_NAMES` is a name of
    `bed_params.PARAMS` (the test imports both; `beds` does not).

**nerve_fibre** (`tests/test_retina_nerve_fibre.py`; new, work package G)

25. `radial_capillaries` returns a `NerveFibreBed` whose pieces join its own nodes only,
    whose joins name nodes of the request or a piece of it with a share in (0, 1), with roles
    of (10, 11, 2, 3), each with its first end and a name, and whose `reach` is at most the
    halo less 0.15 mm; a venule that ties an end to a draining node has the pathway -1, an
    arteriole the pathway of its feeding node.
26. The candidates of a tile are the same in every box (pinned for one tile); no capillary
    where the layer has 17.9 um or less, none within 0.5 disc radii of the centre of the
    disc; of two candidates that stay, neither lies inside the ellipse of the other with a
    lower mark; a capillary has at least 8 points and both ends joined or tied; no end joins
    a node that the request does not list (no place); the names of pieces and joins are
    those of 3.6, item 4, and no two of a bed are equal.
27. A generator that returns an empty bed gives a valid network without a piece of bed 0:
    the bed can be exchanged behind its interface (written by H2, wave 3).

**wiring** (`tests/test_retina_wiring.py`; new, work package D; the halves of 30 and 34 that
call `network` stand in `tests/test_retina_capillaries.py` and are H2's)

28. `eye_plan` on a hand-made tree (a trunk that forks twice): terminals, twigs and their
    topmost rows by the definition of the head (the twig of a terminal under a fork with a
    chain of three rows is the three rows, and the fork is not part of it); on a grown eye:
    the flows of the arterial rows add up at every fork to 1e-12 of the flow and to
    *blood_flow* at the roots; no flow of a pathway is negative; no two pathways have one
    name; `pathways` stands in the order of the rows of its terminals; the beginning of a
    pathway whose kind holds no D is its terminal.
29. On three grown eyes together: the venous kinds drawn have their shares within 0.04 of
    the table of section 4 (the plan, item 4) before the rule of cover, and 0.21 +- 0.04 of
    the arterial pathways are "I"; after the rule of cover every venous terminal lies within
    `deep_cover` of the terminal of a pathway whose kind holds D; every beginning of a
    collecting venule lies within `collecting_from_terminal` of its terminal.
30. No field enters the plan: two plans of one eye are equal (D); `plan.table` and
    `plan.pathways` are the same bytes before and after two calls of `network` with that
    plan (H2, wave 3).
34. The interface of section 4: a `drawn_rule` that leaves out every row under 8 um of lumen
    and returns the columns of 1.1 gives a plan whose table lacks those rows and whose
    terminals and twigs are those of the table that is left (D); `network` builds a valid
    field from it (H2, wave 3). A rule that returns a row before its parent, or a row wider
    than the row of its `segment`, raises `ValueError`.

**the drawn table** (`tests/test_retina_drawn_table.py`; new, work package M; the six tests
that the comparison of section 4 names, 67 to 72, then 73 and 74)

67. **Kept segments are complete** (the drawn table, `stems` = 1; fovea and small fixture).
    Every row of the node table whose average lumen (section 4, the rule, step 1) is
    `keep_um[1]` = 23.5 um or more (0.485 mm2 of flow and more) and whose segment lies
    inside field and margin is in the network over its whole length: the pieces whose
    `tree_segment` is that row lie on its segment (1e-9 mm), sum to its length (1e-9 mm),
    and have its radius and its type exactly.
68. No piece of a stem (role 1) has 23.5 um of average lumen or more: 2000 x radius over the
    calibre factor of its type is below `keep_um[1]` for every one.
69. No piece of a stem is wider than the row of the node table on whose segment it lies
    (`tree_segment`), nor than the drawn piece on which it hangs.
70. No drawn piece crosses a drawn piece of its kind in the plane without a node (arteries
    among themselves, veins among themselves), in what is saved.
71. Two fields of an eye hold the same pieces with the drawn table: test 50, on the fields
    that the comparison of section 4 used (3 mm at the fovea; 4 mm about (0.5, 0); 3 mm
    about (0.137, -0.291); 3 mm at the fovea in 6 mm at the fovea), with `stems` = 1 whatever
    the default.
72. The same bytes with the drawn table: test 52 with `stems` = 1 whatever the default.
73. **The key of a stem's tip.** With a `drawn_rule` that returns the rows of `drawn_table`
    in another order (three orders: the stems last to first; all rows of stems reversed and
    ahead of the kept rows; every row but the terminals reversed; every row still after its
    parent): the pathways, matched by the places of their terminals, have the same names,
    the same number drawn for the kind and the kind as that number gives it, and the same
    share and direction drawn for the beginning, bit for bit; with the terminals in their own
    order the kinds, the widened and the beginnings as the plan holds them are the same too.
    (The prototype of the design keys the kind of such a tip by its row number and fails
    this: section 4. Reworded by 9.0, entry 14: as first worded, 'the same kinds and
    beginnings' in any order, the test cannot hold, because 6.3, item 9, goes through the
    venous pathways in the order of the rows of their terminals.)
74. With the reference files present: `wiring.drawn_table` on the cached eyes 6001 to 6003,
    with the reference layers of 8.1, is the table that the prototype of the design makes
    (`dissolve.apply`, at its defaults), row for row: place within 1e-12 mm, radius within
    1e-15 mm, flow within 1e-12 of it, parent, type and site equal; `role` is 1 exactly
    where its `stem` is true, `segment` is its `origin`, `along` its `along`, and `node` is
    the row of the node table exactly where the row stands at the node of that row. And
    with `stems` = 0 the drawn table is the node table, column for column and bit for bit.

**places** (`tests/test_retina_places.py`; new, work package H1)

31. `dead_branches` on hand-made graphs: a loop between a node of an artery and a node of a
    vein stays; a branch on one node goes; a part joined to arteries only goes; an island
    goes; a loop on one node goes; a branch wider than the reach stays and is in the record;
    a piece of `stays` (the bed of the nerve fibre layer) never goes and is part of the
    graph. Where the graph library `networkx` is installed (`pytest.importorskip`), on the
    graph of the fovea fixture before the removal: the strands of the live block are those
    of `networkx.biconnected_components` (written by H2, wave 3: it needs the fixture).
32. `bare_terminal_ties`: a bare terminal with a node of bed 1 at 0.05 mm and a node of bed 2
    at 0.02 mm is tied to bed 1; without a node of bed 1 within 0.08 mm, to bed 2; of two
    nodes at one distance to the one of the smaller x; a node on which no piece stands is
    no end of a tie; a terminal with no node in reach is listed and stays bare; a tie runs
    from the terminal on an artery and to it on a vein.
33. The places of a field (on hand-made plans and fields in wave 3; on the fovea fixture when
    H2 has it): none in a sleeve; a feeding and a draining place on twigs are at least
    `apart` from each other unless one is the last of its pathway; every landing lies
    farther than 0.10 mm from every draining place of the deep bed; the nodes of a collecting
    venule are at most 10 um apart, and its radius rises from 0.8 x 0.5 x lumen x `v3` at
    its beginning to 0.5 x lumen x `v3` at the foot in a venule of two pieces or more (one
    of a single piece has the first); a pathway whose terminal lies within 1.02 disc radii
    has the kind "S"; a place on a twig has 4 free steps, and 5 where the sleeve number of
    its node passes 8 um; no place of the intermediate or of the deep bed is a port.

**fields** (`tests/test_retina_fields.py`; new, work package F; 35 is A's, in
`tests/test_retina_bed_params.py`)

35. `bed_params.parameters`: a name that the dictionary does not have, a word for a number
    and a list of another length raise `ValueError`; every default is a number or a flat
    tuple of numbers; `fields.PARAMS` and `capillaries.PARAMS` are the same object (waves 2
    and 3). The import order of 1.1 holds, read from the syntax trees of the modules: no
    module imports one below it in the table, `beds` imports nothing of the package but
    `tissue`, `wiring` does not import `fields`, and `bed_params` imports nothing of the
    package (the part for each module is added with the module).
36. `drawn`: pieces of at most 12 um on the segments of the drawn table (1e-12 mm), the
    nodes of the box in the order of 3.4, rule 1 (the rows that are an end of a segment both
    of whose rows lie in the widened box, in the order of their numbers; then the points
    between, segment after segment, on a segment from its row towards the parent); the depth
    before crossings is `Layers.vessel_depth`; at a crossing with the artery on top the vein
    lies lower by both radii and 2 um at the crossing point, and the reverse with the vein
    on top; `artery_on_top` reads the same number for a crossing in two boxes.
37. Sleeves on the fovea fixture (on a hand-made plan in wave 2): a node of an artery of 20
    um and more whose lower wall is within 30 um of the sheet and that lies more than 150 um
    outside the declared outline has a sleeve of its radius plus the clearance of the eye
    times 0.4 to 1.6; none on an artery of 12 um and less, on a twig of 15 um and less, on a
    vein, within 50 um of the outline. `Drawn.sleeve` is the sleeve number of 3.3 on an
    artery whether or not it counts, and 0 on a vein; `Drawn.has_sleeve` is true exactly
    where the number exceeds the radius by more than 2 um.
38. Barriers: that of bed 1 is 1 or more inside the declared outline and inside 0.98 disc
    radii; those of beds 2 and 3 are 1 or more inside the declared outline + 15 um whatever
    the ragged edge says; a barrier is 0 farther than its band outside every edge; the
    direction out of an inner edge points away from the fovea.
39. `length` and `axis` read on the lattice of 20 um at absolute coordinates: two places of
    one cell read the same numbers, a place reads the same numbers in two boxes, and a
    place beyond the padded box reads the border cell.
40. `intermediate_depth`: every node lies between the two limits of 3.2, step 8, where the
    blend is 1; the level along a strand is the same whichever end is called the first; a
    strand changes its level within 25 um of a junction and nowhere else.

**capillaries** (`tests/test_retina_capillaries.py`; new, work package H2)

41. `validate` passes on every fixture; roles, kinds and beds as in 1.3.
42. The pieces of the roles 0 and 1 lie on the segments of the node table (1e-9 mm) with the
    radii of the drawn table, carry `tree_node` and `tree_segment`, and cover all of the
    length of the drawn table in what is saved; role 1 exactly on the rows of stems, and
    none with every row drawn.
43. **Every vessel on a way.** In the fovea and the small fixture, with the network cut to
    the field proper: no blind end of a vessel that is not drawn, no part without a drawn
    vessel, no vessel on no way from a drawn artery to a drawn vein, no part joined to one
    side only (H9 as counts that must be 0, by the measuring functions that work package L
    adds to `capillary_anatomy`); the terminals with nothing at them (E1) are exactly those
    that `meta["removed"]["bare_terminals"]["left"]` lists; in what is saved, no node
    farther than 0.02 mm inside the saved square has one piece, but for the terminals and
    the roots of the drawn table.
44. **The ring** (fovea fixture, and a 1.5 mm field at the fovea of an eye whose chain has
    fewer than 180 nodes: about one seed in three has one, and the second eye of test 51 is
    chosen so): the fixed capillaries of the
    chain, with the parts into which courses and crossings cut them, are one closed chain;
    every node of the chain lies within 6 um of the declared outline, measured along the
    direction from the fovea (2.4, item 3: the chain is laid 1.5 um outside it and the
    waviness adds the rest; 4.11 um in eye 6002 of the prototype); a piece of role 8 that
    is not of the chain lies within `ring_depth` of the outline; no node of a piece that is
    not drawn lies more than 3 um inside the declared outline.
45. **The sleeve holds** (fovea fixture): beside its drawn arteries of 20 um and more the
    capillary length of bed 1 within 20 um of the wall is below a fifth of the plateau (the
    target is a tenth; the test is there to catch a sleeve that leaks), and beside its drawn
    veins the bed reaches half of its plateau within 10 um of the wall.
46. **Depth**: every node of bed 2 lies inside the thickness of the bed where the blend is 1;
    a vessel between beds lies between the depths of its two ends; no node lies above the
    inner surface less its radius; `z_ilm` is 0 at every grid point.
47. **Flow** (`flow=True` on the small fixture; work package K, in
    `tests/test_retina_capillaries_flow.py`): the same nodes, pieces,
    lumens and labels as without it; every piece has a finite flow or belongs to a part that
    the description lists as not solved; at every node of the solve other than a root the
    flows balance to 1e-7 of the throughput, and the largest imbalance is
    `meta["flow"]["largest_imbalance"]` (F1; 1.5e-9 was measured, and `hemo.solve` documents
    4e-10 to 1e-7 by the conductances it is given; on fields other than the small fixture the
    ends of a piece shorter than 0.1 um are held to 1e-5, by 9.0, entry 14: the flow of a
    piece of a few nanometres is the last digits of two pressures); `speed` is the flow over
    the lumen;
    `meta["flow"]` has the keys of 1.3, the note among them.
    (Amended when the port was fixed, 5 December 2026: the format holds these keys itself,
    `interchange.DESCRIPTION_KEYS["flow"]` with `SOLVED_FLOW_KEYS`, `ROOT_KEYS` and
    `UNSOLVED_KEYS`, and `validate` refuses a description that says its flow was solved and
    lacks one of them; and the first of the two tests that work package K left unwritten is
    written: the four files of the small fixture with its blood are byte for byte the same
    from two processes that hash their text otherwise.)
48. **Another numerical environment** (version 2's test 48): with `NPY_DISABLE_CPU_FEATURES`
    set to drop AVX-512 where the processor has it, the small fixture has the same rows,
    places within 1e-9 mm and lumens within 1e-12 mm. Skipped, not passed, where the
    processor has no such feature. It has never been run on this pattern (1.2, rule 3).
    (Amended when the port was fixed, 5 December 2026: the test hands the other process the
    eye that this one grew, so it holds what one node table gives in two environments: a
    few nodes of ten thousand. Where the eye is grown in the other environment too, its
    node table can have a node more or fewer and the beds about it differ in a few nodes of
    a thousand: for the field of 1.5 mm of eye 31337, 146 and 137 of 46,400 nodes without a
    partner, the farthest 0.035 mm away, 193 and 184 pieces alone and 34 other lumens. No
    test holds that case; `python -m reference.other_environment --eye SEED` measures it.)
49. A plan and a `layers` argument of another model raise `ValueError`; a parameter name
    that `PARAMS` does not have raises; `eye_layers(state)` describes itself as
    `Layers.of_state(state)` does.
56. `network` reads and advances no generator: the growth state, the node table and the
    state of numpy's global generator are the same before and after a call.
57. No module of this work makes a generator or leans on a library that the package does
    not require: the sources of `tissue`, `layers`, `bed_params`, `beds`, `wiring`, `fields`,
    `nerve_fibre`, `places` and `capillaries` hold no `default_rng`, `RandomState`,
    `Generator` or `random` module, and no import of `networkx`.
58. **A pinned eye of the package.** For the small fixture: the hash of what is whole (the
    names of the strands, roles, beds, kinds, the pairs of nodes by their places rounded to 1
    nm) equals a pinned number, and places and lumens agree with a stored table to the
    tolerances of 1.2. It catches a change of the pattern in the draws that the reference
    test feeds in from outside (traits, kinds, crossings, courses, waviness, the candidates
    of the nerve fibre bed). It is pinned once more, and said to be, when work package M
    changes the default of `stems`.
59. The layer grid holds the eleven surfaces in their order at every point, on whole
    multiples of 0.02 mm; the description has its fourteen keys and `drawn`; `removed`,
    `flow`, `parameters` and `provenance` have the keys of 1.3, and the description comes
    back from a JSON file as it is (no tuple, no numpy number); `pathways`,
    `collecting_venules`, `crossings`; `outline_mm` is there exactly when a piece of the
    ring is saved.
60. **Fields that nobody has built.** `check_field` accepts the four standard fields of 1.1,
    a 6 mm field on the disc and a 12 mm field at the fovea, and raises `ValueError` for a
    field at (13, 3) and for a 12 mm field centred between fovea and disc. `network` of the
    disc-edge fixture and of the temporal fixture runs, passes `validate` and the tests 42
    and 46, writes `to_fine_edge`, has pieces of the beds 1 to 3, has no node of these beds
    more than 10 um inside 0.98 disc radii of the centre of the disc, has pieces of bed 0 in
    the disc-edge fixture, and its description lists the terminals that stayed bare. What
    these fields look like is for the report of work package I to measure; the test holds
    only that they can be built and are valid.
61. **A local change** (1.1, untested with the grown pattern): with a subclass of `Layers`
    whose `bed_length(3)` is 0 inside a disc of 0.3 mm, `network` runs, passes `validate`,
    and has no piece of bed 3 within 0.2 mm of the centre of that disc. If the pattern cannot
    meet this, the sentence of 1.1 that offers such a subclass is withdrawn with the test.
66. **A simulation's numpy.** Vivarium sets numpy to raise on floating-point events for the
    whole process. The small fixture built under `numpy.errstate(all="raise")` is the small
    fixture, byte for byte. (One small field of the prototype builds the same tables with
    numpy raising: passed on from a review of this text and not run again, unverified;
    `v3/review_builder/checks/r08`.)

**targets** (`tests/test_vnv_capillary_anatomy.py`; built, changed by A and by L)

62. Every measuring function reads the roles by their new numbers: on a synthetic network
    with one vessel of every role, capillaries are the roles 7 to 11, the ring is role 8, the
    drawn vessels are the roles 0 and 1 (A). `removed_share` returns
    `meta["removed"]["saved_share"]` and None where the description has none.
63. `TARGETS` holds the rows of section 7 (H4 and J1 gone; A6, D6, E1, E3, F1, G1, G3, G4,
    H1, H3, I3 in their new words; the rows of 7.2 but N1; G5 to G8 of 7.3), each with its
    kind and with measuring functions that exist, and no target is marked as a condition of
    one design (the rows of 7.1: A, wave 1; the others: L, wave 2).
75. Every measuring function that work package L adds or defines anew (9.2), on a synthetic
    network drawn by hand whose answer is known, as the base holds its functions; a place
    that the network does not hold is refused with a `ValueError` that names place and
    field.

**the simulation and the package** (work package J)

64. `tests/test_packaging.py` as it is: every import of the new modules is a declared
    requirement, the report command starts; the configuration defaults of the component are
    generated from `layers.LAYER_PARAMS` and `bed_params.PARAMS`, and a name that neither
    has raises at setup.
65. A `simulate run` of a specification that asks for one field writes four files that
    `interchange.load` reads and `validate` passes; a run of the shipped specification,
    which asks for no field, writes the files that it writes today and no other.

**What became of the tests of version 2.** Built on the base and kept: 1 to 16 (tissue,
layers, hemo), 34 (as `interchange.validate` and here 41), 54 (the measuring functions on
synthetic networks). Kept under a new number: 35 (42), 36 and 37 (43), 39 (44), 44 (49), 45
(52), 46 and the first half of 38 (47), 41 (46), 47 (50), 48 (48), 50 (60), 51 (61), 52 (45),
53 (59 and K1 in the report), 30 (30), 28 (29), 29 (28), 26 (35); 11 and 5 are extended to
the new modules as 56 and 57. Struck with the rules they tested: 17 to 20
and 22 (the honeycomb and its sleeve of empty cells), 21 (sheets of the nerve fibre bed of
version 2's 3.6, which comes back with that text), 23 (the cut by flow: the cut of section 4
is held by the tests 67 to 69), 24 (the outline that vessels move), 25 (kinds of cells), 27,
32, 33 and 43 (the lattice of places and its ties), 31 (a node table in another order: the
plan reads the order of its rows, 6.3; what must not hang on a row number is held by test
73), 38 in its second half (the law in every piece is `hemo`'s own test), 40 (H1, H2 and G4
as counts that must be 0: they are not 0 in this pattern, and the raised inner surface is not
carried), 42 (junctions of the places), 49 (replaced by 58 and by the reference test), 55
(replaced by the comparison in the report of work package I: the package's measuring
functions on the prototype's networks beside the measurers' numbers).

## 9. Work packages: the port

### 9.0 How the port is cut

The prototype is 4,303 lines in ten files (`hashing.py`, `tissue.py`, `layers.py`, `plan.py`,
`beds.py`, `sprout.py`, `bedgrow.py`, `wire.py`, `field.py`, `assemble.py`), written to be
measured. The port puts its rules into the modules of 1.1, typed, checked and tested, on top
of the base (branch `wip/capillaries-base`, commit 6acab4b). `v3/port_map.md` lists every
function of the ten files with the function of the package that holds it, or the reason why
it is not ported. Two things are ported from other code: the measuring functions of the
pattern and the solve from the code of the second measurement
(`round3/judging/anatomy_b/code`; work packages L and K), and the drawn table of section 4
from the prototype of its design (`macula/dissolve/proto/dissolve.py`; work package M).

A package is briefed with its entry in 9.2, the sections that the entry names, the rows of
`port_map.md` for the files it ports, and the public names of 1.1; the entry says what else
it needs.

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

**Where this text departs from the code all the same**, each a decision of this text and each
without effect on the three networks of the reference test:

- the distance rho of the rules of the fovea is a number of the eye where the code has the
  constant 1.3 mm (3.2, step 1);
- a thin drawn vessel at the rim of the disc sinks over `large_from_disc` = 0.3 mm where the
  code has a step (`Layers.vessel_depth`, built; 9.1);
- names are hashes where the code counts: the strand of a vessel between beds, a pathway,
  the pieces and joins of a radial capillary (1.3, 3.6);
- a terminal without a tissue site is named by the node of the segment on which it lies,
  never by a row number (1.3; section 4);
- `side_room` of `beds.grow` is required: the code's two fixed distances for a caller that
  gives none (`branch_room`) are not carried (A.3);
- the layer grid lies on whole multiples of 0.02 mm, and the files are those of the format
  (1.3);
- the solve of flow is the measurers', not the prototype's own (5.4).

The role of the ring is no such place: step 9h of 3.1 is ported as it runs, with the grown
capillaries that it marks where a chain is short, and a question for the owner (10).

**Waves.** A package is one branch on top of the base. Packages of one wave are built side
by side and merged together; a wave is merged when its own tests pass and the suite of the
base still does. No two packages of a wave write one file. From wave to wave a file changes
hands: `vnv/capillary_anatomy.py` with its tests goes from A to L, `beds.py` with its tests
from B to E, `wiring.py` from D to M, `capillaries.py` from H2 to K; and the parts of H1's
tests that read the fovea fixture are written when H2 has the fixture. Four builders can
work in the first wave, four in the second (and the builder of C goes on), two in the
third, three in the fourth.

| Wave | Packages | Merged when |
|---|---|---|
| 1 | A (the base amended, the parameters), B (the grower), C (the reference harness, first part), D (the plan of an eye) | tests 1 to 20, 24, 28, 29, the plan halves of 30 and 34, 35 (the dictionary), 62; the substitution run of B |
| 2 | E (one bed from fields), F (what the beds read of an eye), G (the nerve fibre bed that is carried), L (the measuring functions of the pattern); C goes on | tests 21, 23, 25, 26, 36 to 40, 63, 75; the substitution runs of D and E |
| 3 | H1 (the places of a field), H2 (one field) | **the reference test Q1 to Q6 on three eyes**; tests 22, 27, 30 to 34, 35 (the import order), 41 to 46, 48 to 61, 66; the substitution of `wire._no_blood` |
| 4 | K (the solve), M (the drawn table of section 4), I (calibration check and report) | tests 47, 67 to 74; the report runs and its tables are read by the owner |
| 5 | J (into the simulation, documentation) | tests 64, 65; the documents |

**The first commit of wave 1** is the builder of A's: `bed_params.py` with the whole second
table of the appendix, and in `tissue.py` the hash functions with a name as key, `rehash`,
`normal_of`, `cell_names` and the stream table. Everyone else builds on it, so that no
package carries a dictionary or a hash of its own. Until it is there (a day) the others
import the prototype's `hashing.py` through one line of their module, which returns the same
numbers for the same stream numbers (checked, `v3/checks/c04_layers.py`).

**Substitution: an early judge for the packages of the first two waves.** The prototype calls
most of its functions through their modules, so a test can put a function of the package into
the prototype's place and run the prototype: with `sprout.matern_seeds`, `lattice_sites`,
`grow`, `resolve_crossings`, `split_junctions`, `chains`, `faces` and `regress` replaced by
adapters round the functions of `beds` (B, wave 1), with `field.grow_bed` replaced by an
adapter round `beds.grow_bed` (E, wave 2), with `field.eye_plan` replaced by the plan of the
package with the reference draws (D; in wave 2, when C has `ReferencePlan`), with
`wire._no_blood` replaced by `places.dead_branches` (H1, wave 3) and with every function of
`hashing` replaced by `tissue`'s (A), the prototype must still save the reference network of
the eye (Q2 to Q5 of 8.1). An adapter translates arguments and results and holds no rule;
every adapter of a function that takes a box turns the box (9.1). The functions inside
`field.build` (the fields of F, the places of H1) are closures and cannot be replaced; they
are held by the stage records, and at the latest by the reference test of wave 3.

**Decisions of the coordinator after the port was launched** (written into this text at 04:17 UTC
on 4 December 2026, so that every package that reads 9.0 has them; where they differ from a
sentence elsewhere in this text, they hold).

1. *The two noises of the waviness* (streams `warp_x`, `warp_y`): the table of 6.1 holds. Each
   is one noise made with `tissue.waves` without a component. The sentence that a noise without
   a named component has component 0 is about the noises that the prototype made with
   `hashing.Noise`.
2. *Another numerical environment.* Work package A measured what rule 3 of 1.2, test 48 and
   risk 14 only supposed. The prototype as it is, with numpy's AVX-512 code paths switched off
   (`NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`), saves another network in all
   three reference eyes: 2 to 4 nodes more or fewer of about 140,000, and 18 to 82 nodes
   farther than 1e-9 mm from every reference node, by up to 0.03 mm. A wave vector computed by
   the C-library formula of 6.1 (off by at most 5.4e-16 of its size) does the same. Growth
   turns a last digit of a noise into another course of a few capillaries; the difference
   stays local. So:
   - **The port keeps the arithmetic of the prototype wherever a number enters growth**, as
     `tissue.waves` with a component now does (numpy over all waves, operation for operation).
     The reference test is the judge of the port, and it judges bytes in the environment in
     which the reference networks were made (this machine: numpy 2.4.6 with its X86_V4 code
     paths).
   - **Q1 (the bytes) is asked only in that environment.** The reference test finds out where
     it runs by a probe (the wave vectors of one stream of eye 6001 against their stored bits)
     and skips Q1 with that reason elsewhere. Q2 to Q6 are asked everywhere; where the
     environment is another, with tolerances that the reference harness measures by running
     with the AVX-512 paths switched off and sets at three times what it finds, each stated
     beside its test.
   - **Test 48 is worded anew**: in another numerical environment the small fixture has the
     same number of rows within one in a thousand; every row that has a partner within
     1e-9 mm has that partner's labels and its lumen within 1e-12 mm; the share of rows
     without a partner is reported and stays under three times what is measured when the test
     is written.
   - **No test of the repository may fail for want of AVX-512 or for another numpy.** A test
     that pins a bed pins what does not hang on the environment (as the pinned beds of
     `tests/test_retina_beds.py` do, which pass with the code paths X86_V4 and X86_V3 switched
     off), or it is skipped outside the reference environment with a reason that says so.
     Every package from here on runs the tests of its own files a second time with
     `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"` and reports what it saw.
   - **The documents will say** that the bed of a seed is the same on one machine and
     numerical library, in every field and every process, and can differ between machines in
     a few nodes of ten thousand; they promise nothing more.
   - **No rule of the pattern is changed for this before the checkpoint.** After it, a package
     of its own looks for the operations that carry the difference and for the cheapest way
     to make a bed the same on every processor, or shows that there is none.

3. *More decisions, written into this text at 05:50 UTC on 4 December 2026 after work package D
   (the plan of an eye, `retina/wiring.py`) returned.* D measured what the text supposed, and I
   checked the first three on eight eyes of the coarse plexus (seeds 11 to 18). Where a sentence
   elsewhere says otherwise (section 4; 1.1; 8.1; 9.2 D; tests 34 and 73; 6.3, item 9), these hold:
   - **The rows of a node table are not in the order of its trees.** About one row in five
     stands before its parent (8,190 of 40,171 in the coarse eye of seed 11). So 'every row
     after its parent' is asked of no table. A drawn table keeps the rows that it takes from
     the node table in the order of the node table; what is refused is a parent that is no
     other row, and a row that is its own ancestor. No code of the package may assume that a
     parent stands before its child: whoever needs a tree from the root down goes by levels.
     Tests 34 and 73 ask for those two refusals in the place of the order.
   - **The bounds of a drawn table hold to rounding**, with the slacks of `wiring.py`, which
     every later package uses and none tightens: the flow of a row is not above that of its
     parent or of the row of its segment by more than 1e-9 of it (the node table itself passes
     its parent's flow by about 1e-16 of it in one or two rows of about one eye in four); a
     row that stands at a node of the node table is within 1e-9 mm of its place; a row at no
     node is within 1e-9 mm of its segment; a lumen is not wider than that of the row of its
     segment by more than 1e-12 of it.
   - **The cut of test 34** is 15 um of lumen. A cut at 8 um leaves out nothing in most eyes
     (the thinnest row of the eight eyes has 7.8 to 9.4 um).
   - **`warp` rounds nothing.** Its two noises are read at the place as it is given; the
     caller multiplies by `warp_um` and the share of the node. `artery_on_top` takes the 20 um
     cell of the crossing point rounded to 1 nm, and the side of the disc from x as it is
     given; `course_draws` takes the 1 um cell of the place.
   - **A terminal is a row with a parent and no child.** A root without a child is no
     terminal and hands its blood to nobody (the prototype's `children == 0` made it one; no
     eye has such a root). A table whose arterial roots hand no blood to a terminal is refused.
   - **The order in which the moves of near beginnings are summed** (6.3, item 9) stays the
     one in which scipy's k-d tree lists its pairs, as the prototype has it, because the
     reference test asks for the prototype's bytes. It is a third order that enters a plan
     (it reaches the last digit of about one beginning in a few thousand) and goes, with the
     numerical environment, to the package on determinism after the checkpoint.
   - **`EyePlan` as D built it is the interface**: the constructor with the arguments of
     `of_eye`, the public attribute `params`, and `_kind_draw` and `_begin_draws` as the two
     methods that a subclass overrides, each called once with all terminals. The start of
     `ReferencePlan` is the class `Fed` of D's two scripts outside the repository
     (`port_d_work/against_the_earlier_plan.py`, `substitute_plan.py` in the scratch
     directory).
4. *The reference test and decision 2.* Work package C was built before decision 2 was written,
   and its note says that Q1 fails on another processor. That is not what stands: **Q1 is
   skipped outside the reference environment, by the probe of decision 2, with a reason that
   says so, and never fails there.** Whoever next touches `tests/test_reference_prototype.py` or
   `tests/reference/` (the integrator of this wave, or work package C2) writes the probe and
   the skip if they are not there, runs the file with
   `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"` and reports that nothing fails.

5. *What the first wave passed on, decided at 06:44 UTC on 4 December 2026* (the integration of wave 1b
   is merged at 75afa43 and took decisions 2 and 4 in: a probe in `tests/reference/sources.py` finds the
   reference environment, and outside it eleven tests are skipped and none fails):
   - **The noise of the bed that is carried** (stream `nfl_wave`): the table of 6.1 holds, as it did for
     the waviness. It is one noise of 0.12 to 0.5 mm made with `tissue.waves` WITH component 0. The
     prototype made this noise with a seeded generator, so it is new tissue in the package under either
     reading, and the reference test feeds the prototype's bed in (`reference_nerve_fibre_bed`).
   - **`a1` in step 9g of the growth** is a parameter of the beds (`bed_params`, 5.3: 1.22 capillary
     lumens), not a rule of a tip. The function that needs it takes it as an argument from the parameters
     in force; `GROW_NAMES` keeps its 52 names. Should work package E have added it to the list, the
     integrator of the wave takes it out again.
   - **`moved_by_vessels`**: the format stays as it is and does not ask for None (another design may move
     the outline); what the package writes is None, and a test of H2 holds that.
   - **The ten rows of `TARGETS` that are worded for the grown beds while their functions measure by the
     earlier definitions** are work package L's: L makes function and wording one, row by row, and says in
     its report which of the two it changed and why. No target value changes without a line in that
     report.
   - **The substitution run of B** is two runs, not one of eight functions (`faces` is called by `regress`
     alone): seven functions on each of the three reference eyes, and `chains` with `faces` under the
     prototype's own regression on eye 6001, as the integrator wrote it into
     `tests/test_reference_prototype.py`. 9.0 and 9.2 B are to be read so.
   - **`life` of a tip in the deep bed** is (10, 26) in the prototype and (12, 30) in the package, which has
     one pair for all beds. Nothing reads it there (the dive of the deep bed is 0), so it stays one pair;
     the test that exempts it exactly where the dive is 0 stands.
   - **For after the checkpoint, nothing to do now:** the rule that the regression weighs length and hash
     (6.3 item 5 against 3.1 step 9c), the border of the occupancy, where the reference lives for good, and
     the parameters of `params.json` that are held to the prototype by no test yet (about 110 of 164) go to
     the review of the port.

6. *What work packages E and F passed on, decided at 09:04 UTC on 4 December 2026* (E: `beds.grow_bed`, merged
   state wip/port-e 93b77b6; F: `retina/fields.py`, wip/port-f 88c27c8; with the package's function in the
   prototype's place, E saves the three reference networks bit for bit; F to the last digit of a depth):
   - **The layer model computes in the prototype's order of operations** where a number of it is saved or
     enters growth (decision 2). F found that four functions of `layers.py` (`vessel_depth`, `bed_depth(1)`,
     `blend`, `bed_length`) take the same numbers in another order, and that this alone keeps the depth
     column, and through the sleeve numbers two nodes and four lumens of eye 6003, from the prototype's
     bytes: Q1 cannot hold without it. The recipe is F's class `InItsArithmetic` (scratch directory
     `port_f_work/common.py`): `nfl - 2 * radius - cover` and `(2e3 * radius - 20) / 40` in `vessel_depth`;
     `1e3 * thickness` where the package divides by 1e-3, in the level of the sheet and in the blends;
     `plateau * density * density_bed * fall * rise ** power`, with `sqrt(exp(-2 x))` for the fall of bed 2,
     in `bed_length`. **The integrator of wave 2 makes this change in `layers.py`**, with a test that holds
     each of the four to that arithmetic bit for bit, and reports that the layers of the seed that are held
     as they are (`THE_LAYERS_OF_THE_SEED`) still hold to their tolerances and that no other test of the
     layer model moves. Then F's substitution saves the three reference networks byte for byte, which the
     integrator shows.
   - **What F holds against the prototype goes into the repository with C2**: a reference plan and reference
     layers in `tests/reference` (F's `Fed` and `reference_layers` of `port_f_work/common.py`, and its
     adapters `against_the_prototype.py` and `substitute_fields.py`, are the start), so that `fields.py` is
     held to the stage records of the drawn pieces and of the sleeve numbers by a test and not by a script.
   - **`near_fovea` and `large_from_disc` stay as the specification has them** (the widest of the three
     lines + 0.75 mm; 0.3), although the prototype's code has 1.3 mm and no such limit: no reference field
     is touched by either (F measured it), and both differences are named in the documents as rules of the
     package that the prototype did not have.
   - **`lumen_clip`**: `grow_bed` keeps the two limits of a strand's own number as constants of its module,
     as the prototype has them, up to the checkpoint. The table of parameters must not name a reader that
     does not read: after the checkpoint `grow_bed` reads `lumen_clip`, with a test (review of the port).
   - **Two places at one point** (a drawn artery and a drawn vein at one point of the plane are one node to
     a bed; 24 to 27 pairs in the superficial bed of each reference eye): carried as the prototype has it
     up to the checkpoint. What it does to the wiring and to the blood goes to the review of the port, with
     the count of capillaries that stand on a vein where they were to leave an artery.
   - **For H1 and H2, facts of the merged modules:** the name of a piece is a hash of the 1 um cell of its
     middle and is NOT unique (12 to 50 pieces of about 80,000 per bed share one): number strands with
     `beds.chains`, never by the name alone. A piece of `Drawn` runs from the side of its row to the side of
     the parent; a piece of a network runs the other way (3.4 rule 1): H2 turns it when it writes. The
     prototype's `assemble.courses` reads the declared outline with `np.interp(..., period=2 pi)`, which is
     another arithmetic than `BedFields.outside(1, ...)`: where the bytes hang on it, H2 takes the
     prototype's. The tangent of a drawn vessel at its nodes is not in `Drawn`; `places` computes it from a
     and b. The second pass of the lowering (3.4 rule 4) changes nothing and stays.

7. *What work packages G and L passed on, decided at 11:04 UTC on 4 December 2026* (G: `retina/nerve_fibre.py`,
   wip/port-g cf869ac; L: the measuring functions, wip/port-l 102c66c, `TARGETS` with 72 rows):
   - **No row of the targets keeps a number that the package cannot measure again.** Where a value of 7.1 or
     7.2 was taken with a function that is not carried over, or with one whose answer hangs on the order of
     the rows of a table, the report of work package I (wave 4) measures the row again with the package's
     function on the eight development eyes, and the specification and `TARGETS` take that value, with a
     line in the report that names the old number and why it went. L found two such rows:
     *L2* (the rows of a bed) follows the order of the segment table as the measurers' code runs; it is
     measured with `from_both=True`, which gives one number in every order, and the stored 0.087 / -0.018 /
     0.066 goes. *H1*, the length of made vessels inside drawn lumens: the row keeps the function that
     exists (`inside_drawn_lumens`), and the 0.44 +- 0.15 mm per mm2, which is of a function that was not
     carried over, goes.
   - **F8 is of venous roots, counted with the margin** (`ties_against_the_flow(..., with_margin=True)`), as
     the measured 4.5 % was; L's wording stands. **B4**: both readings of 'the radius' stay as L ported them
     (from the foveal centre for 30 to 300 um, from the middle of the zone for the four bands), and the text
     of 7.2 says so. **E1** counts terminals, not every end of a drawn vessel; **A8 and A9** are of the ring
     0.5 to 1.4 mm. The other departures of L stand as built.
   - **G, the rule that is carried**: where the code and the text of 3.6 differ (item 3: the other candidates
     are looked for within 0.2475 mm; item 6: no end is tied unless the request has feeding and draining
     nodes), the code is the rule up to the checkpoint. The stated reach of 0.6875 mm is not a bound where
     ends are tied (up to 1.0 mm): H2 holds the halo to 1.0 mm + 0.15 mm for this rule, and test 50 says what
     it finds. All of it falls when the bed of D21 replaces the rule.

8. *What work package C2 passed on, decided at 12:10 UTC on 4 December 2026* (the harness of the reference,
   wip/port-c2 83f1dae; for the integrator of wave 2 where it still can, and for H1 and H2):
   - **The halo of the reference stays 1.0 mm.** The reference networks were built with the pinned halo, and Q1
     to Q6 are run with the pinned parameters: nothing that wave 3 builds may refuse them or build the
     reference field with another halo. What entry 7 says of 1.0 mm + 0.15 mm is the halo at which test 50 has
     to hold for the carried rule of the nerve fibre bed. Test 50 is run at the default halo and says what it
     finds for bed 0 there (how many pieces have no same piece, and how far inside what is saved they lie),
     and at 1.15 mm, where it holds. A difference at 1.0 mm that lies outside the field proper is reported
     and not repaired, and the default halo is not raised for a rule that is to be replaced.
   - **The rule of the nerve fibre bed through the interface is held by nobody yet.** C2 held the PROTOTYPE's
     bed through the interface (bit for bit on three eyes) and did not check that G's `radial_capillaries`
     returns the two joins of a capillary in the order of its ends, which the adapter needs. Whoever builds
     `capillaries.network` holds G's rule through the interface against the bed of the reference networks
     on the three eyes, as the part of Q1 that is bed 0, and says what differs. The names that C2 gave the
     pieces and joins of the reference bed are the reference's own and need not be those of G's rule.
   - **The tolerances of Q2 to Q6 outside the reference environment** are three times what C2 measured for
     the prototype itself without numpy's AVX-512 code (entry 2): at most 4 nodes more or fewer in an eye
     of 132,000 to 148,000; at most 85 nodes (0.62 in a thousand) without a partner within 1e-9 mm, the
     farthest 0.029 mm away; at most 107 pieces alone; at most 17 matched pieces with another lumen; Q5 on
     every matched piece. H2 writes them as shares of the nodes and pieces of an eye.
   - As built and accepted: `tests/reference/layer_params.json` pins the layer model's parameters for the
     reference (a parameter added to `LAYER_PARAMS` is pinned there as well); `substituted(seed, changed)`
     and `prototype(only=...)`; a `ReferenceLayers` that a plan of the reference asks for; no copy of the
     prototype's files in the repository (the reference stays in the cache, D19).
   - C2's warning stands for whoever touches `layers.py`: the arithmetic of the prototype in `vessel_depth`
     KEEPS the ramp of `large_from_disc` (the form is in C2's report); F's scratch class has a step there
     and fails the layers of the reference on all three eyes.

9. *What the integration of wave 2 passed on, decided at 13:14 UTC on 4 December 2026* (wip/capillary-port
   3b16165; for the integrator of wave 3 and for wave 4):
   - **One order of a box in the whole package: x0, x1, y0, y1** (`tissue.Box`). The measuring module has the
     other order in two public methods (`Network.held()` returns and `Network.holds(box)` takes x0, y0, x1,
     y1, from the code of the measurers), and a box about the origin read in the wrong order is a valid box
     that no check can catch. Work package I, before it writes its report, turns `held`, `holds` and every
     function of `vnv/capillary_anatomy.py` that takes or returns a box or a window to x0, x1, y0, y1, with
     their tests and docstrings, and holds with one test that a box which is not square about the origin is
     read alike by `tissue`, `fields` and the measuring functions. Until then whoever hands a box of
     `retina` to the measuring module turns it in the open, in one named line.
   - **A network says whose eye it is.** The format asks of `anat` for the disc, its radius and the fovea,
     while the measuring functions that follow a grader (`labelled`, `labelled_length`, `segments_kept`, the
     crossings) need the caliber traits of the eye and refuse a network without them. From the first network
     that the package writes, the description holds the whole anatomy of the node table, and `validate` asks
     of `anat` for `eye` with `caliber` and `vein_to_artery` as numbers above 0, with a test. H2 writes them;
     whoever has `interchange.py` in its wave adds the check (the integrator of wave 3 if H2 did not).
   - As integrated and accepted: the fall of the intermediate bed and `Layers.filled` moved with the four
     answers of entry 6; bed 0 of the layer model keeps its arithmetic; the harness feeds the rule of the
     nerve fibre bed the prototype's draws through three private names of `nerve_fibre.py` for the length of a
     block; the run with every adapter at once stays outside the repository, and the reference test of wave 3
     takes its place.
10. *A builder that finds work in its worktree* (written at 13:58 UTC on 4 December 2026). The worker of
    the session was restarted at about 13:54 UTC, while wave 3 was being built; the machine stayed up and
    nothing on disk was lost. A builder or an integrator whose worktree holds files that are not committed,
    or commits beyond the base of its wave, is the second one at that work: the first was cut and did
    nothing wrong. It reads `git status`, `git diff` and the new files before it writes, takes what is
    there as its own work in progress (it may be half written: a file can end in the middle of a function,
    a test can be red), checks it against its entry and goes on from there. It does not reset, stash, check
    out, clean or delete what it finds, and it does not write a file again from nothing because it did not
    write its first version. At 13:55 the worktree of H1 held `retina/places.py` and
    `tests/test_retina_places.py` (new), that of H2 `retina/capillaries.py` and
    `tests/test_retina_capillaries.py` (new) and a changed `tests/conftest.py`. The scratch folders of the
    first builders are `port_h1_work/` and `port_h2_work/` in the scratchpad; a number from them is no
    evidence until it is measured again. The same holds for whoever is cut later in this port.

11. *The order of the removal and the bed of the nerve fibre layer, and the bound (decision D23; written at
    16:24 UTC on 4 December 2026).* Decided after four reports: the judge of the mended removal (22 eyes that
    no rule was shaped on, 177 builds), the stage that built both mends together in both orders (eleven such
    eyes, 154 networks, on a copy of its own), and two checkers from outside of that copy (52 and 46 builds,
    with counters, a rasteriser and a blood solve of their own; neither found anything against the order
    taken here). It holds for the work packages that carry the two mends into the package after the
    checkpoint.
    (a) *The order.* Step 9: the removal of what lies on no way, with the bound of 1.0 mm, and with NO piece
        given as staying (the bed of the nerve fibre layer is not in its graph). Then the pattern's ties of
        bare terminals. Then step 10: the bed of the nerve fibre layer by rule 3.6 as amended (the mended
        bed), with `revive` off. Never the bed first and staying in the graph of the removal: with the mended
        bed that breaks 'every vessel on a way' (islands of the bed in three eyes and a bare tip in a fourth,
        of eleven). The bed first with its pieces among what may go is not taken either. It kept the rules in
        the fields built, but what it keeps beyond this order (12 to 15 mm of superficial bed per 6 mm field,
        1.1 to 1.3 % of that bed) is fed through links of the mended bed, a role that the bed's own judge
        asked to be switched off, and about half of its length runs below a tenth of its bed's mean speed
        (49 % and 54 % by two treatments of the arterial side, where the bed around has 16 %). What it would
        buy in a device's slab is small: 3.3 large closed spaces per 6 mm field and about 39 um of the largest
        circle; it lies halfway between the delivered pattern and this order, not at the delivered pattern.
        One decision about the ties of bare tips is untested under it.
    (b) *The bound.* `prune_reach` is 1.0 mm (in the copy: `dead_wide_reach`), `prune_small` 0.5 mm. The rule is
        applied once; the text says so, and says that what it leaves can be narrower than the bound. A
        `prune_reach` above the halo is refused with a `ValueError` that names both numbers.
    (c) *A bound is not the rule.* The removal returns for every piece whether it was left standing on no way,
        and its record holds the bound that decides (1.0), the widest branch that was taken out, and the place
        and width of everything that is left. A field whose record holds a piece left standing in what is
        saved, or within the reach of the bed (0.84 mm) of what is saved, is refused with a `ValueError` that
        names the field and the branch. None was met at 1.0 mm in 177 + 154 + 20 + 28 builds (widest branch
        seen: 0.76 mm in macular fields, 0.88 mm at the nasal edge of the fine tissue; one of 1.51 mm exists
        at the temporal rim). One test on a graph drawn by hand in which a cut leaves a branch wider than the
        bound. The reach is measured, not bounded by a sum: the test that the same field built with a halo of
        1.5 mm saves the same tissue stays.
    (d) *The text of the steps* is `octa/round3/both/judge/spec_steps_probe.md` as amended by section 5 of
        `octa/round3/both/check_copy/findings.md` (what the bed is handed and what it hands back; the second
        case of 'dead only because the box ends'). The sentence of the removal's amended step 11 about a
        strand with a free end goes back to the wording of version 3, and test 31 gets a graph that tells the
        two readings apart. The names: the text's `prune_reach` (1.0) is the copy's `dead_wide_reach`; the
        copy's `prune_reach` (0.5) is the text's `prune_small`.
    (e) *Tests that stay.* Reference networks are compared by bytes only when they were built with the same
        halo, and the column `link` is left out of every comparison of tissue (it changes with the halo while
        the tissue does not). Where pieces are appended, every per-piece array is extended with them.
    (f) *What users are told* (the README of a data set of capillary networks, and the known differences in
        `docs/model.md`): capillary-free patches of up to 0.35 mm across in the superficial bed, 2.2 to 3.3 mm
        from the fovea, beside arteries and about venules, are the pattern's and not anatomy (the largest
        circle of a 6 mm field: 270 um, 208 to 311, in the stage's eight eyes and 302 um, 255 to 353, in the
        checker's six, against 226 and 240 as delivered); the outer ring of a 6 mm field is not to be read for
        nonperfusion; there is no field at the nerve head. Within 1 mm of the fovea the order costs little,
        in about one eye in four or five (counted on all 22 judging eyes, 6 mm fields, and counted again on
        three of them with other code; amended at 18:37 UTC on 4 December 2026). Against the bed-first order
        superficial capillary is missing there in 5 of 22 eyes, at most 0.54 mm in one eye (0.6 % of the
        superficial capillary bed within 1 mm), none nearer to the fovea than 0.8 mm. Against the pattern as
        delivered it is also 5 of 22 eyes (7 of 22 by one count or the other), at most 0.76 mm (1.1 %), none
        nearer than 0.7 mm. The same capillary is missing against both in 2 of 22 eyes; in three of the five
        eyes against the delivered pattern the bed-first order lacks the part too; and within 1 mm the
        bed-first order lacks capillary that this order holds in 4 of 22 eyes, so the two orders differ there
        in both directions. From 1 mm outward such parts are common: within 1.5 mm in 18 and in 19 of 22 eyes,
        about 1 mm of capillary per eye. Lengths are along the vessel; in the plane of a picture they are
        about a tenth shorter. 'None within 1 mm', as the stage wrote it, and 'rarely', as this entry first
        had it, are both false. Per 6 mm field this order lacks 14.4 mm (5.2 to 21.5) of superficial capillary
        that the bed-first order holds and 13.5 mm (8.1 to 21.5) that the delivered pattern holds, 1.2 % of
        that bed. In all 22 eyes the removal leaves nothing standing on no way in what is saved, so point (c)
        would refuse none of these fields. The count: `octa/round3/both/count22/table.md`.
    (g) *The root is two things.* What only the bed-first order keeps is, by the second checker's count with
        the drawn vessels looked at: 39 % of its length on a drawn vessel, mostly superficial bed about a
        venule that drains it while its only feed is the bed above (less often about an arteriole with a feed
        and no drain); 7 % on links of the bed alone. The stage's 'a third on nothing else' came from a count
        that did not look at drawn vessels. The other cause is the builder's and nobody has checked it: tissue
        inside the capillary-free sleeve of an artery has no pathway. Both are for the work on the pattern and
        its blood that follows the port, not for work package K of the port, which carries the solve as it
        runs. When they are mended, both orders give the same superficial bed.
    (h) *The reference networks.* Every field changes when round 1's bed is replaced. The three reference eyes
        are made again only after the checkpoint has shown the port to be the prototype as delivered, byte for
        byte; the paths of the delivered pattern and of the removal alone stay reproducible by switch.
    (i) *A slab is a cut and a mask.* The number of closed spaces above 0.03 mm2 in a device's superficial slab
        is 7.7 / 14.2 / 10.8 per 6 mm field (delivered / this order / bed first; six eyes) when the slab is cut
        at the boundary of the inner plexiform and the inner nuclear layer, which runs through the
        intermediate bed (45 to 46 % of that bed falls into the slab), and 27.0 / 32.3 / 29.2 when it is cut
        10 um higher. Wherever such a number is used, both cuts and the mask are given, and the count of a
        whole 6 mm field is not held against a published count of the central 2 mm. Under either order the
        mended bed leaves more cells of the outer ring open in a slab than round 1's bed did (ring 1.5 to
        3 mm: 3.0 spaces per field as delivered, 5.7 bed first, 8.0 this order; the cause separated on two
        eyes). Its judge saw it laid after the delivered removal only: 6 mm fields are looked at in a slab,
        against real ones, before a data set of them is made (the comparison of rendered eyes, E30).
    (j) *Blood at the edge and at the roots.* Which vessels go does not depend on how a field is cut (one eye,
        three fields, to the piece). How fast the blood runs near the edge of a small field does: a statement
        about slow blood is made on the 6 mm field (it stands in the field proper and under both treatments),
        and of 3 mm fields 'a third to a half' is said. A solve that forces the demand of the tissue through
        every arterial root, as the second judge's did, gives pressures that no eye has (up to 538 mmHg at
        arterial roots of 6 mm fields and 888 mmHg in a 4 mm field, where the arterial tree has 45 to 57).
        The decision does not hang on it. The integrator of the wave that carries the solve states which
        treatment the package's solve has and what pressures it gives at the arterial roots of a 6 mm field,
        and a speed from a solve with forced inflows is not used for a rendered picture.

12. *What the builder of one field (H2) found and passed on, and what is decided of it* (written at 16:36 UTC
    on 4 December 2026, after H2 returned on `wip/port-h2` at 5759c5e and before H1 had; what H1 passes on is
    added below it when it returns). H2's tests ran on its worktree with a snapshot of H1's `places.py`
    (14:14:57 UTC, sha256 beginning cff7db91851fa063): whoever integrates wave 3 runs them on the merged tree,
    and if `places.py` changed after that and moves a capillary, the numbers of the pinned field move with it
    and are measured again there, and said to be.
    - **Accepted as built** (departures of H2 that stand): the bounds of the reference test elsewhere are
      three times the measured numbers (the first version held the numbers themselves and failed one eye
      without AVX-512); test 43 on the saved network with the margin as buffer, not on a network cut to the
      field proper; test 48 with a share of matched pieces of another lumen; test 58 by a hash of what is
      whole, counts and means, and 22 stored pieces (`THE_SMALL_FIELD` and `PIECES_OF_THE_SMALL_FIELD`: seed
      12, 1.5 mm at (0.6137, -0.4051)); the fixture eye is seed 12; the three refusals beyond the entry (a
      margin or a halo below 0, a piece that is not above 0, a plan that was not made of the node table
      given); a field given a plan and parameters is refused when any parameter differs from the plan's; the
      rule of the chain of the ring stated in two modules with a test that holds them together; the
      direction of the vessels between beds held by the beds of their ends, not by depth.
    - **Test 61 and the sentence of 1.1.** The pattern cannot meet test 61 as worded: with `bed_length(3)`
      0 inside a disc of 0.3 mm the deep bed within 0.2 mm of its centre falls to 23 % and 48 % of its
      length in two places, not to nothing, because tips grow in from the rim and the places of the pathways
      stay. The sentence of 1.1 is therefore reworded, in the text and in the documents (the paragraph on
      `layers.py` in CLAUDE.md, `docs/model.md`): a subclass of `Layers` that asks less of a bed in a region
      THINS the bed there and does not clear it. H2's adapted test stays (the field is valid, its
      description names the subclass, the deep bed has less than half there). A region WITHOUT the
      capillaries of a bed is not something the pattern as ported can make. It is for the work after the
      port (a model of disease needs it), and risk 17 of section 10 now reads so. Whoever integrates wave 3
      tries once whether a subclass whose `bed_present(3)` is False in the same disc leaves no piece of bed
      3 there, and reports it; nothing in the pattern is changed for it.
    - **Text amended to the code.** The nodes of a collecting venule are up to 10 um x hypot(1, 0.12 pi) =
      10.69 um apart where it swirls (test 33 holds the code's bound; 3.x says 'at most 10 um'). At the
      nerve head 27 nodes of the superficial bed lie inside 0.98 disc radii in the disc-edge fixture, each
      within 22 um of a place on a drawn vessel of the head (the free steps of the tips that leave those
      places; the prototype does the same): test 60 asks for none in beds 2 and 3, and in bed 1 only within
      5 steps of such a place and under 1 % of its nodes.
    - **For wave 4.** K builds the flow: `network(flow=True)` raises `NotImplementedError` until then, and
      K stands on the private steps of `capillaries` (`_built`, `_begin`, `_STEPS` and the attributes of the
      build that H2 lists). M changes the default of stems: the pinned small field is measured again by M,
      and said to be (`counted`, `sampled` and `whole_of` in the test file give the numbers). I mends L's
      `without_a_way` before H9 is reported as counts: it knows a cut end only as a node with one piece
      within 25 um of the border, so a cut that falls on a junction leaves a false part or a false vessel
      on no way (cut to the field proper the small fixture has `on_no_way` 2, and uncut `veins_only` 1).
    - **For whoever integrates wave 3.** `interchange.validate` asks of `anat` for `eye` with `caliber` and
      `vein_to_artery` (entry 9; H2 did not have the file). `tests/test_retina_bed_modules.py` gets the
      exact import sets of `places` and `capillaries`. `bed_params.parameters` given something that is no
      dictionary raises Python's own text: it refuses it by name, with a test.
    - **For the documents.** The two rules of the package that the prototype did not have act outside the
      reference fields and are named as such: a 6 mm field at the fovea of eye 6001 differs from the
      prototype in 187 of 443,786 nodes near the disc unless `large_from_disc` is 0, and with the
      prototype's values the package gives every stage of the prototype on four more fields. A chain of the
      ring with fewer than 180 nodes (seed 11: 173) leaves the role of the ring also on other capillaries
      of the superficial bed within `ring_depth` of the outline (18 pieces); a longer one (seed 12: 247)
      carries it alone. The port carries that as it is; whether the chain alone should carry the role in
      every eye is decided with the mends after the port.
    - **What the builder of the places (H1) passed on** (added at 16:45 UTC; H1 returned on `wip/port-h1` at
      4bbee45: `retina/places.py`, 91 tests, the places of the three reference eyes the generator's own lists
      to the last bit). The committed `places.py` differs from the snapshot that H2 tested with in five lines
      of a docstring and of one message and in no rule; whoever integrates wave 3 still runs H2's tests on the
      merged tree. Accepted as built: a terminal in the box that is no node of the drawn vessels of the box is
      no pathway of the field (it needs a segment longer than 0.25 mm, which no reference eye has; the
      prototype made a unit on node -1 of it); a pathway that wants no landing gets none (the defaults never
      ask for none); of two nodes at one rounded distance, after x and y, the first of the table; the three
      keys that the record of the removal has beyond 9.2 (`left_strands`, `strand`, `branch_mm`); the refusals
      of what the rules say nothing about. Text amended to the code: the three distances of 5.1 (0.15 mm,
      0.10 - 0.5 d, 0.10 mm) are 1.5 x `apart`, `apart` - d / 2 and `apart`; item 3 of the intermediate bed
      reads `foveal_reach[1]` from the parameters of the layer model. Carried as the prototype has them and
      named in the documents as known limits: a node of a venous twig of 15 um and more can be listed as a
      place twice (items 4 and 5 of the superficial bed); a twig that leaves the widened box and comes back is
      measured across the gap. What only hand-made trees hold, because seed 11 on the coarse plexus does not
      show it (twigs at the ring, a pathway that finds fewer landings than it wants, a collecting venule of one
      piece, a terminal between 1.02 and 1.03 disc radii): the reviewer of the specification looks for one of
      these in a grown eye of the default plexus. Of decision 11 nothing is built; `dead_branches` takes any
      reach and a `stays` that is all False, and returns per piece what was left standing, so the mends after
      the checkpoint need no change of it for the order and the bound.

13. *The checkpoint, and what it hands to waves 4 and 5* (written at 17:42 UTC on 4 December 2026).
    **The checkpoint passes** on `wip/capillary-port` at d25b139: on the three reference eyes the package grows
    the cached eye (Q1), every node of the field is one node of the reference to the last bit and none is alone
    on either side (Q2), every piece joins the same two nodes with the same radius, kind, bed and role, and
    pathways and units cut the pieces into the same groups (Q3 to Q5; 155,275 / 143,623 / 138,471 pieces, none
    different), and the layer grid, the outline, the chain of the ring and the crossings are the reference's
    (Q6). It was counted twice: by the tests of the repository and by a script of the integrator outside it that
    reads the prototype's raw files. The suite of the merged tree passes whole (2,322 tests). From here on the
    port is the prototype as delivered, and a change of the pattern is a change that is meant.
    - **`bed_present` is not read by the pattern.** The trial that entry 12 asked for: a subclass of `Layers`
      whose `bed_present(3)` is False in a disc of 0.3 mm gives the SAME network as the usual model, bit for bit;
      `fields.py` reads `bed_length` alone. So the sentence of 1.1 offers a subclass that overrides `bed_length`,
      not `bed_present` (amended in place), and the documents say of `bed_present` that the capillary pattern
      does not read it: where a bed ends in a network follows from `bed_length` and the pattern's own rules of
      the inner edges. Whether the pattern should read it is decided with the work on regions without
      capillaries, after the port.
    - **The format stays version 1 and may still change** until a command of the package writes a network
      (work package J and what follows it): the keys of the flow (K), the record of the removal after decision
      11 and the check of `anat.eye` are such changes. `interchange.DESCRIPTION_KEYS['anat']` now holds `eye`,
      and `interchange.CALIBER_TRAITS` names the two traits that `validate` asks for.
    - **For K.** `tests/test_retina_bed_modules.py` (`IMPORTS['capillaries']`) and
      `test_no_module_of_the_beds_makes_a_generator_or_needs_another_library` hold the imports of `capillaries`
      without `hemo`: a solve that imports `hemo` changes both. A parameter added to `bed_params.PARAMS` moves
      `test_every_parameter_that_the_places_read_moves_them_and_no_other_does` (164 = 30 + 134), and
      `tests/reference/params.json` pins every parameter.
    - **For M, wider than 9.2 says.** Not only the pinned small field moves when the default of `stems` becomes
      1: the tests of `places` (the pinned `THE_PLACES_OF_THE_SEED`, the four boxes of the coarse eye, every tree
      drawn by hand), of `fields`, of `nerve_fibre` and of `bed_modules`, and the plan of the session fixtures,
      make their plans with the default and name it nowhere. M gives each of those tests `stems = 0` by name,
      or measures it again, and says which it did for which; the reference tests keep the prototype's value.
    - **For I**, unchanged: `without_a_way` knows a cut end only near the border (entry 12); `held()` and
      `holds()` take a box as x0, y0, x1, y1, and no test of waves 1 to 3 hands a box of `retina` to the
      measuring module.
    - **Left as built, on purpose:** `capillaries.network` does not call `interchange.validate` on what it
      returns (`save` does, and the tests validate every fixture); `layers.parameters` and
      `plexus.parameters` still raise Python's own text for what is no dictionary (the engine is not touched by
      the port; the maintainer's review may ask for the first); `bed_params.parameters` takes any mapping.
    - **Not measured again by the integrator**, so still the builders' word, for the reviewer of the
      specification: that with `large_from_disc` = 0 the package gives every stage of the prototype on four
      fields beyond the reference, and the 187 of 443,786 nodes of the 6 mm field that differ otherwise. No
      field of 6 or 12 mm was built at the checkpoint.

14. *Wave 4: what the builder of the flow (K) found, and what is decided of it* (written at 19:31 UTC on
    4 December 2026; the builders of M and I had not returned, and their points follow when they have).
    **K is taken as built** (`wip/port-k` at 65a722c; 36 tests in `tests/test_retina_capillaries_flow.py`; the
    whole suite at the commit before its last one-line change: 2,358 tests). Run on the prototype's saved
    networks of the three reference eyes, the package's solve gives the measured flows to 1.0e-10, 1.8e-12 and
    1.6e-12 of the largest flow (asked: 1e-6), with the same pieces not solved (464, 387, 683). These are the
    builder's numbers; the integrator of wave 4 runs the tests again.
    - **The text follows the code in three places, amended in place.** (i) 5.4, item 1: the flow of a kept row
      is the flow of its row of the node table, scaled, and NOT 'the flow of the plan': with every row drawn
      the plan's flow (what a pathway hands on) differs from it in 44,704 of 61,108 rows of eye 6001, by up to
      9.9 times, and the measured flows can only be met with the node table's. (ii) 5.4, item 3: the demand is
      scaled by *blood_flow* over the flow of the node table at the arterial roots; the sum of the demands is
      that flow to 2e-16. (iii) 1.3: `largest_imbalance` is what 5.4, item 5, says.
    - **Taken as built where the text was silent:** the pressure of the tree at a node of a kept piece is read
      through the columns of the format (`tree_node`, else the share of the length along `tree_segment`), not
      by a search for the nearest segment (the same bits on all roots of the three reference eyes); tree
      pressures at every row of the node table; a node at which a kept artery and a kept vein end is a venous
      root and carries the venous tree's pressure; a node of a kept segment carries its tree's pressure also
      where it is an arterial root, and the pressure that the solve needs there stands in
      `meta["flow"]["roots"]`, so along the pieces at an arterial root the pressure column does not give the
      flow by the law (the documents say so); the order and the None values of `meta["flow"]`; the refusals (a
      `flow` that is not True or False; with `flow=True` a state without tissue, `demand_kernel` not above 0,
      a haematocrit outside 0 to below 1); the imports `hemo` and `plexus`.
    - **Test 47's bound.** On the small fixture every node balances to 1e-7 (1.7e-10 was found). On other
      fields the test holds a node to 1e-7 and the ends of a piece shorter than 0.1 um to 1e-5: in the temporal
      field of the test eye four junctions of the deep bed lie within 16 nm of each other, and the flow of a
      piece of a few nanometres is the last digits of two pressures (1.0048e-7 there). That is arithmetic, not
      blood: the law holds to 7e-16 in every piece. The text of test 47 is amended; F1 is read with it, and
      `largest_imbalance` of a field can be 1e-7 where 1.5e-9 was measured.
    - **Junctions nanometres apart are the pattern's, and are not mended in the port.** The growth of a bed as
      delivered leaves them (pieces of 1.9 nm in a 6 mm field of seed 12; nothing under 26 nm in the three
      reference networks, which is why nobody saw them), and the port is the prototype bit for bit. They go on
      the list of mends after the port, beside decision 11: junctions nearer than a bound are one junction;
      the bound and the rule are built on a copy and judged on eyes that no rule was shaped on, like the other
      two mends. Until then the note of 1.3 that no two nodes lie within 1e-6 mm holds for eye 6001 only
      (1.9e-6 mm was found in a field of the package); the format does not refuse two nodes at one rounded
      place (`interchange` asks only that no node stands before the one ahead of it); and the documents list
      the junctions among the known differences.
    - **The format asks for the keys of the flow** (entry 13 named this change): `DESCRIPTION_KEYS["flow"]`
      holds `solved` and `note`, and where `solved` is true `validate` asks for the further keys of 1.3 and
      refuses a description that lacks one. Built by the fix stage after the two reviews, with a test of a
      description that lacks a key; the builder of K left `interchange` untouched.
    - **A network for a picture is built without its flow.** The solve forces the demand of the tissue through
      every arterial root. On a 6 mm field at the fovea of seed 12 it needs, weighted by inflow, 77.8 mmHg at
      the arterial roots where the tree has 48.0, at most 721.7 mmHg, with 13.5 % of the roots above 100 mmHg;
      4.2 % of the venous roots give blood (target F8: at most 1 %); 48 parts with 7.1 mm are not solved (the
      builder's scratch run, one eye, held by no test; in 3 mm fields of the three reference eyes the record
      of the measurement comes out again: 64.6, 77.5 and 94.6 mmHg beside 46.0, 47.5 and 41.9). The instrument
      reads `speed` where it is finite (a slow vessel gives less signal) and takes a piece without a speed at
      its full signal. So until the blood at the roots and at the edge is mended (decision 11, (j)), whatever
      makes pictures of model eyes asks for `flow=False`, and the README of a data set of pictures says that
      no vessel is dimmed for slow blood. Work package J and the instrument's data set command on model eyes
      are held to this; `flow=True` is for measurement. Whether a data set of NETWORKS carries the flow of 5.4
      with its note stays the owner's (section 11, question 2).
    - **Not done by K and still owed:** the table of 5.4 (F3 to F8) on eyes of the package (work package I,
      and again after M); stems in the solve on a real field (with M; a network drawn by hand holds the rule);
      how far in from the border of what is saved the cut is felt; a build of a field with its flow in a
      second process compared by bytes; Python 3.12 and 3.13.

    **Added at 20:03 UTC: what the builder of the drawn table (M) found, and what is decided of it.** M is
    taken as built (`wip/port-m` at ae890f2, three commits, the default last and alone; 65 tests in
    `tests/test_retina_drawn_table.py`; 1,415 tests of the 14 files that touch the beds pass at the last commit;
    the whole suite was not run by the builder and is the integrator's). On the three cached eyes
    `wiring.drawn_table` is the table of the design's code row for row (test 74; bit for bit on this machine:
    41,229 / 40,336 / 41,181 rows).
    - **Test 73 is reworded** (amended in place). With the stems written in another order, 268 of 3,395
      pathways of seed 12 get another kind and about 300 another beginning, and that is the specification's own
      rule: 6.3, item 9, gives the deep bed a venule by going through the venous pathways in the order of the
      rows of their terminals. What the test now holds, for three orders, is what it was for: no key of a tip
      hangs on a row number. The order that 6.3, item 9, reads is the order of the drawn table, which is a
      function of the eye and not of the field (test 71 holds all six pairs of four fields of one eye: no
      piece in one field alone, the nerve fibre bed included).
    - **A second thing that hangs on the order of the rows, left as it is:** where two children make ways of
      exactly the same length, the first in row order is handed the blood (work package D's rule). In seed 12
      one pathway's flow differs by a factor of 2.6 between two orders; the sum is the same to 1e-9. It is the
      same for every field of an eye, and a tie is exact or it is none, so it cannot differ between machines
      unless the node table does. The documents name both dependences.
    - **A stem is not clamped to the row it lies on** (section 4, step 3, amended in place): the code of the
      design has no such clamp and the port has none; it holds through the law of lumen against flow, and the
      tests hold it to 1e-12 on two grown eyes and in the fields. The clamp to the row on which a row of a stem
      hangs is ported, folded into the walk (the same numbers, bit for bit on three eyes).
    - **Taken as built where the text was silent:** `stems` of the record counts the stems begun (under 1 % of
      them have no row); the node of a stem's last row is set by the walk, not by comparing places (the row can
      stand 1.4e-17 mm off the node); the refusals of `drawn_table`; test 71 on six pairs; tests 44 and 45 on
      the 3 mm field at the fovea under both rules, because the small field does not hold the whole ring; the
      small field pinned for both rules; three counts that only say a test met enough cases lowered to what
      both rules give.
    - **The default.** `stems` = 1 since the last commit of M, as section 11, question 1 (a), says this text
      does; it can be reverted alone, and the tree then passes as before it. The question stays the owner's.
      What I's report has to print for it, under both rules: the anatomy targets of 7.3, and the capillary-free
      zone beside the drawn vessels, where one field of seed 12 gives a plateau of 23.7 beside kept arteries
      of 20 to 70 um with stems and 13.0 with every row (30.0 against 25.1 beside kept veins under 45 um).
      `keep_radii`, `stem_give` and `stem_tip_share` are start values, and the drive of the superficial bed
      and the entries of a stem have not been set again for the drawn table: that setting is work after the
      port, with the mends, and until it is done the documents say that the pattern's numbers were set with
      every row drawn.
    - **For the integrator of wave 4:** K built the solve where no stem existed, and M built stems where
      `flow=True` still raised. The merged tree is the first in which a stem is solved on a real field: the
      integrator runs K's tests under the default of M (the fields of the fixture eye now have stems), says
      which of K's expectations moved, and gives the numbers of 11 (j) for a 6 mm field under BOTH rules (with
      the drawn table a field has 5.1 arterial roots per mm2 where every row drawn gives 34.7, so the
      pressures that the solve needs at the roots are other numbers than K's).

    **Added at 22:51 UTC: what the builder of the report (I) found, and what is decided of it.** I is taken
    as built (`wip/port-i` at 7ef4e26: `vnv/capillary_report.py` with the command `vnv_capillary_report`, 19
    tests; `vnv/capillary_anatomy.py` with boxes as x0, x1, y0, y1, 102 tests of the measuring functions). Its
    module has 2,528 lines where the entry said about 500: the table of rows (209 numbers of 72 targets), the
    texts that explain a difference and the records for `--resume` are most of it, and it stays.
    - **The whole run is the integrator's.** I's numbers are of an overlay (its branch with K's
      `capillaries.py` and M's `wiring.py` and `bed_params.py` laid over it), not of a merged tree. The
      integrator runs the report again on the merged tree (about 70 minutes; `--resume` goes on with what it
      finds), and the numbers of the documents are those of that run.
    - **A row is read by the definition by which its number was measured.** H5 keeps the measurers' reading:
      the largest part joined through the field alone (`largest_part(..., in_the_field_alone=True)`: 0.948 +-
      0.022 on the eight development eyes, the stored numbers to the fourth digit); the reading through the
      whole network with its margin (0.962 +- 0.026) is printed beside it and is not the row.
    - **The specification was wrong in E3's measured cell, amended in place:** 0.19 inlets per mm2 'by an
      arteriole straight from a drawn artery' was the mean over the one eye that has such an inlet. Over the
      eight eyes it is 0.023 per mm2, the three kinds then add up to the 44.1, and the share that does not
      come from the intermediate bed is 0.45 % (mean of the eyes), not 0.9 %. The sentence of 5.1 that gives
      the same count in other words is read by this correction.
    - **The numbers that replace stored ones** (entry 7: no row keeps a number that the package cannot measure
      again), by the package's functions on the eight development eyes: L2 with `from_both` 0.0895 +- 0.0129 /
      -0.0032 +- 0.0065 / 0.0776 +- 0.0107 (the stored 0.087 / -0.018 / 0.066 hung on the order of the rows);
      H1, length inside a drawn lumen, 0.253 +- 0.078 mm per mm2, crossings 14.2 +- 4.8 as before. The report
      prints a line 'Not carried' for each old number.
    - **Taken as built where the text was silent or said otherwise:** the reading of a row is of the mean
      alone (inside; near when the mean lies outside by less than the SD between eyes; outside), and the
      number of single eyes outside stands beside every reading; the second clause of section 8 for 'near' is
      reworded so by the stage that writes the documents. C3 is given as shares of the plateau at three
      distances, because the intermediate bed does not fall below 26 % of its plateau in the rings that the
      temporal field holds. F7 is printed in both wordings (the drop between the roots of the trees; the
      pressure that the solve needs at the arterial roots beside the tree's). D1 is taken over 300 eyes that
      are not grown. The fields away from the fovea are built with every row drawn.
    - **Found by I in files that are not I's, for the integrator and the stage that fixes:** (i) `as_format`
      of the harness carries the generator's link as `strand`, and a link is a strand of growth, not a vessel
      between two junctions (6 mm network of eye 6001: 103,260 links against 62,056 vessels). I's converter
      names the strands as the format defines them; `as_format` itself is unchanged, and whatever of L or K
      reads its `strand` column per vessel on converted networks still reads links: to be checked. (ii)
      `field_in_a_process` of `tests/conftest.py` reads the memory of a child with `resource.getrusage`, which
      is never less than what the parent held when it started the child: in a suite whose process has grown,
      it measures the suite (I read 1.16 GB for a 3 mm field that holds 0.37 GB by `VmHWM`). The bound of
      test 53 (1.5 GB) is to read `VmHWM` of the child.
    - **The reach, and the halo.** With every row drawn the reach is 0.70 to 0.82 mm. With kept segments and
      stems, which is the default since M, the bed of the nerve fibre layer reaches 1.08 mm (seed 2001) and
      0.95 mm (seed 2005) in the field of 4 mm at (0.5, 0): above the 0.9 mm of 6.2 and, in one eye, above the
      default halo of 1.0 mm. Decided: the integrator measures the reach again on the merged tree for all
      eight eyes under the default rule. If a reach above 0.9 mm stands, the stage that fixes raises `halo` to
      1.5 mm (the value that test 51 already builds beside the default), runs the harness of the checkpoint
      again (the networks of the prototype must still come out to the last bit: with every row drawn the reach
      is inside either halo) and test 51, and writes the cost. The rule of that bed is the first round's and is
      replaced after the port, when its reach is measured anew.
    - **Measured for the first time and outside, not explained, and not mended in the port** (they go on the
      list for after the port, with the junctions of K and the pressures at the roots): F2 (blood delivered to
      the veins of a tile at 1.56 to 2.87 times the nominal with every row drawn; 0.98 to 1.85 with stems);
      F9 (ring speed 0.21 of the plateau; 0.71 with stems, 4 of 8 eyes under 0.6); H2 away from the fovea
      (drawn vessel with its wall below the inner retina: 2.4 mm in one 6 mm field, 1.3 and 4.8 mm on the
      nerve head, 6 and 11 mm in the temporal field); 20 of about 170 terminals bare on the nerve head in each
      of two eyes; the island of seed 2005 with every row drawn (156 pieces that the removal left standing;
      none with stems in eight eyes). With stems, the entries of a stem are to be set again before a flow with
      stems is used (F3 28.4 +- 8.0 pL/s and F6 1.27 read outside where every row drawn reads inside).
    - **What the eyes of the package show against the pattern's own eyes** (for the documents; no default is
      changed and no parameter is set on these rows without the owner): the superficial bed varies about twice
      as much between eyes of the package (A8 0.195 against 0.10); the deep bed is over its target at 2 mm
      nasal (25.0 for 21.7 mm per mm2); the first maximum of depth is displaced in 3 of 8 eyes (C1); the free
      zone beside arteries is 29.5 and 31.0 um wide with every row drawn and 37.8 and 39.4 um with stems, which
      is the published 36 to 39.
    - **For work in three dimensions** (the owner's steer of 4 December, experiment log D27): H2 away from the
      fovea, C5 (5.3 % of the bed of the nerve fibre layer below its layer on the nerve head), M1 (0.35 % of
      the intermediate bed with its lumen outside its thickness) and H7 (5.8 pairs of superficial with
      intermediate capillaries through each other) are faults of depth. A label for every voxel carries them
      as truth; they are named in whatever describes such a label until they are mended.

15. *Wave 4 merged: what the integration found, and what is decided of it* (written at 01:26 UTC on 5 December
    2026). `wip/capillary-port` is at 07a75a6: the solve (K), kept segments and stems as the default (M) and the
    report (I) are merged; the whole suite passes on the merged and mended tree (2,473 passed; 2,392 with 81
    skipped where the data directory is empty); test 47 holds under both rules, tests 67 to 74 hold, the report
    command runs (39 networks, 209 rows, 44 min 40 s with `--far-eyes 2`), and the reference test with
    `stems = 0` holds to the byte. The integration is taken as built, its three mending commits included (the
    two measuring functions that took stems for trees of the solve; the report freed of what a package without
    solve and stems could not do; the memory of a field read from the process's own high-water mark; the row of
    H5 read as entry 14 decides). Decided:
    - **The halo is raised to 1.5 mm by the stage that fixes**, as entry 14 said it would be if the reach stood:
      under the default rule the bed of the nerve fibre layer reaches 1.083 mm (eye 2001) and 0.949 mm (eye
      2005) in the 4 mm field at (0.5, 0), above the 0.9 mm of 6.2 and above the default halo of 1.0 mm. With it:
      the checkpoint harness again (the three reference eyes to the byte with `stems = 0` and the pinned
      parameters, which pin their halo), test 51, the cost of a 3 mm and of a 6 mm field before and after, and
      the sentence of 6.2 with the measured reach. If the reference comparison cannot hold with the new default
      because a pinned number moves, the pin wins and the default changes; if the cost of a 3 mm field passes
      the bound of 9.3, the stage stops and reports.
    - **The blood: the statement stands and nothing is mended in the port.** The solve gives the inflow at every
      arterial root and needs pressures there that no eye has (472 mmHg at a root of the reference network of
      eye 6001 where the tree has at most 57.8; 722 mmHg in a 6 mm field of seed 12 with every row drawn; with
      stems 200 and 240 mmHg at the highest root, and the tree below the solve at 76 % and 96 % of the roots).
      A speed of this solve is a number of the treatment and of the rule by which the trees are drawn, not of
      the eye. So, until the solve is mended after the port: no picture, label or data set is made with its
      speeds or pressures; a network with flow says so in its description (it does); the documents say it in the
      same plain words; and for the work in three dimensions there is no label of speed. `flow=False` stays the
      default of whatever writes a data set.
    - **F2 is a row that this solve cannot bring to 1**, whatever the beds do: the function counts the label of
      a kept vein only at the nodes where a vessel of the solve stands on it (284 of 3,527 in one field), and
      reads 2.24 over a field where the same blood against the label of every node is 1.05. The row is printed
      with that sentence and is counted neither inside nor outside; its definition is mended with the solve,
      after the port. The specification's 'F2 0.98 to 1.85 with stems' of entry 14 is wrong by the same cause
      (the measuring function took stems for trees): the merged tree reads 1.29 to 2.18 per tile with stems.
    - **Numbers of this specification that the merged tree does not give are replaced by the merged tree's**,
      in the documents and here: arterial roots per mm2 of a 6 mm field 4.6 and 4.3 with stems and 22.9 with
      every row drawn (5.4, item 2, had 5.1 and 34.7 from the prototype's snapshot; the reference network of eye
      6001 has 29.1); the rows of H1 and L2 of 7.1 as the 22:51 part of entry 14 has them.
    - **For the stage that fixes, from what the integration found and left:** (i) the report says in its summary
      where the version it prints is not that of the code that ran (`network.runs_as_installed()`), as a data
      set's README does; (ii) a record that `--resume` reuses carries the SHA-256 of the source of the two
      modules that measure (`vnv/capillary_anatomy.py`, `vnv/capillary_report.py`), and a record with another
      digest is measured again and said so, because the recorded version cannot tell two states of an
      installation in place apart; (iii) the far fields are built under both rules like every other field (the
      default of the package is kept segments and stems; the report measured them with every row drawn alone);
      (iv) the keys of the description of the flow move into `interchange.DESCRIPTION_KEYS['flow']`, so that
      the format holds them and not one test file; (v) K's first unwritten test is written (a field with its
      blood from two processes, compared by its bytes); the second (how far in from the cut a flow is changed)
      is a measurement and goes with the mend of the solve; (vi) `tests/reference/convert.as_format` no longer
      carries the generator's link under the name `strand`, and the helper `honeycomb` of
      `tests/test_vnv_capillary_anatomy.py` takes its box as the package does (x0, x1, y0, y1); (vii) the whole
      suite at the last commit, which the integration ran on the tree before its last two commits.
    - **A reading of a row is of the mean**, as entry 14 took it, and the report says beside a row how many
      single eyes lie outside: F2.least with stems reads 'inside' by its mean with 8 of 8 eyes outside, and a
      reader has to see that. The stage that fixes adds the count to the row.
    - **Not in the port, named for after it:** the order of the removal and the mended bed of the nerve fibre
      layer (entry 11); the solve at the roots and at the edge, with F2, F3, F6 and the entries of a stem; the
      faults of depth (entry 14, last bullet), which the plan for three dimensions wants counted or mended
      before voxel labels are drawn from the package's eyes; Python 3.12 and 3.13 and a processor without
      AVX-512, which the continuous integration of the repository runs at the merge.

16. *Wave 5: what the builders of the option (J) left, and what is decided of it* (written at 03:42 UTC on 5 December
    2026). `wip/port-j` is at 4fbfde8. A first builder made the work package in commit 1e601ca (the option
    `capillary_fields` of the observer, the sections `layers` and `capillaries` of the component with defaults
    generated from the two dictionaries, 47 tests; the whole suite at that commit: 2,520 passed) and was cut by a
    restart of the machine before it could report; a second builder took the work over by entry 10, checked it and
    mended three things (the test that what makes an eye imports nothing of the beds now reads every import of the
    four modules and of the two package files, and notices seven planted imports where it noticed two; the texts
    that said a halo too small for a field is 'what only the finished eye can say' say that it is refused where
    the field is built; three expected messages read the default halo from the parameters, so that they hold when
    it becomes 1.5 mm). The work is taken as built. Decided:
    - **The format is fixed with the first release of the package that writes networks.** The docstring of
      `interchange.py` stands as the builder left it ('until a release of the package writes networks'), and the
      sentence of entry 13 ('until a command of the package writes a network') is replaced by it: with J a
      command writes networks on a side branch that nobody holds, while entries 11, 14 and 15 still plan changes
      (the keys of the flow). Until that release a change of the format needs no new version number, and each is
      listed in the unreleased part of the changelog; the documents say this once, in the same words everywhere.
    - **'Two fields of an eye hold the same vessels where they overlap'** stands in the docstring of the observer,
      because the stage that fixes raises the default halo to 1.5 mm (entry 15). After that it runs the rule test
      of two overlapping fields again: where nothing differs in field and margin, the report of that test becomes a
      refusal; where pieces of the nerve fibre bed still differ in a margin, the docstring and
      `capillaries.network` say 'in the field proper', and the test holds that.
    - **What is found only where a field is built stays there** (a halo too small for a field beside the fovea;
      parameters of the right form that a rule of the beds refuses). A run with such a specification grows its
      eye, writes it and then fails with a message that names the entry and the number of the field; the fields
      before the refused one are written. No check at setup is built in the port: it needs a function that the
      bed modules do not have, and with a default halo of 1.5 mm the first case needs a halo set lower on purpose.
      The documents say it where the option is described, and 9.3 lists it under what is not in the port.
    - **Fields are written of a finished eye only**, once, at the end of the simulation, counted from 0, with
      `flow=False` and without a switch for the flow (entry 14); where development is not complete or was ended
      by `max_steps`, the network of the eye is written as before, no field is written and a warning says why.
      Taken as built; the documents say each of the four.
    - **The complete specification that Vivarium writes beside a run** (`model_specification.yaml`) has 553 lines
      more: the sections of the layers and the beds and the empty list. The two result files are the same bytes
      as before the port. So the documents do not say that no file of a run has changed: they say that the
      results have not and name the file that grew. The stage that fixes holds that file in the test that runs
      the shipped specification: its sections `layers` and `capillaries` have exactly the names of the two
      dictionaries, and `capillary_fields` is the empty list.
    - **Taken without change:** the check of a configured list whose default has entries of mixed kinds (passed
      on, and refused by `bed_params.parameters` by its length); the files changed outside the list of entry J
      and the two of that list left as they are (`setup.py`, `MANIFEST.in`: nothing to add); the shipped
      specification that names the option with an empty list and a comment showing one field; the counts of
      parameters that a test pins (the documents count them again); the length of a seed with fields (215
      digits with up to ten fields, 214 with eleven to a hundred; 228 without fields, 219 with snapshots).
    - **For the stage that fixes, after the list of entry 15:** (viii) the rule test of two overlapping fields
      once the halo is 1.5 mm, as above; (ix) the test of `model_specification.yaml`, as above; (x) the whole
      suite at the last commit covers 4fbfde8 too, whose own builder ran four files only (186 passed); (xi) one
      run of the command with a field of 6 mm at the fovea and one with a field of 12 mm, one at a time and
      under a bound on memory of 6 GB, with time and peak memory written into 9.3 (through the command a field
      of 12 mm was never built, and one of 6 mm once: 57 s for the run with a 3 mm field beside it, 0.83 GB); a
      run that the bound stops is reported as stopped and not repeated without it.
    - **Not in the port, named for after it** (with the list of entry 15): a check at setup of what is found only
      where a field is built.

### 9.1 What replaces the prototype's `hashing.py`, `tissue.py` and `layers.py`

These three files are what the base built anew before the pattern stood. Where the package
returns something else than the prototype did, the port has to know it.

| Prototype | Package | Where they differ in what they return |
|---|---|---|
| a box, in every function that takes one (`Occupancy`, `matern_seeds`, `lattice_sites`, `LatticeField`, `candidates`, `field.build`, `prune_dead`, `save_layers`): (x0, y0, x1, y1) | `tissue.Box`: (x0, x1, y0, y1) | **another order.** A line ported as it stands (`box[2] / pitch`) reads y0 for x1, and no check catches it: a box about the origin read in the other order is a valid, empty box |
| `hashing.mix`, `as_u64`, `u01` | private parts of `tissue.hash_u64`, `hash01`, `hash_normal`; `tissue.rehash` is `mix` on names | nothing |
| `hashing.normal` | inside `tissue.hash_normal`; public as `tissue.normal_of` for names (new, A) | nothing: the normal quantile of (name >> 11) / 2^53 held within [2^-53, 1 - 2^-53]. The pattern calls it once outside a hash: the number of a strand is `normal(mix(name))` (3.1, step 9f) |
| `hashing.seed_key(seed)` | `tissue.seed_key(seed)` | the same number; the package refuses a seed that is no whole number from 0 up |
| `hashing.hash_u64(key, stream, *names)`, `hash01`, `hash_normal` | `tissue.hash_u64(key, stream, *keys, any_stream=False)`, `hash01`, `hash_normal` | the same numbers for the same stream number (checked). The package refuses a stream number that is no value of `STREAMS` unless `any_stream` is set, refuses a key that is no whole number, and today refuses an array as `key` (amended by A: an array of uint64 is taken and broadcast) |
| `hashing.cell_names(x, y, pitch)` | `tissue.cell_names(x, y, pitch=0.001)` (new) | nothing: floor(x / pitch) as int64 |
| `hashing.Noise(key, stream, wavelengths, waves, components)`, called with (x, y, component) | `tissue.waves(key, stream, lengths, count, component=c)` once per component, and `tissue.noise(xy, field)` | the same waves by the same hashes ((c, n, 0) wavelength, (c, n, 1) direction, (c, n, 2) phase); a `Noise` made without components has one, component 0; the wave vector by another formula (6.1), equal to about 1e-16 of its size; `noise` takes an (n, 2) array of places and returns one number per row |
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
| `field.outline(eye, seed, extra_um, spacing, wobble)` | `Layers.inner_edge(extra_um, spacing)` (new, A) | the same polygon for the same traits and the same ring noise (to be shown by the stage records and by Q6: the declared outline of the three reference eyes has 59, 72 and 68 points); the phase of its points is the trait `ring_phase` |
| `layers.pit_metrics(eye)` | not ported | the pattern does not use it; the measurements of the pit are `capillary_anatomy`'s |
| the depth of a drawn vessel, written out in `field.build` | `Layers.vessel_depth(x, y, radius, vtype)` | equal off the nerve head but within 0.3 mm outside its rim, where the package lets a thin vessel sink over `large_from_disc` = 0.3 mm and the prototype in one step (about 200 rows of an eye, up to 0.28 mm; none in the box of a 3 mm field at the fovea). The package refuses a radius above 0.2 mm |
| `beds.icp_density`, `beds._piecewise`, the falls and the fill-in in `field.build` (`rise`, `far_from_fovea`) | `Layers.bed_length(bed, x, y)` (amended by A: the power of the fill-in) | to be shown equal for equal traits by test 6 and the stage records. The package multiplies in another order and has the fall of the intermediate bed as exp(-x) where the prototype has the root of exp(-2x): equal but for last digits (8.1) |
| `field.build.svp_density`, `beds.icp_density` where the places of 5.1 read the fall and the fill-in of a bed alone | `Layers.fall(bed, x, y)`, `Layers.filled(bed, x, y)` (new, A) | fall_b and g_b of 2.2, the second before the power: the same numbers as the prototype computed from its own parameters |
| `beds.fibre_direction(x, y, eye)` | private in `nerve_fibre` (3.6, item 3) | nothing. It is not `Layers.fibre_axis`, which is another rule (version 2's) and returns an angle in [0, pi) |

### 9.2 The packages

Sizes are lines of package code without tests, estimated from the prototype's lines for the
same rules and from what typing, checks of arguments and docstrings added to the modules of
the base; they are lower ends (9.3). "Days" are days of one builder who has this text and the
prototype open, tests included.

**A. The base amended, and the parameters** (wave 1)

- *Files*: `retina/bed_params.py` (new), `retina/tissue.py`, `retina/layers.py`,
  `retina/interchange.py`, `vnv/capillary_anatomy.py` (the roles, the words of the rows of
  7.1 and `removed_share` only; L takes the file over in wave 2),
  `tests/test_retina_bed_params.py`
  (new) and the four built test files, `docs/model.md` (section 12 where it names streams,
  roles and the defaults that change).
- *Sections*: 1.1 (what the port changes in the built modules; the parameters), 1.3 (roles,
  `pathway`, the drawn pieces), 2.2, 2.4 item 3, 6.1, 7.1 (the rows and their words), the
  second table of the appendix.
- *Ported from the prototype*: `hashing.py` whole (table above); `beds.PARAMS` and
  `sprout.GROW` as the flat dictionary `bed_params.PARAMS` (appendix A.2 has every name with
  its default; A.3 the names that are not carried); `field.merged` as
  `bed_params.parameters`; `field.outline` as `Layers.inner_edge`; the power of the fill-in
  and the two blends from `field.build` (`rise`, `depth_one`, the weights in `depth_svp` and
  `icp_node_depth`).
- *Public functions*: `bed_params.PARAMS: dict[str, Any]` (numbers and flat tuples of
  numbers; a rule that differs between the beds is a tuple in the order superficial,
  intermediate, deep; a switch is 0 or 1; the entries of the drawn table are there from the
  start, with `stems` = 0 until M) and `bed_params.parameters(params: dict[str, Any] | None =
  None) -> dict[str, Any]` (a name that the defaults do not have, a value of another kind
  and a list of another length raise `ValueError`); `tissue.hash_u64/hash01/hash_normal(key:
  np.uint64 | np.ndarray, stream: int, *keys, any_stream: bool = False) -> np.ndarray` (an
  array of uint64 as key is broadcast with the keys; any other array raises `TypeError`; a
  stream that is no value of `STREAMS` is refused unless `any_stream`); `tissue.rehash(names:
  np.ndarray) -> np.ndarray`; `tissue.normal_of(names: np.ndarray) -> np.ndarray`;
  `tissue.cell_names(x, y, pitch: float = 0.001) -> tuple[np.ndarray, np.ndarray]`;
  `tissue.waves(key, stream, lengths, count=24, component: int | None = None)`;
  `tissue.STREAMS` by the table of 6.1; `Layers.inner_edge(extra_um: float = 0.0, spacing:
  float = 0.032) -> np.ndarray` ((n, 2)); `Layers.ring_noise(x, y)`, `Layers.depth_noise(bed,
  x, y)`, `Layers.single_sheet(x, y)`, `Layers.blend(bed, x, y)`, `Layers.fall(bed, x, y)`,
  `Layers.filled(bed, x, y)`, all `-> np.ndarray`, the four that take a bed raising
  `ValueError` for bed 0; `Layers.bed_length` with `rise_power`; `TRAITS` without
  `lattice_angle`; `interchange.ROLES`, `ROLE_KINDS`, `ROLE_BEDS` by the table of 1.3,
  `TREE_ROLES` = (0, 1), `PATHWAY_ROLES` = (1, 2, 3, 4, 5, 6), `RING_ROLE` = 8, and the check
  of `pathway` (-1 or a number from 0 up on the roles of `PATHWAY_ROLES`, -1 on the others);
  in `capillary_anatomy`: the roles by their new numbers, the rows A4, A6, D6, E1, E3, F1,
  G1, G3, G4, H1, H3 and I3 of `TARGETS` in the words of 7.1, H4 and J1 out of it, no row
  marked as a condition of one design, and `removed_share(net) -> float | None`, which
  returns `meta["removed"]["saved_share"]`.
- *Tests*: 1 to 12, 35 (the dictionary), 62; the substitution of `hashing` by `tissue` in
  the prototype.
- *Needs*: nothing.
- *Size*: about 400 lines changed or added in the four modules, 200 of `bed_params.py`, and
  as many in the tests. The roles are read by name in most of the measuring functions of
  `capillary_anatomy.py` (3,453 lines), and tests of the base pin the old streams and roles:
  mechanical, and the larger half of the work. 3 days.

**B. The grower** (wave 1)

- *Files*: `retina/beds.py` (new), `tests/test_retina_beds.py` (new).
- *Sections*: 3.1: step 2 (`seeds`), step 5 (`lattice_places`), step 6 as far as it is the
  state of a tip and the occupancy, steps 7 and 8, steps 9a to 9d; 6.3. (Which seeds become
  seeds of a bed, the tips of seeds and of places, the headings and distances of the second
  wave, and steps 9e to 9j are `grow_bed`'s: E.)
- *Ported from the prototype*: `sprout.py`: `GROW` (as the rule names of the appendix),
  `Occupancy` (`index`, `write`), `matern_seeds`, `lattice_sites`, `_rotate`, `_signed_angle`,
  `grow` with its inner functions (`blank`, `life_of`, `new_branch_time`, `wobble_turn`,
  `ensure`, `ensure_sprouts` with its `ext`, `candidates`, `fuse`, `second_wave`),
  `unique_edges`, `resolve_crossings`, `split_junctions`, `chains`, `faces`, `regress`
  (`blind_ends`). Every box is turned (9.1). Not ported, because the values in force never
  open them: the turn towards a found vessel (`seek_cap_deg`, `link`), the branch along an
  inner edge (`rim_arrive_sin`, `rim_far`, the case `rim_ends` false), the turn back at a
  seam (`stop_turn_deg`, `stop_turn_share`), `start_spread`, `second_turn_deg`, the two
  fixed distances of `branch_room` for a caller without `side_room`, the mark `capture` of a
  fixed node and the mark `stays` of a tip (no caller sets either otherwise than by
  default), and the argument `hold_blind` of `regress` (no caller gives it).
- *Public functions*:
  `seeds(key: np.uint64, stream: int, box: Box, pitch: float, per_area: Field, hard: float,
  jitter: float = 0.45) -> dict[str, np.ndarray]` (x, y, i, j, rank: every candidate that
  the clash leaves, those of the cells one beyond the box among them, in the order of (i,
  j));
  `lattice_places(key, stream, box, pitch, jitter=0.45) -> dict[str, np.ndarray]` (x, y, i,
  j, rank);
  `grow(key: np.uint64, box: Box, fixed: dict[str, np.ndarray], tips: dict[str, np.ndarray],
  axis: Axis, barrier: Barrier, rules: dict[str, Any], side_room: Field, second: dict[str,
  np.ndarray] | None = None, can_dive: Mask | None = None, rim: Barrier | None = None, rise:
  Mask | None = None, stop: Mask | None = None) -> dict[str, Any]`. `key` is the key of the
  bed. `fixed` has x, y, port and the fixed vessels a, b; `grow` gives a fixed node its rank
  itself (hash(key, place, its 1 um cell): 3.1, step 6). `tips` has node (the fixed node it
  leaves; the place of its birth is the place of that node), name (uint64), hx, hy, across
  (born across the axis), free, arm (steps). `second` has x, y, rank, name, hx, hy, far.
  `side_room(x, y)` is the distance in mm over which the side of a tip has to be free for a
  branch, `room` / D(p) of 7.6, before `grow` holds it to `room_least` and `room_most`;
  `grow` has no other knowledge of the length asked for. The result: per node `x`, `y`,
  `node_tip` (the tip that made it, -1 for a fixed node), `node_step` (the step of that
  tip), `node_round`; per piece, in the order of creation, `a`, `b`, `piece_tip` (-1 for a
  fixed vessel), `piece_arm` (it is an arm step); per tip `tip_name`, `tip_parent` (the tip
  that it left as a branch, -1), `tip_born` (the node), `tip_rank`, `tip_end` (0 alive, 1
  fused, 2 ended, 3 unfused, 4 left the plane, 5 joined the bed above); `dive_node`,
  `dive_hx`, `dive_hy` (the ends of the tips that left the plane, with their headings);
  `rise_node` (those that joined the bed above); `far_places` (the number that the second
  wave made, an int);
  `resolve_crossings(x, y, a, b, longest: float = 0.02, passes: int = 3) -> tuple[x, y, a, b,
  origin, count]` (origin: the piece that each piece of the result is a part of; count: the
  nodes made); `split_junctions(x, y, a, b, exempt: np.ndarray | None = None, passes: int =
  3)` with the same kind of result; `chains(n: int, a, b, hold: np.ndarray | None = None) ->
  tuple[strand of each piece, number of strands, degree of each node, end_a, end_b]` (the
  ends -1 for a ring without a junction); `faces(x, y, a, b) -> tuple[face on the left of
  each piece from a to b, face on its left from b to a, signed area of each face]` (positive:
  an enclosed mesh; negative: the outside of a connected part); `regress(x, y, a, b, held,
  fixed, rank, tiny: float = 6.0e-4, passes: int = 2) -> np.ndarray` (which pieces stay);
  `GROW_NAMES`, `BY_BED`, `rules(params: dict[str, Any], bed: int) -> dict[str, Any]` (the
  rules of one bed out of the flat dictionary; `beds` is given the dictionary and does not
  import `bed_params`).
- *Tests*: 13 to 20, 24; the substitution of the eight functions of `sprout.py`.
- *Needs*: the first commit of A.
- *Size*: `sprout.py` has 922 lines, `grow` alone 530 in one function with nine inner ones.
  The port cuts `grow` into the steps of 3.1, each a private function on one state object:
  about 1,100 lines. The longest single piece of the port. 5 days.

**C. The reference harness** (waves 1 and 2)

- *Files*: `tests/reference/` (`sources.py`, `compare.py`, `convert.py`, `record_stages.py`,
  `checksums.json`, `params.json`, `prototype/` with the copied files of 8.1),
  `tests/test_reference_prototype.py`; in the data directory, `capillary_reference/`.
- *Sections*: 8.1; 6.1 (what the prototype drew otherwise); 1.3 (the tables of the format,
  for the converter).
- *Ported*: nothing into the package. It copies the ten core files, `grow.py` and the
  `interchange.py` of the design kit; it wraps `layers.eye_traits`, `tissue.Noise`, the draws
  of `plan.eye_plan`, `beds._hash01` and `field._radial_capillaries` as the sources that are
  fed in; and it makes the stage records with a copy of `field.py`, `bedgrow.py`, `sprout.py`
  and `assemble.py` to which calls of `record(stage, ...)` are added at the borders of the
  stages and nothing else is changed (the copy is checked: its final tables are the saved
  networks, byte for byte). The records are made where `networkx` is installed. It copies
  the networks of the eyes 6001 to 6008 and the 6 mm field, the cached eyes 6001 to 6003,
  the three flow files and `report.json` of the second measurement, and `dissolve.py`, and
  writes their checksums.
- *What it provides* (test code): `reference_layers(seed: int, state: dict[str, Any]) ->
  Layers`; `ReferencePlan` (a subclass of `EyePlan` that overrides `_kind_draw`,
  `_begin_draws`, `artery_on_top`, `course_draws` and `warp`; 8.1);
  `reference_nerve_fibre_bed(request: NerveFibreRequest) -> NerveFibreBed`; `as_format(prefix:
  Path, state: dict[str, Any], nodes: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame,
  dict[str, Any]]` (a delivered network as tables of the format: 8.1); `compare(nodes,
  segments, meta, layer_grid, prefix: Path) -> Report` (Q2 to Q6; the first piece that
  differs); `stage_difference(record: Path, stage: str, **arrays: np.ndarray) -> str | None`;
  `substituted(seed: int, **functions: Callable) -> tuple[pd.DataFrame, pd.DataFrame]` (the
  prototype's run with functions replaced); `params.json`, the parameter values of the
  appendix as of this version with `stems` = 0, so that a default that is calibrated later
  does not break the reference.
- *Tests*: `as_format` of the three reference networks passes `interchange.validate` (with
  the roles of A) and finds every drawn piece again in the cached node table; `compare` on
  the reference network against itself (equal), against a network of the prototype built
  again (equal) and against one with a piece moved by 1e-6 mm, a lumen changed by 1e-9 mm
  and a role changed (each found and named); `reference_layers` against the prototype's
  layers (`v3/checks/c04_layers.py` as a test); then Q1 to Q6.
- *Needs*: nothing for the records, `compare`, the converter and the substitution runner but
  the roles of A; A for `reference_layers`; D and G for the other two sources (wave 2).
- *Size*: about 900 lines of test code. The records are the fiddly part: `field.build` is
  one function of 950 lines whose stages are not functions. 5 days, over two waves.

**D. The plan of an eye** (wave 1)

- *Files*: `retina/wiring.py` (new: `EyePlan`, `eye_plan`, `DrawnRule`, `every_row`),
  `tests/test_retina_wiring.py` (new).
- *Sections*: 4 (the interface; "What the plan makes of the drawn table"; the rule that
  draws every row), 1.3 (the names of terminals and pathways), 3.4 rule 3 and 3.2 step 13
  for the three draws.
- *Ported from the prototype*: `plan.py`: `_depths`, `eye_plan` with its inner `covered`
  (the table, the children, the hand-over of flow to the terminals, twigs, kinds, the rule of
  cover, the beginnings of the collecting venules); `beds._hash01` and the two noises of
  `beds.STREAMS["warp"]`, as hashes. Not ported: the cache of plans (`lru_cache`; the caller
  keeps the plan), `vortex_weight` (read by nothing), `grow.grown` (the eye is given). The
  plan reads the drawn table where the prototype reads the node table; with `every_row` the
  two are one.
- *Public functions*: `class EyePlan` with `seed: int`, `layers: Layers`, `anat: dict[str,
  Any]`, `table: pd.DataFrame` (x, y, parent, radius, vtype, site, node, segment, role,
  along, children, twig, flow in mm3/s), `pathways: pd.DataFrame` (terminal, vessel, kind,
  widened, flow, x, y, begin_x, begin_y, name; in the order of the rows of the terminals),
  `drawn_record: dict[str, Any]`, `twig(terminal: int) -> np.ndarray`, `artery_on_top(x:
  np.ndarray, y: np.ndarray) -> np.ndarray` (bool; called with the crossing point as it is
  computed), `warp(x, y) -> tuple[np.ndarray, np.ndarray]` (called with the place to which
  the waviness is added), `course_draws(x, y) -> np.ndarray` ((n, 4); called with the middle
  of the two ends as grown); the package rounds these places to cells inside the three
  methods. `DrawnRule = Callable[[pd.DataFrame, Layers, dict[str, Any]], pd.DataFrame]` with
  the contract of section 4 (it returns x, y, parent, radius, vtype, site, node, segment,
  role, along, flow, every row after its parent, and its record in `attrs["drawn"]`;
  `eye_plan` refuses a table that breaks it); `every_row(nodes, layers, params) ->
  pd.DataFrame`; `eye_plan(state: dict[str, Any], nodes: pd.DataFrame, params: dict[str,
  Any] | None = None, layers: Layers | None = None, drawn_rule: DrawnRule | None = None) ->
  EyePlan`, which is `EyePlan.of_eye` with the same arguments; with no rule given it takes
  `every_row` when the parameter `stems` is 0 and `drawn_table` (M) when it is 1, and until
  M is merged `stems` = 1 raises `NotImplementedError`. The draws of the kinds and of the
  beginnings are taken through two methods of the plan, which the subclass of the reference
  test overrides: `_kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) ->
  np.ndarray` (one number in [0, 1) per terminal) and `_begin_draws(self, vtype, site, row)
  -> tuple[np.ndarray, np.ndarray]` (per terminal the share in [0.25, 1) and the direction
  in radians); both read the name of the terminal (1.3), for which `eye_plan` has the
  private function that names a terminal by (vessel type, site) or by (vessel type, the 1 um
  cell of the node of its segment). `eye_plan` raises `ValueError` if two pathways of an eye
  come to one name.
- *Tests*: 28, 29, the plan halves of 30 and 34; the substitution of `field.eye_plan` (wave
  2, with `ReferencePlan`).
- *Needs*: the first commit of A (`tissue`, `bed_params`: it reads `stems`,
  `artery_fed_straight`, `venous_kinds`, `deep_cover`, `collecting_apart`,
  `collecting_from_terminal`, `artery_on_top`, `warp_lengths`, `crossing_cell`); `Layers`.
- *Size*: `plan.py` has 186 lines; about 400 with the class, the contract of a rule, the
  checks and the names. 2 days.

**E. One bed from fields** (wave 2)

- *Files*: `retina/beds.py` (adds `Places`, `Bed`, `grow_bed`), tests in
  `tests/test_retina_beds.py` (B's two files, taken over when wave 1 is merged).
- *Sections*: 3.1: step 1; of step 2 which candidates become seeds; steps 3 to 5 (the tips of
  seeds and of places, the places of the second wave with heading and distance); the order
  of step 6; steps 9e to 9j; 3.0 ("a node of a bed").
- *Ported from the prototype*: `bedgrow.py`: `_ways`, `_gathered`, `grow_bed` with its inner
  `drive`. (`LatticeField` and `blend_axes` go to F: `grow_bed` is given the length and the
  axis as they are read on the lattice.)
- *Public functions*: `@dataclass Places`, `@dataclass(frozen=True) Bed` (1.1; `Bed.a` and
  `Bed.b` as blood is meant to run, `Bed.factor`, `Bed.of_place`, `Bed.place_node`; lengths
  in mm); `grow_bed(key: np.uint64, bed: int, box: Box, length: Field, depth: Field, barrier:
  Barrier, axis: Axis, places: Places, params: dict[str, Any], lumen: float, plateau: float,
  centre: tuple[float, float] | None = None, inner_limit: Callable[[np.ndarray], np.ndarray] |
  None = None, can_dive: Mask | None = None, rim: Barrier | None = None, rise: Mask | None =
  None, stop: Mask | None = None, warp: Field | None = None, node_depth: Callable | None =
  None) -> Bed`. `key` is the key of the eye, `lumen` the capillary lumen of the eye in mm,
  `plateau` in mm/mm2. `centre` and `inner_limit` (the radius of the inner edge in a
  direction) are given where the innermost vessels are to be marked (3.1, step 9h, which is
  ported as it runs, for the superficial bed too); `node_depth` is the rule of 3.2, step 8,
  for the intermediate bed and takes (x, y, a, b, strand, strand name, end_a, end_b, held).
- *Tests*: 21, 23; the substitution of `field.grow_bed` where its adapter (between the
  prototype's `Net` and `Bed`) stays small; else the stage records. (22 is written in wave
  3.)
- *Needs*: B, A.
- *Size*: `bedgrow.py` has 361 lines; about 500. 3 days.

**F. What the beds read of an eye** (wave 2)

- *Files*: `retina/fields.py` (new), `tests/test_retina_fields.py` (new).
- *Sections*: 3.2 steps 1 to 9, 3.3, 3.4; 2.4 (a polygon read as a line).
- *Ported from the prototype*: `beds._smoothstep`; `bedgrow.LatticeField` and
  `field.build.on_lattice` (as the private `fields._Lattice`, through which
  `BedFields.length` and `BedFields.axis` read: the one owner of the reading on the lattice
  of 20 um), `bedgrow.blend_axes`; `field._inside`, `_crossings`; of `field.build` the inner
  functions `in_box`, `push` (the lowering at crossings), `depth_svp`, `depth_svp_clear`,
  `icp_node_depth`, `depth_dcp`, `polar`, `edge_barrier`, `disc_barrier`, `deepest`,
  `noise_axis`, `edge_axes`, `patch`, `svp_density`, `dip`, `sleeve_barrier`, `svp_stop`,
  `svp_barrier`, `svp_warp`, `av_axis`, `svp_axis_raw`, `exists`, `has_icp`, `inner_rim`,
  `inner_barrier`, `icp_axis_raw`, `dcp_axis_raw`, `below_exists`, and its lines on the
  pieces of the drawn vessels, their depth and their sleeves. Every box is turned. Not
  ported: `depth_icp` (replaced by `icp_node_depth` in the prototype itself), `edge_sites`
  and `svp_rim` (called by nothing), `drawn_pieces` (the hook that section 4 replaces by the
  plan), `beds.PARAMS` (A has it).
- *Public functions*: `PARAMS`, `parameters` (those of `bed_params`, given again);
  `@dataclass(frozen=True) Drawn` with the arrays, per node, `x`, `y`, `depth`, `radius`,
  `vtype`, `row` (its row of the drawn table; -1 for a point between two rows), `sleeve`
  (mm: the sleeve number (r + c) a b f of 3.3 on an artery, whether or not it counts as a
  sleeve, and 0 on a vein), `has_sleeve` (the number exceeds r + 2 um), `on_twig`; per
  piece `a`, `b`, `segment` (the row of the drawn table whose segment it is a part of); and
  `crossings` (a table: x, y, artery_on_top); the nodes in the order of 3.4, rule 1;
  `drawn(plan: EyePlan, box: Box, params: dict[str, Any]) -> Drawn` (`box`: the built box);
  `class BedFields(plan: EyePlan, drawn: Drawn, box: Box, params: dict[str, Any])` (`box`: the
  built box; it makes the padded box of it) with the methods of 1.1; `set_collecting(points:
  (k, 2), feet: (k, 2), swirl: (k,) in radians)`.
- *Tests*: 36 to 40 (37 on a hand-made plan until H2 has the fixture).
- *Needs*: A, D.
- *Size*: about 550 lines of `field.py` become about 800. 4 days.

**G. The bed of the nerve fibre layer, the rule that is carried** (wave 2)

- *Files*: `retina/nerve_fibre.py` (new), `tests/test_retina_nerve_fibre.py` (new).
- *Sections*: 3.6 (the interface, the six requirements, the rule that is carried); 3.0 ("a
  node of a bed": the request lists the nodes of the superficial bed without its places).
- *Ported from the prototype*: `field._radial_capillaries` with its inner `march`,
  `field.ndtri_clip`, `beds.fibre_direction`, `tissue.candidates` and `tissue.thin` (as
  hashes: 9.1), the three uses of `beds._hash01` (as hashes of the stream `nfl_capillary`).
  The names of pieces and joins are new (3.6, item 4).
- *Public functions*: `@dataclass(frozen=True) NerveFibreRequest`, `@dataclass(frozen=True)
  NerveFibreBed` (3.6); `radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed`.
- *Tests*: 25, 26 (27 with H2).
- *Needs*: A; of D and F only the types `EyePlan` and `Drawn`, whose columns 3.6 and F name;
  it is merged with F.
- *Size*: about 150 lines of the prototype become about 300. 2 days. It is written to be
  thrown away when the text of 3.6 follows.

**L. The measuring functions of the pattern** (wave 2)

- *Files*: `vnv/capillary_anatomy.py`, `tests/test_vnv_capillary_anatomy.py` (A touches both
  in wave 1 and is merged before).
- *Sections*: 7 (all of it: the two readings, the rows of 7.2 and of 7.3), 5.1 (the
  measurers' words: collecting venule, inlet of the deep bed, draining place of the
  intermediate bed), 5.4 (a capillary by lumen and by role), 4 item 5 (the label cut).
- *Ported from*: the code of the second measurement, `round3/judging/anatomy_b/code`:
  `r2fields.py` (`loops`, `directions`, `local_order`), `r2graph.py` (`strand_table`,
  `junction_table`, `through_vessels`), `r2deep.py` (`collecting_venules`, `measure`),
  `r2wiring.py` (`ends_and_islands`, `both_sides`, `crossings_without_junction`),
  `r3third.py` (`crossings`, `part_crossings`, `part_between_beds`, `part_thickness`),
  `r3planes.py`, with what they share in `netlib.py`; `r3table.py` names, for every row of
  the measurers' table, the entry that it prints, and is where a builder confirms which
  function measures which row. That code reads the prototype's files; the functions of the
  package read a `Network` of the format.
- *Public functions*, each `(net: Network, ...) -> dict[str, Any]` or a table, as the
  functions of the base are, and each named in the `measured_by` of its row of `TARGETS`:
  one function for every row of 7.2 that is measured on a graph and that the base has none
  for: A10 (loops under 100 um2, which `loops` of the base leaves out), B4, E7, E8, H6, H7,
  H8, H9, L1, L2, L3, M1, M2, M3 (A8, A9 and D7 are read from `bed_lengths`,
  `lengths_by_eccentricity`, `avascular_zone` and `declared_zone` of the base, over eight
  eyes where the row asks it). Defined anew, because the roles that they read are gone:
  `collecting_venules`, `deep_bed_inflow` (E3, E4) and the function for E7 by the measurers'
  definitions of 5.1 (a collecting venule is a vessel of the bed label 4 labelled vein, of
  10 um and more, that touches a node of the deep bed; feet nearer than 40 um are one; an
  inlet is a vessel of the bed label 4 that touches such a node and is no collecting
  venule, sorted by what stands at its other end, by count and, where flow is solved, by
  flow); `first_beds` (E2), for which the measurers have no definition: an arterial pathway
  is superficial when a piece of bed 1 that is not drawn stands on its terminal or on a
  node of its twig, else intermediate when its arteriole between beds (role 4) ends on a
  node of bed 2, else deep when it ends on a node of bed 3 (**a proposal of this text: no
  network has been measured with it**). Changed: `bare_tips(net, reach: float = 0.0)`: a
  terminal is bare when no piece that is not drawn stands on its node; `terminal_ring`
  gives, beside what it gives today for the pieces of role 8, `chain_closed` (the pieces of
  role 8 hold a closed way of such pieces that winds once about the fovea) and `off_chain`
  (the pieces of role 8 that are not on it): D6; `capillary_flow` prints the capillaries by
  role and, beside them, by lumen (strands under 10 um between junctions). New for the rows
  of 7.3: `labelled(net) -> np.ndarray` (the drawn pieces of `label_um` and more by the cut
  of section 4, item 5, with the traits of `meta["anat"]["eye"]`), the function for G5
  (given the node table: the segments of 0.485 mm2 and more inside field and margin that
  are not in the network whole; the pieces of stems of 23.5 um and more), for G6 (pairs of
  drawn pieces of one kind that cross), for G7 (labelled length per area) and for G8
  (`circle_crossings` with a cut of lumen). `TARGETS` gets the rows of 7.2 but N1 and G5 to
  G8, each with its `kind`; the citation of ROSE-O stands in G1, G2 and G7.
- *Tests*: 63, 75; the three tests of the base that read cached networks of earlier
  generators stay as they are (they are skipped without their files).
- *Needs*: A (the roles). It needs no network of the package: every function is held to a
  network drawn by hand, and step (1) of the report of I holds them against the measurers'
  numbers on the prototype's networks.
- *Size*: about 900 lines and as many of tests. 5 days.

**H1. The places of a field** (wave 3)

- *Files*: `retina/places.py` (new), `tests/test_retina_places.py` (new). It does not touch
  `wiring.py`.
- *Sections*: 5.1, 5.2 item 4, 3.2 steps 4 and 11, 3.0 ("a node of a bed"), 1.3 (`removed`).
- *Ported from the prototype*: of `field.build`: the class `Specials` (`add`, `link`,
  `sprout`, `arms`: as a private builder of `beds.Places`), `twig_places`, `spread` (rows
  kept apart), `place_sprouts`, `off` (the point beside a terminal), the chain of the ring
  and its leaving tips, `take_dives` (arrivals), the blocks of the pathways of the box, of
  the venules and hubs of the intermediate bed, of the collecting venules and of the
  landings; `wire.py`: `_no_blood` (as `dead_branches`, with a function of its own for the
  blocks in place of `networkx`), `prune_dead` (its record; the call is H2's),
  `tie_bare_tips`.
- *Public functions*:
  `@dataclass(frozen=True) PathwayPlaces` (1.1): `terminal` (row of the drawn table),
  `vessel`, `kind` (as the field has it; it is what `meta["pathways"]` writes), `on_twig`
  (the rows that items 1 to 3 of 5.1 leave of its twig), and the indices into the places of
  a bed, -1 or () for none: `venule` and `hub` (intermediate), `begin`, `foot` and
  `landings` (deep);
  `superficial_places(plan: EyePlan, drawn: Drawn, fields: BedFields, params: dict[str, Any])
  -> tuple[Places, dict[int, PathwayPlaces]]` (the second result by the name of the
  pathway, for every pathway of the field);
  `intermediate_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[int,
  PathwayPlaces], params) -> tuple[Places, dict[int, PathwayPlaces]]`;
  `deep_places(plan, drawn, fields, arrivals: pd.DataFrame, pathways: dict[int,
  PathwayPlaces], params) -> tuple[Places, dict[int, PathwayPlaces]]`; `arrivals` are the
  `dives` of the bed above (node, x, y, hx, hy); each call returns the dictionary with its
  own entries filled in, which the next call and 5.2 read; `deep_places` also calls
  `fields.set_collecting` with the draining places that it made (the nodes of the
  collecting venules, each with the foot and the swirl of its venule), so that the axis of
  the deep bed can be read (3.2, step 6);
  `dead_branches(n: int, a: np.ndarray, b: np.ndarray, may_go: np.ndarray, stays: np.ndarray,
  drawn_node: np.ndarray, vtype: np.ndarray, x: np.ndarray, y: np.ndarray, reach: float) ->
  tuple[np.ndarray, dict[str, Any]]`: `may_go` are the pieces that are not drawn and not of
  the bed of the nerve fibre layer, `stays` the pieces of that bed, and the graph is both;
  it returns the pieces that go and the record `strands`, `widest_branch_mm`, `left` (a
  mask over the pieces: left standing on no way because their branch is wider than the
  reach) and `left_length_mm`;
  `bare_terminal_ties(terminals: pd.DataFrame, beds: dict[int, pd.DataFrame], lumen: float,
  params: dict[str, Any]) -> pd.DataFrame`: `terminals` has node, x, y, vessel for the bare
  terminals of the box; `beds` has, per bed label 1 to 3, node, x, y of the nodes of the
  bed (no places) on which a piece that is not drawn stands after the removal; the result
  has terminal, node, bed, role, radius, a, b (as the tie runs), and node -1 for a terminal
  without a node in reach.
- *Tests*: 31 to 33 (their parts on the fovea fixture when H2 has it); the substitution of
  `wire._no_blood`.
- *Needs*: D, E, F.
- *Size*: about 400 lines of the prototype become about 650. 4 days.

**H2. One field** (wave 3)

- *Files*: `retina/capillaries.py` (new), `tests/test_retina_capillaries.py`,
  `tests/test_retina_capillaries_rules.py`, the fixtures in `tests/conftest.py`; the halves
  of the tests 30 and 34 that call `network`.
- *Sections*: 3.0, 3.2 steps 10 and 12 to 14, 5.2 items 1 to 3, 5.3 (the lumens between
  beds), 1.1 (`check_field`, the layer model of an eye), 1.3 (tables, drawn pieces, names,
  description, layer file), 6.2 (the refusal of a field that the halo cannot hold).
- *Ported from the prototype*: `field.build` as the order of a field, with its inner
  `lumen_at`, `above`, `tie_rises`, `tie_dives`, `chosen_nodes`, `bridges` and the vessels of
  a pathway; `beds.Net` (`__init__`, `add_nodes`, `add_links` as the private build object;
  `Net.finish` holds a rule, step 9 of 3.0: of two vessels between the same two nodes the
  one made first stays, a vessel from a node to itself goes); `assemble.py`: `courses` (with
  `displaced`; every vessel that is not drawn and is longer than 12.5 um in space is
  written in two pieces or more and takes the swing to the left of its first node: 3.2,
  step 13), `tables` with `unsolved` (a network without a solve has NaN in `flow`, `speed`
  and `pressure`), `make` (as `network`), `save_layers` (as the layer grid). Not ported:
  `assemble.solve` with `without_blind_ends`, `pressures` and `regress` (the prototype's own
  solve, 5.4), `relative_viscosity` and `red_cell_speed` (built in `hemo` and in the
  format), the block of capillaries under an artery (off), and the polygon of the innermost
  samples that the prototype wrote into its description (no reader).
- *Public functions*: `PARAMS`, `parameters` (those of `bed_params`, given again);
  `eye_layers(state: dict[str, Any], layer_params: dict[str, Any] | None = None) -> Layers`;
  `check_field(state: dict[str, Any], centre: tuple[float, float], side: float, params:
  dict[str, Any]) -> float` (1.1: `ValueError` for a field off the fine part; the room to
  its edge in mm); `network(state: dict[str, Any], nodes: pd.DataFrame, centre: tuple[float,
  float], side: float, params: dict[str, Any] | None = None, layers: Layers | None = None,
  plan: EyePlan | None = None, flow: bool = False, nerve_fibre_bed:
  Callable[[NerveFibreRequest], NerveFibreBed] | None = None) -> tuple[pd.DataFrame,
  pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]`. `network` is a sequence of private
  functions, one per step of 3.0, that take and return one build object with one attribute
  per stage of 8.1 (`drawn`, `plan`, `fields`, `beds[1..3]`, `between`, `nerve_fibre`,
  `removed`, `ties`, `courses`), each None until its step has run; they are what the stage
  records are held against. It makes `meta["removed"]` of the record of `dead_branches`,
  with the check on the smaller box, for which it calls `dead_branches` again on the pieces
  that lie wholly in that box, and of the ties of bare terminals; `meta["drawn"]` of
  `plan.drawn_record`; `provenance` of `nodes.attrs["metadata"]` with tuples as lists and
  numpy numbers as numbers. Until K lands, `flow=True` raises `NotImplementedError`.
- *Tests*: 22, 27, the halves of 30 and 34, the fixture halves of 31, 33 and 37, 41 to 46,
  48, 49, 56 to 61, 66; 50 to 55; the reference test Q1 to Q6.
- *Needs*: everything before it; L for the counts of test 43.
- *Size*: about 700 lines of the prototype become about 900, and the tests are the largest
  of the port. 6 days; the two halves of H can be taken by two builders once the signatures
  above stand.

**K. The solve** (wave 4)

- *Files*: `retina/capillaries.py` (the private function behind `flow=True`),
  `tests/test_retina_capillaries_flow.py` (new).
- *Sections*: 5.4 (the solve that the port carries), 1.3 (`flow`, `speed`, `pressure`,
  `meta["flow"]`).
- *Ported from*: the measurers' `round3/judging/anatomy_b/code/flow_solve.py`
  (`tree_pressures`, `pressure_at`, `demand_field`, the body of `main` for the roots, the
  inflows, the solve and the largest imbalance), on `hemo.conductance`, `hemo.path_sum` and
  `hemo.solve`. What that code has and 5.4 says: the lengths of the segments of the trees
  are in the plane; a node on an artery and on a vein is a venous root; the grid is the
  centres of cells of 20 um counted from the corner of what is saved; the conductance is
  `hemo.conductance(...)` x `hemo.MMHG`. The trees of the solve are the kept segments, and
  the stems are solved with the beds (5.4): with every row drawn that is the measurers'
  solve as it is. The prototype's own solve is not ported.
- *Public*: `network(..., flow=True)`; `meta["flow"]` with the keys of 1.3; the flow of a
  kept piece of a vein is negative (it runs from b to a).
- *Tests*: 47; and, with the reference files present, the solve run on the prototype's
  saved networks of the three reference eyes as `as_format` (C) gives them gives, for every
  piece that is not drawn, the flow that the second measurement saved for that eye
  (`round3/judging/anatomy_b/work/flow/combined_600X_fovea3_flow.npz`: `segment`, `flow`,
  `pressure`; its record beside it as `.json`), to 1e-6 of the largest flow: the solve of
  the package is the solve that was measured. C copies the three files into the reference
  directory.
- *Needs*: H2 for `network`; C for the converter; the function itself works on saved tables
  and can be written beside H.
- *Size*: about 300 lines. 2 days.

**M. The drawn table** (wave 4)

- *Files*: `retina/wiring.py` (adds `drawn_table`), `retina/bed_params.py` (the default of
  `stems`), `tests/test_retina_drawn_table.py` (new), and the pinned table of test 58.
- *Sections*: 4 (all of it), 1.3 (roles 0 and 1, the drawn pieces, the name of a terminal,
  `drawn`), 3.3 and 3.4 as far as they name stems, 5.4 (the stems in the solve), 7.3.
- *Ported from*: `macula/dissolve/proto/dissolve.py`: `apply` (as `wiring.drawn_table`),
  `lumen_law`, `depths`. It returns the columns of the contract: `role` is 1 where the
  prototype's `stem` is true, `segment` its `origin`, `node` the row of the node table where
  a row stands at the node of that row and -1 elsewhere; the prototype's column `base` is
  not carried (nothing of the pattern reads it). Not ported: `_wave` and its three
  parameters (off in the design), `floor_lumens` (off), and `BED_PARAMS` (the design's
  numbers for landings, arms and the drive of the superficial bed: the need is carried in
  section 4, the numbers are not). The design ran on the snapshot of the bed generator;
  nothing else of its copy of the generator is ported, and the rule has not run on the
  pattern of this specification before this package.
- *Public functions*: `drawn_table(nodes: pd.DataFrame, layers: Layers, params: dict[str,
  Any]) -> pd.DataFrame` (the contract of `DrawnRule`; it reads `keep_um`, `keep_radii`,
  `stem_give`, `stem_tip_share`, `stem_piece`, `stem_least` of the parameters, the two
  calibre traits of `nodes.attrs["anat"]["eye"]` and the trait *lumen* of the layers, and
  writes its record to `attrs["drawn"]`: `rule`, `rows_of_the_node_table`, `rows_kept`,
  `stems`, `rows_of_stems`). `eye_plan` then takes it when `stems` is 1. Nothing else of the
  package changes for it: `fields.drawn` cuts every row of the drawn table, `places` reads
  its terminals and twigs, the format takes the role of a piece from its row, and the solve
  takes the kept segments for its trees.
- *What it does besides*: it runs the tests 41 to 46, 50 to 52 and 54 on the small fixture
  with `stems` 0 and 1; as its last commit it sets the default of `stems` to 1 and pins test
  58 again. Whether that commit waits until the drive of the superficial bed and the
  entries of a stem are set again (section 4) is a question for the owner (10); nothing
  else of the package waits for it. It sets no other number: the length of the superficial
  bed, the entries of a stem and the four start values of the rule are set on the tables
  that work package I prints with the drawn table, by the owner's decision.
- *Tests*: 67 to 74.
- *Needs*: D (the interface), H2 (`network`, the fixtures), C (`reference_layers`, the cached
  eyes and `dissolve.py` for test 74).
- *Size*: 238 lines of the design's prototype become about 300. 3 days.

**I. Calibration check and report** (wave 4)

- *Files*: `vnv/capillary_report.py` (the command `vnv_capillary_report`), `setup.py`
  (`CONSOLE_SCRIPTS`), a section of `docs/validation.md`, `tests/test_vnv_capillary_report.py`.
- *Sections*: 7; 6.2 (the reach); 2.3; 4 (what has to be set again with the drawn table).
- *What it does*, in this order, and says in its output: (1) the measuring functions of the
  package on the prototype's networks of eyes 6001 to 6008, as `as_format` (C) gives them,
  beside the numbers of the second measurement (`report.json`), row by row; a difference is
  explained by the definitions (role against lumen: 7) or mended before anything else is
  read; (2) eight eyes of the package, the seeds 2001 to 2008, each as 3 mm at the fovea and
  4 mm at (0.5, 0): the tables of section 7 with every row drawn, and again with the drawn
  table (the rows of 7.3), with the reading of each row and no sum; (3) on each of them the
  reach (a halo of 0.6 mm against the default) and the cost on an idle machine; (4) the
  fields that nobody has built: the disc field, the temporal field, 6 mm, each with the
  rows that can be measured there (C3, C6, C7, H2, H5, K1); (5) pictures of a superficial
  slab and of a deep bed alone for the next panel: projections of the pieces of one bed
  label as lines of their lumen, drawn by `dataset.rasterise`; they are no images of an
  instrument. It changes no default. If (2) shows the eyes of the package off where the
  prototype's were on, it says which parameter the builders had set on which row (appendix),
  and the owner decides.
- *Tests*: the command starts (`tests/test_packaging.py`) and runs on a field of 1.2 mm
  with two eyes; no target is a threshold.
- *Needs*: H2; L; C for step (1); K for the rows F; M for the tables with the drawn table.
- *Size*: about 500 lines; the eight eyes take about 20 minutes of one core with both
  tables. 3 days.

**J. Into the simulation, documentation** (wave 5)

- *Files*: `components/` (an option of the observer that writes the networks of listed
  fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`,
  `README.rst`.
- *What it does*: the observer takes `capillary_fields`, a flat tuple of numbers in threes
  (x and y of the centre, the side, mm), empty by default, and writes for the k-th field the
  four files `capillaries_seed<seed>_field<k>`; the two dictionaries are the sections
  `retinal_vasculature.layers` and `retinal_vasculature.capillaries`, with configuration
  defaults generated from `layers.LAYER_PARAMS` and `bed_params.PARAMS`. The shipped
  specification asks for no field, so its run and its files are what they are today. The
  counts of tests and parameters in the documents; the minutes of the suite; the known
  differences from real eyes (the rows of section 7 that are outside, and the declared
  misses of section 4) in `docs/model.md`.
- *Tests*: 64, 65.
- *Needs*: everything.
- *Size*: about 200 lines of code and the documents. 2 days.

### 9.3 Sizes, cost, and what is not in the port

Package code in all: about 7,400 lines as a lower end. Of them about 5,900 stand for the
4,303 lines of the prototype (3,389 of which are code; it checks no argument and has no
report), 900 are measuring functions, 300 the drawn table and 300 the solve. Why a lower
end: in the modules of the base a line of code comes with half a line of docstring, comment
and space (1.48 lines per line of code; 1.4 to 1.8 by module), their tests are 1.55 times as
long as the modules (1.0 to 3.2), and one line in five of `sprout.py`, `bedgrow.py`,
`field.py`, `wire.py` and `assemble.py` is longer than the 94 characters of the package. By
the first number alone the 3,389 lines of code come to 5,000 lines, before a line is
wrapped, typed or checked; and tests are to be reckoned at one to one and a half times the
code. The reference harness is about 900 lines of test code.

By the sum of the packages 49 days of one builder (A 3, B 5, C 5, D 2, E 3, F 4, G 2, L 5,
H1 4, H2 6, K 2, M 3, I 3, J 2), or about 21 working days with the waves above (5, 5, 6, 3
and 2 days, by the longest package of each wave), merging not counted.

Cost of a field (N1): 10 to 11 s and under 0.5 GB for 3 mm, 25 s and 0.7 GB for 6 mm, on four
cores at moderate load; the growth of the eye (about 22 s) and its plan come before, once per
eye, and the drawn table adds about a second per eye. A field of 12 mm has a built box of
14.8 mm, 2.8 times the area of the 6 mm box: about 70 s and 2 GB if the cost goes with the
area, which nobody has measured.

*Amended when the port was fixed (5 December 2026, 11:43 to 11:53 UTC), with the halo at
1.5 mm (entry 15 of 9.0).* Measured on the default eye of the package, seed 123456, with kept
segments and stems, each field at the fovea in a process of its own that makes the plan as
well, on four cores shared with other jobs at a load of 2.6 to 3.8:

| Field | Halo | Seconds | Peak, GB | Nodes | Pieces | Capillaries | Four files, MB |
|---|---|---|---|---|---|---|---|
| 3 mm | 1.0 mm | 9.8; 10.9 | 0.40 | 141,131 | 148,525 | 133,139 | 9.0 |
| 3 mm | 1.5 mm | 11.9; 14.8 | 0.47; 0.48 | the same | the same | the same | 9.0 |
| 3 mm, with its blood | 1.5 mm | 14.9 | 0.52 | the same | the same | the same | 13.0 |
| 6 mm | 1.0 mm | 23.4 | 0.68 | 438,854 | 461,440 | 421,266 | 25.0 |
| 6 mm | 1.5 mm | 24.8; 28.2 | 0.74; 0.76 | the same | the same | the same | 25.0 |
| 6 mm, with its blood | 1.5 mm | 30.1 | 0.96 | the same | the same | the same | 36.0 |
| 9 mm | 1.5 mm | 43.9 | 1.12 | 826,073 | 866,329 | 793,969 | 46.5 |
| 12 mm | 1.5 mm | 57.9 | 1.48 | 1,255,670 | 1,315,009 | 1,206,386 | 72.7 |

What is saved is the same network with either halo, node for node and piece for piece; the
description lists the pathways and the crossings of the built box, 476 and 38 with 1.5 mm
where it listed 368 and 29. The requirement N1 (20 s and 1 GB for 3 mm, 60 s and 2 GB for
6 mm, on an idle machine) holds at that load, so the stage did not stop. A field of 12 mm
costs less than the 70 s and 2 GB that its area suggested.

Through the command (`simulate run` of the shipped specification with one field at the fovea
listed, the viewer drawing to memory, one run at a time, each under a bound on memory of 6 GB
that none reached): without a field 21.0 s and 0.41 GB at the peak; with a field of 3 mm
35.0 s and 0.65 GB; of 6 mm 50.1 s and 0.92 GB; of 12 mm 82.7 s and 1.61 GB, with 72.7 MB of
field files. The two files of the eye are the same bytes in all four runs.

Not in the port, each with the place where it plugs in:

- **The text of 3.6** (the nerve fibre bed in sheets): a generator behind `NerveFibreRequest`
  that replaces `nerve_fibre.radial_capillaries` (G), with its own tests and test 50.
- **What has to be set again with the drawn table** (section 4): the drive of the
  superficial bed, the entries of a stem to the deeper beds, the four start values of the
  rule, and whether a stem with its branches is one pathway. Each is a parameter of
  `bed_params` or a line of `eye_plan`; M moves the rule and I prints the tables on which
  they are set.
- **Another rule for what is drawn**: a `DrawnRule`, or another function that returns an
  `EyePlan` (D); test 34 exercises the interface, and a row that a rule makes has a role
  and a segment (1.3).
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
   a tenth of each bed. With the drawn table of section 4 (measured on the snapshot of the
   generator, not on this pattern) the spread and the slow share stay as they are, the deep
   bed runs as fast as the two above it (F6: 1.14 where 0.7 is asked; why is not known), and
   the solve needs 17.5 mmHg more than the tree has with the entries of the design and 35.4
   and 18.0 in two eyes with the generator's own (7.3).
2. **The reach of growth is measured, not proven.** 0.87 mm of the 1.0 mm that is built, on
   at most twenty eyes, all at the fovea; the bound by rule is about 5.5 mm (6.2: a round
   in which a branch is asked reads up to 0.12 mm, not 0.034). Test 51 fails when an eye of
   the test exceeds the halo; an eye that is not in the test can still do it, and then two
   fields of that eye differ near their edges without a word. With the drawn table half the
   halo changed 65 and 108 pieces of a margin where the generator alone changed 28 and 30
   (snapshot; 7.3): the reach has to be measured again with it.
3. **The seed rule has no bound where a bed thins out** (computed from the rule, not built:
   6.2). In the temporal field a candidate of the intermediate bed decides on seeds 0.5 mm
   from it, farther out more than the halo. Test 51 on the temporal fixture shows whether it
   matters; a limit on the gap would be a change of the pattern.
4. **The port can be held against the prototype only while the reference files exist.**
   They lie in a working directory that a restart clears (8.1). And the reference test feeds
   the prototype's numbers in for traits, pathways, crossings, courses, waviness and the
   nerve fibre bed: the package's own draws for these are new, are held by a pinned eye
   (test 58) and by nothing measured until work package I has run. A pattern with the
   drawn table has no reference network at all: the table is held against the prototype of
   its design (test 74), what the beds make of it by the invariants and by the report.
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
12. **Section 3.6 is a placeholder, and section 4 an interim rule with declared misses.**
    The nerve fibre bed that is carried is long parallel lines that stripe a superficial
    slab, and its reach holds in test and not by its text; it is behind an interface (3.6),
    and its text follows. The drawn table of section 4 is decided for now, and these are
    its declared misses, as the comparison that chose it words them (six eyes, the snapshot
    of the generator; 7.3):
    - *the labels of large vessels*: 2.79 mm/mm2 of labelled length where graders drew 4.4
      on ROSE-O, and 6.5 +- 3.2 artery-vein crossings where they marked 17.2 +- 8.4 and 10
      to 28 are tolerated (with every row drawn: 4.04 and 20.0). The labels of a network are
      exact for its picture; what is short is the eye;
    - *the number of pathways* (E6): 6.1 and 6.0 per mm2 where 7 to 13 are tolerated: an
      expected miss, a stem stands for a small tree of twigs;
    - *the bright end*: the line at half of white is 5.5 mm/mm2 where a real picture of one
      device has 7.6 +- 1.3, at an instrument model's start values;
    - *the trunks*: straight vessels to the fovea at about twice the real number on the
      outer circles; they are the node table's, kept by any rule that keeps the fundus
      picture;
    - *flow*: F6 out of tolerance in every eye (risk 1);
    - *the end of a stem* is blunt where half of its blood goes down.
    Beside the misses: nothing of the rule has run on the pattern of this specification; its
    four numbers (the radii 0.8 and 1.2 mm, 1.2 mm2 per mm, the tip share 0.5) are start
    values set on four eyes or fewer; the length of the superficial bed and the entries of
    a stem to the deeper beds have to be set again with it, and one number set on a few
    eyes did not hold the length in a seventh; and the prototype keys the kind of a stem's
    tip by a row number, which the package must not (test 73). What is still missing, a few
    long, crooked side branches of 15 to 25 um and fewer, less straight trunks, no rule of
    the network gave; it would be the growth engine's to give, and the engine does not
    change.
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
    with a graph library; the port has a function of its own (in `places`) for the blocks of a graph
    (about 80 lines), held against the library where it is installed (test 31). A fault in
    it would leave dead vessels standing or take live ones out; test 43 would show the
    first, the reference test the second.
17. **A local change through a subclass of the layer model thins a bed and does not clear it** (1.1,
    test 61; measured by H2, entry 12 of 9.0): growth reads the length asked through seeds and drive,
    tips grow into a hole from its rim and the places of the pathways stay, so a disc of 0.3 mm in which
    nothing of the deep bed is asked keeps 23 to 48 % of that bed's length. A region without the
    capillaries of a bed is work after the port.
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
    ophthalmologists or trained graders. The drawn table rests on one independent
    comparison of six eyes, one field, pictures through an instrument model at its start
    values, and judgements by eye that were an AI model's. One experiment, not checked
    independently, found that the rule of the labels and the choice of slab moved the score
    of a trained network more than the pattern did; it is why this version ports and does
    not redesign, and it is not established. If it holds, the labels that the drawn table
    changes (risk 12) weigh more than the pattern that it leaves alone.
21. **The role of the ring is not the chain alone.** Step 9h of 3.1 gives the role of the
    ring to a grown capillary wherever the laid chain has no sample in a bin of half a
    degree, which happens when the chain has fewer than 180 nodes: in two of the eight eyes
    that were measured (28 and 19 pieces, up to 80 and 85 um outside the outline) and, by
    the traits of the package, in about one eye of three. No place and no lumen depends on
    it; a label does, and `outline_mm` of the description is the chain, so a reader who
    takes the pieces of role 8 for the outline of the zone is wrong in such an eye. The
    port carries the rule as it runs (question 16).
22. **Two readings of one network.** The numbers of section 7 were measured by lumens and
    labels; the functions of the package read roles. Work package L ports the measurers'
    reading for the rows that need it, and the report prints both where they differ. One
    function, `first_beds` (E2), has no measured definition at all: what this text gives is
    a proposal.
23. **Sizes are lower ends.** 7,400 lines of package code and 49 days are reckoned from the
    prototype's lines; the base's own modules are half as long again per line of code, and
    their tests longer than the modules (9.3).

### Questions that only the owner can answer

1. **The drawn table** (section 4) is decided for now, with its misses declared (risk 12).
   Three things in it are the owner's. (a) *The default.* The pattern and its reference
   networks were made with every row drawn; the rule that was chosen has run on the
   snapshot of the generator only. Should `stems` become 1 as soon as work package M is
   merged, or only when the drive of the superficial bed and the entries of a stem have
   been set again on the pattern and the report of I has both tables? This text does the
   first and marks the commit. (b) *The labels.* With the drawn table a 3 mm field has 2.8
   mm/mm2 of labelled vessel and 6.5 artery-vein crossings where graders drew 4.4 and
   marked 17.2, and with every row drawn 4.0 and 20.0; the pictures are nearer to real
   ones with it. If the rule of the labels moves a trained network more than the pattern
   does (unverified), which of the two is the dataset to be nearer to? (c) *One pathway per
   tip, or one per stem.* What was built has one pathway, with a kind of its own, for every
   tip of a stem; the text of the comparison names a stem with its branches as one pathway.
   Nothing was built so. Which is meant?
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
6. **Where the reference files are to live.** About 60 MB for what the reference test reads
   (three networks, three grown eyes, the ten core files of the prototype and the two
   files they import), and with them the stage records, the networks of five more eyes and
   of the 6 mm field, three flow files and the report of the second measurement, which the
   solve's test and the report of I read (about 9 MB per network of 3 mm; the records have
   not been made, so their size is not known): the data directory of whoever ports (the
   tests are skipped everywhere else), an asset of a release, or the repository with
   large-file storage? Today they lie in a working directory that a restart clears. And may
   a copy of five of the prototype's functions, which make generators, stand in the test
   tree as the source of the numbers that are fed in?
7. **The graph library.** A function of the package's own for the blocks of a graph (risk
   16), or `networkx` as a new requirement?
8. **The next panel.** Human graders or AI raters again; and with which nerve fibre bed and
   which trees, since both are about to change?
9. **Variation not modelled**: age, sex, axial length, left eyes, fellow eyes. Needed for
   the first dataset?
10. **The ROSE-O counts** (17.2 crossings marked on 39 images; Ma et al. 2021, Hao et al.
    2022, doi:10.5281/zenodo.12775880) stay as targets G1 and G2, and the labelled length of
    4.4 mm/mm2 comes with G7: numbers measured on ROSE, which may be published with that
    citation. Section 4 also holds counts on pictures of the training folder of ROSE-1
    (numbers only, the same citation). No image or label of ROSE is in this document or in
    anything it asks to be built, the reference files hold none, and no test folder was
    opened.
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
16. **The role of the ring** (risk 21). Give role 8 to the laid chain alone, so that the
    pieces of that role are the outline of the zone in every eye? It would change labels
    and no place, and no label in the three eyes of the reference test; but it is a
    departure from the code that was measured, and this text does not make it. If yes, 3.1
    step 9h is not run in the superficial bed, and target D6 and test 44 read by role.
17. **Who sets the numbers of the drawn table, and on which eyes.** The four start values of
    the rule, the drive of the superficial bed beside it, and the entries of a stem (section
    4) were set by the builder of one design on four eyes or fewer of the snapshot. Work
    package I prints the tables on eight eyes of the package; is setting them part of the
    port, or a stage of its own after it?
18. **The second reading of a network.** Should the package keep the measurers' reading by
    lumen and label beside its own by role for good (two columns in every report), or only
    until the two tables have been compared once (risk 22)?

## Appendix: the parameters

Every number of sections 2 to 5 that a user may want to change is an entry of one of two
dictionaries, `layers.LAYER_PARAMS` (built) and `bed_params.PARAMS` (new; a module of its
own so that the plan, the fields, the places and the field builder can all read it, 1.1;
given again as `fields.PARAMS` and `capillaries.PARAMS`), so that it can be configured and
checked. An entry is a number or a flat tuple of numbers. Lengths are mm unless um is said.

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
- **X**: the drawn table of section 4: set by the builder of its design on the snapshot of
  the bed generator, on one acquisition of four eyes or fewer, beside counts on pictures of
  the training folder of ROSE-1 and of OCTAGON (neither a test part); not varied by the
  comparison that chose the design. **Start values**: they have not run on this pattern.

**What was set on data, and on which.** Everything marked C8, J, G, P or X. Eight further eyes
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

### A.2 `bed_params.PARAMS`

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
| `drive` (by bed) | 1.30, 0.53, 0.40 | step 1 | the first J (eye 6001: the density in the ring; the design before had 1.62); the others S (C8). All three with every row drawn: the first is to be set again with the drawn table (4; its design had 1.04 on the snapshot, which did not hold the length in every eye) |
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
| `arms_icp_feed`, `arms_icp_drain`, `arms_dcp_feed`, `arms_dcp_drain`, `arms_dcp_foot` | (3, 0.085), (2, 0.085), (2, 0.085), (3, 0.085), (3, 0.085): number, length mm | 5.1 | U; the last **J** (eye 6001; the count of vessels at a foot in another design of the second round). The entries of a stem are to be set again with the drawn table (4; its design had (6, 0.085), (5, 0.085), (3, 0.085) for the first three, not carried) |
| `landings`, `flow_per_landing` | (1, 2); 6.0e-4 mm3/s | 5.1 | U. Likewise to be set again (its design had (1, 6) and 0.8e-4, not carried) |
| `collecting_begins` | 0.8 | 5.1 | S; T (E4) |
| `bridges`, `bridges_edge`, `deep_inlets` | (9.0, 1.7) per mm2; 8.5 per mm; (25 per mm2, 0.09 mm) | 5.2 | U; the last S |
| `tip_tie_reach` | 0.08 | 5.2 | D |
| `a1`, `a2`, `a3`, `v1`, `v2`, `v3` | 1.22, 1.58, 2.2, 1.42, 1.75, 2.9 capillary lumens | 5.3 | An 2020 (8.4, 10.9, 9.8, 12.1 um on a capillary of 6.9 um); `a3` U; `v3` T (E4: 18.8 um) |
| `lumen_clip`, `vessel_lumen_sd` | (0.62, 1.45); 0.10 | 5.2, 5.3; 3.2 step 4 | U |
| `prune_reach`, `prune_check_shrink` | 0.5; 0.3 | 3.2 step 11 | D (with 0.35 mm one test build left a strand of 0.25 mm standing) |

**The drawn table** (section 4: "Decision" and "The rule, step by step")

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `stems` | 1 (0 until work package M is merged, and in the reference test) | 4: 1 the drawn table, 0 every row of the node table | the decision of section 4; the pattern was measured with 0 |
| `keep_um` | (15, 23.5) um of average lumen: inside, outside | 4, item 2; step 2 | 23.5 um is the anchor `twig` of `geometry.GEOMETRY_PARAMS` (0.485 mm2, the thinnest twig that a fundus photograph shows); 15 um the label cut of version 2 (0.205 mm2). The prototype's `cut_inner_um`, `cut_um` |
| `keep_radii` | (0.8, 1.2) mm from the fovea | 4, item 2; step 2 | **X**. The prototype's `cut_radii` |
| `stem_give` | 1.2 mm2 of tissue per mm of stem | 4, item 3; step 5 | **X** (0.6 and 2.4 were tried on one or two eyes; unverified). The prototype's `give_per_mm` |
| `stem_tip_share` | 0.5 | 4, item 3; step 5 | **X** (0.2 and 0.7 were tried; unverified). The prototype's `tip_share` |
| `stem_piece`, `stem_least` | 0.025; 0.008 | 4, step 5 | D. The prototype's `step`, `least` |
| `label_um` | 15 um of average lumen | 4, item 5 | version 2's label cut. Read by no rule of the network: it is written into the description for whoever makes labels |

**The plan of an eye** (section 4, "What the plan makes of the drawn table")

| Name | Default | Used in | From |
|---|---|---|---|
| `artery_fed_straight` | 0.21 | 4, the plan, item 4 | U; An 2020, Cabral 2022 |
| `venous_kinds` | (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01): S, SI, SID, ID, I, D, SD | 4, the plan, item 4 | U |
| `deep_cover`, `collecting_apart`, `collecting_from_terminal` | 0.45; 0.40; 0.26 | 4, the plan, items 4, 5 | U |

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
| `branch_room` | the two probes of a branch where `grow` is given no room function, and (its larger number, 0.030) a pad of the occupancy that `room_most` exceeds. The pattern always gives the function (`room` / D), so in the port `side_room` is required and the pad is `room_most` + `cell` |
| of the design of the drawn table: `floor_lumens`, `wave_um`, `wave_lengths`, `wave_rise` | off in the design (a floor of capillary lumens for a stem; a swing of a stem about the course of the node table, which was tried and moved no count) |
| of the same design: its bed parameters (`landings` (1, 6), `flow_per_landing` 0.8e-4, six, five and three short vessels, the drive 1.04 of the superficial bed) | the need is carried (section 4, what has to be set again); the numbers were set for the snapshot of the generator and are not |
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
  samples for the innermost vessels; the factor 0.98 x `a1` from which a grown piece is an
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
- *The drawn table (4)*: the cube root below the least flow of the node table in the law of
  lumen against flow; a stem never wider than the row it lies on nor than the piece it
  hangs on.
- *The nerve fibre bed (3.6)*: 520 candidates per mm2 in tiles of 0.25 mm; the ellipse 0.55 x
  `rpc_length` by 0.567 over the number per mm; steps of 0.012 mm; the wave of 1.6 um over
  0.12 to 0.5 mm; vessels of 30 um and more, their radius + 4 um; at least 8 points; none
  within 0.55 disc radii, a side ends within 0.5; the fibre direction of item 3 (1.7 mm and
  43.8 degrees are `nfl_ring` and `nfl_bend_floor` of the layer model).
- *The solve (5.4)*: the grid of 20 um for the demand of a root; a segment of a tree not
  shorter than 1e-5 mm and a piece of the solve not shorter than 1e-6 mm.

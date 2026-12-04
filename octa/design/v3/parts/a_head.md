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


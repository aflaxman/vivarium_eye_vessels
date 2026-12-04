# The two reviews of version 3, finding by finding

What became of every finding of `review_code/` (its summary and `log.md`; numbered C1 to C16
here in the order of its summary) and of `review_builder/review.md` (its own labels), and of
the two notes that arrived while they were at work. Every finding was checked again against
the prototype's code (`octa/round3/combined/proto`), the base (`wt/cap_base`, commit 6acab4b,
nothing uncommitted) or the delivered networks before the text was changed; "re-run" names a
check of a reviewer that was run again, with its output in `checks/rerun/out/`. Sections are
those of `capillaries_spec_v3.md`; the text as the reviewers read it is in `before_reviews/`.

"Holds": the finding is right against the code. "Taken": a proposal that is no question of
right or wrong, taken as proposed. "Not taken": with the reason.

## Where the two reviewers disagree, decided by the code

| Question | Code reviewer | Builder | Decided | By what |
|---|---|---|---|---|
| Step 9h in the superficial bed (grown capillaries get the role of the ring where the chain has fewer than 180 nodes) | port it as it runs, reword D6 and test 44, ask the owner | do not run 9h in the superficial bed, as a declared departure from the code | **ported as it runs**; question 16 for the owner; risk 21 | `bedgrow.grow_bed`, lines 306 to 323, runs it for bed 1; rule 1 of 9.0 (no rule is improved on the way); the measured networks have it (eyes 6006, 6007). Re-run: `k05_rerun.txt`, `c06_rerun.txt` (eye 6006: 44 of 720 bins without a sample of the chain, 27 grown capillaries, 4.1 to 79.4 um outside) |
| Test 44: how near the chain is to the declared outline | 5 um (4.11 um measured in eye 6002) | 6 um, measured along the direction from the fovea (4.07 um in two more eyes by the shortest distance) | **6 um along the direction from the fovea**, with the code reviewer's two clauses (a piece of role 8 off the chain lies within `ring_depth`; the test also runs on an eye whose chain has fewer than 180 nodes) | offset 1.5 um plus `ring_warp` 0.15 x 4.5 um x the noise, which is not bounded at 3 um; the text measures "outside an edge" along the direction from the fovea (2.4) |
| Who reads on the lattice of 20 um (`LatticeField`, `on_lattice`) | one owner should be named (its proposal breaks off in the summary) | `LatticeField` listed under E, `on_lattice` under F | **F**: `fields._Lattice`, through which `BedFields.length` and `BedFields.axis` read; `grow_bed` is given the functions as they are read | 3.1 says that whoever gives `grow_bed` the two functions gives them read on the lattice; `bedgrow.py`, lines 33, 34; `field.py`, line 438 |
| 7.1, the cone | cone for every node, with one exception for a live end within `tip_reach` | the same rule, as three cases | **one text** (the code reviewer's form) | `sprout.py`, line 333; the two agree in substance |

## The code review

| # | Where | Finding | Holds? | What changed |
|---|---|---|---|---|
| C1 | 0.2 item 5; 3.2 step 13; 3.1 step 9j; `Bed.a`, `Bed.b` | A vessel of a grown bed longer than 12.5 um is written in two pieces or more and its points take the swing, to the left of the vessel from a to b; a and b of a grown piece are set by the ways | holds (`assemble.courses`, line 64 and 90 to 95; `bedgrow.grow_bed`, 334 to 338; re-run `c06_rerun.txt`: 16,489 of 101,501 vessels in eye 6001) | 0.2 item 5 rewritten; 3.2 step 13 (pieces; sideways; the first node of a grown piece); 3.1 step 9j (every piece handed on with a first and a second node); 9b and 9d say what a cut does to the order; `Bed.a`, `Bed.b` in 1.1; test 21; stage records hold the first node |
| C2 | 3.1 step 7, 7.6; 6.3 item 1 | The probes of a branch read the occupancy after the nodes of the round are entered | holds (`sprout.py`, line 575 before 613 to 637) | 3.1 step 7 (head), 7.6; 6.3 item 1; 6.2 (reach rows); 0.2 item 8 (new) |
| C3 | 3.0 (c); 3.1 step 9j; 5.2 items 2 to 4; 3.6 | "A node of a bed" is a node on which a piece stands and that is no place | holds (`bedgrow.py`, lines 341 to 349) | 3.0 (definition); 3.1 step 9j; 5.2 (head paragraph and items 2 to 4); 3.6 (`NerveFibreRequest.nodes`, item 6); `Bed.of_place` in 1.1; tests 21, 26, 32. One sentence of the builder checked with a script of my own (`checks/c07_bridge_on_ring.py`): in eye 6003 one capillary between beds stands on a node of a piece of the ring's role |
| C4 | 8.1, R6; 1.3 | The prototype's `avascular_zone_outline_mm` is the declared outline (59, 72, 68 points), not the chain; its layer grid starts at the corner of the built box | holds (`assemble.make`, 319 to 331; `save_layers`, 356) | Q6 rewritten as proposed; "How exact the port can be"; the grid row of 9.1 and of the port map |
| C5 | 3.1, 7.1 | The cone is waived for the end of a live tip within `tip_reach` | holds (`sprout.py`, line 333) | 7.1, first and last item; 7.4 and step 8 ("without the cone" leaves rank or opposition) |
| C6 | 3.1 step 9h; 1.3; D6; test 44 | Role 8 on grown capillaries where the chain has fewer than 180 nodes | holds (above) | 3.1 step 9h; 0.1 (row of the ring); 0.2 item 9 (new); D6 reworded; test 44; risk 21; question 16. Added from the builder's count, re-run (`r12_rerun.txt`): 97 of the seeds 0 to 299 have such a chain |
| C7 | 3.2 step 1; 6.2 | The radii of the outlines of eyes 6001 to 6003 were wrong (0.386 / 0.468 / 0.412 and 0.531 / 0.617 / 0.664 mm); 0.74 mm for 0.64 | holds (re-run `c27_rerun.txt`) | 3.2 step 1 (the paragraph on the constant 1.3 mm, with rho 1.28 / 1.37 / 1.41); 6.2 (0.74 mm) |
| C8 | head of 3.2; 3.1 step 9f; 3.2 step 6; 3.3; 6.1 | A noise named without a component has component 0; `waves` without a component draws other keys | holds (`hashing.Noise`, lines 80 to 88; `bedgrow.py`, 274; `field.py`, 378, 514; base `tissue.waves`) | head of 3.2; 9f; 6.1 (the bullet on noises; rows `ripple`, `rim`, `sleeve`); 1.1; 9.1; test 3 |
| C9 | 3.6 item 6; 1.3 `pathway`; R5 | The venule that ties a radial capillary has no unit; the arteriole has the unit of the feeding twig | holds (`field._radial_capillaries`, lines 1177 to 1179) | 3.6 item 6; 1.3 (`pathway`); test 25 |
| C10 | 3.1 last paragraph; 6.2; test 14 | A round with a branch reads 0.064 to 0.124 mm; 24 rounds 1.3 / 1.9 / 2.1 mm by rule | holds (`sprout.py`, lines 623 to 633; the arithmetic done again) | 3.1 last paragraph; 6.2 (two rows; the sum about 5.5 mm); risk 2; test 14 (a room of 0.02 mm, compared more than 1.4 mm inside, which the rule guarantees: 1.24 mm and 0.08 mm; the reviewer's numbers for the test taken with a smaller room so that the rule covers them) |
| C11 | A.3 `branch_room`; `side_room` | `grow` reads both numbers of `branch_room` when it is given no room function | holds (`sprout.py`, lines 201, 623, 624; default (0.016, 0.030)) | `side_room: Field`, required, in 1.1 and 9.2 B; A.3 row; 9.0 (list of departures); test 14 |
| C12 | 3.1, the occupancy; stage records | Nothing holds a tip inside the padded box; a node beyond it goes into the border cell; the lattice reads its border cell | holds (`sprout.py`, line 86; `bedgrow.py`, 33, 34) | 3.1 (paragraph after the occupancy; the lattice in the head); 6.2; 8.1 (stage records); test 39 |
| C13 | 5.1 items 6, 7 | Item 7 takes the twigs of the pathways of the field only; item 6 lists pathway by pathway | holds (`field.py`, lines 640 to 656) | 5.1 items 6 and 7 |
| C14a | 1.3, roles 2 and 3 | Factor, kind and role are of the piece, not of the strand | holds (`bedgrow.py`, 260 to 284) | 1.3; 3.1 step 9g ("piece by piece"); A.4 |
| C14b | 3.1, 7.1 | The memory of the tips that joined a tip moves once per call of `fuse`, up to three in a round | holds | 3.1, 7.1 |
| C14c | 3.1; 6.2 | The second wave reads 0.04 to 0.4 mm (0.043 / 0.044 / 0.046 on the plateaus) | holds | 3.1 step 5 and last paragraph; 6.2 |
| C14d | 3.4 rule 1 | The nodes of the box are the rows that are an end of a segment both of whose rows lie in the widened box | holds (`field.py`, 111 to 113) | 3.4 rule 1; test 36 |
| C15 | tests 15, 17, 18 | A fusion is held against the barrier at its middle only; three crossers need two or three passes; of two equal angles the first is taken | holds (`sprout.py`, 341 to 356, 721 to 729, 778) | tests 15, 17, 18 as proposed; 3.1, 7.1 and 9d say it too |
| C16 | `port_map.md` | `Net.finish` holds a rule; one owner for the lattice reading; `grow.ensure_sprouts.ext` has no row | holds (`beds.py`, 264 to 274) | port map: rows of `Net.finish`, `LatticeField` (F), `ext`; 9.2 H2 and F. The proposal breaks off in the summary; completed as in the first table above |

## The review by a builder

| # | Finding | Holds? | What changed |
|---|---|---|---|
| A9 | Test 5 asks for nested polygons; they are not (89 and 13 of 100 eyes) | holds (re-run `r05_rerun.txt`, `r16_rerun.txt`: smooth lines nested in 100 of 100, by at least 4.46 and 67.4 um) | test 5 as proposed; 2.4 ("The three polygons are not nested") |
| A7 | The measuring functions for 18 rows do not exist; three functions read roles that are gone | holds (base `capillary_anatomy.py`: `first_beds`, `deep_bed_inflow`, `collecting_venules`; the names of its functions) | new work package L (9.2), wave 2; tests 63, 75; section 7 (the two readings; the kind of a row). The three definitions that the builder proposed were held against the measurers' code, as he asked: for E3, E4 and E7 the measurers' definitions of `r2deep.py` are taken (by label and lumen, not by role); for E2 the measurers have none, and the builder's stands, marked as a proposal (risk 22) |
| A7c, A8 | `removed_share` sums every number of the record; `meta["removed"]`, `meta["flow"]`, `meta["parameters"]` have no keys | holds (base, `removed_share`, `_numbers`) | 1.3 (keys of `removed`, `flow`, `parameters`, `provenance`); 1.1 and 9.2 A (`removed_share` returns `saved_share`); tests 47, 54, 59, 62 |
| A3 | No public function for the normal number of a name | holds (`bedgrow.py`, line 273; base `tissue`) | `tissue.normal_of` in 1.1, 6.1, 9.1, 9.2 A; 3.1 step 9f; test 2 |
| F1 | The fall and the fill-in of a bed alone are not public | holds (base `Layers`; `field.py` `svp_density`, `has_icp`) | `Layers.fall`, `Layers.filled` in 1.1, 2.2, 9.1, 9.2 A; 5.1; test 6; "seven methods" |
| A1, A2, A4, A5, A6 | `STREAMS` membership; the key as an array; `linspace` and Python's round; `blend` and `depth_noise` refuse bed 0; trait 17; `PATHWAY_ROLES` | hold (base) | 1.1; 2.4 item 3; 2.3 (index 17 free, mended in the spliced table by `assemble.py`); 1.3; tests 1, 4, 6, 8, 10 |
| A7e, A7f | J1 leaves `TARGETS`; a column "kind" in 7.2 | taken | 7.1 (J1), 7.2 (kind) |
| B1 | A box is (x0, x1, y0, y1) in the package and (x0, y0, x1, y1) in the prototype | holds (base `tissue.Box`; `sprout.py` 78, 79, 106, 107; `field.py` 99) | "Words" in the head; 9.1 (first row); 9.0 (adapters); port map (a paragraph and the rows); test 13. Not taken: a check that would catch it (a box about the origin read in the other order is a valid box) |
| B2 | = C5 | holds | as C5 |
| B3 | = C2 | holds | as C2; his sentence on the node at which a tip was born is in 7.6 |
| B3a | = C11 | holds | as C11 |
| B6 | = C12 | holds | as C12; the border of nine cells is in 3.1 |
| B4 | The result of `grow` has no definition | taken | 9.2 B (the names of the result); 8.1 (stage records) |
| B5, B1a, E2a | `place` in `tips`; what `seeds` returns; the rank of a fixed node | hold (`bedgrow.py`, 123 to 128; `sprout.py`, the first write of the occupancy) | 9.2 B (`tips` without `place`; `seeds`; `grow` gives a fixed node its rank itself, as the code does, in place of the `fixed["rank"]` that the builder found acceptable); 3.1 steps 2 and 6 |
| B7 to B12 | Twelve details of growth that the text had right or left open | hold | 3.1: rounds counted from 0; 7.1 (age 0); 7.4 (seam, "ended", arm steps); 7.6 (due raised by 2); the second wave (even cells in absolute numbers); 9b (order of pieces after a cut); 9c (among the strands that may go) |
| B14 | Test 17 | = C15 | as C15 |
| C-R6 | = C4 | holds | as C4 |
| C2 | The two methods that the reference overrides have no signature; a share fed back through 0.25 + 0.75 h does not return to the bit | holds (`plan.py`) | 8.1 (what is fed in, item 2); 9.2 D |
| C4, C5 | The ten files do not run alone; a converter of the prototype's files is needed by C, K and I | hold (`plan.py` imports `grow.py`; `assemble.py` the kit's `interchange.py`; `wire.py` `networkx`) | 8.1 (what C copies; "The prototype's files as tables of the format"); 9.2 C (`as_format`, `convert.py`), K, I. His converter was not run again; its result is passed on with its script named |
| C1, C3 | Which eye Q2 to Q6 are built from; the places at which the three draws are read | hold (`field.py`, 151; `assemble.courses`) | 8.1 (items 2 and 5); 3.2 step 13; 3.4 rule 3; 9.2 D |
| C6, C7 | The build object; the grids; a second difference of arithmetic (the length asked) | hold (`Layers.bed_length` on the base against `beds.icp_density`) | 8.1 (stage records; "How exact the port can be"); 9.2 H2; 9.1 |
| D1 | The twig: head and section 4 differed by one row per twig; the code has the head's | holds (`plan.py`, 90 to 96) | "Words"; section 4 ("What the plan makes of the drawn table", item 1); test 28 |
| D2, D3, D5 | Nearest by the way in the plane; all pairs at once; a beginning for every terminal | hold (`plan.py`) | section 4 (the plan, items 3 and 5); `pathways` in 1.1. Not taken as worded: "two at one place count as 1e-6 mm apart" (in the code two points at exactly one place have no line and do not move each other; written so) |
| D4 | The interface of section 4 is too narrow for stems (segment, role, the flow at a fork, test 42, the contract of a rule) | holds | section 4 (the interface: `segment`, `role`, `node`, `along`; `DrawnRule` with its contract; what a rule has to keep); 1.3 (drawn pieces); test 42. His point (3) holds for the flow that a rule gives; the flows of the plan add up at every fork by the hand-over, and the text says both |
| D8 | Test 30 and the substitution of D gate wave 1 and need later waves | holds | 9.0 (table of waves); tests 30 and 34 in two halves |
| D7 | A terminal without a site is not exercised in eyes 6001 to 6003 | holds (`checks/c05_sites.py`: no terminal of eye 6001 is without a site) | 1.3 (the name of a terminal); with stems most tips have none, hence test 73 |
| E1 | Step 9h in the superficial bed | holds; his remedy not taken | first table above |
| E2 | = C3 | holds | as C3 |
| E1a, E4, E5, E7 | `lumen` in mm; a piece to itself goes; the name of a piece after step d; the ripple; no place of a deeper bed is a port; `Bed.innermost` has no reader | hold | 1.1 (`grow_bed`; `Bed` without `innermost`); 3.1 steps 9a, 9f; 5.1; port map |
| E6 | Tests 21 and 22 | holds | `Bed.factor` (1.1, 3.1 step 9e, test 21); test 22 in wave 3 |
| F1b | The free steps of a tip read the sleeve number also where it is no sleeve | holds (`field.py`, line 599) | 5.1 item 4; 3.3; `Drawn.sleeve` and `Drawn.has_sleeve` (9.2 F); tests 33, 37 |
| F2 to F6 | The built box; rows and points between; all nodes near a crossing change; three nearest first; out is away from the fovea; a polygon read by interpolation | hold (`field.py`) | 9.2 F; 3.4 rules 1 and 4; 3.2 step 3; 2.4; tests 36, 38 |
| G1 | The pieces of a radial capillary have no names | holds (the prototype has none) | 3.6 item 4 (names by hash); 6.1 (row `nfl_capillary`); tests 25, 26 |
| G2 to G5 | Eight details of the rule that is carried | hold (`field._radial_capillaries`) | 3.6 (request; items 1, 3, 5, 6) |
| G6 | Version 2's role numbers in the spliced text | taken | 3.6 |
| H1a | `wiring` is given types of `fields`, which it may not import; two packages in one test file | holds | `places.py` (1.1, 9.2 H1); `tests/test_retina_places.py`; test 35 |
| H1b | What the three functions hand on | taken | `PathwayPlaces` (1.1, 9.2 H1) |
| H2 to H5 | Straight distances; beta; off the nerve head; the radius along a collecting venule; "where there is none" | hold (`field.py`, 798 to 894) | 5.1 (items 3, 4, 6; the deep bed, items 2 and 3); 5.2 item 1; test 33 |
| H6, H7 | `may_go`, `stays`; the record of `dead_branches` | taken | 3.2 step 11; 9.2 H1 and H2 |
| H2a | = C1 | holds | as C1 |
| H2b | `network.provenance` holds tuples and needs the geometry parameters | holds (base) | 1.3 (`provenance` from `nodes.attrs["metadata"]`); 9.2 H2; test 59 |
| H9 to H12, H14 | l in space as grown; the bow for joins and ties only; names of vessels between beds; what `check_field` returns; equal nodes | hold | 3.2 step 13; 1.3; 1.1 |
| H2c | Test 44 | holds | first table above |
| H15, H16 | `strand` at the border of what is saved; the minutes of the suite | hold | 1.3; test 50; section 8 (fixtures) |
| H2d | Nothing asks that the new modules compute the same when numpy raises | holds | test 66 |
| K2 | Test 47 asks 1e-9 where 1.5e-9 was measured | holds (`hemo.solve` documents 4e-10 to 1e-7) | test 47 (1e-7; `largest_imbalance`); F1 |
| K1 | Four details of the solve | hold (`flow_solve.py`) | 5.4 items 1 to 5; 9.2 K |
| I1, J1 | The seeds and pictures of the report; the option of the observer | taken | 9.2 I and J; test 65 |
| P1 | No one place for the parameters that every module can reach | holds | `bed_params.py` (1.1, appendix, 9.0, 9.2 A); test 35 |
| P2 | Files and waves | holds | 9.0 |
| P3 | Sizes | holds (his counts read again: 3,389 lines of code; 608 of 3,062 lines of five files over 94 characters) | 9.3; days A 3, C 5, D 2; risk 23 |
| P4 | R1 to R6 named twice; rule 1 of 9.0 has exceptions | holds | Q1 to Q6; 9.0 (the list of departures). He proposed E1 to E6 for the name; Q was taken because E1 to E8 are targets |
| - | The delivered files are refused by `interchange.load`; with a converter and twelve roles eye 6001 is accepted | not run again; passed on with its script named | 8.1; 9.2 C |
| - | J has to say that the shipped specification asks for no field | holds | 9.2 J; test 65 |

## The notes that arrived

| Note | What it asks | What changed |
|---|---|---|
| 22:04 | Section 4 takes the drawn table of the design that the comparison chose; consequences into the other sections, each marked as measured on the snapshot; declared misses into 7 and 10 in the words of the comparison; the key of a stem's tip as a requirement; the numbers as start values; the bed length to be set again; a work package with the six tests; no dependence on the engine study | Section 4 written anew from `macula/judge/judge_answer.md`, section 11, and from the code of the design (`dissolve.py`, read in full); 1.3 (roles 0 and 1, drawn pieces, the name of a terminal, `drawn`); 3.3, 3.4; 5.1, 5.2; 5.4 (the stems solved with the beds); 7.3 (new table) and the rows of 7.1; risk 12 and questions 1, 17; appendix (the table of the drawn table; source X); work package M with tests 67 to 74; D31 |
| 23:06 | The engine does not change; nothing of its closing stage goes into the specification | Section 4 takes the node table as it comes; the head and risk 12 say that the engine does not change; no parameter, test or package names the engine |

## What I decided beyond the findings, and why

| What | Why |
|---|---|
| A terminal without a site is named by (vessel type, the 1 um cell of the node of the row of the node table on whose segment it lies) | The note asks that the key be "the segment of the node table on which the tip lies"; a segment needs a name that is no row number. Checked: vessel type and the 1 um cell of a node name every row of six node tables once (`checks/c06_segment_names.py`) |
| In a solve the kept segments are the trees and the stems are solved with the beds (5.4) | It is how the comparison measured the drawn table (its section 11, "5.4, touched"), and with every row drawn it is the solve that both measurers of the pattern ran |
| A capillary of F3 to F6 is by role in the package; the measured numbers are by lumen; both are printed | The comparison's sentence on 5.4; the base's `capillary_flow` reads roles already |
| Test 43 asks that the terminals with nothing at them be exactly those that the description lists, not that there be none | With the drawn table 4 to 8 terminals per field stay bare by rule (7.3); "none" would fail on a correct port |
| D6 is measured as "the pieces of role 8 hold a closed chain about the fovea", with the pieces off it counted | So that the row can be measured on a network in which 9h marked grown capillaries, without a rule that the code does not have |
| `stems` is 0 until M is merged and 1 after; the reference test pins 0 | The pattern and its reference networks were made with every row drawn; the drawn table is the decision of section 4. Whether the default waits for the beds to be set again is question 1 |
| Tests 67 to 72 are the comparison's six; 73 (the key of a tip), 74 (the table against the prototype of its design) and 75 (the measuring functions) are added | 74: the port of the rule needs a judge as the port of the pattern has one |

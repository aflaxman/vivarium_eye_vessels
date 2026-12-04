# The three capillary prototypes, tried as code to put into the package

Three prototypes of the capillary beds and of vessel depth ("mesh", "units", "growth") were copied, run on eyes that their designers did not use, read, changed from outside and timed. This note says what each does when someone else runs it, what it would take to own it, and which parts I would build on. It says nothing on how the beds look or how well they meet the anatomy targets; that is for the other judges.

## 1. Verdict in short

- **All three run** on the new eyes (seeds 3011 and 4242) in every field asked for, in five odd fields and with five changes made from outside. The same call twice gives the same bytes in all three. None touches the growth state, the node table, the generator of the engine or numpy's global generator (compared entry by entry).
- **None goes into the package as it is.** Each has faults that a user would meet in the first week:
  - *mesh* injects 29 to 36 % of the arterial inflow at nodes inside the meshes instead of through a vessel, leaves 32 to 42 % of the drawn twigs that end in a field without any connection at their tip, and lets the lumens of a drawn artery and a drawn vein pass through each other at 25 to 39 % of their crossings.
  - *units* gives another network on another kind of processor: with numpy's AVX-512 code switched off, 0.3 % of the segments of a 3 mm field are other segments, a third of the lumens are other numbers and 1.5 % of them differ by more than 1 % (up to 28 %). The cause, traced in 5.2, is two hashes of floating-point numbers in a row, which turn one last digit of numpy's `arctan2` into another random number. Its lumens depend on the field (a third of the segments), and a 12 mm field needs 3.8 GB.
  - *growth* lets flow decide which capillaries stay. It keeps that independent of the field by an ingenious tiling, but every change that touches flow moves capillaries well beyond the place of the change: veins 1.3 times as wide leave 56 % of the segments of a field in place, and a lesion of 0.3 mm radius changes the bed 0.6 mm and more beyond its edge. It leaves 27 to 36 % of the drawn twig ends unconnected, and outside the finely meshed part of the retina it writes a network in pieces without a word.
- **What I would build on** (section 8): the code base and the plumbing of *growth* (its `tissue.py`, its `hemo.py`, its boundary conditions of the flow, its staged class, its typed functions and its two parameter dictionaries); for the beds the contract of the *mesh* generator (fields in, rules of bounded reach, no flow in the geometry), because only that gives a lesion that stays local and beds that can be changed one at a time; from *units* the depth of the drawn vessels (it is the only one in which crossing lumens stay apart: 0 to 2 failures per field against 4 to 75) and its rule that every drawn terminal is tied to the beds (0 to 2 % blind ends against 27 to 42 %).

## 2. What was done

- **Copies.** `proto/` of each design was copied to `judging/engineering/<design>/proto/` on 2 December at 23:27 (sha256 of every file kept in `proto_sha256_at_copy.txt`). The growth prototype was still being changed until 23:25; its design note appeared at 23:37 and its model files (`beds.py`, `layers.py`, `hemo.py`, `tissue.py`) were then, and at the end of this trial, the ones copied. No file of a designer or of the repository was changed. Every change to a prototype's behaviour was made from the calling script (a wrapped function, a subclass, a module value), never in its files.
- **Eyes.** Seeds 3011 and 4242, grown once with `plexus.run` and `network.vessel_network` and handed to all three (`eyes/`). 3011 has a large planned zone (0.534 mm) and a caliber trait of 0.948, 4242 a zone of 0.441 mm and 0.963: neither is one of the wide-caliber eyes 2001 to 2006.
- **Fields.** 3 mm at the fovea (both eyes), 4.5 mm on the disc (both), 3 mm at (2.0, -2.5), 6 mm and 12 mm at the fovea (3011). Odd fields: 1 mm on the nerve head, 0.6 mm at the fovea, 1.5 mm at (-9, 0) and at (13, 3), 0.3 mm at (1, 1).
- **Calls.** Each prototype as its own driver calls it, with its own defaults: mesh `build.make_network` (margin 0.4, built 0.9 mm beyond the field), units `assemble.make` with margin 0.6 as its `make_networks.py`, growth `beds.Field(...).build()` (margin 0.4, built 1.55 mm beyond the field).
- **Machine.** Four cores, shared: load average 4.9 to 9.3 while my runs ran (given with every run). One process of mine at a time, BLAS and OpenMP held to one thread. **CPU seconds** are the measure to compare; wall time is given with the load. Peak memory is the high-water mark of the process (`ru_maxrss`); the interpreter with numpy, scipy, pandas and the eye loaded is 144 to 156 MB of it. Python 3.11.18, numpy 2.4.6, scipy 1.16.3, pandas 3.1.1, pyarrow 26.0.1.
- **Not done.** No run on another machine or operating system: "another processor" below means numpy's and OpenBLAS's other code paths on this one. No other scipy version. Changes from outside were tried on one eye and one field each. The sorting of parameters into "from a source" and "assumed" is mine, from the comment at each definition and each design's own tables.

Tools (all in `judging/engineering/tools/`): `run_field.py` (one field, time and memory), `check_network.py` (sanity), `compare_runs.py` (bytes), `compare_fields.py` (segment by segment), `untouched.py` (state before and after), `extra_checks.py` (blind twig ends, flow from nowhere, traces of a grid), `run_variant.py` and `compare_disease.py` (changes from outside and how far they reach), `static.py` (code counts), `sin_paths.py` and `units_paths2.py` (what differs between numpy's code paths). All numbers are in `judging/engineering/engineering_numbers.json`.

## 3. Comparison

Ranges are over the six fields of 3 to 6 mm unless a field is named. "Field" means the field proper, without the margin.

| | mesh | units | growth |
|---|---|---|---|
| **Runs on eyes 3011 and 4242** (7 fields, 5 odd fields, 5 changes) | all | all | all; at (13, 3), outside the fine mesh of the engine, it writes a network in pieces and says nothing |
| CPU s, 3 mm at the fovea | 4.7, 5.1 | 1.5, 1.7 | 10.8, 15.1 |
| CPU s, 4.5 mm on the disc | 11.9, 11.2 | 3.6, 3.5 | 15.9, 24.1 |
| CPU s, 3 mm at (2.0, -2.5) | 6.9 | 1.9 | 11.0 |
| CPU s, 6 mm / 12 mm at the fovea | 17.7 / 52.5 | 4.6 / 17.4 | 20.2 / 43.4 |
| Peak memory MB, 3 / 4.5 disc / 6 / 12 mm | 353 / 464 / 687 / 1,562 | 308 / 702 / 408 / 3,787 | 333 / 433 / 501 / 818 |
| Segments of a 3 mm field with its margin | 119,000 to 146,000 | 167,000 to 173,000 | 68,000 to 88,000 |
| Numbers finite, ids valid, no segment of no length | yes | yes; 266 to 1,094 nodes that no segment uses | yes; 0 to 11 segments twice |
| Drawn vessels are the node table's (place within 2e-12 um, same radius, all the length) | yes | yes (cut into pieces of 12 um) | yes |
| Capillary length that hangs on a drawn artery and a drawn vein | 100 % | 100 % | 100 % |
| Capillaries that end blind in the field | 0 | 0 | 0 |
| Drawn twigs ending in the field whose tip has no connection | 54 of 132, 65 of 155, 136 of 422 (32 to 42 %) | 0 of 132, 3 of 155, 2 of 422 | 48 of 132, 42 of 155, 131 of 422 (27 to 36 %) |
| Vessels inside the design's own recorded outline of the zone | ring wanders up to 43 um inside (3011), 22 um (4242) | up to 28 um, 18 um | up to 28 um, 19 um |
| Lumen above the inner limiting membrane | none | none (23 nodes at (13, 3)) | none |
| Crossings of a drawn artery and vein whose lumens overlap in depth | 26 of 74, 22 of 83, 32 of 130, 45 of 122, 18 of 46, 75 of 226 | 0, 0, 0, 2, 1, 1 | 10, 12, 32, 23, 4, 18 |
| Junctions out of balance (flow in is not flow out) | 0.2 to 0.7 %: where inflow is injected | under 0.04 % | under 0.02 % |
| Inflow that appears at a node which is not on a drawn vessel | 29 to 36 % | 0 | 0 |
| Highest node pressure, mmHg | 97 to 249 (383 at 12 mm) | 44 to 226 above the venules | 62 to 75 (127 at 12 mm) |
| Red-cell speed in capillaries, mm/s; SD over mean | 0.50 to 1.15; 1.1 to 1.2 | 0.45 to 0.68; 0.9 to 1.2 | 0.37 to 0.68; 1.0 to 1.2 |
| **Same call twice, two processes** | identical bytes | identical bytes | identical bytes |
| **Other code path of numpy and BLAS** (AVX2, SSE), field | same segments; places within 2e-11 mm, lumens within 2e-11 | 222 of 74,230 segments are others (0.30 %); 67 % of lumens identical, 98.5 % within 1 %, up to 28 % apart | same segments; places within 5e-16 mm, lumens within 2e-12, flows within 1e-9 |
| **3 mm field in the 6 mm field**: segments at the same place (to 1 nm) | 76,776 of 76,776 | 74,197 of 74,230 (99.956 %) | 40,247 of 40,247 |
| the same place to the last digit | 19.8 % (the rest within 5e-11 mm) | 99.956 % | 14.3 % (the rest within 6e-15 mm) |
| the same lumen (to 1e-9; to 1 %) | 100 %; 100 % | 66.4 %; 90.1 % (up to 49 % apart) | 100 %; 100 % |
| the same flow to 2 % (to 10 %) | 45 % (78 %) | 66 % (89 %) | 99.92 % (99.95 %) |
| capillary flow, relative difference: median; 90th percentile | 2.7 %; 27 % | 1.2 %; 15 % | 0.0003 %; 0.01 % |
| place, lumen and flow all three identical to the last digit | 1.2 % | 4.3 % | 4.3 % |
| place to 1 nm, lumen to 1e-9 and flow to 2 %, all three (0.5 mm inside the field) | 45 % (67 %) | 46 % (62 %) | 99.92 % (100 %) |
| **Field at (2.0, -2.5) in the 6 mm field** (shares of all segments of the overlap): same place; same lumen to 1 %; same flow to 2 % | 99.98 %; 99.98 %; 43 % | 98.9 %; 72 %; 28 % | 99.997 %; 99.997 %; 98.7 % |
| State, node table, engine generator, numpy's global generator after a build | untouched | untouched | untouched |
| Model code: files, lines, lines of code | 5; 2,177; 1,724 | 7; 2,159; 1,695 | 4; 2,328; 1,803 |
| Functions; with all type hints; nested; lambdas | 87; 72; 21; 24 | 87; 47; 39; 4 | 75; 74; 6; 0 |
| Longest functions (lines) | `make_network` 341, `wire` 272 | `build` 627, `forest` 152, `solve` 149 | `wire` 227, `_remodel_region` 187, `finish` 174 |
| Reads of the engine beyond its documented interface | `mesh["weight"]`, `anat["faz"]`, `geometry._of_eye` | `anat["faz"]` | `mesh["weight"]`, `mesh["is_disc"]`, `anat["faz"]` through `plexus._faz_outline` |
| Copies of engine constants | lobe orders (3, 4) | lobe orders (3, 4), zone radius 0.42 and its spread 0.12 | none |
| Named parameters and constants (numbers they hold) | about 133 (270) | about 126 (235) | about 125 (235) |
| from a cited measurement / fitted to a cited target / numerical / assumed or by looking | 22 / 17 / 9 / 85 (64 %) | 33 / 30 / 10 / 53 (42 %) | 24 / 25 / 12 / 64 (51 %) |
| Further numbers written into the code | 170 | 200 | 151 |
| An unknown parameter name | accepted | accepted | accepted |
| **A wider zone** (radius x 1.25): how it is asked for | a value of the layer module (no way through `make_network`); the pit widens with it | a constant of the layer module; the layers stay | `layer_params` of `Field`; the pit widens with it |
| segments still in place 1.2 to 1.5 mm from the fovea | 100 % | 99.85 % | 78 % |
| **No capillaries in a disc of 0.3 mm**: how | wrap the density of a bed (a field) | no handle; with the mesh points taken out, 24 % of the capillary length stays (the units' own vessels) | override `Field.target` in a subclass |
| capillary length left in the disc | 14 % (the border) | 24 % | 18 % (the border) |
| segments still in place 0.1 to 0.3 / 0.3 to 0.6 / beyond 0.6 mm outside it | 82 % / 100 % / 100 % | 81 % / 99.3 % / 100 % | 31 % / 56 % / 98.4 % |
| only the deep bed removed: the other beds in the disc (capillary length) | superficial unchanged, intermediate -0.2 % | superficial +1 %, intermediate unchanged | superficial -2.5 %, intermediate -1.7 % |
| **Veins 1.3 times as wide** (a copy of the node table): segments in place | 77 % | 94 % | 56 % |
| **Node table without twigs under 12 um**: a whole network? | yes | yes; 157 units instead of 266 | yes |
| Cost per mm^2 built, CPU s; built beyond the field, mm | 0.20 to 0.30; 0.9 | 0.08 to 0.11; 0.68 | 0.19 to 0.42; 1.55 |
| What dominates | the generator: fields at every lattice candidate (87 to 91 %) | point thinning, then the radial capillaries; memory in the thinning | remodelling tile by tile (79 %): 2,700 sparse solves at 6 mm |

## 4. Design "mesh"

### 4.1 Runs, time, memory, sanity

| Field | Segments | CPU s | Wall s (load) | Peak MB |
|---|---|---|---|---|
| 3011, 3 mm, fovea | 128,210 | 4.7 | 7.3 (7.6) | 353 |
| 4242, 3 mm, fovea | 119,120 | 5.1 | 8.9 (8.5) | 341 |
| 3011, 4.5 mm, disc | 249,588 | 11.9 | 18.1 (8.7) | 464 |
| 4242, 4.5 mm, disc | 238,517 | 11.2 | 18.4 (8.9) | 452 |
| 3011, 3 mm at (2.0, -2.5) | 146,260 | 6.9 | 12.0 (9.1) | 360 |
| 3011, 6 mm, fovea | 434,076 | 17.7 | 32.5 (9.3) | 687 |
| 3011, 12 mm, fovea | 1,219,888 | 52.5 | 69.4 (5.6) | 1,562 |

Every run finished without an exception, the odd fields too (no capillaries on the nerve head, by design; two beds at 9 mm temporal).

Sane: all numbers finite, no segment of no length or drawn twice, no node unused. The drawn vessels are rows of the node table, unchanged. Every capillary of every field hangs on both trees; no capillary ends blind; no lumen lies above the inner limiting membrane; the beds lie in order (median depths 21, 70, 116, 155 um in the 3 mm field of 3011).

Not sane:

1. **Blood from nowhere.** `make_network` sends the demand of a site without a port of its own to "the nearest port" (`build.py`, lines 467 to 479), and a port is the first node of any segment with role `a1` or `dive` and kind artery. `port_tree` gives exactly that role and kind to the strands of a mesh that it widens. So 1,877 of the 2,135 "ports" of the 3 mm field of 3011 are nodes inside a mesh, and 31.5 % of the inflow (35.9 % in 4242, 29.2 % at 6 mm) enters there and not through a connector from a drawn arteriole. The junction check sees it as 175 to 959 junctions per field where more leaves than arrives.
2. **Twigs that end in nothing.** 54 of the 132 drawn twigs that end in the 3 mm field of 3011 have no vessel at their tip (65 of 155 in 4242; 136 of 422 at 6 mm): ports are thinned (0.18 mm between a feeding and a draining port) without regard to tips. The tip still carries the flow that the growth state gives it.
3. **Crossing lumens overlap.** Of 74 crossings of a drawn artery and a drawn vein in the 3 mm field of 3011 the two lumens overlap in depth in 26 (6 of the 17 crossings between two vessels of 15 um or more); 22 of 83 in 4242; 75 of 226 at 6 mm. On the nerve head trunks pass through each other by up to 101 um. `crossing_order` looks for conflicts between nodes of the node table (about 50 um apart), and most crossings lie between nodes.
4. **Pressures.** With the inflow forced through few thin connectors, node pressures reach 170 mmHg in the 3 mm field of 3011, 249 at (2.0, -2.5), 383 at 12 mm (median 28 to 55). The designer reports 22 to 38 mmHg over the beds on the wide-caliber eyes; on an eye of ordinary caliber it is worse. Speeds are not affected, a later user of the pressures is.
5. The terminal ring wanders about the recorded outline: capillary nodes up to 43 um inside it (3011) and 22 um (4242). The outline in the description file is therefore not the label of the avascular zone; the innermost capillaries are.

### 4.2 Determinism and field independence

Two processes with different hash seeds: identical bytes of both tables and of the layer file. With numpy's AVX-512 paths switched off (and OpenBLAS told to be a Haswell or a Nehalem): the same 128,210 rows, places and lumens within 2e-11, the same kinds and beds; flows equal to 1e-9 in 99.5 % of the segments of the field, the rest are capillaries without flow (0.3 % of the capillary length of the field stands still, and what stands there is rounding noise).

3 mm in 6 mm: all 76,776 segments of the field are in the larger field at the same place to a nanometre, with the same lumen, kind and bed, and nothing is added. To the last digit only 19.8 % agree: `_strands` (`mesh.py`, line 417) interpolates all chains on one axis, `arc + 10 * chain number`, and a double at 10^6 resolves 1e-10; the place of a node carries the numbering of the chains at the 1e-11 mm level. Harmless for a picture, but a test has to compare with a tolerance and a file cannot be joined to another by equal coordinates. Flow depends on the field: 45 % of the segments carry the same flow to 2 %, 78 % to 10 %; half a millimetre inside the field 67 % and 92 %. In the margin 194 of 51,434 segments differ, 170 of them in the radial bed (its long cells reach beyond the halo, as the designer says). The field at (2.0, -2.5) agrees with the 6 mm field in 99.98 % of its segments (13 of the radial bed at the border differ).

### 4.3 The code

- **Size.** 2,177 lines in `build.py` (1,084), `mesh.py` (474), `layers.py` (376), `trees.py` (180), `hashing.py` (63); 1,257 more for measuring and pictures. numpy, scipy (`spatial`, `sparse`, `csgraph`, `spsolve`), pandas: nothing the package does not require already.
- **Shape.** `mesh.build(seed, stream, box, density, direction, void_radius, ...)` is a pure function that knows nothing of the retina: a bed is declared by three fields and comes back as a `BedMesh`. That is the best separation in the three prototypes, and it is why beds can be changed one at a time (4.6). `layers.Layers` is a clean class with every method typed. `build.py` is the weak file: `make_network` is 341 lines with 12 nested functions and 18 lambdas, `wire` 272 lines with 15 positional parameters, and `port_tree` finds "its" block of segments in the lists of `Net` by matching lengths and first strand number (lines 913 to 919) and changes radius, kind and role in place. `trees.channels` and its three constants are dead code.
- **What it takes.** From the node table: `x, y, parent, radius, vtype, flow, site` and the index. From the state, documented: `pts`, `trees[..].par, .flow, .attached, .root`, `anat["disc"], ["disc_radius"], ["eye"]["caliber"]`. Not documented: `state["mesh"]["weight"]` (the demand of a site) and `anat["faz"]` (radius, oval, axis, lobes). It calls `geometry._of_eye` (private) beside the public `geometry.diameter_um`, `parameters` and `landmarks`, and copies `FAZ_LOBE_ORDERS = (3, 4)`.
- **Randomness.** None from the engine (checked: the bit generator of the state is where it was). A splitmix64 hash of (seed, stream, whole-number keys) and `default_rng([seed, stream])` for the 24 plane waves of each smooth field. The keys are lattice cells, tissue sites and pathway roots: identities of the tissue, not of the node table.
- **Fragile places.** `bits` takes `seed % 2**63`: seeds that differ by 2^63 share every hash, while the package accepts seeds of any length. The `ladder` axis named above. `dict(PARAMS, **params)` accepts any name, and a nested entry (`svp`, `cross`) is replaced whole. `Layers(seed, anat)` is made inside `make_network` without parameters: no layer parameter can be passed. Twelve spreads of traits are numbers inside `layers.traits`. Beds under 4 mm/mm^2 are cut, not faded. The pointer-doubling loops are capped at 40 and 60 rounds, which is enough.
- **If the engine changes.** `mesh["weight"]` renamed: a loud `KeyError`. Other lobe orders in `anat["faz"]`: silently another outline than the engine's. Fewer twigs drawn: tried with a node table without twigs under 12 um (11,318 rows fewer): a whole network, same capillary density (57.4 against 56.4 mm/mm^2), 23 blind twig ends instead of 54, highest pressure 338 mmHg.

### 4.4 Parameters

`build.PARAMS` 40 names (155 numbers; 66 names when its four bed dictionaries are opened), `layers.PARAMS` 46 names (94 numbers), 4 live module constants, 12 trait spreads and 5 crossing constants inside functions: about 133. By the comment at each definition and section 7 of the design: 22 from a cited measurement, 17 fitted to a cited target, 9 numerical, 85 assumed or set by looking (64 %). The generator and the wiring hold nearly all of the 85. Another 170 numbers stand in the code.

### 4.5 Fit with the package, and tests

It keeps the rules that matter: the node table and the state are read only, the generator is not touched, new traits come from a stream of their own. To fit it needs: parameter names checked as the engine checks them, the nested dictionaries flattened so that `CONFIGURATION_DEFAULTS` and the type checks of the components can be generated from them, layer parameters passed through, the three engine entries it reads made part of the documented interface (or a public `plexus.faz_outline`), black and isort (all five files would be reformatted, 251 lines are over 94 characters), type hints on 15 functions, `make_network` and `wire` cut into stages.

Tests that could hold it: the hash of fixed keys equals pinned numbers; a bed of a box is the bed of a larger box (to 1e-9 mm); `mesh.build` on a uniform density gives the length per area asked for within a tolerance and no node of degree 1; no seed of a bed in a void; the tree rows of a network are rows of the node table; state and generator before and after; layers: boundaries in order, inner retina equal to `t_crit` on the outline, outline inside the engine's zone; flow: inflow equals outflow. Tests it would fail today: balance at every junction that is not on a drawn vessel; lumens of crossing vessels apart; every drawn tip tied.

### 4.6 Room for disease

- **Capillaries of a region.** The handle exists in the design: a bed is where its density field says, and tissue below the least density becomes void seeds whose border is an arcade, as at the avascular zone. Tried by wrapping `Layers.bed_density` (density 0 in a disc of 0.3 mm at (0.9, 0.6)): capillary length in the disc 18.1 to 2.5 mm (what is left is the border), everything connected, no blind end, 5.4 s. From 0.3 mm outside the disc **every** segment of before is where it was, at its depth (five are added between 0.3 and 0.6 mm, and 99.9 % keep their lumen there; beyond 0.6 mm all do). With only the deep bed removed, the superficial bed in the disc keeps its 7.11 mm of capillaries and the intermediate bed loses 0.01 of 5.87 mm: the beds are independent patterns, tied only by their links. This is the property to keep.
- **The zone.** `faz_scale` in the layer module (no way through `make_network`); with radius x 1.25 the area goes from 0.343 to 0.536 mm^2 and every segment beyond 1.2 mm stays in place. But the pit is tied to the zone: depths move by up to 12.6 um at 0.5 to 0.8 mm. A zone that grows without the pit changing cannot be asked for.
- **A vessel wider.** A copy of the node table goes in as `eye=(state, table)`; with veins x 1.3 it runs, 77 % of the segments stay (veins that pass 40 um become obstacles of the superficial mesh, and vessels that pass 20 um no longer start a pathway).
- **A vessel added, a microaneurysm.** Segments carry `strand` and `path`, so a strand can be found and widened. `solve_flow` works on tables, but its inflow and its held pressures are made inside `make_network` and not saved: no flow can be solved again from the files.
- **Flow after a change** is not local: beyond 0.6 mm from the disc only 87 % of the flows are the same to 2 %.

### 4.7 Cost at scale

Linear in the area built: 0.20 to 0.30 CPU s per mm^2 (field plus 0.9 mm all round); 17.7 s and 687 MB at 6 mm, 52.5 s and 1.56 GB at 12 mm (1.22 million segments). 87 to 91 % is the generator. Of 32.8 s (profiled, 6 mm) 13.1 s is `VesselField.beyond_zone`, the distance of every lattice candidate to the vessels (10.9 s of it for the three radial sheets, on a lattice of 8 um), 4.6 s the layer model at every candidate, 3.1 s the thinning, 2.3 s the smooth noises; the sparse solve is 1.1 s (2.7 s at 12 mm). Asking for the void fields only at candidates that pass the first cut would take most of the largest item away.

## 5. Design "units"

### 5.1 Runs, time, memory, sanity

| Field | Segments | CPU s | Wall s (load) | Peak MB |
|---|---|---|---|---|
| 3011, 3 mm, fovea | 166,903 | 1.5 | 2.9 (9.0) | 308 |
| 4242, 3 mm, fovea | 172,966 | 1.7 | 3.0 (8.9) | 307 |
| 3011, 4.5 mm, disc | 291,883 | 3.6 | 5.4 (8.9) | 702 |
| 4242, 4.5 mm, disc | 290,086 | 3.5 | 5.2 (8.7) | 662 |
| 3011, 3 mm at (2.0, -2.5) | 170,138 | 1.9 | 2.3 (8.4) | 326 |
| 3011, 6 mm, fovea | 461,371 | 4.6 | 4.7 (8.4) | 408 |
| 3011, 12 mm, fovea | 1,135,959 | 17.4 | 21.0 (5.7) | 3,787 |

Once per eye the plan of units adds 0.3 to 0.5 s. Every run finished, the odd fields too.

Sane: numbers finite; the drawn vessels lie on the node table's segments with its radii (cut into pieces of 12 um); every capillary hangs on both trees; none ends blind; **the tip of every drawn twig is tied** (0 of 132, 3 of 155, 2 of 422 blind; on the nerve head, where there are no beds, 36 of 179 and 9 feeding units without a solution); **crossing lumens stay apart** (0 to 2 overlaps per field, of 46 to 226 crossings); flow balanced (0 to 57 junctions per field out of balance, of 46,000 to 243,000); pressures above the venules 8 to 11 mmHg in the median.

Not sane, small: 266 to 1,094 nodes per file that no segment uses (left from removed blind ends; 4,254 at 12 mm). Capillaries up to 28 um inside the recorded ring. The highest pressure is 226 mmHg in the disc field. At (13, 3) 23 nodes have their lumen above the membrane.

### 5.2 Determinism and field independence

Two processes: identical bytes, as the designer says.

**Another code path of numpy: another network.** With the AVX-512 paths off the 3 mm field of 3011 has 166,881 segments instead of 166,903. In the field 222 of 74,230 segments have no partner (all in the intermediate bed) and 220 are new; 11 change kind; lumens are identical in 67 % of the segments, within 1 % in 98.5 %, and up to 28 % apart; flows agree to 2 % in 93.6 %; the arterial pressure of unit 1 is 39.9 instead of 39.4 mmHg. The AVX2 and the SSE path agree with each other. The differences lie in three patches of the intermediate bed, 1 to 1.7 mm from the fovea.

The cause, traced (`tools/sin_paths.py`, `units_paths2.py`): numpy's `arctan2`, `exp` and `log` give another last digit on another code path (15,370, 9,298 and 548 of 200,000 values; its `sin`, `cos`, `hypot` and `sqrt` do not, on this build). The arms of a unit point away from the nearest venule by an `arctan2`, so 16 arm points of the intermediate bed and 20 of the deep bed lie 2e-16 mm elsewhere. The mark of such a point is `_hash01(x, y, salt) = frac(sin(127.1 x + 311.7 y + 74.7 salt) * 43758.5453)` (`beds.py`, line 148), a hash of its place: it moves by 2e-9. The mark of an edge is `tissue.edge_mark`, the fractional part of its two marks times 7,919 and 104,729 and 618: it moves by 0.06 in the median on a scale of 0 to 1, which is another random number. The intermediate mesh then has 4 links that the other run has not and lacks 3, and routes, lumens and kinds follow; the deep mesh got other edge marks too and happened to keep its links. The designer names the sine hash as a risk between platforms; it happens on this machine, and `edge_mark` is the other half of it. A seed would not be the same eye on a laptop and on a server.

3 mm in 6 mm: 74,197 of 74,230 segments at the same place, and those to the last digit (the only prototype whose places are bitwise the same); 33 missing and 34 new at the border of the field, none 0.5 mm inside. But the **lumen** is the same in only 66.4 % (90.1 % within 1 %, up to 49 % apart; 0.5 mm inside the field 98.6 % within 1 % and up to 7.7 % apart), because lumens are set from the solved flow, and 63 segments change between capillary and arteriole or venule. Flow agrees to 2 % in 66 % (91 % half a millimetre inside). The margin of 0.6 mm holds 55 % of the segments of a file, and a quarter of them are not in the larger field.

The field at (2.0, -2.5) is worse: 98.9 % at the same place (384 segments of the intermediate bed differ, also deep inside the field), lumens within 1 % in 72 %, flows within 2 % in 28 %. A unit whose tip lies outside one box and inside the other reaches further than the margin where pathways are sparse.

### 5.3 The code

- **Size.** 2,159 lines in `field.py` (812), `beds.py` (380), `assemble.py` (343), `layers.py` (259), `plan.py` (186), `tissue.py` (125), `eyes.py` (54); 1,644 more for measuring. numpy, scipy (`spatial`, `sparse`, `csgraph`, `special.ndtri`), pandas.
- **Shape.** `field.build` is one function of 627 lines that holds 31 nested functions and a nested class; they share state through closure variables (a memo dictionary, `bed_nodes`, `net`). Six of the 38 functions of `field.py` have type hints. This is the file that would be hardest to test in parts and to hand to someone else. `beds.forest` (152 lines, a mesh from points, sources and drains) is documented and could be tested alone; `layers.py` (closed forms, all typed, no object to build) and `tissue.py` are clean and small. `plan.eye_plan` is cached with `lru_cache` by the seed alone and reads the eye from a disk cache inside: an eye of the same seed grown with other parameters would get the plan of the first.
- **What it takes.** The node table only (`x, y, parent, radius, vtype, flow, site`, `attrs["anat"]`), `len(state["pts"])`, and `anat` with `faz` (not documented). It needs the node table's `flow` to be the demand downstream (the leak of a node is its flow less that of its children). For eyes that are not grown it calls `plexus.anatomy(np.random.default_rng(seed), plexus.parameters(None))`: public functions, but it relies on the anatomy being the first thing the engine draws and on default parameters. It copies the lobe orders (3, 4), the engine's zone radius 0.42 and its spread 0.12.
- **Randomness.** None from the engine (checked). `default_rng([seed, stream])` for traits, per-site numbers and waves; `default_rng([seed, stream, tile + 2^20, tile + 2^20])` for the Poisson points of a tile, which is the way the integration note found to work; and `_hash01`, which has **no seed**: which vessel lies on top at a place, which way a capillary bows and how wide it is are the same function of place in every eye.
- **Fragile places.** The two hashes of floating-point numbers, `_hash01` and `edge_mark` (5.2). `key = terminals % sites` for a terminal without a site: the kind of its pathway follows from its row number. The rule that gives a venule the deep bed asks the venules "in the order of the node table". `settle` drops what is undecided after 6 rounds. The lumen is set from the flow after one solve and the flow is not solved again: the flow in a file is not the Poiseuille flow of the lumens in that file, so any later solve changes it everywhere. `settle` asks for every pair of candidates within the largest radius of any of them: 21.9 million pairs for the intermediate bed of a 4.5 mm disc field (the peak goes from 223 to 702 MB in that call), and 3.8 GB at 12 mm.
- **If the engine changes.** The number of pathways is the number of drawn terminals: with the twigs under 12 um gone the 3 mm field has 157 units instead of 266. It still makes a whole network (capillary density 61.1 against 59.7 mm/mm^2, no blind end), but `geometry.q_min` is in effect a parameter of this model, and its pathway counts per mm^2 are calibrated on today's value. Renumbered rows change the kinds of some pathways.

### 5.4 Parameters

`beds.PARAMS` 68 names (136 numbers); `layers.py` 31 constants (the four macular rows with 36 fitted numbers, 14 of the nerve fibre layer, 5 of the outer retina, 8 others) and 16 trait rules inside `eye_traits`; `plan.py` 7; `assemble.py` 3; one tile: about 126. 33 from a cited measurement, 30 fitted to a cited target, 10 numerical, 53 assumed (42 %): the best share of the three, mostly because its layer model is a fit. But 200 further numbers stand in the code, the most of the three, and the layer constants and the traits are module values that no caller can set.

### 5.5 Fit with the package, and tests

Read-only on state and table, own streams: kept. To fit it needs the most work of the three: `build` cut into typed stages, the module constants moved into a checked dictionary, the caches by seed removed, both hashes replaced by hashes of whole-number identities, the thinning made to search by classes of reach, the nodes without a segment dropped, black and isort (all seven files; 279 lines over 94 characters).

Tests that could hold it: traits of a seed are the same with and without growth; layers: boundaries in order, ring inside 0.93 of the engine's outline; `forest` on a small set of points: every point on a way from a source to a drain, no blind end; every drawn terminal has a unit and a tie; lumens of crossing drawn vessels apart (it passes); flow balanced at every node. Tests it would fail today: the same tables to 1e-9 on another code path; the same lumens in two fields.

### 5.6 Room for disease

- **The zone.** Its outline is the contour on which the inner retina has the critical thickness `t_crit`, so the zone can grow without the layers changing: the cleanest handle of the three in principle. In the prototype `t_crit` is a trait behind a module constant. Raised by 26 um: area 0.504 to 0.730 mm^2 (held at 0.93 of the engine's zone in places), 99.85 % of the segments beyond 1.2 mm in place and depths unchanged beyond 0.8 mm (within 0.2 um); but a third of all lumens in the field differ.
- **Capillaries of a region.** No handle: the points of a bed are made inside closures. Taking the candidate points out from outside (a wrapped `tissue.candidates`) leaves the units' own vessels (arms, collecting venules, landings) and the capillaries that reach them: 24 % of the capillary length stays in the disc, of the deep bed 2.3 of 5.5 mm. A proper dropout has to switch units off as well, which is code in the middle of `build`. Outside the disc it is local: 99.3 % in place from 0.3 mm, all from 0.6 mm.
- **A vessel wider.** A copy of the node table, by replacing `plan.grown`: 94 % of the segments in place, 55 % of the lumens.
- `regress_below` (off) removes slow capillaries and makes geometry depend on the field.

### 5.7 Cost at scale

The cheapest in time: 0.08 to 0.11 CPU s per mm^2 built, 4.6 s at 6 mm, 17.4 s at 12 mm. At 6 mm (profiled) the thinning is 1.3 of 5.6 s, the radial capillaries 1.1 s (a Python loop over every capillary), the smooth courses 0.5 s, the solve 0.4 s. In memory it is the dearest where a bed fades: 702 MB for the disc field and 3.8 GB at 12 mm, all in `settle`.

## 6. Design "growth"

### 6.1 Runs, time, memory, sanity

| Field | Segments | CPU s | Wall s (load) | Peak MB |
|---|---|---|---|---|
| 3011, 3 mm, fovea | 68,436 | 10.8 | 12.7 (6.9) | 333 |
| 4242, 3 mm, fovea | 88,149 | 15.1 | 15.9 (6.2) | 376 |
| 3011, 4.5 mm, disc | 150,243 | 15.9 | 16.7 (5.7) | 433 |
| 4242, 4.5 mm, disc | 187,961 | 24.1 | 27.7 (5.3) | 483 |
| 3011, 3 mm at (2.0, -2.5) | 81,128 | 11.0 | 12.8 (4.9) | 330 |
| 3011, 6 mm, fovea | 232,656 | 20.2 | 20.6 (4.9) | 501 |
| 3011, 12 mm, fovea | 654,416 | 43.4 | 63.5 (5.4) | 818 |

Every run finished.

Sane: numbers finite (0 to 11 segments per file are there twice); drawn vessels are rows of the node table; every capillary hangs on both trees (99.9975 % at 12 mm); none ends blind; **flow is balanced** at the junctions (0 to 13 out of balance per field) and every capillary of a field has a flow; **pressures stay in a believable range** (18 to 75 mmHg; 127 at 12 mm).

Not sane:

1. **Outside the fine mesh of the engine it fails silently.** In the field at (13, 3), where tissue sites are 0.6 mm apart, 52 % of the capillary length hangs on neither tree, 44 % has no flow, one node has a pressure of 15,309 mmHg, and no error is raised. (The other two give a connected network there.) The package has to refuse such a field, whichever design it takes.
2. **Twig ends.** 48 of 132 drawn twigs that end in the 3 mm field of 3011 have nothing at their tip (47 of them venous), 42 of 155 in 4242, 131 of 422 at 6 mm. Feeding places put tips first; a venous tip within 0.108 mm of a feeding place is no draining place at all, and a draining place is tied only to the beds that its drawn pattern names. And 163 of the 1,007 feeding places made for that field find no bed in reach and are dropped with their flow.
3. **Crossing lumens overlap** at 10 of 74, 12 of 83, 32 of 130, 23 of 122, 4 of 46 and 18 of 226 crossings, by up to 18 um at the fovea and 78 um on the nerve head: the dip is applied at nodes and the crossing lies between them.
4. **Capillaries dive under wide vessels.** Every bed is lowered where a wide vessel reaches below the superficial level, also the capillaries of the nerve fibre layer. In the disc field 7 % of the capillary length is in pieces that run more than twice as far in depth as in the plane, up to 225 um down over 12 um; at the fovea 1.5 %, up to 72 um. In a slab cut by depth these are dots under the trunks.
5. Capillaries up to 28 um inside the recorded outline of the zone, as in the others.

### 6.2 Determinism and field independence

Two processes: identical bytes. Other code paths of numpy and BLAS: the same 68,436 rows, places within 5e-16 mm, lumens within 2e-12, flows within 1e-9 in every segment of the field. That is notable, because here discrete choices (which capillary goes) hang on the result of 2,700 sparse solves; the designer orders the nodes of every tile by place and rounds places to a nanometre and radii to 1e-10 so that the solve sees the same numbers in every field (added at 23:25), and it held in both of my tests.

3 mm in 6 mm: all 40,247 segments at the same place (within 6e-15 mm), same lumen (within 9e-15), same kind and bed, nothing added, margin included. **Flow is the same too**: to 2 % in 99.92 % of the segments, median difference 3e-6, because every venous node of the node table holds the pressure of the whole venous tree and every feeding place injects a given flow: the boundary conditions are local everywhere. The field at (2.0, -2.5): 29,606 of 29,607 at the same place, all lumens the same, 98.7 % of flows to 2 %. This is the best result of the three and the one I would keep.

The price is in 6.6: the geometry is independent of the *field* but not of *anything else that changes flow*.

### 6.3 The code

- **Size.** 2,328 lines in `beds.py` (1,766), `layers.py` (345), `hemo.py` (98), `tissue.py` (119); 1,229 more for measuring. numpy, scipy (`spatial`, `sparse`, `csgraph`, `ndimage`), pandas.
- **Shape.** The most finished code of the three: 74 of 75 functions fully typed, no lambda, six nested functions, parameters in two dictionaries (`BED_PARAMS` 81, `LAYER_PARAMS` 37) that both pass through the constructor. `Field` is a class with six stages (`trees`, `plexus_of`, `radial_capillaries`, `wire`, `remodel`, `finish`); each can be called and looked at, but they talk through some 35 attributes set along the way, so the order is fixed and nothing says so. The helpers are pure and small (`foam`, `hard_core`, `keep_apart`, `chains`, `chain_ends`, `matern`, `round_corners`). `hemo.py` (viscosity, conductance, sum along a tree, one sparse solve with given inflows and given pressures) and `tissue.py` (hash, lattice, waves, traits) are whole modules that could go into the package nearly as they are. `wire` (227 lines) and `_remodel_region` (187) are long, and the second is intricate: scoring, chains, a rule against blind ends, seams. `template_of_directions` is dead code that calls `plexus._direction_field`.
- **What it takes.** The node table (it must be indexed 0 to n-1 and says so with a `ValueError`); `state["pts"]`, `state["trees"][ARTERY].par`, `anat["disc"], ["disc_radius"], ["eye"]["caliber"]` (documented); `state["mesh"]["weight"]` and `["is_disc"]` and `anat["faz"]` (not documented), the last through `plexus._faz_outline` (private, but it follows the engine if the outline changes: no copied constant).
- **Randomness.** None from the engine (checked). A splitmix64 hash of (seed mod 2^64, stream, keys), `default_rng([seed, stream])` for traits, phases and waves. Keys are lattice cells and **row numbers of the node table** (feeding and draining places, crossings): a renumbered node table gives other draws at the same vessels. The `site` of a node would be the steadier key.
- **Fragile places.** The solve inside the choice of capillaries, as said: held, but it is the place a test must pin, across scipy versions too. Tile seams: in the 3 mm field of 3011 (251 tiles) 344 vessels are brought back at seams and 140 blind ends then removed; I found no trace of the tiles in the density (capillary length of the 6 mm field folded at 0.25 and 0.5 mm varies by 1.2 to 2.0 %; at the control periods 0.37 and 0.61 mm by 1.6 to 2.6 %). A site more than 12 channels from a drawn node is passed over without a word (`hops < 12` in `wire`). Seeds beyond 2^64 alias.
- **Geometry follows flow.** Total flow, both haematocrits, the viscosity law and every caliber of the node table are parameters of the *geometry* here: change one and capillaries move (6.6). Whoever tunes the flow later re-draws every eye.
- **If the engine changes.** `mesh["weight"]` or `["is_disc"]` renamed: loud. Fewer twigs: a whole network (55.8 against 55.6 mm/mm^2; 19 blind twig ends instead of 48).

### 6.4 Parameters

81 + 37 names (155 + 70 numbers), about 7 more inside functions (the three crossing shares, the depth rule of drawn vessels, the shares of the nerve fibre sheets): about 125. 24 from a cited measurement, 25 fitted to a cited target, 12 numerical, 64 assumed (51 %). 151 further numbers in the code. Two defaults moved in the last hour before the design note (`drain_from_feed` 0.095 to 0.108, `total_flow_sd` 0.20 to 0.12): the values are not settled.

### 6.5 Fit with the package, and tests

Read-only on state and table, own streams: kept. Nearest to the package's style: typed, a class, flat dictionaries with a way in. To fit it needs: names checked, the dictionary-valued parameters flattened, the three engine entries documented and `_faz_outline` made public, the stages made explicit (each returning what the next needs), the field checked against the fine part of the retina, black and isort (all four files; 180 lines over 94 characters).

Tests that could hold it: `hemo.solve` on a ladder with a known answer; `foam` of a hexagonal set of points is a honeycomb of the right length; `hard_core` of a box is that of a larger box; no blind end; every segment has a flow; balance at every junction; two fields agree in place, lumen and flow; the zone of an ungrown eye is that of the grown one; and a pinned network (a hash of the rounded tables of one small field) to catch a change in the solve. Tests it would fail today: lumens of crossing vessels apart; every drawn tip tied; a field outside the fine mesh refused.

### 6.6 Room for disease

- **The zone.** The only prototype in which the handle is a parameter that passes: `layer_params={"zone_ratio": ...}`. Radius x 1.25: area 0.341 to 0.526 mm^2. But the pit follows the outline, the layers change, the targets change, and flow re-decides: 1.2 to 1.5 mm from the fovea only 78 % of the segments are in place, in the corners of the field 94 %.
- **Capillaries of a region.** `Field.target` is a method, so a subclass of ten lines sets the target to nothing in a disc; cells there stay unsupplied and the plexus runs along their border, as at the zone. Capillary length in the disc 17.6 to 3.2 mm, everything connected, 22 s. But the change is not local: 0.1 to 0.3 mm outside the disc 31 % of the segments are in place, 0.3 to 0.6 mm 56 %, beyond 0.6 mm 98.4 % (the reach of a tile and its halo). With only the deep bed removed the other beds in the disc change too.
- **A vessel wider.** Veins x 1.3 through a copy of the node table: 56 % of the segments of the field in place. Nothing is wrong: the pressures along the veins changed, and so did which venules are thin enough to come first as draining places; flow then chose other capillaries.
- The design note says "a diseased eye is its healthy eye, changed". That holds for identities (the same cells, the same keys) but not for places: a healthy and a diseased picture of one eye differ far from the lesion. For pairs of pictures that should differ only where the disease is, this design is the least suited.
- **Flow after a change** is local, by the boundary conditions: beyond 0.6 mm from the disc 94 % of the flows are the same to 2 %.

### 6.7 Cost at scale

0.19 to 0.42 CPU s per mm^2 built, but it builds 1.55 mm beyond the field (two tiles, a halo and an inset): 37 mm^2 for a field of 9. So a 3 mm field costs 10.8 to 15.1 s, a 6 mm field 20.2 s, 12 mm 43.4 s and 818 MB (the least memory of the three). 79 % is the remodelling: at 6 mm 479 tiles, 2,706 sparse solves (7.8 of 29.8 s inside SuperLU), the rest Python around them (smoothing, chains, sorting). The primitive plexus of three beds over 37 mm^2 takes 1.5 s; the remodelling that follows takes 9.8 s and removes 6 to 12 % of its length (3.4 to 4.7 % of the superficial, 7 to 9 % of the intermediate, 8 to 9 % of the deep bed, and 1 to 4 % for lack of flow). The mesh prototype's rule of bounded reach removes 4.5 to 9.3 % without a solve.

## 7. What all three need before any of them goes in

1. **Parameter names and kinds checked** as `plexus.parameters` does, and dictionaries flat enough for the components' defaults and checks. None does it.
2. **The interface of the engine widened on purpose**: `anat["faz"]` (or a public `plexus.faz_outline`), the demand of a site (`mesh["weight"]`), whether a site is on the nerve head, and a public way to the anatomy of a seed without growth. All three reach for at least one of these today.
3. **Seeds of any length**: fold the seed into the hash through a seed sequence, not by `%`.
4. **The field checked** against the finely meshed part of the retina, and against the nerve head, where no design has meaningful depths.
5. **Depth at crossings computed at the crossing**, not at nodes 50 um apart (units does it by cutting the drawn vessels into 12 um pieces).
6. **The label of the avascular zone taken from the innermost capillaries**, not from the smooth outline in the description: in all three the ring wanders 18 to 43 um inside it.
7. **One definition of `kind` and `bed`** in the format: each design relabels widened capillaries as arterioles and venules by its own rule (6 to 18 % of the vessel length of a field is "artery" or "vein" and not in the node table), growth writes them as 64-bit numbers and gives the halves of a connecting vessel the labels of two beds, the others use bed 4.
8. Black, isort, the documents that state counts (tests, parameters).

One thing all three already share, and it is good news for the question of the thin twigs: **each makes a whole network from a node table without the twigs under 12 um**, with nearly the same capillary density. The crossings of drawn arteries and veins in the 3 mm field of 3011 fall from 74 to 32 (the 17 between two vessels of 15 um or more stay), inside the range that graders mark on real images (4 to 37, mean 17). Whatever is decided about the thinnest twigs can be done on a copy of the node table before the beds are made; only units would need its pathway counts calibrated again.

## 8. What I would build on, part by part

| Part | Take from | Why (measured) |
|---|---|---|
| Randomness fixed in the tissue | **growth** `tissue.py` (mesh's `hashing.py` is the same idea) | whole-number hash, the same on every code path; lattice at absolute places; 119 lines, typed. Not units' hashes of floating-point places and marks. Key vessels by site, not by row. |
| Flow: solver and boundary conditions | **growth** `hemo.py` and its conditions (venous nodes hold the pressure of the venous tree, feeding places inject a given flow) | flow of a place is the same in every field (99.9 % to 2 %; mesh 45 %, units 66 %), balanced at every junction, pressures believable; 98 lines with one job |
| Depth of drawn vessels and their crossings | **units** | 0 to 2 crossings per field with overlapping lumens; mesh 18 to 75, growth 4 to 32 |
| Tying the trees to the beds | **units'** rule that every drawn terminal is tied, on **growth's** places (nodes that carry sites, thinned with tips first) | 0 to 2 % blind twig ends against 27 to 42 %; and places that do not depend on how many twigs are drawn |
| The bed generator: its contract | **mesh** `mesh.build`: fields in (density, direction, void), rules of bounded reach, a mesh out, no flow | the only one in which a lesion stays local (every segment in place from 0.3 mm), one bed can be changed alone, and geometry is exact across fields and code paths. Which pattern stands inside it (mesh's cells, growth's honeycomb without its remodelling, or a forest as in units) is for the judges of the pictures; growth's `foam` and `hard_core` are local rules too and make three beds over 37 mm^2 in 1.5 s |
| Flow deciding what stays | **not as a default** | it costs 79 % of growth's time, removes 6 to 12 % of the plexus, and ties every capillary to every flow parameter; if it is wanted, growth's tiling is the way to keep it independent of the field |
| Lumens from flow | only with a second solve, or not at all | in units a third of the lumens of a field depend on the field and the saved flow is not the flow of the saved lumens |
| Layer model: its form | a class as **mesh** or **growth** (`Layers(seed, anat, params)`), with the outline of the capillary zone a thing of its own as in **units** | so that the zone can change without the pit; which fit is nearest to anatomy is for the anatomy judges |
| Code to start from | **growth** | typed, staged, two dictionaries with a way in; the least to rewrite. Units' `build` of 627 lines is the most |

If one prototype had to be taken whole, I would take growth for its code and its flow and accept that flow re-draws the eye, or mesh for its beds and rewrite its wiring and flow. I would not take units whole: it is the fastest and ties best, but its reproducibility fault is in the middle of its design (random numbers hashed from floating-point places), its lumens and its margins depend on the field, and its main function is the one I would least like to maintain.

## 9. Files

- This note: `judging/engineering.md`.
- Everything else under `judging/engineering/`: `tools/` (the scripts named in section 2 and the batch files that ran them), `eyes/` (the two grown eyes and `eyes.json`), `<design>/proto/` (the copies; `<design>/proto_sha256_at_copy.txt` beside them), `<design>/networks/` (every network made), `<design>/logs/` (`*.run.json` time and memory, `*.check.json` sanity, `twice.same.json`, `fields_3_in_6.fields.json`, `fields_off_in_6.fields.json`, `cpu_avx2.*` and `cpu_sse.*`, `untouched.json`, `*.extra.json`, `*.variant.json` and `*.reach.json` for the changes, `*.profile.txt`), `static.json` (code counts), `engineering_numbers.json` (all of it in one file), `sanity_summary*.txt`.

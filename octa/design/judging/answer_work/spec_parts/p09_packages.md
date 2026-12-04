## 9. Work packages

Order: 0 to 3 at once; then 4, 5 and 10 at once; then 6 (needs 4); then 7 (the gate; needs 1,
2, 5, 6); then 8; then 9; then 11; then 12.

| # | Package | Files | In, out | Tests | Can run beside |
|---|---|---|---|---|---|
| 0 | Engine interface | `retina/plexus.py`, `retina/__init__.py`, `tests/test_retina_engine.py`, `docs/model.md` | adds `site_demand` and `eye_anatomy`; documents them and `state["seed"]`, which the state holds today without the interface naming it; no eye changes | existing engine tests; two new ones; `eye_anatomy(seed)` equals `run(seed)["anat"]` for 20 seeds | 1, 2, 3 |
| 1 | `tissue.py` | `retina/tissue.py`, `tests/test_retina_tissue.py` | start from growth's `tissue.py` (119 lines); replace its three uses of `default_rng` by hashes; add `seed_key`, `square_lattice`, the list of streams | 1 to 6 | 0, 2, 3 |
| 2 | `hemo.py` | `retina/hemo.py`, `tests/test_retina_hemo.py` | growth's `hemo.py` nearly as it is (98 lines) | 14 to 16 | 0, 1, 3 |
| 3 | Format | `retina/interchange.py`, `tests/test_retina_interchange.py` | `save`, `load`, `validate` of 1.3; round trip | 34 on hand-made tables; round trip bit for bit | 0, 1, 2 |
| 4 | Layers | `retina/layers.py`, `tests/test_retina_layers.py` | section 2 but 2.4, item 3: units' closed forms as a class with a checked parameter dictionary; `bed_present` and `bed_length` kept apart; the outer boundaries; fibre axis of growth | 7 to 13 | 5, 10 |
| 5 | Bed generators | `retina/beds.py`, `tests/test_retina_beds.py` | 3.1 and 3.6 (items 1 to 6) as pure functions of fields; start from growth's `foam`, `hard_core`, `keep_apart`, `radial_capillaries` | 17 to 22 | 4, 10 |
| 6 | Fields | `retina/fields.py`, `tests/test_retina_fields.py` | the parameter dictionary with its checks; section 4 (the cut), 3.4 rules 1 and 2 (pieces and their depth), 2.4 item 3 (the outline of the ring), 3.2 steps 1 to 3 | 23 to 26 | 5, 10 |
| 7 | **Wiring experiment (a gate)** | a script and a note under `docs/vnv/` or the scratchpad; no package code beyond 1, 2, 4, 5, 6 | on three grown eyes, a 3 mm field at the fovea and the temporal field: beds 1 to 3 from 5 with the fields of 6, places of 5.1 on junctions, the ties of 5.2 as straight vessels with their lumens (feeding cells take tips first; bare tips take over), terminal arterioles and converging venules along the deep mesh, one solve. Report F3, F4, F5 **bed by bed**, F7 and F9, for pitches 0.18, 0.25, 0.30 and jitters 0.2 and 0.3, with and without step 7 of 3.2, and the loop areas and closedness after step 7 (A3, A4); E1, E2, E4, E6 of the plan | passes if F4 and F5 hold in every bed at a pitch at which F3 holds. If one bed fails, the note says which and by how much, and that bed alone is reconsidered. If all fail: take the places of growth (arterial nodes that carry tissue, thinned to 0.11 mm with tips first; venous ones no nearer than 0.108 mm to a feeding place), keep everything else, and write into the documentation that flow is as uneven as in the prototypes | after 1, 2, 4, 5, 6 |
| 8 | The plan of an eye | `retina/wiring.py`, `tests/test_retina_wiring.py` | 5.1 (items 1 to 4), 5.2 (items 1 to 6, 9), 5.4 "per eye", with what the gate decided | 27 to 33 | - |
| 9 | One field | `retina/capillaries.py`, `tests/test_retina_capillaries.py`, the fixtures | 3.4 rules 3 to 7 (crossings, limits, the inner surface); 3.2 steps 4 to 11; 3.6 item 7; 5.1 item 5; 5.2 items 7 and 8; 5.3; 5.4 "per field"; tables, layer grid and meta | 34 to 53 | 10 |
| 10 | Targets | `vnv/capillary_anatomy.py`, `tests/test_vnv_capillary_anatomy.py` | section 7 as functions on (nodes, segments, meta, layer grid); a port of the anatomy judge's code with its self-tests; the new targets C7, D6, F9, H4, H5, I4, K1 | 54, 55 | 4 to 9 |
| 11 | Calibration and report | a command `vnv_capillary_report` in `vnv/`, a section of `docs/validation.md` | 8 grown eyes and 200 that are not grown: the table of section 7 with tolerances; calibrates only the parameters marked "cal" in the appendix, in this order, and says so: `length_*` on A1 (after the courses); `rise_*` on B2 and B3; `cross_score` per bed on the share removed; `swing` and `warp` on A7; `collecting_apart` and `collecting_cover` on E4; `tip_reach` on E2; `free_zone` on I2; the spread of *nfl_scale* on Najeeb's SD. Writes pictures of a superficial slab with its capillary-free zones and of a deep bed alone for the next panel | the report runs; no target is made a test threshold beyond the invariants | - |
| 12 | Into the simulation, documentation | `components/` (an observer option that writes networks of listed fields), `model_spec.yaml`, `setup.py`, `MANIFEST.in`, `docs/model.md`, `CLAUDE.md`, `README.rst` | configuration defaults generated from the two dictionaries; counts of tests and parameters in the documents | `tests/test_packaging.py`; a `simulate run` with one field | - |

Sizes to expect, from the prototypes: 1 and 2 about 250 lines together; 4 about 400; 5 about
500; 6 about 300; 8 about 600; 9 about 1,000; 10 about 1,600 with its tests. Cost: the plan of
an eye is cheap (61,700 rows, 3.4 m of vessel, 320,000 pieces of 12 um; the rig makes the part
of it within 3 mm of the fovea in a few seconds). Three planar beds over 37 mm2 take 1.5 s in
growth and 3 to 10 s in the rig for a 3 mm field; without growth's remodelling a 3 mm field
should take 5 to 10 s and under 500 MB. For a 12 mm field the built region is 15 x 15 mm:
about 1.9 million pieces of capillary and 240,000 junctions; with the solve on junctions (5.4;
measured for 9 x 9 mm: 87,000 unknowns, 0.3 s, 383 MB) it should stay under 1.5 GB, which is
to be measured in work package 9 and is a limit to respect on a machine that shares its
memory.


# Capillary beds and the depth of every vessel: the specification

Version 2, 3 December 2026. It says what is to be built in `vivarium_eye_vessels`, in a form
that can be implemented without the designs at hand.

**How this version came about.** Version 1 (kept unchanged beside this file as
`capillaries_spec_v1.md`) was written from three designs ("mesh", "units", "growth"), the
reports of the anatomy judge and of the engineering judge, a blind panel, and ten experiments.
An independent reader then tried to break it and reported 32 faults
(`judging/spec_attack.md`). All 32 were checked by running or reading what they cite, and all
32 are real. For one (31) part of the size that was reported is the luck of one eye's hashes.
Of the remedies that the reader proposed, one was run and refuted (22) and three were run and
replaced by another cure (14, 20, 21). The cure of fault 6 costs one target, which the chosen
generator cannot meet and which is declared as missed, not loosened (C3: the far end of the
intermediate bed). Six more faults were found while answering (N1 to N6 of the answers). Every
fault and what was changed for it is in `judging/spec_answers.md`; the experiments made for
the answers (X2 to X10, W1) are in the running log `judging/spec_answers_log.md`, with scripts
and numbers in `judging/answer_work/`.

Evidence, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/`:
`anatomy.md` (one code on all three designs, 8 eyes), `engineering.md` (the prototypes on unseen
eyes), `panel.md` (the panel, scored), `spec_log.md` (the experiments E1 to E11 of version 1,
scripts in `spec_work/`), `spec_attack.md` with `spec_attack_log.md` (the attack, scripts in
`attack_work/`), `spec_answers.md` with `spec_answers_log.md` (this version).

Three kinds of statement are kept apart throughout:
- **from a prototype**: a design built it and a judge measured it;
- **from the rig**: no prototype has it, but the rule was run in a test rig (the reader's
  `attack_work/speclib.py`, a literal reading of sections 2 and 3 built from byte copies of
  units' layers and growth's generator, and `answer_work/rig2.py`, the same with the remedies).
  A rig number is of the rig: single beds, straight capillaries, ideal ties unless said;
- **untested**: nobody has run it. Each such item says so.

Words used throughout. **Node table**: the table of drawn arterioles and venules that the
package makes today; it is not changed. **Network**: the new three-dimensional structure of one
field of one eye. **Bed**: one of four capillary beds: of the nerve fibre layer (0), superficial
(1), intermediate (2), deep (3). **Kept vessel**: a row of the node table at or above the cut of
section 4. **Pathway vessel**: a row of the node table below it. **Piece**: a part of at most
12 um of a segment of the node table (3.4), or of at most 10 um of any other vessel.
**Tip**: a node of the node table that has a parent and no child. **Place**: a junction of a
bed where blood enters it (feeding) or leaves it (draining). **Tie**: the vessel between a
place and the trees. **Root**: the point of a segment of the node table where a tie hangs.
**Strand**: the vessel between two junctions. **Outline of the ring**: the closed line on
which the terminal ring of capillaries about the fovea is laid (2.4).

Lengths are mm unless um is written; depths are below the inner limiting membrane (ILM) of the
layer model at the same (x, y); the frame is the engine's (fovea at the origin, disc at
positive x, +y superior). `smoothstep(t)` = 3t^2 - 2t^3 on t clipped to 0..1.

## 0. The decisions, each with its source and its evidence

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


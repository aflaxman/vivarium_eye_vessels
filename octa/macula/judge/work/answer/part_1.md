## 1. What was measured, and by what

Everything is under `octa/macula/judge/` (`OCTA/` below is `.../scratchpad/octa/`). One agent (an AI model),
3 December 2026, 19:50 to about 22:05 UTC; the running log is `log.md`. One process at a time through one queue
(`work/runner.sh`, `work/queue/`). Nothing outside the folder was written; the colleagues' folders, the
specification and the repository were read only. No test part was opened (Giarratano 31 to 55, the ROSE-1 test
folder, OCTA-500); the only real pictures opened are OCTAGON pictures for the sheet; the ROSE numbers are the
experiments' records of the training folders.

- **The networks are my own builds.** Copies of the three prototypes (`protos/spec` = the snapshot of the bed
  generator, checksums as `bed_proto_snapshot.md5`; `protos/dissolve`, `protos/branches` = the builders' `proto/`
  folders as delivered) built eyes 6001 to 6004 and two eyes that neither builder used, 6103 and 6104, as 3 mm
  fields at the fovea: 18 networks. **My builds of eyes 6001 to 6004 are the delivered networks byte for byte**
  (node table, segment table and layer file of all eight delivered networks; `cmp`).
- **The measures are the harness's**, in a copy (`harness/`; two changes, section 2.4): eye 6001 with
  `--final` (AngioVue and Triton, forms VL and VLB, two acquisitions), the five other eyes with both devices, form
  VL, one acquisition; network, labels and flow for all. Results: `out/<design>_<seed>.json` and `.md`; the table
  over the six eyes: `out/summary.md` (made by `code/summary.py`), section 3 here.
- **Beside these**: eye 6101, which both builders name (network part and rule test); dissolve without its
  changes to the parameters of the beds, and with the lower drive of the superficial bed alone (eyes 6001 and
  6103); eye 6001 under probes of the drawing and under two other overlap constants of the AngioVue; eye 6103
  with two acquisitions.
- **My own code** (`code/own_rows.py`, `own_extra.py`, `fundus.py`, `lattice.py`, `instrument.py`,
  `counterfactual.py`; nothing of the harness is imported by `own_rows.py`, `own_extra.py`, `fundus.py` and
  `lattice.py`) for three rows of the harness on all 18 networks, the fundus picture, crossings within a kind, the
  lattice of the branch ends and the instrument.
- "As specified" is the bed generator of the study with every row of the node table drawn (section 4 of the
  capillary specification, version 2). A cell of a table is the mean over the six eyes with the SD between eyes in
  brackets, unless said. Every judgement of a picture by eye in this document is mine, an AI vision model's.

## 2. The harness

### 2.1 What I read and ran

Read: `README.md`, `measure.py`, `mh_net.py`, `mh_network.py`, `mh_pictures.py`, `mh_flow.py`, `mh_rules.py`,
`build_field.py`, the list of tests, and of the code it calls: the anatomy judge's `flow_solve.py` and
`same_tissue.py`, the continuity measures (`cont_measures.py`: closed cells, crests, line sets; `run_measure.py`;
`tables.py: at_length`), the rule of `spokes.py`. Ran: the harness's quick tests in my copy
(`work/queue/log/066_harness_quick_tests.log`): `test_real.py` 50 of 50 checks, `test_table.py` 14 of 14, `test_network.py` 120 of 120, `test_flow.py` 65 of 65, `test_rules.py toy` 10 of 10 pass. My copy gives the harness maker's start line of
the bed generator for eye 6001 again to the last digit (`out/spec_6001.md`: closed share 0.288, links 0.384,
spokes 2.5 / 2.5 / 7 / 14, F7 64.0 against 46.1), and both builders' tables of eye 6001 (dissolve: 0.194, 0.335,
0.097, -0.031, spokes 1.5 / 4 / 4.5 / 10; branches: 0.228, 0.384, 0.197, -0.176, spokes 1 / 2 / 4.5 / 7.5).

### 2.2 Three rows by code of my own (all 18 networks; `out/own_checks.json`)

| row | the harness | my own code | agree |
|---|---|---|---|
| **network counts**: labelled length in the 3 mm field, artery-vein crossings among labelled pieces (my own test of two segments), drawn pieces across the 1.2 mm circle (all, 15, 20, 25 um and more), labelled arteries and veins across it, drawn length of the slab by class of lumen, capillaries of the three beds and nerve fibre bed in the slab, places per mm2 and their shares under 15 and 20 um | `mh_network.py` (crossings by the thin-twigs `labels._crossings`) | `own_rows.network`: own reader, own slab (bilinear in the layer grid), own crossing test | every number in every network (lengths to the last digit printed, counts exactly; eye 6001 as specified: 4.1843 mm/mm2, 11 crossings, 52 / 26 / 17 / 8 pieces, 39.616 mm/mm2 of capillary) |
| **flow**: the pressure the solve needs at the arterial roots (F7), and F3 to F6 | the judge's `flow_solve.py`, case A, read by `mh_flow.py` | `own_rows.flow`: Poiseuille with the in vivo viscosity written again from the formulas; my own sparse solve of the same boundary conditions; the tree's pressure by my own sum along the node table; vessels between junctions by my own chains | my flows from the saved pressures: relative difference 5e-16; my solved pressures: within 2e-10 mmHg in every network; F7 to all digits (63.98 mmHg in eye 6001 as specified); the tree's pressure within 0.01 mmHg (46.07 against 46.06); F3 to F6 by the judge's rule to three digits |
| **picture**: the closed share at the cut that leaves 15 mm/mm2 of line, and the rater's closed share | `cont_measures.closed_share_curves`, read by `tables.at_length` | `own_rows.picture`: own labelling of the dark ground, own curve over the cuts, on the kept picture of the first acquisition | the tabulated value to four digits in all 36 pictures (0.2600, 0.1931, 0.2422 on the AngioVue for eye 6001); the rater's share to four digits with the same enlargement |

So the harness counts what it says, on the networks of both candidates as on the one as specified.

### 2.3 What is wrong or weak, and which numbers of the builders change

1. **Fault of the flow rows for these designs (F3 to F6).** The judge's solve calls a capillary every vessel between
   junctions under 10 um that is not role index 0. The stems of dissolve (role index 11, tapering to the capillary
   lumen) and, in eyes of thin calibre, the ends of the branches are then capillaries of the superficial bed. In
   the ring of eye 6001 that is 44 vessels of stems (1.5 mm) with a mean speed of 11.2 mm/s; in eyes 6002 to 6104
   30 to 48 vessels of stems at 7 to 14 mm/s, and 74 to 185 vessels of branches (2.3 to 7.0 mm at 2.3 to 4.1 mm/s)
   in the four eyes in which the ends of branches fall under 10 um (6002, 6003, 6004, 6104). With the stems and
   branches left out of the capillaries (`own_rows.flow`, "capillary = under 10 um and no stem or branch"):

   | six eyes | as specified | dissolve, as the harness counts | dissolve, capillaries proper | branches, harness | branches, proper |
   |---|---|---|---|---|---|
   | F4 SD over mean of capillary speed, superficial bed | 1.33 | **1.74** | **1.35** (eye 6001: 1.59 -> 1.28) | 1.16 | 1.14 |
   | F3 speed near the fovea, mean (mm/s) | 0.86 | 1.09 | 1.02 (eye 6001: 1.20 -> 1.12) | 0.78 | 0.76 |
   | F3 flow per capillary, eye 6001 (pL/s) | 15.3 | 23.8 | 21.3 | 16.8 | 16.8 |
   | F6 deep bed over the two above | 0.64 | 1.14 | 1.19 | 0.82 | 0.84 |

   **The builder's statement that dissolve makes the superficial speeds more uneven (1.59 against 1.35 to 1.39)
   does not hold**: without its own stems among the capillaries the superficial bed is as uneven as it was (1.35
   against 1.33 on six eyes; lower in four of the six eyes, eye 6103 reads 1.95 against 1.22). Its F3 "met" becomes
   a mean of 1.02 with two of six eyes inside 1.0 to 1.6 (by the harness's rule three of six). F6 stays out of
   tolerance. The branches builder had seen the same fault (its design.md, 3.5) and its rows do not move.
   Not a fault of `mh_flow.py` but of the judge's rule that it reads; section 1.3 of the specification already
   defines a capillary by role.
2. **The closed share at equal length is a steep curve read between cuts 0.05 W apart.** Read at the harness's
   cut itself instead of between the two tabulated cuts, one acquisition moves by up to 0.06: dissolve 6001
   0.193 -> 0.252 on the AngioVue and 0.228 -> 0.172 on Triton; as specified 0.260 -> 0.278; branches 0.242 -> 0.263.
   (The cut is itself read on a straight line of the length between two cuts, so neither reading is "the" value.)
   The README gives 0.010 to 0.023 for the SD of one acquisition; between two networks of one eye a difference
   under about 0.06 in one acquisition is nothing. Over six eyes both readings give the same order on both
   devices (section 3), and no builder's conclusion changes.
3. **README, section 4.1, says the closed share is taken "in the ring"; the code takes the closed cells of the
   whole picture** (`closed_share_curves(img, ...)`; only the cut is found in the ring), as the experiment did.
   The avascular zone is then part of the dark ground and never a closed cell: a picture with a large zone reads
   a little lower. Eye 6001 has 0.51 to 0.57 mm2 by the measuring code, OCTAGON 0.32 in the median (0.15 to 0.49),
   the ROSE-1 training folders 0.51. A few per cent of the row; said, not corrected.
4. **The rater's closed share moves by a quarter with the kind of enlargement** (eye 6001 as specified, AngioVue:
   0.208 with Pillow's bicubic, 0.161 with a cubic spline): a switch, as the README says.
5. **"Needed less available" is the comparable number of F7, not the two numbers by themselves**: as specified the
   roots are the places on the thin twigs, which stand outside the solve with the haematocrit of the trees; in
   both candidates the roots are the feet of stems or branches, which are solved with the beds at the haematocrit
   of the beds. For branches the tree's pressure is computed with the node table's flows, which its kept rows no
   longer carry (its builder's own sum gives 1.0 to 1.6 mmHg less; not checked by me).
6. Nothing found wrong in the network part, the label part, the counters' calls or the rule test. The label rows
   are, as the README says, not one code for both sides.

### 2.4 The copy

`harness/` is the harness's code with two changes: `mh_paths.OCTA` is `parents[2]` (the copy lies one folder
deeper), and `measure.py` keeps the file with the flow of every solved piece (`out/flow/NAME__flow.npz`), from
which `own_rows.flow` gives the flow rows with capillaries proper. The judge's `flow_solve.py` was not changed.

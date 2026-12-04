# The macula study: "dissolve" and "branches" measured beside the network as specified, and what section 4 should hold

The judge's answer, 3 December 2026. Written by an AI model; every judgement of a picture by eye in it is that
model's. No composite score is made anywhere: each quantity stands by itself, real beside simulated.

## 0. In brief

**Verdict: one of the two, in part.** Section 4 should hold the drawn table of dissolve: the node table kept from
0.485 mm2 of flow (23.5 um, the thinnest twig of a fundus picture) outside 1.2 mm of the fovea, from 0.205 mm2
(15 um) inside 0.8 mm, and below that cut short stems on the node table's own courses that hand their blood to
the bed and end. Not branches. Of dissolve's changes to the parameters of the beds the need is carried (two
eyes), the numbers are not. Neither design makes pictures, labels, branching and flow right together; what is
still missing (a few long, crooked side branches of 15 to 25 um, fewer and less straight trunks) no rule of the
network gave, and section 4 has to declare it. Sections 10 and 11 hold the reasons and the text.

- **What was measured** (section 1). My own builds of eyes 6001 to 6004 and of two eyes that no builder used
  (6103, 6104), three networks each; they equal the delivered networks byte for byte. The harness in a copy; three
  of its rows again by code of my own on all 18 networks.
- **The harness** (section 2) counts what it says: my network counts, my solve of the flow and my reading of the
  closed share agree with it on every network. One fault matters: its flow rows take the thin ends of stems and
  branches for capillaries. Without that, dissolve does not make the superficial speeds more uneven (1.35
  against 1.33, not 1.74), which its builder had held against it. The closed share at equal length moves by up
  to 0.06 with the way one acquisition is read; over six eyes the order of the three networks is the same in
  both readings.
- **The table** (section 3; six eyes, mean and SD between eyes). At equal length of line, on both devices,
  dissolve is the nearest in every row: closed share 0.196 against 0.241 (branches) and 0.295 (as specified)
  where real pictures have 0.089; links 0.332 / 0.413 / 0.429 (real 0.312); largest piece 0.102 / 0.226 / 0.170
  (0.110); alignment +0.04 / -0.21 / -0.17 (+0.19). Branches leaves the links, the largest piece and the
  alignment where they were, and its own branches are what links the line set (a probe). Spokes on the outer
  circles: both take about half of the excess and do not differ (6.2 and 7.7; 5.2 and 6.9; as specified 9.8 and
  11.7; real 2.7 and 4.0). Labels, branching and pressure go to branches: crossings 10.5 against 6.5 (graders
  17.2, tolerance 10 to 28), bifurcations 83 against 32 (80.5), side branches 5.5 against 3.8 per mm, pressure
  needed above what the tree has 5.9 against 17.5 mmHg. F6 leaves its tolerance in dissolve in every eye.
- **The rules** (section 4). Both are the same tissue in the field proper of every field built, from fresh
  processes with other hash seeds; nothing is taken from a solve. Dissolve is the same over field and margin
  too, in three eyes. Branches differs by four pieces in one margin of eye 6101, changes the field proper under
  a quarter of the halo, reaches one to two millimetres in its plan, leaves a lattice in the ends of its
  branches, gives the kept vessels of the macula 1.4 times their blood and the slab more capillary than as
  specified in five eyes of six. Dissolve names the kind of a stem's tip by a row number, which has to change.
- **The fundus picture** (section 5) is untouched by both: every row of 23.5 um and more keeps place and lumen
  bit for bit in six eyes, and a drawing at 5.2 um per pixel differs in no pixel.
- **The instrument** (section 6). The chain draws a lumen of 10, 12, 15, 20, 25, 30 um 0.42, 0.50, 0.58, 0.70,
  0.78, 0.87 of the plateau bright and 18, 20, 21, 24, 27, 31 um wide on the AngioVue. Of the excess of vessels
  that stand out on the outer circle about half (dissolve) to two thirds (branches) could be the instrument's
  and the bed's; the spokes, the links, the largest piece and the alignment could not.
- **The look** (section 7; one sheet with two real OCTAGON pictures): as specified is given away by fans of
  thin straight bright lines, dissolve by smooth trunks that carry almost nothing and stop bluntly, branches by
  evenly spread wavy side branches of one length and brightness.
- **Not reproduced** (section 8): four statements of dissolve's builder and two of branches' do not hold as
  written; none of them turns the verdict.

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

## 3. The table

Six eyes (6001 to 6004, and 6103 and 6104, which neither builder used), each built three times: as specified,
dissolve, branches. Pictures: superficial slab under the experiment's chain, form VL (eye 6001: mean of two
acquisitions; the other eyes one). A cell: mean over the six eyes (SD between eyes). **"Nearest"**: the column
whose mean lies nearest the real value; another column is named beside it ("a = b") when, eye by eye, its distance
from the real value is not larger by twice the standard error of that difference; "no difference" when that holds
for all three. For a row with a tolerance "inside" names the columns whose mean lies in it. For the four circles
of a row the verdict says on how many circles a column is nearest or tied; nothing is summed over rows or over
circles. Real values: the harness's `real_reference.json` (the experiments' records) and the published numbers
as the harness cites them; I did not check a publication.

Eyes measured: as specified [6001, 6002, 6003, 6004, 6103, 6104]; dissolve [6001, 6002, 6003, 6004, 6103, 6104]; branches [6001, 6002, 6003, 6004, 6103, 6104]. Form VL; eye 6001 two acquisitions (their mean), the others one.

### Pictures, superficial slab, AngioVue 3 mm (real: ROSE-1 training, 30 scans, numbers only): the rows at equal length of line and the alignment

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line, AngioVue | 0.089 (0.035) | 0.295 (0.033) | 0.196 (0.029) | 0.241 (0.037) | dissolve |
| share of the line in links at 14 mm/mm2, AngioVue | 0.312 (0.026) | 0.429 (0.032) | 0.332 (0.022) | 0.413 (0.018) | dissolve |
| largest piece, share of the line, at 15 mm/mm2, AngioVue | 0.110 (0.042) | 0.170 (0.060) | 0.102 (0.024) | 0.226 (0.037) | dissolve = as specified |
| alignment between strands (300 um blocks, 0.3 W), AngioVue | 0.187 (0.105) | -0.173 (0.031) | 0.042 (0.108) | -0.210 (0.027) | dissolve |
| closed share computed at that cut itself (the judge's code), AngioVue | 0.076 (median; the continuity verification's reading of the real pictures) | 0.277 (0.033) | 0.188 (0.039) | 0.246 (0.036) | dissolve |

### Pictures, AngioVue: rows that read brightness against white (they move with the instrument's open numbers; weak)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| the cut that leaves 15 mm/mm2 of line (W), AngioVue | 0.326 (0.042) | 0.361 (0.014) | 0.327 (0.014) | 0.362 (0.010) | dissolve |
| length of line at 0.5 W (mm/mm2), AngioVue | 7.6 (1.3) | 7.8 (0.5) | 5.5 (0.3) | 7.7 (0.3) | branches = as specified |
| rater's closed share (picture enlarged twice, cut 0.4 W), AngioVue | 0.008 (0.006) | 0.149 (0.038) | 0.025 (0.012) | 0.081 (0.016) | dissolve |
| beading: SD over the mean brightness along a line, AngioVue | 0.197 (0.011) | 0.175 (0.004) | 0.190 (0.003) | 0.181 (0.004) | dissolve |
| floor level (W), AngioVue | 0.141 (0.016) | 0.165 (0.022) | 0.141 (0.019) | 0.166 (0.017) | dissolve = as specified |
| tracer (0.25 W): free ends per mm, AngioVue | 10.1 (4.3) | 7.2 (1.0) | 9.0 (1.0) | 7.1 (0.8) | dissolve |

### Pictures, superficial slab, Triton 3 mm (real: OCTAGON, 36 eyes): the rows at equal length of line and the alignment

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line, Triton | 0.158 (0.045) | 0.298 (0.026) | 0.219 (0.017) | 0.268 (0.017) | dissolve |
| share of the line in links at 14 mm/mm2, Triton | 0.311 (0.029) | 0.437 (0.035) | 0.335 (0.031) | 0.399 (0.017) | dissolve |
| largest piece, share of the line, at 15 mm/mm2, Triton | 0.096 (0.045) | 0.199 (0.037) | 0.106 (0.019) | 0.204 (0.070) | dissolve |
| alignment between strands (300 um blocks, 0.3 W), Triton | 0.094 (0.128) | -0.169 (0.015) | -0.062 (0.083) | -0.192 (0.022) | dissolve |
| closed share computed at that cut itself (the judge's code), Triton | 0.157 (median; the continuity verification's reading of the real pictures) | 0.294 (0.024) | 0.198 (0.023) | 0.252 (0.033) | dissolve |

### Pictures, Triton: rows that read brightness against white (they move with the instrument's open numbers; weak)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| the cut that leaves 15 mm/mm2 of line (W), Triton | 0.341 (0.025) | 0.375 (0.014) | 0.344 (0.014) | 0.375 (0.009) | dissolve |
| length of line at 0.5 W (mm/mm2), Triton | 6.5 (1.3) | 8.2 (0.5) | 5.7 (0.4) | 7.9 (0.3) | no difference |
| rater's closed share (picture enlarged twice, cut 0.4 W), Triton | 0.018 (0.018) | 0.194 (0.043) | 0.038 (0.017) | 0.120 (0.030) | dissolve |
| beading: SD over the mean brightness along a line, Triton | 0.181 (0.008) | 0.155 (0.005) | 0.168 (0.004) | 0.161 (0.004) | dissolve |
| floor level (W), Triton | 0.178 (0.014) | 0.194 (0.019) | 0.174 (0.016) | 0.196 (0.015) | no difference |
| tracer (0.25 W): free ends per mm, Triton | 10.4 (2.2) | 7.2 (1.1) | 9.0 (1.4) | 6.9 (0.7) | dissolve |

### Pictures: vessels on circles about the fovea (per whole circle)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| spokes among all crossings (spokes.py), AngioVue (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 0.8 +- 0.8 / 1.7 +- 1.3 / 2.7 +- 1.9 / 4.0 +- 2.0 | 1.9 / 5.8 / 9.8 / 11.7 | 1.2 / 3.3 / 6.2 / 7.7 | 1.3 / 1.7 / 5.2 / 6.9 | dissolve on 2 of 4; branches on 3 of 4 |
| spokes among all crossings (spokes.py), Triton (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 0.8 +- 1.0 / 2.2 +- 1.2 / 3.2 +- 1.7 / 3.6 +- 1.6 | 2.1 / 5.6 / 11.0 / 10.5 | 1.5 / 2.8 / 6.8 / 6.3 | 0.9 / 1.8 / 5.7 / 7.2 | dissolve on 2 of 4; branches on 2 of 4 |
| straight radial lines among all crossings (mycount.py), AngioVue (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 0.5 +- 0.9 / 0.7 +- 1.0 / 1.6 +- 1.2 / 2.1 +- 1.6 | 1.5 / 3.9 / 6.2 / 8.6 | 1.2 / 2.5 / 4.7 / 5.8 | 0.8 / 1.3 / 4.2 / 5.0 | dissolve on 3 of 4; branches on 3 of 4 |
| straight radial lines among all crossings (mycount.py), Triton (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 0.6 +- 0.8 / 1.1 +- 1.0 / 2.0 +- 1.3 / 2.1 +- 1.4 | 1.2 / 5.2 / 8.7 / 10.1 | 1.2 / 2.8 / 5.8 / 5.4 | 0.9 / 1.2 / 4.8 / 6.2 | dissolve on 2 of 4; branches on 3 of 4 |
| vessels that stand out from the local bed (spokes.py), AngioVue (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 5.3 +- 2.3 / 10.1 +- 2.8 / 12.4 +- 3.1 / 13.7 +- 2.9 | 3.3 / 9.7 / 15.8 / 23.2 | 5.4 / 13.1 / 15.5 / 21.6 | 3.2 / 11.7 / 13.1 / 20.2 | no difference on any circle |
| vessels that stand out from the local bed (spokes.py), Triton (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 4.5 +- 1.5 / 8.9 +- 2.3 / 11.9 +- 2.5 / 15.5 +- 2.6 | 4.4 / 11.0 / 16.8 / 23.2 | 4.3 / 13.2 / 14.2 / 21.7 | 5.2 / 14.4 / 16.1 / 21.5 | as specified on 1 of 4; dissolve on 2 of 4; branches on 1 of 4 |
| bright lines at or above 0.60 of the plateau (mycount.py; a fixed share of white), AngioVue (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 5.6 +- 1.9 / 10.4 +- 2.7 / 12.7 +- 2.5 / 14.9 +- 2.8 | 3.8 / 12.6 / 18.0 / 26.6 | 3.5 / 9.4 / 12.4 / 18.7 | 3.8 / 10.7 / 13.4 / 21.2 | dissolve on 2 of 4; branches on 2 of 4 |
| bright lines at or above 0.60 of the plateau (mycount.py; a fixed share of white), Triton (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 2.3 +- 1.8 / 6.2 +- 1.5 / 10.3 +- 1.9 / 13.9 +- 2.6 | 3.8 / 13.3 / 20.2 / 28.0 | 3.3 / 11.0 / 13.2 / 18.7 | 4.2 / 12.3 / 14.4 / 21.1 | dissolve on 3 of 4; branches on 2 of 4 |
| bright lines at or above 0.50 of the plateau (mycount.py; a fixed share of white), AngioVue (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 9.5 +- 2.7 / 15.2 +- 3.5 / 18.2 +- 3.8 / 20.0 +- 4.1 | 8.7 / 22.6 / 26.2 / 38.1 | 5.8 / 12.8 / 14.6 / 22.4 | 8.5 / 20.8 / 21.5 / 31.4 | as specified on 1 of 4; dissolve on 2 of 4; branches on 2 of 4 |
| bright lines at or above 0.50 of the plateau (mycount.py; a fixed share of white), Triton (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 5.0 +- 1.9 / 10.3 +- 2.5 / 15.1 +- 3.3 / 19.8 +- 4.0 | 8.9 / 23.3 / 27.6 / 40.1 | 6.8 / 14.4 / 16.4 / 24.1 | 9.9 / 21.7 / 22.5 / 34.7 | dissolve on 4 of 4 |
| all crossings (spokes.py), AngioVue (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 28.4 +- 4.8 / 42.0 +- 5.6 / 51.6 +- 7.5 / 60.9 +- 8.9 | 34.1 / 43.4 / 53.9 / 65.6 | 29.8 / 40.1 / 52.3 / 61.5 | 31.3 / 42.1 / 51.9 / 63.7 | dissolve on 1 of 4; branches on 1 of 4 |
| all crossings (spokes.py), Triton (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | 28.9 +- 4.4 / 42.6 +- 4.6 / 53.7 +- 5.3 / 65.7 +- 5.6 | 34.9 / 45.0 / 57.6 / 68.1 | 34.0 / 42.2 / 54.3 / 62.9 | 32.3 / 44.9 / 55.7 / 66.8 | no difference on any circle |
| on the 1.2 mm circle, those that stand out and look under 26 um wide, AngioVue | 4.1 | 11.5 (4.1) | 11.4 (2.1) | 10.7 (2.7) | no difference |
| the same, 26 um and wider, AngioVue | 9.6 | 11.7 (2.3) | 10.2 (1.9) | 9.5 (2.7) | no difference |
| on the 1.2 mm circle, those that stand out and look under 26 um wide, Triton | 5.9 | 14.4 (3.5) | 12.3 (1.5) | 12.3 (4.1) | no difference |
| the same, 26 um and wider, Triton | 9.6 | 8.8 (1.9) | 9.3 (2.9) | 9.2 (3.8) | dissolve = as specified |

### Network (read from the network alone; superficial slab; ring of 0.5 to 1.4 mm unless said)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| drawn vessels of under 12 um of lumen (mm/mm2) | no measurement by lumen | 2.65 (0.44) | 0.52 (0.06) | 2.10 (0.57) | - |
| drawn vessels of 12 to 15 um of lumen (mm/mm2) | no measurement by lumen | 1.40 (0.18) | 0.37 (0.11) | 1.30 (0.13) | - |
| drawn vessels of 15 to 20 um of lumen (mm/mm2) | no measurement by lumen | 1.37 (0.17) | 0.71 (0.10) | 1.59 (0.26) | - |
| drawn vessels of 20 to 25 um of lumen (mm/mm2) | no measurement by lumen | 1.12 (0.15) | 0.96 (0.14) | 0.70 (0.22) | - |
| drawn vessels of 25 and more um of lumen (mm/mm2) | no measurement by lumen | 0.94 (0.36) | 0.94 (0.36) | 0.94 (0.36) | - |
| drawn vessels, all (mm/mm2) | - | 7.50 (0.35) | 3.50 (0.36) | 6.64 (0.24) | - |
| capillaries of the three beds in the slab (mm/mm2) | rule of the study: no higher than as specified (tracings of real regions: 24 to 25 of centre line) | 32.7 (3.8) | 31.9 (3.4) | 33.8 (3.3) | - |
| bed of the nerve fibre layer in the slab (mm/mm2) | about 2 by the specification's own rule (the generator's fault, nobody's here) | 4.4 (2.7) | 4.1 (2.6) | 4.5 (2.8) | - |
| drawn pieces across the 1 mm circle: all | vessels that stand out in real pictures: 11.9 to 12.6 on 1.0 mm, 13.7 to 15.5 on 1.2 mm; 9.6 of them look 26 um or wider on 1.2 mm | 35.2 (3.7) | 15.5 (3.9) | 24.2 (5.1) | - |
| drawn pieces across the 1 mm circle: 15 um and more | - | 19.0 (2.1) | 12.5 (2.0) | 14.7 (2.0) | - |
| drawn pieces across the 1 mm circle: 20 um and more | - | 10.7 (1.5) | 10.5 (1.6) | 7.8 (2.0) | - |
| drawn pieces across the 1 mm circle: 25 um and more | - | 3.5 (1.8) | 3.5 (1.8) | 3.5 (1.8) | - |
| drawn pieces across the 1.2 mm circle: all | vessels that stand out in real pictures: 11.9 to 12.6 on 1.0 mm, 13.7 to 15.5 on 1.2 mm; 9.6 of them look 26 um or wider on 1.2 mm | 47.5 (2.9) | 21.8 (2.3) | 33.7 (4.2) | - |
| drawn pieces across the 1.2 mm circle: 15 um and more | - | 25.0 (1.5) | 17.2 (2.4) | 20.5 (2.6) | - |
| drawn pieces across the 1.2 mm circle: 20 um and more | - | 16.2 (2.3) | 14.2 (1.3) | 13.7 (1.4) | - |
| drawn pieces across the 1.2 mm circle: 25 um and more | - | 7.3 (2.9) | 7.3 (2.9) | 7.3 (2.9) | - |
| supplying vessels of 20 um and more across the 1.5 mm circle: all | 14 to 18 (two abstracts; no count on a circle) | 21.5 (2.3) | 19.2 (2.1) | 18.8 (2.1) | branches = dissolve |
| the same: arterial | 7 to 9 | 11.0 (1.3) | 10.0 (1.4) | 9.8 (1.2) | branches = dissolve |
| drawn side branches per mm of a supplying arteriole | about 8 forks per mm if each of Yu's generations is a side branch (assumed) | 3.1 (0.5) | 3.8 (0.5) | 5.5 (0.6) | branches |
| forks with a drawn branch per 1.2 mm of a supplying arteriole | about 10 generations (Yu 2010, abstract) | 3.7 (0.6) | 4.5 (0.6) | 6.0 (0.6) | branches |
| forks of any kind per 1.2 mm | about 10 | 8.3 (0.5) | 7.4 (0.9) | 11.5 (1.2) | no difference |
| Strahler orders dropped along 1.2 mm of a supplying arteriole (drawn vessels) | 3.5 (one reading of Yu 2010) | 1.3 (0.2) | 1.2 (0.2) | 1.3 (0.1) | branches = as specified |
| order at entry with the network's own arterioles | 3.5 by the other reading | 3.4 (0.2) | 4.3 (0.2) | 3.5 (0.1) | branches = as specified |
| arterial pieces that close a loop (in no tree) | 0 in a tree | 193 (36) | 837 (202) | 152 (52) | branches = as specified |

### Labels (3 x 3 mm; an arteriole or venule of the labels: a drawn piece of 15 um of average lumen and more)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| labelled length (mm/mm2), beside ROSE-O | 4.4 (ROSE-O, labelled vessels drawn 3 px or wider; published statistics) | 4.04 (0.16) | 2.79 (0.12) | 3.34 (0.22) | as specified |
| the same, beside OCTA-500 | 2.8 (OCTA-500, 'large vessel'; published statistics, the set is not opened) | 4.04 (0.16) | 2.79 (0.12) | 3.34 (0.22) | dissolve |
| artery-vein crossings among labelled vessels | 17.2 +- 8.4 marked (ROSE-O); tolerance of G1: 10 to 28 | 20.0 (5.9) | 6.5 (3.2) | 10.5 (3.6) | as specified = branches |
| bifurcations, every branch labelled | 80.5 +- 18.5 marked (ROSE-O) | 39 (4) | 32 (4) | 83 (14) | branches |
| bifurcations, the parent labelled | 80.5 +- 18.5 | 100 (8) | 85 (9) | 132 (6) | dissolve |
| labelled length at a cut of 20 um (mm/mm2) | - | 2.40 (0.07) | 2.11 (0.08) | 1.78 (0.09) | - |
| crossings at a cut of 20 um | - | 4.3 (2.5) | 2.0 (1.3) | 0.8 (0.8) | - |
| labelled arteries across the 1.2 mm circle | about 7 to 9 pairs (abstracts) | 14.8 (0.4) | 9.5 (2.1) | 10.8 (2.5) | - |
| labelled veins across the 1.2 mm circle | - | 13.3 (1.8) | 9.2 (1.9) | 10.5 (3.2) | - |
| crossings of any drawn artery with any drawn vein | - | 72 (10) | 10 (3) | 40 (6) | - |
| thinner drawn vessels where they leave a labelled one, per mm2 of ring: arterial | 9 to 11.6 published (An 2020, Cabral 2022); tolerance of E6: 7 to 13 | 8.3 (0.6) | 6.1 (0.9) | 9.8 (1.0) | inside: as specified, branches |
| the same: venous | 10 to 11 published; tolerance 7 to 13 | 8.7 (0.9) | 6.0 (1.0) | 10.3 (0.6) | inside: as specified, branches |

### Where the beds hang on the drawn vessels (field proper)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| places on drawn arteries per mm2 | no measurement | 36.3 (3.6) | 10.8 (1.4) | 39.1 (3.5) | - |
| share of them on drawn arteries under 15 um | - | 0.89 (0.03) | 0.73 (0.06) | 0.89 (0.04) | - |
| places on drawn veins per mm2 | no measurement | 32.9 (4.3) | 14.4 (2.4) | 40.9 (3.1) | - |
| share of them on drawn veins under 15 um | - | 0.83 (0.04) | 0.60 (0.09) | 0.82 (0.05) | - |
| shortest way from a drawn artery through a piece of the three beds to a drawn vein (mm, median) | no measurement (447 um from arteriole to a capillary at the zone, for scale) | 0.64 (0.03) | 0.76 (0.03) | 0.60 (0.02) | - |

### Flow (the judge's solve of round 2, case A: the demand of the tissue enters at the nearest arterial root; stems and branches are solved with the beds)

| quantity | real, or what is published | as specified | dissolve | branches | nearest |
|---|---|---|---|---|---|
| F3 speed of red cells within 0.75 mm of the fovea, mean (mm/s), as the harness counts capillaries | 1.18 to 1.49; tolerance 1.0 to 1.6 | 0.86 (0.24) | 1.09 (0.24) | 0.78 (0.19) | inside: dissolve |
| F3 speed, mean (mm/s), without stems and branches among the capillaries (the judge's code) | 1.0 to 1.6 | 0.86 (0.24) | 1.02 (0.21) | 0.76 (0.18) | inside: dissolve |
| F3 flow per capillary there (pL/s), without stems and branches | 19.9 +- 25 %: 14.9 to 24.9 | 15.8 (4.1) | 19.5 (3.7) | 14.7 (4.2) | no difference |
| F4 SD over mean of capillary speed, superficial bed, as the harness counts | 0.50 measured; at most 0.9 | 1.33 (0.14) | 1.74 (0.23) | 1.16 (0.05) | branches |
| F4 superficial bed, without stems and branches among the capillaries (the judge's code) | at most 0.9 | 1.33 (0.14) | 1.35 (0.31) | 1.14 (0.07) | branches = dissolve |
| F5 share of the capillary length below a tenth of the mean speed, superficial bed (without stems and branches) | at most 0.06 | 0.127 (0.013) | 0.119 (0.021) | 0.106 (0.011) | branches = dissolve |
| F4 SD over mean of capillary speed, intermediate bed, as the harness counts | 0.50 measured; at most 0.9 | 1.16 (0.04) | 1.20 (0.07) | 1.27 (0.16) | no difference |
| F4 intermediate bed, without stems and branches among the capillaries (the judge's code) | at most 0.9 | 1.16 (0.04) | 1.20 (0.07) | 1.27 (0.16) | no difference |
| F5 share of the capillary length below a tenth of the mean speed, intermediate bed (without stems and branches) | at most 0.06 | 0.108 (0.016) | 0.114 (0.014) | 0.116 (0.008) | no difference |
| F4 SD over mean of capillary speed, deep bed, as the harness counts | 0.50 measured; at most 0.95 | 1.09 (0.07) | 1.20 (0.05) | 1.10 (0.08) | as specified = branches |
| F4 deep bed, without stems and branches among the capillaries (the judge's code) | at most 0.95 | 1.09 (0.07) | 1.20 (0.05) | 1.10 (0.08) | as specified = branches |
| F5 share of the capillary length below a tenth of the mean speed, deep bed (without stems and branches) | at most 0.06 | 0.098 (0.013) | 0.106 (0.014) | 0.094 (0.005) | no difference |
| F6 speed in the deep bed over that in the two above, as the harness counts | 0.7 +- 0.15 | 0.64 (0.07) | 1.14 (0.14) | 0.82 (0.06) | inside: as specified, branches |
| F6 without stems and branches among the capillaries (the judge's code) | 0.55 to 0.85 | 0.64 (0.07) | 1.19 (0.15) | 0.84 (0.04) | inside: as specified, branches |
| F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow) | not above what the tree has there | 70.6 (14.9) | 66.4 (10.7) | 55.0 (10.0) | - |
| pressure the arterial tree has there (mmHg; the node table's flows) | - | 45.8 (2.2) | 48.9 (1.7) | 49.1 (1.6) | - |
| needed less available (mmHg) | 0 or less | 24.8 (15.8) | 17.5 (11.3) | 5.9 (10.7) | branches |
| the highest pressure needed at one root (mmHg) | reported | 476 (296) | 163 (56) | 111 (23) | - |
| F8 share of venous roots that give blood to the beds | 0; at most 0.01 | 0.042 (0.016) | 0.005 (0.005) | 0.003 (0.004) | inside: dissolve, branches |
| arterial roots of the solve per mm2 of what is saved | - | 34.7 (3.3) | 5.1 (0.5) | 6.4 (0.5) | - |
| way of the blood from the drawn artery it leaves to the drawn vein it enters (mm, median) | no measurement | 0.53 (0.03) | 0.89 (0.05) | 0.95 (0.02) | - |
| share of the pressure work in stems or branches (the judge's code) | - | 0.00 (0.00) | 0.23 (0.02) | 0.28 (0.05) | - |
| share of the pressure work in capillaries | - | 0.80 (0.07) | 0.53 (0.02) | 0.56 (0.03) | - |

**How to read it.**

- *The rows at equal length of line, on both devices, go to dissolve*: closed share 0.196 against 0.241
  (branches) and 0.295 (as specified) on the AngioVue, 0.219 / 0.268 / 0.298 on Triton; the share of the line in
  links reaches the real value (0.332 and 0.335 against 0.312 and 0.311), as does the largest piece (0.102 and
  0.106 against 0.110 and 0.096); the alignment between strands goes from across (-0.17) to none (+0.04 on the
  AngioVue, -0.06 on Triton; real +0.19 and +0.09). Eye by eye the closed share of dissolve is the lowest of the
  three in all six eyes on the AngioVue (0.194 / 0.152 / 0.173 / 0.208 / 0.219 / 0.230 against branches' 0.228 /
  0.224 / 0.186 / 0.254 / 0.296 / 0.256), and my own reading at the cut itself gives the same order (AngioVue
  0.277 / 0.188 / 0.246, Triton 0.294 / 0.198 / 0.252; real 0.076 and 0.157). **Branches leaves the links, the
  largest piece and the alignment where the network as specified has them** (0.413 against 0.429; 0.226 against
  0.170; -0.21 against -0.17) and takes a quarter of the excess of the closed share where dissolve takes a half.
  The two unseen eyes do not differ from the four others in any of this.
- *Neither reaches the real closed share on the AngioVue* (0.196 against 0.089 +- 0.035): what is left is the bed
  and the nerve fibre bed, not the design (the probes below).
- *Spokes and straight radial lines: both designs take about half of the excess (branches a little more), and
  they do not differ from each other by more than the eyes do*: on the two outer circles 6.2 and 7.7 (dissolve) and 5.2 and 6.9 (branches) where the
  network as specified has 9.8 and 11.7 and a real picture 2.7 and 4.0 (AngioVue; Triton alike). Branches is
  nearer on the two inner circles (1.7 against 3.3 on 0.8 mm; real 1.7).
- *The vessels that stand out from the local bed are too many in all three on the outer circle* (20 to 23 against
  13.7 and 15.5), and those that look under 26 um wide are 10.7 to 14.4 in every column where real pictures have
  4.1 and 5.9. Section 6 says how much of that could be the instrument.
- *The bright end*: dissolve has too little line at half of white on the AngioVue (5.5 against 7.6 +- 1.3 mm/mm2;
  branches 7.7), on Triton it is 0.8 short where the two others are 1.4 and 1.7 long (5.7 / 7.9 / 8.2 against
  6.5). A fixed share of white: weak evidence, and it is the one picture row in which branches is nearer.
- *Labels, branching and the pressure go to branches or to the network as specified*: crossings 6.5 (dissolve;
  1 to 9, all six eyes under the tolerance of 10 to 28), 10.5 (branches; 6 to 14, four of six inside), 20.0 (as
  specified; all inside); labelled length 2.79 / 3.34 / 4.04 mm/mm2 beside 4.4 (ROSE-O) and 2.8 (OCTA-500);
  bifurcations with every branch labelled 32 / 83 / 39 beside 80.5 marked; thinner vessels where they leave a
  labelled one 6.1 and 6.0 (dissolve: under the tolerance of 7 to 13), 9.8 and 10.3 (branches: inside the
  published 9 to 11.6 and 10 to 11); drawn side branches per mm of a supplying arteriole 3.8 / 5.5 / 3.1 (about 8
  if Yu's generations are side branches); pressure needed less what the tree has 17.5 / 5.9 / 24.8 mmHg (branches:
  the tree has enough in two of six eyes).
- *F6 leaves its tolerance in both candidates*, in dissolve in every eye (1.14; 0.97 to 1.39), in branches in two
  of six (0.82; 0.75 to 0.92); as specified 0.64. F3 is inside its tolerance in the mean of dissolve only (1.02
  with capillaries proper; two of six eyes), F8 is met by both candidates (0.005 and 0.003; as specified 0.042),
  F4 and F5 are met by none.
- *The rule of the study that the slab holds no more capillary than as specified* is kept by dissolve in all six
  eyes (37.8 / 33.6 / 29.9 / 31.1 / 28.1 / 31.2 against 39.6 / 34.1 / 31.1 / 32.0 / 28.3 / 31.3 mm/mm2) and broken
  by it in a seventh, eye 6101, which its builder names (30.1 against 28.4; network part only,
  `out/*_6101.json`). Branches breaks it in five of the six (39.3 / 35.0 / 32.8 / 34.1 / 29.7 / 32.2) and in eye
  6101 (30.3), as its builder says. Dissolve holds the length with one number of the bed that was set on eye
  6001; built without that number it breaks the rule too (section 9).
- *Where the beds hang*: dissolve leaves 10.8 places per mm2 on drawn arteries (73 % on pieces under 15 um) and
  14.4 on drawn veins where the network as specified has 36.3 and 32.9; branches has 39.1 and 40.9, all on its
  branches. The way of the blood from drawn artery to drawn vein is 0.89 and 0.95 mm in the candidates against
  0.53 mm, because their stems and branches are part of the way.

### 3.1 Eye 6001 in detail: the two forms, probes of the drawing, another overlap constant

Two acquisitions each; the SD of one acquisition is about 0.03 in the closed share and 1 to 3 in a count on a
circle (section 2.3). A probe leaves pieces out of the drawing and is no network: what is left out carries no
blood.

**Eye 6001, AngioVue, form VL, mean of two acquisitions**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.288 | 0.194 | 0.228 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.384 | 0.335 | 0.384 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.116 | 0.097 | 0.197 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.201 | -0.031 | -0.176 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.384 | 0.344 | 0.374 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.5 | 5.7 | 7.8 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.211 | 0.031 | 0.080 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 2.5 / 2.5 / 7.0 / 14.0 | 1.5 / 4.0 / 4.5 / 10.0 | 1.0 / 2.0 / 4.5 / 7.5 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 2.0 / 2.5 / 4.5 / 7.5 | 2.0 / 2.0 / 4.0 / 5.5 | 0.5 / 1.0 / 4.0 / 5.0 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 4.0 / 7.0 / 11.0 / 19.0 | 5.5 / 12.5 / 14.0 / 23.5 | 4.5 / 13.0 / 13.5 / 24.0 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 5.5 / 12.5 / 16.0 / 26.5 | 5.0 / 9.5 / 11.5 / 19.0 | 4.0 / 10.0 / 13.5 / 21.5 |

**Eye 6001, AngioVue, form VLB, mean of two acquisitions**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.279 | 0.174 | 0.199 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.415 | 0.322 | 0.381 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.145 | 0.109 | 0.164 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.187 | 0.015 | -0.209 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.383 | 0.339 | 0.370 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 8.7 | 5.8 | 7.9 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.189 | 0.023 | 0.080 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 3.5 / 2.0 / 8.0 / 13.5 | 1.0 / 4.5 / 4.5 / 7.5 | 0.5 / 1.5 / 4.0 / 7.5 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 2.0 / 3.5 / 3.5 / 6.5 | 1.5 / 3.0 / 3.5 / 5.0 | 0.5 / 1.0 / 4.0 / 5.0 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 5.0 / 7.5 / 11.0 / 15.5 | 6.5 / 12.5 / 14.0 / 25.5 | 5.0 / 12.0 / 11.5 / 20.5 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 5.5 / 11.5 / 16.0 / 25.0 | 5.0 / 10.0 / 12.0 / 19.0 | 4.0 / 10.0 / 14.5 / 23.0 |

**Eye 6001, Triton, form VL, mean of two acquisitions**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.301 | 0.228 | 0.276 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.390 | 0.305 | 0.368 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.147 | 0.090 | 0.144 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.175 | -0.070 | -0.187 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.396 | 0.365 | 0.385 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 8.7 | 6.2 | 8.1 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.278 | 0.054 | 0.149 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 2.2 / 3.2 / 3.6 | 4.5 / 4.5 / 9.0 / 12.0 | 2.0 / 4.0 / 4.0 / 6.0 | 0.5 / 0.5 / 3.0 / 7.0 |
| straight radial lines (mycount.py) | 0.6 / 1.1 / 2.0 / 2.1 | 1.5 / 3.0 / 6.0 / 8.5 | 1.5 / 3.0 / 3.0 / 5.5 | 0.5 / 0.0 / 3.0 / 6.0 |
| vessels that stand out (spokes.py) | 4.5 / 8.9 / 11.9 / 15.5 | 7.5 / 11.0 / 15.0 / 24.5 | 4.0 / 12.0 / 12.5 / 24.0 | 3.5 / 13.5 / 13.5 / 22.0 |
| bright lines at 0.60 of the plateau (mycount.py) | 2.3 / 6.2 / 10.3 / 13.9 | 7.0 / 13.0 / 19.5 / 30.0 | 4.0 / 10.0 / 12.5 / 21.0 | 5.0 / 11.0 / 15.5 / 21.5 |

**Eye 6001, Triton, form VLB, mean of two acquisitions**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.158 (0.045) | 0.275 | 0.161 | 0.214 |
| share of the line in links at 14 mm/mm2 | 0.311 (0.029) | 0.384 | 0.295 | 0.362 |
| largest piece, share of the line, at 15 mm/mm2 | 0.096 (0.045) | 0.110 | 0.071 | 0.128 |
| alignment between strands (300 um blocks, 0.3 W) | 0.094 (0.128) | -0.184 | -0.127 | -0.196 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.341 (0.025) | 0.393 | 0.357 | 0.384 |
| length of line at 0.5 W (mm/mm2) | 6.5 (1.3) | 9.0 | 6.3 | 8.3 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.018 (0.018) | 0.239 | 0.035 | 0.083 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 2.2 / 3.2 / 3.6 | 4.0 / 2.5 / 7.5 / 12.0 | 1.5 / 4.0 / 4.0 / 6.5 | 0.5 / 1.0 / 3.5 / 7.0 |
| straight radial lines (mycount.py) | 0.6 / 1.1 / 2.0 / 2.1 | 2.5 / 2.5 / 7.0 / 9.5 | 2.0 / 3.0 / 3.0 / 4.0 | 0.0 / 0.5 / 3.5 / 5.0 |
| vessels that stand out (spokes.py) | 4.5 / 8.9 / 11.9 / 15.5 | 5.0 / 9.5 / 11.5 / 19.0 | 4.5 / 11.5 / 13.5 / 22.0 | 4.0 / 11.5 / 12.5 / 23.5 |
| bright lines at 0.60 of the plateau (mycount.py) | 2.3 / 6.2 / 10.3 / 13.9 | 6.5 / 11.5 / 20.0 / 30.5 | 4.0 / 10.0 / 12.5 / 21.0 | 5.0 / 11.5 / 15.0 / 23.0 |

**Eye 6001, AngioVue, form VL, drawn without the bed of the nerve fibre layer (probe no_nfl; two acquisitions)**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.223 | 0.139 | 0.160 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.422 | 0.313 | 0.408 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.173 | 0.076 | 0.151 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.165 | 0.097 | -0.203 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.362 | 0.323 | 0.346 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 7.7 | 4.9 | 6.9 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.120 | 0.008 | 0.032 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 2.5 / 2.0 / 6.5 / 15.0 | 1.5 / 4.5 / 4.5 / 8.5 | 1.0 / 2.0 / 4.0 / 8.0 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 1.5 / 4.0 / 4.5 / 7.5 | 1.0 / 4.0 / 3.0 / 5.0 | 0.5 / 0.0 / 4.0 / 7.0 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 4.5 / 7.5 / 11.5 / 22.0 | 10.0 / 12.0 / 18.5 / 23.0 | 8.0 / 13.5 / 15.0 / 25.0 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 5.5 / 12.0 / 16.0 / 25.5 | 5.0 / 10.0 / 11.0 / 20.5 | 4.5 / 10.0 / 13.0 / 22.0 |

**Eye 6001, AngioVue, form VL: only the drawn rows of 23.5 um and more and the three beds (probe kept23+no_nfl; two acquisitions)**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.121 | 0.081 | 0.089 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.210 | 0.197 | 0.189 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.043 | 0.042 | 0.050 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.119 | 0.096 | -0.076 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.317 | 0.315 | 0.315 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 4.1 | 3.8 | 3.9 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.001 | 0.001 | 0.002 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 1.0 / 0.0 / 3.5 / 5.5 | 1.0 / 0.0 / 3.5 / 6.5 | 1.0 / 0.0 / 3.0 / 5.0 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 0.5 / 0.0 / 3.5 / 2.5 | 0.5 / 0.5 / 3.0 / 3.0 | 0.5 / 0.0 / 3.0 / 5.0 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 3.5 / 9.0 / 8.0 / 17.5 | 5.5 / 8.5 / 12.5 / 21.0 | 5.0 / 7.5 / 10.5 / 19.0 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 2.0 / 4.5 / 6.0 / 15.0 | 2.0 / 4.0 / 6.0 / 14.0 | 2.0 / 4.0 / 6.0 / 14.0 |

**Eye 6001, AngioVue, form VL: each candidate with and without its own pieces drawn (probe no_own; two acquisitions)**

| quantity | real | dissolve | dissolve without its stems | branches | branches without its branches |
|---|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.194 | 0.226 | 0.228 | 0.231 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.335 | 0.292 | 0.384 | 0.227 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.097 | 0.079 | 0.197 | 0.079 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.031 | -0.011 | -0.176 | -0.114 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.344 | 0.345 | 0.374 | 0.346 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 5.7 | 5.5 | 7.8 | 5.0 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.031 | 0.010 | 0.080 | 0.018 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 1.5 / 4.0 / 4.5 / 10.0 | 1.5 / 3.0 / 4.5 / 8.0 | 1.0 / 2.0 / 4.5 / 7.5 | 1.0 / 0.0 / 3.5 / 4.5 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 2.0 / 2.0 / 4.0 / 5.5 | 1.5 / 2.0 / 3.5 / 3.0 | 0.5 / 1.0 / 4.0 / 5.0 | 0.5 / 0.0 / 4.5 / 3.5 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 5.5 / 12.5 / 14.0 / 23.5 | 5.5 / 12.0 / 13.5 / 21.5 | 4.5 / 13.0 / 13.5 / 24.0 | 3.0 / 7.5 / 8.5 / 21.0 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 5.0 / 9.5 / 11.5 / 19.0 | 4.5 / 9.5 / 10.0 / 14.5 | 4.0 / 10.0 / 13.5 / 21.5 | 2.0 / 4.0 / 6.0 / 14.0 |

**Eye 6001, AngioVue, form VL, overlap constant 0.24 in the place of 0.32 (two acquisitions)**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.314 | 0.226 | 0.257 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.401 | 0.302 | 0.388 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.124 | 0.098 | 0.113 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.188 | 0.004 | -0.189 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.415 | 0.376 | 0.401 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 10.0 | 7.1 | 9.1 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.344 | 0.100 | 0.234 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 3.5 / 4.5 / 6.0 / 14.5 | 1.5 / 4.5 / 4.0 / 9.0 | 1.5 / 1.5 / 4.5 / 7.5 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 2.0 / 2.0 / 4.0 / 7.0 | 1.5 / 2.5 / 3.5 / 4.5 | 0.5 / 0.0 / 4.5 / 5.5 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 7.0 / 10.0 / 11.0 / 17.0 | 7.0 / 11.0 / 14.5 / 25.5 | 5.5 / 11.5 / 11.0 / 23.5 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 6.0 / 15.0 / 18.0 / 31.0 | 5.5 / 9.5 / 11.5 / 19.5 | 4.5 / 11.5 / 16.0 / 23.5 |

**Eye 6001, AngioVue, form VL, overlap constant 0.40 in the place of 0.32 (two acquisitions)**

| quantity | real | as specified | dissolve | branches |
|---|---|---|---|---|
| closed share at the cut that leaves 15 mm/mm2 of line | 0.089 (0.035) | 0.289 | 0.203 | 0.276 |
| share of the line in links at 14 mm/mm2 | 0.312 (0.026) | 0.421 | 0.309 | 0.390 |
| largest piece, share of the line, at 15 mm/mm2 | 0.110 (0.042) | 0.088 | 0.092 | 0.136 |
| alignment between strands (300 um blocks, 0.3 W) | 0.187 (0.105) | -0.170 | -0.068 | -0.169 |
| the cut that leaves 15 mm/mm2 of line (W) | 0.326 (0.042) | 0.359 | 0.323 | 0.351 |
| length of line at 0.5 W (mm/mm2) | 7.6 (1.3) | 7.4 | 4.8 | 6.9 |
| rater's closed share (picture enlarged twice, cut 0.4 W) | 0.008 (0.006) | 0.119 | 0.008 | 0.038 |
| spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py) | 0.8 / 1.7 / 2.7 / 4.0 | 3.5 / 2.5 / 7.0 / 13.5 | 1.5 / 4.5 / 4.0 / 8.5 | 1.0 / 2.0 / 3.5 / 7.0 |
| straight radial lines (mycount.py) | 0.5 / 0.7 / 1.6 / 2.1 | 2.0 / 3.5 / 4.5 / 8.5 | 1.5 / 3.0 / 3.5 / 5.0 | 0.5 / 1.0 / 4.0 / 4.5 |
| vessels that stand out (spokes.py) | 5.3 / 10.1 / 12.4 / 13.7 | 4.0 / 9.5 / 6.5 / 10.5 | 8.5 / 12.0 / 12.5 / 22.5 | 4.5 / 12.5 / 15.0 / 25.5 |
| bright lines at 0.60 of the plateau (mycount.py) | 5.6 / 10.4 / 12.7 / 14.9 | 5.0 / 10.0 / 15.5 / 24.0 | 4.0 / 9.0 / 11.5 / 18.5 | 3.5 / 8.5 / 12.5 / 20.5 |

**How to read these.**

- *The two forms of the chain and the two devices give the same order in every row at equal length of line.*
  Dissolve has the lowest closed share in all four tables (0.194 and 0.174 on the AngioVue, 0.228 and 0.161 on
  Triton; with form VLB on Triton it is at the real value of 0.158), links at the real value (0.335, 0.322, 0.305,
  0.295 against 0.31) and strands that are no longer across each other; branches has the links of the network
  as specified (0.384 and 0.381 against 0.384 and 0.415; 0.368 and 0.362 against 0.390 and 0.384).
- *Without the generator's bed of the nerve fibre layer in the drawing* the closed share falls by 0.055 to 0.068
  in all three (0.223 / 0.139 / 0.160); the links stay (0.422 / 0.313 / 0.408) and the alignment of dissolve reads
  +0.10. Eye 6001 has 8.8 mm/mm2 of that bed in the slab of the ring (the five other eyes 1.1 to 6.2); about
  half of what the candidates have over the real value in this eye is that bed (dissolve 0.105 -> 0.050,
  branches 0.139 -> 0.071).
- *With only the rows of 23.5 um and more and the three beds drawn* (a cut at the calibre of the fundus picture
  with nothing in the place of what goes) the closed share is at the real value in all three columns (0.081 to
  0.121 against 0.089), and the bright lines are too few and hang together too little: links 0.19 to 0.21
  against 0.31, largest piece 0.04 to 0.05 against 0.11, 3.8 to 4.1 mm/mm2 of line at half of white against 7.6,
  2 / 4 / 6 bright lines at 0.60 of the plateau on the three inner circles against 5.6 / 10.4 / 12.7. **So
  something below 23.5 um has to be drawn inside 1 mm, and what closes the picture is the thin drawn vessel and
  the nerve fibre bed, not the bed of capillaries.** The spokes of this drawing are 3.0 to 3.5 and 5.0 to 6.5 on
  the two outer circles (real 2.7 and 4.0): what the candidates leave there (4.5 and 7.5 to 10) is mostly the
  rows that any rule must keep.
- *Each candidate without its own pieces drawn.* The stems of dissolve add links (0.292 without, 0.335 with; real
  0.312), two of the ten spokes of the outer circle and 4.5 of the 19 bright lines there; they do not close the
  picture (0.226 without, 0.194 with). The branches of branches carry its links (0.227 without, 0.384 with), its
  largest piece (0.079 and 0.197), its bright line (5.0 and 7.8 mm/mm2), three of its 7.5 spokes on the outer
  circle and the bright lines of the inner circles (2 / 4 / 6 without, 4 / 10 / 13.5 with; real 5.6 / 10.4 /
  12.7). The same branches that give the inner circles their real number of bright lines link the line set as
  the thin rows of the node table did.
- *The overlap constant of the AngioVue* (0.24, 0.32, 0.40; the constant that the instrument experiment is
  fitting). The order of the three networks does not move in the closed share (0.314 / 0.226 / 0.257; 0.288 /
  0.194 / 0.228; 0.289 / 0.203 / 0.276), the links (0.401 / 0.302 / 0.388; 0.384 / 0.335 / 0.384; 0.421 / 0.309 /
  0.390), the alignment (-0.19 / 0.00 / -0.19; -0.20 / -0.03 / -0.18; -0.17 / -0.07 / -0.17) or the spokes of the
  outer circle (14.5 / 9.0 / 7.5; 14 / 10 / 7.5; 13.5 / 8.5 / 7.0). **The line at half of white moves by 2.2 to
  2.6 mm/mm2 over that range** (10.0 / 7.1 / 9.1 at 0.24; 7.4 / 4.8 / 6.9 at 0.40; real 7.6): at 0.24 dissolve is
  the nearest, at 0.32 branches, at 0.40 the network as specified. The rater's share moves by a factor of three
  to twelve (0.344 / 0.100 / 0.234 at 0.24; 0.119 / 0.008 / 0.038 at 0.40). The largest piece and the count of
  vessels that stand out move without order (as specified: 17, 19 and 10.5 on the outer circle); with thin
  vessels everywhere "the local bed" of that counter is no bed. These rows decide nothing here.
- *Eye 6103 with two acquisitions* (`out/*_6103__two.json`; AngioVue, form VL; as specified / dissolve /
  branches): closed share 0.328 / 0.217 / 0.253, links 0.455 / 0.330 / 0.418, largest piece 0.243 / 0.079 / 0.189,
  spokes on the outer circles 12.5 and 10.5 / 7.0 and 4.5 / 8.0 and 4.0, alignment -0.15 / -0.13 / -0.23: as in
  eye 6001 but for the alignment, which dissolve does not move in this eye. The two acquisitions of branches
  read 0.296 and 0.210 in the closed share: one acquisition of one eye says little in that row.

## 4. The rules, by running the prototypes

`code/build_any.py` builds a field by a prototype's own `assemble.make` in a fresh process (hash seed, halo and
`flow` as given); `code/compare_fields.py` compares two networks with the anatomy judge's `same_tissue.compare`
(unchanged: a piece is the same when both ends agree to 1 nm; lumen to 1e-9 mm, kind, bed and role apart) over
the field proper and over field and margin, and byte for byte. Records: `out/rules_6001.json`,
`out/rules_6103.json`, `out/rules_6101.json`.

| | as specified | dissolve | branches |
|---|---|---|---|
| **The same bytes from two fresh processes** (eye 6001: hash seed random and 0; eye 6103: random and 3): node, segment and layer file | the same | the same | the same |
| **The same tissue in two fields, eye 6001**: 3 mm at the fovea in 4 mm about (0.5, 0); 3 mm about (0.137, -0.291) in that 4 mm field; the two 3 mm fields against each other (hash seeds 0, 4242, 11). Pieces without the same piece, with another lumen, with another label | 0, 0, 0 in the field proper (95,883 pieces) and over field and margin (155,155) | 0, 0, 0 (93,733; 153,065) | 0, 0, 0 (96,050; 155,912) |
| **Concentric, eye 6001**: both 3 mm fields inside 6 mm at the fovea (hash seed 77) | not built (the generator's own judge has it) | 0, 0, 0, field proper and field and margin | 0, 0, 0 |
| **An eye neither builder used, 6103**: the same three fields (hash seeds 3, 97, 1234) | - | 0, 0, 0 (75,859; 124,107) | 0, 0, 0 (74,536; 123,382) |
| **Eye 6101, where the builder of branches reports 4 pieces of the nerve fibre bed without a partner in one margin** | 0, 0, 0 in the field proper (72,814 pieces) and over field and margin (117,062), in all three comparisons (hash seeds 0, 4242, 11) | 0, 0, 0 in the field proper (75,728 pieces) and over field and margin (123,308), in all three comparisons | field proper: 0, 0, 0 (77,655 pieces). **Field and margin: 4 pieces of the nerve fibre bed of the 3 mm field at the fovea that neither the 4 mm field nor the other 3 mm field has** (of 126,587; at 1.87 to 1.90 mm nasal, 2 to 28 um inside the edge of what is saved); no other lumen or label. The builder's finding, reproduced |
| **Reach, by a smaller halo** (the halo beyond the margin is 1.0 mm by default; eye 6001, 3 mm at the fovea): halo 0.5 mm against 1.0 mm | field proper the same; of field and margin 28 and 30 pieces without a partner (either way), 52 other lumens, 3 other labels | field proper the same; 65 and 108 pieces, 36 lumens (deep bed 53 and 80: its landings) | field proper the same; 55 and 89 pieces, 15 lumens (nerve fibre bed 35 and 60) |
| halo 0.25 mm against 1.0 mm | field proper the same; margin 728 and 862 pieces, 307 lumens | field proper the same; margin 1,056 and 1,093 pieces, 318 lumens | **field proper: 1 and 14 pieces without a partner (nerve fibre bed and deep bed, up to 72 um inside the field) and 9 other lumens**; margin 1,149 and 1,181 pieces, 317 lumens, 12 labels |
| **Anything from a flow solve of one field**: built with the prototype's own solve (`flow=True`) against without | same pieces, lumens, labels (the tables then carry flow) | the same | the same |
| **Crossings of a drawn vessel with a drawn vessel of its kind** (my own exact count over field and margin, six eyes, `out/own_extra.json`) | 0 in every eye | 0 in every eye | 0 in every eye (about 5,000 pieces per kind and eye) |
| **Seconds and memory per 3 mm field** (one core at a load of 5 to 7; my 18 builds and the rule fields) | 12 to 21 s, 0.37 to 0.46 GB | 12 to 23 s, 0.37 to 0.45 GB (the drawn table about 1 s per eye) | 14 to 32 s, 0.40 to 0.49 GB (the plan 3 to 6 s in every process); 4 mm 32 to 45 s; 6 mm 34 s and 0.68 GB (dissolve 40 s, 0.64 GB) |

What this says, and what it does not:

- **Both candidates are the same tissue in the field proper of every field that was built, in fresh processes
  with other hash seeds, on an eye that neither builder had used as well.** Over field and margin dissolve is
  the same in every comparison too (three eyes); branches is not in one eye of three (6101: four pieces of the
  nerve fibre bed at the very edge of what is saved, where the generator alone has none): its branches move
  what the generator's bed of the nerve fibre layer does beyond the halo, as the smaller halo shows below. Three
  or four fields per eye are a demonstration, not a proof of a bounded reach (the harness says so of itself).
- **The reach of what is saved is the generator's, and it is larger than half a millimetre**: with half the halo
  pieces up to 0.12 to 0.27 mm inside the edge of what is saved change in all three builders. Dissolve changes two to three times as
  many pieces there as the generator alone, all in the deep bed (its six landings per pathway), branches in the
  nerve fibre bed; and with a quarter of the halo branches alone reaches into the field proper. With the default
  halo nothing differs. The note of 18:47 says the second version of the generator bounds its removal of vessels
  on no way at 0.5 mm: both layers have to be measured again there, with this test.
- **Reach of the layers themselves.** Dissolve: the drawn table is made per eye from the node table alone; a kept
  row needs its ancestors, a stem the rows along its own course (the longest stem is 202 um in the three eyes I
  measured, `out/own_extra.json`); read in `dissolve.apply`, not testable by fields. Branches: the plan of eye
  6103 made with ends within 7.5 mm and within 5.0 mm of the fovea (`code/reach_branches.py`): the 6,111 rows within
  2 mm and the 13,265 within 3 mm are the same; within 4 mm 10 of 23,906 have no partner and 118 another lumen.
  So what stands 2 mm away changes nothing and what stands 1 mm away changes lumens: the builder's own finding
  (eyes 6001 and 6101), reproduced on an eye it did not use. The reach is one to two millimetres, argued and not
  bounded.
- **Nothing is taken from a solve of a field** in either layer (run, and read: dissolve sizes a stem by the flows
  of the node table, branches by the demand of the tissue sites nearest its ends).
- **Names.** Dissolve uses no random number. But the kind of a venous pathway is drawn by the generator
  (`plan.eye_plan`) with a key that is the tissue site of the tip row or, where a tip has none, `terminals % sites`:
  the row number of the table modulo the number of sites. A stem that ends inside a segment of the node table has
  no site, so its kind hangs on its row number in the drawn table: the same in every field of an eye, but no name
  of anything the tissue has, and it changes with every parameter that changes the order of rows. Section 5.2
  has to name a stem's tip by the row of the node table on whose segment it lies. Branches names everything by
  lattice cells; it inherits the generator's one rule that asks venules in an order (deep cover).
- **A lattice is left in the ends of the branches** (`code/lattice.py`, `out/lattice.json`): the structure factor
  of the tips of one kind at the wave vectors of the chessboard is 0.50 to 0.67 of that of a perfect lattice in
  four eyes (all tips together: 0.30 to 0.38), where the tips of the node table and of dissolve give 0.0002 to
  0.03 and points without order 0.002 to 0.008. It is the period that section 5.1 of the specification already
  carries as its risk 20 for its lattice of places (0.45 to 0.59 there); here it sits in the ends of drawn
  vessels. Nobody has looked whether a picture shows it.

## 5. The fundus picture

`code/fundus.py`, `out/fundus.json`; the node table is the one I grew, not one a prototype holds. "23.5 um" is
the average lumen (2000 x radius over the calibre trait, a vein's also over vein-to-artery): a flow of 0.485 mm2,
the anchor `twig` of the engine's law of calibre.

| | dissolve | branches |
|---|---|---|
| Rows of 23.5 um and more of the whole eye that are in the design's plan with the same place, radius and type (bit for bit) and hang on the row of their parent; six eyes | all: 26,016 / 25,628 / 25,735 / 26,149 / 25,786 / 25,810 | all (the same six numbers); 1,289 to 1,380 of them are cut where a branch leaves, the point on the straight row to 9e-16 mm, the lumen the row's |
| The node table before and after the plan (checksum of x, y, parent, radius, vtype, flow, site) | the same | the same |
| Written networks, six eyes at 3 mm and eye 6001 at 6 mm: pieces of role 0 of 23.5 um and more that lie on no such row, or have another radius | 0 and 0 (2,748 to 3,432 pieces per 3 mm field; 10,962 in the 6 mm field) | 0 and 0 |
| Such rows wholly inside field and margin that are not covered over their whole length | 0 of 736 to 941 (3,013 in the 6 mm field) | 0 |
| Pieces of the design's own role of 23.5 um and more; the widest | 0; 23.1 um (a stem never begins at the cut or above) | 0; 18.0 um |
| What else of the node table is drawn (role 0 under 23.5 um, 3 mm field) | 0.34 to 0.61 mm/mm2: the rows of 15 to 23.5 um inside 1.2 mm | none |

**A drawing at the scale of the fundus picture** (`sheets/fundus_scale_eye6001.png`; 5.2 um per pixel, a pixel
is vessel when its centre lies in a lumen; eye 6001, 3 x 3 mm): the node table's rows of 23.5 um and more and
each network's drawn vessels of that calibre are the same picture, **0 of 18,760 vessel pixels differ, in all
three networks**. Drawn with every drawn vessel, the network as specified is the node table (41,817 pixels);
dissolve lacks 15,548 of those pixels and adds none (its stems lie on the node table's rows and are never
wider); branches lacks 20,771 and adds 14,847 that the node table does not have (its branches run where no row
of the node table runs). So the fundus picture of an eye, which a labeller draws from 23.5 um up, is untouched
by both; a drawing that went below that calibre would show stubs for dissolve and other small vessels than the
node table's for branches.

## 6. What is left of the tell, and how much of it could be the instrument

### 6.1 How the experiment's chain draws a single straight lumen

`code/instrument.py synth`, `out/instrument_synth.json`, pictures `work/synth/`. The scenes are the thin-twigs
verification's (`twigs/verify/code/synth_lumens.network`, called unchanged: a Voronoi bed of capillaries of 6.5
um, 22.8 mm/mm2, round a zone; four wide trunks in the corners; fourteen straight vessels within 12 degrees of the
radius, each lumen once as an artery with a free zone and once as a vein), with the lumens 10 to 40 um; drawn by
the chain as the harness draws a network (form VL), four scenes per device, 32 crossings per lumen, read by
`spokes.measure` at the place of each vessel. Beside it what that verification found for the judging renderer
(`twigs/verify/work/synth_tables_a160.json`).

| lumen (um) | AngioVue: brightness over the plateau | apparent width (um) | width less lumen | stands out | Triton: brightness | apparent width | width less lumen | stands out | judging renderer, AngioVue / Triton: brightness; width |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 0.42 | 18.3 | +8.3 | 0.28 | 0.46 | 17.3 | +7.3 | 0.34 | not rendered |
| 12 | 0.50 | 20.1 | +8.1 | 0.78 | 0.53 | 18.7 | +6.7 | 0.81 | 0.56 / 0.57; 19.6 / 19.5 |
| 15 | 0.58 | 20.9 | +5.9 | 0.97 | 0.61 | 19.6 | +4.6 | 1.00 | 0.63 / 0.65; 20.9 / 19.9 |
| 20 | 0.70 | 23.7 | +3.7 | 1.00 | 0.74 | 22.4 | +2.4 | 1.00 | 0.76 / 0.77; 24.9 / 22.4 |
| 25 | 0.78 | 26.8 | +1.8 | 1.00 | 0.82 | 26.2 | +1.2 | 1.00 | 0.83 / 0.84; 27.4 / 26.4 |
| 30 | 0.87 | 30.5 | +0.5 | 1.00 | 0.89 | 29.6 | -0.4 | 1.00 | 0.92 / 0.91; 31.5 / 29.7 |
| 40 | 0.96 | 39.5 | -0.5 | 1.00 | 0.97 | 38.4 | -1.6 | 1.00 | 0.99 / 0.97; 40.2 / 39.4 |

The bed of these scenes reads 0.33 V and 17.4 um (AngioVue) and 0.34 V and 17.0 um (Triton) by the same counter;
every vessel from 12 um up is followed as a straight spoke (0.88 to 1.00), one of 10 um in 0.72 to 0.78 of the
cases. So: **the chain draws a thin vessel 0.02 to 0.06 of the plateau dimmer than the judging renderer did and as
wide (within 1.2 um); it widens a thin lumen by 6 to 8 um and a wide one not at all** (published for the AngioVue: +5.7 +- 3.2 um
at every calibre, Mo et al. 2016, as the verification cites it; I did not read the paper). A vessel of 12 um
stands out from a clean bed in four cases of five, one of 15 um always.

### 6.2 What real pictures show for the same classes, beside the rendered networks

`code/instrument.py real` and `rendered`: the same counter's records of the real pictures
(`twigs/work/real_spokes.json`: ROSE-1 training folders, 30; OCTAGON, 36; no picture opened here) and my own run
of `spokes.measure` on the first acquisition of the 36 rendered pictures. The 1.2 mm circle, per picture: all
crossings / those that stand out / brightness of those that stand out (over the plateau).

| apparent width (um) | AngioVue: real | as specified | dissolve | branches | Triton: real | as specified | dissolve | branches |
|---|---|---|---|---|---|---|---|---|
| under 18 | 11.8 / 0.1 / 0.70 | 14.2 / 0.0 / - | 19.7 / 0.5 / 0.61 | 18.0 / 0.2 / 0.67 | 17.9 / 0.1 / 0.73 | 19.5 / 0.0 / - | 23.7 / 0.3 / 0.68 | 26.8 / 0.0 / - |
| 18 to 22 | 25.9 / 0.8 / 0.77 | 22.5 / 1.8 / 0.70 | 18.2 / 1.7 / 0.69 | 21.8 / 2.7 / 0.67 | 24.0 / 1.4 / 0.67 | 24.7 / 5.0 / 0.73 | 18.2 / 4.2 / 0.68 | 18.3 / 3.3 / 0.69 |
| 22 to 26 | 12.1 / **3.2** / 0.82 | 16.5 / **10.0** / 0.76 | 13.0 / **9.0** / 0.72 | 13.3 / **7.7** / 0.76 | 11.9 / **4.2** / 0.75 | 13.8 / **9.0** / 0.81 | 11.3 / **7.8** / 0.81 | 12.7 / **9.0** / 0.80 |
| 26 to 30 | 6.5 / 5.0 / 0.87 | 8.8 / 8.2 / 0.81 | 7.0 / 6.7 / 0.81 | 7.2 / 6.5 / 0.81 | 6.1 / 4.5 / 0.85 | 7.3 / 6.5 / 0.87 | 7.3 / 7.3 / 0.86 | 7.5 / 7.2 / 0.87 |
| 30 to 36 | 3.6 / 3.6 / 0.92 | 3.0 / 3.0 / 0.84 | 3.2 / 3.2 / 0.85 | 2.7 / 2.7 / 0.85 | 3.4 / 3.4 / 0.87 | 2.3 / 2.3 / 0.92 | 1.8 / 1.8 / 0.90 | 1.7 / 1.7 / 0.92 |
| 36 and more | 1.1 / 1.1 / 0.90 | 0.5 / 0.5 / 0.97 | 0.3 / 0.3 / 0.98 | 0.3 / 0.3 / 0.97 | 1.9 / 1.9 / 0.94 | 0.2 / 0.2 / 0.96 | 0.5 / 0.5 / 0.94 | 0.3 / 0.3 / 0.96 |
| the bed there: brightness; width (um) | 0.41; 19.6 | 0.40; 18.5 | 0.37; 17.7 | 0.38; 18.3 | 0.39; 18.7 | 0.40; 18.0 | 0.37; 17.4 | 0.40; 17.7 |

- **The excess sits in one class.** Vessels that stand out and look 22 to 26 um wide: 7.7 to 10.0 per rendered
  picture against 3.2 (AngioVue), 7.8 to 9.0 against 4.2 (Triton), in all three networks. From 30 um up the
  rendered pictures have fewer than real ones (3.0 to 3.5 against 4.7; 2.0 to 2.5 against 5.3).
- **By the chain's own map (6.1) a line of 22 to 26 um is a lumen of about 18 to 24 um.** The networks hold, across
  the 1.2 mm circle (six eyes): 7.3 drawn pieces of 25 um and more in every column (a real picture: 9.6 that look
  26 um or wider), 8.9 / 6.9 / 6.4 of 20 to 25 um (as specified / dissolve / branches), 8.8 / 3.0 / 6.8 of 15 to
  20 um and 22.5 / 4.6 / 13.2 under 15 um. **The node table holds 16.2 rows of 20 um and more on that circle, and the candidates keep 14.2 (dissolve) and
  13.7 (branches) of them: by themselves as many as all the vessels that stand out in a real picture (13.7 and
  15.5).** Everything a design draws below 20 um and the instrument shows comes on top: 7.6 pieces in dissolve,
  20.0 in branches.
- **At equal apparent width the chain's vessels are not too bright.** On the AngioVue those that stand out are
  0.06 to 0.10 of the plateau dimmer than real ones of the same width (0.72 to 0.76 against 0.82 at 22 to 26 um,
  0.81 against 0.87 at 26 to 30 um); on Triton they are 0 to 0.06 brighter (0.80 against 0.75; 0.86 against 0.85).
  The thin-twigs verification found the same two signs for the judging renderer.

### 6.3 How much of what is left could be the instrument

Counterfactuals on the records of the rendered pictures (`code/counterfactual.py`, `out/counterfactual.json`; the
rule of `spokes.py` applied again, the SDs of the beds left as they are; no new picture). Vessels that stand out
on the 1.2 mm circle, per picture, six eyes:

| | AngioVue: as specified | dissolve | branches | real | Triton: as specified | dissolve | branches | real |
|---|---|---|---|---|---|---|---|---|
| as rendered | 23.5 | 21.3 | 20.0 | 13.7 | 23.0 | 22.0 | 21.5 | 15.5 |
| the bed as bright and as wide as the real bed (0.41 V and 19.6 um; 0.39 V and 18.7 um) | 22.3 | 18.5 | 18.0 | | 22.8 | 19.8 | 19.7 | |
| the thin ones that stand out (under 26 um of apparent width) 0.07 V dimmer | 21.0 | 19.3 | 17.3 | | 20.0 | 20.7 | 19.3 | |
| both | 19.3 | 17.3 | 15.5 | | 20.0 | 18.3 | 17.8 | |

- **The count of vessels that stand out on the outer circle: about half (dissolve: 53 and 57 % of the excess) to
  two thirds (branches: 71 and 62 %) could be the instrument's**, in two parts. One is measured and has a sign:
  the chain's bed reads dimmer and narrower than a real bed by the same counter (0.37 to 0.38 V and 17.7 to 18.3
  um against 0.41 V and 19.6 um on the AngioVue), which by itself makes a third of the excess. Whether that is the
  instrument (how bright and how wide it draws a capillary) or the bed (its capillary lumen, its density) this
  study cannot say. The other is the uncertainty of 0.07 V in how bright a thin vessel is drawn (the thin-twigs
  verification's figure; the coordinator's note 2 expects a change of 10 to 20 %): another fifth to two fifths,
  **but on the AngioVue the evidence points the other way** (the chain's thin vessels are dimmer than real ones of
  their width, 6.2), so there this part is more likely to add vessels than to take them. On the 1.0 mm circle the
  whole excess of dissolve is inside these two (15.8 -> 12.2 against 12.4).
- **What cannot be the instrument**: 2 to 4 vessels per outer circle (dissolve 3.6 and 2.8, branches 1.8 and 2.3);
  the spokes and straight radial lines, which count courses and not brightness (6.2 and 7.7 against 2.7 and 4.0 in
  dissolve, 5.2 and 6.9 in branches; they did not move with the overlap constant, section 3.1); the links, the
  largest piece and the alignment at equal length of line.
- **The width**: the chain adds nothing to a lumen of 30 um where 2.7 to 6 um are published. With Mo's 5.7 um
  the rows of 20 to 25 um would read 26 to 31 um: the classes of the table above would shift by one, the count of
  those that stand out would not change. The shortage of lines of 30 um and more of apparent width (3.0 to 3.5
  against 4.7) is inside that: the node tables hold 7.3 rows of 25 um and more on the circle.
- **The closed share**: by the harness's own sensitivity runs it does not move with the AngioVue's overlap
  constant (confirmed for both candidates in section 3.1) and falls to the real value on Triton for any network
  if the coefficient of variation of a look is 0.86 and not 0.35. So on Triton the whole of what is left (0.219
  against 0.158 in dissolve) could be the instrument's open number; on the AngioVue, whose number stands on real
  data, it is not the instrument but the bed (section 3.1: the nerve fibre bed and the bed itself).

### 6.4 What would settle it

1. **Brightness over the plateau and apparent width of vessels of known lumen between 10 and 30 um on each
   device**: paired adaptive-optics and OCTA pictures of the same vessels (Mo et al. 2016 had 273 matched segments
   and published only the difference of widths), or a flow phantom with channels of 10 to 30 um. It fixes the
   0.07 V and the widening on which the count on a circle and the classes of width hang.
2. **Counts by lumen on circles about the fovea in real eyes**: how many vessels of 15, 20 and 25 um and more cross
   circles of 0.6 to 1.2 mm, and how long and how branched those of 15 to 20 um are (adaptive-optics montages; the
   confocal flat mounts behind Yu 2010 and An 2020). The node tables hold 14 to 16 of 20 um and more on the 1.2 mm
   circle; whether a real eye holds 10 or 15 decides whether the trees or the instrument are at fault there.
3. **Inside the project**: (a) the fit of the overlap constant and of the law of a look on real layouts (E23),
   then this section again; in particular the brightness and the width of the *bed* by `spokes.py`, which is off
   by 0.03 to 0.04 V and 1.3 to 1.9 um; (b) the same tables on the refined generator with a nerve fibre bed by the
   specification's rule; (c) one measure, by one code on real and rendered pictures, of the side branches of the
   vessels that stand out (over what length a line that leaves a wide vessel stays above the bed): it would say
   whether real pictures have the stubs of dissolve, the branches of branches, or neither.

## 7. The look

`sheets/look_eye6001_triton_both.png` (the 3 x 3 mm field above, the middle 1.2 mm below; also
`look_eye6001_triton.png`, `look_eye6001_triton_middle.png`, and three panels enlarged in `look_big_*.png`): two
real OCTAGON pictures (the eye whose zone is nearest in area to the simulated eye's, 60-69_3_L, and the eye whose
closed share is nearest the real median, 60-69_1_L; Topcon Triton, superficial slab; VARPA group, CC BY-NC 4.0)
beside eye 6001 as specified, dissolve and branches under the chain's Triton preset, form VL, first acquisition.
No ROSE picture. **What follows is my reading, an AI vision model's; no clinician, grader or panel has looked.**

- **The real pictures**: few wide vessels, wavy, many of them running across the field and past the zone, not at
  it; they thin gradually and carry side branches that leave at wide angles and are faint from where they leave.
  The bed is a grainy, patchy mesh of broken lines. The rim of the zone is ragged, a ring of beaded capillaries.
- **As specified** would be given away first by the fans of long, thin, straight, bright lines that run at the
  fovea from every side: the tell this study is about, plain at a glance.
- **Dissolve** no longer has the fans. It would be given away first by its trunks: smooth arcs aimed at the
  fovea that carry almost nothing and stop bluntly well short of the zone, with a few stubs on them; the
  picture between the trunks is bed alone, and the bed is combed towards a round, sharp-rimmed zone. Against the
  real pictures it has too few middling vessels that run across.
- **Branches** has the middling vessels, and at a glance its field is the nearer of the two to a real one. It would
  be given away first by their sameness: wavy side branches of one brightness and one length, evenly spread over
  the whole field, each trunk hairy with them, and a star of them at the end of a trunk (right of the zone). The
  bed between is as dense and as combed as in the two others.
- **The middle 1.2 mm** is the same picture in all three (inside 0.8 mm dissolve keeps the node table from 15 um
  up, and branches reach it thinly): continuous, smooth strands combed round a smooth rim, and one wide vessel at
  the upper left rim, where the real pictures show beaded, broken capillaries and no wide vessel. That is the
  generator's bed, the instrument's capillary and the node table's vessel, not either design.

## 8. The builders' claims: reproduced, not reproduced, not checked

**Reproduced** (run again from their prototypes, or counted with my own code):

- *Both*: the delivered networks of eyes 6001 to 6004, byte for byte; the harness tables of eye 6001 to the last
  digit; every row of 23.5 um and more kept with place and lumen, six eyes, plans and written networks (section 5);
  no differing piece in the field proper between fields, the same bytes from two processes, nothing from a solve
  (section 4); no vessel crosses a vessel of its kind (my own count; trivially true of dissolve, whose stems lie
  on the node table).
- *Dissolve*: the direction and the size of every picture row on six eyes, two of them new (its four eyes: closed
  share 0.277 -> 0.182, links 0.419 -> 0.338, largest piece 0.179 -> 0.105, spokes 2.8 / 6.0 / 8.2 / 11.8 -> 1.2 /
  3.0 / 5.8 / 8.2; my six: 0.295 -> 0.196, 0.429 -> 0.332, 0.170 -> 0.102, 1.9 / 5.8 / 9.8 / 11.7 -> 1.2 / 3.3 / 6.2
  / 7.7). Labels 2.80 mm/mm2 and 6.2 crossings (mine 2.79 and 6.5). Needed less available 32.0 -> 21.6 mmHg on its
  four eyes (the same numbers here; 24.8 -> 17.5 on six). Stems: 3,121 to 3,253 per eye, 71 um long in the median
  from foot to farthest tip, nine in ten under 156 to 159 um, the longest 202.1 um, 300 to 309 mm of stem where
  2,091 to 2,124 mm of rows are not kept (my own count on three eyes, `out/own_extra.json`). Where the pressure
  goes: capillaries 53 to 54 %, stems 21 to 22 % (my own sum of flow times pressure fall). The stems do not close
  the picture (my probe of eye 6001: 0.226 without the stems drawn, 0.194 with; two acquisitions each). The slab
  holds no more capillary than as specified in my six eyes (0.1 to 1.8 mm/mm2 less) and more in eye 6101, which
  its builder names (30.1 against 28.4 mm/mm2; `out/*_6101.json`).
- *Branches*: spokes on the 1.2 mm circle 12.8 -> 8.3 on its six eyes (mine 11.7 -> 6.9), closed share 0.291 ->
  0.238 (0.295 -> 0.241), links, largest piece and alignment not moved; crossings 14 / 13 / 6 / 12 in eyes 6001 to
  6004 (the same; 12 and 6 in the two new eyes); the slab holds more capillary than as specified in five of six
  eyes (mine: +0.9 to +2.1 mm/mm2 in five of six, the two new eyes among them); a kept row near the fovea carries
  1.4 times its flow of the node table (its medians 1.24 to 1.66 in a 3 mm field; mine 1.38 to 1.47 within 1.5 mm
  of the fovea, one row in twenty under 0.5 to 1.0 or over 2.2 to 3.0); the reach of its plan (rows within 3 mm
  the same when ends beyond 5 mm are left out, rows within 4 mm not), on an eye it did not use; the four pieces of
  the nerve fibre bed without a partner in one margin of eye 6101, where the generator as specified has none
  (section 4).

**Not reproduced, or do not hold as written:**

1. *Dissolve: "the speeds of the superficial bed are more uneven than before" (1.59 against 1.39).* An artefact of
   the judge's rule for a capillary, which counts its stems (section 2.3): 1.35 against 1.33 without them.
2. *Dissolve: "F3 met".* With capillaries proper the mean of six eyes is 1.02 mm/s and two eyes of six lie inside
   1.0 to 1.6; as specified one of six.
3. *Dissolve: "about half of the spokes that are left on 1.0 and 1.2 mm lie on stems"* (its probe at a cut of 20
   um). On the delivered design (eye 6001, two acquisitions, my probe without the stems drawn): spokes 1.5 / 3.0 /
   4.5 / 8.0 without against 1.5 / 4.0 / 4.5 / 10.0 with; straight radial lines 1.5 / 2.0 / 3.5 / 3.0 against 2.0 /
   2.0 / 4.0 / 5.5. A fifth of the spokes of the outer circle and none on 1.0 mm by one counter, under a half by
   the other. Most of what is left lies on the kept vessels.
4. *Dissolve: the alignment "+0.09".* +0.04 on six eyes on the AngioVue (four eyes positive, two negative) and
   -0.06 on Triton: from across to no order, not to the real order (+0.19 and +0.09). Its builder says as much.
5. *Branches: "by the count of the network the spokes that are left are mostly the kept vessels themselves".* My
   probe of eye 6001 without its branches drawn: spokes 1.0 / 0.0 / 3.5 / 4.5 against 1.0 / 2.0 / 4.5 / 7.5 with:
   on the outer circle three of 7.5 lie on its own branches, and the kept vessels with the beds give 4.5 where a
   real picture has 4.0.
6. *Branches: F3 "near" (0.97 in eye 6001).* 0.76 over six eyes, none of them inside 1.0 to 1.6 (as specified
   0.86).

**Not checked by me:** the experiments behind the parameters of either design (dissolve: a cut of 20 um
everywhere, 0.6 and 2.4 mm2 per mm, tip shares 0.2 and 0.7, a floor on the lumen, 74 -> 61 mmHg by more landings;
branches: pitch, detour, waves); dissolve's eye 6102, and eye 6101 beyond the network part and the rule test; that every stem piece
carries blood and every stem tip has a vessel of a bed; branches' pressures along the kept trees with its own
flows (47.8 against 49.4 mmHg); its 6 mm field beyond the piece comparison and the fundus rows; every number
taken from a publication.

## 9. What each still gets wrong

**As specified.** Everything this study started from: three times the real spokes on the outer circles, a bright
line set that hangs together too much (links 0.43 against 0.31), strands across each other, a closed share of
0.30 against 0.09. Its labels are the ones that fit the graders' counts (20.0 crossings, 4.04 mm/mm2).

**Dissolve.**
1. *Too little bright vessel.* The line at half of white is 5.5 mm/mm2 against 7.6 on the AngioVue (5.7 against 6.5
   on Triton), the labels hold 2.79 mm/mm2 and 6.5 crossings where graders mark 4.4 and 17.2, bifurcations 32
   against 80.5, 6.1 and 6.0 thinner vessels leave a labelled one per mm2 where 9 to 11.6 and 10 to 11 are
   published. By eye: trunks that carry almost nothing. Its rule and the node table's together: the rule takes
   the long thin rows away and the node table has nothing else there.
2. *Spokes at twice the real number on the outer circles* (6.2 and 7.7 against 2.7 and 4.0). By the probes of eye
   6001 mostly the kept vessels: with only the rows of 23.5 um and more and the beds drawn there are still 3.0 to 3.5
   and 5.0 to 6.5. The node table's. *And on the 0.8 mm circle* (3.3 against 1.7 on the AngioVue, 2.8 against 2.2
   on Triton; branches 1.7 and 1.8): there they are its own, the straight rows of 15 to 23.5 um that it keeps
   inside 1.2 mm (in the probe with only the rows of 23.5 um and more that circle has none).
3. *Vessels that stand out on the 1.2 mm circle* (21.6 against 13.7): the kept rows of 20 um and more are already
   14.2; its stems and thin kept rows add 7.6 pieces; half of the excess could be the instrument's and the bed's
   (section 6).
4. *Flow.* F6 is out of tolerance in every eye (1.14; the deep bed runs faster than the two above it); the solve
   still needs 17.5 mmHg more than the tree has; F4 and F5 as before. Its six landings per pathway close loops
   among the short arterioles of the deeper beds (837 arterial pieces in no tree against 193 as specified).
   **Built without its changes to the parameters of the beds** (`build.py --plain-beds`; eyes 6001 and 6103, two
   acquisitions on the AngioVue; `out/dissolveplain_*.json`, `out/own_checks_plain.json`), and with the lower
   drive of the superficial bed alone (`--plain-beds --bed 'grow={"svp": {"drive": 1.04}}'`; network and flow,
   no pictures; `out/dissolvedrive_*.json`, `out/own_checks_drive.json`):

   | eyes 6001; 6103 | as specified | dissolve | dissolve, the generator's own parameters | dissolve, only the lower drive |
   |---|---|---|---|---|
   | closed share at equal length; links | 0.288, 0.384; 0.328, 0.455 | 0.194, 0.335; 0.217, 0.330 | 0.196, 0.321; 0.222, 0.346 | - |
   | spokes on 1.0 and 1.2 mm | 7.0, 14.0; 12.5, 10.5 | 4.5, 10.0; 7.0, 4.5 | 4.5, 7.0; 6.5, 5.5 | - |
   | capillaries of the three beds in the slab (mm/mm2) | 39.6; 28.3 | 37.8; 28.1 | **41.4; 30.1** | 37.4; 27.3 |
   | pressure the solve needs less what the tree has (mmHg) | 17.9; 6.4 | 20.3; 4.7 | **35.4; 18.0** | **37.2; 18.5** |
   | arterial pieces in no tree (loops among short arterioles) | 172; 244 | **1,157; 854** | 290; 297 | 278; 302 |
   | F6, capillaries proper | 0.68; 0.65 | 1.16; 1.19 | 1.04; 1.16 | 1.03; 1.10 |
   | F3 speed, capillaries proper (mm/s) | 0.88; 0.90 | 1.12; 0.82 | 1.55; 1.16 | 1.55; 1.14 |
   | F4 superficial bed, capillaries proper | 1.35; 1.22 | 1.28; 1.95 | 1.25; 1.62 | 1.25; 1.62 |

   The pictures are the drawn table's: they do not change with the parameters of the beds. The drawn table by
   itself gives the slab 1.8 mm/mm2 more capillary than as specified, which the study does not allow, and costs
   the bed 12 to 18 mmHg. The builder's lower drive of the superficial bed (1.04 where the generator has 1.30)
   holds the length by itself and changes nothing else; its entries win the pressure back (14 to 17 mmHg), make
   the loops, and slow the capillaries near the fovea (1.12 and 0.82 mm/s where the generator's own entries
   give 1.55 and 1.14; the tolerance is 1.0 to 1.6). **F6 is out with every set of parameters**: it goes out with the drawn
   table (with it the beds hang on drawn vessels at 11 and 14 places per mm2 where they had 36 and 33); why the
   deep bed then runs as fast as the two above it I did not find out.
5. *Stems end bluntly* where half of their blood goes down (by eye), and the kind of a stem's tip hangs on a row
   number (section 4).
6. *Not its own*: what is left of the closed share on the AngioVue (0.196 against 0.089) is the nerve fibre
   bed's and the thin kept rows' of the inner field. Eye 6001 drawn without the nerve fibre bed reads 0.139, with
   links 0.313 and alignment +0.10 (real 0.312 and +0.19); with only the rows of 23.5 um and more and the three
   beds 0.081.

**Branches.**
1. *The bright lines hang together as in the network as specified*: links 0.413 against 0.312, largest piece 0.226
   against 0.110, alignment -0.21 against +0.19; the closed share falls by a quarter of its excess only. Its own
   branches do that: without them drawn, eye 6001 reads links 0.227 and largest piece 0.079. They are 4.1 mm/mm2 of
   unbroken line of 10 to 17 um in the field (as specified: 5.5 mm/mm2 of thin rows; dissolve: 1.1 of stem), and
   the instrument draws a lumen of 10 to 12 um as a continuous line 0.42 to 0.50 of the plateau bright where a
   capillary of the bed reads 0.33 to 0.41.
2. *Twenty pieces under 20 um cross the 1.2 mm circle* (dissolve 7.6, as specified 31.3; real pictures show 4 to 6
   vessels there that stand out and look under 26 um wide, the networks 10.7 to 14.4, all three alike).
3. *More capillary in the slab than as specified in five of six eyes, and in eye 6101* (the rule of the
   coordinator's note 5).
4. *The kept vessels of the macula carry 1.4 times the blood the node table gives them, with the node table's
   lumens*; a quantity of the eye that every fundus-side number hangs on is no longer the network's.
5. *A lattice in the ends of the branches* (0.50 to 0.67 of a perfect one per kind), an even spread and one length
   and brightness of branch by eye, a star of branches where a trunk ends.
6. *Crossings 10.5* (two of six eyes under the tolerance), F3 0.76 (no eye inside), F6 out in two of six eyes;
   one pair of an artery and a vein whose lumens overlap in eyes 6002 and 6101, where as specified has none.
7. *Reach*: one to two millimetres in the plan; the one design in which a quarter of the halo changes the field
   proper, and in which two fields of an eye differ in what is saved (four pieces of the nerve fibre bed in a
   margin of eye 6101).
8. *Not its own*: the kept vessels' spokes, the bed, the nerve fibre bed (eye 6001 without it: closed share 0.160).

**All three**: the bed of the generator (strands combed towards a round zone, a nerve fibre bed four times the
specification's rule in eye 6001), a wide vessel at the rim of the zone in eye 6001, trunks that are smoother,
more numerous (18.8 to 21.5 of 20 um and more into a 3 mm field where two abstracts suggest 14 to 18) and far less
branched than real ones (orders dropped along 1.2 mm: 1.2 to 1.3 against 3.5 by one reading).

## 10. Verdict

**One of the two, in part: the drawn table of dissolve (its cut and its stems) is what section 4 should hold now.
Not branches. Of dissolve's changes to the parameters of the beds the evidence carries the need (the beds have to
be set again when the thin rows go), not the numbers. And neither design makes pictures, labels, branching and
flow right together: on these trees no rule of the network that keeps the fundus picture has been shown to, and
section 4 has to say so.**

Why dissolve's drawn table:

1. *It is the one that moves the rows at equal length of line, on both devices.* The links at the real value
   (0.332 and 0.335 against 0.312 and 0.311) and the closed share half-way (and at 0.139 against 0.089 +- 0.035
   in eye 6001 once the generator's nerve fibre bed, which is nobody's here, is left out of the drawing): in
   both rows it is the nearest of the three in every one of the six eyes on both devices. The largest piece at
   the real value and the strands no longer across each other: nearest in five or six eyes of six. Branches
   leaves three of these four rows where the network as specified has them. The order of the three columns in
   the closed share, the links and the alignment is the same under an overlap constant of 0.24, 0.32 and 0.40
   (section 3.1) and in both readings of the closed share (section 2.3).
2. *On courses and counts on circles the two do not differ* (spokes 6.2 and 7.7 against 5.2 and 6.9 on the outer
   circles; real 2.7 and 4.0), and most of what is left there is the kept vessels of the node table in both
   (section 3.1).
3. *It adds nothing that the eye does not have.* Every stem lies on a row of the node table and is never wider;
   the kept rows carry the node table's blood; no lattice, no new course, no crossing to test; one second per
   eye. Branches gives the kept vessels of the macula 1.4 times the blood their lumens stand for, puts a lattice
   into the ends of drawn vessels, grows the bed beyond what the study allows in five eyes of six (dissolve in
   one of seven, with a number of the bed that was set on one eye), differs between two fields in a margin of
   eye 6101, and is the one design whose field proper changes under a quarter of the halo.
4. *The fundus picture and the rules hold for both* (sections 4 and 5); they do not decide.

What speaks for branches, and why it does not carry the verdict: it is nearer on the labels (crossings 10.5
against 6.5; bifurcations 83 against 32, where 80.5 are marked), on the vessels that leave a labelled one (9.8 and
10.3 per mm2, inside the published range; dissolve 6.1 and 6.0, under the tolerance), on the side branches of a
supplying arteriole (5.5 against 3.8 per mm), on the pressure the solve needs (5.9 against 17.5 mmHg more than the
tree has), on F6, and, by my eye, on how much middling vessel a field holds. But it buys all of that with 4 mm/mm2
of unbroken line of 10 to 17 um, and the picture rows say that this is what a real slab does not show: with its
branches drawn the bright line set is as linked as with the node table's own thin rows (0.41 against 0.31), and
twenty pieces under 20 um cross the outer circle where a real picture shows four to six thin vessels that stand
out. The one picture row in which it is nearer, the length of line at half of white, hangs on the overlap
constant: at 0.24 dissolve is the nearer one (7.1 against 9.1 mm/mm2; real 7.6). If the fit of the instrument
(E23) ends with vessels of 10 to 18 um drawn as dim as the bed, this judgement has to be made again: branches is
the design that such an instrument would favour, and its anatomy (many short side branches, at the published
density of 9 to 11.6 per mm2) is nearer the histology, as the specification cites it, than stubs are.

What the verdict does not say:

- *That dissolve is realistic.* It has too little bright vessel (labels 2.79 mm/mm2 and 6.5 crossings; the line at
  half of white 5.5 against 7.6 on the AngioVue at the chain's start values), its trunks carry almost nothing by
  eye, and its stems end bluntly. A real slab has more bright line than dissolve and its bright lines hang
  together less than those of branches: it has a few long, crooked side branches, which the node tables do not
  have and no rule of the network can lay without changing what the kept vessels carry. That is the growth
  engine's part; the engine study (`octa/macula/engine/`) is about it, and I did not judge it.
- *That its numbers are fitted.* The radii of the cut (0.8 and 1.2 mm), 1.2 mm2 per mm and the tip share of 0.5
  rest on one acquisition of four eyes or fewer by its builder; I measured the delivered values only. They are
  start values.
- *That its parameters of the beds are settled.* Dissolve changes six numbers of the generator with its drawn
  table. Built without them (eyes 6001 and 6103; the table in section 9) the pictures are the same, so the
  verdict on the drawn table does not hang on them. But the slab then holds 1.8 mm/mm2 more capillary than as
  specified, which the study does not allow, and the solve needs 13 to 15 mmHg more than with them, 12 to 18
  more than as specified. So two requirements are carried, on two eyes: the superficial bed has to be set
  again against its length when the thin rows go (the builder lowers the drive of its growth from 1.30 to
  1.04, and that number alone holds the length), and the blood of a stem needs more legs into the deeper beds
  than a twig's did (the builder's entries alone win 14 to 17 mmHg back). The numbers are not carried: with up
  to six landings and six, five and three short vessels, three to four times as many arterial pieces lie in
  loops among the short arterioles (1,157 and 854 against 290 and 297), the capillaries near the fovea run
  slower (1.12 and 0.82 mm/s against 1.55 and 1.14; the tolerance begins at 1.0), and F6 is out of tolerance in
  every eye with them and in both eyes without. Sections 3.2 and 5.2 have to keep the requirements and leave
  the numbers to the refined generator.

## 11. What section 4 and the sections it touches should say

Rule by rule, in the specification's terms. "Measured" without a name: this study, six eyes (6001 to 6004, 6103,
6104), the prototype `octa/macula/dissolve/proto` on the snapshot of the bed generator, numbers of sections 3 to
5 above. "Builder": the builder of dissolve, not checked by me. Nothing of this has run in the rig of the
specification or on the second version of the generator.

### Section 4, new: "What the network draws of the node table" (in the place of "The thinnest drawn twigs")

**Decision.**

1. **The drawn table.** Once per eye, from the node table and the two calibre traits alone, a second table is
   made (`fields.BedFields`, before any field is laid; one second per eye): the drawn table. Everything the network
   knows of the trees it reads from that table. The node table is read and not changed; no row of it is moved.
2. **Kept segments** (role 0). A segment is kept when its `flow` is at least `keep_cut(r)` and its parent is kept
   (roots are kept); r is the distance of its node from the fovea. `keep_cut(r)` is the flow that the engine's law
   of calibre gives a lumen of `keep_um(r)` in an eye of average calibre, with `keep_um` = 15 um for r <= 0.8 mm,
   23.5 um for r >= 1.2 mm and linear between (`keep_um` = (15, 23.5), `keep_radii` = (0.8, 1.2) mm): 0.205 mm2 of
   tissue inside (the `twig_cut` of version 2), 0.485 mm2 outside (the anchor `twig` of
   `geometry.GEOMETRY_PARAMS`). The cut is on flow, as version 2's was, so that it means the same vessels in an
   eye of thin and of wide calibres (the prototype compares the lumen over the calibre traits with `keep_um`,
   which is the same thing: in the eyes I looked at a row has 23.5 um or more of it exactly from 0.485 mm2, and
   15 um exactly from 0.205 mm2). A kept segment keeps course, lumen, type and flow of the node table.
   - *Why 0.485 mm2 outside*: it is the thinnest twig that a fundus photograph shows, so it is the highest cut
     that leaves every fundus drawing of an eye as it is. Measured: all 25,628 to 26,149 such rows of an eye are
     in the drawn table bit for bit, every one inside a field is in the network over its whole length, and a
     drawing at 5.2 um per pixel differs in no pixel. A lower cut outside keeps the long straight rows of 15 to
     23.5 um, which are what pictures do not show (thin-twigs experiment and its verification; continuity
     experiment; here: 31.3 drawn pieces under 20 um cross the 1.2 mm circle in version 2 where a real picture
     shows 13.7 to 15.5 vessels that stand out in all).
   - *Why 0.205 mm2 inside 0.8 mm*: real pictures show 5.3 +- 2.3 and 10.1 +- 2.8 vessels that stand out on the
     circles of 0.6 and 0.8 mm (ROSE-1 training; OCTAGON 4.5 and 8.9); the node tables hold 3.7 and 9.8 rows of
     15 um and more there and 1.3 and 4.2 of 20 um and more (measured); with this cut the rendered networks show
     5.4 and 13.1 (AngioVue) and 4.3 and 13.2 (Triton). With only the rows of 0.485 mm2 and more drawn, the bright
     lines of the inner circles are too few (2 / 4 / 6 at 0.60 of the plateau on 0.6 / 0.8 / 1.0 mm against 5.6 /
     10.4 / 12.7; eye 6001, a probe). The cost: the rows kept inside are straight, and the 0.8 mm circle has 3.3
     spokes where real pictures have 1.7 (AngioVue; Triton 2.8 against 2.2). The two radii are the builder's, set
     on four eyes; not varied here.
3. **Stems** (role 1, "stem", in the place of "pathway vessel of the node table"). A segment below the cut whose
   parent is kept begins a stem at the node of its parent, with the flow F0 that the segment has in the node
   table.
   - It follows the course of the node table.
   - Along it the blood left falls by `stem_give` = 1.2 mm2 of tissue per mm, and is never more than the flow of
     the node table's row there.
   - Its lumen at a point is the eye's own law of lumen against flow at the blood left there (the lumens of the
     node table against their flows, per type, times the traits of the eye; below the thinnest row of the table,
     which carries the engine's `q_min` of 0.07 mm2 and has 8.6 um in an eye of average calibre, the cube root
     of the flow, down to the capillary lumen of the eye). It is never wider than the row of the node table it
     lies on, nor than the piece it hangs on. (Down to 0.07 mm2 this is the engine's `geometry.diameter_um`;
     below, the engine's power of 0.52 thins faster than the cube root. The prototype's form is the one that
     was measured; a stem's blood never falls below 0.035 mm2.)
   - At a fork of the node table the blood left, and the amount at which the stem is to end, are shared among
     the children as the node table shares its flow; each child goes on as a branch of the stem.
   - It ends where the blood left is `stem_tip_share` = 0.5 of its share of F0, inside a segment if need be, or
     at a tip of the node table; a branch shorter than 8 um is not drawn.
   Measured: 3,121 to 3,253 stems per eye; from foot to farthest tip 71 um in the median, nine in ten under 156
   to 159 um, the longest 202 um; 300 to 309 mm of stem per eye where 2,091 to 2,124 mm of rows are no longer
   drawn (my count, eyes 6001, 6002 and 6103); 4.8 to 7.6 arterial and 6.1 to 7.1 venous stems per mm2 of the
   ring of 0.5 to 1.4 mm where they leave a kept vessel (the same three eyes); lumens from 7 to 23 um; 1.1 mm/mm2
   of stem in a 3 mm field, a quarter of it at 18 um and more (six eyes). Source of 1.2 and 0.5: the builder's
   trials on one or two eyes (0.6 and 2.4 mm2 per mm; tip shares 0.2 and 0.7), not repeated here: start values.
4. **What is not drawn.** The rows of the node table beyond the end of a stem are no part of the network; their
   tissue is supplied through the beds. No row is replaced by a vessel that the node table does not have.
5. **Labels.** The label cut stays at `twig_cut` = 0.205 mm2 (15 um in an eye of average calibre). A kept
   segment, and a piece of a stem whose blood left is 0.205 mm2 or more, is an arteriole or venule in the labels
   of large vessels, crossings and bifurcations; the thinner part of a stem is a pathway vessel and is not. A
   stem below that cut differs from a kept segment as a pathway vessel did: it has no capillary-free zone, it is
   no arteriole or venule of the labels, and its tip is what the cells of the lattice take first (5.2).
6. **Held by tests** (section 8 of the specification): every segment of 0.485 mm2 and more of the node table
   that lies inside field and margin is in the network over its whole length with place, lumen and type, and no
   stem piece is of 23.5 um or more or wider than its row; no drawn piece crosses a drawn piece of its kind;
   two fields of an eye hold the same pieces (3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137, -0.291),
   3 mm in 6 mm, fresh processes, other hash seeds): all measured here at 0, the first on six eyes, the fields
   on eyes 6001, 6103 and 6101 (the width of a stem against its row at the scale of a fundus pixel only: a drawing of
   every drawn vessel of eye 6001 adds no pixel to the node table's).

**Why, in numbers** (six eyes; version 2 -> this rule; real beside): closed share at the cut that leaves 15
mm/mm2 of line 0.295 -> 0.196 (0.089 +- 0.035) on the AngioVue and 0.298 -> 0.219 (0.158 +- 0.045) on Triton;
share of the line in links 0.429 -> 0.332 (0.312) and 0.437 -> 0.335 (0.311); largest piece 0.170 -> 0.102 (0.110)
and 0.199 -> 0.106 (0.096); alignment between strands -0.17 -> +0.04 (+0.19) and -0.17 -> -0.06 (+0.09); spokes on
the circles of 1.0 and 1.2 mm 9.8 and 11.7 -> 6.2 and 7.7 (2.7 +- 1.9 and 4.0 +- 2.0); drawn length of the slab in
the ring 7.5 -> 3.5 mm/mm2.

**What the rule does not do, declared.**
- *The labels of large vessels.* 2.79 +- 0.12 mm/mm2 (version 2: 4.04; graders: 4.4 on ROSE-O for vessels drawn
  3 pixels or wider, 2.8 on OCTA-500) and 6.5 +- 3.2 artery-vein crossings (1 to 9; version 2: 20.0 +- 5.9;
  graders 17.2 +- 8.4). The sentence of version 2 "at 15 um three of the four numbers are met" goes: the rows of
  15 to 23.5 um that carry the crossings are the long straight vessels that pictures do not show, and no cut by
  calibre on these trees has both. The labels of a network are exact for its picture; what is short is the eye.
- *The bright end.* The line at half of white is 5.5 mm/mm2 where a real AngioVue picture has 7.6 +- 1.3 (Triton
  5.7 against 6.5), at the chain's start values; at an overlap constant of 0.24 it is 7.1 in eye 6001.
- *The trunks.* Spokes at about twice the real number on the outer circles, and 14.2 kept pieces of 20 um and
  more across the 1.2 mm circle where a real picture shows 13.7 to 15.5 vessels that stand out in all: the node
  table's, kept by any rule that keeps the fundus picture. On the 0.8 mm circle the surplus of spokes (3.3
  against 1.7) is the rule's own: the rows of 15 to 23.5 um that it keeps inside 1.2 mm.
- *The number of pathways* (E6): 6.1 and 6.0 per mm2 where 9 to 11.6 and 10 to 11 are published and 7 to 13
  tolerated: a stem stands for a small tree of twigs of the node table.

**Why not the two other things.**
- *Every row drawn, with a label cut (version 2)*: the numbers above, and the two experiments of 3 December.
- *Side branches of the network's own on a lattice (the design "branches")*: measured on the same six eyes. It
  takes as many spokes (5.2 and 6.9) and meets what the rule above misses in labels and anatomy (bifurcations 83,
  pathways 9.8 and 10.3 per mm2, crossings 10.5, pressure needed 5.9 mmHg above what the tree has). But the
  bright lines stay as linked as in version 2 (0.413; largest piece 0.226; alignment -0.21), the closed share
  falls by a quarter of its excess only (0.241), the kept vessels of the macula carry 1.4 times the blood of the
  node table with its lumens, the slab holds more capillary than version 2 in five eyes of six, and the ends of
  its branches keep 0.5 to 0.67 of a perfect lattice. It is the candidate to take up again if the fitted
  instrument draws vessels of 10 to 18 um as dim as the bed, or as the form a change of the growth engine would
  give the same anatomy without its costs.

### 1.3 (exchange format) and 6 (independence of the field)

- Role 1 is "stem". `tree_segment` of a stem piece names the segment of the node table on which it lies;
  `tree_node` of a stem node that is not a node of the node table is -1, and it carries the distance from the foot
  of its stem. The description carries `keep_um`, `keep_radii`, `stem_give`, `stem_tip_share` and the number of
  stems of the eye.
- 6.2: the drawn table is one more thing that is made per eye and read by every field. The prototype uses no
  random number for it.
- **A name that has to change**: the prototype's generator keys the kind of a pathway by the tissue site of its
  tip row, or by the row number modulo the number of sites where a row has no site; a stem that ends inside a
  segment has none. The key of a stem's tip is the segment of the node table on which the tip lies.

### 3.2 (step 3), 3.3 and 3.4

- 3.2, step 3, and 3.3: the rule of the sleeve is not changed. It reads the lumen of the nearest piece of a
  kept artery; "kept artery" now means a kept segment or the part of a stem whose blood left is 0.205 mm2 or
  more, and the thinner part of a stem has no sleeve, as a pathway vessel had none. (The prototype's generator
  treats a stem as a drawn vessel of its lumen in every one of its rules. The targets I1 to I4 were not
  measured in this study. In the prototype all places of the beds on arteries stand on pieces under 20 um, 73 %
  of them under 15 um.)
- 3.2, the length of the superficial bed: **the bed fills the room that the thin rows leave, and its length has
  to be set again with the drawn table.** With the generator's own parameters the slab of the ring holds 41.4
  and 30.1 mm/mm2 of capillary in eyes 6001 and 6103 where version 2 has 39.6 and 28.3; the prototype lowers
  the drive of the growth of the superficial bed from 1.30 to 1.04 and then holds 37.8 and 28.1 (37.4 and 27.3
  with that change alone; 31.9 +- 3.4 against 32.7 +- 3.8 over six eyes, lower in every one; in a seventh, eye
  6101, 30.1 against 28.4: one number set on one eye does not hold the length in every eye). The number is the
  round 3 generator's; the targets that hold it are A1 and B1, and the rule of the study that the slab holds no
  more capillary than before.
- 3.4, item 1: "Every kept segment and every stem of the drawn table is cut into pieces of at most 12 um on its
  straight line" (the prototype lays the nodes of a stem at most 25 um apart before that). Items 2 to 7 hold for
  stems as for any thin drawn vessel: at the top of the ganglion cell layer, arterioles in front of venules;
  **nothing dives** (drawn length of the ring below the superficial slab: 0.00 mm/mm2 in all 18 networks). Item 3:
  the crossings of an arterial and a venous piece are those of kept segments and stems: 10 +- 3 per 3 mm field
  where version 2 has 72 +- 10; pairs whose lumens overlap in depth: 0 in five eyes, 1 in eye 6104, in version 2
  and under this rule alike (the generator's).

### 5.1 (places) and 5.2 (pathways, ties)

- 5.1 keeps its lattice. What has to be measured again in the rig is the sentence of version 2's section 4 that
  "the twigs below the cut are what makes the wiring work: 58 to 66 % of the feeding cells end on the tip of
  one": it was counted with 8.4 twigs per mm2, and there are 5 to 8 stems. In the prototype (the bed generator's
  own wiring, not the lattice of 5.1) the beds hang on drawn arteries at 10.8 +- 1.4 places per mm2, 73 % of them
  on pieces under 15 um and none on a kept artery of 20 um or more, where version 2 has 36.3; on drawn veins
  14.4 +- 2.4 (32.9); no length of the beds is left without a pressure in any of six eyes; 4 to 8 tips of drawn
  vessels per 3 mm field find no vessel of a bed within the generator's reach (version 2: 0 to 8).
- 5.2, pathways: "(a) a stem with its branches; its name is the segment of the node table with which it begins;
  the tip of a pathway is the tip at the end of its main course". Kinds, `tip_reach`, `tie_reach` and the rule
  that a piece of a pathway vessel is preferred hold for stems as they held for pathway vessels. A tie on a kept
  vessel stays a pathway of its own.
- 5.2, entries: **a stem stands for a small tree of twigs of the node table (its foot carries up to 0.485 mm2
  where a pathway vessel of version 2 carried under 0.205), and the number of legs by which its blood enters
  the two deeper beds has to go with that blood.** That is a requirement; its numbers are open. With the
  generator's own entries the solve needs 35.4 and 18.0 mmHg more than the tree has in eyes 6001 and 6103
  (version 2: 17.9 and 6.4). The prototype's entries (one landing in the deep bed per 80 pL/s up to six, where
  the generator has one per 600 up to two; six, five and three short vessels at a hub, at a venule's begin and
  at a landing) bring that to 20.3 and 4.7 (six eyes: 17.5 +- 11.3 against 24.8 +- 15.8), and put 1,157 and 854
  arterial pieces of a field into loops among the short arterioles where the generator's own leave 290 and 297
  (version 2: 172 and 244). They also slow the capillaries near the fovea (F3: 1.12 and 0.82 mm/s where the
  generator's own entries give 1.55 and 1.16, inside the tolerance; version 2: 0.88 and 0.90). The lower drive
  of 3.2 changes none of this (37.2 and 18.5 mmHg, 278 and 302 pieces with it alone). F6 is out of tolerance
  with either (1.16 and 1.19; 1.04 and 1.16; version 2: 0.68 and 0.65). To be set on the refined generator,
  with F3, F6, F7 and the pieces in no tree as what is watched.

### 5.4 (flow), touched

- The stems are part of the solve; the roots (rule 5) are the feet of the stems on kept vessels and the places
  that remain on kept vessels (together 5.1 arterial roots per mm2 of what is saved in the prototype, where
  version 2 has 34.7); the pressure of the trees is read there, with the node table's flows, which the kept
  segments still carry.
- A capillary of the targets F3 to F6 is a piece of a capillary role (1.3 and 7), not "a vessel under 10 um that is no
  segment of the node table": the judge's solve of round 2 counts the thin ends of stems as capillaries and reads
  1.74 for the unevenness of the superficial bed where the capillaries have 1.35 (section 2.3 above).

### 7, the targets G and H (and the rows of E and F that the rule moves)

| # | Quantity | Target | Tolerance | Stands (six eyes, prototype) |
|---|---|---|---|---|
| G1 | 3 mm at the fovea: artery-vein crossings among labelled vessels (kept segments and pieces of stems of 0.205 mm2 and more) | 17.2 +- 8.4 marked (ROSE-O) | 10 to 28 | **declared miss**: 6.5 +- 3.2 (1 to 9); version 2 on the same eyes: 20.0 +- 5.9 |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same | 10 to 28 | declared miss with G1: not counted apart here; between 6.5 (labelled) and 10 +- 3 (any drawn artery with any drawn vein) |
| G3 | Labelled arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA (neither is a count on a circle) | reported | 9.5 +- 2.1 and 9.2 +- 1.9 (version 2: 14.8 and 13.3; its declared miss of 14 pairs is gone) |
| G4 | Pairs of a drawn artery and a drawn vein whose lumens overlap in space | 0 | 0 | 0 in five eyes, 1 in one (as in version 2: the generator's) |
| G5 (new) | Segments of the node table of 0.485 mm2 and more inside field and margin that are not in the network over their whole length with place, lumen and type; pieces of stems of 23.5 um and more | 0; 0 | 0; 0 | 0 of 736 to 941 per 3 mm field, 0 of 3,013 in a 6 mm field; 0 |
| G6 (new) | Pairs of drawn pieces of one kind that cross | 0 | 0 | 0 |
| G7 (new) | Labelled length in the field | 4.4 mm/mm2 (ROSE-O, drawn 3 px or wider); 2.8 (OCTA-500) | reported | 2.79 +- 0.12: OCTA-500's; a declared miss against ROSE-O |
| G8 (new) | Drawn pieces of the superficial slab across the 1.2 mm circle: of 20 um and more; under 20 um | real pictures show 13.7 to 15.5 vessels that stand out in all, 9.6 of them 26 um or wider | reported | 14.2 +- 1.3 and 7.6 (version 2: 16.2 and 31.3) |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining (unchanged) | 9 to 11.6; 10 to 11 | 7 to 13 | **expected miss**: not measured by the judge's definition here. By the harness's count (thin drawn vessels where they leave a labelled one, ring of 0.5 to 1.4 mm) 6.1 +- 0.9 and 6.0 +- 1.0 where version 2 has 8.3 and 8.7 on the same eyes; stems at their feet: 4.8 to 7.6 and 6.1 to 7.1 (three eyes) |
| J1 | Two fields of one eye (unchanged) | 0; 0; at most 0.1 % | as stated | pieces and lumens: 0 and 0 in field and margin, eyes 6001, 6103 and 6101, three or four fields each; flow not compared. With half the halo 65 and 108 pieces of the margin differ (the generator alone: 28 and 30) |
| F3 | Flow per capillary within 0.75 mm of the fovea; speed of red cells there (unchanged; capillaries by role) | 19.9 pL/s; 1.18 to 1.49 mm/s | +- 25 %; 1.0 to 1.6 | 19.5 +- 3.7 pL/s and 1.02 +- 0.21 mm/s with the prototype's entries, two eyes of six inside in the speed (version 2: 15.8 and 0.86, one eye); with the generator's own entries 1.55 and 1.16 in two eyes |
| F4, F5 | unchanged | at most 0.90, 0.90, 0.95; at most 6 % | | not moved by the rule and met by neither: 1.35 / 1.20 / 1.20 and 11.9 / 11.4 / 10.6 % (version 2 here: 1.33 / 1.16 / 1.09 and 12.7 / 10.8 / 9.8 %) |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 | +- 0.15 | **out**: 1.14 +- 0.14 with the prototype's entries, 1.04 and 1.16 in two eyes with the generator's own (version 2 here: 0.64): open with 5.2 |
| F7 | Pressure from the arterial roots to the venous roots, flow-weighted; share of arterial roots whose tree pressure lies below the solved one (unchanged) | order of 5 to 15 mmHg | reported, with the highest node pressure | 40.0 +- 8.6 mmHg (version 2: 40.9 +- 12.2); 0.79 of the roots (0.61). The solve needs 66.4 mmHg at the arterial roots where the tree has 48.9: 17.5 +- 11.3 more (version 2: 24.8 +- 15.8); the highest root 163 (476) |
| F8 | Ties on veins that give blood to the beds | 0 | at most 1 % | 0.5 % (version 2: 4.2 %) |
| H1 | Capillary length inside the lumen of a kept segment or a stem | 0 | 0 | not measured in this study |
| H2 | Length of kept segments and stems whose wall is below z_inl_opl | 0 | 0 | not measured in this study |
| H3 to H5 | unchanged | | | the generator's; not measured here |
| H6 (new) | Tips of stems in the field with no vessel of a bed within reach (E1 for the tips of the drawn table) | 0 | 0 | 4 to 8 per 3 mm field (version 2: 0 to 8): the generator's reach |

Beside the targets of the graph, the validation of the instrument should carry the picture rows that a change
of this section is held to, each by itself and by one code for real and rendered pictures: the closed share, the
links and the largest piece at equal length of line, the alignment between strands, and the spokes and straight
radial lines on the circles of 1.0 and 1.2 mm (real values in the harness's `real_reference.json`).

## 12. What is still needed

1. **The same table on the refined generator** (second version, with a nerve fibre bed by the specification's rule
   3.6): eight eyes, two acquisitions each, both devices; with the rule test of section 4 here, the smaller halo
   among it. In eye 6001 the snapshot's nerve fibre bed is about half of what is left of the closed share over
   the real value.
2. **The length of the superficial bed beside the drawn table** (3.2) by a rule that holds it in every eye, and
   **the entries of a stem to the deeper beds** (5.2) with F3, F6, F7 and the loops among the short arterioles
   as what is watched; and the flow rows with a capillary defined by role. Why the deep bed runs as fast as the
   two above it once the thin rows are gone is not known.
3. **The start values of the rule** (the radii 0.8 and 1.2 mm, 1.2 mm2 per mm, tip share 0.5) on more than four
   eyes; the blunt end of a stem; the name of a stem's tip.
4. **The instrument** (E23): the brightness and the apparent width of the bed and of lumens of 10 to 30 um
   (section 6.4). The verdict rests on rows that did not move with the overlap constant; the bright end and the
   count of vessels that stand out do move, and branches' case stands or falls with how a lumen of 10 to 18 um
   is drawn.
5. **The growth engine**: fewer, more crooked trunks with a few long side branches of 15 to 25 um that run across
   are what the labels, the bright end and the spokes still ask for; no rule of the network gives them. What that
   would gain and cost is the engine study's to say; this judgement only shows what a network-level rule leaves.
6. **A look by people**: every judgement by eye here is an AI model's, on one eye and one device.

## 13. Limits of this judgement

- Six eyes; one acquisition per eye and device except eye 6001 (two); one field (3 mm at the fovea) except for
  the rule tests. The SD between eyes is in every cell; "nearest" uses twice the standard error of the paired
  difference over six eyes.
- The probes (without the nerve fibre bed, without the designs' own pieces, with only the rows of 23.5 um and
  more) and the other overlap constants are of eye 6001 on the AngioVue alone. A probe is no network.
- The instrument is the chain at its start values; Triton's coefficient of variation of a look is not fitted, so
  a Triton row other than the alignment is weak evidence about a network (the harness's own limit).
- The flow rows are one reading of the specification's boundary conditions (the round 2 judge's case A).
- The label rows are a cut of calibre beside what graders marked: not one code for both sides.
- I measured the designs as delivered. No variant of either was built, except dissolve without its parameters
  of the beds, and with the lower drive of the superficial bed alone, on two eyes.
- Eye 6101 was built for the network part and the rule test only.
- Published numbers are as the harness and the specification cite them; I read no paper.

## 14. Files

```
judge_answer.md                 this document
log.md                          the running log
code/                           build_any.py (a field by a prototype's make; halo, flow, hash seed), compare_fields.py,
                                own_rows.py and own_checks.py (three rows of the harness by my own code), own_extra.py
                                (crossings within a kind, stems), fundus.py, lattice.py, reach_branches.py,
                                instrument.py and counterfactual.py (section 6), probe_own.py, sheet.py, look_big.py,
                                summary.py and tables_extra.py (the tables), peek.py, assemble_answer.py
harness/                        the harness's code with two changes (section 2.4); tests_orig/ its tests
protos/                         spec (the snapshot), dissolve, branches: the prototypes as built here
out/                            <design>_<seed>.json and .md (18 networks; eye 6001 also as probes and at other overlap
                                constants; *_6103__two; *_6101; dissolveplain_*, dissolvedrive_*), summary.md and
                                summary.json, tables_extra.md, own_checks.json, own_checks_plain.json, own_checks_drive.json,
                                own_extra.json, fundus.json, rules_6001.json, rules_6103.json, rules_6101.json,
                                lattice.json, instrument_synth.json, widths_real.json, widths_rendered*.json,
                                counterfactual.json, flow/ (the solves), pictures/ (first acquisitions)
sheets/                         look_eye6001_triton_both.png (and _triton, _triton_middle, look_big_*),
                                fundus_scale_eye6001.png
networks/                       eye 6001: the three networks (the others were deleted when measured; work/queue/020 and
                                040 build them again, byte for byte)
work/                           runner.sh, queue/ (every job and its log), synth/ (the straight lumens), answer/
```

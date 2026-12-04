## 1. The question

Near the macula the trees of the growth engine are a sunburst: many straight vessels of middle width aimed at the fovea. A study of the engine built a closing stage that thins it (S); its check found what S costs (a wide vessel at the rim of the avascular zone in about a third of the eyes, photographed vessels that vanish, thin vessels turned round the fovea); a bounded form was built and checked twice (B\*: the bound with a slack of 0.3), and no look at any scale found a changed eye nearer a real macula than the unchanged one. The engine of the package is the one a blind panel judged at fundus scale, and a change of it needs that judgement again. The simulated pictures are meant to PRE-TRAIN networks, so the question of this experiment is one of use:

**Do networks that are trained on eyes with the three kinds of trees, with no real label, differ on real labels?**

- **U**: the engine as it is (`octa/macula/bounded/build/variants/U.json`).
- **S**: the studied closing stage (`variants/S.json`).
- **B\***: the bounded stage with a slack of 0.3 (`variants/Bs.json`), stopped at 40 rounds exactly as the file has it. Under the slack the eye depends on the round at which the stage is stopped (the second check of the bounded stage: it does not come to rest in 120 rounds), so B\* is this stopping point and no other.

Both checks of the bounded stage were in when the sets were built (coordinator's note of 03:55): the variants are what their files say; no fault of the rule or of the patch was found. So no number below carries a caveat of that kind; the one caveat on B\* is its stopping point.

## 2. What was built

### 2.1 The pipeline is the recipe of the four copied sets, shown byte for byte

For each of the four tests the set that the few-label test starts from was taken as the recipe (`octa/grader/sets/`): `g1lumen_units_inner` (OCTA-500 3 mm), `g1_units_svc` (Giarratano), `g1s_units_svc` (ROSE-1 superficial), `g1_units_dvc` (ROSE-1 deep). Nothing of a recipe was written a second time: the functions of the stages that made the copied sets are imported from where they lie, unchanged, and called in their order; my scripts set folders and loop over one eye (`code/tt_eyes.py`, `tt_network.py`, `tt_render.py`).

| step | whose code, unchanged | what it does here |
|---|---|---|
| eye | the bounded stage's `grow.developed` and `grow.closed` (the patched copy of the engine, `octa/macula/bounded/build/src`) | an eye is developed ONCE and closed three times, under `U.json`, `S.json`, `Bs.json` |
| capillary bed | round 2's `build_network.main()` with the design "units" of round 1 (`octa/design/units/proto`, `assemble.make(seed, (0, 0), 3.0, 0.6, prefix)`) | the 3 x 3 mm network at the fovea on the trees of each root |
| pictures | round 2's `render_sets.render_eye` with its renderer in the version of the copied sets (`octa/round3/render_v1/octa_render.py`), device `angiovue_3mm`, form "all" | superficial slab, deep slab, slab of both; four acquisitions per eye (three of eye 6522, five of eye 6524), noise seed 10 x seed + acquisition, even seeds mirrored |
| label, OCTA-500 | round 2's `large2_rule.label_of` with round 2's rule file | large vessels CUT BY LUMEN from the truth: arteries and veins of both slabs from 18.2 um, strokes by round 2's width model less 0.51 px; one label per eye |
| labels, the other three | the grader stage's `make_sets.label_one` with its `out/rules.json` | `all`, `thick`, `thin` from each picture by the fitted rule (`g1_units_svc`) and by the stricter variant `s` (`g1s_units_svc`); the deep `thin` by the fitted rule (`g1_units_dvc`); then the one use of the truth |

Three things had to be found out or decided, and each is a difference from what the task's text says:

1. **The bed generator of the copied sets is not the engine study's `bed_proto`** (the round 3 pattern) but the design "units" of round 1. So the sets are built with "units". It runs on changed trees because it reads growth state and node table of an eye from a cache folder (its `grow.py` is the same file as the study's) and takes its units from the terminals of that table; the cache holds the eye closed under the variant, and `tt_network.py` refuses to run without it (the prototype would otherwise grow the default eye itself and the root would silently be U).
2. **The renderer at the path the task names is not the file the copied sets were made with.** Every `meta.json` of round 2's sets names SHA-256 07332c43... (the file "as it stood at 12:09" on 3 December); `octa/round2/judging/render/octa_render.py` is now a second version (475243b0..., written 21:24 on 3 December). The first version is kept unchanged at `octa/round3/render_v1/`. The sets are rendered by the file of the copied sets BY CHECKSUM; `tt_render.py` refuses another file. Whether the second version would give the same pictures in the form "all" I did not try.
3. **The lumen label is given the weights of the form "loss"**, as the copied set's label was (a capillary of 18.2 um and more counts if that form shows it), although only the form "all" is rendered here: the scene carries both.

**Identity with the copied sets** (`work/identity_with_the_copied_sets.json`). Two eyes of the copied sets, 6301 (odd seed) and 6302 (even seed, stored mirrored), were grown again by the patched copy at its defaults and taken through this pipeline. The checksum of what the renderer reads of each network equals round 2's record, the seven files of the bed prototype have the recorded checksums, and every file is the stored file of the copied sets BYTE FOR BYTE: the pictures of the three slabs and round 2's own labels (72 files) and the four copied sets' pictures and labels (96 files). These two eyes are in no set.

### 2.2 The eyes

Seeds **6501 to 6524**: 24 eyes, the same for U, S and B\*, four pictures each (96 pictures per set, as the copied sets). No rule of a stage was shaped on them: I searched the scratchpad for every four-digit eye seed in logs, code and file names; 6001 to 6032, 6101 to 6104, 6201, 6202, 6301 to 6324, 6401 to 6424, 6701, 6702, 3001 to 3006 and 2001 to 2014 are in use, 65xx nowhere. Not 6001 to 6008 (S's numbers and the slack of B\* were chosen on them) and not 6301 to 6324 either (the lumen cut of 18.2 um and the width model of the large-vessel label were calibrated on the stored pictures of those eyes).

**The U eyes are the pinned engine's** (`work/digests/pin_against_U.json`): whole runs of the pinned engine (124 parameters) of eyes 6501, 6508, 6516 and 6524 in fresh processes: every leaf of the pinned growth state (530 to 540 arrays and numbers) and all 49 of the node table are equal in the U eye of this experiment; the three leaves that differ are lists of keys, which are longer in the patched copy.

**How long an eye takes**: 6.0 s of processor time for its development, 13.3 s with the three closings, their node tables and digests; then per root 2.6 to 3.9 s for the network and 40 to 65 s for the scene, twelve pictures and all labels (peak memory 0.67 GB). 145 to 213 s an eye for the three roots at a load of 3 to 5.6; the 72 eye-and-root builds took 67 minutes, one process at a time.

What the three kinds of trees are in these 24 eyes (the node tables, before any capillary):

{{TREES}}

### 2.3 The twelve sets

{{SETS}}

"Passes the harness's checks": the harness's own functions in the order of its command without PyTorch (`code/tt_harness_check.py`, a copy of the grader stage's `harness_check.py` with four marked lines changed: where the octa folder is found, no `OCTA_EVAL_ROOT`, the key of a set includes its root, where the result is written) AND the harness's real command `evaluate_simulated.py --check-only` (`logs/harness_check_full.log`), both with no warning of slab, device or pixel size for the test the set is meant for. The grader stage's own `check_sets.main()`, unchanged, on the four sets of each root: 0 faults in 12 sets (every picture is its source file byte for byte; every label holds 0 and 255 and has its picture's size; every label fits its own picture better than the mirrored one in 96 of 96 pictures; no marked pixel of `all` and no marked line pixel off the truth).

What the labels hold, beside the copied sets:

{{LABELS}}

The sets are fixed by fingerprint (the harness's `simset.fingerprint`) in the plan block of the addendum; a training refuses a set with another fingerprint, and the planted test showed that it does.

### 2.4 Do the three sets of a test differ by the trees and by nothing else?

**By what goes in: yes** (`code/tt_check_sets.py same`, `work/same_but_for_trees.json`):

{{SAME}}

The bed generator makes every random generator from the seed of the eye, the renderer from the noise seed, and the label rules draw nothing (read in their code).

**The pipeline is deterministic**: the WHOLE U set was built a second time (root `U2`) and compared with the first, file by file: BUILT_TWICE_SENTENCE (`work/built_twice.json`).

**By what comes out: not only where the trees changed**, and this is a finding of its own (`work/far_find_6501.json`, `work/far_compare_6501.json`). The task proposed to show that the capillary bed is the same where the trees are the same, in a field far from the fovea. It is not:

- The stages act within 2.4 mm of the fovea, but the node tables of S and of B\* are NOWHERE U's table to the last bit. At ten centres 7.5 to 8 mm from the fovea the three tables hold the same segments one for one, and most of them have moved in their last digits (the geometry draws every vessel with regard to others). Nearest to U is the field 8 mm temporal of the fovea: the largest move of a segment end is 0.11 nm under S and 0.002 nm under B\*, lumen and flow of every segment equal.
- In that field of eye 6501 the bed generator "units" builds 68,561 pieces on U's table, 68,603 on S's and 68,551 on B\*'s. Of U's pieces 93.8 % (S) and 95.6 % (B\*) have a piece of the other network within 1 um; 4,260 and 3,050 have none (44 and 31 of 702 mm of vessel), and of the paired pieces 10,546 and 8,246 differ in lumen by more than 1 %.
- So the bed generator of the copied sets is NOT LOCAL: a change of the trees near the fovea changes about a twentieth of the pieces and a sixth of the lumens of a field 8 mm away. Likely ways, read in its code and not traced: one flow factor per eye from the sum over all terminals, the kind of a pathway drawn by the row number of a terminal that has no tissue site, venules asked "in the order of the node table".

What this means for every number below: a difference between two sets of a test is a difference of **the engine variant through this pipeline**: the trees, and everything the bed generator makes of them, also away from where they changed. It cannot be put on the vessels of middle width near the fovea alone. For the question of use that is the right comparison (it is what a change of the engine would do to the training pictures); for the anatomy it is not a clean one.

## 3. The look before the trainings

Sheets: `sheets/<test>.png` (eight eyes, 6501 to 6508: the same eye under U, S and B\*, picture and label), and under `sheets/looking/` the same four eyes at a time and the middle 1.5 mm twice enlarged. Simulated pictures only. I looked at seven of the sixteen files of `sheets/looking/` (both halves of OCTA-500, the first half of ROSE-1 superficial, of ROSE-1 deep and of Giarratano, the middle of the second half of Giarratano). **I am an AI vision model; nobody else has looked.** What I saw, written down before any training:

1. The three kinds of trees give visibly different pictures and labels of the same eye. The capillary bed between the vessels has the same texture in all three, and the avascular zone the same place and about the same size.
2. **U**: the large-vessel label is the sunburst as described: in every one of the eight eyes a ring of short, nearly straight vessels aimed at the fovea that end short of the zone, with dashes and specks where a vessel's lumen crosses the cut of 18.2 um along its course.
3. **S**: fewer and longer large vessels that gather into trunks and curve; the macula looks emptier of large vessels; in several eyes (6502, 6506, 6507) a wide vessel runs along or at the rim of the avascular zone, which U does not have, and the label is wider-stroked there. This is the cost its check described.
4. **B\***: close to U in kind (the spokes are still there), with some vessels gathered or moved; I could not place it nearer to S or to U in every eye.
5. Superficial sets: thick and thin labels follow the pictures in all three roots; nothing looks misregistered, mirrored eyes included. The `all` label (grey of 64 or more) is dense everywhere and alike in kind in the three roots.
6. Deep sets: the picture is a capillary mesh; of the trees it shows only dark tracks where the renderer's removal of projections takes a wide superficial vessel out (clear under S: 6502, 6504). The label is a ring of lines about the zone in all three; under S the ring of 6502 has a gap where the wide vessel passes.

Expectation written into the log at 04:30, before any training: if a difference shows anywhere it should be on OCTA-500, where the label is cut from the trees; the deep test should show nothing but its own scatter.

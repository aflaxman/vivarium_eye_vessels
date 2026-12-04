"""Writes addendum.md ONCE: the rules of the experiment with the plan block, from the sets as they lie on disk.

    EVAL_PY -I -B code/tt_make_addendum.py            refuses to write when addendum.md exists

The sentences are in this file; the numbers in them (fingerprints of the twelve sets, their label statistics, the rows
of the existing sets that were known before, the chances of the rule, the identifiers of the scored images) are read
from the files named beside them. No PyTorch.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402
import tt_plan  # noqa: E402

sys.path.insert(0, str(tt_plan.FEW_DEV_CODE))
import fd_guards as guards  # noqa: E402  (no PyTorch; puts the harness on the path)

import datasets  # noqa: E402
import simset  # noqa: E402

REFERENCE = {"octa500_3m": ("g1lumen_units_inner", [0, 1]), "giarratano": ("g1_units_svc", [0, 1]), "rose1_svc": ("g1s_units_svc", [0]), "rose1_dvc": ("g1_units_dvc", [0, 1])}
FLOORS = {"octa500_3m": 0.010, "giarratano": 0.010, "rose1_svc": 0.010, "rose1_dvc": 0.066}
EXTRA = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]
NAME = {"U": "U", "S": "S", "Bs": "B\\*"}
TEST_NAME = {"octa500_3m": "OCTA-500 3 mm", "giarratano": "Giarratano", "rose1_svc": "ROSE-1 superficial", "rose1_dvc": "ROSE-1 deep"}


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main() -> int:
    if tp.ADDENDUM.exists():
        print(f"{tp.ADDENDUM} exists: the rules are fixed once. Nothing written.")
        return 2
    now = time.strftime("%d %B %Y, %H:%M UTC", time.gmtime())
    tests = list(tp.TESTS)
    info = {t: datasets.INFO[t] for t in tests}
    fingerprints, counts = {}, {}
    for root in tp.ROOTS:
        fingerprints[root] = {}
        for test in tests:
            name = tp.SET_OF_TEST[test]
            folder = tp.SETS / root / name
            got = simset.check(folder, [info[test].policy])
            _, warnings = simset.load(folder, info[test], "val", limit=1)
            assert len(got["ids"]) == 96 and got["ids"] == sorted(tp.all_samples()) and not warnings, (root, name, len(got["ids"]), warnings)
            assert got["meta"]["name"] == tp.tag(root, name)
            fingerprints[root][name] = simset.fingerprint(folder, info[test].policy)
            counts[(root, name)] = len(got["ids"])
    stats = json.loads((tp.WORK / "set_statistics.json").read_text())
    chance = json.loads((tt_plan.TESTS_OUT / "rule_chance.json").read_text())
    reference = {}
    for test, (tag, seeds) in REFERENCE.items():
        val = set(guards.sids(test, "val"))
        scores, thresholds, dev = [], [], []
        for seed in seeds:
            rec = json.loads((tp.EVAL / "runs_dev" / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
            key = rec["primary"]
            rows = [r[key] for r in rec["per_image"] if r["sid"] in val]
            assert len(rows) == len(val)
            scores.append(sum(rows) / len(rows))
            thresholds.append(rec["threshold"])
            dev.append(rec["summary"][key]["mean"])
        reference[test] = {"tag": tag, "seeds": seeds, "validation_scores_reading_1": [round(s, 6) for s in scores], "thresholds": thresholds, "development_part_scores": [round(s, 6) for s in dev]}
    variant_sha = {root: sha(tp.BOUNDED / "variants" / f"{tp.VARIANT_OF[root]}.json") for root in tp.ROOTS}
    plan = {
        "tests": tests, "roots": list(tp.ROOTS), "set_of_test": dict(tp.SET_OF_TEST), "policy": {t: info[t].policy for t in tests}, "seeds": [0, 1, 2], "net": "unet",
        "steps": 2000, "batch": 4, "lr": 0.002, "threads": 1, "window_px": {t: info[t].crop for t in tests}, "primary": {t: ("dice" if info[t].label_kind == "mask" else "cl_f1") for t in tests},
        "scored_ids": {t: guards.sids(t, "val") for t in tests}, "threshold_ids": {t: guards.sids(t, "train") for t in tests}, "extra_thresholds": EXTRA,
        "eyes": list(tp.SEEDS), "pictures_per_set": 96, "fingerprints": fingerprints, "variant_files_sha256": variant_sha, "renderer_sha256": tp.RENDER_SHA256,
        "floors": FLOORS, "pairs": [["S", "U"], ["Bs", "U"]], "sets_dir": "sets", "keep_weights": True, "near_reference_floors": 2.0, "reference": reference,
        "chance_of_a_pair_no_floor": round(chance["a_pair_passes_by_chance_no_floor"], 3),
    }

    def stat(set_name: str, root: str, key: str, digits: int = 3) -> str:
        v = stats[set_name][root].get(key)
        return "-" if v is None else f"{v['mean']:.{digits}f}"

    copied = "copied set (eyes 6301 to 6324)"
    label_rows = [
        ("`g1lumen_units_inner`", "large: marked fraction", "g1lumen_units_inner", "large.fraction", 4),
        ("`g1lumen_units_inner`", "large: skeleton, mm/mm2", "g1lumen_units_inner", "large.skeleton_mm_per_mm2", 2),
        ("`g1lumen_units_inner`", "large: stroke, px", "g1lumen_units_inner", "large.width_px", 2),
        ("`g1_units_svc`", "all: marked fraction", "g1_units_svc", "all.fraction", 3),
        ("`g1s_units_svc`", "thick: marked fraction", "g1s_units_svc", "thick.fraction", 3),
        ("`g1s_units_svc`", "thin: lines, mm/mm2", "g1s_units_svc", "thin.length_mm_per_mm2", 2),
        ("`g1s_units_svc`", "thick or thin: marked fraction", "g1s_units_svc", "thick_or_thin_fraction", 3),
        ("`g1_units_dvc`", "thin: lines, mm/mm2", "g1_units_dvc", "thin.length_mm_per_mm2", 2),
        ("`g1_units_dvc`", "thin grown by a pixel: marked fraction", "g1_units_dvc", "thin.grown_fraction", 3),
    ]
    label_table = "\n".join(f"| {a} | {b} | " + " | ".join(stat(s, r, k, d) for r in tp.ROOTS) + f" | {stat(s, copied, k, d) if copied in stats[s] else '-'} |" for a, b, s, k, d in label_rows)
    ref_table = "\n".join(
        f"| {TEST_NAME[t]} | `{r['tag']}` | " + " / ".join(f"{s:.4f}" for s in r["validation_scores_reading_1"]) + " | " + " / ".join(f"{x:g}" for x in r["thresholds"]) + " | "
        + " / ".join(f"{s:.4f}" for s in r["development_part_scores"]) + " |" for t, r in reference.items())
    spread = {t: (abs(r["validation_scores_reading_1"][0] - r["validation_scores_reading_1"][1]) if len(r["seeds"]) == 2 else None) for t, r in reference.items()}
    fp_table = "\n".join(f"| {TEST_NAME[t]} | `{tp.SET_OF_TEST[t]}` | " + " | ".join(f"`{fingerprints[r][tp.SET_OF_TEST[t]][:12]}`" for r in tp.ROOTS) + " |" for t in tests)
    cf = chance["a_pair_passes_by_chance_with_a_floor_of"]
    tr = chance["a_true_difference_is_read"]
    text = f"""# Addendum to the protocol: does the sunburst of the macula matter for pre-training?

Fixed on {now}, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stands `octa/eval/protocol.md` (sections 1 to 4, 6, 9, 11); where the two differ it is said here. After the model of `octa/eval/few_dev/addendum.md`. Code: `octa/macula/transfer_by_trees/build/code/` (`tt_*.py`); it imports the harness in `octa/eval/code/` and the guards of the few-label test in `octa/eval/few_dev/code/` and changes no file of either. Records: `build/runs/`. Tables: `build/tables.md`. Log: `build/log.md`.

## 1. What is asked, and what this experiment is

Near the macula the trees of the growth engine are a sunburst: many straight vessels of middle width aimed at the fovea. A study of the engine built a closing stage that thins it (S), its check found what S costs, a bounded form was built and judged (B\\*: the bound with a slack of 0.3), and no look at any scale found a changed eye nearer a real macula than the unchanged one. The decision taken on the two checks of the bounded stage is that nothing of the stages goes into the engine now. The engine of the package is the one a blind panel judged at fundus scale; a change of it changes every eye and needs that judgement again.

So the question here is one of USE: the simulated pictures are to pre-train networks. If networks trained on eyes with the three kinds of trees do not differ on real labels, the engine stays as it is and the sunburst is written down as a known difference. This experiment is one pre-training run on each kind: for each of four tests, three training sets that differ in the trees of the eyes and in nothing else, the harness's network trained on each with no real label, scored on the real VALIDATION parts.

- **U**: the engine as it is (the patched copy `octa/macula/bounded/build/src` with its option off, which its two checks found to be the pinned engine to the last bit; `variants/U.json`).
- **S**: the studied closing stage (`variants/S.json`).
- **B\\***: the bounded stage with a slack of 0.3 (`variants/Bs.json`), with `refine_rounds` 40 exactly as the file has it. Under the slack the eye depends on the round at which the stage is stopped (it does not come to rest in 120 rounds; `bounded/verify_counts`), so B\\* means this stopping point and no other.

The TEST parts (Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500) are not opened, read, listed or scored by anything here.

## 2. What is built, trained and scored

### 2.1 Tests, scored images, score

| test (name in the code) | label of the graders | images scored: the validation part, all of it and nothing else | score of a training |
|---|---|---|---|
| OCTA-500 3 mm (`octa500_3m`) | large vessels, as strokes | 10: eyes 10441 to 10450 | Dice, mean over the 10 images |
| Giarratano (`giarratano`) | every visible vessel, as pixels | 9: regions 22 to 30 | Dice, mean over the 9 images |
| ROSE-1 superficial (`rose1_svc`) | thick vessels as pixels and thin ones as lines one pixel wide (`gt`) | 5: train_26 to train_30 | Dice, mean over the 5 images |
| ROSE-1 deep (`rose1_dvc`) | hand-drawn centre lines around the avascular zone, grown by one pixel for training | 5: train_26 to train_30 | cl-F1 within 3 px (the harness's `cl_f1`), mean over the 5 images |

The score is the harness's primary score of the test (the one its threshold is chosen by). Nothing is read by rule from any other score. The validation parts of ROSE-1 and of Giarratano are NOT clean for this project's pictures: the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder and the stroke of an `all` label on Giarratano's regions 1 to 30 (`octa/round2/judging/transfer/verify.md`; passed on unverified). They are clean for THIS comparison, because the three sets of a test share one renderer and one label rule. This sentence stands beside every number of these two sets.

### 2.2 The sets

Per test the recipe of the set that the few-label test starts from, made on the three kinds of trees: the same bed generator, renderer, device, form, label rule, number of pictures per eye and file layout as that set.

| test | set whose recipe is copied (`octa/grader/sets/`) | pictures | label |
|---|---|---|---|
| OCTA-500 3 mm | `g1lumen_units_inner` | slab of both complexes | `large`: the large vessels CUT BY LUMEN from the truth (arteries and veins of both slabs from 18.2 um, drawn by round 2's width model less the graders' margin): round 2's `large2_rule.label_of` with round 2's rule file. The trees decide this label, which is the point |
| Giarratano | `g1_units_svc` | superficial slab | `all`: the grader stage's fitted rule of the picture (grey of 64 or more), then its one use of the truth |
| ROSE-1 superficial | `g1s_units_svc` | superficial slab (the same pictures as the set above) | `thick` and `thin`: the grader stage's stricter variant `s` |
| ROSE-1 deep | `g1_units_dvc` | deep slab | `thin`: the grader stage's fitted deep rule |

- **Bed generator**: the capillary design "units" of round 1 (`octa/design/units/proto`, `assemble.make(seed, (0, 0), 3.0, 0.6, prefix)`, default parameters), through round 2's own `build_network.main()`. This is NOT the engine study's `bed_proto` (the round 3 pattern): the copied sets were made with "units", so these are too. It runs on changed trees because it reads growth state and node table of an eye from a cache folder and takes its units from the terminals of that table; the cache holds the eye closed under the variant, and the run refuses to go on without it.
- **Renderer**: round 2's renderer in the version the copied sets were made with, BY CHECKSUM (`octa/round3/render_v1/octa_render.py`, SHA-256 `{tp.RENDER_SHA256}`, the checksum in every `meta.json` of round 2's sets). The file at `octa/round2/judging/render/octa_render.py` was replaced by a second version on 3 December at 21:24 and is not used. Device `angiovue_3mm` (304 px at 9.87 um), form "all" (every capillary at full signal), through round 2's own `render_sets.render_eye`.
- **Eyes**: seeds {tp.SEEDS[0]} to {tp.SEEDS[-1]}, 24 eyes that no stage has used and no rule of a stage was shaped on (not 6001 to 6008, on which S's numbers and the slack of B\\* were chosen; not 6301 to 6324, on whose pictures the lumen cut and the width model of the large-vessel label were calibrated). The same 24 eyes for U, S and B\\*: an eye is developed once and closed three times (the bounded stage's `grow.developed` and `grow.closed`).
- **Pictures**: 96 per set: four acquisitions per eye, three of eye {tp.SEEDS[21]} and five of eye {tp.SEEDS[23]} (round 2's rule, so that the last nine sorted names, which the harness takes for the threshold, are the last two eyes, whole); noise seed 10 x seed + acquisition, the same in the three roots; eyes with an even seed mirrored.
- **Shown before this text was fixed** (`build/log.md`; `work/identity_with_the_copied_sets.json`): two eyes of the copied sets (6301, 6302) grown again by the patched copy at its defaults and taken through this pipeline give the stored files of the copied sets byte for byte, pictures and every label (168 files), and the network's checksum of round 2's record. Whether the three sets of a test differ by the trees alone is section 2.8.

The twelve sets are fixed by their fingerprints (the harness's `simset.fingerprint`: the name and the bytes of every picture and of every label file a training reads); the plan block holds them in full, and a training refuses a set with another fingerprint.

| test | recipe | U | S | B\\* |
|---|---|---|---|---|
{fp_table}

What the labels hold (means over the 96 pictures of a set; `work/set_statistics.json`), known when this text was fixed:

| recipe | quantity | U | S | B\\* | the copied set (eyes 6301 to 6324, trees of the engine) |
|---|---|---|---|---|---|
{label_table}

### 2.3 The trainings

The harness's own training of a simulated set, unchanged: what `experiments.simulated(folder, tag, test, "unet", seed, part="dev")` does, call for call: the small U-Net (118,305 parameters), {plan['steps']} steps of batch {plan['batch']} with windows of {plan['window_px']['octa500_3m']} px ({plan['window_px']['giarratano']} px for Giarratano), learning rate {plan['lr']}, the first 87 pictures of a set (eyes {tp.SEEDS[0]} to {tp.SEEDS[21]}) for training and the last 9 (eyes {tp.SEEDS[22]} and {tp.SEEDS[23]}) for the threshold, augmentation, loss, optimiser and schedule of protocol section 4, a fixed number of steps, the last weights, one thread. These are the harness's constants of the transfer rows (`experiments.STEPS_SIM`, `LR_SCRATCH`, `train.BATCH`, the window of each test); a run is refused if the plan block and the harness disagree on one of them. THREE training seeds per set: 0, 1 and 2. 4 tests x 3 kinds of trees x 3 seeds = 36 trainings. No real label is used in any training.

What differs from the harness's development mode is only what is KEPT: the record goes to `build/runs/` and the network to `build/weights/` (trained on simulated pictures only; never `eval/runs`, `eval/runs_dev` or `eval/weights`), and of the scores only those of the real validation part are kept (the harness's development mode scores the training and the validation part together).

### 2.4 Two readings of every network

- **Reading 1, the harness's**: the threshold of its grid (0.05 to 0.95 in steps of 0.05) with the best score on the 9 simulated validation pictures of the set, the one nearest 0.5 where several are within 0.002 of the best (`train.choose_threshold`).
- **Reading 2**: the threshold with the best score on the real TRAINING part of the test (Giarratano 1 to 21, ROSE-1 train_01 to train_25, OCTA-500 10301 to 10440), by the harness's own `choose_threshold` on the grid widened at both ends as the few-label test widened it (0.002, 0.005, 0.01, 0.02, 0.03, 0.04 and 0.96, 0.97, 0.98, 0.99, 0.995, 0.998; `fd_core.wider_grid`, called unchanged). A threshold moves rows without real labels by points, and a set whose labels hold another amount than the graders' is read at the wrong operating point by reading 1; reading 2 takes that away with one number from real training images.

No validation image has a say in either threshold. Both readings are of the same outputs of the same network. For reading 2 the network's outputs on the real training part are needed, so the harness's function is handed its development part; the scores of the training images at the harness's threshold are dropped before a record is written, and nothing but the choice of one threshold is made of that part.

### 2.5 Beside the harness's numbers

As in the few-label test (coordinator's note of 01:33 UTC, 4 December, there): a record says when a threshold is the lowest or the highest of its grid, and the tables mark it; and for every network the highest output on the scored pictures and the share of pixels that have it (`fd_core.output_check`, unchanged): a network is said to have a CEILING when more than 0.001 of the pixels of a picture have its highest output and that output is below 0.999999. A deep training can end in such a network. A ceiling is reported, not excused and not hidden; its score stands as measured.

### 2.6 The rows of the existing sets, for reference

The copied sets were trained by the grader stage's queue with the same harness (seeds 0 and 1; one training of `g1s_units_svc`). Their trees are the engine's too, on other eyes (6301 to 6324), so U should lie near them. Their saved networks (`eval/weights`) are read by this experiment's code on the same validation parts in the same two readings, with no training; a reading must give the record's own scores of the validation images again or nothing is written. Known when this text was fixed (from `eval/runs_dev`, reading 1):

| test | existing set | validation part, seed 0 / seed 1 | threshold | development part (training and validation part together) |
|---|---|---|---|---|
{ref_table}

**Near**: U lies near the existing set when the mean of its three seeds is within two floors (section 4, rule 3) of the mean of the existing set's trainings, in reading 1. If it does not, I find out why before anything is read, and say what I found.

### 2.7 One more row that needs no training

Fixed now: the superficial picture of the first acquisition of each of the 24 eyes of each kind of trees (as it lies in the sets `g1_units_svc`; an even seed turned back), measured by `mh_pictures.measure_picture(picture, "angiovue_3mm")` of the macula harness (`octa/macula/harness`, unchanged): bright lines at or above 0.50 and 0.60 of the plateau across the circles of 1.2 mm and 0.8 mm about the fovea, spokes among all crossings of those circles, vessels that stand out on the 1.2 mm circle, the closed share at the cut that leaves 15 mm/mm2 of line (closed share at equal length), the rater's closed share, the share of the line in links at 14 mm/mm2, the length of line at 0.5 W. Beside them the harness's own real reference (ROSE-1, the 30 scans of the training folder; numbers only). Given as mean and SD between the 24 eyes and as the 24 differences eye by eye (mean, SD, in how many eyes lower and higher). No rule reads this row: it shows whether the sets differ in the picture at all. These are the sets' own pictures (form "all" of round 2's renderer), not the harness's instrument, and the count of bright lines hangs on an instrument number that is fitted in neither.

### 2.8 Do the three sets of a test differ by the trees alone?

By what goes IN, yes, and it is checked (`tt_check_sets.py same`, `work/same_but_for_trees.json`): the noise seed of every picture, the checksum of every file of the code, the rule files and the settings of the renderer are the same in the three roots; the bed generator makes every random generator from the seed of the eye, the renderer from the noise seed, and the label rules draw nothing. The pipeline is deterministic: three eyes of the U set are built a second time and compared byte for byte (`work/built_twice.json`).

By what comes OUT, not only where the trees changed, and this was found before this text was fixed (`work/far_compare_6501.json`): the bed generator of the copied sets is not local. In a 3 mm field 8 mm temporal of the fovea of eye 6501, where the drawn vessels of the three node tables are the same to a tenth of a nanometre with the same lumen and flow (they are nowhere the same to the last bit: the geometry moves every vessel a little when any vessel changes), the bed built on S's table has no piece within 1 um for 6 % of the pieces of the bed built on U's (B\\*: 4 %), and of the pieces that are paired a sixth have another lumen by more than 1 % (B\\*: an eighth). So a difference between two sets of a test is a difference of the engine variant THROUGH THIS PIPELINE: the trees, and everything the bed generator makes of them, also away from where they changed. It cannot be put on the vessels of middle width near the fovea alone. For the question of use that is the right comparison (it is what a change of the engine would do to the pictures); for the anatomy it is not a clean one.

## 3. The plan, its order and its cost

Order of the queue: first the 7 readings of the saved networks of the existing sets (no training); then seed 0 of every set (OCTA-500, Giarratano, ROSE-1 superficial, ROSE-1 deep; within a test U, S, B\\*), then seed 1, then seed 2, so that a first table exists after twelve trainings. The tables are written again after the reference rows, after every seed and at the end.

Cost: a training of 2,000 steps took 176 to 212 s in the grader stage's queue and its scoring of the development part 1 to 16 s; with the second reading and the start of a process about 4.5 minutes each, 36 of them about 2.7 hours when no other training runs. That is under the five hours at which ROSE-1 deep was to be cut, so NOTHING IS CUT. ROSE-1 deep stands last within every seed: if the queue is stopped early, what is missing is what comes last in the order above. A pair with fewer than three seeds gets no reading, and nothing is run in another order to mend it.

One training at a time on the whole machine: the queue starts nothing while a queue of the few-label stage runs at all (not even in a gap between two of its jobs), and nothing while any other process has PyTorch loaded; one thread; nice 5; the queue's scheduling group at -5 as the queues before it set theirs. A job that has its record is not run again. When this text was fixed a second queue of the few-label stage was running (`octa/eval/few_rate`, 83 short trainings of about 50 s, started at 04:53): mine waits until it has ended, about an hour by its own log. With that wait the plan still ends well inside five hours, so the wait cuts nothing either.

## 4. How a result is read

Fixed here and computed by `code/tt_rule.py` (the rule) and `code/tt_tables.py` (the layout); the tables print the reading of every pair, nobody chooses it afterwards. A point is 0.01 of a score.

1. **The number is a per-seed difference.** For a test and a pair of kinds of trees (S minus U, B\\* minus U): d = score of the changed trees' training of seed i minus score of U's training of seed i, for i = 0, 1, 2; m is the mean of the three d and s their standard deviation (n - 1). A seed fixes the first weights of a network and the order of its windows and augmentations, not its pictures, so the pairing by seed takes little of the scatter between trainings away; s is the yardstick for it. Means of single sets are in the tables for orientation.
2. **One reading of a pair** reads **better** (m above 0) or **worse** (m below 0) only if (i) the three d have one sign, (ii) |m| is above s, and (iii) |m| is not under the floor of rule 3. Otherwise it reads **nothing**.
3. **Floors.** 0.010 for Dice (OCTA-500, Giarratano, ROSE-1 superficial): what the protocol says two trainings of one simulated set and a change of the step count move a row by (section 11, point 7). For cl-F1 the protocol's floor is 0.030; for ROSE-1 deep I take the few-label test's larger floor, **0.066**, because the sets of this test are made by the recipe of the one start that needed it there: two trainings of `g1_units_dvc` lie 6.6 points apart on the development part before any label (0.669 and 0.734). On the validation part alone, which is what is scored here, the same two trainings lie {100 * spread['rose1_dvc']:.1f} points apart (section 2.6), so this floor is not a generous one, and rule 8 says what a reading on that test is worth.
4. **Both readings.** A pair reads better or worse only if rule 2 gives that same word in reading 1 AND in reading 2 (section 2.4). Otherwise the pair reads **nothing**. A difference that lives in the choice of a threshold is read as nothing.
5. **End of a grid, ceiling.** Marked in the tables and named above them; a network that marks nothing on a validation picture is named in the same place. Nothing is excused by either.
6. **U beside the existing set** (section 2.6) is looked at before any pair is read.
7. **What the experiment decides, and what not.**
   - 'nothing' in all four tests (all eight pairs): the trees near the macula are not what limits transfer today. The engine stays as it is for the sake of pre-training, and the sunburst is written down as a known difference from real eyes. It does NOT mean that the sunburst is right: no network here is asked what a macula looks like.
   - 'better' for S or for B\\* on a test: a reason to look further (more seeds, the few-label form, one confirmation on a test part), not a licence to change the engine: that needs the judgement at fundus scale again, and the costs of S that its check found stand whatever a score says.
   - 'worse': the changed trees cost transfer on that test; a reason not to take that stage for pre-training pictures.
   - No word is formed across tests. A row "the trees matter" does not exist.
8. **How often a pair passes by chance.** With three seeds and no true difference a pair passes (i) and (ii) in {100 * chance['a_pair_passes_by_chance_no_floor']:.0f} of 100 cases (one sign alone: {100 * chance['one_sign_in_all_three_by_chance']:.0f}); S and B\\* share U's trainings, so at least one of the two pairs of a test passes in {100 * chance['at_least_one_of_the_two_pairs_of_a_test_passes_no_floor']:.0f} of 100, and at least one of the eight pairs of the four tests in about {100 * chance['at_least_one_of_the_eight_pairs_of_four_tests_passes_no_floor']:.0f} of 100 (`tests_out/rule_chance.json`: independent normal trainings; the second reading, which is of the same networks, lowers these by an unknown amount). The floor is what stands against that: with a floor of 1 / 1.5 / 2 / 3 standard deviations between trainings of one set a pair passes by chance in {100 * cf['1 SD between trainings']:.1f} / {100 * cf['1.5 SD between trainings']:.1f} / {100 * cf['2 SD between trainings']:.1f} / {100 * cf['3 SD between trainings']:.2f} of 100. What is known of that standard deviation before any training of mine: two trainings of the existing sets lie {spread['octa500_3m']:.4f} (OCTA-500), {spread['giarratano']:.4f} (Giarratano) and {spread['rose1_dvc']:.4f} (ROSE-1 deep) apart on the validation part; ROSE-1 superficial has one training. So on OCTA-500 and Giarratano the floor of 0.010 is several such standard deviations and a pair that passes is unlikely to be chance; on ROSE-1 deep the floor of 0.066 is about one, and about one pair in ten passes there with no difference at all: a reading on ROSE-1 deep by itself is weak evidence and is said to be. In the other direction: a true difference of 1 / 2 / 3 / 5 standard deviations between trainings is read by (i) and (ii) in {100 * tr['1 SD between trainings']:.0f} / {100 * tr['2 SD between trainings']:.0f} / {100 * tr['3 SD between trainings']:.0f} / {100 * tr['5 SD between trainings']:.1f} of 100 cases, so 'nothing' means 'not shown', and a difference under the floor is not looked for at all.
9. **Nothing is mended after the fact.** A training that fails is run again from its start and gives the same record (same set, same seed, one thread); three failures in a row end the queue. No training is repeated with another seed, no seed is added, no set is rebuilt, no threshold rule, floor or step count is changed once the first training has been made. A change is a new addendum with a new SHA-256, and its records are never pooled with these. The tables say how many versions of the code are among the records.
10. **No composite score.** A table per test; no number is formed across tests.

## 5. What this experiment cannot show

- **Before any real label only.** These are the rows "simulated set only" of the harness: a stand-in for pre-training. Whether the trees matter once k real labels are added (the few-label test) is not asked here; 'nothing' here does not answer it.
- **Small validation parts**: 10 eyes, 9 regions (of 4 scans), 5 images, 5 images. A score is a mean over that few pictures.
- **Three seeds.** They show a direction, not a size; rule 8 gives the chances.
- **One network, one schedule**: a small U-Net, 2,000 steps. Three times the steps moved a row of the protocol by about a point.
- **24 eyes, one bed generator, one renderer, one form, one device.** The capillary design is round 1's "units", the renderer its first version in the form "all"; both have since been replaced in the project's plans. A difference between trees could depend on either.
- **Not the trees alone** (section 2.8): the bed generator answers a change of the trees everywhere in the eye, so the sets differ by the engine variant through this pipeline, not by the vessels near the fovea alone.
- **The label rule of OCTA-500 was calibrated on trees of the engine as it is**: the lumen cut of 18.2 um and the width model were set on rendered pictures of eyes 6301 to 6324 (form "loss"). S and B\\* are labelled by that same rule; whether a rule calibrated on their own pictures would cut elsewhere was not asked.
- **B\\* is one stopping point** of a stage that does not come to rest.
- **The validation parts** of ROSE-1 and Giarratano are not clean for this project's pictures (section 2.1). The copied recipes were chosen from tables of the development parts, which contain the validation parts; that choice is the same for the three kinds of trees.
- **Not the test parts.** Whatever this shows would have to be confirmed once on the test parts, by the protocol as it stands.
- **The labels are their graders' policy**, and each test scores agreement with it, not vessels as such.
- **Every judgement of a picture in this experiment is an AI vision model's.**

## 6. What was known, and what was run, before this text was fixed

- Known: the rows of the existing sets (section 2.6); what the engine study, the bounded stage and their checks found about the trees (the counts on node tables and on pictures rendered by the macula harness's instrument: bright lines on the 1.2 mm circle 38.5 for U, 26.8 for S, 28.8 for B\\* on four eyes by the builder, 32.3 to 28.5 for U to B\\* on four fresh eyes by its check; real 20.0 +- 4.1); no training on a changed kind of trees existed.
- Run by this stage before the text was fixed (`build/log.md`): the pipeline and its identity with the copied sets (section 2.2); all 72 eye-and-root builds and the twelve sets; their label statistics (section 2.2); the grader stage's and the harness's checks of the sets; the checks of section 2.8 (seeds and code across roots, the field far from the fovea, three eyes built twice); sheets of eight eyes, looked at by me (an AI vision model): the three kinds of trees give visibly different pictures and large-vessel labels of the same eye, with the same capillary texture between the vessels; one picture of U measured by the macula harness's code for its seconds (eye 6501: the numbers were printed); the planted tests that need no training (rule, guards, queue: 53 checks); and ONE full training of an EXISTING set through this stage's runner (`tt_tests.py equiv`: `g1_units_svc`, seed 0, Giarratano), which must give the harness's own record of that set again: its numbers are that record's.
- Run after the text was fixed and before the queue: `tt_tests.py planted` (nine trainings of 300 steps in a root of its own on the U set of OCTA-500, a copy of it and a copy with labels shifted by 3 px; their scores are of networks after 300 steps and are no result), and the harness's own `evaluate_simulated.py --check-only` on the twelve sets.

## 7. The plan block

The queue (`code/tt_queue.py`), the function that runs a training (`code/tt_core.py`) and the table maker (`code/tt_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the queue:

    cd {tp.HOME}
    setsid nohup {tp.EVAL_PY} -I -B code/tt_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records.)

{tt_plan.BEGIN}
```json
{json.dumps(plan, indent=1)}
```
{tt_plan.END}
"""
    tp.ADDENDUM.write_text(text)
    parsed, digest = tt_plan.load()
    assert parsed == plan
    print(f"addendum written: {tp.ADDENDUM}\nSHA-256 {digest}\n{len(tt_plan.jobs(parsed))} trainings, {sum(len(r['seeds']) for r in reference.values())} reference readings")
    return 0


if __name__ == "__main__":
    sys.exit(main())

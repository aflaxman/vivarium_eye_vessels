"""Does training on a folder of simulated OCTA images help on real, hand-labelled OCTA?

    python -I evaluate_simulated.py --set FOLDER --tag NAME
           [--dev] [--seeds 0,1,2]
           [--tests giarratano,rose1_svc,rose1_dvc,octa500_3m] [--nets unet,frnet]
           [--few-labels] [--check-only]

FOLDER is a simulated set in the layout of simset.py (meta.json, images/, labels/<policy>/).
NAME is a short tag for the set; it appears in the names of the run records and in the tables.

For every test set whose label policy the folder supplies, every network and every seed:
  1. the network is trained on the simulated images only, with the label of the test set's policy;
  2. its probability threshold is chosen on the simulated validation images (the last tenth);
  3. it is scored on real images; no real label is used anywhere before that.

Which real images, two modes:
  --dev   DEVELOPMENT MODE, for the time while a simulator is being built and its sets are compared
          and changed: the real TRAINING and VALIDATION parts of each test set. The network has seen
          no real label, so these parts are unseen data for it, and the test part stays untouched.
          Records: eval/runs_dev/dev__sim__NAME__<test>__<net>__s<seed>.json. Tables:
          eval/results_dev.md and eval/results_dev.json, written again at the end of every call,
          with the bar of this mode (best filter, null set, earlier simulator) beside the set.
          No few-label runs in this mode: they train on the very images it scores on.
  (none)  TEST MODE, for the final comparison of a few chosen sets: the real test part. Records:
          eval/runs/sim__NAME__<test>__<net>__s<seed>.json; report.py puts them into results.md.
A network that one mode has trained is not trained again by the other: its saved weights are scored.

--seeds  the seeds of the trainings (default 0). Each seed is a record of its own; the tables give a
         set with several seeds as the mean over its seeds and the spread between them. Every set
         is trained for the same number of steps (experiments.STEPS_SIM), which every row states.
--few-labels (test mode, U-Net only): the network of seed 0 is trained further on k = 1, 2, 5, 10, 20
         real labelled images, three draws each, exactly the draws of the stored from-scratch runs.
         To set two sets against each other on the same draws: report.py --pair NAME OTHER.

At the end the simulated set is printed next to the stored baselines. Weights go to eval/weights/
(they come from simulated images only; nothing that was trained on ROSE is saved). Runs that exist
are not repeated, so a set that has changed needs a new --tag. The command refuses, before anything is
trained, a tag whose records were made from another set: another folder, or this folder with other
images or labels (a record carries a fingerprint of what it was made from; for the records made before
3 December 2026 the folder and the name of the set are compared).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import report  # noqa: E402
import simset  # noqa: E402

RESERVED_TAGS = {"scratch": "it names the few-label runs without pre-training"}
MAX_SEED = 2**32 - 1  # NumPy's and PyTorch's generators both take it


def parse_seeds(text: str) -> list[int]:
    seeds = []
    for part in text.split(","):
        if not part.strip().isdigit():
            raise ValueError(f"a seed is a whole number from 0 up, not {part!r}")
        if int(part) > MAX_SEED:
            raise ValueError(f"a seed is a whole number from 0 to {MAX_SEED}, not {part!r}")
        if int(part) not in seeds:
            seeds.append(int(part))
    return seeds


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", required=True, dest="folder", type=Path)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--dev", action="store_true", help="development mode: score on the real training and validation parts, not on the test part")
    ap.add_argument("--seeds", "--seed", dest="seeds", default=str(ex.SEED), help="seeds of the trainings, separated by commas (default 0)")
    ap.add_argument("--tests", default=",".join(ex.TESTS))
    ap.add_argument("--nets", default="unet,frnet")
    ap.add_argument("--few-labels", action="store_true")
    ap.add_argument("--check-only", action="store_true", help="validate the folder and stop")
    args = ap.parse_args()
    if not args.tag.replace("_", "").replace("-", "").isalnum() or "__" in args.tag:
        ap.error("--tag: letters, digits, - and _ only, and no double underscore (it separates the parts of a record's name)")
    if args.tag in RESERVED_TAGS:
        ap.error(f"--tag: {args.tag!r} cannot be used, {RESERVED_TAGS[args.tag]}; choose another tag")
    try:
        seeds = parse_seeds(args.seeds)
    except ValueError as exc:
        ap.error(f"--seeds: {exc}")
    if args.few_labels and args.dev:
        ap.error("--few-labels cannot be combined with --dev: the few-label runs train on real training images, which are the images the "
                 "development mode scores on. Few labels belong to the final comparison (test mode).")
    if args.few_labels and ex.SEED not in seeds:
        ap.error(f"--few-labels trains the network of seed {ex.SEED} further; add {ex.SEED} to --seeds")
    nets = args.nets.split(",")
    for net in nets:
        if net not in ex.NETS:
            ap.error(f"--nets: unknown network {net!r}; known: {', '.join(ex.NETS)}")
    if args.few_labels and "unet" not in nets:
        ap.error("--few-labels needs the U-Net (the stored from-scratch baseline is a U-Net)")
    args.folder = args.folder.resolve()  # the records name the folder; a relative path would mean nothing later
    got = simset.check(args.folder)
    meta = got["meta"]
    print(f"set {meta['name']}: {len(got['ids'])} images, {meta['pixel_size_um']:.2f} um per pixel, device {meta['device']}, "
          f"slab {meta['slab']}, label policies {got['policies']}" + ("; role: NULL SET (no anatomy)" if meta.get("role") == "null" else ""))
    tests = []
    for test in args.tests.split(","):
        if test not in datasets.INFO:
            ap.error(f"unknown test set {test!r}; known: {sorted(datasets.INFO)}")
        info = datasets.INFO[test]
        if info.policy not in got["policies"]:
            print(f"  {test}: skipped, the set has no label of policy {info.policy!r} (folders {simset.POLICY_FOLDERS[info.policy]})")
            continue
        factor = float(meta["pixel_size_um"]) / info.pixel_size_um
        side = got["min_side"] * (factor if abs(factor - 1.0) > 0.05 else 1.0)
        if side < info.crop:  # found at the first training step otherwise
            ap.error(f"{test}: the images ({got['min_side']} px) are {side:.0f} px at the test's pixel size, smaller than the training window of {info.crop} px")
        _, warnings = simset.load(args.folder, info, "val", limit=1)
        print(f"  {test}: label policy {info.policy}" + ("; WARNING " + "; ".join(warnings) if warnings else ""))
        tests.append(test)
    print(f"  mode: {'DEVELOPMENT (real training and validation parts; records in runs_dev/)' if args.dev else 'TEST (real test parts; records in runs/)'}; "
          f"seeds {seeds}; {ex.STEPS_SIM} steps per training")
    try:  # a tag names one set: a tag with a record that was made from another set is refused before anything is trained
        ex.check_tag(args.folder, args.tag)
    except ex.SetMismatch as exc:
        ap.error(f"--tag: {exc}")
    if args.check_only:
        return 0
    for net in nets:
        for test in tests:
            for seed in seeds:
                ex.simulated(args.folder, args.tag, test, net, seed=seed, part="dev" if args.dev else "test")
    if args.dev:
        import report_dev

        doc = report_dev.write()
        print()
        print("\n".join(report_dev.comparison_lines(doc, args.tag)))
        return 0
    if args.few_labels:
        for test in tests:
            for draw in range(ex.DRAWS):
                for k in ex.KS:
                    ex.few_labels(test, "unet", k, draw, "scratch")
                    ex.few_labels(test, "unet", k, draw, args.tag)
    print()
    print("\n".join(report.comparison_lines(report.build(), args.tag)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

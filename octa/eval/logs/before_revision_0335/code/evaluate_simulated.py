"""Does training on a folder of simulated OCTA images help on real, hand-labelled OCTA?

    python -I evaluate_simulated.py --set FOLDER --tag NAME
           [--tests giarratano,rose1_svc,rose1_dvc,octa500_3m] [--nets unet,frnet]
           [--few-labels] [--check-only]

FOLDER is a simulated set in the layout of simset.py (meta.json, images/, labels/<policy>/).
NAME is a short tag for the set; it appears in the names of the run records and in the tables.

For every test set whose label policy the folder supplies, and every network:
  1. the network is trained on the simulated images only, with the label of the test set's policy;
  2. its probability threshold is chosen on the simulated validation images (the last tenth);
  3. it is scored on the real test images; no real label is used anywhere before that.
With --few-labels (U-Net only) the network of step 1 is then trained further on k = 1, 2, 5, 10, 20
real labelled images, three draws each, exactly the draws of the stored from-scratch baseline.
At the end the simulated set is printed next to the stored baselines (classical filters, the same
network on all real labels, the earlier simulator, few labels from scratch), which run_all.py made.

Records go to eval/runs/, weights to eval/weights/ (they come from simulated images only; nothing
that was trained on ROSE is saved). Runs that exist are not repeated.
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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", required=True, dest="folder", type=Path)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--tests", default=",".join(ex.TESTS))
    ap.add_argument("--nets", default="unet,frnet")
    ap.add_argument("--few-labels", action="store_true")
    ap.add_argument("--check-only", action="store_true", help="validate the folder and stop")
    args = ap.parse_args()
    if not args.tag.replace("_", "").replace("-", "").isalnum():
        ap.error("--tag: letters, digits, - and _ only")
    if args.tag == "scratch":
        ap.error("--tag: 'scratch' names the few-label runs without pre-training; choose another tag")
    got = simset.check(args.folder)
    meta = got["meta"]
    print(f"set {meta['name']}: {len(got['ids'])} images, {meta['pixel_size_um']:.2f} um per pixel, device {meta['device']}, "
          f"slab {meta['slab']}, label policies {got['policies']}")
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
    if args.check_only:
        return 0
    nets = args.nets.split(",")
    for net in nets:
        for test in tests:
            ex.simulated(args.folder, args.tag, test, net)
    if args.few_labels:
        if "unet" not in nets:
            ap.error("--few-labels needs the U-Net (the stored from-scratch baseline is a U-Net)")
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

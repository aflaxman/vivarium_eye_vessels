"""Run the baselines that need no simulator of ours, one after the other, in order of importance.

    python -I run_all.py [--budget-hours H] [--only STAGE[,STAGE]] [--smoke]

Order (each run writes one record and is skipped when that record exists, so the command can be
stopped and started again):
  1 filters      adaptive threshold and vesselness on the four test sets (joint search, filters.py)
  2 sup_unet     U-Net on all real training labels of each set
  3 sim_unet     U-Net on the earlier simulator's images only (the code path of evaluate_simulated)
  4 few_unet     U-Net with k = 1, 2, 5, 10, 20 real images, three draws, from scratch and after 3:
                 Giarratano, then OCTA-500
  5 sup_frnet, sim_frnet   the full-resolution network on Giarratano
  6 few_unet     ROSE-1 superficial, then deep
    extras       the stroke-label variant of the earlier simulator on OCTA-500, ROSE-1 superficial
                 against thick_gt alone, one run repeated with the same seed
  7 sup_frnet, sim_frnet   the full-resolution network on OCTA-500, ROSE-1 superficial and deep
  8 sim_null     U-Net on the NULL SET only (random curves on noise, no anatomy; made by
                 make_null_set.py when its folder is missing), four tests
    few_null     the null set's network trained further with few labels, Giarratano only
  9 dev_bar      the bar of the development mode (evaluate_simulated.py --dev): the filters with
                 their stored parameters and the saved networks of the earlier simulator and of
                 the null set, scored on the real training and validation parts. Records in
                 runs_dev/. Nothing is trained where the weights are saved.
Only when named with --only (not part of the plan, so never listed as "not run"):
    dev_seeds    the U-Net on the earlier simulator's set and on the null set with seeds 1 and 2,
                 scored on the development parts only (the spread between trainings of the bar)
One process, one or two threads (OCTA_EVAL_THREADS). When the wall-clock budget is used up no
further run is started. runs/_not_run.json names every run of the plan that has no record.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import experiments as ex  # noqa: E402
import paths  # noqa: E402
import train  # noqa: E402

KREITNER = paths.SIMSETS / "kreitner2024"
TAG = "kreitner"
NULL = paths.SIMSETS / "null_curves"
NULL_TAG = "nullcurves"
FILTERS = ("adaptive_threshold", "vesselness")
FRNET_SAVED = ("giarratano", "octa500_3m")  # the tests for which the full-resolution network of the earlier simulator was trained


def null_set() -> Path:
    """The folder of the null set; it is made first if it is not there (a minute, no training)."""
    if not (NULL / "meta.json").exists():
        import make_null_set

        make_null_set.make(NULL)
    return NULL


def determinism() -> None:
    """Repeat one few-label run with the same seed and write down whether the scores are identical."""
    import datasets
    import train
    from dataclasses import replace

    test, k, draw = "giarratano", 5, 0
    first = ex.few_labels(test, "unet", k, draw, "scratch")
    info = replace(datasets.INFO[test], crop=ex.FEW_CROP)
    chosen = datasets.subset(list(ex.real(test, "train")), datasets.few_label_draw(test, k, draw))
    again = train.run_and_score("extra__determinism__repeat", info, "unet", chosen, chosen, list(ex.real(test, "test")),
                                ex.steps_few(k), ex.LR_SCRATCH, 100 + draw, {"stage": "extra"})
    a = [r["dice"] for r in first["per_image"]]
    b = [r["dice"] for r in again["per_image"]]
    out = {"run": first["name"], "threads_first": first.get("threads"), "threads_repeat": again.get("threads"),
           "identical_per_image_dice": a == b, "max_abs_difference": max(abs(x - y) for x, y in zip(a, b)),
           "mean_dice_first": first["summary"]["dice"]["mean"], "mean_dice_repeat": again["summary"]["dice"]["mean"]}
    (paths.EVAL / "determinism_check.json").write_text(json.dumps(out, indent=1))
    ex.log(f"determinism: {out}")


def jobs(only: set[str] | None) -> list[tuple[str, str, object]]:
    out: list[tuple[str, str, object]] = []

    def add(stage: str, name: str, fn, optional: bool = False) -> None:
        if (only is None and not optional) or (only is not None and stage in only):
            out.append((stage, name, fn))

    for test in ex.TESTS:
        for method in FILTERS:
            add("filters", f"filter__{test}__{method}", lambda t=test, m=method: ex.filter_baseline(t, m))
    for test in ex.TESTS:
        add("sup_unet", f"sup__{test}__unet__s{ex.SEED}", lambda t=test: ex.supervised(t, "unet"))
    for test in ex.TESTS:
        add("sim_unet", f"sim__{TAG}__{test}__unet__s{ex.SEED}", lambda t=test: ex.simulated(KREITNER, TAG, t, "unet"))

    def few(test: str) -> None:
        for draw in range(ex.DRAWS):
            for k in ex.KS:
                for init in ("scratch", TAG):
                    add("few_unet", f"few__{test}__unet__k{k}__d{draw}__{init}",
                        lambda t=test, k=k, d=draw, i=init: ex.few_labels(t, "unet", k, d, i))

    def frnet(test: str) -> None:
        add("sup_frnet", f"sup__{test}__frnet__s{ex.SEED}", lambda t=test: ex.supervised(t, "frnet"))
        add("sim_frnet", f"sim__{TAG}__{test}__frnet__s{ex.SEED}", lambda t=test: ex.simulated(KREITNER, TAG, t, "frnet"))

    few("giarratano")
    few("octa500_3m")
    frnet("giarratano")
    few("rose1_svc")
    few("rose1_dvc")
    # three small runs behind single sentences of the protocol
    add("extras", f"sim__kreitnerstroke__octa500_3m__unet__s{ex.SEED}",
        lambda: ex.simulated(paths.SIMSETS / "kreitner2024_strokes", "kreitnerstroke", "octa500_3m", "unet"))
    add("extras", "extra__sup__rose1_svc_thick__unet",
        lambda: ex.supervised("rose1_svc_thick", "unet", name="extra__sup__rose1_svc_thick__unet"))
    add("extras", "extra__determinism__repeat", determinism)
    frnet("octa500_3m")
    frnet("rose1_svc")
    frnet("rose1_dvc")
    # the null set: a set without anatomy, kept as a row of its own
    for test in ex.TESTS:
        add("sim_null", f"sim__{NULL_TAG}__{test}__unet__s{ex.SEED}", lambda t=test: ex.simulated(null_set(), NULL_TAG, t, "unet"))
    for draw in range(ex.DRAWS):
        for k in ex.KS:
            add("few_null", f"few__giarratano__unet__k{k}__d{draw}__{NULL_TAG}",
                lambda k=k, d=draw: ex.few_labels("giarratano", "unet", k, d, NULL_TAG))
    # the bar of the development mode: the same methods on the real training and validation parts
    dev = paths.DEV_PREFIX
    for test in ex.TESTS:
        for method in FILTERS:
            add("dev_bar", f"{dev}filter__{test}__{method}", lambda t=test, m=method: ex.filter_dev(t, m))
    for test in ex.TESTS:
        add("dev_bar", f"{dev}sim__{TAG}__{test}__unet__s{ex.SEED}", lambda t=test: ex.simulated(KREITNER, TAG, t, "unet", part="dev"))
    for test in FRNET_SAVED:
        add("dev_bar", f"{dev}sim__{TAG}__{test}__frnet__s{ex.SEED}", lambda t=test: ex.simulated(KREITNER, TAG, t, "frnet", part="dev"))
    add("dev_bar", f"{dev}sim__kreitnerstroke__octa500_3m__unet__s{ex.SEED}",
        lambda: ex.simulated(paths.SIMSETS / "kreitner2024_strokes", "kreitnerstroke", "octa500_3m", "unet", part="dev"))
    for test in ex.TESTS:
        add("dev_bar", f"{dev}sim__{NULL_TAG}__{test}__unet__s{ex.SEED}", lambda t=test: ex.simulated(null_set(), NULL_TAG, t, "unet", part="dev"))
    # optional: two more trainings of the bar's simulated-only networks, scored on the development parts only
    for tests in (("giarratano", "octa500_3m"), ("rose1_svc",), ("rose1_dvc",)):  # the two sets that tell most first
        for seed in (1, 2):
            for test in tests:
                add("dev_seeds", f"{dev}sim__{TAG}__{test}__unet__s{seed}",
                    lambda t=test, sd=seed: ex.simulated(KREITNER, TAG, t, "unet", seed=sd, part="dev"), optional=True)
                add("dev_seeds", f"{dev}sim__{NULL_TAG}__{test}__unet__s{seed}",
                    lambda t=test, sd=seed: ex.simulated(null_set(), NULL_TAG, t, "unet", seed=sd, part="dev"), optional=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget-hours", type=float, default=3.0)
    ap.add_argument("--only", default="")
    ap.add_argument("--smoke", action="store_true", help="tiny runs into runs_smoke/ to test the code path")
    args = ap.parse_args()
    if args.smoke:
        paths.RUNS = paths.EVAL / "runs_smoke"
        paths.RUNS_DEV = paths.EVAL / "runs_smoke" / "runs_dev"
        paths.WEIGHTS = paths.EVAL / "runs_smoke" / "weights"
        paths.RUNS.mkdir(exist_ok=True)
        paths.RUNS_DEV.mkdir(exist_ok=True)
        ex.STEPS_FULL = {k: 6 for k in ex.STEPS_FULL}
        ex.STEPS_SIM = 6
        ex.STEPS_FEW = {k: 4 for k in ex.STEPS_FEW}
        ex.KS = (1, 20)
        ex.DRAWS = 1
    only = set(args.only.split(",")) if args.only else None
    todo = jobs(only)
    t0 = time.time()
    failed: dict[str, str] = {}
    ex.log(f"{len(todo)} runs queued; budget {args.budget_hours} h; threads {os.environ.get('OMP_NUM_THREADS')}; load {os.getloadavg()[0]:.1f}")
    for stage, name, fn in todo:
        if train.record_path(name).exists():
            continue
        if time.time() - t0 > args.budget_hours * 3600:
            continue
        t = time.time()
        try:
            fn()
        except Exception as exc:  # a failed run must not stop the queue; it is reported
            ex.log(f"FAILED {name}: {type(exc).__name__}: {exc}")
            failed[name] = f" (failed: {type(exc).__name__}: {exc})"
            continue
        with open(paths.RUNS / "_wallclock.jsonl", "a") as fh:
            fh.write(json.dumps({"name": name, "stage": stage, "wall_s": time.time() - t, "load": os.getloadavg()[0]}) + "\n")
    # every run of the whole plan that has no record, whichever stages this call was for (before 3 December
    # 2026 a call with --only wrote down its own stages alone and so forgot what an earlier call had left out)
    left = [name + failed.get(name, "") for _, name, _ in jobs(None) if not train.record_path(name).exists()]
    left += [name + note for name, note in failed.items() if not any(x.startswith(name) for x in left)]
    (paths.RUNS / "_not_run.json").write_text(json.dumps(left, indent=1))
    mine = [name for _, name, _ in todo if not train.record_path(name).exists()]
    ex.log(f"done in {(time.time() - t0) / 60:.1f} min; not run: {len(mine)} of this call, {len(left)} of the whole plan")


if __name__ == "__main__":
    main()

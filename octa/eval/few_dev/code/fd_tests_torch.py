"""The planted tests that need PyTorch. Each case runs in a process of its own, started by fd_tests.py with
FEW_DEV_ROOT pointing at a root under tests_out/ that holds a TEST addendum; nothing here writes into runs/ of the
experiment. The process takes the lock of this stage and waits for a machine without another PyTorch process
before it loads PyTorch, like a training.

    FEW_DEV_ROOT=... python -I -B fd_tests_torch.py CASE OUT.json

  harness   the development form against the harness's own call written out a second time (tiny runs, real training
            and validation pictures): same threshold, same scores; every field of a harness record plus the new
            ones; nothing written into eval/runs, eval/runs_dev, eval/weights or eval/code
  guards    the real function refuses, before any training: a validation image among the trained, a trained image
            among the scored, a scored image that is a trained picture under another name or of a trained unit, a
            test image on either side, a draw that is not the addendum's; and the harness's own door to a test
            part is shut in this process
  planted   a network 'pre-trained' on the very validation labels of a SYNTHETIC set shows a gain, one pre-trained on
            noise shows none (the tables are then read by fd_tests.py)
  pilot     the development form gives the harness's own pilot records again (pilot_finetune.py: the earlier
            simulator's network, draw 0, k = 1 and 5, scored on the validation part), per image
  zero      the zero-shot reading of every start of the real plan gives its development record's scores again
"""
from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
sys.dont_write_bytecode = True

import fd_machine  # noqa: E402

RESULTS: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"test": name, "holds": bool(ok), "result": detail})
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def listing(folder: Path) -> dict[str, tuple[int, int]]:
    return {p.name: (p.stat().st_size, p.stat().st_mtime_ns) for p in sorted(folder.iterdir())} if folder.exists() else {}


def case_harness() -> None:
    import fd_core
    import fd_plan
    import datasets
    import experiments as ex
    import paths
    import train

    plan, sha = fd_plan.load()
    before = {name: listing(folder) for name, folder in (("eval/runs", paths.RUNS), ("eval/runs_dev", paths.RUNS_DEV), ("eval/weights", paths.WEIGHTS),
                                                         ("eval/code", paths.CODE), ("eval/code/__pycache__", paths.CODE / "__pycache__"))}
    harness_fields = ["batch", "crop", "curve", "draw", "eval_time_s", "init", "k", "load_average", "loss_first", "loss_last", "lr", "n_select", "n_test", "n_train", "name",
                      "net", "parameters", "per_image", "primary", "seed", "select_on", "select_score", "stage", "steps", "summary", "table", "test_set", "threads",
                      "threshold", "train_ids", "train_source", "train_time_s", "written"]  # the keys of eval/runs/few__*.json
    new_fields = ["trained_on", "scored_ids", "addendum_sha256", "init_weights", "code_sha256", "fine_tuned_weights_kept", "threshold_at_end_of_grid", "output_check",
                  "wider_grid", "started_utc", "ended_utc"]
    for test in plan["tests"]:
        for k in plan["ks"][test]:
            for draw in plan["draws"]:
                for init in plan["inits"][test]:
                    rec = fd_core.few_labels_dev(test, k, draw, init)
                    # the harness's few_labels(), written out again with the validation part where it has the test part
                    info = replace(datasets.INFO[test], crop=ex.FEW_CROP)
                    pool = datasets.load(test, "train")
                    ids = datasets.few_label_draw(test, k, draw)
                    chosen = datasets.subset(pool, ids)
                    val = datasets.load(test, "val")
                    weights = None if init == "scratch" else ex.weights_path(init, test, "unet")
                    with fd_core.harness_call() as box:
                        train.run_and_score("second_writing", info, "unet", chosen, chosen, val, plan["steps"][str(k)],
                                            ex.LR_SCRATCH if init == "scratch" else ex.LR_FINETUNE, 100 + draw, {}, init_weights=weights)
                    twin = box["record"]
                    same = all(rec[key] == twin[key] for key in ("threshold", "select_score", "per_image", "summary", "loss_first", "loss_last", "n_train", "n_select",
                                                                 "n_test", "steps", "lr", "seed", "crop", "batch", "parameters", "primary"))
                    what = f"{test} k{k} d{draw} {init}"
                    check(f"harness twin: {what}: same threshold, scores per image and losses as the harness's call written out again", same,
                          f"threshold {rec['threshold']} / {twin['threshold']}, {rec['n_test']} validation images, {rec['steps']} steps")
                    check(f"record fields: {what}: every field of a harness few-label record, and the new ones", all(f in rec for f in harness_fields + new_fields),
                          f"missing: {[f for f in harness_fields + new_fields if f not in rec]}")
                    check(f"record ids: {what}: trained on the draw, scored on exactly the validation part, nothing shared",
                          [s.split('_')[-1] for s in rec["trained_on"]] == ids and rec["scored_ids"] == fd_core.guards.sids(test, "val")
                          and not set(rec["trained_on"]) & set(rec["scored_ids"]) and rec["addendum_sha256"] == sha and rec["fine_tuned_weights_kept"] is False,
                          f"trained on {rec['trained_on']}, scored on {rec['scored_ids'][0]} to {rec['scored_ids'][-1]}")
                    again = fd_core.few_labels_dev(test, k, draw, init)
                    check(f"a run that has its record is not run again: {what}", again["written_utc"] == rec["written_utc"] and again["ended_utc"] == rec["ended_utc"], "")
    after = {name: listing(folder) for name, folder in (("eval/runs", paths.RUNS), ("eval/runs_dev", paths.RUNS_DEV), ("eval/weights", paths.WEIGHTS),
                                                        ("eval/code", paths.CODE), ("eval/code/__pycache__", paths.CODE / "__pycache__"))}
    for name in before:
        check(f"nothing written into {name}", before[name] == after[name], f"{len(after[name])} entries, unchanged in name, size and time")
    pts = sorted(str(p) for p in fd_paths.ROOT.rglob("*.pt"))
    check("no network that saw a real label is on disk in the root of the runs", not pts, f"{len(pts)} weight files under {fd_paths.ROOT}")


class Planted:
    """A synthetic set: noise with faint bright curves, the label is the curves. Nothing of a real set is in it."""

    name = "planted (synthetic pictures)"

    def __init__(self, folder: Path) -> None:
        import numpy as np
        from scipy import ndimage as ndi

        import datasets

        self.folder = Path(folder)
        self.datasets = datasets
        rng = np.random.default_rng(20261204)

        def curves(size: int) -> "np.ndarray":
            line = np.zeros((size, size), bool)
            for _ in range(5):
                x, y = rng.uniform(8, size - 8, 2)
                ang = rng.uniform(0, 2 * np.pi)
                for _ in range(int(rng.integers(25, 60))):
                    ang += rng.normal(0, 0.25)
                    x, y = x + np.cos(ang), y + np.sin(ang)
                    if not (1 <= x < size - 1 and 1 <= y < size - 1):
                        break
                    line[int(round(y)), int(round(x))] = True
            return ndi.binary_dilation(line, iterations=1)

        def picture(with_curves: bool = True, size: int = 96) -> tuple:
            label = curves(size)
            image = rng.normal(0.45, 0.12, (size, size))
            if with_curves:
                image = image + 0.25 * ndi.gaussian_filter(label.astype(float), 0.8)
            return np.clip(image, 0.0, 1.0).astype(np.float32), label

        self.train = [datasets.Sample(f"p{i:02d}", f"unit-p{i:02d}", *picture()) for i in range(8)]
        self.val = [datasets.Sample(f"v{i:02d}", f"unit-v{i:02d}", *picture()) for i in range(4)]
        self.noise = [datasets.Sample(f"n{i:02d}", f"unit-n{i:02d}", *picture(with_curves=False)) for i in range(6)]  # the label has nothing to do with the picture
        self.test = [datasets.Sample(f"t{i:02d}", f"unit-t{i:02d}", *picture()) for i in range(2)]
        self.rng = np.random

    def info(self, test: str):  # noqa: ANN201
        return self.datasets.Info("planted", "generic", 9.87, "svc", "all", "mask", 64, "image", False, "main", "synthetic pictures of the planted tests")

    def split(self, test: str) -> dict[str, list[str]]:
        return {"train": [s.sid for s in self.train], "val": [s.sid for s in self.val], "test": [s.sid for s in self.test]}

    def train_pool(self, test: str) -> list:
        return list(self.train)

    def val_part(self, test: str) -> list:
        return list(self.val)

    def draw(self, test: str, k: int, draw: int) -> list[str]:
        rng = self.rng.RandomState(1000 + 10 * k + draw)
        return sorted(rng.choice([s.sid for s in self.train], size=k, replace=False).tolist())

    def weights(self, init: str, test: str, net: str, seed: int) -> Path:
        return self.folder / f"{init}.pt"

    def zero_reference(self, init: str, test: str, net: str, seed: int) -> dict:
        return {"record": "planted: no earlier record", "threshold": 0.5, "rows": None, "source": {}}


PLANTED_KS, PLANTED_STEPS, PLANTED_DRAWS = (2, 4), 30, (0, 1, 2)


def planted_plan(source: Planted, inits: list[str], draw_ids: dict | None = None) -> dict:
    import fd_core

    return {
        "tests": ["planted"], "inits": {"planted": ["scratch", *inits]}, "ks": {"planted": list(PLANTED_KS)}, "draws": list(PLANTED_DRAWS), "net": "unet",
        "steps": {str(k): PLANTED_STEPS for k in PLANTED_KS}, "window_px": 64, "batch": 4, "lr_scratch": 2e-3, "lr_finetune": 3e-4, "seed_base": 100, "threads": 1,
        "pretraining_seed": 0, "primary": {"planted": "dice"}, "scored_ids": {"planted": source.split("planted")["val"]},
        "draw_ids": {"planted": draw_ids or {str(k): [source.draw("planted", k, d) for d in PLANTED_DRAWS] for k in PLANTED_KS}},
        "weights_sha256": {"planted": {i: fd_core.file_sha256(source.weights(i, "planted", "unet", 0)) for i in inits}},
        "zero_shot_threshold": {"planted": {i: 0.5 for i in inits}}, "floors": {"planted": 0.01}, "pair_floors": {}, "well_above": {"planted": 0.04},
    }


def pretrain(source: Planted, name: str, samples: list, steps: int = 300) -> None:
    import models
    import torch
    import train

    train.set_seed(1)
    model = models.build("unet")
    train.fit(model, train.make_items(samples), steps, 64, "image", 2e-3, 1)
    source.folder.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), source.weights(name, "planted", "unet", 0))


def case_planted() -> None:
    import fd_core
    import fd_make_plan

    source = Planted(fd_paths.ROOT / "weights")
    pretrain(source, "leak", source.val)  # 'pre-trained' on the very validation pictures and labels: the planted leak
    pretrain(source, "noise", source.noise)  # pre-trained on noise whose labels have nothing to do with it
    fd_make_plan.write_test_addendum(fd_paths.ROOT, planted_plan(source, ["noise", "leak"]), "a leak planted on synthetic pictures")
    for init in ("noise", "leak"):
        z = fd_core.zero_shot("planted", init, source=source)
        check(f"planted: zero-shot reading of '{init}' written", z["stage"] == "zero_shot_dev", f"Dice {z['summary']['dice']['mean']:.3f} on the synthetic validation pictures")
    n = 0
    for k in PLANTED_KS:
        for draw in PLANTED_DRAWS:
            for init in ("scratch", "noise", "leak"):
                fd_core.few_labels_dev("planted", k, draw, init, source=source)
                n += 1
    check("planted: every tiny run has its record", n == len(list(fd_paths.RUNS.glob("fewdev__planted__unet__k*.json"))) == 18, f"{n} runs of {PLANTED_STEPS} steps")


def case_guards() -> None:
    import fd_core
    import fd_guards as guards
    import fd_make_plan
    import experiments as ex
    import train

    for test in guards.TESTS:
        try:
            ex.real(test, "test")
            check(f"the harness's door to the test part of {test} is shut in this process", False, "experiments.real(test, 'test') LOADED the test part")
        except guards.GuardError as exc:
            check(f"the harness's door to the test part of {test} is shut in this process", True, f"experiments.real('{test}', 'test') -> GuardError: {str(exc)[:70]}")
    fits = {"n": 0}
    fit = train.fit

    def counted(*args, **kwargs):  # noqa: ANN002, ANN003, ANN202
        fits["n"] += 1
        return fit(*args, **kwargs)

    train.fit = counted
    source = Planted(fd_paths.ROOT / "weights")
    pretrain(source, "leak", source.val, steps=3)
    fits["n"] = 0
    honest = planted_plan(source, ["leak"])
    k, draw = PLANTED_KS[0], 0
    first = source.draw("planted", k, draw)

    class TrainsOnValidation(Planted):
        def train_pool(self, test: str) -> list:  # the pool is the whole development part, as if someone had passed it
            return list(self.train) + list(self.val)

        def draw(self, test: str, k: int, draw: int) -> list[str]:
            return sorted([self.val[0].sid] + Planted.draw(self, test, k, draw)[1:])

    class TrainsOnTest(Planted):
        def train_pool(self, test: str) -> list:
            return list(self.train) + list(self.test)

        def draw(self, test: str, k: int, draw: int) -> list[str]:
            return sorted([self.test[0].sid] + Planted.draw(self, test, k, draw)[1:])

    class ScoresATrainedImage(Planted):
        def val_part(self, test: str) -> list:
            return list(self.val) + [s for s in self.train if s.sid == first[0]]

    class ScoresATestImage(Planted):
        def val_part(self, test: str) -> list:
            return list(self.val) + [self.test[0]]

    class ScoresPartOfValidation(Planted):
        def val_part(self, test: str) -> list:
            return list(self.val)[:-1]

    class SamePictureOtherName(Planted):
        def val_part(self, test: str) -> list:
            twin = next(s for s in self.train if s.sid == first[0])
            return [replace(self.val[0], image=twin.image.copy())] + list(self.val)[1:]

    class SameUnit(Planted):
        def val_part(self, test: str) -> list:
            twin = next(s for s in self.train if s.sid == first[0])
            return [replace(self.val[0], group=twin.group)] + list(self.val)[1:]

    cases = [
        ("a VALIDATION image among the trained (the plan itself lists it)", TrainsOnValidation, True, "VALIDATION image would be trained on"),
        ("a VALIDATION image among the trained (the draw is not the addendum's)", TrainsOnValidation, False, "are not those the addendum lists"),
        ("a TEST image among the trained (the plan itself lists it)", TrainsOnTest, True, "TEST image would be trained on"),
        ("a trained image among the scored", ScoresATrainedImage, False, "would be scored that was trained on"),
        ("a TEST image among the scored", ScoresATestImage, False, "TEST image would be scored"),
        ("only a part of the validation part scored", ScoresPartOfValidation, False, "not exactly the validation part"),
        ("a scored picture that is a trained picture under another name", SamePictureOtherName, False, "pixel for pixel"),
        ("a scored image of a unit that was trained on", SameUnit, False, "of a unit"),
    ]
    for what, cls, plan_lists_it, expected in cases:
        bad = cls(fd_paths.ROOT / "weights")
        plan = planted_plan(bad, ["leak"]) if plan_lists_it else honest
        fd_make_plan.write_test_addendum(fd_paths.ROOT, plan, "guards")
        for init in ("scratch", "leak"):
            try:
                fd_core.few_labels_dev("planted", k, draw, init, source=bad)
                check(f"refused: {what} ({init})", False, "NOT REFUSED: the run was made")
            except guards.GuardError as exc:
                check(f"refused: {what} ({init})", expected in str(exc), str(exc)[:110])
    records = sorted(p.name for p in fd_paths.RUNS.glob("*.json")) if fd_paths.RUNS.exists() else []
    check("no refused run trained anything or left a record", fits["n"] == 0 and not records, f"{fits['n']} trainings started, {len(records)} records")
    # the honest source runs under the honest plan: the guards refuse what they must and nothing else
    fd_make_plan.write_test_addendum(fd_paths.ROOT, honest, "guards")
    rec = fd_core.few_labels_dev("planted", k, draw, "leak", source=source)
    check("the honest run of the same cell is made", fits["n"] == 1 and rec["trained_on"] == first and rec["scored_ids"] == source.split("planted")["val"], f"trained on {rec['trained_on']}")
    # a record of another addendum is refused, not used
    fd_make_plan.write_test_addendum(fd_paths.ROOT, {**honest, "floors": {"planted": 0.02}}, "guards, rules changed after a record was made")
    try:
        fd_core.few_labels_dev("planted", k, draw, "leak", source=source)
        check("a record made under another addendum is refused, not used", False, "NOT REFUSED")
    except guards.GuardError as exc:
        check("a record made under another addendum is refused, not used", "another addendum" in str(exc), str(exc)[:110])
    # in the real folder of the experiment a synthetic source, or a cell that is not in the plan, is refused
    check("this root is not the real folder of the experiment", not fd_paths.STRICT and fd_paths.RUNS.resolve() != fd_paths.REAL_RUNS.resolve(), str(fd_paths.ROOT))
    train.fit = fit


def case_pilot() -> None:
    import fd_core
    import fd_plan
    import paths

    plan, _ = fd_plan.load()
    for test in plan["tests"]:
        for k in plan["ks"][test]:
            rec = fd_core.few_labels_dev(test, k, 0, "kreitner")
            pilot = json.loads((paths.RUNS / f"pilot__ft__{test}__k{k}__lr0.0003.json").read_text())
            p = rec["primary"]
            worst = max(abs(a[key] - b[key]) for a, b in zip(rec["per_image"], pilot["per_image"]) for key in a if key != "sid")
            same = (rec["threshold"] == pilot["threshold"] and [r["sid"] for r in rec["per_image"]] == [r["sid"] for r in pilot["per_image"]]
                    and abs(rec["select_score"] - pilot["select_score"]) <= 1e-12 and worst <= 1e-12)
            check(f"pilot again: {test}, k = {k}, draw 0, after the earlier simulator: the harness's own record pilot__ft__{test}__k{k}__lr0.0003, per image", same,
                  f"{p} {rec['summary'][p]['mean']:.6f} here, {pilot['summary'][p]['mean']:.6f} in the harness's record of 2 December; threshold {rec['threshold']} / {pilot['threshold']}; "
                  f"largest difference of any score of any image {worst:.1e}; training {rec['train_time_s']:.0f} s")


def case_zero() -> None:
    import fd_core
    import fd_plan

    plan, _ = fd_plan.load()
    for test in plan["tests"]:
        for init in plan["inits"][test][1:]:
            try:
                rec = fd_core.zero_shot(test, init)
                p, oc = rec["primary"], rec["output_check"]
                check(f"zero-shot: {test}, {init}: the saved network gives its development record's scores of the validation images again", rec["largest_difference_to_that_record"] <= fd_core.ZERO_TOLERANCE,
                      f"{p} {rec['summary'][p]['mean']:.4f} on {rec['n_test']} validation images at its threshold {rec['threshold']}{' (END OF GRID)' if rec['threshold_at_end_of_grid'] else ''}; "
                      f"largest difference to the record {rec['largest_difference_to_that_record']:.1e} ({rec['weights_memory_format'].split(',')[0]}); highest output {oc['highest_output']:.4f}, "
                      f"share of pixels at it {oc['mean_share_of_pixels_at_the_highest_output']:.1e}, ceiling: {oc['ceiling']}")
            except fd_core.guards.GuardError as exc:
                check(f"zero-shot: {test}, {init}: the saved network gives its development record's scores of the validation images again", False, str(exc)[-260:])


CASES = {"harness": case_harness, "planted": case_planted, "guards": case_guards, "pilot": case_pilot, "zero": case_zero}


def main() -> int:
    case, out = sys.argv[1], Path(sys.argv[2])
    if fd_paths.STRICT:
        print("the planted tests run in a root of their own (FEW_DEV_ROOT), never in the folder of the experiment")
        return 2
    t0 = time.time()
    with fd_machine.TorchLock(f"planted test '{case}'"):
        free, waited = fd_machine.wait_until_free(f"the planted test '{case}'", timeout_s=3600.0)
        if not free:
            print("the machine was not free of other PyTorch processes within an hour")
            return 75
        started = fd_machine.utc()
        CASES[case]()
    out.write_text(json.dumps({"case": case, "started_utc": started, "ended_utc": fd_machine.utc(), "waited_s": round(waited, 1), "wall_s": round(time.time() - t0, 1),
                               "root": str(fd_paths.ROOT), "checks": RESULTS}, indent=1))
    failed = [r["test"] for r in RESULTS if not r["holds"]]
    print(f"{case}: {len(RESULTS) - len(failed)} of {len(RESULTS)} checks hold" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

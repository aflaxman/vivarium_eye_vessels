"""Makes fd_core.py and fd_run_one.py of this folder from the third experiment's files (third_experiment_originals/), by exact replacements.

    python -I -B dr_patch_core.py

Every replacement must match its old text exactly once, or nothing is written. The result is what is hashed into every
record; logs/diff_fd_core.txt and logs/diff_fd_run_one.txt hold the differences line by line (written here).
"""
from __future__ import annotations

import difflib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIG = HERE / "third_experiment_originals"
LOGS = HERE.parent / "logs"

CORE = [
    # 1. the head
    ('''"""The THIRD few-label experiment: the first test's cell with BOTH ARMS AT THE SAME RATE. This module loads PyTorch.

A copy of eval/few_rate/build/code/fd_core.py (the second experiment's copy of the first test's module), changed in
five places; the changes are listed in ../log.md and in logs/diff_fd_core.txt:
  1. the variants are the two rates: `fast` (from scratch AND from a saved network at 0.002) and `slow` (both at
     0.0003); the steps are the first test's for k. Nothing else of a training is touched: the same call of the
     harness's train.run_and_score(), the same draw, the same seed (100 + draw), the same windows, the same
     threshold rule, the same scored images.
  2. a start is a NAMED saved network of the plan (fd_plan: `starts`): its tag, the seed of its pre-training and its
     SHA-256, so that the second training of a simulated set is a start of its own. A run refuses any other file.
  3. zero_shot() of the first test is back (the reading of a saved network before any label), for any start of the
     plan; it must give the scores of the network's own development record again or nothing is written.
  4. names: the function is few_labels_equal(); the stage of a record is "few_labels_equal".
  5. the loss of every step is kept, as in the second experiment (unchanged from its copy).
''', '''"""TWO DRAWS OF ONE SIMULATED SET AS STARTS: the first test's cell, from a named saved network or from scratch, at
one of two rates. This module loads PyTorch.

A copy of eval/few_equal/build/code/fd_core.py (the third few-label experiment's copy of the first test's module),
changed in four places; the changes are listed in ../log.md and in logs/diff_fd_core.txt:
  1. a start is a NAMED saved network that the plan gives BY ITS FILE (fd_plan: `starts`): the eight networks of this
     experiment lie in three folders, not in the harness's weights folder. A run refuses a file whose SHA-256 is not
     the addendum's.
  2. zero_shot() reads the record of the training that made a network in one of three forms (the tree builder's
     record, the tree check's, the harness's development record): its threshold and its scores of the ten validation
     images. The reading must give those scores again or nothing is written; the memory format of the weights
     (channels_last as the training process left them, or as loaded) is the one that gives them, and is recorded.
  3. names: the function is few_labels_draws(); the stage of a record is "few_labels_draws"; the note on the start
     in a record names the simulated set (U, null, earlier) and which training of it the network is.
  4. the variants (`fast`: every arm at 0.002; `slow`: every arm at 0.0003), the steps, the draws of the k images,
     the seed (100 + draw), the windows, the threshold rule, the scored images, the loss of every step: UNCHANGED
     from the third experiment's copy, which has them from the first test. The same call of the harness's
     train.run_and_score().
'''),
    ('''    def weights(self, init: str, test: str, net: str, seed: int) -> Path:
        return ex.weights_path(init, test, net, seed)

    def zero_reference(self, init: str, test: str, net: str, seed: int) -> dict:
        """The record of the run that trained the network (development mode of the harness): its threshold, taken from
        the simulated validation pictures, and its scores of the real validation images."""
        name = f"{paths.DEV_PREFIX}sim__{init}__{test}__{net}__s{seed}"
        path = paths.RUNS_DEV / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"no development record {path}: the stage that trained {init} has to score it in the harness's development mode first")
        rec = json.loads(path.read_text())
        keep = ("steps", "n_train", "n_select", "lr", "seed", "crop", "batch", "select_score", "sim_tag", "sim_folder", "sim_name", "sim_role", "sim_policy",
                "sim_fingerprint", "sim_label_fraction", "warnings", "written", "threads")
        return {"record": name, "threshold": rec["threshold"], "rows": {r["sid"]: r for r in rec["per_image"]}, "source": {k: rec.get(k) for k in keep},
                "made_in_the_training_process": rec.get("weights_from_run") is None}
''', '''    def weights(self, start: dict) -> Path:
        return Path(start["file"])

    def zero_reference(self, start: dict) -> dict:
        """The record of the run that trained the network, in one of three forms (fd_plan.RECORD_KINDS): its threshold,
        taken from the simulated threshold pictures of its set (reading 1 of the tree experiment), its scores of the real
        validation images, and the numbers of its training."""
        path = Path(start["record"])
        if not path.exists():
            raise FileNotFoundError(f"no record {path} of the training that made the saved network {start['file']}")
        rec = json.loads(path.read_text())
        kind = start["record_kind"]
        guards.require(kind in fd_plan.RECORD_KINDS, f"{kind!r} is no form of a record that this experiment reads")
        if kind == "tree_check":  # verify/code/v_train.py of the tree experiment: direct calls of the harness; reading 1
            thr, rows, folder, select = rec["threshold_1"], rec["per_image_1"], rec.get("set_folder"), rec.get("select_score_1")
        else:  # the tree builder's record (tt_core.py) and the harness's development record: the harness's own fields
            thr, rows, folder, select = rec["threshold"], rec["per_image"], rec.get("sim_folder"), rec.get("select_score")
        keep = ("steps", "n_train", "n_select", "lr", "seed", "crop", "batch", "threads", "sim_fingerprint", "sim_label_fraction", "loss_first", "loss_last", "torch", "written", "started_utc")
        return {"record": str(path), "record_kind": kind, "threshold": thr, "rows": {r["sid"]: r for r in rows},
                "source": {**{k: rec.get(k) for k in keep}, "set_folder": folder, "select_score": select},
                "weights_sha256_in_the_record": (rec.get("weights") or {}).get("sha256")}
'''),
    ('''def _weights(plan: dict, source, test: str, init: str, net: str) -> tuple[Path | None, dict | None]:  # noqa: ANN001
    if init == SCRATCH:
        return None, None
    start = plan["starts"][test][init]
    seed = start["seed"]
    path = source.weights(start["tag"], test, net, seed)
    if not Path(path).exists():
        raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
    sha = file_sha256(path)
    guards.require(sha == start["sha256"], f"the saved network {path} is not the file the addendum names for {init} on {test} "
                   f"(SHA-256 {sha}, addendum {start['sha256']}): it was trained again or replaced after the rules were fixed")
    return Path(path), {"file": str(path), "sha256": sha, "pretraining_seed": seed, "tag": start["tag"], "training": start["training"], "set": start["set"], "start": init}
''', '''def _weights(plan: dict, source, test: str, init: str, net: str) -> tuple[Path | None, dict | None]:  # noqa: ANN001
    if init == SCRATCH:
        return None, None
    start = plan["starts"][test][init]
    seed = start["seed"]
    path = source.weights(start)
    if not Path(path).exists():
        raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
    sha = file_sha256(path)
    guards.require(sha == start["sha256"], f"the saved network {path} is not the file the addendum names for {init} on {test} "
                   f"(SHA-256 {sha}, addendum {start['sha256']}): it was trained again or replaced after the rules were fixed")
    return Path(path), {"file": str(path), "sha256": sha, "pretraining_seed": seed, "training": start["training"], "set": start["set"], "start": init}
'''),
    ('''def few_labels_equal(variant: str, test: str, k: int, draw: int, init: str = SCRATCH, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001''',
     '''def few_labels_draws(variant: str, test: str, k: int, draw: int, init: str = SCRATCH, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001'''),
    ('''        "stage": "few_labels_equal", "variant": variant,''', '''        "stage": "few_labels_draws", "variant": variant,'''),
    ('''        "train_source": f"{k} real labelled images" + ("" if init == SCRATCH else f" after pre-training on {init}"),''',
     '''        "train_source": f"{k} real labelled images" + ("" if init == SCRATCH else f" after pre-training on the simulated set {plan['starts'][test][init]['set']} "
                                                       f"(training {plan['starts'][test][init]['training']}, seed {plan['starts'][test][init]['seed']}; start {init})"),'''),
    ('''    guards.require(source is REAL, "in the real folder of the experiment a run uses the real sets; the planted tests have a root of their own (FEW_EQUAL_ROOT)")''',
     '''    guards.require(source is REAL, "in the real folder of the experiment a run uses the real sets; the planted tests have a root of their own (DRAWS_ROOT)")'''),
    ('''A root of its own (FEW_EQUAL_ROOT, set by the planted tests only)''', '''A root of its own (DRAWS_ROOT, set by the planted tests only)'''),
    ('''record goes to few_equal/build/runs/ with every field the harness gives it plus''', '''record goes to draws/build/runs/ with every field the harness gives it plus'''),
    # the reading before any label
    ('''    weights, weights_note = _weights(plan, source, test, init, net)
    start = plan["starts"][test][init]
    ref = source.zero_reference(start["tag"], test, net, start["seed"])
    thr = ref["threshold"]
    guards.require(thr == start["zero_threshold"], f"the threshold of the record {ref['record']} ({thr}) is not the one the addendum names ({start['zero_threshold']})")
    model = models.build(net)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    # A record that was made in the process that trained the network scored it with its weights in channels_last, as
    # train.fit() leaves them; a record made from the saved file (experiments._score_saved) scored it as loaded. The two
    # are the same network, but their outputs differ in the last digits of float32, which moves a pixel or two that sit
    # on the threshold. The reading takes the form of its record, so it is that record's number (as in the first test).
    in_process = bool(ref.get("made_in_the_training_process"))
    if in_process:
        model = model.to(memory_format=torch.channels_last)
    t0 = time.perf_counter()
    probs = train.predict(model, scored)
    rows = train.evaluate(probs, scored, thr, info)
    eval_time = time.perf_counter() - t0
    worst = 0.0
    for row in rows:  # the weights file must be the network of that record: the same scores of the same images
        guards.require(row["sid"] in ref["rows"], f"the record {ref['record']} has no score of the validation image {row['sid']}")
        old = ref["rows"][row["sid"]]
        worst = max([worst] + [abs(v - old[key]) for key, v in row.items() if key != "sid"])
    guards.require(worst <= ZERO_TOLERANCE, f"{weights} does not give the scores of its record {ref['record']} again on the validation images "
                   f"(largest difference {worst:.3g}): the file is not that network, or the code or the pictures have changed. Nothing is written.")
''', '''    weights, weights_note = _weights(plan, source, test, init, net)
    start = plan["starts"][test][init]
    ref = source.zero_reference(start)
    thr = ref["threshold"]
    guards.require(thr == start["zero_threshold"], f"the threshold of the record {ref['record']} ({thr}) is not the one the addendum names ({start['zero_threshold']})")
    guards.require(ref["weights_sha256_in_the_record"] in (None, weights_note["sha256"]), f"the record {ref['record']} names another file than {weights} by its SHA-256")
    # A record that was made in the process that trained the network scored it with its weights in channels_last, as
    # train.fit() leaves them; a record made from the saved file scored it as loaded. The two are the same network, but
    # their outputs differ in the last digits of float32, which moves a pixel or two that sit on the threshold. All
    # eight records of this experiment were made in the training process; the reading is made in that form first and,
    # only if that does not give the record's scores again, as loaded. The form that gives them is recorded.
    t0 = time.perf_counter()
    tried = {}
    for form in ("channels_last", "as_loaded"):
        model = models.build(net)
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        if form == "channels_last":
            model = model.to(memory_format=torch.channels_last)
        probs = train.predict(model, scored)
        rows = train.evaluate(probs, scored, thr, info)
        worst = 0.0
        for row in rows:  # the weights file must be the network of that record: the same scores of the same images
            guards.require(row["sid"] in ref["rows"], f"the record {ref['record']} has no score of the validation image {row['sid']}")
            old = ref["rows"][row["sid"]]
            guards.require(set(row) == set(old), f"the record {ref['record']} holds other scores of the image {row['sid']} than the harness gives now ({sorted(set(row) ^ set(old))})")
            worst = max([worst] + [abs(v - old[key]) for key, v in row.items() if key != "sid"])
        tried[form] = worst
        if worst <= ZERO_TOLERANCE:
            break
    eval_time = time.perf_counter() - t0
    guards.require(worst <= ZERO_TOLERANCE, f"{weights} does not give the scores of its record {ref['record']} again on the validation images "
                   f"(largest difference by form of the weights {tried}): the file is not that network, or the code or the pictures have changed. Nothing is written.")
    in_process = form == "channels_last"
'''),
    ('''        "stage": "zero_shot_equal", "variant": "zero", "k": 0, "draw": None, "init": init, "train_ids": [],
        "train_source": f"simulated set {start['tag']} (training {start['training']}, seed {start['seed']}), no real label; not trained further",''',
     '''        "stage": "zero_shot_draws", "variant": "zero", "k": 0, "draw": None, "init": init, "train_ids": [],
        "train_source": f"simulated set {start['set']} (training {start['training']}, seed {start['seed']}), no real label; not trained further",'''),
    ('''        "weights_from_run": ref["record"], "pretraining": ref.get("source"), "largest_difference_to_that_record": worst,
        "weights_memory_format": "channels_last, as in the process that trained the network and made its record" if in_process else "as loaded from the file, as its record was made",''',
     '''        "weights_from_run": ref["record"], "record_kind": ref["record_kind"], "pretraining": ref.get("source"), "largest_difference_to_that_record": worst,
        "largest_difference_by_form_of_the_weights": tried,
        "weights_memory_format": "channels_last, as in the process that trained the network and made its record" if in_process else "as loaded from the file",'''),
]

RUN_ONE = [
    ('''"""ONE job of the third few-label experiment, in a process of its own.''', '''"""ONE job of the experiment on two draws of one simulated set, in a process of its own.'''),
    ('''A copy of eval/few_rate/build/code/fd_run_one.py; the variants are `fast` and `slow`, the function is
few_labels_equal(), and the kind `zero` of the first test is back: the readings of saved networks before any label,
several in ONE process (so that they cost the machine one turn, not one each). The changes are listed in ../log.md
and logs/diff_fd_run_one.txt.''', '''A copy of eval/few_equal/build/code/fd_run_one.py (the third few-label experiment's); the function it calls is
few_labels_draws(). Nothing else is changed. The changes are listed in ../log.md and logs/diff_fd_run_one.txt.'''),
    ('''            rec = fd_core.few_labels_equal(args.variant, args.test, args.k, args.draw, args.init)''', '''            rec = fd_core.few_labels_draws(args.variant, args.test, args.k, args.draw, args.init)'''),
]


def patch(name: str, changes: list[tuple[str, str]]) -> None:
    old_text = (ORIG / name).read_text()
    text = old_text
    for n, (old, new) in enumerate(changes, 1):
        if text.count(old) != 1:
            sys.exit(f"{name}: replacement {n} matches {text.count(old)} times, not once; nothing written")
        text = text.replace(old, new)
    (HERE / name).write_text(text)
    LOGS.mkdir(parents=True, exist_ok=True)
    diff = difflib.unified_diff(old_text.splitlines(keepends=True), text.splitlines(keepends=True), f"few_equal/build/code/{name}", f"draws/build/code/{name}", n=1)
    (LOGS / f"diff_{name[:-3]}.txt").write_text("".join(diff))
    print(f"{name}: {len(changes)} replacements; logs/diff_{name[:-3]}.txt")


if __name__ == "__main__":
    patch("fd_core.py", CORE)
    patch("fd_run_one.py", RUN_ONE)
    for name in ("fd_paths.py", "fd_plan.py"):  # written by hand: their differences line by line
        a, b = (ORIG / name).read_text(), (HERE / name).read_text()
        (LOGS / f"diff_{name[:-3]}.txt").write_text("".join(difflib.unified_diff(a.splitlines(keepends=True), b.splitlines(keepends=True), f"few_equal/build/code/{name}", f"draws/build/code/{name}", n=1)))
        print(f"{name}: logs/diff_{name[:-3]}.txt")

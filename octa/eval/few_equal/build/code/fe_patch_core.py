"""Applies the changes of the third experiment to the copy of the second experiment's fd_core.py (run once; kept for the record)."""
from pathlib import Path

p = Path(__file__).resolve().parent / "fd_core.py"
t = p.read_text()


def rep(old: str, new: str, count: int = 1) -> None:
    global t
    assert t.count(old) == count, (t.count(old), old[:80])
    t = t.replace(old, new)


# 1. the head
head_end = t.index('from __future__ import annotations')
t = '''"""The THIRD few-label experiment: the first test's cell with BOTH ARMS AT THE SAME RATE. This module loads PyTorch.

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

HOW IT IS THE HARNESS'S TEST. Training and scoring are not written a second time: the harness's own
train.run_and_score() is called with the validation part where few_labels() passes the test part. That function
ends by writing its record into eval/runs; in this process train.save_record is replaced, for the time of the
call, by a function that keeps the record in memory, so nothing is written into the harness's folders and the
record goes to few_equal/build/runs/ with every field the harness gives it plus: variant, trained_on, scored_ids,
addendum_sha256, init_weights (file, SHA-256, seed of the pre-training, which training), the SHA-256 of the code.

RULES ENFORCED HERE (GuardError; fd_guards.py, the first test's file unchanged): no test part can be loaded in this
process; the trained images are of the training part; the scored images are exactly the validation part and share
nothing with the trained ones. In the real folder of the experiment (fd_paths.STRICT) a run must be a cell of the
plan block of the addendum, with the real data, every base number of the plan must be the harness's own constant
and every variant must be what its name says; a record of another addendum is refused, not pooled. The networks
that are trained further are never written to disk, for any test: nothing that saw a real label is kept (for ROSE
that is a term of its use), so there is nothing to delete.

A root of its own (FEW_EQUAL_ROOT, set by the planted tests only) has an addendum of its own with a plan of its own;
records of such a root can never land in the real runs folder.
"""
''' + t[head_end:]

# 2. the constant of the zero-shot reading
rep('EXTRA_THRESHOLDS = (', 'ZERO_TOLERANCE = 1e-9  # a zero-shot reading must give the scores of the network\'s own record again to this\nEXTRA_THRESHOLDS = (')

# 3. the record that trained a saved network (the first test's RealSource.zero_reference, unchanged)
rep('''        return ex.weights_path(init, test, net, seed)


REAL = RealSource()''', '''        return ex.weights_path(init, test, net, seed)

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


REAL = RealSource()''')

# 4. the check of the numbers: a reading has no k; the two variants are the two rates
rep('def _check_numbers(plan: dict, source, variant: str, test: str, k: int, draw: int, init: str, net: str) -> None:',
    'def _check_numbers(plan: dict, source, variant: str | None, test: str, k: int | None, draw: int | None, init: str, net: str) -> None:')
rep('''    guards.require(variant in plan["variants"], f"{variant!r} is no variant of the plan ({sorted(plan['variants'])})")
    guards.require((variant, test, k, draw, init) in fd_plan.cells(plan), f"the cell ({variant}, {test}, k = {k}, draw {draw}, {init}) is no cell of the plan: "
                   "this experiment runs the cells that its addendum lists and no other")
    guards.require(draw in plan["draws"] and str(k) in plan["steps"], f"draw {draw} or k = {k} is not in the plan")
    guards.require(plan["draw_ids"][test][str(k)][plan["draws"].index(draw)] == source.draw(test, k, draw),
                   f"the images of draw {draw} (k = {k}, {test}) are not those the addendum lists")
''', '''    if k is None:
        guards.require((test, init) in fd_plan.zero_cells(plan), f"the reading of {init} on {test} before any label is no reading of the plan")
    else:
        guards.require(variant in plan["variants"], f"{variant!r} is no variant of the plan ({sorted(plan['variants'])})")
        guards.require((variant, test, k, draw, init) in fd_plan.cells(plan), f"the cell ({variant}, {test}, k = {k}, draw {draw}, {init}) is no cell of the plan: "
                       "this experiment runs the cells that its addendum lists and no other")
        guards.require(draw in plan["draws"] and str(k) in plan["steps"], f"draw {draw} or k = {k} is not in the plan")
        guards.require(plan["draw_ids"][test][str(k)][plan["draws"].index(draw)] == source.draw(test, k, draw),
                       f"the images of draw {draw} (k = {k}, {test}) are not those the addendum lists")
''')
rep('(FEW_RATE_ROOT)', '(FEW_EQUAL_ROOT)')
rep('''    want = {"base": (1, ex.LR_SCRATCH, ex.LR_FINETUNE),  # the first test's own constants
            "rate": (1, None, ex.LR_SCRATCH),  # a saved network continued at the rate of training from scratch; its run from scratch is the base one
            "long": (4, ex.LR_SCRATCH, ex.LR_FINETUNE),  # the first test's rates for four times the steps, both kinds of run
            "slow": (1, ex.LR_FINETUNE, None)}  # from scratch at the rate of a saved network: what the rate does by itself
''', '''    want = {"fast": (1, ex.LR_SCRATCH, ex.LR_SCRATCH),  # every arm at the harness's rate of training from scratch (0.002)
            "slow": (1, ex.LR_FINETUNE, ex.LR_FINETUNE)}  # every arm at the harness's rate of training further (0.0003)
    guards.require(set(plan["variants"]) == set(want), f"the variants of the plan are {sorted(plan['variants'])}, not {sorted(want)}")
''')

# 5. a start is a named saved network of the plan
rep('''    seed = plan["pretraining_seed"]
    path = source.weights(init, test, net, seed)
    if not Path(path).exists():
        raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
    sha = file_sha256(path)
    guards.require(sha == plan["weights_sha256"][test][init], f"the saved network {path} is not the file the addendum names for {init} on {test} "
                   f"(SHA-256 {sha}, addendum {plan['weights_sha256'][test][init]}): it was trained again or replaced after the rules were fixed")
    return Path(path), {"file": str(path), "sha256": sha, "pretraining_seed": seed, "tag": init}
''', '''    start = plan["starts"][test][init]
    seed = start["seed"]
    path = source.weights(start["tag"], test, net, seed)
    if not Path(path).exists():
        raise FileNotFoundError(f"no saved network {path}: a start whose network is missing is trained by its own stage, not here")
    sha = file_sha256(path)
    guards.require(sha == start["sha256"], f"the saved network {path} is not the file the addendum names for {init} on {test} "
                   f"(SHA-256 {sha}, addendum {start['sha256']}): it was trained again or replaced after the rules were fixed")
    return Path(path), {"file": str(path), "sha256": sha, "pretraining_seed": seed, "tag": start["tag"], "training": start["training"], "set": start["set"], "start": init}
''')

# 6. names
rep('def few_labels_variant(', 'def few_labels_equal(')
rep('"stage": "few_labels_rate"', '"stage": "few_labels_equal"')

# 7. the reading before any label (the first test's zero_shot(), with the start's own tag and seed)
t += '''

def zero_shot(test: str, init: str, *, net: str = fd_plan.NET, source=None) -> dict:  # noqa: ANN001
    """The saved network of the start `init` on the validation part, not trained further (the row every table starts from)."""
    source = REAL if source is None else source
    plan, sha = fd_plan.load()
    guards.require(init != SCRATCH, "a network from scratch has no zero-shot reading")
    _check_numbers(plan, source, None, test, None, None, init, net)
    name = fd_plan.zero_name(test, init)
    rec = _existing(name, sha)
    if rec is not None:
        return rec
    started, t_start = utc(), time.time()
    info = source.info(test)
    scored = source.val_part(test)
    scored_ids = guards.check_scored(source.split(test), scored)
    weights, weights_note = _weights(plan, source, test, init, net)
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
    record = {
        "name": name, "test_set": info.name, "table": info.table, "net": net, "parameters": models.count_parameters(model),
        "n_train": 0, "n_select": 0, "n_test": len(scored), "steps": 0, "batch": None, "crop": None, "lr": None, "seed": None,
        "threshold": thr, "select_score": (ref.get("source") or {}).get("select_score"), "primary": train.primary_key(info),
        "eval_time_s": eval_time, "load_average": os.getloadavg()[0], "threads": torch.get_num_threads(), "train_time_s": 0.0,
        "loss_first": None, "loss_last": None, "curve": [],
        "stage": "zero_shot_equal", "variant": "zero", "k": 0, "draw": None, "init": init, "train_ids": [],
        "train_source": f"simulated set {start['tag']} (training {start['training']}, seed {start['seed']}), no real label; not trained further",
        "select_on": "simulated validation pictures (the threshold of the network's own record)",
        "scored_on": "validation part alone; no test image", "trained_on": [], "scored_ids": scored_ids, "addendum_sha256": sha, "addendum": str(fd_paths.ADDENDUM),
        "init_weights": weights_note, "fine_tuned_weights_kept": False, "data_source": source.name, "strict": fd_paths.STRICT, "code_sha256": code_hashes(),
        "weights_from_run": ref["record"], "pretraining": ref.get("source"), "largest_difference_to_that_record": worst,
        "weights_memory_format": "channels_last, as in the process that trained the network and made its record" if in_process else "as loaded from the file, as its record was made",
        "threshold_at_end_of_grid": thr in (min(train.THRESHOLDS), max(train.THRESHOLDS)), "output_check": output_check(probs, scored, thr), "wider_grid": None,
        "summary": train.summary(rows), "per_image": rows,
        "started_utc": started, "ended_utc": utc(), "wall_s": round(time.time() - t_start, 2),
    }
    save_record(name, record)
    return load_record(name)
'''
p.write_text(t)
print("patched", len(t))

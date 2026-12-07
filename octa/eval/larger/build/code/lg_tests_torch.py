"""The planted tests of the experiment with a wider network (E35) that LOAD PyTorch: one process, NO TRAINING. Sections `refusals`, `weights`, `counts`.

    python -I -B lg_tests_torch.py          (the first job of the gate; it takes the lock of this stage and waits until no
                                             other process on the machine has PyTorch loaded)

After eval/draws/build/code/dr_tests_torch.py.

refusals   in a root of its own (tests_out/refusals, never the real runs folder) the real functions few_labels_larger(),
           zero_shot() and pretrain() must refuse, BEFORE any training (train.fit is replaced by a function that raises if
           it is called): a record made under another addendum; tests, variants, draws, k, starts, networks and
           pre-trainings that the plan does not have; a validation image and a test identifier planted as one of the NEW
           draws (3, 4, 5); a saved network or an untrained file that is not the addendum's; A START FILE OF ANOTHER SIZE
           (by its shape); a start that this experiment has not pre-trained yet, or whose record is another addendum's;
           a reading with no label of scratch, with another threshold than the record's, against the record of another
           network, and against a record in eval/runs (refused by its path, not opened); a simulated set that is not the
           addendum's; the test part through the harness's own loader.
weights    each of the six saved networks loads into the harness's U-Net with every key and has the addendum's SHA-256;
           no two are the same network. Each of the thirteen untrained files loads into its network with every key and has
           the addendum's SHA-256; each `scratch_b` file differs from the native initialisation of its draw, and the gate's
           file is that initialisation. The wider network is built by its name with 471,617 parameters and returns one
           output per pixel of a made-up picture. No real picture is opened by this section.
counts     on MADE-UP outputs and labels the kept counts (lg_counts) give the harness's own two readings again: its choice
           of the threshold and its Dice on its own grid (train.choose_threshold, train.evaluate) and on the wider grid
           (fd_core.wider_grid), number for number; the cell's own check of the counts passes on them and refuses a
           record whose threshold or Dice the counts do not give.

No test file is opened: a "test identifier" is a made-up sample that carries a test number and a training picture.
"""
from __future__ import annotations

import copy
import itertools
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL_ADDENDUM = HERE.parent / "addendum.md"
TEST_ROOT = HERE.parent / "tests_out" / "refusals"
os.environ["LARGER_ROOT"] = str(TEST_ROOT)  # before fd_paths is imported: runs/, weights/, logs/ and addendum.md of this process are the test root's
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402

os.environ.update(fd_paths.THREAD_ENV)
import fd_machine  # noqa: E402
import fd_plan  # noqa: E402
from lg_tests import Section  # noqa: E402

TEST = "octa500_3m"


def say(msg: str) -> None:
    print(f"{fd_machine.utc()} {msg}", flush=True)


def write_addendum(plan: dict, extra: str = "") -> str:
    text = REAL_ADDENDUM.read_text()
    head, rest = text.split(fd_plan.BEGIN, 1)
    tail = rest.split(fd_plan.END, 1)[1]
    fd_paths.ADDENDUM.write_text(f"{head}{fd_plan.BEGIN}\n```json\n{json.dumps(plan, indent=1)}\n```\n{fd_plan.END}{tail}{extra}")
    return fd_plan.sha256_of(fd_paths.ADDENDUM)


def main() -> int:
    assert not fd_paths.STRICT and fd_paths.ROOT == TEST_ROOT.resolve()
    real_plan, real_sha = fd_plan.load(REAL_ADDENDUM)
    for d in (fd_paths.RUNS, fd_paths.LOGS, fd_paths.WEIGHTS):
        d.mkdir(parents=True, exist_ok=True)
    for p in list(fd_paths.RUNS.glob("*.json")) + list(fd_paths.WEIGHTS.glob("*.pt")):
        p.unlink()
    lock = fd_machine.TorchLock("planted tests with PyTorch")
    if not lock.acquire(timeout_s=1800.0, say=say):
        return 75
    try:
        free, _ = fd_machine.wait_until_free("planted tests with PyTorch", say=say, timeout_s=1800.0)
        if not free:
            return 75
        write_addendum(real_plan)
        import numpy as np

        import fd_guards as g
        import fd_core
        import datasets
        import experiments as ex
        import lg_counts
        import models
        import torch
        import train

        calls = {"fit": 0}
        fit = train.fit

        def no_fit(*a, **k):  # noqa: ANN002, ANN003, ANN202
            calls["fit"] += 1
            raise AssertionError("A TRAINING WAS STARTED in a planted refusal")

        train.fit = no_fit
        few, zero, pre = fd_core.few_labels_larger, fd_core.zero_shot, fd_core.pretrain
        G, missing = g.GuardError, (g.GuardError, FileNotFoundError)
        s = Section("refusals")
        # (a) a record under another addendum
        other_sha = write_addendum(real_plan, extra="\n<!-- another text -->\n")
        s.check("the planted addendum has another SHA-256 than the one of the planted records", other_sha != "0" * 64)
        planted = {fd_plan.record_name({"variant": "fast", "test": TEST, "k": 5, "draw": 0, "init": "scratch", "net": "unet_w32"}): lambda: few("fast", TEST, 5, 0, "scratch", net="unet_w32"),
                   fd_plan.zero_name(TEST, "unet", "N_s1"): lambda: zero(TEST, "N_s1", net="unet"),
                   fd_plan.pre_name(TEST, "unet_w32", "C2", 1): lambda: pre(TEST, "C2", 1, net="unet_w32")}
        for name, call in planted.items():
            (fd_paths.RUNS / f"{name}.json").write_text(json.dumps({"name": name, "addendum_sha256": "0" * 64, "summary": {}}))
            s.refused(f"a record made under another addendum is refused, not used: {name}", call, G)
            (fd_paths.RUNS / f"{name}.json").unlink()
        # (b) what the plan does not have
        write_addendum(real_plan)
        s.refused("a draw of the labelled images that the plan does not have (6) is refused", lambda: few("fast", TEST, 5, 6, "scratch", net="unet"), (G, IndexError, ValueError))
        s.refused("a k that the plan does not have (1) is refused", lambda: few("fast", TEST, 1, 0, "scratch", net="unet"), (G, KeyError))
        s.refused("a k that the plan does not have (20) is refused", lambda: few("fast", TEST, 20, 0, "U_s0", net="unet"), (G, KeyError))
        s.refused("a test that the plan does not have (ROSE-1 superficial) is refused", lambda: few("fast", "rose1_svc", 5, 0, "scratch", net="unet"), (G, KeyError))
        s.refused("a test that the plan does not have (Giarratano) is refused", lambda: few("slow", "giarratano", 5, 0, "scratch", net="unet_w32"), (G, KeyError))
        s.refused("a variant of the second experiment ('base') is refused", lambda: few("base", TEST, 5, 0, "scratch", net="unet"), G)
        s.refused("a start that the plan does not have (the earlier simulator's network, `kreitner`) is refused", lambda: few("slow", TEST, 5, 0, "kreitner", net="unet"), (G, KeyError))
        s.refused("a network that the plan does not have (`unet_w48`, the nine-times network) is refused", lambda: few("fast", TEST, 5, 0, "scratch", net="unet_w48"), G)
        s.refused("the harness's other network (`frnet`) is refused", lambda: few("fast", TEST, 5, 0, "scratch", net="frnet"), G)
        s.refused("twice the steps from a pre-trained start is no cell of the plan", lambda: few("fastlong", TEST, 5, 0, "U_s0", net="unet"), G)
        s.refused("twice the steps from the second initialisation is no cell of the plan", lambda: few("fastlong", TEST, 5, 1, "scratch_b", net="unet_w32"), G)
        s.refused("twice the steps on a new draw (3) is no cell of the plan", lambda: few("fastlong", TEST, 5, 3, "scratch", net="unet"), G)
        s.refused("a curve start on a new draw (C1_s0, draw 3) is no cell of the plan", lambda: few("fast", TEST, 5, 3, "C1_s0", net="unet"), G)
        s.refused("the low rate on a new draw (slow, draw 4) is no cell of the plan", lambda: few("slow", TEST, 5, 4, "U_s0", net="unet_w32"), G)
        s.refused("the gate's cell from the untrained file for the wider network is no cell of the plan", lambda: few("fast", TEST, 5, 0, "scratch_as_file", net="unet_w32"), G)
        s.refused("the gate's cell from the untrained file on another draw (1) is no cell of the plan", lambda: few("fast", TEST, 5, 1, "scratch_as_file", net="unet"), G)
        s.refused("a reading with no label of a network from scratch is refused", lambda: zero(TEST, "scratch", net="unet"), G)
        s.refused("a reading with no label of the second initialisation is refused", lambda: zero(TEST, "scratch_b", net="unet_w32"), G)
        s.refused("a reading with no label on a test that the plan does not have is refused", lambda: zero("giarratano", "U_s0", net="unet"), (G, KeyError))
        s.refused("a pre-training with a seed that the plan does not have (U, seed 2) is refused", lambda: pre(TEST, "U", 2, net="unet_w32"), G)
        s.refused("a pre-training of the small network that the plan does not have (C1, seed 0: it is a saved network) is refused", lambda: pre(TEST, "C1", 0, net="unet"), G)
        s.refused("the small network on U with seed 0 as a start (not as the gate's check) is no pre-training of the plan", lambda: pre(TEST, "U", 0, net="unet"), G)
        s.refused("a gate check for the wider network is no pre-training of the plan", lambda: pre(TEST, "U", 0, net="unet_w32", check=True), G)
        s.refused("a pre-training on a set that the plan does not have (the earlier simulator) is refused", lambda: pre(TEST, "kreitner", 0, net="unet_w32"), (G, KeyError))
        # (c) a validation image and a test identifier planted in the NEW draws

        class Planted(fd_core.RealSource):
            name = "real with a planted draw"

            def __init__(self, ids: list[str]) -> None:
                self.ids = ids

            def draw(self, test: str, k: int, draw: int) -> list[str]:
                return list(self.ids)

            def train_pool(self, test: str) -> list:
                pool = list(g.load_part(test, "train"))
                extra = [x for x in self.ids if x not in {p.sid for p in pool}]
                if any(x in g.sids(test, "val") for x in extra):
                    return pool + list(g.load_part(test, "val"))
                fakes = []
                for x in extra:  # a made-up sample: a test NUMBER on a training picture; no test file is opened
                    fake = copy.copy(pool[0])
                    fake.sid = x
                    fakes.append(fake)
                return pool + fakes

        for d in (3, 4, 5):
            for sid, what in (("10441", "a VALIDATION image"), ("10451", "a TEST identifier")):
                plan = copy.deepcopy(real_plan)
                ids = plan["draw_ids"][TEST]["5"][d][:-1] + [sid]
                plan["draw_ids"][TEST]["5"][d] = ids
                write_addendum(plan)
                for init, net in (("scratch", "unet_w32"), ("scratch_b", "unet"), ("U_s0", "unet")):
                    s.refused(f"draw {d}: {what} planted as its fifth image is refused before any training ({init}, {net})",
                              lambda i=init, n=net, dd=d, x=ids: few("fast", TEST, 5, dd, i, net=n, source=Planted(x)), G)
        write_addendum(real_plan)
        other = real_plan["draw_ids"][TEST]["5"][3][:-1] + ["10302"]
        s.refused("images that are not the draw the addendum lists are refused (draw 3 with another training image)", lambda: few("fast", TEST, 5, 3, "scratch", net="unet", source=Planted(other)), G)
        # (d) a file that is not the addendum's, or not of the job's size
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["unet"]["U_s1"]["sha256"] = "0" * 64
        write_addendum(plan)
        s.refused("a saved network with another SHA-256 than the addendum's is refused", lambda: few("slow", TEST, 5, 2, "U_s1", net="unet"), G)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["unet"]["N_s0"]["file"] = real_plan["starts"][TEST]["unet"]["U_s0"]["file"]
        write_addendum(plan)
        s.refused("a start of the null set whose FILE is a network of U is refused (the SHA-256 is not the addendum's)", lambda: few("fast", TEST, 5, 0, "N_s0", net="unet"), G)
        plan = copy.deepcopy(real_plan)
        plan["untrained"]["unet_w32"]["scratch_b"]["2"]["sha256"] = "0" * 64
        write_addendum(plan)
        s.refused("an untrained file with another SHA-256 than the addendum's is refused", lambda: few("fast", TEST, 5, 2, "scratch_b", net="unet_w32"), G)
        plan = copy.deepcopy(real_plan)
        plan["untrained"]["unet_w32"]["scratch_b"]["0"] = dict(real_plan["untrained"]["unet"]["scratch_b"]["0"])
        write_addendum(plan)
        s.refused("A START FILE OF ANOTHER SIZE is refused by its shape: the small network's untrained file handed to the wider network", lambda: few("fast", TEST, 5, 0, "scratch_b", net="unet_w32"), G)
        plan = copy.deepcopy(real_plan)
        plan["untrained"]["unet"]["scratch_b"]["1"] = dict(real_plan["untrained"]["unet_w32"]["scratch_b"]["1"])
        write_addendum(plan)
        s.refused("a start file of another size is refused by its shape: the wider network's untrained file handed to the small network", lambda: few("slow", TEST, 5, 1, "scratch_b", net="unet"), G)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["unet_w32"]["U_s0"] = dict(real_plan["starts"][TEST]["unet"]["U_s0"])
        write_addendum(plan)
        s.refused("a start file of another size is refused by its shape: the small saved network of U handed to the wider network", lambda: few("fast", TEST, 5, 0, "U_s0", net="unet_w32"), G)
        write_addendum(real_plan)
        s.refused("a start that this experiment has not pre-trained yet (the wider network on U) is refused: no cell before its pre-training", lambda: few("fast", TEST, 5, 0, "U_s0", net="unet_w32"), missing)
        s.refused("a reading with no label of a network that is not pre-trained yet is refused", lambda: zero(TEST, "C2_s0", net="unet"), missing)
        sha_now = fd_plan.sha256_of(fd_paths.ADDENDUM)
        pname = fd_plan.pre_name(TEST, "unet_w32", "N", 1)
        wide_file = Path(real_plan["untrained"]["unet_w32"]["scratch_b"]["0"]["file"])
        shutil.copyfile(wide_file, fd_paths.WEIGHTS / f"{pname}.pt")  # a file of the right size that is no pre-trained network
        good = {"name": pname, "addendum_sha256": sha_now, "weights": {"sha256": real_plan["untrained"]["unet_w32"]["scratch_b"]["0"]["sha256"]}, "net": "unet_w32", "seed": 1,
                "sim_fingerprint": real_plan["sim_sets"]["N"]["fingerprint"], "steps": real_plan["pretraining"]["steps"], "lr": real_plan["pretraining"]["lr"]}
        for what, bad in (("whose record was made under another addendum", {"addendum_sha256": "0" * 64}), ("whose file is not the one its record names", {"weights": {"sha256": "0" * 64}}),
                          ("whose record is of another simulated set", {"sim_fingerprint": real_plan["sim_sets"]["U"]["fingerprint"]}), ("whose record is of another seed", {"seed": 0}),
                          ("whose record is of another recipe (1,000 steps)", {"steps": 1000})):
            (fd_paths.RUNS / f"{pname}.json").write_text(json.dumps({**good, **bad}))
            s.refused(f"a pre-trained start {what} is refused", lambda: few("fast", TEST, 5, 0, "N_s1", net="unet_w32"), G)
        (fd_paths.RUNS / f"{pname}.json").unlink()
        (fd_paths.WEIGHTS / f"{pname}.pt").unlink()
        # (e) a reading with no label that is not its record's
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["unet"]["N_s1"]["zero_threshold"] = 0.5
        write_addendum(plan)
        s.refused("a reading with no label at another threshold than its record's is refused", lambda: zero(TEST, "N_s1", net="unet"), G)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["unet"]["U_s0"]["record"] = real_plan["starts"][TEST]["unet"]["U_s1"]["record"]  # both records have the threshold 0.1
        write_addendum(plan)
        s.refused("a reading with no label held against the record of ANOTHER training of the same set is refused (the record names another file)", lambda: zero(TEST, "U_s0", net="unet"), G)
        plan = copy.deepcopy(real_plan)
        in_runs = str(fd_paths.EVAL / "runs" / "sim__nullcurves__octa500_3m__unet__s0.json")  # a path as text: the record of that tag in eval/runs holds test-part scores
        plan["starts"][TEST]["unet"]["C1_s0"]["record"] = in_runs
        write_addendum(plan)
        s.refused("a reading with no label against a record in eval/runs is refused by its path; the record is not opened", lambda: zero(TEST, "C1_s0", net="unet"), G)
        plan = copy.deepcopy(real_plan)
        plan["starts"][TEST]["unet"]["C1_s0"]["record"] = real_plan["starts"][TEST]["unet"]["C1_s1"]["record"]  # both have the threshold 0.45 and name no file
        write_addendum(plan)
        s.refused("a reading with no label that does not give the scores of its record again is refused (the first curve network against the second one's development record)",
                  lambda: zero(TEST, "C1_s0", net="unet"), G)
        # (f) a simulated set that is not the addendum's
        plan = copy.deepcopy(real_plan)
        plan["sim_sets"]["C2"]["fingerprint"] = real_plan["sim_sets"]["C1"]["fingerprint"]
        write_addendum(plan)
        s.refused("a pre-training on a set whose fingerprint is not the addendum's is refused before the set is loaded", lambda: pre(TEST, "C2", 0, net="unet"), G)
        plan = copy.deepcopy(real_plan)
        plan["sim_sets"]["U"]["n_train"] = 86
        write_addendum(plan)
        s.refused("a pre-training on a set with another number of pictures than the addendum says is refused", lambda: pre(TEST, "U", 0, net="unet", check=True), G)
        write_addendum(real_plan)
        # (g) the test part, in the process that has the harness and PyTorch loaded
        for test in ("octa500_3m", "rose1_svc", "giarratano"):
            s.refused(f"the harness's own loader of the test part of {test} is refused", lambda t=test: ex.real(t, "test"), G)
        s.check("no training was started by any refusal", calls["fit"] == 0, str(calls["fit"]))
        s.check("no record and no network was written by any refusal", not list(fd_paths.RUNS.glob("*.json")) and not list(fd_paths.WEIGHTS.glob("*.pt")))
        train.fit = fit
        ok = s.save()

        w = Section("weights")
        plan = real_plan
        fd_core.register_networks(plan)
        rng = np.random.default_rng(35)
        pic = [datasets.Sample("made_up", "made_up", rng.random((304, 304)).astype(np.float32), rng.random((304, 304)) > 0.9)]  # a made-up picture; no real picture is opened here
        outs = {}
        for name, st in plan["starts"][TEST]["unet"].items():
            if st["origin"] != "saved":
                continue
            path, note = fd_core._weights(plan, fd_core.REAL, TEST, name, "unet", None, real_sha)
            model = models.build("unet")
            state = torch.load(path, map_location="cpu", weights_only=True)
            miss = model.load_state_dict(state, strict=True)
            outs[name] = (state, train.predict(model, pic)[0], path)
            w.check(f"`{name}`: the file loads into the harness's U-Net with every key ({models.count_parameters(model)} parameters) and has the addendum's SHA-256; set {st['set']}, seed {st['seed']}",
                    models.count_parameters(model) == 118305 and not miss.missing_keys and not miss.unexpected_keys and str(path) == st["file"]
                    and note["sha256"] == st["sha256"] and note["pretraining_seed"] == st["seed"] and note["set"] == st["set"])
        closest = None
        for a, b in itertools.combinations(outs, 2):
            (sa, oa, pa), (sb, ob, pb) = outs[a], outs[b]
            n_diff = sum(not torch.equal(sa[k], sb[k]) for k in sa)
            biggest = float(abs(oa - ob).max())
            closest = min(closest or (biggest, a, b), (biggest, a, b))
            w.check(f"`{a}` and `{b}` are two files and two networks ({n_diff} of {len(sa)} tensors differ; outputs on a made-up picture differ by up to {biggest:.3f})",
                    pa != pb and set(sa) == set(sb) and n_diff > len(sa) // 2 and biggest > 0.01)
        w.check(f"15 pairs of the six saved networks compared; the two that are nearest on that picture: {closest[1]} and {closest[2]} ({closest[0]:.3f})", len(list(itertools.combinations(outs, 2))) == 15)
        for net, kinds in plan["untrained"].items():
            for kind, by in kinds.items():
                for d, u in by.items():
                    path, note = fd_core._weights(plan, fd_core.REAL, TEST, kind, net, int(d), real_sha)
                    model = models.build(net)
                    state = torch.load(path, map_location="cpu", weights_only=True)
                    miss = model.load_state_dict(state, strict=True)
                    train.set_seed(plan["seed_base"] + int(d))  # the native initialisation of the draw, as train.run_and_score builds it
                    native = models.build(net).state_dict()
                    convs = [k for k in state if state[k].dim() > 1 and state[k].numel() > 1]
                    n_diff = sum(not torch.equal(native[k], state[k]) for k in convs)
                    train.set_seed(u["seed"])
                    again = models.build(net).state_dict()
                    is_its_seed = all(torch.equal(again[k], state[k]) for k in state)
                    want = 0 if kind == fd_plan.SCRATCH_AS_FILE else len(convs)
                    w.check(f"untrained `{kind}`, {net}, draw {d}: loads with every key ({models.count_parameters(model)} parameters), has the addendum's SHA-256, is the network of its seed {u['seed']}; "
                            f"{n_diff} of {len(convs)} convolutions differ from the native initialisation of the draw (seed {plan['seed_base'] + int(d)})"
                            + ("" if kind == fd_plan.SCRATCH_B else ": it IS that initialisation"),
                            not miss.missing_keys and not miss.unexpected_keys and models.count_parameters(model) == plan["nets"][net]["parameters"] and note["sha256"] == u["sha256"]
                            and is_its_seed and n_diff == want)
        wide = models.build("unet_w32")
        t0 = time.perf_counter()
        out = train.predict(wide, pic)[0]
        took = time.perf_counter() - t0
        w.check(f"the wider network is built by its name `unet_w32` with 471,617 parameters (3.99 times the small one's 118,305) and gives one finite output per pixel of a made-up 304 px picture ({took:.2f} s)",
                models.count_parameters(wide) == 471617 and out.shape == (304, 304) and bool(np.isfinite(out).all()) and models.count_parameters(models.build("unet")) == 118305)
        small_state = torch.load(plan["untrained"]["unet"]["scratch_b"]["0"]["file"], map_location="cpu", weights_only=True)
        try:
            models.build("unet_w32").load_state_dict(small_state)
            refused = False
        except RuntimeError:
            refused = True
        w.check("PyTorch itself refuses to load a small network's file into the wider network (another shape)", refused)
        w.check("the harness's file models.py was not touched: `unet_w32` is known in this process only, and `unet` is the harness's own class", models.NETWORKS["unet"] is models.SmallUNet
                and "unet_w32" not in (fd_paths.HARNESS / "models.py").read_text())
        import lg_tests  # noqa: PLC0415  the gate's comparison of two network files (lg_tests.archive_entries; no PyTorch in it)

        saved = Path(plan["starts"][TEST]["unet"]["U_s0"]["file"])
        again = fd_paths.WEIGHTS / (fd_plan.pre_name(TEST, "unet", "U", 0, check=True) + ".pt")  # the gate's file name, in the root of this test
        again.parent.mkdir(parents=True, exist_ok=True)
        state = torch.load(saved, map_location="cpu", weights_only=True)
        torch.save(state, again)
        w.check("the saved network `U_s0`, saved again under the gate's file name, is another file by its SHA-256 and the same network entry for entry of its archive: the gate's check takes it",
                lg_tests.archive_entries(again) == lg_tests.archive_entries(saved) and fd_core.file_sha256(again) != fd_core.file_sha256(saved) == plan["gate"]["pretraining_check"]["sha256"])
        state["head.bias"] = torch.nextafter(state["head.bias"], torch.full_like(state["head.bias"], float("inf")))
        torch.save(state, again)
        w.check("the same network with ONE weight moved by one step of float32 is refused by the gate's check", lg_tests.archive_entries(again) != lg_tests.archive_entries(saved))
        again.unlink()
        ok = w.save() and ok

        c = Section("counts")
        info = datasets.INFO[TEST]
        c.check("103 thresholds: the harness's 19, the wider grid's 12 more, and 0.01 to 0.99 in steps of 0.01", len(lg_counts.ALL_THRESHOLDS) == 103 and list(lg_counts.HARNESS_GRID) == list(train.THRESHOLDS)
                and lg_counts.EXTRA_THRESHOLDS == tuple(fd_core.EXTRA_THRESHOLDS) and lg_counts.THRESHOLD_TIE == train.THRESHOLD_TIE
                and set(lg_counts.ALL_THRESHOLDS) == set(train.THRESHOLDS) | set(fd_core.EXTRA_THRESHOLDS) | {round(0.01 * i, 2) for i in range(1, 100)})
        from scipy import ndimage as ndi

        def made_up(kind: str, n: int, seed: int) -> tuple[list, list]:
            r = np.random.default_rng(seed)
            samples, probs = [], []
            for i in range(n):
                field = ndi.gaussian_filter(r.normal(size=(96, 96)), 3.0)
                target = field > np.quantile(field, 0.9)
                logit = 6.0 * (field - np.quantile(field, 0.9)) / field.std() + r.normal(0.0, 1.5, field.shape)
                p = (1.0 / (1.0 + np.exp(-logit))).astype(np.float32)
                if kind == "steps":  # outputs in steps of 0.05: many pixels sit exactly on a threshold
                    p = (np.round(p * 20.0) / 20.0).astype(np.float32)
                elif kind == "nothing":  # a network that marks nothing above 0.001
                    p = np.full(field.shape, 0.001, np.float32)
                elif kind == "all":  # a network that marks everything
                    p = np.full(field.shape, 0.9999, np.float32)
                elif kind == "perfect":  # the label itself: every threshold between gives a Dice of 1, and the rule must take 0.5
                    p = np.where(target, 0.99, 0.004).astype(np.float32)
                elif kind == "empty_label":
                    target = np.zeros(field.shape, bool)
                valid = None
                if kind == "valid" and i % 2 == 0:  # pixels that do not count (as the slab icon of ROSE-1)
                    valid = np.ones(field.shape, bool)
                    valid[70:, :20] = False
                samples.append(datasets.Sample(f"{kind}{i}", f"{kind}{i}", r.random(field.shape).astype(np.float32), target, None, valid))
                probs.append(p)
            return samples, probs

        for n_case, kind in enumerate(("plain", "steps", "nothing", "all", "perfect", "empty_label", "valid")):
            sel, sel_p = made_up(kind, 5, 100 + n_case)
            sc, sc_p = made_up(kind, 10, 200 + n_case)
            thr, score = train.choose_threshold(sel_p, sel, info)
            rows = train.evaluate(sc_p, sc, thr, info)
            wider = fd_core.wider_grid(sel_p, sel, sc_p, sc, info)
            cs, cv = lg_counts.count(sel_p, sel), lg_counts.count(sc_p, sc)
            mine, mine_w = lg_counts.choose(cs, lg_counts.HARNESS_GRID), lg_counts.choose(cs, lg_counts.WIDER_GRID)
            d1 = [a == r["dice"] for a, r in zip(lg_counts.dice_at(cv, thr), rows)]
            d2 = [a == r["dice"] for a, r in zip(lg_counts.dice_at(cv, wider["threshold"]), wider["per_image"])]
            c.check(f"made-up outputs `{kind}`: the counts give the harness's reading on its own grid again (threshold {thr}, score on the five {score:.6f}, Dice of the ten scored pictures), exactly",
                    mine == (thr, score) and all(d1) and len(d1) == 10, f"counts {mine}, harness {(thr, score)}, Dice equal {sum(d1)} of 10")
            c.check(f"made-up outputs `{kind}`: and the reading on the wider grid (threshold {wider['threshold']}), exactly",
                    mine_w == (wider["threshold"], wider["select_score"]) and all(d2), f"counts {mine_w}, harness {(wider['threshold'], wider['select_score'])}, Dice equal {sum(d2)} of 10")
            rec = {"threshold": thr, "select_score": score, "per_image": rows, "wider_grid": wider}
            kept = fd_core.kept_counts(sc_p, sc, rec, info, sel_p, sel)
            c.check(f"made-up outputs `{kind}`: the cell's own check of the kept counts passes; best threshold of the 103 on the scored pictures is not below the rule's",
                    kept["check"]["threshold_from_the_counts"] == thr and len(kept["scored"]) == 10 and len(kept["trained"]) == 5 and len(kept["thresholds"]) == 103
                    and lg_counts.best(cv)[1] >= lg_counts.mean_dice_at(cv, thr) - 1e-15)
            if kind == "perfect":
                c.check("made-up outputs `perfect`: every threshold between the two outputs ties at a Dice of 1 and the rule takes 0.5, on both grids", thr == 0.5 == wider["threshold"] and score == 1.0)
            if kind == "plain":
                wrong = dict(rec, threshold=round(thr + 0.05, 2) if thr < 0.9 else round(thr - 0.05, 2))
                c.refused("a record whose threshold is not the one the counts give is refused by the cell's check (planted: the next threshold of the grid)",
                          lambda: fd_core.kept_counts(sc_p, sc, wrong, info, sel_p, sel), G)
                rows2 = [dict(r) for r in rows]
                rows2[3]["dice"] += 1e-6
                c.refused("a record whose Dice of one scored picture is not what the counts give is refused (planted: one part in a million)",
                          lambda: fd_core.kept_counts(sc_p, sc, dict(rec, per_image=rows2), info, sel_p, sel), G)
                loo = [lg_counts.mean_dice_at(cv, thr, leave_out=im["sid"]) for im in cv["images"]]
                full = lg_counts.mean_dice_at(cv, thr)
                c.check("the mean without one scored picture, ten times, averages to the mean of all ten", abs(float(np.mean(loo)) - full) < 1e-12 and len(set(loo)) > 1)
        ok = c.save() and ok
        return 0 if ok else 1
    finally:
        lock.release()


if __name__ == "__main__":
    sys.exit(main())

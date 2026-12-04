"""The planted tests of the third few-label experiment that need NO PyTorch. They write tests_out/results.json.

    python -I -B fe_tests.py guards            the guards against planted paths and planted samples (needs no addendum)
    python -I -B fe_tests.py plan              the plan block of the addendum against the first test's plan, the harness and the saved networks
    python -I -B fe_tests.py reproduce         the three planted cells against the first test's records (run by the queue after it has trained them)

No file of a test part is opened or listed: the paths of test files are constructed as text and handed to the guard,
which decides on the text (os.path.realpath) and opens nothing. A section holds the SHA-256 of the code and of the
addendum it ran under; the queue asks for both to be the present ones.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

RESULTS = fd_paths.TESTS_OUT / "results.json"
SAME_FIELDS = ("test_set", "table", "net", "parameters", "n_train", "n_select", "n_test", "steps", "batch", "crop", "lr", "seed", "threshold", "select_score", "primary", "threads",
               "loss_first", "loss_last", "k", "draw", "init", "train_ids", "train_source", "select_on", "scored_on", "trained_on", "scored_ids", "fine_tuned_weights_kept",
               "data_source", "threshold_at_end_of_grid", "output_check", "wider_grid", "summary", "per_image")


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


class Section:
    def __init__(self, name: str) -> None:
        self.name, self.checks = name, []

    def check(self, test: str, holds: bool, note: str = "") -> None:
        self.checks.append({"test": test, "holds": bool(holds), "note": note})
        print(f"  {'ok  ' if holds else 'FAIL'} {test}" + (f"  [{note}]" if note and not holds else ""), flush=True)

    def refused(self, test: str, fn, error) -> None:  # noqa: ANN001
        try:
            fn()
        except error as exc:
            self.check(test, True, str(exc)[:160])
        except Exception as exc:  # noqa: BLE001
            self.check(test, False, f"another error than a refusal: {type(exc).__name__}: {exc}"[:200])
        else:
            self.check(test, False, "it was NOT refused")

    def save(self) -> bool:
        fd_paths.TESTS_OUT.mkdir(parents=True, exist_ok=True)
        doc = json.loads(RESULTS.read_text()) if RESULTS.exists() else {"sections": {}}
        doc["sections"][self.name] = {"checks": self.checks, "code_sha256": fd_plan.code_hashes(), "ended_utc": utc(),
                                      "addendum_sha256": fd_plan.sha256_of(fd_paths.REAL_ROOT / "addendum.md") if (fd_paths.REAL_ROOT / "addendum.md").exists() else None}
        tmp = RESULTS.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc, indent=1))
        tmp.replace(RESULTS)
        n = sum(c["holds"] for c in self.checks)
        print(f"section {self.name}: {n} of {len(self.checks)} checks hold ({utc()} UTC)", flush=True)
        return n == len(self.checks)


def guards_section() -> bool:
    import numpy as np

    import fd_guards as g
    import paths

    s = Section("guards")
    first = fd_paths.FIRST_CODE / "fd_guards.py"
    s.check("fd_guards.py is the first test's file, byte for byte", fd_plan.sha256_of(fd_paths.HERE / "fd_guards.py") == fd_plan.sha256_of(first))
    s.check("fd_machine.py and fd_tables.py are the first test's files, byte for byte",
            all(fd_plan.sha256_of(fd_paths.HERE / f) == fd_plan.sha256_of(fd_paths.FIRST_CODE / f) for f in ("fd_machine.py", "fd_tables.py")))
    refuse, allow = [], []
    for n in range(31, 56):
        refuse += [paths.GIARRATANO / "original_images" / f"{n}.png", paths.GIARRATANO / "segmented_images" / f"{n}.png"]
    for slab in ("SVC", "DVC"):
        for folder in ("img", "gt", "thin_gt", "thick_gt"):
            refuse += [paths.ROSE1 / slab / "test" / folder / f"{n:02d}.tif" for n in range(1, 10)]
        refuse.append(paths.ROSE1 / slab / "train" / "img" / "31.tif")
    refuse += [paths.ROSE1 / "SVC_DVC" / "train" / "img" / "01.png", paths.ROSE2 / "train" / "original" / "1.png", paths.ROSE_O / "x.png", paths.RESTRICTED / "README.txt",
               paths.ROSE1 / "SVC" / "train" / "img" / ".." / ".." / "test" / "img" / "01.tif", paths.OCTA500_6M / "train" / "image" / "10001.bmp"]
    for n in range(10451, 10501):
        refuse += [paths.OCTA500_3M / "test" / "image" / f"{n}.bmp", paths.OCTA500_3M / "test" / "label" / f"{n}.bmp", paths.OCTA500_3M / "val" / "image" / f"{n}.bmp"]
    refuse.append(paths.OCTA500_3M / "train" / "image" / "10441.bmp")  # a validation eye planted in the training folder
    for n in (1, 21, 22, 30):
        allow.append(paths.GIARRATANO / "original_images" / f"{n}.png")
    allow += [paths.ROSE1 / "SVC" / "train" / "img" / "01.tif", paths.ROSE1 / "SVC" / "train" / "gt" / "30.tif", paths.OCTA500_3M / "train" / "image" / "10301.bmp",
              paths.OCTA500_3M / "val" / "label" / "10450.bmp", paths.WEIGHTS / "kreitner__octa500_3m__unet__s1.pt"]
    n_ref = 0
    for p in refuse:
        try:
            g.check_path(p)
        except g.GuardError:
            n_ref += 1
    s.check(f"check_path refuses {len(refuse)} planted paths of test parts and of sets outside the experiment (constructed as text, none opened)", n_ref == len(refuse), f"{n_ref} refused")
    n_ok = 0
    for p in allow:
        try:
            g.check_path(p)
            n_ok += 1
        except g.GuardError:
            pass
    s.check(f"check_path allows {len(allow)} paths of training and validation parts and of a saved network", n_ok == len(allow), f"{n_ok} allowed")
    g.install()
    import datasets

    for test in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"):
        s.refused(f"datasets.load({test!r}, 'test') is refused after install()", lambda t=test: datasets.load(t, "test"), g.GuardError)
        s.refused(f"guards.load_part({test!r}, 'test') is refused", lambda t=test: g.load_part(t, "test"), g.GuardError)
    s.refused("a set outside the experiment (octa500_6m) is refused", lambda: datasets.load("octa500_6m", "train"), g.GuardError)
    rng = np.random.default_rng(0)

    def sample(sid: str, group: str | None = None, image=None):  # noqa: ANN001, ANN202
        return types.SimpleNamespace(sid=sid, group=group or sid, image=rng.random((8, 8)).astype("float32") if image is None else image)

    split = g.real_split("octa500_3m")
    val = [sample(i) for i in split["val"]]
    s.check("check_run accepts a training image trained on and exactly the validation part scored",
            g.check_run(split, [sample("10301")], val) == {"trained_on": ["10301"], "scored_ids": split["val"]})
    s.refused("a VALIDATION image among the trained is refused", lambda: g.check_run(split, [sample("10301"), sample("10441")], val), g.GuardError)
    s.refused("a TEST image among the trained is refused", lambda: g.check_run(split, [sample("10451")], val), g.GuardError)
    s.refused("a TEST image among the scored is refused", lambda: g.check_run(split, [sample("10301")], val + [sample("10451")]), g.GuardError)
    s.refused("a subset of the validation part as the scored images is refused", lambda: g.check_run(split, [sample("10301")], val[:-1]), g.GuardError)
    s.refused("the validation part in another order is refused", lambda: g.check_run(split, [sample("10301")], val[::-1]), g.GuardError)
    s.refused("a scored image of a unit that was trained on is refused", lambda: g.check_run(split, [sample("10301", group="e")], [sample(split["val"][0], group="e")] + val[1:]), g.GuardError)
    same = rng.random((8, 8)).astype("float32")
    s.refused("a scored picture that is, pixel for pixel, a trained one is refused",
              lambda: g.check_run(split, [sample("10301", image=same)], [sample(split["val"][0], image=same.copy())] + val[1:]), g.GuardError)
    rsplit = g.real_split("rose1_svc")
    rval = [sample(i) for i in rsplit["val"]]
    s.refused("ROSE-1: a validation image (train_26) among the trained is refused", lambda: g.check_run(rsplit, [sample("train_26")], rval), g.GuardError)
    s.refused("ROSE-1: an image of the test folder (test_01) among the trained is refused", lambda: g.check_run(rsplit, [sample("test_01")], rval), g.GuardError)
    return s.save()


def first_plan() -> dict:
    text = fd_paths.FIRST_ADDENDUM.read_text()
    block = text.split(fd_plan.BEGIN, 1)[1].split(fd_plan.END, 1)[0].strip()
    return json.loads(block.split("\n", 1)[1].rsplit("```", 1)[0])


def plan_section() -> bool:
    import fd_guards as g

    g.install()
    import datasets
    import paths

    s = Section("plan")
    plan, sha = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    first = first_plan()
    s.check("the addendum names the two earlier addenda by their present SHA-256",
            plan["first_addendum_sha256"] == fd_plan.sha256_of(fd_paths.FIRST_ADDENDUM) and plan["second_addendum_sha256"] == fd_plan.sha256_of(fd_paths.SECOND_ADDENDUM))
    s.check("steps, window, batch, the two rates, seed base, threads and the draws are the first test's",
            all(plan[k] == first[k] for k in ("steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "draws", "net", "pretraining_seed")))
    s.check("the two variants are: every arm at 0.002; every arm at 0.0003",
            {n: (v["steps_factor"], v["lr_scratch"], v["lr_pretrained"]) for n, v in plan["variants"].items()} == {"fast": (1, 0.002, 0.002), "slow": (1, 0.0003, 0.0003)})
    s.check("floors 0.010, well above 0.040, the first test's", all(plan["floors"][t] == 0.01 == first["floors"][t] and plan["well_above"][t] == 0.04 for t in plan["tests"]) and plan["pair_floors"] == {})
    for test in plan["tests"]:
        s.check(f"{test}: the scored images are the validation part (the first plan's, the guards', the harness's split)",
                plan["scored_ids"][test] == first["scored_ids"][test] == g.real_split(test)["val"])
        ok = all(plan["draw_ids"][test][str(k)][d] == first["draw_ids"][test][str(k)][d] == datasets.few_label_draw(test, k, d) for k in (1, 5, 20) for d in plan["draws"])
        s.check(f"{test}: the k images of every draw are the first plan's and the harness's own draw", ok)
        tr = set(g.sids(test, "train"))
        ids = {(("train_" + i) if test.startswith("rose1") else i) for k in (1, 5, 20) for d in plan["draws"] for i in plan["draw_ids"][test][str(k)][d]}
        s.check(f"{test}: every drawn image is of the training part", ids <= tr)
    n_files = 0
    for test in plan["tests"]:
        for name, st in plan["starts"][test].items():
            path = paths.WEIGHTS / f"{st['tag']}__{test}__unet__s{st['seed']}.pt"
            ok = path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == st["sha256"]
            n_files += ok
            if st["training"] == 1 and name in first["weights_sha256"].get(test, {}):
                ok = ok and st["sha256"] == first["weights_sha256"][test][name] and st["seed"] == 0 and st["zero_threshold"] == first["zero_shot_threshold"][test][name]
            dev = paths.RUNS_DEV / f"dev__sim__{st['tag']}__{test}__unet__s{st['seed']}.json"
            ok = ok and dev.exists() and json.loads(dev.read_text())["threshold"] == st["zero_threshold"] and json.loads(dev.read_text())["seed"] == st["seed"]
            s.check(f"{test}: the saved network of `{name}` is there with the plan's SHA-256, seed and threshold" + (" (the first test's file)" if st["training"] == 1 and name != "kreitnerstroke" else ""), ok)
    s.check("17 saved networks are named", n_files == 17, str(n_files))
    for sname, members in plan["sets"]["octa500_3m"].items():
        st = plan["starts"]["octa500_3m"]
        if len(members) == 2:
            a, b = st[members[0]], st[members[1]]
            s.check(f"OCTA-500: the two trainings of `{sname}` are two files of one set (seed 0, the first test's; seed 1), with different SHA-256",
                    a["tag"] == b["tag"] == sname and (a["seed"], b["seed"]) == (0, 1) and (a["training"], b["training"]) == (1, 2) and a["sha256"] != b["sha256"])
    jobs = fd_plan.jobs(plan)
    few = [j for j in jobs if j["kind"] == "few"]
    cells = fd_plan.cells(plan)
    s.check("270 trainings, each cell once", len(few) == 270 == len(cells))
    octa = [(v, k, d, i) for v, t, k, d, i in cells if t == "octa500_3m"]
    s.check("OCTA-500: for every k and draw, scratch and nine saved networks at both rates (20 cells)",
            all(sum(1 for v, k2, d2, i in octa if (k2, d2) == (k, d)) == 20 for k in (1, 5, 20) for d in (0, 1, 2)) and len(octa) == 180)
    s.check("every cell of a training from scratch has the rate of its variant; every start too",
            all(fd_plan.numbers(plan, v, k, i) == (plan["steps"][str(k)], 0.002 if v == "fast" else 0.0003) for v, t, k, d, i in cells))
    s.check("the three planted cells are cells of the blocks and of the first test (scratch at 0.002; a first training at 0.0003)",
            all((v, t, k, d, i) in {(j["variant"], j["test"], j["k"], j["draw"], j["init"]) for j in few if j["block"] == "planted"} and
                ((v == "fast" and i == "scratch") or (v == "slow" and plan["starts"][t][i]["training"] == 1)) for v, t, k, d, i in map(tuple, plan["planted"])))
    order = [j["block"] for j in jobs]
    groups = [b["group"] for b in plan["blocks"]]
    s.check("the order of the blocks is a, b, c, d, and within a group k = 1, 5, 20", groups == sorted(groups) and order[0] == "planted"
            and [b["k"] for b in plan["blocks"] if b["group"] == "a" and "k" in b] == [1, 5, 20])
    for b in plan["blocks"]:
        if b.get("kind") != "zero":
            want = {(v, i) for v, i in map(tuple, b["cells"])}
            ok = all({(v, i) for v, t, k, d, i in cells if t == b["test"] and k == b["k"] and d == draw} >= want for draw in plan["draws"])
            s.check(f"block {b['name'].split(':')[0]}: every one of its cells is there for each of the three draws", ok)
    planned = sum(plan["planned_seconds"][str(j["k"])] for j in jobs) / 60.0
    s.check("the planned minutes of all blocks are within the budget", planned <= plan["budget_minutes"], f"{planned:.1f}")
    s.check("the readings before any label: 17 saved networks", len(fd_plan.zero_cells(plan)) == 17)
    return s.save()


def reproduce_section() -> bool:
    """The three planted cells, trained by the queue under this addendum, against the first test's records."""
    s = Section("reproduce")
    plan, sha = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    for variant, test, k, draw, init in plan["planted"]:
        mine = fd_paths.REAL_RUNS / (fd_plan.record_name({"variant": variant, "test": test, "k": k, "draw": draw, "init": init}) + ".json")
        theirs = fd_paths.FIRST_RUNS / f"fewdev__{test}__unet__k{k}__d{draw}__{init}.json"
        what = f"{test}, k = {k}, draw {draw}, {init} at {'0.002' if variant == 'fast' else '0.0003'}"
        if not mine.exists():
            s.check(f"{what}: this experiment's record exists", False)
            continue
        a, b = json.loads(mine.read_text()), json.loads(theirs.read_text())
        differ = [f for f in SAME_FIELDS if a.get(f) != b.get(f)]
        s.check(f"{what}: {len(SAME_FIELDS)} fields are the first test's record, number for number (Dice {a['summary']['dice']['mean']:.6f})", not differ, f"differ: {differ}")
        s.check(f"{what}: made under this addendum, with the rate and steps of the first test's cell", a["addendum_sha256"] == sha and (a["lr"], a["steps"]) == (b["lr"], b["steps"]))
        if init != "scratch":
            s.check(f"{what}: started from the first test's file", a["init_weights"]["sha256"] == b["init_weights"]["sha256"] and a["init_weights"]["pretraining_seed"] == 0)
        s.check(f"{what}: the loss of every step is kept and gives the first test's first and last loss",
                len(a["losses"]) == a["steps"] and abs(sum(a["losses"][-50:]) / 50 - b["loss_last"]) < 1e-6)
    return s.save()


def main() -> int:
    which = sys.argv[1:] or ["guards"]
    ok = True
    for name in which:
        print(f"== {name} ({utc()} UTC)", flush=True)
        ok = {"guards": guards_section, "plan": plan_section, "reproduce": reproduce_section}[name]() and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

"""The planted tests of the experiment on two draws that need NO PyTorch. They write tests_out/results.json.

    python -I -B dr_tests.py guards            the guards against planted paths and planted samples (needs no addendum)
    python -I -B dr_tests.py plan              the plan block of the addendum against the first test's plan, the harness, the saved networks and their records
    python -I -B dr_tests.py queue             how the queue knows a queue with priority and another queue: by the script name of a Python process alone
    python -I -B dr_tests.py reproduce         the planted cell against the third experiment's and the first test's record (run by the queue after it has trained it)

After eval/few_equal/build/code/fe_tests.py. No file of a test part is opened or listed: the paths of test files are
constructed as text and handed to the guard, which decides on the text (os.path.realpath) and opens nothing. A section
holds the SHA-256 of the code and of the addendum it ran under; the queue asks for both to be the present ones.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import types
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

RESULTS = fd_paths.TESTS_OUT / "results.json"
SAME_FIELDS = ("test_set", "table", "net", "parameters", "n_train", "n_select", "n_test", "steps", "batch", "crop", "lr", "seed", "threshold", "select_score", "primary", "threads",
               "loss_first", "loss_last", "k", "draw", "init", "train_ids", "train_source", "select_on", "scored_on", "trained_on", "scored_ids", "fine_tuned_weights_kept",
               "data_source", "threshold_at_end_of_grid", "output_check", "wider_grid", "summary", "per_image")
TEST = "octa500_3m"


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def code_state() -> dict:
    """The SHA-256 of every file that decides a number of a run, and of the queue."""
    return {**fd_plan.code_hashes(), "queue": {"dr_queue.py": fd_plan.sha256_of(fd_paths.HERE / "dr_queue.py")}}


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
        doc["sections"][self.name] = {"checks": self.checks, "code_sha256": code_state(), "ended_utc": utc(),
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
    s.check("fd_guards.py is the first test's file, byte for byte", fd_plan.sha256_of(fd_paths.HERE / "fd_guards.py") == fd_plan.sha256_of(fd_paths.FIRST_CODE / "fd_guards.py"))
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
    refuse.append(paths.OCTA500_3M / "val" / "image" / "10301.bmp")  # a training eye planted in the validation folder
    for n in (1, 21, 22, 30):
        allow.append(paths.GIARRATANO / "original_images" / f"{n}.png")
    allow += [paths.ROSE1 / "SVC" / "train" / "img" / "01.tif", paths.ROSE1 / "SVC" / "train" / "gt" / "30.tif", paths.OCTA500_3M / "train" / "image" / "10301.bmp",
              paths.OCTA500_3M / "val" / "label" / "10450.bmp", fd_paths.TREES / "build" / "weights" / "tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt"]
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
    s.refused("check_scored refuses a test eye among the scored", lambda: g.check_scored(split, val[:-1] + [sample("10451")]), g.GuardError)
    return s.save()


def plan_of(path: Path) -> dict:
    text = path.read_text()
    block = text.split(fd_plan.BEGIN, 1)[1].split(fd_plan.END, 1)[0].strip()
    return json.loads(block.split("\n", 1)[1].rsplit("```", 1)[0])


def plan_section() -> bool:
    import fd_guards as g

    g.install()
    import datasets

    s = Section("plan")
    plan, sha = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    first = plan_of(fd_paths.FIRST_ADDENDUM)
    s.check("the addendum names the three earlier addenda by their present SHA-256",
            plan["first_addendum_sha256"] == fd_plan.sha256_of(fd_paths.FIRST_ADDENDUM) and plan["second_addendum_sha256"] == fd_plan.sha256_of(fd_paths.SECOND_ADDENDUM)
            and plan["third_addendum_sha256"] == fd_plan.sha256_of(fd_paths.THIRD_ADDENDUM))
    s.check("steps, window, batch, the two rates, seed base, threads, the draws and the network are the first test's",
            all(plan[k] == first[k] for k in ("steps", "window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads", "draws", "net", "pretraining_seed")))
    s.check("the two variants are: every arm at 0.002; every arm at 0.0003",
            {n: (v["steps_factor"], v["lr_scratch"], v["lr_pretrained"]) for n, v in plan["variants"].items()} == {"fast": (1, 0.002, 0.002), "slow": (1, 0.0003, 0.0003)})
    s.check("one test, OCTA-500 3 mm; its floor is 0.010, the first test's", plan["tests"] == [TEST] and plan["floors"] == {TEST: 0.01} and first["floors"][TEST] == 0.01)
    s.check("the scored images are the validation part (the first plan's, the guards', the harness's split): 10441 to 10450",
            plan["scored_ids"][TEST] == first["scored_ids"][TEST] == g.real_split(TEST)["val"] == [str(i) for i in range(10441, 10451)])
    ok = all(plan["draw_ids"][TEST][str(k)][d] == first["draw_ids"][TEST][str(k)][d] == datasets.few_label_draw(TEST, k, d) for k in (1, 5, 20) for d in plan["draws"])
    s.check("the k images of every draw are the first plan's and the harness's own draw", ok)
    ids = {i for k in (1, 5, 20) for d in plan["draws"] for i in plan["draw_ids"][TEST][str(k)][d]}
    s.check("every drawn image is of the training part (10301 to 10440), none of the validation or the test part",
            ids <= set(g.sids(TEST, "train")) and not ids & set(g.sids(TEST, "val")) and not ids & set(g.sids(TEST, "test")))
    starts = plan["starts"][TEST]
    shas = []
    recipe = None
    for name, st in starts.items():
        path, rec_path = Path(st["file"]), Path(st["record"])
        ok = path.exists() and rec_path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == st["sha256"]
        rec = json.loads(rec_path.read_text()) if rec_path.exists() else {}
        thr = rec.get("threshold_1") if st["record_kind"] == "tree_check" else rec.get("threshold")
        in_rec = (rec.get("weights") or {}).get("sha256")
        ok = ok and thr == st["zero_threshold"] and rec.get("seed") == st["seed"] == st["training"] - 1 and in_rec in (None, st["sha256"]) and name == f"{st['set']}_s{st['seed']}"
        s.check(f"`{name}`: the saved network is there with the plan's SHA-256; its record is there, of that seed, with the plan's threshold"
                + (" and names the file by the same SHA-256" if in_rec else " (the record names no SHA-256)"), ok)
        shas.append(st["sha256"])
        mine = tuple(rec.get(k) for k in ("steps", "lr", "batch", "crop", "n_train", "n_select", "threads"))
        recipe = recipe or mine
        s.check(f"`{name}`: its record says 2,000 steps at 0.002, batch 4, windows of 96 px, 87 training and 9 threshold pictures, one thread", mine == recipe == (2000, 0.002, 4, 96, 87, 9, 1), str(mine))
    s.check("eight saved networks, no two with the same SHA-256", len(shas) == 8 == len(set(shas)))
    s.check("`earlier_s0` is the file the first test started from (its `g1lumen_units_inner` on OCTA-500)", starts["earlier_s0"]["sha256"] == first["weights_sha256"][TEST]["g1lumen_units_inner"])
    s.check("the sets: U and null with three trainings each (the pair), earlier with two",
            {k: len(v) for k, v in plan["sets"][TEST].items()} == {"U": 3, "null": 3, "earlier": 2} and plan["pair"] == ["null", "U"] and plan["described_beside"] == ["earlier"])
    fp = {}
    for name, st in starts.items():
        fp.setdefault(st["set"], set()).add(json.loads(Path(st["record"]).read_text())["sim_fingerprint"])
    s.check("the trainings of one set were made from one set of pictures (one fingerprint per set), and the three sets are three sets of pictures",
            all(len(v) == 1 for v in fp.values()) and len(set.union(*fp.values())) == 3, str(fp))
    jobs = fd_plan.jobs(plan)
    few = [j for j in jobs if j["kind"] == "few"]
    cells = fd_plan.cells(plan)
    s.check("162 trainings, each cell once", len(few) == 162 == len(cells))
    s.check("for every k and draw of the labelled images: scratch and eight saved networks at both rates (18 cells)",
            all(sum(1 for v, t, k2, d2, i in cells if (k2, d2) == (k, d)) == 18 for k in (1, 5, 20) for d in (0, 1, 2)))
    s.check("every cell has the first test's steps for its k and the rate of its variant, from scratch or from a saved network",
            all(fd_plan.numbers(plan, v, k, i) == (first["steps"][str(k)], 0.002 if v == "fast" else 0.0003) for v, t, k, d, i in cells))
    s.check("the planted cell is training from scratch at 0.002, k = 5, draw 0: a cell of block a5, of the third experiment and of the first test",
            plan["planted"] == [["fast", TEST, 5, 0, "scratch"]] and ["fast", "scratch"] in plan["blocks"][1]["cells"] and plan["blocks"][1]["k"] == 5)
    groups = [b["group"] for b in plan["blocks"]]
    s.check("the order of the blocks is z, a, b, c, and within a group k = 5, 1, 20", groups == ["z"] + ["a"] * 3 + ["b"] * 3 + ["c"] * 3
            and all([b["k"] for b in plan["blocks"] if b["group"] == grp] == [5, 1, 20] for grp in "abc"))
    want = {"a": {"scratch", "U_s0", "U_s1", "null_s0", "null_s1"}, "b": {"earlier_s0", "earlier_s1"}, "c": {"U_s2", "null_s2"}}
    s.check("group a: scratch and s0, s1 of U and null; group b: the earlier set; group c: s2 of U and null; each at both rates",
            all({(v, i) for v, i in map(tuple, b["cells"])} == {(v, i) for i in want[b["group"]] for v in ("fast", "slow")} for b in plan["blocks"] if b["group"] != "z"))
    s.check("block z reads the eight saved networks and nothing else", plan["blocks"][0]["inits"] == list(starts) and len(fd_plan.zero_cells(plan)) == 8)
    planned = sum(plan["planned_seconds"][str(j["k"])] for j in jobs) / 60.0 + plan["planned_seconds"]["0"] / 60.0
    s.check("the planned minutes of all blocks are within the budget of 150", plan["budget_minutes"] == 150 and planned <= plan["budget_minutes"], f"{planned:.1f}")
    import dr_queue

    order = [j["kind"] for j in dr_queue.all_jobs(plan)]
    s.check("the queue's order: planted tests with PyTorch, block z, the planted cell, its comparison, then 161 trainings",
            order[:4] == ["tests", "zero", "few", "compare"] and order[4:] == ["few"] * 161)
    known = plan["known_before"]["zero_label"]
    s.check("the scores with no label that the addendum names are the task's (U 0.8663, 0.8664, 0.8697; null 0.8714, 0.8715, 0.8719; earlier 0.8737, 0.8764)",
            [round(known[n]["dice"], 4) for n in starts] == [0.8663, 0.8664, 0.8697, 0.8714, 0.8715, 0.8719, 0.8737, 0.8764], str([round(known[n]["dice"], 4) for n in starts]))
    return s.save()


def queue_section() -> bool:
    import dr_queue as q

    s = Section("queue")
    py = "/x/eval/venv/bin/python"
    third = [py, "-I", "-B", "/x/eval/few_equal/build/code/fd_queue.py", "--max-jobs", "1", "--no-turn-wait"]
    s.check("the third experiment's queue is a queue with priority (its own script is fd_queue.py)", q.is_priority(third) and q.script_of(third) == "fd_queue.py")
    s.check("the same command with --dry-run is none", not q.is_priority(third + ["--dry-run"]))
    shell = ["/bin/bash", "-c", f"while sleep 5; do tail -1 /x/eval/few_equal/build/logs/queue.log; {py} -I fd_queue.py --dry-run; done"]
    s.check("a shell whose command text names fd_queue.py, python and a queue's log is NO queue with priority and no other queue", not q.is_priority(shell) and not q.is_other_queue(shell))
    s.check("python -c with the name in its text is none", not q.is_priority([py, "-c", "print('fd_queue.py')"]) and not q.is_other_queue([py, "-c", "import dr_queue"]))
    s.check("a Python script of another name that is GIVEN fd_queue.py as an argument, or lies in a folder named queue, is none",
            not q.is_priority([py, "-I", "/x/look.py", "/x/fd_queue.py"]) and not q.is_priority([py, "/x/few/queue/fd_queue.py.txt"]) and not q.is_other_queue([py, "/x/queue/look.py"]))
    s.check("nice -n 5 python ... fd_run_one.py (a job of a queue) is no queue", not q.is_priority([py, "-I", "-B", "/x/fd_run_one.py", "few"]) and not q.is_other_queue([py, "-I", "-B", "/x/fd_run_one.py"]))
    s.check("fe_turns.py, tt_queue.py and v_queue.py are other queues without priority",
            all(q.is_other_queue([py, "-I", "-B", f"/x/{n}"]) and not q.is_priority([py, "-I", "-B", f"/x/{n}"]) for n in ("fe_turns.py", "tt_queue.py", "v_queue.py")))
    s.check("options with a value before the script are passed over (-X dev, -W ignore)", q.script_of([py, "-X", "dev", "-W", "ignore", "-I", "/x/fd_queue.py"]) == "fd_queue.py")
    mine = [py, "-I", "-B", str(fd_paths.HERE / "dr_queue.py")]
    cmd = " ".join(mine)
    s.check("this queue's own command line is taken for another queue by the third experiment's fe_turns.py (it holds queue.py and python, and not fd_queue.py)",
            "queue.py" in cmd and "python" in cmd and "fd_queue.py" not in cmd and q.is_other_queue(mine) and not q.is_priority(mine))
    s.check("and by the third experiment's fd_queue.py (it does not hold the path of that experiment's code)", str(fd_paths.THIRD_CODE) not in cmd)
    job = {"kind": "few", "variant": "slow", "test": TEST, "init": "null_s1", "k": 20, "draw": 2}
    c = q.command(job)
    s.check("a job runs at nice 5 with python -I -B fd_run_one.py, and its command line holds no queue.py", c[:3] == ["nice", "-n", "5"] and c[4:6] == ["-I", "-B"] and c[6].endswith("fd_run_one.py") and "queue.py" not in " ".join(c))
    s.check("the comparison and the tables run at nice 15", q.command({"kind": "compare"})[:3] == ["nice", "-n", "15"] and q.NICE_OTHER == ["nice", "-n", "15"])
    return s.save()


def reproduce_section() -> bool:
    """The planted cell, trained by the queue under this addendum, against the third experiment's and the first test's record of the same cell."""
    s = Section("reproduce")
    plan, sha = fd_plan.load(fd_paths.REAL_ROOT / "addendum.md")
    for variant, test, k, draw, init in plan["planted"]:
        mine = fd_paths.REAL_RUNS / (fd_plan.record_name({"variant": variant, "test": test, "k": k, "draw": draw, "init": init}) + ".json")
        what = f"{test}, k = {k}, draw {draw}, {init} at {'0.002' if variant == 'fast' else '0.0003'}"
        if not mine.exists():
            s.check(f"{what}: this experiment's record exists", False)
            continue
        a = json.loads(mine.read_text())
        for who, theirs in (("the third experiment's", fd_paths.THIRD_RUNS / f"fewequal__{variant}__{test}__unet__k{k}__d{draw}__{init}.json"),
                            ("the first test's", fd_paths.FIRST_RUNS / f"fewdev__{test}__unet__k{k}__d{draw}__{init}.json")):
            if not theirs.exists():
                s.check(f"{what}: {who} record of the cell exists", False, str(theirs))
                continue
            b = json.loads(theirs.read_text())
            differ = [f for f in SAME_FIELDS if a.get(f) != b.get(f)]
            s.check(f"{what}: {len(SAME_FIELDS)} fields are {who} record, number for number (Dice {a['summary']['dice']['mean']:.6f})", not differ, f"differ: {differ}")
            s.check(f"{what}: the rate and the steps are those of {who} cell", (a["lr"], a["steps"]) == (b["lr"], b["steps"]))
            if "losses" in b:
                s.check(f"{what}: the loss of every one of the {a['steps']} steps is {who}", a["losses"] == b["losses"])
        s.check(f"{what}: made under this addendum", a["addendum_sha256"] == sha)
        s.check(f"{what}: the loss of every step is kept", len(a["losses"]) == a["steps"])
    return s.save()


def main() -> int:
    which = sys.argv[1:] or ["guards"]
    ok = True
    for name in which:
        print(f"== {name} ({utc()} UTC)", flush=True)
        ok = {"guards": guards_section, "plan": plan_section, "queue": queue_section, "reproduce": reproduce_section}[name]() and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

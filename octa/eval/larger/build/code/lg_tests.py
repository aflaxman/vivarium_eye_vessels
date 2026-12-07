"""The planted tests of the experiment with a wider network (E35) that need NO PyTorch. They write tests_out/results.json.

    python -I -B lg_tests.py guards     the guard against planted paths, planted samples (also with the draws 3 to 5) and a moved split (needs no addendum)
    python -I -B lg_tests.py plan       the plan block of the addendum against the design, the harness, the earlier plans, the saved networks, the sets and the untrained files
    python -I -B lg_tests.py queue      how the queue knows another queue; its commands and time limits; the cut rule on made-up minutes; the scheduling group left alone
    python -I -B lg_tests.py gate       THE GATE, after its five trainings: run by the queue (design, section 4.8)
    python -I -B lg_tests.py pregate    the stop rule of the wider network's first pre-training: run by the queue

After eval/draws/build/code/dr_tests.py. No file of a test part is opened or listed: the paths of test files are
constructed as text and handed to the guard, which decides on the text (os.path.realpath) and opens nothing. No record
of eval/runs is opened. A section holds the SHA-256 of the code and of the addendum it ran under; the queue asks for
both to be the present ones.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import tempfile
import time
import types
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

RESULTS = fd_paths.TESTS_OUT / "results.json"
TEST = "octa500_3m"
REAL_ADDENDUM = fd_paths.REAL_ROOT / "addendum.md"
# the design's table of the draws of the labelled images (section 4.6), stated here a second time
DESIGN_DRAWS = {0: [10304, 10314, 10360, 10375, 10405], 1: [10301, 10313, 10357, 10395, 10435], 2: [10348, 10353, 10370, 10390, 10405],
                3: [10314, 10357, 10363, 10382, 10431], 4: [10400, 10407, 10409, 10416, 10440], 5: [10306, 10353, 10384, 10421, 10434]}
# the design's table of blocks (section 4.7): group -> (pre-trainings, cells, readings, planned minutes)
DESIGN_BLOCKS = {"G0": (1, 1, 0, 6.8), "P1": (10, 0, 0, 92.0), "Z": (0, 0, 16, 8.0), "A5": (0, 60, 0, 77.0), "L5": (0, 6, 0, 14.3), "A5b": (0, 36, 0, 46.2), "S5q": (0, 48, 0, 61.6),
                 "S5s": (0, 12, 0, 15.4)}
DESIGN_SAVED = {"U_s0": "930f7e7f", "U_s1": "7e0a5730", "N_s0": "cf062420", "N_s1": "918e8beb", "C1_s0": "c9d013eb", "C1_s1": "7a794b8c"}  # the first eight digits the design prints
SAME_FIELDS = ("test_set", "table", "net", "parameters", "n_train", "n_select", "n_test", "steps", "batch", "crop", "lr", "seed", "threshold", "select_score", "primary", "threads",
               "loss_first", "loss_last", "losses", "k", "draw", "train_ids", "select_on", "scored_on", "trained_on", "scored_ids", "fine_tuned_weights_kept",
               "data_source", "threshold_at_end_of_grid", "output_check", "wider_grid", "summary", "per_image")


def utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def code_state() -> dict:
    import lg_queue

    return lg_queue.code_state()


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
                                      "addendum_sha256": fd_plan.sha256_of(REAL_ADDENDUM) if REAL_ADDENDUM.exists() else None}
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
    s.check("fd_guards.py is the first test's file, byte for byte (and the fourth experiment's)",
            fd_plan.sha256_of(fd_paths.HERE / "fd_guards.py") == fd_plan.sha256_of(fd_paths.FIRST_CODE / "fd_guards.py") == fd_plan.sha256_of(fd_paths.FOURTH_CODE / "fd_guards.py"))
    s.check("fd_machine.py is the first test's file, byte for byte", fd_plan.sha256_of(fd_paths.HERE / "fd_machine.py") == fd_plan.sha256_of(fd_paths.FIRST_CODE / "fd_machine.py"))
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
    allow += [paths.OCTA500_3M / "train" / "image" / "10301.bmp", paths.OCTA500_3M / "val" / "label" / "10450.bmp", fd_paths.SET_FOLDERS["C2"] / "images" / "null0000.png",
              fd_paths.UNTRAINED / "untrained__unet_w32__seed7000.pt", fd_paths.TREES / "build" / "weights" / "tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt"]
    allow += [paths.OCTA500_3M / "train" / "image" / f"{i}.bmp" for d in (3, 4, 5) for i in DESIGN_DRAWS[d]]  # the fifteen images of the new draws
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
    s.check(f"check_path allows {len(allow)} paths: training and validation parts (the 15 images of the draws 3 to 5 among them), the second curve set, an untrained file, a saved network",
            n_ok == len(allow), f"{n_ok} allowed")
    g.install()
    import datasets

    for test in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"):
        s.refused(f"datasets.load({test!r}, 'test') is refused after install()", lambda t=test: datasets.load(t, "test"), g.GuardError)
        s.refused(f"guards.load_part({test!r}, 'test') is refused", lambda t=test: g.load_part(t, "test"), g.GuardError)
    s.refused("a set outside the experiment (octa500_6m) is refused", lambda: datasets.load("octa500_6m", "train"), g.GuardError)
    rng = np.random.default_rng(0)

    def sample(sid: str, group: str | None = None, image=None):  # noqa: ANN001, ANN202
        return types.SimpleNamespace(sid=sid, group=group or sid, image=rng.random((8, 8)).astype("float32") if image is None else image)

    split = g.real_split(TEST)
    val = [sample(i) for i in split["val"]]
    s.check("check_run accepts a training image trained on and exactly the validation part scored",
            g.check_run(split, [sample("10301")], val) == {"trained_on": ["10301"], "scored_ids": split["val"]})
    for d in (3, 4, 5):  # the new draws: made-up samples that carry the identifiers of the draw
        ids = [str(i) for i in DESIGN_DRAWS[d]]
        s.check(f"draw {d} of the labelled images ({', '.join(ids)}): check_run accepts its five images with the validation part scored",
                g.check_run(split, [sample(i) for i in ids], val) == {"trained_on": ids, "scored_ids": split["val"]})
        s.refused(f"draw {d} with a VALIDATION eye (10441) in the place of its last image is refused", lambda i=ids: g.check_run(split, [sample(x) for x in i[:-1]] + [sample("10441")], val), g.GuardError)
        s.refused(f"draw {d} with a TEST eye (10451) in the place of its first image is refused", lambda i=ids: g.check_run(split, [sample("10451")] + [sample(x) for x in i[1:]], val), g.GuardError)
        s.refused(f"draw {d} with one of its images twice is refused", lambda i=ids: g.check_run(split, [sample(x) for x in i] + [sample(i[0])], val), g.GuardError)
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
    # a moved split: the guard's own table, the harness's and eval/splits.json must agree. Planted in memory and in a folder of the tests; no real file is changed.
    g.check_splits()
    s.check("check_splits holds on the splits as they are (the guard's table, datasets.SPLITS, eval/splits.json)", True)
    kept = {part: list(v) for part, v in datasets.SPLITS[TEST].items()}
    try:
        datasets.SPLITS[TEST]["val"] = kept["val"] + [kept["test"][0]]  # the first test eye moved into the validation part
        datasets.SPLITS[TEST]["test"] = kept["test"][1:]
        s.refused("a split that moved in the harness's datasets.SPLITS (test eye 10451 into the validation part) is refused by check_splits", g.check_splits, g.GuardError)
    finally:
        datasets.SPLITS[TEST].update(kept)
    real_eval = g.fd_paths.EVAL
    fd_paths.TESTS_OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=str(fd_paths.TESTS_OUT)) as tmp:
        doc = json.loads((real_eval / "splits.json").read_text())
        doc["splits"][TEST]["train"] = doc["splits"][TEST]["train"] + [doc["splits"][TEST]["val"][0]]  # the first validation eye moved into the training part
        doc["splits"][TEST]["val"] = doc["splits"][TEST]["val"][1:]
        (Path(tmp) / "splits.json").write_text(json.dumps(doc))
        try:
            g.fd_paths.EVAL = Path(tmp)
            s.refused("a split that moved in splits.json (validation eye 10441 into the training part; a planted copy of the file) is refused by check_splits", g.check_splits, g.GuardError)
        finally:
            g.fd_paths.EVAL = real_eval
    try:
        g.check_splits()
        s.check("after the planted moves the splits are as before (check_splits holds again)", datasets.SPLITS[TEST] == kept)
    except g.GuardError as exc:
        s.check("after the planted moves the splits are as before (check_splits holds again)", False, str(exc))
    return s.save()


def plan_of(path: Path) -> dict:
    text = path.read_text()
    block = text.split(fd_plan.BEGIN, 1)[1].split(fd_plan.END, 1)[0].strip()
    return json.loads(block.split("\n", 1)[1].rsplit("```", 1)[0])


def plan_section() -> bool:
    import fd_guards as g

    g.install()
    import datasets
    import simset

    import lg_queue as q

    s = Section("plan")
    plan, sha = fd_plan.load(REAL_ADDENDUM)
    fourth, third = plan_of(fd_paths.FOURTH_ADDENDUM), plan_of(fd_paths.THIRD_ADDENDUM)
    s.check("the addendum names the four earlier addenda by their present SHA-256",
            plan["first_addendum_sha256"] == fd_plan.sha256_of(fd_paths.FIRST_ADDENDUM) and plan["second_addendum_sha256"] == fd_plan.sha256_of(fd_paths.SECOND_ADDENDUM)
            and plan["third_addendum_sha256"] == fd_plan.sha256_of(fd_paths.THIRD_ADDENDUM) and plan["fourth_addendum_sha256"] == fd_plan.sha256_of(fd_paths.FOURTH_ADDENDUM))
    s.check("two networks: unet with the widths 16, 32, 64 (118,305 parameters) and unet_w32 with 32, 64, 128 (471,617); both counts are 459 c^2 + 50 c + 1",
            {n: (v["channels"], v["parameters"]) for n, v in plan["nets"].items()} == {"unet": ([16, 32, 64], 118305), "unet_w32": ([32, 64, 128], 471617)}
            and all(459 * v["channels"][0] ** 2 + 50 * v["channels"][0] + 1 == v["parameters"] for v in plan["nets"].values()) and plan["net_order"] == ["unet_w32", "unet"])
    s.check("five labels and no other; 600 steps, windows of 64 px, batch 4, the two rates, seed base 100, one thread: the fourth experiment's numbers (which are the first test's)",
            plan["k"] == 5 and plan["steps"] == {"5": 600} and plan["steps"]["5"] == fourth["steps"]["5"]
            and all(plan[k] == fourth[k] for k in ("window_px", "batch", "lr_scratch", "lr_finetune", "seed_base", "threads")) and plan["threads"] == 1)
    s.check("three variants: fast (every arm at 0.002, 600 steps), slow (every arm at 0.0003, 600 steps), fastlong (0.002, 1,200 steps, training from scratch only)",
            {n: (v["steps_factor"], v["lr_scratch"], v["lr_pretrained"], v["inits"]) for n, v in plan["variants"].items()}
            == {"fast": (1, 0.002, 0.002, "all"), "slow": (1, 0.0003, 0.0003, "all"), "fastlong": (2, 0.002, 0.002, ["scratch"])})
    s.check("one test, OCTA-500 3 mm; its floor is 0.010, the earlier addenda's", plan["tests"] == [TEST] and plan["floors"] == {TEST: 0.01} and fourth["floors"][TEST] == 0.01)
    s.check("the scored images are the validation part (the fourth plan's, the guard's, the harness's split): 10441 to 10450",
            plan["scored_ids"][TEST] == fourth["scored_ids"][TEST] == g.real_split(TEST)["val"] == datasets.SPLITS[TEST]["val"] == [str(i) for i in range(10441, 10451)])
    listed = plan["draw_ids"][TEST]["5"]
    s.check("six draws of the labelled images, 0 to 5, each with five images", plan["draws"] == [0, 1, 2, 3, 4, 5] and len(listed) == 6 and all(len(x) == 5 for x in listed))
    s.check("the images of every draw are the harness's own draw (datasets.few_label_draw) and the design's table",
            all(listed[d] == datasets.few_label_draw(TEST, 5, d) == [str(i) for i in DESIGN_DRAWS[d]] for d in range(6)))
    written = json.loads((fd_paths.EVAL / "splits.json").read_text())["few_label_draws"][TEST]["5"]
    s.check("the draws 0 to 2 are those of eval/splits.json and of the fourth experiment's plan", listed[:3] == written[:3] == fourth["draw_ids"][TEST]["5"])
    ids = [i for x in listed for i in x]
    s.check("every drawn image is of the training part (10301 to 10440), none of the validation or the test part",
            set(ids) <= set(g.sids(TEST, "train")) and not set(ids) & set(g.sids(TEST, "val")) and not set(ids) & set(g.sids(TEST, "test")))
    twice = sorted({i for i in ids if ids.count(i) > 1})
    s.check("four eyes stand in two draws (26 different of 30), as the design says: 10314, 10353, 10357, 10405", len(set(ids)) == 26 and twice == ["10314", "10353", "10357", "10405"], str(twice))
    s.check("the starts: scratch, scratch_b and eight networks (U, N, C1, C2 with the seeds 0 and 1), the same names for both networks",
            plan["inits"] == ["scratch", "scratch_b", "U_s0", "U_s1", "N_s0", "N_s1", "C1_s0", "C1_s1", "C2_s0", "C2_s1"]
            and all(list(plan["starts"][TEST][n]) == plan["inits"][2:] for n in plan["nets"]))
    small, wide = plan["starts"][TEST]["unet"], plan["starts"][TEST]["unet_w32"]
    s.check("small network: six saved networks (U, N, C1) and two to make (C2); wider network: all eight to make",
            [n for n, v in small.items() if v["origin"] == "saved"] == list(DESIGN_SAVED) and [n for n, v in small.items() if v["origin"] == "made"] == ["C2_s0", "C2_s1"]
            and all(v["origin"] == "made" for v in wide.values()))
    earlier = {"U_s0": fourth["starts"][TEST]["U_s0"], "U_s1": fourth["starts"][TEST]["U_s1"], "N_s0": fourth["starts"][TEST]["null_s0"], "N_s1": fourth["starts"][TEST]["null_s1"],
               "C1_s0": third["starts"][TEST]["nullcurves"], "C1_s1": third["starts"][TEST]["nullcurves_t2"]}
    shas = []
    for name in DESIGN_SAVED:
        st = small[name]
        path, rec_path = Path(st["file"]), Path(st["record"])
        outside = (fd_paths.EVAL / "runs").resolve() not in rec_path.resolve().parents
        ok = outside and path.exists() and rec_path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == st["sha256"]
        rec = json.loads(rec_path.read_text()) if ok else {}
        thr = rec.get("threshold_1") if st["record_kind"] == "tree_check" else rec.get("threshold")
        in_rec = (rec.get("weights") or {}).get("sha256")
        ok = ok and thr == st["zero_threshold"] and rec.get("seed") == st["seed"] and in_rec in (None, st["sha256"])
        s.check(f"`{name}` (small network): the saved file is there with the plan's SHA-256 ({st['sha256'][:8]}..., the digits the design prints); its record is there, outside eval/runs, "
                f"of that seed, with the plan's threshold {st['zero_threshold']}" + (" and names the file by the same SHA-256" if in_rec else " (the record names no SHA-256)"),
                ok and st["sha256"].startswith(DESIGN_SAVED[name]))
        s.check(f"`{name}`: SHA-256 and threshold are those of the earlier addendum that used it ({'the fourth' if name[0] in 'UN' else 'the third'})",
                st["sha256"] == earlier[name]["sha256"] and st["zero_threshold"] == earlier[name]["zero_threshold"] and st["seed"] == earlier[name]["seed"])
        want = (2000, 0.002, 4, 96, plan["sim_sets"][st["set"]]["n_train"], plan["sim_sets"][st["set"]]["n_select"], 1)
        mine = tuple(rec.get(k) for k in ("steps", "lr", "batch", "crop", "n_train", "n_select", "threads"))
        s.check(f"`{name}`: its record says 2,000 steps at 0.002, batch 4, windows of 96 px, {want[4]} training and {want[5]} threshold pictures, one thread", mine == want, str(mine))
        if "sim_fingerprint" in rec:
            s.check(f"`{name}`: its record's fingerprint of the simulated set is the plan's for the set {st['set']}", rec["sim_fingerprint"] == plan["sim_sets"][st["set"]]["fingerprint"])
        if st["record_kind"] == "harness_dev":
            s.check(f"`{name}`: its record is a DEVELOPMENT record of the harness (eval/runs_dev, name dev__...; it says no test image was scored)",
                    rec_path.parent.resolve() == fd_paths.DEV_RUNS.resolve() and rec_path.name.startswith("dev__") and "no test image" in str(rec.get("scored_on")))
        shas.append(st["sha256"])
    s.check("six saved networks, no two with the same SHA-256", len(shas) == 6 == len(set(shas)))
    sets = plan["sim_sets"]
    s.check("four simulated sets: U and N of this project (87 + 9 pictures), C1 and C2 random curves (270 + 30), each the first or second draw of its kind",
            {n: (v["kind"], v["draw_of_its_kind"], v["n_train"], v["n_select"]) for n, v in sets.items()}
            == {"U": ("project", 1, 87, 9), "N": ("project", 2, 87, 9), "C1": ("curves", 1, 270, 30), "C2": ("curves", 2, 270, 30)})
    s.check("the folders of the four sets are the design's (U, N: the tree experiment's and its check's; C1: eval/simsets/null_curves; C2: this experiment's sets/null_curves_b)",
            {n: Path(v["folder"]).resolve() for n, v in sets.items()} == {n: p.resolve() for n, p in fd_paths.SET_FOLDERS.items()})
    fps = {n: simset.fingerprint(Path(v["folder"]), "large") for n, v in sets.items()}
    s.check("the fingerprint of every set (pictures and large-vessel labels, the harness's simset.fingerprint) is the plan's now; four different sets",
            fps == {n: v["fingerprint"] for n, v in sets.items()} and len(set(fps.values())) == 4, str(fps))
    c2 = json.loads((fd_paths.SETS / "c2_check.json").read_text())
    meta2 = json.loads((Path(sets["C2"]["folder"]) / "meta.json").read_text())
    s.check("the second curve set: seed 20261204, 300 pictures; its check found no file of pictures or labels shared with the first set (seed 20261203)",
            meta2["seed"] == 20261204 and meta2["n_images"] == 300 and all(c2["checks"].values()) and c2["shared_files"] == {"images": 0, "labels/large": 0}
            and c2["fingerprints_large"]["C2"] == sets["C2"]["fingerprint"])
    import make_null_set

    s.check("the first curve set on disk is what make_null_set makes now for its seed (the harness's own check of its first five pictures); its saved networks' records carry no fingerprint",
            bool(make_null_set.check(Path(sets["C1"]["folder"]))) and json.loads((Path(sets["C1"]["folder"]) / "meta.json").read_text())["seed"] == 20261203)
    design = (fd_paths.EVAL / "e35_design" / "judge" / "design.md")
    text, lines = REAL_ADDENDUM.read_text(), design.read_text().splitlines()

    def body(number: str) -> str:
        a = next(i for i, ln in enumerate(lines) if ln.startswith(f"### {number} "))
        b = next(i for i in range(a + 1, len(lines)) if lines[i].startswith("### ") or lines[i].startswith("## "))
        return "\n".join(lines[a + 1:b]).strip("\n")

    s.check("the addendum names the design by its present SHA-256", plan["design"]["sha256"] == fd_plan.sha256_of(design) and plan["design"]["sha256"] in text)
    for number, what in (("4.9", "THE RULES OF READING"), ("4.1", "the questions"), ("4.10", "what is kept"), ("4.12", "what it should resolve"), ("4.13", "the items of FOR_THE_FINAL_COMPARISON"),
                         ("4.14", "what it cannot say")):
        s.check(f"{what}: section {number} of the design stands in the addendum word for word ({len(body(number))} characters)", len(body(number)) > 300 and body(number) in text)
    pre = plan["pretraining"]
    s.check("the pre-trainings: 2,000 steps at 0.002, batch 4, windows of 96 px, seeds 0 and 1", (pre["steps"], pre["lr"], pre["batch"], pre["window_px"], pre["seeds"]) == (2000, 0.002, 4, 96, [0, 1]))
    p1 = next(b for b in plan["blocks"] if b["group"] == "P1")
    s.check("block P1 in the design's order: the wider network on U_s0, C1_s0, N_s0, C2_s0, U_s1, C1_s1, N_s1, C2_s1, then the small network on C2_s0, C2_s1",
            p1["jobs"] == [[x, sd, "unet_w32"] for sd in (0, 1) for x in ("U", "C1", "N", "C2")] + [["C2", 0, "unet"], ["C2", 1, "unet"]])
    made = {(n, st["set"], st["seed"]) for n in plan["nets"] for st in plan["starts"][TEST][n].values() if st["origin"] == "made"}
    s.check("every start that is to be made has its pre-training in block P1, and P1 makes nothing else", made == {(n, x, sd) for x, sd, n in p1["jobs"]} and len(made) == 10)
    un = plan["untrained"]
    manifest = {(r["start"], r["net"], r["draw"]): r for r in json.loads((fd_paths.UNTRAINED / "manifest.json").read_text())["files"]}
    files = [(kind, net, int(d), u) for net, kinds in un.items() for kind, by in kinds.items() for d, u in by.items()]
    ok = all(Path(u["file"]).exists() and hashlib.sha256(Path(u["file"]).read_bytes()).hexdigest() == u["sha256"] == manifest[(kind, net, d)]["sha256"] for kind, net, d, u in files)
    s.check("13 untrained files, each there with the plan's SHA-256: scratch_b for both networks and the six draws, and the gate's file for the small network",
            ok and len(files) == 13 and len({u["sha256"] for *_, u in files}) == 13
            and {(k, n, d) for k, n, d, _ in files} == {("scratch_b", n, d) for n in plan["nets"] for d in range(6)} | {("scratch_as_file", "unet", 0)})
    s.check("the seed of every scratch_b file is 7000 + draw; the gate's file has the seed 100 (= 100 + draw 0, the harness's own seed of that cell)",
            all(u["seed"] == (7000 + d if kind == "scratch_b" else 100) for kind, net, d, u in files))
    s.check("by the manifest of their making every scratch_b file differs from the native initialisation of its draw in all 11 convolutions, and the gate's file in none",
            all(manifest[(k, n, d)]["convolutions_that_differ_from_the_native_initialisation"] == (11 if k == "scratch_b" else 0) and manifest[(k, n, d)]["holds"] for k, n, d, _ in files))
    jobs = fd_plan.jobs(plan)
    few, pres = [j for j in jobs if j["kind"] == "few"], [j for j in jobs if j["kind"] == "pre"]
    cells = fd_plan.cells(plan)
    s.check("174 trainings: 11 pre-trainings and 163 on real labels, each once", len(pres) == 11 and len(few) == 163 == len(cells) and len({j["id"] for j in jobs}) == len(jobs))
    table = {r["group"]: r for r in fd_plan.block_table(plan)}
    s.check("the blocks in the design's order: G0, P1, Z, A5, L5, A5b, S5q, S5s", [b["group"] for b in plan["blocks"]] == list(DESIGN_BLOCKS))
    for grp, (n_pre, n_cells, n_read, minutes) in DESIGN_BLOCKS.items():
        r = table[grp]
        s.check(f"block {grp}: {n_pre} pre-trainings, {n_cells} cells, {n_read} readings, {minutes} planned minutes, as the design's table",
                (r["pretrainings"], r["cells"], r["readings"]) == (n_pre, n_cells, n_read) and abs(r["planned_s"] / 60.0 - minutes) < 0.06, f"{r}")
    total = sum(r["planned_s"] for r in table.values()) / 60.0
    s.check("the planned minutes of all blocks are 321.3 (321.25) of a budget of 360", abs(total - 321.25) < 1e-9 and plan["budget_minutes"] == 360, f"{total}")
    ps = plan["planned_seconds"]
    s.check("planned seconds per job: small cell 46, with twice the steps 80, small pre-training 240; wider cell 108, with twice the steps 205, wider pre-training 630",
            (ps["cell"], ps["cell_fastlong"], ps["pre"]) == ({"unet": 46, "unet_w32": 108}, {"unet": 80, "unet_w32": 205}, {"unet": 240, "unet_w32": 630}))
    tl = plan["time_limit_s"]
    s.check("time limits per kind of job: a cell 600 s, a cell with twice the steps 1,200 s, a pre-training 1,800 s, the readings of one network 1,200 s, the planted tests 900 s; "
            "each at least twice the planned seconds of its kind",
            (tl["cell"], tl["cell_fastlong"], tl["pre"], tl["zero"], tl["tests"]) == (600, 1200, 1800, 1200, 900) and all(j["limit_s"] >= 2 * j["planned_s"] for j in jobs))
    gate = plan["blocks"][0]
    s.check("the gate (G0): small scratch, fast, draw 0; the same cell from the untrained file; the small network on U with seed 0 again; wider scratch and scratch_b, fast, draw 0",
            gate["kind"] == "gate" and gate["jobs"] == [{"kind": "few", "variant": "fast", "draw": 0, "init": "scratch", "net": "unet"},
                                                        {"kind": "few", "variant": "fast", "draw": 0, "init": "scratch_as_file", "net": "unet"},
                                                        {"kind": "pre", "set": "U", "seed": 0, "net": "unet"},
                                                        {"kind": "few", "variant": "fast", "draw": 0, "init": "scratch", "net": "unet_w32"},
                                                        {"kind": "few", "variant": "fast", "draw": 0, "init": "scratch_b", "net": "unet_w32"}])
    gt = plan["gate"]
    s.check("the gate's limits: 0.45 for the end loss of a wide from-scratch cell, 0.31 for the end loss of the first wide pre-training (U, seed 0); the small pre-training must be the file 930f7e7f...",
            gt["scratch_loss_last_max"] == 0.45 and gt["pretraining_loss_last_max"] == 0.31 and gt["first_wide_pretraining"] == ["U", 0, "unet_w32"]
            and gt["pretraining_check"] == {"set": "U", "seed": 0, "net": "unet", "sha256": small["U_s0"]["sha256"]} and Path(gt["planted_cell_record"]).exists()
            and Path(gt["planted_cell_record"]).parent.resolve() == fd_paths.FOURTH_RUNS.resolve())

    def arms(group: str) -> set:
        return {(j["variant"], j["init"], j["net"], j["draw"]) for j in jobs if j["counted_in"] == next(b["name"] for b in plan["blocks"] if b["group"] == group) and j["kind"] == "few"}

    both, eight = ("unet_w32", "unet"), plan["inits"][2:]
    s.check("A5: fast, draws 0 to 2, both networks: scratch, scratch_b and the eight starts",
            arms("A5") == {("fast", i, n, d) for i in plan["inits"] for n in both for d in (0, 1, 2)})
    s.check("L5: fastlong, draws 0 to 2, both networks: scratch", arms("L5") == {("fastlong", "scratch", n, d) for n in both for d in (0, 1, 2)})
    s.check("A5b: fast, draws 3 to 5, both networks: scratch, scratch_b, U_s0, U_s1, N_s0, N_s1",
            arms("A5b") == {("fast", i, n, d) for i in ("scratch", "scratch_b", "U_s0", "U_s1", "N_s0", "N_s1") for n in both for d in (3, 4, 5)})
    s.check("S5q: slow, draws 0 to 2, both networks: the eight starts", arms("S5q") == {("slow", i, n, d) for i in eight for n in both for d in (0, 1, 2)})
    s.check("S5s: slow, draws 0 to 2, both networks: scratch, scratch_b", arms("S5s") == {("slow", i, n, d) for i in ("scratch", "scratch_b") for n in both for d in (0, 1, 2)})
    s.check("every cell has 600 steps (1,200 with twice the steps) and the rate of its variant; the draws 3 to 5 stand in block A5b alone",
            all(fd_plan.numbers(plan, v, k, i) == ((1200 if v == "fastlong" else 600), (0.0003 if v == "slow" else 0.002)) for v, t, k, d, i, n in cells)
            and {j["counted_in"].split(":")[0] for j in few if j["draw"] in (3, 4, 5)} == {"A5b"})
    in_gate = {(j["variant"], j["init"], j["net"], j["draw"]) for j in jobs if j["block"] == gate["name"] and j["kind"] == "few"}
    in_order = True
    for blk in plan["blocks"]:
        if blk.get("kind", "few") != "few":
            continue
        expect = [(v, i, n, d) for d in blk["draws"] for v, i in blk["cells"] for n in blk["nets"]]
        actual = [(j["variant"], j["init"], j["net"], j["draw"]) for j in jobs if j["block"] == blk["name"]]
        in_order = in_order and blk["nets"] == ["unet_w32", "unet"] and actual == [e for e in expect if e not in in_gate]
    s.check("within a block draw by draw, the cells of one draw together, and the wider and the small network of a cell side by side (the wider first); the gate's cells are not run twice", in_order)
    z = next(b for b in plan["blocks"] if b["group"] == "Z")
    s.check("block Z reads the eight networks of each size and nothing else (16 readings, two jobs)", z["inits"] == eight and z["nets"] == list(both) and len(fd_plan.zero_cells(plan)) == 16)
    ma = plan["made_again"]
    again = [(v, d, i) for v in ma["variants"] for d in ma["draws"] for i in ma["records"][TEST]]
    paths_ = [Path(ma["records"][TEST][i]["folder"]) / (ma["records"][TEST][i]["name"].format(variant=v, draw=d) + ".json") for v, d, i in again]
    s.check("42 cells of the small network are cells that the third or fourth experiment holds (scratch, U_s0, U_s1, N_s0, N_s1, C1_s0, C1_s1; fast and slow; draws 0 to 2); "
            "every one of those records is there, none of them in eval/runs",
            ma["net"] == "unet" and ma["draws"] == [0, 1, 2] and ma["variants"] == ["fast", "slow"] and list(ma["records"][TEST]) == ["scratch", "U_s0", "U_s1", "N_s0", "N_s1", "C1_s0", "C1_s1"]
            and len(paths_) == 42 and all(p.exists() and p.parent.resolve() in (fd_paths.FOURTH_RUNS.resolve(), fd_paths.THIRD_RUNS.resolve()) for p in paths_)
            and all(("fast" if v == "fast" else "slow", TEST, 5, d, i, "unet") in cells for v, d, i in again))
    rd = plan["reading"]
    s.check("the numbers of the rules of reading: t = 2.571, 2.776, 3.182, 4.303 for six, five, four, three draws; floor 0.010; trained out below 0.005",
            rd["t"] == {"6": 2.571, "5": 2.776, "4": 3.182, "3": 4.303} and rd["floor"] == 0.010 and rd["trained_out_below"] == 0.005)
    order = [(j["kind"], j.get("section")) for j in q.all_jobs(plan)]
    s.check("the queue's order: the planted tests with PyTorch, the gate's five trainings, the gate's check; the first wide pre-training, its stop rule, nine pre-trainings; two jobs of readings; 159 cells",
            order[:7] == [("tests", None), ("few", None), ("few", None), ("pre", None), ("few", None), ("few", None), ("compare", "gate")]
            and order[7:9] == [("pre", None), ("compare", "pregate")] and order[9:18] == [("pre", None)] * 9 and order[18:20] == [("zero", None)] * 2 and order[20:] == [("few", None)] * 159)
    known = plan.get("known_before", {})
    s.check("the plan block repeats what was known before (the small network's gain per draw at five labels and 0.002: +0.0140, +0.0231, +0.0261)",
            known.get("small_network_gain_per_draw_fast_k5") == [0.0140, 0.0231, 0.0261])
    return s.save()


def queue_section() -> bool:
    import lg_queue as q

    s = Section("queue")
    py = "/x/eval/venv/bin/python"
    third = [py, "-I", "-B", "/x/eval/few_equal/build/code/fd_queue.py", "--max-jobs", "1", "--no-turn-wait"]
    s.check("the third experiment's queue is a queue with priority (its own script is fd_queue.py)", q.is_priority(third) and q.script_of(third) == "fd_queue.py")
    s.check("the same command with --dry-run is none", not q.is_priority(third + ["--dry-run"]))
    shell = ["/bin/bash", "-c", f"while sleep 5; do tail -1 /x/eval/larger/build/logs/queue.log; {py} -I lg_queue.py --dry-run; done"]
    s.check("a shell whose command text names a queue's script, python and a queue's log is NO queue with priority and no other queue", not q.is_priority(shell) and not q.is_other_queue(shell))
    s.check("python -c with the name in its text is none", not q.is_priority([py, "-c", "print('fd_queue.py')"]) and not q.is_other_queue([py, "-c", "import lg_queue"]))
    s.check("a Python script of another name that is GIVEN a queue's script as an argument, or lies in a folder named queue, is none",
            not q.is_priority([py, "-I", "/x/look.py", "/x/fd_queue.py"]) and not q.is_other_queue([py, "/x/queue/look.py"]) and not q.is_other_queue([py, "-I", "/x/lg_tests.py", "queue"]))
    s.check("a job of a queue (fd_run_one.py) is no queue", not q.is_priority([py, "-I", "-B", "/x/fd_run_one.py", "few"]) and not q.is_other_queue([py, "-I", "-B", "/x/fd_run_one.py"]))
    s.check("dr_queue.py, tt_queue.py and fe_turns.py are other queues without priority",
            all(q.is_other_queue([py, "-I", "-B", f"/x/{n}"]) and not q.is_priority([py, "-I", "-B", f"/x/{n}"]) for n in ("dr_queue.py", "tt_queue.py", "fe_turns.py")))
    s.check("options with a value before the script are passed over (-X dev, -W ignore)", q.script_of([py, "-X", "dev", "-W", "ignore", "-I", "/x/fd_queue.py"]) == "fd_queue.py")
    mine = [py, "-I", "-B", str(fd_paths.HERE / "lg_queue.py")]
    s.check("this queue's own command line is another queue to every queue that looks as this one does (its script ends in queue.py), with and without --gate",
            q.is_other_queue(mine) and q.is_other_queue(mine + ["--gate"]) and not q.is_priority(mine) and not q.is_other_queue(mine + ["--dry-run"]))
    few = {"kind": "few", "variant": "slow", "test": TEST, "init": "C2_s1", "k": 5, "draw": 2, "net": "unet_w32"}
    c = q.command(few)
    s.check("a cell runs at nice 5 with python -I -B fd_run_one.py few --net ...; its command line holds no queue.py",
            c[:3] == ["nice", "-n", "5"] and c[4:6] == ["-I", "-B"] and c[6].endswith("fd_run_one.py") and c[7:] == ["few", "--net", "unet_w32", "--test", TEST, "--variant", "slow", "--init", "C2_s1",
                                                                                                                "--k", "5", "--draw", "2"] and "queue.py" not in " ".join(c))
    c = q.command({"kind": "pre", "test": TEST, "set": "U", "seed": 0, "net": "unet", "check": True})
    s.check("a pre-training runs at nice 5 as fd_run_one.py pre --net ... --set ... --seed ... (--check for the gate's)", c[:3] == ["nice", "-n", "5"]
            and c[7:] == ["pre", "--net", "unet", "--test", TEST, "--set", "U", "--seed", "0", "--check"]
            and q.command({"kind": "pre", "test": TEST, "set": "C2", "seed": 1, "net": "unet_w32", "check": False})[7:] == ["pre", "--net", "unet_w32", "--test", TEST, "--set", "C2", "--seed", "1"])
    s.check("the checks without PyTorch (the gate's, the stop rule of the first wide pre-training) and the tables run at nice 15",
            q.command({"kind": "compare", "section": "gate"})[:3] == ["nice", "-n", "15"] and q.command({"kind": "compare", "section": "pregate"})[-1] == "pregate" and q.NICE_OTHER == ["nice", "-n", "15"])
    src = (fd_paths.HERE / "lg_queue.py").read_text()
    lines = [ln for ln in src.splitlines() if "Path('/proc/self/autogroup')" in ln or 'Path("/proc/self/autogroup")' in ln]
    s.check("the queue writes nothing into /proc/self/autogroup: the one line of its code that opens the file reads it", len(lines) == 1 and "read_text()" in lines[0] and "write_text" not in lines[0]
            and "autogroup').write" not in src and 'autogroup").write' not in src and "AUTOGROUP_NICE" not in src and "--no-group-weight" not in src, str(lines)[:200])
    if REAL_ADDENDUM.exists():
        plan, _ = fd_plan.load(REAL_ADDENDUM)
        todo = q.all_jobs(plan)
        names = [b["name"] for b in plan["blocks"]]
        s.check("a job is ended after the time limit of its kind: the queue hands run() the job's own limit (600, 1,200 or 1,800 s)",
                {j["limit_s"] for j in todo if j["kind"] == "few"} == {600.0, 1200.0} and {j["limit_s"] for j in todo if j["kind"] == "pre"} == {1800.0}
                and {j["limit_s"] for j in todo if j["kind"] == "zero"} == {1200.0} and "limit_s=job[\"limit_s\"]" in src)
        s.check("the cut on the edge: 300 min spent and 60 min planned are not over a budget of 360; one second more is", not q.over_budget(300 * 60.0, 60 * 60.0, 360) and q.over_budget(300 * 60.0 + 1, 60 * 60.0, 360))
        got = {f: q.simulate_cut(plan, todo, lambda j, f=f: f * j["planned_s"]) for f in (1.0, 1.15, 1.4, 2.0, 5.0)}
        s.check("made-up minutes, every job as planned: nothing is cut and 321.25 minutes are spent", got[1.0]["cut"] == [] and abs(got[1.0]["spent_min"] - 321.25) < 1e-9, str(got[1.0]))
        s.check("made-up minutes, every job 15 % over its plan (the fourth experiment's history): the last block alone is cut (S5s, training from scratch at 0.0003)",
                got[1.15]["cut"] == names[-1:] and names[-1].startswith("S5s"), str(got[1.15]["cut"]))
        s.check("made-up minutes, every job 40 % over: the last two blocks are cut (S5q and S5s: everything at 0.0003); Q1 (to A5b) is whole",
                got[1.4]["cut"] == names[-2:] and names[-2].startswith("S5q"), str(got[1.4]["cut"]))
        s.check("made-up minutes, twice and five times the plan: more is cut, and what is cut is always whole blocks from the end of the order",
                all(got[f]["cut"] == names[len(got[f]["run"]):] and got[f]["run"] == names[:len(got[f]["run"])] for f in got) and len(got[5.0]["cut"]) > len(got[2.0]["cut"]) > len(got[1.4]["cut"]),
                str({f: len(v["cut"]) for f, v in got.items()}))
        slow_gate = q.simulate_cut(plan, todo, lambda j: 60.0 * 400 if j["kind"] == "tests" else j["planned_s"])
        s.check("made-up minutes, one job that eats the whole budget: every block after it is cut, none is run out of order", slow_gate["run"] == names[:1] and slow_gate["cut"] == names[1:])
    return s.save()


def _record(name: str) -> dict | None:
    path = fd_paths.REAL_RUNS / f"{name}.json"
    return json.loads(path.read_text()) if path.exists() else None


def archive_entries(path: Path) -> dict[str, str]:
    """The SHA-256 of every entry of a file that torch.save wrote, under the entry's path WITHOUT its first folder. torch.save names
    that folder after the file, so one network saved under two file names gives two files of different bytes with the same entries."""
    with zipfile.ZipFile(path) as z:
        return {name.split("/", 1)[1]: hashlib.sha256(z.read(name)).hexdigest() for name in z.namelist()}


def gate_section() -> bool:
    """THE GATE (design, section 4.8): all on training-side numbers and on records made again; none on a validation score of the wider network."""
    s = Section("gate")
    plan, sha = fd_plan.load(REAL_ADDENDUM)
    gt = plan["gate"]

    def cell(init: str, net: str) -> dict | None:
        return _record(fd_plan.record_name({"variant": "fast", "test": TEST, "k": 5, "draw": 0, "init": init, "net": net}))

    small = cell("scratch", "unet")
    s.check("the small from-scratch cell (fast, draw 0) has its record, made under this addendum", small is not None and small.get("addendum_sha256") == sha)
    if small is not None:
        theirs = json.loads(Path(gt["planted_cell_record"]).read_text())
        differ = [f for f in SAME_FIELDS if small.get(f) != theirs.get(f)]
        s.check(f"it is the fourth experiment's record of that cell again: {len(SAME_FIELDS)} fields number for number (the loss of every one of the 600 steps, the threshold, "
                "the scores of every validation eye on both grids)", not differ and len(small["losses"]) == 600, f"differ: {differ}")
        s.check("the cell's own comparison when it was written says the same (made_again: equal)", bool((small.get("made_again") or {}).get("equal")))
        s.check("its kept counts give its Dice again and hold 103 thresholds for 10 scored and 5 trained images",
                len(small["counts"]["thresholds"]) == 103 and len(small["counts"]["scored"]) == 10 and len(small["counts"]["trained"]) == 5
                and small["counts"]["check"]["largest_difference_of_dice_to_the_record_at_its_threshold"] <= 1e-12)
    asfile = cell("scratch_as_file", "unet")
    s.check("the same cell from the untrained file built under the seed 100 has its record", asfile is not None and asfile.get("addendum_sha256") == sha)
    if asfile is not None and small is not None:
        differ = [f for f in SAME_FIELDS + ("variant", "steps_factor") if asfile.get(f) != small.get(f)]
        same_counts = all(asfile["counts"][k] == small["counts"][k] for k in ("thresholds", "scored", "trained"))
        s.check("it is the record of the harness's own from-scratch training again, number for number, and count for count: handing an untrained network in as a file changes nothing but the weights",
                not differ and same_counts and asfile["init_weights"]["sha256"] == plan["untrained"]["unet"]["scratch_as_file"]["0"]["sha256"], f"differ: {differ}; counts equal: {same_counts}")
    name = fd_plan.pre_name(TEST, "unet", "U", 0, check=True)
    pre, file = _record(name), fd_paths.REAL_ROOT / "weights" / f"{name}.pt"
    s.check("the small network pre-trained on U with seed 0 by this experiment's route has its record and its file", pre is not None and file.exists() and pre.get("addendum_sha256") == sha)
    if pre is not None and file.exists():
        got = hashlib.sha256(file.read_bytes()).hexdigest()
        saved = Path(plan["starts"][TEST]["unet"]["U_s0"]["file"])
        s.check(f"the file is the one its record names, and the saved file it is held against has the plan's SHA-256 ({gt['pretraining_check']['sha256'][:8]}...)",
                got == pre["weights"]["sha256"] and hashlib.sha256(saved.read_bytes()).hexdigest() == gt["pretraining_check"]["sha256"] == plan["starts"][TEST]["unet"]["U_s0"]["sha256"], got)
        mine, saved_entries = archive_entries(file), archive_entries(saved)
        other = sorted(k for k in set(mine) | set(saved_entries) if mine.get(k) != saved_entries.get(k))
        s.check(f"the network is the saved network bit for bit: each of the {len(saved_entries)} entries of the saved file's archive (the pickled structure, every tensor, the version and "
                "byte-order entries) has the same bytes in this file; the two files cannot have one SHA-256, because torch.save writes the name of the file into the path of every entry",
                not other and len(mine) == len(saved_entries) > 0, f"entries that differ: {other[:6]}")
        old = json.loads(Path(plan["starts"][TEST]["unet"]["U_s0"]["record"]).read_text())
        rows = {r["sid"]: r for r in old["per_image"]}
        worst = max(abs(v - rows[r["sid"]][k]) for r in pre["per_image"] for k, v in r.items() if k != "sid")
        s.check("its record has the saved network's threshold, both mean losses and the scores of the ten validation eyes (to 1e-9)",
                pre["threshold"] == old["threshold"] and pre["loss_first"] == old["loss_first"] and pre["loss_last"] == old["loss_last"] and worst <= 1e-9, f"largest difference {worst}")
    for init in ("scratch", "scratch_b"):
        r = cell(init, "unet_w32")
        s.check(f"the wider `{init}` cell (fast, draw 0) has its record, made under this addendum, with 471,617 parameters", r is not None and r.get("addendum_sha256") == sha and r.get("parameters") == 471617)
        if r is not None:
            finite = not r["loss_not_finite"] and all(isinstance(x, float) and math.isfinite(x) for x in r["losses"]) and len(r["losses"]) == 600
            s.check(f"wider `{init}`: every one of its 600 losses is finite", finite)
            s.check(f"wider `{init}`: no ceiling by the record's own check", not r["output_check"]["ceiling"], str(r["output_check"]["mean_share_of_pixels_at_the_highest_output"]))
            s.check(f"wider `{init}`: the mean loss of its last 50 steps is {r['loss_last']:.4f}, at most {gt['scratch_loss_last_max']}", finite and r["loss_last"] <= gt["scratch_loss_last_max"])
    return s.save()


def pregate_section() -> bool:
    """The stop rule of the wider network's first pre-training (design, section 4.8): a training loss, no validation score."""
    s = Section("pregate")
    plan, sha = fd_plan.load(REAL_ADDENDUM)
    gt = plan["gate"]
    set_, seed, net = gt["first_wide_pretraining"]
    name = fd_plan.pre_name(TEST, net, set_, seed)
    r, file = _record(name), fd_paths.REAL_ROOT / "weights" / f"{name}.pt"
    s.check(f"the wider network's first pre-training ({set_}, seed {seed}) has its record and its file, made under this addendum, with 471,617 parameters and 2,000 steps",
            r is not None and file.exists() and r.get("addendum_sha256") == sha and r.get("parameters") == 471617 and r.get("steps") == 2000
            and hashlib.sha256(file.read_bytes()).hexdigest() == r["weights"]["sha256"])
    if r is not None:
        finite = not r["loss_not_finite"] and all(isinstance(x, float) and math.isfinite(x) for x in r["losses"])
        s.check("every one of its losses is finite", finite)
        s.check(f"the mean loss of its last 50 steps is {r['loss_last']:.4f}, at most {gt['pretraining_loss_last_max']} (the small network ends at 0.256 on U)", finite and r["loss_last"] <= gt["pretraining_loss_last_max"])
    return s.save()


def main() -> int:
    which = sys.argv[1:] or ["guards"]
    ok = True
    for name in which:
        print(f"== {name} ({utc()} UTC)", flush=True)
        ok = {"guards": guards_section, "plan": plan_section, "queue": queue_section, "gate": gate_section, "pregate": pregate_section}[name]() and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

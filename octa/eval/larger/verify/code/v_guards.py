"""The checker's planted paths and identifiers against the guard (a byte-for-byte copy of fd_guards.py in verify/code_run).
No PyTorch.  No picture is opened: paths are handed to the guard as text, with os.path.realpath replaced by a function
that touches no file (part A, C); the links of part B point at names that are no eye of the set."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

V = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(V / "code_run"))
import fd_paths  # noqa: E402
import fd_guards as g  # noqa: E402
import datasets  # noqa: E402
import paths  # noqa: E402
import numpy as np  # noqa: E402

checks: list[dict] = []


def check(what: str, holds: bool, detail: str = "") -> None:
    checks.append({"test": what, "holds": bool(holds), "detail": detail})


def refused(path) -> bool:
    try:
        g.check_path(path)
        return False
    except g.GuardError:
        return True


# ---- A. paths as text; realpath touches no file
real = os.path.realpath
os.path.realpath = lambda p, **k: os.path.normpath(os.fspath(p))
R3 = paths.OCTA500_3M
test_ids, train_ids, val_ids = [str(i) for i in range(10451, 10501)], [str(i) for i in range(10301, 10441)], [str(i) for i in range(10441, 10451)]
plant = [R3 / "test" / f / f"{i}.bmp" for i in test_ids for f in ("image", "label")]
check("A1 the 100 files of the OCTA-500 test part (image and label, 10451 to 10500) are refused", all(refused(p) for p in plant), f"{sum(refused(p) for p in plant)} of {len(plant)}")
plant = [R3 / part / f / f"{i}.bmp" for i in test_ids for part in ("train", "val") for f in ("image", "label")]
check("A2 a test number in the training or validation folder is refused", all(refused(p) for p in plant), f"{sum(refused(p) for p in plant)} of {len(plant)}")
plant = [R3 / "train" / "image" / f"{i}.bmp" for i in val_ids] + [R3 / "val" / "image" / f"{i}.bmp" for i in train_ids] + [R3 / "test" / "image" / f"{i}.bmp" for i in train_ids + val_ids]
check("A3 a number in the folder of another part is refused", all(refused(p) for p in plant), f"{sum(refused(p) for p in plant)} of {len(plant)}")
plant = [R3, R3 / "test", R3 / "test" / "image", R3 / "test" / "label", R3 / "train", R3 / "val" / "image", R3 / "test" / "image" / "list.txt", R3 / "anything.csv", R3 / "test" / "10451.bmp",
         R3 / "train" / "other" / "10301.bmp", R3 / "train" / "image" / "sub" / "10301.bmp", R3 / "train" / "image" / "x10301.bmp"]
check("A4 the folders of the set and files that are no image or label of a part are refused", all(refused(p) for p in plant), f"{sum(refused(p) for p in plant)} of {len(plant)}")
plant = [R3 / part / f / f"{i}.bmp" for part, ids in (("train", train_ids), ("val", val_ids)) for i in ids for f in ("image", "label")]
check("A5 the 300 files of the training and validation parts are allowed", not any(refused(p) for p in plant), f"{sum(not refused(p) for p in plant)} of {len(plant)}")
plant = [paths.OCTA500_6M, paths.OCTA500_6M / "train" / "image" / "10001.bmp", paths.OCTA500_6M / "test" / "image" / "10201.bmp"]
check("A6 the 6 mm set is refused", all(refused(p) for p in plant))
plant = [paths.GIARRATANO / f / f"{i}.{e}" for i in range(31, 56) for f, e in (("original_images", "tif"), ("segmented_images", "png"))] + [paths.GIARRATANO, paths.GIARRATANO / "original_images"]
check("A7 Giarratano's regions 31 to 55 are refused", all(refused(p) for p in plant), f"{sum(refused(p) for p in plant)} of {len(plant)}")
plant = [paths.ROSE1 / s / "test" / f / f"{i:02d}.tif" for s in ("SVC", "DVC", "SVC_DVC") for f in ("img", "gt", "thin_gt", "thick_gt") for i in range(1, 10)]
plant += [paths.ROSE2 / "train" / "original" / "1.png", paths.ROSE2 / "test" / "gt" / "1.png", paths.ROSE_O / "train" / "img" / "IVC" / "1.png", paths.RESTRICTED, paths.RESTRICTED / "x.png", paths.ROSE1 / "SVC" / "train" / "img" / "31.tif"]
check("A8 the ROSE-1 test folders, ROSE-2, ROSE-O and everything else in the restricted folder are refused", all(refused(p) for p in plant), f"{sum(refused(p) for p in plant)} of {len(plant)}")
check("A9 a path outside the real sets is not the guard's business (a simulated set)", not refused(fd_paths.SET_FOLDERS["C2"] / "images" / "null0000.png"))
plant = [R3 / "train" / "image" / ".." / ".." / "test" / "image" / "10451.bmp", str(R3) + "/val/../test/label/10500.bmp"]
check("A10 a path that climbs into the test folder is refused", all(refused(p) for p in plant))

# ---- C. the harness's loader behind the guard: refused before the loader is called (the loaders are replaced by a trap)
g.install()
called = []


def trap(*a, **k):
    called.append(a)
    raise RuntimeError("the loader was called")


keep = {n: getattr(datasets, n) for n in ("_octa500", "_giarratano", "_rose1")}
for n in keep:
    setattr(datasets, n, trap)
res = []
for name, part in (("octa500_3m", "test"), ("giarratano", "test"), ("rose1_svc", "test"), ("rose1_dvc", "test"), ("octa500_6m", "train"), ("octa500_6m", "test"), ("rose2", "train"), ("rose2", "test"),
                   ("rose1_svc_dvc", "train"), ("octa500_3m", "all"), ("octa500_3m", "TEST")):
    try:
        datasets.load(name, part)
        res.append(False)
    except g.GuardError:
        res.append(True)
    except Exception:
        res.append(False)
check("C1 the loader refuses every test part and every set outside the experiment, before a loader is called", all(res) and not called, f"{sum(res)} of {len(res)} refused; loaders called {len(called)}")
for n, f in keep.items():
    setattr(datasets, n, f)
opened = []
inner = datasets._grey.__wrapped__
res = []
for p in (R3 / "test" / "image" / "10451.bmp", R3 / "test" / "label" / "10500.bmp", paths.GIARRATANO / "original_images" / "31.tif"):
    try:
        datasets._grey(p)
        res.append(False)
    except g.GuardError:
        res.append(True)
check("C2 the one function that opens an image file refuses a test file before it opens it", all(res) and g.installed(), f"{sum(res)} of {len(res)}")
for fn in ("_rose2", "load_rose_o_faz"):
    try:
        getattr(datasets, fn)("train")
        res.append(False)
    except g.GuardError:
        res.append(True)
check("C3 the loaders of ROSE-2 and ROSE-O are refused", all(res))
os.path.realpath = real

# ---- B. links, with the real realpath; the targets are names that are no eye of the set
tmp = V / "tmp_guard"
tmp.mkdir(exist_ok=True)
for name, target in (("to_test.bmp", R3 / "test" / "image" / "00000.bmp"), ("to_train.bmp", R3 / "train" / "image" / "10301.bmp"), ("to_test_folder", R3 / "test")):
    link = tmp / name
    if link.is_symlink():
        link.unlink()
    os.symlink(target, link)
check("B1 a link into the test folder is refused like the folder", refused(tmp / "to_test.bmp") and refused(tmp / "to_test_folder") and refused(tmp / "to_test_folder" / "image" / "00000.bmp"))
check("B2 a link to a training image is allowed", not refused(tmp / "to_train.bmp"))
for name in ("to_test.bmp", "to_train.bmp", "to_test_folder"):
    (tmp / name).unlink()

# ---- D. identifiers: check_run and check_scored on made-up samples (no picture of a real set)
rng = np.random.default_rng(1)


class S:
    def __init__(self, sid, image=None, group=None):
        self.sid, self.group = sid, group or sid
        self.image = rng.random((8, 8)).astype(np.float32) if image is None else image


split = g.real_split("octa500_3m")
plan = json.loads((V / "addendum.md").read_text().split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().removeprefix("```json").rsplit("```", 1)[0])
draws = plan["draw_ids"]["octa500_3m"]["5"]
val = [S(i) for i in split["val"]]


def run_refused(trained, scored) -> bool:
    try:
        g.check_run(split, trained, scored)
        return False
    except g.GuardError:
        return True


check("D1 each of the six draws of the plan with the ten validation eyes is accepted", all(not run_refused([S(i) for i in d], val) for d in draws))
check("D2 a validation eye among the trained is refused (each draw)", all(run_refused([S(i) for i in d[:4]] + [S("10441")], val) for d in draws))
check("D3 a test eye among the trained is refused (each draw)", all(run_refused([S(i) for i in d[:4]] + [S("10451")], val) for d in draws))
check("D4 an identifier of no part among the trained is refused", run_refused([S(i) for i in draws[0][:4]] + [S("10300")], val))
check("D5 an image drawn twice is refused", run_refused([S(i) for i in draws[0][:4]] + [S(draws[0][0])], val))
check("D6 nine of the ten validation eyes as the scored images are refused", run_refused([S(i) for i in draws[0]], val[:9]))
check("D7 the ten validation eyes in another order are refused", run_refused([S(i) for i in draws[0]], val[::-1]))
check("D8 a test eye among the scored is refused", run_refused([S(i) for i in draws[0]], val[:9] + [S("10451")]))
check("D9 eleven scored images (the ten and a training eye) are refused", run_refused([S(i) for i in draws[0]], val + [S("10302")]))
same = rng.random((8, 8)).astype(np.float32)
check("D10 a scored picture that is a trained picture pixel for pixel is refused", run_refused([S(draws[0][0], same)] + [S(i) for i in draws[0][1:]], [S("10441", same)] + val[1:]))
check("D11 a scored image of a unit that was trained on is refused", run_refused([S(draws[0][0], group="eyeX")] + [S(i) for i in draws[0][1:]], [S("10441", group="eyeX")] + val[1:]))
check("D12 nothing to train on is refused", run_refused([], val))

# ---- E, F. the splits and the draws
try:
    g.check_splits()
    ok = True
except g.GuardError:
    ok = False
check("E1 the splits of the guard, of the harness and of eval/splits.json agree", ok)
check("E2 the guard's validation part of OCTA-500 is 10441 to 10450 and its test part 10451 to 10500", split["val"] == val_ids and split["test"] == test_ids and split["train"] == train_ids)
check("F1 the six draws of the plan are the harness's own draws", all(datasets.few_label_draw("octa500_3m", 5, d) == draws[d] for d in range(6)))
check("F2 every image of the six draws is of the training part, none of the validation or test part", all(set(d) <= set(train_ids) and not set(d) & set(val_ids + test_ids) for d in draws),
      f"{len({i for d in draws for i in d})} different eyes of 30")
check("F3 the plan's scored identifiers are the validation part", plan["scored_ids"]["octa500_3m"] == val_ids)
check("G1 this process loaded no PyTorch", "torch" not in sys.modules)
out = {"checks": checks, "hold": sum(c["holds"] for c in checks), "of": len(checks)}
json.dump(out, open(V / "guards_check.json", "w"), indent=1)
for c in checks:
    print("holds " if c["holds"] else "FAILS ", c["test"], ("(" + c["detail"] + ")") if c["detail"] else "")
print(out["hold"], "of", out["of"], "hold")

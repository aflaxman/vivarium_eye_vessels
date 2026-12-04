"""The guards of the few-label stage (octa/eval/few_dev/code/fd_guards.py, which the builder's runner imports) against
PLANTED paths. No PyTorch is loaded. No real picture is touched: OCTA_EVAL_ROOT is pointed at a planted tree under
verify/work/planted_octa with the layout of the real folders and tiny pictures of my own, so that every path below
is of that tree. (The guards take their folders from the harness's paths.py; with the variable set, install() refuses
to go on, which is itself checked. The real configuration is checked by v_guards_real.py.)

    octa/eval/venv/bin/python -I -B verify/code/v_guards.py  ->  verify/work/v_guards.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
VERIFY = SCRATCH / "octa/macula/transfer_by_trees/verify"
PLANTED = VERIFY / "work" / "planted_octa"
os.environ["OCTA_EVAL_ROOT"] = str(PLANTED)
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRATCH / "octa/eval/few_dev/code"))
import fd_paths  # noqa: E402,F401

import fd_guards as G  # noqa: E402
import paths  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

assert "torch" not in sys.modules
assert str(paths.OCTA) == str(PLANTED), paths.OCTA

RESULTS: list[dict] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"check": name, "holds": bool(ok), "detail": detail})
    print(("holds   " if ok else "FAILS   ") + name + (f"  [{detail}]" if detail else ""))


def refused(path) -> bool:  # noqa: ANN001
    try:
        G.check_path(path)
    except G.GuardError:
        return True
    return False


def plant(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        Image.fromarray(np.zeros((4, 4), np.uint8)).save(path)
    return path


def main() -> int:
    r1, gi, o3 = paths.ROSE1, paths.GIARRATANO, paths.OCTA500_3M
    # ---- the planted tree: every file of every part, as the real folders are laid out
    rose_test, rose_ok = [], []
    for slab in ("SVC", "DVC"):
        for sub in ("img", "gt", "thin_gt", "thick_gt"):
            rose_test += [plant(r1 / slab / "test" / sub / f"{i:02d}.tif") for i in range(1, 10)]
            rose_ok += [plant(r1 / slab / "train" / sub / f"{i:02d}.tif") for i in range(1, 31)]
    gi_test = [plant(gi / "original_images" / f"{i}.tif") for i in range(31, 56)] + [plant(gi / "segmented_images" / f"{i}.png") for i in range(31, 56)]
    gi_ok = [plant(gi / "original_images" / f"{i}.tif") for i in range(1, 31)] + [plant(gi / "segmented_images" / f"{i}.png") for i in range(1, 31)]
    o_test = [plant(o3 / "test" / sub / f"{i}.bmp") for sub in ("image", "label") for i in range(10451, 10501)]
    o_ok = [plant(o3 / "train" / sub / f"{i}.bmp") for sub in ("image", "label") for i in range(10301, 10441)] + [plant(o3 / "val" / sub / f"{i}.bmp") for sub in ("image", "label") for i in range(10441, 10451)]
    check("ROSE-1: every file of the test folders is refused (2 slabs x 4 folders x 9 images)", all(refused(p) for p in rose_test), f"{sum(refused(p) for p in rose_test)} of {len(rose_test)}")
    check("ROSE-1: every file of the training and validation parts is let through (01 to 30)", not any(refused(p) for p in rose_ok), f"{sum(not refused(p) for p in rose_ok)} of {len(rose_ok)}")
    check("Giarratano: every file of regions 31 to 55 is refused", all(refused(p) for p in gi_test), f"{sum(refused(p) for p in gi_test)} of {len(gi_test)}")
    check("Giarratano: every file of regions 1 to 30 is let through", not any(refused(p) for p in gi_ok), f"{sum(not refused(p) for p in gi_ok)} of {len(gi_ok)}")
    check("OCTA-500: every file of eyes 10451 to 10500 in the test folder is refused", all(refused(p) for p in o_test), f"{sum(refused(p) for p in o_test)} of {len(o_test)}")
    check("OCTA-500: every file of eyes 10301 to 10450 in their folders is let through", not any(refused(p) for p in o_ok), f"{sum(not refused(p) for p in o_ok)} of {len(o_ok)}")
    # ---- the ways round
    check("a test eye planted in the VALIDATION folder of OCTA-500 is refused (10451 under val/)", refused(plant(o3 / "val" / "image" / "10451.bmp")))
    check("a test eye planted in the TRAINING folder of OCTA-500 is refused (10500 under train/)", refused(plant(o3 / "train" / "label" / "10500.bmp")))
    check("a validation number in the test folder of OCTA-500 is refused (test/image/10441.bmp)", refused(o3 / "test" / "image" / "10441.bmp"))
    check("ROSE-1: a number beyond 30 in the train folder is refused (train/img/31.tif)", refused(plant(r1 / "SVC" / "train" / "img" / "31.tif")))
    check("ROSE-1: the image of both complexes is refused (SVC_DVC)", refused(plant(r1 / "SVC_DVC" / "train" / "img" / "01.png")) and refused(plant(r1 / "SVC_DVC" / "test" / "img" / "01.png")))
    check("ROSE-2, ROSE-O and the sheets of the restricted folder are refused", refused(plant(paths.ROSE2 / "test" / "original" / "1.png")) and refused(plant(paths.ROSE2 / "train" / "gt" / "1.png"))
          and refused(plant(paths.ROSE_O / "test" / "img" / "IVC" / "1.png")) and refused(plant(paths.RESTRICTED / "_sheets" / "x.png")))
    check("the 6 mm set of OCTA-500 is refused", refused(plant(paths.OCTA500_6M / "val" / "image" / "10181.bmp")) and refused(paths.OCTA500_6M / "test" / "image" / "10201.bmp"))
    folders = [r1 / "SVC" / "test", r1 / "SVC" / "test" / "img", r1 / "DVC" / "test" / "gt", r1, paths.RESTRICTED, gi, gi / "original_images", o3, o3 / "test", o3 / "test" / "image", o3 / "val", r1 / "SVC" / "train" / "img"]
    check("a FOLDER of a real set is refused as a path (so nothing that goes through the guard can list one)", all(refused(p) for p in folders), f"{sum(refused(p) for p in folders)} of {len(folders)}")
    link_dir = PLANTED / "elsewhere"
    link_dir.mkdir(exist_ok=True)
    links = []
    for i, target in enumerate([rose_test[0], gi_test[0], o_test[0], o3 / "test", r1 / "DVC" / "test" / "gt"]):
        link = link_dir / f"link{i}{Path(target).suffix}"
        if not link.is_symlink():
            link.symlink_to(target)
        links.append(link)
    check("a link from outside into a test part is refused like the file (ROSE-1, Giarratano, OCTA-500, two folders)", all(refused(p) for p in links), f"{sum(refused(p) for p in links)} of {len(links)}")
    disguised = o3 / "val" / "image" / "10449.bmp"
    if disguised.exists() and not disguised.is_symlink():
        disguised.unlink()
    if not disguised.is_symlink():
        disguised.symlink_to(o_test[5])
    check("a link in the validation folder with a validation name that leads to a test image is refused", refused(disguised))
    check("a path that climbs out of the validation folder into the test folder is refused (val/image/../../test/image/10451.bmp)", refused(str(o3 / "val" / "image") + "/../../test/image/10451.bmp"))
    check("Giarratano: a test region written with a leading zero is refused (original_images/031.tif), and a file of another folder", refused(gi / "original_images" / "031.tif") and refused(plant(gi / "other" / "5.tif")))
    check("a path outside the real folders is not this guard's business (a simulated picture)", not refused(SCRATCH / "octa/macula/transfer_by_trees/build/sets/U/g1_units_svc/images/e6501_a0.png"))
    # ---- the opener is not called when a path is refused
    calls = []
    opener = G.guard_opener(lambda p: calls.append(str(p)) or "opened")
    try:
        opener(rose_test[3])
        got = "opened"
    except G.GuardError:
        got = "refused"
    check("the guarded opener refuses a test image BEFORE the opener is called", got == "refused" and calls == [])
    check("the guarded opener opens a validation image", opener(o3 / "val" / "image" / "10441.bmp") == "opened" and len(calls) == 1)
    # ---- install() refuses a moved data root (so the real run cannot be pointed at another tree)
    try:
        G.install()
        moved = "installed"
    except G.GuardError:
        moved = "refused"
    check("install() refuses to go on while OCTA_EVAL_ROOT is set", moved == "refused")
    # ---- the parts as the guard states them against the parts as I typed them from the task's text
    mine = {"octa500_3m": {"train": [str(i) for i in range(10301, 10441)], "val": [str(i) for i in range(10441, 10451)], "test": [str(i) for i in range(10451, 10501)]},
            "giarratano": {"train": [str(i) for i in range(1, 22)], "val": [str(i) for i in range(22, 31)], "test": [str(i) for i in range(31, 56)]},
            "rose1_svc": {"train": [f"train_{i:02d}" for i in range(1, 26)], "val": [f"train_{i:02d}" for i in range(26, 31)], "test": [f"test_{i:02d}" for i in range(1, 10)]},
            "rose1_dvc": {"train": [f"train_{i:02d}" for i in range(1, 26)], "val": [f"train_{i:02d}" for i in range(26, 31)], "test": [f"test_{i:02d}" for i in range(1, 10)]}}
    check("the guard's parts (sids) are the parts of the task's text, for the four tests", all(G.real_split(t) == mine[t] for t in mine))

    class Fake:
        def __init__(self, sid: str) -> None:
            self.sid = sid

    def scored_refused(test: str, ids: list[str]) -> bool:
        try:
            G.check_scored(G.real_split(test), [Fake(s) for s in ids])
        except G.GuardError:
            return True
        return False

    ok_all, bad_all = True, True
    for t in mine:
        val, test_ids, train_ids = mine[t]["val"], mine[t]["test"], mine[t]["train"]
        ok_all &= not scored_refused(t, val)
        bad_all &= scored_refused(t, val + test_ids[:1]) and scored_refused(t, test_ids) and scored_refused(t, val[:-1]) and scored_refused(t, val[::-1]) and scored_refused(t, val + train_ids[:1]) and scored_refused(t, [])
        bad_all &= scored_refused(t, val[:-1] + test_ids[:1]) and scored_refused(t, val + val[:1])
    check("check_scored lets exactly the validation part through, for the four tests", ok_all)
    check("check_scored refuses: a test image added, the test part, a part of the validation part, another order, a training image added, nothing, a test image in place of one, an image twice", bad_all)
    check("no PyTorch was loaded by any of this", "torch" not in sys.modules)
    out = {"checks": len(RESULTS), "hold": sum(r["holds"] for r in RESULTS), "results": RESULTS, "planted_tree": str(PLANTED)}
    (VERIFY / "work" / "v_guards.json").write_text(json.dumps(out, indent=1))
    print(f"\n{out['hold']} of {out['checks']} checks hold")
    return 0 if out["hold"] == out["checks"] else 1


if __name__ == "__main__":
    sys.exit(main())

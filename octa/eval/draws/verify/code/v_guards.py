"""The guards (the first test's fd_guards.py, copied unchanged) against planted paths and planted samples, by the
checker. No PyTorch. NO FILE OF A REAL SET IS OPENED: while the tests run PIL.Image.open is replaced by a function
that only records what it was asked for and raises, so a guard that failed to refuse would be seen, not obeyed.
Planted paths are text; the one link that is made lies in verify/work and is never followed by an open.

    python -I -B v_guards.py  ->  verify/work/v_guards.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_guards as g  # noqa: E402
import datasets  # noqa: E402
import numpy as np  # noqa: E402
import paths  # noqa: E402
from PIL import Image  # noqa: E402

VERIFY = HERE.parent
ASKED: list[str] = []


class WouldHaveOpened(Exception):
    pass


def stub(path, *a, **k):  # noqa: ANN001, ANN002, ANN003, ANN201
    ASKED.append(str(path))
    raise WouldHaveOpened(str(path))


def main() -> int:
    real_open = Image.open
    Image.open = stub
    datasets.Image.open = stub
    checks = []

    def refused(what: str, fn) -> None:  # noqa: ANN001
        n = len(ASKED)
        try:
            fn()
            verdict = "NOT REFUSED"
        except g.GuardError as exc:
            verdict = "refused"
            _ = exc
        except WouldHaveOpened as exc:
            verdict = f"NOT REFUSED (the opener was reached: {exc})"
        except Exception as exc:  # noqa: BLE001
            verdict = f"other error: {type(exc).__name__}: {exc}"
        checks.append({"test": what, "holds": verdict == "refused" and len(ASKED) == n, "got": verdict})

    def allowed(what: str, fn) -> None:  # noqa: ANN001
        try:
            fn()
            verdict = "allowed"
        except g.GuardError as exc:
            verdict = f"REFUSED: {exc}"
        checks.append({"test": what, "holds": verdict == "allowed", "got": verdict})

    g.install()
    checks.append({"test": "the guards are installed on datasets.load and datasets._grey", "holds": g.installed(), "got": str(g.installed())})
    o3, o6, r1, gi = paths.OCTA500_3M, paths.OCTA500_6M, paths.ROSE1, paths.GIARRATANO
    # ---- planted paths: text only
    planted = []
    for n in (10451, 10452, 10475, 10499, 10500):
        for folder in ("test", "train", "val"):
            for kind in ("image", "label"):
                planted.append(o3 / folder / kind / f"{n}.bmp")
    planted += [o3 / "test" / "image" / "10301.bmp", o3 / "test" / "label" / "10441.bmp", o3 / "val" / "image" / "10301.bmp", o3 / "train" / "image" / "10441.bmp",
                o3 / "train" / "image" / ".." / ".." / "test" / "image" / "10451.bmp", o3 / "train" / "image" / ".." / "image" / "10460.bmp", o3 / "test", o3 / "test" / "image", o3,
                o3 / "train" / "image", o3 / "train" / "other" / "10301.bmp", o3 / "train" / "image" / "sub" / "10301.bmp", o3 / "train" / "image" / "10301x.bmp",
                o3 / "train" / "image" / "010301.bmp", o3 / "TEST" / "image" / "10451.bmp"]
    planted += [o6 / "train" / "image" / "10001.bmp", o6 / "test" / "image" / "10201.bmp", o6]
    for slab in ("SVC", "DVC", "SVC_DVC"):
        for sub in ("img", "gt", "thin_gt", "thick_gt"):
            planted += [r1 / slab / "test" / sub / "01.tif", r1 / slab / "test" / sub / "09.tif"]
    planted += [r1 / "SVC" / "train" / "img" / "31.tif", r1 / "SVC_DVC" / "train" / "img" / "01.png", r1 / "SVC" / "test", paths.ROSE2 / "test" / "original" / "1.png",
                paths.ROSE2 / "train" / "original" / "1.png", paths.ROSE_O / "test" / "img" / "IVC" / "1.png", paths.RESTRICTED / "anything.png", paths.RESTRICTED]
    for n in (31, 40, 55, 56, 0):
        planted += [gi / "original_images" / f"{n}.tif", gi / "segmented_images" / f"{n}.png"]
    planted += [gi / "original_images" / "031.tif", gi / "other" / "1.tif", gi]
    relative = os.path.relpath(o3 / "test" / "image" / "10451.bmp", Path.cwd())
    planted.append(Path(relative))
    for p in planted:
        refused(f"check_path refuses {os.path.relpath(p, paths.OCTA) if p.is_absolute() else '(a relative path to) OCTA500_3M/test/image/10451.bmp'}", lambda p=p: g.check_path(p))
        refused(f"the guarded opener datasets._grey refuses it before it opens ({Path(p).name})", lambda p=p: datasets._grey(p))
    # ---- a link into the test folder (the link lies in verify/work; its target is a name, never opened)
    link = VERIFY / "work" / "planted_link_to_a_test_image.bmp"
    if link.is_symlink():
        link.unlink()
    os.symlink(o3 / "test" / "image" / "10451.bmp", link)
    refused("a link in another folder that points at OCTA500_3M/test/image/10451.bmp", lambda: g.check_path(link))
    refused("the guarded opener on that link", lambda: datasets._grey(link))
    link.unlink()
    dir_link = VERIFY / "work" / "planted_link_to_the_test_folder"
    if dir_link.is_symlink():
        dir_link.unlink()
    os.symlink(o3 / "test", dir_link)
    refused("a file reached through a link to the test FOLDER", lambda: g.check_path(dir_link / "image" / "10451.bmp"))
    refused("a training number reached through a link to the test folder", lambda: g.check_path(dir_link / "image" / "10301.bmp"))
    dir_link.unlink()
    # ---- what must be allowed (paths only; nothing opened)
    for p in (o3 / "train" / "image" / "10301.bmp", o3 / "train" / "label" / "10440.bmp", o3 / "val" / "image" / "10441.bmp", o3 / "val" / "label" / "10450.bmp",
              fd_paths.TREES / "build" / "sets" / "U" / "g1lumen_units_inner" / "images" / "e6501_a0.png"):
        allowed(f"check_path allows {os.path.relpath(p, paths.OCTA)}", lambda p=p: g.check_path(p))
    # ---- the loaders
    for name, part in (("octa500_3m", "test"), ("giarratano", "test"), ("rose1_svc", "test"), ("rose1_dvc", "test"), ("octa500_6m", "train"), ("octa500_6m", "test"), ("rose2", "test"),
                       ("rose1_svc_dvc", "train"), ("rose1_svc_thick", "test"), ("octa500_3m", "all"), ("octa500_3m", "TEST")):
        refused(f"datasets.load({name!r}, {part!r})", lambda name=name, part=part: datasets.load(name, part))
        refused(f"guards.load_part({name!r}, {part!r})", lambda name=name, part=part: g.load_part(name, part))
    refused("datasets._rose2('test')", lambda: datasets._rose2("test"))
    refused("datasets.load_rose_o_faz('test')", lambda: datasets.load_rose_o_faz("test"))
    # ---- planted samples
    split = g.real_split("octa500_3m")
    rng = np.random.default_rng(1)

    def sample(sid: str, picture=None, group=None):  # noqa: ANN001, ANN202
        a = rng.random((8, 8)).astype(np.float32) if picture is None else picture
        return datasets.Sample(sid, sid if group is None else group, a, a > 0.5)

    val = [sample(s) for s in split["val"]]
    tr = [sample("10301"), sample("10305")]
    allowed("check_run allows two training images and the validation part", lambda: g.check_run(split, tr, val))
    refused("a TEST image among the trained", lambda: g.check_run(split, tr + [sample("10451")], val))
    refused("a VALIDATION image among the trained", lambda: g.check_run(split, tr + [sample("10445")], val))
    refused("an unknown identifier among the trained", lambda: g.check_run(split, tr + [sample("99999")], val))
    refused("an image trained twice", lambda: g.check_run(split, tr + [sample("10301")], val))
    refused("nothing to train on", lambda: g.check_run(split, [], val))
    refused("a TEST image among the scored", lambda: g.check_run(split, tr, val + [sample("10451")]))
    refused("the scored images are the TEST part", lambda: g.check_run(split, tr, [sample(s) for s in split["test"]]))
    refused("the scored images are nine of the ten validation images", lambda: g.check_run(split, tr, val[:9]))
    refused("the scored images are the validation part in another order", lambda: g.check_run(split, tr, val[::-1]))
    refused("a training image among the scored", lambda: g.check_run(split, tr, val + [sample("10301")]))
    refused("the scored images are the validation part with one test image in the place of one", lambda: g.check_run(split, tr, val[:9] + [sample("10460")]))
    same = sample("10441", picture=tr[0].image)
    refused("a scored image that is, pixel for pixel, a trained image", lambda: g.check_run(split, tr, [same] + val[1:]))
    refused("a scored image of a unit that was trained on", lambda: g.check_run(split, [sample("10301", group="eye_x")], [sample("10441", group="eye_x")] + val[1:]))
    refused("check_scored: the test part", lambda: g.check_scored(split, [sample(s) for s in split["test"]]))
    refused("check_scored: nothing", lambda: g.check_scored(split, []))
    # ---- the splits typed in three places agree, and the draws of the addendum lie in the training part
    written = json.loads((fd_paths.EVAL / "splits.json").read_text())
    draws = written["few_label_draws"]["octa500_3m"]
    ok = all(set(d) <= set(split["train"]) and not set(d) & (set(split["val"]) | set(split["test"])) for k in ("1", "5", "20") for d in draws[k])
    checks.append({"test": "every image of the draws 0 to 2 for k = 1, 5, 20 in eval/splits.json lies in the training part 10301 to 10440", "holds": ok, "got": str(ok)})
    ok = all(datasets.few_label_draw("octa500_3m", int(k), d) == draws[k][d] for k in ("1", "5", "20") for d in range(3))
    checks.append({"test": "datasets.few_label_draw gives the draws of eval/splits.json", "holds": ok, "got": str(ok)})
    checks.append({"test": "the opener of pictures was never reached", "holds": len(ASKED) == 0, "got": f"{len(ASKED)} calls: {ASKED[:3]}"})
    checks.append({"test": "PyTorch is not loaded in this process", "holds": "torch" not in sys.modules, "got": str("torch" in sys.modules)})
    Image.open = real_open
    datasets.Image.open = real_open
    doc = {"checks": checks, "n": len(checks), "hold": sum(c["holds"] for c in checks), "planted_paths": len(planted)}
    (VERIFY / "work" / "v_guards.json").write_text(json.dumps(doc, indent=1))
    print(f"{doc['hold']} of {doc['n']} checks hold; {len(planted)} planted paths")
    for c in checks:
        if not c["holds"]:
            print("  DOES NOT HOLD:", c["test"], "->", c["got"])
    return 0 if doc["hold"] == doc["n"] else 1


if __name__ == "__main__":
    sys.exit(main())

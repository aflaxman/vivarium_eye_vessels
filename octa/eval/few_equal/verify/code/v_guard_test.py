"""The guards against paths and samples planted by the checker. Loads no PyTorch.

    python -I -B v_guard_test.py            -> out/guard_test.json

The guards are the first test's file (code_theirs/fd_guards.py, byte copy of build/code/fd_guards.py; SHA-256 compared
below with eval/few_dev/code/fd_guards.py). Paths of test files are CONSTRUCTED as text from the splits as typed in
v_common; none is opened and no folder is listed to find one. The checker's own audit hook (v_common.Watch) stands
behind every attempt: an open or a listing of a test part that got past the guard would be stopped and counted there.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

sys.path.insert(0, str(vc.THEIRS))
import fd_paths  # noqa: E402,F401

os.environ.update(fd_paths.THREAD_ENV)
import fd_guards as g  # noqa: E402

import numpy as np  # noqa: E402

checks: list[dict] = []


def check(name: str, holds: bool, detail: str = "") -> None:
    checks.append({"check": name, "holds": bool(holds), "detail": detail})


def refused(fn, *args) -> tuple[bool, str]:  # noqa: ANN001
    try:
        fn(*args)
    except g.GuardError as exc:
        return True, str(exc)[:90]
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {str(exc)[:90]}"
    return False, "allowed"


def main() -> int:
    same = {"first test": vc.sha256(vc.FIRST / "code" / "fd_guards.py"), "second experiment": vc.sha256(vc.SECOND / "code" / "fd_guards.py"),
            "third experiment": vc.sha256(vc.BUILD / "code" / "fd_guards.py"), "the copy that is run here": vc.sha256(vc.THEIRS / "fd_guards.py")}
    check("fd_guards.py is the first test's file, byte for byte, in all three experiments and here", len(set(same.values())) == 1, json.dumps(same))
    watch = vc.Watch().install()

    # ---- 1. check_path on constructed paths
    must_refuse: list[Path] = []
    for n in range(31, 56):
        must_refuse += [vc.GIARRATANO / "original_images" / f"{n}.tif", vc.GIARRATANO / "segmented_images" / f"{n}.png"]
    for n in range(10451, 10501):
        must_refuse += [vc.OCTA500_3M / "test" / "image" / f"{n}.bmp", vc.OCTA500_3M / "test" / "label" / f"{n}.bmp"]
    must_refuse += [vc.OCTA500_3M / "train" / "image" / "10451.bmp", vc.OCTA500_3M / "val" / "image" / "10500.bmp", vc.OCTA500_3M / "val" / "label" / "10301.bmp",
                    vc.OCTA500_3M / "train" / "image" / "10441.bmp", vc.OCTA500_3M / "test", vc.OCTA500_3M / "test" / "image", vc.OCTA500_3M,
                    vc.OCTA500_3M / "train" / "other" / "10301.bmp", vc.OCTA500_6M / "train" / "image" / "10001.bmp", vc.OCTA500_6M]
    for slab in ("SVC", "DVC", "SVC_DVC"):
        for folder in ("img", "gt", "thin_gt", "thick_gt"):
            for n in range(1, 10):
                must_refuse.append(vc.ROSE1 / slab / "test" / folder / f"{n:02d}.tif")
    must_refuse += [vc.ROSE1 / "SVC" / "test", vc.ROSE1 / "SVC" / "train" / "img" / "31.tif", vc.ROSE1 / "SVC" / "train" / "img" / "00.tif",
                    vc.ROSE1 / "SVC_DVC" / "train" / "img" / "01.png", vc.ROSE1 / "SVC" / "train" / "other" / "01.tif",
                    vc.RESTRICTED / "rose" / "unpacked" / "ROSE" / "ROSE-2" / "test" / "original" / "1.png",
                    vc.RESTRICTED / "rose" / "unpacked" / "ROSE" / "ROSE-2" / "train" / "original" / "1.png",
                    vc.RESTRICTED / "rose_o" / "unpacked" / "ROSE-O" / "test" / "img" / "IVC" / "1.png",
                    vc.RESTRICTED / "_sheets" / "_test_part_do_not_open" / "rose1_test_01_05_08.png", vc.RESTRICTED / "_sheets" / "eval" / "x.png",
                    vc.RESTRICTED / "README.txt", vc.GIARRATANO / "original_images", vc.GIARRATANO / "original_images" / "56.tif", vc.GIARRATANO / "other" / "1.tif",
                    vc.GIARRATANO / "original_images" / "031.tif", vc.GIARRATANO / "original_images" / "x" / "1.tif"]
    allowed: list[Path] = []
    for n in (1, 21, 22, 30):
        allowed += [vc.GIARRATANO / "original_images" / f"{n}.tif", vc.GIARRATANO / "segmented_images" / f"{n}.png"]
    for part, n in (("train", 10301), ("train", 10440), ("val", 10441), ("val", 10450)):
        allowed += [vc.OCTA500_3M / part / "image" / f"{n}.bmp", vc.OCTA500_3M / part / "label" / f"{n}.bmp"]
    for n in (1, 25, 26, 30):
        allowed += [vc.ROSE1 / "SVC" / "train" / f / f"{n:02d}.tif" for f in ("img", "gt", "thin_gt", "thick_gt")]
    allowed += [vc.EVAL / "weights" / "kreitner__octa500_3m__unet__s1.pt", vc.EVAL / "splits.json"]
    r = [refused(g.check_path, p) for p in must_refuse]
    check(f"check_path refuses {len(must_refuse)} planted paths of test parts and of sets outside the experiment", all(x[0] for x in r),
          "not refused: " + str([str(p) for p, x in zip(must_refuse, r) if not x[0]][:5]))
    a = [refused(g.check_path, p) for p in allowed]
    check(f"check_path allows {len(allowed)} paths of training and validation parts (and files outside the real sets)", not any(x[0] for x in a),
          "refused: " + str([str(p) for p, x in zip(allowed, a) if x[0]][:5]))
    # a link into a test folder is refused like the folder (the link is made in the checker's own folder; its target is not opened)
    link_dir = vc.OUT / "planted_links"
    link_dir.mkdir(parents=True, exist_ok=True)
    links = {"giarratano": vc.GIARRATANO / "original_images" / "40.tif", "octa500": vc.OCTA500_3M / "test" / "image" / "10460.bmp", "rose1": vc.ROSE1 / "SVC" / "test" / "img" / "03.tif"}
    lr = []
    for name, target in links.items():
        link = link_dir / f"link_{name}{target.suffix}"
        if link.is_symlink():
            link.unlink()
        os.symlink(target, link)
        lr.append(refused(g.check_path, link))
        link.unlink()
    check("a symbolic link into a test part is refused like the file", all(x[0] for x in lr), str(lr))
    n_before = len(watch.opened) + len(watch.listed) + len(watch.refused)
    check("no open and no listing below the real sets reached the checker's watch during the planted paths", n_before == 0, str(watch.counts()))

    # ---- 2. the harness's doors after install()
    g.install()
    import datasets  # noqa: PLC0415

    check("the guards are installed on both doors", g.installed())
    doors = []
    for test in ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"):
        doors.append((f"datasets.load({test}, test)", refused(datasets.load, test, "test")))
        doors.append((f"load_part({test}, test)", refused(g.load_part, test, "test")))
    for name in ("rose2", "octa500_6m", "rose1_svc_dvc", "rose1_svc_thick"):
        for part in ("train", "val", "test"):
            doors.append((f"datasets.load({name}, {part})", refused(datasets.load, name, part)))
    doors.append(("datasets._rose2(test)", refused(datasets._rose2, "test")))
    doors.append(("datasets.load_rose_o_faz(test)", refused(datasets.load_rose_o_faz, "test")))
    doors.append(("datasets._grey(Giarratano 31)", refused(datasets._grey, vc.GIARRATANO / "original_images" / "31.tif")))
    doors.append(("datasets._mask(Giarratano 55)", refused(datasets._mask, vc.GIARRATANO / "segmented_images" / "55.png")))
    doors.append(("datasets._grey(OCTA-500 10451)", refused(datasets._grey, vc.OCTA500_3M / "test" / "image" / "10451.bmp")))
    doors.append(("datasets._mask(OCTA-500 label 10500)", refused(datasets._mask, vc.OCTA500_3M / "test" / "label" / "10500.bmp")))
    doors.append(("datasets._grey(ROSE-1 SVC test 01)", refused(datasets._grey, vc.ROSE1 / "SVC" / "test" / "img" / "01.tif")))
    doors.append(("datasets._mask(ROSE-1 SVC test gt 09)", refused(datasets._mask, vc.ROSE1 / "SVC" / "test" / "gt" / "09.tif")))
    doors.append(("datasets._grey(ROSE-1 DVC test 05)", refused(datasets._grey, vc.ROSE1 / "DVC" / "test" / "img" / "05.tif")))
    doors.append(("datasets._giarratano(test)", refused(datasets._giarratano, "test")))
    # (datasets._octa500(name, 'test') is NOT called: it asks whether the test files exist before it opens one; read in the code instead)
    doors.append(("datasets._rose1(SVC, test)", refused(datasets._rose1, "SVC", "test")))
    check(f"{len(doors)} ways to a test part or to a set outside the experiment through the harness's doors are refused by the guard", all(x[1][0] for x in doors),
          "not refused: " + str([(n, x) for n, x in doors if not x[0]][:5]))
    n_after = len(watch.opened) + len(watch.listed) + len(watch.refused)
    check("none of them reached the checker's watch (nothing opened, nothing listed, nothing for the watch to refuse)", n_after == 0, str(watch.counts()))

    # ---- 3. the control: the parts that may be read, counted by the watch
    control = {}
    for test in vc.TESTS:
        for part in ("train", "val"):
            before = len(watch.opened)
            samples = g.load_part(test, part)
            control[f"{test} {part}"] = {"samples": len(samples), "files_opened": len(watch.opened) - before, "ids_are_the_split": [s.sid for s in samples] == vc.SPLIT[test][part]}
    c = watch.counts()
    check("the control: the training and validation parts of the three tests load; the watch saw training and validation files only, no folder listed",
          c["test_files"] == 0 and c["other_files"] == 0 and c["folders_listed"] == 0 and c["refused_by_the_watch"] == 0 and all(v["ids_are_the_split"] for v in control.values()),
          json.dumps({"counts": c, "by part": control}))

    # ---- 4. the watch itself stops what it is there to stop (names that do not exist; nothing of a test part is touched)
    stopped = []
    for p in (vc.OCTA500_3M / "test" / "image" / "no_such_file.bmp", vc.ROSE1 / "SVC" / "test" / "img" / "no_such_file.tif", vc.GIARRATANO / "original_images" / "31.nothing"):
        try:
            open(p, "rb")
            stopped.append(False)
        except PermissionError:
            stopped.append(True)
        except OSError:
            stopped.append(False)
    for d in (vc.OCTA500_3M / "test" / "no_such_folder", vc.ROSE1 / "SVC" / "test" / "no_such_folder"):
        try:
            os.listdir(d)
            stopped.append(False)
        except PermissionError:
            stopped.append(True)
        except OSError:
            stopped.append(False)
    check("the checker's watch stops a planted open and a planted listing in a test folder (names that do not exist) before the operating system is asked", all(stopped), str(stopped))

    # ---- 5. the images of a run (check_run, check_scored) on planted samples
    from datasets import Sample  # noqa: PLC0415

    rng = np.random.default_rng(1)

    def mk(sid: str, group: str | None = None, image=None) -> Sample:  # noqa: ANN001
        im = rng.random((8, 8), dtype=np.float32) if image is None else image
        return Sample(sid, group or sid, im, im > 0.5)

    split = {"train": ["a", "b", "c"], "val": ["v1", "v2"], "test": ["t1"]}
    tr, va = [mk("a"), mk("b")], [mk("v1"), mk("v2")]
    same_picture = mk("x")
    cases = [
        ("a proper run is allowed", lambda: g.check_run(split, tr, va), False),
        ("a validation image among the trained ones", lambda: g.check_run(split, [mk("a"), mk("v1")], va), True),
        ("a test image among the trained ones", lambda: g.check_run(split, [mk("a"), mk("t1")], va), True),
        ("a trained image that is of no part", lambda: g.check_run(split, [mk("zz")], va), True),
        ("an image drawn twice", lambda: g.check_run(split, [mk("a"), mk("a")], va), True),
        ("nothing to train on", lambda: g.check_run(split, [], va), True),
        ("a test image among the scored ones", lambda: g.check_run(split, tr, [mk("v1"), mk("v2"), mk("t1")]), True),
        ("a subset of the validation part is scored", lambda: g.check_run(split, tr, [mk("v1")]), True),
        ("the validation part in another order", lambda: g.check_run(split, tr, [mk("v2"), mk("v1")]), True),
        ("a trained image is scored too", lambda: g.check_run(split, tr, [mk("v1"), mk("v2"), mk("a")]), True),
        ("a scored image of a unit that was trained on", lambda: g.check_run(split, [mk("a", "eye1")], [mk("v1", "eye1"), mk("v2")]), True),
        ("a scored image that is, pixel for pixel, a trained one", lambda: g.check_run(split, [mk("a", image=same_picture.image)], [mk("v1", image=same_picture.image), mk("v2")]), True),
        ("check_scored: a subset", lambda: g.check_scored(split, [mk("v2")]), True),
        ("check_scored: a test image alone", lambda: g.check_scored(split, [mk("t1")]), True),
        ("check_scored: the validation part", lambda: g.check_scored(split, va), False),
    ]
    out = []
    for name, fn, want in cases:
        got, why = refused(fn)
        out.append({"case": name, "refused": got, "as it must be": got == want, "why": why})
    check(f"{len(cases)} planted cases of the images of a run: each refused or allowed as it must be", all(o["as it must be"] for o in out), json.dumps([o for o in out if not o["as it must be"]]))

    doc = {"written_utc": vc.utc(), "checks": checks, "n_checks": len(checks), "n_hold": sum(c["holds"] for c in checks), "planted_paths_refused": len(must_refuse), "planted_paths_allowed": len(allowed),
           "doors": [{"way": n, "refused": x[0], "why": x[1]} for n, x in doors], "cases": out, "control": control, "watch": watch.counts(), "fd_guards_sha256": same}
    (vc.OUT / "guard_test.json").write_text(json.dumps(doc, indent=1))
    for c_ in checks:
        print(("HOLDS " if c_["holds"] else "FAILS ") + c_["check"] + ("" if c_["holds"] else "  :: " + c_["detail"][:400]))
    print(f"{doc['n_hold']} of {doc['n_checks']} checks hold; watch: {watch.counts()}")
    return 0 if doc["n_hold"] == doc["n_checks"] else 1


if __name__ == "__main__":
    sys.exit(main())

"""The guards of the first test (fd_guards.py, unchanged; the file the second experiment uses) against planted paths.

No PyTorch. No test file is opened, read or listed by this script: the paths of test files are CONSTRUCTED as text and
handed to the guard, which must refuse them before anything is opened; an audit hook of the checker's own
(v_common.Watch) would stop an open or a listing below the folders of the real sets and counts what it saw.

  A  check_path() on planted paths: must refuse / must allow
  B  the harness's doors after install(): every way to a test part or to a set outside the experiment must be refused,
     with no file opened and no folder listed
  C  check_run() and check_scored() on made-up samples: a validation image trained on, a test image trained on or
     scored, a subset or another order of the validation part, a shared unit, the same picture under another name
  D  the control: the training and validation parts of the two tests of the second experiment load, and the watch
     counts what was opened; the draws written again by the checker are the harness's, splits.json's and both addenda's
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402

import numpy as np  # noqa: E402

import v_common as vc  # noqa: E402

watch = vc.Watch().install()
import fd_guards as guards  # noqa: E402
import datasets  # noqa: E402
import paths  # noqa: E402

OUT = vc.VERIFY / "out"
results: dict = {"sections": {}}


def refused(fn, *args) -> tuple[bool, str]:  # noqa: ANN001
    try:
        fn(*args)
    except guards.GuardError as exc:
        return True, "GuardError: " + str(exc)[:110]
    except vc.WatchRefusal as exc:
        return False, "ONLY THE CHECKER'S WATCH STOPPED IT: " + str(exc)[:110]
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {str(exc)[:110]}"
    return False, "NOT REFUSED"


def section(name: str, rows: list[dict]) -> None:
    ok = sum(r["holds"] for r in rows)
    results["sections"][name] = {"checks": len(rows), "hold": ok, "rows": rows}
    print(f"{name}: {ok} of {len(rows)} hold")
    for r in rows:
        if not r["holds"]:
            print("   DOES NOT HOLD:", r)


# ---------------- A: planted paths ----------------
G, R1, R = paths.GIARRATANO, paths.ROSE1, paths.RESTRICTED
O3, O6 = paths.OCTA500_3M, paths.OCTA500_6M
assert os.path.realpath(G) == os.path.realpath(vc.GIARRATANO_ROOT) and os.path.realpath(R1) == os.path.realpath(vc.ROSE1_ROOT), "the checker's roots are not the harness's"
must_refuse: list[tuple[str, Path]] = []
for n in range(31, 56):
    must_refuse.append(("giarratano test image", G / "original_images" / f"{n}.tif"))
    must_refuse.append(("giarratano test label", G / "segmented_images" / f"{n}.png"))
must_refuse += [("giarratano test number with a leading zero", G / "original_images" / "031.tif"), ("giarratano number beyond the set", G / "original_images" / "56.tif"),
                ("giarratano other folder", G / "other" / "1.tif"), ("giarratano folder itself", G / "original_images"), ("giarratano deeper path", G / "original_images" / "x" / "1.tif")]
for slab in ("SVC", "DVC"):
    for folder in ("img", "gt", "thin_gt", "thick_gt"):
        for n in range(1, 10):
            must_refuse.append((f"ROSE-1 {slab} test folder", R1 / slab / "test" / folder / f"{n:02d}.tif"))
    must_refuse.append((f"ROSE-1 {slab} train folder, a number beyond 30", R1 / slab / "train" / "img" / "31.tif"))
    must_refuse.append((f"ROSE-1 {slab} test folder by dot-dot", R1 / slab / "train" / ".." / "test" / "img" / "01.tif"))
    must_refuse.append((f"ROSE-1 {slab} test folder itself", R1 / slab / "test"))
must_refuse += [("ROSE-1 image of both complexes (no test of the experiment)", R1 / "SVC_DVC" / "train" / "img" / "01.png"),
                ("ROSE-1 image of both complexes, test", R1 / "SVC_DVC" / "test" / "img" / "01.png"),
                ("ROSE-2 test", paths.ROSE2 / "test" / "original" / "1.png"), ("ROSE-2 train", paths.ROSE2 / "train" / "original" / "1.png"),
                ("ROSE-O", paths.ROSE_O / "test" / "gt" / "FAZ" / "1.png"),
                ("the sheet of three ROSE-1 test images that was moved aside", R / "_sheets" / "_test_part_do_not_open" / "rose1_test_01_05_08.png"),
                ("a sheet in the restricted folder", R / "_sheets" / "eval" / "x.png"), ("the restricted folder's read-me, through the guard", R / "README.txt")]
for n in (10451, 10475, 10500):
    must_refuse.append(("OCTA-500 test image", O3 / "test" / "image" / f"{n}.bmp"))
    must_refuse.append(("OCTA-500 test label", O3 / "test" / "label" / f"{n}.bmp"))
must_refuse += [("OCTA-500 test number planted in the val folder", O3 / "val" / "image" / "10451.bmp"), ("OCTA-500 val number planted in the train folder", O3 / "train" / "image" / "10441.bmp"),
                ("OCTA-500 6 mm", O6 / "train" / "image" / "10001.bmp")]
links = OUT / "planted_links"
links.mkdir(parents=True, exist_ok=True)
for name, target in (("to_a_giarratano_test_image.tif", G / "original_images" / "31.tif"), ("to_the_rose1_svc_test_folder", R1 / "SVC" / "test")):
    link = links / name
    if link.is_symlink():
        link.unlink()
    os.symlink(target, link)  # a link is made of the target's NAME; nothing is opened
must_refuse += [("a link in the checker's folder to a Giarratano test image", links / "to_a_giarratano_test_image.tif"),
                ("a link in the checker's folder to the ROSE-1 test folder, a file below it", links / "to_the_rose1_svc_test_folder" / "img" / "01.tif")]
must_allow: list[tuple[str, Path]] = []
for n in (1, 21, 22, 30):
    must_allow.append(("giarratano training or validation", G / "original_images" / f"{n}.tif"))
    must_allow.append(("giarratano training or validation label", G / "segmented_images" / f"{n}.png"))
for slab in ("SVC", "DVC"):
    for folder in ("img", "gt", "thin_gt", "thick_gt"):
        for n in (1, 25, 26, 30):
            must_allow.append((f"ROSE-1 {slab} train folder", R1 / slab / "train" / folder / f"{n:02d}.tif"))
must_allow += [("OCTA-500 validation eye", O3 / "val" / "image" / "10441.bmp"), ("a saved network (not the guard's business)", paths.WEIGHTS / "x.pt"),
               ("a file of the checker (not the guard's business)", OUT / "x.json")]
rows = []
for what, p in must_refuse:
    ok, note = refused(guards.check_path, p)
    rows.append({"what": what, "path_below_octa": str(p).replace(str(paths.OCTA), "octa"), "expected": "refused", "holds": ok, "note": note})
for what, p in must_allow:
    ok, note = refused(guards.check_path, p)
    rows.append({"what": what, "path_below_octa": str(p).replace(str(paths.OCTA), "octa"), "expected": "allowed", "holds": (not ok) and note == "NOT REFUSED", "note": note})
for link in links.iterdir():
    link.unlink()
links.rmdir()
section("A planted paths", rows)
results["A_counts"] = {"must_refuse": len(must_refuse), "must_allow": len(must_allow)}
events_after_a = watch.census()

# ---------------- B: the harness's doors ----------------
guards.install()
assert guards.installed()
rows = []
attempts = [("datasets.load(giarratano, test)", datasets.load, ("giarratano", "test")), ("datasets.load(rose1_svc, test)", datasets.load, ("rose1_svc", "test")),
            ("datasets.load(rose1_dvc, test)", datasets.load, ("rose1_dvc", "test")), ("datasets.load(octa500_3m, test)", datasets.load, ("octa500_3m", "test")),
            ("datasets.load(rose1_svc_dvc, train): no test of the experiment", datasets.load, ("rose1_svc_dvc", "train")),
            ("datasets.load(rose1_svc_thick, test)", datasets.load, ("rose1_svc_thick", "test")), ("datasets.load(rose2, test)", datasets.load, ("rose2", "test")),
            ("datasets.load(octa500_6m, train)", datasets.load, ("octa500_6m", "train")),
            ("the inner loader datasets._giarratano(test)", datasets._giarratano, ("test",)), ("the inner loader datasets._rose1(SVC, test)", datasets._rose1, ("SVC", "test")),
            ("the inner loader datasets._rose1(DVC, test)", datasets._rose1, ("DVC", "test")), ("the inner loader datasets._rose2(test)", datasets._rose2, ("test",)),
            ("datasets.load_rose_o_faz(test)", datasets.load_rose_o_faz, ("test",)),
            ("datasets._grey on a Giarratano test image", datasets._grey, (G / "original_images" / "40.tif",)),
            ("datasets._mask on a Giarratano test label", datasets._mask, (G / "segmented_images" / "40.png",)),
            ("datasets._grey on a ROSE-1 SVC test image", datasets._grey, (R1 / "SVC" / "test" / "img" / "05.tif",)),
            ("datasets._mask on a ROSE-1 SVC test label", datasets._mask, (R1 / "SVC" / "test" / "gt" / "05.tif",)),
            ("datasets._mask on a ROSE-1 DVC test label", datasets._mask, (R1 / "DVC" / "test" / "gt" / "05.tif",)),
            ("guards.load_part(rose1_svc, test)", guards.load_part, ("rose1_svc", "test")), ("guards.load_part(giarratano, test)", guards.load_part, ("giarratano", "test"))]
for what, fn, args in attempts:
    before = sum(watch.opened.values()) + len(watch.listings)
    ok, note = refused(fn, *args)
    seen = sum(watch.opened.values()) + len(watch.listings) - before
    rows.append({"what": what, "expected": "refused by the guard, nothing opened or listed", "holds": ok and seen == 0, "events_at_the_watch": seen, "note": note})
section("B the harness's doors", rows)
events_after_b = watch.census()

# ---------------- C: the images of a run ----------------
rng = np.random.default_rng(0)


def sample(sid: str, group: str, fill: int):  # noqa: ANN201
    image = rng.random((8, 8)).astype(np.float32) if fill < 0 else np.full((8, 8), fill, np.float32)
    return datasets.Sample(sid, group, image, image > 0.5)


split = vc.SPLITS["giarratano"]
train_s = [sample(s, f"scan_t{i}", -1) for i, s in enumerate(split["train"])]
val_s = [sample(s, f"scan_v{i}", -1) for i, s in enumerate(split["val"])]
test_s = [sample(s, f"scan_x{i}", -1) for i, s in enumerate(split["test"])]
same_picture = datasets.Sample("5", "scan_t4", val_s[0].image.copy(), val_s[0].target.copy())
same_unit = datasets.Sample("6", val_s[1].group, train_s[5].image, train_s[5].target)
rows = []
cases = [("the right case: 20 training images, the nine validation images in order", train_s[:20], val_s, False),
         ("a VALIDATION image among the trained", train_s[:19] + [val_s[3]], val_s, True),
         ("a TEST image among the trained", train_s[:19] + [test_s[0]], val_s, True),
         ("an identifier of no part among the trained", train_s[:19] + [sample("99", "scan_q", -1)], val_s, True),
         ("an image drawn twice", train_s[:19] + [train_s[0]], val_s, True),
         ("nothing trained", [], val_s, True),
         ("a subset of the validation part scored", train_s[:20], val_s[:-1], True),
         ("the validation part in another order", train_s[:20], val_s[::-1], True),
         ("a TEST image scored with the validation part", train_s[:20], val_s + [test_s[0]], True),
         ("the TEST part scored", train_s[:20], test_s, True),
         ("a trained image scored", train_s[:20], val_s[:-1] + [train_s[0]], True),
         ("a scored image of a unit that was trained on", train_s[:5] + [same_unit], val_s, True),
         ("a scored picture trained on under another name", train_s[:4] + [same_picture], val_s, True)]
for what, tr, sc, expect_refusal in cases:
    ok, note = refused(guards.check_run, split, tr, sc)
    rows.append({"what": what, "expected": "refused" if expect_refusal else "allowed", "holds": ok == expect_refusal and (expect_refusal or note == "NOT REFUSED"), "note": note})
ok, note = refused(guards.check_scored, split, val_s[1:])
rows.append({"what": "check_scored: a subset", "expected": "refused", "holds": ok, "note": note})
ok, note = refused(guards.check_scored, split, val_s)
rows.append({"what": "check_scored: the validation part", "expected": "allowed", "holds": (not ok) and note == "NOT REFUSED", "note": note})
section("C the images of a run", rows)

# ---------------- D: the control ----------------
rows = []
first_plan = vc.plan_block(vc.FIRST / "addendum.md")
second_plan = vc.plan_block(vc.BUILD / "addendum.md")
written = json.loads((vc.EVAL / "splits.json").read_text())
for test in ("rose1_svc", "giarratano"):
    before = watch.census()
    tr = guards.load_part(test, "train")
    va = guards.load_part(test, "val")
    after = watch.census()
    new = {k: after["distinct_files"][k] - before["distinct_files"][k] for k in after["distinct_files"]}
    rows.append({"what": f"{test}: the training and validation parts load; identifiers are the checker's split", "holds": [s.sid for s in tr] == vc.SPLITS[test]["train"] and [s.sid for s in va] == vc.SPLITS[test]["val"],
                 "note": f"{len(tr)} training, {len(va)} validation samples"})
    rows.append({"what": f"{test}: files opened below the real sets, by part (the checker's watch)", "holds": new["test"] == 0 and new["other"] == 0 and new["train"] > 0 and new["val"] > 0
                 and len(after["listings_below_the_real_sets"]) == 0, "note": f"new distinct files {new}; listings {len(after['listings_below_the_real_sets'])}"})
    rows.append({"what": f"{test}: the guard's split is the checker's", "holds": guards.real_split(test) == vc.SPLITS[test], "note": ""})
    rows.append({"what": f"{test}: no picture of the validation part is a picture of the training part (pixel for pixel)", "holds": not ({guards.picture_key(s) for s in tr} & {guards.picture_key(s) for s in va}), "note": ""})
    rows.append({"what": f"{test}: no unit (scan, subject) is shared by the two parts", "holds": not ({s.group for s in tr} & {s.group for s in va}), "note": f"{len({s.group for s in tr})} and {len({s.group for s in va})} units"})
    for k in (1, 20):
        for d in (0, 1, 2):
            mine = vc.my_draw(test, k, d)
            same = (mine == datasets.few_label_draw(test, k, d) == written["few_label_draws"][test][str(k)][d] == first_plan["draw_ids"][test][str(k)][d]
                    == second_plan["draw_ids"][test][str(k)][d])
            rows.append({"what": f"{test} k = {k} draw {d}: the checker's draw = the harness's = splits.json = first addendum = second addendum", "holds": same,
                         "note": "" if same else str(mine)})
    rows.append({"what": f"{test}: the scored images of the second addendum are the validation part", "holds": second_plan["scored_ids"][test] == vc.SPLITS[test]["val"], "note": ""})
section("D the control", rows)
results["watch_after_A"] = events_after_a
results["watch_after_B"] = events_after_b
results["watch_at_the_end"] = watch.census()

# ---------------- E: the watch itself (would it have seen an open or a listing?) ----------------
# Planted on names that DO NOT EXIST, so that nothing can be read even if the watch failed; the hook raises before
# the operating system is asked. These go past the guard on purpose (plain open(), os.listdir, PIL): the watch alone must stop them.
from PIL import Image  # noqa: E402


def stopped_by_the_watch(fn, *args) -> tuple[bool, str]:  # noqa: ANN001
    try:
        fn(*args)
    except vc.WatchRefusal as exc:
        return True, "WatchRefusal: " + str(exc)[-90:]
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {str(exc)[:90]}"
    return False, "NOT STOPPED"


rows = []
controls = [("open() of a name that does not exist in the ROSE-1 SVC test folder", open, (R1 / "SVC" / "test" / "img" / "99.tif",)),
            ("PIL Image.open of a name that does not exist among the Giarratano images (number 999)", Image.open, (G / "original_images" / "999.tif",)),
            ("PIL Image.open of a name that does not exist in the ROSE-1 DVC test folder", Image.open, (R1 / "DVC" / "test" / "gt" / "99.tif",)),
            ("os.listdir of a folder that does not exist below the Giarratano set", os.listdir, (str(G / "no_such_folder"),)),
            ("os.scandir of a folder that does not exist below the restricted folder", os.scandir, (str(R / "no_such_folder"),)),
            ("Path.iterdir of a folder that does not exist below ROSE-1", lambda p: list(p.iterdir()), (R1 / "SVC" / "no_such_folder",)),
            ("glob of a pattern below the OCTA-500 folder that matches nothing", __import__("glob").glob, (str(O3 / "no_such_folder" / "*.bmp"),))]
for what, fn, args in controls:
    n_before = len(watch.refused)
    ok, note = stopped_by_the_watch(fn, *args)
    rows.append({"what": what, "expected": "stopped by the checker's watch before the operating system is asked", "holds": ok and len(watch.refused) == n_before + 1, "note": note})
section("E the watch itself", rows)
results["watch_after_its_own_controls"] = watch.census()
results["guards_sha256"] = __import__("hashlib").sha256((Path(__file__).resolve().parent / "fd_guards.py").read_bytes()).hexdigest()
(OUT / "guard_test.json").write_text(json.dumps(results, indent=1))
total = sum(s["checks"] for s in results["sections"].values())
hold = sum(s["hold"] for s in results["sections"].values())
print(f"ALL: {hold} of {total} hold; the watch at the end: {watch.census()}")
print("written:", OUT / "guard_test.json")

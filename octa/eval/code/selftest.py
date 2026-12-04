"""Checks of the scores, the loaders and the layout reader on cases with known answers.

    python -I selftest.py

No training. Exits with status 1 and a message if a check fails.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import filters  # noqa: E402
import metrics  # noqa: E402
import simset  # noqa: E402

FAILED = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))
    if not ok:
        FAILED.append(name)


def close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol


def lines(shape=(64, 64), rows=(10, 30, 50), width=3) -> np.ndarray:
    m = np.zeros(shape, bool)
    for r in rows:
        m[r - width // 2 : r + width // 2 + 1, 4:-4] = True
    return m


def main() -> int:
    a = lines()
    s = metrics.score(a, a)
    check("identical masks score 1 everywhere", all(close(s[k], 1.0) for k in ("dice", "cldice", "cl_f1", "cl_precision", "cl_recall")))
    check("fractions of identical masks agree", close(s["pred_fraction"], s["label_fraction"]) and close(s["label_fraction"], a.mean()))

    e = np.zeros_like(a)
    s = metrics.score(e, a)
    check("empty prediction scores 0", all(close(s[k], 0.0) for k in ("dice", "cldice", "cl_f1")))
    s = metrics.score(e, e)
    check("empty against empty scores 1", all(close(s[k], 1.0) for k in ("dice", "cldice", "cl_f1")))

    # two disjoint halves: Dice by hand
    p = np.zeros((10, 10), bool)
    q = np.zeros((10, 10), bool)
    p[:, :6] = True
    q[:, 4:] = True
    check("dice of two overlapping blocks", close(metrics.dice(p, q), 2 * 20 / (60 + 60)))

    # a line shifted by 2 px: within the tolerance of 3, outside a tolerance of 1
    b = lines(rows=(12, 32, 52), width=1)
    c = lines(rows=(10, 30, 50), width=1)
    s3 = metrics.centreline_detection(b, c, tolerance=3.0)
    s1 = metrics.centreline_detection(b, c, tolerance=1.0)
    check("shift of 2 px is a hit at tolerance 3", close(s3["cl_f1"], 1.0))
    check("shift of 2 px is a miss at tolerance 1", close(s1["cl_f1"], 0.0))
    check("pixel Dice of shifted 1 px lines is 0", close(metrics.dice(b, c), 0.0))

    # tolerance works in both directions: one extra far line lowers precision only, one missing lowers recall only
    extra = lines(rows=(10, 30, 50, 20), width=1)
    s = metrics.centreline_detection(extra, c, tolerance=3.0)
    check("extra far line: recall 1, precision 3/4", close(s["cl_recall"], 1.0) and close(s["cl_precision"], 0.75))
    s = metrics.centreline_detection(c, extra, tolerance=3.0)
    check("missing line: precision 1, recall 3/4", close(s["cl_precision"], 1.0) and close(s["cl_recall"], 0.75))

    # width does not enter the centre-line scores but does enter Dice
    thick = lines(width=5)
    thin = lines(width=1)
    s = metrics.score(thick, thin)
    check("thicker prediction: centre-line F1 stays 1", close(s["cl_f1"], 1.0), f"cl_f1 {s['cl_f1']:.3f}")
    check("thicker prediction: Dice falls to 2*1/(5+1)", close(s["dice"], 2 * 1 / 6, 1e-6), f"dice {s['dice']:.4f}")
    # the skeleton of a thick bar forks towards its corners, so a few of its pixels leave the thin label
    check("thicker prediction: clDice stays near 1", s["cldice"] > 0.95, f"cldice {s['cldice']:.3f}")

    # clDice: prediction that misses one of three vessels: T_prec 1, T_sens 2/3
    two = lines(rows=(10, 30))
    s = metrics.score(two, a)
    check("clDice with one of three vessels missed", close(s["cl_tprec"], 1.0) and close(s["cl_tsens"], 2 / 3, 1e-6),
          f"tprec {s['cl_tprec']:.3f} tsens {s['cl_tsens']:.3f}")

    # hand-drawn centre lines are used as the label skeleton when given
    s = metrics.score(thick, ndi.binary_dilation(thin, structure=np.ones((3, 3), bool)), centre=thin)
    check("given centre lines are used", close(s["cl_recall"], 1.0) and "dice_rose_tol" in s)
    # ROSE-code Dice: a prediction exactly on the 3 x 3-cross dilation of the centre line scores 1
    dil = ndi.binary_dilation(thin, structure=metrics.CROSS)
    check("ROSE-code Dice of the dilated label is 1", close(metrics.dice_rose_tolerance(dil, thin), 1.0))
    check("ROSE-code Dice counts far pixels as false", metrics.dice_rose_tolerance(thick, thin) < 1.0)

    # valid mask removes pixels from both sides
    valid = np.ones_like(a)
    valid[:20] = False
    s = metrics.score(a, lines(rows=(30, 50)), valid=valid)
    check("valid mask: disagreement outside it does not count", close(s["dice"], 1.0))

    # labelled zone: far predictions outside the zone do not lower the zone precision
    ring = np.zeros((80, 80), bool)
    ring[30, 30:50] = ring[50, 30:50] = ring[30:51, 30] = ring[30:51, 49] = True
    pred = ring.copy()
    pred[5, 5:75] = True
    s = metrics.score(ndi.binary_dilation(pred), ndi.binary_dilation(ring), centre=ring, partial_label=True)
    check("zone precision ignores predictions far from the labelled zone", s["zone_cl_precision"] > 0.99 and s["cl_precision"] < 0.9,
          f"zone {s['zone_cl_precision']:.3f} whole {s['cl_precision']:.3f}")

    # filters find a bright line
    img = np.random.default_rng(0).normal(0.2, 0.03, (64, 64)).astype(np.float32)
    img[lines(width=3)] += 0.5
    v = filters.vesselness_map(img, (1.0, 2.0), 0.5, 0.5)
    check("vesselness is high on bright lines and low off them", v[lines(width=1)].mean() > 10 * v[~lines(width=7)].mean())
    d = filters.adaptive_map(img, 0.5, 8.0)
    check("adaptive map is positive on bright lines", d[lines(width=1)].mean() > 1.0 and d[~lines(width=7)].mean() < 0.0)
    check("remove_small drops a 2 px speck", not filters.remove_small(np.pad(np.ones((1, 2), bool), 5), 3).any())

    # the joint search of the filters: its fast scores are the plain ones, and it is never worse than the search in two steps
    rng = np.random.default_rng(7)
    mask_info, line_info = datasets.INFO["octa500_3m"], datasets.INFO["rose1_dvc"]
    worst = {"mask": 0.0, "centreline": 0.0}
    for trial in range(40):
        size = int(rng.choice([48, 91, 128]))
        cand = ndi.gaussian_filter(rng.normal(size=(size, size)), float(rng.uniform(0.6, 2.0))) > float(rng.uniform(0.0, 0.5))
        target = ndi.gaussian_filter(rng.normal(size=(size, size)), 1.5) > 0.3
        valid = None
        if trial % 2:
            valid = np.ones((size, size), bool)
            valid[size // 2 : size // 2 + 9, 2:13] = False
        sample = datasets.Sample("t", "t", np.zeros((size, size), np.float32), target, metrics.skeleton(target), valid)
        for info in (mask_info, line_info):
            fast = filters._primary_by_min_size(cand, sample, info)
            plain = [filters._primary(filters.remove_small(cand, m), sample, info) for m in filters.MIN_SIZES]
            worst[info.label_kind] = max(worst[info.label_kind], max(abs(a - b) for a, b in zip(fast, plain)))
    check("joint filter search: Dice of every smallest component from one labelling is the plain Dice", worst["mask"] == 0.0, f"largest difference {worst['mask']:.2e}")
    check("joint filter search: centre-line F1 from one skeleton is the plain one", worst["centreline"] == 0.0, f"largest difference {worst['centreline']:.2e}")
    toys = []
    for i in range(3):  # bright lines with specks: removing small components pays, and how much depends on the cut
        truth = lines((64, 64), rows=(12, 32, 52), width=3)
        im = rng.normal(0.2, 0.05, truth.shape).astype(np.float32) + 0.35 * truth
        im[rng.random(truth.shape) < 0.03] += 0.6
        toys.append(datasets.Sample(f"toy{i}", f"toy{i}", im, truth))
    grid, cuts, make_map = filters.METHODS["adaptive_threshold"]
    small = {"sigma_pre": (0.0, 1.0), "sigma_win": (4.0, 16.0)}
    joint = filters._search(toys, mask_info, small, cuts, make_map)
    two = filters._search_two_step(toys, mask_info, small, cuts, make_map)
    check("joint filter search is at least as good on its search images as the search in two steps", joint["score"] >= two["score"],
          f"joint {joint['score']:.4f} (min size {joint['min_size']}), two steps {two['score']:.4f} (min size {two['min_size']})")
    again = float(np.mean([filters._primary(filters.remove_small(make_map(filters._prep(t), **joint["params"]) > joint["cut"], joint["min_size"]), t, mask_info)
                           for t in toys]))
    check("joint filter search: the score it reports is the score of its winner", again == joint["score"])

    # loaders: splits are disjoint, groups do not straddle parts, few-label draws are stable
    for name, split in datasets.SPLITS.items():
        if name.startswith("rose1"):
            continue  # train and test folders number their own subjects
        parts = [set(split[p]) for p in ("train", "val", "test")]
        check(f"{name}: parts are disjoint", not (parts[0] & parts[1] or parts[0] & parts[2] or parts[1] & parts[2]))
    scan_of = {i: n for n, g in enumerate(datasets.GIARRATANO_SCANS) for i in g}
    check("giarratano: all 55 regions are in exactly one scan", sorted(scan_of) == list(range(1, 56)))
    sides = {p: {scan_of[int(i)] for i in datasets.SPLITS["giarratano"][p]} for p in ("train", "val", "test")}
    check("giarratano: no scan is in two parts", not (sides["train"] & sides["val"] or sides["train"] & sides["test"] or sides["val"] & sides["test"]))
    check("few-label draws are reproducible", datasets.few_label_draw("octa500_3m", 5, 1) == datasets.few_label_draw("octa500_3m", 5, 1))
    check("few-label draws differ between draws", datasets.few_label_draw("octa500_3m", 5, 1) != datasets.few_label_draw("octa500_3m", 5, 2))
    g = datasets.load("giarratano", "test")
    check("giarratano test: 25 regions of 91 x 91", len(g) == 25 and g[0].image.shape == (91, 91) and g[0].target.dtype == bool)

    # layout reader: a set at twice the pixel size is resampled; a faulty set is refused with a reason
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "set"
        for sub in ("images", "labels/all", "labels/thin"):
            (root / sub).mkdir(parents=True)
        rng = np.random.default_rng(1)
        for i in range(10):
            m = lines((96, 96), rows=(20, 48, 76), width=5)
            im = (rng.normal(60, 10, m.shape) + 120 * m).clip(0, 255).astype(np.uint8)
            Image.fromarray(im).save(root / "images" / f"s{i:02d}.png")
            Image.fromarray(m.astype(np.uint8) * 255).save(root / "labels/all" / f"s{i:02d}.png")
            Image.fromarray(lines((96, 96), rows=(20, 48, 76), width=1).astype(np.uint8) * 255).save(root / "labels/thin" / f"s{i:02d}.png")
        meta = {"layout": simset.LAYOUT, "name": "toy", "pixel_size_um": datasets.PIXEL_3MM_304 / 2, "device": "generic", "slab": "svc",
                "labels": {"all": "toy", "thin": "toy"}}
        (root / "meta.json").write_text(json.dumps(meta))
        got = simset.check(root)
        check("layout: policies found", got["policies"] == ["all", "thin"], str(got["policies"]))
        ss, warn = simset.load(root, datasets.INFO["giarratano"], "train")
        check("layout: nine training samples, resampled to half size", len(ss) == 9 and ss[0].image.shape == (48, 48), str(ss[0].image.shape))
        check("layout: warnings name pixel size and device", any("pixel size" in w for w in warn) and any("device" in w for w in warn))
        check("layout: resampled mask keeps its fraction", abs(ss[0].target.mean() - lines((96, 96), rows=(20, 48, 76), width=5).mean()) < 0.03)
        tt, _ = simset.load(root, datasets.INFO["rose1_dvc"], "val")
        check("layout: centre lines survive resampling as thin lines", tt[0].centre.sum() > 0 and tt[0].centre.sum() <= 3 * 48)
        try:
            simset.load(root, datasets.INFO["octa500_3m"], "train")
            check("layout: missing label policy is refused", False)
        except simset.LayoutError as exc:
            check("layout: missing label policy is refused", "large" in str(exc))
        (root / "labels/all/s03.png").unlink()
        try:
            simset.check(root)
            check("layout: missing label file is refused", False)
        except simset.LayoutError as exc:
            check("layout: missing label file is refused", "s03" in str(exc))
        meta.pop("pixel_size_um")
        (root / "meta.json").write_text(json.dumps(meta))
        try:
            simset.check(root)
            check("layout: missing pixel size is refused", False)
        except simset.LayoutError as exc:
            check("layout: missing pixel size is refused", "pixel_size_um" in str(exc))

        meta["pixel_size_um"] = datasets.PIXEL_3MM_304
        meta["role"] = "noise"
        (root / "meta.json").write_text(json.dumps(meta))
        try:
            simset.read_meta(root)
            check("layout: an unknown role is refused", False)
        except simset.LayoutError as exc:
            check("layout: an unknown role is refused", "role" in str(exc))

        # a tag names one set: the fingerprint of what a run reads, and the refusal of a record made from another set
        import shutil

        import experiments as ex_

        meta.pop("role")
        (root / "meta.json").write_text(json.dumps(meta))
        Image.fromarray(lines((96, 96), rows=(20, 48, 76), width=5).astype(np.uint8) * 255).save(root / "labels/all" / "s03.png")
        first = simset.fingerprint(root, "all")
        copy = Path(tmp) / "elsewhere" / "set"
        shutil.copytree(root, copy)
        (copy / "meta.json").write_text(json.dumps({**meta, "source": "a key that no run reads"}))
        check("fingerprint of a set: a copy in another folder, with another free key in meta.json, has the same", simset.fingerprint(copy, "all") == first)
        changed = Path(tmp) / "changed" / "set"
        shutil.copytree(root, changed)
        pic = np.asarray(Image.open(changed / "images" / "s07.png")).copy()
        pic[5, 5] ^= 1
        Image.fromarray(pic).save(changed / "images" / "s07.png")
        check("fingerprint of a set: one grey value of one image changed gives another", simset.fingerprint(changed, "all") != first)
        relabelled = Path(tmp) / "relabelled" / "set"
        shutil.copytree(root, relabelled)
        Image.fromarray(lines((96, 96), rows=(20, 48, 76), width=3).astype(np.uint8) * 255).save(relabelled / "labels/thin" / "s00.png")
        check("fingerprint of a set: a changed label changes it for the policies that read the label and for no other",
              simset.fingerprint(relabelled, "thin") != simset.fingerprint(root, "thin") and simset.fingerprint(relabelled, "all") == first)
        rec = {"name": "sim__toy__giarratano__unet__s0", "sim_tag": "toy", "test_set": "giarratano", "sim_folder": str(root), "sim_name": "toy", "sim_fingerprint": first,
               "n_train": 9, "n_select": 1}
        try:
            ex_.same_set(rec, root)
            ex_.same_set(rec, copy)
            check("a tag names one set: the set of the record is accepted, also from another folder", True)
        except ex_.SetMismatch as exc:
            check("a tag names one set: the set of the record is accepted, also from another folder", False, str(exc))
        try:
            ex_.same_set(rec, changed)
            check("a tag names one set: a set whose images have changed is refused", False)
        except ex_.SetMismatch as exc:
            check("a tag names one set: a set whose images have changed is refused", "toy" in str(exc) and "another --tag" in str(exc))
        old = {k: v for k, v in rec.items() if k not in ("sim_fingerprint", "sim_name")}  # a record from before fingerprints were written
        other = Path(tmp) / "elsewhere" / "other_set"
        shutil.copytree(root, other)
        verdicts = []
        for place in (root, other):
            try:
                ex_.same_set(old, place)
                verdicts.append("accepted")
            except ex_.SetMismatch:
                verdicts.append("refused")
        check("a tag names one set: a record without a fingerprint accepts its own folder and refuses another", verdicts == ["accepted", "refused"], str(verdicts))
        # every record of a tag is looked at, whatever its test, network and seed (records in a folder of their own for this check)
        import paths as paths_

        keep = paths_.RUNS, paths_.RUNS_DEV
        paths_.RUNS, paths_.RUNS_DEV = Path(tmp) / "runs", Path(tmp) / "runs_dev"
        for d in (paths_.RUNS, paths_.RUNS_DEV):
            d.mkdir()
        try:
            (paths_.RUNS_DEV / "dev__sim__toy__giarratano__unet__s0.json").write_text(json.dumps({**rec, "name": "dev__sim__toy__giarratano__unet__s0"}))
            (paths_.RUNS / "sim__toy2__giarratano__unet__s0.json").write_text(json.dumps({**rec, "name": "sim__toy2__giarratano__unet__s0", "sim_tag": "toy2", "sim_fingerprint": "of another set"}))
            verdicts = []
            for place, tag_ in ((root, "toy"), (copy, "toy"), (changed, "toy"), (root, "toy2"), (changed, "unused")):
                try:
                    ex_.check_tag(place, tag_)
                    verdicts.append("accepted")
                except ex_.SetMismatch:
                    verdicts.append("refused")
            check("a tag names one set: a tag is refused for a changed set whatever seed or test is asked for, and tags do not mix",
                  verdicts == ["accepted", "accepted", "refused", "refused", "accepted"], str(verdicts))
        finally:
            paths_.RUNS, paths_.RUNS_DEV = keep

    # the null set: the same picture every time, labels of the four policies, nothing but curves
    import make_null_set

    grey, labels = make_null_set.image(3)
    again, labels_again = make_null_set.image(3)
    check("null set: an image depends on its number alone", np.array_equal(grey, again) and all(np.array_equal(labels[k], labels_again[k]) for k in labels))
    check("null set: picture and four labels of 304 x 304 px", grey.shape == (304, 304) and grey.dtype == np.uint8 and sorted(labels) == ["all", "large", "thick", "thin"]
          and all(v.shape == (304, 304) and v.dtype == bool for v in labels.values()))
    check("null set: the thick label lies inside the label of every curve", not (labels["thick"] & ~labels["all"]).any())
    check("null set: the centre lines are one pixel wide", np.array_equal(metrics.skeleton(labels["thin"]), labels["thin"]) and labels["thin"].any())
    check("null set: the curves are brighter than the ground", grey[labels["thick"]].mean() > grey[~labels["all"]].mean() + 40)

    # records of the development mode cannot land among the test records
    import paths
    import train

    check("a record named dev__... lies in runs_dev/, every other record in runs/",
          train.record_path("dev__sim__x__giarratano__unet__s0").parent == paths.RUNS_DEV and train.record_path("sim__x__giarratano__unet__s0").parent == paths.RUNS
          and paths.RUNS_DEV != paths.RUNS)
    import evaluate_simulated
    import experiments as ex

    check("seeds of the command: a list of whole numbers, each once", evaluate_simulated.parse_seeds("0,2,2,10") == [0, 2, 10])
    try:
        evaluate_simulated.parse_seeds(str(2**32))
        check("seeds of the command: a seed that the generators do not take is refused", False)
    except ValueError:
        check("seeds of the command: a seed that the generators do not take is refused", evaluate_simulated.parse_seeds(str(2**32 - 1)) == [2**32 - 1])
    try:
        evaluate_simulated.parse_seeds("0,-1")
        check("seeds of the command: a negative seed is refused", False)
    except ValueError:
        check("seeds of the command: a negative seed is refused", True)
    try:
        ex.simulated(Path("nowhere"), "x", "giarratano", "unet", part="validation")
        check("experiments.simulated scores the test part or the development part and nothing else", False)
    except ValueError:
        check("experiments.simulated scores the test part or the development part and nothing else", True)
    check("the development part is the training and the validation part, never the test part", ex.DEV_PARTS == ("train", "val"))

    # tables: seeds are pooled per set and number of steps, a null set is named as one, two sets are paired on the same draws
    import report

    def fake(tag: str, seed: int, steps: int, value: float, role: str = "simulator") -> dict:
        rows = [{"sid": str(i), "dice": value + 0.01 * i, "cldice": value, "pred_fraction": 0.1, "label_fraction": 0.1} for i in range(3)]
        return {"name": f"sim__{tag}__giarratano__unet__s{seed}", "stage": "simulated", "test_set": "giarratano", "net": "unet", "sim_tag": tag, "sim_role": role,
                "seed": seed, "steps": steps, "n_train": 9, "n_test": 3, "sim_policy": "all", "sim_label_fraction": 0.4, "threshold": 0.5, "warnings": [],
                "train_time_s": 1.0, "eval_time_s": 1.0, "per_image": rows, "summary": metrics.summarise([{k: v for k, v in r.items() if k != "sid"} for r in rows])}

    rows = report.simulated_rows([fake("a", 0, 2000, 0.50), fake("a", 1, 2000, 0.54), fake("a", 0, 6000, 0.70), fake("n", 0, 2000, 0.30, "null")])
    by = {(r["tag"], r["steps"]): r for r in rows}
    pooled = by[("a", 2000)]["scores"]["dice"]
    check("tables: two seeds of a set are one row with the mean and the spread over the seeds",
          by[("a", 2000)]["seeds"] == [0, 1] and close(pooled["mean"], 0.53) and close(pooled["sd"], float(np.std([0.51, 0.55], ddof=1))) and pooled["n"] == 2
          and by[("a", 2000)]["spread"] == "sd over seeds", str(pooled))
    check("tables: runs of another number of steps are a row of their own", by[("a", 6000)]["seeds"] == [0] and by[("a", 6000)]["spread"] == "sd over test images")
    check("tables: every simulated row states its steps", all(r["steps"] in (2000, 6000) for r in rows))
    check("tables: a null set is named NULL SET and never 'simulated set'", "NULL SET" in by[("n", 2000)]["method"] and "simulated set" not in by[("n", 2000)]["method"]
          and "simulated set 'a'" in by[("a", 2000)]["method"])
    two_nulls = report.simulated_rows([fake("anull", 0, 2000, 0.20, "null"), fake(report.NULL_TAG, 0, 2000, 0.30, "null"), fake("znull", 0, 2000, 0.40, "null")])
    check("tables: of several null sets the harness's own stands in the fixed columns, whatever the tags of the others",
          [r["tag"] for r in two_nulls][0] == "anull" and report.pick(two_nulls, "simulated", "unet", role="null")["tag"] == report.NULL_TAG
          and report.pick(two_nulls[:1] + two_nulls[2:], "simulated", "unet", role="null")["tag"] == "anull")

    def few(init: str, draw: int, value: float) -> dict:
        return {"net": "unet", "k": 1, "draw": draw, "init": init, "summary": {k: {"mean": value, "sd": 0.0, "n": 3} for k in report.GAIN_KEYS}}

    recs = [few("scratch", 0, 0.70), few("scratch", 1, 0.60), few("a", 0, 0.75), few("a", 1, 0.69), few("b", 0, 0.71), few("b", 1, 0.66), few("b", 2, 0.5)]
    pair = report.few_pairs(recs, [["a", "b"]])[0]
    check("tables: two sets are paired on the draws that both have", pair["draws"] == [0, 1] and close(pair["difference"]["dice"]["mean"], 0.035)
          and close(pair["difference"]["dice"]["sd"], float(np.std([0.04, 0.03], ddof=1))), str(pair["difference"]["dice"]))
    gains = {g["init"]: g for g in report.few_gains(recs)}
    check("tables: the difference to scratch is unchanged by the pairing", close(gains["a"]["gain"]["dice"]["mean"], 0.07) and gains["b"]["n"] == 2)

    print(f"{len(FAILED)} failed" if FAILED else "all checks passed")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
